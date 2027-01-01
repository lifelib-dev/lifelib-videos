"""Runs Endowment_JP_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/Endowment_JP_S
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too.
"""

import json, os, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
MONTHLY = dict(
    pif="pols_if",
    pay="pols_if_pay",
    wv="pols_wv",
    dead="pols_death",
    waived="pols_waived",
    left="pols_lapse",
    prem="premiums",
    exp="expenses",
    cexp="claim_expenses",
    comm="commissions",
    net="net_cf",
)
YEARLY = dict(W="pol_val_pp", Wb="pol_val_pre_pp", cv="cv_pp", cum="prem_cum_pp", pct="benefit_pct")


def run(p):
    r, k = range(p.proj_len()), range(p.policy_term() + 1)
    d = {n: [p.cells[c](t) for t in r] for n, c in MONTHLY.items()}
    for n, kind in dict(death="DEATH", surr="LAPSE", staged="STAGED", mat="MATURITY").items():
        d[n] = [p.claims(t, kind) for t in r]
    d.update({n: [p.cells[c](j) for j in k] for n, c in YEARLY.items()})  # at each anniversary, 0 at issue
    d["Vm"] = [p.pol_val_pre_at_m(u) for u in range(p.proj_len() + 1)]  # after u months, before a payment due then
    d["pif_end"] = p.pols_maturity(p.proj_len() - 1)
    d.update(n=p.policy_term(), m=p.prem_term(), S=p.sum_assured(), P=p.premium_pp(), ratio=p.henreiritsu())
    d["net_prem"] = p.prem_net_level_pp()
    return d


a, e = P[1], P[2]  # the endowment, and the education endowment
D = {"1": run(a), "2": run(e)}
A, C = D["1"], D["2"]

# One year's premium of the endowment, in three parts: what saves for the payment at the end and what covers the deaths
# before it add up to the net level premium, and the rest is the loading.
i, x, n = a.i_cv, a.issue_age(), a.policy_term()
live = a.surv_prob(x, n) / (1 + i) ** n  # the value today of 1 paid to those who reach the end
per = a.sum_assured() / a.annuity_due(x, a.prem_term(), i)
D["split"] = [live * per, (a.endow_epv(x, n, i) - live) * per, a.premium_pp() - a.prem_net_level_pp()]
D["rate"] = i
D["mp"] = json.loads(m.Data.model_point_table().to_json(orient="index"))
D["checks"] = {
    str(k): [
        P[k].check_pol_val_terminal(),
        P[k].check_pols_roll_fwd(),
        P[k].check_pol_val_roll_fwd(),
        P[k].check_staged_value(),
        P[k].check_net_cf(),
    ]
    for k in m.Data.model_point_table().index
}

due = sum(C["P"] * C["pif"][t] for t in range(0, 12 * C["m"], 12))
missing = sum(C["P"] * C["wv"][t] for t in range(0, 12 * C["m"], 12))
D["waiver"] = dict(due=due, missing=missing)
end = 12 * C["m"]  # the first month without a premium
SAID = {
    "five million yen": (A["S"], 5e6),
    "bought at thirty": (x, 30),
    "a term of thirty years": (A["n"], 30),
    "the same five million at sixty": (A["W"][30], 5e6),
    "about a fifth for costs": (100 * D["split"][2] / A["P"], 19),
    "92% paid back": (100 * A["ratio"], 92),
    "premiums for 17 years": (C["m"], 17),
    "700,000 at 18": (C["S"] * C["pct"][18], 7e5),
    "a million at 22": (C["S"] * (C["n"] == 22), 1e6),
    "50,000 at three": (C["S"] * C["pct"][3], 5e4),
    "nearly 2% waived": (1000 * C["wv"][end] / C["pif"][end], 19),
    "4.8 million opens the last year": (A["W"][29] / 1e5, 48),
    "one percent interest": (100 * i, 1),
    "five million exactly": (100 * (A["W"][29] + A["net_prem"]) * (1 + i), 5e8),
    "462 surrendered": (1000 * sum(A["left"]), 462),
    "43 deaths": (1000 * sum(A["dead"]), 43),
    "495 paid at sixty": (1000 * A["pif_end"], 495),
    "almost four million of premium": (sum(A["prem"]) / 1e5, 39),
    "two and a half million in one month": (A["mat"][-1] / 1e5, 25),
    "six yen in a thousand": (1000 * missing / due, 6),
}
SHOWN = {
    "premium 181,140": (A["P"], 181140),
    "premium 108,564": (C["P"], 108564),
    "premiums paid in, endowment": (A["cum"][30], 5434200),
    "premiums paid in, child": (C["cum"][22], 1845588),
    "paid back, child": (C["S"] * (1 + sum(C["pct"])), 2100000),
    "113.8%": (1000 * C["ratio"], 1138),
    "75% saved": (100 * D["split"][0] / A["P"], 75),
    "6% for deaths": (100 * D["split"][1] / A["P"], 6),
    "the last 8 premiums waived": (C["m"] - 9, 8),
    "the parent, 30 at issue": (e.model_point()["ph_issue_age"], 30),
    "49.49% still in force": (1e4 * A["pif_end"], 4949),
    "49.5%": (1000 * A["pif_end"], 495),
    "paid in the last month 2,474,505": (A["mat"][-1], 2474505),
    "premiums 3,931,163": (sum(A["prem"]), 3931163),
    "6.42 per 1,000": (1e5 * missing / due, 642),
    "nine policies": (len(D["checks"]), 9),
}  # typed into scenes.py
SAID.update(SHOWN)
for k, (v, said) in SAID.items():
    assert round(v) == round(said), f"{k}: the model gives {v}"
assert [k for k, v in enumerate(C["pct"]) if v] == [3, 6, 12, 15, 18, 20], "the years of the payments to the child"
MP = {"1": ("M", 30, 30, 30, 5e6), "7": ("M", 35, 25, 15, 5e6), "2": ("M", 0, 22, 17, 1e6), "3": ("M", 0, 22, 17, 1e6)}
for k, v in MP.items():  # the four policies named beside Projection
    p = D["mp"][k]
    assert (p["sex"], p["issue_age"], p["policy_term"], p["prem_term"], p["sum_assured"]) == v, f"model point {k}"
assert [D["mp"][k]["schedule_id"] for k in "23"] == ["staged_0_1", "single_18"], "the schedules of the payments"
assert {k: P[3].benefit_pct(k) for k in range(23) if P[3].benefit_pct(k)} == {18: 1}, "single_18 pays it all at 18"
assert all(map(all, D["checks"].values())), "a check of the model fails"
assert len([f for f in dir(m.Data) if f.endswith("_file")]) == 4, "four input files"
json.dump(D, open("data.json", "w"), default=float)
print(os.path.getsize("data.json"), "bytes;", len(D["mp"]), "model points")
