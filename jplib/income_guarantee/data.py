"""Runs IncomeTerm_JP_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/IncomeTerm_JP_S

The model runs in a temporary copy. The copy gains four model points that jplib does not ship, each of them model point 1
with one input changed: a hundred thousand policies instead of one, and the three changes of the last scene.
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too."""

import json, os, shutil, sys, tempfile
import modelx as mx

src = sys.argv[1].rstrip("/")
lib = os.path.dirname(os.path.abspath(src))
tmp = tempfile.mkdtemp()
shutil.copytree(src, tmp + "/IncomeTerm_JP_S", ignore=shutil.ignore_patterns("__pycache__"))
for f in os.listdir(lib):
    if f.endswith(".csv") and not f.endswith("_sec.csv"):
        shutil.copy(os.path.join(lib, f), tmp)
CHANGED = {
    "block": dict(point_id="101", pols_if_init="100000.0"),
    "guar5": dict(point_id="102", guar_m="60"),
    "lump": dict(point_id="103", commutation="True"),
    "smoker": dict(point_id="104", rate_class="smoker_standard"),
}
rows = open(tmp + "/model_point_table.csv", encoding="utf-8").read().rstrip("\n").split("\n")
cols = rows[0].split(",")
one = dict(zip(cols, next(r for r in rows if r.startswith("1,")).split(",")))
shipped = len(rows) - 1
rows += [",".join((one | c)[k] for k in cols) for c in CHANGED.values()]
open(tmp + "/model_point_table.csv", "w", encoding="utf-8").write("\n".join(rows) + "\n")
m = mx.read_model(tmp + "/IncomeTerm_JP_S")
P = m.Projection
D = dict(cells=len(P.cells), shipped=shipped)


def series(p):
    n = p.proj_len()
    d = dict(n=n, cover=p.term_m(), guar=p.guar_m(), income=p.annuity_mth(), premium=p.premium_mth_pp())
    for key, f in dict(
        age=p.age,
        pif=p.pols_if,
        dead=p.pols_death,
        lapsed=p.pols_lapse,
        over=p.pols_maturity,
        paying=p.annuities_if,
        prem=p.premiums,
        claim=p.claims,
        cexp=p.claim_expenses,
        aexp=p.annuity_expenses,
        exp=p.expenses,
        comm=p.commissions,
        net=p.net_cf,
        q=p.mort_rate,
        qm=p.mort_rate_mth,
        w=p.lapse_rate,
        wm=p.lapse_rate_mth,
    ).items():
        d[key] = [f(t) for t in range(n)]
    d["count"] = [p.pay_count(t) for t in range(d["cover"])]
    return d


D["1"] = S = series(P[1])
D["block"] = B = series(P[101])
CHECKS = [c for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]
assert all(getattr(P[k], c)() for c in CHECKS for k in (1, 102, 103, 104)), "one of the model's own checks fails"
N, G, A = S["cover"], S["guar"], S["income"]
# what is paid to the family if he dies in month t, and what that risk costs in a year
D["risk"] = [S["q"][t] * A * S["count"][t] for t in range(0, N, 12)]
# the lump sum that the family can take instead, if he dies at 45
D["lump"] = dict(
    sum=P[1].commute_pp(180),
    rate=P.commute_rate,
    left=[P[1].commute_disc() ** k for k in range(1, S["count"][180] + 1)],
)
# by policy year; the last two years come after the end of the cover
Y = range(0, S["n"], 12)
D["year"] = {k: [sum(S[k][t : t + 12]) for t in Y] for k in ("prem", "claim", "cexp", "aexp", "exp", "comm", "net")}
D["year"]["cost"] = [sum(D["year"][k][y] for k in ("cexp", "aexp", "exp", "comm")) for y in range(len(Y))]
# the cash flows added up with interest, which is outside the model: premiums and expenses fall at the start of a month,
# the income and its expenses at the end
D["with_interest"] = {
    str(i): sum(
        (S["prem"][t] - S["exp"][t] - S["comm"][t]) / (1 + i / 100) ** (t / 12)
        - (S["claim"][t] + S["cexp"][t] + S["aexp"][t]) / (1 + i / 100) ** ((t + 1) / 12)
        for t in range(S["n"])
    )
    for i in (0, 1, 2)
}
D["what_if"] = {
    k: sum(P[int(CHANGED[k]["point_id"])].claims(t) for t in range(P[int(CHANGED[k]["point_id"])].proj_len()))
    for k in ("guar5", "lump", "smoker")
}
D["what_if"]["base"] = base = sum(S["claim"])
D["class"] = {
    r: float(m.Data.rate_class_table().loc[r, "class_factor"]) for r in ("nonsmoker_preferred", "smoker_standard")
}
D["mp"] = json.loads(m.Data.model_point_table().loc[:shipped].to_json(orient="index"))
D["assume"] = {
    k: getattr(P, k)
    for k in (
        "mort_be_factor",
        "expense_acq",
        "expense_maint",
        "expense_claim",
        "expense_annuity",
        "comm_init_rate",
        "comm_renewal_rate",
    )
}

M = 300  # the month on screen: twenty-five years in
yr = D["year"]
SAID = {
    "man of 30": (S["age"][0], 30),
    "covered to 65": (S["age"][0] + N / 12, 65),
    "income 150,000": (A, 150000),
    "premium 2,565": (S["premium"], 2565),
    "63 million": (A * S["count"][0] / 1e6, 63),
    "36 million at 45": (A * S["count"][180] / 1e6, 36),
    "9 million at 60": (A * S["count"][360] / 1e6, 9),
    "almost 14-fold": (S["q"][N - 1] / S["q"][0], 14),
    "two years": (G, 24),
    "3.6 million": (10 * A * S["count"][N - 1] / 1e6, 36),
    "25,000 in force": (B["pif"][M] / 1000, 25),
    "five die": (B["dead"][M], 5),
    "1,010 families": (B["paying"][M], 1010),
    "151 million": (B["claim"][M] / 1e6, 151),
    "about a hundred lapse": (B["lapsed"][M] / 100, 1),
    "420 months": (N, 420),
    "another 23": (S["n"] - N, 23),
    "839 lapse": (1000 * sum(S["lapsed"]), 839),
    "144 to the end": (1000 * S["over"][N - 1], 144),
    "17 claims": (1000 * sum(S["dead"]), 17),
    "26 million each": (base / sum(S["dead"]) / 1e6, 26),
    "3 percent": (100 * (D["what_if"]["guar5"] / base - 1), 3),
    "falls by 7": (100 * (1 - D["what_if"]["lump"] / base), 7),
    "four input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 4),
}
SHOWN = {
    "33,756,022 at once": (D["lump"]["sum"], 33756022),
    "0.65% a year": (1e4 * D["lump"]["rate"], 65),
    "premium 30,780 a year": (12 * S["premium"], 30780),
    "1,800,000 a year": (12 * A, 1800000),
    "dying, 0.24% a year": (1e4 * S["q"][M], 24),
    "dying, 0.020% a month": (1e5 * S["qm"][M], 20),
    "lapsing, 5% a year": (1e4 * S["w"][M], 500),
    "lapsing, 0.43% a month": (1e4 * S["wm"][M], 43),
    "443 months": (S["n"], 443),
}
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
assert max(D["risk"]) < 2 * D["risk"][0], "the cost of the risk doubles"
assert [c > p for c, p in zip(yr["claim"], yr["prem"])].index(True) + 1 == 19, "the incomes do not overtake in year 19"
assert -0.03 * sum(S["prem"]) < D["with_interest"]["2"] < 0, "almost breaks even at 2%"
assert 1.85 < D["what_if"]["smoker"] / base < 2, "almost doubles for a smoker"
assert all(abs(1e5 * S["pif"][t] - B["pif"][t]) < 1e-6 for t in range(N)), (
    "a hundred thousand policies are not 100,000 times one"
)
json.dump(D, open("data.json", "w"), default=float)
shutil.rmtree(tmp)
print(os.path.getsize("data.json"), "bytes")
