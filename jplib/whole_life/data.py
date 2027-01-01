"""Runs WholeLife_JP_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/WholeLife_JP_S
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too.
"""

import json, os, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
D = {}


def values(p):
    """the contract's values, one for each anniversary d"""
    r = range(p.proj_years())
    return dict(
        prem=p.premium_pp(),
        polval=[p.prosp_val_pp(d) for d in r],  # the policy value
        full=[p.pol_val_pp(d) for d in r],  # less the surrender charge: the full surrender value
        cv=[p.cv_pp(d) for d in r],  # the surrender value paid
        paid=[p.cum_prem_pp(d) for d in r],  # premiums paid
    )


def run(p):
    """the cash flows, one for each month t, for one policy issued"""
    r = range(p.proj_len())
    d = {k: [p.cells[c](t) for t in r] for k, c in dict(pif="pols_if", surge="pols_lapse_spike").items()}
    d |= {k: [p.cells[c](t) for t in r] for k, c in dict(prem="premiums", comm="commissions", net="net_cf").items()}
    d["exp"] = [p.expenses(t) + p.claim_expenses(t) for t in r]
    d["death"] = [p.claims(t, "DEATH") for t in r]
    d["surr"] = [p.claims(t, "LAPSE") for t in r]
    d["cvm"] = [p.cv_at_m(t + 1) for t in r]  # the surrender value at the end of the month
    return d


def unpaid(p, s):
    """the automatic loan of an owner who pays s premiums and then stops: value, loan and what the next one needs"""
    n = p.apl_fail_year(s)
    r = range(n + 2)
    return dict(
        ends=n,
        lent=p.apl_advances(s),
        val=[p.apl_test_val(d) for d in r],
        loan=[p.loan_apl_pp(d, s) for d in range(n + 1)],
        need=p.loan_apl_pp(n, s) + p.apl_advance_due(n) * (1 + p.i_loan) if n < p.prem_term() else None,
    )


low, full = P[1], P[2]  # the same person and cover, with the low surrender value and with the full one
D["low"], D["full"] = values(low), values(full)
D["cf"] = run(low)
D["five"] = unpaid(P[5], 4)  # stops after four premiums
D["one_low"], D["one_full"] = unpaid(P[5], 1), unpaid(P[6], 1)  # stops after one, at 70% of the value and at all of it
D["q"] = {a: low.mort_rate_at_age(a) for a in range(30, low.omega_age() + 1)}
D["calc"] = dict(
    epv=low.epv_death(40),
    cover=low.sum_assured() * low.epv_death(40),
    ann=low.annuity_due(40, 5),
    np=low.prem_net_level_pp(),
    prems=low.prem_net_level_pp() * low.annuity_due(40, 5),
    polval=low.prosp_val_pp(10),
    charge=low.surr_charge_pp(10),
    full=low.pol_val_pp(10),
    cv=low.cv_pp(10),
)
D["rates"] = dict(int=low.i_cv, loan=low.i_loan, charge=low.acq_dedn_rate, k=low.low_cv_rate(), surge=low.lapse_spike())
D["mp"] = json.loads(m.Data.model_point_table().to_json(orient="index"))

L, F, C, N = D["low"], D["full"], D["cf"], len(D["cf"]["pif"])
SA, W = low.sum_assured(), L["polval"]
risk = lambda d: D["q"][30 + d] * (
    SA - W[d + 1]
)  # one year's cost of the risk: the benefit less the value already there
D["risk"] = [risk(d) for d in range(len(W) - 1)]
SAID = {
    "premium 175 thousand": (L["prem"] / 1000, 175),
    "risk at 30, three thousand": (risk(0) / 1000, 3),
    "seventy percent": (100 * D["rates"]["k"], 70),
    "sixteen percent lower": (100 * (1 - L["prem"] / F["prem"]), 16),
    "from 2 million": (L["full"][15] * 0.7 / 1e6, 2),
    "to 2.9 million": (L["cv"][15] / 1e5, 29),
    "from 78% of the premiums": (70 * L["full"][15] / L["paid"][15], 78),
    "to 112%": (100 * L["cv"][15] / L["paid"][15], 112),
    "cover to come 2.7 million": (D["calc"]["cover"] / 1e5, 27),
    "premiums to come 856 thousand": (D["calc"]["prems"] / 1000, 856),
    "surrender value 1.3 million": (L["cv"][10] / 1e5, 13),
    "fifteen percent leave": (100 * D["rates"]["surge"], 15),
    "949 months": (N, 949),
    "up to 109": (low.age(N - 1), 109),
    "34 thousand more a year": ((F["prem"] - L["prem"]) / 1000, 34),
    "half a million less": ((F["paid"][15] - L["paid"][15]) / 1e5, 5),
    "thirteen more years": (D["one_full"]["ends"] - 1, 13),
    "just one": (D["one_low"]["ends"] - 1, 1),
    "three quarters after year 40": (100 * sum(C["death"][480:]) / sum(C["death"]), 76),
}
SHOWN = {
    "interest 1.468%": (1e5 * D["rates"]["int"], 1468),
    "loan interest 2.75%": (1e4 * D["rates"]["loan"], 275),
    "charge 0.9%": (1000 * D["rates"]["charge"], 9),
    "epv 0.5474": (1e4 * D["calc"]["epv"], 5474),
    "annuity 4.845": (1000 * D["calc"]["ann"], 4845),
    "net premium 176,619": (D["calc"]["np"], 176619),
    "a third of the charge left": (100 * D["calc"]["charge"] / (D["rates"]["charge"] * SA), 33),
    "death benefit 5,000,000": (SA, 5000000),
    "premium 175k": (C["prem"][168] / C["pif"][168] / 1000, 175),
    "four years paid, eight lent": (D["five"]["lent"], 8),
    "ends after 12 years": (D["five"]["ends"], 12),
    "one lent": (D["one_low"]["lent"], 1),
    "thirteen lent": (D["one_full"]["lent"], 13),
    "full value gives the premiums back in year 21": (next(d for d in range(1, 60) if F["cv"][d] >= F["paid"][d]), 21),
}  # typed into scenes.py
mp = lambda k: [D["mp"][k][c] for c in ("sex", "issue_age", "sum_assured", "low_cv", "pua_year", "dividend_type")]
assert mp("1") == ["M", 30, SA, True, 0, "none"] and mp("2") == [
    "M",
    30,
    SA,
    False,
    0,
    "none",
], "the cards of points 1, 2"
assert mp("4") == ["F", 45, 1e7, False, 10, "none"] and mp("9") == [
    "M",
    60,
    3e6,
    True,
    0,
    "five_year",
], "the cards of points 4, 9"
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
assert all(L["cv"][d] == F["cv"][d] for d in range(15, 79)), "both types are worth the same from year 15"
assert all(
    F["cv"][d] - F["paid"][d] > L["cv"][d] - L["paid"][d] for d in range(1, 15)
), "the full value is better for who leaves early"
assert all(W[d + 1] > W[d] for d in range(15, len(W) - 1)), "interest alone pays for the risk from 45 on"
assert all(
    abs(W[d + 1] - W[d] - (W[d] * low.i_cv - risk(d))) < 1 for d in range(15, len(W) - 1)
), "value = interest - risk"
assert sum(1 for s in C["surge"] if s) == 1 and C["surge"][180] > 0, "the surge is in month 180 alone"
assert (
    L["prem"] == D["mp"]["5"]["premium_annual"] == D["mp"]["6"]["premium_annual"]
), "points 5 and 6 differ in the cut alone"
assert all(
    P[k].check_pols_roll_fwd() and P[k].check_loan_roll_fwd() and P[k].check_net_cf() for k in (1, 2, 5, 6)
), "a roll-forward check fails"
assert len([f for f in dir(m.Data) if f.endswith("_file")]) == 3, "three input files"
json.dump(D, open("data.json", "w"), default=float)
print(os.path.getsize("data.json"), "bytes;", len(D["mp"]), "model points")
