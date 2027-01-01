"""Runs CI_UK_S and writes data.json, every model figure the video shows. Usage: python data.py PATH_TO/CI_UK_S"""

import json, sys
import modelx as mx

AGE60 = 240  # the month the video steps through: the first one at age 60
TREND = 0.02  # the what-if: the chance of a diagnosis grows by this much a year, where the model ships 0


def flows(p):
    """the monthly flows of one policy sold, and its claims split into diagnoses and deaths"""
    n = range(p.proj_len())
    d = dict(
        pif="pols_if",
        claim="pols_claim",
        lapsed="pols_lapse",
        prem="premiums",
        exp="expenses",
        cexp="claim_expenses",
        net="net_cf",
    )
    d = {k: [p.cells[f](t) for t in n] for k, f in d.items()}
    d |= {k.lower(): [p.claims(t, k) for t in n] for k in ("MAIN", "AP", "CHILD")}
    d["ill"] = [p.pols_claim(t) * p.ci_rate(t) / p.claim_rate(t) for t in n]
    d["ci"], d["qd"], d["q"] = ([p.cells[f](t) for t in n[::12]] for f in ("ci_rate", "mort_rate", "claim_rate"))
    return d


m = mx.read_model(sys.argv[1])
P = m.Projection
p = P[1]  # a man of 40 who does not smoke, 100,000 pounds for 25 years, life cover included
n = p.proj_len()
D = dict(n=n, age=p.age_at_entry(), sa=p.sum_assured(), premium=p.premium_mth_pp(), k=P.overlap_k) | flows(p)
D["end"] = p.pols_maturity(n - 1)
D["small"] = dict(ap=p.benefit_pp(0, "AP"), child=p.benefit_pp(0, "CHILD"))
D["month"] = dict(
    q=p.claim_rate_mth(AGE60),
    ap=p.ap_rate_mth(AGE60),
    child=p.child_rate_mth(),
    upkeep=P.expense_maint / 12 * p.inflation_factor(AGE60),
)
D["files"] = sorted(getattr(m.Data, r) for r in dir(m.Data) if r.endswith("_file"))
D["mp"] = {str(i): r.to_dict() for i, r in m.Data.model_point_table().astype(object).iterrows()}
what_if = mx.read_model(sys.argv[1], name="what_if").Projection  # in memory only
what_if.ci_trend = TREND
D["trend"] = flows(what_if[1])

# The narrator says these, and scenes.py has a few of them typed in. If one fails, read both again.
total = lambda d, *ks: sum(sum(d[k]) for k in ks)
paid = lambda d: total(d, "main", "ap", "child")
year = lambda v, y: sum(v[12 * y - 12 : 12 * y])  # policy year y, from 1
yes = lambda v: round(1000 * sum(v))  # of a thousand policies sold
alone = P[2]  # the same policy without life cover
said = dict(
    policy=[D["age"], D["sa"], n, D["premium"], p.premium_guarantee(), p.contract_type()]
    == [40, 100000, 300, 55, "guaranteed", "accelerated"],
    small=[P.ap_share, P.child_share, P.ap_cap, P.child_cap, D["small"]["ap"], D["small"]["child"]]
    == [0.25, 0.5, 25000, 25000, 25000, 25000],
    costs=[P.expense_claim, P.inflation_rate] == [250, 0.03],
    three_files=len(D["files"]) == 3,
    ten_thousand=[round(1e4 * x, 6) for x in (D["ci"][20], D["qd"][20], D["qd"][20] * D["k"], D["q"][20])]
    == [110, 60, 6, 164],
    a_third_left=0.32 < D["pif"][AGE60] < 0.34 and p.age(AGE60) == 60 and p.age(AGE60 - 1) == 59,
    two_thirds_lapse=yes(D["lapsed"]) == 666,
    to_the_end=round(1000 * D["end"]) == 240,
    claims=[yes(D["claim"]), yes(D["ill"]), yes(D["claim"]) - yes(D["ill"])] == [94, 63, 31],
    without_life_cover=alone.contract_type() == "standalone" and alone.claim_rate_paid(0) < alone.ci_rate(0),
    ten_times=10 < D["q"][-1] / D["q"][0] < 10.5,
    ten_years=[y for y in range(1, n // 12 + 1) if year(D["net"], y) > 0] == list(range(1, 11)),
    a_fifth_more=0.19 < paid(D["trend"]) / paid(D) - 1 < 0.21,
    reviewed=P[3].premium_guarantee() == "reviewable" and P.review_period_mths == 60,
)
assert all(said.values()), [k for k, v in said.items() if not v]
left = lambda t: D["pif"][t + 1] if t + 1 < n else D["end"]
assert all(abs(D["pif"][t] - D["claim"][t] - D["lapsed"][t] - left(t)) < 1e-12 for t in range(n))
json.dump(D, open("data.json", "w"), default=float)
