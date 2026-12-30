"""Runs VUL_US_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/VUL_US_S

The model runs in a temporary copy. The "three markets" scene needs two return paths that uslib does not ship, so
the copy gains the scenarios L4 and L2 (the first month of WE, then a level 4% or 2% a year, gross) and the model
points 14 and 12 (model point 2 on those paths). The 6% case is model point 2 itself, as shipped."""

import json, os, shutil, sys, tempfile
import modelx as mx

src = sys.argv[1].rstrip("/")
lib = os.path.dirname(os.path.abspath(src))
tmp = tempfile.mkdtemp()
shutil.copytree(src, tmp + "/VUL_US_S", ignore=shutil.ignore_patterns("__pycache__"))
for f in os.listdir(lib):
    if f.endswith(".csv"):
        shutil.copy(os.path.join(lib, f), tmp)


def add(f, rows):
    s = open(f"{tmp}/{f}").read().rstrip("\n")
    open(f"{tmp}/{f}", "w").write("\n".join([s] + rows) + "\n")


add(
    "scenario_table.csv",
    [
        r
        for g in (4, 2)
        for i, f in ((1, 0.01), (2, -0.005))
        for r in (f"L{g},{i},0,{f},video", f"L{g},{i},1,{(1 + g / 100) ** (1 / 12) - 1:.12f},video")
    ],
)
row = next(l for l in open(tmp + "/model_point_table.csv").read().split("\n") if l.startswith("2,"))
add(
    "model_point_table.csv",
    [row.replace("2,VUL-000002", f"{10 + g},V{g}", 1).replace(",WE,", f",L{g},") for g in (4, 2)],
)
m = mx.read_model(tmp + "/VUL_US_S")
P = m.Projection
D = {}
for k in (2, 3, 14, 12):
    p = P[k]
    n = p.proj_len()
    r = range(n)
    d = dict(
        n=n,
        age0=p.age(0),
        short=p.first_shortfall_month(),
        checks=[p.check_av_roll_fwd(), p.check_margin(), p.check_net_view()],
    )
    for key, f in dict(
        open=lambda t: p.av_pp_at(t, "BEF_PREM"),
        av=p.av_pp,
        db=p.db_pp,
        naar=p.net_amt_at_risk,
        coi=p.coi_pp,
        coir=p.coi_rate,
        md=p.mth_deduction_pp,
        fee=p.maint_fee_pp,
        inv=p.inv_income_pp,
        gp=p.premium_pp,
        np=p.prem_to_av_pp,
        sc=p.surr_charge_pp,
        csv=p.csv_pp,
        ncsv=p.ncsv_pp,
        pif=p.pols_if,
        cf=p.corridor_factor,
        eq=lambda t: p.sa_pp(t, 1),
        bd=lambda t: p.sa_pp(t, 2),
    ).items():
        d[key] = [f(t) for t in r]
    c, g = p.result_cf(), p.result_net()
    d["cf_"] = {x: c[x].tolist() for x in c.columns}
    d["net_"] = {x: g[x].tolist() for x in g.columns}
    d["surr_paid"] = [p.claim_pp(t, "LAPSE") for t in r]
    D[str(k)] = d
p = P[2]
D["month"] = {
    str(i): dict(
        {s: p.sa_pp_at(0, i, s) for s in ("BEF_PREM", "BEF_FEE", "BEF_INV", "BEF_ME")},
        close=p.sa_pp(0, i),
        md=p.mth_deduction_sa_pp(0, i),
        gross=p.gross_return_mth(0, i),
        net=p.inv_return_mth(0, i),
        fund=p.fund_expense_ann(i),
    )
    for i in (1, 2)
}
json.dump(D, open("data.json", "w"), default=float)
shutil.rmtree(tmp)
