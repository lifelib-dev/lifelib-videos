"""Runs BU_DE_S and writes data.json, the model figures that the video shows. Usage: python data.py PATH_TO/BU_DE_S

The policy is model point 1 as shipped. Two things on screen need runs that delib does not ship, which are made here in
temporary copies of the model and its input files:
  - the same woman in each of the five classes of jobs (delib has her in classes 1 and 4, as points 1 and 3), and
  - the last scene, in which 30% more claims begin while the premium stays as it is.

The script stops if a figure that the narrator says no longer matches the model."""

import csv, json, shutil, sys, tempfile
from pathlib import Path

import modelx as mx
import numpy as np

src = Path(sys.argv[1]).resolve()
T0 = 360  # the month that is taken apart, thirty years on
MORE = 1.3  # the claims that begin in the last scene, against delib's rates
tmp = tempfile.TemporaryDirectory()


def variant(name, **edits):
    """read a copy of the model whose input files have been changed: edits = {file: function(rows) -> rows}"""
    d = Path(tmp.name) / name
    shutil.copytree(src, d / src.name)
    for f in src.parent.glob("*.csv"):
        shutil.copy(f, d)
    for file, edit in edits.items():
        with open(d / f"{file}.csv", encoding="utf-8", newline="") as f:
            rows = edit(list(csv.DictReader(f)))
        with open(d / f"{file}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, rows[0].keys())
            w.writeheader()
            w.writerows(rows)
    return mx.read_model(d / src.name, name=name)


def policy(p):
    """one value per month for one policy: who is where, who moves, and the cash flows"""
    for check in ("net_cf", "states", "pols_roll_fwd", "dis_roll_fwd", "runoff_roll_fwd", "prem_split", "cover_end"):
        assert p.cells["check_" + check](), check
    r = range(p.proj_len())
    g = {
        key: [p.cells[f](t) for t in r]
        for key, f in dict(
            act="pols_actv",
            sick="pols_dis",
            three="pols_runoff",
            start="pols_inception",
            rec="pols_recovery",
            home="pols_reactivation",
            dead="pols_death_actv",
            dead_sick="pols_death_dis",
            dead_three="pols_death_runoff",
            lapse="pols_lapse",
            gross="premiums",
            credit="surplus_credit",
            exp="expenses",
            claim_exp="claim_expenses",
            net="net_cf",
        ).items()
    }
    g["ben"] = [p.claims(t, "BU_RENTE") for t in r]
    g["help"] = [p.claims(t, "REINTEGRATION") for t in r]
    return g


m = mx.read_model(src)
p = m.Projection[1]
G = policy(p)
n, x0, x1 = p.proj_len(), p.entry_age(), p.cover_end_age()
years = range(0, n, 12)
R = m.Projection
D = dict(
    n=n,
    age=x0,
    end=x1,
    benefit=p.bu_rente_mth(),
    rise=p.leistungsdyn_rate(),
    help=p.wiedereingliederung_months(),
    top=p.prem_gross_pp(0),  # a month's premium: the guaranteed maximum, and what she pays
    pays=p.prem_zahl_pp(0),
    share=p.beitragsverrechnung(),
    T0=T0,
    G=G,
    base_rate=[p.inc_rate_base(t) for t in years],  # claims in a year for one active policy: the table, and her own rate
    rate=[p.inc_rate(t) for t in years],
    accept=R.accept_factor,
    rec=list(p.recov_rates()),  # by year of a claim
    left=[1.0],  # the share of a group of claims still in payment after k months, if only recoveries end them
    first=dict(
        start=R.inc_load_first,
        rec=R.recov_load_first,
        dead_sick=R.mort_dis_load_first,
        dead=R.mort_actv_load_first,
        interest=R.rechnungszins,
        load=p.freq_load(),
        year=p.prem_gross_level_pp(),
        unit=p.pv_prem_unit_first(),
        ben=p.pv_rente_first(),
        help=p.pv_wiedereingl_first(),
        claim_cost=p.pv_claim_cost_first(),
        admin=p.pv_admin_first(),
        sale=R.acq_rate * p.beitragssumme_unit(),  # for each euro of premium a year
        keep=R.admin_prem_rate,
    ),
)
for k in range(120):
    D["left"].append(D["left"][-1] * (1 - p.recov_rate_mth(k + 1)))

# the price by job, for the same woman
occ = m.Data.occupation_table()
D["jobs"] = [[k, float(r["occ_factor"]), r["label"]] for k, r in occ.iterrows()]


def in_each_job(rows):
    me = next(r for r in rows if r["point_id"] == "1")
    return [me | dict(point_id=str(i + 1), berufsgruppe=k) for i, (k, _, _) in enumerate(D["jobs"])]


q = variant("Jobs", model_point_table=in_each_job).Projection
D["by_job"] = [q[i + 1].prem_zahl_pp(0) for i in range(len(D["jobs"]))]
assert D["by_job"][0] == D["pays"] and D["by_job"][3] == m.Projection[3].prem_zahl_pp(0)  # as delib has them

# what comes of the claims, by the month in which they begin: how many, and the money that goes to them
ry = p.recov_rate_mth_year()
qy = [p.mort_rate_dis_mth_year(t) for t in range(n)]
alive = [1 - p.mort_rate_mth(t) for t in range(n)]
band = lambda k: min(k // 12, 10)  # the year of a claim, from the months that it has been paid


def course(s):
    """of one claim that begins at the end of month s: [month, still in claim, ends by death, ends by recovery], and its cost"""
    rows, u, money = [], 1.0, 0.0
    for k, t in enumerate(range(s + 1, n)):
        b = D["benefit"] * (1 + D["rise"]) ** (k // 12)
        d, r = u * qy[t][band(k)], u * (1 - qy[t][band(k)]) * ry[band(k)]
        rows.append((t, u, d, r))
        money += u * b
        v = r * b
        for i in range(t + 1, min(t + 4, n)):  # the three months after a recovery
            money += v
            v *= alive[i]
        u -= d + r
    return rows, u, money


C = [course(s) for s in range(n)]
D["money"] = [G["start"][s] * C[s][2] for s in range(n)]
assert abs(sum(D["money"]) - sum(G["ben"])) < 1e-6

# a thousand policies, one by one, that follow the expected counts. Each is [how it ends, when], and a claim adds
# [when it begins, when it ends, how: rec, dead or end]. Months count from the sale.
K = 1000
total = lambda key: K * sum(G[key])
MANY = dict(lapse=round(total("lapse")), claims=round(total("start")), rec=round(total("rec")))
MANY["end_sick"] = round(K * p.pols_dis(n))  # still in claim on the last day
MANY["dead_sick"] = MANY["claims"] - MANY["rec"] - MANY["end_sick"]
MANY["dead"] = round(total("dead") + total("dead_sick") + total("dead_three")) - MANY["dead_sick"]
MANY["end"] = K - MANY["lapse"] - MANY["dead"] - MANY["dead_sick"] - MANY["end_sick"]


def spread(weights, k, u=None):
    """k months that follow the weights, as evenly as possible"""
    cum = np.cumsum(weights) / np.sum(weights)
    u = (np.arange(k) + 0.5) / k if u is None else u
    return np.searchsorted(cum, u)


def draw(seed):
    """the claims: each begins when the model expects it, and its end is drawn from the model's rates"""
    r = np.random.default_rng(seed)
    u = r.permutation((np.arange(MANY["claims"]) + 0.5) / MANY["claims"])
    out = []
    for s, v in zip(spread(G["start"], MANY["claims"]), u):
        rows, u_end, _ = C[s]
        for t, _, d, rec in rows:
            if v < d + rec:
                out.append([int(s) + 1, t + 1, "dead" if v < d else "rec"])
                break
            v -= d + rec
        else:
            out.append([int(s) + 1, n, "end"])
    return out


def cost(c):
    b = [D["benefit"] * (1 + D["rise"]) ** (k // 12) for k in range(c[1] - c[0])]
    return sum(b) + (sum(b[-1:] * min(3, n - c[1])) if c[2] == "rec" else 0)


early = lambda s: x0 + s / 12 < 50
want = (sum(D["money"][s] for s in range(n) if early(s + 1)) / sum(D["money"]), K * sum(D["money"]))
best = None
for seed in range(4000):
    c = draw(seed)
    how = [sum(v[2] == k for v in c) for k in ("rec", "dead", "end")]
    if how == [MANY["rec"], MANY["dead_sick"], MANY["end_sick"]]:
        money = [cost(v) for v in c]
        part = sum(b for v, b in zip(c, money) if early(v[0])) / sum(money)
        miss = abs(part - want[0]) + abs(sum(money) / want[1] - 1)
        if best is None or miss < best[0]:
            best = (miss, seed, c, part, sum(money))
miss, seed, claims, part, paid = best
D["sample"] = dict(seed=seed, part=part, paid=paid, many=MANY)
r = np.random.default_rng(seed)
# where the policies without a claim end, and those whose claim ended in recovery
leave = [["lapse", int(v) + 1] for v in spread(G["lapse"], MANY["lapse"])]
leave += [["dead", int(v) + 1] for v in spread(np.add(G["dead"], G["dead_three"]), MANY["dead"])]
leave += [["end", n]] * MANY["end"]
lines = []
for c in claims:
    if c[2] != "rec":
        lines.append([c[2], c[1], *c])
        continue
    ok = [i for i, v in enumerate(leave) if v[1] >= min(c[1] + 3, n)]  # it ends after the recovery
    lines.append([*leave.pop(ok[r.integers(len(ok))]), *c])
lines += leave
assert len(lines) == K
D["lines"] = lines

# 30% more claims, at the same premium: what comes in, and what goes out
more = lambda rows: [v | dict(inc_rate=repr(float(v["inc_rate"]) * MORE)) for v in rows]
same = lambda rows: [v | dict(gross_prem_ann=repr(D["first"]["year"])) if v["point_id"] == "1" else v for v in rows]
W = policy(variant("More", inception_table=more, model_point_table=same).Projection[1])
spent = lambda g: [sum(v) for v in zip(g["ben"], g["help"], g["exp"], g["claim_exp"])]
D["more"] = dict(times=MORE, gross=W["gross"], out=spent(W), start=sum(W["start"]))
D["more"]["share"] = sum(D["more"]["out"]) / sum(W["gross"])  # the part of the maximum that covers it
D["more"]["pays"] = D["more"]["share"] * D["top"]

# what the narrator says
thou = lambda key: round(total(key))
year = lambda key, y: sum(G[key][12 * y : 12 * y + 12])
V = {k: 100_000 * v[T0] for k, v in G.items()}
part_of = lambda v, a, b: sum(v[12 * (a - x0) : 12 * (b - x0)]) / sum(v)  # the claims that begin between two ages
F = D["first"]
assert (x0, x1, p.sex(), p.berufsgruppe(), p.karenz_months()) == (30, 67, "F", "BG1", 0)
assert (D["benefit"], D["rise"], D["help"], R.runoff_months) == (1500, 0.02, 6, 3)
assert (round(D["pays"]), round(D["top"]), round(D["by_job"][3])) == (62, 89, 182)
assert len([f for f in dir(m.Data) if f.endswith("_file")]) == 7 and n == 444 and len(m.spaces) == 2
assert round(1000 * D["rate"][0]) == 1 and round(1000 * D["rate"][-1]) == 27 and D["rate"] == sorted(D["rate"])
assert max(f for _, f, _ in D["jobs"]) == 4.5 and D["accept"] == 0.8
assert D["rec"][0] == 0.25 and D["rec"] == sorted(D["rec"])[::-1]
assert F["start"] > 1 > F["rec"] and "pols_lapse_first" not in p.cells  # "nobody cancels"
covers = F["ben"] + F["help"] + F["claim_cost"] + F["admin"] + F["year"] * (F["sale"] + F["keep"] * F["unit"])
assert abs(F["year"] * F["unit"] - covers) < 1e-6 and abs(F["year"] * F["load"] / 12 - D["top"]) < 1e-9
assert round(V["act"], -3) == 45000 and round(V["sick"], -3) == 3000
assert [round(V[k]) for k in ("dead", "lapse", "start", "dead_sick", "rec")] == [20, 76, 50, 9, 18]
assert MANY["lapse"] > 500 and MANY["dead"] + MANY["dead_sick"] == 70
assert [MANY[k] for k in ("claims", "rec", "end_sick")] == [115, 45, 50]
assert abs(MANY["dead_sick"] - total("dead_sick")) < 1 and abs(MANY["end"] - K * (p.pols_actv(n) + p.pols_runoff(n))) < 1
assert 0.77 < part_of(G["start"], 50, 67) < 0.8 and 0.2 < part_of(G["start"], 30, 50) < 0.23
assert part_of(D["money"], 30, 50) > 0.5
late = [c[1] - c[0] for c in claims if not early(c[0])]
assert np.median(late) < 36 and abs(part - want[0]) < 0.01
assert year("net", 0) < 0 and all(year("net", y) > 0 for y in range(1, 22))
assert all(year("net", y) < 0 for y in range(22, 37)) and abs(sum(G["net"])) < 1
short = D["share"] * sum(W["gross"]) - sum(D["more"]["out"])
assert round(short, -3) == -4000 and round(D["more"]["pays"]) == 77 < D["top"]

# what is typed into the scenes: the other policies on the map of the model, and the notes
who = lambda i, *keys: tuple(m.Data.model_point_table().loc[i, list(keys)])
assert who(3, "entry_age", "sex", "berufsgruppe", "bu_rente_mth", "cover_end_age") == (30, "F", "BG4", 1500, 67)
assert who(5, "entry_age", "sex", "bu_rente_mth", "karenz_months") == (40, "M", 2000, 6)
assert who(7, "entry_age", "sex", "status") == (35, "M", "leistung")
assert D["rec"][10] == 0.006 and round(D["jobs"][3][1] / D["jobs"][0][1]) == 3
json.dump(D, open("data.json", "w"), default=float)
