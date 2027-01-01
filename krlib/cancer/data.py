"""Runs Cancer_KR_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/Cancer_KR_S"""

import json, sys
import modelx as mx

LUMP = ("DIAG_HIGH", "DIAG_GEN", "DIAG_MINOR", "DIAG_SIMILAR")  # the four groups, as the narrator counts them
CARE = ("TREAT", "SURGERY", "HOSP")
ACCOUNT = ("DEATH", "LAPSE")  # what was saved up for the policy, paid out at a death or a late lapse
YEARS = range(1, 7)  # years since the diagnosis: one to five, then all later ones

m = mx.read_model(sys.argv[1])
P = m.Projection
p = P[1]  # male 40, 30,000,000 won, 45,000 won a month for 20 years, covered to 100
n = p.proj_len()
D = dict(cells=len(P.cells), n=n, age=p.issue_age(), premium=p.premium_mth_pp(), rate=p.prem_int_rate)
for key, f in dict(
    healthy="pols_healthy",
    minor="pols_minor",
    waived="pols_waived",
    first="diag_first",
    dead="pols_death",
    lapsed="pols_lapse",
    prem="premiums",
    exp="expenses",
    cexp="claim_expenses",
    comm="commissions",
    net="net_cf",
).items():
    D[key] = [p.cells[f](t) for t in range(n)]
D["claims"] = {k: [p.claims(t, k) for t in range(n)] for k in LUMP + CARE + ACCOUNT}
stay = [D["healthy"][t] - D["first"][t] if t < n - 1 else 0 for t in range(n)]  # never diagnosed, at the end of month t
D["dead_healthy"] = [v * p.mort_rate_mth(t) for t, v in enumerate(stay)]
D["lapsed_healthy"] = [v * (1 - p.mort_rate_mth(t)) * p.lapse_rate_mth(t) for t, v in enumerate(stay)]
D["new"] = {k: p.cells[f](120) for k, f in zip(LUMP, ("diag_high", "diag_gen", "diag_minor", "diag_similar"))}
D["saved"] = p.av_pp(120)
D["dur"] = {k: [p.cells[f](240, y) for y in YEARS] for k, f in dict(waived="pols_waived_dur", minor="pols_minor_dur").items()}
D["hazard"] = [p.excess_hazard("general", y) for y in YEARS]
care = m.Data.care_table()
D["care"] = [  # a month, for each policy diagnosed
    dict(
        TREAT=p.treat_benefit() * care.loc[y, "treat_hazard_yr"] / 12 * p.treat_avail(y),
        SURGERY=(p.surg_open_amt() * care.loc[y, "surg_open_yr"] + p.surg_closed_amt() * care.loc[y, "surg_closed_yr"]) / 12,
        HOSP=p.hosp_daily() * care.loc[y, "hosp_adm_yr"] * care.loc[y, "hosp_days_adm"] / 12,
    )
    for y in YEARS
]
D["files"] = sorted(getattr(m.Data, r) for r in dir(m.Data) if r.endswith("_file"))
inc = m.Data.incidence_table()["inc_rate"]
D["inc"] = {s: {int(a): v for a, v in inc.loc[s].items()} for s in "MF"}
D["mp"] = m.Data.model_point_table().reset_index().astype(object).drop(columns="note").to_dict("records")


def fund(net):
    """the money left at the end of each month, with interest"""
    v, o = 0.0, []
    for x in net:
        o.append(v + x)
        v = o[-1] * (1 + D["rate"]) ** (1 / 12)
    return o


# The premium at which the money lasts to the end: a what-if, in memory only
what_if = mx.read_model(sys.argv[1], name="what_if").Projection


def left(premium):
    what_if.premium_mth_pp.formula = f"lambda: {premium!r}"
    q = what_if[1]
    return fund([q.net_cf(t) for t in range(n)])


x0, x1 = 66200.0, 66400.0
f0, f1 = left(x0), left(x1)
for _ in range(2):
    x0, f0, x1 = x1, f1, x1 - f1[-1] * (x1 - x0) / (f1[-1] - f0[-1])
    f1 = left(x1)
D["enough"] = x1
D["fund"] = dict(now=fund(D["net"]), enough=f1)

# The narrator says these, and scenes.py has a few of them typed in. If one fails, read both again.
in_force = lambda t: D["healthy"][t] + D["minor"][t] + D["waived"][t]
benefits = [sum(D["claims"][k][t] for k in LUMP + CARE) for t in range(n)]
year = lambda v, y: sum(v[12 * y - 12 : 12 * y])
tiers = m.Data.tier_table()
month = lambda y: sum(D["care"][y - 1].values())
said = dict(
    policy=[p.sex(), p.issue_age(), p.expiry_age(), p.pay_term(), p.sum_assured(), p.premium_mth_pp()]
    == ["M", 40, 100, 20, 30000000, 45000],
    groups=[round(100 * p.benefit_ratio(k)) for k in ("high", "general", "minor", "similar")] == [100, 100, 60, 20],
    waits=[p.tier_wait_months(k) for k in ("high", "general", "minor", "similar")] == [3, 3, 3, 0],
    half=[p.reduction_factor(t) for t in (0, 11, 12)] == [0.5, 0.5, 1],
    waiver=p.waiver_trigger() == "cancer_diag",
    care=[p.treat_benefit(), p.surg_open_amt(), p.surg_closed_amt(), p.hosp_daily(), p.hosp_day_cap()]
    == [10000000, 5000000, 1000000, 50000, 180],
    nothing_back=all(p.cv_pp(t) == 0 for t in range(240)) and p.cv_pp(240) > 0,
    at_40=round(D["inc"]["F"][40] / D["inc"]["M"][40], 2) == 2.52,
    at_80=round(D["inc"]["M"][80] / D["inc"]["F"][80], 2) == 2.44,
    a_million=940000 < month(1) < 1000000,
    after_five=18000 < month(6) < 20000,
    months=n - 1 == 720,
    seventy_eight=round(100 * in_force(120)) == 78 and p.age(120) == 50,
    almost_all_pay=(D["healthy"][120] + D["minor"][120]) / in_force(120) > 0.98,
    paid_out_at_death=D["claims"]["DEATH"][120] == D["saved"] * D["dead"][120] and D["claims"]["LAPSE"][120] == 0,
    given_up=round(1000 * sum(D["lapsed_healthy"])) == 313,
    most_before_sixty=sum(D["lapsed_healthy"][:240]) > 0.69 * sum(D["lapsed_healthy"]),
    never=round(1000 * (sum(D["dead_healthy"]) + D["healthy"][n - 1])) == 411,
    diagnosed=round(1000 * sum(D["first"])) == 276,
    four_of_five=0.79 < sum(D["first"][240:]) / sum(D["first"]) < 0.81,
    more_in=year(D["net"], 1) < 0 and all(year(D["net"], y) > 0 for y in range(2, 21)) and all(year(D["net"], y) < 0 for y in range(21, 61)),
    four_fifths=0.79 < sum(benefits[240:]) / sum(benefits) < 0.81,
    rate=D["rate"] == 0.025,
    seventy_six=[t // 12 + 40 for t in range(240, n) if D["fund"]["now"][t] < 0][0] == 76,
    sixty_six=(round(D["enough"]), round(f1[-1])) == (66289, 0),
)
assert all(said.values()), [k for k, v in said.items() if not v]
assert all(abs(in_force(t) - in_force(t + 1) - D["dead"][t] - D["lapsed"][t]) < 1e-9 for t in range(n - 1))
json.dump(D, open("data.json", "w"), default=float)
