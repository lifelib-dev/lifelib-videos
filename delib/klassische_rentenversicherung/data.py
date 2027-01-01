"""Runs RV_DE_S and writes data.json, every model figure of the video. Usage: python data.py PATH_TO/RV_DE_S

Model point 1 is the contract of the video. delib does not ship the other two runs, which are point 1 with its entries
in the model point table changed in memory: delib's own low rates, and a man who stops paying after ten years.

It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too.
"""

import json
import sys

import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
p = P[1]
points = m.Data.model_point_table()
point, charge = points.loc[1], m.Data.charge_table().loc[points.loc[1, "charge_id"]]["value"]
param = m.Data.param_table()["value"]
D = dict(cells=len(P.cells), points=len(points))

# ---------- the contract of the video ----------
n, N = int(point["aufschub_y"]), p.proj_len()  # the years of saving, and the months of the projection
T, K, R = 12 * n, range(n), range(N)  # T is the month of the first pension payment
D["1"] = S = dict(
    n=N,
    T=T,
    sex=point["sex"],
    age0=int(point["issue_age"]),
    term=int(point["prem_term_y"]),
    guar=int(point["rgz_years"]),
    prem=p.prem_pp(0),
    # all contracts, month by month: in force, drawing a pension, the exits, and the money
    l=[p.pols_if(t) for t in R] + [0.0],
    pens=[p.pols_annuity(t) for t in R],
    die=[p.pols_death(t) for t in R],
    leave=[p.pols_lapse(t) for t in R],
    prems=[p.premiums(t) for t in R],
    incs=[p.annuity_payments(t) for t in R],
    db=[p.claims(t, "DEATH") for t in R],
    sv=[p.claims(t, "LAPSE") for t in R],
    lump=[p.claims(t, "COMMUTATION") for t in R],
    exp=[p.expenses(t) for t in R],
    net=[p.net_cf(t) for t in R],
    # one contract, at the end of each year up to 67: the two accounts, and what it pays on a death and a cancellation
    V=[p.av_pp_at(k, "AFT_INT") for k in K],
    A=[p.av_sur_pp_at(k, "AFT_INT") for k in K],
    paid=[p.prem_cum_pp(k) + p.prem_pp(k) for k in K],
    dead=[p.db_pp(k) for k in K],
    cash=[p.cv_pp(k) for k in K],
    early=p.cv_tariff_pp(0),  # a cancellation in the first year, without the floor of the law
    # and what moves in each year
    saved=[p.prem_to_av_pp(k) for k in K],
    interest=[p.int_credited_pp(k) for k in K],
    bonus=[p.bonus_credited_pp(k) for k in K],
    sale=[p.charge_acq_pp(k) for k in K],
    lapse=[p.lapse_rate(12 * k) for k in K],
    guaranteed=p.int_rate_guar(),
    declared=p.decl_rate(0),
)
assert len({p.decl_rate(k) for k in K}) == 1 and not any(p.charge_from_av_pp(k) for k in K)
paid = S["paid"][-1]
D["made"] = F = dict(
    paid=paid,
    charges=paid - sum(S["saved"]),
    interest=sum(S["interest"]),
    bonus=sum(S["bonus"]),
    V=S["V"][-1],
    A=S["A"][-1],
)

# ---------- at 67: from the savings to the pension ----------
pension = lambda q: dict(
    capital=q.capital_conv_pp(),
    hidden=q.val_reserve_pp(),
    applied=q.annuity_rate_appl(),
    current=q.annuity_rate_curr(),
    promised=q.annuity_rate_guar(),
    guar=q.annuity_guar_mth_pp(),
    sur=q.annuity_sur_mth_pp(n),
    pension=q.annuity_pp(T),
    V=q.av_pp_at(n - 1, "AFT_INT"),
)
D["67"] = C = pension(p)
D["floor"] = S["V"][-1] * C["promised"] / 10_000  # his guaranteed savings at the guaranteed factor
D["reach"] = dict(
    all=p.pols_surv_rb(), money=p.pols_commutation(T - 1), pension=p.pols_annuitization(T - 1), share=point["kapitalwahl_rate"]
)

# ---------- one year, for the two clocks: one whose rounded figures add up, in both accounts and among the people ----------
k = 14
D["year"] = dict(
    k=k,
    V0=p.av_pp(k),
    A0=p.av_sur_pp(k),
    saved=p.prem_to_av_pp(k),
    interest=p.int_credited_pp(k),
    bonus=p.bonus_credited_pp(k),
    V1=p.av_pp(k + 1),
    A1=p.av_sur_pp(k + 1),
    cash=p.cv_pp(k),
    dead=p.db_pp(k),
)

# ---------- shipped points that the model scene names ----------
old, low = P[6], P[13]
D["old"] = dict(guaranteed=old.int_rate_guar(), declared=old.decl_rate(20), bonus=old.bonus_rate(20))
checks = [c for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]
D["checks"] = {i: [getattr(P[i], c)() for c in checks] for i in (1, 2, 6, 13)}
SHOWN = {
    "nine checks": (len(checks), 9),
    "point 2 pays 50,000 at once": (P[2].prem_pp(0), 50_000),
    "point 6 was signed in 2005": (points.loc[6, "issue_year"], 2005),
    "point 6 is guaranteed 2.75%": (10_000 * old.int_rate_guar(), 275),
    "point 13 is guaranteed 60,000": (low.capital_conv_pp(), 60_000),
    "point 13 is guaranteed a factor of 27": (low.annuity_rate_appl(), 27),
    "4% of each premium": (1000 * charge["beta_rate"], 40),
    "0.2% of the savings": (10_000 * charge["gamma_rate"], 20),
    "the sale spread over five years": (charge["alpha_spread_years"], 5),
    "2% less on a cancellation": (1000 * charge["stornoabzug_rate"], 20),
    "hidden reserves of 1.5%": (1000 * param["val_reserve_rate"], 15),
    "surplus of 12% on the pension": (1000 * param["sur_ann_rate"], 120),
}
assert low.capital_gross_pp() + low.val_reserve_pp() < 60_000 and low.annuity_rate_curr() < 27, "both guarantees bind"
even = next(k for k in K if S["cash"][k] >= S["paid"][k])

# ---------- runs that delib does not ship: point 1, with its entries changed ----------


def run(**change):
    table = points.copy()
    for name, v in change.items():
        table.loc[1, name] = v
    m.Data.model_point_table = table
    return pension(P[1]) | dict(declared=P[1].decl_rate(0))


D["runs"] = runs = dict(
    low=run(decl_scenario_id="low", rf_scenario_id="low"),
    stop=run(pup_year=11),  # the eleventh year is the first one without a premium
)
assert {c: v for c, v in run().items() if c != "declared"} == C, "the runs must leave point 1 as it was"

# ---------- what the narration says, and what is typed into scenes.py ----------
flows = {c: sum(S[c]) for c in ("prems", "incs", "db", "sv", "lump", "exp")}
D["total"] = flows | dict(out=sum(flows.values()) - flows["prems"])
SAID = {
    "a man of fifty": (S["age0"], 50),
    "until sixty-seven": (S["age0"] + n, 67),
    "three thousand euros": (S["prem"], 3000),
    "a pension of 214 euros a month": (C["pension"], 214),
    "one percent guaranteed": (10_000 * S["guaranteed"], 100),
    "2.55 percent declared": (10_000 * S["declared"], 255),
    "an older contract with 2.75": (10_000 * D["old"]["guaranteed"], 275),
    "two and a half percent for the sale": (1000 * charge["alpha_rate"], 25),
    "seventeen premiums": (S["term"], 17),
    "sixteen hundred are saved": (S["saved"][0] / 100, 16),
    "the interest pays for the charges": (F["interest"] / F["charges"], 1),
    "a gain of almost 8,000": ((F["V"] + F["A"] - paid) / 1000, 8),
    "which is the surplus": (F["A"] / 1000, 8),
    "less than he has paid in for eight years": (even, 8),
    "133 euros after ten years of premiums": (runs["stop"]["pension"], 133),
    "at least twenty-eight": (C["promised"], 28),
    "new customers get thirty-two": (C["current"], 32),
    "so he does too": (C["applied"], 32),
    "191 euros a month guaranteed": (C["guar"], 191),
    "surplus adds twenty-three": (C["sur"], 23),
    "three in ten take the money": (10 * D["reach"]["share"], 3),
    "the first ten years are guaranteed": (S["guar"], 10),
    "eight input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 8),
    "852 months": (N, 852),
    "up to age 121": (S["age0"] + N / 12, 121),
    "in month 204": (T, 204),
    "about 485 are cancelled": (1000 * sum(S["leave"][:T]), 485),
    "thirty-five end with a death": (1000 * sum(S["die"][:T]), 35),
    "480 reach sixty-seven": (1000 * D["reach"]["all"], 480),
    "seven in ten take the pension": (10 * D["reach"]["pension"] / D["reach"]["all"], 7),
    "143 euros on the day he signed": (D["floor"], 143),
    "two thirds of it": (300 * D["floor"] / C["pension"], 200),
    "170 with lower rates": (runs["low"]["pension"], 170),
    "more than fifty years of pensions": ((N - T) / 12 // 10, 5),
    "36 thousand euros come in": (flows["prems"] / 1000, 36),
    "45 thousand go out": (D["total"]["out"] / 1000, 45),
}
for name, (v, said) in (SAID | SHOWN).items():
    tolerance = abs(said) * 0.02 if name in ("the interest pays for the charges", "two thirds of it") else 0.5
    assert abs(v - said) <= tolerance, f"{name}: the model gives {v}"
assert F["V"] + F["A"] - paid < 8000 and F["A"] < 8000, "almost eight thousand"
assert S["sale"][0] > 0 and not any(S["sale"][1:]), "the sale comes out of the first premium alone"
assert S["lapse"][11] > S["lapse"][10] and S["lapse"][11] > S["lapse"][12], "a jump in year twelve"
assert D["old"]["bonus"] == 0, "nothing extra for the older contract"
assert runs["low"]["V"] == S["V"][-1], "lower rates leave the guaranteed savings as they are"
assert runs["low"]["applied"] == C["promised"] > runs["low"]["current"], "with lower rates, the guaranteed factor counts"
assert not any(S["leave"][T:]) and len(set(S["pens"][T : T + 120])) == 1 and S["l"][T + 119] < S["l"][T]
assert sum(S["net"]) < 0, "more goes out than comes in"
assert all(map(all, D["checks"].values())), "a check of the model fails"
json.dump(D, open("data.json", "w"), default=float)
