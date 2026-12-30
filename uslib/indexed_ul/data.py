"""Runs IUL_US_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/IUL_US_S"""

import json, sys
import numpy as np, modelx as mx

SRC = sys.argv[1]
m = mx.read_model(SRC)
P = m.Projection
D = {}


def run(p, full=False):
    r = range(p.proj_len())
    d = dict(n=len(r))
    for k, f in dict(
        av="av_pp",
        db="db_pp",
        naar="net_amt_at_risk",
        coi="coi_pp",
        md="mth_deduction_pp",
        int="inv_income_pp",
        np="prem_to_av_pp",
        gp="premium_pp",
        cr="index_credit_pp",
        ix="index_level",
        sw="sweep_pp",
        sc="surr_charge_pp",
        csv="csv_pp",
        pif="pols_if",
        cnt="seg_count",
        segtot="seg_bal_tot_pp",
        fa="fa_pp",
    ).items():
        d[k] = [p.cells[f](t) for t in r]
    d["ret"] = [p.seg_return(t) if t >= 12 else 0.0 for t in r]
    d["rate"] = [p.index_credit_rate(p.seg_return(t)) if t >= 12 else 0.0 for t in r]
    d["cor"] = [p.db_pp(t) > p.sum_assured_at(t) + 0.01 for t in r]
    d["short"] = [bool(p.is_shortfall(t)) for t in r]
    d["checks"] = [
        bool(getattr(p, c)()) for c in ("check_av_components", "check_av_roll_fwd", "check_seg_ladder", "check_margin")
    ]
    if full:
        for k, a in (
            ("prem", ("premiums",)),
            ("death", ("claims", "DEATH")),
            ("surr", ("claims", "LAPSE")),
            ("exp", ("expenses",)),
            ("tax", ("premium_taxes",)),
            ("net", ("net_cf",)),
        ):
            d[k] = [p.cells[a[0]](t, *a[1:]) for t in r]
        d["coir"] = [p.coi_rate(t) for t in r]
        d["guar"] = p.index_cap_guar
        d["trace"] = {
            s: p.fa_pp_at(12, s) for s in ("BEF_PREM", "BEF_CREDIT", "BEF_WD", "BEF_FEE", "BEF_SWEEP", "BEF_INV")
        }
        d["seg11"] = p.seg_bal_pp(11, 0)
        d["roll"] = p.seg_roll_pp(12)
    return d


D["1"] = run(P[1], True)
D["3"] = run(P[3])
D["4"] = run(P[4])
D["seg4"] = [[P[4].seg_bal_pp(t, s) for t in range(36)] for s in range(24)]  # monthly premiums: the ladder of segments
D["credit"] = {str(r): P[1].index_credit_rate(r) for r in (0.06, 0.12, -0.15)}
# A bumpy index with the same average growth: yearly lognormal steps, 16% volatility (the technical notes' figure), scaled to end where the level path ends.
# Seed 346 is a typical draw: it credits 5.34% a year on average, the mean of 20,000 such paths, with 35% of years at the floor and 42% at the cap.
Y = 77
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 346
z = np.random.default_rng(SEED).normal(size=(Y, 12)) * 0.16 / 12**0.5
z = z.reshape(-1)
N = 912
z = z[:N]
z += np.log(1.064) / 12 - z.mean()
path = [4500.0] + list(4500 * np.exp(np.cumsum(z)))
D["seed"] = SEED
P.bumpy = path
P.index_level.formula = lambda t: bumpy[duration_mth(t)]
D["b"] = run(P[1])
D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
json.dump(D, open("data.json", "w"), default=float)
