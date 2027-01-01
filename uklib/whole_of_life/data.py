"""Runs WOL_UK_S and writes data.json, the model figures that the video shows. Usage: python data.py PATH_TO/WOL_UK_S

The plan on screen is model point 1, the plan that keeps part of its cover is point 3, and the underwritten policy is
point 5, all as shipped. The plan that nobody lets lapse is not a run that uklib ships: it is point 1 in a temporary
copy of the model whose lapse_table.csv holds zeros.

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
CELLS = dict(
    pif="pols_if",
    dead="pols_death",
    lapsed="pols_lapse",
    prem="premiums",
    exp="expenses",
    comm="commissions",
    claim="claims",
    net="net_cf",
)


def run(p, keys=tuple(CELLS)):
    """one value for each policy month t, expected for one policy sold"""
    assert p.check_pols_roll_fwd() and p.check_truncation(), "a check of the model fails"
    return {k: [p.cells[CELLS[k]](t) for t in range(p.proj_len())] for k in keys}


def year(v):
    return [sum(v[t : t + 12]) for t in range(0, len(v), 12)]


plan, keep, under = P[1], P[3], P[5]
n, sa, prem, acc = plan.proj_len(), plan.sum_assured(), plan.premium_mth(), P.acc_share
D = dict(n=n, sa=sa, premium=prem, age=plan.age_at_entry(), stop=plan.cessation_mths(), first=plan.moratorium_mths())
D["tip"] = plan.crossover_mth()
D["acc"] = acc
D["plan"] = run(plan)
D["plan"]["paid"] = [plan.prem_cum_pp(t) for t in range(n)]  # the premiums one policy has paid by the end of month t
# what a death costs, for the first two years: of an illness, in an accident, and on average
D["ben"] = {k: [plan.benefit_pp(t, k) for t in range(24)] for k in ("NON_ACC", "ACC", "DEATH")}
D["qm"], D["wm"] = plan.mort_rate_mth(11), plan.lapse_rate_mth(11)
D["keep"] = run(keep, ("net",))["net"]
D["under"] = run(under, ("pif", "prem", "exp", "comm", "claim", "net"))

with tempfile.TemporaryDirectory() as tmp:
    shutil.copytree(src, Path(tmp) / src.name)
    for f in src.parent.glob("*.csv"):
        shutil.copy(f, tmp)
    table = pd.read_csv(Path(tmp) / "lapse_table.csv")
    table["lapse_rate"] = 0.0
    table.to_csv(Path(tmp) / "lapse_table.csv", index=False)
    none = mx.read_model(Path(tmp) / src.name, name="no_lapses").Projection[1]
    D["none"] = run(none, ("net",))["net"]
    assert sum(none.pols_lapse(t) for t in range(n)) == 0

mp = m.Data.model_point_table()
D["mp"] = {
    str(i): {k: (v.item() if hasattr(v, "item") else v) for k, v in mp.loc[i].items() if k != "policy_id"}
    for i in mp.index
}
rate = lambda p: 12 * p.premium_mth() / (p.sum_assured() / 1000)  # a year, for each 1,000 pounds of cover
D["rate"] = dict(plan=rate(plan), under=rate(under))
lapse = m.Data.lapse_table()["lapse_rate"]
D["lapse_rates"] = {c: [float(v) for v in lapse.loc[c]] for c in ("O50", "UW")}

A, U = D["plan"], D["under"]
for d in (A, U):
    d["year"] = {k: year(d[k]) for k in ("prem", "claim", "exp", "comm", "net")}
T = {k: sum(A[k]) for k in ("prem", "claim", "exp", "comm", "net", "lapsed", "dead")}
V = {k: sum(U[k]) for k in ("prem", "claim", "exp", "comm", "net")}
# when the average pound of premium comes in, at the start of its month, and of claims goes out, at the end, in years
U["when"] = dict(
    prem=sum(t * v for t, v in enumerate(U["prem"])) / V["prem"] / 12,
    claim=sum((t + 1) * v for t, v in enumerate(U["claim"])) / V["claim"] / 12,
)


def present(i):
    """the underwritten policy's cash flows at interest i: premiums and costs at the start of a month, claims at the end"""
    v = (1 + i) ** (-1 / 12)
    return sum(
        (p - e - c) * v**t - d * v ** (t + 1)
        for t, (p, e, c, d) in enumerate(zip(*(U[k] for k in ("prem", "exp", "comm", "claim"))))
    )


lo, hi = 0.0, 0.1
for _ in range(50):
    lo, hi = ((lo + hi) / 2, hi) if present((lo + hi) / 2) < 0 else (lo, (lo + hi) / 2)
U["even"] = lo  # the interest at which the premiums just pay for the claims and the costs

dead = lambda a, b: 1000 * sum(A["dead"][a:b])
yn = A["year"]["net"]
SAID = {
    "seventy-two pounds a year for a thousand": (D["rate"]["plan"], 72),
    "against eight": (D["rate"]["under"], 8),
    "a woman of seventy": (D["age"], 70),
    "thirty pounds a month": (prem, 30),
    "five thousand": (sa, 5000),
    "premiums stop at ninety": (D["age"] + D["stop"] / 12, 90),
    "twelve months": (D["first"], 12),
    "thirteen years and eleven months": (D["tip"] + 1, 13 * 12 + 11),
    "three input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 3),
    "three in a hundred are accidents": (100 * acc, 3),
    "three hundred and sixty back": (D["ben"]["NON_ACC"][11], 360),
    "499 on average": (D["ben"]["DEATH"][11], 499),
    "ninety-one pence": (100 * A["claim"][11], 91),
    "ten pounds": (A["claim"][12], 10),
    "eleven times": (A["claim"][12] / A["claim"][11], 11),
    "six hundred months": (n, 600),
    "up to age 120": (D["age"] + n / 12, 120),
    "430 lapse": (1000 * T["lapsed"], 430),
    "23 die in the first year": (dead(0, 12), 23),
    "320 die later, before the tipping point": (dead(12, D["tip"]), 320),
    "227 die after it": (dead(D["tip"], n), 227),
    "ten years with more coming in": (sum(v > 0 for v in yn), 10),
    "almost four hundred pounds a plan": ((T["net"] - sum(D["keep"])) / 10, 38),
    "more than nine hundred": ((T["net"] - sum(D["none"])) / 10, 92),
    "a man of forty": (under.age_at_entry(), 40),
    "101 pounds a month": (under.premium_mth(), 101),
    "150 thousand pounds of cover": (under.sum_assured(), 150_000),
    "premiums after nineteen years": (U["when"]["prem"], 19),
    "claims after forty": (U["when"]["claim"], 40),
    "almost twice": (100 * (V["claim"] + V["exp"] + V["comm"]) / V["prem"], 195),
}
SHOWN = {
    "8.10 a year": (100 * D["rate"]["under"], 810),
    "7,200 paid in all": (A["paid"][-1], 7200),
    "the 120% on population rates": (100 * plan.mort_loading(), 120),
    "the 100% on assured-lives rates": (100 * under.mort_loading(), 100),
    "0.20% die in the month": (1e4 * D["qm"], 20),
    "0.69% lapse in the month": (1e4 * D["wm"], 69),
    "30 a year to run a plan": (plan.expense_maint_pp(), 30),
    "commission of 25%": (100 * P.comm_init_rate, 25),
    "-41 as shipped": (T["net"], -41),
    "-418 if the cover is kept": (sum(D["keep"]), -418),
    "-958 without lapses": (sum(D["none"]), -958),
    "3.6% to break even": (1000 * U["even"], 36),
}  # typed into scenes.py
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
assert all(v > 0 for v in yn[:10]) and all(v <= 0 for v in yn[10:]), "more comes in for ten years, and then goes out"
assert all(v == 0 for v in A["prem"][D["stop"] :] + A["lapsed"][D["stop"] :]), "premiums and lapses stop at ninety"
assert all(100 < v < 130 for v in A["year"]["claim"][1:17]), "claims hold steady after the first year"
assert A["paid"][D["tip"]] > sa >= A["paid"][D["tip"] - 1], "the tipping point"
assert plan.cell() == keep.cell() == "O50" and under.cell() == "UW", "the two forms"
assert [D["lapse_rates"][c] for c in ("O50", "UW")] == [
    [0.08, 0.06, 0.04, 0.04, 0.04, 0.04],
    [0.06, 0.05, 0.03, 0.03, 0.03, 0.02],
], "the lapse rates"
json.dump(D, open("data.json", "w"))
print(os.path.getsize("data.json"), "bytes;", len(D["mp"]), "model points; breaks even at", f"{U['even']:.2%}")
