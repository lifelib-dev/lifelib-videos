"""Runs WholeLife_KR_S and writes data.json, the model figures that the video shows.
Usage: python data.py PATH_TO/WholeLife_KR_S

The policy on screen is model point 1, whose surrender value is halved until the last premium. Point 2 is the same
person and cover with the full surrender value. Both are as shipped. In the last comparison, 4% of the owners leave every
year: krlib ships that lapse basis ("flat"), but not for these two policies, so it is switched on for them in a temporary
copy of the model. krlib does not discount: the present values there are worked out in this script.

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
half, full = P[1], P[2]
N, M, T = half.proj_len(), half.prem_period_mths(), 59  # months in all, months with a premium, the month worked through
CHECKS = [c for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]


def flows(p):
    """the expected cash flows of one policy sold, one value for each month t"""
    assert all(p.cells[c]() for c in CHECKS), "a check of the model fails"
    r = range(p.proj_len())
    d = {k: [p.cells[c](t) for t in r] for k, c in dict(pif="pols_if", dead="pols_death", left="pols_lapse").items()}
    d |= {k: [p.cells[c](t) for t in r] for k, c in dict(prem="premiums", comm="commissions", net="net_cf").items()}
    d["exp"] = [p.expenses(t) + p.claim_expenses(t) for t in r]
    d["death"] = [p.claims(t, "DEATH") for t in r]
    d["surr"] = [p.claims(t, "LAPSE") for t in r]
    return d


def worth(p):
    """the present value of the cash flows, at the 2.5% of the policy's own account: this video's calculation.
    Premiums, expenses and commission are paid at the start of a month, claims and their expenses at its end."""
    v = 1 / (1 + p.acc_int_rate_mth())
    return sum(
        (p.premiums(t) - p.expenses(t) - p.commissions(t)) * v**t - (p.claims(t) + p.claim_expenses(t)) * v ** (t + 1)
        for t in range(p.proj_len())
    )


D = dict(n=N, m=M, sa=half.sum_assured(), prem=[half.premium_mth_pp(), full.premium_mth_pp()])
D["acc"] = [half.pol_val_pp(d) for d in range(N)]  # the account at the end of month d, and at the start, d = 0
D["full"] = [half.cv_std_pp(d) for d in range(N)]  # less the charge: the full surrender value
D["cv"] = [half.cv_pp(d) for d in range(N)]  # the surrender value of the policy on screen
D["cf"] = flows(half)
q, j = half.mort_rate_mth(T), half.acc_int_rate_mth()
D["calc"] = dict(
    open=D["acc"][T],
    prem=half.prem_net_level_mth_pp(),
    int=(D["acc"][T] + half.prem_net_level_mth_pp()) * j,
    risk=q * (D["sa"] - D["acc"][T + 1]),
    close=D["acc"][T + 1],
    charge=half.surr_chg_pp(T + 1),
    full=D["full"][T + 1],
    cv=D["cv"][T + 1],
)
D["lapse"] = [half.lapse_rate(12 * y) for y in range(30)]
mp = m.Data.model_point_table()
D["mp"] = json.loads(mp.to_json(orient="index"))

with tempfile.TemporaryDirectory() as tmp:
    shutil.copytree(src, Path(tmp) / src.name)
    for f in src.parent.glob("*.csv"):
        shutil.copy(f, tmp)
    t = pd.read_csv(Path(tmp) / "model_point_table.csv")
    t.loc[t["point_id"].isin([1, 2]), "lapse_basis"] = "flat"
    t.to_csv(Path(tmp) / "model_point_table.csv", index=False)
    F = mx.read_model(Path(tmp) / src.name, name="four_percent").Projection
    D["flat"] = dict(pif=[F[1].pols_if(t) for t in range(M + 1)], rate=F[1].lapse_rate(0))
    D["worth"] = dict(half=[worth(F[1]), worth(half)], full=[worth(F[2]), worth(full)])
    assert len({F[k].lapse_rate(t) for k in (1, 2) for t in range(N)}) == 1, "the same rate every year"

C, Q = D["cf"], D["calc"]
paid = lambda p, d: p.cum_prem_pp(d)
D["paid"] = dict(before=paid(half, M - 1), half=paid(half, M), full=paid(full, M))
cents = lambda v: 100 * v
SAID = {
    "a man of forty": (half.age_at_entry(), 40),
    "a hundred million won": (D["sa"] / 1e6, 100),
    "231 thousand a month": (D["prem"][0] / 1000, 231),
    "twenty years": (M / 12, 20),
    "two and a half percent": (1000 * half.acc_int_rate(), 25),
    "the charge is gone after seven years": (next(d for d in range(1, N) if half.surr_chg_pp(d) == 0) / 12, 7),
    "half is locked": (cents(D["cv"][M - 1] / D["full"][M - 1]), 50),
    "ten percent less": (cents(1 - D["prem"][0] / D["prem"][1]), 10),
    "from 26 million": (D["cv"][M - 1] / 1e6, 26),
    "to 52 million": (D["cv"][M] / 1e6, 52),
    "47 percent of the premiums": (cents(half.refund_ratio(M - 1)), 47),
    "94 percent": (cents(half.refund_ratio(M)), 94),
    "84 percent if paid in full": (cents(full.refund_ratio(M)), 84),
    "the account opens with 10.8 million": (Q["open"] / 1e5, 108),
    "that makes eleven million": (Q["close"] / 1e6, 11),
    "he'd get five million": (Q["cv"] / 1e6, 5),
    "ten percent a year at first": (cents(D["lapse"][0]), 10),
    "a tenth of a percent": (1e4 * D["lapse"][19], 10),
    "eight tenths after that": (1e4 * D["lapse"][20], 80),
    "eight times as many leave": (C["left"][M] / C["left"][M - 1], 8),
    "912 months": (N, 912),
    "up to age 115": (half.age(N - 1), 115),
    "376 leave": (1000 * sum(C["left"][:M]), 376),
    "29 die": (1000 * sum(C["dead"][:M]), 29),
    "595 are still there": (1000 * C["pif"][M], 595),
    "a loss of almost three million": (C["net"][0] / 1e5, -29),
    "94 percent of the death claims": (cents(sum(C["death"][M:]) / sum(C["death"])), 94),
    "four percent": (cents(D["flat"]["rate"]), 4),
    "422 reach the step": (1000 * D["flat"]["pif"][M], 422),
    "worth five and a half million": (D["worth"]["half"][0] / 1e5, 55),
    "two point one": (D["worth"]["half"][1] / 1e5, 21),
}
SHOWN = {
    "the net premium": (Q["prem"], 179777),
    "0.0101% die in the month": (1e6 * q, 101),
    "each year's rate is 78% of the last": (cents(D["lapse"][1] / D["lapse"][0]), 78),
    "287 leave in the first five years": (1000 * sum(C["left"][:60]), 287),
    "three input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 3),
    "4.7 million if paid in full, at 4%": (D["worth"]["full"][0] / 1e5, 47),
    "4.3 million on the curve": (D["worth"]["full"][1] / 1e5, 43),
}  # typed into scenes.py
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
card = lambda k: [
    D["mp"][k][c] for c in ("sex", "issue_age", "sum_assured", "prem_term", "cv_floor_ratio", "waiver_rate")
]
assert [card(k) for k in "1237"] == [
    ["M", 40, 1e8, 20, 0.5, 0],
    ["M", 40, 1e8, 20, 1.0, 0],
    ["M", 40, 1e8, 20, 0.0, 0],
    ["M", 45, 1e8, 20, 0.5, 0.004],
], "the four policies in the model scene"
assert D["full"] == [full.cv_pp(d) for d in range(N)], "point 2 is the full value of point 1"
assert all(D["cv"][d] == D["full"][d] for d in range(M, N)), "both are worth the same after the last premium"
assert abs(Q["open"] + Q["prem"] + Q["int"] - Q["risk"] - Q["close"]) < 0.01, "the month adds up"
assert abs((Q["close"] - Q["charge"]) / 2 - Q["cv"]) < 0.01, "less the charge, and then half"
assert all(abs(b / a - D["lapse"][1] / D["lapse"][0]) < 1e-9 for a, b in zip(D["lapse"][:19], D["lapse"][1:20])), (
    "log-linear"
)
assert all(v > 0 for v in C["net"][1:M]) and all(v < 0 for v in C["net"][M:]), "the net turns at the last premium"
assert C["comm"][0] > C["exp"][0], "the first month costs more in commission than in expenses"
json.dump(D, open("data.json", "w"), default=float)
print(
    os.path.getsize("data.json"),
    "bytes;",
    len(D["mp"]),
    "model points;",
    {k: [round(v) for v in w] for k, w in D["worth"].items()},
)
