"""Runs Basis_DE_S and writes data.json, every model figure of the video. Usage: python data.py PATH_TO/Basis_DE_S

Model point 1 is the contract of the video, and points 3, 5, 12 and 13 are named on screen as they are shipped. delib does
not ship the other runs, which are point 1 with its inputs changed in memory: a man who stops paying after ten years, one
who adds the cover for his wife, and the build-up of his pension from the part that is guaranteed.

It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too.
"""

import json
import sys

import modelx as mx

m = mx.read_model(sys.argv[1])
P, Data = m.Projection, m.Data
p = P[1]
N, T, RY, NY = p.proj_len(), p.ret_t(), p.ret_y(), p.proj_len_y()  # months, the month and the year of the first pension
R, K = range(N), range(RY)
points, behaviour, surplus, charge = (
    Data.model_point_table(),
    Data.behaviour_table(),
    Data.surplus_table(),
    Data.charge_table(),
)
point, tariff = points.loc[1], charge.loc[points.loc[1, "tariff_id"]]
D = dict(cells=len(P.cells), points=len(points))

# ---------- the contract of the video ----------
ann = p.av_pp(RY) * (1 + tariff["terminal_bonus_rate"]) * p.rentenfaktor_applied() / 10_000
D["1"] = S = dict(
    n=N,
    T=T,
    ry=RY,
    age0=p.age(0),
    year0=p.cal_year(0),
    prem=[p.prem_pp(k) for k in K],  # a year's premium, and the top-up that the model expects, of 4,000 at most
    zuz=[p.zuz_pp(k) for k in K],
    take=[p.zuz_take_up(k) for k in K],
    top=float(point["zuzahlung_pp"]),
    into=[p.prem_to_av_pp(k) for k in K],  # what reaches the account
    av=[p.av_pp(k) for k in range(RY + 1)],  # the account of a contract that pays to the end, at the start of each year
    rate=[p.cred_rate(k) for k in K],
    gtd=float(point["gtd_rate"]),
    bonus=tariff["terminal_bonus_rate"],
    factor=[float(point["rentenfaktor_gtd"]), p.rentenfaktor_curr(), p.rentenfaktor_applied()],
    inc=ann,  # the pension of a month for a man who pays to the end
    rise=p.ann_bonus_rate(RY),
    mean=p.ann_mth_pp(T),  # and the average of all who reach it, which is what the model pays
    l=[p.pols_if(t) for t in range(N + 1)],
    pay=[p.pols_paying(t) for t in range(N + 1)],
    pu=[p.pols_paidup(t) for t in range(N + 1)],
    die=[p.pols_death(t) for t in R],
    stop=[p.pols_freeze(t) for t in R],
    bf=[p.bf_rate(12 * k) for k in K],
    led=[[p.av_pp_at(k, "BEF_PREM") * p.pols_paying(12 * k) for k in range(RY + 1)]]  # the two ledgers
    + [[p.av_pu_at(k, "BEF_PREM") for k in range(RY + 1)]],
    fund=p.fund_at_conv(),
    prems=[p.premiums(t) for t in R],
    zuzs=[p.zuzahlungen(t) for t in R],
    incs=[p.claims(t, "ANNUITY") for t in R],
    exp=[p.expenses(t) for t in R],
    comm=[p.commissions(t) for t in R],
    net=[p.net_cf(t) for t in R],
)
assert sum(p.claims(t, "DEATH") + p.claims(t, "SURVIVOR") for t in R) == 0, "no death benefits"
assert {p.ann_bonus_rate(k) for k in range(RY, NY)} == {S["rise"]}

# ---------- where the money of a man who pays to the end goes, up to 67 ----------
paid = sum(S["prem"]) + sum(S["zuz"])
D["made"] = F = dict(
    paid=paid,
    admin=tariff["beta_prem"] * paid + sum(p.unit_cost_pp(k) for k in K),  # 7.5% and the fee of 36 euros a year
    sale=p.alpha_total_pp() + sum(p.alpha_zuz_pp(k) for k in K),
    reserve=sum(p.av_pp_at(k, "AFT_PREM") for k in K) * tariff["gamma_av"],  # 0.35% a year of the account
    interest=sum(p.av_pp_at(k, "AFT_PREM") * p.cred_rate(k) for k in K),
    av=p.av_pp(RY),
    fund=p.av_pp(RY) * (1 + tariff["terminal_bonus_rate"]),
)
F["charges"] = F["admin"] + F["sale"] + F["reserve"]
D["sale"] = [p.alpha_amort_pp(k) for k in K]

# ---------- the sixth year: the payments in its first month, deaths in every month, the rest at its end ----------
k = 5
first, last = 12 * k, 12 * k + 11
D["year"] = dict(
    k=k,
    t=[first, last],
    prems=p.premiums(first),
    zuzs=p.zuzahlungen(first),
    comm=p.commissions(first),
    die=sum(p.pols_death(t) for t in range(first, last + 1)),
    exp=sum(p.expenses(t) for t in range(first, last + 1)),
    start=p.av_pp(k),
    into=p.prem_to_av_pp(k),
    charges=p.prem_pp(k) + p.zuz_pp(k) - p.prem_to_av_pp(k),
    interest=p.av_pp_at(k, "AFT_INT") - p.av_pp_at(k, "AFT_PREM"),
    end=p.av_pp(k + 1),
    stop=p.pols_freeze(last),
    l=[p.pols_if(first), p.pols_if(last + 1)],
    pay=[p.pols_paying(first), p.pols_paying(last + 1)],
)

# ---------- the model's own checks, and what is left for the insurer ----------
checks = [c for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]
D["checks"] = {k: [getattr(P[k], c)() for c in checks] for k in points.index}
v = [1.0]
for t in R:
    v.append(v[-1] / (1 + p.cred_rate(t // 12)) ** (1 / 12))
D["left"] = sum(c * d for c, d in zip(S["net"], v))  # in the money of the first day, at the rates that he is credited


# ---------- runs that delib does not ship: point 1, with inputs changed ----------
def run(stop=None, rate=None, bonus=None, **change):
    """point 1 when nobody stops paying, or everybody does after `stop` years, with other inputs changed at will"""
    a, b, s, c = points.copy(), behaviour.copy(), surplus.copy(), charge.copy()
    for name, x in change.items():
        a.loc[1, name] = x
    b["bf_rate"] = [float(year == stop) for _, year in b.index]
    if rate is not None:
        s["decl_rate"] = rate
    if bonus is not None:
        c["terminal_bonus_rate"] = bonus
    Data.model_point_table, Data.behaviour_table, Data.surplus_table, Data.charge_table = a, b, s, c
    return P[1]


runs = {}
q = run()
runs["full"] = q.ann_mth_pp(T)
q = run(stop=10)
runs["ten"] = q.ann_mth_pp(T)
D["ten"] = [q.av_pp(k) if k <= 10 else q.av_pu_at(k, "BEF_PREM") / q.pols_paidup(12 * k) for k in range(RY + 1)]
runs["wife"] = run(surv_annuity_rate=0.60).ann_mth_pp(T)
low = dict(rate=0.0, bonus=0.0, rf_scenario_id="low")  # nothing but the guarantees: below them, the model pays them
runs["sure"] = run(**low).ann_mth_pp(T)
runs["interest"] = run(bonus=0.0, rf_scenario_id="low").ann_mth_pp(T)
runs["bonus"] = run(rf_scenario_id="low").ann_mth_pp(T)
D["runs"] = runs

# ---------- what the narration says, and what is typed into scenes.py ----------
Data.model_point_table, Data.behaviour_table, Data.surplus_table, Data.charge_table = points, behaviour, surplus, charge
assert P[1].ann_mth_pp(T) == S["mean"], "the runs must leave point 1 as it was"
rival = P[13].rentenfaktor_curr()  # the insurer's offer where the guarantee beats it
assert P[13].rentenfaktor_applied() == points.loc[13, "rentenfaktor_gtd"] > rival
tot = {k_: sum(S[k_]) for k_ in ("prems", "zuzs", "incs", "exp", "comm")}
D["total"] = dict(tot, gin=tot["prems"] + tot["zuzs"], out=tot["incs"] + tot["exp"] + tot["comm"])
SAID = {
    "a man of forty-five": (S["age0"], 45),
    "six thousand euros a year": (S["prem"][0], 6000),
    "rising by two percent": (100 * (S["prem"][1] / S["prem"][0] - 1), 2),
    "up to four thousand": (S["top"], 4000),
    "from sixty-seven": (S["age0"] + RY, 67),
    "870 euros a month": (S["inc"] / 10, 87),
    "if it starts in 2048": (S["year0"] + RY, 2048),
    "390 euros after ten years": (runs["ten"] / 10, 39),
    "smaller by seven percent": (100 * (1 - runs["wife"] / S["inc"]), 7),
    "seven and a half percent of each payment": (1000 * tariff["beta_prem"], 75),
    "spread over five years": (sum(x > 0 for x in D["sale"]), 5),
    "two point six percent at first": (1000 * S["rate"][0], 26),
    "with one percent guaranteed": (100 * S["gtd"], 1),
    "he pays in 237 thousand": (F["paid"] / 1000, 237),
    "has grown to 266": (F["av"] / 1000, 266),
    "28 are guaranteed": (100 * S["factor"][0], 2800),
    "here, 31 and a half": (100 * S["factor"][1], 3150),
    "he gets the higher": (100 * S["factor"][2], 3150),
    "seven input files": (len([f for f in dir(Data) if f.endswith("_file")]), 7),
    "month 264": (T, 264),
    "up to age 121": (S["age0"] + NY - 1, 121),
    "four percent in each of the first five years": (1000 * sum(S["bf"][:5]), 200),
    "67 have died": (1000 * sum(S["die"][:T]), 67),
    "420 have stopped": (1000 * S["pu"][T], 420),
    "513 have paid to the end": (1000 * S["pay"][T], 513),
    "about 640 euros are certain": (runs["sure"] / 10, 64),
    "for twenty-two years": (RY, 22),
    "165 thousand come in": (D["total"]["gin"] / 1000, 165),
    "276 thousand go out": (D["total"]["out"] / 1000, 276),
}
SHOWN = {
    "2.5% of the planned premiums": (1000 * tariff["zill_rate"], 25),
    "2.5% of each top-up": (1000 * tariff["alpha_zuz_rate"], 25),
    "36 euros a year": (tariff["unit_cost_pp"], 36),
    "0.35% a year of the account": (10000 * tariff["gamma_av"], 35),
    "then 2.4%": (1000 * S["rate"][10], 24),
    "and 2.2%": (1000 * S["rate"][20], 22),
    "a final bonus of 4%": (1000 * S["bonus"], 40),
    "the pension rises by 1% a year": (1000 * S["rise"], 10),
    "3% stop in years six to ten": (1000 * S["bf"][5], 30),
    "2% after that": (1000 * S["bf"][10], 20),
    "924 months": (N, 924),
    "13 example contracts": (len(points), 13),
    "point 5 pays once": (points.loc[5, "prem_base_pp"], 60000),
    "point 5 is 58": (points.loc[5, "entry_age"], 58),
    "point 3 covers his wife at 60%": (100 * points.loc[3, "surv_annuity_rate"], 60),
    "point 12 starts at 70": (points.loc[12, "ret_age"], 70),
    "point 12 has twenty years guaranteed": (points.loc[12, "guarantee_period_y"], 20),
    "point 13 is guaranteed 34.00": (100 * points.loc[13, "rentenfaktor_gtd"], 3400),
    "point 13 is offered 27.72": (100 * rival, 2772),
    "top-ups from 2,800": (min(S["zuz"]) / 100, 28),
    "to 3,600 on average": (max(S["zuz"]) / 100, 36),
    "the sixth year starts in month 60": (D["year"]["t"][0], 60),
    "and ends in month 71": (D["year"]["t"][1], 71),
    "rates from 2.6% down to 2.2%": (1000 * min(S["rate"]), 22),
}  # typed into scenes.py
for k_, (x, said) in (SAID | SHOWN).items():
    assert round(x) == round(said), f"{k_}: the model gives {x}"
close = lambda a, b: abs(a - b) < 1e-6 * max(1, abs(b))
assert close(runs["full"], S["inc"]), "his pension is the one of a run in which nobody stops"
assert close(F["paid"] - F["charges"] + F["interest"], F["av"]), "paid in, less charges, plus interest"
assert close(sum(x[RY] for x in S["led"]) * (1 + S["bonus"]), S["fund"]), "the two ledgers are added up"
assert close(S["fund"] / S["l"][T] * S["factor"][2] / 10_000, S["mean"])
assert runs["sure"] < runs["interest"] < runs["bonus"] < runs["full"], "the steps add up to his pension"
assert all(a >= b for a, b in zip(S["bf"], S["bf"][1:])), "and fewer after that"
assert N - T > 12 * 50, "for more than fifty years"
assert all(all(x) for x in D["checks"].values()), "a check of the model fails"
json.dump(D, open("data.json", "w"), default=float)
