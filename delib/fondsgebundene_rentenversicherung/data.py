"""Runs FRV_DE_S and writes data.json, every model number the video shows. Usage: python data.py PATH_TO/FRV_DE_S

Model point 1 is the contract of the video, and runs as shipped. Everything else is made from it in memory, and delib does
not ship it:

- the same contract without charges, and then with one charge after another, for the scene on what the charges cost;
- the same contract on the other three price lists of charge_table.csv;
- the same contract in a thousand random markets. Market k is the fund's monthly return with random swings added, lognormal,
  15% a year, seed k, which leaves the average compound growth as it is. Market 814 is also the market of the first scene.

It stops if a figure that the narration reads aloud, or one typed into scenes.py, no longer matches the model: then edit
lines.json or scenes.py too. It takes about a minute, nearly all of it for the markets.
"""

import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import modelx as mx
import numpy as np

VOL, MARKETS, FIRST = 0.15, 1000, 814
CHECKS = ("net_cf", "prem_split", "units_roll_fwd", "av_roll_fwd", "benefit_funding", "pols_roll_fwd", "acq_charge")
CHARGES = (  # in the order in which they are switched on: name, the cells that set them, and a formula for none
    ("sale", {"alpha_rate": "lambda: 0.0"}),
    ("running", {"beta_rate": "lambda: 0.0"}),
    ("fee", {"policy_fee_mth": "lambda: 0.0", "charge_risk_pp": "lambda t: 0.0"}),
    ("share", {"gamma_rate_ann": "lambda: 0.0"}),
    ("fund", {"fund_ter_ann": "lambda t: 0.0"}),
)


def fund(p):
    """the fund of a contract at the end of each month, after the month's charges"""
    return [p.av_pp_at(t, "BEF_DECR") for t in range(p.proj_len())]


def random_model(src):
    """run(k): model point 1 in random market k, or in the model's own market for k = None"""
    m = mx.read_model(src, name=f"random_{os.getpid()}")
    P = m.Projection
    n, base = P[1].proj_len(), [1 + P[1].fund_return_net_mth(t) for t in range(P[1].proj_len())]
    P.path = None
    P.cells["fund_return_net_mth"].formula = "lambda t: path[t]"

    def run(k):
        z = np.zeros(n) if k is None else np.random.default_rng(k).normal(size=n)
        P.path = (np.array(base) * np.exp(z * VOL / 12**0.5) - 1).tolist()
        return P[1]

    return run


def markets(a):
    """for each random market: the fund every half year, in units of 100 euros, and the insurer's total cash flow"""
    src, ks = a
    run, got = random_model(src), []
    for k in ks:
        p = run(k)
        av = fund(p)
        net = sum(p.net_cf(t) for t in range(p.proj_len()))
        got.append(([round(v / 100) for v in av[5:-1:6]] + [av[-1] / 100], net))
    return got


if __name__ == "__main__":
    src = sys.argv[1]
    m = mx.read_model(src)
    P = m.Projection
    p = P[1]
    N = p.proj_len()
    R = range(N)
    points = m.Data.model_point_table()
    for k in points.index:
        assert all(getattr(P[k], "check_" + c)() for c in CHECKS), f"a check of model point {k} fails"

    # ---------- the contract itself, per month until the pension starts ----------
    AV, PAID = fund(p), [p.cum_prem_pp(t) for t in R]
    D = dict(n=N, age0=p.entry_age(), prem=p.prem_pp(0), total=p.beitragssumme(), av=AV, paid=PAID)
    D["price"] = [p.unit_price(t) for t in R]
    D["units"] = [v / q for v, q in zip(AV, D["price"])]
    D["gap"] = [p.nar_pp(t) for t in R]
    D["taken"] = [p.charge_admin_fund_pp(t) + p.charge_policy_fee_pp(t) + p.charge_risk_pp(t) for t in R]
    D["risk"] = [p.charge_risk_pp(t) for t in R]
    D["rate"] = dict(
        guar=p.rentenfaktor_guar(),
        curr=p.rentenfaktor_curr(),
        rich=P[13].rentenfaktor_curr(),
        pension=p.annuity_mth_pp(),
    )
    D["rich67"] = float(m.Data.rentenfaktor_table().loc[("rich_current", 67), "rentenfaktor_curr"])
    D["charge"] = dict(
        acq=p.charge_acq_pp(0),
        acq_total=p.charge_acq_total(),
        acq_rate=p.alpha_rate(),
        acq_months=p.acq_window_months(),
        admin=p.charge_admin_prem_pp(0),
        admin_rate=p.beta_rate(),
        share=p.gamma_rate_ann(),
        fee=p.policy_fee_mth(),
        ter=p.fund_ter_ann(0),
        into=[p.prem_to_av_pp(t) for t in (0, 59, 60, N - 1)],
    )

    # ---------- the first month ----------
    price = p.unit_price(0)
    D["month"] = dict(
        prem=p.prem_pp(0),
        into=p.prem_to_av_pp(0),
        open=p.unit_price_open(0),
        price=price,
        bought=p.units_bought_pp(0),
        before=p.av_pp_at(0, "BEF_CHARGE"),
        share=p.charge_admin_fund_pp(0),
        fee=p.charge_policy_fee_pp(0),
        gap=p.nar_pp(0),
        risk=p.charge_risk_pp(0),
        off=p.units_cancelled_pp(0),
        units=p.units_pp(1),
        av=AV[0],
        q=p.mort_rate_mth(0),
        w=p.lapse_rate_mth(0),
        left=p.pols_if(1),
    )

    # ---------- for one contract sold: what is paid out, and the insurer's own cash flow ----------
    cf = p.result_cf()
    by_year = cf.groupby(cf.index // 12).sum()
    D["sum"] = {k: float(cf[k].sum()) for k in cf.columns}
    D["cf"] = {k: by_year[k].tolist() for k in cf.columns}
    D["first"] = {k: float(cf[k].iloc[0]) for k in ("expenses", "commissions", "net_cf")}
    D["start"] = dict(commission=p.comm_acq_pp(0), setup=p.expense_acq_pp(0))
    D["net"] = cf["net_cf"].cumsum().tolist()
    cum = lambda fn: np.cumsum([fn(t) for t in R]).tolist()
    D["open"] = [p.pols_if(t) for t in R] + [p.pols_maturity(N - 1)]
    D["died"], D["left"] = cum(p.pols_death), cum(p.pols_lapse)
    D["leave_rate"] = [p.lapse_rate(12 * y) for y in range(N // 12)]

    # ---------- what the charges cost ----------
    was = {c: P.cells[c].formula.source for _, cs in CHARGES for c in cs}
    for _, cs in CHARGES:
        for c, none in cs.items():
            P.cells[c].formula = none
    D["costs"] = [fund(P[1])]  # without charges, and then after each of them
    for _, cs in CHARGES:
        for c in cs:
            P.cells[c].formula = was[c]
        D["costs"].append(fund(P[1]))
    assert np.allclose(D["costs"][-1], AV, 1e-12), "with all the charges back, it is the shipped contract again"
    D["earned"] = dict(gross=P[1].gross_return_ref(), own=P[1].irr_ann())
    names, which = list(m.Data.charge_table().index), P.cells["charge_id"].formula.source
    D["lists"] = {}
    for name in names:
        P.cells["charge_id"].formula = f"lambda: {name!r}"
        D["lists"][name] = dict(loss=P[1].reduction_in_yield(), av=P[1].av_maturity_pp())
    P.cells["charge_id"].formula = which
    p = P[1]  # a changed formula drops the contracts made so far

    # ---------- random markets ----------
    run = random_model(src)
    assert np.allclose(fund(run(None)), AV, 1e-9), "without swings, a random market is the model's own"
    q = run(FIRST)
    assert q.check_units_roll_fwd() and q.check_av_roll_fwd() and q.check_net_cf(), "a check fails in a random market"
    D["first_market"] = dict(av=fund(q), price=[q.unit_price(t) for t in R])
    D["first_market"]["units"] = [v / x for v, x in zip(D["first_market"]["av"], D["first_market"]["price"])]
    w = os.cpu_count() or 1
    with Pool(w) as pool:
        got = pool.map(markets, [(src, range(i, MARKETS, w)) for i in range(w)])
    got = [got[k % w][k // w] for k in range(MARKETS)]
    D["markets"], D["margins"] = [a for a, _ in got], [round(b, 2) for _, b in got]

    # ---------- what is spoken, and what is typed into scenes.py ----------
    M_, S, C, rate = D["month"], D["sum"], D["charge"], D["rate"]
    ends = np.array([100 * v[-1] for v in D["markets"]])
    pensions = ends / 10000 * rate["guar"]
    low, mid, high = np.percentile(pensions, [10, 50, 90])
    catch = next(t for t in R if AV[t] >= PAID[t]) + 1  # months until the fund has caught up
    even = next(t for t in R if D["net"][t] > 0)
    K = [v[-1] for v in D["costs"]]
    paid_out = S["claims_death"] + S["claims_lapse"] + S["claims_maturity"]
    SAID = {
        "a man of 37": (D["age0"], 37),
        "two hundred euros a month": (D["prem"], 200),
        "for thirty years": (N / 12, 30),
        "seventy-two thousand in all": (D["total"], 72000),
        "at sixty-seven": (p.annuity_age(), 67),
        "twenty-five a month for every ten thousand": (100 * rate["guar"], 2500),
        "eight for running the contract": (100 * C["admin"], 800),
        "thirty for selling it": (100 * C["acq"], 3000),
        "for the first five years": (C["acq_months"], 60),
        "eighteen hundred in all": (C["acq_total"], 1800),
        "a hundred and sixty-two euros buys units": (100 * C["into"][0], 16200),
        "after one year, about four fifths": (10 * AV[11] / PAID[11], 8),
        "almost eight years to catch up": (catch / 12, 8),
        "one point six two units": (1000 * M_["bought"], 1620),
        "three hundredths of one": (100 * M_["off"], 3),
        "one point five nine": (100 * M_["units"], 159),
        "sixty-five thousand for each contract sold": (paid_out / 1000, 65),
        "only four euros of that from the insurer": (S["death_strain"], 4),
        "three hundred and sixty times": (N, 360),
        "five percent a year": (1e4 * D["earned"]["gross"], 500),
        "three hundred and twenty-four euros a month": (rate["pension"], 324),
        "a hundred and sixty-four thousand": (K[0] / 1000, 164),
        "three point seven": (1000 * D["earned"]["own"], 37),
        "three quarters of a percent": (1e5 * (C["share"] + C["ter"]), 750),
        "in the middle, 335": (mid, 335),
        "six in a hundred leave each year at first": (1000 * D["leave_rate"][0], 60),
        "a jump at sixty-two": (D["age0"] + int(np.argmax(D["leave_rate"])), 62),
        "about three hundred reach 67": (D["open"][N] * 100, 30),
        "two thousand euros on the first day": (D["start"]["commission"] + D["start"]["setup"], 2000),
        "breaks even in the ninth year": (even // 12 + 1, 9),
        "two thousand for each contract sold": (S["net_cf"] / 100, 21),
    }
    SHOWN = {
        "the six input files": (len([f for f in dir(m.Data) if f.endswith("_file")]), 6),
        "thirteen model points": (len(points), 13),
        "the higher rate at 67 in the example": (100 * D["rich67"], 2800),
        "4% for running it": (1e4 * C["admin_rate"], 400),
        "2.5% for selling it": (1e4 * C["acq_rate"], 250),
        "0.30% of the fund a year": (1e5 * C["share"], 300),
        "0.45% for the fund's own costs": (1e5 * C["ter"], 450),
        "3 euros a month": (100 * C["fee"], 300),
        "192 after five years": (100 * C["into"][2], 19200),
        "at most 15 cents a month for the cover": (100 * max(D["risk"]), 15),
        "the four price lists": (len(names), 4),
    }
    for k, (v, said) in (SAID | SHOWN).items():
        assert round(v) == said, f"{k}: the model gives {v}"
    assert p.sex() == "M", "a man"
    assert 7.5 < catch / 12 < 8 and 129000 < AV[-1] < 130000, "almost eight years, and almost 130,000"
    assert C["into"][1] == C["into"][0] and C["into"][3] == C["into"][2], "one step, after five years"
    assert (K[3] - K[5]) / (K[0] - K[5]) > 0.5, "more than half of the cost comes from the shares of the fund"
    assert (1 / 120 < low / 170 < 1) and high > 700, "the worst tenth and the best"
    assert D["leave_rate"][5] < D["leave_rate"][0] and max(D["leave_rate"]) > D["leave_rate"][0], "fewer, then a jump"
    assert min(D["margins"]) > 0, "the insurer does not lose money in the worst of the markets"
    assert D["start"]["commission"] > D["start"]["setup"], "most of it on the sale"
    assert abs(paid_out - S["av_releases"] - S["death_strain"]) < 1e-6, "the fund pays for all but the strain"
    text = json.dumps(D, default=float)
    Path("data.json").write_text(text, encoding="utf-8")
    print(len(text), "bytes;", f"caught up after {catch} months, even in month {even + 1}")
    print("with one charge after another:", [round(v) for v in K])
    print("lists", {k: f"{v['loss']:.2%} {v['av']:,.0f}" for k, v in D["lists"].items()})
    print(
        "pensions",
        round(low, 1),
        round(mid, 1),
        round(high, 1),
        "below what he paid in:",
        int((ends < D["total"]).sum()),
    )
    print("margins", min(D["margins"]), np.percentile(D["margins"], [10, 50, 90]).round(), max(D["margins"]))
