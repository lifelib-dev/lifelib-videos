"""Runs RLV_DE_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/RLV_DE_S

Two runs are not part of delib, for the scene "What the gap is for": model points 1 and 2 with every expected death rate
doubled (`mort_be_factor`), at today's bill and with the discount gone (`decl_scale`). Everything else is the model as it
ships.
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too."""

import json, os, shutil, sys, tempfile
import modelx as mx

src = sys.argv[1].rstrip("/")
lib = os.path.dirname(os.path.abspath(src))
tmp = tempfile.mkdtemp()
shutil.copytree(src, tmp + "/RLV_DE_S", ignore=shutil.ignore_patterns("__pycache__"))
for f in os.listdir(lib):
    if f.endswith(".csv") and not f.endswith("_sec.csv"):
        shutil.copy(os.path.join(lib, f), tmp)
m = mx.read_model(tmp + "/RLV_DE_S")
P = m.Projection
p, w = P[1], P[2]  # the man and the woman of 35
N = p.proj_len()
POINTS = m.Data.model_point_table()
CHECKS = ("check_net_cf", "check_pols_roll_fwd", "check_prem_split", "check_res_roll_fwd", "check_no_cash_value")
assert all(getattr(P[i], k)() for k in CHECKS for i in POINTS.index), "one of the model's own checks fails"


def totals(i):
    """the cash flows of a policy over its whole term"""
    x = P[i]
    T = lambda f: sum(x.cells[f](t) for t in range(x.proj_len()))
    d = dict(prem=T("premiums"), claim=T("claims"), cost=T("expenses") + T("commissions"), net=T("net_cf"))
    d["gross"] = T("prem_gross")  # what the premiums would come to at the maximum
    assert abs(d["prem"] - d["claim"] - d["cost"] - d["net"]) < 1e-6
    return d


half = lambda a, b: {k: (a[k] + b[k]) / 2 for k in a}  # a policy of each, on average

ann, G = p.tariff_annuity(), p.prem_gross_level_pp()
D = dict(
    n=N,
    sa=p.sum_assured(),
    gross=G,
    bill=p.prem_paid_pp(0),
    rebate=p.prem_rebate_pp(0),
    # what the maximum premium is made of, in euros a year: the level premium of each part of the tariff
    split=dict(
        expected=p.prem_net_level_pp() / (1 + P.sicherheitszuschlag_m),
        margin=p.prem_net_level_pp() * P.sicherheitszuschlag_m / (1 + P.sicherheitszuschlag_m),
        cost=P.gamma_rate * p.tariff_sum_pv() / ann + P.beta_tariff * G + P.zillmer_rate * p.prem_term() * G / ann,
    ),
)
# one value per policy month, for model point 1
for key, f in dict(
    age="age",
    pif="pols_if",
    dead="pols_death",
    lapsed="pols_lapse",
    prem="premiums",
    claim="claims",
    exp="expenses",
    comm="commissions",
    net="net_cf",
    qm="mort_rate_mth",
    wm="lapse_rate_mth",
).items():
    D[key] = [p.cells[f](t) for t in range(N)]
D["over"] = p.pols_maturity(N - 1)  # still in force when the cover stops
KEYS = ("prem", "claim", "exp", "comm", "net")
D["year"] = Y = {k: [sum(D[k][t : t + 12]) for t in range(0, N, 12)] for k in KEYS}
# the yearly chance of dying at each age: in the price, and what is expected of the mix, a man and a woman
D["q"] = Q = {
    "price": [p.mort_rate_tar(t) for t in range(0, N, 12)],
    "mix": [p.mort_rate_blend(t) for t in range(0, N, 12)],
    "man": [p.mort_rate(t) for t in range(0, N, 12)],
    "woman": [w.mort_rate(t) for t in range(0, N, 12)],
}
D["shape"] = [[P[i].benefit_pp(t) for t in range(0, P[i].proj_len(), 12)] for i in (1, 4, 5)]  # the three sums, by year
D["mp"] = json.loads(POINTS.to_json(orient="records"))
D["man"], D["woman"] = totals(1), totals(2)
D["claims_of"] = [sum(x.pols_death(t) for t in range(N)) for x in (p, w)]
D["mix"] = half(D["man"], D["woman"])
D["set_up"] = p.acq_cost_pp() - p.comm_init_pp()
D["assume"] = A = {
    k: getattr(P, k) for k in ("sicherheitszuschlag_m", "surplus_share", "rechnungszins", "sex_mix_male")
}
D["assume"]["comm_init_rate"], D["assume"]["suicide_share"] = P.comm_rate_init, P.suicide_share
D["paid0"] = p.benefit_paid_pp(0)
same = all(w.cells[f](0) == p.cells[f](0) for f in ("prem_paid_pp", "prem_gross_pp"))
smoker = P[3].prem_paid_pp(0) / D["bill"]

P.mort_be_factor = 2.0
D["double"] = half(totals(1), totals(2))
P.decl_scale = 0.0
assert P[1].prem_paid_pp(0) == P[1].prem_gross_pp(0) == G, "without the discount, the bill is the maximum"
D["rescue"] = half(totals(1), totals(2))

S, yr = D["split"], Y["net"]
SAID = {
    "a man of 35": (D["age"][0], 35),
    "covered for 25 years": (N / 12, 25),
    "pays 300,000": (D["sa"], 300_000),
    "the most is 1,275 a year": (D["gross"], 1275),
    "the bill is 733": (D["bill"], 733),
    "nine deaths for every four": (4 * (1 + A["sicherheitszuschlag_m"]), 9),
    "90 percent goes back": (100 * A["surplus_share"], 90),
    "74 percent more": (100 * (D["gross"] / D["bill"] - 1), 74),
    "six input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 6),
    "fourteen sample policies": (len(D["mp"]), 14),
    "one percent interest": (1000 * A["rechnungszins"], 10),
    "189 to set up and run": (D["exp"][0], 189),
    "commission of 2 percent": (1000 * A["comm_init_rate"], 20),
    "claims of 15 in the first month": (D["claim"][0], 15),
    "99.5 percent go on": (1000 * D["pif"][1], 995),
    "three hundred months": (N, 300),
    "431 reach the end": (1000 * D["over"], 431),
    "33 claims": (1000 * sum(D["dead"]), 33),
    "a loss of 645": (-D["man"]["net"], 645),
    "she is half as likely to die": (1000 * max(b / a for a, b in zip(Q["man"], Q["woman"])), 500),
}
SHOWN = {  # typed into scenes.py
    "0.005249% in the first month": (1e8 * D["qm"][0], 5249),
    "times 291,000": (D["paid0"], 291_000),
    "97% of the sum": (100 * (1 - A["suicide_share"]), 97),
    "6% a year lapse": (1000 * (1 - (1 - D["wm"][0]) ** 12), 60),
    "0.51% a month": (1e4 * D["wm"][0], 51),
    "159.43 to set up": (100 * D["set_up"], 15943),
    "29.50 to run": (100 * (D["exp"][0] - D["set_up"]), 2950),
    "43% reach 60": (100 * D["over"], 43),
    "the last age is 59, and the cover stops at 60": (D["age"][-1], 59),
    "a mix of half and half": (100 * A["sex_mix_male"], 50),
}
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
assert all(c == G * A["comm_init_rate"] * 25 for c in D["comm"][:1]) and sum(D["comm"][1:12]) == 0
assert same, "her premiums are equal to his, to the cent"
assert 0.40 < D["rebate"] / G < 0.43, "a discount of more than forty percent"
assert abs(sum(S.values()) - G) < 1e-6 and abs(G - 0.9 * S["margin"] - D["bill"]) < 1e-6, "the two premiums add up"
assert 0.45 < S["margin"] / G < 0.5, "almost half of the price is for deaths that no one expects"
assert sum(D["lapsed"]) > 0.5, "more than half lapse"
assert [v > 0 for v in yr] == [False] + [True] * 12 + [False] * 12, "an outlay, twelve years of surplus, then a loss"
assert 4000 < D["woman"]["net"] < 4300, "over four thousand euros are left for the woman"
assert 5000 < -D["double"]["net"] < 5500, "the mix loses more than five thousand euros"
assert 3000 < D["rescue"]["net"] < 3300, "over three thousand euros are left"
assert D["shape"][1][0] - D["shape"][1][1] == D["shape"][1][-1], "equal steps, down to nothing"
json.dump(D, open("data.json", "w"), default=float)
shutil.rmtree(tmp)
print(
    os.path.getsize("data.json"),
    "bytes; net:",
    {k: round(D[k]["net"], 2) for k in ("man", "woman", "mix", "double", "rescue")},
)
print("split:", {k: round(v, 2) for k, v in S.items()}, "smoker x", round(smoker, 3))
