"""Registered Index-Linked Annuity explainer: the product, and the RILA_US_S model of uslib."""

import numpy as np
import skia

from videokit import *

film = Film(__file__)
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber the premium, pink the stock index (thin or dashed), teal the contract and its value, light grey the bond,
# purple the options, lime a gain, red a loss or a charge, blue the death benefit, mint money the owner takes out.
BOND, MINT = (203, 213, 225), (167, 243, 228)
D = film.data
# Some figures are spoken, or typed into the scenes: stop here if the model no longer gives them.
_m, _e = D["m"], D["end"]
assert (round(_m["iv"]), round(_m["bond"] / 1e3), round(_m["opt"] / 5e2), round(_m["wd"] / _m["iv"], 4)) == (
    84803,
    92,
    -15,
    0.0943,
), "month t = 35 has changed"
assert [round(D[k], 4) for k in ("yield", "spread", "earned")] == [0.0178, 0.0222, 0.04] and round(
    D["bond"] + sum(D["legs"].values())
) == 100000, "the four parts have changed"
assert (
    round(_e["perf"], 4),
    round(_e["g"], 4),
    round(_e["stay"] / (_e["stay"] + _e["moved"]), 4),
    D["n"],
    D["term_ends"][0],
) == (-0.25, -0.15, 0.85, 360, 71), "the end of the term has changed"
assert D["rates"] == dict(cap=1.0, buffer=0.1, cap1=0.12, step=0.08, edge=0.06, term1=1) and D["sc"] == [
    0.07,
    0.07,
    0.06,
    0.05,
    0.04,
    0.03,
    0.0,
    0.0,
], "the rates have changed"
assert (
    [round(D[k][q][72] / (1 if q == "index" else 1e3), 2) for k in ("up", "down") for q in ("index", "iv")]
    == [140.0, 140.0, 75.0, 85.0]
    and round(D["surf"][36][12]) == 84803
    and round(D["surf"][72][12]) == 90000
), "the two markets have changed"
# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
UP, DN, RT = D["up"], D["down"], D["rates"]
pct = lambda v, d=0: f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(v) * 100:.{d}f}%"
sgn = lambda v, d=0: f"{'−' if v < 0 else ''}${abs(v):,.{d}f}"


def key(t, *k):
    """keyframes (time, value): eased in between, held outside"""
    v = k[0][1]
    for (s, x), (e, y) in zip(k, k[1:]):
        if t >= s:
            v = lerp(x, y, io(P(t, s, e)))
    return v


def credit(r, cap=RT["cap"], buf=RT["buffer"]):
    """what the capped version credits for an index change r"""
    return min(r, cap) if r > 0 else min(0.0, r + buf)


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    q = a * ap(t, 0.3, 0.8)
    X = lambda u: 1450 + u * 370
    Y = lambda u: 600 - u * 300
    cp, bf, lo, hi = 0.5, 0.4, -1.0, 1.0
    b1, b2 = io(P(t, T("a cap on", -0.1), T("the gains", 0.3))), io(P(t, T("a cushion", -0.1), T("the losses", 0.3)))
    p = io(P(t, 0.7, T("market", 0.5)))
    f = lambda u: (
        u if 0 <= u <= cp else cp + (u - cp) * (1 - b1) if u > cp else u * (1 - b2) if u > -bf else u + bf * b2
    )
    line(c, X(lo), Y(0), X(hi), Y(0), LINE, q, 3)
    line(c, X(0), Y(lo), X(0), Y(hi), LINE, q, 3)
    area(c, [(X(cp), Y(cp)), (X(hi), Y(hi))], [(X(cp), Y(cp)), (X(hi), Y(f(hi)))], RED, q * b1 * 0.3)
    area(c, [(X(lo), Y(f(lo))), (X(-bf), Y(f(-bf))), (X(0), Y(0))], [(X(lo), Y(lo)), (X(0), Y(0))], TEAL, q * b2 * 0.28)
    poly(c, [(X(lo + i * 0.05), Y(f(lo + i * 0.05))) for i in range(41)], TEAL, q, 11, p)
    e = poly(c, [(X(lo), Y(lo)), (X(hi), Y(hi))], PINK, q, 5, p, [16, 13])
    if e:
        circ(c, *e, 13, PINK, q)
    v = q * ap(t, T("the stock", 0.3))
    txt(c, "Stock index", X(0.62), Y(0.93), "s", 36, PINK, v, 1)
    txt(c, "Cap", X(1), Y(cp) + 52, "s", 38, TEAL, q * P(b1, 0.6, 1), 1)
    txt(c, "Cushion", X(-0.98), Y(0) - 24, "s", 38, TEAL, q * P(b2, 0.6, 1))
    for i, l in enumerate(("Registered", "Index-Linked", "Annuity")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, l, 96, 360 + i * 158 + 30 * (1 - v), "b", 150, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 780 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uslib · RILA_US_S", 104, 860 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_base(c, t, a, t0):
    T = lambda w, d=0: at("base", w, d)
    head(c, t, a, t0, "What it is", "One premium, an index, and a term")
    pr, ix, te, ld, lk, ga, lo, nw = (
        T("pays one"),
        T("picks a"),
        T("a term.", -0.1),
        T("On the last"),
        T("looks at"),
        T("a gain", -0.1),
        T("a loss", -0.1),
        T("Then a new"),
    )
    for i, (n, col, tt) in enumerate((("One premium", AMBER, pr), ("A stock index", PINK, ix), ("A term", TEAL, te))):
        x = 96 + i * 588
        f = a * ap(t, t0 + 0.3 + i * 0.1) * lerp(0.35, 1, ap(t, tt))
        card(c, x, 232, 552, 184, mix(LINE, col, ap(t, tt)), f, 18)
        txt(c, n, x + 32, 288, "s", 34, WHITE, f)
    f = a * ap(t, pr + 0.2)
    txt(c, usd(100000), 128, 354, "b", 56, AMBER, f)
    txt(c, "paid once, here at age 60", 128, 392, "r", 25, SOFT, f)
    f = a * ap(t, ix + 0.2)
    wrap(c, ("S&P 500, dividends not counted.", "The money is not invested in it."), 716, 346, "r", 27, SOFT, f, 0, 1.5)
    x = 1304
    for i, n in enumerate((1, 3, 6)):
        f = a * ap(t, te + 0.1 + i * 0.12)
        x += 16 + pill(
            c,
            x,
            326,
            f"{n} year{'s' * (n > 1)}",
            TEAL if n == 6 else LINE,
            f,
            27,
            mix(PANEL, TEAL, 0.35) if n == 6 else INK,
        )
    X = lambda m: 130 + m * 14
    Y = lambda v: 700 - (v - 100) * 4.5
    q = a * ap(t, ix)
    E = X(72)
    p = P(t, ix + 0.2, ld + 0.7)
    line(c, X(0), Y(100), E, Y(100), SOFT, q * 0.8, 2.5, [10, 10])
    txt(c, "starting level", X(42), Y(100) - 14, "r", 26, SOFT, q * P(p, 0.5, 0.7), 0.5)
    txt(c, "two index paths, made up", X(0), 500, "r", 24, MUTED, q)
    for d in (UP, DN):
        e = poly(c, [(X(i), Y(v)) for i, v in enumerate(d["index"])], PINK, q, 5, p)
        if e:
            circ(c, *e, 10, PINK, q)
    # the whole contract as one bar first; the first term is then cut out of it
    b0 = T("way to save", -0.2)
    f = a * ap(t, b0) * (1 - ap(t, te))
    g = io(P(t, b0, b0 + 1.7))
    rect(c, X(0), 892, 1694 * g, 48, mix(PANEL, TEAL, 0.35), f, 10)
    txt(c, "One contract, from age 60 to 90", X(847 / 14), 926, "s", 27, WHITE, f * P(g, 0.6, 1), 0.5)
    pipe(c, [(212, 418), (212, 890)], t, AMBER, a * ap(t, pr + 0.4) * (1 - ap(t, ix)), 6, 0.5, 10)
    f = a * ap(t, te)
    rect(c, X(0), 892, E - X(0) - 3, 48, mix(PANEL, TEAL, 0.35), f, 10)
    txt(c, "Term 1: six years", (X(0) + E) / 2, 926, "s", 27, WHITE, f, 0.5)
    rect(c, E + 3, 892, 1824 - E - 3, 48, LINE, f * 0.6, 10, 2)
    f = a * ap(t, ld)
    line(c, E, 466, E, 940, WHITE, f * 0.75, 3)
    txt(c, "last day", E, 454, "s", 28, WHITE, f, 0.5)
    f = a * ap(t, lk)
    txt(c, "+40%", E + 22, Y(140) - 18, "b", 38, PINK, f)
    txt(c, "−25%", E + 22, Y(75) + 46, "b", 38, PINK, f)
    line(c, E, Y(100), 1420, Y(100), SOFT, f * 0.8, 2.5, [10, 10])
    f = a * ap(t, ga, 0.3)
    arrow(c, 1330, Y(100) - 3, 1330, Y(140) + 6, LIME, f, 7, ap(t, ga, 0.7))
    txt(c, "a gain", 1360, Y(118), "b", 44, LIME, f)
    f = a * ap(t, lo, 0.3)
    arrow(c, 1330, Y(100) + 3, 1330, Y(85), RED, f, 7, ap(t, lo, 0.7))
    txt(c, "or a loss", 1360, Y(92) + 24, "b", 44, RED, f)
    f = a * ap(t, nw)
    rect(c, E + 3, 892, 1824 - E - 3, 48, mix(PANEL, TEAL, 0.35), f, 10)
    txt(c, "Term 2, and so on to age 90", (E + 1824) / 2, 926, "s", 27, WHITE, f, 0.5)
    p = io(P(t, nw, nw + 0.9))
    for v, dy in ((140, -16), (75, 38)):
        line(c, E, Y(v), lerp(E, 1824, p), Y(v), SOFT, f * 0.8, 2.5, [10, 10])
        txt(c, "new starting level", 1824, Y(v) + dy, "r", 26, SOFT, f * P(p, 0.6, 1), 1)


def s_share(c, t, a, t0):
    T = lambda w, d=0: at("share", w, d)
    head(c, t, a, t0, "How it works", "Sharing the gains and the losses")
    q = a * ap(t, t0 + 0.2)
    X = lambda r: 250 + (r + 0.4) * 540
    Y = lambda g: 762 - g * 440
    u0, u1, cp, h0, e0, e1, f0, f1, f2, f3 = (
        T("If the index"),
        T("is credited"),
        T("up to a cap"),
        T("one hundred"),
        T("If it ends"),
        T("a ten percent"),
        T("And if"),
        T("the insurer"),
        T("and the owner"),
        T("other fifteen"),
    )
    r = key(
        t,
        (u0 + 0.3, 0),
        (u0 + 1.6, 0.4),
        (cp, 0.4),
        (h0 + 0.6, 1.12),
        (e0, 1.12),
        (e0 + 1.1, -0.08),
        (f0 + 0.2, -0.08),
        (f0 + 1.5, -0.25),
    )
    hi = 0.4 * io(P(t, u0 + 0.3, u0 + 1.6)) + 0.78 * io(P(t, cp, h0 + 0.6))
    lo = -0.1 * io(P(t, e0 + 0.8, e1 + 0.8)) - 0.3 * io(P(t, f0 + 0.3, f0 + 1.9))
    for g in (-0.25, 0.5, 1.0):
        line(c, X(-0.4), Y(g), X(1.18), Y(g), LINE, q, 1.5)
        txt(c, pct(g), X(-0.4) - 14, Y(g) + 8, "r", 24, MUTED, q, 1)
    line(c, X(-0.4), Y(0), X(1.18), Y(0), MUTED, q, 2.5)
    txt(c, "0%", X(-0.4) - 14, Y(0) + 8, "r", 24, MUTED, q, 1)
    txt(c, "credited", X(-0.4), 262, "s", 28, TEAL, q)
    for g in (-0.25, 0, 0.5, 1.0):
        txt(c, pct(g) if g else "0%", X(g), 942, "r", 24, MUTED, q, 0.5)
        line(c, X(g), 906, X(g), 916, MUTED, q, 2)
    txt(c, "index change over six years", X(1.18), 976, "r", 24, MUTED, q, 1)
    f = a * ap(t, h0)
    area(c, [(X(1), Y(1)), (X(1.18), Y(1.18))], [(X(1), Y(1)), (X(1.18), Y(1))], RED, f * 0.35)
    txt(c, "cap", X(0.93), Y(1) - 16, "s", 30, TEAL, f, 1)
    f = a * ap(t, e1)
    area(c, [(X(-0.4), Y(-0.3)), (X(-0.1), Y(0)), (X(0), Y(0))], [(X(-0.4), Y(-0.4)), (X(0), Y(0))], TEAL, f * 0.28)
    txt(c, "10% buffer", X(-0.13), Y(0) - 18, "s", 30, TEAL, f, 0.5)
    poly(c, [(X(-0.33), Y(-0.33)), (X(1.18), Y(1.18))], PINK, q, 4, 1, [14, 11])
    txt(c, "index", X(1.1), Y(1.18) + 6, "s", 30, PINK, q, 1)
    n = 160
    poly(
        c,
        [
            (X(v), Y(credit(v)))
            for v in sorted(
                {lo + (hi - lo) * i / n for i in range(n + 1)} | {v for v in (-0.1, 0.0, 1.0) if lo <= v <= hi}
            )
        ],
        TEAL,
        q,
        8,
    )
    if r < 0:
        f = q * P(-r, 0, 0.04)
        line(c, X(r), Y(credit(r)), X(r), Y(r), TEAL, f * max(ap(t, f1), 1 - P(t, f0, f0 + 0.3)), 7)
        line(c, X(r), Y(0), X(r), Y(credit(r)), RED, f * ap(t, f2), 7) if r < -0.1 else None
    f = q * P(t, u0, u0 + 0.3)
    circ(c, X(r), Y(r), 11, PINK, f)
    circ(c, X(r), Y(credit(r)), 13, WHITE, f)
    circ(c, X(r), Y(credit(r)), 9, TEAL, f)
    x, w, K = 1240, 584, 12.0
    for i, (g, l, tt, tc, col) in enumerate(
        (
            (0.4, ("all of it, up to a cap of 100%",), u0, u1, LIME),
            (-0.08, ("the buffer absorbs it",), e0, e1, TEAL),
            (-0.25, ("the insurer takes 10, the owner 15",), f0, f2, RED),
        )
    ):
        y = 232 + i * 220
        h = P(t, tt, tt + 0.4)
        f = a * ap(t, t0 + 0.3 + i * 0.1) * lerp(0.35, 1, h)
        card(c, x, y, w, 200, mix(LINE, col, h), f, 18)
        txt(c, f"Index {'up' if g > 0 else 'down'} {abs(g) * 100:.0f}%", x + 30, y + 54, "s", 34, PINK, f)
        e = a * ap(t, tc)
        txt(c, pct(credit(g)) if credit(g) else "0%", x + w - 28, y + 64, "b", 62, col, e, 1)
        txt(c, l[0], x + 30, y + 100, "r", 26, SOFT, e)
        b = out(P(t, tt + 0.3, tt + 1.2))
        yy = y + 132
        if i == 0:
            rect(c, x + 30, yy, 40 * K * b, 38, LIME, a, 5)
            txt(c, "owner", x + 46, yy + 28, "s", 24, INK, a * P(b, 0.5, 1))
        if i == 1:
            rect(c, x + 30, yy, 8 * K * b, 38, PINK, a * 0.55 * (1 - ap(t, e1)), 5)
            e = ap(t, e1)
            rect(c, x + 30, yy, 8 * K * b, 38, TEAL, a * e, 5)
            txt(c, "insurer", x + 30 + 8 * K + 16, yy + 28, "s", 24, TEAL, a * e)
        if i == 2:
            rect(c, x + 30, yy, 25 * K * b, 38, PINK, a * 0.55 * (1 - ap(t, f2)), 5)
            e, e2 = a * ap(t, f1 + 0.5), a * ap(t, f2 + 0.3)
            rect(c, x + 30, yy, 10 * K - 2, 38, TEAL, e, 5)
            txt(c, "insurer", x + 30 + 5 * K, yy + 28, "s", 24, INK, e, 0.5)
            rect(c, x + 32 + 10 * K, yy, 15 * K - 2, 38, RED, e2, 5)
            txt(c, "owner", x + 30 + 17.5 * K, yy + 28, "s", 24, INK, e2, 0.5)
    f = a * ap(t, f3 - 0.2)
    wrap(
        c, ("Registered: the owner can lose money, so the", "contract is sold as a security."), x, 928, "r", 26, SOFT, f
    )


def s_shapes(c, t, a, t0):
    T = lambda w, d=0: at("shapes", w, d)
    head(c, t, a, t0, "How it works", "Cap, step, or edge")
    st, sl, ed, ev, bu = T("A step"), T("level or"), T("An edge"), T("even after"), T("the buffer covers")
    K, Z = 7.0, 626
    for i, (n, l, v, tt) in enumerate(
        (
            ("Cap", "the gain of the index, until the cap", RT["cap1"], t0 + 0.3),
            ("Step", "8% if the index ends level or higher", RT["step"], st),
            ("Edge", "6% unless it ends over 10% down", RT["edge"], ed),
        )
    ):
        x = 96 + i * 588
        h = P(t, tt, tt + 0.4)
        f = a * ap(t, t0 + 0.25 + i * 0.1) * lerp(0.35, 1, h)
        card(c, x, 232, 552, 690, mix(LINE, TEAL, h), f, 20)
        X = lambda r: x + 306 + r * 100 * K
        Y = lambda g: Z - g * 100 * K
        txt(c, n, x + 36, 304, "b", 48, WHITE, f)
        txt(c, l, x + 36, 350, "r", 27, SOFT, f)
        txt(c, ("up to 12%", "8%", "6%")[i], x + 516, 304, "b", 48, LIME, a * ap(t, tt + 0.2), 1)
        line(c, X(-0.3), Z, X(0.3), Z, MUTED, f, 2)
        line(c, X(0), Y(0.29), X(0), Y(-0.27), LINE, f, 2)
        for g in (-0.2, 0.2):
            txt(c, pct(g), X(-0.3) - 8, Y(g) + 8, "r", 22, MUTED, f, 1)
            line(c, X(-0.3), Y(g), X(0.3), Y(g), LINE, f, 1.2)
        for g in (-0.1, 0.1, 0.2):
            txt(c, pct(g), X(g), Y(-0.27) + 34, "r", 22, MUTED, f, 0.5)
            line(c, X(g), Z - 5, X(g), Z + 5, MUTED, f, 2)
        txt(c, "0%", X(0), Y(-0.27) + 34, "r", 22, MUTED, f, 0.5)
        txt(c, "index change over one year", X(0.3), Y(-0.27) + 72, "r", 23, MUTED, f, 1)
        poly(c, [(X(-0.27), Y(-0.27)), (X(0.28), Y(0.28))], PINK, f * 0.8, 3, 1, [12, 10])
        p = io(P(t, tt + 0.2, tt + (1.6 if i == 0 else 2.4 if i == 1 else 2.6)))
        cut = (0.0, 0.0, -0.1)[i]
        low = [(X(r / 1000), Y(credit(r / 1000))) for r in range(-300, int(cut * 1000) + 1, 5)]
        hiL = [(X(r / 1000), Y(min(r / 1000, v) if i == 0 else v)) for r in range(int(cut * 1000), 301, 5)]
        up = 0.5 if i < 2 else 0.35
        poly(c, low, TEAL, f, 7, P(p, 0, up))
        e = P(p, up, 1)
        if e > 0:
            if i:
                line(c, X(cut), Y(credit(cut) if i == 1 else 0), X(cut), Y(v), TEAL, f * 0.6, 2.5, [6, 7])
                circ(c, X(cut), Y(v), 9, TEAL, f)
            poly(c, hiL, TEAL, f, 7, e)
        r = (
            key(t, (tt + 1.5, 0.02), (st - 0.2, 0.25)),
            key(t, (sl, 0.0), (ed - 0.4, 0.25)),
            key(t, (ev, 0.15), (bu + 0.3, -0.1)),
        )[i]
        g = (credit(r, v), v, v)[i]
        e = f * ap(t, (tt + 1.4, sl, ev)[i], 0.3)
        circ(c, X(r), Y(g), 14, WHITE, e)
        circ(c, X(r), Y(g), 10, TEAL, e)
        circ(c, X(r), Y(r), 9, PINK, e)
    f = a * ap(t, ev)
    txt(
        c,
        "One-year terms, each with a 10% buffer. The model also has a floor version, which stops the loss at 10%.",
        96,
        972,
        "r",
        25,
        MUTED,
        f,
    )


def s_parts(c, t, a, t0):
    T = lambda w, d=0: at("parts", w, d)
    head(c, t, a, t0, "How it works", "Rebuilt from four parts")
    q = a * ap(t, t0 + 0.2)
    L = D["legs"]
    b0, c1, c2, p1, su, nf = (
        T("A bond"),
        T("A call"),
        T("Selling a second"),
        T("And selling"),
        T("they add up"),
        T("There is no"),
    )
    X = lambda s: 220 + (s - 40) * 4.4
    Y = lambda v: 872 - (v / 1e3 - 40) * 3.6
    k1, k2, k3 = (io(P(t, s + 0.2, s + 1.6)) for s in (c1, c2, p1))
    V = lambda s: 1e5 + 1e3 * (k1 * max(s - 100, 0) - k2 * max(s - 200, 0) - k3 * max(90 - s, 0))
    S = [40, 90, 100, 200, 240]
    txt(c, "paid at the end of the term", 220, 246, "s", 28, WHITE, q)
    for v in (50, 100, 150, 200):
        line(c, 220, Y(v * 1e3), 1100, Y(v * 1e3), LINE, q, 1.5)
        txt(c, f"${v}k", 204, Y(v * 1e3) + 8, "r", 24, MUTED, q, 1)
    line(c, 220, 872, 1100, 872, MUTED, q, 2)
    txt(c, "index at the end (100 at the start)", 1100, 950, "r", 24, MUTED, q, 1)
    for s, tt, al in ((100, c1, 0), (200, c2, 0.5), (90, p1, 1)):
        f = a * ap(t, tt)
        line(c, X(s), Y(V(s)), X(s), 872, PURPLE, f * 0.8, 2.5, [6, 8])
        txt(c, str(s), X(s) + (0 if al == 0.5 else 4 - 8 * al), 906, "s", 26, PURPLE, f, al)
    g0 = T("capped version", -0.2)
    poly(
        c, [(X(s), Y(1e5 * (1 + credit(s / 100 - 1)))) for s in S], TEAL, q * 0.55, 4, io(P(t, g0, g0 + 1.5)), [12, 12]
    )
    txt(
        c,
        "the capped version",
        X(140) - 30,
        Y(1.4e5) - 12,
        "s",
        30,
        TEAL,
        a * ap(t, g0 + 0.8) * (1 - P(t, c1, c1 + 0.4)),
        1,
    )
    for s0, s1 in zip(S, S[1:]):
        area(
            c,
            [(X(s0), Y(1e5)), (X(s1), Y(1e5))],
            [(X(s0), Y(V(s0))), (X(s1), Y(V(s1)))],
            PURPLE,
            q * 0.26 * P(t, c1, c1 + 0.4),
        )
    poly(c, [(220, Y(1e5)), (1100, Y(1e5))], BOND, a * ap(t, b0), 6, io(P(t, b0, b0 + 1.1)))
    poly(c, [(X(s), Y(V(s))) for s in S], TEAL, a * ap(t, c1), 8)
    f = a * ap(t, b0 + 0.7) * (1 - P(t, p1, p1 + 0.4))
    txt(c, "bond", X(44), Y(1e5) - 16, "s", 30, BOND, f)
    f = a * ap(t, su)
    wrap(c, ("All four together:", "the capped version"), 250, Y(1.72e5), "s", 32, TEAL, f)
    x, w = 1180, 644
    k = (w - 60) / 113e3
    cum = 0.0
    txt(c, "worth on day one", x + w - 30, 214, "r", 25, MUTED, q, 1)
    for i, (n, l, v, col, tt) in enumerate(
        (
            ("A bond", "pays the premium back", D["bond"], BOND, b0),
            ("Buy a call at 100", "adds the gains", L["ATM_CALL"], PURPLE, c1),
            ("Sell a call at 200", "gives up everything above the cap", L["OTM_CALL"], PURPLE, c2),
            ("Sell a put at 90", "takes on the losses beyond the buffer", L["OTM_PUT"], PURPLE, p1),
        )
    ):
        y = 232 + i * 122
        h = P(t, tt, tt + 0.4)
        f = a * ap(t, t0 + 0.3 + i * 0.08) * lerp(0.35, 1, h)
        card(c, x, y, w, 110, mix(LINE, col, h), f, 14)
        txt(c, n, x + 30, y + 42, "s", 31, WHITE, f)
        txt(c, l, x + 30, y + 73, "r", 23, SOFT, f)
        txt(
            c,
            f"{'+' if v > 0 and i else '−' if v < 0 else ''}{abs(v):,.0f}",
            x + w - 30,
            y + 58,
            "b",
            40,
            col,
            a * ap(t, tt + 0.3),
            1,
        )
        e = out(P(t, tt + 0.4, tt + 1.2))
        rect(c, x + 30 + (cum if v > 0 else cum + v * e) * k, y + 87, abs(v) * e * k, 11, col, a, 3)
        cum += v
    f = a * ap(t, su)
    y = 720
    card(c, x, y, w, 92, AMBER, f, 14, mix(PANEL, AMBER, 0.16))
    txt(c, "Together", x + 30, y + 41, "s", 31, WHITE, f)
    txt(c, "exactly the premium", x + 30, y + 72, "r", 23, SOFT, f)
    txt(c, usd(100000), x + w - 30, y + 62, "b", 46, AMBER, f, 1)
    f = a * ap(t, nf)
    y = 834
    card(c, x, y, w, 126, LINE, f, 14)
    txt(c, "No fee. The insurer earns 4.00% a year:", x + 30, y + 42, "s", 26, WHITE, f)
    e = io(P(t, nf + 0.4, nf + 1.2))
    w1 = (w - 60) * D["yield"] / D["earned"]
    rect(c, x + 30, y + 62, w1 * e, 42, BOND, f, 5)
    txt(c, "bond 1.78%", x + 30 + w1 / 2, y + 92, "s", 24, INK, f * P(e, 0.6, 1), 0.5)
    e = a * ap(t, T("the insurer's margin"))
    rect(c, x + 33 + w1, y + 62, w - 63 - w1, 42, RED, e, 5)
    txt(c, "insurer’s margin 2.22%", x + 31 + w1 + (w - 60 - w1) / 2, y + 92, "s", 24, INK, e, 0.5)


SF, SX = D["surf"], D["S"]


def value(k, s):
    """interim value of $100,000 with the index at s, k months into the term, read off the model's grid"""
    k = clamp(k, 0, 72)
    i = clamp((s - SX[0]) / 2.5, 0, len(SX) - 1)
    j, m = min(71, int(k)), min(len(SX) - 2, int(i))
    r = [lerp(SF[j + d][m], SF[j + d][m + 1], i - m) for d in (0, 1)]
    return lerp(r[0], r[1], k - j)


def s_interim(c, t, a, t0):
    T = lambda w, d=0: at("interim", w, d)
    head(c, t, a, t0, "How it works", "Before the term ends: the interim value")
    q = a * ap(t, t0 + 0.2)
    wo, hw, dn, on, ab, nn, cu = (
        T("is worth only"),
        T("Halfway"),
        T("with the index"),
        T("one hundred"),
        T("about eighty"),
        T("not the"),
        T("The cushion"),
    )
    k = key(t, (hw, 0), (hw + 1.0, 36), (cu + 0.3, 36), (T("out."), 72))
    s = key(t, (dn, 100), (dn + 1.3, 80))
    X = lambda v: 220 + (v - 60) * 11.4
    Y = lambda v: 872 - (v / 1e3 - 60) * 7.4
    v = value(k, s)
    txt(c, "worth of $100,000 paid in", 220, 246, "s", 28, WHITE, q)
    for g in (60, 80, 100, 120, 140):
        line(c, 220, Y(g * 1e3), 1132, Y(g * 1e3), LINE if g > 60 else MUTED, q, 1.5)
        txt(c, f"${g}k", 204, Y(g * 1e3) + 8, "r", 24, MUTED, q, 1)
        txt(c, str(g), X(g), 906, "r", 24, MUTED, q, 0.5)
    txt(c, "index (100 at the start)", 1132, 942, "r", 24, MUTED, q, 1)
    poly(c, [(X(r), Y(1e5 * (1 + credit(r / 100 - 1)))) for r in (60, 90, 100, 140)], SOFT, q, 4, 1, [13, 11])
    txt(c, "on the last day", X(127), Y(1.27e5) - 30, "s", 28, SOFT, q, 1)
    f = a * ap(t, wo)
    poly(c, [(X(r), Y(value(k, r))) for r in np.arange(60, 140.1, 1.25)], TEAL, f, 8, io(P(t, wo, wo + 1.3)))
    txt(c, "today", X(139), Y(value(k, 131)) + 52, "s", 28, TEAL, f * ap(t, wo + 1.2) * (1 - P(k, 60, 70)), 1)
    f = a * ap(t, dn)
    line(c, X(s), Y(v), X(s), 872, PINK, f * 0.8, 2.5, [8, 9])
    f = a * ap(t, nn)
    line(c, X(80), Y(9e4), X(80), Y(v), RED, f * P(9e4 - v, 200, 900), 6)
    circ(c, X(80), Y(9e4), 11, WHITE, f, 4)
    txt(c, "$90,000", X(80) - 24, Y(9e4) - 44, "b", 38, WHITE, f, 1)
    txt(c, "at the end", X(80) - 24, Y(9e4) - 14, "r", 25, SOFT, f, 1)
    f = a * ap(t, dn, 0.3)
    circ(c, X(s), Y(v), 15, WHITE, f)
    circ(c, X(s), Y(v), 11, TEAL, f)
    f = a * ap(t, ab)
    txt(c, usd(v), X(80) + 26, Y(8.48e4) + 62, "b", 46, TEAL, f)
    x, w = 1230, 594
    f = a * ap(t, t0 + 0.4)
    card(c, x, 232, w, 212, LINE, f, 18)
    txt(c, "Years left in the term", x + 32, 284, "s", 30, SOFT, f)
    txt(c, f"{(72 - k) / 12:.1f}", x + 32, 402, "b", 110, WHITE, f)
    circ(c, x + w - 112, 338, 72, LINE, f, 12)
    (
        c.drawArc(
            skia.Rect.MakeXYWH(x + w - 184, 266, 144, 144), -90, 360 * (72 - k) / 72, False, pt(TEAL, f, 12, True)
        )
        if k < 71.9
        else None
    )
    f = a * ap(t, wo + 0.5)
    card(c, x, 466, w, 200, TEAL, f, 18)
    txt(c, "Interim value", x + 32, 518, "s", 30, TEAL, f)
    txt(c, usd(v), x + 32, 594, "b", 66, WHITE, f)
    txt(c, "what the four parts would sell for, after costs", x + 32, 638, "r", 25, SOFT, f)
    txt(c, f"index {s:.0f}", x + w - 32, 518, "s", 28, PINK, a * ap(t, dn), 1)
    f = a * ap(t, nn)
    card(c, x, 688, w, 166, LINE, f, 18)
    txt(c, "On the last day, same index", x + 32, 738, "s", 30, SOFT, f)
    txt(c, usd(90000), x + 32, 812, "b", 60, WHITE, f)
    g = 9e4 - v
    txt(c, f"gap {usd(g)}", x + w - 32, 810, "s", 34, RED, f * P(g, 60, 400), 1)
    wrap(
        c,
        (
            "The method follows a US rule for these contracts, the",
            "NAIC’s Actuarial Guideline 54. Market interest rates",
            "here rise from 4% to 5% in the first three years.",
        ),
        x,
        892,
        "r",
        23,
        MUTED,
        a * ap(t, hw + 0.6),
    )


def s_out(c, t, a, t0):
    T = lambda w, d=0: at("out", w, d)
    head(c, t, a, t0, "How it works", "Taking money out, and at death")
    M = D["m"]
    lv, va, ch, tk, cr, iv, mo, de, le = (
        T("If the owner"),
        T("that is the value"),
        T("less a charge"),
        T("Take out"),
        T("eight thousand"),
        T("and the investment"),
        T("drops by"),
        T("On death"),
        T("at least the"),
    )
    for i, (n, col, tt) in enumerate(
        (("Leaving early", RED, lv), ("Taking some out", MINT, tk), ("At death", BLUE, de))
    ):
        h = P(t, tt, tt + 0.4)
        f = a * ap(t, t0 + 0.25 + i * 0.1) * lerp(0.35, 1, h)
        card(c, 96 + i * 588, 232, 552, 704, mix(LINE, col, h), f, 20)
        txt(c, n, 132 + i * 588, 300, "b", 42, WHITE, f)
    f = a * ap(t, va)
    txt(c, "The interim value,", 132, 348, "r", 27, SOFT, f)
    txt(c, "less a charge:", 132 + tw("The interim value, ", "r", 27), 348, "r", 27, SOFT, a * ap(t, ch))
    f = a * ap(t, lv + 0.3)
    line(c, 132, 770, 612, 770, MUTED, f, 2)
    txt(c, "contract year", 612, 836, "r", 23, MUTED, f, 1)
    for i, v in enumerate((0.07, 0.07, 0.06, 0.05, 0.04, 0.03, 0.0)):
        txt(c, str(i + 1) if i < 6 else "7+", 165 + i * 68, 804, "r", 24, MUTED, f, 0.5)
        e = out(P(t, ch + i * 0.34, ch + i * 0.34 + 0.4))
        xx = 136 + i * 68
        rect(c, xx, 770 - v * 5000 * e, 58, v * 5000 * e, RED, a, 6)
        txt(c, f"{v * 100:.0f}%", xx + 29, 770 - v * 5000 * e - 14, "b", 30, WHITE if v else LIME, a * e, 0.5)
    wrap(
        c,
        ("From the second year on, 10% a year", "can be taken out free of charge."),
        132,
        872,
        "r",
        26,
        SOFT,
        a * ap(t, T("over six")),
        0,
        1.3,
    )
    f = a * ap(t, tk)
    txt(c, "Three years in, index down 20%:", 720, 348, "r", 27, SOFT, f)
    K, Z = 3.4e-3, 770
    line(c, 720, Z, 1200, Z, MUTED, f, 2)
    for x, n, v0, lo, col, ts, tt in (
        (744, "Interim value", M["iv"], M["wd"], MINT, tk + 0.2, cr),
        (1006, "Investment amount", M["ia0"], M["ia0"] - M["ia"], RED, iv - 0.2, mo),
    ):
        g = a * ap(t, ts)
        b = 0.9 if col is MINT else 0.5
        e = io(P(t, tt, tt + 0.8))
        up = 12 * e
        h0, h1 = v0 * K, lo * K
        rect(c, x, Z - h0 + h1, 190, h0 - h1, TEAL, g * b, 6)
        rect(c, x, Z - h0 - up, 190, h1 - 1 + 1 * (e == 0), mix(TEAL, col, e), g * lerp(b, 1, e), 6)
        txt(c, usd(v0), x + 95, Z - h0 - 20, "s", 32, WHITE, g * (1 - P(t, tt, tt + 0.22)), 0.5)
        f = a * ap(t, tt + 0.28)
        txt(c, "−" + usd(lo), x + 95, Z - h0 - up - 18, "b", 42, col, f, 0.5)
        tc = INK if col is MINT else WHITE
        txt(c, usd(v0 - lo), x + 95, Z - h0 + h1 + 44, "s", 32, tc, f, 0.5)
        txt(c, "left", x + 95, Z - h0 + h1 + 76, "r", 26, tc, f, 0.5)
        txt(c, n, x + 95, 806, "s", 25, WHITE, g, 0.5)
    wrap(
        c,
        ("Both fall by 9.43%. The next credit is", "worked out on the investment amount."),
        720,
        872,
        "r",
        26,
        SOFT,
        a * ap(t, mo + 0.5),
        0,
        1.3,
    )
    f = a * ap(t, de)
    txt(c, "At least the premium is paid back.", 1308, 348, "r", 27, SOFT, a * ap(t, le))
    X = lambda m: 1322 + m * 6.4
    Y = lambda v: 770 - (v / 1e3 - 60) * 7.6
    line(c, X(0), Y(6e4), X(72), Y(6e4), MUTED, f, 2)
    p = io(P(t, de, le + 1.2))
    n = max(1, int(p * 72))
    L = [(X(i), Y(v)) for i, v in enumerate(DN["iv"])]
    B = [(X(i), Y(v)) for i, v in enumerate(DN["db"])]
    area(c, B[: n + 1], L[: n + 1], BLUE, f * 0.3)
    poly(c, L, TEAL, f, 5, p)
    poly(c, B, BLUE, f, 7, p)
    txt(c, "death benefit", X(72), Y(1e5) - 22, "s", 28, BLUE, a * ap(t, le), 1)
    txt(c, "interim value", X(1), Y(7.1e4), "s", 28, TEAL, f * P(p, 0.3, 0.6))
    txt(c, "$100k", X(0) + 4, Y(1e5) - 22, "r", 24, MUTED, f)
    txt(c, "years 0 to 6, made-up index path", X(72), 806, "r", 24, MUTED, f, 1)
    wrap(
        c,
        ("The larger of value and premium, less", "the share already withdrawn."),
        1308,
        872,
        "r",
        26,
        SOFT,
        a * ap(t, le),
        0,
        1.3,
    )


CSVS = [
    "market_scenario",
    "model_point_table",
    "mort_table",
    "lapse_table",
    "surr_charge_table",
    "guar_min_rate_table",
    "withdrawal_table",
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "RILA_US_S")
    sp, da, mk, pj, mo, op = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("One of them"),
        T("Projection takes", -0.1),
        T("and projects"),
        T("its own option", -0.1),
    )
    f = a * ap(t, T("is built"))
    pill(c, 470, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        h = P(t, mk, mk + 0.4) if i == 0 else 0
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.09, da + 0.55 + i * 0.09))
        y = 282 + i * 87
        card(c, 96, y, 380, 66, mix(LINE, PINK, h), f, 10, mix(INK, PINK, 0.16 * h))
        txt(c, n + ".csv", 118, y + 42, "m", 23, mix(SOFT, WHITE, h), f)
        pipe(
            c,
            [(478, y + 33), (560, y + 33), (640, 578)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
    x = 500
    for n, w in (("index", "the index,"), ("interest rates", "interest rates,"), ("volatility", "and volatility")):
        x += pill(c, x, 236, n, PINK, a * ap(t, T(w, -0.1)), 24) + 12
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 640, 478, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 775, 562, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 775, 616, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(910, 578), (1030, 578)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1030, 478, 300, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1180, 562, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1180, 616, "m", 27, TEAL, f * h, 0.5)
    f = a * ap(t, op)
    line(c, 1180, 680, 1180, 728, PURPLE, f, 3)
    card(c, 1030, 728, 300, 172, PURPLE, f, 18, mix(PANEL, PURPLE, 0.14))
    txt(c, "Option pricer", 1180, 782, "b", 34, WHITE, f, 0.5)
    txt(c, "bs_call()", 1180, 826, "m", 26, PURPLE, f, 0.5)
    txt(c, "bs_put()", 1180, 864, "m", 26, PURPLE, f, 0.5)
    for i, (n, l1, l2) in enumerate(
        (
            (1, "Cap, index climbs", "one six-year term after another"),
            (2, "Cap, index falls", "with one withdrawal"),
            (4, "Step rate", "one-year terms"),
        )
    ):
        s = ap(t, pj + 0.6 + i * 0.3)
        f = a * s
        y = 262 + i * 226
        pipe(c, [(1330, 578), (1390, 578), (1390, y + 98), (1450, y + 98)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1450, y, 374, 196, TEAL, f, 16)
        txt(c, f"Projection[{n}]", 1476, y + 50, "M", 28, WHITE, f)
        txt(c, l1, 1476, y + 90, "s", 25, TEAL, f)
        txt(c, l2, 1476, y + 122, "r", 22, SOFT, f)
        N = 24
        k = P(t, mo, mo + 2.2) * N
        for j in range(N):
            rect(c, 1476 + j * 13.6, y + 148, 9.5, 24, mix(LINE, TEAL, clamp(k - j)), f, 3)


M = D["m"]
STEP = [
    ("index_level(35)", "the index, 100 at the start of the term", M["index"], PINK, "with the index down"),
    ("fixed_proxy_pp(35)", "the bond, at a market interest rate of 5%", M["bond"], BOND, "The bond is worth"),
    (
        "deriv_proxy_pp(35)",
        " ".join(f"{'−' if v < 0 else '+'} {abs(v):,.2f}" for v in M["legs"].values())[2:],
        M["opt"],
        PURPLE,
        "Black-Scholes prices",
    ),
    ("trading_cost_pp(35)", "0.10% of the three options’ values, added up", -M["tc"], RED, "After trading costs"),
    (
        'interim_value_pp_at(35, "BEF_WD")',
        "bond, options and trading cost together",
        M["iv"],
        TEAL,
        "the interim value is",
    ),
    ("wd_pp(35)", f"inside the free {M['free']:,.2f}, so no charge", -M["wd"], MINT, "Then the owner withdraws"),
    ("inv_amt_pp(35)", "100,000.00 × (1 − 8,000.00 ÷ 84,803.11)", M["ia"], TEAL, "and the investment"),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[2], t = 35", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 940, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 22, SOFT, f)
        txt(c, f"{'−' if v < 0 else ''}{abs(v):,.2f}", 1012, y + 60, "b", 42, col, f * h, 1)
    q = a * ap(t, t0 + 0.4)
    k, Z, w = 5.4 / 1e3, 862, 146
    xs = (1110, 1290, 1470, 1678)
    line(c, 1096, Z, 1824, Z, MUTED, q, 2)
    f = a * ap(t, T("Take the")) * (1 - P(t, on[1] - 0.4, on[1] - 0.05))
    txt(c, "Three years in", 1460, 420, "s", 40, WHITE, f, 0.5)
    f *= ap(t, on[0])
    txt(c, "−20%", 1460, 590, "b", 170, PINK, f, 0.5)
    txt(c, "on the index", 1460, 660, "s", 40, PINK, f, 0.5)
    e = [io(P(t, on[i] + 0.1, on[i] + 1.0)) for i in range(7)]
    bd, op, iv, wd, ia = M["bond"], M["opt"], M["iv"], M["wd"], M["ia"]
    for x, n, i in zip(
        xs, (("Bond",), ("Three", "options"), ("Interim", "value"), ("Investment", "amount")), (1, 2, 4, 6)
    ):
        wrap(c, n, x + w / 2, Z + 38, "s", 26, WHITE, q * lerp(0.4, 1, P(t, on[i], on[i] + 0.3)), 0.5, 1.2)
    rect(c, xs[0], Z - bd * k * e[1], w, bd * k * e[1], BOND, a, 6)
    txt(c, usd(bd), xs[0] + w / 2, Z - bd * k - 18, "s", 30, WHITE, a * P(e[1], 0.7, 1), 0.5)
    line(c, xs[0] + w, Z - bd * k, xs[1] + w, Z - bd * k, SOFT, a * P(e[2], 0, 0.3), 2, [7, 7])
    v = bd
    for j, u in enumerate(
        M["legs"].values()
    ):  # the three options one after the other: bought call, sold call, sold put
        g = io(P(t, on[2] + 0.2 + j * 0.6, on[2] + 0.9 + j * 0.6))
        h = max(3, abs(u) * k) * g
        rect(c, xs[1] + j * 49, Z - v * k - (h if u > 0 else 0), 48, h, PURPLE, a, 3)
        v += u
    txt(
        c,
        sgn(op),
        xs[1] + w / 2,
        Z - (bd + M["legs"]["ATM_CALL"]) * k - 18,
        "s",
        30,
        PURPLE,
        a * ap(t, on[2] + 2.0),
        0.5,
    )
    f = a * ap(t, on[3])
    y = Z - (bd + op) * k
    line(c, xs[1], y + 2, xs[1] + w, y + 2, RED, f, 4)
    txt(c, f"cost −${M['tc']:,.0f}", xs[1] + w / 2, y + 38, "s", 26, RED, f, 0.5)
    line(c, xs[1] + w, y, xs[2] + w, y, SOFT, a * P(e[4], 0, 0.3), 2, [7, 7])
    h = iv if not e[5] else iv - wd
    rect(c, xs[2], Z - h * k * e[4], w, h * k * e[4], TEAL, a, 6)
    f = a * e[5]
    (
        rect(
            c,
            xs[2],
            Z - iv * k * e[4],
            w,
            wd * k * e[4] - 2,
            mix(TEAL, MINT, e[5]),
            a * lerp(1, 0.85, e[5]) * P(e[4], 0.99, 1),
            6,
        )
        if e[5]
        else None
    )
    txt(c, usd(iv), xs[2] + w / 2, Z - iv * k - 18, "s", 30, WHITE, a * P(e[4], 0.7, 1), 0.5)
    txt(c, sgn(-wd), xs[2] + w / 2, Z - (iv - wd) * k + 42, "s", 32, INK, f, 0.5)
    g = a * ap(t, on[5])
    rect(c, xs[3], Z - ia * k, w, ia * k, TEAL, g * 0.5, 6)
    rect(c, xs[3], Z - 1e5 * k, w, (1e5 - ia) * k - 2, mix(TEAL, RED, e[6]), g * lerp(0.5, 1, e[6]), 6)
    txt(c, usd(1e5), xs[3] + w / 2, Z - 1e5 * k - 18, "s", 30, WHITE, g, 0.5)
    txt(c, sgn(ia - 1e5), xs[3] + w / 2, Z - ia * k + 42, "s", 32, WHITE, a * e[6], 0.5)
    f = a * ap(t, T("the same share"))
    txt(c, "−9.43%", xs[2] + w / 2, Z - (iv - wd) * k + 84, "b", 32, INK, f, 0.5)
    txt(c, "−9.43%", xs[3] + w / 2, Z - ia * k + 84, "b", 32, WHITE, f, 0.5)


RN = D["run"]


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    txt(c, "Projection[2]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.4), 1)
    q = a * ap(t, t0 + 0.2)
    ld, sm, ix, cr, nt, mv, so, hu = (
        T("last day"),
        T("the same formulas"),
        T("index down"),
        T("credit minus"),
        T("Then a new"),
        T("moved to"),
        T("And so it"),
        T("up to age"),
    )
    s = 30 + 38 * io(P(t, t0 + 0.3, ld + 0.9)) + 3 * io(P(t, nt, nt + 0.8)) + 281 * io(P(t, so, hu + 0.5)) ** 1.5
    RH, Y = 78, 308
    cols = [
        ("t", 164, WHITE, 0),
        ("age", 236, SOFT, 0),
        ("years left", 372, SOFT, 0),
        ("index", 486, PINK, 0),
        ("bond", 660, BOND, 0),
        ("options", 846, PURPLE, 0),
        ("interim value", 1036, TEAL, 1),
        ("fixed account", 1220, SOFT, 0),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col, _ in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(0, int(s) - 1), min(360, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        te = (i + 1) % 72 == 0
        if te:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), q, 8)
            rect(c, 104, y - 50, 6, RH, AMBER, q, 3)
        for (n, x, col, b), v in zip(
            cols,
            (
                f"{i}",
                str(RN["age"][i]),
                f"{RN['tau'][i]:.2f}",
                f"{RN['index'][i]:.2f}",
                f"{RN['bond'][i]:,.2f}",
                f"{'−' if RN['opt'][i] < 0 else ''}{abs(RN['opt'][i]):,.2f}",
                f"{RN['iv'][i]:,.2f}",
                f"{RN['fa'][i]:,.2f}",
            ),
        ):
            txt(
                c,
                v,
                x,
                y + 4,
                "M" if b or te else "m",
                24,
                col,
                q * (0.35 if v == "0.00" and n == "fixed account" else 1),
                1,
            )
    c.restore()
    # first the check at the end of the term, then the new term, then all the months
    x, w = 1276, 548
    f = a * ap(t, sm - 0.2) * (1 - P(t, nt - 0.1, nt + 0.3))
    R = D["end"]
    card(c, x, 226, w, 330, PURPLE, f, 18)
    txt(c, "Option formulas, no time left", x + 30, 276, "s", 30, WHITE, f)
    for i, (n, l) in enumerate(
        (("call bought at 100", "ATM_CALL"), ("call sold at 200", "OTM_CALL"), ("put sold at 90", "OTM_PUT"))
    ):
        g = f * ap(t, sm + 0.3 + i * 0.25)
        y = 334 + i * 48
        txt(c, n, x + 30, y, "r", 28, SOFT, g)
        txt(
            c,
            pct(round(R["legs"][l], 6), 2) if abs(R["legs"][l]) > 1e-9 else "0.00%",
            x + w - 30,
            y,
            "m",
            28,
            PURPLE,
            g,
            1,
        )
    g = f * ap(t, sm + 1.2)
    line(c, x + 30, 452, x + w - 30, 452, LINE, g, 2)
    txt(c, "together", x + 30, 512, "s", 32, WHITE, g)
    txt(c, pct(sum(R["legs"].values()), 2), x + w - 30, 516, "b", 50, PURPLE, g, 1)
    f = a * ap(t, ix - 0.2) * (1 - P(t, nt - 0.1, nt + 0.3))
    card(c, x, 580, w, 246, TEAL, f, 18)
    txt(c, "The contract’s own rule", x + 30, 630, "s", 30, WHITE, f)
    for i, (n, v, col, tt) in enumerate(
        (("index over the term", R["perf"], PINK, ix), ("buffer", RT["buffer"], TEAL, ix + 0.7))
    ):
        g = f * ap(t, tt)
        txt(c, n, x + 30, 682 + i * 46, "r", 28, SOFT, g)
        txt(c, pct(v, 2), x + w - 30, 682 + i * 46, "m", 28, col, g, 1)
    g = f * ap(t, cr)
    txt(c, "credit", x + 30, 794, "s", 32, WHITE, g)
    txt(c, pct(R["g"], 2), x + w - 30, 798, "b", 50, TEAL, g, 1)
    g = f * ap(t, cr + 0.5)
    check(c, x + 62, 884, 22, GREEN, g, io(P(t, cr + 0.5, cr + 1)), 7)
    txt(c, "exactly the same", x + 104, 895, "s", 32, GREEN, g)
    n = max(73, min(359, int(s) + 8))
    f = a * ap(t, nt + 0.2)
    txt(c, "Money by month", x, 262, "s", 30, WHITE, f)
    X = lambda i: 1352 + i / 359 * 472
    F_ = lambda v: 590 - v / 1e5 * 270
    g = lambda i, k: RN[k][i]
    for v in (0, 50, 100):
        line(c, X(0), F_(v * 1e3), X(359), F_(v * 1e3), LINE if v else MUTED, f, 1.5)
        txt(c, f"${v}k" if v else "$0", X(0) - 12, F_(v * 1e3) + 8, "r", 22, MUTED, f, 1)
    I = list(range(0, n + 1))
    lo = [(X(i), F_(g(i, "opv"))) for i in I]
    hi = [(X(i), F_(g(i, "opv") + g(i, "fa"))) for i in I]
    area(c, lo, [(X(i), F_(0)) for i in I], TEAL, f * 0.5)
    area(c, hi, lo, SOFT, f * 0.5)
    poly(c, lo, TEAL, f, 3)
    poly(c, hi, SOFT, f, 3)
    for y_ in range(5):
        line(c, X(71 + 72 * y_), F_(0), X(71 + 72 * y_), F_(1e5), AMBER, f * 0.7 * (n >= 71 + 72 * y_), 1.5, [5, 6])
    for y_, l in ((0, "60"), (120, "70"), (240, "80"), (359, "90")):
        txt(c, l, X(y_), 622, "r", 22, MUTED, f, 0.5)
    txt(c, "age", X(359), 650, "r", 22, MUTED, f, 1)
    g = a * ap(t, nt + 0.5)
    txt(c, "index-linked option", X(3), F_(1.2e4), "s", 23, WHITE, g)
    g = a * ap(t, mv)
    txt(c, "fixed account, 3%", 1824, 262, "s", 25, SOFT, g, 1)
    rect(c, 1790 - tw("fixed account, 3%", "s", 25), 243, 22, 22, SOFT, g * 0.7, 4)
    g = a * ap(t, mv - 0.4) * (1 - P(t, so, so + 0.4))
    y = 700
    txt(c, "At the end of each term", x, y, "s", 28, WHITE, g)
    wx = w * 0.85
    rect(c, x, y + 24, wx - 3, 58, TEAL, g, 6)
    rect(c, x + wx, y + 24, w - wx, 58, SOFT, g, 6)
    txt(c, "85% stays index-linked", x + wx / 2, y + 62, "s", 26, INK, g, 0.5)
    txt(c, "15%", x + wx + (w - wx) / 2, y + 62, "s", 26, INK, g, 0.5)
    wrap(
        c,
        (f"{usd(R['stay'])} starts the next term,", f"{usd(R['moved'])} moves to the fixed account."),
        x,
        y + 124,
        "r",
        26,
        SOFT,
        g,
    )
    g = a * ap(t, so + 0.4)
    txt(c, f"{min(360, int(s) + 9)}", 1824, 800, "b", 124, WHITE, g, 1)
    txt(c, "months calculated", 1824, 850, "r", 29, MUTED, g, 1)


def s_markets(c, t, a, t0):
    T = lambda w, d=0: at("markets", w, d)
    head(c, t, a, t0, "The results", "One contract, two markets")
    q = a * ap(t, t0 + 0.2)
    two = T("two markets")
    x = 1824
    for n, col, w_ in (("Interim value", TEAL, 8), ("Stock index", PINK, 4)):
        z = tw(n, "s", 28)
        x -= z
        txt(c, n, x, 172, "s", 28, WHITE, q)
        x -= 66
        line(c, x, 163, x + 50, 163, col, q, w_)
        x -= 44
    Y = lambda v: 884 - (v - 60) * 6.3
    cu, cl, la, ca, en = T("When the index climbs"), T("climbs too"), T("lags behind"), T("catches up"), T("at the end")
    fa, fl, th, bu, dw, co, fi = (
        T("When the index falls"),
        T("the value falls"),
        T("Then, as"),
        T("the buffer does"),
        T("ends twenty-five"),
        T("the contract only"),
        T("only fifteen"),
    )
    p1 = key(t, (cu, 0), (la, 42), (ca, 58), (en + 0.3, 72))
    p2 = key(t, (fa, 0), (th, 42), (bu + 0.6, 64), (dw + 0.1, 72))
    for i, (d, k, n, tt) in enumerate(((UP, p1, "The index climbs", cu), (DN, p2, "The index falls", fa))):
        x0 = 190 + i * 906
        X = lambda m: x0 + m * 8.2
        f = q * lerp(0.45, 1, ap(t, tt)) if i else q * lerp(0.45, 1, ap(t, two))
        txt(c, n, x0, 262, "s", 36, WHITE, f)
        for v in (60, 80, 100, 120, 140):
            line(c, X(0), Y(v), X(72), Y(v), LINE if v > 60 else MUTED, f, 1.5)
            txt(c, f"${v}k", X(0) - 14, Y(v) + 8, "r", 24, MUTED, f, 1)
        for y_ in range(0, 7, 2):
            txt(c, str(y_), X(y_ * 12), 918, "r", 24, MUTED, f, 0.5)
        txt(c, "years", X(72) + 20, 918, "r", 24, MUTED, f)
        if i:
            g = a * ap(t, bu)
            hatch(c, X(0), Y(100), X(72) - X(0), Y(90) - Y(100), TEAL, g * 0.9)
            txt(c, "10% buffer", X(71), Y(100) - 14, "s", 27, TEAL, g, 1)
        m = int(k)
        I = list(range(m + 1)) + ([k] if k > m else [])
        val = lambda s, u: s[int(u)] if u == int(u) else lerp(s[int(u)], s[int(u) + 1], u - int(u))
        circ(c, X(0), Y(100), 11, TEAL, a * ap(t, T("one contract")))
        if k > 0:
            A, B = [(X(j), Y(val(d["index"], j))) for j in I], [(X(j), Y(val(d["iv"], j) / 1e3)) for j in I]
            poly(c, A, PINK, f, 4)
            poly(c, B, TEAL, f, 8)
            circ(c, *A[-1], 9, PINK, f)
            circ(c, *B[-1], 11, TEAL, f)
    X = lambda m: 190 + m * 8.2
    g = a * ap(t, la) * (1 - P(t, fa, fa + 0.5))
    m = 42
    line(c, X(m), Y(UP["index"][m]) + 9, X(m), Y(UP["iv"][m] / 1e3) - 9, WHITE, g, 4)
    txt(c, f"{usd(1e3 * UP['index'][m] - UP['iv'][m])} behind", X(m) - 20, Y(UP["index"][m]) + 6, "s", 30, WHITE, g, 1)
    g = a * ap(t, en)
    txt(c, "+40%", X(72) + 24, Y(140) - 8, "b", 40, PINK, g)
    txt(c, "+40%", X(72) + 24, Y(140) + 36, "b", 40, TEAL, g)
    X = lambda m: 1096 + m * 8.2
    g = a * ap(t, dw)
    txt(c, "−25%", X(72) + 24, Y(75) + 26, "b", 40, PINK, g)
    g = a * ap(t, fi - 0.3)
    txt(c, "−15%", X(72) + 24, Y(85) + 4, "b", 40, TEAL, g)
    txt(
        c,
        "$100,000 paid in, 100% cap, 10% buffer. The index is set at years 0, 3 and 6 in the model’s scenario file; the months between are made up.",
        96,
        974,
        "r",
        23,
        MUTED,
        q,
    )


CF, PIF = D["cf"], D["pif"]


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    X0, BW = 200, 54
    X = lambda i: X0 + i * BW
    q = a * ap(t, t0 + 0.2)
    chn, pr, go, wd, de, su, pk, lv = (
        T("the chance"),
        T("One premium"),
        T("Then money"),
        T("withdrawals"),
        T("death benefits"),
        T("and surrenders"),
        T("peak at"),
        T("when leaving"),
    )
    e = io(P(t, T("weighted"), T("in force", 0.6)))
    I = lambda v: 372 - v * 130
    line(c, X0, 372, X(30), 372, MUTED, q, 2)
    txt(c, "100%", X0 - 14, 250, "r", 22, MUTED, q, 1)
    txt(c, "0%", X0 - 14, 380, "r", 22, MUTED, q, 1)
    L = [(X(i / 12), I(v)) for i, v in enumerate(PIF[:360])]
    n = max(1, int(e * 359)) + 1
    if e > 0:
        area(c, L[:n], [(x, 372) for x, _ in L[:n]], WHITE, q * 0.14)
        poly(c, L, WHITE, q, 5, e)
    txt(c, "Chance the contract is still in force", X(12), 262, "s", 28, WHITE, a * ap(t, T("weighted")))
    K, Z = 0.0205, 556
    f = a * ap(t, t0 + 0.3)
    line(c, X0, Z, X(30), Z, MUTED, f, 2)
    for v in (5000, 10000, 15000):
        line(c, X0, Z + v * K, X(30), Z + v * K, LINE, f, 1.2)
        txt(c, f"−${v:,}", X0 - 14, Z + v * K + 8, "r", 22, MUTED, f, 1)
    # the premium is far off this scale, so its bar is drawn broken and labelled
    g = a * ap(t, pr)
    h = 92 * out(P(t, pr, pr + 0.7))
    rect(c, X0 + 4, Z - h, BW - 8, h, AMBER, g, 4)
    if h > 60:
        for dy, col, w_ in ((0, (11, 26, 46), 13),):
            poly(
                c,
                [
                    (X0 - 6, Z - 34 + dy),
                    (X0 + 12, Z - 46 + dy),
                    (X0 + 27, Z - 34 + dy),
                    (X0 + 42, Z - 46 + dy),
                    (X0 + 60, Z - 34 + dy),
                ],
                col,
                g,
                w_,
            )
    txt(c, "$100,000 premium", X0 + BW + 12, Z - 58, "b", 34, AMBER, a * ap(t, pr + 0.3))
    txt(c, "bar cut short, not to scale", X0 + BW + 12, Z - 24, "r", 22, MUTED, a * ap(t, pr + 0.3))
    gr = lambda s, i: out(P(t, s + i * 0.022, s + i * 0.022 + 0.5))
    for i in range(30):
        x, w, y = X(i) + 5, BW - 10, Z
        for k, col, s in (
            ("claims_lapse", TEAL, su),
            ("withdrawals", MINT, wd),
            ("claims_death", BLUE, de),
            ("expenses", MUTED, go),
            ("claims_maturity", WHITE, pk),
        ):
            v = CF[k][i] * K * gr(s, i)
            if v > 0.4:
                rect(c, x, y + (1.5 if y > Z else 0), w, max(0.5, v - 1.5), col, a, 2)
                y += v
    x = X(8)
    for l, col, s in (
        ("Surrenders", TEAL, su),
        ("Withdrawals", MINT, wd),
        ("Death benefits", BLUE, de),
        ("Expenses", MUTED, go),
        ("Income starts at 90", WHITE, pk),
    ):
        e = a * ap(t, s)
        rect(c, x, 488, 22, 22, col, e, 5)
        txt(c, l, x + 32, 508, "s", 25, WHITE, e)
        x += tw(l, "s", 25) + 62
    e = a * ap(t, pk)
    for i in (5, 11, 17, 23, 29):
        tot = sum(CF[k][i] for k in ("claims_lapse", "withdrawals", "claims_death", "expenses", "claims_maturity"))
        y = Z + tot * K
        txt(c, "term ends", X(i) + BW / 2 if i < 29 else X(30), y + 29, "s", 23, AMBER, e, 0.5 if i < 29 else 1)
    f2 = a * ap(t, lv)
    txt(c, "no charge, full credit", X(6) + 14, Z + 15000 * K - 14, "r", 24, SOFT, f2)
    for y_ in (1, 6, 12, 18, 24, 30):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 944, "r", 23, MUTED, f, 0.5)
    txt(c, "contract year", X(30), 976, "r", 22, MUTED, f, 1)
    txt(
        c,
        "Projection[3]: index up 40% over the first term, then level. Expected amounts a year for one contract, undiscounted.",
        X0,
        976,
        "r",
        22,
        MUTED,
        f,
    )


def s_end(c, t, a, t0):
    v = ap(t, t0 + 0.2, 0.7)
    z = 250
    c.save()
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - z / 2, 110, z, z), 24, 24)
    c.clipRRect(r, True)
    c.drawImageRect(
        LOGO,
        skia.Rect.MakeXYWH(W / 2 - z / 2, 110, z, z),
        skia.SamplingOptions(skia.CubicResampler.Mitchell()),
        pt(WHITE, a * v),
    )
    c.restore()
    v = ap(t, t0 + 0.4, 0.7)
    txt(c, "lifelib", W / 2, 520 + 24 * (1 - v), "b", 150, WHITE, a * v, 0.5)
    v = ap(t, at("end", "You'll find"))
    txt(c, "Open-source actuarial models in Python", W / 2, 592, "r", 42, TEAL, a * v, 0.5)
    for i, (n, l, w_) in enumerate(
        (
            ("RILA_US_S", "the model", "the model"),
            ("product-spec.md", "its specification", "its specification"),
            ("sources.md", "its sources", "and its sources"),
        )
    ):
        v = ap(t, at("end", w_, -0.1))
        x = 420 + i * 370
        card(c, x, 664 + 16 * (1 - v), 340, 120, TEAL, a * v, 14, INK)
        txt(c, n, x + 170, 714 + 16 * (1 - v), "M", 28, WHITE, a * v, 0.5)
        txt(c, l, x + 170, 754 + 16 * (1 - v), "r", 25, MUTED, a * v, 0.5)
    v = ap(t, at("end", "in uslib"))
    txt(c, "uslib/products/registered_index_linked_annuity", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(), [("The product", "base", "out"), ("The model", "model", "repeat"), ("The results", "markets", "cash")]
)
