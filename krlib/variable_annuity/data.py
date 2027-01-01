"""Runs VA_KR_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/VA_KR_S

Model point 1 is the contract of the video. Points 4 and 5 are the same contract at the other two returns that a Korean
illustration has to show. They run as shipped.

The thousand random markets are made up for the video: market k is the return path of model point 1 with random swings
added, lognormal, 20% a year for the stock fund and 5% for the bond fund, seed k, which leaves the average compound growth
of each fund as it is. Each one is a run of model point 1 with the three formulas that use the funds' return replaced, in
memory only. Market 417 is also the market of the product scene, and market 787 the falling one of the guarantee scene.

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

VOL, MARKETS, FUNDS, FALLING = {1: 0.05, 2: 0.20}, 1000, 417, 787
CHECKS = (
    "net_cf",
    "pols_roll_fwd",
    "av_roll_fwd",
    "charge_split",
    "gmdb_floor",
    "bond_floor",
    "surr_chg_cap",
    "prem_alloc",
)
GROWTH = "(1.0 + gross_return(j)) ** (1.0 / 12.0)"  # a month's growth of fund j before its fee, as the model writes it


def random_model(src):
    """run(k): model point 1 in random market k, or in the model's own market for k = None"""
    m = mx.read_model(src, name=f"random_{os.getpid()}")
    P = m.Projection
    T, ids = P[1].t_ann(), P[1].fund_ids()
    base = {j: (1 + P[1].gross_return(j)) ** (1 / 12) for j in ids}
    P.path = None
    for name in ("inv_income_pp", "mgmt_fee_pp"):
        cell = P.cells[name]
        text = cell.formula.source
        assert text.count(GROWTH) == 1, f"{name} writes the funds' growth in another way"
        cell.formula = text.replace(GROWTH, "path[j][t]")
    P.fund_pp.formula = lambda t, j: (
        0.0 if t >= t_ann() else fund_pp_at(t, j, "AFT_DERISK") * path[j][t] * (1.0 - fund_mgmt_fee(j) / 12.0)
    )

    def run(k):
        z = np.zeros((2, T)) if k is None else np.random.default_rng(k).normal(size=(2, T))
        P.path = {j: (base[j] * np.exp(z[i] * VOL[j] / 12**0.5)).tolist() for i, j in enumerate(ids)}
        return P[1]

    return run


def markets(a):
    """the account of each random market at the end of every quarter, in units of 10,000 won"""
    src, ks = a
    run, out = random_model(src), []
    for k in ks:
        p = run(k)
        T = p.t_ann()
        out.append([round(p.av_pp(t) / 1e4) for t in range(2, T - 1, 3)] + [p.av_ann_pp() / 1e4])
    return out


if __name__ == "__main__":
    src = sys.argv[1]
    m = mx.read_model(src)
    P = m.Projection
    p = P[1]
    N, T = p.proj_len(), p.t_ann()
    R = range(T)
    points = m.Data.model_point_table()
    for k in points.index:
        assert all(getattr(P[k], "check_" + c)() for c in CHECKS), f"a check of model point {k} fails"
    D = dict(n=N, t=T, age0=p.age_at_entry(), prem=p.basic_prem_pp(), total=p.prem_total_pp())

    # ---------- the contract itself, per month until the pension starts ----------
    for k, cell in dict(av="av_pp", paid="prem_paid_pp", back="cv_pp", charge="surr_chg_pp").items():
        D[k] = [p.cells[cell](t) for t in R]
    D["bond"] = [p.bond_weight(t) for t in R]
    D["pension"] = dict(
        factor=p.annuity_factor(), gross=p.annuity_ann_pp(), net=p.annuity_net_pp(), years=P.guar_period_years
    )
    rate = lambda k: p.charge_rate(k)
    D["rates"] = {
        k: rate(k)
        for k in (
            "acq_charge",
            "maint_charge_in",
            "maint_charge_after",
            "gmdb_charge",
            "gmab_charge_asset",
            "gmab_charge_prem",
        )
    }
    D["fees"] = {j: p.fund_mgmt_fee(j) for j in p.fund_ids()}
    D["fixed"] = [
        p.gmab_charge_prem_pp(t) for t in R
    ]  # the part of the guarantee's fee that is a share of the premiums
    D["share"] = [
        p.gmab_charge_prem_pp(t) / p.av_pp_at(t, "BEF_DEDUCT") for t in R
    ]  # and how much of the account it takes
    D["deduct"] = {
        k: [p.cells[c](t) for t in R]
        for k, c in dict(
            gmab="gmab_charge_pp", gmdb="gmdb_charge_pp", admin="maint_charge_after_pp", risk="risk_prem_pp"
        ).items()
    }

    # ---------- the first month ----------
    D["month"] = dict(
        prem=p.prem_pp(0),
        acq=p.acq_charge_pp(0),
        admin=p.maint_charge_in_pp(0),
        load=p.prem_charge_pp(0),
        into=p.prem_to_av_pp(0),
        deduct=p.mth_deduct_pp(0),
        earned=p.inv_income_pp(0),
        fee=p.mgmt_fee_pp(0),
        av=p.av_pp(0),
        q=p.mort_rate_mth(0),
        w=p.lapse_rate_mth(0),
        open=p.pols_if(1),
    )

    # ---------- the two ledgers, for one contract sold: the first month, and the month in which the pension starts ----------
    D["ledger"] = {
        t: dict(
            premium=p.premiums(t),
            into=p.prem_to_av(t),
            charges=p.av_charges(t),
            whole=p.av_transfer(t),
            pension=p.claims(t, "ANNUITY"),
            gen=p.net_cf_gen(t),
            sep=p.net_cf_sep(t),
            net=p.net_cf(t),
        )
        for t in (0, T)
    }

    # ---------- the three returns ----------
    D["cases"] = {
        k: dict(
            ret=sum(q.fund_alloc(j) * (q.gross_return(j) - q.fund_mgmt_fee(j)) for j in q.fund_ids()),
            av=[q.av_pp(t) for t in R],
            top=q.gmab_claim_pp(),
            pension=q.annuity_net_pp(),
        )
        for k, q in ((4, P[4]), (1, p), (5, P[5]))
    }

    # ---------- one contract sold: who is left, and the cash flows ----------
    D["open"] = [p.pols_if(t) for t in range(T + 1)]
    D["died"] = np.cumsum([0] + [p.pols_death(t) for t in R]).tolist()
    D["left"] = np.cumsum([0] + [p.pols_lapse(t) for t in R]).tolist()
    cf = p.result_cf()
    year = cf.groupby(cf.index // 12).sum()
    D["cf"] = {k: year[k].tolist() for k in cf.columns if k != "pols_if"}
    TOT = D["sum"] = {k: float(cf[k].sum()) for k in D["cf"]}
    D["fee"], D["cost"] = sum(p.gmab_charges(t) for t in range(N)), sum(p.gmab_claims(t) for t in range(N))

    # ---------- what is spoken, and what is typed into scenes.py ----------
    M, C, net = D["month"], D["cases"], D["pension"]["net"]
    paid_out = TOT["claims_death"] + TOT["claims_lapse"] + TOT["claims_annuity"]
    back = next(i for i in range(1, 60) if i * net >= D["total"])  # the payment that brings his premiums back
    SAID = {
        "a man of forty": (D["age0"], 40),
        "three hundred thousand won a month": (D["prem"], 300000),
        "for ten years": (p.pay_term(), 10),
        "thirty-six million": (D["total"] / 1e6, 36),
        "half in bonds": (100 * p.fund_alloc(1), 50),
        "at sixty": (D["age0"] + T // 12, 60),
        "two hundred and seventy-four thousand": (M["into"] / 1e3, 274),
        "nine thousand won a month": (D["fixed"][0], 9000),
        "for seven years": (sum(v > 0 for v in D["fixed"]), 84),
        "half a percent a year inside the funds": (1e4 * sum(p.fund_alloc(j) * f for j, f in D["fees"].items()), 50),
        "a surrender charge for seven years": (D["charge"].index(0) + 1, 84),
        "nothing back in the first three months": (sum(v == 0 for v in D["back"]), 3),
        "nine thousand and ninety-seven": (M["deduct"], 9097),
        "six hundred and fifty-three": (M["earned"], 653),
        "a hundred and eleven": (M["fee"], 111),
        "two hundred and sixty-five thousand": (M["av"] / 1e3, 265),
        "nine hundred and sixty months": (N, 960),
        "up to age one hundred and twenty": (p.age(N - 1) + 1, 120),
        "forty-three point nine million": (p.av_ann_pp() / 1e5, 439),
        "two point two million a year": (net / 1e5, 22),
        "by seventy-six": (60 + back - 1, 76),
        "minus one percent": (1e4 * C[4]["ret"], -100),
        "two and a half": (1e4 * C[1]["ret"], 250),
        "three and three quarters": (1e4 * C[5]["ret"], 375),
        "twenty-six million": (C[4]["av"][-1] / 1e6, 26),
        "adds ten": (C[4]["top"] / 1e6, 10),
        "nothing in the main case": (D["cost"], 0),
        "nine left out of a hundred": (100 * D["open"][T], 9),
        "two thirds to those who left": (30 * TOT["claims_lapse"] / paid_out, 19),  # 64.6%
        "a third to pensions": (30 * TOT["claims_annuity"] / paid_out, 10),
    }
    SHOWN = {
        "the eight input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 8),
        "ten model points": (len(points), 10),
        "a charge of 830,000": (D["charge"][0], 830000),
        "at least ten payments": (D["pension"]["years"], 10),
        "the premium part of the fee is 0.30%": (1e4 * D["rates"]["gmab_charge_prem"], 30),
        "the other part 0.25%": (1e4 * D["rates"]["gmab_charge_asset"], 25),
        "the death guarantee 0.07%": (1e4 * D["rates"]["gmdb_charge"], 7),
        "3,990 a month for administration after ten years": (D["deduct"]["admin"][120], 3990),
        "3.00% before the funds' fee": (1e4 * p.gross_return(1), 300),
        "the same in both funds": (1e4 * p.gross_return(2), 300),
        "80% in bonds for the last three years": (100 * p.bond_weight(T - 36), 80),
    }
    for k, (v, said) in (SAID | SHOWN).items():
        assert round(v) == said, f"{k}: the model gives {v}"
    assert p.sex() == "M" and p.gmab_flag() == 1, "a man, with the guarantee at sixty"
    assert 0 < 1 - D["back"][119] / D["paid"][119] < 0.01, "slightly less than he has paid in after ten years"
    assert all(D["av"][t] < D["paid"][t] for t in range(120)) and D["av"][143] > D["paid"][143], "below, then ahead"
    assert min(C[1]["av"][-1], C[5]["av"][-1]) > D["total"], "above what he paid in, in the better two"
    assert 0.27 < D["open"][84] < 0.31, "about three in ten last seven years"

    # ---------- a thousand random markets, and the two that other scenes show ----------
    run = random_model(src)
    same = run(None)
    assert max(abs(same.av_pp(t) - p.av_pp(t)) for t in R) < 1e-6, "without swings, the market is the model's own"
    for k, name in ((FUNDS, "funds"), (FALLING, "falling")):
        q = run(k)
        assert all(getattr(q, "check_" + c)() for c in CHECKS if c != "bond_floor"), f"a check fails in market {k}"
        D[name] = [[q.fund_pp(t, j) for j in q.fund_ids()] for t in R]
    with Pool(4) as pool:
        parts = pool.map(markets, [(src, range(MARKETS)[i::4]) for i in range(4)])
    D["markets"] = [parts[k % 4][k // 4] for k in range(MARKETS)]
    last = np.array([v[-1] for v in D["markets"]]) * 1e4
    top = np.maximum(0, p.gmab_base_pp() - last)
    D["short"], D["top"] = float((top > 0).mean()), float(top[top > 0].mean())

    assert 0.20 < D["short"] < 0.25, f"more than one in five markets fall short: {D['short']}"
    s = [D["share"][t] * 100 for t in (0, 11, 83)]
    print(f"short in {D['short']:.1%} of the markets, by {D['top']:,.0f} on average; the fixed fee takes", s)
    out = json.dumps(D, default=float)
    Path("data.json").write_text(out, encoding="utf-8")
    print(len(out), "bytes")
