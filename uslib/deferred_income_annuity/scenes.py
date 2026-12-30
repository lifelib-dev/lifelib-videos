"""Deferred Income Annuity explainer: the product, and the DIA_US_S model of uslib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold=dict(wait=0.7, move=0.4))
EN, at = film.EN, film.at


def cross(c, x, y, s, col, a=1.0, w=4):
    line(c, x - s, y - s, x + s, y + s, col, a, w)
    line(c, x - s, y + s, x + s, y - s, col, a, w)


def fly(c, p0, p1, p2, v, r, col, a):
    """a dot on its way from p0 to p2, along a curve pulled towards p1"""
    if 0 < v < 1:
        circ(
            c,
            *[(1 - v) ** 2 * i + 2 * v * (1 - v) * j + v * v * k for i, j, k in zip(p0, p1, p2)],
            r,
            col,
            a * min(1, 8 * v, 8 * (1 - v)),
        )


# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal income, blue money paid on death, red load and expenses, lime interest,
# purple the chance of being alive; pink is the contract that the first one is compared with.
D = film.data
S, NB, S3, MV = D["1"], D["4"], D["3"], D["13"]  # model points; one value per month
T0, CP = S["T"], S["cp"][-1]  # the income starts in month 240; premiums of 150,000
B1, B2, BT, PAY = S["price"]["0"]["slice"], S["price"]["60"]["slice"], S["B"][T0], S["inst"][T0]


def ease(t, keys):
    """a value that eases through (time, value) keys"""
    v = keys[0][1]
    for (t0, m0), (t1, m1) in zip(keys, keys[1:]):
        if t >= t0:
            v = lerp(m0, m1, io(P(t, t0, t1)))
    return v


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
LIGHT = mix(TEAL, WHITE, 0.5)  # the second slice of income


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    q = a * ap(t, 0.3, 0.8)
    Y = 790
    s0, s1 = T("turns savings"), T("for life")
    for i, s in enumerate(("Deferred", "Income", "Annuity")):
        v = ap(t, 0.4 + i * 0.1, 0.8)
        txt(c, s, 96, 350 + i * 156 + 30 * (1 - v), "b", 160, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 778 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uslib · DIA_US_S", 104, 852 + 20 * (1 - v), "m", 32, MUTED, a * v)
    line(c, 1010, Y, 1850, Y, MUTED, q, 3)
    bx, bw, bh = 1034, 120, 400
    g = out(P(t, 0.5, 1.3))
    d = io(P(t, s0, s1 + 0.6))
    rect(c, bx, Y - bh * g, bw, bh * g, AMBER, q * 0.22, 8)
    rect(c, bx, Y - bh * g * (1 - d), bw, bh * g * (1 - d), AMBER, q, 8)
    rect(c, bx, Y - bh * g, bw, bh * g, AMBER, q * 0.9, 8, 3)
    for i in range(9):
        x = 1424 + i * 48
        al = (1, 1, 1, 1, 1, 0.8, 0.55, 0.32, 0.14)[i]
        land = s0 + 0.7 + i * 0.13
        h = 190 * out(P(t, land, land + 0.6))
        rect(c, x, Y - h, 34, h, TEAL, q * al, 6)
        for k in range(3):
            fly(
                c,
                (bx + bw / 2, Y - bh),
                ((bx + x) / 2, 120),
                (x + 17, Y - 190),
                P(t, land - 1.0 + k * 0.12, land + k * 0.12),
                9,
                mix(AMBER, TEAL, P(t, land - 0.7, land)),
                q * al,
            )
    txt(c, "Pay now", bx + bw / 2, Y + 54, "s", 34, AMBER, a * ap(t, 0.9), 0.5)
    txt(c, "Income, for life", 1424, Y + 54, "s", 34, TEAL, a * ap(t, s1 - 0.3))
    e = a * ap(t, T("starting years"))
    line(c, 1172, Y - 60, 1406, Y - 60, SOFT, e, 3)
    line(c, 1172, Y - 72, 1172, Y - 48, SOFT, e, 3)
    line(c, 1406, Y - 72, 1406, Y - 48, SOFT, e, 3)
    txt(c, "years", 1289, Y - 78, "r", 32, SOFT, e, 0.5)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Income for later, bought today")
    q = a * ap(t, t0 + 0.2, 0.6)
    n = T("This one", -0.1)
    dim = 1 - 0.5 * P(t, n, n + 0.6)
    card(c, 96, 240, 790, 700, LINE, q, 20)
    txt(c, "Other deferred annuities", 136, 304, "s", 36, WHITE, q * dim)
    x, y, w, h = 331, 380, 320, 420
    lev = 90 + 230 * io(P(t, t0 + 0.4, n + 0.6))
    f = q * dim
    pipe(c, [(136, 420), (x + 60, 420), (x + 60, y + h - lev)], t, AMBER, f, 6, 0.5)
    tank(c, x, y, w, h, lev, t, f)
    txt(c, "Premiums", 136, 396, "r", 28, AMBER, f)
    for j in range(5):
        u = (t * 0.5 + j / 5) % 1
        circ(c, x + 110 + j * 40, y + h - 20 - u * (lev - 50), 7, LIME, f * math.sin(math.pi * u))
    txt(c, "Account", x + w / 2, y + h - 40, "b", 44, WHITE, f, 0.5)
    txt(c, "Premiums build up in an account", 136, 892, "r", 28, SOFT, f)
    x0, q = 1034, a * ap(t, n, 0.6)
    card(c, 994, 240, 830, 700, TEAL, q, 20)
    txt(c, "Deferred income annuity", x0, 304, "s", 36, WHITE, q)
    b = T("Each premium", -0.1)
    f = q * (1 - P(t, b, b + 0.5))
    c.drawPath(cup(1249, y, w, h), pt(MUTED, f, 4, False, [16, 14]))
    txt(c, "No account", 1409, y + h / 2 + 12, "b", 44, MUTED, f, 0.5)
    f = a * ap(t, b + 0.1)
    Y = 740
    d = io(P(t, b + 0.6, T("and that slice")))
    g = out(P(t, b + 0.1, b + 0.8))
    bw, bh = 110, 300
    rect(c, x0, Y - bh * g, bw, bh * g, AMBER, f * 0.22, 8)
    rect(c, x0, Y - bh * g * (1 - d), bw, bh * g * (1 - d), AMBER, f, 8)
    rect(c, x0, Y - bh * g, bw, bh * g, AMBER, f * 0.9, 8, 3)
    line(c, x0 - 10, Y, 1794, Y, MUTED, f, 2)
    for i in range(10):
        x = 1310 + i * 49
        al = (1, 1, 1, 1, 1, 1, 0.8, 0.55, 0.32, 0.14)[i]
        land = T("buys a slice", 0.5) + i * 0.1
        e = 170 * out(P(t, land, land + 0.5))
        rect(c, x, Y - e, 36, e, TEAL, f * al, 6)
        for k in range(2):
            fly(
                c,
                (x0 + bw / 2, Y - bh),
                ((x0 + x) / 2, 330),
                (x + 18, Y - 170),
                P(t, land - 0.9 + k * 0.14, land + k * 0.14),
                8,
                mix(AMBER, TEAL, P(t, land - 0.6, land)),
                f * al,
            )
    txt(c, "Premium", x0, Y + 46, "s", 30, AMBER, f)
    txt(c, "A slice of income, for life", 1310, Y + 46, "s", 30, TEAL, a * ap(t, T("a slice")))
    f = a * ap(t, T("guaranteed", -0.2))
    rect(c, x0, 836, 750, 72, TEAL, f * 0.14, 14)
    rect(c, x0, 836, 750, 72, TEAL, f, 14, 2.5)
    lock(c, x0 + 44, 878, 34, TEAL, f)
    txt(c, "Guaranteed from the day it is paid for", x0 + 84, 882, "s", 31, WHITE, f)


def person(c, x, y, h, col, a):
    """a small standing figure, (x, y) = between the feet, h = height"""
    if a < 0.004:
        return
    circ(c, x, y - h * 0.84, h * 0.16, col, a)
    r = h * 0.2
    b = skia.RRect()
    b.setRectRadii(
        skia.Rect.MakeLTRB(x - r, y - h * 0.64, x + r, y), [(r, r), (r, r), (h * 0.05, h * 0.05), (h * 0.05, h * 0.05)]
    )
    c.drawRRect(b, pt(col, a))


def s_slices(c, t, a, t0):
    T = lambda w, d=0: at("slices", w, d)
    head(c, t, a, t0, "How it works", "Income, bought in slices")
    q = a * ap(t, t0 + 0.2)
    Y, K = 880, 0.005
    X = lambda g: 196 + (g - 60) * 36.2
    line(c, 96, Y, 1824, Y, MUTED, q, 2)
    txt(c, "age", 1824, Y + 38, "r", 24, MUTED, q, 1)
    txt(c, "one bar = one year, all at the same scale", 196, Y + 78, "r", 23, MUTED, a * ap(t, T("and it buys thirty")))
    for g in range(60, 101, 5):
        txt(c, str(g), X(g) + 15, Y + 38, "r", 24, MUTED, q, 0.5)
    p1, b1, p2, b2, u = T("She pays"), T("and it buys thirty"), T("she adds"), T("and it buys another"), T("The slices")
    f = a * ap(t, T("who wants"))
    line(c, X(80) - 4, 300, X(80) - 4, Y, SOFT, f * 0.8, 3, [10, 10])
    txt(c, "Income starts at 80", X(80) + 14, 326, "s", 30, SOFT, f)
    e = f * (1 - P(t, b2 + 1.2, b2 + 2.2))
    poly(
        c,
        [(X(80) - 4, Y - BT * K - 5), (1822, Y - BT * K - 5)],
        TEAL,
        e * 0.8,
        3,
        P(t, T("who wants"), T("who wants", 1.0)),
        [10, 10],
    )
    txt(c, "an income for life", X(92), Y - BT * K / 2 + 12, "s", 34, TEAL, e * (1 - P(t, b1, b1 + 0.6)), 0.5)
    for g, v, tp, tb, l in ((60, 1e5, p1, b1, "$100,000"), (65, 5e4, p2, b2, "$50,000")):
        e = out(P(t, tp, tp + 0.7))
        d = io(P(t, tb - 0.2, tb + 1.4))
        h = v * K * e
        x = X(g)
        f = a * P(t, tp, tp + 0.2)
        rect(c, x, Y - h, 30, h, AMBER, f * 0.22, 5)
        rect(c, x, Y - h * (1 - d), 30, h * (1 - d), AMBER, f, 5)
        rect(c, x, Y - h, 30, h, AMBER, f * 0.9, 5, 2.5)
        txt(c, l, x - 4, Y - h - 18, "b", 36, AMBER, f)
        txt(c, f"at {g}", x + 40, Y - h + 26, "r", 26, SOFT, f)
    for i in range(25):
        x = X(80 + i)
        al = 1 - max(0, i - 17) / 9
        for bb, tb, col, g, h0 in ((B1, b1, TEAL, 60, 0), (B2, b2, LIGHT, 65, B1 * K)):
            land = tb + 0.55 + i * 0.05
            h = bb * K * out(P(t, land, land + 0.5))
            rect(c, x, Y - h0 - h, 30, max(0, h - (1 if h0 else 0)), col, a * al, 4)
            if i % 2 == 0:
                fly(
                    c,
                    (X(g) + 15, Y - (5e4 if g == 65 else 1e5) * K),
                    ((X(g) + x) / 2, 300 if g == 60 else 420),
                    (x + 15, Y - h0 - bb * K),
                    P(t, land - 0.8, land),
                    8,
                    mix(AMBER, col, P(t, land - 0.5, land)),
                    a * al,
                )
    g = ease(t, [(T("At sixty-five", -0.3), 60), (T("At sixty-five", 0.7), 65), (u - 0.2, 65), (u + 1.3, 80)])
    x = X(g) - 46
    person(c, x, Y - 2, 104, WHITE, a * ap(t, T("a woman")))
    txt(c, f"{int(g + .01)}", x, Y - 118, "b", 34, WHITE, a * ap(t, T("a woman")), 0.5)
    f = a * ap(t, b1 + 0.7)
    txt(c, f"{usd(B1)} a year", X(80) - 86, Y - B1 * K / 2 + 10, "s", 32, TEAL, f, 1)
    f = a * ap(t, b2 + 0.7)
    txt(c, f"+ {usd(B2)} a year", X(80) - 86, Y - B1 * K - B2 * K / 2 + 10, "s", 32, LIGHT, f, 1)
    f = a * ap(t, u)
    txt(c, f"{usd(BT)} a year", X(80) + 4, Y - BT * K - 24, "b", 42, WHITE, f)
    f = a * ap(t, T("almost thirty"))
    txt(c, usd(PAY, 2), 1824, 470, "b", 92, WHITE, f, 1)
    txt(c, "a month", 1824, 520, "r", 34, SOFT, f, 1)
    txt(c, "for as long as she lives", 1824, 566, "s", 34, TEAL, a * ap(t, T("for as long")), 1)


def s_wait(c, t, a, t0):
    T = lambda w, d=0: at("wait", w, d)
    head(c, t, a, t0, "How it works", "Before the income starts")
    q = a * ap(t, t0 + 0.2)
    Y, KD, KI = 880, 0.0022, 0.0028
    X = lambda g: 200 + (g - 60) * 54
    line(c, 194, Y, 1826, Y, MUTED, q, 2)
    txt(c, "age", 1824, Y + 72, "r", 23, MUTED, q, 1)
    for g in range(60, 91, 5):
        txt(c, str(g), X(g), Y + 38, "r", 24, MUTED, q, 0.5)
    m0, m1, m2 = T("And once"), T("by up to"), T("earlier")
    s = ease(t, [(m0, 80), (m1 - 0.1, 80), (m1 + 0.9, 75), (m2, 75), (EN["wait"] + 0.15, 85)])
    path = D["move"]["path"]
    j = min(9, int(s - 75))
    fac = lerp(path[j], path[j + 1], s - 75 - j)
    for i in range(60, 90):  # the income, one bar a year from the start date
        e = clamp(i + 1 - s) if i + 1 > s else 0
        h = BT * fac * KI * out(P(t, t0 + 0.3 + max(0, i - 80) * 0.04, t0 + 0.8 + max(0, i - 80) * 0.04))
        al = 1 - max(0, i - 83) / 8
        if e > 0:
            rect(c, X(i) + 4 + 46 * (1 - e), Y - h, 46 * e, h, TEAL, q * al, 5)
    f = q * (1 - P(t, m0, m0 + 0.4))
    txt(c, "Income", X(80) + 8, Y - BT * KI - 22, "s", 32, TEAL, f)
    line(c, X(s), 372, X(s), Y, SOFT, q, 3, [10, 10])
    lab = f"Income starts at {round(s)}"
    txt(c, lab, X(s) + 14 if s < 81 else X(s) - 14, 396, "s", 30, WHITE, q, 0 if s < 81 else 1)
    # locked in
    k = a * ap(t, T("the money is")) * (1 - P(t, T("If she dies", -0.4), T("If she dies", 0.1)))
    rect(c, X(60), 430, X(80) - X(60) - 6, Y - 430, INK, k * 0.5, 12)
    lock(c, X(70), 660, 150, SOFT, k)
    x = 96
    for w, l in (("There is no", "No cash value"), ("no withdrawals", "No withdrawals"), ("and no loans", "No loans")):
        f = a * ap(t, T(w))
        wd = tw(l, "s", 32) + 96
        rect(c, x, 244, wd, 64, INK, f, 32)
        rect(c, x, 244, wd, 64, RED, f, 32, 2.5)
        cross(c, x + 38, 276, 11, RED, f, 5)
        txt(c, l, x + 66, 287, "s", 32, WHITE, f)
        x += wd + 26
    # the death benefit: the premiums, back
    d0, d1 = T("If she dies", -0.1), T("without interest", 0.9)
    g = s if t >= m0 else ease(t, [(d0, 60), (d1, 80)])
    f = a * P(t, d0, d0 + 0.3)
    top = lambda v: Y - (1e5 if v < 65 else CP) * KD
    if g > 60:
        pts = [(X(60), top(60)), (X(min(g, 65)), top(60))] + ([(X(65), top(65)), (X(g), top(65))] if g > 65 else [])
        area(c, pts, [(p[0], Y) for p in pts], BLUE, f * 0.3)
        poly(c, pts, BLUE, f, 6)
        e = f * (1 - P(t, d1, d1 + 0.3))
        line(c, X(g), top(g), X(g), Y, WHITE, e, 3)
        circ(c, X(g), top(g), 11, WHITE, e)
    f2 = a * ap(t, T("her premiums are"))
    txt(c, "Paid back if she dies", X(60) + 16, top(65) - 74, "s", 32, BLUE, f2)
    txt(c, usd(1e5 if g < 65 else CP), X(60) + 16, top(65) - 22, "b", 46, WHITE, f2)
    txt(c, "her premiums, without interest", X(66), Y - 40, "r", 30, WHITE, a * ap(t, T("without interest")))
    # one change of date
    f = a * ap(t, m0)
    y = 340
    line(c, X(75), y, X(85), y, AMBER, f, 4)
    for v in (75, 80, 85):
        line(c, X(v), y - 12, X(v), y + 12, AMBER, f, 4)
    txt(c, "She can move the date once", X(80), y - 62, "s", 30, AMBER, f, 0.5)
    txt(c, "5 years earlier", X(75) - 14, y + 10, "r", 27, SOFT, a * ap(t, m1), 1)
    txt(c, "5 years later", X(85) + 16, y + 10, "r", 27, SOFT, a * ap(t, m2))
    f = a * ap(t, m1 + 0.3) * (1 - P(t, m2, m2 + 0.2))
    txt(c, "lower payments", X(s) + 12, Y - BT * fac * KI - 20, "s", 30, TEAL, f)
    f = a * ap(t, m2 + 0.5)
    txt(c, "higher payments", X(90), Y - BT * fac * KI - 24, "s", 30, TEAL, f, 1)


NPAY = next(k for k in range(1, 240) if S["cum"][T0 + k - 1] >= CP)  # 41 payments return the premiums


def s_payout(c, t, a, t0):
    T = lambda w, d=0: at("payout", w, d)
    head(c, t, a, t0, "How it works", "Once the income starts")
    q = a * ap(t, t0 + 0.2)
    x0, x1, y0, y1 = 210, 1190, 270, 880
    keep = T("And they keep")
    i = ease(
        t,
        [
            (T("From eighty", 0.1), 0),
            (T("If she dies"), 7),
            (T("In under three", -0.2), 24),
            (T("everything she paid", 0.2), NPAY),
            (keep, NPAY),
            (T("almost six", 0.2), 240),
        ],
    )
    k = int(i)
    z = io(P(t, keep, T("almost six", -0.1)))
    span, top = lerp(5, 20, z), lerp(2.3e5, 9.3e5, z)
    X = lambda m: x0 + m / (12 * span) * (x1 - x0)
    Y = lambda v: y1 - v / top * (y1 - y0)
    for v, l, al in (
        [(0, "$0", 1)]
        + [(v, f"${v // 1000}k", 1 - P(z, 0.1, 0.5)) for v in (50000, 100000, 200000)]
        + [(v, f"${v // 1000}k", P(z, 0.5, 0.9)) for v in (300000, 600000, 900000)]
    ):
        if Y(v) > y0 - 6:
            line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, q * al, 1.5 if v else 2)
            txt(c, l, x0 - 14, Y(v) + 8, "r", 23, MUTED, q * al, 1)
    for g in range(80, 101):
        al = 1 if g % 5 == 0 else 1 - P(z, 0.1, 0.4)
        if X((g - 80) * 12) <= x1 + 2:
            txt(c, str(g), X((g - 80) * 12), y1 + 36, "r", 24, MUTED, q * al, 0.5)
    txt(c, "age", x1, y1 + 70, "r", 23, MUTED, q, 1)
    cum = lambda n: S["cum"][T0 + n - 1] if n else 0.0
    line(c, x0, Y(CP), x1, Y(CP), AMBER, q, 4, [16, 12])
    txt(c, "Premiums paid: $150,000", x0 + 16, Y(CP) - 16, "s", 28, AMBER, q * (1 - P(z, 0, 0.15)))
    txt(c, "Premiums paid: $150,000", x1 - 12, Y(CP) - 16, "s", 28, AMBER, q * P(z, 0.8, 1), 1)
    st_ = [(X(0), Y(0))]
    for n in range(1, k + 1):
        st_ += [(X(n), Y(cum(n - 1))), (X(n), Y(cum(n)))]
    st_.append((X(i), Y(cum(k))))
    m = min(i, NPAY)
    r = a * ap(t, T("If she dies"))
    lo = [p for p in st_ if p[0] <= X(m) + 0.5] or st_[:1]
    area(c, [(x0, Y(CP)), (X(m), Y(CP))], [(x0, Y(0))] + [(p[0], max(p[1], Y(CP))) for p in lo], BLUE, r * 0.3)
    area(c, st_, [(p[0], y1) for p in st_], TEAL, q * 0.3)
    poly(c, st_, TEAL, q, 6)
    e = r * (1 - P(i, NPAY - 13, NPAY - 9))
    brace(c, X(i) + 14, Y(CP) + 6, Y(cum(k)) - 4, BLUE, e, 4)
    txt(c, "Refund", X(i) + 34, (Y(CP) + Y(cum(k))) / 2 + 10, "s", 32, BLUE, e)
    circ(c, *st_[-1], 10, TEAL, q)
    e = a * ap(t, T("everything she paid"))
    circ(c, X(NPAY), Y(CP), 15, WHITE, e, 5)
    txt(c, f"Paid back at {80 + NPAY // 12}", X(NPAY) + 26, Y(CP) + 44, "s", 30, WHITE, e)
    s = str(80 + k // 12)
    txt(c, "Age", 1824 - tw(s, "b", 72) - 20, 142, "r", 34, MUTED, q, 1)
    txt(c, s, 1824, 146, "b", 72, WHITE, q, 1)
    x, w = 1290, 534
    card(c, x, 270, w, 150, AMBER, q, 16)
    txt(c, "She paid", x + 30, 322, "s", 28, SOFT, q)
    txt(c, usd(CP), x + 30, 390, "b", 58, AMBER, q)
    card(c, x, 444, w, 206, TEAL, q, 16)
    txt(c, "She has received", x + 30, 496, "s", 28, SOFT, q)
    txt(c, usd(cum(k)), x + 30, 572, "b", 68, TEAL, q)
    txt(c, f"{k} payments of {usd(PAY, 2)}", x + 30, 620, "r", 26, SOFT, q)
    f = r * (1 - P(t, T("almost six", -0.5), T("almost six", -0.1)))
    card(c, x, 674, w, 206, BLUE, f, 16)
    txt(c, "Refund if she dies now", x + 30, 726, "s", 28, SOFT, f)
    txt(c, usd(S["rb"][T0 + k]), x + 30, 802, "b", 68, BLUE, f)
    txt(c, "premiums less payments, down to zero", x + 30, 850, "r", 26, SOFT, f)
    f = a * ap(t, T("almost six"))
    rect(c, x, 674, w, 206, TEAL, f * 0.16, 16)
    rect(c, x, 674, w, 206, TEAL, f, 16, 2.5)
    txt(c, f"{S['cum'][T0 + 239] / CP:.1f} ×", x + 30, 794, "b", 88, WHITE, f)
    txt(c, "what she paid, by 100", x + 30, 846, "r", 28, SOFT, f)


CSVS = [
    "model_point_table",
    "premium_schedule",
    "mort_table",
    "improvement_scale",
    "payout_factor_table",
    "rop_factor_table",
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "DIA_US_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 460, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.09, da + 0.55 + i * 0.09))
        y = 317 + i * 92
        card(c, 96, y, 380, 62, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 40, "m", 23, SOFT, f)
        pipe(
            c,
            [(478, y + 31), (560, y + 31), (640, 578)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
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
    txt(c, f"{len(D['mp'])} example contracts", 1180, 716, "r", 25, SOFT, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(
        (
            (1, "Cash refund", "the contract in this video"),
            (4, "No death benefit", "nothing paid on death before 80"),
            (8, "Joint", "two lives, 60 and 63"),
            (11, "QLAC", "bought with retirement savings"),
        )
    ):
        s = ap(t, pj + 0.6 + i * 0.25)
        f = a * s
        y = 240 + i * 176
        pipe(c, [(1330, 578), (1390, 578), (1390, y + 80), (1450, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1450, y, 374, 160, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1476, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1476, y + 76, "s", 24, TEAL, f)
        txt(c, l2, 1476, y + 105, "r", 22, SOFT, f)
        N = 24
        k = P(t, mo, mo + 2.0) * N
        for j in range(N):
            rect(c, 1476 + j * 13.6, y + 122, 9.5, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)


PR, LOAD = S["price"]["0"], D["load"]


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "The model", "Pricing a slice")
    q = a * ap(t, t0 + 0.2)
    f = a * ap(t, T("the model prices"))
    txt(c, "Projection[1], premium at t = 0", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "interest 4.75%, load 6%: the model’s own pricing basis", 1824, 138, "r", 26, SOFT, f, 1)
    st = [
        (
            "payout_factor()",
            "the value at 80 of $1 a year for life, with the refund",
            f"{PR['payout']:.6f}",
            TEAL,
            T("At eighty"),
        ),
        ("pricing_disc_factor(20)", "20 years of interest at 4.75%", f"{PR['disc']:.6f}", LIME, T("Discount that")),
        ("surv_to_income_start(0)", "the chance of living to 80", f"{PR['surv']:.6f}", PURPLE, T("and for the chance")),
        (
            "annuity_factor_def(0)",
            "the three together: the price today of $1 a year",
            f"{PR['a_def']:.6f}",
            WHITE,
            T("and the price"),
        ),
        ("expense_load", "for expenses and profit", f"{LOAD:.6f}", RED, T("Six cents")),
        (
            "rop_factor(0)",
            "for the premiums paid back on death before 80",
            f"{PR['rop']:.6f}",
            BLUE,
            T("and about sixteen"),
        ),
        ("purchase_rate(0)", "(1 − 0.06 − 0.157900) ÷ 2.430658", f"{PR['rate']:.6f}", TEAL, T("The rest")),
    ]
    on = [s[4] - 0.1 for s in st]
    for i, (n, l, v, col, _) in enumerate(st):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 940, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        txt(c, v, 1010, y + 60, "b", 42, col, f * h, 1)
    Y, H_, w = 800, 470, 110
    xa, xb = 1140, 1456
    k = H_ / PR["payout"]
    v0, v1, v2 = PR["payout"], PR["payout"] * PR["disc"], PR["a_def"]
    line(c, xa - 20, Y, xb - 50, Y, MUTED, q, 2)
    line(c, xb - 20, Y, 1824, Y, MUTED, q, 2)
    f = a * ap(t, on[0])
    txt(c, "Price of $1 a year", xa - 20, 262, "s", 30, WHITE, f)
    txt(c, "for life, from 80", xa - 20, 298, "r", 26, SOFT, f)
    e0, e1, e2 = out(P(t, on[0], on[0] + 0.9)), io(P(t, on[1], on[1] + 1.3)), io(P(t, on[2], on[2] + 1.3))
    cur = lerp(lerp(v0, v1, e1), v2, e2) if e2 else lerp(v0, v1, e1)
    hatch(c, xa, Y - v0 * k, w, (v0 - lerp(v0, v1, e1)) * k, LIME, a * e1)
    hatch(c, xa, Y - v1 * k, w, (v1 - lerp(v1, v2, e2)) * k, PURPLE, a * e2)
    rect(c, xa, Y - cur * k * e0, w, cur * k * e0, TEAL, a, 4)
    lx = xa + w + 18
    txt(c, "$8.60", lx, Y - v0 * k + 30, "b", 38, WHITE, a * ap(t, on[0] + 0.5))
    txt(c, "at 80", lx, Y - v0 * k + 62, "r", 25, SOFT, a * ap(t, on[0] + 0.5))
    txt(c, "interest", lx, Y - (v0 + v1) / 2 * k + 24, "s", 28, LIME, a * ap(t, on[1] + 0.3))
    txt(c, "not living", lx, Y - (v1 + v2) / 2 * k - 6, "s", 28, PURPLE, a * ap(t, on[2] + 0.3))
    txt(c, "to 80", lx, Y - (v1 + v2) / 2 * k + 26, "s", 28, PURPLE, a * ap(t, on[2] + 0.3))
    f = a * ap(t, on[3])
    txt(c, "$2.43", lx, Y - v2 * k + 72, "b", 46, WHITE, f)
    txt(c, "today, at 60", lx, Y - v2 * k + 106, "r", 25, SOFT, f)
    n = T("Now take", -0.1)
    f = a * ap(t, n)
    txt(c, "$1 of premium", xb - 20, 262, "s", 30, AMBER, f)
    e = out(P(t, n, n + 0.8))
    rect(c, xb, Y - H_ * e, w, H_ * e, AMBER, a, 4)
    y = Y - H_
    rest = 1 - LOAD - PR["rop"]
    for part, col, l1, l2, tt, ly in (
        (LOAD, RED, "6¢", "expenses and profit", on[4], 326),
        (PR["rop"], BLUE, "15.8¢", "death benefit", on[5], 402),
        (rest, TEAL, "78.2¢", "buys income", on[6], 616),
    ):
        e = P(t, tt, tt + 0.4)
        h = part * H_
        rect(c, xb, y + 1, w, h - 2, INK, a * e)
        rect(c, xb, y + 1, w, h - 2, col, a * e, 4)
        txt(c, l1, xb + w + 18, ly, "b", 34, col, a * e)
        txt(c, l2, xb + w + 18, ly + 30, "r", 25, SOFT, a * e)
        y += h
    r = T("thirty-two cents", -0.3)
    f = a * ap(t, r)
    rect(c, xa - 20, 838, 704, 104, TEAL, f * 0.16, 16)
    rect(c, xa - 20, 838, 704, 104, TEAL, f, 16, 2.5)
    txt(c, "78.2¢ ÷ $2.43  =", xa + 10, 901, "s", 30, SOFT, f)
    txt(c, "32.2¢ a year, for life", xa + 658, 903, "b", 39, WHITE, f, 1)


RNK = list(np.random.default_rng(60).permutation(1000))  # the order in which the 1,000 women of the picture die


def crowd(c, x, y, alive, col, a, dead=0, dcol=BLUE, flash=0.0, cols=50, p=10.4, r=7.7):
    """1,000 dots; `alive` of them lit, and the `dead` next to go marked in dcol"""
    if a < 0.004:
        return
    g = [[], [], []]
    for i, k in enumerate(RNK):
        g[0 if k < alive - dead * (flash > 0) else 1 if k < alive else 2].append(
            skia.Point(x + (i % cols) * p + p / 2, y + i // cols * p + p / 2)
        )
    for pts, cl, al, s in (
        (g[2], DIM, 0.35, r),
        (g[0], col, 1, r),
        (g[1], INK, flash, r + 20),
        (g[1], WHITE, flash, r + 16),
        (g[1], dcol, flash, r + 9),
    ):
        if pts:
            c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, pts, pt(cl, a * al, s, True))


MO = (60, 240)


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    q = a * ap(t, t0 + 0.2)
    l = S["l"]
    st = [
        ("lives_if(t, 1)", "the chance that she is alive", [f"{l[m]:.6f}" for m in MO], PURPLE, "First, the chance"),
        (
            "premiums(t)",
            "the premium × the chance that she is alive to pay it",
            [f"{S['prem'][m]:,.2f}" for m in MO],
            AMBER,
            "Then a premium",
        ),
        (
            "annual_income(t)",
            "the income bought so far, a year",
            [f"{S['B'][m]:,.2f}" for m in MO],
            TEAL,
            "priced and added",
        ),
        (
            "annuity_payments(t)",
            "one twelfth × the chance that she is alive at month end",
            [f"{S['inc'][m]:,.2f}" for m in MO],
            TEAL,
            "a payment goes",
        ),
        (
            "claims(t)",
            "premiums back, or the refund × the chance of dying",
            [f"{S['db'][m] + S['ref'][m]:,.2f}" for m in MO],
            BLUE,
            "If she dies",
        ),
        (
            "expenses(t)",
            "$50 a year, up 2.5% each year, × the chance of being alive",
            [f"{S['exp'][m]:,.2f}" for m in MO],
            RED,
            "Then come",
        ),
        (
            "lives_if(t + 1, 1)",
            "carried into the next month",
            [f"{l[m + 1]:.6f}" for m in MO],
            PURPLE,
            "And the chance",
        ),
    ]
    on = [T(s[4], -0.1) for s in st]
    h2 = [a * ap(t, T("when the second")), a * ap(t, T("and when the income"))]
    txt(c, "t = 60", 950, 246, "M", 30, WHITE, h2[0], 1)
    txt(c, "t = 240", 1180, 246, "M", 30, WHITE, h2[1], 1)
    for i, (n, d, v, col, _) in enumerate(st):
        s0 = T("runs in", 0.1) + i * 0.2
        w = P(t, s0, s0 + 0.15) * (1 - P(t, s0 + 0.4, s0 + 1.1))  # a glance down the list first
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, max(h, w))
        y = 264 + i * 100
        card(c, 96, y, 1110, 88, mix(LINE, col, max(h, w)), f, 14, mix(PANEL, col, 0.2 * max(act, w)))
        circ(c, 142, y + 44, 21, col, f * lerp(0.25, 1, max(h, w)))
        txt(c, str(i + 1), 142, y + 53, "s", 26, INK if max(h, w) > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 39, "M", 27, WHITE, f)
        txt(c, d, 186, y + 71, "r", 22, SOFT, f)
        for x, s in zip((950, 1180), v):
            z = float(s.replace(",", "")) == 0
            txt(c, "–" if z else s, x, y + 57, "b", 36, DIM if z else col, f * h, 1)
    on_ = lambda i, j=None: P(t, on[i], on[i] + 0.3) * (1 - P(t, on[j if j else i + 1] - 0.3, on[j if j else i + 1]))
    for k, m in enumerate(MO):
        y = 252 + k * 352
        f = h2[k]
        nxt = P(t, on[6], on[6] + 0.4)
        al, al2 = round(1000 * l[m]), round(1000 * l[m + 1])
        dead = al - al2
        n = al if nxt < 0.5 else al2
        txt(c, ("Age 65, second premium", "Age 80, income starts")[k], 1290, y, "s", 30, WHITE, f)
        txt(c, f"{n} of 1,000 alive", 1290, y + 35, "r", 27, PURPLE, f * P(t, on[0], on[0] + 0.3))
        lit = mix(DIM, PURPLE, P(t, on[0], on[0] + 0.4))
        lit = mix(lit, AMBER, on_(1, 3)) if k == 0 else mix(lit, TEAL, on_(3))
        crowd(c, 1290, y + 52, n, lit, f, 0 if nxt >= 0.5 else dead, BLUE, on_(4, 6) * (0.65 + 0.35 * math.sin(t * 9)))
        w = (
            [("each pays $50,000", AMBER, on_(1, 3)), (f"{dead} dies: $150,000 paid back", BLUE, on_(4, 6))]
            if k == 0
            else [
                (f"each is paid {usd(PAY, 2)}", TEAL, on_(3)),
                (f"{dead} die: $150,000 refunded for each", BLUE, on_(4, 6)),
            ]
        )
        for s, col, v in w:
            txt(c, s, 1290, y + 293, "s", 27, col, a * v)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    s0, s1 = T("Repeat that", 0.5), T("Only the chance", 0.8)
    N = S["n"]
    RH, Y = 78, 308
    s = ease(
        t,
        [
            (s0, 0),
            (T("There is no", -0.3), 57),
            (T("roll forward", -0.2), 61),
            (T("with no cash", -0.3), 237),
            (T("nothing to surrender", -0.2), 241),
            (s1 + 0.8, N - 8),
        ],
    )
    last = min(N - 1, int(s) + 7) if t > s0 else 0
    cols = [
        ("t", 176, WHITE),
        ("age", 246, SOFT),
        ("alive", 384, PURPLE),
        ("premiums", 560, AMBER),
        ("income", 710, TEAL),
        ("on death", 860, BLUE),
        ("expenses", 1002, RED),
        ("net", 1212, WHITE),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.4 + min(i, 8) * 0.1))
        key = i in (0, 60, 240)
        if i % 2 or key:
            rect(
                c,
                104,
                y - 50,
                1124,
                RH,
                mix(PANEL, TEAL, 0.28) if i == 240 else mix(PANEL, AMBER, 0.25) if key else (28, 44, 70),
                vis * (0.9 if key else 0.5),
                8,
            )
        db, nt = S["db"][i] + S["ref"][i], S["net"][i]
        for (n, x, col), v in zip(
            cols,
            (
                f"{i}",
                str(60 + i // 12),
                f"{S['l'][i]:.6f}",
                f"{S['prem'][i]:,.2f}",
                f"{S['inc'][i]:,.2f}",
                f"{db:,.2f}",
                f"{S['exp'][i]:.2f}",
                f"{'−' if nt < 0 else ''}{abs(nt):,.2f}",
            ),
        ):
            zero = v in ("0.00", "−0.00")
            txt(c, "–" if zero else v, x, y + 4, "M" if n == "net" else "m", 25, DIM if zero else col, vis, 1)
    c.restore()
    X = lambda i: 1370 + i / N * 454
    F_ = lambda v: 800 - v * 330
    e = a * ap(t, s0 - 0.3)
    txt(c, f"{last + 1:,}", 1824, 330, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e, 1)
    line(c, 1370, 800, 1824, 800, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1370, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"{v:.0%}", 1356, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in (60, 80, 100, 120):
        txt(c, str(g), X((g - 60) * 12), 834, "r", 23, MUTED, e, 0.5)
    L = [(X(i), F_(S["l"][i])) for i in list(range(0, last, 6)) + [last]]
    area(c, L, [(x, 800) for x, _ in L], PURPLE, e * 0.22)
    poly(c, L, PURPLE, e, 5)
    circ(c, *L[-1], 9, PURPLE, e)
    txt(c, "age", 1824, 868, "r", 23, MUTED, e, 1)
    txt(c, "Chance of being alive", 1370, 446, "s", 26, PURPLE, e)
    f = a * ap(t, T("no balance"))
    g = a * ap(t, T("no lapses"))
    x = 1370
    for i, (l_, f_) in enumerate((("No balance", f), ("No lapses", g))):
        wd = tw(l_, "s", 26) + 78
        rect(c, x, 886, wd, 50, INK, f_, 25)
        rect(c, x, 886, wd, 50, RED, f_, 25, 2.5)
        cross(c, x + 30, 911, 9, RED, f_, 4)
        txt(c, l_, x + 52, 920, "s", 26, WHITE, f_)
        x += wd + 18


def s_pair(c, t, a, t0):
    T = lambda w, d=0: at("pair", w, d)
    head(c, t, a, t0, "The results", "Two contracts, one difference")
    q = a * ap(t, t0 + 0.2)
    u1, u2, u3 = T("One pays"), T("The other"), T("and that buys")
    f1, f2 = a * ap(t, u1 - 0.1), a * ap(t, u2 - 0.1)
    w = pill(c, 1080, 60, "Projection[1]", TEAL, a * ap(t, T("two contracts")))
    pill(c, 1080 + w + 20, 60, "Projection[4]", PINK, a * ap(t, T("two contracts", 0.4)))
    txt(c, "Woman 60, $100,000 now and $50,000 at 65", 1080, 154, "r", 26, SOFT, a * ap(t, T("Same person")))
    x0, x1, y0, y1 = 210, 900, 300, 560
    X = lambda g: x0 + (g - 60) / 20 * (x1 - x0)
    Y = lambda v: y1 - v / 1.5e5 * (y1 - y0)
    txt(c, "Paid if she dies before 80", x0, 262, "s", 32, WHITE, q)
    for v in (0, 5e4, 1e5, 1.5e5):
        line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, f"${v / 1000:.0f}k" if v else "$0", x0 - 14, Y(v) + 8, "r", 22, MUTED, q, 1)
    for g in range(60, 81, 5):
        txt(c, str(g), X(g), y1 + 34, "r", 22, MUTED, q, 0.5)
    g = lerp(60, 80, io(P(t, u1, u1 + 2.2)))
    L = [(X(60), Y(1e5)), (X(min(g, 65)), Y(1e5))] + ([(X(65), Y(1.5e5)), (X(g), Y(1.5e5))] if g > 65 else [])
    if g > 60:
        area(c, L, [(p[0], y1) for p in L], TEAL, f1 * 0.25)
        poly(c, L, TEAL, f1, 6)
        txt(c, "her premiums, back", X(66), Y(1.5e5) + 60, "s", 30, TEAL, a * ap(t, T("premiums back")))
    g = lerp(60, 80, io(P(t, u2, u2 + 1.2)))
    if g > 60:
        line(c, X(60), Y(0) - 3, X(g), Y(0) - 3, PINK, f2, 7)
        txt(c, "nothing", X(66), Y(0) - 24, "s", 30, PINK, a * ap(t, T("pays nothing")))
    # where the first dollar of premium goes
    y = 690
    pm = T("same premiums", -0.2)
    txt(c, "The same premiums", x0, y - 24, "s", 32, WHITE, a * ap(t, pm) * (1 - P(t, u1 + 0.5, u1 + 0.8)))
    for k, (yy, tt) in enumerate(((y + 8, u1 + 0.7), (y + 114, u2 - 0.45))):
        x = x0
        g = a * (1 - P(t, tt, tt + 0.3))
        T0_ = pm + 0.15 + k * 0.25
        for v, l1, l2, d in ((2 / 3, "$100,000", "at 60", 0), (1 / 3, "$50,000", "at 65", 0.35)):
            wd = v * (x1 - x0)
            e = out(P(t, T0_ + d, T0_ + d + 0.5))
            rect(c, x, yy, (wd - 3) * e, 84, AMBER, g, 6)
            txt(c, l1, x + 16, yy + 38, "b", 30, INK, g * P(e, 0.6, 1))
            txt(c, l2, x + 16, yy + 68, "s", 24, INK, g * P(e, 0.6, 1))
            x += wd
    f = a * ap(t, u1 + 0.9)
    txt(c, "Where $1 of the first premium goes", x0, y - 24, "s", 32, WHITE, f)
    e = io(P(t, u2 + 0.5, u3 + 0.5))
    r = PR["rop"]
    for k, (yy, rr, f) in enumerate(((y + 8, r, f), (y + 114, r * (1 - e), f2))):
        x = x0
        W_ = x1 - x0
        for v, col, l in (
            (LOAD, RED, "6¢"),
            (rr, BLUE, f"{100 * r:.1f}¢ death benefit" if k == 0 else ""),
            (1 - LOAD - rr, (TEAL, PINK)[k], f"{100 * (1 - LOAD - rr):.1f}¢ buys income"),
        ):
            wd = v * W_
            rect(c, x, yy, wd - 3, 84, col, f, 6)
            if col == RED:
                txt(c, l, x + wd / 2 - 1, yy + 52, "b", 22, INK, f, 0.5)
            elif l:
                s = l.split(" ", 1)
                txt(c, s[0], x + (11 if col == BLUE else 16), yy + 38, "b", 30, INK, f)
                (
                    txt(c, s[1], x + 16, yy + 68, "s", 22 if col == BLUE and rr < 0.3 else 24, INK, f)
                    if col != BLUE
                    else txt(c, "on death", x + 11, yy + 68, "s", 21, INK, f)
                )
            x += wd
    x0, x1, y0, y1 = 1080, 1824, 300, 880
    X = lambda g: x0 + (g - 60) / 40 * (x1 - x0)
    Y = lambda v: y1 - v / 6e4 * (y1 - y0)
    txt(c, "Income a year", x0, 262, "s", 32, WHITE, q)
    for v in (0, 2e4, 4e4, 6e4):
        line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, f"${v / 1000:.0f}k" if v else "$0", x0 - 14, Y(v) + 8, "r", 22, MUTED, q, 1)
    for g in range(60, 101, 10):
        txt(c, str(g), X(g), y1 + 34, "r", 22, MUTED, q, 0.5)
    txt(c, "age", x1, y1 + 66, "r", 22, MUTED, q, 1)
    N1, N4 = BT, NB["B"][T0]
    for v, col, tt, f in ((N4, PINK, u3 - 0.2, a), (N1, TEAL, u1 + 1.2, a)):
        p = io(P(t, tt, tt + 1.4))
        L = [(X(60), Y(0)), (X(80), Y(0)), (X(80), Y(v)), (X(100), Y(v))]
        g = lerp(60, 100, p)
        pts = [(X(60), Y(0)), (X(min(g, 80)), Y(0))] + ([(X(80), Y(v)), (X(g), Y(v))] if g > 80 else [])
        if p > 0:
            area(c, pts, [(z[0], y1) for z in pts], col, f * (0.3 if col == TEAL else 0.14))
            poly(c, pts, col, f, 6)
    txt(c, usd(N1), X(80) + 18, Y(N1) + 52, "b", 44, TEAL, a * ap(t, u1 + 2.0))
    f = a * ap(t, u3 + 0.8)
    txt(c, usd(N4), X(80) + 18, Y(N4) - 20, "b", 44, PINK, f)
    f = a * ap(t, T("twenty-one"))
    s = f"+{100 * (N4 / N1 - 1):.0f}%"
    txt(c, s, X(80) - 40, Y((N1 + N4) / 2) + 26, "b", 84, WHITE, f, 1)
    brace(c, X(80) - 14, Y(N4), Y(N1), WHITE, f, 4)


def s_move(c, t, a, t0):
    T = lambda w, d=0: at("move", w, d)
    head(c, t, a, t0, "The results", "Or wait five more years")
    q = a * ap(t, t0 + 0.2)
    O, N = S3["B"][T0], MV["B"][300]
    mv = T("she moves")
    hi = T("eighty-five", 0.4)
    rp = T("The model")
    up = T("and every payment")
    be = T("If she lives")
    w = pill(c, 1080, 60, "Projection[3]: from 80", TEAL, q, 23)
    pill(c, 1080 + w + 16, 60, "Projection[13]: from 85", PINK, a * ap(t, mv), 23)
    txt(c, "rates computed from the mortality table", 1080, 142, "r", 25, SOFT, q)
    z = io(P(t, rp - 0.5, rp + 0.4))
    x0, x1, y0, y1 = 210, lerp(1824, 1180, z), 280, lerp(880, 540, z)
    X = lambda g: x0 + (g - 60) / 40 * (x1 - x0)
    Y = lambda v: y1 - v / 1e5 * (y1 - y0)
    txt(c, "Income a year", x0, 254, "s", 30, WHITE, q)
    for v in (0, 5e4, 1e5):
        line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, f"${v / 1000:.0f}k" if v else "$0", x0 - 14, Y(v) + 8, "r", 22, MUTED, q, 1)
    for g in range(60, 101, 10):
        txt(c, str(g), X(g), y1 + 34, "r", 22, MUTED, q, 0.5)
    txt(c, "age", x1, y1 + 66, "r", 22, MUTED, q * (1 - P(z, 0, 0.3)), 1)
    pts = [(X(80), Y(0)), (X(80), Y(O)), (X(100), Y(O))]
    area(c, pts, [(p[0], y1) for p in pts], TEAL, q * 0.25)
    poly(c, pts, TEAL, q, 6)
    s = lerp(80, 85, io(P(t, mv + 0.2, hi)))
    v = lerp(O, N, io(P(t, up - 0.2, up + 1.2)))
    f = a * P(t, mv, mv + 0.3)
    pts = [(X(s), Y(0)), (X(s), Y(v)), (X(100), Y(v))]
    area(c, pts, [(p[0], y1) for p in pts], PINK, f * 0.2)
    poly(c, pts, PINK, f, 6)
    f = a * ap(t, mv + 0.2) * (1 - z)
    arrow(c, X(80) + 12, Y(O) + 40, max(X(80) + 13, X(s) - 14), Y(O) + 40, WHITE, f * P(s, 80.6, 81.6), 4)
    f = a * ap(t, T("At seventy"))
    k = lerp(150, 142, z)
    person(c, X(70), Y(0) - 2, lerp(112, 80, z), WHITE, f)
    txt(c, "at 70 she moves the date", X(70), Y(0) - k, "s", 28, AMBER, f * (1 - P(z, 0, 0.2) + P(z, 0.97, 1)), 0.5)
    txt(c, usd(O), X(80) - 18, Y(O) + lerp(16, 34, z), "b", lerp(46, 32, z), TEAL, q, 1)
    txt(c, usd(v), X(85) - 16, Y(N) + 14, "b", 40, PINK, a * ap(t, up), 1)
    # total received
    x0, y0, y1 = 210, 660, 890
    top = 1.3e6
    Y2 = lambda v: y1 - v / top * (y1 - y0)
    f = a * ap(t, be - 0.4)
    txt(c, "Total received", x0, 634, "s", 30, WHITE, f)
    for v in (0, 4e5, 8e5, 1.2e6):
        line(c, x0, Y2(v), x1, Y2(v), LINE if v else MUTED, f, 1.5 if v else 2)
        txt(c, "$1.2M" if v > 1e6 else f"${v / 1000:.0f}k" if v else "$0", x0 - 14, Y2(v) + 8, "r", 22, MUTED, f, 1)
    for g in range(60, 101, 10):
        txt(c, str(g), X(g), y1 + 34, "r", 22, MUTED, f, 0.5)
    txt(c, "age", x1, y1 + 66, "r", 22, MUTED, f, 1)
    m = int(lerp(240, 480, io(P(t, be - 0.1, EN["move"] + 0.1))))
    for d, col in ((S3, TEAL), (MV, PINK)):
        L = [(X(60 + i / 12), Y2(d["cum"][i - 1] if i > 240 else 0)) for i in list(range(240, m, 6)) + [m]]
        poly(c, L, col, f, 5)
        circ(c, *L[-1], 8, col, f)
    b = next(i for i in range(301, 480) if MV["cum"][i] >= S3["cum"][i]) + 1
    e = a * P(m, b, b + 6)
    circ(c, X(60 + b / 12), Y2(S3["cum"][b - 1]), 15, WHITE, e, 5)
    txt(c, "ahead from 91 on", X(60 + b / 12) - 26, Y2(S3["cum"][b - 1]) - 16, "s", 29, WHITE, e, 1)
    # equal value at 70
    M = D["move"]
    x, w = 1270, 554
    f = a * ap(t, rp)
    card(c, x, 236, w, 452, LINE, f, 18)
    txt(c, "Same value at 70", x + 30, 290, "s", 32, WHITE, f)
    val = O * M["old"]
    for k, (l, inc, fc, col, tt) in enumerate(
        (("from 80", O, M["old"], TEAL, rp + 0.3), ("from 85", N, M["new"], PINK, rp + 1.0))
    ):
        yy = 332 + k * 112
        g = a * ap(t, tt)
        e = io(P(t, tt, tt + 0.9))
        rect(c, x + 30, yy, (w - 60) * e, 60, col, g, 8)
        txt(c, usd(inc * fc), x + 48, yy + 42, "b", 34, INK, g * P(e, 0.5, 0.9))
        txt(c, f"{usd(inc)} a year × {fc:.4f}", x + 30, yy + 90, "r", 25, SOFT, g)
        txt(c, l, x + w - 30, yy + 90, "s", 25, col, g, 1)
    g = a * ap(t, up)
    line(c, x + 30, 556, x + w - 30, 556, LINE, g, 2)
    txt(c, "adjust_income_factor()", x + 30, 596, "M", 25, WHITE, g)
    txt(c, "4.2022 ÷ 2.2356", x + 30, 634, "r", 25, SOFT, g)
    txt(c, f"{M['factor']:.4f}", x + w - 30, 624, "b", 46, PINK, g, 1)
    g = a * ap(t, T("eighty-eight"))
    rect(c, x, 712, w, 178, PINK, g * 0.14, 18)
    rect(c, x, 712, w, 178, PINK, g, 18, 2.5)
    txt(c, f"+{100 * (M['factor'] - 1):.0f}%", x + 28, 828, "b", 80, WHITE, g)
    txt(c, "on every payment,", x + 276, 776, "s", 27, SOFT, g)
    txt(c, "but five years", x + 276, 812, "s", 27, SOFT, g)
    txt(c, "without income", x + 276, 848, "s", 27, SOFT, g)


YR = {k: [sum(S[k][i * 12 : i * 12 + 12]) for i in range(60)] for k in ("prem", "inc", "db", "ref", "exp", "net")}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    X0, BW = 210, 26.9
    X = lambda i: X0 + i * BW
    q = a * ap(t, t0 + 0.2)
    e = io(P(t, T("weighted"), T("Out come", 0.3)))
    I = lambda v: 382 - v * 140
    line(c, X0, 382, X(60), 382, MUTED, q, 2)
    txt(c, "100%", X0 - 14, 250, "r", 22, MUTED, q, 1)
    txt(c, "0%", X0 - 14, 390, "r", 22, MUTED, q, 1)
    L = [(X(i), I(S["l"][i * 12])) for i in range(61)]
    n = max(1, int(e * 60)) + 1
    if e > 0:
        area(c, L[:n], [(x, 382) for x, _ in L[:n]], PURPLE, q * 0.2)
        poly(c, L, PURPLE, q, 5, e)
    txt(c, "Chance that she is alive", X(27), 262, "s", 28, PURPLE, a * ap(t, T("weighted")))
    K, Z = 0.0031, 790
    f = a * ap(t, t0 + 0.3)
    line(c, X0, Z, X(60), Z, MUTED, f, 2)
    for v in (1e5, 5e4, -2.5e4):
        line(c, X0, Z - v * K, X(60), Z - v * K, LINE, f, 1.2)
        txt(c, f"{'−' if v < 0 else ''}${abs(v) / 1000:.0f}k", X0 - 14, Z - v * K + 8, "r", 22, MUTED, f, 1)
    txt(c, "$0", X0 - 14, Z + 8, "r", 22, MUTED, f, 1)
    t1, t2, t3 = T("two premiums"), T("small death"), T("and then the income")
    g = lambda s, i, d=0.012: out(P(t, s + i * d, s + i * d + 0.5))
    for i in range(60):
        x = X(i) + 3
        w = BW - 6
        h = YR["prem"][i] * K * g(t1, i, 0.06)
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        y = Z
        for k, col, s, d in (
            ("db", BLUE, t2, 0.06),
            ("inc", TEAL, t3 - 0.24, 0.03),
            ("ref", mix(BLUE, WHITE, 0.4), t3 + 0.3, 0.012),
            ("exp", MUTED, t3 + 0.9, 0.012),
        ):
            v = YR[k][i] * K * g(s, i, d)
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - (1 if v > 3 else 0)), col, a, 2 if v > 4 else 0)
            y += v
    tot = lambda k: usd(sum(S[k]))
    LG = [
        ("Premiums", tot("prem"), AMBER, t1),
        ("Death benefits", tot("db"), BLUE, t2),
        ("Income", tot("inc"), TEAL, t3),
        ("Refunds", tot("ref"), mix(BLUE, WHITE, 0.4), t3 + 0.5),
        ("Expenses", tot("exp"), MUTED, t3 + 1.0),
    ]
    x = 1824 - sum(tw(l, "s", 27) + 36 for l, *_ in LG) - 46 * (len(LG) - 1)
    txt(c, "in total", x - 28, 469, "r", 24, MUTED, a * ap(t, t1), 1)
    for l, v, col, s in LG:
        e = a * ap(t, s)
        rect(c, x, 412, 24, 24, col, e, 5)
        txt(c, l, x + 36, 433, "s", 27, WHITE, e)
        txt(c, v, x + 36, 469, "r", 27, SOFT, e)
        x += tw(l, "s", 27) + 36 + 46
    for y_ in (1, 6, 10, 20, 30, 40, 50, 60):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 936, "r", 23, MUTED, f, 0.5)
    txt(c, "policy year", X(60), 968, "r", 22, MUTED, f, 1)
    txt(c, "Projection[1], expected amounts per year for one contract, undiscounted", X0, 968, "r", 22, MUTED, f)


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
            ("DIA_US_S", "the model", "the model"),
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
    txt(c, "uslib/products/deferred_income_annuity", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(), [("The product", "product", "payout"), ("The model", "model", "repeat"), ("The results", "pair", "cash")]
)
