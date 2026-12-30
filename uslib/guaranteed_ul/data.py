"""Runs ULSG_US_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/ULSG_US_S"""

import json, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
D = {}
D["cells"] = len(P.cells)
for k in (2,):
    p = P[k]
    n = p.proj_len()
    r = range(n)
    d = dict(n=n)
    for key, f in dict(
        gp="premium_pp",
        np="prem_to_av_pp",
        nps="prem_to_sg_pp",
        av="av_pp",
        sg="sg_pp",
        db="db_pp",
        naar="net_amt_at_risk",
        snaar="sg_net_amt_at_risk",
        coi="coi_pp",
        scoi="sg_coi_pp",
        md="mth_deduction_pp",
        smd="sg_deduction_pp",
        taken="mth_deduction_taken_pp",
        forg="mth_deduction_forgone_pp",
        int="inv_income_pp",
        sint="sg_inv_income_pp",
        sc="surr_charge_pp",
        csv="csv_pp",
        pif="pols_if",
        lapse="lapse_rate",
        dyn="lapse_rate_dyn_mult",
        mort="mort_rate",
        status="status",
        act="is_guar_active",
        catchup="catch_up_prem_pp",
        rate="coi_rate",
        srate="sg_coi_rate",
        prem="premiums",
        exp="expenses",
        net="net_cf",
        tax="premium_taxes",
        dead="pols_death",
        lapsed="pols_lapse",
        roped="pols_rop",
        graced="pols_lapse_grace",
    ).items():
        c = p.cells[f]
        d[key] = [c(t) for t in r]
    for key, kd in dict(death="DEATH", surr="LAPSE", rop="REFUND").items():
        d[key] = [p.claims(t, kd) for t in r]
    d["checks"] = [p.check_av_roll_fwd(), p.check_sg_roll_fwd(), p.check_margin()]
    d["trace"] = {
        s: [p.av_pp_at(0, s), p.sg_pp_at(0, s)] for s in ("BEF_PREM", "BEF_WD", "BEF_FEE", "BEF_COI", "BEF_INV")
    }
    d["refund"] = {
        t: [p.cum_prem_pp(t), p.claim_pp(t, "REFUND"), p.csv_pp(t), p.age(t)] for t in (240, 300)
    }  # the two return-of-premium windows
    D[str(k)] = d
D["checks"] = {k: [P[k].check_av_roll_fwd(), P[k].check_sg_roll_fwd(), P[k].check_margin()] for k in (1, 3, 4)}
p = P[2]
D["pstar"] = p.no_lapse_premium()
D["solve"] = {
    str(q): [p.sg_pp_solve(t, q) for t in range(p.solve_len())]
    for q in (6000, 8000, 10000, 10584, 10800, D["pstar"], 12000)
}
D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
json.dump(D, open("data.json", "w"), default=lambda o: o.item() if hasattr(o, "item") else str(o))
