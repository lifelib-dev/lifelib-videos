"""Runs Term_UK_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/Term_UK_S

The model runs in a temporary copy, which gains four model points that uklib does not ship. Three are model points 1, 2
and 3 at the premium that just covers the claims and the costs, for the scene "How much is enough?". The fourth is model
point 2 with a loan at 8% in place of 6%, for the dashed line in "Decreasing cover".
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too."""

import json, os, shutil, sys, tempfile
import modelx as mx

src = sys.argv[1].rstrip("/")
lib = os.path.dirname(os.path.abspath(src))
tmp = tempfile.mkdtemp()
shutil.copytree(src, tmp + "/Term_UK_S", ignore=shutil.ignore_patterns("__pycache__"))
for f in os.listdir(lib):
    if f.endswith(".csv") and not f.endswith("_sec.csv"):
        shutil.copy(os.path.join(lib, f), tmp)
POINTS = tmp + "/model_point_table.csv"
rows = open(POINTS, encoding="utf-8").read().rstrip("\n").split("\n")
cols = rows[0].split(",")
shipped = len(rows) - 1


def run(added):
    """the model with some points added, given as {new id: (a shipped id, the columns to change)}"""
    new = []
    for i, (base, change) in added.items():
        row = dict(zip(cols, next(r for r in rows if r.startswith(f"{base},")).split(",")))
        new.append(",".join(str((row | {"point_id": i} | change)[k]) for k in cols))
    open(POINTS, "w", encoding="utf-8").write("\n".join(rows + new) + "\n")
    return mx.read_model(tmp + "/Term_UK_S")


SHAPES = {1: "level", 2: "decreasing", 3: "fib"}
total = lambda p, f: sum(p.cells[f](t) for t in range(p.proj_len()))

# the cash flow is a straight line in the premium, so two runs give the premium that brings it to zero, and a third
# run confirms it
m = run({200 + i: (i, {"premium_mth": 24.0}) for i in SHAPES})
enough = {}
for i in SHAPES:
    lo, hi = total(m.Projection[i], "net_cf"), total(m.Projection[200 + i], "net_cf")
    enough[i] = 12 - lo * 12 / (hi - lo)
m.close()
m = run({100 + i: (i, {"premium_mth": v}) for i, v in enough.items()} | {104: (2, {"sched_rate": 0.08})})
P = m.Projection
p, q, r = P[1], P[2], P[3]  # the three shapes: level, decreasing and family income benefit
N = p.proj_len()
assert [P[i].shape() for i in SHAPES] == list(SHAPES.values()), "the shapes of model points 1 to 3"
assert N == q.proj_len() == r.proj_len() and p.premium_mth_pp() == q.premium_mth_pp() == r.premium_mth_pp()
CHECKS = ("check_pols_roll_fwd", "check_fib_ledger")
assert all(getattr(P[i], c)() for c in CHECKS for i in range(1, shipped + 1)), "one of the model's own checks fails"

D = dict(
    cells=len(P.cells),
    n=N,
    sa=p.sum_assured(),
    income=r.fib_income(),
    premium=p.premium_mth_pp(),
    sched=q.sched_rate(),
)
# one value per policy month, for model point 1; the in-force, deaths and lapses are the same for 2 and 3
for key, f in dict(
    age="age",
    pif="pols_if",
    dead="pols_death",
    lapsed="pols_lapse",
    prem="premiums",
    claim="claims",
    cexp="claim_expenses",
    exp="expenses",
    comm="commissions",
    net="net_cf",
    qm="mort_rate_mth",
    wm="lapse_rate_mth",
).items():
    D[key] = [p.cells[f](t) for t in range(N)]
assert all(
    D[k] == [x.cells[f](t) for t in range(N)] for x in (q, r) for k, f in (("pif", "pols_if"), ("dead", "pols_death"))
)
D["over"] = p.pols_maturity(N - 1)  # still in force when the cover stops
D["claim2"], D["claim3"] = ([x.claims(t) for t in range(N)] for x in (q, r))
D["paying"] = [r.fib_cum(t) + r.pols_death(t) for t in range(N)]  # the incomes paid in month t
D["balance"] = [q.benefit_sched(k) for k in range(N + 1)]  # what decreasing cover pays after k months
D["loan8"] = [P[104].benefit_sched(k) for k in range(N + 1)]

KEYS = ("prem", "claim", "claim2", "claim3", "cexp", "exp", "comm", "net")
D["year"] = Y = {k: [sum(D[k][t : t + 12]) for t in range(0, N, 12)] for k in KEYS}
D["enough"] = []
for i in SHAPES:
    x = P[100 + i]
    assert abs(total(x, "net_cf")) < 1e-6, "the premium that is enough does not bring the cash flow to zero"
    D["enough"].append(
        dict(
            premium=enough[i],
            **{
                k: total(x, f)
                for k, f in dict(
                    prem="premiums", claim="claims", cexp="claim_expenses", exp="expenses", comm="commissions"
                ).items()
            },
        )
    )
D["lost"] = [total(P[i], "net_cf") for i in SHAPES]  # the whole cash flow at the premium that uklib uses
D["mp"] = json.loads(m.Data.model_point_table().loc[:shipped].to_json(orient="records"))
D["assume"] = {
    k: getattr(P, k) for k in ("expense_acq", "expense_maint", "expense_claim", "comm_init_rate", "rpi_rate")
}

B, E, A = D["balance"], [e["premium"] for e in D["enough"]], D["assume"]
SAID = {
    "a man of 35": (D["age"][0], 35),
    "covered for 25 years": (N / 12, 25),
    "pays 150,000": (D["sa"], 150_000),
    "one at 6%": (100 * D["sched"], 6),
    "135,000 after five years": (B[60] / 1000, 135),
    "86,000 after fifteen": (B[180] / 1000, 86),
    "nothing left at the end": (B[N], 0),
    "a thousand pounds a month": (D["income"], 1000),
    "three hundred payments": (N, 300),
    "a hundred and twenty at fifty": (N - D["age"].index(50), 120),
    "twelve pounds a month": (D["premium"], 12),
    "four input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 4),
    "eight sample policies": (shipped, 8),
    "150 to set up": (A["expense_acq"], 150),
    "a year and a half of premiums": (10 * D["comm"][0] / (12 * D["premium"]), 15),
    "6.88 in the first month": (100 * D["claim"][0], 688),
    "99 percent go on": (100 * D["pif"][1], 99),
    "290 reach the end": (1000 * D["over"], 290),
    "about twenty claims": (1000 * sum(D["dead"]), 20),
    "about 27 pounds": (E[0], 27),
    "about 17 pounds": (E[1], 17),
    "about 23 pounds": (E[2], 23),
}
SHOWN = {  # typed into scenes.py
    "0.004584% in the first month": (1e8 * D["qm"][0], 4584),
    "10% a year lapse": (100 * (1 - (1 - D["wm"][0]) ** 12), 10),
    "0.87% a month": (1e4 * D["wm"][0], 87),
    "2.50 a month to run": (100 * A["expense_maint"] / 12, 250),
    "150% of twelve premiums": (100 * A["comm_init_rate"], 150),
    "0.01 for handling claims": (100 * D["cexp"][0], 1),
    "29% reach 60": (100 * D["over"], 29),
    "the last age is 59, and the cover stops at 60": (D["age"][-1], 59),
    "dies at 50, in month 180": (D["age"][180], 50),
    "falls ill at 49, in month 169": (D["age"][169], 49),
    "five years in force": (D["mp"][7]["duration_inforce"], 5),
}
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
F = [D["mp"][i][k] for i, k in ((3, "fib_commute_rate"), (4, "indexation"), (5, "joint_first_death"), (6, "wop"))]
assert all(F), "a lump sum, inflation, a second life and the waiver, the options of policies 4 to 7"
assert 680 < 1000 * sum(D["lapsed"]) < 700, "almost seven hundred lapse"
assert 2 < Y["claim"][-1] / Y["claim"][0] < 3, "the bill of level cover more than doubles"
assert (
    max(Y["claim2"][:14]) < 1.07 * min(Y["claim2"][:14]) and Y["claim2"][-1] < 10
), "flat for a while, then fades away"
assert 0.5 < sum(D["claim2"]) / sum(D["claim"]) < 0.55, "just over half as much"
assert [v > 0 for v in Y["net"]] == [False] + [True] * 3 + [
    False
] * 21, "an outlay, three years of a little, then a loss"
assert D["loan8"][180] > B[180], "a dearer loan leaves more to pay"
json.dump(D, open("data.json", "w"), default=float)
shutil.rmtree(tmp)
print(os.path.getsize("data.json"), "bytes; enough:", [round(v, 2) for v in E])
