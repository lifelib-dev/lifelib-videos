"""Runs Immediate_KR_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/Immediate_KR_S
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit lines.json or scenes.py too.

One run is not shipped with krlib, and the video says so: the contract of the video with a declared rate of 1.5% a year
in place of 2.5%. It is made in memory.
"""

import itertools, json, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
D = dict(points=len(m.Data.model_point_table()))

MONTH = 60  # the month shown step by step
# The contract that the dispute committee decided on (krlib's source [R1] of this product): 1 billion won paid in
# September 2012, and the monthly income it paid from each October, in units of 10,000 won
REAL = dict(year0=2012, premium=100000, income=[305, 259, 250, 184, 138, 136], rate=0.045, floor=0.025)

for k in range(1, D["points"] + 1):
    for c in P.cells:
        if c.startswith("check_") and not c.endswith("_resid"):
            assert getattr(P[k], c)(), f"{c} fails on model point {k}"


def project(q):
    """one contract, month by month, with each amount weighted by its chance"""
    n = q.proj_len()
    T = range(n)
    benefits = [q.annuity_payments(t) + sum(q.claims(t, k) for k in ("DEATH", "LAPSE", "MATURITY")) for t in T]
    return dict(
        n=n,
        income=[q.annuity_pp(t) for t in T],
        ann=[q.annuity_payments(t) for t in T],
        death=[q.claims(t, "DEATH") for t in T],
        lapse=[q.claims(t, "LAPSE") for t in T],
        mat=sum(q.claims(t, "MATURITY") for t in T),
        cum=[0, *itertools.accumulate(benefits)],  # paid out by the end of each month, without expenses
        out=[q.premiums(t) - q.net_cf(t) for t in T],
        run=[q.pols_if(t) for t in range(n + 1)],
    )


def fund(q):
    """the fund of an inheritance contract, and how each month's interest is divided"""
    n = q.proj_len()
    return dict(
        fund=[q.av_pp(t) for t in range(n + 1)],
        interest=[q.av_pp(t) * q.crediting_rate_mth(t) for t in range(n)],
        stays=[q.retention_pp(t) for t in range(n)],
        died=sum(q.pols_death(t) for t in range(n)),
        left=sum(q.pols_lapse(t) for t in range(n)),
    )


D["1"], D["9"] = project(P[1]), project(P[9])
p, o = P[6], P[7]
D["6"] = C = project(p) | fund(p)
D["7"] = R = project(o) | fund(o)
t = MONTH
D["now"] = M = dict(
    t=t,
    age=p.age(t),
    rate=p.crediting_rate_mth(t),
    pf=p.payment_factor(t),
    die=p.pols_death(t),
    leave=p.pols_lapse(t),
    death=p.claims(t, "DEATH"),
    lapse=p.claims(t, "LAPSE"),
    ann=p.annuity_payments(t),
    exp=p.expenses(t),
    net=p.net_cf(t),
)
D["basis"] = B = dict(
    price=p.prem_pp(),
    age=p.age_at_entry(),
    term=p.annuity_term(),
    load=p.expense_load_rate(),
    cover=p.risk_prem_rate(),
    db=p.db_rate(),
    rate=p.decl_rate(),
    back=p.maturity_benefit(),
    guarantee=P[1].annuity_term(),
    charge=p.annuity_charge_rate(),
)
D["real"] = REAL
# he stays alive on the income for life: the first month by which he has had his payment back
L = D["1"]
L["even"] = next(i for i in range(1, L["n"] + 1) if L["income"][0] * i >= B["price"])
L["even_mean"] = next(i for i, v in enumerate(L["cum"]) if v >= B["price"])

# the same contract at a declared rate of 1.5% from the start
q = P[6]
q.decl_rate.value = 0.015
D["low"] = W = dict(rate=q.crediting_rate(0)) | {
    k: v for k, v in (project(q) | fund(q)).items() if k in ("income", "interest", "stays", "fund")
}

SAID = {
    "a man of sixty": (B["age"], 60),
    "pays in a hundred million won": (B["price"] / 1e6, 100),
    "for life: 403 thousand won a month": (L["income"][0] / 1000, 403),
    "ten years": (B["term"], 10),
    "fixed term: 895 thousand": (D["9"]["income"][0] / 1000, 895),
    "only the interest: 159 thousand": (C["income"][0] / 1000, 159),
    "he gets his hundred million back": (B["back"] / 1e6, 100),
    "ten percent of his payment on top": (100 * B["db"], 10),
    "three and a half percent goes to expenses": (1000 * B["load"], 35),
    "about one and a half percent pays for the cover on death": (1000 * B["cover"], 15),
    "a fund: 95 million won": (C["fund"][0] / 1e6, 95),
    "two and a half percent a year": (1000 * B["rate"], 25),
    "196 thousand won of interest a month": (C["interest"][0] / 1000, 196),
    "at first, 37 thousand won stays in": (C["stays"][0] / 1000, 37),
    "one percentage point less": (1000 * (B["rate"] - W["rate"]), 10),
    "his income is cut in half": (100 * W["income"][0] / C["income"][0], 50),
    "one customer's income fell by 55 percent": (100 * (1 - REAL["income"][-1] / REAL["income"][0]), 55),
    "four input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 4),
    "year six": (MONTH // 12 + 1, 6),
    "89 percent": (100 * M["pf"], 89),
    "120 months": (C["n"], 120),
    "the fund arrives at exactly a hundred million won": (C["fund"][-1], 1e8),
    "about one contract in five has ended early": (10 * (1 - C["run"][-1]), 2),
    "the income for life takes 22 years": (L["even_mean"], 22 * 12),
    "up by 23 percent": (100 * (R["income"][0] / C["income"][0] - 1), 23),
    "it still holds 95 million won": (R["fund"][-1] / 1e6, 95),
    "the missing five million": ((B["back"] - R["fund"][-1]) / 1e6, 5),
}
SHOWN = {
    "10 example contracts": (D["points"], 10),
    "an added run at 1.5%": (1000 * W["rate"], 15),
    "he is 65": (M["age"], 65),
    "the income for life is paid for 10 years at least": (B["guarantee"], 10),
    "an expense of 0.8% of the income": (1000 * B["charge"], 8),
    "what stays in adds up to what was taken at the start": (sum(C["stays"]), B["price"] * (B["load"] + B["cover"])),
}  # typed into scenes.py
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == round(said), f"{k}: the model gives {v}"
assert p.retention_basis() == "as_designed" and o.retention_basis() == "as_ordered"
assert max(C["income"]) - min(C["income"]) < 0.01, "his income stays level while the rate does"
assert (
    W["stays"][0] > C["stays"][0] and round(W["fund"][-1]) == 1e8
), "at the lower rate more stays in, and the fund still arrives"
assert C["fund"] == sorted(C["fund"]) and max(R["fund"]) - min(R["fund"]) < 0.01, "one fund grows, the other does not"
assert L["cum"][-1] > max(C["cum"][-1], D["9"]["cum"][-1]), "the income for life pays the most in the end"
json.dump(D, open("data.json", "w"), default=float)
