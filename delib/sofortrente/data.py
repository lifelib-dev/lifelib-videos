"""Runs Sofort_DE_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/Sofort_DE_S
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit lines.json or scenes.py too.

Two runs are not shipped with delib, and the video says so: the contract of the video at the interest rate of 2024, and
the same contract for a woman. They are made in memory. So are the level and the rising income in the scene on the
surplus, which are worth as much as the surplus of the contract, in the sums that set its price.
"""

import json, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
D = dict(points=len(m.Data.model_point_table()))

MONTH = 60  # the month shown step by step
EARLY = 48  # in the scene on an early death, he dies after this many payments

for k in range(1, D["points"] + 1):
    for c in P.cells:
        if c.startswith("check_") and not c.endswith("_resid"):
            assert getattr(P[k], c)(), f"{c} fails on model point {k}"


def project(q):
    """one contract, month by month; the amounts from `him` on are weighted by their chance"""
    n = q.proj_len()
    T = range(n)
    pay = [q.annuity_pp(t) for t in T]
    factor = [q.payment_factor(t) for t in T]
    return dict(
        n=n,
        guar=q.annuity_guar_pp(0),
        surp=[q.annuity_surp_pp(t) for t in T],
        pay=pay,
        alive=[q.lives_if(t) for t in range(n + 1)],
        factor=factor,
        him=[q.annuity_payments(t) for t in T],
        family=[q.claims(t, "GUARANTEE") for t in T],
        exp=[q.expenses(t) for t in T],
        net=[q.net_cf(t) for t in T],
        promised=sum(q.annuity_guar_pp(t) * factor[t] for t in T),
        extra=sum(q.annuity_surp_pp(t) * factor[t] for t in T),
        reach=q.age(0) + sum(q.lives_if(t) for t in range(1, n + 1)) / 12 + 1 / 24,  # his age at death, on average
    )


p = P[1]
D["1"] = C = project(p)
N, T = C["n"], range(C["n"])
D["basis"] = B = dict(
    price=p.single_prem(),
    age=p.age(0),
    guarantee=p.guar_years(),
    rate=p.tariff_int_rate(),
    first=p.surplus_init_pct(),
    growth=p.surplus_growth(),
    men=P.mix_male,
    maint=P.expense_maint_pp / 12,
    send=P.expense_pay_pp,
)
t = MONTH
D["now"] = M = dict(
    t=t,
    age=p.age(t),
    surp=p.annuity_surp_pp(t),
    pay=p.annuity_pp(t),
    alive=p.lives_if(t),
    floor=p.certain_floor(t),
    him=p.annuity_payments(t),
    family=p.claims(t, "GUARANTEE"),
    exp=p.expenses(t),
    infl=p.infl_factor(t),
    net=p.net_cf(t),
)

# he stays alive: the payment that brings the total to what he paid
got, D["back"] = 0, None
for t in T:
    got += C["pay"][t]
    if got >= B["price"]:
        D["back"] = t
        break

# the legal limit on the interest rate, by the year a contract starts; the steps of 1994 and 2000 came in July
H = m.Data.hoechstrechnungszins_table()
D["limit"] = [[int(y), float(r)] for y, r in H["max_rate"].items()]


# how old he gets on average, with other death rates
def reach(sex, basis):
    life = total = 1.0
    for t in range(N):
        q = p.mort_rate_gen(p.age(t), sex, p.birth_year(), basis)
        life *= (1 - q) ** (1 / 12)
        total += life
    return B["age"] + (total - 1) / 12 + 1 / 24


D["reach"] = A = dict(
    him=reach("M", "SECOND"), her=reach("F", "SECOND"), mixed=reach("U", "SECOND"), price=reach("U", "FIRST")
)
assert abs(A["him"] - C["reach"]) < 1e-9

# A level surplus, and an income that starts at the guaranteed amount and rises by the same rate every year. Each is
# worth as much as the surplus of the contract: discounted at 1%, with the death rates that set the price.
v = [(1 + B["rate"]) ** (-t / 12) * max(p.certain_floor(t), p.tariff_lives(t)) for t in T]
worth = sum(x * s for x, s in zip(v, C["surp"]))
lo, hi = 0.0, 0.1
for _ in range(60):
    g = (lo + hi) / 2
    lo, hi = (g, hi) if sum(x * C["guar"] * ((1 + g) ** (t // 12) - 1) for t, x in zip(T, v)) < worth else (lo, g)
D["forms"] = dict(level=C["guar"] + worth / sum(v), growth=g)

# an early death: the covers he can choose from, as model points 2, 1, 3 and 4
D["covers"] = {str(k): P[k].annuity_pp(0) for k in (2, 1, 3, 4)}
D["refund"] = P[3].refund_pp(EARLY - 1)
D["wife"] = dict(share=P[4].surv_pct(), age=P[4].entry_age(2))

# the same contract at the interest rate of 2024, and for a woman
p.tariff_int_rate.value = dict(D["limit"])[2022]
D["old"] = dict(rate=p.tariff_int_rate(), guar=p.annuity_guar_pp(0))
p.tariff_int_rate.value = B["rate"]
assert p.annuity_guar_pp(0) == C["guar"]
p.sex[1] = "F"
D["her"] = F = project(p)

paid = lambda c: c["promised"] + c["extra"]
SAID = {
    "a man of 65": (B["age"], 65),
    "a hundred thousand euros": (B["price"], 100000),
    "399 euros a month": (C["pay"][0], 399),
    "363 euros are guaranteed": (C["guar"], 363),
    "the other 36": (C["surp"][0], 36),
    "the limit was four percent in the nineties": (1e4 * dict(D["limit"])[1995], 400),
    "it fell to a quarter of a percent": (1e4 * min(r for _, r in D["limit"]), 25),
    "in 2025, it rose to one percent": (1e4 * dict(D["limit"])[2025], 100),
    "a tenth lower": (10 * (1 - D["old"]["guar"] / C["guar"]), 1),
    "the price assumes that he reaches 90": (A["price"], 90),
    "the model expects 86": (A["him"], 86),
    "half of that gap is caution": (10 * (A["price"] - A["mixed"]) / (A["price"] - A["him"]), 5),
    "a tenth of the guaranteed amount": (1000 * B["first"], 100),
    "rising by one percent a year": (1000 * B["growth"], 10),
    "ten years at least": (B["guarantee"], 10),
    "a guarantee period: two percent less": (100 * (1 - D["covers"]["1"] / D["covers"]["2"]), 2),
    "the rest of his money back: 19 percent less": (100 * (1 - D["covers"]["3"] / D["covers"]["2"]), 19),
    "60 percent of his income": (100 * D["wife"]["share"], 60),
    "an income for his wife: 14 percent less": (100 * (1 - D["covers"]["4"] / D["covers"]["2"]), 14),
    "five input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 5),
    "year six": (MONTH // 12 + 1, 6),
    "he is seventy": (M["age"], 70),
    "401 euros": (M["pay"], 401),
    "a chance of 93 percent": (100 * M["alive"], 93),
    "672 months": (N, 672),
    "until he would turn 121": (B["age"] + N / 12, 121),
    "105 thousand euros": (paid(C) / 1000, 105),
    "94 thousand is guaranteed": (C["promised"] / 1000, 94),
    "at 85, he has had his hundred thousand back": (B["age"] + D["back"] // 12, 85),
    "she lives four years longer": (F["reach"] - C["reach"], 4),
    "18 percent more": (100 * (paid(F) / paid(C) - 1), 18),
    "45 men in every hundred customers": (100 * B["men"], 45),
}
SHOWN = {
    "14 example contracts": (D["points"], 14),
    "53 of 100 men have had their money back": (100 * C["alive"][D["back"]], 53),
    "19 of 100 men are still paid at 95": (100 * C["alive"][12 * 30], 19),
    "his wife is 62": (D["wife"]["age"], 62),
    "one price for men and women: two more years": (A["mixed"] - A["him"], 2),
    "caution: two more years": (A["price"] - A["mixed"], 2),
    "the surplus is 36.27 at the start": (100 * C["surp"][0], 3627),
    "expenses of 60 a year": (1200 * B["maint"], 6000),
    "and 1.50 for each payment": (100 * B["send"], 150),
}  # typed into scenes.py
for k, (x, said) in (SAID | SHOWN).items():
    assert round(x) == round(said), f"{k}: the model gives {x}"
assert C["alive"][D["back"]] > 0.5, "more than half of the men live until they have their money back"
assert 0.18 < C["alive"][12 * 30] < 0.2, "almost one in five is still paid at 95"
assert F["pay"] == C["pay"], "her income is the same"
assert M["floor"] == 1 and p.certain_floor(12 * B["guarantee"]) == 0, "the guarantee period runs in year six"
json.dump(D, open("data.json", "w"), default=float)
