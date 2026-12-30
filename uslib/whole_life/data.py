"""Runs WholeLife_US_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/WholeLife_US_S
It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit lines.json or scenes.py too.
"""

import json, os, sys
import modelx as mx

m = mx.read_model(sys.argv[1])
P = m.Projection
D = {}
CELLS = dict(
    cv="cv_pp",
    dint="div_int",
    dmort="div_mort",
    dexp="div_exp",
    div="div_credited",
    buy="pua_face_purch",
    pua="pua_face",
    puacv="pua_cv",
    acc="div_accum",
    cash="div_cash",
    gp="premium_pp",
    np="premium_net_pp",
    npa="premium_net_pp_ann",
    pif="pols_if",
    dead="pols_death",
    left="pols_lapse",
    prem="premiums",
    exp="expenses",
    tax="premium_taxes",
    net="net_cf",
)


def run(p):
    r = range(p.proj_len())
    d = {k: [p.cells[c](t) for t in r] for k, c in CELLS.items()}
    for k, kind in dict(db="DEATH", csv="LAPSE").items():
        d[k] = [p.claim_pp(t, kind) for t in r]
    for k, kind in dict(death="DEATH", surr="LAPSE", mat="MATURITY").items():
        d[k] = [p.claims(t, kind) for t in r]
    d["pif_end"] = p.pols_maturity(len(r) - 1)
    d["n"] = len(r)
    return d


for k in (2, 3, 4, 5):
    D[str(k)] = run(P[k])  # the same new policy under each dividend option: additions, cash, interest, lower premium
p = P[2]
D["q"] = {a: p.mort_rate_guar_at(a) for a in range(45, 101)}
D["nsp"] = {a: p.nsp(a) for a in range(45, 101)}
D["np_guar"], D["qg"], D["qsc"] = p.np_guar(), p.mort_rate_guar(119), p.mort_rate_scale(119)
D["rates"] = dict(
    guar=p.int_rate_guar, div=p.int_rate_div, loan=p.int_rate_loan, scale=p.ae_scale, margin=p.expense_margin
)
D["checks"] = {k: [P[k].check_pols_roll_fwd(), P[k].check_pua_roll_fwd()] for k in m.Data.model_point_table().index}
D["mp"] = json.loads(m.Data.model_point_table().drop(columns="provenance").to_json(orient="index"))
P.pua_div_on = True
D["on"] = run(P[2])
P.pua_div_on = False  # dividends on the additions switched on

A, R, on = D["2"], D["5"], D["on"]
year = lambda age: 12 * (age - 45) - 1  # the last month before that birthday's anniversary
SAID = {
    "interest 216": (A["dint"][119], 216),
    "mortality 85": (A["dmort"][119], 85),
    "expenses 25": (A["dexp"][119], 25),
    "dividend 326": (A["div"][119], 326),
    "42 cents at 55": (100 * D["nsp"][55], 42),
    "additions 777": (A["buy"][119], 777),
    "660 months": (A["n"], 660),
    "cash value = death benefit at 100": (A["csv"][659], A["db"][659] + A["buy"][659]),
    "guaranteed 4%": (100 * D["rates"]["guar"], 4),
    "additions 60% larger": (100 * (on["pua"][659] / A["pua"][659] - 1), 60),
}
p0 = A["pif"][108]
SHOWN = {
    "opening cash value 9,500": (A["cv"][107], 9500),
    "net premium 1,300": (D["np_guar"], 1300),
    "at risk 88,800": (1e5 - A["cv"][119], 88800),
    "mortality 0.320%": (1e5 * D["qg"], 320),
    "mortality on the scale 0.224%": (1e5 * D["qsc"], 224),
    "dividend 326.25": (100 * A["div"][119], 32625),
    "additions 776.79": (100 * A["buy"][119], 77679),
    "death benefit 105,018": (A["db"][120], 105018),
    "additions 83,675 by 100": (A["pua"][659], 83675),
    "paid out 183,675": (A["mat"][659] / A["pif_end"], 183675),
    "up 51% at 85": (A["pua"][year(85)] / 1000, 51),
    "deaths 0.2 a month": (10 * sum(A["dead"][108:120]) / p0 * 1000 / 12, 2),
    "surrenders 1.7 a month": (10 * sum(A["left"][108:120]) / p0 * 1000 / 12, 17),
    "6% on the dividend scale": (100 * D["rates"]["div"], 6),
    "loans at 6%": (100 * D["rates"]["loan"], 6),
    "70% of the table": (100 * D["rates"]["scale"], 70),
    "25 a year": (D["rates"]["margin"], 25),
}  # typed into scenes.py
SAID.update(SHOWN)
for k, (v, said) in SAID.items():
    assert round(v) == round(said), f"{k}: the model gives {v}"
assert 149000 < 1e5 + A["pua"][year(85)] < 154000, "death benefit up by half at 85"
assert R["npa"][year(83)] > 0 == R["npa"][year(83) + 1], "nothing to pay from 83"
assert all(map(all, D["checks"].values())), "a roll-forward check fails"
assert len([f for f in dir(m.Data) if f.endswith("_file")]) == 6, "six input files"
json.dump(D, open("data.json", "w"), default=float)
print(os.path.getsize("data.json"), "bytes;", len(D["mp"]), "model points")
