"""Korean Critical Illness Insurance explainer: the product, and the CI_KR_S model of krlib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold=dict(last=0.5))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal cover and the policies with no claim yet, pink a critical illness
# and the policies after one, blue the early payment, purple the last part, red a death with no claim before it, lime the
# savings inside a policy, grey cancellations and costs. A small square is ₩1 million wherever money is counted in squares.
D = film.data  # model point 1: a man of 40, ₩100 million for life, premiums for 20 years; one value per policy month
N = D["n"]
YEARS = N // 12
LAST = D["paying"] - 1  # the month the video steps through: the last one with a premium
won = lambda v: f"{'−' if v < 0 else ''}₩{abs(v):,.0f}"
mln = lambda v, d=0: f"₩{v / 1e6:,.{d}f} million"
PREMIUM = D["premium"] * 12 / 1e6  # a year of premiums, in squares


# ---------- shapes ----------
def squares(c, x, y, n, rows, p, col, a=1.0, q=1.0, wave=False, sw=0):
    """n squares in columns of `rows`, p apart, up from the corner (x, y); q from 0 to 1 fills them in"""
    if a < 0.004 or q <= 0:
        return
    s, cols = p * 0.86, -(-n // rows)
    for i in range(n):
        k, r = divmod(i, rows)
        d = (k + r) / max(1, cols + rows - 2) if wave else i / max(1, n - 1)
        e = out(clamp((q * 1.35 - d) / 0.35))
        if e > 0:
            m, v = x + k * p + s / 2, y - r * p - s / 2
            rect(c, m - s * e / 2, v - s * e / 2, s * e, s * e, col, a, p * 0.14, sw)


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def dashbox(c, x, y, w, h, col, a, r=14, sw=3):
    if a > 0.004 and w > 0 and h > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, [12, 10]))


# one heartbeat as a monitor draws it: a normal one, one with a heart attack, and one that goes wrong altogether
WELL = ((0, 0), (0.14, 0), (0.2, 0.13), (0.27, 0), (0.35, 0), (0.39, -0.13), (0.44, 1), (0.5, -0.34), (0.55, 0), (0.66, 0), (0.75, 0.25), (0.85, 0), (1, 0))  # fmt: skip
ATTACK = ((0, 0), (0.14, 0), (0.2, 0.13), (0.27, 0), (0.35, 0), (0.39, -0.2), (0.44, 1), (0.49, 0.5), (0.56, 0.52), (0.66, 0.68), (0.76, 0.62), (0.88, 0.1), (1, 0))  # fmt: skip
ILL = (
    (0, 0),
    (0.1, 0.16),
    (0.2, -0.3),
    (0.31, 1.45),
    (0.4, -0.75),
    (0.5, 1.1),
    (0.6, -0.55),
    (0.7, 0.6),
    (0.79, -0.2),
    (1, 0),
)


def heartbeat(c, x0, x1, y, h, a, q=1.0, beats=(WELL,) * 3 + (ILL,), w=5, col=PINK):
    """the line of a heart monitor, drawn up to the fraction q"""
    if a < 0.004 or q <= 0:
        return
    u = (x1 - x0) / len(beats)
    pts = [(x0 + (k + i) * u, y - v * h) for k, b in enumerate(beats) for i, v in b]
    x = lerp(x0, x1, q)
    seen = [p for p in pts if p[0] <= x]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if xa <= x < xb:
            seen.append((x, lerp(ya, yb, (x - xa) / (xb - xa))))
            break
    for ww, aa in ((w * 4, 0.07), (w * 2.4, 0.13), (w, 1)):
        poly(c, seen, col, a * aa, ww)
    if q < 1:
        circ(c, *seen[-1], w * 1.8, WHITE, a)


def premium_years(c, x0, y0, p, n, a, show):
    """n years of premiums in squares of ₩1 million; show(i) from 0 to 1 raises the year i"""
    s = p * 0.86
    for i in range(n):
        e = show(i) * PREMIUM
        for r in range(4):
            h = clamp(e - r)
            rect(c, x0 + i * p, y0 - r * p - s * h, s, s * h, AMBER, a, p * 0.12)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def story(c, x0, y0, p, t, a, t1, t2, t3, t4):
    """nine years of premiums, an illness and the early payment, then a death and the last part; the cover image draws it too"""
    x1, x2 = x0 + 9.2 * p, x0 + 19.6 * p
    premium_years(c, x0, y0, p, 9, a, lambda i: out(P(t, t1 + (t2 - t1) * i / 9, t1 + (t2 - t1) * i / 9 + 0.45)))
    heartbeat(c, x0, x1, y0 - 6.5 * p, 2.2 * p, a, P(t, t1, t2), w=p / 6.5)
    f = a * ap(t, t2 - 0.05, 0.4)
    line(c, x1, y0 - 10.6 * p, x1, y0, PINK, f, 4)
    circ(c, x1, y0 - 10.6 * p, p * 0.33, PINK, f)
    squares(c, x1 + 0.45 * p, y0, 80, 10, p, BLUE, a, P(t, t3, t3 + 1.0), wave=True)
    f = a * ap(t, t4 - 0.3, 0.4)
    for i in range(4):  # the years in between
        circ(c, x1 + (8.85 + i * 0.37) * p, y0 - 0.43 * p, p * 0.09, SOFT, f)
    line(c, x2, y0 - 10.6 * p, x2, y0, RED, f, 4)
    circ(c, x2, y0 - 10.6 * p, p * 0.33, RED, f)
    squares(c, x2 + 0.45 * p, y0, 20, 10, p, PURPLE, a, P(t, t4, t4 + 0.7), wave=True)
    return x0 + 4.5 * p, x1, x1 + 4.4 * p, x2, x2 + 1.4 * p  # the middle of each part


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    x0, y0, p = 1084, 802, 33
    ill = T("that can pay", 0.1)
    m = story(c, x0, y0, p, t, a, 0.5, ill, ill + 0.4, ill + 1.7)
    line(c, x0 - 10, y0 + 9, x0 + 22.2 * p, y0 + 9, SOFT, a * ap(t, 0.3, 0.8), 3)
    txt(c, "Premiums", m[0], y0 + 60, "s", 34, AMBER, a * ap(t, 0.8), 0.5)
    txt(c, "Critical illness", m[1] - 20, y0 - 10.25 * p, "s", 34, PINK, a * ap(t, ill), 1)
    txt(c, "₩80 million", m[2], y0 + 60, "b", 33, BLUE, a * ap(t, ill + 0.7), 0.5)
    txt(c, "Death", m[3] - 20, y0 - 10.25 * p, "s", 34, RED, a * ap(t, ill + 1.4), 1)
    txt(c, "₩20 million", 1824, y0 + 60, "b", 33, PURPLE, a * ap(t, ill + 2.0), 1)
    v = ap(t, 0.3, 0.8)
    txt(c, "South Korea", 104, 300 + 24 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Critical Illness", "Insurance")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 95, 456 + i * 154 + 30 * (1 - v), "b", 142, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 716 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "krlib · CI_KR_S", 104, 794 + 20 * (1 - v), "m", 32, MUTED, a * v)


ILL_AT, DIES = 52, 66  # the ages of the example


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "One sum, in two parts")
    man, sum_, life, pays, years, death, fam, ill, early, rest, same = (
        T("Take a man", -0.1),
        T("for a hundred", -0.1),
        T("for life", -0.1),
        T("and pays about", -0.1),
        T("for twenty years", -0.1),
        T("When he dies", -0.1),
        T("his family gets the hundred", 0.1),
        T("But if a critical", 0.1),
        T("he gets eighty", 0.1),
        T("and his family gets the last", 0.1),
        T("It's the same", -0.1),
    )
    # the facts, on the left
    f = a * ap(t, t0 + 0.25)
    for y, col, cue in ((226, TEAL, sum_), (602, AMBER, pays)):
        h = P(t, cue, cue + 0.4)
        card(
            c,
            96,
            y,
            394,
            356,
            mix(LINE, col, h),
            f * lerp(0.45, 1, max(h, 0.6 * P(t, man, man + 0.4) * (y == 226))),
            20,
        )
    txt(c, "A man of 40", 130, 292, "b", 42, WHITE, a * ap(t, man))
    txt(c, "covered for", 130, 366, "r", 29, SOFT, a * ap(t, sum_))
    txt(c, "₩100 million", 129, 426, "b", 50, TEAL, a * ap(t, sum_))
    txt(c, "for life", 130, 482, "b", 38, WHITE, a * ap(t, life))
    txt(c, "He pays", 130, 668, "r", 29, SOFT, a * ap(t, pays))
    txt(c, "₩306,740", 129, 732, "b", 60, AMBER, a * ap(t, pays + 0.3))
    txt(c, "a month", 130, 778, "b", 32, WHITE, a * ap(t, pays + 0.3))
    txt(c, "for 20 years:", 130, 850, "r", 29, SOFT, a * ap(t, years))
    txt(c, f"{mln(20 * PREMIUM * 1e6, 1)} in all", 130, 890, "r", 29, SOFT, a * ap(t, years + 0.3))
    # the two ways it can go, on the right
    BX, BW = 556, 16.9
    X = lambda g: BX + (g - 40) * BW
    for i, (name, on, end, col) in enumerate(
        (("If he dies", death, 81, RED), ("If a critical illness comes first", ill, DIES, PINK))
    ):
        y = 226 + i * 376
        h = P(t, on, on + 0.4)
        f = a * ap(t, t0 + 0.35 + i * 0.1)
        card(c, 520, y, 1304, 356, mix(LINE, col, h * 0.9), f, 20)
        txt(c, name, BX, y + 56, "b", 38, mix(MUTED, WHITE, max(h, 0.35)), f)
        base = y + 234
        # the cover, as high as the amount
        grow = lerp(X(40), X(90), io(P(t, life - 0.4, life + 1.0)))
        stop = lerp(grow, min(grow, X(end)), io(P(t, on + 0.2, on + 0.8) if i == 0 else P(t, rest, rest + 0.6)))
        cut = io(P(t, early, early + 0.7)) if i else 0
        two = i and t > early - 0.3  # the illness splits what is still covered into the early payment and the last part
        rect(c, X(40), base - 130, (X(ILL_AT) if two else stop) - X(40), 130, TEAL, a * 0.9, 6)
        if two:
            x, w = X(ILL_AT) + 2, stop - X(ILL_AT) - 2
            rect(c, x, base - 130, w, 103, mix(TEAL, BLUE, P(t, early - 0.3, early)), a * 0.9 * (1 - cut), 6)
            rect(c, x, base - 26, w, 26, mix(TEAL, PURPLE, P(t, early, early + 0.4)), a * 0.9, 4)
        txt(c, "₩100 million", X(40) + 14, base - 56, "s", 25, INK, a * P(t, life + 0.3, life + 0.8))
        # twenty years of premiums
        for k in range(20):
            s = pays + 0.3 + k * 0.07
            e = out(P(t, s, s + 0.4))
            over = P(t, early + 0.2, early + 0.8) if i and 40 + k >= ILL_AT else 0
            rect(c, X(40 + k) + 1, base + 12 + 24 * (1 - e), BW - 3, 24 * e, AMBER, a * (1 - over), 3)
            rect(c, X(40 + k) + 1.5, base + 12.5, BW - 4, 23, DIM, f * max(1 - e, over) * 0.7, 3, 1.5)
        for k in range(40, 91, 10):
            txt(c, str(k), X(k), y + 308, "r", 23, MUTED, f, 0.5)
        # the events
        for g, cc, s, label in (
            ((ILL_AT, PINK, on, "ill at 52"), (end, RED, rest - 0.1, "dies at 66"))
            if i
            else ((end, RED, on, "dies at 81"),)
        ):
            e = a * ap(t, s + 0.1)
            line(c, X(g), base - 142, X(g), base + 40, cc, e, 4)
            circ(c, X(g), base - 148, 10, cc, e)
            txt(c, label, X(g) + 20, base - 141, "s", 26, cc, e)
        # what is paid
        bx, by, p = 1436, y + 276, 18
        if i == 0:
            squares(c, bx, by, 100, 10, p, RED, a, P(t, fam, fam + 0.9), wave=True)
            e = a * ap(t, fam + 0.3)
            txt(c, "₩100", 1643, y + 156, "b", 46, RED, e)
            txt(c, "million", 1643, y + 196, "b", 34, RED, e)
            txt(c, "to his family", 1643, y + 240, "r", 26, SOFT, e)
        else:
            squares(c, bx, by, 80, 10, p, BLUE, a, P(t, early, early + 0.9), wave=True)
            squares(c, bx + 8 * p, by, 20, 10, p, PURPLE, a, P(t, rest, rest + 0.6), wave=True)
            e = a * ap(t, early + 0.3)
            txt(c, "₩80 million", 1643, y + 128, "b", 30, BLUE, e)
            txt(c, "to him, at once", 1643, y + 162, "r", 23, SOFT, e)
            e = a * ap(t, rest + 0.3)
            txt(c, "₩20 million", 1643, y + 224, "b", 30, PURPLE, e)
            txt(c, "to his family", 1643, y + 258, "r", 24, SOFT, e)
        e = a * ap(t, same)
        rect(c, bx - 12, by - 10 * p - 10, 10 * p + 21, 10 * p + 20, WHITE, e, 10, 3)
    e = a * ap(t, same + 0.2)
    line(c, 1524, 512, 1524, 686, WHITE, e, 3)
    w = tw("the same ₩100 million", "s", 26) + 44
    rect(c, 1524 - w / 2, 566, w, 52, INK, e, 26)
    rect(c, 1524 - w / 2, 566, w, 52, WHITE, e, 26, 2.5)
    txt(c, "the same ₩100 million", 1524, 601, "s", 26, WHITE, e, 0.5)
    txt(
        c,
        "One square is ₩1 million. The price is one insurer’s from 2019, for a similar policy. The ages are examples.",
        96,
        991,
        "r",
        22,
        MUTED,
        a * ap(t, pays),
    )


# what one insurer's contract lists, as krlib's product spec describes it: (title, chips per row, chips, words)
LISTED = (
    (
        812,
        "8",
        "diseases",
        (
            "Cancer",
            "Heart attack",
            "Stroke",
            "ALS",
            "Kidney failure",
            "Liver failure",
            "Lung failure",
            "Aplastic anaemia",
        ),
    ),
    (436, "4", "operations", ("Heart bypass", "Heart valve", "Aorta graft", "Organ transplant")),
    (200, "", "Severe burns", ("third degree,", "a fifth of the", "body or more")),
    (232, "", "Long-term care", ("the two highest", "grades of the", "public scheme")),
)
_r = np.random.default_rng(8)
JIT = _r.uniform(-1, 1, (3, 7, 3))


def cells(c, x, y, t, a, sick, deep):
    """a few cells above a membrane: sick from 0 to 1 turns some into a cancer, and deep lets it grow through"""
    w, m = 226, y + 104
    rect(c, x, m, w, 66, mix(PANEL, TEAL, 0.16), a, 8)
    for i in range(9):  # fibres of the tissue
        u, v = x + 8 + (i * 61) % (w - 54), m + 16 + (i * 29) % 44
        line(c, u, v, u + 26 + i % 3 * 8, v + 3 * math.sin(i), mix(PANEL, SOFT, 0.3), a * 0.8, 2)
    for r in range(3):
        for k in range(7):
            ill = 2 <= k <= 4
            e = out(clamp(sick * 2.2 - abs(k - 3) * 0.3 - (2 - r) * 0.15)) if ill else 0
            g, s = JIT[r, k], 1 + 0.02 * e * math.sin(t * 3 + k * 2 + r)
            u, v = x + 17 + k * 32 + 2 * e * g[0], y + 17 + r * 33 + 2 * e * g[1]
            rect(c, u - 14.5 * s, v - 14.5 * s, 29 * s, 29 * s, mix(mix(PANEL, SOFT, 0.26), PINK, e), a, 10)
            circ(c, u + 2 * g[0], v + 2 * g[1], lerp(4.5, 7, e), mix(DIM, (110, 30, 75), e), a)
    gap = 50 * clamp(deep * 3)
    u = x + 17 + 3 * 32
    line(c, x + 3, m - 1, u - gap, m - 1, SOFT, a, 5)
    line(c, u + gap, m - 1, x + w - 3, m - 1, SOFT, a, 5)
    for i, (k, r) in enumerate(((3, 0), (2.1, 0.1), (3.9, 0.1), (2.6, 1), (3.6, 1))):
        e = io(clamp(deep * 2.4 - 0.5 - i * 0.2))
        if e > 0:
            u, v = x + 17 + lerp(3, k, e) * 32, lerp(m - 18, m + 17 + r * 30, e)
            rect(c, u - 14, v - 13, 28, 27, PINK, a * clamp(e * 4), 10)
            circ(c, u, v, 7, (110, 30, 75), a * clamp(e * 4))


def heart(c, x, y, s, col, a=1.0, sw=0, harm=0.0):
    """a heart, s = its width, (x, y) = its middle; harm from 0 to 1 darkens a part of the muscle"""
    p = skia.Path()
    p.moveTo(x, y + 0.46 * s)
    p.cubicTo(x - 0.62 * s, y + 0.08 * s, x - 0.56 * s, y - 0.44 * s, x - 0.25 * s, y - 0.44 * s)
    p.cubicTo(x - 0.1 * s, y - 0.44 * s, x - 0.02 * s, y - 0.34 * s, x, y - 0.24 * s)
    p.cubicTo(x + 0.02 * s, y - 0.34 * s, x + 0.1 * s, y - 0.44 * s, x + 0.25 * s, y - 0.44 * s)
    p.cubicTo(x + 0.56 * s, y - 0.44 * s, x + 0.62 * s, y + 0.08 * s, x, y + 0.46 * s)
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a, sw))
        if harm > 0:
            c.save()
            c.clipPath(p, True)
            circ(c, x + 0.3 * s, y + 0.3 * s, 0.42 * s * harm, (92, 24, 62), a)
            c.restore()


def icon(c, i, x, y, a, t):
    """a picture of each group on the list, about 110 wide around (x, y)"""
    if a < 0.004:
        return
    if i == 0:
        heart(c, x, y, 104 * (1 + 0.03 * max(0, math.sin(t * 7.5)) ** 3), PINK, a)
        poly(c, [(x + (u - 0.5) * 96, y + 2 - v * 26) for u, v in WELL], INK, a, 5)
    elif i == 1:  # a scalpel
        c.save()
        c.translate(x, y)
        c.rotate(-52)
        rect(c, -6, -9, 64, 18, SOFT, a, 8)
        p = skia.Path()
        p.moveTo(-10, -9)
        p.lineTo(-10, 9)
        p.quadTo(-44, 10, -62, -9)
        p.close()
        c.drawPath(p, pt(WHITE, a))
        c.restore()
    elif i == 2:  # a flame
        for k, col in ((1.0, AMBER), (0.52, RED)):
            p, w, b = skia.Path(), 36 * k, y + 48
            f = 4 * math.sin(t * 5 + k * 3) * k
            p.moveTo(x + f, b - 104 * k)
            p.cubicTo(x + 8 * k + f, b - 70 * k, x + w * 1.15, b - 58 * k, x + w, b - 26 * k)
            p.cubicTo(x + w * 0.9, b - 4 * k, x + w * 0.4, b, x, b)
            p.cubicTo(x - w * 0.6, b, x - w * 1.1, b - 12 * k, x - w, b - 38 * k)
            p.cubicTo(x - w * 0.92, b - 56 * k, x - w * 0.5, b - 62 * k, x - w * 0.42, b - 76 * k)
            p.cubicTo(x - w * 0.2, b - 66 * k, x - 2 * k, b - 78 * k, x + f, b - 104 * k)
            p.close()
            c.drawPath(p, pt(col, a))
    else:  # a wheelchair
        circ(c, x + 2, y + 22, 29, SOFT, a, 6)
        circ(c, x - 8, y - 44, 10, SOFT, a)
        poly(c, [(x - 8, y - 26), (x - 6, y + 8), (x + 26, y + 8), (x + 40, y + 42), (x + 54, y + 42)], SOFT, a, 9)
        line(c, x - 7, y - 12, x + 20, y - 12, SOFT, a, 8)


ADL = (
    ("walking", 40, 20),
    ("eating", 20, 0),
    ("using the toilet", 20, 0),
    ("washing", 10, 5),
    ("dressing", 10, 5),
)  # most points, an example


def s_critical(c, t, a, t0):
    T = lambda w, d=0: at("critical", w, d)
    S = lambda w, d=0: at("strict", w, d)
    head(c, t, a, t0, "How it works", "What counts as critical?")
    can, hrt, stk, cut = (
        S("A cancer", -0.1),
        S("A heart attack", -0.1),
        S("And a stroke", -0.1),
        T("And its definitions", -0.1),
    )
    mv = io(P(t, can - 0.75, can + 0.05))
    cues = T("eight diseases", -0.1), T("four operations", -0.1), T("severe burns", -0.1), T("the need for", -0.1)
    top, h = lerp(226, 212, mv), lerp(560, 208, mv)
    x = 96
    for i, ((w, num, title, names), on) in enumerate(zip(LISTED, cues)):
        g = P(t, on, on + 0.4)
        f = a * ap(t, t0 + 0.2 + i * 0.08)
        col = (PINK, SOFT, AMBER, SOFT)[i]
        card(c, x, top, w, h, mix(LINE, col, g * 0.9), f, 18, PANEL)
        e = f * lerp(0.35, 1, g)
        icon(c, i, x + (w - 84, w - 66, w / 2, w / 2)[i], top + 92, e * (1 - P(mv, 0, 0.4)), t)
        z, zt = lerp(92, 38, mv), lerp(40, 30, mv) if num else lerp(27, 26, mv)
        base = top + (lerp(122, 48, mv) if num else lerp(216, 44, mv))
        u = x + (28 if num else 18)
        if num:
            txt(c, num, u, base, "b", z, WHITE, e)
            u += tw(num, "b", z) + lerp(20, 12, mv)
        txt(c, title, u, base, "s", zt, WHITE, e)
        if num:
            k, gap = len(names) // 2, 12  # two rows
            cw, ch, pitch = (w - 40 - gap * (k - 1)) / k, lerp(168, 56, mv), lerp(184, 66, mv)
            for j, n in enumerate(names):
                q, r = j % k, j // k
                cx, cy = x + 20 + q * (cw + gap), top + lerp(182, 68, mv) + r * pitch
                main = i == 0 and j < 3
                cue = (can, hrt, stk)[j] if main else 1e9
                pop = P(t, cue, cue + 0.35)
                strict = math.sin(math.pi * P(t, cut + j * 0.05 + i * 0.3, cut + 0.6 + j * 0.05 + i * 0.3))
                s = ap(t, on + 0.15 + j * 0.06, 0.4)
                card(
                    c,
                    cx,
                    cy,
                    cw,
                    ch,
                    mix(mix(LINE, WHITE, strict), PINK, pop),
                    e * s,
                    14,
                    mix(INK, PINK, 0.85 * pop),
                    2,
                )
                two = n.split()  # large, a word a line; then small, on one line
                wrap(
                    c,
                    two,
                    cx + cw / 2,
                    cy + ch / 2 + 11 - 20 * (len(two) - 1),
                    "s",
                    31,
                    WHITE,
                    e * s * (1 - P(mv, 0, 0.4)),
                    0.5,
                    1.28,
                )
                txt(
                    c,
                    n,
                    cx + cw / 2,
                    cy + ch / 2 + 8,
                    "s",
                    20.5,
                    mix(SOFT, INK, pop),
                    e * s * lerp(0.55, 1, pop) * P(mv, 0.6, 1),
                    0.5,
                )
        else:
            s = e * ap(t, on + 0.3) * lerp(1, 0.75, mv)
            wrap(
                c, names, x + 18, lerp(top + 270, top + 88, mv), "r", lerp(25, 23, mv), SOFT, s, 0, lerp(1.45, 1.4, mv)
            )
        x += w + 16
    f = a * ap(t, cut) * (1 - P(mv, 0, 0.3))
    txt(c, "And each one has a strict definition.", 960, 884, "b", 48, WHITE, f, 0.5)
    # three of the definitions
    Y, H_ = 440, 520
    for i, (name, on) in enumerate((("Cancer", can), ("Heart attack", hrt), ("Stroke", stk))):
        x = 96 + i * 584
        f = a * ap(t, on)
        now = P(t, on, on + 0.4) * (1 - (P(t, (hrt, stk, 1e9)[i], (hrt, stk, 1e9)[i] + 0.4)))
        card(c, x, Y, 560, H_, mix(LINE, PINK, lerp(0.45, 1, now)), f, 20, PANEL, lerp(2, 3, now))
        txt(c, name, x + 30, Y + 56, "b", 38, WHITE, f)
        if i == 0:
            g1, g2, g3 = S("grown into"), S("thyroid", -0.1), S("prostate", -0.1)
            cells(c, x + 30, Y + 88, t, f, P(t, on + 0.2, on + 1.1), P(t, g1 - 0.1, g1 + 1.6))
            e = a * ap(t, g1)
            check(c, x + 290, Y + 138, 12, GREEN, e, P(t, g1, g1 + 0.5), 6)
            wrap(c, ("grown into", "the tissue", "around it"), x + 318, Y + 148, "s", 32, WHITE, e, 0, 1.28)
            line(c, x + 30, Y + 290, x + 530, Y + 290, LINE, f, 2)
            for j, (s, cue) in enumerate(
                (
                    ("thyroid cancer", g2),
                    ("prostate cancer", g3),
                    ("a cancer still in its first place", S("don't count", 0.3)),
                )
            ):
                e = a * ap(t, cue)
                yy = Y + 346 + j * 50
                cross(c, x + 42, yy - 11, 10, RED, e, P(t, cue, cue + 0.4), 5)
                txt(c, s, x + 68, yy, "s", 30, WHITE, e)
            txt(c, "don’t count", x + 530, Y + 346 + 25, "s", 28, RED, a * ap(t, S("don't count", -0.1)), 1)
        elif i == 1:
            cu = S("chest pain", -0.1), S("a changed ECG", -0.1), S("raised enzymes", -0.1)
            three = S("three signs", -0.1)
            for j, (s, cue) in enumerate(zip(("chest pain", "a changed ECG", "raised enzymes"), cu)):
                yy = Y + 88 + j * 106
                g = P(t, cue, cue + 0.35)
                e = a * ap(t, three + j * 0.12)
                rect(c, x + 30, yy, 500, 92, INK, e, 14)
                rect(c, x + 30, yy, 500, 92, mix(LINE, PINK, g), e, 14, 2)
                k = e * lerp(0.3, 1, g)
                if j == 0:
                    heart(c, x + 100, yy + 46, 62 * (1 + 0.05 * max(0, math.sin(t * 7.5)) ** 3), PINK, k, 0, g)
                elif j == 1:
                    q = P(t, cue, cue + 1.2)
                    poly(c, [(x + 46 + u * 112, yy + 62 - v * 40) for u, v in ATTACK], PINK, k, 4, q if q else 1)
                else:
                    for m, v in enumerate((0.16, 0.2, 0.55, 0.92, 1)):
                        hh = 64 * lerp(0.16, v, io(P(t, cue, cue + 0.9)))
                        rect(c, x + 56 + m * 19, yy + 80 - hh, 14, hh, PINK, k, 3)
                txt(c, s, x + 180, yy + 57, "s", 32, WHITE, k)
                check(c, x + 500, yy + 46, 13, GREEN, a * g, g, 6)
            e = a * ap(t, cu[2] + 0.6)
            txt(c, "All three are needed.", x + 30, Y + 450, "b", 32, WHITE, e)
            txt(c, "Angina doesn’t count.", x + 30, Y + 490, "r", 27, SOFT, e)
        else:
            dis, walks, eats, wash, dress, none = (
                S("a lasting", -0.1),
                S("walks", -0.1),
                S("eats", -0.1),
                S("washes", -0.1),
                S("dresses", -0.1),
                S("there's no early", -0.1),
            )
            off = (walks, eats, eats + 0.25, wash, dress)
            txt(c, "lasting need for help with", x + 30, Y + 96, "r", 27, SOFT, a * ap(t, dis))
            left = [v * P(t, dis + 0.3, dis + 1.0) * (1 - P(t, o, o + 0.35)) for (_, _, v), o in zip(ADL, off)]
            for j, ((s, most, _), o) in enumerate(zip(ADL, off)):
                yy = Y + 116 + j * 46
                e = a * ap(t, dis + j * 0.06)
                alone = P(t, o, o + 0.35)
                txt(c, s, x + 30, yy + 29, "s", 27, WHITE, e)
                rect(c, x + 246, yy + 8, most * 4.6, 26, DIM, e, 5, 2)
                rect(c, x + 246, yy + 8, left[j] * 4.6, 26, PINK, e, 5)
                check(c, x + 264, yy + 21, 9, GREEN, a * alone, alone, 5)
                txt(c, "no help", x + 258 + most * 4.6, yy + 30, "s", 23, GREEN, a * alone)
            e = a * ap(t, dis + 0.4)
            tot = sum(left)
            line(c, x + 30, Y + 362, x + 530, Y + 362, LINE, e, 2)
            txt(c, f"{tot:.0f}%", x + 30, Y + 424, "b", 52, GREEN if tot >= 25 else RED, e)
            txt(c, "in all", x + 30 + tw(f"{tot:.0f}%", "b", 52) + 14, Y + 424, "s", 27, SOFT, e)
            txt(c, "needed: 25%", x + 530, Y + 424, "s", 30, WHITE, e, 1)
            e = a * ap(t, dis + 0.9) * (1 - P(t, walks - 0.1, walks + 0.2))
            check(c, x + 42, Y + 472, 12, GREEN, e, 1, 6)
            txt(c, "paid early", x + 70, Y + 484, "b", 34, GREEN, e)
            e = a * ap(t, none)
            cross(c, x + 42, Y + 473, 11, RED, e, P(t, none, none + 0.4), 6)
            txt(c, "no early payment", x + 70, Y + 484, "b", 34, RED, e)
    txt(
        c,
        "One insurer’s list and definitions, shortened. Cancer and long-term care are covered after the first 90 days.",
        96,
        991,
        "r",
        22,
        MUTED,
        a * ap(t, cues[0]),
    )


def s_after(c, t, a, t0):
    T = lambda w, d=0: at("after", w, d)
    head(c, t, a, t0, "How it works", "After the early payment")
    paid, stop, on, rule, risk, go, last = (
        T("Once it has", -0.1),
        T("the premiums stop", -0.1),
        T("But the policy", -0.1),
        T("In Korea", -0.1),
        T("while it still", -0.1),
        T("So it goes on", -0.1),
        T("and then the last", -0.1),
    )
    q = a * ap(t, t0 + 0.2)
    card(c, 96, 222, 1728, 478, LINE, q, 20)
    X = lambda g: 316 + (g - 40) * 43
    base, k = 548, 2.3  # the cover: 2.3 pixels for each ₩1 million
    for s, y in (("Cover", 444), ("Premiums", 594)):
        txt(c, s, 130, y, "s", 32, SOFT, q)
    for g in range(40, 71, 5):
        txt(c, str(g), X(g), 668, "r", 24, MUTED, q, 0.5)
    txt(c, "age", 130, 668, "r", 24, MUTED, q)
    # twelve years of cover and premiums, then the illness
    rect(c, X(40), base - 100 * k, X(ILL_AT) - X(40), 100 * k, TEAL, q * 0.9, 8)
    txt(c, "₩100 million", X(40) + 22, base - 50 * k + 11, "s", 32, INK, q)
    off = P(t, stop + 0.1, stop + 0.8)
    for y in range(20):
        gone = off if 40 + y >= ILL_AT else 0
        rect(c, X(40 + y) + 1.5, base + 16, 40, 40, AMBER, q * (1 - gone), 4)
        rect(c, X(40 + y) + 2.5, base + 17, 38, 38, DIM, q * gone, 4, 2)
    txt(c, "premiums stop", X(60) + 18, 594, "s", 30, AMBER, a * ap(t, stop + 0.4))
    line(c, X(ILL_AT), 270, X(ILL_AT), base + 64, PINK, q, 5)
    circ(c, X(ILL_AT), 262, 12, PINK, q)
    txt(c, "ill at 52", X(ILL_AT) - 24, 272, "s", 32, PINK, q, 1)
    # the early payment leaves, and the last part stays until he dies
    e = P(t, paid, paid + 0.9)
    p = 23
    squares(c, X(ILL_AT) + 12, base - 20 * k - 3, 80, 8, p, BLUE, q, e, wave=True)
    f = a * ap(t, paid + 0.4)
    txt(c, "₩80 million", X(ILL_AT) + 262, base - 76 * k + 8, "b", 40, BLUE, f)
    txt(c, "paid to him, once", X(ILL_AT) + 262, base - 76 * k + 48, "r", 29, SOFT, f)
    end = X(DIES)
    x1 = lerp(X(ILL_AT) + 262, end, io(P(t, on + 0.1, on + 0.9)))
    rect(
        c, X(ILL_AT) + 4, base - 20 * k, x1 - X(ILL_AT) - 4, 20 * k, PURPLE, q * lerp(0.45, 0.95, P(t, on, on + 0.4)), 5
    )
    txt(c, "the policy goes on", (X(ILL_AT) + end) / 2, base - 9 * k + 8, "s", 29, INK, a * ap(t, on + 0.5), 0.5)
    f = a * ap(t, go + 0.5)
    line(c, end, 270, end, base + 64, RED, f, 5)
    circ(c, end, 262, 12, RED, f)
    txt(c, "dies at 66", end - 24, 272, "s", 32, RED, f, 1)
    squares(c, end + 14, base + 1, 20, 2, p, PURPLE, a, P(t, last, last + 0.7), wave=True)
    f = a * ap(t, last + 0.3)
    txt(c, "₩20 million", end + 15, base - 20 * k - 60, "b", 40, PURPLE, f)
    txt(c, "to his family", end + 16, base - 20 * k - 20, "r", 29, SOFT, f)
    # the rule behind it
    f = a * ap(t, rule)
    g = P(t, risk, risk + 0.4)
    card(c, 96, 724, 1728, 228, mix(LINE, AMBER, 0.8), f, 20, INK)
    txt(c, "The rule in Korea", 140, 782, "s", 30, AMBER, f)
    txt(c, "A policy can’t end while it still covers a risk.", 140, 846, "b", 48, WHITE, f)
    txt(
        c,
        "After an early payment there is still a death to cover. So the policy has to go on.",
        140,
        908,
        "r",
        31,
        SOFT,
        a * ap(t, risk),
    )
    lock(c, 1712, 850, 92, AMBER, f)
    txt(
        c,
        "Regulation on Supervision of Insurance Business, article 7-60. Its one exception is a severe illness or injury that makes further cover impracticable.",
        96,
        991,
        "r",
        22,
        MUTED,
        f,
    )


year = lambda v: [sum(v[12 * y : 12 * y + 12]) for y in range(YEARS)]
MP = D["mp"]
MAN = {"M": "Man", "F": "Woman"}
CSVS = (
    ("model_point_table", "the policies: who, how much, what they pay"),
    ("ci_incidence_table", "the chance of each critical illness, by age"),
    ("mort_table", "the chance of dying, by age"),
    ("lapse_table", "how many cancel, by policy year"),
)
assert sorted(n + ".csv" for n, _ in CSVS) == D["files"]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "CI_KR_S")
    sp, da, no, start, three, fill, pj, mo = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("Korea publishes", -0.1),
        T("so the rates here", -0.1),
        T("at three ages", -0.1),
        T("and lifelib fills", -0.1),
        T("Projection takes", -0.1),
        T("month by month", -0.1),
    )
    pill(c, 392, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    hot = P(t, no, no + 0.4) * (1 - P(t, pj, pj + 0.4))
    for i, (n, l) in enumerate(CSVS):
        on = da + 0.25 + i * 0.18
        f = a * ap(t, t0 + 0.6 + i * 0.1) * lerp(0.6, 1, P(t, on, on + 0.3)) * (1 if i in (1, 2) else 1 - 0.4 * hot)
        y = 222 + i * 92
        card(c, 96, y, 560, 80, mix(LINE, PINK, hot if i in (1, 2) else 0), f, 14, INK)
        txt(c, n + ".csv", 122, y + 35, "m", 26, WHITE, f)
        txt(c, l, 122, y + 65, "r", 23, SOFT, f)
        pipe(
            c, [(658, y + 40), (694, y + 40), (742, 402)], t + i * 0.13, AMBER, f * 0.9 * P(t, on, on + 0.4), 2, 0.6, 5
        )
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 742, 306, 262, 190, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 873, 392, "b", 46, WHITE, f, 0.5)
    txt(c, "reads each file once", 873, 442, "r", 24, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(1004, 401), (1088, 401)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1088, 306, 280, 190, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1228, 392, "b", 45, WHITE, f, 0.5)
    txt(c, "[point_id]", 1228, 442, "m", 26, TEAL, f * h, 0.5)
    # the rates: three ages from one insurer, and a curve through them
    f = a * ap(t, no)
    card(c, 96, 608, 1272, 348, mix(LINE, PINK, 0.7 * hot), f, 18)
    txt(c, "Cancer, heart attack or stroke:", 130, 660, "s", 30, WHITE, f)
    txt(c, "a man’s chance, each year", 130, 700, "r", 28, SOFT, f)
    for i, (s, cue, col) in enumerate(
        (
            ("no published table in Korea", no + 0.4, RED),
            ("one insurer’s figures, at three ages", three, PINK),
            ("the rest filled in by lifelib", fill, SOFT),
        )
    ):
        e, y = a * ap(t, cue), 776 + i * 54
        if i == 0:
            cross(c, 142, y - 10, 10, col, e, P(t, cue, cue + 0.4), 5)
        elif i == 1:
            circ(c, 142, y - 10, 10, col, e)
        else:
            line(c, 130, y - 10, 156, y - 10, col, e, 5)
        txt(c, s, 174, y, "s", 27, mix(SOFT, WHITE, 0.6), e)
    L = lambda g: 790 + (g - 15) * 6.3
    V = lambda v: 908 - (math.log10(v) + 4) / 3 * 262  # from 0.01% to 10%, each step ten times the last
    for v, s in ((1e-4, "0.01%"), (1e-3, "0.1%"), (1e-2, "1%"), (1e-1, "10%")):
        line(c, L(15), V(v), L(100), V(v), LINE if v > 1e-4 else MUTED, f, 1.5)
        txt(c, s, L(15) - 12, V(v) + 8, "r", 21, MUTED, f, 1)
    for g in (20, 40, 60, 80, 100):
        txt(c, str(g), L(g), 940, "r", 21, MUTED, f, 0.5)
    e = io(P(t, fill, fill + 1.3))
    poly(c, [(L(15 + i), V(v)) for i, v in enumerate(D["table"])], SOFT, a, 5, e)
    for i, g in enumerate((20, 40, 60)):
        v = D["table"][g - 15]
        u = ap(t, start + 0.3 + i * 0.25)
        circ(c, L(g), V(v), 11 * lerp(0.6, 1, u) + 4 * math.sin(math.pi * P(t, three, three + 0.6)), PINK, a * u)
        txt(c, f"{v:.2%}", L(g) + 20, V(v) + (22, 24, 18)[i], "s", 23, PINK, a * ap(t, three + 0.1 + i * 0.1))
    # one projection for each policy
    for i, (k, l) in enumerate(
        (
            (1, "the policy of this video"),
            (3, "half the cover is paid early"),
            (4, "no cash value while she pays"),
            (6, "ten years of premiums"),
        )
    ):
        f = a * ap(t, pj + 0.5 + i * 0.2)
        y = 222 + i * 186
        m = MP[str(k)]
        pipe(c, [(1368, 401), (1402, 401), (1402, y + 82), (1436, y + 82)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1436, y, 388, 164, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1462, y + 42, "M", 27, WHITE, f)
        txt(c, f"{MAN[m['sex']]} of {m['issue_age']}, {mln(m['sum_assured'])}", 1462, y + 77, "s", 25, TEAL, f)
        txt(c, l, 1462, y + 108, "r", 23, SOFT, f)
        n = 110 - m["issue_age"] + 1
        u = P(t, mo - 0.2, mo + 1.2) * n
        for j in range(n):
            rect(c, 1462 + j * 336 / n, y + 127, 336 / n - 1.2, 18, mix(LINE, TEAL, clamp(u - j)), f, 1.5)
    txt(c, "Each step up this scale is ten times the last.", 1368, 991, "r", 22, MUTED, a * ap(t, no + 0.4), 1)


# a hundred and twenty policies as dots, and the ones that move while the narrator speaks: (seat, when, how they leave the first
# group, seat in the second group, when and how they leave that one)
_r = np.random.default_rng(3)
_who = _r.permutation(120)
MOVES = {
    int(w): (i / 64, ("ill", "ill", "dead", "ill", "ill", "gone", "ill", "ill")[i % 8]) for i, w in enumerate(_who[:64])
}
_ill = [w for w, (_, k) in MOVES.items() if k == "ill"]
SECOND = {w: (i, ("dead", "", "dead", "", "", "gone", "", "dead", "")[i % 9]) for i, w in enumerate(_ill)}


def s_groups(c, t, a, t0):
    T = lambda w, d=0: at("groups", w, d)
    head(c, t, a, t0, "The model", "Two groups of policies")
    most, here, every, pays, moves, prem, second, risk, only = (
        T("In most models", -0.1),
        T("Here", -0.1),
        T("Everyone starts", -0.1),
        T("and pays premiums", -0.1),
        T("A critical illness", -0.1),
        T("no premiums", -0.1),
        T("no second", -0.1),
        T("three times", -0.1),
        T("Only a death", -0.1),
    )
    Y, H_, wb = 222, 516, 620
    L0, R0 = 96, 1204
    go = P(t, here, here + 0.5)
    for i, (x, name, cell, col, on) in enumerate(
        ((L0, "First group", "pols_if_pre(t)", TEAL, every), (R0, "Second group", "pols_if_ci(t)", PINK, moves))
    ):
        f = a * ap(t, t0 + 0.2) * (1 if i == 0 else lerp(0.25, 1, go))
        h = P(t, on, on + 0.4)
        card(c, x, Y, wb, H_, mix(LINE, col, h), f, 20, PANEL, 2.5)
        txt(c, name, x + 32, Y + 56, "b", 38, WHITE, f)
        txt(c, cell, x + wb - 32, Y + 54, "m", 25, MUTED, f, 1)
    # the way from one to the other, and the one that most models have instead
    my = 438
    f = a * ap(t, most + 0.3)
    txt(c, "a critical illness", 960, my - 62, "s", 31, PINK, f, 0.5)
    txt(c, "pols_ci(t)", 960, my - 28, "m", 23, MUTED, f * P(go, 0.5, 1), 0.5)
    old = f * (1 - P(go, 0, 0.5))
    line(c, L0 + wb + 14, my, 872, my, PINK, old, 5)
    dashbox(c, 884, my - 34, 152, 68, SOFT, old, 12)
    txt(c, "the end", 960, my + 10, "s", 30, WHITE, old, 0.5)
    arrow(c, L0 + wb + 14, my, R0 - 14, my, PINK, a * go, 6, io(go))
    txt(c, "₩80 million paid", 960, my + 52, "b", 33, BLUE, a * ap(t, moves + 0.5), 0.5)
    # the ways out
    for x, k in ((L0, 0), (R0, 1)):
        for j, (s, cell, pay, col) in enumerate(
            (
                (
                    ("a death", "pols_death(t)", "₩100 million", RED),
                    ("a cancellation", "pols_lapse(t)", "the cash value", MUTED),
                ),
                (
                    ("a death", "pols_death_ci(t)", "the last part", PURPLE),
                    ("a cancellation", "pols_lapse_ci(t)", "the cash value", MUTED),
                ),
            )[k]  # fmt: skip
        ):
            u, w = x + j * (wb / 2 + 8), wb / 2 - 8
            e = a * ap(t, only - 0.2 + j * 0.5) if k else a * lerp(0.35, 1, P(t, only, only + 0.4)) * ap(t, t0 + 0.5)
            arrow(c, u + w / 2, Y + H_ + 6, u + w / 2, 782, col, e, 5)
            card(c, u, 790, w, 166, mix(LINE, col, 0.8), e, 16, INK)
            txt(c, s, u + 24, 836, "s", 30, WHITE, e)
            txt(c, pay, u + 24, 884, "s", 29, SOFT if col == MUTED else col, e)
            txt(c, cell, u + 24, 930, "m", 23, MUTED, e)
    # the policies themselves
    SL = lambda i: (L0 + 50 + i % 20 * 27.4, Y + 104 + i // 20 * 33)
    for i in range(120):
        x, y = SL(i)
        e = ap(t, t0 + 0.4 + (i % 20 + i // 20) * 0.02, 0.35) * a
        pop = 2.4 * math.sin(math.pi * P(t, every + (i % 20) * 0.02, every + 0.5 + (i % 20) * 0.02))
        col, r = TEAL, 9.6 + pop
        if i in MOVES:
            k, how = MOVES[i]
            s = moves + 0.1 + k * (T("takes it out") - moves) if how == "ill" else only - 1.6 + k * 4
            if t > s:
                u = P(t, s, s + 1.1)
                if how == "ill":
                    j, then = SECOND[i]
                    x2, y2 = R0 + 50 + j % 20 * 27.4, Y + 104 + j // 20 * 33
                    path = [(x, y), (L0 + wb + 6, my), (R0 - 6, my), (x2, y2)]
                    col = mix(TEAL, PINK, P(u, 0.1, 0.35))
                    s2 = only + 0.2 + j % 7 * 0.35
                    if then and t > s2 and u >= 1:
                        j2 = 0 if then == "dead" else 1
                        xe = R0 + j2 * (wb / 2 + 8) + (wb / 2 - 8) / 2
                        path, u = [(x2, y2), (xe, Y + H_), (xe, 782)], P(t, s2, s2 + 0.9)
                        e *= 1 - P(u, 0.85, 1)
                        col = mix(PINK, PURPLE if j2 == 0 else MUTED, P(u, 0.3, 0.7))
                else:
                    xe = L0 + (0 if how == "dead" else wb / 2 + 8) + (wb / 2 - 8) / 2
                    path = [(x, y), (xe, Y + H_), (xe, 782)]
                    col = mix(TEAL, RED if how == "dead" else MUTED, P(u, 0.2, 0.6))
                    e *= 1 - P(u, 0.85, 1)
                d = [math.dist(p, q) for p, q in zip(path, path[1:])]
                v = io(u) * sum(d)
                for (xa, ya), (xb, yb), m in zip(path, path[1:], d):
                    if v <= m:
                        x, y = lerp(xa, xb, v / m), lerp(ya, yb, v / m)
                        break
                    v -= m
                else:
                    x, y = path[-1]
        circ(c, x, y, r, col, e)
    # what is true of each group
    for x, y, s, cue, k in (
        (L0, 604, "pays premiums", pays, 1),
        (L0, 652, "can still be paid early", pays + 0.5, 1),
        (L0, 700, "the usual risk of dying", pays + 1.0, 1),
        (R0, 604, "no premiums", prem, 0),
        (R0, 652, "no second early payment", second, 0),
        (R0, 700, "the risk of dying, in this model", risk, 2),
    ):
        e = a * ap(t, cue)
        if k == 1:
            check(c, x + 46, y - 11, 11, GREEN, e, P(t, cue, cue + 0.4), 5)
        elif k == 0:
            cross(c, x + 46, y - 11, 10, RED, e, P(t, cue, cue + 0.4), 5)
        else:
            txt(c, "×3", x + 46, y, "b", 30, RED, e, 0.5)
        txt(c, s, x + 78, y, "s", 29, WHITE, e)
    txt(
        c,
        "The model also keeps the second group by the month of the claim, so that it can work out each last part.",
        96,
        991,
        "r",
        22,
        MUTED,
        a * ap(t, moves + 1.0),
    )


U = LAST  # short for the month below
CF = {k: D[k][U] for k in ("prem", "exp", "comm", "cexp", "ci", "death", "death_ci", "lapse", "lapse_ci", "net")}
RT = D["rates"]
STEP = [
    (
        "pols_if(239)",
        f"{D['pre'][U]:.4f} in the first group, {D['post'][U]:.4f} in the second",
        D["pre"][U] + D["post"][U],
        TEAL,
        "Six policies",
        6,
    ),
    (
        "premiums(239)",
        f"{D['pay']:.4f} × ₩306,740, from the first group only",
        CF["prem"],
        AMBER,
        "The first group pays",
        0,
    ),
    (
        "expenses, commissions, claim_expenses",
        f"{won(CF['exp'])} + {won(CF['comm'])} + {won(CF['cexp'])}",
        -CF["exp"] - CF["comm"] - CF["cexp"],
        MUTED,
        "Costs and",
        0,
    ),
    ("claims(239, 'CI')", f"{D['pre'][U]:.4f} × {RT['ci']:.5f} × ₩80 million", -CF["ci"], BLUE, "Then come", 0),
    (
        "claims(239, 'DEATH') and 'DEATH_CI'",
        f"first group {won(CF['death'])}, second group {won(CF['death_ci'])}",
        -CF["death"] - CF["death_ci"],
        RED,
        "Then the deaths",
        0,
    ),
    (
        "claims(239, 'LAPSE') and 'LAPSE_CI'",
        f"first group {won(CF['lapse'])}, second group {won(CF['lapse_ci'])}",
        -CF["lapse"] - CF["lapse_ci"],
        MUTED,
        "and the cancellations",
        0,
    ),
    ("pols_if(240)", "still here, into the next month", D["pre"][U + 1] + D["post"][U + 1], TEAL, "The rest go on", 6),
]
assert abs(sum(s[2] for s in STEP[1:6]) - CF["net"]) < 0.01


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 239", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the last")), 1)
    txt(c, "age 59, the last month with a premium", 1824, 136, "r", 27, MUTED, a * ap(t, T("just before")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _, dp) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        run = math.sin(math.pi * P(t, T("runs in", i * 0.15), T("runs in", 0.5 + i * 0.15)))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.4, 1, max(h, run))
        y = 222 + i * 106
        card(c, 96, y, 1030, 94, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 47, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 56, "s", 27, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 42, "M", 27, WHITE, f)
        txt(c, l, 186, y + 75, "r", 24, SOFT, f)
        txt(c, f"{v:.6f}" if dp else won(v), 1100, y + 62, "b", 43, SOFT if col == MUTED else col, f * h, 1)
    # the money of the month as a waterfall: what comes in, then every step down, then what is left
    X, w, z, k = lambda j: 1216 + j * 103, 90, 560, 268 / CF["prem"]
    q = a * ap(t, t0 + 0.4)
    txt(c, "Cash flow of the month", 1216, 250, "s", 28, SOFT, q)
    line(c, 1206, z, 1834, z, MUTED, q, 2)
    lv = 0.0
    for j in range(5):
        _, _, v, col, _, _ = STEP[j + 1]
        s = on[j + 1]
        e = io(P(t, s, s + 0.9))
        y1, y2 = z - lv * k, z - (lv + v * e) * k
        f = a * P(t, s, s + 0.1)
        rect(c, X(j), min(y1, y2), w, max(3, abs(y2 - y1)), col, f, 5)
        if j == 3:  # the part of it for the second group
            m = CF["death_ci"] / (CF["death"] + CF["death_ci"])
            rect(c, X(j), lerp(y1, y2, 1 - m), w, abs(y2 - y1) * m, PURPLE, f, 2)
        if j:
            line(c, X(j - 1) + w, y1, X(j), y1, SOFT, f * 0.7, 2)
        lv += v
        txt(
            c,
            won(v),
            X(j) + w / 2,
            y2 - 12 if j == 0 else y2 + 27,
            "s",
            20,
            SOFT if col == MUTED else col,
            f * P(e, 0.7, 1),
            0.5,
        )
    s = on[6]
    e = io(P(t, s, s + 0.8))
    f = a * P(t, s, s + 0.1)
    h = CF["net"] * k * e
    rect(c, X(5), z - h, w, h, WHITE, f * 0.12, 5)
    rect(c, X(5) + 1.5, z - h + 1.5, w - 3, max(0, h - 3), WHITE, f, 5, 3)
    txt(c, won(CF["net"]), X(5) + w / 2, z - h - 12, "s", 20, WHITE, f * P(e, 0.8, 1), 0.5)
    for j, l in enumerate(("premiums", "costs", "illnesses", "deaths", "cancelled", "net")):
        txt(c, l, X(j) + w / 2, z + 30, "r", 20, MUTED, q, 0.5)
    # the two chances at this age
    sv = T("At this age", -0.1)
    f = a * ap(t, sv)
    card(c, 1206, 622, 628, 172, LINE, f, 16, INK)
    txt(c, "Chance at 59, each year", 1232, 662, "s", 26, SOFT, f)
    hi, lo = D["ci_rate"][19], D["mort_rate"][19]
    for y, l, v, col in ((686, "critical illness", hi, PINK), (736, "death", lo, RED)):
        e = io(P(t, sv + 0.3, sv + 1.2))
        txt(c, l, 1232, y + 26, "r", 25, WHITE, f)
        rect(c, 1420, y + 2, 250 * v / hi * e, 32, col, f, 5)
        txt(c, f"{v:.2%}", 1432 + 250 * v / hi * e, y + 27, "s", 26, col, f)
    txt(c, "×7", 1810, 776, "b", 50, WHITE, a * ap(t, T("seven times")), 1)
    f = a * ap(t, on[0])
    e = io(P(t, on[6], on[6] + 1.0))
    bar = io(P(t, on[0], on[0] + 0.9))
    v1, v2 = (lerp(D[g][U], D[g][U + 1], e) for g in ("pre", "post"))
    txt(c, "Still here", 1216, 858, "s", 28, TEAL, f)
    rect(c, 1216, 878, 608, 28, INK, f, 8)
    rect(c, 1216, 878, 608 * lerp(1, v1, bar), 28, TEAL, f, 6)
    rect(c, 1216 + 608 * v1, 878, 608 * v2, 28, PINK, f * P(bar, 0.8, 1), 6)
    txt(c, f"{lerp(1, v1 + v2, bar):.1%}", 1824, 858, "b", 34, WHITE, f, 1)
    txt(c, "first group", 1216, 938, "r", 24, TEAL, f)
    txt(c, "second group", 1216 + 608 * v1 - 10, 938, "r", 24, PINK, f)
    txt(c, "Expected amounts for one policy sold.", 96, 991, "r", 22, MUTED, a * ap(t, on[1]))


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1 = T("But the model"), T("up to age", 0.5)
    s = U + (N - 8 - U) * io(P(t, s0, s1)) ** 1.3
    last = min(N - 1, int(s) + 7) if t > s0 else U
    stop = T("no more premiums", -0.1)
    last = max(last, min(U + 4, U + int(4 * P(t, t0 + 0.5, t0 + 1.7))))
    cols = [
        ("t", 168, WHITE),
        ("age", 250, SOFT),
        ("first group", 438, TEAL),
        ("second group", 640, PINK),
        ("premiums", 822, AMBER),
        ("paid out", 1008, BLUE),
        ("net", 1204, WHITE),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(U, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == U else ap(t, t0 + 0.6 + min(i - U - 1, 7) * 0.16))
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        row = (
            f"{i}", str(D["age"] + i // 12), f"{D['pre'][i]:.6f}", f"{D['post'][i]:.6f}", f"{D['prem'][i]:,.0f}",
            f"{sum(D[k][i] for k in ('ci', 'death', 'death_ci', 'lapse', 'lapse_ci')):,.0f}", f"{'−' if D['net'][i] < 0 else ''}{abs(D['net'][i]):,.0f}",
        )  # fmt: skip
        for (n, x, col), v in zip(cols, row):
            hot = n == "premiums" and i > U
            txt(
                c,
                v,
                x,
                y + 4,
                "M" if hot else "m",
                25,
                mix(col, WHITE, 0.6 * math.sin(math.pi * P(t, stop, stop + 0.9))) if hot else col,
                vis,
                1,
            )
    c.restore()
    X = lambda i: 1380 + i / N * 444
    F_ = lambda v: 850 - v * 400
    txt(c, f"{last + 1}", 1824, 330, "b", 104, WHITE, q, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, q, 1)
    line(c, 1380, 850, 1824, 850, MUTED, q, 2)
    for v in (0.5, 1):
        line(c, 1380, F_(v), 1824, F_(v), LINE, q, 1.5)
        txt(c, f"{v:.0%}", 1366, F_(v) + 8, "r", 22, MUTED, q, 1)
    for g in range(40, 111, 10):
        txt(c, str(g), X((g - 40) * 12), 884, "r", 23, MUTED, q, 0.5)
    txt(c, "age", X(0) - 26, 884, "r", 23, MUTED, q, 1)
    ix = sorted(set(range(0, last + 1, 4)) | {last})
    lo = [(X(i), F_(D["post"][i])) for i in ix]
    hi = [(X(i), F_(D["pre"][i] + D["post"][i])) for i in ix]
    area(c, hi, lo, TEAL, q * 0.55)
    area(c, lo, [(x, 850) for x, _ in lo], PINK, q * 0.6)
    poly(c, hi, TEAL, q, 4)
    poly(c, lo, PINK, q, 4)
    circ(c, *hi[-1], 8, WHITE, q)
    txt(c, "first group", X(256), F_(0.34), "s", 26, WHITE, q * P(t, s1 - 0.6, s1 - 0.1))
    txt(c, "second group", X(415), F_(0.04), "s", 23, WHITE, q * P(t, s1 - 0.6, s1 - 0.1), 0.5)
    f = a * ap(t, stop)
    line(c, X(240), F_(0.78), X(240), 850, AMBER, f, 3, [4, 8])
    txt(c, "the last premium", X(240) + 2, F_(0.8), "s", 25, AMBER, f)
    wrap(c, ("the table", "ends"), 1824, F_(0.275), "s", 25, WHITE, a * ap(t, T("where the mortality")), 1, 1.25)
    arrow(c, X(N) - 4, F_(0.18), X(N) - 4, F_(0.02), WHITE, a * ap(t, T("where the mortality")), 3)
    txt(c, "Amounts in won, expected, for one policy sold.", 96, 991, "r", 22, MUTED, q)


# a thousand policies: each leaves the first group when the model's running total of cancellations, illnesses or deaths reaches one more
def _leave(flow, n):
    when, cum = [], 0.0
    for m, v in enumerate(flow):
        cum += 1000 * v
        while len(when) < min(n, round(cum)):
            when.append(m)
    return when + [N - 1] * (n - len(when))


COUNT = dict(left=433, dead=140, ill=427)
_r = np.random.default_rng(5)
_dies = iter(
    _r.permutation(COUNT["ill"]) < 404
)  # of those who are paid early, 404 keep the policy until they die, and 23 cancel
FATE = [(k, m, k == "ill" and bool(next(_dies))) for k in COUNT for m in _leave(D[k], COUNT[k])]
FATE = [FATE[i] for i in _r.permutation(1000)]
_seat = dict.fromkeys(COUNT, 0)
SEAT = []  # where each policy goes when they are sorted
for _k, *_ in FATE:
    _j = _seat[_k]
    _seat[_k] += 1
    SEAT.append(((_j // 20 + dict(left=0, dead=22.9, ill=31.1)[_k]) * 20.6, _j % 20 * 20.6))
FLOW = {k: [1000 * v for v in year(D[k])] for k in ("left", "dead", "ill", "dead2", "left2")}
assert [round(sum(v)) for v in FLOW.values()] == [433, 140, 427, 405, 23]


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    go, gone, five, once, ill, most, later = (
        T("of these policies", 0.2),
        T("Four hundred and thirty", -0.1),
        T("two thirds of them", -0.1),
        T("A hundred and forty", -0.1),
        T("And four hundred", -0.1),
        T("For most of those", -0.1),
        T("about fourteen", -0.1),
    )
    sort = {"left": gone, "dead": once, "ill": ill}
    mi = (N + 5) * P(t, go, gone + 0.6) ** 1.25
    for i, (kind, m, dies) in enumerate(FATE):
        x0, y0 = i % 52 * 21, i // 52 * 20.6
        e = ap(t, t0 + 0.15 + (i % 52 + i // 52) * 0.012, 0.35)
        mv = io(P(t, gone - 0.1, gone + 1.0))
        x, y = 107 + lerp(x0, SEAT[i][0], mv), 236 + lerp(y0, SEAT[i][1], mv)
        u = clamp((mi - m) / 5)
        col = mix(TEAL, dict(left=MUTED, dead=RED, ill=BLUE)[kind], u)
        on = P(t, sort[kind], sort[kind] + 0.4)
        k = lerp(1, lerp(0.35, 1, on), mv) * (0.75 if kind == "left" else 1)
        pop = 1.6 * math.sin(math.pi * P(t, sort[kind], sort[kind] + 0.5))
        circ(c, x, y, 7.4 + pop, col, a * e * k)
        if kind == "ill":  # the last part, or a cancellation after the claim
            w = P(t, most + 0.2 + SEAT[i][0] / 1060 * 1.2, most + 0.6 + SEAT[i][0] / 1060 * 1.2)
            circ(c, x, y, 4.4, PURPLE if dies else MUTED, a * e * w)
    txt(c, "Age", 1680, 142, "r", 34, MUTED, q, 1)
    txt(c, str(min(110, 40 + int(mi) // 12)), 1824, 146, "b", 72, WHITE, q, 1)
    for n, l, v, col, tt, y, h in (
        ("Cancelled", "before any claim", 433, MUTED, gone, 222, 118),
        ("Paid once", "at death, all of it", 140, RED, once, 354, 118),
        ("Paid early", "404 get the last part later", 427, BLUE, ill, 486, 160),
    ):
        f = a * ap(t, tt)
        card(c, 1264, y, 560, h, col, f, 18)
        txt(c, n, 1296, y + 50, "s", 34, WHITE, f)
        if h == 118:
            txt(c, l, 1296, y + 90, "r", 26, SOFT, f)
        else:
            g = a * ap(t, most)
            circ(c, 1306, y + 84, 9, PURPLE, g)
            txt(c, "404 get the last part, at death", 1326, y + 94, "r", 26, SOFT, g)
            circ(c, 1306, y + 122, 9, MUTED, g)
            txt(c, "23 cancel after the claim", 1326, y + 132, "r", 26, SOFT, g)
        txt(c, f"{v}", 1796, y + 80 - (18 if h > 118 else 0), "b", 66, SOFT if col == MUTED else col, f, 1)
    # when it happens, by age: every row has a scale of its own
    X = lambda y: 330 + y * 20.8
    bw = 18.4
    for yb, n, sub, parts, top, h_, cue in (
        (764, "Cancelled", "before any claim", (("left", MUTED),), 100, 76, gone),
        (860, "Paid early", "", (("ill", BLUE),), 14, 76, ill),
        (956, "At death", "once, or the last part", (("dead2", PURPLE), ("dead", RED)), 26, 80, once),
    ):
        f = a * ap(t, t0 + 0.4) * lerp(0.45, 1, P(t, cue, cue + 0.4))
        txt(c, n, 96, yb - (34 if sub else 16), "s", 27, WHITE, f)
        txt(c, sub, 96, yb - 6, "r", 22, MUTED, f)
        line(c, X(0) - 6, yb + 1, X(71), yb + 1, MUTED, f, 2)
        for y in range(YEARS):
            base = yb
            for k, col in parts:
                e = clamp(mi / 12 - y) if k != "dead2" else clamp(P(t, most, most + 1.2) * 75 - y)
                h = FLOW[k][y] / top * h_ * e
                rect(c, X(y), base - h, bw, h, col, f if k != "dead2" else a, 2)
                base -= h
    f = a * ap(t, five)
    line(c, X(0), 676, X(5) - 3, 676, WHITE, f, 3)
    txt(c, "two thirds in the first five years", X(5) + 12, 685, "s", 26, WHITE, f)
    for g in range(40, 111, 10):
        txt(c, str(g), X(g - 40) + bw / 2, 986, "r", 22, MUTED, q, 0.5)
    # from the early payment to the last part
    f = a * ap(t, later)
    u = io(P(t, later, later + 0.7))
    x1, x2 = X(AVG["ill"] - 40), X(AVG["dead2"] - 40)
    line(c, x1, 784, x1, 858, WHITE, f, 3, [4, 7])
    line(c, x2, 784, x2, 954, WHITE, f, 3, [4, 7])
    arrow(c, x1, 790, lerp(x1, x2, u), 790, WHITE, f, 4)
    txt(c, "about 14 years", x2 + 18, 798, "s", 27, WHITE, f)
    txt(c, "Expected numbers, rounded", 1824, 690, "r", 22, MUTED, q, 1)


AVG = {k: 40 + sum((i + 0.5) * v for i, v in enumerate(D[k])) / sum(D[k]) / 12 for k in ("ill", "dead2")}
assert [round(v, 1) for v in AVG.values()] == [68.5, 82.5]
PRICE = {k: round(v) for k, v in D["price"].items()}


def s_early(c, t, a, t0):
    T = lambda w, d=0: at("early", w, d)
    head(c, t, a, t0, "The results", "What does it cost to be paid early?")
    price, late, early, same, soon, stop, so = (
        T("Price the policy", -0.1),
        T("once with everything", -0.1),
        T("and once with eighty", -0.1),
        T("It's the same", -0.1),
        T("But money that", -0.1),
        T("stops earning", -0.1),
        T("So the premium", -0.1),
    )
    q = a * ap(t, t0 + 0.2)
    X = lambda g: 132 + (g - 40) * 20.6
    for i, (name, on, col) in enumerate((("Everything paid at death", late, RED), ("80% paid early", early, BLUE))):
        y = 222 + i * 262
        h = P(t, on, on + 0.4)
        f = q * lerp(0.45, 1, h)
        card(c, 96, y, 1130, 246, mix(LINE, col, h * 0.9), f, 20)
        txt(c, name, 132, y + 50, "b", 34, WHITE, f)
        base = y + 196
        line(c, X(40), base, X(81), base, MUTED, f, 2)
        for g in range(40, 81, 10):
            txt(c, str(g), X(g), y + 228, "r", 22, MUTED, f, 0.5)
        for k in range(20):
            e = out(P(t, on + k * 0.02, on + 0.4 + k * 0.02))
            cut = 1 if i and 40 + k >= ILL_AT else 0
            rect(c, X(40 + k) + 1, base - 16 * e, 18.6, 16 * e, AMBER, a * (1 - cut), 2)
            rect(c, X(40 + k) + 1.5, base - 15, 17.6, 14, DIM, f * cut, 2, 1.5)
        p = 12.4
        if i == 0:
            squares(c, X(DIES) + 4, base - 2, 100, 10, p, RED, a, P(t, on + 0.3, on + 1.1), wave=True)
            line(c, X(DIES), y + 66, X(DIES), base, RED, a * ap(t, on + 0.2), 4)
            txt(c, "₩100 million", X(DIES) + 142, base - 60, "b", 30, RED, a * ap(t, on + 0.6))
            txt(c, "at death, at 66", X(DIES) + 142, base - 24, "r", 25, SOFT, a * ap(t, on + 0.6))
        else:
            squares(c, X(ILL_AT) + 4, base - 2, 80, 10, p, BLUE, a, P(t, on + 0.3, on + 1.0), wave=True)
            line(c, X(ILL_AT), y + 66, X(ILL_AT), base, PINK, a * ap(t, on + 0.2), 4)
            txt(c, "₩80 million", X(ILL_AT) + 114, base - 60, "b", 28, BLUE, a * ap(t, on + 0.6))
            txt(c, "ill at 52", X(ILL_AT) + 116, base - 24, "r", 25, SOFT, a * ap(t, on + 0.6))
            squares(c, X(DIES) + 4, base - 2, 20, 10, p, PURPLE, a, P(t, on + 0.8, on + 1.3), wave=True)
            line(c, X(DIES), y + 66, X(DIES), base, RED, a * ap(t, on + 0.7), 4)
            txt(c, "₩20 million", X(DIES) + 42, base - 60, "b", 30, PURPLE, a * ap(t, on + 1.0))
            txt(c, "at death", X(DIES) + 42, base - 24, "r", 25, SOFT, a * ap(t, on + 1.0))
            e = a * ap(t, soon)
            x1, x2, yy = X(ILL_AT) + 4, X(DIES) - 6, y + 48
            poly(c, [(x2, yy + 14), (x2, yy), (x1, yy), (x1, yy + 14)], WHITE, e, 3, io(P(t, soon, soon + 0.7)))
            txt(c, "14 years without interest", x2 + 20, yy + 8, "s", 26, WHITE, a * ap(t, stop))
    f = a * ap(t, same)
    line(c, 1102, 372, 1102, 600, WHITE, f, 3)
    rect(c, 1002, 430, 200, 92, INK, f, 20)
    rect(c, 1002, 430, 200, 92, WHITE, f, 20, 2.5)
    wrap(c, ("the same", "₩100 million"), 1102, 467, "s", 27, WHITE, f, 0.5, 1.3)
    # what the early payment would have earned
    f = a * ap(t, soon)
    card(c, 96, 746, 1130, 210, LINE, f, 20, INK)
    txt(c, "₩80 million, left to earn 2.5% a year", 132, 796, "s", 29, WHITE, f)
    grow = io(P(t, stop, stop + 1.4))
    for i in range(15):
        v = 80 * 1.025**i
        e = clamp(grow * 15 - i) if i else P(t, soon, soon + 0.4)
        h1, h2 = 80 * 1.05, (v - 80) * 1.05
        x = 742 + i * 31
        rect(c, x, 930 - h1 * e, 26, h1 * e, BLUE, f, 2)
        rect(c, x, 930 - h1 * e - h2 * e, 26, h2 * e, LIME, f, 2)
    txt(c, "after 14 years", 132, 846, "r", 27, SOFT, a * ap(t, stop + 0.6))
    txt(c, f"₩{80 * 1.025**14:,.0f} million", 130, 908, "b", 50, LIME, a * ap(t, stop + 0.6))
    # the two premiums
    f = a * ap(t, price)
    card(c, 1250, 222, 574, 734, mix(LINE, AMBER, 0.7), f, 20)
    txt(c, "Level premium, a month", 1284, 276, "s", 30, SOFT, f)
    z, k = 812, 400 / PRICE["early"]
    line(c, 1284, z, 1790, z, MUTED, f, 2)
    for i, (key, l, on) in enumerate((("late", "all at death", late + 0.8), ("early", "80% early", so - 0.3))):
        x = 1306 + i * 250
        e = io(P(t, on, on + (1.2 if i else 0.9)))
        g = a * ap(t, on)
        h = PRICE[key] * k * e
        rect(c, x, z - h, 212, h, AMBER, g * (0.55 if i == 0 else 1), 8)
        txt(c, f"₩{PRICE[key]:,}", x + 106, z - h - 18, "b", 38, AMBER if i else mix(AMBER, WHITE, 0.35), g, 0.5)
        txt(c, l, x + 106, z + 42, "s", 28, WHITE, f, 0.5)
    g = a * ap(t, T("twenty-four", 0.1))
    y1 = z - PRICE["late"] * k
    line(c, 1306, y1, 1768, y1, WHITE, g, 3, [5, 8])
    txt(c, "+24%", 1662, y1 + 72, "b", 62, INK, g, 0.5)
    txt(c, "With no interest at all, the two", 1284, 896, "r", 26, SOFT, a * ap(t, so + 1.0))
    txt(c, "would cost the same.", 1284, 930, "r", 26, SOFT, a * ap(t, so + 1.0))
    txt(
        c,
        "A what-if: krlib’s policies pay 50% or 80% early. Benefits only, no costs, at the model’s 2.5% interest, with the last part held at ₩20 million.",
        96,
        991,
        "r",
        22,
        MUTED,
        a * ap(t, price),
    )


PARTS = (  # what the insurer pays out: (key, words, colour), from the largest down
    ("last", "Last parts", PURPLE),
    ("early", "Early payments", BLUE),
    ("once", "Deaths, no claim", RED),
    ("gone", "Cancellations", MUTED),
    ("cost", "Costs, commission", SOFT),
)
YR = {k: [sum(v) / 1e6 for v in zip(*(year(D[j]) for j in js))] for k, js in dict(
    prem=["prem"], last=["death_ci"], early=["ci"], once=["death"], gone=["lapse", "lapse_ci"], cost=["exp", "comm", "cexp"]).items()}  # fmt: skip
ALL = {k: sum(v) for k, v in YR.items()}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    come, go, big, early, last, how = (
        T("Premiums come in", -0.1),
        T("and payments go", -0.1),
        T("The biggest block", -0.1),
        T("the early payments", -0.1),
        T("It's the last parts", -0.1),
        T("How can", -0.1),
    )
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z, K = 214, 22.68, 474, 64
    X = lambda i: X0 + i * BW
    for v in (3, 2, 1, -1, -2, -3):
        line(c, X0, Z - v * K, X(71), Z - v * K, LINE, q, 1.2)
        txt(c, f"{'−' if v < 0 else ''}₩{abs(v)}m", X0 - 16, Z - v * K + 8, "r", 23, MUTED, q, 1)
    txt(c, "0", X0 - 16, Z + 8, "r", 23, MUTED, q, 1)
    lit = {k: 1 - 0.65 * P(t, big, big + 0.4) for k in YR}
    lit["early"] = max(
        lit["early"], P(t, early, early + 0.4) * (1 - 0.65 * P(t, last, last + 0.4)), P(t, how, how + 0.4)
    )
    lit["last"] = max(lit["last"], P(t, last, last + 0.4))
    for i in range(YEARS):
        x, w = X(i) + 1.5, BW - 3
        e = out(P(t, come + i * 0.05, come + 0.5 + i * 0.05))
        h = YR["prem"][i] * K * e
        rect(c, x, Z - h, w, h, AMBER, a * lit["prem"], 2)
        e = out(P(t, go - 0.2 + i * 0.022, go + 0.3 + i * 0.022))
        y = Z + 1
        for k, _, col in PARTS[::-1]:
            h = YR[k][i] * K * e
            rect(c, x, y, w, max(0, h - 0.6), col, a * lit[k], 1.5)
            y += h
    line(c, X0, Z, X(71), Z, MUTED, q, 2)
    for g in range(40, 111, 10):
        txt(c, str(g), X(g - 40) + BW / 2, 734, "r", 23, MUTED, q, 0.5)
    txt(c, "age", X0 - 16, 734, "r", 23, MUTED, q, 1)
    for i0, i1, s, l, y, col in (
        (0, 20, come + 0.5, "20 years of premiums", 222, AMBER),
        (20, 71, T("for fifty more", -0.1), "and 50 more years of payments", 222, WHITE),
    ):
        f = a * ap(t, s)
        x0, x1 = X(i0) + 4, X(i1) - 4
        u = io(P(t, s, s + 0.8))
        poly(c, [(x0, y + 14), (x0, y), (lerp(x0, x1, u), y)], col, f, 3)
        line(c, x1, y, x1, y + 14, col, f * P(u, 0.95, 1), 3)
        txt(c, l, (x0 + x1) / 2, y + 40, "s", 28, col, f, 0.5)
    # the totals
    w = (1728 - 5 * 14) / 6
    for i, (k, l, col) in enumerate((("prem", "Premiums", AMBER), *PARTS)):
        on = (come + 0.4, last, early, go + 0.9, go + 1.0, go + 1.1)[i]
        x = 96 + i * (w + 14)
        f = a * ap(t, t0 + 0.3 + i * 0.06)
        h = P(t, on, on + 0.4)
        dim = lit[k]
        card(c, x, 766, w, 190, mix(LINE, col, h), f * lerp(0.5, 1, dim), 16, INK)
        rect(c, x + 22, 790, 22, 22, col, f * dim, 5)
        txt(c, l, x + 52, 810, "s", 22.5, mix(SOFT, WHITE, h), f * lerp(0.6, 1, dim))
        v = ALL[k] * io(P(t, on, on + 0.9))
        g = a * ap(t, on)
        txt(c, f"₩{v:.1f}", x + 20, 876, "b", 54, WHITE if col in (SOFT, MUTED) else col, g * lerp(0.5, 1, dim))
        txt(c, "million", x + 22, 920, "r", 26, SOFT, g * lerp(0.5, 1, dim))
    for i, s in enumerate(("20%?", "80%")):
        txt(c, s, 96 + (i + 1) * (w + 14) + w - 20, 920, "b", 40, WHITE, a * ap(t, how + 0.3 + i * 0.7), 1)
    txt(
        c,
        "Expected amounts a year for one policy sold, not discounted. The price and the rates come from different sources, so this shows no profit or loss.",
        96,
        991,
        "r",
        22,
        MUTED,
        q,
    )


VAL = [1.05 * v / 1e6 for v in D["value"]]  # 105% of the savings at each birthday, in ₩ million
MEAN = sum(D["death_ci"]) / sum(D["dead2"]) / 1e6
CROSS = 40 + next(y for y, v in enumerate(VAL) if v > 20) - 1 + 7 / 12  # the 79th month-end, which data.py checks


def s_last(c, t, a, t0):
    T = lambda w, d=0: at("last", w, d)
    head(c, t, a, t0, "The results", "How much is the last part?")
    pro, five, more, this, nothing, mean, each, ifs, eight, check_ = (
        T("The contract promises", -0.1),
        T("or a hundred and five", -0.1),
        T("if that's more", -0.1),
        T("This model", -0.1),
        T("as if nothing", -0.1),
        T("and the last part comes", -0.1),
        T("But each insurer", -0.1),
        T("If it stayed", -0.1),
        T("would be eight", -0.1),
        T("So check", -0.1),
    )
    q = a * ap(t, t0 + 0.2)
    card(c, 96, 222, 1130, 560, LINE, q, 20)
    X = lambda g: 196 + (g - 40) * 14.1
    Y = lambda v: 722 - v * 4.3
    for v in (0, 20, 40, 60, 80, 100):
        line(c, X(40), Y(v), X(110), Y(v), MUTED if v == 0 else LINE, q, 2 if v == 0 else 1.2)
        txt(c, f"₩{v}m" if v else "0", X(40) - 14, Y(v) + 8, "r", 22, MUTED, q, 1)
    for g in range(40, 111, 10):
        txt(c, str(g), X(g), 756, "r", 22, MUTED, q, 0.5)
    txt(c, "age", X(40) - 26, 756, "r", 22, MUTED, q, 1)
    f = a * ap(t, pro)
    e = io(P(t, pro, pro + 1.2))
    low = 1 - 0.6 * P(t, this, this + 0.4) * (1 - P(t, ifs, ifs + 0.4))
    poly(c, [(X(40), Y(20)), (X(110), Y(20))], PURPLE, f * low, 5, e, [16, 10])
    txt(c, "₩20 million", X(110) - 6, Y(20) + 36, "s", 28, PURPLE, f * low, 1)
    # the savings, and 105% of them
    e = io(P(t, five, more + 0.2))
    pts = [(X(40 + i), Y(v)) for i, v in enumerate(VAL)]
    hot = 1 - 0.55 * P(t, ifs, ifs + 0.4)
    poly(c, pts, LIME, a * hot * P(e, 0, 0.05), 5, e)
    txt(c, "105% of the savings", X(63), Y(83), "s", 29, LIME, a * ap(t, five + 0.8) * hot, 1)
    # the larger of the two
    k = io(P(t, more, more + 1.2))
    big = [(X(40), Y(20)), (X(CROSS), Y(20)), *[p for p in pts if p[0] > X(CROSS)]]
    poly(c, big, PURPLE, a * P(k, 0, 0.05) * hot, 13, k)
    poly(c, pts, LIME, a * hot * P(k, 0, 0.05), 4, e)
    txt(
        c,
        "the larger one is paid",
        X(60.5),
        Y(60),
        "s",
        29,
        WHITE,
        a * ap(t, more + 0.3) * (1 - P(t, this, this + 0.4)),
    )
    # an illness at 52: in this model the savings go on as they were
    f = a * ap(t, this)
    line(c, X(ILL_AT), Y(0), X(ILL_AT), Y(72), PINK, f, 3, [4, 8])
    txt(c, "a claim at 52", X(ILL_AT) + 2, Y(75), "s", 25, PINK, f, 0.5)
    u = io(P(t, nothing - 0.3, nothing + 1.1))
    if u > 0 and t < mean + 0.5:
        g = lerp(ILL_AT, 90, u)
        i = int(g - 40)
        circ(c, X(g), Y(lerp(VAL[i], VAL[i + 1], g - 40 - i)), 13, WHITE, a * (1 - P(t, mean, mean + 0.5)))
    txt(c, "this model: no change", X(110), Y(86), "s", 27, WHITE, a * ap(t, nothing) * hot, 1)
    f = a * ap(t, mean)
    circ(c, X(AVG["dead2"]), Y(MEAN), 12, WHITE, f)
    txt(c, "₩89 million", X(AVG["dead2"]) - 4, Y(MEAN) - 30, "b", 38, WHITE, f, 1)
    txt(c, "on average", X(AVG["dead2"]) - 16 - tw("₩89 million", "b", 38), Y(MEAN) - 30, "r", 28, SOFT, f, 1)
    # other rules that an insurer can have
    i0 = ILL_AT - 40
    for j, (cut, grow) in enumerate(((0.8, 0.75), (0.55, 0.45), (0.3, 0.3))):
        e = io(P(t, each + 0.1 + j * 0.2, each + 1.0 + j * 0.2))
        alt = [(X(40 + i), Y(VAL[i0] * cut + (VAL[i] - VAL[i0]) * grow)) for i in range(i0, 71)]
        line(c, X(ILL_AT), Y(VAL[i0]), X(ILL_AT), Y(VAL[i0] * cut), SOFT, a * P(e, 0, 0.1) * 0.8, 3)
        poly(c, alt, SOFT, a * P(e, 0, 0.05) * 0.8, 3.5, e, [3, 9])
    txt(c, "other rules", X(110), Y(56), "s", 27, SOFT, a * ap(t, each + 0.8), 1)
    # what that does to the insurer's payments
    card(c, 1250, 222, 574, 560, LINE, q, 20)
    txt(c, "All the last parts,", 1284, 276, "s", 30, WHITE, q)
    txt(c, "for each policy sold", 1284, 314, "r", 27, SOFT, q)
    z, kk = 700, 320 / ALL["last"]
    line(c, 1284, z, 1790, z, MUTED, q, 2)
    for i, (v, on, l1, l2, col) in enumerate(
        (
            (ALL["last"], t0 + 0.4, "savings", "grow on", PURPLE),
            (D["flat"] / 1e6, ifs + 0.3, "always", "₩20 million", PURPLE),
        )
    ):
        x = 1306 + i * 250
        f = a * ap(t, on)
        e = io(P(t, on if i == 0 else eight - 0.5, on + 0.9 if i == 0 else eight + 0.2))
        rect(c, x, z - v * kk * e, 212, v * kk * e, col, f * (1 if i else hot), 8)
        txt(
            c,
            f"₩{v:.0f} million",
            x + 106,
            z - v * kk * e - 18,
            "b",
            36,
            col,
            (f if i == 0 else a * ap(t, eight - 0.2)) * (1 if i else lerp(0.6, 1, hot)),
            0.5,
        )
        wrap(c, (l1, l2), x + 106, z + 34, "s", 25, WHITE, f, 0.5, 1.2)
    # where the model does it
    f = a * ap(t, check_)
    card(c, 96, 800, 1728, 156, AMBER, f, 18, INK, 3)
    txt(c, "Check this first", 132, 850, "b", 34, AMBER, f)
    x = 132
    for s, col in (
        ("resid_db_pp(t, s)", WHITE),
        (" = max(", SOFT),
        ("resid_nominal_pp(s)", PURPLE),
        (", ", SOFT),
        ("resid_floor_mult() * pol_val_pp(t)", LIME),
        (")", SOFT),
    ):
        txt(c, s, x, 918, "M", 34, col, f)
        x += tw(s, "M", 34)
    txt(
        c,
        "One insurer’s terms say that the savings can be lower after an early payment.",
        1790,
        850,
        "r",
        26,
        SOFT,
        a * ap(t, check_ + 0.4),
        1,
    )
    txt(c, "The dotted lines only sketch what other rules could look like.", 96, 991, "r", 22, MUTED, a * ap(t, each))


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
            ("CI_KR_S", "the model", "the model"),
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
    txt(c, "krlib/products/ci_insurance", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "after"), ("The model", "model", "repeat"), ("The results", "thousand", "last")],
)
