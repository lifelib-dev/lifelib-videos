"""Runs FXWholeLife_JP_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/FXWholeLife_JP_S

The model runs in a temporary copy. jplib ships one path for the yen, which gets stronger, and no model point puts it on
the contract with a target. So the copy gains model point 31, which is point 3 on that path, and a second path, its mirror
image, for a yen that gets weaker. It also gains points 41 to 44, which are point 3 after interest rates have moved by -2,
-1, 1 and 2 points. Everything else is as shipped.

It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too.
"""

import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import modelx as mx
import pandas as pd

src = Path(sys.argv[1]).resolve()
lib = src.parent
tmp = Path(tempfile.mkdtemp())
shutil.copytree(src, tmp / src.name, ignore=shutil.ignore_patterns("__pycache__"))
for f in lib.glob("*.csv"):
    shutil.copy(f, tmp)

mp = pd.read_csv(tmp / "model_point_table.csv", index_col="point_id")
MOVES = {41: -0.02, 42: -0.01, 43: 0.01, 44: 0.02}
mp.loc[31] = mp.loc[3].where(mp.columns != "fx_path", True)
for k, move in MOVES.items():
    mp.loc[k] = mp.loc[3].where(mp.columns != "mva_delta", move)
mp.astype(pd.read_csv(tmp / "model_point_table.csv", index_col="point_id").dtypes).to_csv(tmp / "model_point_table.csv")
path = pd.read_csv(tmp / "fx_path_table.csv", index_col="policy_year")
path.assign(fx_ttm=2 * path.fx_ttm[1] - path.fx_ttm).to_csv(tmp / "fx_path_weaker.csv")

m = mx.read_model(tmp / src.name)
P = m.Projection
D = {}

# ---------- the level premium, model point 1, and the single premium with a target, model point 3 ----------
CF = ("premiums", "claims_death", "claims_lapse", "conversions", "claim_expenses", "expenses", "commissions", "net_cf")
for name, k in (("level", 1), ("single", 3)):
    p = P[k]
    n = p.proj_len()
    d = dict(n=n, age0=p.issue_age(), age1=p.age(n - 1))
    d |= {c: [getattr(p, c + "_pp")(t) for t in range(n + 1)] for c in ("av", "cv")}
    d |= {
        c: [p.cells[c](t) for t in range(n)] for c in ("charge_init", "charge_maint", "charge_coi", "surr_charge_rate")
    }
    d["prem"] = [p.prem_due_pp(t) for t in range(n)]
    d["int"] = [p.av_pp(t + 1) - p.av_pp_at(t, "AFT_CHARGE") for t in range(n)]
    d["pif"] = [p.pols_if(t) for t in range(n + 1)]
    cf = p.result_cf()
    d["cf"] = {c: [float(v) for v in cf[c].groupby(cf.index // 12).sum()] for c in CF}  # by policy year
    D[name] = d

# ---------- one month of model point 1, in dollars and in yen ----------
T = 60
p = P[1]
D["month"] = dict(
    t=T,
    age=p.age(T),
    open=p.av_pp(T),
    prem=p.prem_due_pp(T),
    init=p.charge_init(T),
    maint=p.charge_maint(T),
    coi=p.charge_coi(T),
    at_risk=p.benefit_pp(T) - p.av_pp_at(T, "AFT_CHARGE_MAINT"),
    int=p.av_pp(T + 1) - p.av_pp_at(T, "AFT_CHARGE"),
    close=p.av_pp(T + 1),
    sc=p.surr_charge_rate(T + 1),
    cv=p.cv_pp(T + 1),
    pif=p.pols_if(T),
    pif1=p.pols_if(T + 1),
    q=p.pols_death(T) / p.pols_if(T),
    w=p.pols_lapse(T) / p.pols_if(T),
    rate=p.fx_rate(T),
    fee=p.fx_spread(),
    usd=[p.premiums(T), p.benefits_usd(T), p.claim_expenses(T) + p.expenses(T) + p.commissions(T)],
    jpy=[p.premiums_jpy(T), p.benefits_jpy(T), p.expenses_jpy(T)],
    earned=p.fx_spread_jpy(T),
    earned_all=sum(p.fx_spread_jpy(t) for t in range(p.proj_len())),
)
D["charges"] = {k: p.charge_param(k) for k in ("prem_charge_early", "prem_charge_late", "maint_rate")}
D["charges"]["early_years"] = p.charge_param("prem_charge_early_months") / 12

# ---------- leaving after three years, by how far interest rates have moved ----------
s = P[3]
D["leave"] = dict(
    av=s.av_pp(36),
    sc=s.surr_charge_rate(36),
    cv={str(round(100 * v)): P[k].cv_pp(36) for k, v in (MOVES | {3: 0.0}).items()},
    scale=[s.surr_charge_rate(12 * y) for y in range(11)],
)

# ---------- the single premium with a target, on three paths for the yen ----------
N = 120


def on_path(p):
    return dict(
        rate=[p.fx_rate(t) for t in range(N + 1)],
        jpy=[p.cv_pp(t) * (p.fx_rate(t) - p.fx_spread()) for t in range(N + 1)],
        usd=[p.cv_pp(t) for t in range(N + 1)],
        hit=p.target_month(),
    )


D["paid_jpy"], D["target_jpy"], D["target"] = s.premium_jpy0(), s.target_amount_jpy(), s.target_g()
D["paths"] = dict(holds=on_path(s), stronger=on_path(P[31]))
D["six_in_ten"] = sum(s.pols_lapse(t) for t in range(48))
D["converted"] = s.pols_target(s.target_month() - 1)
for k in m.Data.model_point_table().index:
    p = P[k]
    ok = (p.check_pols_roll_fwd(), p.check_av_roll_fwd(), p.check_cv_ledger(), p.check_net_cf(), p.check_fx_ledger())
    assert all(ok), f"a check of Projection[{k}] fails"
first = P[1].fx_rate(0), P[1].fx_spread()
m.Data.fx_path_file = "fx_path_weaker.csv"
D["paths"]["weaker"] = on_path(P[31])
shutil.rmtree(tmp)

# ---------- one insurer's published surrender values, as technical-notes.md prints them beside the model's ----------
notes = (lib / "technical-notes.md").read_text(encoding="utf-8")
rows = re.findall(r"^\| (\d+) \| [\d.]+% \| [\d,.]+ \| ([\d,.]+) \| ([\d,]+) \|", notes, re.M)
num = lambda v: float(v.replace(",", ""))
D["published"] = {y: num(v) for y, _, v in rows}
assert [int(y) for y in D["published"]] == [3, 5, 7, 10, 15, 20, 30, 40, 50], "the published surrender values"
A, S, M, W = D["level"], D["single"], D["month"], D["paths"]
fit = {int(y): A["cv"][12 * int(y)] / v - 1 for y, v in D["published"].items()}
assert all(abs(A["cv"][12 * int(y)] - num(v)) < 0.01 for y, v, _ in rows), "the notes print the model's values"

SAID = {
    "half a yen per dollar": (100 * M["fee"], 50),
    "a round trip loses 0.6%": (1000 * (1 - (first[0] - first[1]) / (first[0] + first[1])), 6),
    "never below 3%": (100 * P[1].guar_floor(), 3),
    "locked at 4.72%": (1e4 * s.credit_rate(), 472),
    "for 15 years": (s.rate_period_y(), 15),
    "the surrender charge starts at 7%": (100 * D["leave"]["scale"][0], 7),
    "and is gone after ten years": (1000 * D["leave"]["scale"][9], 7),
    "the target is 110%": (100 * D["target"], 110),
    "the premium is 240": (M["prem"], 240),
    "charges are 49": (M["init"] + M["maint"] + M["coi"], 49),
    "interest is 28": (M["int"], 28),
    "840 months": (A["n"], 840),
    "up to age 109": (A["age1"], 109),
    "worth what was paid in after 20 years": (100 * A["cv"][240] / sum(A["prem"][:240]), 100),
    "4 years and 4 months": (W["holds"]["hit"], 52),
    "3 years": (W["weaker"]["hit"], 36),
    "premiums for 20 years": (sum(v > 0 for v in A["prem"]), 240),
    "six in ten leave within four years": (10 * D["six_in_ten"], 6),
}
SHOWN = {
    "the yen is 159.43 to the dollar": (100 * first[0], 15943),
    "the example's premium in yen": (239.6 * (first[0] + first[1]), 38319),
    "male, 40, $100,000": (P[1].sum_assured() + A["age0"], 100040),
    "the single premium is $100,000": (S["prem"][0], 100000),
    "38% of each premium in the first two years": (100 * D["charges"]["prem_charge_early"], 38),
    "13% after that": (100 * D["charges"]["prem_charge_late"], 13),
    "0.5% a year of the account": (1000 * D["charges"]["maint_rate"], 5),
    "two years": (D["charges"]["early_years"], 2),
    "a month at 3% a year": (1e6 * P[1].credit_rate(), 30000),
}  # typed into scenes.py
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
assert D["leave"]["scale"][10] == 0, "no surrender charge after ten years"
assert max(map(abs, fit.values())) < 0.02, "the fit is within 2%"
assert W["stronger"]["hit"] > 90, "more than seven and a half years"
assert W["holds"]["usd"] == W["stronger"]["usd"] == W["weaker"]["usd"], "the same contract in dollars"
assert len([f for f in dir(m.Data) if f.endswith("_file")]) == 5, "five input files"
out = json.dumps(D, default=float)
Path("data.json").write_text(out, encoding="utf-8")
print(len(out), "bytes; target reached in month", {k: v["hit"] for k, v in W.items()})
print("fit", {y: f"{v:+.2%}" for y, v in fit.items()})
