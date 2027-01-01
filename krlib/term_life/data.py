"""Runs Term_KR_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/Term_KR_S

One run is not part of krlib: 4.6% of the owners lapse in every year, and not only in the first. It is made in a
temporary copy of the model, by changing one cell of lapse_table.csv, for the scene "Why lapses matter".
The script stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model
or krlib's product-spec.md: then edit lines.json or scenes.py too."""

import json, os, shutil, sys, tempfile
import modelx as mx

src = sys.argv[1].rstrip("/")
lib = os.path.dirname(os.path.abspath(src))
m = mx.read_model(src)
P = m.Projection
p, q, r = P[1], P[3], P[4]  # one price for 20 years; a ten-year term that renews to 80; the same, its first term only
N, NQ = p.proj_len(), q.proj_len()
total = lambda x, f: sum(x.cells[f](t) for t in range(x.proj_len()))
D = dict(n=N, term=12 * q.policy_term(), sa=p.sum_assured())
assert q.sum_assured() == D["sa"] and p.sex() == q.sex() == "M" and p.age_at_entry() == q.age_at_entry()

# one value per policy month, for model point 1
for key, f in dict(
    age="age",
    pif="pols_if",
    dead="pols_death",
    lapsed="pols_lapse",
    prem="premiums",
    claim="claims",
    cexp="claim_expenses",
    exp="expenses",
    comm="commissions",
    net="net_cf",
    q="mort_rate",
    w="lapse_rate",
    qm="mort_rate_mth",
    wm="lapse_rate_mth",
    pm="premium_mth_pp",
).items():
    D[key] = [p.cells[f](t) for t in range(N)]
D["over"] = p.pols_maturity(N - 1)  # still in force when the coverage stops


def running(net):
    out, s = [], 0.0
    for v in net:
        s += v
        out.append(s)
    return out


D["run"] = running(D["net"])

# model point 3, the kind that renews
for key, f in dict(net3="net_cf", pm3="premium_mth_pp", off3="wop_waived_frac").items():
    D[key] = [q.cells[f](t) for t in range(NQ)]
T = D["term"]
D["ladder"] = [D["pm3"][t] for t in range(0, NQ, T)]
D["net_term"] = [sum(D["net3"][t : t + T]) for t in range(0, NQ, T)]
D["first"] = total(r, "net_cf")  # model point 4

# the ten sample policies
mp = m.Data.model_point_table()
D["mp"] = []
for i in mp.index:
    x = P[i]
    D["mp"].append(
        dict(
            id=int(i),
            sex=x.sex(),
            age=x.age_at_entry(),
            sa=x.sum_assured(),
            renews=x.renewal_type() == "gaengsin",
            boundary=x.contract_boundary(),
            years=x.proj_len() // 12,
            pays=x.pay_term(),
            back=x.maturity_form() == "rop",
            health=x.rate_class(),
            accident=x.acc_death(),
            premium=x.premium_mth_pp(0),
        )
    )
D["files"] = sorted(getattr(m.Data, f) for f in dir(m.Data) if f.endswith("_file"))
D["assume"] = {
    k: getattr(P, k)
    for k in (
        "expense_acq",
        "expense_maint",
        "expense_claim",
        "inflation_rate",
        "comm_init_rate",
        "comm_renewal_rate",
        "renewal_decline_base",
    )
}
CHECKS = [c for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]
assert CHECKS and all(P[i].cells[c]() for c in CHECKS for i in mp.index), "one of the model's own checks fails"
m.close()

# not part of krlib: the lapse rate stays where it starts
tmp = tempfile.mkdtemp()
shutil.copytree(src, tmp + "/Term_KR_S", ignore=shutil.ignore_patterns("__pycache__"))
for f in os.listdir(lib):
    if f.endswith(".csv") and not f.endswith("_sec.csv"):
        shutil.copy(os.path.join(lib, f), tmp)
LAPSE = tmp + "/lapse_table.csv"
rows = open(LAPSE, encoding="utf-8").read()
assert rows.count("in_payment_end,0.001,") == 1, "the cell of lapse_table.csv that this run changes"
open(LAPSE, "w", encoding="utf-8").write(rows.replace("in_payment_end,0.001,", "in_payment_end,0.046,"))
m = mx.read_model(tmp + "/Term_KR_S")
x = m.Projection[1]
D["w_flat"] = [x.lapse_rate(t) for t in range(N)]
D["run_flat"] = running([x.net_cf(t) for t in range(N)])
shutil.rmtree(tmp)

# figures that insurers publish, as krlib's product-spec.md records them
spec = open(lib + "/product-spec.md", encoding="utf-8").read()
D["online"] = [14400, 15000, 15080, 16000, 16000, 16100, 18400]  # a month, for the same policy, from seven insurers
D["standard"] = 15320  # the standard form, which is there to compare and cannot be bought
# its surrender value by policy year, from the table of [S12] in krlib's sources.md
D["value"] = {1: 0, 2: 85300, 3: 173270, 4: 258060, 5: 337600, 7: 479350, 10: 594900, 15: 539630, 20: 0}
others = [v for v in D["online"] if v != p.premium_mth_pp(0)]
assert len(others) == 6 and " / ".join(f"₩{v:,}" for v in others) in " ".join(spec.split()), "the online prices"
assert f"**₩{D['standard']:,}** male" in spec, "the price of the standard form"
for y in (2, 3, 5, 7, 10, 15):  # the specification gives the value as a percentage of the premiums paid
    row = next(s for s in spec.split("\n") if s.startswith(f"| {y}년 | "))
    assert f"| {D['value'][y] / (12 * y * D['standard']):.2%} |" in row, f"the surrender value after {y} years"

L, A, R = D["ladder"], D["assume"], D["run"]
zero = next(t for t in range(1, N) if R[t] >= 0)
top = R.index(max(R))
after = lambda y0, y1: 1000 * sum(D["lapsed"][12 * y0 : 12 * y1])
SAID = {
    "a hundred million won": (D["sa"], 100_000_000),
    "one price for twenty years": (N / 12, 20),
    "every ten": (T / 12, 10),
    "a man aged forty": (D["age"][0], 40),
    "seven sell it online": (len(D["online"]), 7),
    "fourteen thousand": (min(D["online"]) / 1000, 14),
    "eighteen thousand": (max(D["online"]) / 1000, 18),
    "fifteen thousand and eighty": (D["pm"][0], 15_080),
    "nine thousand": (L[0], 9_000),
    "twenty-one thousand at fifty": (L[1], 21_000),
    "fifty-six thousand at sixty": (L[2], 56_000),
    "over two hundred thousand at seventy": (L[3], 201_000),
    "ends at eighty": (40 + NQ / 12, 80),
    "3.6 million over twenty years, at one price": (sum(D["pm"]) / 1e5, 36),
    "3.6 million over twenty years, renewed": (sum(D["pm3"][:N]) / 1e5, 36),
    "five input files": (len(D["files"]), 5),
    "ten sample policies": (len(D["mp"]), 10),
    "120,000 to set up": (A["expense_acq"], 120_000),
    "sixty percent of the first year's premium": (100 * D["comm"][0] / (12 * D["pm"][0]), 60),
    "about forty-six hundred": (D["claim"][0] / 100, 46),
    "99.6 percent go on": (1000 * D["pif"][1], 996),
    "240 months": (N, 240),
    "20 percent say no": (100 * A["renewal_decline_base"], 20),
    "221 lapse": (1000 * sum(D["lapsed"]), 221),
    "21 pay a claim": (1000 * sum(D["dead"]), 21),
    "758 reach the end": (1000 * D["over"], 758),
    "two and a half years to earn it back": (zero / 6, 5),
    "the total climbs for thirteen years": ((top + 1) / 12, 13),
    "three quarters of the gain goes back out": (100 * (1 - R[-1] / R[top]), 75),
    "about 109,000 is left": (R[-1] / 1000, 109),
    "4.6 percent in the first year": (1000 * D["w"][0], 46),
    "one in a thousand in the last": (1000 * D["w"][-1], 1),
    "181,000 lost after ten years": (D["first"] / 1000, -181),
    "2.9 million earned by eighty": (sum(D["net3"]) / 1e5, 29),
}
SHOWN = {  # typed into scenes.py
    "0.0046% in the first month": (1e6 * D["qm"][0], 46),
    "0.39% a month": (1e4 * D["wm"][0], 39),
    "2,000 a month to run": (A["expense_maint"], 2_000),
    "13.82 for handling claims": (100 * D["cexp"][0], 1382),
    "150 of them in the first five years": (after(0, 5), 150),
}
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
assert D["net"][0] < -200_000, "an outlay of more than two hundred thousand"
assert after(0, 5) > after(5, 20), "most of the lapses come early"
assert 1.8 < D["run_flat"][-1] / R[-1] < 2, "the gain would almost double"
assert len(set(D["w_flat"])) == 1 and D["w_flat"][0] == D["w"][0], "the lapse rate of the added run stays level"
assert D["net_term"][3] > sum(D["net3"]) / 2, "most of it after seventy"
assert D["off3"][T - 1] > 0 == D["off3"][T], "the premium comes back on at the renewal"
assert D["mp"][3]["boundary"] == "current_term" and D["mp"][3]["years"] == 10, "model point 4"
json.dump(D, open("data.json", "w"), default=float)
print(os.path.getsize("data.json"), "bytes; zero at", zero, "top at", top, "flat", round(D["run_flat"][-1]))
