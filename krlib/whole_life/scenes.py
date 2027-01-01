"""Whole Life explainer, South Korea: the product, and the WholeLife_KR_S model of krlib."""

import math
import random

import skia

from videokit import *

film = Film(
    __file__,
    hold=dict(
        forms=0.6, step=0.8, refund=0.8, stop=0.8, calc=0.7, lapse=0.5, months=0.8, thousand=0.8, cash=0.9, whatif=1.4
    ),
)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal the account and what it pays an owner who leaves, white with
# stripes the half that is locked, blue death benefit, lime interest, red the cost of the risk and the charge, pink owners
# who leave, purple the waiver, grey expenses.
D = film.data
SA, N, M = D["sa"], D["n"], D["m"]  # the cover; months in all, and months with a premium
HALF, FULL = D["prem"]  # the monthly premium of the policy on screen, and of the one that pays in full
ACC, VAL, CV = D["acc"], D["full"], D["cv"]  # month by month: the account, less the charge, and what is paid
CF, Q = D["cf"], D["calc"]
# the share of first premiums on new protection policies, from the Financial Services Commission's release of 7 November 2024
SHARE = (("2018", 11.4), ("2021", 30.4), ("2023", 47.0), ("2024", 63.8))


# ---------- helpers ----------
won = lambda v: f"{'−' if v < -0.5 else ''}₩{abs(v):,.0f}"


def val(L, d):
    """a monthly list read between two month-ends"""
    k = min(int(d), len(L) - 2)
    return lerp(L[k], L[k + 1], d - k)


def grid(c, x0, x1, Y, ticks, a, z=23):
    for v, l in ticks:
        line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, a, 1.5 if v else 2)
        txt(c, l, x0 - 14, Y(v) + 8, "r", z, MUTED, a, 1)


def marks(c, X, y, gs, a, lab=None, z=24):
    for g in gs:
        txt(c, str(g), X(g), y, "r", z, MUTED, a, 0.5)
    if lab:
        txt(c, lab, X(gs[-1]) + 14, y + 36, "r", 23, MUTED, a, 1)


def key(c, x, y, l, col, a, z=26):
    rect(c, x, y - 20, 22, 22, col, a, 5)
    txt(c, l, x + 33, y, "s", z, WHITE, a)


def padlock(c, x, y, s, col, a, o=0.0):
    """a padlock as wide as s, its body centred on (x, y); o opens it, from 0 to 1"""
    if a < 0.004:
        return
    r, up = 0.28 * s, 0.3 * s * o
    p = skia.Path()
    p.moveTo(x - r, y - 0.26 * s - up)
    p.lineTo(x - r, y - 0.48 * s - up)
    p.arcTo(skia.Rect.MakeLTRB(x - r, y - 0.48 * s - up - r, x + r, y - 0.48 * s - up + r), 180, 180, False)
    p.lineTo(x + r, y - 0.26 * s)
    c.drawPath(p, pt(col, a, 0.13 * s))
    rect(c, x - s / 2, y - 0.32 * s, s, 0.8 * s, col, a, 0.14 * s)
    circ(c, x, y + 0.02 * s, 0.095 * s, INK, a)
    rect(c, x - 0.04 * s, y + 0.04 * s, 0.08 * s, 0.2 * s, INK, a, 0.03 * s)


def locked(c, boxes, a):
    """the locked part of the value: one field of stripes across all the boxes (x, y, w, h)"""
    boxes = [b for b in boxes if b[2] > 0.5 and b[3] > 0.5]
    if a < 0.004 or not boxes:
        return
    p = skia.Path()
    for x, y, w, h in boxes:
        p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), min(4, h / 2), min(4, h / 2))
        rect(c, x, y, w, h, WHITE, a * 0.13, 4)
    x0, x1 = min(b[0] for b in boxes), max(b[0] + b[2] for b in boxes)
    y0, y1 = min(b[1] for b in boxes), max(b[1] + b[3] for b in boxes)
    c.save()
    c.clipPath(p, True)
    k = x0 // 20 * 20
    while k < x1 + y1 - y0:
        line(c, k, y0, k - (y1 - y0), y1, WHITE, a * 0.36, 3)
        k += 20
    c.restore()


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    B, H_, w = 760, 470, 15
    X = lambda y: 1030 + y * 20
    i = month_at(
        t,
        [(0.5, 0), (T("often comes"), 7), (T("with a catch"), 15), (T("before the last"), 19), (T("Here is", -0.4), 20)]
        + [(T("Here is", 2.0), 40)],
    )
    q = a * ap(t, 0.3, 0.8)
    op = io(P(t, T("last premium", 0.2), T("last premium", 0.9)))
    line(c, 1020, B, 1832, B, MUTED, q, 2)
    line(c, 1030, B - H_, lerp(1030, 1826, io(P(t, 0.6, 2.4)) * 0.3 + 0.7 * P(i, 15, 40)), B - H_, BLUE, q, 8)
    top = []
    for y in range(40):
        e = out(clamp(i - y))
        if e <= 0:
            continue
        h = VAL[12 * (y + 1)] / SA * H_ * e
        open_ = h if y >= 19 else h / 2
        if y == 19:
            open_ = lerp(h / 2, h, op)
        rect(c, X(y), B - open_, w, open_, TEAL, q, 3)
        top.append((X(y), B - h, w, h - open_))
        if y < 20:
            rect(c, X(y), B + 20 + 62 * (1 - e), w, 62 * e, AMBER, q, 3)
    locked(c, top, q)
    f = a * ap(t, T("with a catch"))
    yl = B - VAL[168] / SA * H_
    line(c, X(13.4), yl - 46, X(13.4), yl + 18, WHITE, f, 2.5)
    padlock(c, X(13.4), yl - 84, 60, WHITE, f)
    f = a * P(op, 0, 0.3)
    padlock(c, X(19.4), B - VAL[240] / SA * H_ - 52, 60, TEAL, f, op)
    sparkle(c, X(19.4) + 62, B - VAL[240] / SA * H_ - 92, 34 * math.sin(math.pi * P(op, 0.2, 1)), WHITE, a)
    v = ap(t, 0.4, 0.8)
    txt(c, "South Korea", 104, 280 + 20 * (1 - v), "s", 50, AMBER, a * v)
    v = ap(t, 0.5, 0.8)
    txt(c, "Whole", 96, 440 + 30 * (1 - v), "b", 172, WHITE, a * v)
    txt(c, "Life", 96, 610 + 30 * (1 - v), "b", 172, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 710 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "krlib · WholeLife_KR_S", 104, 790 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Twenty years of premiums, cover for life")
    txt(c, "Example policy: male, 40", 1824, 96, "r", 28, SOFT, a * ap(t, t0 + 0.4), 1)
    X = lambda g: 150 + (g - 40) * 22
    q = a * ap(t, t0 + 0.2)
    line(c, 150, 902, 1800, 902, MUTED, q, 2)
    marks(c, X, 942, (40, 60, 80, 100, 115), q, "age")
    over, on = T("Then the premiums"), T("but the cover")
    # the cover
    b0 = T("a hundred million", -0.2)
    f, e = a * ap(t, b0), io(P(t, b0, T("of cover", 0.4)))
    txt(c, "Death benefit", 150, 286, "s", 34, SOFT, f)
    txt(c, "₩100,000,000", 150 + tw("Death benefit ", "s", 34) + 12, 286, "b", 54, BLUE, f)
    rect(c, 150, 316, 1650 * e, 222, BLUE, f * 0.22)
    if e > 0.003:
        line(c, 150, 316, 150 + 1650 * e, 316, BLUE, f, 7)
    s = io(P(t, on, on + 1.0))
    rect(c, X(60), 316, (1800 - X(60)) * s, 222, BLUE, a * 0.25)
    for g, w, d in ((47, "when he dies", 0.1), (73, "whenever", 0.0), (96, "that is. He", 0.1)):
        z = ap(t, T(w, d), 0.4)
        f = a * z * lerp(1, 0.4, P(t, T("He pays"), T("He pays", 0.5)))
        x = X(g)
        line(c, x, 316, x, 538, WHITE, f, 2.5, [7, 8])
        circ(c, x, 316, 12 * z, WHITE, f)
        txt(c, f"dies at {g}", x + 18, 474, "r", 27, SOFT, f)
        txt(c, "₩100,000,000", x + 18, 514, "b", 32, WHITE, f)
    f = a * P(s, 0.7, 1)
    txt(c, "for life", 1716, 400, "b", 40, WHITE, f, 1)
    arrow(c, 1728, 386, 1786, 386, WHITE, f, 5)
    # the premiums, one block for each month and one column for each year
    p0, p1 = T("He pays", 0.1), T("for twenty")
    k = month_at(t, [(p0, 0), (p0 + 1.0, 12), (p1, 24), (over, M)])
    f = a * ap(t, p0)
    txt(c, "Premium", 150, 626, "s", 34, SOFT, f)
    txt(c, won(HALF) + " a month", 150 + tw("Premium ", "s", 34) + 12, 626, "b", 54, AMBER, f)
    for j in range(M):
        y, r = divmod(j, 12)
        e = clamp(k - j)
        rect(c, X(40 + y) + 2.5, 884 - r * 20, 17, 15, LINE, f * 0.45 * (1 - e), 3)
        rect(c, X(40 + y) + 2.5, 884 - r * 20, 17, 15, AMBER, a * e, 3)
    f = a * ap(t, over)
    for y0, y1 in ((316, 538), (656, 902)):
        line(c, X(60), y0, X(60), y1, WHITE, f, 2.5, [7, 8])
    txt(c, "No more premiums", X(60) + 36, 786, "b", 46, WHITE, f)
    txt(c, f"{M} months, {won(D['paid']['half'])} paid in all", X(60) + 36, 834, "r", 30, SOFT, f)


def s_value(c, t, a, t0):
    T = lambda w, d=0: at("value", w, d)
    head(c, t, a, t0, "How it works", "Where the premium goes")
    i = 12 * month_at(  # the month reached
        t,
        [
            (T("Most of each"), 0),
            (T("For an owner"), 3.4),
            (T("By law"), 5.2),
            (T("after seven", 0.5), 7),
            (EN["value"] + 0.5, 12),
        ],
    )
    q = a * ap(t, t0 + 0.2)
    yr = str(min(12, int(i / 12 + 1e-6) + 1))
    txt(c, "Year", 1824 - tw(yr, "b", 72) - 20, 142, "r", 34, MUTED, q, 1)
    txt(c, yr, 1824, 146, "b", 72, WHITE, q, 1)
    # the account, filled and tapped
    x, y, w, h = 400, 300, 330, 600
    on, it, ri = ap(t, T("Most of each")), ap(t, T("which earns")), ap(t, T("and pays for"))
    pipes = (
        ([(330, 400), (x - 3, 400)], AMBER, on),
        ([(330, 700), (x - 3, 700)], LIME, it),
        ([(x + w + 3, 850), (830, 850)], RED, ri),
    )
    for part in ("line", "dots"):
        for pts, col, f in pipes:
            pipe(
                c, pts, t, col, a * f, 3 if col != RED else 2, 0.6 if col != RED else 0.4, 8 if col != RED else 6, part
            )
    tank(c, x, y, w, h, val(ACC, i) / 32e6 * h, t, q)
    txt(c, "Account", x + w / 2, 812, "b", 44, WHITE, a * on, 0.5)
    txt(c, won(val(ACC, i)), x + w / 2, 860, "s", 32, WHITE, a * on, 0.5)
    txt(c, "Premium", 318, 396, "b", 40, AMBER, a * on, 1)
    txt(c, "less expenses", 318, 434, "r", 26, SOFT, a * on, 1)
    txt(c, "Interest", 318, 696, "b", 40, LIME, a * it, 1)
    txt(c, "2.5% a year", 318, 734, "r", 26, SOFT, a * it, 1)
    txt(c, "Cost of", 850, 846, "b", 34, RED, a * ri)
    txt(c, "the cover", 850, 884, "b", 34, RED, a * ri)
    # what an owner who leaves gets
    X = lambda d: 1160 + d / 144 * 640
    Y = lambda v: 890 - v / 32e6 * 560
    lv, ch = T("For an owner"), T("less a charge")
    f = a * ap(t, lv)
    txt(c, "If the owner leaves", 1160, 268, "b", 36, WHITE, f)
    grid(c, 1160, 1800, Y, ((0, "₩0"), (1e7, "₩10M"), (2e7, "₩20M"), (3e7, "₩30M")), f)
    marks(c, lambda g: X(12 * g), 930, (0, 2, 4, 6, 8, 10, 12), f, "years since the start")
    ds = [d for d in range(145) if d < i] + [i]
    up, lo = [(X(d), Y(val(ACC, d))) for d in ds], [(X(d), Y(val(VAL, d))) for d in ds]
    area(c, lo, [(u, Y(0)) for u, _ in lo], TEAL, f * 0.35)
    k = a * ap(t, ch)
    area(c, up, lo, RED, k * 0.75)
    poly(c, up, TEAL, f * (1 - 0.6 * ap(t, ch)), 5)
    poly(c, lo, WHITE, a * ap(t, ch), 6)
    circ(c, *up[-1], 9, TEAL, f)
    dm = 46
    txt(c, "charge", X(dm) - 84, Y(val(ACC, dm)) - 72, "b", 34, RED, k, 0.5)
    line(c, X(dm) - 72, Y(val(ACC, dm)) - 58, X(dm) - 4, Y(val(ACC, dm)) + 4, RED, k, 2.5)
    txt(c, "surrender value", X(87), Y(3.1e6), "b", 31, WHITE, a * ap(t, T("surrender value", 0.1)))
    f = a * ap(t, T("after seven"))
    line(c, X(84), 340, X(84), 890, WHITE, f, 2.5, [7, 8])
    txt(c, "after 7 years,", X(84) - 16, 412, "b", 30, WHITE, f, 1)
    txt(c, "no more charge", X(84) - 16, 450, "s", 28, SOFT, f, 1)


def s_forms(c, t, a, t0):
    """the lines `forms` and `step`: one chart, and two sets of cards beside it"""
    T = lambda w, d=0: at("forms", w, d)
    S = lambda w, d=0: at("step", w, d)
    s0 = S("Then comes", -0.45)
    one, two = (
        1 - P(t, s0 - 0.15, s0 + 0.1),
        P(t, s0 + 0.1, s0 + 0.45),
    )  # the first line's part goes, then the second's comes
    head(c, t, a * one, t0, "The low surrender value type", "Half the value is locked")
    head(c, t, a * two, s0 + 0.1, "The low surrender value type", "The last premium opens the lock")
    lk, half, op_ = T("half of that"), T("only the other"), S("the lock opens")
    op = io(P(t, op_, op_ + 0.9))
    X, w = lambda y: 200 + (y - 1) * 37.2, 29
    B, K = 890, 590 / 62e6
    Y = lambda v: B - v * K
    q = a * ap(t, t0 + 0.2)
    grid(c, 190, 1130, Y, ((0, "₩0"), (2e7, "₩20M"), (4e7, "₩40M"), (6e7, "₩60M")), q)
    for y in (1, 5, 10, 15, 20, 25):
        txt(c, str(y), X(y) + w / 2, 930, "r", 24, MUTED, q, 0.5)
    txt(c, "surrender value at the end of each year", 1130, 966, "r", 23, MUTED, q, 1)
    g = P(t, t0 + 0.2, t0 + 1.5) * 20
    boxes, later = [], P(t, op_ + 0.7, op_ + 2.0) * 5
    for y in range(1, 26):
        v = VAL[12 * y] * K
        e = out(clamp(g - y + 1)) if y <= 20 else out(clamp(later - (y - 21)))
        h = v * e
        if y > 20:
            rect(c, X(y), B - v, w, v, LINE, q * 0.3, 4)
            rect(c, X(y), B - h, w, h, TEAL, a, 4)
            continue
        cut = h / 2 * (1 - (op if y == 20 else 0))  # the locked part
        m_ = io(P(t, lk, lk + 0.6))
        rect(c, X(y), B - h, w, h, WHITE, q * 0.5 * (1 - m_), 4)
        rect(c, X(y), B - h + cut, w, h - cut, TEAL, q * m_, 4)
        boxes.append((X(y), B - h, w, cut))
    locked(c, boxes, q * io(P(t, lk, lk + 0.6)))
    z = ap(t, lk + 0.2)
    yl = Y(VAL[12 * 13])
    f = a * z * one
    line(c, X(13) + w / 2, yl - 60, X(13) + w / 2, yl + 30, WHITE, f, 2.5)
    padlock(c, X(13) + w / 2, yl - 104, 76, WHITE, f)
    txt(c, "locked", X(13) - 44, yl - 92, "b", 36, WHITE, f, 1)
    pill(c, X(16), B - 84, "paid", TEAL, a * ap(t, half), 28)
    # the lock at the last premium
    yt = Y(VAL[M])
    f = a * two
    line(c, X(20) + w / 2, 286, X(20) + w / 2, yt - 8, WHITE, f * 0.8, 2.5, [7, 8])
    txt(c, "the last premium", X(20) + w / 2, 268, "s", 28, AMBER, f, 0.5)
    padlock(c, X(20) - 58, yt - 10, 66, mix(WHITE, TEAL, op), f, op)
    sparkle(c, X(20) + w / 2, yt, 56 * math.sin(math.pi * P(t, op_ + 0.2, op_ + 1.2)), WHITE, a)
    # the cards of the first line
    f0 = a * one
    f = ap(t, T("In return")) * f0
    card(c, 1210, 232, 614, 334, AMBER, f, 20)
    txt(c, "The premium, a month", 1246, 290, "b", 36, WHITE, f)
    for j, (n, v, w_, col) in enumerate(
        (("A policy that pays in full", FULL, "In return", SOFT), ("This policy", HALF, "the policy costs", AMBER))
    ):
        g = ap(t, T(w_)) * f0
        e = io(P(t, T(w_), T(w_, 0.8)))
        txt(c, n, 1246, 350 + j * 98, "r", 28, SOFT, g)
        txt(c, won(v), 1788, 350 + j * 98, "s", 34, col, g, 1)
        rect(c, 1246, 366 + j * 98, 542 * v / FULL * e, 26, AMBER if j else DIM, g, 5)
    txt(c, "−10%", 1246 + 542 * 0.9 + 8, 484, "b", 27, WHITE, ap(t, T("ten percent")) * f0)
    txt(
        c,
        "Insurers show it for comparison, and don’t sell it.",
        1246,
        540,
        "r",
        23,
        MUTED,
        ap(t, T("than one", 0.1)) * f0,
    )
    f = ap(t, T("Other types")) * f0
    card(c, 1210, 596, 614, 300, WHITE, f, 20)
    wrap(c, ["The no surrender", "value type"], 1246, 654, "b", 36, WHITE, f)
    g = ap(t, T("lock up all")) * f0
    wrap(c, ["All of it is locked", "until the last", "premium."], 1246, 764, "r", 29, SOFT, g)
    e = io(P(t, T("lock up all", -0.2), T("lock up all", 0.7)))
    bars = [
        (1560 + k * 24, 866 - VAL[24 * (k + 1)] * 3.9e-6 * e, 19, VAL[24 * (k + 1)] * 3.9e-6 * e) for k in range(10)
    ]
    locked(c, bars, f)
    line(c, 1552, 867, 1802, 867, MUTED, f, 2)
    padlock(c, 1626, 752, 58, WHITE, g)
    # the cards of the second line: a month before, and with the last premium
    f = a * two
    card(c, 1210, 232, 614, 664, LINE, f, 20)
    K2, w2 = 440 / VAL[M], 200
    for j, (x, n1, n2, d, s) in enumerate(
        (
            (1262, "One month earlier", f"{M - 1} premiums paid", M - 1, s0 + 0.5),
            (1572, "Now", f"all {M} premiums paid", M, op_),
        )
    ):
        g = a * ap(t, s)
        h = VAL[d] * K2
        e = op if j else 0
        cut = h / 2 * (1 - e)
        rect(c, x, 786 - h + cut, w2, h - cut, TEAL, g, 8)
        locked(c, [(x, 786 - h, w2, cut)], g)
        padlock(c, x + w2 / 2, 786 - h * 0.75 + 6, 66, WHITE if j == 0 else INK, g, e)
        txt(c, n1, x + w2 / 2, 830, "b", 31, WHITE, g, 0.5)
        txt(c, n2, x + w2 / 2, 866, "r", 25, SOFT, g, 0.5)
    for x, v, s in ((1262, CV[M - 1], S("from twenty-six")), (1572, CV[M], S("to fifty-two"))):
        g = a * ap(t, s)
        txt(c, f"₩{v / 1e6:.0f}", x + w2 / 2, 706, "b", 62, INK, g, 0.5)
        txt(c, "million", x + w2 / 2, 750, "b", 34, INK, g, 0.5)
    f = a * ap(t, S("doubles"))
    txt(c, "× 2", 1517, 560, "b", 52, WHITE, f, 0.5)
    arrow(c, 1480, 590, 1554, 590, WHITE, f, 4)


def s_refund(c, t, a, t0):
    T = lambda w, d=0: at("refund", w, d)
    head(c, t, a, t0, "What comes back", "The value against the premiums paid")
    sell = T("Policies like")
    sh = io(P(t, sell - 0.3, sell + 0.6))  # the bars make room for a second chart
    K = lerp(1560, 850, sh) / D["paid"]["full"]
    txt(c, "premiums paid", 96, 256, "s", 30, AMBER, a * ap(t, t0 + 0.3))
    txt(
        c,
        "surrender value",
        96 + tw("premiums paid", "s", 30) + 40,
        256,
        "s",
        30,
        TEAL,
        a * ap(t, T("A month earlier")),
    )
    for j, (n, pd, v, p0, p1, p2) in enumerate(
        (
            (
                "This policy, a month earlier",
                D["paid"]["before"],
                CV[M - 1],
                T("with the premiums"),
                T("A month"),
                T("forty-seven"),
            ),
            (
                "This policy, after the last premium",
                D["paid"]["half"],
                CV[M],
                T("Now it's", -0.2),
                T("Now it's"),
                T("ninety-four", -0.1),
            ),
            (
                "The policy that pays in full",
                D["paid"]["full"],
                VAL[M],
                T("The policy that"),
                T("would give"),
                T("only eighty"),
            ),
        )
    ):
        y = 318 + j * 226
        f = a * ap(t, p0)
        txt(c, n, 96, y, "b", 34, WHITE, f)
        e = io(P(t, p0, p0 + 0.8))
        rect(c, 96, y + 20, pd * K * e, 48, AMBER, f, 7)
        txt(c, won(pd), 112, y + 54, "b", 28, INK, a * P(e, 0.8, 1))
        e = io(P(t, p1, p1 + 0.9))
        g = a * ap(t, p1)
        rect(c, 96, y + 76, pd * K, 76, TEAL, g * 0.14, 8)
        rect(c, 96, y + 76, v * K * e, 76, TEAL, g, 8)
        txt(c, won(v), 112, y + 124, "b", 28, INK, a * P(e, 0.8, 1))
        txt(c, f"{100 * v / pd:.0f}%", 96 + v * K - 18, y + 133, "b", 54, INK, a * ap(t, p2, 0.3), 1)
        f = a * ap(t, T("because it costs")) * (j == 2)
        x0, x1 = 96 + D["paid"]["half"] * K, 96 + pd * K
        rect(c, x0, y + 20, x1 - x0, 48, WHITE, f * 0.35, 7)
        txt(c, "costs more", x1 + 16, y + 54, "s", 27, WHITE, f * (1 - sh))
    # what these types have become
    f = a * ap(t, sell)
    card(c, 1120, 232, 704, 704, LINE, f, 20)
    wrap(c, ["Low and no surrender value types,", "share of new protection premiums"], 1156, 290, "s", 30, WHITE, f)
    X = lambda k: 1176 + k * 152
    line(c, 1156, 812, 1788, 812, MUTED, f, 2)
    for k, (y, v) in enumerate(SHARE):
        s = T("By 2024", -0.1) + k * 0.45
        e = io(P(t, s, s + 0.7))
        hi = k == 3
        rect(c, X(k), 812 - v * 6 * e, 116, v * 6 * e, TEAL, f * (1 if hi else 0.5), 6)
        txt(c, f"{v:.0f}%", X(k) + 58, 812 - v * 6 - 16, "b", 46 if hi else 34, WHITE, f * P(e, 0.7, 1), 0.5)
        txt(c, y, X(k) + 58, 846, "s", 27, WHITE if hi else SOFT, f, 0.5)
    txt(c, "first half", X(3) + 58, 873, "r", 22, SOFT, f, 0.5)
    txt(c, "First premiums. Financial Services Commission, Nov 2024", 1156, 914, "r", 21, MUTED, f)


def s_stop(c, t, a, t0):
    T = lambda w, d=0: at("stop", w, d)
    head(c, t, a, t0, "If the premiums stop", "Two ways to stop, two endings")
    stop, note, late, end = T("he stops"), T("The insurer sends"), T("At least"), T("the policy ends")
    dis, wv, cnt, op_ = T("But if a serious"), T("the premiums are"), T("They count"), T("and the lock")
    X = lambda y: 372 + (y - 1) * 46.5
    w = 39
    for k, (y0, n, l, s) in enumerate(
        (
            (236, "He stops paying", "in year 10, for example", stop),
            (610, "A serious disability", "rated at 50% or more", dis),
        )
    ):
        f = a * ap(t, t0 + 0.2 + 0.1 * k) * (1 if k == 0 else lerp(0.3, 1, P(t, dis - 0.2, dis + 0.3)))
        card(c, 96, y0, 1728, 326, LINE, f, 20)
        txt(c, n, 128, y0 + 62, "b", 36, WHITE, f)
        txt(c, l, 128, y0 + 100, "r", 26, SOFT, f)
        txt(c, "Premiums", 340, y0 + 168, "s", 27, AMBER, f, 1)
        yb = y0 + 138
        paid = 9 * P(t, t0 + 0.3, stop) if k == 0 else 9 * P(t, dis - 0.1, dis + 0.9)
        for y in range(1, 21):
            rect(c, X(y), yb, w, 44, LINE, f * 0.5 * (1 - 0.85 * P(t, end - 0.2, end + 0.3) * (k == 0 and y > 10)), 6)
            if y <= 9:
                rect(c, X(y), yb, w, 44, AMBER, a * out(clamp(paid - y + 1)), 6)
        for y in (1, 5, 10, 15, 20):
            txt(c, str(y), X(y) + w / 2, yb + 76, "r", 22, MUTED, f, 0.5)
        txt(c, "year", 340, yb + 76, "r", 22, MUTED, f, 1)
    # he stops: the notice, and the end
    yb = 236 + 138
    f = a * ap(t, stop)
    rect(c, X(10), yb, w, 44, RED, f, 6, 4)
    f = a * ap(t, note)
    x0, y0 = X(10) - 6, 268
    rect(c, x0, y0, 62, 42, WHITE, f, 5, 3.5)
    poly(c, [(x0 + 3, y0 + 4), (x0 + 31, y0 + 25), (x0 + 59, y0 + 4)], WHITE, f, 3.5)
    line(c, X(10) + w / 2, y0 + 48, X(10) + w / 2, yb - 6, WHITE, f, 2.5)
    txt(c, "a notice", x0 + 80, y0 + 32, "s", 30, WHITE, f)
    f = a * ap(t, late)
    for k in range(14):
        z = ap(t, late + k * 0.09, 0.25)
        circ(c, x0 + 252 + k * 17.6, y0 + 50, 6 * z, SOFT, a * z)
    txt(c, "14 days or more", x0 + 244, y0 + 32, "s", 30, WHITE, a * ap(t, T("fourteen")))
    f = a * ap(t, end)
    line(c, X(11) - 4, yb - 14, X(11) - 4, yb + 58, RED, f, 6)
    txt(c, "The policy ends", X(11) + 14, yb + 33, "b", 32, RED, f)
    f = a * ap(t, end + 0.9)
    txt(c, "He can ask to bring it back within three years.", X(1), 236 + 290, "r", 25, SOFT, f)
    # a disability: the rest is waived
    yb = 610 + 138
    f = a * ap(t, dis + 0.5)
    line(c, X(10) - 4, yb - 54, X(10) - 4, yb + 58, PURPLE, f, 6)
    for y in range(10, 21):
        z = ap(t, wv + (y - 10) * 0.06, 0.3)
        rect(c, X(y), yb + 2, w, 40, PURPLE, a * z, 6, 3.5)
        check(c, X(y) + w / 2, yb + 22, 9, PURPLE, a * ap(t, cnt + (y - 10) * 0.05, 0.3), 1, 4)
    f = a * ap(t, wv)
    txt(c, "waived", X(10) + 14, yb - 28, "b", 32, PURPLE, f)
    txt(c, ", and counted as paid", X(10) + 14 + tw("waived", "b", 32), yb - 28, "b", 32, WHITE, a * ap(t, cnt))
    txt(c, "The policy goes on, without premiums.", X(1), 610 + 290, "r", 25, SOFT, a * ap(t, wv + 0.6))
    # what the value becomes
    op = io(P(t, op_, op_ + 0.9))
    for k, (y0, s) in enumerate(((236, end), (610, cnt + 0.4))):
        f = a * ap(t, s)
        x, y, bw, bh = 1400, y0 + 128, 388, 64
        line(c, 1356, y0 + 34, 1356, y0 + 292, LINE, a * ap(t, t0 + 0.2 if k == 0 else dis - 0.2), 2)
        txt(c, "Surrender value" if k == 0 else "After year 20", x, y0 + 96, "s", 28, SOFT, f)
        e = op if k else 0
        rect(c, x, y, bw * lerp(0.5, 1, e), bh, TEAL, f, 8)
        locked(c, [(x + bw * lerp(0.5, 1, e), y, bw * (0.5 - 0.5 * e), bh)], f)
        padlock(c, x + bw * 0.75, y + 39, 36, INK if e > 0.5 else WHITE, f, e)
        txt(c, "half is paid", x, y + 106, "s", 26, TEAL, f * (1 - P(e, 0, 0.3)))
        txt(c, "half stays locked", x + bw, y + 106, "s", 26, WHITE, f * (1 if k == 0 else 1 - P(e, 0, 0.3)), 1)
        if k:
            txt(c, "all of it is paid", x, y + 106, "s", 26, TEAL, f * P(e, 0.7, 1))


CSVS = ["model_point_table", "mort_table", "lapse_table"]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "WholeLife_KR_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 652, 128, "built with modelx", TEAL, f, 25)
    pp = []
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.2, da + 0.55 + i * 0.2))
        y = 394 + i * 150
        card(c, 96, y, 380, 68, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 43, "m", 24, SOFT, f)
        pts = [(478, y + 34), (560, y + 34), (638, 578)]
        pp.append((pts, t + i * 0.13, AMBER, f * 0.9 * P(t, da + 0.25, da + 0.6), 3, 0.6, 6))
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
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
    pp, cards = [], []
    for i, (n, l1, l2) in enumerate(
        (
            (1, "Low surrender value", "male 40, ₩100,000,000"),
            (2, "Pays in full", "male 40, ₩100,000,000"),
            (3, "No surrender value", "male 40, ₩100,000,000"),
            (7, "With a premium waiver", "male 45, ₩100,000,000"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 240 + i * 176
        pp.append(([(1332, 578), (1390, 578), (1390, y + 80), (1448, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6))
        cards.append((n, l1, l2, f, y))
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    for n, l1, l2, f, y in cards:
        card(c, 1450, y, 374, 160, TEAL, f, 16)
        txt(c, f"Projection[{n}]", 1476, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1476, y + 76, "s", 23, TEAL, f)
        txt(c, l2, 1476, y + 106, "r", 23, SOFT, f)
        k = P(t, mo, mo + 2.0) * 24
        for j in range(24):
            rect(c, 1476 + j * 13.6, y + 122, 9.5, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)


STEP = [
    ("pol_val_pp(59)", "the account as the month opens", Q["open"], "", TEAL, "The account opens"),
    ("prem_net_level_mth_pp()", "the premium, without the part for expenses", Q["prem"], "+", AMBER, "In goes"),
    ("acc_int_rate_mth()", "a month’s interest, at 2.5% a year", Q["int"], "+", LIME, "Interest comes"),
    ("mort_rate_mth(59)", "0.0101% × (the cover − the account)", Q["risk"], "−", RED, "The cost of"),
    ("pol_val_pp(60)", "the account as the month ends", Q["close"], "", TEAL, "That makes"),
    ("surr_chg_pp(60)", "what is left of the charge", Q["charge"], "−", RED, "Take off"),
    ("cv_pp(60)", "× 0.50, the surrender value he’d get", Q["cv"], "", TEAL, "and then the locked"),
]


def s_calc(c, t, a, t0):
    T = lambda w, d=0: at("calc", w, d)
    head(c, t, a, t0, "The model", "The sixtieth month, step by step")
    txt(c, "Projection[1], t = 59", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    on = [T(s[5], -0.1) for s in STEP]
    for i, (n, l, v, sg, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 222 + i * 105
        card(c, 96, y, 930, 93, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 56, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 25, WHITE, f)
        txt(c, l, 186, y + 74, "r", 24, SOFT, f)
        txt(c, f"{sg + ' ' if sg else ''}{v:,.0f}", 1000, y + 61, "b", 40, col, f * h, 1)
    up = lambda i, d=0.8: io(P(t, on[i], on[i] + d))
    q = a * ap(t, t0 + 0.4)
    B = 900
    # close up: what the month adds to the account
    x, w = 1110, 260
    txt(c, "The account, close up", x + w / 2, 236, "s", 28, SOFT, q, 0.5)
    K = 486 / (Q["prem"] + Q["int"])
    k = lambda v: v * K
    hb = 120  # the account that is already there, cut short
    f = a * up(0, 0.5)
    rect(c, x, B - hb, w, hb, TEAL, f * 0.8)
    for dy in (38, 50):  # the cut
        poly(c, [(x - 12 + j * 20.3, B - dy + (6 if j % 2 else -6)) for j in range(15)], (11, 28, 46), f, 7)
    txt(c, won(Q["open"]), x + w / 2, B - 74, "b", 30, INK, f, 0.5)
    top = B - hb
    hp, hi, hr = k(Q["prem"]), k(Q["int"]), k(Q["risk"])
    rect(c, x, top - hp * up(1), w, hp * up(1), AMBER, a, 2)
    txt(c, "+ " + won(Q["prem"]), x + w / 2, top - hp / 2 + 11, "b", 32, INK, a * P(up(1), 0.7, 1), 0.5)
    rect(c, x, top - hp - hi * up(2), w, hi * up(2), LIME, a, 2)
    txt(c, "+ " + won(Q["int"]), x + w / 2, top - hp - (hi - hr) / 2 + 9, "b", 26, INK, a * P(up(2), 0.7, 1), 0.5)
    yt = top - hp - hi
    f = a * up(3, 0.5)
    rect(c, x, yt, w, hr, RED, f, 2)
    txt(c, "− " + won(Q["risk"]), x + w / 2, yt - 14, "b", 28, RED, f, 0.5)
    # the whole account, and what leaving pays
    x2 = 1510
    K2 = 560 / Q["close"]
    f = a * ap(t, on[4])
    txt(c, "For leaving now", x2 + w / 2, 236, "s", 28, SOFT, a * ap(t, on[5]), 0.5)
    h = Q["close"] * K2
    line(c, x + w + 8, yt + hr, x2 - 8, B - h, WHITE, f * (1 - P(t, on[5], on[5] + 0.5)), 2.5, [7, 8])
    line(c, x + w + 8, B, x2 - 8, B, WHITE, f * (1 - P(t, on[5], on[5] + 0.5)), 2.5, [7, 8])
    hc, hv = Q["charge"] * K2, Q["cv"] * K2
    e, g, lk = up(4, 0.7), up(5, 0.6), up(6, 0.7)
    own = h * e - hc * g - hv * lk  # what is left for the owner, step by step
    rect(c, x2, B - own, w, own, TEAL, a, 4)
    txt(
        c,
        won(Q["close"]),
        x2 + w / 2,
        B - h / 2 + 12,
        "b",
        34,
        INK,
        a * P(e, 0.8, 1) * (1 - P(t, on[5], on[5] + 0.3)),
        0.5,
    )
    rect(c, x2, B - h, w, hc * g, RED, a, 4)
    txt(c, "− " + won(Q["charge"]), x2 + w / 2, B - h + hc / 2 + 10, "b", 28, INK, a * P(g, 0.7, 1), 0.5)
    locked(c, [(x2, B - 2 * hv, w, hv * lk)], a)
    padlock(c, x2 + w / 2, B - 1.5 * hv + 6, 78, WHITE, a * P(lk, 0.5, 1))
    f = a * ap(t, T("he'd get"))
    txt(c, "he’d get", x2 + w / 2, B - hv / 2 - 14, "s", 30, INK, f, 0.5)
    txt(c, won(Q["cv"]), x2 + w / 2, B - hv / 2 + 32, "b", 40, INK, f, 0.5)
    line(c, x - 14, B, x2 + w + 14, B, MUTED, q, 2)
    txt(c, "start, and what the month adds", x + w / 2, B + 40, "r", 24, MUTED, q, 0.5)
    txt(c, "the end of the month", x2 + w / 2, B + 40, "r", 24, MUTED, a * ap(t, on[4]), 0.5)


def s_lapse(c, t, a, t0):
    T = lambda w, d=0: at("lapse", w, d)
    head(c, t, a, t0, "The model", "Who would leave just before the step?")
    txt(c, "lapse_rate(t)", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    ten, who, fall, cur, tenth, aft = (
        T("ten percent"),
        T("But who"),
        T("So the rate"),
        T("along a curve"),
        T("to a tenth"),
        T("After that"),
    )
    X, w = lambda y: 200 + (y - 1) * 62.8, 50
    B, K = 690, 370 / 0.10
    R = D["lapse"]
    q = a * ap(t, t0 + 0.2)
    grid(c, 190, 1824, lambda v: B - v * K, ((0, "0%"), (0.05, "5%"), (0.10, "10%")), q)
    txt(c, "Owners who leave, a year", 200, 248, "s", 28, PINK, q)
    k = month_at(
        t, [(ten - 0.2, 0), (ten + 0.5, 1), (fall, 1), (tenth, 19), (tenth + 0.6, 20), (aft, 20), (aft + 1.3, 26)]
    )
    for y in range(1, 27):
        e = out(clamp(k - y + 1))
        h = R[y - 1] * K
        rect(c, X(y), B - h * e, w, h * e, PINK, a, 4)
        s = f"{100 * R[y - 1]:.1f}%"
        big = y in (1, 20)
        drop = (R[y - 2] - R[y - 1]) * K if 1 < y <= 20 else 0  # the curve comes down from the bar before
        txt(
            c,
            s,
            X(y) + w / 2,
            B - h - 14 - 0.44 * drop,
            "b" if big else "s",
            30 if big else 21,
            WHITE if big else SOFT,
            a * P(e, 0.6, 1),
            0.5,
        )
    f = a * ap(t, cur)
    L = [(X(y) + w / 2, B - R[y - 1] * K) for y in range(1, 21)]
    poly(c, L, WHITE, f * 0.9, 4, io(P(t, cur, tenth)))
    f = a * ap(t, cur + 0.2)
    txt(c, "The supervisor’s standard curve", 800, 363, "b", 36, WHITE, f)
    txt(c, "Until the last premium, each year’s rate is 78% of the one before.", 800, 406, "r", 27, SOFT, f)
    txt(c, "Shape and end points: Financial Services Commission, November 2024", 800, 446, "r", 23, MUTED, f)
    txt(c, "The 10% at the start is krlib’s choice, from one insurer’s published range", 800, 479, "r", 23, MUTED, f)
    # the value underneath, which doubles
    y1, K2 = 916, 150 / 60e6
    txt(c, "Surrender value", 200, 752, "s", 28, TEAL, q)
    boxes = []
    for y in range(1, 27):
        v = VAL[12 * y] * K2
        e = out(P(t, t0 + 0.3 + y * 0.03, t0 + 0.8 + y * 0.03))
        cut = 0 if y >= 20 else v / 2
        hi = 1 if y in (19, 20) else lerp(1, 0.55, P(t, who, who + 0.3))
        rect(c, X(y), y1 - (v - cut) * e, w, (v - cut) * e, TEAL, q * hi * 0.9, 4)
        boxes.append((X(y), y1 - v * e, w, cut * e))
        txt(c, str(y), X(y) + w / 2, 950, "r", 22, MUTED, q, 0.5)
    locked(c, boxes, q * 0.8)
    f = a * ap(t, who)
    rect(c, X(19) - 7, 744, X(20) + w - X(19) + 14, 178, WHITE, f, 10, 3)
    g = f * (1 - P(t, tenth - 1.6, tenth - 1.2))  # gone before the bars get there
    line(c, X(19) + w, 744, X(19) + w, 640, WHITE, g, 2.5)
    txt(c, "why leave now?", X(19) + w, 620, "b", 32, WHITE, g, 0.5)
    txt(c, "policy year", 1824, 982, "r", 22, MUTED, q, 1)


def s_months(c, t, a, t0):
    T = lambda w, d=0: at("months", w, d)
    head(c, t, a, t0, "The model", "The months around the step")
    txt(c, "Projection[1], t = 236 to 243", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    N0, n, w = 236, 8, 150
    X = lambda m: 478 + m * 168
    q = a * ap(t, t0 + 0.3)
    run, last, dbl, nxt, none, eight, wait, more = (
        T("Now run"),
        T("The last premium"),
        T("the value doubles"),
        T("A month later"),
        T("there is no"),
        T("eight times"),
        T("They have"),
        T("more goes out"),
    )
    # when each column is worked out, and the four later ones in turn
    when = [run + 0.3, run + 0.8, run + 1.3, last, nxt] + [T("From here on") + 0.5 * k for k in range(3)]
    hi = max([m for m in range(n) if t >= when[m]] or [0])
    for x0, x1, l, col in ((X(0), X(3) + w, "policy year 20", AMBER), (X(4), X(7) + w, "policy year 21", MUTED)):
        line(c, x0, 958, x1, 958, col, q, 4)
        txt(c, l, (x0 + x1) / 2, 987, "s", 23, col if col == AMBER else SOFT, q, 0.5)
    rows = (
        (220, 90, "Premiums", "for each policy sold", AMBER, last),
        (320, 150, "Surrender value", "₩ million, end of the month", TEAL, dbl),
        (480, 126, "Owners who leave", "of 100,000 policies sold", PINK, eight),
        (616, 130, "Paid to them", "for each policy sold", TEAL, wait),
        (756, 150, "Net cash flow", "for each policy sold", WHITE, more),
    )
    for y, h, l, l2, col, tt in rows:
        rect(c, 96, y, 1728, h, PANEL, q * 0.75, 16)
        f = q * lerp(0.55, 1, P(t, tt - 0.2, tt + 0.2))
        txt(c, l, 126, y + h / 2 - 2, "b", 33, col, f)
        txt(c, l2, 126, y + h / 2 + 32, "r", 24, SOFT, f)
    rect(c, X(hi) - 7, 214, w + 14, 698, WHITE, q * 0.08, 12)
    line(c, X(0) - 6, 822, X(7) + w + 6, 822, MUTED, q * 0.7, 1.5)
    for m in range(n):
        i, x = N0 + m, X(m)
        now = m == hi
        txt(c, str(i), x + w / 2, 941, "M" if now else "m", 25, WHITE if now else MUTED, q, 0.5)
        e = lambda d=0.0: ap(t, when[m] + d, 0.5)
        # the premiums
        if i < M:
            rect(c, x, 238, w, 56, AMBER, a * e(), 9)
            txt(c, won(CF["prem"][i]), x + w / 2, 276, "b", 27, INK, a * e(), 0.5)
        else:
            txt(c, "none", x + w / 2, 275, "s", 26, MUTED, a * ap(t, none if m == 4 else when[m]), 0.5)
        # the surrender value at the end of the month
        v = CV[i + 1] / 1e6
        g = io(P(t, dbl, dbl + 0.7)) if m == 3 else 1
        h = v * 1.9 * lerp(0.5, 1, g) * e(0.1)
        rect(c, x + 20, 458 - h, w - 40, h, TEAL, a, 6)
        if m < 4:
            cut = VAL[i + 1] / 1e6 * 1.9 / 2 * (1 - (g if m == 3 else 0)) * e(0.1)
            locked(c, [(x + 20, 458 - h - cut, w - 40, cut)], a)
        txt(c, f"{v * lerp(0.5, 1, g):.1f}", x + w / 2, 458 - 14, "b", 28, INK, a * e(0.2), 0.5)
        # those who leave, and what they get
        z = ap(t, eight, 0.5) if m == 4 else e(0.25)
        k = CF["left"][i] * 1e5
        rect(c, x + 20, 594 - k * 1.75 * z, w - 40, k * 1.75 * z, PINK, a, 4)
        txt(c, f"{k:.0f}", x + w / 2, 594 - k * 1.75 - 10, "b", 28, WHITE, a * z, 0.5)
        z = ap(t, wait, 0.5) if m == 4 else e(0.4) if m != 3 else ap(t, dbl + 0.5, 0.5)
        k = CF["surr"][i]
        h = k / CF["surr"][M] * 66
        rect(c, x + 20, 734 - h * z, w - 40, h * z, TEAL, a, 4)
        txt(c, won(k), x + w / 2, 734 - h - 11, "b", 27, WHITE, a * z, 0.5)
        # the net
        z = ap(t, more, 0.5) if m == 4 else e(0.55) if m != 3 else ap(t, dbl + 0.8, 0.5)
        v = CF["net"][i]
        h = abs(v) / 1.03e5 * 52 * z
        rect(c, x + 20, 822 - h if v > 0 else 822, w - 40, h, WHITE if v > 0 else RED, a * 0.9, 4)
        if v > 0:
            txt(c, "+" + won(v), x + w / 2, 858, "b", 26, WHITE, a * z, 0.5)
        else:
            txt(c, won(v), x + w / 2, 882, "b", 26, RED, a * z, 0.5)
    z = P(t, dbl, dbl + 0.9)
    sparkle(c, X(3) + w - 14, 458 - 99, 44 * math.sin(math.pi * z), WHITE, a)
    txt(c, "t", 448, 941, "m", 25, MUTED, q, 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    m0, r0 = 234, 240
    nx = T("starts from there", -0.35)
    s0, s1 = T("And so it goes", -0.1), T("twelve", 0.5)
    L_ = r0 + 1 + (N - r0 - 2) * io(P(t, s0, s1)) ** 1.7
    s = max(m0, L_ - 9)
    last = min(N - 1, int(L_ + 1e-6)) if t > nx else r0
    RH, Y = 62, 306
    cols = [
        ("t", 170, WHITE),
        ("age", 248, SOFT),
        ("in force", 400, WHITE),
        ("surrender value", 634, TEAL),
        ("deaths", 772, BLUE),
        ("surrenders", 948, TEAL),
        ("net cash flow", 1144, WHITE),
    ]
    card(c, 96, 226, 1068, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1148, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1068, 630))
    y = Y + (r0 - s) * RH + 42
    for i in range(max(0, int(s) - 1), last + 1):
        yy = Y + (i - s) * RH + 42
        big = i == r0
        vis = q * (ap(t, nx + 0.2, 0.3) if i == r0 + 1 else 1)
        if big:
            rect(c, 104, yy - 41, 1052, RH - 4, TEAL, q * 0.2, 8)
        row = (  # in the last month everyone who is left dies, so there is no surrender value
            f"{i:,}",
            str(40 + i // 12),
            f"{CF['pif'][i]:.4f}",
            f"{CV[i + 1]:,.0f}" if i < N - 1 else "–",
            f"{CF['death'][i]:,.0f}",
            f"{CF['surr'][i]:,.0f}",
            f"{CF['net'][i]:,.0f}".replace("-0", "0").replace("-", "−"),
        )
        for (n, x, col), v in zip(cols, row):
            txt(c, v, x, yy, "M" if big and n in ("surrenders", "net cash flow") else "m", 25, col, vis, 1)
    f = a * (1 - P(t, s0 + 0.5, s0 + 0.9))
    ln = P(t, T("starts from there", -0.3), T("starts from there", 0.4))
    poly(c, [(408, y - 8), (428, y - 8), (428, y + RH - 8), (414, y + RH - 8)], WHITE, f, 3.5, ln)
    rect(c, 300, y + RH - 34, 110, 46, WHITE, f * P(ln, 0.7, 1), 8, 3)
    c.restore()  # those who stay are next month's policies in force
    X = lambda g: 1330 + (g - 40) / 76 * 494
    F_ = lambda v: 850 - v / 1.1e8 * 430
    e = a * ap(t, t0 + 0.4)
    txt(c, f"{last + 1:,}", 1824, 326, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 372, "r", 28, MUTED, e, 1)
    grid(c, 1330, 1824, F_, ((0, "₩0"), (5e7, "₩50M"), (1e8, "₩100M")), e, 22)
    marks(c, X, 884, (40, 60, 80, 100, 115), e)
    k = last + 1
    line(c, X(40), F_(SA), X(40 + k / 12), F_(SA), BLUE, e, 5)
    V = [(X(40 + d / 12), F_(CV[d])) for d in range(0, k, 1)]
    area(c, V, [(p[0], 850) for p in V], TEAL, e * 0.22)
    poly(c, V, TEAL, e, 5)
    circ(c, X(40 + k / 12), F_(SA), 8, BLUE, e)
    circ(c, *V[-1], 8, TEAL, e)
    txt(c, "Death benefit", 1342, F_(SA) - 16, "s", 25, BLUE, e)
    txt(c, "Surrender value", 1812, 820, "s", 25, WHITE, e * P(last, 480, 620), 1)
    f = a * ap(t, T("where the mortality"))
    z = P(t, T("where the mortality"), T("where the mortality", 1.0))
    line(c, X(116), F_(SA) - 30, X(116), 850, WHITE, f, 2.5, [7, 8])
    circ(c, X(116), F_(SA), 12 + 34 * z, WHITE, f * (1 - z), 4)
    txt(c, "115, the last age in the mortality table", 1824, 934, "r", 25, SOFT, f, 1)


def _fates():
    """what becomes of each of a thousand policies before the last premium: (the month it ends, how) or None.
    The places are random. The numbers, and the months, follow the model's expected counts."""
    out_, cells = [None] * 1000, list(range(1000))
    random.Random(7).shuffle(cells)
    for k in ("left", "dead"):
        total, n = 0.0, 0
        for m in range(M):
            total += 1000 * CF[k][m]
            while n + 0.5 < total:
                out_[cells.pop()] = (m, k)
                n += 1
    return out_


FATE = _fates()
LEFT = [sum(1000 * v for v in CF["left"][12 * y : 12 * y + 12]) for y in range(20)]


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies, until the step")
    five, die, stay, op_ = T("most of them", 0.9), T("and twenty-nine"), T("Five hundred"), T("when the lock")
    go = T("Before the step")
    m = month_at(t, [(go, 0), (five, 60), (die + 0.2, 180), (stay, M)])
    q = a * ap(t, t0 + 0.2)
    op = io(P(t, op_, op_ + 0.9))
    for i, v in enumerate(FATE):
        y, x = divmod(i, 40)
        px, py = 96 + x * 24.4, 240 + y * 26.6
        s = ap(t, t0 + 0.2 + (x + y) * 0.012, 0.3)
        gone = P(m, v[0], v[0] + 2.5) if v and m > 0 else 0
        rect(
            c,
            px,
            py,
            18.5,
            20.5,
            mix(TEAL, WHITE, 0.25 * math.sin(math.pi * op)),
            a * s * (1 - gone) * lerp(0.75, 1, op),
            4,
        )
        if gone:
            col = PINK if v[1] == "left" else BLUE
            rect(c, px, py, 18.5, 20.5, col, a * gone * (0.42 if v[1] == "left" else 1), 4)
    n = {k: sum(1 for v in FATE if v and v[1] == k and v[0] < m) for k in ("left", "dead")}
    yr = min(20, int(m / 12 - 1e-6) + 1)
    txt(c, "Year", 1824 - tw(str(yr), "b", 72) - 20, 142, "r", 34, MUTED, q, 1)
    txt(c, str(yr), 1824, 146, "b", 72, WHITE, q, 1)
    for k, (v, l, l2, col, s) in enumerate(
        (
            (n["left"], "owners leave", "and get half the value, or nothing", PINK, go),
            (n["dead"], "die", "and the family gets the full cover", BLUE, go + 0.15),
            (1000 - n["left"] - n["dead"], "are still there", "", TEAL, t0 + 0.4),
        )
    ):
        y = 292 + k * 116
        f = a * ap(t, s)
        hot = {
            0: P(t, T("three hundred"), T("three hundred", 0.3)),
            1: P(t, die, die + 0.3),
            2: P(t, stay, stay + 0.3),
        }[k]
        rect(c, 1130, y - 46, 14, 78, col, f, 6)
        txt(c, f"{v:,}", 1342, y + 14, "b", 66, mix(SOFT, WHITE, hot), f, 1)
        txt(c, l, 1368, y - 8 if l2 else y + 12, "b", 36, col, f)
        txt(c, l2, 1370, y + 26, "r", 25, SOFT, f)
    f = a * ap(t, op_)
    padlock(c, 1692, 292 + 232 + 4, 62, TEAL, f, op)
    sparkle(c, 1746, 292 + 196, 30 * math.sin(math.pi * P(op, 0.2, 1)), WHITE, a)
    # when they leave
    f = a * ap(t, go)
    card(c, 1130, 606, 694, 300, LINE, f, 18)
    txt(c, "Owners who leave, year by year", 1160, 652, "s", 27, SOFT, f)
    X = lambda y: 1162 + y * 32
    line(c, 1158, 862, 1804, 862, MUTED, f, 2)
    for y in range(20):
        h = LEFT[y] * 1.62 * clamp(m / 12 - y)
        rect(c, X(y), 862 - h, 24, h, PINK, a * (1 if y < 5 else 0.6), 3)
    for y in (1, 5, 10, 15, 20):
        txt(c, str(y), X(y - 1) + 12, 890, "r", 21, MUTED, f, 0.5)
    f = a * ap(t, five)
    line(c, X(0), 682, X(4) + 24, 682, WHITE, f, 3)
    txt(c, "287 in the first five years", X(5) + 4, 692, "b", 29, WHITE, f)


YR = {
    k: [sum(CF[k][i * 12 : i * 12 + 12]) for i in range(N // 12)]
    for k in ("prem", "death", "surr", "exp", "comm", "net")
}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    n = N // 12
    X0, BW = 200, 1624 / n
    X = lambda i: X0 + i * BW
    q = a * ap(t, t0 + 0.2)
    K, Z = 250 / 2.65e6, 520
    for v in (2e6, 1e6, 0, -1e6, -2e6, -3e6):
        line(c, X0, Z - v * K, X(n), Z - v * K, LINE if v else MUTED, q, 1.2 if v else 2)
        txt(
            c,
            f"{'−' if v < 0 else ''}₩{abs(v) / 1e6:.0f}M" if v else "₩0",
            X0 - 14,
            Z - v * K + 8,
            "r",
            22,
            MUTED,
            q,
            1,
        )
    st, com, pr, aft, n94 = (
        T("each policy starts"),
        T("mostly commission"),
        T("Then premiums"),
        T("And after that"),
        T("Ninety-four"),
    )
    less = 1 - 0.6 * P(t, n94, n94 + 0.4)
    for i in range(n):
        x, w = X(i) + 2, BW - 4
        h = YR["prem"][i] * K * out(P(t, pr + i * 0.07, pr + i * 0.07 + 0.5))
        rect(c, x, Z - h, w, h, AMBER, a * less, 2)
        y = Z
        for k, col, s in (
            ("comm", SOFT, st if i == 0 else pr + i * 0.07),
            ("exp", DIM, st + 0.1 if i == 0 else pr + i * 0.07),
            ("surr", TEAL, pr + i * 0.07 if i < 20 else aft + (i - 20) * 0.025),
            ("death", BLUE, pr + i * 0.07 if i < 20 else aft + (i - 20) * 0.025),
        ):
            v = YR[k][i] * K * out(P(t, s, s + 0.5))
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - 1), col, a * (1 if k == "death" and i >= 20 else less), 2)
            y += v
    f = a * ap(t, pr)
    line(c, X(20), 262, X(20), 880, WHITE, f * 0.7, 2.5, [7, 8])
    txt(c, "the last premium", X(20) + 14, 284, "s", 28, AMBER, f)
    for l, col, s, x in (
        ("Premiums", AMBER, pr, 760),
        ("Death claims", BLUE, aft, 950),
        ("Surrenders", TEAL, aft, 1184),
        ("Commission", SOFT, com, 1394),
        ("Expenses", DIM, com, 1620),
    ):
        key(c, x, 366, l, col, a * ap(t, s))
    # the first month
    f = a * ap(t, T("almost three")) * less
    txt(c, "The first month", X(1) + 22, 742, "s", 28, SOFT, f)
    txt(c, won(CF["net"][0]), X(1) + 22, 788, "b", 44, WHITE, f)
    f = a * ap(t, com) * less
    txt(c, won(CF["comm"][0]) + " is commission", X(1) + 22, 840, "r", 26, SOFT, f)
    # the claims after the last premium
    f = a * ap(t, n94)
    e = io(P(t, n94, n94 + 0.9))
    yb = 726
    line(c, X(20), yb, lerp(X(20), X(n), e), yb, BLUE, f, 5)
    line(c, X(20), yb - 12, X(20), yb + 2, BLUE, f, 5)
    line(c, X(n), yb - 12, X(n), yb + 2, BLUE, f * P(e, 0.95, 1), 5)
    txt(c, f"{100 * sum(YR['death'][20:]) / sum(YR['death']):.0f}%", X(48), yb + 68, "b", 66, BLUE, f, 0.5)
    txt(c, "of the death claims come after the last premium", X(48), yb + 120, "r", 29, SOFT, f, 0.5)
    for y_ in (1, 10, 20, 30, 40, 50, 60, 70, 76):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 928, "r", 23, MUTED, q, 0.5)
    txt(c, "policy year", X(n), 964, "r", 22, MUTED, q, 1)
    txt(c, "Projection[1], expected amounts a year for one policy sold, undiscounted", X0, 964, "r", 22, MUTED, q)


def s_whatif(c, t, a, t0):
    T = lambda w, d=0: at("whatif", w, d)
    head(c, t, a, t0, "The results", "What if four percent left every year?")
    sup, only, give, later, looks, curve, full = (
        T("four percent"),
        T("Then only"),
        T("Those who leave"),
        T("and the later"),
        T("So in today"),
        T("On the supervisor"),
        T("For the policy that"),
    )
    q = a * ap(t, t0 + 0.2)
    # how many are still there
    X, Y = lambda m: 196 + m / M * 660, lambda v: 880 - v * 560
    txt(c, "Policies still there, of 1,000", 96, 258, "s", 30, WHITE, q)
    grid(c, 196, 880, Y, ((0, "0"), (0.25, "250"), (0.5, "500"), (0.75, "750"), (1, "1,000")), q)
    marks(c, lambda y: X(12 * y), 918, (0, 5, 10, 15, 20), q, "years since the start")
    A_, F_ = CF["pif"][: M + 1], D["flat"]["pif"]
    for L, col, s0, s1, l, n in (
        (A_, TEAL, t0 + 0.4, t0 + 1.6, "the supervisor’s curve", 595),
        (F_, PINK, sup, only + 0.9, "4% every year", 422),
    ):
        e = io(P(t, s0, s1))
        k = max(2, int(e * M) + 1)
        p = [(X(m), Y(L[m])) for m in range(0, k)]
        poly(c, p, col, a, 7)
        if e > 0:
            circ(c, *p[-1], 9, col, a)
        f = a * P(e, 0.95, 1)
        txt(c, str(n), X(M) + 24, Y(L[M]) + 16, "b", 46, col, f)
    txt(c, "the supervisor’s curve", X(8), Y(A_[70]) + 66, "s", 28, TEAL, a * ap(t, t0 + 1.0))
    txt(c, "4% every year", X(92), Y(F_[92]) - 30, "s", 28, PINK, a * ap(t, sup + 0.5))
    # what those who leave give up
    f = a * ap(t, give - 0.1) * (1 - P(t, looks - 0.3, looks))
    txt(c, "What leaving gives up", 1066, 284, "b", 34, WHITE, f)
    txt(c, "the locked half, by the year he leaves", 1066, 324, "r", 27, SOFT, f)
    bx = []
    for y in range(1, 20):
        h = VAL[12 * y] / 2 * 440 / 25e6 * out(P(t, give + y * 0.1, give + y * 0.1 + 0.5))
        bx.append((1066 + (y - 1) * 38, 850 - h, 30, h))
    locked(c, bx, f * 1.5)
    line(c, 1060, 850, 1788, 850, MUTED, f, 2)
    for y in (1, 5, 10, 15, 19):
        txt(c, str(y), 1066 + (y - 1) * 38 + 15, 886, "r", 23, MUTED, f, 0.5)
    for y, s in ((5, give + 1.0), (10, later + 0.2), (15, later + 0.8), (19, later + 1.4)):
        v = VAL[12 * y] / 2
        txt(c, f"₩{v / 1e6:.0f}M", 1066 + (y - 1) * 38 + 30, 850 - v * 440 / 25e6 - 16, "b", 32, WHITE, f * ap(t, s), 1)
    padlock(c, 1236, 560, 84, WHITE, f * P(t, give + 0.9, give + 1.3))
    # what the policy is worth
    f = a * ap(t, looks)
    card(c, 1030, 226, 794, 710, LINE, f, 20)
    txt(c, "What one policy is worth to the insurer", 1066, 284, "b", 34, WHITE, f)
    txt(c, "in today’s money, at 2.5% a year", 1066, 324, "r", 27, SOFT, f)
    B, K = 790, 400 / 5.6e6
    line(c, 1066, B, 1788, B, MUTED, f, 2)
    for g, (n, vals, s4, sc) in enumerate(
        (
            ("This policy", D["worth"]["half"], looks + 0.7, curve),
            ("Pays in full", D["worth"]["full"], full, full + 0.5),
        )
    ):
        x = 1090 + g * 372
        txt(c, n, x + 150, 838, "b", 33, WHITE, a * ap(t, s4), 0.5)
        for j, (v, col, s, l) in enumerate(((vals[0], PINK, s4, "at 4%"), (vals[1], TEAL, sc, "on the curve"))):
            e = io(P(t, s, s + 0.8))
            z = a * ap(t, s)
            rect(c, x + j * 158, B - v * K * e, 142, v * K * e, col, z, 7)
            txt(c, f"₩{v / 1e6:.1f}M", x + j * 158 + 71, B - v * K - 16, "b", 36, WHITE, a * P(e, 0.7, 1), 0.5)
            txt(c, l, x + j * 158 + 71, B - 20, "s", 21, INK, a * P(e, 0.7, 1), 0.5)
        f = a * ap(t, curve + 1.0 if g == 0 else T("little difference", -0.1))
        pc = f"{100 * (vals[1] / vals[0] - 1):.0f}%".replace("-", "−")
        txt(c, pc, x + 158 + 71, B - vals[1] * K - 66, "b", 44, RED if g == 0 else SOFT, f, 0.5)
    f = a * ap(t, looks + 0.4)
    txt(c, "Present values worked out for this video: krlib doesn’t discount.", 1066, 882, "r", 20, MUTED, f)
    txt(c, "4% is krlib’s other lapse basis, switched on here for these two policies.", 1066, 908, "r", 20, MUTED, f)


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
            ("WholeLife_KR_S", "the model", "the model"),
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
    txt(c, "krlib/products/whole_life", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "stop"), ("The model", "model", "repeat"), ("The results", "thousand", "whatif")],
)
