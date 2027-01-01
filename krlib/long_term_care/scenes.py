"""Long-Term Care explainer: the product, and the LTC_KR_S model of krlib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold=dict(steps=1.0, fates=0.6, rules=0.8), gap=dict(thousand=2.6))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal policies in force, purple the lighter grades (3 to 5 and cognitive support),
# blue grade 1 or 2 and the lump sum, lime the monthly payments, red deaths and the reserve paid to the family, pink cancellations,
# grey the insurer's costs, and white the reserve while it is kept.
D = film.data
G = D["G"]  # model point 1: a man of 40, one value per policy month
N = D["n"]
won = lambda v, d=0: f"{'−' if v < 0 else ''}₩{abs(v):,.{d}f}"
num = lambda v, d=0: f"{'−' if v < 0 else ''}{abs(v):,.{d}f}"
PAPER = (231, 237, 245)


def person(c, x, y, s, col, a=1.0, sw=0):
    """a head and shoulders, s = shoulder width, (x, y) = middle of the figure"""
    if a < 0.004:
        return
    circ(c, x, y - 0.42 * s, 0.27 * s, col, a, sw)
    p = skia.Path()
    p.moveTo(x - 0.5 * s, y + 0.62 * s)
    p.lineTo(x - 0.5 * s, y + 0.4 * s)
    p.cubicTo(x - 0.5 * s, y - 0.2 * s, x + 0.5 * s, y - 0.2 * s, x + 0.5 * s, y + 0.4 * s)
    p.lineTo(x + 0.5 * s, y + 0.62 * s)
    p.close()
    c.drawPath(p, pt(col, a, sw))


def dashbox(c, x, y, w, h, col, a, r=14, sw=3):
    if a > 0.004:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, [14, 11]))


def coin(c, x, y, r, col, a, fill=INK):
    circ(c, x, y, r, fill, a)
    circ(c, x, y, r, col, a, max(2.5, r * 0.09))
    txt(c, "₩", x, y + r * 0.36, "b", round(r * 1.0), col, a, 0.5)


def house(c, x, y, s, col, a, w=5):
    """a house, s = its width, (x, y) = the middle of its base"""
    poly(
        c,
        [(x - 0.42 * s, y - 0.5 * s), (x - 0.42 * s, y), (x + 0.42 * s, y), (x + 0.42 * s, y - 0.5 * s)],
        col,
        a,
        w,
    )
    poly(c, [(x - 0.54 * s, y - 0.46 * s), (x, y - 0.92 * s), (x + 0.54 * s, y - 0.46 * s)], col, a, w)
    rect(c, x - 0.11 * s, y - 0.34 * s, 0.22 * s, 0.34 * s, col, a, 3)


def seal(c, x, y, r, a, e=1.0):
    """the committee's stamp, which comes down as e goes from 0 to 1"""
    if e <= 0:
        return
    k = 1 + 0.9 * (1 - out(e))
    circ(c, x, y, r * k, AMBER, a * clamp(e * 3), 0)
    circ(c, x, y, r * k * 0.8, PAPER, a * clamp(e * 3), max(2, r * 0.07))
    check(c, x, y, r * 0.42 * k, PAPER, a * clamp(e * 3), 1, r * 0.17)


def cert(c, x, y, k, big, a, e=1.0, col=(37, 99, 205)):
    """the paper that names the grade, k = its scale: 300 wide and 380 high at 1"""
    if a < 0.004:
        return
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    rect(c, 0, 0, 300, 380, PAPER, a, 18)
    txt(c, "Long-term care", 150, 50, "s", 27, (71, 85, 105), a, 0.5)
    line(c, 28, 72, 272, 72, MUTED, a * 0.7, 2)
    txt(c, "Grade", 150, 124, "b", 42, INK, a, 0.5)
    z = 170 if len(big) == 1 else 92
    txt(c, big, 150, 268 if len(big) == 1 else 232, "b", z, col, a, 0.5)
    for i in range(3):
        rect(c, 30, 300 + i * 20, (142, 150, 104)[i], 8, MUTED, a * 0.55, 4)
    seal(c, 236, 318, 38, a, e)
    c.restore()


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    pays = T("pays when", -0.1)
    v = ap(t, 0.35, 0.8)
    txt(c, "South Korea", 104, 316 + 26 * (1 - v), "s", 48, AMBER, a * v)
    for i, s in enumerate(("Long-Term Care", "Insurance")):
        v = ap(t, 0.45 + i * 0.1, 0.8)
        txt(c, s, 95, 462 + i * 146 + 30 * (1 - v), "b", 134, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 730 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "krlib · LTC_KR_S", 104, 808 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # the paper that names the grade, and the cash it releases: one large sum, and a payment every month
    q = a * ap(t, 0.3, 0.8)
    v = ap(t, 0.3, 0.9)
    cert(c, 1190, 226 + 40 * (1 - v), 1.06, "2", q, P(t, pays - 0.45, pays - 0.1))
    e = ap(t, pays + 0.1, 0.6)
    arrow(c, 1526, 420, 1590, 420, SOFT, a * ap(t, pays), 6, out(P(t, pays, pays + 0.35)))
    coin(c, 1716, 420, 104 * lerp(0.6, 1, e), BLUE, a * e)
    for i in range(12):
        s = T("can no longer", 0.1) + i * 0.13
        e = ap(t, s, 0.4)
        coin(c, 1234 + i % 6 * 108.4, 728 + i // 6 * 108 - 18 * (1 - e), 44, LIME, a * e)


# the public scale: the points a person is given, and the grade that goes with them
LINES = (45, 51, 60, 75, 95)
GRADES = [  # name, from, to, how much help
    ("Grade 1", 95, 110, "needs help with everything", BLUE),
    ("Grade 2", 75, 95, "needs a great deal of help", BLUE),
    ("Grade 3", 60, 75, "needs help in part", PURPLE),
    ("Grade 4", 51, 60, "needs some help", PURPLE),
    ("Grade 5", 45, 51, "dementia", PURPLE),
    ("Cognitive support", 30, 45, "mild dementia", PURPLE),
]
SX = lambda s: 96 + (s - 30) * 21.6


def s_grades(c, t, a, t0):
    T = lambda w, d=0: at("grades", w, d)
    head(c, t, a, t0, "What it is", "A public grade, and private cash")
    com, app, vis, sco, giv, one, five, mild, pub, home, nurs, prv, cash, only, has, two = (
        T("a public committee", -0.1),
        T("Applicants"),
        T("visited", -0.05),
        T("scored", -0.05),
        T("given a grade", -0.05),
        T("from one", -0.05),
        T("to five", -0.1),
        T("one more", -0.05),
        T("The public scheme", -0.1),
        T("at home", -0.1),
        T("in a nursing", -0.1),
        T("Private insurance", -0.1),
        T("adds cash", 0.05),
        T("one thing only", -0.05),
        T("has the"),
        T("grade one or two", -0.05),
    )
    # from an application to a grade
    boxes = (("applies", app), ("is visited", vis), ("is scored", sco), ("15 people decide", com), ("the grade", giv))
    for i, (l, s) in enumerate(boxes):
        x = 96 + i * 352
        f = a * lerp(0.28, 1, ap(t, s)) * ap(t, t0 + 0.2 + i * 0.05)
        on = P(t, s, s + 0.4)
        card(c, x, 226, 320, 196, mix(LINE, WHITE, 0.5 * on), f, 18, mix(INK, PANEL, on))
        if i:
            g = a * ap(t, max(s, boxes[i - 1][1]))
            for d in (-9, 9):
                line(c, x - 21, 324 + d, x - 11, 324, SOFT, g, 4)
        if i < 4:
            txt(c, l, x + 160, 402, "s", 27, WHITE, f, 0.5)
        if i == 0:
            person(c, x + 160, 300, 88, WHITE, f)
        elif i == 1:
            house(c, x + 124, 356, 104, WHITE, f)
            rect(c, x + 204, 276, 60, 80, WHITE, f, 8, 4)
            for j in range(3):
                check(c, x + 222, 296 + j * 21, 6, TEAL, f, P(t, s + 0.1 + j * 0.1, s + 0.3 + j * 0.1), 3.5)
                line(c, x + 236, 297 + j * 21, x + 252, 297 + j * 21, SOFT, f, 3)
        elif i == 2:
            v = 78 * out(P(t, s, s + 0.7))
            txt(c, f"{v:.0f}", x + 160, 330, "b", 92, WHITE, f, 0.5)
            txt(c, "points", x + 226, 330, "r", 25, SOFT, f)
        elif i == 3:
            for j in range(15):
                person(c, x + 76 + j % 5 * 42, 262 + j // 5 * 43, 31, WHITE, f * ap(t, s + 0.02 * j))
        else:
            e = ap(t, s + 0.1, 0.5)
            rect(c, x + 84, 240, 152, 168, PAPER, f * e, 12)
            txt(c, "Grade", x + 160, 280, "b", 30, INK, f * e, 0.5)
            txt(c, "2", x + 160, 366, "b", 92, (37, 99, 205), f * e, 0.5)
            seal(c, x + 214, 380, 24, f, P(t, s + 0.35, s + 0.65))
    # the scale
    hit = ap(t, two, 0.4)
    y0, h = 512, 92
    for i, (n, lo, hi, l, col) in enumerate(GRADES):
        s = one + i * (five - one) / 4 if i < 5 else mild
        e = ap(t, s, 0.45)
        x, w = SX(lo), SX(hi) - SX(lo) - 5
        big = i < 2
        k = col if big else mix(PURPLE, DIM, 0.35 * hit)
        rect(c, x, y0, w, h, DIM, a * ap(t, t0 + 0.5) * 0.45 * (1 - e), 12, 2)
        rect(c, x, y0, w, h, mix(INK, k, 0.42 + 0.58 * (hit if big else 0)), a * e, 12)
        rect(c, x, y0, w, h, k, a * e * (1 if big else 1 - 0.4 * hit), 12, 3)
        g = a * e * (1 if big else 1 - 0.35 * hit)
        on = hit if big else 0
        txt(c, n, x + w / 2, y0 + 43, "b", 30 if w > 140 else 28, mix(WHITE, INK, on), g, 0.5)
        txt(c, l, x + w / 2, y0 + 74, "s" if on > 0.5 else "r", 21, mix(SOFT, INK, on), g, 0.5)
    for s in LINES:
        txt(c, str(s), SX(s) - 2.5, y0 + h + 32, "s", 25, SOFT, a * ap(t, sco), 0.5)
    txt(c, "points", 96, y0 + h + 32, "r", 24, MUTED, a * ap(t, sco))
    f = a * ap(t, sco + 0.3)
    u = io(P(t, sco, sco + 0.9))
    x = SX(lerp(30, 78, u))
    p = skia.Path()
    p.moveTo(x - 13, y0 - 26)
    p.lineTo(x + 13, y0 - 26)
    p.lineTo(x, y0 - 6)
    p.close()
    if f > 0.004:
        c.drawPath(p, pt(WHITE, f))
    txt(c, "78", x, y0 - 36, "b", 30, WHITE, f, 0.5)
    # who pays for what
    f = a * ap(t, pub)
    dim = 1 - 0.45 * ap(t, only)
    txt(c, "The public scheme pays for most of the care", 96, 698, "b", 32, WHITE, f * dim)
    for x0, x1, y, l, s in (
        (30, 45, 716, "Day care", home + 0.25),
        (45, 110, 716, "Care at home", home),
        (75, 110, 782, "Nursing home", nurs),
    ):
        e = ap(t, s, 0.5)
        x, w = SX(x0), SX(x1) - SX(x0) - 5
        rect(c, x, y, w * e, 56, mix(INK, SOFT, 0.3), a * dim, 10)
        rect(c, x, y, w * e, 56, SOFT, a * dim * e, 10, 2.5)
        txt(c, l, x + w / 2, y + 38, "s", 29, WHITE, a * e * dim, 0.5)
    txt(
        c, "Grades 3 to 5 can enter a nursing home in some cases.", 96, 816, "r", 22, MUTED, a * ap(t, nurs + 0.3) * dim
    )
    f = a * ap(t, prv)
    txt(c, "Private insurance adds cash", 96, 906, "b", 32, WHITE, f)
    g = a * ap(t, only)
    txt(c, "One thing counts: has the committee given grade 1 or 2?", 96, 948, "r", 28, SOFT, g)
    txt(
        c,
        "Some policies pay from a lighter grade on. This video follows one that pays at grades 1 and 2.",
        96,
        988,
        "r",
        22,
        MUTED,
        g,
    )
    e = ap(t, cash, 0.5)
    x, w = SX(75), SX(110) - SX(75) - 5
    rect(c, x, 872, w * e, 88, mix(INK, BLUE, lerp(0.45, 1, hit)), a, 12)
    rect(c, x, 872, w * e, 88, BLUE, a * e, 12, 3)
    col = mix(WHITE, INK, hit)
    coin(c, x + w / 2 - 88, 916, 27, col, a * e, mix(INK, BLUE, lerp(0.45, 1, hit)))
    txt(c, "Cash", x + w / 2 - 44, 932, "b", 46, col, a * e)


def s_pays(c, t, a, t0):
    T = lambda w, d=0: at("pays", w, d)
    head(c, t, a, t0, "How it works", "If grade 1 or 2 is given")
    txt(c, "Example policy: man, 40", 1824, 142, "r", 32, SOFT, a * ap(t, T("a man of")), 1)
    ever, ten, once, stop, mon, hi, lo, sure, each, alive, more, up = (
        T("If he is ever", 0.2),
        T("he gets ten", 0.1),
        T("once,", -0.05),
        T("his premiums", -0.05),
        T("Monthly payments", -0.1),
        T("five hundred", -0.05),
        T("three hundred", -0.05),
        T("The first twelve", -0.05),
        T("each anniversary", -0.05),
        T("is he still", -0.05),
        T("twelve more"),
        T("for up to ten", -0.05),
    )
    f = a * ap(t, t0 + 0.3) * (1 - P(t, ever - 0.3, ever + 0.05))
    person(c, 234, 396, 190, WHITE, f)
    txt(c, "Man, 40", 234, 576, "b", 38, WHITE, f, 0.5)
    cert(c, 96, 232 + 24 * (1 - ap(t, ever)), 0.92, "1 or 2", a * ap(t, ever), P(t, ever + 0.5, ever + 0.85))
    arrow(c, 384, 406, 426, 406, SOFT, a * ap(t, ten), 5, P(t, ten, ten + 0.2))
    lst = ((BLUE, ten, 420), (AMBER, stop, 420), (LIME, mon, 526))
    x = 438
    for i, (col, s, w) in enumerate(lst):
        f = a * ap(t, s)
        card(c, x, 232, w, 350, col, f, 20, mix(INK, col, 0.07))
        if i == 0:
            e = ap(t, s, 0.5)
            coin(c, x + w / 2, 350, 74 * lerp(0.7, 1, e), BLUE, f)
            txt(c, won(D["lump"]), x + w / 2, 496, "b", 54, WHITE, f, 0.5)
            txt(c, "once", x + w / 2, 546, "s", 34, BLUE, a * ap(t, once), 0.5)
        elif i == 1:
            cut = P(t, s + 0.25, s + 0.7)
            for j in range(10):
                x1 = x + 40 + j * 35
                if j < 5:
                    rect(c, x1, 306, 26, 88, AMBER, f, 5)
                else:
                    rect(c, x1, 306, 26, 88, AMBER, f * (1 - cut), 5)
                    dashbox(c, x1 + 1, 307, 24, 86, DIM, f * cut, 5, 2.5)
            line(c, x + 210.5, 284, x + 210.5, lerp(284, 416, out(cut)), WHITE, f * clamp(cut * 3), 5)
            txt(c, "Premiums stop", x + w / 2, 496, "b", 50, WHITE, f, 0.5)
            txt(c, "for good", x + w / 2, 546, "s", 34, AMBER, a * ap(t, s + 0.5), 0.5)
        else:
            txt(c, "Every month", x + w / 2, 292, "s", 34, LIME, f, 0.5)
            for k, (l, v, s1) in enumerate((("Grade 1", D["high"], hi), ("Grade 2", D["low"], lo))):
                g = a * ap(t, s1)
                y = 322 + k * 122
                rect(c, x + 30, y, w - 60, 106, mix(INK, LIME, 0.14), g, 14)
                txt(c, l, x + 56, y + 65, "s", 33, SOFT, g)
                txt(c, won(v), x + w - 56, y + 71, "b", 54, WHITE, g, 1)
        x += w + 10
    # ten years of payments, and the question that each anniversary asks
    q = a * ap(t, mon)
    X0, BW, GAP_, Y = 96, 158, 16.4, 716
    txt(c, "Up to ten years of monthly payments", 96, 662, "s", 32, WHITE, q)
    upto = T("If so,", 0.1)
    for b in range(10):
        x = X0 + b * (BW + GAP_)
        s = sure if b == 0 else (upto + 0.25 if b == 1 else more + 0.5 + (b - 2) * (up + 0.5 - more - 0.5) / 8)
        for j in range(12):
            e = P(t, s + j * (0.05 if b < 2 else 0.018), s + j * (0.05 if b < 2 else 0.018) + 0.15)
            xj = x + j * 13.2
            rect(c, xj, Y, 10.6, 96, mix(LINE, LIME, e), q * lerp(0.6, 1, e), 3)
        if b:  # the gate before this year's payments
            g = a * ap(t, each + (b - 1) * 0.06)
            ok = P(t, upto if b == 1 else s - 0.1, (upto if b == 1 else s - 0.1) + 0.2)
            gx = x - GAP_ / 2
            line(c, gx, Y - 8, gx, Y + 104, mix(WHITE, LIME, ok), g, 4)
            circ(c, gx, Y + 126, 21, mix(INK, LIME, ok), g)
            circ(c, gx, Y + 126, 21, mix(WHITE, LIME, ok), g, 3)
            if ok < 0.5:
                txt(c, "?", gx, Y + 136, "b", 28, WHITE, g, 0.5)
            else:
                check(c, gx, Y + 126, 9, INK, g, 1, 4.5)
        txt(c, f"year {b + 1}", x + BW / 2, Y + 184, "r", 23, MUTED, q, 0.5)
    f = a * ap(t, sure + 0.1)
    circ(c, X0 + BW / 2 - 1, Y + 48, 30, LIME, f)
    lock(c, X0 + BW / 2 - 1, Y + 54, 30, INK, f)
    txt(c, "guaranteed", 96, Y + 133, "s", 22, LIME, f)
    txt(c, "still alive?", X0 + BW + 37, Y + 134, "s", 23, WHITE, a * ap(t, alive) * (1 - P(t, up, up + 0.3)))
    f = a * ap(t, up + 0.3)
    txt(c, "At most 120 payments: ₩60,000,000 at grade 1, ₩36,000,000 at grade 2", 1824, 662, "s", 27, LIME, f, 1)
    txt(
        c,
        "Cover starts after 90 days, and in the first year a grade caused by an illness pays half. The first grade fixes the monthly amount.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, mon + 0.5),
    )


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "How it works", "Twenty years to pay, fifty to be covered")
    q = a * ap(t, t0 + 0.2)
    pay, yrs, cov, most, late, stp, none, low, aft, half, dies, whole = (
        T("five thousand", -0.05),
        T("He pays for twenty", 0.2),
        T("is covered", -0.05),
        T("Most of each"),
        T("for the late", -0.05),
        T("If he stops"),
        T("he gets none", 0.1),
        T("that keeps", 0.1),
        T("After that"),
        T("cancel for half", 0.1),
        T("if he dies"),
        T("the whole", -0.05),
    )
    AX, PY = 170, 23.2
    X = lambda g: AX + (g - 40) * PY
    Y = lambda v: 900 - v / 1e6 * 318
    # the years he pays, and the years he is covered
    e1, e2 = io(P(t, yrs, yrs + 0.8)), io(P(t, cov, cov + 0.9))
    rect(c, X(40), 238, (X(60) - X(40)) * e1, 54, AMBER, a, 10)
    txt(c, f"{won(D['premium'])} a month", X(50), 276, "b", 34, INK, a * P(e1, 0.6, 1), 0.5)
    rect(c, X(40), 302, (X(90) - X(40)) * e2, 54, mix(INK, TEAL, 0.75), a, 10)
    txt(c, "covered", X(65), 340, "b", 34, WHITE, a * P(e2, 0.6, 1), 0.5)
    f = a * ap(t, pay) * (1 - P(t, yrs - 0.3, yrs))
    txt(c, f"{won(D['premium'])} a month", X(40), 284, "b", 58, AMBER, f)
    # the reserve of one policy
    for v in (0, 0.5e6, 1e6, 1.5e6):
        line(c, X(40), Y(v), X(90), Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, f"₩{v / 1e6:.1f}m" if v else "0", AX - 14, Y(v) + 8, "r", 23, MUTED, q, 1)
    for g in range(40, 91, 10):
        txt(c, str(g), X(g), 938, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X(40) - 42, 938, "r", 23, MUTED, q, 1)
    m = 600 * io(P(t, most + 0.15, late + 1.1)) ** 0.9
    idx = [i for i in range(0, 601, 4) if i <= m]
    top = [(X(40 + i / 12), Y(G["av"][i])) for i in idx]
    base = [(x, Y(0)) for x, _ in top]
    if len(top) > 1:
        area(c, top, base, WHITE, a * 0.2)
    # what becomes of it: nothing, half, or all of it
    z0, z1, z2 = ap(t, none), ap(t, half), ap(t, whole)
    k = 61  # the first index at or after age 60, in steps of 4 months
    if len(top) > k:
        c.save()
        cl = skia.Path()
        cl.moveTo(*base[0])
        for v in top[:k]:
            cl.lineTo(*v)
        cl.lineTo(*base[k - 1])
        cl.close()
        c.clipPath(cl, True)
        hatch(c, X(40), Y(1.5e6), X(60) - X(40), 480, PINK, a * z0 * (1 - 0.5 * z1))
        c.restore()
        area(c, [(x, (y + Y(0)) / 2) for x, y in top[k - 1 :]], base[k - 1 :], PINK, a * z1 * 0.62)
        area(c, top, base, RED, a * z2 * 0.5)
    poly(c, top, mix(WHITE, RED, z2), a, 5)
    if top:
        txt(c, "The reserve", X(60) + 4, Y(1.5e6) - 4, "b", 34, WHITE, a * ap(t, late))
    f = a * ap(t, most) * (1 - P(t, stp - 0.2, stp + 0.2))
    txt(c, f"{D['net_share']:.0%} of each premium", X(41), Y(1.06e6), "b", 30, AMBER, f)
    for i in range(6):  # from the premiums into the reserve
        u = (t * 0.55 + i / 6) % 1
        g = 42 + i * 3.1
        yy = Y(G["av"][int((g - 40) * 12)])
        circ(c, X(g), lerp(372, yy, u), 8, AMBER, f * min(1, math.sin(math.pi * u) * 2))
    for g, s, l, col, v in (
        (50, none, "₩0", PINK, 0),
        (70, half, won(G["cv"][360]), PINK, G["cv"][360]),
        (80, whole, won(G["av"][480]), RED, G["av"][480]),
    ):
        f = a * ap(t, s)
        ya = Y(G["av"][(g - 40) * 12])
        yb = Y(v)
        if g == 80:
            line(c, X(g), Y(0), X(g), ya, WHITE, f, 4)
            circ(c, X(g), ya, 9, WHITE, f)
            txt(c, l, X(g) + 16, ya - 14, "b", 32, WHITE, f)
        elif g == 70:
            line(c, X(g), Y(0), X(g), yb, WHITE, f * (1 - 0.6 * z2), 4)
            circ(c, X(g), yb, 9, WHITE, f * (1 - 0.6 * z2))
            txt(c, l, X(g), yb - 18, "b", 32, WHITE, f * (1 - 0.6 * z2), 0.5)
        else:
            txt(c, l, X(54.6), Y(0.2e6), "b", 64, WHITE, f * (1 - 0.6 * z2), 0.5)
    # the three ways out
    for i, (s, s2, l1, l2, big, col) in enumerate(
        (
            (stp, none, "He stops paying", "in the first twenty years", "₩0", PINK),
            (aft, half, "He cancels", "after that", "half", PINK),
            (dies, whole, "He dies", "without a claim", "all of it", RED),
        )
    ):
        y = 238 + i * 232
        f = a * ap(t, s)
        card(c, 1384, y, 440, 208, col, f, 18, mix(INK, col, 0.08))
        txt(c, l1, 1416, y + 52, "b", 36, WHITE, f)
        txt(c, l2, 1416, y + 90, "r", 28, SOFT, f)
        g = a * ap(t, s2)
        w = tw(big, "b", 66)
        txt(c, big, 1416, y + 172, "b", 66, mix(WHITE, col, 0.55), g)
        txt(c, ("", "of the reserve", "to his family")[i], 1416 + w + 18, y + 170, "r", 28, SOFT, g)
    wrap(c, ("that keeps", "the price low"), 1546, 388, "s", 27, AMBER, a * ap(t, low), 0, 1.25)
    txt(
        c,
        "The model’s reserve for one policy. What is left of the premium pays the insurer’s costs.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, most + 0.4),
    )


CSVS = [
    ("model_point_table", "who is insured, and for how much"),
    ("prevalence_table", "how many hold a grade, by age"),
    ("grade_share_table", "how they split between the grades"),
    ("incidence_table", "one insurer’s own rates, for under 65"),
    ("dementia_table", "how many have dementia, by age"),
    ("mort_table", "the chance of dying, by age"),
    ("lapse_table", "how many stop paying, by year"),
    ("av_table", "the reserve after the last premium"),
]
POINTS = [
    (1, "Man, 40", "the policy we just met"),
    (2, "Woman, 40", "the same cover for ₩8,400"),
    (4, "Woman, 55", "a lump sum at grades 1 to 5"),
    (5, "Man, 30", "any grade, and dementia cover"),
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "LTC_KR_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 480, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.07) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.1, da + 0.55 + i * 0.1))
        y = 226 + i * 92
        card(c, 96, y, 440, 80, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 34, "m", 24, WHITE, f)
        txt(c, l, 120, y + 65, "r", 22, MUTED, f)
        pipe(
            c,
            [(538, y + 40), (604, y + 40), (680, 590)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 680, 490, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 815, 574, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 815, 628, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(950, 590), (1050, 590)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1050, 490, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1195, 574, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1195, 628, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(POINTS):
        f = a * ap(t, pj + 0.5 + i * 0.22)
        y = 226 + i * 188
        pipe(c, [(1340, 590), (1382, 590), (1382, y + 82), (1424, y + 82)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1424, y, 400, 164, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1450, y + 44, "M", 25, WHITE, f)
        txt(c, l1, 1798, y + 44, "s", 26, TEAL, f, 1)
        txt(c, l2, 1450, y + 86, "r", 23, SOFT, f)
        m = P(t, mo, mo + 2.0) * 24
        for j in range(24):
            rect(c, 1450 + j * 14.6, y + 114, 10.4, 24, mix(LINE, TEAL, clamp(m - j)), f, 3)


MEN = D["published"]["men"]  # the men who hold a grade, in percent, by age group
HOLD = D["published"]["holders"]  # everybody who holds a grade, from grade 1 to cognitive support
_r = np.random.default_rng(7)
WHO = [sorted(int(v) for v in _r.choice(100, round(v), replace=False)) for _, v in MEN]  # who it is in each hundred


def s_count(c, t, a, t0):
    T = lambda w, d=0: at("count", w, d)
    head(c, t, a, t0, "The model", "How likely is a grade?")
    how, every, dbl, two, last, but, only = (
        T("The public scheme"),
        T("everyone who"),
        T("the share doubles"),
        T("from two in", 0.1),
        T("to twenty-nine", -0.1),
        T("But of all"),
        T("only about one"),
    )
    q = a * ap(t, t0 + 0.2)
    txt(c, "Of 100 men, how many hold any grade", 96, 250, "s", 32, WHITE, a * ap(t, how))
    X0, STEP = 96, 356
    when = [two] + [lerp(two + 0.9, last, i / 4) for i in range(1, 4)] + [last]
    for k, (l, v) in enumerate(MEN):
        x0 = X0 + k * STEP
        f = a * ap(t, t0 + 0.3 + k * 0.12) * lerp(0.5, 1, ap(t, how))
        for i in range(100):
            j = WHO[k].index(i) if i in WHO[k] else -1
            s = when[k] + j * 0.5 / len(WHO[k])
            on = P(t, s, s + 0.2) if j >= 0 else 0
            px = x0 + 15 + i % 10 * 30.4
            tick = math.exp(
                -(((px - lerp(-60, 1980, P(t, every - 0.5, dbl + 0.2))) / 70) ** 2)
            )  # the one being counted
            person(
                c, px, 300 + i // 10 * 31, 21, mix(mix(DIM, SOFT, tick), PURPLE, on), f * lerp(0.5, 1, max(on, tick))
            )
        txt(c, f"Age {l}", x0, 640, "r", 29, SOFT, f)
        txt(c, f"{v:.0f}", x0 + 304, 646, "b", 60, WHITE, a * ap(t, when[k] + 0.15), 1)
        if k:
            g = a * ap(t, dbl + 0.1 + k * 0.3)
            x = x0 - 26
            txt(c, "×2", x, 452, "b", 31, AMBER, g, 0.5)
            arrow(c, x - 17, 472, x + 17, 472, AMBER, g, 4)
    # everybody who holds a grade, and the part of them that the policy pays for
    f = a * ap(t, but)
    tot = sum(HOLD)
    txt(c, f"All {tot:,} people who hold a grade", 96, 746, "s", 32, WHITE, f)
    x, w1 = 96, 1728 / tot
    hit = ap(t, only, 0.5)
    names = ("Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5", "")
    e = io(P(t, but, but + 1.0))
    for i, v in enumerate(HOLD):
        w = v * w1
        col = BLUE if i < 2 else PURPLE
        vis = clamp((1728 * e - (x - 96)) / w)
        on = hit if i < 2 else 0
        rect(c, x, 772, (w - 4) * vis, 84, mix(INK, col, lerp(0.42, 1, on)), a * (1 if i < 2 else 1 - 0.4 * hit), 8)
        rect(c, x, 772, (w - 4) * vis, 84, col, a * vis * (1 if i < 2 else 1 - 0.4 * hit), 8, 2.5)
        g = a * P(vis, 0.8, 1) * (1 if i < 2 else 1 - 0.3 * hit)
        if names[i] and i:
            txt(c, names[i], x + w / 2 - 2, 824, "b", 27 if w > 160 else 25, mix(WHITE, INK, on), g, 0.5)
        elif i == 0:
            txt(c, "1", x + w / 2 - 2, 824, "b", 27, mix(WHITE, INK, on), g, 0.5)
        x += w
    txt(c, "Cognitive support", 1820, 890, "r", 22, MUTED, f * P(e, 0.9, 1), 1)
    w = sum(HOLD[:2]) * w1
    g = a * hit
    line(c, 96, 880, 92 + w, 880, BLUE, g, 4)
    txt(c, "about 1 in 8", 96, 932, "b", 44, BLUE, g)
    txt(
        c,
        "Source: the public scheme’s statistical yearbook, end of 2024",
        1824,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, how + 0.5),
        1,
    )


AGE = {r["age"]: r for r in D["by_age"]}


def s_flow(c, t, a, t0):
    T = lambda w, d=0: at("flow", w, d)
    head(c, t, a, t0, "The model", "From a count to a flow")
    flow, many, pools, first, worse, second, there, three, gives, works, ass, five = (
        T("the model needs", -0.1),
        T("how many get"),
        T("Think of"),
        T("In the first", -0.05),
        T("When they get"),
        T("the second", -0.05),
        T("And there"),
        T("three times", -0.05),
        T("The published", -0.05),
        T("The model works", -0.05),
        T("and assumes"),
        T("one in five", -0.05),
    )
    # a count is who is there, and a flow is who arrives
    z = 1 - P(t, pools - 0.45, pools - 0.1)
    if z > 0:
        for k, (x0, s, l) in enumerate(
            ((96, t0 + 0.25, "A count: who holds a grade"), (980, flow, "A flow: who gets one, each year"))
        ):
            f = a * z * ap(t, s)
            card(c, x0, 262, 844, 620, LINE, f, 24)
            txt(c, l, x0 + 422, 340, "b", 42, WHITE, f, 0.5)
            if k == 0:
                for i in range(40):
                    person(
                        c,
                        x0 + 107 + i % 8 * 90,
                        438 + i // 8 * 92,
                        58,
                        BLUE if i in (5, 18, 25, 36, 31) else PURPLE,
                        f * ap(t, s + 0.1 + i * 0.01),
                    )
            else:
                cert(c, x0 + 506, 428, 1.0, "1 or 2", f)
                for i in range(4):
                    u = (t * 0.28 + i / 4) % 1
                    person(c, x0 + 70 + 400 * u, 640, 84, WHITE, f * min(1, math.sin(math.pi * u) * 2.2))
                txt(c, "?", x0 + 250, 560, "b", 130, AMBER, a * z * ap(t, many), 0.5)
    g = month_at(t, [(gives - 0.1, 80), (gives + 0.7, 65), (works - 0.1, 65), (ass - 0.2, 85)])
    k = min(int(g), 84)
    lv = {s: lerp(AGE[k][s], AGE[k + 1][s], g - k) for s in ("light", "care")}
    K = 1500  # pixels for everybody of that age: both pools have the same width, so their levels compare
    f = a * ap(t, pools - 0.1)
    txt(c, "Men aged", 1700, 142, "r", 34, MUTED, f, 1)
    txt(c, str(round(g)), 1824, 146, "b", 72, WHITE, f, 1)
    c.save()
    c.translate(300 * (1 - io(P(t, works - 0.9, works + 0.1))), 0)  # in the middle, until the right half is needed
    # good health, and the two pools
    hx, hy, hw, hh = 96, 330, 236, 236
    f = a * ap(t, pools)
    rect(c, hx, hy, hw, hh, mix(INK, TEAL, 0.28), f, 20)
    rect(c, hx, hy, hw, hh, TEAL, f, 20, 3)
    for i in range(9):
        person(c, hx + 58 + i % 3 * 60, hy + 54 + i // 3 * 64, 38, TEAL, f)
    txt(c, "Good health", hx + hw / 2, hy + hh + 44, "b", 32, WHITE, f, 0.5)
    ax, ay, bx, by, pw, ph = 466, 300, 866, 500, 290, 300
    one_, two_ = a * ap(t, first), a * ap(t, second)
    # pipes: into the first pool, from it into the second, straight into the second, and out of it by death
    pipe(
        c,
        [(hx + hw, 400), (ax - 50, 400), (ax - 50, 272), (ax + 70, 272), (ax + 70, ay + 20)],
        t,
        PURPLE,
        one_,
        7,
        0.34,
        9,
    )
    u = a * ap(t, worse)
    pipe(c, [(ax + pw, 570), (bx - 52, 570), (bx - 52, 470), (bx + 74, 470), (bx + 74, by + 20)], t, BLUE, u, 6, 0.4, 9)
    hot = P(t, five, five + 0.4)
    col = mix(SOFT, TEAL, hot)
    pipe(c, [(hx + 118, hy + hh + 64), (hx + 118, 766), (bx, 766)], t, col, a * ap(t, ass), 7, 0.34, 9)
    tank(c, ax, ay, pw, ph, lv["light"] * K * io(P(t, first, first + 1.0)), t, a * ap(t, pools + 0.15), PURPLE)
    tank(c, bx, by, pw, ph, lv["care"] * K * io(P(t, second, second + 0.9)), t, a * ap(t, pools + 0.3), BLUE)
    pipe(c, [(bx + pw + 2, 786), (bx + pw + 52, 786), (bx + pw + 52, 946)], t, RED, a * ap(t, there), 5, 0.9, 10)
    for x, y, l, s, v, cl in (
        (ax, ay, "A lighter grade", one_, lv["light"], PURPLE),
        (bx, by, "Grade 1 or 2", two_, lv["care"], BLUE),
    ):
        txt(c, l, x + pw / 2, y + ph + 44, "b", 32, WHITE, s, 0.5)
        h = a * ap(t, gives + 0.2)
        txt(c, f"{1000 * v:.0f} of 1,000", x + pw / 2, y + ph + 86, "b", 36, mix(WHITE, cl, 0.55), h, 0.5)
    txt(c, "get worse", ax + pw + 24, 448, "s", 29, BLUE, u)
    txt(c, "1 in 5: straight from good health", hx + 142, 804, "s", 29, col, a * ap(t, five))
    txt(c, "deaths: 3 times the usual rate", bx + pw + 34, 944, "s", 29, RED, a * ap(t, three), 1)
    c.restore()
    # the flow that comes out of the two levels
    X0, Y0, BW, KY = 1306, 880, 82, 64
    f = a * ap(t, works)
    wrap(c, ("New grade 1 or 2 a year,", "of 1,000 men"), X0 - 6, 262, "s", 31, WHITE, f, 0, 1.3)
    line(c, X0 - 6, Y0, X0 + 5 * 104 - 2, Y0, MUTED, f, 2)
    for i, x in enumerate((65, 70, 75, 80, 85)):
        r = AGE[x]
        s = works + 0.3 + i * (ass - works - 0.6) / 4
        e = out(P(t, s, s + 0.6))
        x1 = X0 + i * 104
        d, p_ = 1000 * r["direct"] * KY * e, 1000 * r["prog"] * KY * e
        rect(c, x1, Y0 - d - p_, BW, p_, BLUE, a * (1 - 0.35 * hot), 5)
        rect(c, x1, Y0 - d, BW, d, mix(BLUE, TEAL, hot), a, 2)
        txt(
            c,
            f"{1000 * (r['direct'] + r['prog']):.1f}",
            x1 + BW / 2,
            Y0 - d - p_ - 16,
            "b",
            34,
            WHITE,
            a * P(e, 0.5, 1),
            0.5,
        )
        txt(c, str(x), x1 + BW / 2, Y0 + 36, "r", 26, MUTED, f, 0.5)
    txt(c, "age", X0 - 14, Y0 + 36, "r", 24, MUTED, f, 1)
    h = a * hot
    rect(c, X0 - 6, 348, 22, 22, TEAL, h, 5)
    txt(c, "straight from good health", X0 + 28, 368, "r", 26, SOFT, h)
    rect(c, X0 - 6, 384, 22, 22, BLUE, h, 5)
    txt(c, "after a lighter grade", X0 + 28, 404, "r", 26, SOFT, h)
    txt(
        c,
        "“3 times” and “1 in 5” are krlib’s assumptions. Both pools are drawn to the same scale.",
        96,
        988,
        "r",
        22,
        MUTED,
        a * ap(t, three + 0.3),
    )


M, KP = D["month"], D["policies"]  # the month that is taken apart: forty years on, for a hundred thousand policies
V = {k: KP * v[M] for k, v in G.items()}
IF_ = [KP * v for v in G["pif"]] + [0.0]
COSTS = V["exp"] + V["cexp"]
STEPS = [
    ("premiums(480)", "the twenty years of premiums are over", V["prem"], AMBER, ("month", "nobody pays"), 0),
    (
        "expenses, claim_expenses",
        "running the policies, and checking the claims",
        -COSTS,
        MUTED,
        ("steps", "Running costs"),
        0,
    ),
    (
        "pols_entry_care(480)",
        f"{V['prog']:.2f} from a lighter grade, {V['direct']:.2f} from good health",
        V["new"],
        BLUE,
        ("steps", "The committee gives"),
        2,
    ),
    ('claims(480, "LUMP")', f"{V['new']:.2f} × ₩10,000,000", -V["LUMP"], BLUE, ("steps", "ten million"), 0),
    ('claims(480, "ANNUITY")', f"{V['due']:.2f} monthly payments", -V["ANNUITY"], LIME, ("steps", "Then come the"), 0),
    (
        'claims(480, "DEATH")',
        f"{V['dead']:.2f} die without a claim × the reserve",
        -V["DEATH"],
        RED,
        ("steps", "Next, the deaths"),
        0,
    ),
    (
        'claims(480, "LAPSE")',
        f"{V['lapsed']:.2f} cancel × half the reserve",
        -V["LAPSE"],
        PINK,
        ("steps", "And last"),
        0,
    ),
    ("pols_if(481)", "left for the next month", IF_[M + 1], TEAL, ("steps", "for half"), 0),
]
_r = np.random.default_rng(6)
SHOW = [round(V[k] / 100) for k in ("healthy", "light", "care")]  # one dot is a hundred policies
LEFT = [int(v) for v in _r.choice(1000, sum(SHOW), replace=False)]  # which of the thousand dots are still there
GROUPS = D["groups"]  # [who got a grade u months ago, how many of them are paid], for u = 0 to 119


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    S = lambda w, d=0: at("steps", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    tak, yrs, men, left, nob = T("Take a"), T("forty years"), T("The men are"), T("About forty-one"), T("nobody pays")
    grp, back, alive = S("Each month's"), S("The model looks"), S("and pays everyone")
    txt(c, "Projection[1], t = 480, × 100,000 policies", 1824, 96, "m", 27, MUTED, a * ap(t, yrs), 1)
    on = [at(*s[4], -0.1) for s in STEPS]
    on[7] += 0.75
    for i, (n, l, v, col, _, dp) in enumerate(STEPS):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 7 else 0))
        f = (
            a
            * ap(t, t0 + 0.3 + i * 0.06)
            * lerp(0.36, 1, max(h, 0.75 * math.sin(math.pi * P(t, t0 + 0.7 + i * 0.2, t0 + 1.3 + i * 0.2))))
        )
        y = 226 + i * 92
        card(c, 96, y, 950, 80, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 140, y + 40, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 140, y + 49, "s", 25, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 184, y + 35, "M", 26, WHITE, f)
        txt(c, l, 184, y + 65, "r", 23, SOFT, f)
        txt(c, num(v, dp) if i else "0", 1020, y + 54, "b", 40, SOFT if col == MUTED else col, f * h, 1)
    # a hundred thousand policies, and who is left of them
    X0, W_ = 1100, 724
    f = a * ap(t, tak)
    u = P(t, left, left + 0.3)
    txt(c, "100,000 policies", X0, 262, "s", 30, SOFT, f * (1 - u))
    txt(c, f"After 40 years: {IF_[M]:,.0f} left", X0, 262, "s", 30, WHITE, a * ap(t, left))
    txt(c, "1 dot = 100 policies", X0 + W_, 262, "r", 23, MUTED, f, 1)
    srt = io(P(t, left + 0.3, left + 1.2))
    where = {d: k for k, d in enumerate(sorted(LEFT))}
    gone = P(t, yrs, left)
    kind = [0] * SHOW[0] + [1] * SHOW[1] + [2] * SHOW[2]
    bx = ((X0, 454, TEAL, "No grade"), (X0 + 468, 130, PURPLE, "Lighter"), (X0 + 612, 112, BLUE, "1 or 2"))
    for k, (x, w, col, l) in enumerate(bx):
        g = a * ap(t, left + 0.7)
        card(c, x, 284, w, 218, col, g, 14, mix(INK, col, 0.07))
        txt(c, l, x + w / 2, 482, "s", 24, col, g, 0.5)
        txt(c, f"{V[('healthy', 'light', 'care')[k]]:,.0f}", x + w / 2, 538, "b", 32, WHITE, g, 0.5)
    for i in range(1000):
        x, y = X0 + 8 + i % 50 * 14.45, 296 + i // 50 * 10.1
        e = a * ap(t, tak + 0.05 + (i % 50 + i // 50) * 0.006, 0.3)
        if i in where:
            j = where[i]
            k = kind[j]
            if k == 0:
                sx, sy = X0 + 19 + j % 33 * 13, 300 + j // 33 * 13
            elif k == 1:
                m = j - SHOW[0]
                sx, sy = X0 + 488 + m % 7 * 15, 306 + m // 7 * 15
            else:
                m = j - SHOW[0] - SHOW[1]
                sx, sy = X0 + 648 + m % 3 * 20, 330 + m // 3 * 20
            circ(c, lerp(x, sx, srt), lerp(y, sy, srt), lerp(4, (4.9, 5.4, 7)[k], srt), mix(TEAL, bx[k][2], srt), e)
        else:
            rr = i * 0.618 % 1
            g = clamp((gone - rr * 0.8) / 0.2)
            circ(c, x, y, 4, mix(TEAL, DIM, g), e * lerp(1, 0.35, g) * (1 - srt))
    # the groups behind this month's payments, one for each month of the last ten years
    f = a * ap(t, grp - 0.1)
    Y0, KB, BW = 790, 20.5, W_ / 120
    txt(c, "Who got grade 1 or 2, month by month", X0, 594, "s", 27, WHITE, f)
    line(c, X0, Y0 + 2, X0 + W_, Y0 + 2, MUTED, f, 2)
    txt(c, "ten years ago", X0, Y0 + 32, "r", 23, MUTED, f)
    txt(c, "this month", X0 + W_, Y0 + 32, "r", 23, MUTED, f, 1)
    for u_, (n_, paid) in enumerate(GROUPS):
        x = X0 + W_ - (u_ + 1) * BW
        s = on[2] + 0.2 if u_ == 0 else (grp + 0.3 + u_ * 0.06 if u_ < 12 else back + (u_ - 12) * 0.013)
        e = a * ap(t, s, 0.3)
        g = P(t, alive + (119 - u_) * 0.006, alive + (119 - u_) * 0.006 + 0.3)
        rect(c, x + 0.5, Y0 - n_ * KB, BW - 1.3, n_ * KB, mix(BLUE, DIM, g), e * f / max(a, 1e-3) * lerp(1, 0.75, g), 1)
        rect(c, x + 0.5, Y0 - paid * KB, BW - 1.3, paid * KB, LIME, e * g, 1)
    for j in range(1, 10):
        x = X0 + W_ - j * 12 * BW
        line(c, x, Y0 - 128, x, Y0 + 8, SOFT, a * ap(t, alive) * 0.45, 1.5, [5, 6])
    g = a * ap(t, alive + 0.7)
    txt(c, f"{V['due']:.0f} payments", X0 + 8, 642, "b", 40, LIME, g)
    g = a * ap(t, alive + 0.1)
    rect(c, X0 + 292, 618, 20, 20, LIME, g, 5)
    txt(c, "alive at the last anniversary", X0 + 322, 636, "r", 23, SOFT, g)
    # the month's money, to scale
    parts = (
        (COSTS, MUTED, on[1]),
        (V["LUMP"], BLUE, on[3]),
        (V["ANNUITY"], LIME, on[4]),
        (V["DEATH"], RED, on[5]),
        (V["LAPSE"], PINK, on[6]),
    )
    kx, x = W_ / sum(v for v, _, _ in parts), X0
    txt(c, "Money out this month", X0, 872, "s", 27, WHITE, a * ap(t, on[1]))
    for v, col, s in parts:
        rect(c, x, 888, max(0, v * kx - 3) * out(P(t, s, s + 0.7)), 44, col, a, 6)
        x += v * kx
    txt(c, won(-V["net"]), X0 + W_, 874, "b", 36, WHITE, a * ap(t, on[6] + 0.6), 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    txt(c, "Projection[1], × 100,000 policies", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1 = T("And so on", 0.1), T("ninety", 0.1)
    s = M + (N - 8 - M) * io(P(t, s0, s1)) ** 1.4
    last = min(N - 1, int(s) + 7) if t > s0 else M + int(P(t, T("opens the"), T("opens the") + 0.1))
    cols = [
        ("t", 158, WHITE),
        ("age", 228, SOFT),
        ("in force", 372, TEAL),
        ("new 1 or 2", 528, BLUE),
        ("paid", 628, LIME),
        ("deaths", 742, RED),
        ("cancel", 858, PINK),
        ("next month", 1036, TEAL),
        ("cash flow, ₩m", 1262, WHITE),
    ]
    card(c, 96, 226, 1194, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1274, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1194, 630))
    nx = T("opens the", -0.1)
    for i in range(max(M, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == M else ap(t, nx + 0.1 + min(i - M - 1, 6) * 0.2))
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1178, RH, (28, 44, 70), vis * 0.5, 8)
        for (n, x, col), v in zip(
            cols,
            (
                f"{i}",
                str(40 + i // 12),
                f"{IF_[i]:,.0f}",
                f"{KP * G['new'][i]:.2f}",
                f"{KP * G['due'][i]:.0f}",
                f"{KP * (G['dead'][i] + G['dead_care'][i]):.0f}",
                f"{KP * G['lapsed'][i]:.0f}",
                f"{IF_[i + 1]:,.0f}",
                num(KP * G["net"][i] / 1e6, 1),
            ),
        ):
            txt(c, v, x, y + 4, "M" if n == "next month" else "m", 24, col, vis, 1)
    for i in range(M, M + 4):  # what is left at the end of a month opens the next one
        e = P(t, nx + (i - M) * 0.3, nx + 0.4 + (i - M) * 0.3)
        y = Y + (i - s) * RH + 52
        if y > 200:
            poly(
                c,
                [(1044, y - 4), (1054, y - 4), (1054, y + 24), (390, y + 24), (390, y + RH - 4), (382, y + RH - 4)],
                TEAL,
                a * 0.9,
                3,
                e,
            )
    c.restore()
    X = lambda i: 1410 + i / (N - 1) * 414
    F_ = lambda v: 850 - v * 400
    e = a * ap(t, t0 + 0.4)
    txt(c, str(min(last, 600)), 1824, 330, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e, 1)
    line(c, 1410, 850, 1824, 850, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1410, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"{v:.0%}", 1398, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in range(40, 91, 10):
        txt(c, str(g), X((g - 40) * 12), 884, "r", 23, MUTED, e, 0.5)
    idx = list(range(0, last, 6)) + [last]
    L0 = [(X(i), F_(G["healthy"][i])) for i in idx]
    L1 = [(X(i), F_(G["healthy"][i] + G["light"][i])) for i in idx]
    L2 = [(X(i), F_(G["pif"][i])) for i in idx]
    area(c, L0, [(x, 850) for x, _ in L0], TEAL, e * 0.28)
    area(c, L1, L0, PURPLE, e * 0.75)
    area(c, L2, L1, BLUE, e)
    poly(c, L2, TEAL, e, 5)
    circ(c, *L2[-1], 9, TEAL, e)
    txt(c, "age", 1824, 918, "r", 23, MUTED, e, 1)
    txt(c, "in force", X(150), F_(0.72), "s", 28, TEAL, e)


T0, T1 = D["total"]  # over the whole projection, for one policy: as shipped, and with the line for grade 2 at 70 points
PV0, PV1 = D["present"]  # the same, valued at the start with 2% interest a year


def _fates():
    """What becomes of each of a thousand policies, and in which month: [(kind, month)], in the order of their dots.

    The numbers are the model's expected counts, rounded, and each group leaves as fast as the model says. The five
    rounded numbers add up to 1,001, so the first group, whose number the narrator does not say, has one fewer."""
    first = 12 * D["pay"]
    flows = (
        [v if i < first else 0 for i, v in enumerate(G["lapsed"])],  # 0 stops paying
        [v if i >= first else 0 for i, v in enumerate(G["lapsed"])],  # 1 cancels later
        G["dead"],  # 2 dies without a claim
        [0] * (N - 1) + [G["healthy"][-1] + G["light"][-1]],  # 3 reaches ninety
        G["new"],  # 4 is given grade 1 or 2
    )
    k = [round(1000 * sum(v)) for v in flows]
    k[0] -= sum(k) - 1000
    assert k == [323, 112, 338, 200, 27]
    o = []
    for kind, (v, m) in enumerate(zip(flows, k)):
        cum = np.cumsum(v) / sum(v)
        o += [(kind, int(np.searchsorted(cum, (j + 0.5) / m))) for j in range(m)]
    return [o[i] for i in np.random.default_rng(11).permutation(1000)]


FATE = _fates()
FCOL = (PINK, PINK, RED, TEAL, BLUE)
FY = (236, 404, 496, 664, 774)  # where each group stands once the dots are sorted
SPOT = {}
for _k in range(5):
    for _j, _i in enumerate(sorted((i for i, v in enumerate(FATE) if v[0] == _k), key=lambda i: FATE[i][1])):
        SPOT[_i] = (106 + _j % 50 * 19, FY[_k] + 9 + _j // 50 * 19)
_late = T0["lapsed"] - D["lapsed_paying"]
EACH = (  # what somebody in each group gets, on average
    0,
    T0["LAPSE"] / _late,
    T0["DEATH"] / T0["dead"],
    0,
    (T0["LUMP"] + T0["ANNUITY"]) / T0["new"],
)


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("fates", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    run, end = at("thousand", "from the first"), film.ST["fates"]
    cue = (
        T("Almost a third", -0.1),
        T("Another hundred", -0.1),
        T("Three hundred", -0.1),
        T("Two hundred reach", -0.1),
        T("Only twenty", -0.1),
    )
    nothing, yet, two = T("and get nothing"), T("Yet they"), T("two thirds", -0.05)
    m = 600 * P(t, run, end - 0.5) ** 1.35
    srt = io(P(t, end - 0.35, end + 0.75))
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(40 + int(m) // 12), 1824, 146, "b", 72, WHITE, q, 1)
    hot = [ap(t, s, 0.4) for s in cue]
    act = [hot[i] * (1 - (ap(t, cue[i + 1], 0.4) if i < 4 else 0)) for i in range(5)]
    told = P(t, cue[0], cue[0] + 0.3)
    cnt = [0] * 5
    for i, (k, when) in enumerate(FATE):
        x0, y0 = 106 + i % 50 * 19, 250 + i // 50 * 29
        x1, y1 = SPOT[i]
        gone = P(m, when, when + 8) if m < 600 else 1
        cnt[k] += gone > 0 or m >= 600
        col = mix(TEAL, FCOL[k], min(1, gone * 3))
        al = lerp(1, (0.5, 0.5, 0.5, 1, 1)[k], gone) if srt < 1 else 1
        al = lerp(al, lerp(0.42, 1, act[k] if k < 4 else hot[4]), max(told, srt * 0.999) if told else 0)
        r = 7.2 + (1.3 * gone if k == 4 else 0)
        circ(
            c,
            lerp(x0, x1, srt),
            lerp(y0, y1, srt),
            r,
            col,
            al * a * ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.008, 0.35),
        )
    f = a * ap(t, run - 0.2)
    for k, (l1, l2, h) in enumerate(
        (
            ("stop paying before 60", "nothing back", 133),
            ("cancel after 60", "half the reserve", 57),
            ("die without a claim", "the reserve, to the family", 133),
            ("reach 90", "the cover ends", 76),
            ("get grade 1 or 2", "lump sum and payments", 57),
        )
    ):
        y = FY[k] + min(h, 110) / 2
        g = f * lerp(0.55, 1, (act[k] if k < 4 else hot[4]) if told else 0.6)
        txt(c, str(cnt[k]), 1200, y + 20, "b", 56, FCOL[k], g, 1)
        txt(c, l1, 1224, y - 4, "s", 30, WHITE, g)
        txt(c, l2, 1224, y + 30, "r", 25, SOFT, g * ap(t, cue[k] if k else nothing))
        g = a * ap(t, cue[k] + 0.5 if k else nothing) * lerp(0.62, 1, act[k] if k < 4 else hot[4])
        txt(c, won(round(EACH[k], -3 if k < 4 else -5)), 1824, y + 8, "b", 36, mix(WHITE, FCOL[k], 0.5), g, 1)
    txt(c, "each, on average", 1824, 226, "r", 24, MUTED, a * ap(t, nothing), 1)
    # who gets the money
    paid = T0["LUMP"] + T0["ANNUITY"] + T0["DEATH"] + T0["LAPSE"]
    f = a * ap(t, yet - 0.1)
    txt(c, "All the money paid to customers", 96, 864, "s", 29, WHITE, f)
    x = 96
    e = io(P(t, yet, yet + 1.0))
    for key, col in (("LUMP", BLUE), ("ANNUITY", LIME), ("DEATH", RED), ("LAPSE", PINK)):
        w = T0[key] / paid * 1728
        g = P(t, two, two + 0.4) if key in ("DEATH", "LAPSE") else 0
        rect(c, x, 880, (w - 4) * clamp((1728 * e - (x - 96)) / w), 48, col, a * lerp(1, 0.45, g), 8)
        x += w
    w = (T0["LUMP"] + T0["ANNUITY"]) / paid * 1728
    f = a * ap(t, two)
    line(c, 96, 941, 92 + w, 941, WHITE, f, 4)
    txt(c, f"{(T0['LUMP'] + T0['ANNUITY']) / paid:.0%} to the 27", 96 + w / 2, 978, "b", 32, WHITE, f, 0.5)
    txt(c, f"{T0['DEATH'] / paid:.0%} to families", 96 + w + T0["DEATH"] / paid * 864, 964, "r", 26, SOFT, f, 0.5)
    txt(c, f"{T0['LAPSE'] / paid:.0%}", 1772, 964, "r", 26, SOFT, f, 0.5)


OUTGO = (("LUMP", BLUE), ("ANNUITY", LIME), ("DEATH", RED), ("LAPSE", PINK), ("cost", MUTED))
G["cost"] = [a + b + e for a, b, e in zip(G["exp"], G["cexp"], G["comm"])]
YR = {
    k: [sum(G[k][i : i + 12]) for i in range(0, 600, 12)] for k in ("prem", "LUMP", "ANNUITY", "DEATH", "LAPSE", "cost")
}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    first, nxt, late, allin, half, rate, at45, dbl = (
        T("For twenty", -0.1),
        T("For the next", -0.1),
        T("more than half", -0.05),
        T("In all"),
        T("almost half", -0.05),
        T("Interest closes", -0.05),
        T("a premium paid", -0.05),
        T("more than doubled", -0.05),
    )
    X0, BW, Z, K = 228, 31.92, 470, 3.3e-3
    X = lambda g: X0 + (g - 40) * BW
    for v in (50, 0, -50):
        line(c, X0, Z - v * 1000 * K, X(90), Z - v * 1000 * K, LINE if v else MUTED, q, 1.3 if v else 2)
        txt(c, won(v * 1000) if v else "0", X0 - 14, Z - v * 1000 * K + 8, "r", 23, MUTED, q, 1)
    e = a * ap(t, late) * (1 - 0.7 * P(t, allin, allin + 0.4))
    rect(c, X(80) - 1, 262, X(90) - X(80) + 2, 470, WHITE, e * 0.1, 8)
    for i in range(50):
        s = first + i * 0.075 if i < 20 else nxt + (i - 20) * 0.065
        x = X(40 + i) + 3
        g = out(P(t, s, s + 0.5))
        h = YR["prem"][i] * K * g
        rect(c, x, Z - h, BW - 6, h, AMBER, a, 4)
        y = Z + 2
        for k, col in OUTGO:
            h = YR[k][i] * K * g
            rect(c, x, y, BW - 6, h, col, a, 3 if h > 7 else 1)
            y += h
    key = (
        ("Premiums", AMBER),
        ("Lump sums", BLUE),
        ("Monthly payments", LIME),
        ("To families", RED),
        ("Cancelled", PINK),
        ("Costs", MUTED),
    )
    x = 1824 + 29 - sum(58 + tw(l, "s", 24) for l, _ in key)
    for l, col in key:
        rect(c, x, 222, 20, 20, col, q, 5)
        txt(c, l, x + 29, 240, "s", 24, WHITE, q)
        x += 29 + tw(l, "s", 24) + 29
    for g in range(40, 91, 10):
        txt(c, str(g), X(g) + (BW / 2 if g < 90 else 0), 764, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 14, 764, "r", 24, MUTED, q, 1)
    out_ = sum(YR[k][i] for k, _ in OUTGO for i in range(20, 50))
    old = sum(YR[k][i] for k, _ in OUTGO for i in range(40, 50))
    txt(
        c,
        f"{old / out_:.0%} of it after 80",
        X(80) - 16,
        700,
        "b",
        32,
        WHITE,
        a * ap(t, late + 0.2) * (1 - P(t, allin - 0.2, allin + 0.1)),
        1,
    )
    # all the money in and out, before and after interest
    u = io(P(t, rate + 0.1, rate + 1.0))
    ins = lerp(T0["prem"], PV0["prem"], u)
    keys = ("LUMP", "ANNUITY", "DEATH", "LAPSE", "cost")
    tot = lambda d: [sum(d[j] for j in ("exp", "cexp", "comm")) if k == "cost" else d[k] for k in keys]
    outs = [lerp(v, w, u) for v, w in zip(tot(T0), tot(PV0))]
    kx = 600 / sum(tot(T0))
    f = a * ap(t, allin)
    txt(c, "All fifty years", 228, 824, "s", 28, WHITE, f * (1 - P(t, rate - 0.1, rate + 0.2)))
    txt(c, "All fifty years, valued at the start with 2% interest", 228, 824, "s", 28, WHITE, a * ap(t, rate + 0.2))
    txt(c, "In", 214, 876, "s", 28, SOFT, f, 1)
    txt(c, "Out", 214, 940, "s", 28, SOFT, f, 1)
    rect(c, 228, 846, ins * kx * out(P(t, allin, allin + 0.6)), 42, AMBER, a, 7)
    x = 228
    e = out(P(t, allin + 0.3, allin + 1.0))
    for v, (k, col) in zip(outs, OUTGO):
        rect(c, x, 910, max(0, v * kx - 2) * e, 42, col, a, 5)
        x += v * kx * e
    txt(c, won(round(ins)), 228 + ins * kx + 18, 878, "b", 34, AMBER, a * ap(t, allin + 0.4))
    txt(c, won(round(sum(outs))), x + 18, 943, "b", 34, WHITE, a * ap(t, allin + 0.8))
    ratio = sum(tot(T0)) / T0["prem"] - 1
    txt(c, f"{ratio:.0%} more", x + 236, 943, "s", 30, SOFT, a * ap(t, half) * (1 - P(t, rate - 0.1, rate + 0.2)))
    f = a * ap(t, rate + 1.0)
    txt(c, "the premiums are enough", x + 206, 943, "s", 30, TEAL, f)
    # one premium, forty years later
    f = a * ap(t, at45)
    grow = (1 + D["interest"]) ** 40
    p0, p1 = (X(45.5), Z - YR["prem"][5] * K - 10), (X(85.5), Z - 6)
    bendy = lambda v: (lerp(p0[0], p1[0], v), lerp(p0[1], p1[1], v) - 4 * 92 * v * (1 - v))
    n_ = io(P(t, at45, dbl + 0.3))
    pts = [bendy(j / 60 * n_) for j in range(61)]
    if n_ > 0.01:
        poly(c, pts, INK, f, 15)
        poly(c, pts, AMBER, f, 7)
    circ(c, *p0, 12, AMBER, f)
    r = lerp(12, 12 * math.sqrt(grow), n_)
    circ(c, *pts[-1], r + 3, INK, f)
    circ(c, *pts[-1], r, AMBER, f)
    card(c, 1150, 800, 674, 168, AMBER, f, 18, mix(INK, AMBER, 0.07))
    txt(c, "One premium", 1180, 846, "s", 27, SOFT, f)
    txt(c, won(D["premium"]), 1180, 912, "b", 50, AMBER, f)
    txt(c, "paid at 45", 1180, 948, "r", 25, SOFT, f)
    g = a * ap(t, dbl)
    arrow(c, 1390, 896, 1470, 896, SOFT, g, 5, P(t, dbl, dbl + 0.3))
    txt(c, won(round(D["premium"] * grow)), 1506, 912, "b", 50, AMBER, g)
    txt(c, "at 85, with interest", 1506, 948, "r", 25, SOFT, g)
    txt(
        c,
        "One policy, expected amounts. Interest: 2% a year, a pricing rate that one insurer has published.",
        96,
        990,
        "r",
        21,
        MUTED,
        q,
    )


_r = np.random.default_rng(21)
CROWD = []  # the people who applied, as (points, height): fewer and fewer with more points
for _row in range(4):
    _last = 0
    for _k in range(50):
        _s = 30.8 + _k * 1.58 + _r.uniform(-0.1, 0.1)
        for _l in (51, 53, 55, 70, 75, 95):  # nobody stands on a line
            if abs(_s - _l) < 0.85:
                _s = _l + (0.85 if _s > _l else -0.85)
        if _s - _last > 1.45 and _r.random() < lerp(0.95, 0.25, _k / 49):
            CROWD.append((_s, (_row + 0.5 + _r.uniform(-0.08, 0.08)) / 4))
            _last = _s


def s_rules(c, t, a, t0):
    T = lambda w, d=0: at("rules", w, d)
    head(c, t, a, t0, "The results", "Who draws the line?")
    gov, y12, y13, sup, l70, cost, price, num_ = (
        T("by the government", -0.1),
        T("in 2012", 0.15),
        T("and 2013", 0.15),
        T("Suppose"),
        T("at seventy points", -0.1),
        T("Claims would"),
        T("the insurer could"),
        T("puts a number", -0.05),
    )
    q = a * ap(t, t0 + 0.2)
    now = P(t, sup - 0.45, sup + 0.1)  # from the grades of 2012 to those of today
    u = io(P(t, sup - 0.5, sup + 0.3))  # the picture makes room for the comparison
    entry = lerp(lerp(55, 53, io(P(t, y12, y12 + 0.5))), 51, io(P(t, y13, y13 + 0.5)))
    two = lerp(75, 70, io(P(t, l70, l70 + 0.7)))
    top, high, size = lerp(266, 254, u), lerp(360, 124, u), lerp(33, 24, u)
    y0, h = top + high + lerp(30, 22, u), lerp(84, 64, u)
    for s, y in CROWD:  # the people, each at the points they were given
        tp = y12 if s >= 53 else y13
        on = P(t, tp + 0.15, tp + 0.4) if 51 <= s < 55 else float(s >= 55)
        hop_ = math.sin(math.pi * P(t, tp + 0.1, tp + 0.8)) if 51 <= s < 55 else 0
        col = mix(DIM, PURPLE, max(on, now * 0.8))
        col = mix(
            col, BLUE, 1 if s >= 75 else P(t, l70 + (75 - s) * 0.12, l70 + 0.25 + (75 - s) * 0.12) if s >= 70 else 0
        )
        person(
            c,
            SX(s),
            top + y * high,
            size * (1 + 0.45 * hop_),
            mix(col, WHITE, 0.6 * hop_),
            q * ap(t, t0 + 0.2 + (s - 30) * 0.008),
        )
    # the lines, and the grades between them
    bands = [
        ("Grade 1", 95, 110, BLUE, 1),
        ("Grade 2", two, 95, BLUE, 1),
        ("Grade 3", entry, 75, PURPLE, 1 - now),
        ("No grade", 30, entry, DIM, 1 - now),
        ("Grade 3", 60, two, PURPLE, now),
        ("Grade 4", 51, 60, PURPLE, now),
        ("Grade 5", 45, 51, PURPLE, now),
        ("Cognitive support", 30, 45, PURPLE, now),
    ]
    for n, lo, hi, col, v in bands:
        x, w = SX(lo), SX(hi) - SX(lo) - 5
        rect(c, x, y0, w, h, mix(INK, col, 0.42), q * v, 10)
        rect(c, x, y0, w, h, col, q * v, 10, 3)
        txt(c, n, x + w / 2, y0 + h / 2 + 11, "b", lerp(36, 28, u) if w > 140 else 27, WHITE, q * v, 0.5)
    yl = y0 + h + 32
    txt(c, "points", 96, yl, "r", 24, MUTED, q)
    for s, v in ((95, 1), (45, now), (51, now), (60, now), (75, 1 - P(t, sup, sup + 0.3))):
        txt(c, str(s), SX(s) - 2.5, yl, "s", 25, SOFT, q * v, 0.5)
    for s, l, v, col in (
        (entry, "the entry line", ap(t, gov) * (1 - now), AMBER),
        (two, "", P(t, sup, sup + 0.3), AMBER),
    ):
        x = SX(s) - 2.5
        line(c, x, top - 12, x, y0 + h + 6, INK, q * v, 11)
        line(c, x, top - 12, x, y0 + h + 6, col, q * v, 6)
        txt(c, f"{s:.0f}", x, yl + 4, "b", 32, col, q * v, 0.5)
        txt(c, l, x - 46, yl + 2, "b", 30, col, q * v, 1)
    for i, (l, n, tt) in enumerate(
        (("until June 2012", 55, gov), ("from July 2012", 53, y12), ("from July 2013", 51, y13))
    ):
        f = q * ap(t, tt) * (1 - now)
        x = 700 + i * 380
        on = 1 - (ap(t, (y12, y13, 1e9)[i]) if i < 2 else 0)
        txt(c, f"{n} points", x, 868, "b", 48, mix(SOFT, AMBER, on), f * lerp(0.6, 1, on))
        txt(c, l, x, 910, "r", 29, SOFT, f * lerp(0.6, 1, on))
    txt(c, "To get a grade:", 660, 868, "s", 34, WHITE, q * ap(t, gov) * (1 - now), 1)
    txt(
        c,
        "The people are an illustration. In 2012 and 2013, there were three grades.",
        96,
        988,
        "r",
        22,
        MUTED,
        q * (1 - now),
    )
    # today's line against the lower one
    for k, (d, pv, x0, s, l, col) in enumerate(
        (
            (T0, PV0, 96, sup + 0.5, "Grade 2 from 75 points, as shipped", LINE),
            (T1, PV1, 980, l70 + 0.3, "Grade 2 from 70 points", AMBER),
        )
    ):
        f = a * ap(t, s)
        card(c, x0, 556, 844, 398, col, f, 20)
        txt(c, l, x0 + 34, 606, "b", 33, WHITE, f)
        if k:
            pill(c, x0 + 844 - 34 - tw("what if", "s", 23) - 44, 571, "what if", AMBER, f, 23)
        f = a * ap(t, s + 0.4)
        v = f"{1000 * d['new']:.0f}"
        txt(c, v, x0 + 34, 704, "b", 82, BLUE, f)
        wrap(c, ("of 1,000 policies", "get grade 1 or 2"), x0 + 34 + tw(v, "b", 82) + 20, 666, "r", 28, SOFT, f, 0, 1.3)
        g = a * ap(t, cost + 0.15 * k)
        cl = d["LUMP"] + d["ANNUITY"]
        kx = 776 / (T1["LUMP"] + T1["ANNUITY"])
        txt(c, "Claims", x0 + 34, 768, "s", 28, WHITE, g)
        txt(c, won(round(cl)), x0 + 810, 768, "b", 34, WHITE, g, 1)
        if k:
            txt(
                c,
                f"{cl / (T0['LUMP'] + T0['ANNUITY']) - 1:+.0%}",
                x0 + 560,
                768,
                "b",
                34,
                AMBER,
                a * ap(t, cost + 0.9),
                1,
            )
        e = out(P(t, cost + 0.15 * k, cost + 0.9 + 0.15 * k))
        rect(c, x0 + 34, 784, d["LUMP"] * kx * e - 2, 40, BLUE, a, 7)
        rect(c, x0 + 34 + d["LUMP"] * kx * e, 784, d["ANNUITY"] * kx * e, 40, LIME, a, 7)
        g = a * ap(t, price + 0.1)
        lock(c, x0 + 45, 872, 20, AMBER, g)
        txt(c, f"{'still ' if k else ''}{won(D['premium'])} a month", x0 + 68, 879, "s", 28, AMBER, g)
        g = a * ap(t, num_ + 0.2 * k)
        txt(c, "Left for the insurer, with 2% interest", x0 + 34, 928, "s", 27, SOFT, g)
        txt(
            c,
            ("+" if pv["net"] > 0 else "") + won(round(pv["net"])),
            x0 + 810,
            930,
            "b",
            42,
            TEAL if pv["net"] > 0 else RED,
            g,
            1,
        )
    txt(
        c,
        "What if: a run that krlib does not ship. It assumes that the scores within grade 3 are spread evenly from 60 to 75. The people are an illustration.",
        96,
        990,
        "r",
        22,
        MUTED,
        a * ap(t, l70 + 0.5),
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
            ("LTC_KR_S", "the model", "the model"),
            ("product-spec.md", "its specification", "its specification"),
            ("sources.md", "its sources", "and its sources"),
        )
    ):
        v = ap(t, at("end", w_, -0.1))
        x = 420 + i * 370
        card(c, x, 664 + 16 * (1 - v), 340, 120, TEAL, a * v, 14, INK)
        txt(c, n, x + 170, 714 + 16 * (1 - v), "M", 28, WHITE, a * v, 0.5)
        txt(c, l, x + 170, 754 + 16 * (1 - v), "r", 25, MUTED, a * v, 0.5)
    v = ap(t, at("end", "in krlib"))
    txt(c, "krlib/products/long_term_care", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "grades", "price"), ("The model", "model", "repeat"), ("The results", "thousand", "rules")],
)
