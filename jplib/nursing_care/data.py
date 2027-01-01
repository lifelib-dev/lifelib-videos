"""Runs LTC_JP_S and writes data.json, the model figures that the video shows. Usage: python data.py PATH_TO/LTC_JP_S

The policy is model point 1 as shipped. The last scene needs the same policy without lapses, which jplib does not ship,
so that one runs in a temporary copy whose lapse_table.csv holds zeros.

The script stops if a figure that the narrator says no longer matches the model."""

import json, shutil, sys, tempfile
from pathlib import Path

import modelx as mx
import pandas as pd

src = Path(sys.argv[1]).resolve()
CARE = ("W", "L", "N")  # first reaching care level 1 (premium waiver), 2 (lump sum) and 3 (yearly payments)


def policy(model):
    """model point 1, one value per month: the four ledgers, what moves them, and the cash flows"""
    p = model.Projection[1]
    assert p.check_pols_roll_fwd() and p.check_nesting() and p.check_ann_ledger() and p.check_net_cf()
    r = range(p.proj_len())
    d = {
        key: [p.cells[f](t) for t in r]
        for key, f in dict(
            pif="pols_if",
            act="pols_act",
            W="care_w",
            L="care_l",
            N="care_n",
            nW="pols_entry_w",
            nL="pols_entry_l",
            nN="pols_entry_n",
            due="ann_count",
            dead="pols_death",
            lapsed="pols_lapse",
            tenth="pols_term",
            prem="premiums",
            exp="expenses",
            cexp="claim_expenses",
            comm="commissions",
            net="net_cf",
        ).items()
    }
    d["lump"] = [p.claims(t, "LUMP") for t in r]
    d["ann"] = [p.claims(t, "ANNUITY") for t in r]
    # the deaths, split between those who still pay and those in care, as pols_death adds them up
    d["dead_act"] = [(p.pols_act(t) - p.pols_entry_w(t)) * p.mort_rate_mth(t) for t in r]
    d["dead_care"] = [(p.care_w(t) + p.pols_entry_w(t)) * p.mort_rate_care_mth(t) for t in r]
    assert all(abs(a + b - c) < 1e-15 for a, b, c in zip(d["dead_act"], d["dead_care"], d["dead"]))
    return p, d


m = mx.read_model(src)
p, G = policy(m)
n, x0, gl, ga = p.proj_len(), p.issue_age(), p.grade_lump(), p.grade_annuity()
D = dict(
    n=n,
    age=x0,
    premium=p.premium_mth_pp(),
    lump=p.lump_amount(),
    annuity=p.annuity_amount(),
    most=p.annuity_max(),
    grades=[p.grade_waiver(), gl, ga],
    share={g: p.grade_share(g) for g in ("care1", "care2", "care3")},
    published={
        k: p.prev_param(k) for k in ("prev_age_low", "prev_rate_low", "prev_age_high", "prev_rate_high")
    },  # the two certification rates of March 2024, and the ages that the curve meets them at
    care_mort_mult=m.Projection.care_mort_mult,
    f_sub65=m.Projection.f_sub65,
    G=G,
)
# by attained age: the share of people with a grade, the yearly chance of reaching care level 2 and the two terms it is made of,
# and the cost of one year's risk, for somebody who has not reached care level 2
A = D["by_age"] = []
for age in range(x0, 101):
    t = 12 * (age - x0)
    prev = p.prev_grade(t, gl)
    rise = p.f_age(t) * p.grade_share(gl) * p.prev_slope(t) / (1 - prev)
    drain = p.f_age(t) * prev * (m.Projection.care_mort_mult - 1) * p.mort_rate(t)
    assert abs(rise + drain - p.inc_rate_l(t)) < 1e-15
    pays = sum(p.care_surv(t, t + 12 * j) for j in range(p.annuity_max()) if t + 12 * j < n)
    A.append(
        dict(
            age=age,
            prev=p.prev_rate(t),
            level2=prev,
            enter=p.inc_rate_l(t),
            rise=rise,
            drain=drain,
            lump=p.inc_rate_l(t) * p.lump_amount(),
            ann=p.inc_rate_n(t) * p.annuity_amount() * pays,
        )
    )
D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
D["files"] = sorted(
    getattr(m.Data, r)
    for r in ("model_point_file", "mort_table_file", "lapse_table_file", "prevalence_file", "grade_share_file")
)

with tempfile.TemporaryDirectory() as tmp:  # the same policy, and nobody lapses
    tmp = Path(tmp)
    shutil.copytree(src, tmp / src.name, ignore=shutil.ignore_patterns("__pycache__"))
    for f in D["files"]:
        shutil.copy(src.parent / f, tmp)
    lapse = pd.read_csv(tmp / m.Data.lapse_table_file)
    lapse["lapse_rate"] = 0.0
    lapse.to_csv(tmp / m.Data.lapse_table_file, index=False)
    _, S = policy(mx.read_model(tmp / src.name, name="NoLapses"))
assert sum(S["lapsed"]) == 0
TOT = ("nW", "nL", "nN", "tenth", "dead_act", "dead_care", "lapsed", "prem", "lump", "ann")
D["total"] = [{k: sum(d[k]) for k in TOT} for d in (G, S)]  # as shipped, and without lapses

# what the narrator says
T0, T1 = D["total"]
k = lambda v: round(1000 * v)
year = lambda key, i: sum(G[key][12 * i : 12 * i + 12])
cost = {a["age"]: a["lump"] + a["ann"] for a in A}
enter = {a["age"]: a["enter"] for a in A}
ratio = [(t["lump"] + t["ann"]) / t["prem"] for t in (T0, T1)]
assert (x0, D["premium"], D["lump"], D["annuity"], D["most"]) == (60, 11500, 3e6, 6e5, 10)
assert D["grades"] == ["care1", "care2", "care3"] and len(D["files"]) == 5 and n == 684 and p.age(n - 1) == 116
assert cost[79] < 12 * D["premium"] < cost[80]  # "From eighty, it is less"
assert (round(100 * D["published"]["prev_rate_low"]), round(100 * D["published"]["prev_rate_high"])) == (4, 31)
assert round(D["share"]["care2"], 2) == 0.51  # "about half"
assert round(100 * enter[70], 1) == 0.5 and 11 < 100 * enter[90] < 12
assert 0.72 < A[30]["drain"] / enter[90] < 0.78  # "three quarters of that"
assert [k(G[i][300]) for i in ("pif", "act", "W")] == [126, 88, 38] and 2.5 < D["care_mort_mult"] < 3
assert [k(T0[i]) for i in ("lapsed", "dead_act", "nW", "nL", "nN", "tenth")] == [604, 245, 151, 112, 78, 12]
assert sum(G["lapsed"][:120]) > 0.6 * T0["lapsed"]  # "most of them within ten years"
assert 4 < sum(G["due"]) / T0["nN"] < 5  # "four or five, on average"
assert year("net", 0) < 0 and all(year("net", i) > 0 for i in range(1, 19)) and year("net", 19) < 0
assert [year("lump", i) + year("ann", i) > year("prem", i) for i in (19, 20)] == [False, True]  # at eighty
assert 0.3 < ratio[0] < 0.37 and ratio[1] > 0.5 and 2.7 < T1["nW"] / T0["nW"] < 3
json.dump(D, open("data.json", "w"), default=float)
