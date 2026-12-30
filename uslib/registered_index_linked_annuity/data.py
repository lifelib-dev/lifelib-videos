"""Runs RILA_US_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/RILA_US_S [SEED_UP SEED_DOWN]"""

import json, os, shutil, sys, tempfile
import numpy as np, modelx as mx

SRC = os.path.abspath(sys.argv[1])
UP, DOWN = [int(v) for v in sys.argv[2:4]] or (1796, 3431)
m = mx.read_model(SRC)
P = m.Projection
p = P[1]
D = {}
CHK = ("check_av_roll_fwd", "check_pols_roll_fwd", "check_term_end_identity")
# What each design credits at the end of a term, for an index change of -50% to +150%: the model's own option portfolio with no time left.
R = [round(-0.5 + i * 0.005, 4) for i in range(401)]
D["R"] = R
D["pay"] = {P[k].crediting_type(): [P[k].opt_portfolio(0, 100 * (1 + r), 0.0, "CURRENT") for r in R] for k in (1, 4, 5)}
D["rates"] = dict(
    cap=p.cap_rate(0),
    buffer=p.buffer(),
    cap1=P[6].cap_rate(0),
    step=P[4].step_rate(0),
    edge=P[5].edge_rate(0),
    term1=P[4].term_years(),
)
# The parts on day one.
D["legs"] = {l: p.opt_component(0, l, 100.0, 6.0, "TERM_START") * p.premium_pp() for l in p.opt_legs()}
D["bond"] = p.premium_pp() * (1 - p.opt_budget(0))
D["yield"] = p.fixed_leg_yield(0)
D["spread"] = p.nge_spread_implied(0)
D["earned"] = P.earned_rate
# The interim value of $100,000 for any index level and any time left. Interest rates rise by one point over the first three years, as in the
# scenario file by year 3, so the curve three years in passes through the technical notes' own figures.
S = [50 + 2.5 * i for i in range(61)]
rate = lambda k: 0.04 + 0.01 * min(k, 36) / 36


def iv(s, k):
    u = (72 - k) / 12
    f = (1 - p.opt_budget(0) * u / 6) * (1.04 / (1 + rate(k))) ** u
    return 1e5 * (
        f
        + p.opt_portfolio(0, s, u, "CURRENT")
        - (P.trading_cost_rate * p.opt_portfolio_abs(0, s, u, "CURRENT") if k < 72 else 0)
    )


D["S"] = S
D["surf"] = [[iv(s, k) for s in S] for k in range(73)]
# Model point 2, month t = 35: the worked example of the technical notes, step by step.
q = P[2]
t = 35
D["m"] = dict(
    index=q.index_level(t),
    perf=q.index_perf(t),
    bond=q.fixed_proxy_pp(t),
    mva=q.mva_factor(t),
    legs={l: q.opt_component_pp(t, l) for l in q.opt_legs()},
    opt=q.deriv_proxy_pp(t),
    tc=q.trading_cost_pp(t),
    iv=q.interim_value_pp_at(t, "BEF_WD"),
    wd=q.wd_pp(t),
    charge=q.wd_charge_pp(t),
    free=q.free_wd_avail(t),
    av=q.av_pp(t),
    ia0=q.inv_amt_pp(t - 1),
    ia=q.inv_amt_pp(t),
    rop=q.rop_pp(t),
    db=q.death_ben_pp(t),
)
r = range(q.proj_len())
D["n"] = len(r)
D["term_ends"] = [t for t in r if q.is_term_end(t)]
D["run"] = dict(
    age=[q.age(t) for t in r],
    index=[q.index_level(t) for t in r],
    tau=[q.tau(t) for t in r],
    bond=[q.fixed_proxy_pp(t) for t in r],
    opt=[q.deriv_proxy_pp(t) for t in r],
    iv=[q.interim_value_pp_at(t, "BEF_ROLL") for t in r],
    ia=[q.inv_amt_pp(t) for t in r],
    fa=[q.fixed_acct_pp(t) for t in r],
    opv=[q.interim_value_pp_at(t, "AFT_WD") for t in r],
)
D["end"] = dict(
    perf=q.index_perf(71),
    g=q.credit_rate_term(71),
    base=q.inv_amt_basis_pp(71),
    legs={l: q.opt_component(71, l, q.index_level(71), 0.0, "CURRENT") for l in q.opt_legs()},
    stay=q.inv_amt_pp_at(71, "BEF_WD"),
    moved=q.roll_to_acct_pp(71, "FIXED"),
)
D["sc"] = [q.surr_charge_rate(12 * y) for y in range(8)]
# Model point 3, with a 2% withdrawal every year: expected cash flows, summed by contract year.
c = P[3].result_cf()
y = c.groupby(c.index // 12).sum()
D["cf"] = {k: y[k].tolist() for k in y.columns if k != "pols_if"}
D["pif"] = c["pols_if"].tolist() + [0.0]
D["checks"] = {k: [bool(getattr(P[k], n)()) for n in CHK] for k in (1, 2, 3)}
D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
m.close()
# One contract, two markets. The scenario file gives the index at years 0, 3 and 6 only, so the months between are filled with a made-up path through those
# levels: random steps of 16% volatility a year. The two paths go in as two more scenarios, in a temporary copy.
rows, mps = [], []
for name, sd, a, b in (("video_up", UP, 120.0, 140.0), ("video_down", DOWN, 80.0, 75.0)):
    z = np.random.default_rng(sd).normal(size=(2, 36)) * 0.16 / 12**0.5
    z += np.log([[a / 100], [b / a]]) / 36 - z.mean(1, keepdims=True)
    x = np.concatenate([[100.0], 100 * np.exp(np.cumsum(z))])
    rows += [f"{name},{k},{v:.10f},{rate(k):.10f},0.04,0.02,0.20,made up for the video" for k, v in enumerate(x)]
tmp = tempfile.mkdtemp()
here = os.path.dirname(SRC)
for f in os.listdir(here):
    if f.endswith(".csv"):
        shutil.copy(os.path.join(here, f), tmp)
shutil.copytree(SRC, os.path.join(tmp, "RILA_US_S"))
open(os.path.join(tmp, "market_scenario.csv"), "a").write("\n".join(rows) + "\n")
f = os.path.join(tmp, "model_point_table.csv")
L = open(f).read().rstrip("\n").split("\n")
one = L[1].split(",")
for i, n in ((101, "video_up"), (102, "video_down")):
    L.append(",".join([str(i)] + [n if v == "up" else v for v in one[1:]]))
open(f, "w").write("\n".join(L) + "\n")
m = mx.read_model(os.path.join(tmp, "RILA_US_S"))
for k, n in ((101, "up"), (102, "down")):
    q = m.Projection[k]
    r = range(72)
    D[n] = dict(
        index=[100.0] + [q.index_level(t) for t in r],
        iv=[q.premium_pp()] + [q.interim_value_pp_at(t, "BEF_ROLL") for t in r],
        db=[q.premium_pp()] + [max(q.interim_value_pp_at(t, "BEF_ROLL"), q.rop_pp(t)) for t in r],
        checks=[bool(getattr(q, c)()) for c in CHK],
    )
D["seeds"] = [UP, DOWN]
shutil.rmtree(tmp)
json.dump(D, open("data.json", "w"), default=float)
