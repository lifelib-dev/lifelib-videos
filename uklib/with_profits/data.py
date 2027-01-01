"""Runs WP_UK_S and writes data.json, every number the video shows. Usage: python data.py PATH_TO/WP_UK_S

Model points 1 and 2 (the bond, in a good and in a bad market) and 5 (the endowment) run as shipped. The model holds one
fund return for a whole run, and smoothing needs a market that moves. So the scenes that explain the product show an
example made up for this video: the bond of model point 2 from the day it is bought, with a fund return for every month,
in memory only. Its first five years are made so that they end at the asset share and the payout that model point 2
starts from, its sixth year is model point 2's own, and the eight years after that are made up again.

It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too.
"""

import json
import sys
from pathlib import Path

import modelx as mx
import numpy as np

SRC = sys.argv[1].rstrip("/")
m = mx.read_model(SRC)
P = m.Projection
CELLS = dict(
    share="asset_share",
    pay="smoothed_payout",
    guar="guar_benefit_pp",
    mvr="mvr_pp",
    rate="surr_rate_mth",
    pif="pols_if",
    prem="premiums",
    exp="expenses",
    st="shareholder_transfers",
)
CHECKS = [c for c in P.cells if c.startswith("check_") and not c.endswith("_resid")]


def series(p, keys, end=None):
    """{key: one value per month}; element 0 is the first projected month, and month `end` is the first left out"""
    r = range(p.proj_start(), end or p.proj_len())
    return {k: [p.cells[CELLS[k]](t) for t in r] for k in keys}


# ---------- the bond, from its sixth year: at +7% a year, and at -15% ----------
# the twelfth month of that year, the month of the tenth anniversary, and the first month that is not shown
T, DATE, END = 71, 119, 132
D = {}
for k in (1, 2):
    p, t0 = P[k], P[k].proj_start()
    D[str(k)] = series(p, ("share", "pay", "guar", "mvr", "rate"), END) | {
        "opening": [p.asset_share_at(t0, "BEF_PREM"), p.smoothed_payout_open(t0), p.guar_benefit_open(t0)],
        "surrender": [p.claim_pp(t, "SURRENDER") for t in range(t0, END)],
    }
D["1"] |= {"n": P[1].proj_len() - P[1].proj_start()} | series(P[1], ("pif",))

# ---------- the month in which the bonus of the bad year is declared ----------
b = P[2]
D["month"] = dict(
    before=b.asset_share_at(T, "AFT_CHARGE"),
    bonus=b.cost_of_bonus_pp(T),
    st=b.shareholder_transfer_pp(T),
)

# ---------- the endowment ----------
e, r = P[5], range(P[5].proj_len())
D["5"] = series(e, ("share", "guar", "pif", "prem", "exp", "st")) | {
    "out_death": [e.claims(t, "DEATH") for t in r],
    "out_surrender": [e.claims(t, "SURRENDER") for t in r],
    "maturity": e.claim_pp(r[-1], "MATURITY"),
    "out_maturity": e.claims(r[-1], "MATURITY"),
    "ends": e.pols_maturity(r[-1]),
}


# ---------- the example market ----------
def example(src):
    """Model point 2 from the day it is bought, run on a fund return for every month and a bonus rate for every year"""
    x = mx.read_model(src, name="Example").Projection
    x.point_id = 2
    fresh = dict(duration_inforce=0, units=0.0, unit_price_init=1.0, asset_share_init=0.0, smoothed_payout_init=0.0)
    x.point, x.returns, x.bonuses = x.model_point().to_dict() | fresh, None, None
    x.model_point.formula = "lambda: point"
    x.bonus_rate.formula = "lambda t: bonuses[t // 12]"
    for c in ("asset_share_at", "check_asset_share_roll_fwd_resid"):
        s = x.cells[c].formula.source
        assert s.count("fund_return_mth()") == 1, c
        x.cells[c].formula = s.replace("fund_return_mth()", "returns[t]")

    def run(returns, bonuses):
        x.returns, x.bonuses = [float(v) for v in returns], bonuses
        return x

    return run


def wander(keys, seed, amp=0.008):
    """monthly returns that take a fund through (month, level) keys after its charges, jagged in between"""
    rng, lv = np.random.default_rng(seed), [np.log(keys[0][1])]
    for (k0, v0), (k1, v1) in zip(keys, keys[1:]):
        w = np.cumsum(rng.normal(size=k1 - k0)) * amp
        u = np.arange(1, k1 - k0 + 1) / (k1 - k0)
        lv += list(np.log(v0) + u * np.log(v1 / v0) + w - u * w[-1])
    return np.exp(np.diff(lv)) / (1 - b.amc_rate_mth() - b.guar_charge_rate_mth(60)) - 1


BEFORE = [(0, 25000), (8, 29500), (14, 26500), (21, 26700), (30, 32000), (36, 28300), (43, 28300)]
AFTER = [(5, 23700), (11, 25900), (17, 24200), (26, 27000), (32, 24700), (41, 27600), (48, 26200)]
AFTER += [(57, 30200), (63, 28800), (75, 34200), (83, 32200), (96, 37000)]
YEARS = 14
BONUS = [0.02] * 5 + [b.bonus_rate(T)] * (YEARS - 5)
run, goal = example(SRC), np.array(D["2"]["opening"][:2])


def first(x):
    """the returns of the first five years, where x holds the levels of months 50 and 60"""
    return wander(BEFORE + [(50, x[0]), (60, x[1])], 2)


def miss(x):
    p = run(first(x), BONUS)
    return np.array([p.asset_share(59), p.smoothed_payout(59)]) - goal


x = np.array([27300.0, 30300.0])  # the two levels are found by Newton's method
for _ in range(30):
    y = miss(x)
    if abs(y).max() < 1e-7:
        break
    x = x - np.linalg.solve(np.column_stack([miss(x + d) - y for d in np.eye(2)]), y)
sixth = [b.fund_return_mth()] * 12
later = wander([(0, b.asset_share(T))] + AFTER, 102)
ex = run(np.concatenate([first(x), sixth, later]), BONUS)
months = range(12 * YEARS)
D["ex"] = {k: [ex.cells[CELLS[k]](t) for t in months] for k in ("share", "pay", "guar", "mvr")}
D["ex"] |= {k.lower(): [ex.claim_pp(t, k) for t in months] for k in ("DEATH", "SURRENDER")}
at = lambda t, s: ex.asset_share_at(t, s)
D["five"] = dict(  # what made the asset share of five years
    paid=ex.point["premium_single"],
    returned=sum(at(t, "AFT_RETURN") - at(t, "BEF_RETURN") for t in range(60)),
    charges=sum(at(t, "AFT_RETURN") - at(t, "AFT_CHARGE") + at(t, "AFT_ST") - at(t, "AFT_MC") for t in range(60)),
    shareholders=sum(at(t, "AFT_CHARGE") - at(t, "AFT_ST") for t in range(60)),
)
for k in ("share", "pay", "guar", "mvr"):
    assert np.allclose(D["ex"][k][60:72], D["2"][k][:12], atol=0.005), f"{k}: the sixth year is not model point 2's"
assert all(abs(ex.check_asset_share_roll_fwd_resid(t)) < 1e-8 for t in months), "the asset share of the example"
assert min(p - g for p, g in zip(D["ex"]["pay"][:60], D["ex"]["guar"])) > 0, "no reduction in the first five years"

# ---------- what the narration says and what scenes.py has typed in must still be the model's ----------
G, B, E, M = D["1"], D["2"], D["5"], D["month"]
i, d = T - 60, DATE - 60  # the same two months, counted from month 60
SAID = {
    "one payment of 25,000": (D["five"]["paid"], 25000),
    "a regular bonus of two percent": (100 * P[1].bonus_rate(T), 2),
    "no more than ten percent a year": (100 * P.smooth_cap, 10),
    "never more than twenty percent below": (100 * P.corridor_lo, 80),
    "nor above": (100 * P.corridor_hi, 120),
    "the bond in its sixth year": (b.duration_inforce() + 1, 6),
    "the fund loses fifteen percent": (100 * b.fund_return(), -15),
    "a reduction by the ninth month": ([v > 0 for v in B["mvr"]].index(True) + 1, 9),
    "a bonus of one percent": (100 * b.bonus_rate(T), 1),
    "276 pounds": (M["bonus"], 276),
    "a ninth as much": (M["bonus"] / M["st"], 9),
    "the asset share closes at 25 thousand": (B["share"][i] / 1e3, 25),
    "the payout at almost 27": (B["pay"][i] / 1e3, 27),
    "the guarantee is a thousand higher": (B["mvr"][i] / 1e3, 1),
    "720 months": (G["n"], 720),
    "up to age 120": (P[1].model_point()["age_at_entry"] + P[1].proj_len() / 12, 120),
    "seven percent a year": (100 * P[1].fund_return(), 7),
    "it pays 39 thousand": (G["surrender"][d] / 1e3, 39),
    "all of it earned": (G["surrender"][d] - G["share"][d], 0),
    "down to twelve thousand": (B["share"][d] / 1e3, 12),
    "the guarantee still pays 29": (B["surrender"][d] / 1e3, 29),
    "a month earlier, only fifteen": (B["surrender"][d - 1] / 1e3, 15),
    "one owner in thirteen": (1 / B["rate"][d], 13),
    "sixty pounds a month": (e.premium_pp(0), 60),
    "for 25 years": (len(E["prem"]) / 12, 25),
    "20 thousand from the start": (e.guar_benefit_open(0), 20000),
    "lifted to 29 thousand": (E["maturity"] / 1e3, 29),
    "five percent a year": (100 * e.fund_return(), 5),
}
SHOWN = {
    "the payout after five years": (B["opening"][1], 29500),
    "its final bonus": (B["opening"][1] - B["opening"][2], 1898),
    "the asset share after five years": (B["opening"][0], 30000),
    "the payout is 98% of it": (100 * B["opening"][1] / B["opening"][0], 98),
    "guaranteed after five years": (B["opening"][2], 27602),
    "31 pounds to the shareholders": (M["st"], 31),
    "2% every month would be 27% a year": (100 * 1.02**12 - 100, 27),
    "79 owners of 1,000": (1000 * B["rate"][d], 79),
    "29,010 on the tenth anniversary": (B["surrender"][d], 29010),
    "18,000 paid in": (e.premium_pp(0) * len(E["prem"]), 18000),
    "15,700 paid at the end": (E["out_maturity"], 15700),
    "to the 54% who stayed": (100 * E["ends"], 54),
}
for k, (v, said) in (SAID | SHOWN).items():
    assert round(v) == said, f"{k}: the model gives {v}"
assert [t for t in range(60, 780) if b.is_guarantee_date(t)] == [DATE], "one guarantee date, the tenth anniversary"
assert B["surrender"][d + 1] < B["surrender"][d - 1], "a month later, even less"
assert 0 < E["maturity"] - E["share"][-1] < 1000, "the asset share ends up just short"
assert E["ends"] > 0.5, "more than half of the policies are paid in full"
for k, w in ((1, ("M", 55, 25000)), (2, ("M", 55, 25000)), (4, ("M", 55, 25000)), (5, ("M", 35, 0))):
    p = P[k].model_point()
    assert (p["sex"], p["age_at_entry"], p["premium_single"]) == w, f"model point {k}"
assert P[4].model_point()["wd_rate"] > 0, "model point 4 takes withdrawals"
for k in m.Data.model_point_table().index:
    assert all(P[k].cells[c]() for c in CHECKS), f"a check of Projection[{k}] fails"
assert len([f for f in dir(m.Data) if f.endswith("_file")]) == 3, "three input files"


def short(v):
    """four decimals for amounts of money, and six for shares of one"""
    if isinstance(v, dict):
        return {k: short(w) for k, w in v.items()}
    if isinstance(v, list):
        return [short(w) for w in v]
    return v if isinstance(v, int) else round(float(v), 4 if abs(v) > 1 else 6)


out = json.dumps(short(D))
Path("data.json").write_text(out, encoding="utf-8")
print(len(out), "bytes; the example's first five years end at", *(goal + miss(x)).round(2))
