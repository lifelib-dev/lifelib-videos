"""Runs Medical_JP_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/Medical_JP_S

The model runs in a temporary copy. The scene "What if?" needs two more runs, with the number of people in hospital in
incidence_table.csv a tenth and a fifth higher, and they are made by changing that file of the copy. Everything else is
the shipped input. The assertions at the end hold what the narration says to the model's figures."""

import json, os, shutil, sys, tempfile
import modelx as mx
import pandas as pd

src = sys.argv[1].rstrip("/")
lib = os.path.dirname(os.path.abspath(src))
KINDS = ("HOSP", "SURGERY", "ADVANCED")


def copy(more=1.0):
    """a copy of the model and its input files, with `more` times as many people in hospital"""
    tmp = tempfile.mkdtemp()
    shutil.copytree(src, tmp + "/Medical_JP_S", ignore=shutil.ignore_patterns("__pycache__"))
    for f in os.listdir(lib):
        if f.endswith(".csv") and not f.endswith("_sec.csv"):
            shutil.copy(os.path.join(lib, f), tmp)
    if more != 1:
        t = pd.read_csv(tmp + "/incidence_table.csv")
        t["juryoritsu_per_100k"] *= more
        t.to_csv(tmp + "/incidence_table.csv", index=False)
    return tmp


def totals(p):
    """where the premiums of one policy go, over its whole life"""
    r = range(p.proj_len())
    return dict(
        prem=sum(p.premiums(t) for t in r),
        ben=sum(p.claims(t, k) for t in r for k in KINDS),
        cost=sum(p.commissions(t) + p.expenses(t) + p.claim_expenses(t) for t in r),
        net=sum(p.net_cf(t) for t in r),
    )


tmp = copy()
m = mx.read_model(tmp + "/Medical_JP_S")
P = m.Projection
p = P[1]  # the policy on screen: a man of 40, 5,000 yen a day
n = p.proj_len()
D = dict(cells=len(P.cells), n=n, daily=p.daily_amount(), limit=p.limit_per_hosp(), life=p.limit_agg())
for key, f in dict(
    age=p.age,
    pif=p.pols_if,
    dead=p.pols_death,
    lapsed=p.pols_lapse,
    prem=p.premiums,
    comm=p.commissions,
    exp=p.expenses,
    clexp=p.claim_expenses,
    net=p.net_cf,
    hosp=lambda t: p.claims(t, "HOSP"),
    surg=lambda t: p.claims(t, "SURGERY"),
    adv=lambda t: p.claims(t, "ADVANCED"),
    inc=p.inc_rate,  # stays a year
    incm=p.inc_rate_mth,  # and a month
    raw=p.d_raw,  # the average stay, and the days of it that are paid
    paid=p.d_pay,
).items():
    D[key] = [f(t) for t in range(n)]
D["sick"] = [p.agg_days_dis(t) for t in range(n + 1)]  # the lifetime ledgers: days of illness, and of accidents,
D["hurt"] = [p.agg_days_acc(t) for t in range(n + 1)]  # paid before month t for a policy that is still in force
los = m.Data.los_table()
D["los"] = {
    str(b): [(int(d), float(q)) for d, q in los.loc[b]["prob"].items()] for b in (35, 65)
}  # the five lengths of a stay, under and over 65
i = m.Data.incidence_table().loc[40]
D["survey"] = dict(beds=int(i["juryoritsu_per_100k"]), days=float(i["alos_days"]))
D["surg_pp"] = p.surg_mult_ih() * D["daily"], p.surg_mult_op() * D["daily"]
D["surg_per_stay"] = P.surg_ih_per_hosp, P.surg_op_per_hosp
D["stays"] = [a * b for a, b in zip(D["pif"], D["incm"])]  # the hospital stays of a month, for one policy sold
D["ben"] = [a + b + e for a, b, e in zip(D["hosp"], D["surg"], D["adv"])]
D["cost"] = [a + b + e for a, b, e in zip(D["comm"], D["exp"], D["clexp"])]
D["year"] = {k: [sum(D[k][t : t + 12]) for t in range(0, n, 12)] for k in ("prem", "ben", "cost", "net")}
D["need"] = [
    D["ben"][t] / D["pif"][t] * 12 for t in range(0, n, 12)
]  # by age: the average benefits of a year, for a policy in force
D["mp"] = m.Data.model_point_table().reset_index().astype(object).where(lambda x: x.notna(), None).values.tolist()
D["files"] = sorted(
    getattr(m.Data, r)
    for r in ("model_point_file", "mort_table_file", "lapse_table_file", "incidence_table_file", "los_table_file")
)
D["more"] = [totals(p)]
CHECKS = [getattr(p, c)() for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]
m.close()
shutil.rmtree(tmp)
for more in (1.1, 1.2):
    tmp = copy(more)
    m = mx.read_model(tmp + "/Medical_JP_S")
    D["more"].append(totals(m.Projection[1]))
    m.close()
    shutil.rmtree(tmp)

near = lambda a, b, d: abs(a - b) <= d
Y, pif = D["year"], D["pif"]
days = [s * d for s, d in zip(D["stays"], D["paid"])]
at = lambda age: (age - 40) * 12
assert CHECKS and all(CHECKS)
assert (D["daily"], D["limit"], D["life"], D["surg_pp"]) == (5000, 60, 1095, (100000, 25000))
assert D["prem"][0] == 2100 and len(D["files"]) == 5 and n == 924 and D["age"][-1] == 116
assert near(D["need"][0], 5000, 500) and near(D["need"][50], 100000, 1000)  # at 40 and at 90
assert D["survey"] == dict(beds=258, days=20.2) and near(D["inc"][0] * 100, 4.7, 0.05)
assert near(D["inc"][0], 258 / 100000 * 365 / 20.2, 1e-12) and near(365 / 20.2, 18, 0.1)
assert near(D["raw"][0], 20, 0.5) and near(D["paid"][0], 15, 0.5)
assert D["comm"][0] == 1.5 * 12 * D["prem"][0] and D["exp"][0] == 20250
assert near(D["hosp"][0], 295, 0.5) and near(D["surg"][0], 150, 1) and near(pif[1], 0.99, 0.005)
assert near(D["hosp"][0], D["incm"][0] * D["paid"][0] * D["daily"], 1e-9)
assert near(D["sick"][n] / D["life"], 0.5, 0.01) and max(D["sick"]) == D["sick"][n]
assert all(near(pif[t] - D["dead"][t] - D["lapsed"][t], pif[t + 1], 1e-12) for t in range(n - 1))
assert near(sum(D["lapsed"]), 0.8, 0.005) and near(sum(D["dead"]), 0.2, 0.005) and 1.8 < sum(D["stays"]) < 1.9
assert sum(days[at(65) :]) > 0.5 * sum(days) and near(pif[at(65)], 0.28, 0.005)
assert Y["net"][0] < 0 and all(v > 0 for v in Y["net"][1:30]) and all(v < 0 for v in Y["net"][30:])
assert all((b > q) == (i >= 35) for i, (b, q) in enumerate(zip(Y["ben"], Y["prem"])))  # from 75
assert near(D["more"][1]["net"] / D["more"][0]["net"], 0.5, 0.05) and near(D["more"][2]["net"], 0, 2000)
assert all(near(x["prem"] - x["ben"] - x["cost"], x["net"], 1e-6) for x in D["more"])
json.dump(D, open("data.json", "w"), default=lambda o: o.item() if hasattr(o, "item") else str(o))
