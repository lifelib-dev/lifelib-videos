"""Runs KLV_DE_S and writes data.json, the model figures that the video shows.
Usage: python data.py PATH_TO/KLV_DE_S

The policy on screen is model point 1. Point 11, the same policy without premiums after year 10, runs as shipped too. The
last comparison needs point 1 at lower declared rates: delib ships those rates (the scenarios "low" and "nil"), but not
for this policy, so they are switched on for it in a temporary copy of the model. delib does not discount: the two yearly
returns, on the owner's premiums and on the insurer's cash flows, are worked out in this script.

The script stops if a figure that the narrator says, or one typed into scenes.py, no longer matches the model: then
edit lines.json or scenes.py too.
"""

import json, os, shutil, sys, tempfile
from pathlib import Path

import modelx as mx
import pandas as pd

src = Path(sys.argv[1]).resolve()
m = mx.read_model(src)
P = m.Projection
p = P[1]
N, Y, K = p.proj_len(), p.policy_term(), 11  # months and years in all; the policy year worked through, counted from 0
CHECKS = [c for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]
points = m.Data.model_point_table()
assert all(P[i].cells[c]() for i in points.index for c in CHECKS), "a check of the model fails"


def root(f, lo=-0.5, hi=0.5):
    """where f, which falls as the rate rises, is zero"""
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return mid


def on_premiums(q):
    """the yearly return at which the owner's premiums grow to the amount paid at the end"""
    end = q.benefit_maturity_pp(N - 1)
    return root(lambda i: end - sum(q.prem_paid_pp(k) * (1 + i) ** (Y - k) for k in range(Y)))


def to_earn(q):
    """The yearly return at which the insurer's cash flows come out even: premiums, commission and expenses at the
    start of a month, claims and their expenses at its end."""
    start = [q.premiums(t) - q.commissions(t) - q.expenses(t) + q.claim_expenses(t) for t in range(N)]
    end = [q.claims(t) + q.claim_expenses(t) for t in range(N)]
    value = lambda i: sum(
        s * (1 + i) ** (-t / 12) - e * (1 + i) ** (-(t + 1) / 12) for t, (s, e) in enumerate(zip(start, end))
    )
    return root(lambda i: -value(i))


# ---------- the policy: every list of years counts from its start ----------
years, months = range(Y + 1), range(N)
D = dict(n=N, years=Y, sum=p.sum_assured(), prem=p.prem_gross_pp(), cost=p.alpha_cost())
D["res"] = [p.res_pp(k) for k in years]  # the savings, and as the law counts them for an owner who leaves
D["law"] = [p.res_min_pp(k) for k in years]
D["second"] = [p.av_sur_pp(k) for k in years]  # the second account, and the bonus kept for the end
D["bonus"] = [p.term_bonus_pp(k) for k in years]
D["leave"] = [0.0] + [p.surr_value_pp(12 * k - 1) for k in range(1, Y)]  # what leaving pays on an anniversary
D["deduct"] = [p.storno_rate(k) for k in range(Y)]
D["end"] = p.benefit_maturity_pp(N - 1)

# ---------- one anniversary, step by step ----------
half = p.res_pp_at(K, "AFT_PREM") * (1 + p.rechnungszins())
D["year"] = dict(
    open=p.res_pp(K),
    prem=p.prem_zill_pp(),
    interest=p.res_pp_at(K, "AFT_PREM") * p.rechnungszins(),
    risk=half - p.res_pp(K + 1),
    close=p.res_pp(K + 1),
    surplus=p.surplus_credit_pp(K),
    second=[p.av_sur_pp(K), p.av_sur_pp(K) * p.ans_rate(K), p.av_sur_pp(K + 1)],
    law=p.res_guar_pp(K),
    deduct=p.res_guar_pp(K) * p.storno_rate(K),
    leave=p.surr_value_pp(12 * K + 11),
    q=p.mort_rate_at_age(p.age_y(K)),
)

# ---------- the cash flows of one policy sold, month by month ----------
CF = dict(
    pif="pols_if",
    dead="pols_death",
    left="pols_lapse",
    prem="premiums",
    comm="commissions",
    exp="expenses",
    net="net_cf",
)
CF = {k: [p.cells[c](t) for t in months] for k, c in CF.items()}
CF |= {k: [p.claims(t, c) for t in months] for k, c in dict(death="DEATH", surr="LAPSE", mat="MATURITY").items()}
D["cf"] = CF | dict(value=[p.surr_value_pp(t) for t in months])
D["stay"] = p.pols_maturity(N - 1)
paid = lambda t: D["prem"] * (t // 12 + 1)  # the premiums paid by month t
D["loss"] = sum(CF["left"][t] for t in months if p.surr_value_pp(t) < paid(t))

# ---------- the same policy when the premiums stop after ten years ----------
s = P[11]
D["stop"] = dict(
    after=s.bfz_year(),
    sum=s.bfz_si_pp(),
    end=s.benefit_maturity_pp(N - 1),
    extra=[s.av_sur_pp(k) + s.term_bonus_pp(k) for k in years],
)

# ---------- point 1 at the three declared rates that delib ships ----------
with tempfile.TemporaryDirectory() as tmp:
    shutil.copytree(src, Path(tmp) / src.name)
    for f in src.parent.glob("*.csv"):
        shutil.copy(f, tmp)
    t = pd.read_csv(Path(tmp) / "model_point_table.csv")
    one = t[t["point_id"] == 1]
    more = [one.assign(point_id=101, scenario_id="low"), one.assign(point_id=102, scenario_id="nil")]
    pd.concat([t, *more]).to_csv(Path(tmp) / "model_point_table.csv", index=False)
    X = mx.read_model(Path(tmp) / src.name, name="added").Projection
    D["rates"] = [
        dict(
            declared=q.decl_rate(0),
            end=q.benefit_maturity_pp(N - 1),
            owner=on_premiums(q),
            insurer=to_earn(q),
        )
        for q in (X[1], X[101], X[102])
    ]
    assert all(X[i].cells[c]() for i in (1, 101, 102) for c in CHECKS), "a check of an added run fails"
    assert all(X[i].decl_rate(k) == X[i].decl_rate(0) for i in (1, 101, 102) for k in range(Y)), (
        "the same rate every year"
    )

# ---------- what the narration says and what scenes.py has typed in must still be the model's ----------
Q, R, C = D["year"], D["rates"], D["cf"]
# what leaving pays, in % of the premiums paid
back = [0] + [100 * D["leave"][k] / (D["prem"] * k) for k in range(1, Y)]
kilo = lambda v: v / 1000
SAID = {
    "a man of thirty-seven": (p.issue_age(), 37),
    "twenty-five years": (Y, 25),
    "fifty thousand euros guaranteed": (D["sum"], 50000),
    "before sixty-two": (p.issue_age() + Y, 62),
    "two thousand and four euros a year": (D["prem"], 2004),
    "which adds up to fifty thousand": (kilo(D["prem"] * Y), 50),
    "one percent a year promised": (1000 * p.rechnungszins(), 10),
    "two point seven percent declared": (1000 * p.decl_rate(0), 27),
    "the most the rules allow is one percent": (1000 * p.hrz_max(), 10),
    "one point seven on top": (1000 * p.zins_ueberschuss_rate(0), 17),
    "1,253 euros": (D["cost"], 1253),
    "a deduction of ten percent at first": (100 * D["deduct"][0], 10),
    "709 euros after one year": (D["leave"][1], 709),
    "more than he paid in after thirteen years": ([v > 100 for v in back].index(True), 13),
    "paid-up after ten years": (D["stop"]["after"], 10),
    "21,400 euros": (D["stop"]["sum"] / 100, 214),
    "seven input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 7),
    "the twelfth anniversary": (K + 1, 12),
    "his savings opened at 19,700": (Q["open"] / 100, 197),
    "that makes 21,700": (Q["close"] / 100, 217),
    "369 euros of surplus": (Q["surplus"], 369),
    "he'd get 23,755": (Q["leave"], 23755),
    "300 months": (N, 300),
    "441 are paid out": (1000 * D["stay"], 441),
    "516 are given up": (1000 * sum(C["left"]), 516),
    "43 end in a death claim": (1000 - 441 - 516, 43),
    "four out of five for less": (10 * D["loss"] / sum(C["left"]), 8),
    "33 thousand of premiums": (kilo(sum(C["prem"])), 33),
    "almost 29 thousand in one month": (kilo(C["mat"][-1]), 29),
    "to earn about two and a half percent": (1000 * R[0]["insurer"], 25),
    "65 thousand at 2.7%": (kilo(R[0]["end"]), 65),
    "two percent a year on his premiums": (1000 * R[0]["owner"], 20),
    "at one point two": (1000 * R[1]["declared"], 12),
    "52 thousand": (kilo(R[1]["end"]), 52),
    "at zero": (R[2]["declared"], 0),
    "only the guarantee": (R[2]["end"], 50000),
    "just half a percent": (1000 * R[2]["insurer"], 5),
}
SHOWN = {  # typed into scenes.py
    "1% of 10,000 euros guaranteed": (10000 * p.rechnungszins(), 100),
    "1.7% of them surplus": (10000 * p.zins_ueberschuss_rate(0), 170),
    "the second account earns 2.7% too": (1000 * p.ans_rate(K), 27),
    "selling costs of 2.5% of the premiums": (1000 * p.alpha_rate(), 25),
    "spread over five years": (D["cost"] / (p.res_min_pp(1) - p.res_net_pp(1) + D["cost"]), 5),
    "the smallest paid-up amount": (p.bfz_min_si, 2500),
    "the age in year 12": (p.age_y(K), 48),
    "a cost of cover of 0.26%": (10000 * Q["q"], 26),
    "65,228 euros at 62": (D["end"], 65228),
    "14 policies": (len(points), 14),
}
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
assert [round(1000 * r) for r in D["deduct"][: Y - 1]] == [100] * 5 + [75] * 5 + [50] * 5 + [25] * 9, "the deductions"
assert p.lapse_rate(12 * K) > 2 * max(p.lapse_rate(12 * K - 1), p.lapse_rate(12 * K + 12)), (
    "more owners leave in year 12"
)
rule = m.Data.deckrv_table()["hoechstrechnungszins"]
for a, b, r in (
    (1994, 2000, 4),
    (2001, 2003, 3.25),
    (2004, 2006, 2.75),
    (2007, 2011, 2.25),
    (2012, 2014, 1.75),
    (2015, 2016, 1.25),
    (2017, 2021, 0.9),
    (2022, 2024, 0.25),
    (2025, 2027, 1),
):
    assert all(abs(100 * rule[y] - r) < 1e-9 for y in range(a, b + 1)), f"the highest guaranteed rate from {a} to {b}"
for i, v in {1: {}, 2: dict(prem_term=1), 9: dict(surplus_use="beitragsverrechnung"), 11: dict(bfz_year=10)}.items():
    v = dict(sex="M", issue_age=37, sum_assured=50000, policy_term=25) | v
    assert all(points.loc[i, c] == x for c, x in v.items()), f"what scenes.py says of model point {i}"
assert (points.loc[10, ["issue_year", "policy_term", "rechnungszins"]] == [2012, 30, 0.0175]).all(), "model point 10"
assert abs(1000 * sum(C["dead"]) - 43) < 1, "the three numbers of a thousand policies are rounded so that they add up"
assert D["end"] == R[0]["end"] == D["sum"] + D["second"][Y] + D["bonus"][Y], "the end: the guarantee and the surplus"
assert back[10] < 100 and min(back[13:]) > 100, "less than he paid in after ten years, and more from thirteen"
assert abs(Q["open"] + Q["prem"] + Q["interest"] - Q["risk"] - Q["close"]) < 1e-6, "the year adds up"
assert abs(Q["risk"] - Q["q"] * (D["sum"] - Q["close"])) < 1e-6, "the cost of the cover"
assert abs(Q["law"] - Q["deduct"] + Q["second"][2] - Q["leave"]) < 1e-6, "what leaving pays adds up"
assert abs(sum(Q["second"][:2]) + Q["surplus"] - Q["second"][2]) < 1e-6, "the second account adds up"
assert len(set(C["value"][12 * K : 12 * K + 11])) == 1, "the values stand still between two anniversaries"
json.dump(D, open("data.json", "w"), default=float)
print(os.path.getsize("data.json"), "bytes;", {k: round(v) for k, v in Q.items() if not isinstance(v, list)})
print([{k: round(v, 4) for k, v in r.items()} for r in R], "loss", 1000 * D["loss"])
print("back", [round(v, 1) for v in back])
