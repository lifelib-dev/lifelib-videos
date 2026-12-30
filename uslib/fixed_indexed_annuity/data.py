"""Runs FIA_US_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/FIA_US_S"""

import json, sys
import modelx as mx

SRC = sys.argv[1]
m = mx.read_model(SRC)
P = m.Projection
D = {}


def run(p):
    """One contract: d["y"] by contract year, read at the anniversary that closes it, and d["m"] by month."""
    n = p.proj_len()
    T = range(11, n, 12)
    M = range(n)
    y = {}
    f = {}
    d = dict(n=n, y=y, m=f)
    for k, c in dict(
        ret="index_return",
        cr="credit_rate",
        open="av_pp_year_open",
        ic="index_credit_pp",
        fee="rider_charge_pp",
        roll="rollup_pp",
        stk="stack_pp",
        bb="benefit_base_pp",
        lw="lw_pp",
        ask="wd_pp",
        paid="wd_payment_pp",
        av="av_pp",
        mgv="mgsv_pp",
        csv="surr_benefit_pp",
        scr="surr_charge_rate",
        sc="surr_charge_pp",
        vest="vest_rate",
        cb="surr_clawback_pp",
        mva="mva_pp",
        free="free_wd_allow",
        phase="phase",
        age="exercise_age",
        lapse="lapse_rate",
        over="wd_excess_pp",
    ).items():
        y[k] = [p.cells[c](t) for t in T]
    y["own"] = [
        max(0.0, min(v, p.av_pp_at(t, "BEF_WD"))) for t, v in zip(T, y["paid"])
    ]  # the part of each payment that the account can fund; the insurer pays the rest
    for k, c in dict(
        pif="pols_if",
        death="pols_death",
        surr="pols_lapse",
        exp="expenses",
        av="av_pp",
        ic="index_credit_pp",
        fee="rider_charge_pp",
        paid="wd_payment_pp",
        net="net_cf",
    ).items():
        f[k] = [p.cells[c](t) for t in M]
    S = lambda g: [sum(g(t) for t in range(k, k + 12)) for k in range(0, n, 12)]
    d["cf"] = dict(
        prem=S(p.premiums),
        surr=S(lambda t: p.claims(t, "LAPSE")),
        death=S(lambda t: p.claims(t, "DEATH")),
        exp=S(p.expenses),
        net=S(p.net_cf),
        own=[v * p.pols_if(t) for t, v in zip(T, y["own"])],
        ins=[(v - o) * p.pols_if(t) for t, v, o in zip(T, y["paid"], y["own"])],
    )
    d["checks"] = [
        bool(p.check_av_roll_fwd()),
        bool(p.check_pols_roll_fwd()),
        all(
            abs(a - b) < 0.01
            for a, b in zip(
                d["cf"]["net"],
                [
                    d["cf"]["prem"][i] - sum(d["cf"][k][i] for k in ("own", "ins", "surr", "death", "exp"))
                    for i in range(n // 12)
                ],
            )
        ),
    ]
    return d


# The example contract is the specification's anchor cell, male 62, $100,000, income from 70, on the model's "growth" index path.
# No model point has exactly that combination, so it is model point 9 with the start of the income moved from 85 to 70.
C = P[9]
C.cells["income_start_age"][()] = 70
D["c"] = run(C)
D["mp"] = [
    int(C.age_at_entry()),
    C.sex(),
    C.premium_pp(),
    C.bonus_rate(),
    C.cap_rate(),
    C.scenario_id(),
    C.stack_factor(),
]
D["fee_rate"] = P.rider_charge_rate
D["no_rider"] = run(P[6])  # as shipped: the same contract without the income rider
m2 = mx.read_model(SRC, name="over")
X = m2.Projection[9]
X.cells["income_start_age"][()] = 70
X.cells["utilization_intensity"][()] = 1.05
D["x"] = run(X)  # and with 5% more than the guaranteed amount taken every year
D["ship9"] = run(
    mx.read_model(SRC, name="ship").Projection[9]
)  # model point 9 as shipped: the same until the income starts
D["credit"] = {str(r): C.credit_rate_on(r, "cap") for r in (0.03, 0.12, -0.08)}
t = m.Data.payout_rate_table().reset_index()
D["payout"] = t[["age_lo", "age_hi", "payout_rate_single", "payout_rate_joint"]].astype(float).values.tolist()
json.dump(D, open("data.json", "w"), default=float)
