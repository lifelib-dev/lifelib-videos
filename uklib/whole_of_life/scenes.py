"""Whole of Life explainer, UK: the product, and the WOL_UK_S model of uklib."""

import math
from itertools import accumulate

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold=dict(forms=0.3, tipping=0.5, lapse=0.7, under=0.9), gap=dict(thousand=2.4))
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber the premiums, paid in or given back; blue the cover, and the claims paid
# in full; teal the policies in force; pink the lapses; purple the tipping point and the deaths after it; lime
# interest; red what goes wrong; grey expenses and commission.
D = film.data
A, U = D["plan"], D["under"]  # the over-50s plan on screen, model point 1, and the underwritten policy, model point 5
N, SA, PR, AGE, STOP, TIP = D["n"], D["sa"], D["premium"], D["age"], D["stop"], D["tip"]
COST = [e + k for e, k in zip(A["exp"], A["comm"])]
YR = dict(A["year"], cost=[e + k for e, k in zip(A["year"]["exp"], A["year"]["comm"])])
UY = dict(U["year"], cost=[e + k for e, k in zip(U["year"]["exp"], U["year"]["comm"])])


# ---------- helpers ----------
gbp = lambda v, d=0: f"{'−' if v < 0 else ''}£{abs(v):,.{d}f}"


def key(c, x, y, l, col, a, z=26):
    rect(c, x, y - 20, 22, 22, col, a, 5)
    txt(c, l, x + 33, y, "s", z, WHITE, a)


def span(c, x0, x1, y, col, a, w=3, up=10):
    """a dimension line, with a tick at each end"""
    line(c, x0, y, x1, y, col, a, w)
    line(c, x0, y - 10, x0, y + up, col, a, w)
    line(c, x1, y - 10, x1, y + up, col, a, w)


def dashbox(c, x, y, w, h, col, a, r=12, sw=3):
    if a > 0.004:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, [14, 11]))


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def person(c, x, y, h, col, a=1.0):
    """a person of height h, standing at (x, y)"""
    if a < 0.004:
        return
    w, r = h * 0.5, h * 0.165
    circ(c, x, y - h + r, r, col, a)
    p = skia.Path()
    top = y - h * 0.62
    p.moveTo(x - w / 2, y)
    p.lineTo(x - w / 2, top + w / 2)
    p.arcTo(skia.Rect.MakeXYWH(x - w / 2, top, w, w), 180, 180, False)
    p.lineTo(x + w / 2, y)
    p.close()
    c.drawPath(p, pt(col, a))


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    X = lambda g: 1040 + (g - 70) * 22.5
    q = a * ap(t, 0.3, 0.8)
    pays = T("it pays out", -0.4)
    e = io(P(t, 0.5, T("date:", 0.3)))
    txt(c, "Cover", X(70), 286, "s", 36, BLUE, q)
    f = a * ap(t, T("no end"))
    txt(c, "no end date", 1730, 286, "s", 36, WHITE, f, 1)
    arrow(c, 1746, 274, 1822, 274, WHITE, f, 4)
    for y, g, w, d in ((318, 76, "whenever", 0), (474, 86, "death", 0.05), (630, 95, "comes.", 0.1)):
        s = T(w, d)
        rect(c, X(70), y, (1960 - X(70)) * e, 112, BLUE, q * 0.17)
        k = io(P(t, pays, s + 0.1))
        rect(c, X(70), y, (X(g) - X(70)) * k, 112, mix(BLUE, INK, 0.42), a)
        txt(c, f"at {g}", X(g) - 22, y + 69, "s", 34, WHITE, a * P(k, 0.85, 1), 1)
        v = ap(t, s, 0.45)
        rect(c, X(g) + 20, y + 56 * (1 - v), 202, 112 * v, BLUE, a, 14)
        txt(c, "£5,000", X(g) + 121, y + 74, "b", 52, INK, a * P(v, 0.6, 1), 0.5)
        circ(c, X(g), y + 56, 15 * v, WHITE, a)
    line(c, X(70), 776, 1824, 776, MUTED, q, 2)
    for g in range(70, 101, 10):
        txt(c, str(g), X(g), 816, "r", 28, MUTED, q, 0.5)
    txt(c, "age", 1824, 816, "r", 28, MUTED, q, 1)
    v = ap(t, 0.3, 0.8)
    txt(c, "United Kingdom", 104, 250 + 20 * (1 - v), "s", 50, AMBER, a * v)
    for i, s in enumerate(("Whole", "of Life")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 444 + i * 196 + 30 * (1 - v), "b", 204, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 742 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uklib · WOL_UK_S", 104, 816 + 20 * (1 - v), "m", 32, MUTED, a * v)


ASK = ("Health", "Occupation", "Lifestyle", "Family history")


def s_forms(c, t, a, t0):
    T = lambda w, d=0: at("forms", w, d)
    head(c, t, a, t0, "What it is", "Two forms of whole of life")
    fst, ans, no, sec, none, acc = (
        T("The first is", 0.1),
        T("you answer"),
        T("the insurer may", -0.1),
        T("The second", 0.1),
        T("no health", -0.1),
        T("everyone is", -0.1),
    )
    old, more, two, seven, eight = (
        T("Its buyers", 0.2),
        T("so it costs", -0.1),
        T("in our two", -0.1),
        T("seventy-two", -0.1),
        T("against eight", 0.1),
    )
    f0 = [a * ap(t, t0 + 0.3 + i * 0.12) * lerp(0.35, 1, P(t, s - 0.2, s + 0.2)) for i, s in enumerate((fst, sec))]
    for i, (x, n, s, ages, who) in enumerate(
        (
            (96, "Underwritten", "your health decides", "18 to 83", "Our example: a man of 40"),
            (976, "The over-50s plan", "guaranteed acceptance", "50 to 80", "Our example: a woman of 70"),
        )
    ):
        f = f0[i]
        card(c, x, 222, 848, 472, mix(LINE, TEAL, P(t, (fst, sec)[i], (fst, sec)[i] + 0.3)), f, 20)
        txt(c, n, x + 36, 286, "b", 46, WHITE, f)
        txt(c, s, x + 812, 284, "r", 28, SOFT, f, 1)
        for j, l in enumerate(ASK):
            y = 322 + j * 62
            rect(c, x + 36, y, 410, 52, INK, f, 10)
            if i == 0:
                e = P(t, ans + 0.1 + j * 0.3, ans + 0.45 + j * 0.3)
                txt(c, l, x + 58, y + 36, "s", 28, mix(MUTED, WHITE, e), f)
                check(c, x + 412, y + 26, 11, TEAL, f, e, 5)
            else:
                e = ap(t, none + j * 0.09)
                txt(c, l, x + 58, y + 36, "s", 28, mix(SOFT, DIM, e), f)
                txt(c, "not asked", x + 428, y + 35, "r", 25, SOFT, f * e, 1)
        if i == 0:
            g = a * ap(t, ans + 1.6)
            h = P(t, no, no + 0.3)
            for y, l, col, k in ((352, "Accepted", TEAL, 1), (452, "Declined", RED, h)):
                rect(c, x + 494, y, 318, 78, mix(INK, col, 0.25 * k), g, 14)
                rect(c, x + 494, y, 318, 78, mix(LINE, col, k), g, 14, 3)
                txt(c, l, x + 694, y + 52, "b", 38, mix(MUTED, WHITE, k), g, 0.5)
            check(c, x + 540, 391, 15, TEAL, g, 1, 6)
            cross(c, x + 540, 491, 13, RED, a * h, h, 6)
        else:
            e = ap(t, acc, 0.45)
            g = a * e
            rect(c, x + 494, 352 + 30 * (1 - e), 318, 178, mix(INK, TEAL, 0.25), g, 14)
            rect(c, x + 494, 352 + 30 * (1 - e), 318, 178, TEAL, g, 14, 3)
            check(c, x + 653, 398 + 30 * (1 - e), 22, TEAL, g, P(t, acc + 0.2, acc + 0.6), 8)
            txt(c, "Everyone", x + 653, 462 + 30 * (1 - e), "b", 38, WHITE, g, 0.5)
            txt(c, "is accepted", x + 653, 506 + 30 * (1 - e), "b", 38, WHITE, g, 0.5)
        g = a * ap(t, old + i * 0.1)
        line(c, x + 36, 592, x + 812, 592, LINE, g, 2)
        txt(c, "Sold at ages", x + 36, 650, "r", 30, SOFT, g)
        txt(c, ages, x + 46 + tw("Sold at ages", "r", 30), 650, "b", 34, WHITE, g)
        txt(c, who, x + 812, 650, "s", 30, AMBER, g, 1)
    # a year's price
    f = a * ap(t, more)
    card(c, 96, 716, 1728, 226, LINE, f, 20)
    txt(c, "A year’s premium", 132, 812, "b", 40, WHITE, f)
    txt(c, "for each £1,000 of cover", 132, 858, "r", 30, SOFT, f)
    for y, l, v, s in (
        (748, "Woman of 70, over-50s plan", D["rate"]["plan"], seven),
        (842, "Man of 40, underwritten", D["rate"]["under"], eight),
    ):
        g = a * ap(t, two)
        txt(c, l, 924, y + 45, "s", 28, SOFT, g, 1)
        e = io(P(t, s, s + 0.8))
        rect(c, 950, y, 660, 68, INK, g, 8)
        rect(c, 950, y, v / 72 * 660 * e, 68, AMBER, a, 8)
        txt(c, gbp(v, 2), 972 + v / 72 * 660 * e, y + 50, "b", 46, AMBER, a * P(e, 0.5, 1))
    txt(
        c,
        "The averages in the FCA’s market study of January 2026 are close to this: £71.73 and £8.10.",
        96,
        980,
        "r",
        22,
        MUTED,
        a * ap(t, eight + 0.3),
    )


def s_plan(c, t, a, t0):
    T = lambda w, d=0: at("plan", w, d)
    head(c, t, a, t0, "How it works", "The over-50s plan")
    X = lambda m: 320 + 4 * m
    G = lambda g: X(12 * (g - 70))
    p0, die, pays, keep, stop, go = (
        T("She pays", -0.1),
        T("when she dies", -0.1),
        T("it pays", -0.1),
        T("Neither amount"),
        T("At ninety", 0.1),
        T("but the cover", -0.1),
    )
    q = a * ap(t, t0 + 0.2)
    # the woman
    person(c, 196, 690, 250, mix(SOFT, INK, 0.12), a * ap(t, t0 + 0.5, 0.6))
    f = a * ap(t, T("for a woman", -0.2), 0.6)
    txt(c, "Woman, 70", 196, 742, "b", 34, WHITE, f, 0.5)
    txt(c, "non-smoker", 196, 780, "r", 28, SOFT, f, 0.5)
    line(c, 320, 892, 1824, 892, MUTED, q, 2)
    for g in range(70, 101, 5):
        txt(c, str(g), G(g), 930, "r", 25, MUTED, q, 0.5)
    txt(c, "age", 290, 930, "r", 25, MUTED, q, 1)
    # the premiums
    f = a * ap(t, p0)
    txt(c, "She pays", 320, 676, "s", 34, SOFT, f)
    x = 320 + tw("She pays ", "s", 34) + 12
    txt(c, "£30 a month", x, 676, "b", 56, AMBER, f)
    k = 20 * io(P(t, p0 + 0.2, stop))
    for y in range(20):  # a block for each year, which fills month by month
        rect(c, X(12 * y), 724, 45 * clamp(k - y), 168, AMBER, a, 3)
    lk = a * ap(t, keep, 0.35)
    hot = math.sin(math.pi * P(t, keep, keep + 1.0))
    lock(c, x + tw("£30 a month", "b", 56) + 48, 660, 34 + 8 * hot, AMBER, lk)
    # the cover
    f = a * ap(t, die)
    e = io(P(t, die, pays + 0.9))
    txt(c, "When she dies, it pays", 320, 292, "s", 34, SOFT, f)
    x = 320 + tw("When she dies, it pays ", "s", 34) + 12
    txt(c, "£5,000", x, 292, "b", 56, BLUE, a * ap(t, pays))
    lock(c, x + tw("£5,000", "b", 56) + 48, 276, 34 + 8 * hot, BLUE, lk)
    rect(c, 320, 324, 1504 * e, 250, BLUE, f * 0.22)
    if e > 0.003:
        line(c, 320, 324, 320 + 1504 * e, 324, BLUE, f, 7)
    s = io(P(t, go, go + 1.0))
    if s > 0:
        rect(c, X(240), 324, (1824 - X(240)) * s, 250, BLUE, a * 0.25)
        arrow(c, 1736, 378, 1804, 378, WHITE, a * P(s, 0.9, 1), 5)
        txt(c, "for life", 1718, 391, "b", 42, WHITE, a * ap(t, T("for life", -0.1)), 1)
    for g, tt in ((76, die + 0.25), (85, go + 0.4), (96, go + 0.7)):
        z = ap(t, tt, 0.4)
        x = G(g)
        line(c, x, 324, x, 574, WHITE, a * z, 2.5, [7, 8])
        circ(c, x, 324, 12 * z, WHITE, a)
        txt(c, f"dies at {g}", x + 20, 500, "r", 29, SOFT, a * z)
        txt(c, "£5,000", x + 20, 546, "b", 40, WHITE, a * z)
    f = a * ap(t, stop)
    for y0, y1 in ((324, 574), (712, 892)):
        line(c, X(240), y0, X(240), y1, WHITE, f, 2.5, [7, 8])
    f = a * ap(t, T("her premiums"))
    txt(c, "No more premiums", X(240) + 36, 804, "b", 48, WHITE, f)
    txt(c, "£7,200 paid in all", X(240) + 36, 854, "r", 32, SOFT, f)


def s_first(c, t, a, t0):
    T = lambda w, d=0: at("first", w, d)
    head(c, t, a, t0, "How it works", "The first year is different")
    ill, so, sick, back, inj, full, one, aft = (
        T("accepting some", -0.1),
        T("So the first"),
        T("If she dies"),
        T("gives her"),
        T("If it is", -0.1),
        T("it pays in full", -0.1),
        T("from day one", -0.1),
        T("After that", 0.1),
    )
    u = P(t, so - 0.25, so + 0.1)
    f = a * (1 - u)
    if f > 0.004:  # the people who buy the plan
        for i in range(10):
            z = ap(t, t0 + 0.2 + i * 0.05)
            bad = i in (2, 7)
            e = io(P(t, ill + 0.1, ill + 0.6)) if bad else 0
            x = 240 + i * 160
            person(c, x, 690 + 24 * (1 - z), 290, mix(mix(SOFT, INK, 0.25), RED, e), f * z)
            check(c, x, 350, 20, TEAL, f, P(t, t0 + 0.7 + i * 0.05, t0 + 1.0 + i * 0.05), 8)
            if bad:
                txt(c, "already very ill", x, 744, "s", 32, RED, f * ap(t, T("already", -0.1)), 0.5)
        txt(c, "No health questions: everyone is accepted", W / 2, 286, "s", 38, TEAL, f * ap(t, t0 + 0.5), 0.5)
        g = f * ap(t, ill + 0.9)
        txt(c, "and the insurer doesn’t know which of them are ill", W / 2, 850, "r", 36, SOFT, g, 0.5)
        txt(c, "The number of people is an illustration.", 96, 978, "r", 22, MUTED, g)
    q = a * P(t, so + 0.1, so + 0.45)
    if q < 0.004:
        return
    X = lambda m: 360 + 89.5 * m
    k = 0.05
    for i, (b, n, ls) in enumerate(
        (
            (572, "Illness", ("or any cause", "but an accident")),
            (884, "Accident", ("death within 90", "days of an injury")),
        )
    ):
        g = q * lerp(0.4, 1, P(t, (sick, inj)[i], (sick, inj)[i] + 0.3))
        txt(c, n, 96, b - 168, "b", 44, WHITE, g)
        wrap(c, ls, 96, b - 126, "r", 27, SOFT, g)
        line(c, X(0), b, X(16), b, MUTED, q, 2)
    span(c, X(0), X(12) - 4, 262, WHITE, q, 3, 14)
    txt(c, "the first twelve months, called the moratorium", X(6), 242, "s", 29, WHITE, q, 0.5)
    for b in (572, 884):
        line(c, X(12), 262, X(12), 884, LINE, q * 0.6, 2, [7, 9]) if b == 572 else None
    for m in range(16):
        txt(c, str(m + 1), X(m + 0.5), 922, "r", 25, MUTED, q, 0.5)
    txt(c, "month", X(0) - 22, 922, "r", 25, MUTED, q, 1)
    # an illness: only the premiums come back, for a year
    g = q * ap(t, sick + 0.3)
    dashbox(c, X(0) + 2, 572 - SA * k, 12 * 89.5 - 6, SA * k - 2, BLUE, g * 0.55)
    for m in range(12):
        v = D["ben"]["NON_ACC"][m]
        e = out(P(t, back - 1.4 + m * 0.12, back - 0.9 + m * 0.12))
        h = max(3, v * k) * e
        rect(c, X(m) + 4, 572 - h, 81, h, AMBER, a * P(e, 0, 0.1), 2)
        txt(c, gbp(v), X(m + 0.5), 572 - h - 12, "s", 25, AMBER, a * P(e, 0.5, 1), 0.5)
    txt(c, "only the premiums back", X(6), 440, "b", 52, AMBER, a * ap(t, back), 0.5)
    # an accident: the cover from the first day
    e = io(P(t, full, full + 0.9))
    rect(c, X(0) + 2, 884 - SA * k, (12 * 89.5 - 6) * e, SA * k, BLUE, a * 0.92, 8)
    txt(c, "£5,000, from day one", X(6), 780, "b", 60, INK, a * ap(t, one), 0.5)
    for b in (572, 884):
        e = io(P(t, aft, aft + 0.7))
        rect(c, X(12) + 2, b - SA * k, (4 * 89.5 - 4) * e, SA * k, BLUE, a * 0.92, 8)
        txt(c, "£5,000", X(14), b - 104, "b", 60, INK, a * P(e, 0.6, 1), 0.5)
    txt(c, "from then on", X(14), 242, "s", 29, WHITE, a * ap(t, aft), 0.5)


def s_tipping(c, t, a, t0):
    T = lambda w, d=0: at("tipping", w, d)
    head(c, t, a, t0, "How it works", "The tipping point")
    more, this, bef, aft, sto, non = (
        T("she has paid in", -0.1),
        T("This is", -0.1),
        T("If she dies", -0.1),
        T("After it,", -0.1),
        T("And if she", -0.1),
        T("she gets nothing", -0.1),
    )
    X = lambda m: 236 + m * 2.56  # m in months, to age 100
    Y = lambda v: 890 - v * 0.0805
    q = a * ap(t, t0 + 0.2)
    for v in range(0, 8001, 2000):
        line(c, X(0), Y(v), X(360), Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, gbp(v), X(0) - 14, Y(v) + 8, "r", 23, MUTED, q, 1)
    for g in range(70, 101, 5):
        txt(c, str(g), X(12 * (g - 70)), 928, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X(360), 962, "r", 23, MUTED, q, 1)
    paid = lambda m: PR * min(m, STOP)
    M = month_at(t, [(T("the premiums", -0.2), 0), (more, TIP + 1), (aft - 0.2, TIP + 1), (aft + 1.3, 360)])
    tip = TIP + 1
    # before and after it
    f = a * ap(t, bef)
    area(c, [(X(12), Y(SA)), (X(tip), Y(SA))], [(X(12), Y(paid(12))), (X(tip), Y(paid(tip)))], BLUE, f * 0.24)
    if M > tip:
        up = [(X(tip), Y(SA))] + ([(X(STOP), Y(7200))] if M > STOP else []) + [(X(M), Y(paid(M)))]
        area(c, up, [(X(tip), Y(SA)), (X(M), Y(SA))], PURPLE, a * 0.3)
    txt(c, "gets more", X(58), Y(3900), "s", 30, WHITE, a * ap(t, bef + 0.5), 0.5)
    txt(c, "gets less", X(300), Y(5900), "s", 30, WHITE, a * ap(t, aft + 0.4), 0.5)
    # the two lines
    f = a * ap(t, t0 + 0.4)
    line(c, X(12), Y(360), X(12), Y(SA), BLUE, f * 0.8, 3, [6, 8])
    line(c, X(12), Y(SA), X(360), Y(SA), BLUE, f, 7)
    txt(c, "The plan pays £5,000", X(16), Y(SA) - 20, "s", 32, BLUE, f)
    pts = [(X(m), Y(paid(m))) for m in [k for k in (0, STOP) if k < M] + [M]]
    poly(c, pts, AMBER, a, 7)
    if 0 < M < 360:
        circ(c, *pts[-1], 11, AMBER, a)
    f = a * ap(t, T("add up", -0.1))
    txt(c, "She has paid in", X(66), Y(980), "s", 32, AMBER, f)
    txt(c, gbp(paid(int(M + 1e-6))), X(66) + tw("She has paid in ", "s", 32), Y(980), "b", 36, AMBER, f)
    f = a * ap(t, this)
    circ(c, X(tip), Y(SA), 21 + 5 * math.sin(t * 4) * (t < bef), PURPLE, f, 6)
    line(c, X(tip) - 8, Y(SA) - 24, X(tip) - 30, Y(6950), PURPLE, f, 3)
    txt(c, "Tipping point", X(tip) - 40, Y(7450), "b", 50, PURPLE, f, 1)
    txt(c, "after 13 years and 11 months", X(tip) - 40, Y(6950), "r", 32, WHITE, f, 1)
    # three endings
    for j, (n, m, col, s, got, l) in enumerate(
        (
            ("If she dies at 75", 60, BLUE, bef + 0.6, SA, "£3,200 more than she paid"),
            ("If she dies at 90", 240, PURPLE, aft + 0.2, SA, "£2,200 less than she paid"),
            ("If she stops paying at 80", 120, PINK, sto + 0.2, 0, "no cash-in value"),
        )
    ):
        f = a * ap(t, s)
        y = 226 + j * 244
        card(c, 1236, y, 588, 224, col, f, 20)
        txt(c, n, 1268, y + 52, "b", 36, WHITE, f)
        for r, (w_, v, cc, s_) in enumerate((("paid in", 30 * m, AMBER, s + 0.1), ("gets", got, BLUE, s + 0.5))):
            s_ = non + 0.2 if j == 2 and r else s_
            g = a * ap(t, s_)
            yy = y + 78 + r * 48
            txt(c, w_, 1356, yy + 27, "r", 27, SOFT, g, 1)
            z = 300 * v / 7200 * io(P(t, s_, s_ + 0.6))
            rect(c, 1372, yy, z, 36, cc, g, 6)
            txt(c, gbp(v), 1384 + z, yy + 29, "s", 31, cc if v else WHITE, g)
        txt(c, l, 1268, y + 203, "s", 29, mix(col, WHITE, 0.25), a * ap(t, (non + 0.9) if j == 2 else s + 0.8))
        v = paid(m)
        circ(c, X(m), Y(v), 13, WHITE, f)
        circ(c, X(m), Y(v), 8, col, f)
    txt(c, "In cash, before inflation", X(0), 966, "r", 23, MUTED, q)


CSVS = [
    ("model_point_table", "who is covered, and for how much"),
    ("mort_table", "the yearly chance of dying, by age"),
    ("lapse_table", "how many lapse, by policy year"),
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "WOL_UK_S")
    sp, da, pj, mo, both, own = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("Projection takes", -0.1),
        T("and projects"),
        T("Both forms", -0.1),
        T("but each has", -0.1),
    )
    dr, lr = T("death rates", -0.1), T("lapse rates", -0.1)
    pill(c, 480, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    pp = []
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.12, da + 0.55 + i * 0.12))
        y = 366 + i * 152
        card(c, 96, y, 440, 112, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 48, "m", 25, WHITE, f)
        txt(c, l, 120, y + 85, "r", 24, MUTED, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pp.append(([(538, y + 56), (584, y + 56), (636, 574)], t + i * 0.13, AMBER, g, 2, 0.6, 5))
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 636, 474, 250, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 761, 558, "b", 48, WHITE, f, 0.5)
    txt(c, "reads them once", 761, 612, "r", 24, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(886, 574), (952, 574)], t, AMBER, f * h, 2, 0.9, 6)
    card(c, 952, 474, 260, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1082, 558, "b", 44, WHITE, f, 0.5)
    txt(c, "[point_id]", 1082, 612, "m", 27, TEAL, f * h, 0.5)
    # the two forms: their sample policies, and their own rates
    groups = (
        (
            226,
            390,
            "The over-50s plan",
            (1, 2, 3, 4, 7),
            ("population rates × 120%", "8%, 6%, then 4% a year"),
            pj + 0.5,
        ),
        (640, 302, "Underwritten", (5, 6), ("assured-lives rates", "6%, 5%, 3%, then 2% a year"), both),
    )
    for part in ("line", "dots"):
        for y, h_, _, _, _, s in groups:
            ym = y + h_ / 2
            pipe(c, [(1212, 574), (1250, 574), (1250, ym), (1292, ym)], t, TEAL, a * ap(t, s), 3, 0.6, 6, part)
    for k, (y, h_, n, ids, (dd, ll), s) in enumerate(groups):
        f = a * ap(t, s)
        card(c, 1294, y, 530, h_, mix(LINE, TEAL, 0.9), f, 18)
        txt(c, n, 1324, y + 52, "b", 34, WHITE, f)
        for i, j in enumerate(ids):
            g = f * (1 if j == 1 else ap(t, both + 0.1 + i * 0.1))
            x = 1324 + i * 96
            me = j == 1
            rect(c, x, y + 76, 84, 50, mix(INK, TEAL, 0.3 if me else 0.08), g, 10)
            rect(c, x, y + 76, 84, 50, mix(LINE, TEAL, 1 if me else 0.4), g, 10, 2.5)
            txt(c, f"[{j}]", x + 42, y + 110, "M", 26, WHITE, g, 0.5)
        if k == 0:
            g = f * ap(t, mo - 0.1)
            m = 40 * io(P(t, mo, T("by month", 0.6)))
            for j in range(40):
                rect(c, 1324 + j * 11.8, y + 148, 8.4, 26, mix(LINE, TEAL, clamp(m - j)), g, 2.5)
            txt(c, "month by month, to age 120", 1324, y + 208, "r", 24, SOFT, g)
        for i, (w_, v, s_) in enumerate((("deaths", dd, dr), ("lapses", ll, lr))):
            g = a * ap(t, own) * lerp(0.45, 1, P(t, s_, s_ + 0.3))
            yy = y + h_ - 92 + i * 46
            circ(c, 1334, yy - 9, 8, (RED, PINK)[i], g)
            txt(c, w_, 1354, yy, "s", 27, WHITE, g)
            txt(c, v, 1794, yy, "r", 25, SOFT, g, 1)
    txt(
        c,
        "The rates are uklib’s own stand-ins: the UK insurance industry’s current tables are open to subscribers only.",
        96,
        980,
        "r",
        22,
        MUTED,
        a * ap(t, own + 0.4),
    )


M0 = D["first"] - 1  # the month worked through: t = 11, the last of the first year
STEP = [  # the step, in words, its value and decimals, its colour, and the words at which it lights up and shows a value
    ("premiums(11)", "£30 × 0.906013, the share still in force", A["prem"][M0], 2, AMBER, "The premium comes", None),
    ("expenses(11)", "£30 a year to run a plan", -A["exp"][M0], 2, MUTED, "Running costs", None),
    ("commissions(11)", "25% of the first year’s premiums", -A["comm"][M0], 2, MUTED, "commission", None),
    (
        'benefit_pp(11, "DEATH")',
        "what a death costs: 3% × 5,000 + 97% × 360",
        D["ben"]["DEATH"][M0],
        2,
        BLUE,
        "Then the deaths",
        "four hundred and",
    ),
    ("claims(11)", "0.001832 deaths × 499.20", -A["claim"][M0], 2, BLUE, "ninety-nine", None),
    ("pols_lapse(11)", "0.69% of the plans lapse this month", A["lapsed"][M0], 6, PINK, "Last come", None),
    ("pols_if(12)", "still in force, into the next month", A["pif"][M0 + 1], 6, TEAL, "they cost", None),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 11", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[5], -0.1) for s in STEP]
    on[4] += 0.4
    for i, (n, l, v, dp, col, _, shown) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        sweep = math.sin(math.pi * P(t, T("Every month", 0.4 + i * 0.22), T("Every month", 1.1 + i * 0.22)))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, max(h, sweep))
        y = 226 + i * 104
        card(c, 96, y, 1000, 92, mix(LINE, col, max(h, sweep)), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        s = f"{'−' if v < 0 else ''}{abs(v):,.{dp}f}"
        h = P(t, T(shown, -0.1), T(shown, 0.2)) if shown else h
        txt(c, s, 1070, y + 60, "b", 42, SOFT if col == MUTED else col, f * h, 1)
    # a hundred deaths: three in an accident, the rest not
    dth, acc, rest, avg, lap = (
        T("Then the deaths", -0.1),
        T("three in a hundred", -0.1),
        T("For the rest", -0.1),
        T("On average", -0.1),
        T("Last come", -0.1),
    )
    f = a * ap(t, dth)
    txt(c, "If a hundred of them die this month", 1164, 254, "s", 31, WHITE, f)
    for i in range(100):
        x, y = 1164 + i % 10 * 40, 282 + i // 10 * 40
        e = ap(t, dth + 0.1 + i * 0.006, 0.3)
        z = P(t, acc, acc + 0.4) if i < 3 else 0
        g = P(t, rest, rest + 0.4) if i >= 3 else 0
        rect(c, x, y, 33, 33, mix(mix(DIM, BLUE, z), AMBER, g), a * e * (1 if z or g else 0.75), 6)
    g = a * ap(t, acc + 0.3)
    txt(c, "3 accidents", 1604, 322, "b", 36, BLUE, g)
    txt(c, "£5,000 each", 1604, 364, "s", 30, WHITE, a * ap(t, T("which pay", -0.1)))
    g = a * ap(t, rest + 0.2)
    txt(c, "97 others", 1604, 482, "b", 36, AMBER, g)
    txt(c, "£360 each:", 1604, 524, "s", 30, WHITE, a * ap(t, T("three hundred and sixty", -0.1)))
    txt(c, "12 premiums", 1604, 562, "r", 27, SOFT, a * ap(t, T("three hundred and sixty", 0.2)))
    txt(c, "of £30", 1604, 598, "r", 27, SOFT, a * ap(t, T("three hundred and sixty", 0.2)))
    g = a * ap(t, avg)
    txt(c, "On average", 1164, 752, "s", 31, SOFT, g)
    txt(
        c, "£499.20", 1164 + tw("On average ", "s", 31) + 10, 752, "b", 54, BLUE, a * ap(t, T("four hundred and", -0.1))
    )
    f = a * ap(t, lap)
    txt(c, "Still in force", 1164, 850, "s", 30, TEAL, f)
    v = lerp(A["pif"][M0], A["pif"][M0 + 1], io(P(t, lap + 0.2, lap + 1.2)))
    rect(c, 1164, 872, 660, 30, INK, f, 15)
    rect(c, 1164, 872, 660 * v, 30, TEAL, f, 15)
    txt(c, f"{v:.1%}", 1824, 850, "b", 36, TEAL, f, 1)
    txt(c, "of the plans sold", 1164, 936, "r", 25, SOFT, f)
    txt(c, "In pounds, expected for one plan sold", 96, 978, "r", 22, MUTED, a * ap(t, on[0]))


def s_jump(c, t, a, t0):
    T = lambda w, d=0: at("jump", w, d)
    head(c, t, a, t0, "The model", "When the first year ends")
    txt(c, "Projection[1], t = 0 to 23", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.2)
    X = lambda m: 214 + m * 67
    Y = lambda v: 880 - v * 57
    nxt, pays, fr, to, x11 = (
        T("the first year"),
        T("every death pays", -0.1),
        T("ninety-one", -0.1),
        T("to ten", -0.1),
        T("That is eleven", -0.1),
    )
    for v in range(0, 11, 2):
        line(c, X(0) - 8, Y(v), X(24), Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, gbp(v), X(0) - 22, Y(v) + 8, "r", 23, MUTED, q, 1)
    acc = D["acc"]
    for m in range(24):
        s = t0 + 0.4 + m * 0.05 if m < 12 else pays + (m - 12) * 0.07
        e = io(P(t, s, s + 0.7))
        v = A["claim"][m]
        full = v if m >= 12 else A["dead"][m] * acc * SA
        rect(c, X(m), Y(full * e), 56, 880 - Y(full * e), BLUE, a, 4)
        if m < 12:
            rect(c, X(m), Y(v * e), 56, Y(full * e) - Y(v * e), AMBER, a, 4)
        hot = m in (11, 12) and t > fr
        txt(c, str(m), X(m) + 28, 916, "M" if hot else "m", 24, WHITE if hot else MUTED, q, 0.5)
    txt(c, "t", X(0) - 22, 916, "m", 24, MUTED, q, 1)
    for m0, l in ((0, "first policy year"), (12, "second")):
        g = q if m0 == 0 else a * ap(t, nxt)
        span(c, X(m0), X(m0 + 12) - 11, 944, SOFT, g, 2.5, 0)
        txt(c, l, X(m0 + 6) - 6, 976, "r", 25, SOFT, g, 0.5)
    # what one death costs
    f = a * ap(t, t0 + 0.6)
    txt(c, "Expected claims, for each plan sold", X(0), 250, "s", 32, WHITE, f)
    key(c, X(0), 306, "premiums given back", AMBER, f, 28)
    key(c, X(0), 354, "£5,000 paid", BLUE, f, 28)
    f = a * ap(t, pays)
    txt(c, "What a death costs", X(0), 470, "s", 30, SOFT, f)
    txt(c, "£499.20", X(0), 528, "b", 50, AMBER, f)
    x = X(0) + tw("£499.20", "b", 50) + 22
    arrow(c, x, 511, x + 76, 511, WHITE, f, 4, io(P(t, pays + 0.2, pays + 0.7)))
    txt(c, "£5,000", x + 100, 528, "b", 50, BLUE, a * ap(t, pays + 0.5))
    # the two months side by side
    f = a * ap(t, fr)
    txt(c, "91p", X(11) + 54, Y(A["claim"][11]) - 20, "b", 46, WHITE, f, 1)
    f = a * ap(t, to)
    txt(c, "£10.00", X(12), Y(A["claim"][12]) - 20, "b", 46, WHITE, f)
    f = a * ap(t, x11)
    e = io(P(t, x11, x11 + 0.6))
    xa = X(11) + 28
    arrow(c, xa, Y(A["claim"][11]) - 84, xa, Y(A["claim"][12]) + 24, WHITE, f, 6, e)
    txt(c, "× 11", xa - 34, 620, "b", 92, WHITE, f, 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    RH, Y0 = 78, 308
    s0, nin, ps, ls, on = (
        T("And so it goes", 0.1),
        T("At ninety"),
        T("the premiums", -0.1),
        T("so do the", -0.1),
        T("the cover runs", -0.2),
    )
    fin = T("a hundred and twenty", 0.6)
    park = STOP - 3
    run = N - 7.4
    s = lerp(0, park, io(P(t, s0, nin + 0.3)) ** 1.5) if t < on else lerp(park, run, io(P(t, on, fin)))
    last = min(N - 1, int(s) + 7)
    cols = [
        ("t", 166, WHITE, None),
        ("age", 252, SOFT, None),
        ("in force", 424, TEAL, A["pif"]),
        ("premiums", 592, AMBER, A["prem"]),
        ("claims", 734, BLUE, A["claim"]),
        ("costs", 866, MUTED, COST),
        ("lapses", 1046, PINK, A["lapsed"]),
        ("cash flow", 1232, WHITE, A["net"]),
    ]
    card(c, 96, 226, 1166, 710, LINE, q, 18)
    for n, x, col, _ in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1246, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1166, 630))
    hi, hl = (ap(t, w) * (1 - P(t, on, on + 0.4)) for w in (ps, ls))
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y0 + (i - s) * RH + 52
        if i % 2:
            rect(c, 104, y - 50, 1150, RH, (28, 44, 70), q * 0.5, 8)
        for n, x, col, L in cols:
            v = L[i] if L else None
            if n == "t":
                s_ = f"{i:,}"
            elif n == "age":
                s_ = str(AGE + i // 12)
            elif n in ("in force", "lapses"):
                s_ = f"{v:.6f}" if v else "0"
            else:
                s_ = f"{'−' if v < -0.005 else ''}{abs(v):,.2f}"
            h = (hi if n == "premiums" else hl if n == "lapses" else 0) if i >= STOP else 0
            txt(c, s_, x, y + 4, "M" if h > 0.5 else "m", 25, mix(col, WHITE, h), q, 1)
    yb = Y0 + (STOP - s) * RH + 1
    g = a * ap(t, nin + 0.3)
    if 296 < yb < 930:
        line(c, 104, yb, 1254, yb, WHITE, g, 3, [9, 9])
    for h, x0, x1 in ((hi, 452, 604), (hl, 884, 1058)):
        rect(c, x0, yb + 4, x1 - x0, 5 * RH, WHITE, a * h * 0.10, 8)
        rect(c, x0, yb + 4, x1 - x0, 5 * RH, WHITE, a * h, 8, 3)
    c.restore()
    X = lambda i: 1394 + i / N * 430
    F_ = lambda v: 850 - v * 400
    e = a * ap(t, t0 + 0.3)
    txt(c, f"{last + 1:,}", 1824, 330, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e, 1)
    line(c, X(0), 850, X(N), 850, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, X(0), F_(v), X(N), F_(v), LINE, e, 1.5)
        txt(c, f"{v:.0%}", X(0) - 12, F_(v) + 8, "r", 22, MUTED, e, 1)
    for v in range(70, 121, 10):
        txt(c, str(v), X((v - 70) * 12), 884, "r", 23, MUTED, e, 0.5)
    pts = [(X(i), F_(A["pif"][i])) for i in list(range(0, last, 4)) + [last]]
    area(c, pts, [(x, 850) for x, _ in pts], TEAL, e * 0.22)
    poly(c, pts, TEAL, e, 5)
    circ(c, *pts[-1], 9, TEAL, e)
    g = a * ap(t, ps)
    line(c, X(STOP), F_(0.72), X(STOP), 850, WHITE, g, 2.5, [7, 8])
    txt(c, "no more premiums", X(STOP) + 14, F_(0.72) + 24, "s", 25, WHITE, g)
    txt(c, "or lapses", X(STOP) + 14, F_(0.72) + 56, "s", 25, WHITE, a * ap(t, ls))
    txt(c, "age", X(N), 918, "r", 23, MUTED, e, 1)
    txt(c, "In force", X(90), F_(0.86), "s", 28, TEAL, e)


# A thousand plans, each with the month in which it leaves and how. The k-th death falls in the month in which the
# model's expected deaths pass k - 1/2, and so do the lapses, so that every count is the model's own, rounded.
def _fates():
    fates = []
    for w, L in (("dead", A["dead"]), ("lapse", A["lapsed"])):
        cum = list(accumulate(1000 * v for v in L))
        for k in range(round(cum[-1])):
            m = next(i for i, v in enumerate(cum) if v >= k + 0.5)
            fates.append((m, w if w == "lapse" else "first" if m < D["first"] else "before" if m < TIP else "after"))
    return fates


FATE = _fates()
SEAT = [int(v) for v in np.random.default_rng(8).permutation(1000)]  # where each of them starts
KIND = dict(  # the four endings: colour, first x and number of columns of the block, its label, and when it is named
    lapse=(PINK, 96, 22, "lapse", "and get nothing", "Four hundred and thirty"),
    first=(AMBER, 807, 2, "die in the first year", "most get the premiums back", "Twenty-three"),
    before=(
        BLUE,
        938,
        16,
        "die before the tipping point",
        "families get more than was paid in",
        "Three hundred and twenty",
    ),
    after=(PURPLE, 1475, 12, "die after it", "families get less", "two hundred and"),
)
COUNT = {k: sum(w == k for _, w in FATE) for k in KIND}
assert COUNT == dict(lapse=430, first=23, before=320, after=227)


def s_thousand(c, t, a, t0):
    """the lines `thousand` and `fates`"""
    T = lambda w, d=0: at("thousand", w, d)
    V = lambda w, d=0: at("fates", w, d)
    head(c, t, a, t0, "The results", "A thousand plans")
    go, end, sort = T("all sold", -0.3), V("Four hundred", -1.1), V("Four hundred", -0.5)
    mi = month_at(t, [(go, 0), (lerp(go, end, 0.45), 100), (end, 420)])
    so = P(t, sort, sort + 1.3)
    tt = {k: V(v[5], -0.1) for k, v in KIND.items()}
    now = max([s for s in tt.values() if s <= t], default=0)
    allin = P(t, V("than their families", 0.2), V("than their families", 0.7))
    x0, y0, p = 249, 384, 29
    n = dict.fromkeys(KIND, 0)
    left = 0
    for i, (m, w) in enumerate(FATE):
        k = n[w]
        n[w] += 1
        col, xb, _, _, _, _ = KIND[w]
        j = SEAT[i]
        e = ap(t, t0 + 0.15 + (j % 50 + j // 50) * 0.012, 0.35)
        u = clamp((mi - m) / (4 + mi / 30))
        left += mi <= m
        z = io(clamp(so * 1.5 - 0.5 * (j % 50) / 50))
        x = lerp(x0 + j % 50 * p, xb + 10 + k // 20 * p, z)
        y = lerp(y0 + j // 50 * p, y0 + k % 20 * p, z)
        hot = lerp(1 if tt[w] == now else 0.45 if tt[w] < now else 0.25, 1, allin) if so > 0 else 1
        hot = lerp(0.8, hot, P(t, sort + 0.6, sort + 1.1))
        bump = math.sin(math.pi * clamp(u)) * (1 - so)
        circ(c, x, y, 9.5 + 4 * bump, mix(TEAL, col, u), a * e * (1 if u <= 0 else hot))
    f = a * ap(t, t0 + 0.4) * (1 - P(t, sort, sort + 0.35))
    txt(c, f"{left:,}", 246, 322, "b", 84, TEAL, f)
    txt(c, "plans in force", 262 + tw(f"{left:,}", "b", 84), 322, "s", 34, SOFT, f)
    age = str(min(106, AGE + int(mi) // 12))
    txt(c, "Age", 1676 - tw(age, "b", 84) - 20, 318, "r", 36, MUTED, f, 1)
    txt(c, age, 1676, 322, "b", 84, WHITE, f, 1)
    for k, (col, xb, nc, l1, l2, _) in KIND.items():
        f = a * ap(t, tt[k])
        x, al = (xb + nc * p, 1) if k == "first" else (xb, 0)
        txt(c, str(COUNT[k]), x, 280, "b", 76, col, f, al)
        txt(c, l1, x, 318, "s", 28, WHITE, f, al)
        txt(c, l2, x, 351, "r", 25, SOFT, f, al)
    txt(
        c,
        "Projection[1]: the model’s expected lapses and deaths for a thousand plans, in whole numbers",
        96,
        978,
        "r",
        22,
        MUTED,
        a * ap(t, t0 + 0.5),
    )


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    NY, X0 = 36, 210
    BW, Z, K = 1614 / NY, 604, 0.93
    X = lambda i: X0 + i * BW
    aft, steady, shr, ten, turn, end = (
        T("After the first"),
        T("claims hold", -0.1),
        T("the premiums shrink", -0.1),
        T("For ten", -0.1),
        T("Then it turns", -0.1),
        T("And by", -0.1),
    )
    for v in (300, 200, 100, -100, -200):
        line(c, X0, Z - v * K, X(NY), Z - v * K, LINE, q, 1.2)
        txt(c, gbp(v), X0 - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    line(c, X0, Z, X(NY), Z, MUTED, q, 2)
    dim = lambda s0, s1: lerp(1, 0.32, P(t, s0, s0 + 0.3) * (1 - P(t, s1, s1 + 0.3)))
    ha, hb = dim(steady, shr), dim(shr, ten)
    for i in range(NY):
        s = t0 + 0.5 if i == 0 else aft + (i - 1) * 0.03
        g = lambda d: out(P(t, s + d, s + d + 0.5))
        x, w = X(i) + 3, BW - 6
        h = YR["prem"][i] * K * g(0)
        rect(c, x, Z - h, w, h, AMBER, a * ha, 3)
        v = YR["claim"][i] * K * g(0.3 if i == 0 else 0.1)
        rect(c, x, Z + 1, w, v, BLUE, a * hb, 3)
        rect(c, x, Z + v + 2, w, YR["cost"][i] * K * g(0.5 if i == 0 else 0.15), MUTED, a * min(ha, hb), 3)
    for l, col, x in (
        ("Premiums", AMBER, 946),
        ("Claims", BLUE, 1152),
        ("Costs, with commission", MUTED, 1318),
        ("Net", WHITE, 1738),
    ):
        (
            rect(c, x, 146, 22, 22, col, q, 5)
            if col != WHITE
            else line(c, x - 8, 157, x + 26, 157, WHITE, q * ap(t, ten), 5)
        )
        txt(c, l, x + 34, 167, "s", 27, WHITE, q * (ap(t, ten) if col == WHITE else 1))
    f = a * ap(t, steady + 0.4) * (1 - P(t, ten, ten + 0.3))
    span(c, X(1), X(15), Z + 174, BLUE, f, 4, 0)
    txt(c, "£115 to £130 a year", X(8), Z + 218, "s", 32, BLUE, f, 0.5)
    # ten years in, and then out
    e = io(P(t, ten, turn + 0.9))
    NL = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(NY)]
    poly(c, NL, INK, a * 0.8, 10, e)
    poly(c, NL, WHITE, a, 5, e)
    f = a * ap(t, ten)
    span(c, X0, X(10) - 5, 894, TEAL, f, 4, 0)
    txt(c, "ten years: more comes in", X(5), 882 + 50, "s", 28, TEAL, f, 0.5)
    f = a * ap(t, turn)
    span(c, X(10) + 5, X(NY), 894, RED, f, 4, 0)
    txt(c, "then more goes out", X(23), 882 + 50, "s", 28, RED, f, 0.5)
    line(c, X(10), 272, X(10), 894, WHITE, f, 2.5, [7, 9])
    # all of it together
    f = a * ap(t, end)
    card(c, 856, 224, 968, 208, LINE, f, 20)
    txt(c, "Over the whole life of a plan", 892, 276, "s", 30, WHITE, f)
    tot = [sum(YR[k]) for k in ("prem", "claim", "cost", "net")]
    for j, (l, v, col) in enumerate(
        (("premiums", tot[0], AMBER), ("claims", -tot[1], BLUE), ("costs", -tot[2], MUTED), ("net", tot[3], WHITE))
    ):
        x = 892 + j * 240
        g = a * ap(t, end + 0.2 + j * 0.25)
        txt(c, gbp(round(v)), x, 356, "b", 48, SOFT if col == MUTED else col, g)
        txt(c, l, x, 398, "r", 28, SOFT, g)
    for g_ in range(70, 106, 5):
        txt(c, str(g_), X(g_ - 70) + BW / 2, 984, "r", 23, MUTED, q, 0.5)
    txt(c, "age", X0 - 14, 984, "r", 23, MUTED, q, 1)
    txt(c, "Expected amounts a year, for each plan sold", X0, 240, "r", 25, SOFT, q)


def s_lapse(c, t, a, t0):
    T = lambda w, d=0: at("lapse", w, d)
    head(c, t, a, t0, "The results", "What if fewer plans lapse?")
    q = a * ap(t, t0 + 0.2)
    NM, X0, X1, Z, K = 432, 236, 1206, 556, 0.298
    X = lambda m: X0 + m / NM * (X1 - X0)
    Y = lambda v: Z - v * K
    each, soft, who, part, cost, none, nine = (
        T("each one", -0.1),
        T("One insurer", -0.1),
        T("Whoever", -0.1),
        T("keeps part", -0.1),
        T("that costs", -0.1),
        T("And if nobody", -0.1),
        T("it would be", -0.1),
    )
    for v in range(-1000, 1001, 500):
        line(c, X0, Y(v), X1, Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, gbp(v), X0 - 14, Y(v) + 8, "r", 23, MUTED, q, 1)
    for g in range(70, 107, 5):
        txt(c, str(g), X((g - 70) * 12), 902, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 34, 902, "r", 24, MUTED, q, 1)
    txt(c, "Running total of the cash flows, for each plan sold", X0, 944, "r", 26, SOFT, q)
    ends = {}
    for k, L, col, s, d in (
        ("none", D["none"], PINK, none, 1.9),
        ("keep", D["keep"], BLUE, cost - 0.4, 1.6),
        ("plan", A["net"], WHITE, t0 + 0.3, 1.6),
    ):
        run = [0] + list(accumulate(L[:NM]))
        e = io(P(t, s, s + d))
        pts = [(X(m), Y(run[m])) for m in range(0, NM + 1, 3)]
        poly(c, pts, INK, a * 0.8 * (e > 0), 12, e)
        end = poly(c, pts, col, a, 6, e)
        ends[k] = sum(L)
        if end:
            circ(c, *end, 10, col, a)
        f = a * P(e, 0.9, 1)
        txt(c, gbp(round(ends[k])), X1 - 6, Y(ends[k]) - 24, "b", 34, col, f, 1)
    # the three rules
    x, w = 1262, 562

    def rule(y, h, col, s, n, l, v, s_, more):
        f = a * ap(t, s)
        card(c, x, y, w, h, col, f, 20)
        txt(c, n, x + 30, y + 50, "b", 34, WHITE, f)
        wrap(c, l, x + 30, y + 88, "r", 26, SOFT, f)
        g = a * ap(t, s_)
        txt(c, gbp(round(v)), x + w - 28, y + 58, "b", 50, col, g, 1)
        if more:
            txt(c, f"costs £{more} more", x + w - 28, y + 96, "s", 26, WHITE, g, 1)

    rule(
        226,
        152,
        WHITE,
        t0 + 0.4,
        "As in the model",
        ("430 of 1,000 lapse,", "and get nothing"),
        ends["plan"],
        t0 + 1.9,
        0,
    )
    d1, d2 = (round(ends["plan"] - ends[k]) for k in ("keep", "none"))
    rule(396, 330, BLUE, soft, "A softer rule", ("once half the", "premiums are paid"), ends["keep"], cost + 0.5, d1)
    rule(
        744,
        200,
        PINK,
        none,
        "Nobody lapses",
        ("lapse rates at zero:", "a run made for this video,", "not one that uklib ships"),
        ends["none"],
        nine,
        d2,
    )
    f = a * ap(t, who)
    for j, (l, v, col, s_) in enumerate(
        (
            ("stops after 180 of 240 premiums", "75%", AMBER, who + 0.1),
            ("keeps £3,750 of the £5,000", "75%", BLUE, part),
        )
    ):
        g = a * ap(t, s_)
        y = 562 + j * 82
        txt(c, l, x + 30, y, "s", 26, WHITE, g)
        rect(c, x + 30, y + 14, w - 60, 28, INK, g, 7)
        rect(c, x + 30, y + 14, (w - 60) * 0.75 * io(P(t, s_, s_ + 0.7)), 28, col, g, 7)


def s_under(c, t, a, t0):
    T = lambda w, d=0: at("under", w, d)
    head(c, t, a, t0, "The results", "The underwritten policy")
    q = a * ap(t, t0 + 0.2)
    txt(c, "Projection[5]", 1824, 96, "m", 27, MUTED, q, 1)
    man, cov, nin, frt, twice, rest = (
        T("A man of"),
        T("for a hundred", -0.1),
        T("the premiums", -0.1),
        T("and the claims", -0.1),
        T("So the insurer", -0.1),
        T("and counts", -0.1),
    )
    f = a * ap(t, man)
    txt(c, "Man, 40: £101.25 a month", 1824, 142, "s", 29, WHITE, f, 1)
    txt(c, "for £150,000 of cover", 1824, 180, "s", 29, BLUE, a * ap(t, cov), 1)
    # the formulas that both forms share, and then the chart in their place
    f = a * (1 - P(t, man - 0.3, man))
    if f > 0.004:
        txt(c, "Projection[1] and Projection[5]", W / 2, 380, "M", 42, WHITE, f * ap(t, t0 + 0.4), 0.5)
        txt(c, "share every formula", W / 2, 436, "r", 36, SOFT, f * ap(t, t0 + 0.7), 0.5)
        for i, n in enumerate(("premiums(t)", "expenses(t)", "claims(t)", "pols_lapse(t)", "pols_if(t)")):
            g = f * ap(t, t0 + 1.0 + i * 0.15)
            card(c, 260 + i * 284, 496, 264, 80, TEAL, g, 12, INK)
            txt(c, n, 392 + i * 284, 545, "m", 27, TEAL, g, 0.5)
    q = a * ap(t, man - 0.1)
    X0, Z, K = 216, 628, 0.208
    X = lambda y: X0 + y * 1608 / 70
    Y = lambda v: Z - v * K
    for v in (500, 1000, 1500):
        line(c, X0, Y(v), X(70), Y(v), LINE, q, 1.2)
        txt(c, gbp(v), X0 - 14, Y(v) + 8, "r", 23, MUTED, q, 1)
    line(c, X0, Z, X(70), Z, MUTED, q, 2)
    txt(c, "£0", X0 - 14, Z + 8, "r", 23, MUTED, q, 1)
    for g in range(40, 111, 10):
        txt(c, str(g), X(g - 40), Z + 36, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 34, Z + 36, "r", 24, MUTED, q, 1)
    when = U["when"]
    for L, col, s, n, xl, yl, w_, m in (
        (UY["claim"], BLUE, cov + 0.4, "Claims a year", 56.6, 1480, "claim", frt),
        (UY["prem"], AMBER, man + 0.4, "Premiums a year", 2.2, 1290, "prem", nin),
    ):
        e = io(P(t, s, s + 1.4))
        pts = [(X(i + 0.5), Y(v)) for i, v in enumerate(L[:70])]
        k = max(2, int(e * 69) + 1)
        area(c, [(X0, pts[0][1])] + pts[:k], [(X0, Z), (pts[k - 1][0], Z)], col, a * 0.3 * P(e, 0, 0.1))
        poly(c, [(X0, pts[0][1])] + pts, col, a * P(e, 0, 0.02), 6, e)
        txt(c, n, X(xl), Y(yl), "s", 30, col, a * P(e, 0.6, 1))
        f = a * ap(t, m)  # where the average pound sits
        x = X(when[w_])
        line(c, x, 250 if w_ == "claim" else 330, x, Z, col, f, 3, [9, 8])
    f = a * ap(t, nin)
    yb = Z + 84
    for w_, m, col in (("prem", nin, AMBER), ("claim", frt, BLUE)):
        x = X(when[w_])
        f = a * ap(t, m)
        p = skia.Path()
        p.moveTo(x, Z + 50)
        p.lineTo(x - 15, Z + 76)
        p.lineTo(x + 15, Z + 76)
        p.close()
        c.drawPath(p, pt(col, f)) if f > 0.004 else None
        l = f"on average, after {int(when[w_])} years"
        txt(c, l, x, yb + 26, "s", 30, col, f, 0.5)
    # all of it together
    IN, OUT, CO = sum(U["prem"]), sum(U["claim"]), sum(UY["cost"])
    x0, k = 300, 1290 / (OUT + CO)
    f = a * ap(t, twice)
    for y, l in ((772, "Goes out"), (864, "Comes in")):
        txt(c, l, x0 - 24, y + 46, "b", 34, WHITE, f, 1)
    e = io(P(t, twice, twice + 1.0))
    rect(c, x0, 772, OUT * k * e, 66, BLUE, a, 8)
    rect(c, x0 + OUT * k * e + 3, 772, CO * k * e, 66, MUTED, a, 6)
    g = a * P(e, 0.7, 1)
    txt(c, "claims", x0 + 24, 815, "s", 30, INK, g)
    txt(c, gbp(round(OUT)), x0 + OUT * k * e - 20, 816, "b", 36, INK, g, 1)
    txt(c, gbp(round(OUT + CO)), x0 + (OUT + CO) * k * e + 22, 820, "b", 42, WHITE, g)
    txt(c, "costs", x0 + (OUT + CO / 2) * k + 3, 813, "s", 22, INK, a * P(e, 0.97, 1), 0.5)
    ti = T("what it takes", -0.1)
    e = io(P(t, ti, ti + 0.8))
    rect(c, x0, 864, IN * k * e, 66, AMBER, a, 8)
    txt(c, "premiums", x0 + 24, 907, "s", 30, INK, a * P(e, 0.5, 1))
    txt(c, gbp(round(IN)), x0 + IN * k * e - 20, 908, "b", 36, INK, a * P(e, 0.8, 1), 1)
    e = io(P(t, rest, rest + 0.9))
    hatch(c, x0 + IN * k + 4, 864, (OUT + CO - IN) * k * e, 66, LIME, a * 1.4)
    txt(c, "the rest: interest", x0 + (IN + (OUT + CO - IN) / 2) * k, 908, "b", 34, LIME, a * P(e, 0.7, 1), 0.5)
    txt(
        c,
        "Expected amounts, undiscounted. Interest of about 3.6% a year would close the gap: "
        "this video’s own calculation, as uklib does not discount.",
        96,
        976,
        "r",
        22,
        MUTED,
        a * ap(t, rest),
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
            ("WOL_UK_S", "the model", "the model"),
            ("product-spec.md", "its specification", "its specification"),
            ("sources.md", "its sources", "and its sources"),
        )
    ):
        v = ap(t, at("end", w_, -0.1))
        x = 420 + i * 370
        card(c, x, 664 + 16 * (1 - v), 340, 120, TEAL, a * v, 14, INK)
        txt(c, n, x + 170, 714 + 16 * (1 - v), "M", 28, WHITE, a * v, 0.5)
        txt(c, l, x + 170, 754 + 16 * (1 - v), "r", 25, MUTED, a * v, 0.5)
    v = ap(t, at("end", "in uklib"))
    txt(c, "uklib/products/whole_of_life", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "forms", "tipping"), ("The model", "model", "repeat"), ("The results", "thousand", "under")],
)
