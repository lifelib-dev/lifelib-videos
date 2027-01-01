"""Runs IP_UK_S and writes data.json, the model figures that the video shows. Usage: python data.py PATH_TO/IP_UK_S

The policy is model point 1 as shipped. The last scene needs the same policy in a recession, with the model's
cycle_factor at 1.1. uklib ships it at 1.0 and has no such run.

The script stops if a figure that the narrator says no longer matches the model."""

import json, sys
from pathlib import Path

import modelx as mx

src = Path(sys.argv[1]).resolve()
T0 = 240  # the month that is taken apart, twenty years on


def policy(model):
    """model point 1, one value per month: who is where, who moves, and the cash flows"""
    p = model.Projection[1]
    assert p.check_pols_roll_fwd() and p.check_states() and p.check_benefit_max()
    r = range(p.proj_len())
    return p, {
        key: [p.cells[f](t) for t in r]
        for key, f in dict(
            act="pols_active",
            sick="pols_sick",
            start="pols_inception",
            rec="pols_recovery",
            dead="pols_death_active",
            dead_sick="pols_death_sick",
            lapse="pols_lapse",
            paid="pols_sick_surv",
            prem="premiums",
            ben="claims",
            exp="expenses",
            net="net_cf",
        ).items()
    }


m = mx.read_model(src)
p, G = policy(m)
n, x0 = p.proj_len(), p.age_at_entry()
rec, die, stay = p.claim_rate_vectors()  # by the month that a claim is in
D = dict(
    n=n,
    age=x0,
    end=p.expiry_age(),
    wait=p.deferred_weeks(),
    earnings=p.earnings_annual(),
    benefit=p.benefit_mth(),
    limit=p.benefit_max_pp(),
    premium=p.premium_mth(),
    bands=[m.Projection.ben_band1_rate, m.Projection.ben_band2_rate, m.Projection.ben_breakpoint],
    rpi=p.esc_rate(),
    prem_mult=m.Projection.esc_prem_mult,
    ben_pp=[p.benefit_pp(t) for t in range(0, n, 12)],  # a month's benefit and premium, by policy year
    prem_pp=[p.premium_pp(t) for t in range(0, n, 12)],
    start_rate=[p.inception_rate(t) for t in range(0, n, 12)],  # claims that start in a year, for one active policy
    rec_rate=[p.rec_rate(12 * y + 1) for y in range(10)],  # by year of a claim
    die_rate=[p.mort_rate_sick(12 * y + 1) for y in range(10)],
    T0=T0,
    G=G,
)
D["left"] = [1.0]  # the share of claims still in payment after k months
for s in stay[:n]:
    D["left"].append(D["left"][-1] * s)
D["queue"] = [p.sick_cohorts(t)[:30] for t in range(T0, T0 + 12)]  # the claims in payment, by how long they have lasted

# the lowest and the highest rate for each thing that the chance of a claim depends on, the others as they are for him
I = m.Data.inception_table()["inception_rate"]
me = dict(sex=p.sex(), occ_class=p.occ_class(), deferred_weeks=p.deferred_weeks(), age=x0)
at = lambda **k: float(I.loc[tuple((me | k).values())])
D["ratio"] = dict(
    sex=at(sex="F") / at(sex="M"),
    work=at(occ_class=4) / at(occ_class=1),
    wait=at(deferred_weeks=4) / at(deferred_weeks=52),
    age=D["start_rate"][-1] / D["start_rate"][0],
)
D["by_wait"] = {w: at(deferred_weeks=w) / at(deferred_weeks=26) for w in (4, 8, 13, 26, 52)}

# the claims by how many payments each receives, and the money that goes to them
D["claims"], D["money"] = [0.0] * n, [0.0] * n
for t in range(n):  # a claim that starts at the end of month t is paid from month t + 1 on
    alive, paid = G["start"][t], 0.0
    for k in range(n - 1 - t):
        D["claims"][k] += alive * (1 - stay[k])
        D["money"][k] += alive * (1 - stay[k]) * paid
        alive *= stay[k]
        paid += p.benefit_pp(t + 1 + k)
    D["claims"][n - 1 - t] += alive  # still in payment when the cover ends
    D["money"][n - 1 - t] += alive * paid
assert abs(sum(D["claims"]) - sum(G["start"])) < 1e-12 and abs(sum(D["money"]) - sum(G["ben"])) < 1e-6

# payments still to come at 40, for a claim that has just started and for one that started at 35
D["togo"] = [sum(D["left"][z + k] / D["left"][z] for k in range(1, n - 60 + 1)) for z in (0, 60)]

D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
D["files"] = sorted(
    getattr(m.Data, r)
    for r in ("model_point_file", "inception_file", "termination_file", "mort_table_file", "lapse_table_file")
)

# in a recession
D["cycle"] = [m.Projection.cycle_factor, 1.1]
slump = mx.read_model(src, name="Recession")
slump.Projection.cycle_factor = D["cycle"][1]
_, S = policy(slump)
D["total"] = [{k: sum(g[k]) for k in ("start", "prem", "ben", "exp", "net")} for g in (G, S)]

# what the narrator says
thou = lambda key: round(1000 * sum(G[key]))
year = lambda key, y: sum(G[key][12 * y : 12 * y + 12])
share = lambda d, a, b: sum(D[d][a:b]) / sum(D[d])
V = {k: 100_000 * v[T0] for k, v in G.items()}
A, B = D["total"]
assert (x0, D["earnings"], D["benefit"], D["wait"], D["end"], D["premium"]) == (35, 40000, 2000, 26, 65, 35)
assert D["bands"] == [0.65, 0.5, 60000] and D["prem_mult"] == 1.5 and len(D["files"]) == 5 and n == 360
assert round(1000 * D["start_rate"][0]) == 1 and round(1000 * D["start_rate"][-1]) == 14
assert max(D["ratio"], key=D["ratio"].get) == "age"  # "most of all, age"
assert D["rec_rate"][0] == 0.4 and set(D["rec_rate"][4:]) == {0.05} and D["rec_rate"] == sorted(D["rec_rate"])[::-1]
assert D["togo"][1] > 2 * D["togo"][0]
assert round(V["act"], -2) == 34500 and round(V["sick"], -1) == 800 and V["dead"] < V["lapse"]
assert [round(V[k]) for k in ("start", "rec", "dead_sick")] == [19, 13, 2]
assert round(D["ben_pp"][T0 // 12], -2) == 3600
assert [thou(k) for k in ("lapse", "start", "rec")] == [725, 56, 38]
assert round(1000 * (sum(G["dead"]) + sum(G["dead_sick"]))) == 60
assert (
    round(1000 * (p.pols_sick_surv(n - 1) + p.pols_inception(n - 1))) == 12
)  # "still being paid on the very last day"
assert 0.43 < share("claims", 0, 12) < 0.5 and round(share("money", 0, 12), 2) == 0.05  # over within a year
assert 0.19 < share("claims", 60, n) < 0.22 and 0.68 < share("money", 60, n) < 0.72  # five years or more
assert 0.75 < year("prem", 29) / year("prem", 0) < 0.85 and G["act"][-1] < 0.25  # "falls only slowly"
assert all(year("ben", y) < year("ben", y + 1) for y in range(29))
assert all(year("net", y) > 0 for y in range(19)) and all(year("net", y) < 0 for y in range(19, 30))
assert 1.2 < B["ben"] / A["ben"] < 1.23 and A["net"] > 0 > B["net"]
json.dump(D, open("data.json", "w"), default=float)
