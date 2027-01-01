"""Runs Cancer_JP_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/Cancer_JP_S"""

import json, sys
import modelx as mx

CARE = ("TREAT", "HOSP", "SURGERY", "OUTPATIENT", "ADVANCED")
SURVIVE = 0.70  # the five-year survival of the what-if, where the model reads 63.17% for men


def on_insitu(p, t):
    """the operations on carcinoma in situ, the only care that a policy draws without having been diagnosed with cancer"""
    return p.surg_mult() * p.base_amount() * p.surg_per_insitu * p.insitu_ev(t)


def per_diagnosis(p):
    """what a policy diagnosed with cancer costs on average, over the rest of the policyholder's life"""
    n = range(p.proj_len())
    first = sum(p.diag_first(t) for t in n)
    c = {k: sum(p.claims(t, k) for t in n) for k in ("DIAG",) + CARE}
    c["SURGERY"] -= sum(on_insitu(p, t) for t in n)
    return dict(
        cost={k: v / first for k, v in c.items()},
        years=sum(p.pols_cancer(t) for t in n) / first / 12,
        survive=p.surv_5y(),
    )


m = mx.read_model(sys.argv[1])
P = m.Projection
p = P[1]  # male 40, whole of life, 3,000 yen a month
n = p.proj_len()
D = dict(cells=len(P.cells), n=n, omega=p.omega_age(), age=p.issue_age(), premium=p.premium_mth_pp())
for key, f in dict(
    healthy="pols_healthy",
    locked="pols_locked",
    open="pols_open",
    first="diag_first",
    rep="diag_rep",
    insitu="insitu_ev",
    dead="pols_death",
    lapsed="pols_lapse",
    prem="premiums",
    exp="expenses",
    cexp="claim_expenses",
    comm="commissions",
    net="net_cf",
).items():
    D[key] = [p.cells[f](t) for t in range(n)]
D["dead_healthy"] = [(p.pols_healthy(t) - p.diag_first(t)) * p.mort_rate_mth(t) for t in range(n)]
D["claims"] = {k: [p.claims(t, k) for t in range(n)] for k in ("DIAG", "INSITU") + CARE}
D["draw"] = (sum(p.claims(240, k) for k in CARE) - on_insitu(p, 240)) / p.pols_cancer(240)  # a month, once diagnosed
D["files"] = sorted(getattr(m.Data, r) for r in dir(m.Data) if r.endswith("_file"))
D["bands"] = m.Data.incidence_table()["rate_per_100k"].to_dict()
D["survival"] = m.Data.survival_table()["surv_5y"].to_dict()
D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
D["base"] = per_diagnosis(p)
what_if = mx.read_model(sys.argv[1], name="what_if").Projection  # in memory only
what_if.surv_5y.formula = f"lambda: {SURVIVE}"
D["longer"] = per_diagnosis(what_if[1])

# The narrator says these, and scenes.py has a few of them typed in. If one fails, read both again.
in_force = lambda t: D["healthy"][t] + D["locked"][t] + D["open"][t]
benefits = [sum(D["claims"][k][t] for k in D["claims"]) for t in range(n)]
year = lambda v, y: sum(v[12 * y - 12 : 12 * y])
cost = {k: sum(D[k]["cost"].values()) for k in ("base", "longer")}
said = dict(
    terms=[p.base_amount(), p.diag_benefit(), p.surg_mult(), p.treat_benefit(), p.treat_cap(), p.daily_amount()]
    == [10000, 1000000, 20, 100000, 60, 10000],
    rules=[p.wait_months(), p.cycle_months(), p.insitu_pct(), p.waiver_trigger()] == [3, 24, 0.5, "cancer_diag"],
    months=(n, D["omega"]) == (924, 116),
    a_third_left=0.32 < in_force(240) < 0.34 and p.age(240) == 60,
    sixteen_thousand=round(D["draw"]) == 16035,
    three_quarters_lapse=0.74 < sum(D["lapsed"]) < 0.76,
    most_before_sixty=sum(D["lapsed"][:240]) > 0.8 * sum(D["lapsed"]),
    half_of_the_rest=0.49 < sum(D["first"]) / sum(D["dead"]) < 0.51,
    one_in_eight=round(1000 * sum(D["first"])) == 125,
    a_diagnosis=(round(cost["base"] / 1e5), round(cost["longer"] / 1e5)) == (28, 31),
    almost_half=0.45 < D["base"]["cost"]["DIAG"] / cost["base"] < 0.49,
    a_third=0.32 < D["base"]["cost"]["TREAT"] / cost["base"] < 0.34,
    sixty_three=round(100 * D["survival"]["M"]) == 63,
    ten_years=0.45 < sum(D["prem"][:120]) / sum(D["prem"]) < 0.48 and round(100 * sum(benefits[:120]) / sum(benefits)) == 7,
    year_24=[y for y in range(2, n // 12 + 1) if year(D["net"], y) < -1e-9][0] == 24
    and all(year(D["net"], y) <= 1e-9 for y in range(24, n // 12 + 1)),
    five_bands=[D["bands"][35], D["bands"][70]] == [132.21, 1948.71],
)
assert all(said.values()), [k for k, v in said.items() if not v]
assert all(abs(in_force(t) - (in_force(t + 1) if t + 1 < n else 0) - D["dead"][t] - D["lapsed"][t]) < 1e-9 for t in range(n))
json.dump(D, open("data.json", "w"), default=float)
