"""Runs MYGA_US_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/MYGA_US_S

The model runs in a temporary copy. uslib ships two paths for the market yield behind the market value adjustment, 6.50%
and 10.00%, both above the 5.00% at issue. The video also needs yields that hold steady and yields that fall, so the copy
gains three rate scenarios (Y5 at 5.0%, Y35 at 3.5%, Y2 at 2.0%) and the model points 25, 23 and 22, which are model point 2
on those paths. Everything else is as shipped."""

import json, os, shutil, sys, tempfile
import modelx as mx

src = sys.argv[1].rstrip("/")
lib = os.path.dirname(os.path.abspath(src))
tmp = tempfile.mkdtemp()
shutil.copytree(src, tmp + "/MYGA_US_S", ignore=shutil.ignore_patterns("__pycache__"))
for f in os.listdir(lib):
    if f.endswith(".csv"):
        shutil.copy(os.path.join(lib, f), tmp)


def add(f, rows):
    s = open(f"{tmp}/{f}").read().rstrip("\n")
    open(f"{tmp}/{f}", "w").write("\n".join([s] + rows) + "\n")


NEW = ((25, "Y5", 0.05), (23, "Y35", 0.035), (22, "Y2", 0.02))
add("rate_scenario.csv", [f"{s},0,{y},0.0445,video" for _, s, y in NEW])
row = next(l for l in open(tmp + "/model_point_table.csv").read().split("\n") if l.startswith("2,"))
add(
    "model_point_table.csv",
    [row.replace("2,MYGA-000002", f"{k},{s}", 1).replace(",stress,", f",{s},") for k, s, _ in NEW],
)
m = mx.read_model(tmp + "/MYGA_US_S")
P = m.Projection
D = dict(cells=len(P.cells))
for k in (1, 2, 3, 25, 23, 22):
    p = P[k]
    n = p.proj_len()
    r = range(n)
    d = dict(
        n=n,
        age0=p.age(0),
        yld=p.mva_ref_yield(0),
        yld0=p.mva_ref_yield_at_issue(),
        checks=[p.check_av_roll_fwd(), p.check_pols_roll_fwd()],
    )
    for key, f in dict(
        open=lambda t: p.av_pp_at(t, "BEF_WD"),
        wd=p.wd_pp,
        left=lambda t: p.av_pp_at(t, "BEF_INV"),
        int=p.inv_income_pp,
        av=p.av_pp,
        min=p.mgsv_pp,
        free=p.free_wd_avail,
        rest=p.free_wd_remain,
        exc=p.surr_excess_pp,
        scr=p.surr_charge_rate,
        sc=p.surr_charge_pp,
        mu=p.mva_rate,
        mva=p.mva_pp,
        sv=p.surr_value_pp,
        pay=p.surr_benefit_pp,
        cr=p.credit_rate,
        pif=p.pols_if,
        aft=lambda t: p.pols_if_at(t, "AFT_DECR"),
        lapse=p.lapse_rate,
        mort=p.mort_rate,
        dead=p.pols_death,
        gone=p.pols_lapse,
        anny=p.pols_annuitization,
        window=p.in_gp_window,
    ).items():
        d[key] = [f(t) for t in r]
    c = p.result_cf()
    d["cf"] = {x: c[x].tolist() for x in c.columns}
    D[str(k)] = d
D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
D["mpcols"] = m.Data.model_point_table().reset_index().columns.tolist()
json.dump(D, open("data.json", "w"), default=lambda o: o.item() if hasattr(o, "item") else str(o))
shutil.rmtree(tmp)
