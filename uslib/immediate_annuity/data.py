"""Runs SPIA_US_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/SPIA_US_S

The model runs in a temporary copy. The scene on guarantees needs one early death seen under all five payout forms,
which uslib does not ship, so the copy gains the model points 71 to 75: model point 7 (one life, level payments)
under each form, with the annuitant dying after 48 payments. Everything else is the shipped input."""

import json, os, shutil, sys, tempfile
import modelx as mx

src = sys.argv[1].rstrip("/")
lib = os.path.dirname(os.path.abspath(src))
tmp = tempfile.mkdtemp()
shutil.copytree(src, tmp + "/SPIA_US_S", ignore=shutil.ignore_patterns("__pycache__"))
for f in os.listdir(lib):
    if f.endswith(".csv"):
        shutil.copy(os.path.join(lib, f), tmp)
FORMS = ["life_only", "life_certain", "cash_refund", "installment_refund", "certain_only"]
mp = open(tmp + "/model_point_table.csv").read().rstrip("\n").split("\n")
cols = mp[0].split(",")
base = next(l for l in mp if l.startswith("7,")).split(",")
for i, f in enumerate(FORMS):
    r = dict(zip(cols, base))
    r.update(
        point_id=str(71 + i),
        policy_id=f"V{71 + i}",
        form=f,
        certain_months="120" if "certain" in f else "0",
        mort_basis="scenario",
        death_mth_1="48",
        provenance="video",
    )
    mp.append(",".join(r[c] for c in cols))
open(tmp + "/model_point_table.csv", "w").write("\n".join(mp) + "\n")
m = mx.read_model(tmp + "/SPIA_US_S")
P = m.Projection
D = dict(cells=len(P.cells))


def series(k, **f):
    p = P[k]
    r = range(p.proj_len())
    return dict(
        n=p.proj_len(),
        checks=[p.check_lives_roll_fwd(), p.check_payment_factor()],
        **{key: [g(p, t) for t in r] for key, g in f.items()},
    )


ALL = dict(
    inst=lambda p, t: p.annuity_pp(t),
    l1=lambda p, t: p.lives_if(t + 1, 1),
    l2=lambda p, t: p.lives_if(t + 1, 2),
    last=lambda p, t: p.lives_if_last(t + 1),
    life=lambda p, t: p.payment_factor_life(t),
    floor=lambda p, t: p.certain_floor(t),
    share=lambda p, t: p.payment_factor(t),
    ann=lambda p, t: p.annuity_payments(t),
    exp=lambda p, t: p.expenses(t),
    net=lambda p, t: p.net_cf(t),
    a1=lambda p, t: p.age(t, 1),
    a2=lambda p, t: p.age(t, 2),
    q1=lambda p, t: p.mort_rate(t, 1),
    q2=lambda p, t: p.mort_rate(t, 2),
)
D["8"] = series(8, **ALL)
D["9"] = series(
    9, floor=ALL["floor"], share=ALL["share"], ann=ALL["ann"]
)  # the anchor couple on the mortality tables; 9 adds ten years certain
for k in (1, 2, 3, 4):
    D[str(k)] = series(k, ann=ALL["ann"], inst=ALL["inst"])  # the worked example: which death reduces the payment
D["forms"] = {
    f: dict(series(71 + i, ann=ALL["ann"], refund=lambda p, t: p.claims(t)), certain=P[71 + i].certain_mths_eff())
    for i, f in enumerate(FORMS)
}
D["paid"] = [P[6].cum_annuity_pp(k) for k in range(P[6].proj_len())]  # one life, 3% a year: payments added up
D["mp"] = m.Data.model_point_table().reset_index().astype(object).values.tolist()
D["n_mp"] = len(D["mp"]) - 5
D["ae"] = [P.mort_ae_factor, P.mort_ae_factor * 0.8]
P.mort_ae_factor = D["ae"][1]
D["8L"] = series(8, **ALL)  # the same couple with death rates a fifth lower
json.dump(D, open("data.json", "w"), default=lambda o: o.item() if hasattr(o, "item") else str(o))
shutil.rmtree(tmp)
