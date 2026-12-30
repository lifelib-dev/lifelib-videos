"""Runs DIA_US_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/DIA_US_S"""

import json, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
D = {}
D["cells"] = len(P.cells)
# 1 the example contract, 4 the same without a death benefit; 3 the example with computed pricing factors, 13 the same with the start date moved
for k in (1, 3, 4, 13):
    p = P[k]
    n = p.proj_len()
    r = range(n)
    T = p.income_start_mth()
    d = dict(
        n=n,
        T=T,
        form=p.income_form(),
        db_form=p.db_form(),
        sex=p.sex(1),
        age0=p.age_at_entry(1),
        basis=p.factor_basis(),
    )
    d["l"] = [p.lives_if(t, 1) for t in range(n + 1)]
    d["cp"] = [p.cum_premium_pp(t) for t in r]
    d["B"] = [p.annual_income(t) for t in r]
    d["pp"] = [p.premium_pp(t) for t in r]
    d["inst"] = [p.annuity_pp_sched(t) for t in r]
    d["cum"] = [p.cum_annuity_pp(t) for t in r]
    d["rb"] = [p.refund_balance(t) for t in r]
    d["dbpp"] = [p.claim_pp(t, "DEATH") for t in r]
    d["prem"] = [p.premiums(t) for t in r]
    d["inc"] = [p.annuity_payments(t) for t in r]
    d["db"] = [p.claims(t, "DEATH") for t in r]
    d["ref"] = [p.claims(t, "REFUND") for t in r]
    d["exp"] = [p.expenses(t) for t in r]
    d["net"] = [p.net_cf(t) for t in r]
    d["gyrs"] = p.guarantee_yrs()
    d["checks"] = [
        p.check_lives_roll_fwd(),
        p.check_income_roll_fwd(),
        p.check_payment_factor(),
        p.check_commutation_value(),
    ]
    d["price"] = {
        t: dict(
            payout=p.payout_factor(),
            years=p.deferral_yrs(t),
            disc=p.pricing_disc_factor(p.deferral_yrs(t)),
            surv=p.surv_to_income_start(t),
            a_def=p.annuity_factor_def(t),
            rop=p.rop_factor(t),
            rate=p.purchase_rate(t),
            slice=p.premium_pp(t) * p.purchase_rate(t),
        )
        for t in (0, 60)
    }
    D[str(k)] = d
D["load"], D["ip"], D["omega"] = P.expense_load, P.pricing_rate, P.omega_age
# the start-date change of point 13: the value, at the month of the change, of $1 a year from the old date and from the new one
p = P[13]
a = p.adjust_mth()
g = p.guarantee_mths_pricing()
i = p.repricing_rate()
D["move"] = dict(
    mth=a,
    old=p.annuity_factor(p.income_start_mth_init(), g, i, a),
    new=p.annuity_factor(p.adjust_start_mth(), g, i, a),
    factor=p.adjust_income_factor(),
)
# how the payment changes with every start age she may choose, 75 to 85
D["move"]["path"] = [
    p.annuity_factor(p.income_start_mth_init(), g, i, a) / p.annuity_factor(12 * y, g, i, a) for y in range(15, 26)
]
D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
json.dump(D, open("data.json", "w"), default=float)
