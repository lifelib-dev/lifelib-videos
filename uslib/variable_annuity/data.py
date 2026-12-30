"""Runs VA_US_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/VA_US_S

Model points 1 (the example contract), 3 (the falling market) and 4 (the excess withdrawal) run as shipped.
The random markets are made up for the video: market k is the uslib return path of model point 1 with random
swings added, lognormal, 16% a year for the equity fund and 5% for the bond fund, seed k. Each one is a run of
model point 1 with inv_return_mth replaced, in memory only. Market 165 is also the bumpy market of the two
scenes that explain the bases."""

import json, sys
from multiprocessing import Pool
import numpy as np, modelx as mx

VOL, MARKETS, BUMPY = {1: 0.16, 2: 0.05}, 400, 165
SER = dict(
    av="av_pp",
    gwb="gwb_pp",
    rb="rb_pp",
    db="db_pp",
    np="np_pp",
    gawa="gawa_pp",
    wd="wd_pp",
    pay="glwb_payment_pp",
    fg="fee_glwb_pp",
    fd="fee_gmdb_pp",
    ac="asset_charge_pp",
    fe="fund_expense_pp",
    mf="maint_fee_pp",
    gross="gross_inv_income_pp",
    inv="inv_income_pp",
    bonus="bonus_pp",
    claim="gmdb_claim_pp",
    pif="pols_if",
    lapse="lapse_rate",
    base="lapse_rate_base",
    mult="lapse_dyn_mult",
    wdf="lapse_wd_factor",
    sc="surr_charge_rate",
)


def series(p, keys=SER):
    r = range(p.proj_len())
    d = {k: [float(p.cells[SER[k]](t)) for t in r] for k in keys}
    d["su"] = [t for t in r if p.is_stepup(t)]
    d["dry"] = next((t for t in r if p.depleted_flag(t)), None)
    return d


def bumpy_model(src):
    m = mx.read_model(src)
    P = m.Projection
    r = range(P[1].proj_len())
    base = {i: np.array([P[1].inv_return_mth(t, i) for t in r]) for i in VOL}
    P.path = None
    P.inv_return_mth.formula = lambda t, i: path[i][t]

    def run(k):
        z = np.random.default_rng(k).normal(size=(2, len(r)))
        P.path = {i: ((1 + base[i]) * np.exp(z[i - 1] * v / 12**0.5) - 1).tolist() for i, v in VOL.items()}
        return P[1]

    return run


def markets(a):
    src, ks = a
    run = bumpy_model(src)
    out = []
    for k in ks:
        p = run(k)
        n = p.proj_len()
        out.append(
            dict(
                av=[round(p.av_pp(t)) for t in range(2, 600, 3)],
                dry=next((t for t in range(n) if p.depleted_flag(t)), n),
                inc=p.gawa_pp(120),
                last=p.gawa_pp(n - 1),
            )
        )
    return out


if __name__ == "__main__":
    src = sys.argv[1].rstrip("/")
    m = mx.read_model(src)
    P = m.Projection
    p = P[1]
    n = p.proj_len()
    D = dict(n=n)
    for k in (1, 3):
        D[str(k)] = series(P[k])
        D[str(k)]["checks"] = [P[k].check_av_roll_fwd(), P[k].check_pols_roll_fwd(), P[k].check_charge_split()]
    D["b"] = series(bumpy_model(src)(BUMPY), ("av", "gwb", "rb", "db", "bonus", "wd", "gawa", "fg", "fd"))
    c = p.result_cf()
    D["cf"] = {x: c[x].tolist() for x in c.columns}
    D["cf"]["gmdb"] = [p.gmdb_claims(t) for t in range(n)]
    D["cf"]["ga"] = [p.net_cf_ga(t) for t in range(n)]
    t = 23
    D["month"] = dict(
        t=t,
        open=p.av_pp_at(t, "BEF_PREM"),
        prem=p.premium_pp(t),
        wd=p.wd_pp(t),
        ret={i: p.inv_return_mth(t, i) for i in (1, 2)},
        bef_fee=p.av_pp_at(t, "BEF_FEE"),
        gwb0=p.gwb_pp_at(t, "BEF_ANNIV"),
        gwb1=p.gwb_pp_aft_bonus(t),
        rb0=p.rb_pp_at(t, "BEF_ANNIV"),
        charge=p.charge_pp(t),
        pif0=p.pols_if(t),
        pif1=p.pols_if(t + 1),
        death=p.pols_death(t),
        surr=p.pols_lapse(t),
    )
    q = P[4]
    t = 60
    D["excess"] = dict(
        age=q.age(t),
        wd=q.wd_pp(t),
        limit=q.wd_limit_pp(t),
        gwb0=q.gwb_pp_at(t, "BEF_WD"),
        gwb1=q.gwb_pp(t),
        gawa1=q.gawa_pp(t),
        factor=q.excess_factor(t),
    )
    g = m.Data.gawa_pct_table().loc["s3_single"]
    D["rates"] = [[int(a), float(v)] for a, v in g["gawa_pct"].items()]
    s = m.Data.cdsc_table().loc["commission_7yr"]
    D["cdsc"] = [float(v) for v in s["surr_charge_rate"]]
    with Pool(4) as pool:
        D["mk"] = sum(pool.map(markets, [(src, range(MARKETS)[j::4]) for j in range(4)]), [])
    json.dump(D, open("data.json", "w"), default=float)
