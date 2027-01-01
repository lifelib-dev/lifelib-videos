"""Runs Medical_KR_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/Medical_KR_S

The model runs in a temporary copy. The scene "What if the price falls behind?" needs one more run, in which the first
three renewals follow the customer's age but not the cost of care. krlib does not ship it: the two formulas that raise the
price with costs, basis_incr_ge and basis_incr_np, are changed in memory. Everything else is the shipped model and its
input. The assertions at the end hold what the narration says to the model's figures."""

import json, os, shutil, sys, tempfile
import modelx as mx

src = sys.argv[1].rstrip("/")
lib = os.path.dirname(os.path.abspath(src))
KINDS = (
    "GE_IN",
    "GE_OUT",
    "NP_IN",
    "NP_OUT",
    "NP_THREE",
)  # main contract: in hospital, visits; rider: the same, and three special treatments

tmp = tempfile.mkdtemp()
shutil.copytree(src, tmp + "/Medical_KR_S", ignore=shutil.ignore_patterns("__pycache__"))
for f in os.listdir(lib):
    if f.endswith(".csv") and not f.endswith("_sec.csv"):
        shutil.copy(os.path.join(lib, f), tmp)
m = mx.read_model(tmp + "/Medical_KR_S")
P = m.Projection
p = P[1]  # the policy on screen: a man of 40 with the main contract and the rider
n = p.proj_len()
Y = range(1, n // 12 + 1)


def run(p):
    """the cash flows of one policy sold, by policy year, and its price a month"""
    yr = lambda f: [sum(f(t) for t in range(12 * y - 12, 12 * y)) for y in Y]
    return dict(
        price=[p.prem_gross_mth(y) for y in Y],
        prem=yr(p.premiums),
        main=yr(lambda t: p.claims(t, "GE_IN") + p.claims(t, "GE_OUT")),
        rider=yr(lambda t: p.claims(t, "NP_IN") + p.claims(t, "NP_OUT") + p.claims(t, "NP_THREE")),
        cost=yr(lambda t: p.commissions(t) + p.expenses(t) + p.claim_expenses(t)),
        net=yr(p.net_cf),
    )


D = dict(cells=len(P.cells), n=n)
# by policy month
for key, f in dict(
    age=p.age,
    pif=p.pols_if,
    dead=p.pols_death,
    lapsed=p.pols_lapse,
    left=p.pols_renewal_decline,
    prem=p.premiums,
    exp=p.expenses,
    clexp=p.claim_expenses,
    comm=p.commissions,
    net=p.net_cf,
).items():
    D[key] = [f(t) for t in range(n)]
D["claims"] = {k: [p.claims(t, k) for t in range(n)] for k in KINDS}
# by policy year
D["base"] = dict(
    main=[p.prem_ge_base(y) for y in Y], rider=[p.prem_np_base(y) for y in Y]
)  # the price before discounts and surcharges
D["ann"] = {k: [p.claims_ann_pp(y, k) for y in Y] for k in KINDS}  # the claims of a year, for a policy in force
D["rated"] = [p.claims_np_rated_pp(y) for y in Y]  # what the rider paid on average, severe illness left out
D["bands"] = [[p.band_share(y, b) for b in (1, 2, 3, 4, 5)] for y in Y]
D["disc"] = [p.reld_one(y) if p.reld_active(y) else 1.0 for y in Y]
D["avg"] = [p.reld_avg(y) for y in Y]
D["noclaim"] = [p.noclaim_share(y) for y in Y]
D["incurred"] = p.loss_incurred_pp(1)
D["year"] = run(p)
# a visit on the rider: its five costs, their shares, and what comes back
back = lambda cost: min(max(0.0, cost - max(P.ded_np_out, P.retain_rate_np_base * cost)), p.visit_cap())
D["visit"] = dict(
    points=[(c, q, back(c)) for c, q in p.sev_points("np_out")],
    mean=p.sev_mean("np_out"),
    short=back(p.sev_mean("np_out")),
    true=p.paid_out_per_visit("np_out", P.ded_np_out, p.retain_rate_np(), 1.0),
)
# how often in the first year, and what is paid each time
inj = p.paid_per_act("inject", 1.0)
D["often"] = [
    ("stay", p.adm_rate(1), (p.claims_ge_in_pp(1) + p.claims_np_in_pp(1)) / p.adm_rate(1)),
    ("main", p.visit_rate_ge(1), p.claims_ge_out_pp(1) / p.visit_rate_ge(1)),
    ("rider", p.visit_rate_np(1), D["visit"]["true"]),
    ("physio", p.act_rate_physio(1), p.paid_per_act("physio", 1.0)),
    ("inject", p.act_rate_inject(1), inj),
    ("mri", p.act_rate_mri(1), p.paid_per_act("mri", 1.0)),
]
D["rules"] = dict(
    retain=(p.retain_rate_ge(), p.retain_rate_np()),
    floor=(P.ded_clinic, P.ded_hospital, P.ded_np_out),
    cap=p.visit_cap(),
    limit=p.annual_limit(),
    own=P.cap_inpatient_retain,
    age=P.age_load,
    trend=(P.med_trend_ge, P.med_trend_np),
    corridor=P.renewal_corridor,
    thr=(P.band_thr_3, P.band_thr_4, P.band_thr_5),
    rel=(P.reld_r2, P.reld_r3, P.reld_r4, P.reld_r5),
    start=P.reld_start_year,
    rates=(P.comm_rate, P.expense_maint_rate, P.expense_claim_rate),
    qw=(p.mort_rate_mth(0), p.lapse_rate_mth(0)),
)
D["mp"] = m.Data.model_point_table().reset_index().astype(object).where(lambda x: x.notna(), None).values.tolist()
D["files"] = sorted(getattr(m.Data, r) for r in m.Data.refs if r.endswith("_file"))
CHECKS = [getattr(p, c)() for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]

# the run that krlib does not ship: the first three renewals (years 2 to 4) add the age increase only
for cell, trend in (("basis_incr_ge", "med_trend_ge"), ("basis_incr_np", "med_trend_np")):
    P.cells[cell].formula = (
        f"lambda y: 0.0 if y <= 4 else max(-renewal_corridor, min(renewal_corridor, {trend} * trend_mult()))"
    )
D["skip"] = run(P[1])
m.close()
shutil.rmtree(tmp)

near = lambda a, b, d: abs(a - b) <= d
Q, S, V, R = D["year"], D["skip"], D["visit"], D["rules"]
year1 = sum(D["ann"][k][0] for k in KINDS)
month = [sum(D["claims"][k][t] for k in KINDS) for t in range(n)]
assert CHECKS and all(CHECKS) and len(CHECKS) == 10
assert D["mp"][0][:5] == [1, "KR-MED-0001", "M", 40, 11982] and n == 120 and len(D["files"]) == 7 and len(D["mp"]) == 10
# product: what is paid back of a stay, and of a visit
assert near(1 - R["retain"][0], 0.8, 1e-12) and near(1 - R["retain"][1], 0.7, 1e-12)
assert R["floor"] == (10000, 20000, 30000) and R["cap"] == 200000 and back(45000) == 15000 and back(1e7) == 200000
assert R["corridor"] == 0.25 and near(Q["price"][0], 12000, 20)
assert R["thr"] == (1e6, 1.5e6, 3e6) and R["rel"] == (1, 2, 3, 4) and R["start"] == 4
# one visit: the average cost against the average payment
assert near(V["mean"], 149000, 500) and near(V["short"], 105000, 500) and near(V["true"], 77000, 500)
assert near(sum(q * b for _, q, b in V["points"]), V["true"], 1e-6) and near(V["short"] / V["true"], 4 / 3, 0.03)
assert sum(q for c, q, _ in V["points"] if c < V["mean"]) > 0.6
# how often: claims in the first year
assert near(D["often"][1][1], 2, 0.15) and near(1 / D["often"][2][1], 4, 0.3)
assert near(year1, 119000, 500) and near(year1 / (12 * Q["price"][0]), 0.828, 0.0005)
assert near(sum(a * b for _, a, b in D["often"]), year1, 1e-6)
# the first month
assert near(D["prem"][0], 12000, 20) and 9500 < month[0] < 10000 and near(month[0], year1 / 12, 1e-9)
assert (
    1800 < D["comm"][0] + D["exp"][0] + D["clexp"][0] < 2000
    and near(D["net"][0], 200, 10)
    and near(D["pif"][1], 0.99, 0.005)
)
assert all(
    near(D["pif"][t] - D["dead"][t] - D["lapsed"][t] - D["left"][t], D["pif"][t + 1], 1e-12) for t in range(n - 1)
)
# the renewal
assert R["age"] == 0.04 and R["trend"] == (0.010, 0.081)
assert near(Q["price"][1], 4792.8 * 1.04 * 1.01 + 7189.2 * 1.04 * 1.081, 1e-6)
assert all(a == 1 for a in D["avg"][:3]) and D["disc"][3] < 1
# a thousand policies in the fourth year: the extra of the few is the discount of the many
k = [round(1000 * b) for b in D["bands"][3]]
assert (
    k == [729, 253, 8, 7, 3]
    and sum(k[2:]) == 18
    and near(1 - D["disc"][3], 31 / 729, 1e-3)
    and near(1 - D["disc"][3], 0.04, 0.005)
)
assert near(D["avg"][3], 1, 1e-9)
# the cash flows
c = [
    sum(D["ann"][k][y] for k in KINDS) for y in range(10)
]  # for a policy in force; the claims of a policy sold also fall with the lapses
assert all(b > a for a, b in zip(c, c[1:])) and near(Q["price"][9], 27000, 300) and Q["price"][9] < 27000
assert c[5] / c[4] > 1.25 and max(b / a for a, b in zip(c, c[1:])) == c[5] / c[4] and D["age"][60] == 45
assert -500 < Q["net"][5] < 0 and all(v > 0 for i, v in enumerate(Q["net"]) if i != 5)
assert all(near(a - b - d - e, f, 1e-6) for a, b, d, e, f in zip(Q["prem"], Q["main"], Q["rider"], Q["cost"], Q["net"]))
# without the first three price reviews
assert sum(Q["net"]) > 0 > sum(S["net"])
assert near(
    S["price"][3], 11982 * 1.04**3 * (1 - 0.1 * D["noclaim"][3]), 1e-6
)  # with the 10% off after two years without rider claims
json.dump(D, open("data.json", "w"), default=lambda o: o.item() if hasattr(o, "item") else str(o))
