"""Runs Annuity_JP_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/Annuity_JP_S
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit lines.json or scenes.py too.
"""

import json, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
D = dict(cells=len(P.cells), points=len(m.Data.model_point_table()))

# 1 the contract of the video, paid for ten years; 9 the same contract, paid for life
p, q = P[1], P[9]
n, N = p.annuitisation_t(), p.proj_len()  # the month of the first payment, and the number of months
D["1"] = S = dict(
    n=N,
    T=n,
    sex=p.sex(),
    age0=p.issue_age(),
    term=p.premium_term_y(),
    gap=p.defer_gap_y(),
    prem_pp=p.premium_pp(),
    k=p.payout_term_y(),
    B=p.annuity_amount_pp(),
    l=[p.pols_if(t) for t in range(N + 1)],
    alive=[p.lives_if(t) for t in range(N + 1)],
    die=[p.pols_death(t) for t in range(N)],
    leave=[p.pols_lapse(t) for t in range(N)],
    prem=[p.premiums(t) for t in range(N)],
    inc=[p.claims(t, "ANNUITY") for t in range(N)],
    db=[p.claims(t, "DEATH") for t in range(N)],
    sv=[p.claims(t, "LAPSE") for t in range(N)],
    exp=[p.expenses(t) for t in range(N)],
    cexp=[p.claim_expenses(t) for t in range(N)],
    comm=[p.commissions(t) for t in range(N)],
    net=[p.net_cf(t) for t in range(N)],
    # per contract, at the end of each month up to 65: the fund, what has been paid in, and what a surrender pays
    fund=[p.av_at_m(u) for u in range(n + 1)],
    paid=[p.db_at_m(u) for u in range(n + 1)],
    cash=[p.cv_at_m(u) for u in range(n)],
    lapse=[p.lapse_rate(12 * s) for s in range(n // 12)],
)
D["9"] = L = dict(
    n=q.proj_len(),
    B=q.annuity_amount_pp(),
    g=q.guar_term_y(),
    factor=q.annuity_due_life_factor(),
    fund=q.annuity_fund_pp(),
    alive=[q.lives_if(t) for t in range(n, q.proj_len(), 12)],  # at 65, 66 and so on
)

# where the fund at 65 comes from, adding up the yearly recursion of av_pp
load = interest = left = 0.0
for s in range(n // 12):
    a = p.av_pp_at(s, "AFT_PREM")
    b = p.av_pp_at(s, "AFT_INT")
    load += (p.premium_pp() if s < p.premium_term_y() else 0) - p.prem_to_av_pp(s)
    interest += b - a
    left += p.av_pp(s + 1) - b  # what those who died leave to the others, after their death benefit
D["made"] = F = dict(
    prem=p.premium_pp() * p.premium_term_y(), load=load, interest=interest, left=left, fund=p.av_pp(n // 12)
)
D["basis"] = R = {
    k: p.pricing_basis(k) for k in ("int_rate_defer", "int_rate_payout", "expense_loading", "annuitisation_charge")
}
D["due"] = p.annuity_due_factor()
checks = (
    "check_pols_roll_fwd",
    "check_lives_roll_fwd",
    "check_fund",
    "check_cv_cap",
    "check_annuity_total",
    "check_net_cf",
)
D["checks"] = [[getattr(x, c)() for c in checks] for x in (p, q)]

got = S["B"] * S["k"]
even = next(j for j in range(60) if L["B"] * (j + 1) > got)  # years after 65 until the income for life has paid more
SAID = {
    "a man of thirty": (S["age0"], 30),
    "180 thousand yen": (S["prem_pp"] / 1000, 180),
    "until sixty": (S["age0"] + S["term"], 60),
    "five more years": (S["gap"], 5),
    "from sixty-five": (S["age0"] + n / 12, 65),
    "638 thousand yen a year": (S["B"] / 1000, 638),
    "ten years": (S["k"], 10),
    "six and a half percent": (1000 * R["expense_loading"], 65),
    "one percent a year": (1000 * R["int_rate_defer"], 10),
    "5.4 million paid in": (F["prem"] / 1e5, 54),
    "almost 6.3 million at sixty-five": (F["fund"] / 1e5, 63),
    "one percent kept at sixty-five": (1000 * R["annuitisation_charge"], 10),
    "almost 6.4 million in all": (got / 1e5, 64),
    "eighteen percent more": (100 * (got / F["prem"] - 1), 18),
    "seven input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 7),
    "540 months": (N, 540),
    "up to seventy-five": (S["age0"] + N / 12, 75),
    "six percent cancel in the first year": (1000 * S["lapse"][0], 60),
    "three percent after ten": (1000 * S["lapse"][10], 30),
    "about 660 have cancelled": (100 * sum(S["leave"]), 66),
    "forty have died": (100 * sum(S["die"][:n]), 4),
    "about 300 reach the income": (10 * S["l"][n], 3),
    "281 thousand yen a year for life": (L["B"] / 1000, 281),
    "eighty-seven": (65 + even, 87),
    "about half reach eighty-seven": (10 * L["alive"][even] / L["alive"][0], 5),
}
SHOWN = {
    "a charge of 162,000 after one year": (S["fund"][12] - S["cash"][12], 162_000),
    "interest of 0.65%": (1e5 * R["int_rate_payout"], 650),
    "40% of the first premium": (100 * S["comm"][0] / S["prem"][0], 40),
    "2% of the others": (100 * S["comm"][12] / S["prem"][12], 2),
    "cancellations average 3.4%": (1000 * p.lapse_rate_mean("count"), 34),
    "point 5 takes one sum": (P[5].commute_rate(), 1),
    "point 6 pays 70% on death": (100 * P[6].db_ratio(), 70),
    "ten payments guaranteed for life": (L["g"], 10),
    "one contract, two incomes": (L["fund"], F["fund"]),
}  # typed into scenes.py
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == round(said), f"{k}: the model gives {v}"
assert F["fund"] < 6.3e6 and got < 6.4e6, "almost 6.3 million, and almost 6.4 million"
assert not any(S["cash"][:12]), "nothing back in the first year"
assert S["cash"][119] < S["fund"][119] and S["cash"][120] == S["fund"][120], "the charge fades away in ten years"
assert all(c <= v for c, v in zip(S["cash"], S["paid"])) and S["cash"][240:] == S["paid"][240:n], (
    "never more than paid in"
)
assert len(set(S["l"][n:N])) == 1 and S["alive"][N] < S["alive"][n], "the contracts stop falling while people still die"
assert sum(S["net"]) < 0, "more goes out than comes in"
assert all(map(all, D["checks"])), "a check of the model fails"
json.dump(D, open("data.json", "w"), default=float)
