"""Runs Pflege_DE_S and writes data.json, the model figures that the video shows. Usage: python data.py PATH_TO/Pflege_DE_S

The policies are model points 1 and 2 as shipped: a woman and a man of 45, with the same cover and the same premium.

The model counts who is in care, and not who has ever been paid an annuity. That is worked out here, by following the
model's own monthly probabilities for two groups: those who have been paid, and those who have not.

The script stops if a figure that the narrator says no longer matches the model."""

import json, sys
from pathlib import Path

import modelx as mx

# The share of people in need of care, by age group, in December 2025 (Federal Statistical Office, 17 December 2026), and
# what residents of a nursing home pay themselves per month in their first year, on average, on 1 July 2026 (vdek):
# care, board and lodging, and the building. Neither is in delib, whose pages have the counts for 2023 and January 2026.
# The scheme's amount for grade 3 is that of section 43 of the Eleventh Book of the Social Code.
PUBLISHED = dict(need={"70 to 74": 12, "90 and over": 88}, home=[1775, 1068, 521], scheme=1319)
GRADES = range(1, 6)


def policy(p):
    """one model point, one value per month: who is in force, what moves them, and the cash flows"""
    for check in "check_net_cf check_pols_roll_fwd check_states check_waiver check_esc_ledger check_prem_equiv".split():
        assert p.cells[check](), check
    r = range(p.proj_len())
    d = {
        key: [p.cells[f](t) for t in r]
        for key, f in dict(
            pif="pols_if",
            healthy="pols_act",
            care="pols_care",
            payers="pols_prem",
            paid="pols_waived",
            dead="pols_death",
            lapsed="pols_lapse",
            prem="premiums",
            exp="expenses",
            cexp="claim_expenses",
            net="net_cf",
        ).items()
    }
    for k in ("ANNUITY", "LAPSE"):
        d[k] = [p.claims(t, k) for t in r]
    assert not any(p.claims(t, "DEATH") for t in r)
    for key, f in dict(pg="pols_pg", new="pols_entry").items():
        d[key] = [[p.cells[f](t, g) for g in GRADES] for t in r]
    for key, f in dict(worse="p_pg_worse", better="p_pg_better", die="p_pg_death").items():
        d[key] = [[p.pols_pg(t, g) * p.cells[f](t, g) for g in GRADES] for t in r]
    return d


def ever_paid(p):
    """month by month: who is paid an annuity for the first time, and who dies or cancels, before that and after it"""
    act, pg = [1.0, 0.0], [[0.0] * 5, [0.0] * 5]  # not paid yet, and paid at some time
    o = dict(first=[], lapsed=[], dead=[])
    for t in range(p.proj_len()):
        a, b, start, lapsed, dead = [0.0, 0.0], [[0.0] * 5, [0.0] * 5], 0.0, [0.0, 0.0], [0.0, 0.0]
        for k in (0, 1):
            stay = act[k] * p.p_act_stay(t) + pg[k][0] * p.p_pg_better(t, 1)
            lapsed[k] = stay * p.lapse_rate_mth(t)
            a[k] += stay * (1 - p.lapse_rate_mth(t))
            dead[k] = act[k] * p.p_act_death(t) + sum(pg[k][g - 1] * p.p_pg_death(t, g) for g in GRADES)
            for g in GRADES:
                v = act[k] * p.p_act_care(t) * p.inc_share(g) + pg[k][g - 1] * p.p_pg_stay(t, g)
                v += pg[k][g - 2] * p.p_pg_worse(t, g - 1) if g > 1 else 0
                v += pg[k][g] * p.p_pg_better(t, g + 1) if g < 5 else 0
                now = k or p.benefit_pct(g) > 0
                b[int(now)][g - 1] += v
                start += v if now and not k else 0
        act, pg = a, b
        for key, v in zip(o, (start, lapsed, dead)):
            o[key].append(v)
    return o


m = mx.read_model(sys.argv[1])
P = [m.Projection[i] for i in (1, 2)]
p = P[0]
G, H = [policy(q) for q in P]
EVER = [ever_paid(q) for q in P]
for d, e in zip((G, H), EVER):  # the two groups together are the model's own numbers
    for key in ("dead", "lapsed"):
        assert max(abs(sum(v) - w) for v, w in zip(e[key], d[key])) < 1e-12
n, x0, T = p.proj_len(), p.age_at_entry(), 420  # T: the month that is taken apart, thirty-five years on
pct = [p.benefit_pct(g) for g in GRADES]
care = m.Data.care_table()
basis = m.Data.basis_table()["value"]
pv = lambda q, v: sum(x * q.disc_factor(t) for t, x in enumerate(v))
FLOWS = ("prem", "ANNUITY", "LAPSE", "exp", "cexp", "net")
MOVES = {k: sum(G.pop(k)[T]) for k in ("new", "worse", "better", "die")}
D = dict(
    n=n,
    premium=p.premium_mth_pp(),
    pct=pct,
    published=PUBLISHED,
    month=T,
    moves=MOVES,
    enter=[p.inc_share(g) for g in GRADES],
    worse=[float(care.at[g, "det_rate"]) for g in GRADES],
    better=[float(care.at[g, "rec_rate"]) for g in GRADES],
    dying=[float(care.at[g, "mort_mult"]) for g in GRADES],
    margin={k: float(basis[k + "_margin"]) for k in ("inc", "det", "rec", "care_mort", "act_mort")},
    G=G,
    both=[
        dict(
            sum={k: sum(d[k]) for k in FLOWS + ("dead", "lapsed", "paid")},
            present={k: pv(q, d[k]) for k in FLOWS},
            ever=sum(e["first"]),
            start=x0 + sum(t * v for t, v in enumerate(e["first"])) / sum(e["first"]) / 12,
            never=sum(v[0] for v in e["dead"]),
            die=q.mort_rate(T),
        )
        for q, d, e in zip(P, (G, H), EVER)
    ],
    first=EVER[0]["first"],
    never=[v[0] for v in EVER[0]["dead"]],
    after=[v[1] for v in EVER[0]["dead"]],
)
# who is in care, by grade, over all the months of the projection, and what part of the agreed amount they get
stock = [sum(v[g - 1] for v in G["pg"]) for g in GRADES]
D["stock"] = [v / sum(stock) for v in stock]
D["average"] = [sum(a * b for a, b in zip(s, pct)) for s in (D["enter"], D["stock"])]
# how the premium is struck: what it has to pay for, valued at the start on the cautious assumptions
D["price"] = dict(
    annuities=p.epv_benefits(),
    admin=p.epv_admin() + p.epv_claim_expense(),
    sale=p.acq_expense_pp(),
    share=float(m.Data.expense_table().at["admin_prem_pct", "value"]) * p.premium_mth_pp() * p.epv_prem_units(),
    premiums=p.premium_mth_pp() * p.epv_prem_units(),
)
# what she gets back if she cancels at the end of a year, out of all the premiums until then
D["back"] = [p.rkw_pp(12 * y - 1) / p.cum_prem_max_pp(12 * y - 1) for y in range(1, n // 12 + 1)]
D["rkw"] = p.rkw_pp(T)

# what the narrator says
S, M = D["both"]
T0, V = S["sum"], {k: 1000 * G[k][T] for k in ("pif", "healthy", "care", "payers", "paid")}
k = lambda v: round(1000 * v)
# grades, pays, price
assert sum(PUBLISHED["home"]) > 3000 and list(PUBLISHED["need"].values()) == [12, 88]
assert (x0, p.rente_mth(), round(D["premium"])) == (45, 1000, 64) and pct == [0, 0.3, 0.5, 0.75, 1]
assert p.karenz_months() == p.wartezeit_months() == 0 and p.prem_end_age() == p.omega_age() == 110
assert D["back"][:2] == [0, 0] and 0 < D["back"][2] and round(max(D["back"]), 4) == 0.7
# model, with the sample policies that the screen lists, and states
assert n == 780 and sum(key.endswith("_file") for key in m.Data.refs) == 9
mp = m.Data.model_point_table()
assert len(mp) == 14 and mp.loc[6, ["sex", "age_at_entry", "prem_mode"]].tolist() == ["F", 60, "single"]
assert mp.loc[12, ["sex", "age_at_entry", "duration_mth_init", "status"]].tolist() == ["F", 55, 336, "pg3"]
assert 0.5 < sum(D["enter"][:2]) < 0.6 and sum(D["enter"][2:]) > 0.4  # most start at grade one or two
assert all(a > b for a, b in zip(D["worse"][:4], D["better"][:4])) and D["dying"][4] == 9
assert p.p_pg_better(360, 3) > p.p_pg_better(480, 3) > 0  # at 75 and at 85: recovering becomes rarer
# mix, basis
assert [round(100 * v) for v in D["average"]] == [38, 54] and 0.295 < 1 - D["average"][0] / D["average"][1] < 0.305
assert D["margin"]["inc"] > 1 > D["margin"]["rec"] and p.rechnungszins() == 0.01 and basis["unisex_mix_male"] == 0.5
assert abs(sum(D["price"][i] for i in ("annuities", "admin", "sale", "share")) - D["price"]["premiums"]) < 1e-6
# month, steps: the healthy and those at grade one pay, and the annuities are four times the premiums
assert (round(V["pif"]), round(V["care"])) == (277, 92)
assert abs(V["payers"] - V["healthy"] - 1000 * G["pg"][T][0]) < 1e-9
assert 3.9 < G["ANNUITY"][T] / G["prem"][T] < 4.05
# fates: nobody who has been paid an annuity cancels later, or hardly anybody
assert [k(T0["lapsed"]), k(S["never"]), k(S["ever"])] == [506, 181, 313] and sum(v[1] for v in EVER[0]["lapsed"]) < 5e-4
assert sum(G["lapsed"][:120]) > 0.55 * T0["lapsed"]
assert round(S["start"]) == 76 and 5.7 < T0["paid"] / S["ever"] / 12 < 5.95
assert round(T0["ANNUITY"] / S["ever"], -3) == 42000
# cash: a loss in the first month, then a gain in every month until she would be 66, and a loss in every month after that
assert G["net"][0] < 0 < min(G["net"][1:252]) and max(G["net"][252:]) < 1e-9
assert 1.09 < sum(T0[i] for i in ("ANNUITY", "LAPSE", "exp", "cexp")) / T0["prem"] < 1.11
assert S["present"]["net"] > 0 > T0["net"]
# unisex
assert abs(D["premium"] / P[1].premium_mth_pp() - 1) < 1e-12 and P[1].age_at_entry() == x0
assert S["die"] < M["die"] and T0["paid"] / S["ever"] > M["sum"]["paid"] / M["ever"]
assert 0.5 < M["sum"]["ANNUITY"] / T0["ANNUITY"] < 0.55 and M["present"]["net"] > S["present"]["net"]


def tidy(v):
    if isinstance(v, dict):
        return {a: tidy(b) for a, b in v.items()}
    if isinstance(v, (list, tuple)):
        return [tidy(b) for b in v]
    return v if isinstance(v, (int, str)) else float(f"{v:.10g}")


Path("data.json").write_text(json.dumps(tidy(D)), encoding="utf-8")
