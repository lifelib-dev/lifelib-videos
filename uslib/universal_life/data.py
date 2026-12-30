"""Runs UL_US_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/UL_US_S"""

import json, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
D = {}
D["cells"] = len(P.cells)
for k in (1, 2):
    p = P[k]
    n = p.proj_len()
    r = range(n)
    d = dict(n=n)
    d["av"] = [p.av_pp(t) for t in r]
    d["db"] = [p.db_pp(t) for t in r]
    d["naar"] = [p.net_amt_at_risk(t) for t in r]
    d["coi"] = [p.coi_pp(t) for t in r]
    d["md"] = [p.mth_deduction_pp(t) for t in r]
    d["fee"] = [p.maint_fee_pp(t) for t in r]
    d["int"] = [p.inv_income_pp(t) for t in r]
    d["np"] = [p.prem_to_av_pp(t) for t in r]
    d["gp"] = [p.premium_pp(t) for t in r]
    d["sc"] = [p.surr_charge_pp(t) for t in r]
    d["csv"] = [p.csv_pp(t) for t in r]
    d["pif"] = [p.pols_if(t) for t in r]
    d["lapse"] = [p.lapse_rate(t) for t in r]
    d["cf"] = [p.corridor_factor(t) for t in r]
    d["short"] = [bool(p.is_shortfall(t)) for t in r]
    d["prem"] = [p.premiums(t) for t in r]
    d["death"] = [p.claims(t, "DEATH") for t in r]
    d["surr"] = [p.claims(t, "LAPSE") for t in r]
    d["exp"] = [p.expenses(t) for t in r]
    d["tax"] = [p.premium_taxes(t) for t in r]
    d["net"] = [p.net_cf(t) for t in r]
    d["coig"] = [p.coi_rate_guar(t) for t in r]
    d["mec"] = [bool(p.is_mec(t)) for t in r]
    d["gpt"] = [bool(p.gpt_ok(t)) for t in r]
    d["checks"] = [p.check_av_roll_fwd(), p.check_margin()]
    d["trace"] = {s: p.av_pp_at(0, s) for s in ("BEF_PREM", "BEF_WD", "BEF_FEE", "BEF_INV")}
    D[str(k)] = d
D["checks3"] = [P[3].check_av_roll_fwd(), P[3].check_margin()]
D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
json.dump(D, open("data.json", "w"), default=float)
