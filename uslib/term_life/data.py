"""Runs Term_US_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/Term_US_S"""

import json, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
D = dict(cells=len(P.cells))
for k in (
    1,
    2,
):  # the two model points differ only in the mortality multiplier after the level period: 1 sets it, 2 takes it from the rule
    p = P[k]
    n = p.proj_len()
    d = dict(
        n=n,
        term=p.policy_term(),
        face=p.sum_assured(),
        jump=p.jump_ratio(),
        shock=p.shock_lapse_rate(),
        m1=p.plt_mort_factor_init(),
    )
    for key, f in dict(
        age="age",
        pif="pols_if",
        dead="pols_death",
        lapsed="pols_lapse",
        conv="pols_conv",
        matured="pols_maturity",
        prem="premiums",
        comm="commissions",
        tax="premium_taxes",
        exp="expenses",
        claim="claims",
        credit="conv_credits",
        net="net_cf",
        ap="premium_pp_ann",
        q="mort_rate",
        qm="mort_rate_mth",
        w="lapse_rate",
        wm="lapse_rate_mth",
    ).items():
        c = p.cells[f]
        d[key] = [c(t) for t in range(n)]
    d["mult"] = [p.plt_mort_factor(i) for i in range(1, 16)]
    a = p.result_cf_annual()
    d["year"] = {c: a[c].tolist() for c in a.columns}
    left = d["pif"][1:] + [0.0]  # the roll-forward closes: who leaves in month t is dead, converted, lapsed or expired
    assert all(
        abs(d["pif"][t] - left[t] - d["dead"][t] - d["lapsed"][t] - d["conv"][t] - d["matured"][t]) < 1e-12
        for t in range(n)
    )
    D[str(k)] = d
D["shock_table"] = m.Data.shock_lapse_table()[["jump_lo", "jump_hi", "shock_lapse_rate"]].values.tolist()
D["files"] = sorted(
    f
    for f in (
        getattr(m.Data, r)
        for r in ("model_point_file", "premium_rates_file", "mort_table_file", "class_factor_file", "shock_lapse_file")
    )
)
D["assume"] = {
    r: getattr(P, r)
    for r in (
        "premium_tax_rate",
        "expense_acq",
        "expense_maint",
        "inflation_rate",
        "conv_rate_base",
        "conv_rate_final",
        "expiry_age",
    )
}
D["comm"] = [P[2].comm_rate(t) for t in (0, 12, 120)]
D["mp"] = m.Data.model_point_table().reset_index().astype(object).where(lambda x: x.notna(), None).values.tolist()
json.dump(D, open("data.json", "w"), default=float)
