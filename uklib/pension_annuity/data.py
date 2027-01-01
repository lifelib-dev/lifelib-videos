"""Runs PA_UK_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/PA_UK_S
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit lines.json or scenes.py too.

Two runs are not shipped with uklib, and the video says so. Both are made in memory. One gives the model the past
inflation below in place of its steady 3% a year. The other lets death rates fall twice as fast as the model assumes.
"""

import json, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
D = dict(cells=len(P.cells), points=len(m.Data.model_point_table()))

MONTH = 62  # the month shown step by step
# The retail prices index of each September, January 1987 = 100: Office for National Statistics, series CHAW,
# release of 16 December 2026, under the Open Government Licence v3.0
RPI0 = 2006
RPI = [200.1, 208.0, 218.4, 215.3, 225.3, 237.9, 244.2, 251.9, 257.6, 259.6, 264.9]
RPI += [275.1, 284.1, 291.0, 294.3, 308.6, 347.6, 378.4, 388.6, 406.1, 422.1]


def couple(p):
    """the contract of the video on the mortality tables, one value per month"""
    n = p.proj_len()
    T = range(n)
    assert p.check_lives_roll_fwd() and p.check_payment_factor() and p.check_guarantee_xor() and p.check_vp_bound()
    return dict(
        n=n,
        inst=[p.annuity_pp(t) for t in T],
        his=[p.annuity_pp(t) * p.payment_factor(t) for t in T],
        hers=[p.annuity_pp(t) * p.dependant_factor(t) for t in T],
        ann=[p.annuity_payments(t) for t in T],
        vp=[p.claims(t, "VP") for t in T],
        exp=[p.expenses(t) for t in T],
        out=[p.liability_cf(t) for t in T],
        bal=[p.vp_balance(k) for k in range(n + 1)],  # what value protection would pay
        l1=[p.lives_if(k, 1) for k in range(n + 1)],
        l2=[p.lives_if(k, 2) for k in range(n + 1)],
        died=[p.age_at_entry(i) + (sum(p.lives_if(k, i) for k in range(1, n + 1)) + 0.5) / 12 for i in (1, 2)],
    )


p = P[2]
D["2"] = C = couple(p)
t = MONTH
D["now"] = M = dict(
    t=t,
    ages=[p.age(t, 1), p.age(t, 2)],
    q=[p.mort_rate(t, 1), p.mort_rate(t, 2)],
    l=[p.lives_if(t + 1, 1), p.lives_if(t + 1, 2)],
    inst=p.annuity_pp(t),
    pf=p.payment_factor(t),
    df=p.dependant_factor(t),
    ann=p.annuity_payments(t),
    die=p.lives_death(t, 1),
    paid=p.cum_annuity_pp(t, "ANNUITANT"),
    bal=p.vp_balance(t),
    vp=p.claims(t, "VP"),
    exp=p.expenses(t),
    out=p.liability_cf(t),
)
D["basis"] = B = dict(
    price=p.purchase_price(),
    income=p.annual_income_init(),
    ages=[p.age_at_entry(1), p.age_at_entry(2)],
    grow=p.escalation_rate(),
    half=p.dependant_pct(),
    vp=p.vp_pct(),
    yearly=[p.annual_income(y) for y in range(1, p.proj_len() // 12 + 1)],
    improve=P.improve_rate_base,
    # a man of 85: his death rate if nothing improved after 2023, and in the year he gets there
    q85=[p.mort_rate_base(240, 1), p.mort_rate(240, 1)],
    year85=p.calendar_year(240),
)

# he dies in month 16: 1 value protection, 3 a guarantee period, 4 the same with an overlap
for i in (1, 3, 4):
    q = P[i]
    R = range(180)
    D[str(i)] = dict(
        dies=q.death_mth(1),
        g=q.guarantee_mths(),
        his=[q.annuity_pp(t) * q.payment_factor_life(t) for t in R],
        cert=[q.annuity_pp(t) * (q.payment_factor(t) - q.payment_factor_life(t)) for t in R],
        hers=[q.annuity_pp(t) * q.dependant_factor(t) for t in R],
        vp=[q.claims(t, "VP") for t in R],
    )
    assert q.vp_balance(q.death_mth(1)) in (0, sum(D[str(i)]["vp"]))

# one life, level income: 5 on standard terms, 8 in poor health
for i in (5, 8):
    q = P[i]
    k = q.proj_len()
    D[str(i)] = dict(
        income=q.annual_income_init(),
        rating=q.rating_factor(1),
        timing=q.payment_timing(),
        died=q.age_at_entry(1) + (sum(q.lives_if(j, 1) for j in range(1, k + 1)) + 0.5) / 12,
    )

# Past inflation: the four kinds of income, from the same start. The model's own formulas turn the index into an income.
Y = range(1, len(RPI) + 1)
q = P[6]
for a, v in enumerate(RPI):
    q.rpi_index[a] = v / RPI[0]
rpi = [q.annual_income(y) for y in Y]
lpi = [q.annual_income_init()]
for a in Y[:-1]:
    P.rpi_rate = RPI[a] / RPI[a - 1] - 1
    z = P[7]
    lpi.append(lpi[-1] * z.annual_income(2) / z.annual_income(1))
P.rpi_rate = 0.03
D["rpi"] = G = dict(
    year0=RPI0,
    index=RPI,
    rate=[None] + [b / a - 1 for a, b in zip(RPI, RPI[1:])],
    level=[B["income"]] * len(RPI),
    fixed=B["yearly"][: len(RPI)],
    rpi=rpi,
    lpi=lpi,
    cap=P.esc_lpi_cap,
)

# death rates that fall twice as fast
P.improve_rate_base = 2 * B["improve"]
D["long"] = L = couple(P[2])
L["q85"] = P[2].mort_rate(240, 1)

year = lambda s, y: sum(s[12 * y : 12 * y + 12])
by = [year(C["out"], y) for y in range(C["n"] // 12)]
peak = by.index(max(by)) + 1
total, total2 = sum(C["out"]), sum(L["out"])
rate = lambda y: 100 * G["rate"][y - RPI0]
SAID = {
    "a man of sixty-five": (B["ages"][0], 65),
    "133 thousand pounds in his pot": (B["price"] / 0.75 / 1000, 133),
    "100 thousand pounds buys the annuity": (B["price"] / 1000, 100),
    "5,400 pounds a year": (B["income"], 5400),
    "three percent a year": (1000 * B["grow"], 30),
    "capped at five percent": (1000 * G["cap"], 50),
    "half of his": (100 * B["half"], 50),
    "in the second year": (D["1"]["dies"] // 12 + 1, 2),
    "half of the price": (100 * B["vp"], 50),
    "43 thousand pounds": (sum(D["1"]["vp"]) / 1000, 43),
    "ten years from the start": (D["3"]["g"] / 12, 10),
    "7,900 pounds a year": (D["8"]["income"], 7900),
    "6,657 pounds a year": (D["5"]["income"], 6657),
    "two input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 2),
    "year six": (MONTH // 12 + 1, 6),
    "when he is seventy": (M["ages"][0], 70),
    "1,565 pounds": (M["inst"], 1565),
    "94 percent": (100 * M["l"][0], 94),
    "21 thousand pounds": (M["bal"] / 1000, 21),
    "636 months": (C["n"], 636),
    "until she would turn 115": (B["ages"][1] + C["n"] / 12, 115),
    "the payments grow for 21 years": (peak, 21),
    "259 thousand pounds": (total / 1000, 259),
    "one and a quarter percent": (1e5 * B["improve"], 1250),
    "he lives two years longer": (L["died"][0] - C["died"][0], 2),
    "she lives two years longer": (L["died"][1] - C["died"][1], 2),
    "an eighth more": (80 * (total2 / total - 1), 10),
}
SHOWN = {
    "12.5% more paid out": (1000 * (total2 / total - 1), 125),
    "the longevity run keeps the price": (L["inst"][MONTH], C["inst"][MONTH]),
    "70 and 67 years old": (M["ages"][1], 67),
    "point 5 in advance, point 8 in arrears": (D["5"]["timing"] == "advance" and D["8"]["timing"] == "arrears", 1),
    "death rates 35% higher in poor health": (100 * D["8"]["rating"], 135),
}  # typed into scenes.py
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == round(said), f"{k}: the model gives {v}"
assert rate(2009) < 0 and rate(2022) > 12, "prices fell in 2009, and rose by more than twelve percent in 2022"
assert G["rpi"][3] == G["rpi"][2] and G["rpi"][4] > G["rpi"][3], "frozen in 2009, growing again in 2010"
assert all(u < v for u, v in zip(by[:peak], by[1:peak])) and all(u > v for u, v in zip(by[peak - 1 :], by[peak:])), (
    "one peak"
)
json.dump(D, open("data.json", "w"), default=float)
