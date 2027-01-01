"""Runs ULB_UK_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/ULB_UK_S

Model points 1 (the bond in the video) and 2 (the same bond with nothing taken out) run as shipped. The last scene needs
ten more runs, which uklib does not ship: model point 1 with one assumption at a time halved, or half as high again.
They run in a temporary copy.

It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too.
"""

import json
import shutil
import sys
import tempfile
from pathlib import Path

import modelx as mx
import pandas as pd

src = Path(sys.argv[1]).resolve()
m = mx.read_model(src)
P = m.Projection
p, q = P[1], P[2]
n = p.proj_len()
R = range(n)
D = dict(n=n, age0=p.age_at_entry(), premium=p.premium(), segments=p.n_segments())

# ---------- the bond itself, and the same bond with nothing taken out ----------
D["bond"] = dict(
    av=[p.av_pp(t) for t in range(n + 1)],
    growth=[p.fund_growth_pp(t) for t in R],
    tax=[p.tax_provision_pp(t) for t in R],
    charge=[p.amc_pp(t) for t in R],
    costs=[p.further_costs_pp(t) for t in R],
    wd=[p.wd_pp(t) for t in R],
    out=[p.wd_cum_pp(t) for t in R],
    allowed=[p.allowance_cum_pp(t) for t in R],
)
D["kept"] = [q.av_pp(t) for t in range(361)]
D["segment"] = q.av_per_segment_pp(12)

# ---------- what is left of a year's return: the unit price after each of the deductions ----------
g, tax, c, f = p.fund_return_mth(), p.tax_provision_rate(), p.amc_rate_mth(), p.further_costs_rate_mth()
D["rates"] = [
    (1 + a) ** 12 * (1 - b) ** 12 - 1
    for a, b in ((g, 0), (g * (1 - tax), 0), (g * (1 - tax), c), (g * (1 - tax), c + f))
]

# ---------- the first month, and the first year of a bond that stays open ----------
D["month"] = dict(
    strain=p.death_strain_pp(0),
    q=p.mort_rate_mth(0),
    w=p.surr_rate_mth(0),
    pif=p.pols_if(1),
    net=p.net_cf(0),
)
Y1 = range(12)
D["year"] = dict(
    wd=sum(p.wd_pp(t) for t in Y1),
    tax=sum(p.tax_provision_pp(t) for t in Y1),
    costs=sum(p.further_costs_pp(t) for t in Y1),
    charge=sum(p.amc_pp(t) for t in Y1),
    expenses=sum(p.expenses(t) / p.pols_if(t) for t in Y1),
    setup=P.expense_acq,
    strain=sum(p.mort_rate_mth(t) * p.death_strain_pp(t) for t in Y1),
)

# ---------- one bond sold: who is left, and what the insurer can expect ----------
cum = lambda fn: pd.Series([fn(t) for t in R]).cumsum().tolist()
D["open"] = [p.pols_if(t) for t in R]
D["died"], D["cashed"] = [0.0] + cum(p.pols_death), [0.0] + cum(p.pols_surr)
D["cash_rate"] = [p.surr_rate(12 * y) for y in range(30)]
cf = p.result_cf()
by_year = cf.groupby(cf.index // 12).sum()
D["cf"] = {k: by_year[k].tolist() for k in ("amc_charges", "expenses", "death_strain", "net_cf")}
D["total"] = {
    k: float(cf[k].sum())
    for k in (
        "amc_charges",
        "expenses",
        "death_strain",
        "net_cf",
        "withdrawals",
        "claims_surrender",
        "claims_death",
        "tax_provisions",
        "further_costs",
    )
}

# ---------- each assumption halved, and half as high again ----------
tmp = Path(tempfile.mkdtemp())


def margin(k, table=None, **refs):
    """the insurer's margin on model point 1, after k times a column of an input table, or with other References"""
    shutil.copytree(src, tmp / "model", ignore=shutil.ignore_patterns("__pycache__"))
    for file in src.parent.glob("*.csv"):
        shutil.copy(file, tmp)
    if table:
        df = pd.read_csv(tmp / f"{table}.csv")
        if table == "surr_table":
            df["surr_rate"] *= k
        else:
            one = df.point_id == 1
            df.loc[one, "wd_rate_custom"] = k * P.wd_allowance_rate
            df.loc[one, "wd_pattern"] = "custom"
        df.to_csv(tmp / f"{table}.csv", index=False)
    x = mx.read_model(tmp / "model", name="stress")
    for name, v in refs.items():
        setattr(x.Projection, name, v)
    total = float(x.Projection[1].result_cf()["net_cf"].sum())
    x.close()
    shutil.rmtree(tmp / "model")
    return total


BASE = D["total"]["net_cf"]
D["moves"] = {
    name: [fn(k) / BASE - 1 for k in (0.5, 1.5)]
    for name, fn in dict(
        deaths=lambda k: margin(k, mort_be_factor=k * P.mort_be_factor),
        expenses=lambda k: margin(k, expense_acq=k * P.expense_acq, expense_maint=k * P.expense_maint),
        cashing=lambda k: margin(k, "surr_table"),
        fund=lambda k: margin(k, fund_return=k * P.fund_return),
        taking=lambda k: margin(k, "model_point_table"),
    ).items()
}
assert abs(margin(1, "model_point_table") / BASE - 1) < 1e-12, "5% by way of `custom` is the 5% of the allowance"
shutil.rmtree(tmp)

# ---------- what is spoken, and what is typed into scenes.py ----------
for k in m.Data.model_point_table().index:
    x = P[k]
    assert x.check_av_roll_fwd() and x.check_pols_roll_fwd() and x.check_unit_funding(), f"a check of point {k} fails"
B, Y, T, M = D["bond"], D["year"], D["total"], D["moves"]
SAID = {
    "a man of 65": (D["age0"], 65),
    "a hundred thousand pounds": (D["premium"], 100000),
    "a tenth of a percent at death": (1e4 * (p.db_uplift() - 1), 10),
    "five percent of what he paid in": (1200 * B["wd"][0] / D["premium"], 5),
    "for twenty years": (P.allowance_years, 20),
    "one percent of the fund": (1e4 * p.amc_rate(), 100),
    "another tenth of a percent": (1e4 * p.further_costs_rate(), 10),
    "a fifth of it": (100 * tax, 20),
    "five percent": (1e4 * D["rates"][0], 500),
    "becomes two point eight": (1000 * (D["kept"][12] / D["kept"][0] - 1), 28),
    "a hundred small ones": (D["segments"], 100),
    "earns 407": (B["growth"][0], 407),
    "the charge takes 84": (B["charge"][0], 84),
    "the costs, 8": (B["costs"][0], 8),
    "417 goes to the investor": (B["wd"][0], 417),
    "twice as big": ((Y["charge"] + Y["tax"] + Y["costs"]) / Y["charge"], 2),
    "353 months": (n, 353),
    "his hundred thousand back after 20 years": (B["out"][239], 100000),
    "41,000 still invested": (B["av"][240] / 1000, 41),
    "empty at 94": (p.age(n - 1), 94),
    "about one in ten left after 20 years": (10 * D["open"][240], 1),
    "charges of eight and a half thousand": (T["amc_charges"] / 100, 85),
    "one thousand in expenses": (T["expenses"] / 100, 10),
    "sixteen pounds": (T["death_strain"], 16),
}
SHOWN = {
    "5% a year before costs": (1000 * P.fund_return, 50),
    "the three input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 3),
    "six model points": (len(m.Data.model_point_table()), 6),
    "point 3, with a fee for an adviser": (1e4 * P[3].oac_rate(), 50),
    "point 4, with a guaranteed death benefit": (P[4].gmdb_flag(), 1),
    "point 5, with 101% paid at death": (1000 * P[5].db_uplift(), 1010),
    "point 6, aged 55": (P[6].age_at_entry(), 55),
    "point 6, paying in 250,000": (P[6].premium(), 250000),
    "point 6, taking 3% a year": (1000 * P[6].wd_rate(), 30),
    "setting up costs 300": (Y["setup"], 300),
    "60 a year after that": (Y["expenses"] - Y["setup"], 60),
}
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
assert p.sex() == "M" and P[6].sex() == "F", "a man of 65, a woman of 55"
assert B["av"][n] == 0 and D["kept"][300] > 2 * D["premium"] > D["kept"][288], "empty at 94, doubled by 90"
assert D["open"][120] < 0.5 and D["cashed"][n] > 3 * D["died"][n], "fewer than half are left, many more cash in"
assert all(abs(abs(v) - 0.05) < 0.005 for v in M["deaths"]), "deaths move the result by about 5%"
for k in ("cashing", "fund"):
    assert all(3 < f_(M[k]) / f_(M["deaths"]) < 4.5 for f_ in (max, min)), f"{k} matters three or four times as much"
assert max(M, key=lambda k: max(M[k]) - min(M[k])) == "taking", "what is taken out matters most"
paid = T["withdrawals"] + T["claims_surrender"] + T["claims_death"]
earned = T["tax_provisions"] / tax
left = D["premium"] + earned - T["tax_provisions"] - T["further_costs"] - T["amc_charges"]
assert abs(paid - T["death_strain"] - left) < 1e-6, "the units pay for everything but the strain"
out = json.dumps(D, default=float)
Path("data.json").write_text(out, encoding="utf-8")
print(len(out), "bytes; a year's return", [f"{v:.3%}" for v in D["rates"]])
print({k: [f"{v:+.1%}" for v in vs] for k, vs in M.items()})
