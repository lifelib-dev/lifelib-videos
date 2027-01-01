"""Runs Index_DE_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/Index_DE_S

Model point 1 is the contract of the video, and model point 11 the same contract with its share of the profits taken as
interest every year. Both run as shipped.

The thousand random markets are made for the video with delib's own assumptions: monthly index returns from a normal
distribution with a mean of 0.6% and a standard deviation of 5%, as in the example market `eqidx_vol17` of delib's
index_return_table.csv. Market k is numpy's default_rng(k), for k from 0 to 999, so none is picked. Each one is a run of model
point 1 with the index's returns replaced, in memory only, at delib's cap of 3% a month and at two others, 2.5% and 3.5%.

It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too.
"""

import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import modelx as mx
import numpy as np

MEAN, SWING, MARKETS, CAPS = 0.006, 0.05, 1000, (0.03, 0.025, 0.035)
CHECKS = ("net_cf", "av_roll_fwd", "pols_roll_fwd", "surplus_alloc", "lock_in", "index_credit")


def markets(a):
    """for each random market and each cap: the savings at every year's end, and how much each year is credited"""
    src, ks = a
    P = mx.read_model(src, name=f"random_{os.getpid()}").Projection
    P.path = P.cap = None
    P.index_return.formula = lambda k, m: path[k][m - 1]
    P.index_cap.formula = lambda k: cap
    out = []
    for s in ks:
        P.path = np.random.default_rng(s).normal(MEAN, SWING, size=(27, 12)).tolist()
        row = []
        for v in CAPS:
            P.cap = v
            p = P[1]
            row.append([[p.av_pp(k) for k in range(28)], [p.index_credit_rate(k) for k in range(27)]])
        out.append(row)
    return out


def big_sample(p, cap, size=200000):
    """(share of markets in which the index ends ahead, average credit, share of years without any) over many more markets

    The yearly recursion of the model's account, written once more in numpy, to see whether a thousand markets are enough.
    """
    rng, n = np.random.default_rng(12345), p.proj_len_y()
    up = (1 - p.av_charge_pp(8) / (p.index_base_pp(8) + p.prem_to_av_pp(8))) * (1 + p.guar_rate())
    av, safe, tot, none = np.zeros(size), 0.0, 0.0, 0.0
    for k in range(n):
        credit = np.maximum(np.minimum(rng.normal(MEAN, SWING, size=(size, 12)), cap).sum(1), 0)
        av = (av + p.prem_to_av_pp(k)) * up + av * credit
        safe = (safe + p.prem_to_av_pp(k)) * up + safe * p.surplus_rate(k)
        tot, none = tot + credit.mean() / n, none + (credit == 0).mean() / n
    return dict(ahead=float((av > safe).mean()), mean=float(tot), none=float(none), safe=float(safe))


if __name__ == "__main__":
    src = sys.argv[1]
    m = mx.read_model(src)
    P = m.Projection
    p, safe, share = P[1], P[11], P[2]  # with the index every year, with interest every year, and a share of the index's year
    n, N = p.proj_len_y(), p.proj_len()
    Y = range(n)
    points = m.Data.model_point_table()
    for k in points.index:
        assert all(getattr(P[k], "check_" + c)() for c in CHECKS), f"a check of model point {k} fails"
    D = dict(n=n, months=N, age0=p.entry_age(), prem=p.prem_gross_pp(0), total=p.prem_sum())

    # ---------- the contract itself, per policy year ----------
    for k, cell in dict(
        base="index_base_pp",
        into="prem_to_av_pp",
        charge="av_charge_pp",
        interest="guar_int_pp",
        sum="index_sum",
        rate="index_credit_rate",
        credit="index_credit_pp",
        year="index_return_year",
    ).items():
        D[k] = [p.cells[cell](y) for y in Y]
    D["ret"] = [[p.index_return(y, i) for i in range(1, 13)] for y in Y]
    for k, cell in dict(av="av_pp", locked="credit_cum_pp", guar="guar_cap_pp").items():
        D[k] = [p.cells[cell](y) for y in range(n + 1)]
    D["safe"] = [safe.av_pp(y) for y in range(n + 1)]
    D["cap"], D["budget"], D["pension"] = p.index_cap(8), p.surplus_rate(8), p.ann_monthly_pp()
    D["safe_pension"] = safe.ann_monthly_pp()
    D["share"] = [share.index_credit_rate(y) for y in Y]
    D["exit"] = dict(
        savings=p.av_pp_at(8, "AFT_GUAR"), less=p.surr_charge_pp(8), leaves=p.cv_pp(8), dies=p.db_pp(8)
    )  # in the ninth year

    # ---------- one contract sold: who is left, and the cash flows ----------
    D["open"] = [p.pols_if(t) for t in range(N)] + [p.pols_maturity(N - 1)]
    D["died"] = np.cumsum([0] + [p.pols_death(t) for t in range(N)]).tolist()
    D["left"] = np.cumsum([0] + [p.pols_lapse(t) for t in range(N)]).tolist()
    cf = p.result_cf()
    D["cf"] = {
        k: [float(v) for v in cf[k].groupby(cf.index // 12).sum()]
        for k in ("premiums", "claims_death", "claims_lapse", "claims_maturity", "expenses", "net_cf")
    }
    SUM = D["total_cf"] = {k: sum(v) for k, v in D["cf"].items()}

    # ---------- a thousand random markets ----------
    with Pool(4) as pool:
        parts = pool.map(markets, [(src, range(MARKETS)[i::4]) for i in range(4)])
    runs = [parts[k % 4][k // 4] for k in range(MARKETS)]
    assert all(r[i][0][0] == 0 for r in runs for i in range(3))
    END = D["safe"][-1]
    ends = np.array([[r[i][0][-1] for r in runs] for i in range(3)])
    rates = np.array([[r[i][1] for r in runs] for i in range(3)])
    D["paths"] = [[round(v) for v in r[0][0]] for r in runs]
    D["ends"] = [[round(float(v), 2) for v in e] for e in ends]
    D["ahead"] = [int((e > END).sum()) for e in ends]
    D["none"], D["mean"] = [float((r == 0).mean()) for r in rates], [float(r.mean()) for r in rates]
    D["worse"] = int((ends[0] < D["av"][-1]).sum())
    BIG = [big_sample(p, c) for c in CAPS]
    for i, b in enumerate(BIG):
        print(f"cap {CAPS[i]:.1%}: index ahead {D['ahead'][i] / MARKETS:.1%} of 1,000 and {b['ahead']:.1%} of 200,000,", end=" ")
        print(f"credit {D['mean'][i]:.2%} and {b['mean']:.2%}, nothing {D['none'][i]:.1%} and {b['none']:.1%}")
        assert abs(b["safe"] - END) < 1e-6, "the recursion in numpy is the model's own"
        assert abs(D["ahead"][i] / MARKETS - b["ahead"]) < 0.02, "a thousand markets are enough"

    # ---------- what is spoken, and what is typed into scenes.py ----------
    zero = [y + 1 for y in Y if D["credit"][y] == 0]
    dry = [y for y in zero if y > max(y + 1 for y in Y if D["credit"][y] > 0)]  # the years after the last credit
    claims = SUM["claims_death"] + SUM["claims_lapse"] + SUM["claims_maturity"]
    X = D["exit"]
    SAID = {
        "a man of forty": (D["age0"], 40),
        "two thousand four hundred euros a year": (D["prem"], 2400),
        "until he is sixty-seven": (D["age0"] + n, 67),
        "almost sixty-five thousand": (D["total"] / 1e2, 648),
        "at least ninety percent": (100 * p.guar_level(), 90),
        "one percent is guaranteed": (1e4 * p.guar_rate(), 100),
        "two and a half percent": (1e4 * D["budget"], 250),
        "a cap of three percent": (1e4 * D["cap"], 300),
        "eight point nine percent": (1e4 * D["rate"][8], 890),
        "over seventeen hundred euros": (D["credit"][8] // 100, 17),
        "less than five hundred": (D["budget"] * D["base"][8], 485),
        "more than six percent higher": (1e2 * D["year"][9] // 1, 6),
        "about six hundred euros": (D["budget"] * D["base"][9] / 100, 6),
        "less two percent": (1e4 * X["less"] / X["savings"], 200),
        "half of all the premiums": (1e4 * p.death_min_rate(), 5000),
        "eight input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 8),
        "nineteen thousand four hundred": (D["base"][8] / 100, 194),
        "twenty-three thousand six hundred": (D["av"][9] / 100, 236),
        "twenty-seven years": (n, 27),
        "three hundred and twenty-four months": (N, 324),
        "six of the first thirteen years": (sum(v > 0 for v in D["credit"][:13]), 6),
        "and all six in them": (sum(v > 0 for v in D["credit"]), 6),
        "fourteen years with nothing": (len(dry), 14),
        "the index rises in six of them": (sum(D["year"][y - 1] > 0 for y in dry), 6),
        "seventy-three thousand five hundred": (D["av"][-1] / 100, 735),
        "ninety-five thousand": (END / 1000, 95),
        "only eight do worse": (D["worse"], 8),
        "two point nine percent": (1e3 * D["mean"][0], 29),
        "fifty-seven out of a hundred": (100 * D["ahead"][0] / MARKETS, 57),
        "about four in ten are still there": (10 * D["open"][-1], 4),
        "two thirds of what customers are paid": (30 * SUM["claims_maturity"] / claims, 20),
    }
    SHOWN = {
        "thirteen model points": (len(points), 13),
        "3% of each premium": (1e4 * (1 - D["into"][8] / D["prem"]), 300),
        "a charge of 0.25% a year": (1e4 * D["charge"][8] / (D["base"][8] + D["into"][8]), 25),
        "the index counts for -2.60% in year 10": (1e4 * D["sum"][9], -260),
        "a guarantee of 58,320": (p.guar_level() * D["total"], 58320),
        "a share of 60%": (1e4 * share.index_quote(8), 6000),
        "a cap of 3% in every year": (sum(p.index_cap(y) == 0.03 for y in Y), n),
    }
    for k, (v, said) in (SAID | SHOWN).items():
        assert round(v) == said, f"{k}: the model gives {v}"
    # the thirteen contracts of the model scene, one line each
    who = " ".join(f"{P[k].sex()}{P[k].entry_age() + points.dur_init[k]}" for k in points.index)
    assert who == "M40 M40 F40 M35 F45 M50 F55 M48 M55 F40 M40 F30 M49", f"the contracts are now {who}"
    assert points.index_id[3] == "houseidx_vol5" and points.index_id[9] == "zero_path" and points.dur_init[8] == 8
    assert [points.prem_freq[k] for k in (4, 5)] == ["monthly", "quarterly"]
    assert [points.elect_id[k] for k in (10, 11, 12)] == ["switch_at_15", "always_safe", "half_half"]
    assert (points.guar_level[6], points.ann_start_age[6], points.guar_level[9], points.guar_rate[13]) == (0.8, 65, 1, 0.0025)
    assert (points.prem_form[7], points.prem_gross_pp[7]) == ("single", 50000)
    assert p.payoff_form() == "cap" and share.payoff_form() == "quote"
    assert D["sum"][9] < 0 and D["credit"][9] == 0, "the index rises and he gets nothing in year 10"
    assert all(D["av"][y + 1] > D["av"][y] for y in Y), "his savings never fall"
    assert 0.62 < D["none"][0] < 0.66, "almost two years out of three bring nothing"
    assert 0.23 < BIG[1]["ahead"] < D["ahead"][1] / MARKETS < 0.28, "ahead in about a quarter at 2.5%"
    assert 0.78 < D["ahead"][2] / MARKETS < BIG[2]["ahead"] < 0.82, "ahead in about four out of five at 3.5%"
    out = json.dumps(D, default=float)
    Path("data.json").write_text(out, encoding="utf-8")
    print(len(out), "bytes")
