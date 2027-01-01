"""Runs CI_KR_S and writes data.json, every model figure the video shows. Usage: python data.py PATH_TO/CI_KR_S"""

import json, sys
import modelx as mx

LAST = 239  # the month the video steps through: the last one with a premium, at age 59
CAUSES = ("cancer", "ami", "stroke", "other", "ltc")


def level(accel, interest):
    """the level monthly premium that pays for the benefits alone, if the share `accel` of the cover is paid early"""
    what_if = mx.read_model(sys.argv[1], name="what_if")  # in memory only: krlib's own policies pay 50% or 80% early
    what_if.Projection.accel_rate.formula = f"lambda: {accel}"
    what_if.Projection.prem_int_rate = interest
    premium = what_if.Projection[1].prem_net_level_mth_pp()
    what_if.close()
    return premium


m = mx.read_model(sys.argv[1])
P = m.Projection
p = P[1]  # a man of 40, covered for 100 million won for life, who pays for 20 years
n = p.proj_len()
month = range(n)
D = dict(
    n=n,
    age=p.age_at_entry(),
    sa=p.sum_assured(),
    premium=p.premium_mth_pp(),
    paying=p.prem_period_mths(),
    covered=p.ci_cover_end(),
)
# one value per month: the policies in both groups and how they leave, then the money
for k, f in dict(pre="pols_if_pre", post="pols_if_ci", ill="pols_ci", dead="pols_death", dead2="pols_death_ci", left="pols_lapse",
                 left2="pols_lapse_ci", prem="premiums", exp="expenses", comm="commissions", cexp="claim_expenses", net="net_cf").items():  # fmt: skip
    D[k] = [p.cells[f](t) for t in month]
for k in ("CI", "DEATH", "DEATH_CI", "LAPSE", "LAPSE_CI"):
    D[k.lower()] = [p.claims(t, k) for t in month]
D["pay"] = p.pols_if_pay(LAST)
D["rates"] = dict(ci=p.ci_rate_mth(LAST), q=p.mort_rate_mth(LAST), q2=p.mort_rate_ci_mth(LAST))
# by policy year: the value of the policy, and the chances of an illness and of a death
D["value"] = [p.pol_val_pp(t) for t in range(0, n, 12)]
D["cash"] = [p.cv_pp(LAST + 1), p.cv_pp_ci(LAST + 1)]
D["ci_rate"] = [p.ci_rate(t) for t in range(0, n, 12)]
D["mort_rate"] = [p.mort_rate(t) for t in range(0, n, 12)]
# the last part, if it stayed at the 20 million won that the contract names
D["flat"] = sum(p.resid_nom_total_pp(t) * p.mort_rate_ci_mth(t) for t in month)
# the years between the two payments, for those who keep the policy until they die: `sum_` adds up their months of entry
group = sum_ = gap = 0.0
for t in month:
    q, w = p.mort_rate_ci_mth(t), p.lapse_rate_ci_mth(t)
    gap += q * (group * (t + 1) - sum_)
    group, sum_ = (v * (1 - q) * (1 - w) + D["ill"][t] * u for v, u in ((group, 1), (sum_, t + 1)))
D["gap"] = gap / sum(D["dead2"]) / 12
D["price"] = dict(early=level(0.8, 0.025), late=level(0.0, 0.025), early0=level(0.8, 0.0), late0=level(0.0, 0.0))
D["files"] = sorted(getattr(m.Data, r) for r in dir(m.Data) if r.endswith("_file"))
D["mp"] = {str(i): r.to_dict() for i, r in m.Data.model_point_table().astype(object).iterrows()}
rates = m.Data.ci_incidence_table()
D["table"] = [
    sum(float(rates.loc[("M", g, c), "ci_rate"]) for c in CAUSES[:3]) for g in range(15, 101)
]  # the three main illnesses, from 15
source = rates["provenance"].str.contains("ANCHOR")
anchors = {(s, g) for (s, g, c), yes in source.items() if yes}

# The narrator says these, and scenes.py has a few of them typed in. If one fails, read both again.
yes = lambda *ks: round(1000 * sum(sum(D[k]) for k in ks))  # of a thousand policies sold
mln = lambda k: round(sum(D[k]) / 1e6)
net = [sum(D["net"][t : t + 12]) for t in range(0, n, 12)]
said = dict(
    policy=[D["age"], D["sa"], n, D["premium"], D["paying"], D["covered"]] == [40, 1e8, 852, 306740, 240, 720],
    two_parts=[p.accel_rate() * D["sa"], round(p.resid_rate() * D["sa"]), p.cv_floor_ratio()] == [8e7, 2e7, 0.5],
    at_sixty=[p.age(LAST), p.age(LAST + 1), p.age(n - 1)] == [59, 60, 110],
    four_files=len(D["files"]) == 4,
    three_ages=anchors == {(s, g) for s in "MF" for g in (20, 40, 60)},
    three_times=p.mort_ci_factor() == 3
    and [P.expense_claim, P.expense_maint, P.inflation_rate] == [300000, 5000, 0.01],
    six_in_ten=0.6 < D["pre"][LAST] + D["post"][LAST] < 0.61,
    seven_times=7 < D["ci_rate"][19] / D["mort_rate"][19] < 7.5,
    fates=[yes("left"), yes("dead"), yes("ill"), yes("dead2"), yes("left2")] == [433, 140, 427, 405, 23],
    two_thirds=0.65 < sum(D["left"][:60]) / sum(D["left"]) < 0.67,
    fourteen_years=13.5 < D["gap"] < 14,
    same_without_interest=abs(D["price"]["early0"] / D["price"]["late0"] - 1) < 1e-9 and P.prem_int_rate == 0.025,
    a_quarter_more=0.235 < D["price"]["early"] / D["price"]["late"] - 1 < 0.245,
    millions=[mln("ci"), mln("death_ci"), round(D["flat"] / 1e6)] == [34, 36, 8],
    last_part=round(sum(D["death_ci"]) / sum(D["dead2"]) / 1e6) == 89 and p.resid_floor_mult() == 1.05,
    grows_from=[1.05 * p.pol_val_pp(t) > 2e7 for t in (78, 79)] == [False, True],
    twenty_and_fifty=[y for y in range(n // 12) if sum(D["prem"][12 * y : 12 * y + 12]) > 0] == list(range(20))
    and n // 12 == 71,
    years_up=[y + 1 for y, v in enumerate(net) if v > 0] == list(range(2, 21)),
)
assert all(said.values()), [k for k, v in said.items() if not v]
assert all(abs(D["pre"][t] - D["ill"][t] - D["dead"][t] - D["left"][t] - D["pre"][t + 1]) < 1e-12 for t in range(n - 1))
assert all(
    abs(D["post"][t] + D["ill"][t] - D["dead2"][t] - D["left2"][t] - D["post"][t + 1]) < 1e-12 for t in range(n - 1)
)
json.dump(D, open("data.json", "w"), default=float)
