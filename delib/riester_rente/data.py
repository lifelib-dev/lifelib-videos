"""Runs Riester_DE_S and writes data.json, every model figure of the video. Usage: python data.py PATH_TO/Riester_DE_S

Model point 1 is the contract of the video, and points 4, 7, 11 and 13 run as shipped too. delib does not ship the
lines of the scene on the guarantee: they are points 1, 11 and 13, with the interest rate moved in memory.

It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too.
"""

import json
import sys

import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
p = P[1]
K, T, N = p.k_conv(), p.t_conv(), p.proj_len()  # the year and the month of the first payment, and the number of months
R, Y = range(N), range(K)
points, rates = m.Data.model_point_table().copy(), m.Data.surplus_scenario().copy()
D = dict(cells=len(P.cells), points=len(points))

# ---------- the contract of the video ----------
# three years are behind it. What was paid in then is one number in the model; these are its two parts, hers and the
# state's: 4% of a pay that grew by 2% a year, less the allowances, and two allowances, as the third is still to come
ent = p.zulage_entitlement_pp(0)
before = dict(own=sum(P.mindest_rate * p.income_init() / 1.02**j - ent for j in (1, 2, 3)), state=2 * ent)
assert abs(sum(before.values()) - p.guar_pp_init()) < 0.01, "what was paid in before"
zul = [p.zulage_pp(k) for k in range(K + 1)]
D["1"] = S = dict(
    K=K,
    T=T,
    n=N,
    age0=p.age(0),
    signed=p.issue_age(),
    dur=p.duration_init(),
    # by year, per contract
    pay=[p.income_ref(k) for k in Y],
    own=[p.eigenbeitrag_pp(k) for k in Y],
    due=[p.zulage_entitlement_pp(k) for k in Y],  # what the state adds for that year, which it pays a year later
    zul=zul,  # and what it pays in that year
    charge=[p.acq_charge_pp(k) + p.admin_charge_pp(k) for k in range(K + 1)],
    interest=[p.int_credited_pp(k) for k in Y],
    av=[p.av_total_pp(k) for k in range(K + 1)],  # the account, when the year starts
    guar=[p.guar_pp(k) for k in range(K + 2)],  # everything paid in by then, which is what the guarantee covers
    state=[before["state"] + sum(zul[:k]) for k in range(K + 2)],  # the state's part of it
    rate=p.decl_rate(0),
    # by month, for one contract at the start
    l=[p.pols_if(t) for t in range(N + 1)],
    die=[p.pols_death(t) for t in R],
    leave=[p.pols_lapse(t) for t in R],
    move=[p.pols_transfer(t) for t in R],
    paid=[p.pols_annuity_pay(t) for t in R],
    prems=[p.premiums(t) for t in R],
    zuls=[p.zulagen(t) for t in R],
    db=[p.claims(t, "DEATH") for t in R],
    sv=[p.claims(t, "LAPSE") for t in R],
    tv=[p.claims(t, "TRANSFER") for t in R],
    lump=[p.claims(t, "LUMPSUM") for t in R],
    ann=[p.claims(t, "ANNUITY") for t in R],
    exp=[p.expenses(t) + p.commissions(t) for t in R],
    net=[p.net_cf(t) for t in R],
    rates=[[f(12 * k) for k in Y] for f in (p.lapse_rate, p.transfer_rate, p.mort_rate)],
)
assert len({p.decl_rate(k) for k in Y}) == 1 and not any(p.claims(t, "COMMUTATION") for t in R)
D["conv"] = C = dict(
    account=p.account_conv_pp(),
    extra=p.slueb_pp() + p.bewres_pp(),  # the last bonus, and a share of the insurer's reserves
    guar=p.guar_pp(K + 1),
    capital=p.capital_conv_pp(),
    cash=p.teilkapital_pp(),
    rest=p.annuity_capital_pp(),
    promised=p.rentenfaktor_guar(),
    current=p.rentenfaktor_curr(),
    applied=p.rentenfaktor_applied(),
    month=p.annuity_month_pp(),
    certain=p.rentengarantie_years(),
)
# an exit in the year before she is sixty
k = 60 - p.age(0) - 1
D["exit"] = E = dict(
    k=k, av=p.av_total_pp(k + 1), cancel=p.cv_pp(k), move=p.transfer_value_pp(k), state=S["state"][k + 1]
)
assert abs(p.db_pp(k) - E["av"]) < 1e-9 and abs(E["av"] - S["av"][k + 1]) < 1e-9, "the exits are paid the account"

# ---------- shipped points: a mother of two with low pay, someone who pays half, and the guarantee at work ----------
q, h = P[4], P[7]
D["4"] = dict(pay=q.income_ref(0), own=q.eigenbeitrag_pp(0), due=q.zulage_granted_pp(0), sex=q.sex())
D["7"] = dict(own=h.eigenbeitrag_pp(0), due=h.zulage_granted_pp(0), full=h.mindesteigenbeitrag_pp(0))
case = lambda q: dict(
    signed=q.issue_age(),
    start=q.rentenbeginn_age(),
    sex=q.sex(),
    rate=q.decl_rate(0),
    account=q.account_conv_pp(),
    guar=q.guar_pp(q.k_conv() + 1),
    gap=q.garantieluecke_conv_pp(),
)
D["cases"] = cases = {i: case(P[i]) for i in (1, 11, 13)}
checks = [c for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]
D["checks"] = {i: [getattr(P[i], c)() for c in checks] for i in (1, 4, 7, 11, 13)}


# ---------- runs that delib does not ship: the same three contracts at other interest rates ----------
def run(i, rate):
    """the account when the pension starts, for each euro paid in"""
    b = rates.copy()
    b.loc[(points.loc[i, "scenario_id"], slice(None)), "decl_rate"] = rate
    m.Data.surplus_scenario = b
    v = P[i].account_conv_pp() / P[i].guar_pp(P[i].k_conv() + 1)
    m.Data.surplus_scenario = rates
    return v


X = [r / 400 for r in range(15)]  # 0% to 3.5%
D["lines"] = dict(x=X, y={i: [run(i, x) for x in X] for i in (1, 11, 13)})
for i, c in cases.items():
    assert (
        abs(run(i, c["rate"]) - c["account"] / c["guar"]) < 1e-12
    ), "the runs must leave the shipped points as they were"

# ---------- what the narration says, and what is typed into scenes.py ----------
total = {k: sum(S[k]) for k in ("prems", "zuls", "db", "sv", "tv", "lump", "ann", "exp")}
total["in"] = total["prems"] + total["zuls"]
total["out"] = sum(total[k] for k in ("db", "sv", "tv", "lump", "ann", "exp"))
D["total"] = total
child = S["due"][0] - P.grundzulage
SAID = {
    "a woman of fifty": (S["age0"], 50),
    "forty-two thousand euros a year": (S["pay"][0] / 1000, 42),
    "twelve hundred and five euros": (S["own"][0], 1205),
    "four hundred and seventy-five": (S["due"][0], 475),
    "a hundred and seventy-five for her": (P.grundzulage, 175),
    "three hundred for the child": (child, 300),
    "at sixty-seven": (S["age0"] + K, 67),
    "four percent of last year's pay": (100 * P.mindest_rate, 4),
    "twenty thousand euros a year": (D["4"]["pay"] / 1000, 20),
    "pays just sixty": (D["4"]["own"], 60),
    "seven hundred and seventy-five": (D["4"]["due"], 775),
    "two point three percent a year": (1000 * S["rate"], 23),
    "almost forty-six thousand": (C["account"] / 1000, 46),
    "up to thirty percent in cash": (100 * C["cash"] / C["capital"], 30),
    "thirteen thousand seven hundred": (C["cash"] / 100, 137),
    "ninety-three euros a month": (C["month"], 93),
    "the first ten years": (C["certain"], 10),
    "eight input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 8),
    "month two hundred and four": (T, 204),
    "twenty-nine euros a month": (C["promised"], 29),
    "732 months": (N, 732),
    "up to age 110": (S["age0"] + N / 12 - 1, 110),
    "forty-one have ended with a death": (1000 * sum(S["die"][:T]), 41),
    "seventy-six were cancelled": (1000 * sum(S["leave"]), 76),
    "a hundred and fifteen have moved": (1000 * sum(S["move"]), 115),
    "768 reach the pension": (1000 * S["l"][T], 768),
    "signed at fifty-seven": (cases[11]["signed"], 57),
    "interest at half a percent": (1000 * cases[11]["rate"], 5),
    "she takes her pension at 67 too": (cases[11]["start"], 67),
    "518 euros are missing": (cases[11]["gap"], 518),
    "for seventeen years": (K, 17),
    "twenty-nine thousand euros come in": (total["in"] / 1000, 29),
    "almost thirty-seven thousand go out": (total["out"] / 1000, 37),
    "the four thousand already there": (S["av"][0] / 1000, 4),
}
SHOWN = {
    "signed three years ago": (S["dur"], 3),
    "a limit of €2,100": (P.foerder_ceiling, 2100),
    "a minimum of €60": (P.sockelbeitrag, 60),
    "half for half": (200 * D["7"]["own"] / D["7"]["full"], 100),
    "and half of the state's money": (200 * D["7"]["due"] / S["due"][0], 100),
    "2.5% at the start": (1000 * P.acq_charge_rate, 25),
    "of all planned payments, 33,600 euros": (p.beitragssumme(), 33600),
    "over five years": (P.acq_charge_years, 5),
    "4% of each payment": (100 * P.admin_charge_prem_rate, 4),
    "€12 a year": (P.admin_charge_fixed, 12),
    "a cancellation costs 2%": (100 * P.stornoabzug_rate, 2),
    "a move costs €50": (P.transfer_charge, 50),
    "point 4 is a woman": (D["4"]["sex"] == "F", 1),
    "point 13 is a man": (cases[13]["sex"] == "M", 1),
    "who signed at 60": (cases[13]["signed"], 60),
    "and starts at 62": (cases[13]["start"], 62),
    "33 euros are missing": (cases[13]["gap"], 33),
    "point 10 stops after three years": (P[10].bfs_year(), 3),
}  # typed into scenes.py
for k_, (v, said) in (SAID | SHOWN).items():
    assert round(v) == round(said), f"{k_}: the model gives {v}"
assert 45500 < C["account"] < 46000 and 36500 < total["out"] < 37000, "almost"
assert P.zulage_lag == 1, "the state's money comes a year late"
assert S["due"][1] - S["due"][2] == child and all(d == P.grundzulage for d in S["due"][2:]), "in two years, no child"
assert all(a < b for a, b in zip(S["own"][:12], S["own"][1:13])), "her own share goes up"
assert S["charge"][0] > S["interest"][0] and S["charge"][1] > S["interest"][1], "the charges are higher at first"
assert S["av"][0] < S["guar"][0] and S["av"][K] > S["guar"][K], "less than was paid in at first, and more at the end"
assert C["current"] < C["promised"] == C["applied"] and C["capital"] == C["account"] > C["guar"]
assert abs(S["av"][K] + zul[K] - S["charge"][K] + C["extra"] - C["account"]) < 1e-6, "the account at 67"
assert abs(S["av"][0] + S["own"][0] + zul[0] - S["charge"][0] + S["interest"][0] - S["av"][1]) < 1e-9, "a year"
assert not any(S["leave"][T:]) and not any(S["move"][T:]), "nobody leaves after 67"
assert len(set(S["paid"][T : T + 120])) == 1 and S["l"][T + 119] < S["l"][T], "ten years, even if she dies"
assert S["paid"][T + 120 :] == S["l"][T + 120 : N], "and then only those who are"
assert not any(S["prems"][T:]) and not any(S["prems"][t] for t in R if t % 12) and sum(S["lump"]) == S["lump"][T]
assert sum(round(1000 * v) for v in (sum(S["die"][:T]), sum(S["leave"]), sum(S["move"]), S["l"][T])) == 1000
assert all(all(v) for v in D["checks"].values()), "a check of the model fails"
json.dump(D, open("data.json", "w"), default=float)
