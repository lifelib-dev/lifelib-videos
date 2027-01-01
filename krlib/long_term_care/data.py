"""Runs LTC_KR_S and writes data.json, the model figures that the video shows. Usage: python data.py PATH_TO/LTC_KR_S

The policy is model point 1 as shipped. The "rules" scene needs the same policy with the line for grade 2 at 70 points
and not 75, which krlib does not ship. It runs in a temporary copy, where a third of grade 3 (60 to 75 points) counts as
grade 2 at every age, as if the scores were spread evenly inside the grade.

The script stops if a figure that the narrator says no longer matches the model."""

import json, shutil, sys, tempfile
from pathlib import Path

import modelx as mx
import pandas as pd

src = Path(sys.argv[1]).resolve()

# What krlib's sources.md calls [R4], the public scheme's yearbook for 2024: the percentage of the men of each age group
# who hold a grade, and everybody who holds one at the end of 2024, from grade 1 to the "cognitive support" grade.
# krlib fits its curve of men by age to the first list, and its split by grade to the second one by age.
PUBLISHED = dict(
    men=[["65–69", 1.98], ["70–74", 3.95], ["75–79", 7.45], ["80–84", 15.45], ["85+", 28.63]],
    holders=[55340, 99429, 310717, 536261, 135448, 27835],
)
KINDS = ("LUMP", "ANNUITY", "DEATH", "LAPSE", "VOID", "DEMENTIA", "MATURITY")
OUT = ("LUMP", "ANNUITY", "DEATH", "LAPSE", "VOID", "exp", "cexp", "comm")


def policy(model):
    """model point 1, one value per month: who is in force, what moves them, and the cash flows"""
    p = model.Projection[1]
    assert p.check_pols_roll_fwd() and p.check_nesting() and p.check_ann_ledger() and p.check_av_continuity()
    assert p.check_cv_form() and p.check_net_cf()
    r = range(p.proj_len())
    d = {
        key: [p.cells[f](t) for t in r]
        for key, f in dict(
            pif="pols_if",
            healthy="pols_healthy",
            light="pols_light",
            care="pols_care",
            new_light="pols_entry_light",
            new="pols_entry_care",
            direct="pols_entry_care_direct",
            prog="pols_entry_care_prog",
            dead="pols_death_act",
            dead_care="pols_death_care",
            lapsed="pols_lapse",
            due="ann_count",
            av="av_pp",
            cv="cv_pp",
            prem="premiums",
            exp="expenses",
            cexp="claim_expenses",
            comm="commissions",
            net="net_cf",
        ).items()
    }
    for k in KINDS:
        d[k] = [p.claims(t, k) for t in r]
    assert sum(d["DEMENTIA"]) == sum(d["MATURITY"]) == 0
    return p, d


m = mx.read_model(src)
p, G = policy(m)
n, x0, age_to = p.proj_len(), p.issue_age(), p.term_age()
K, T = 100_000, 480  # the month that is taken apart: this many policies, forty years on
cells = m.Projection
D = dict(
    n=n,
    age=x0,
    to=age_to,
    pay=p.prem_period_years(),
    premium=p.premium_mth_pp(),
    lump=p.lump_amount(),
    high=p.annuity_high(),
    low=p.annuity_low(),
    most=p.annuity_max_mths(),
    sure=p.annuity_guar_mths(),
    wait=p.wait_mths(),
    first=p.red_mths(),
    net_share=p.net_prem_ratio(),
    interest=cells.prem_int_rate,
    care_mort=cells.care_mort_mult,
    light_mort=cells.light_mort_mult,
    straight=cells.direct_entry_share,
    published=PUBLISHED,
    G=G,
)
# by attained age: the two levels out of everybody, and who newly gets grade 1 or 2 in a year, out of those who have not
D["by_age"] = [
    dict(
        age=x,
        light=p.prev_light_at(x),
        care=p.prev_care_at(x),
        direct=p.inc_rate_direct_at(x) * (1 - p.prev_rate_at(x)) / (1 - p.prev_care_at(x)),
        prog=p.prog_rate_at(x) * p.prev_light_at(x) / (1 - p.prev_care_at(x)),
        die=p.mort_rate(12 * (x - x0)),
        die_light=p.mort_rate_light(12 * (x - x0)),
        die_care=p.mort_rate_care(12 * (x - x0)),
    )
    for x in range(65, 86)
]
# the groups behind month T's payments: who got a grade u months earlier, and how many of them are paid
group = lambda u: p.pols_entry_care(T - u) * (1 if u < D["sure"] else p.care_surv(T - u, T - u + 12 * (u // 12)))
D["groups"] = [[K * p.pols_entry_care(T - u), K * group(u)] for u in range(D["most"])]
assert abs(sum(b for _, b in D["groups"]) - K * G["due"][T]) < 1e-9
D["month"] = T
D["policies"] = K
D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
D["files"] = [
    getattr(m.Data, r)
    for r in "model_point_file mort_table_file prevalence_file grade_share_file incidence_file dementia_file "
    "lapse_table_file av_table_file".split()
]

with tempfile.TemporaryDirectory() as tmp:  # the same policy, and grade 2 begins at 70 points
    tmp = Path(tmp)
    shutil.copytree(src, tmp / src.name, ignore=shutil.ignore_patterns("__pycache__"))
    for f in D["files"]:
        shutil.copy(src.parent / f, tmp)
    file = tmp / m.Data.grade_share_file
    share = pd.read_csv(file)
    at = {g: share[share.grade == g].set_index("age").share_ge for g in ("g2", "g3")}
    two = share.grade == "g2"
    share.loc[two, "share_ge"] = share.age[two].map(at["g2"] + (at["g3"] - at["g2"]) * (75 - 70) / (75 - 60))
    share.to_csv(file, index=False)
    q, S = policy(mx.read_model(tmp / src.name, name="LowerLine"))
    assert (
        abs(
            q.share_ge_at("g2", 80.0)
            - p.share_ge_at("g2", 80.0)
            - (p.share_ge_at("g3", 80.0) - p.share_ge_at("g2", 80.0)) / 3
        )
        < 1e-9
    )

pv = lambda v: sum(x / (1 + D["interest"]) ** (t / 12) for t, x in enumerate(v))
TOT = ("new", "direct", "prog", "dead", "dead_care", "lapsed", "due", "prem", "net") + OUT
D["total"] = [{k: sum(d[k]) for k in TOT} for d in (G, S)]  # as shipped, and with the lower line
D["present"] = [{k: pv(d[k]) for k in ("prem", "net") + OUT} for d in (G, S)]
first = 12 * D["pay"]
D["lapsed_paying"] = sum(G["lapsed"][:first])

# what the narrator says
T0, T1 = D["total"]
k = lambda v: round(1000 * v)
paid = [sum(t[i] for i in OUT[:5]) for t in D["total"]]  # all the money paid to customers
spent = [sum(t[i] for i in OUT) for t in D["total"]]
men = [v for _, v in PUBLISHED["men"]]
year = lambda keys, i: sum(sum(G[key][12 * i : 12 * i + 12]) for key in keys)
assert (
    (x0, age_to, D["pay"], n) == (40, 90, 20, 601)
    and len(D["files"]) == 8
    and p.benefit_grade() == "g2"
    and p.sex() == "M"
)
assert (D["premium"], D["lump"], D["high"], D["low"], D["sure"], D["most"]) == (5600, 1e7, 5e5, 3e5, 12, 120)
assert D["net_share"] > 0.75 and max(G["cv"][:first]) == 0  # "most of each premium", "none of it back"
assert all(abs(c - a / 2) < 1e-6 for a, c in zip(G["av"][first:], G["cv"][first:]))  # "cancel for half"
assert all(1.8 < b / a < 2.1 for a, b in zip(men, men[1:])) and (round(men[0]), round(men[-1])) == (2, 29)
assert 1 / 8.5 < sum(PUBLISHED["holders"][:2]) / sum(PUBLISHED["holders"]) < 1 / 7.5  # "about one in eight"
assert all(abs(100 * p.prev_rate_at(x) / v - 1) < 0.1 for x, v in zip((67, 72, 77, 82, 88.5), men))  # the curve fits it
assert D["care_mort"] == 3 and D["straight"] == 0.2
assert round(K * G["pif"][T], -2) == 41500 and G["prem"][T] == 0 and round(K * G["new"][T]) == 8
assert D["lapsed_paying"] > 0.32 and k(T0["lapsed"] - D["lapsed_paying"]) == 112  # "almost a third", "another 112"
assert [k(T0["dead"]), k(G["healthy"][-1] + G["light"][-1]), k(T0["new"])] == [338, 200, 27]
assert 0.66 < (T0["LUMP"] + T0["ANNUITY"]) / paid[0] < 0.68  # "two thirds of all the money paid to customers"
assert 1.44 < spent[0] / T0["prem"] < 1.5  # "almost half as much again"
late = [sum(year(OUT, i) for i in range(a - x0, 50)) for a in (60, 80)]
assert 0.5 < late[1] / late[0] < 0.6  # "more than half of that after eighty"
assert D["interest"] == 0.02 and 2.2 < 1.02**40 < 2.25
assert 1.55 < (T1["LUMP"] + T1["ANNUITY"]) / (T0["LUMP"] + T0["ANNUITY"]) < 1.6 and k(T1["new"]) == 44
assert D["present"][0]["net"] > 0 > D["present"][1]["net"]  # enough with interest at 2%, and not with the lower line

short = lambda v: float(f"{v:.10g}") if isinstance(v, float) else v
tidy = lambda v: (
    {a: tidy(b) for a, b in v.items()}
    if isinstance(v, dict)
    else [tidy(b) for b in v] if isinstance(v, list) else short(v)
)
json.dump(tidy(json.loads(json.dumps(D, default=float))), open("data.json", "w"))
