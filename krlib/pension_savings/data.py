"""Runs Pension_KR_S and writes data.json, every model figure of the video. Usage: python data.py PATH_TO/Pension_KR_S

Model point 1 is the contract of the video, and points 2, 6 and 7 run as shipped too. krlib does not ship the other
runs, which are point 1 with one input changed in memory: an income over ten years, a declared rate of 3% or at the
guaranteed minimum, the cancellation rates of ordinary savings, and a guarantee of twenty years.

It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too.
"""

import json
import sys

import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
p = P[1]
n, N, end = p.annuitisation_t(), p.proj_len(), p.prem_end_t()  # the month of the first payment, the number of months,
R = range(N)  # and the month after the last premium
D = dict(cells=len(P.cells), points=len(m.Data.model_point_table()))
basis = {k: p.pricing_basis(k) for k in ("acq_charge_years", "maint_charge_rate_paid_up", "annuity_charge_rate")}
tax = {k: p.tax_basis(k) for k in m.Data.tax_table().index}

# ---------- the contract of the video ----------
D["1"] = S = dict(
    n=N,
    T=n,
    sex=p.sex(),
    age0=p.issue_age(),
    term=p.premium_term_y(),
    gap=p.defer_gap_y(),
    guar=p.guar_term_y(),
    prem=p.prem_mth_pp(),
    B=p.annuity_amount_pp(),  # the income of a year
    inc=p.annuity_amount_pp() / 12,  # and of a month
    l=[p.pols_if(t) for t in range(N + 1)],
    alive=[p.lives_if(t) for t in range(N + 1)],
    die=[p.pols_death(t) for t in R],
    leave=[p.pols_lapse(t) for t in R],
    prems=[p.premiums(t) for t in R],
    incs=[p.claims(t, "ANNUITY") for t in R],
    db=[p.claims(t, "DEATH") for t in R],
    sv=[p.claims(t, "LAPSE") for t in R],
    exp=[p.expenses(t) + p.claim_expenses(t) + p.commissions(t) for t in R],
    net=[p.net_cf(t) for t in R],
    av=[p.av_pp(t) for t in range(n + 1)],  # the account, per contract, at the start of each month up to 65
    paid=[p.cum_prem_pp(t) for t in range(n + 1)],
    tax=[p.surr_tax_pp(t) for t in range(n + 1)],  # on a cancellation
    credit=[p.tax_credit_pp(t) for t in range(n)],
    lapse=[p.lapse_rate(12 * y) for y in range(n // 12)],
    floor=[p.min_guar_rate(12 * y) for y in range(n // 12)],
    rate=p.decl_rate(0),
    charge=[1 - p.prem_to_av_pp(t) / p.prem_mth_pp() for t in (0, end - 1)],
)
assert set(S["lapse"]) == {p.lapse_rate(t) for t in range(n)} and len({p.decl_rate(t) for t in range(n)}) == 1
charges = sum((p.prem_mth_pp() if t < end else 0) - p.prem_to_av_pp(t) + p.charge_from_av_pp(t) for t in range(n))
interest = sum(p.av_pp_at(t, "AFT_INT") - p.av_pp_at(t, "AFT_PREM") for t in range(n))
D["made"] = F = dict(paid=S["paid"][n], charges=charges, interest=interest, fund=p.annuity_fund_pp())
D["floor_fund"] = p.min_fund_pp()

# ---------- the first month of the sixth year ----------
t = 60
D["month"] = dict(
    t=t,
    start=p.av_pp(t),
    prem=p.prem_to_av_pp(t),
    interest=p.av_pp_at(t, "AFT_INT") - p.av_pp_at(t, "AFT_PREM"),
    end=p.av_pp(t + 1),
    each=[p.claims(t, "DEATH") / p.pols_death(t), p.claims(t, "LAPSE") / p.pols_lapse(t)],  # what one exit is paid
)

# ---------- the price of one won a year for life: every year from 65, cut by interest, and then by survival ----------
table, x0, i = p.mort_table_name(), p.annuity_age_eff(), p.credit_rate(n)
alive = [1.0]
for age in range(x0, p.omega_age(table)):
    alive.append(alive[-1] * (1 - p.mort_rate_at_age(table, age)))
D["price"] = dict(
    factor=p.annuity_due_factor(),
    disc=[(1 + i) ** -j for j in range(len(alive))],
    alive=alive,
    implied=F["fund"] / S["B"],
)
worth = [max(j < S["guar"], a) * v for j, (a, v) in enumerate(zip(alive, D["price"]["disc"]))]
anchors = m.Data.mort_anchor_table().loc[(table, "M")]["value"]
D["table"] = dict(
    published=[[a, anchors[f"pub_q_{a}"]] for a in (40, 50, 60, 70, 80)],
    fitted=[[a, p.mort_rate_at_age(table, a)] for a in range(35, 96)],
    years=sum(alive[1:]),
)

# ---------- shipped points: a woman, the guarantee at work, and a newer life table ----------
g = P[6]
D["6"] = dict(av=g.av_pp(g.annuitisation_t()), fund=g.annuity_fund_pp())
case = lambda q: dict(
    fund=q.annuity_fund_pp(),
    inc=q.annuity_amount_pp() / 12,
    l=q.pols_if(n),
    leave=sum(q.pols_lapse(t) for t in range(n)),
    lapse=[q.lapse_rate(12 * y) for y in range(n // 12)],
)
D["runs"] = runs = {"base": case(p), "woman": case(P[2]), "newer": case(P[7])}
checks = [c for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]
D["checks"] = {k: [getattr(P[k], c)() for c in checks] for k in (1, 2, 6, 7)}

# ---------- the insurer's result, in the money of the first day, at the rate that the account earns ----------
D["left"] = sum(c * (1 + i) ** (-t / 12) for t, c in enumerate(S["net"]))

# ---------- runs that krlib does not ship: point 1, with one input changed ----------
points, rates = m.Data.model_point_table(), m.Data.decl_rate_table()


def run(rate=None, **change):
    a, b = points.copy(), rates.copy()
    for k, v in change.items():
        a.loc[1, k] = v
    if rate is not None:
        b.loc[("base", 0), "decl_rate"] = rate
    m.Data.model_point_table, m.Data.decl_rate_table = a, b
    return case(P[1])


runs["ten"] = run(payout_form="certain")
runs["three"] = run(rate=0.03)
runs["minimum"] = run(rate_scenario="floor")
runs["savings"] = run(lapse_basis="savings")
runs["twenty"] = run(guar_term_y=20)
assert run() == runs["base"], "the runs must leave point 1 as it was"

# ---------- what the narration says, and what is typed into scenes.py ----------
even = next(t for t in range(1, n) if S["av"][t] >= S["paid"][t])
total = {k: sum(S[k]) for k in ("prems", "incs", "db", "sv", "exp")}
D["total"] = dict(total, out=sum(total.values()) - total["prems"])
inc = {k: v["inc"] / 1000 for k, v in runs.items()}
SAID = {
    "a man of forty": (S["age0"], 40),
    "until sixty": (S["age0"] + end / 12, 60),
    "five hundred thousand won": (S["prem"] / 1000, 500),
    "five more years": (S["gap"], 5),
    "from sixty-five": (S["age0"] + n / 12, 65),
    "564 thousand won a month": (inc["base"], 564),
    "sixteen and a half percent back": (1000 * tax["credit_rate_low_income"], 165),
    "from fifty-five on": (tax["min_annuity_age"], 55),
    "five and a half percent at most": (1000 * tax["pension_tax_rate_under70"], 55),
    "taxed at sixteen and a half": (1000 * tax["other_income_tax_rate"], 165),
    "charges of four and a half percent": (1000 * S["charge"][0], 45),
    "the first seven years": (basis["acq_charge_years"], 7),
    "then three": (1000 * S["charge"][1], 30),
    "2.15 percent a year": (10000 * S["rate"], 215),
    "120 million won": (F["paid"] / 1e6, 120),
    "has grown to 160": (F["fund"] / 1e6, 160),
    "over ten years": (p.payout_term_y(), 10),
    "the first ten years": (S["guar"], 10),
    "nine input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 9),
    "month three hundred": (n, 300),
    "972 months": (N, 972),
    "up to age 120": (S["age0"] + N / 12 - 1, 120),
    "four percent cancel in the first year": (1000 * S["lapse"][0], 40),
    "about 365 cancel": (1000 * sum(S["leave"][:n]), 365),
    "twenty-five die": (1000 * sum(S["die"][:n]), 25),
    "610 make it": (1000 * S["l"][n], 610),
    "729 thousand won at three percent": (inc["three"], 729),
    "338 at the guaranteed minimum": (inc["minimum"], 338),
    "94 million won comes in": (total["prems"] / 1e6, 94),
    "161 million goes out": (D["total"]["out"] / 1e6, 161),
}
SHOWN = {
    "13.2% above ₩55 million": (1000 * tax["credit_rate_high_income"], 132),
    "on up to ₩6 million a year": (tax["credit_cap"] / 1e6, 6),
    "4.4% in his seventies": (1000 * tax["pension_tax_rate_70to79"], 44),
    "3.3% from 80": (1000 * tax["pension_tax_rate_80plus"], 33),
    "3.3% for a lifelong income": (1000 * tax["pension_tax_rate_life"], 33),
    "up to ₩15 million a year": (tax["aggregation_threshold"] / 1e6, 15),
    "0.67% after sixty": (10000 * basis["maint_charge_rate_paid_up"], 67),
    "0.5% of each payment": (1000 * basis["annuity_charge_rate"], 5),
    "at least 100.1%": (1000 * D["floor_fund"] / F["paid"], 1001),
    "a minimum of 1.25%": (10000 * S["floor"][0], 125),
    "1% from the sixth year": (10000 * S["floor"][5], 100),
    "0.5% from the eleventh": (10000 * S["floor"][10], 50),
    "a published factor of 23.70": (100 * D["price"]["implied"], 2370),
    "a guarantee of ten years": (S["guar"], 10),
    "point 6 is a woman of 50": (P[6].issue_age(), 50),
    "point 6 pays for five years": (P[6].premium_term_y(), 5),
    "point 4 is paid over twenty years": (P[4].payout_term_y(), 20),
    "point 4 starts at 60": (P[4].annuity_start_age(), 60),
    "point 9 stops paying for two years": (P[9].holiday_years(), 2),
}  # typed into scenes.py
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == round(said), f"{k}: the model gives {v}"
assert 0.95e6 < 12 * S["credit"][0] < 1e6, "almost a million won"
assert 1.45e6 < runs["ten"]["inc"] < 1.5e6, "almost one and a half million won a month"
assert 48 < even < 54, "after a little more than four years"
assert 1000 * runs["savings"]["l"] < 400, "fewer than four hundred"
assert all(a >= b for a, b in zip(S["lapse"], S["lapse"][1:])), "and fewer after that"
assert max(D["month"]["each"]) - min(D["month"]["each"]) < 0.01 > abs(D["month"]["each"][0] - D["month"]["end"])
for t in (60, 120, 240):  # the tax on a cancellation is the credits so far, and the same share of the growth
    back, growth = sum(S["credit"][:t]), S["av"][t] - S["paid"][t]
    assert abs(S["tax"][t] - back - tax["other_income_tax_rate"] * growth) < 0.01
assert len(set(S["l"][n : n + 12 * S["guar"]])) == 1 and not any(S["leave"][n:]), "nobody leaves for ten years"
assert S["alive"][n + 119] < S["alive"][n], "while people still die"
assert abs(sum(worth) - 11 / 24 - D["price"]["factor"]) < 1e-9, "the bars add up to the price"
assert abs(F["paid"] - charges + interest - F["fund"]) < 0.01, "paid in, less charges, plus interest"
assert D["6"]["av"] < D["6"]["fund"] and F["fund"] > D["floor_fund"], "the guarantee counts at point 6, not at point 1"
spread = [abs(inc[k] / inc["base"] - 1) for k in ("woman", "newer", "twenty")]
assert max(spread) < 0.07 < 0.29 < min(inc["three"] / inc["base"] - 1, 1 - inc["minimum"] / inc["base"]), (
    "next to the rate, the rest is small"
)
assert all(all(v) for v in D["checks"].values()), "a check of the model fails"
json.dump(D, open("data.json", "w"), default=float)
