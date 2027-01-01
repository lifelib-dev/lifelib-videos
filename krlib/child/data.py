"""Runs Child_KR_S and writes data.json, the model figures that the video shows. Usage: python data.py PATH_TO/Child_KR_S

The policy is model point 1 as shipped: bought five months before birth, covered until the contract turns 100.
krlib stops at the cash flows. The interest of the last scene is added here, to the model's net cash flow.

The script stops if a figure that the narrator says, or that is typed into scenes.py, no longer matches the model."""

import json, sys
from pathlib import Path

import modelx as mx

m = mx.read_model(Path(sys.argv[1]).resolve())
p = m.Projection[1]
checks = [c for c in p.cells if c.startswith("check_") and not c.endswith("_resid")]
assert len(checks) == 13 and all(p.cells[c]() for c in checks)
n = p.proj_len() - 1  # the months of cover; the row after them carries no cash flow
cf, pol, val = p.result_cf(), p.result_pols(), p.result_val()
KINDS = [c for c in cf if c not in ("pols_if", "premiums", "net_cf")]
paid = cf[KINDS].sum(axis=1)  # everything that goes out
B = p.birth_month()
by_year = lambda s: [float(s.iloc[i : i + 12].sum()) for i in range(0, n, 12)]
sums = lambda *names: cf[list(names)].sum(axis=1)

D = dict(
    n=n,
    birth=B,
    pays=p.prem_period_mths(),
    parent=p.payer_age(),
    prem=[p.premium_mth_pp(0), p.premium_mth_pp(p.foetal_prem_end() + 1)],
    prem_early=p.foetal_prem_end() + 1,  # the months at the first premium
    sums={k: p.sum_assured(k) for k in ("disability", "disease_disab", "cancer", "minor_cancer", "cerebral", "cardiac")}
    | {k: p.sum_assured(k) for k in ("surgery", "fracture", "burn", "liability", "neonatal")},
    daily=p.hosp_daily(),
    files=len(list(Path(sys.argv[1]).resolve().parent.glob("*_table.csv"))),
)

# the chance of each event, by the child's age: the two kinds of hospital stay are days a year
rate = lambda cause: [p.inc_rate_at(x, cause) for x in range(101)]
D["rates"] = dict(
    hospital=[a + b for a, b in zip(rate("hosp_acc"), rate("hosp_dis"))], fracture=rate("fracture"), cancer=rate("cancer")
)

# what stays in the policy, in years
D["value"] = dict(
    paid=[float(val["cum_prem_pp"].iloc[12 * y]) for y in range(101)],
    cv=[float(val["cv_pp"].iloc[12 * y]) for y in range(101)],
    av=[float(val["av_pp"].iloc[12 * y]) for y in range(101)],
)
D["value"]["even"] = next(t for t in range(1, n) if val["cv_pp"].iloc[t] > val["cum_prem_pp"].iloc[t]) / 12
D["value"]["charge_years"] = next(t for t in range(1, n) if val["surr_chg_pp"].iloc[t] <= 0) / 12

# the month of the birth, one amount for each step
row = cf.loc[B]
D["month"] = {k: float(row[k]) for k in cf} | dict(
    pay=float(pol["pols_pay"][B]),
    rest=float(row[["claims_" + k for k in ("disability", "diagnosis", "surgery", "event", "liability")]].sum()),
    left=float(row[["claims_death", "claims_lapse"]].sum()),
    cost=float(row[["claim_expenses", "expenses", "commissions"]].sum()),
    out=float(paid[B]),
    dead=float(pol["pols_death"][B]),
    lapse=float(pol["pols_lapse"][B]),
    waived=float(pol["pols_if"][B] - pol["pols_pay"][B]),
    next=float(pol["pols_if"][B + 1]),
    days=D["rates"]["hospital"][0],
)
D["table"] = [  # the rows that run through the scene after it
    [float(v) for v in (cf["premiums"][t], paid[t], cf["net_cf"][t], cf["pols_if"][t])] for t in range(n)
]

# a thousand policies: how each ends, and in which year
ends = {
    "void": [1000 * v for v in by_year(pol["pols_void"])],
    "lapse": [1000 * v for v in by_year(pol["pols_lapse"])],
    "death": [1000 * v for v in by_year(pol["pols_death"])],
}
D["ends"] = ends
D["reach"] = 1000 * float(pol["pols_if"][n])
D["left"] = [1000 * float(pol["pols_if"][12 * y]) for y in range(101)]
whole = {}
for k, v in ends.items():  # whole policies, whose running count follows the expected one
    run, done, whole[k] = 0.0, 0, []
    for x in v:
        run += x
        whole[k].append(round(run) - done)
        done = round(run)
D["whole"] = whole
D["whole_reach"] = 1000 - sum(map(sum, whole.values()))

# the insurer's cash flows, by year
D["flow"] = dict(
    prem=by_year(cf["premiums"]),
    hospital=by_year(cf["claims_hospital"]),
    hurt=by_year(sums("claims_disability", "claims_event", "claims_liability")),
    ill=by_year(sums("claims_diagnosis", "claims_surgery")),
    newborn=by_year(cf["claims_neonatal"]),
    saved=by_year(sums("claims_death", "claims_lapse", "claims_void")),
    cost=by_year(sums("claim_expenses", "expenses", "commissions")),
    net=by_year(cf["net_cf"]),
)
D["total"] = {k: sum(v) for k, v in D["flow"].items()} | dict(out=float(paid.sum()))
benefit = by_year(cf[[c for c in KINDS if c.startswith("claims_")]].sum(axis=1))
D["late"] = sum(benefit[60:]) / sum(benefit)


# the money set aside, if it earns interest: in by the start of a month, a month's interest on it after that
def fund(i):
    f, path = 0.0, []
    for t in range(n):
        f = f * (1 + i) ** (1 / 12) + float(cf["net_cf"][t])
        path.append(f)
    return path


def gone(i):
    """the years until the money runs out; the first two have a debt, from the cost of the sale"""
    path = fund(i)
    return next(t / 12 for t in range(24, n) if path[t] < 0)


lo, hi = 0.0, 0.1
for _ in range(60):  # the rate at which the money lasts exactly
    mid = (lo + hi) / 2
    lo, hi = (lo, mid) if fund(mid)[-1] > 0 else (mid, hi)
D["even_rate"] = hi
D["fund"] = {f"{i:g}": dict(path=fund(i)[11::12], gone=gone(i)) for i in (0, 0.01, 0.02, 0.03)}
D["fund"]["even"] = dict(path=fund(hi)[11::12], gone=n / 12)
D["price_rate"] = m.Projection.prem_int_rate

# what the narrator says, and what is typed into scenes.py
near = lambda x, y, d: abs(x - y) <= d
S, M, R, T = D["sums"], D["month"], D["rates"], D["total"]
assert p.foetal() and B == 5 and D["prem"] == [31000, 28000] and D["prem_early"] == 17
assert D["daily"] == 40000 and S["fracture"] == 400000 and S["cancer"] == 10e6 and S["disability"] == 100e6
assert S["liability"] == 100e6 and S["disease_disab"] == S["cerebral"] == S["cardiac"] == S["neonatal"] == 10e6
assert S["surgery"] == 5e6 and S["burn"] == 200000
assert n == 1200 and D["pays"] == 240 and D["files"] == 7 and D["parent"] == 33
assert near(D["value"]["even"], 29.4, 0.05) and D["value"]["cv"][100] < 1 and D["value"]["charge_years"] <= 7
assert D["value"]["cv"][30] > D["value"]["paid"][30] + 3000 * 17  # with the newborn cover's premiums as well
assert all(p.cv_pp(t) <= p.av_pp(t) + 1e-6 for t in range(0, n, 12))
assert [p.age_man(t) for t in (B - 1, B, n - 1)] == [-1, 0, 99] and p.age(n) == 100
assert R["fracture"][10] == max(R["fracture"][:70]) and min(R["fracture"][10:]) == R["fracture"][40]
assert near(R["hospital"][0], 2.5, 0.01) and near(R["hospital"][10], 0.5, 0.05) and near(R["hospital"][80], 11, 0.15)
assert near(R["cancer"][80] / R["cancer"][10], 240, 1e-6)
assert near(M["claims_neonatal"], 51000, 100) and near(M["claims_hospital"], 7500, 50) and near(M["rest"], 1100, 20)
assert near(M["out"] / M["premiums"], 2, 0.05) and M["claims_void"] == 0
assert all(cf["net_cf"][t] > 0 for t in range(1, 240) if t != B)
assert round(sum(ends["void"])) == 5 and round(sum(ends["lapse"])) == 510 and round(sum(ends["death"])) == 469
assert near(sum(ends["lapse"][:5]), 150, 1) and sum(ends["death"][80:]) > 0.6 * 469 and round(D["reach"]) == 16
assert [sum(v) for v in whole.values()] == [5, 510, 469] and D["whole_reach"] == 16
assert near(T["prem"], 5.5e6, 5e4) and sum(D["flow"]["prem"][20:]) == 0 and near(T["out"], 18.5e6, 5e4)
assert near(T["saved"] / T["out"], 1 / 3, 0.02) and 0.25 < T["hospital"] / T["out"] < 0.3 and near(D["late"], 2 / 3, 0.01)
assert near(T["prem"] - T["out"], T["net"], 1e-3)
assert [round(D["fund"][k]["gone"]) for k in ("0", "0.01", "0.02", "0.03")] == [52, 59, 69, 89]
assert near(D["even_rate"], 0.0308, 0.0001) and D["price_rate"] == 0.0275

json.dump(D, open("data.json", "w"), default=float)
print(f"wrote data.json: {n} months, break-even at {D['even_rate']:.4%}")
