"""Runs Term_JP_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/Term_JP_S
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit lines.json or scenes.py too.
"""

import json, os, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
p = P[1]  # the policy on screen: male 30, ten years, renewable to 80, 10,000,000 yen
n = p.proj_len()
D = dict(cells=len(P.cells), n=n, sa=p.sum_assured(), term=p.term_months(), fee=p.policy_fee_m())

# one value per policy month
for key, f in dict(
    age="age",
    k="term_index",
    pif="pols_if",
    dead="pols_death",
    lapsed="pols_lapse",
    declined="pols_decline",
    prem="premiums",
    exp="expenses",
    comm="commissions",
    claimexp="claim_expenses",
    net="net_cf",
    qm="mort_rate_mth",
    wm="lapse_rate_mth",
    pm="premium_mth_pp",
).items():
    c = p.cells[f]
    D[key] = [c(t) for t in range(n)]
D["claim"] = [p.claims(t) for t in range(n)]
D["left"] = p.pols_if(n)  # still in force when the coverage ends at 80

# one value per ten-year term, and per policy year
T = D["term"]
terms = range(0, n, T)
D["rate"] = [p.prem_rate_m(t) for t in terms]  # a month, for each 5,000,000 yen
D["ladder"] = [p.premium_mth_pp(t) for t in terms]
D["term_net"] = [sum(D["net"][t : t + T]) for t in terms]
D["year"] = {
    k: [sum(D[k][t : t + 12]) for t in range(0, n, 12)] for k in ("prem", "claim", "claimexp", "exp", "comm", "net")
}

# the nine sample policies, each as the terms the model prices: [age at the start, years, monthly premium]
mp = m.Data.model_point_table()
D["mp"] = []
for i in mp.index:
    q = P[i]
    last = q.proj_len() - 1
    D["mp"].append(
        dict(
            id=int(i),
            sex=q.sex(),
            age=q.age_at_entry(),
            sa=q.sum_assured(),
            renews=q.term_type() == "nen",
            boundary=q.contract_boundary(),
            terms=[
                [q.term_start_age(k), q.term_len(k), q.premium_mth_pp(12 * (q.term_start_age(k) - q.age_at_entry()))]
                for k in range(1, q.term_index(last) + 1)
            ],
            net=sum(q.net_cf(t) for t in range(last + 1)),
        )
    )
D["files"] = sorted(
    getattr(m.Data, r) for r in ("model_point_file", "mort_table_file", "lapse_table_file", "prem_rate_file")
)
D["assume"] = {
    r: getattr(P, r)
    for r in ("decline_base", "expense_acq", "expense_maint", "expense_claim", "comm_init_rate", "comm_renewal_rate")
}

Y, L, A = D["year"], D["ladder"], D["assume"]
after = [1000 * D["pif"][t] for t in terms]  # of a thousand policies, in force at the start of each term
SAID = {
    "ten million yen": (D["sa"], 10_000_000),
    "aged thirty": (D["age"][0], 30),
    "974 yen a month": (L[0], 974),
    "fifty years": (n / 12, 50),
    "about eighteen hundred at forty": (L[1] / 100, 18),
    "almost 24,000 at seventy": (L[4] / 1000, 24),
    "four input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 4),
    "nine sample policies": (len(D["mp"]), 9),
    "15,000 to set up": (A["expense_acq"], 15_000),
    "commission is half": (100 * D["comm"][0] / (12 * L[0]), 50),
    "claims of 453 in the first month": (D["claim"][0], 453),
    "99% go on": (100 * D["pif"][1], 99),
    "600 months": (n, 600),
    "15% say no": (100 * A["decline_base"], 15),
    "54 left after the last renewal": (after[4], 54),
    "26 left at eighty": (1000 * D["left"], 26),
    "30 claims in a thousand": (1000 * sum(D["dead"]), 30),
    "16,000 lost by year ten": (sum(D["net"][:T]) / 1000, -16),
    "47,000 earned by eighty": (sum(D["net"]) / 1000, 47),
}
SHOWN = {
    "flat fee 248": (D["fee"], 248),
    "rate 363": (D["rate"][0], 363),
    "rate 787.5": (10 * D["rate"][1], 7875),
    "expenses 15,333.33": (100 * D["exp"][0], 1_533_333),
    "0.0045% that month": (1e6 * D["qm"][0], 45),
    "9% a year is 0.78% a month": (1e4 * D["wm"][0], 78),
    "claim handling 1.36": (100 * D["claimexp"][0], 136),
    "790 lapse": (1000 * sum(D["lapsed"]), 790),
    "154 say no": (1000 * sum(D["declined"]), 154),
    "97% of the month's exits": (100 * D["declined"][T - 1] / (D["pif"][T - 1] - D["pif"][T]), 97),
}  # typed into scenes.py
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == round(said), f"{k}: the model gives {v}"
assert L[2] > 2 * L[1] and L[3] > 2 * L[2], "the premium more than doubles at fifty and at sixty"
assert L[4] < 24_000 and L[4] > 24 * L[0], "almost 24,000, more than 24 times the first premium"
assert D["rate"][1] > 2 * D["rate"][0], "the rate more than doubles at forty"
assert after[1] < 500, "fewer than half are left after the first renewal"
assert Y["exp"][0] + Y["comm"][0] > Y["prem"][0], "the first year is an outlay"
assert all(
    (v < 0) == (i == 0 or i % 10 > 6) for i, v in enumerate(Y["net"])
), "a loss in the first year and the last three of each term"
assert (
    D["mp"][4]["boundary"] == "current_term" and abs(D["mp"][4]["net"] - sum(D["net"][:T])) < 1e-6
), "model point 5 stops at ten years"
assert p.check_pols_roll_fwd() and p.check_net_cf(), "a check of the model fails"
json.dump(D, open("data.json", "w"), default=float)
print(os.path.getsize("data.json"), "bytes;", len(D["mp"]), "model points")
