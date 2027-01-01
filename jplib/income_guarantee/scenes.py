"""Survivor Income Term explainer: the product, and the IncomeTerm_JP_S model of jplib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, gap=dict(month=0.3))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, blue the income, purple the guaranteed payments after the end of the
# cover, red death and its chance, teal policies in force, pink lapses, lime interest, grey expenses and commission.
D = film.data
S = D["1"]  # model point 1: a man of 30, covered to 65, one value per month
B = D["block"]  # the same policy, sold a hundred thousand times
N, G, END = S["cover"], S["guar"], S["n"]  # 420 months of cover, 24 payments at least, 443 months in the projection
INCOME, PREM = S["income"], S["premium"]
YR = D["year"]


def yen(v, d=0):
    return f"{'−' if v < 0 else ''}¥{abs(v):,.{d}f}"


def mln(v, d=1):
    return f"{'−' if v < 0 else ''}¥{abs(v) / 1e6:,.{d}f} million"


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def person(c, x, base, h, col, a=1.0, dead=0.0):
    """a head and shoulders of height h, standing on `base`; `dead` fades the fill and leaves an outline"""
    if a < 0.004:
        return
    y = base - h * 0.5
    b = skia.Path()
    l, r = x - h * 0.4, x + h * 0.4
    b.moveTo(l, base)
    b.lineTo(l, y + h * 0.32)
    b.cubicTo(l, y - h * 0.04, r, y - h * 0.04, r, y + h * 0.32)
    b.lineTo(r, base)
    b.close()
    for path in (b, skia.Path.Circle(x, y - h * 0.26, h * 0.22)):
        c.drawPath(path, pt(col, a * lerp(1, 0.1, dead)))
        if dead:
            c.drawPath(path, pt(col, a * dead, max(2, h * 0.03)))


def family(c, x, base, h, grown, col, a=1.0):
    """the other parent and two children, who are as tall as the parent when `grown` is 1"""
    person(c, x, base, h, col, a)
    x += h * 0.5
    for s in (lerp(0.56, 0.98, grown), lerp(0.42, 0.92, grown)):
        person(c, x + h * s * 0.42, base, h * s, col, a)
        x += h * s * 0.84 + h * 0.07


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    # one row for each of ten lives: small premiums until the death, and then an income, always to the same end
    X0, pw, Y0, ph, n = 1080, 37, 300, 59, 20
    q = a * ap(t, 0.3, 0.8)
    s = P(t, 0.5, T("not all at once", 1.0)) * n
    xe = X0 + n * pw + 4
    for r in range(10):
        d, y = 1 + 2 * r, Y0 + r * ph
        for i in range(n):
            e = out(clamp(s - i))
            h = (8 if i < d else 42) * e
            rect(c, X0 + i * pw, y - h, pw - 8, h, AMBER if i < d else BLUE, q, 3 if i < d else 6)
        e = out(clamp((s - d) * 1.4))
        circ(c, X0 + d * pw - 4, y - 5, 11 * e + 9 * math.sin(math.pi * e), RED, q * 0.9 * (1 if e > 0 else 0))
    f = a * ap(t, 0.9)
    line(c, xe, Y0 - 66, xe, Y0 + 9 * ph + 18, SOFT, f * 0.9, 3, [10, 10])
    y = Y0 + 9 * ph + 66
    txt(c, "Premiums", X0, y, "s", 34, AMBER, a * ap(t, 1.0))
    txt(c, "Income, every month", xe, y, "s", 34, BLUE, a * ap(t, T("every month", -0.1)), 1)
    v = ap(t, 0.3, 0.8)
    txt(c, "Japan", 104, 246 + 20 * (1 - v), "s", 44, AMBER, a * v)
    for i, w in enumerate(("Survivor", "Income", "Term")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, w, 94, 410 + i * 172 + 30 * (1 - v), "b", 178, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 846 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "jplib · IncomeTerm_JP_S", 104, 918 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "An income for the family")
    q = a * ap(t, t0 + 0.2)
    cov, die, fam, inc, unt = (
        T("covered up"),
        T("he dies"),
        T("his family"),
        T("a hundred and fifty", -0.15),
        T("until the"),
    )
    liv, non, cash, cost, amt = (
        T("If he lives"),
        T("nothing comes"),
        T("There is no"),
        T("So it costs"),
        T("two thousand"),
    )
    X = lambda age: 450 + (age - 30) * 22.8
    # both outcomes on one scale: a month's income is 232 px high, a month's premium 4 px
    for r, (y, hgt, name) in enumerate(((226, 412, "If he dies before 65"), (662, 282, "If he lives to 65"))):
        f = q * (1 if r == 0 else lerp(0.35, 1, P(t, liv - 0.2, liv + 0.2)))
        card(c, 96, y, 1190, hgt, (BLUE if t > inc else LINE) if r == 0 else (SOFT if t > non else LINE), f, 20)
        txt(c, name, 134, y + 58, "s", 34, WHITE, f)
        yb = y + hgt - 62
        for g in range(30, 66, 5):
            txt(c, str(g), X(g), yb + 40, "r", 23, MUTED, f, 0.5)
        if r == 0:
            gone = P(t, die + 0.25, die + 0.7)
            person(c, 166, yb, 136, mix(TEAL, RED, gone), f, gone)
            g = P(t, fam, fam + 0.5)
            family(c, 279, yb, 114, 0.0, mix(MUTED, BLUE, g), f * lerp(0.55, 1, g))
            txt(c, "a man of 30", 134, y + 106, "s", 28, TEAL, f * (1 - gone))
            txt(c, "dies at 45", 134, y + 106, "s", 28, RED, f * gone)
            age = 30 + 15 * io(P(t, cov, die + 0.4))
            e = f * (1 - 0.45 * gone)
            rect(c, X(30), y + 150, (X(65) - X(30)) * io(P(t, cov, T("sixty-five", 0.5))), 30, TEAL, e * 0.22, 6)
            txt(c, "covered to 65", X(30) + 14, y + 173, "s", 23, TEAL, e * ap(t, cov + 0.4))
        else:
            person(c, 160, yb, 116, TEAL, f)
            family(c, 254, yb, 88, 1.0, MUTED, f * 0.55)
            age = 30 + 35 * io(P(t, liv, non + 0.4))
        for i in range(35):
            e = clamp(age - 30 - i)
            rect(c, X(30 + i) + 1, yb - 5, 20 * e, 5, AMBER, f, 2)
        if r == 0:
            g = f * ap(t, die + 0.2)
            line(c, X(45), y + 142, X(45), yb, RED, g, 3)
            circ(c, X(45), y + 142, 10, RED, g)
            for i in range(20):
                s = lerp(inc, unt + 0.7, i / 19)
                e = out(P(t, s, s + 0.4))
                rect(c, X(45 + i) + 1, yb - 232 * e, 20, 232 * e, BLUE, f, 4)
            g = f * ap(t, unt)
            line(c, X(65) + 1, y + 84, X(65) + 1, yb + 6, SOFT, g, 3, [10, 10])
            g = f * ap(t, T("thousand yen"))
            w = tw("¥150,000 every month", "s", 30) + 44
            rect(c, X(55) - w / 2, yb - 148, w, 60, INK, g, 30)
            txt(c, "¥150,000 every month", X(55), yb - 107, "s", 30, WHITE, g, 0.5)
        else:
            g = f * ap(t, non)
            txt(c, "Nothing comes back", X(65), y + 104, "b", 44, WHITE, g, 1)
            g = f * ap(t, cash)
            w = tw("no cash value", "r", 30)
            cross(c, X(65) - w - 32, y + 145, 9, SOFT, g, P(t, cash, cash + 0.5), 4)
            txt(c, "no cash value", X(65), y + 156, "r", 30, SOFT, g, 1)
    txt(c, "Severe disability counts as death, and pays the same income.", 96, 980, "r", 23, MUTED, q * ap(t, fam))
    # one month's premium and one month's income, to scale
    f, g = a * ap(t, inc), a * ap(t, cost)
    yb, K = 888, 570 / INCOME
    e = out(P(t, inc, inc + 0.9))
    txt(c, "One month, to scale", 1590, 268, "s", 32, SOFT, f, 0.5)
    rect(c, 1610, yb - INCOME * K * e, 200, INCOME * K * e, BLUE, a, 10)
    rect(c, 1372, yb - PREM * K * out(P(t, cost, cost + 0.6)), 200, PREM * K, AMBER, g, 3)
    line(c, 1352, yb + 4, 1828, yb + 4, MUTED, f, 2)
    txt(c, yen(INCOME), 1710, yb - INCOME * K + 62, "b", 38, INK, f * P(e, 0.8, 1), 0.5)
    txt(c, "income", 1710, yb + 46, "s", 30, BLUE, f, 0.5)
    txt(c, "premium", 1472, yb + 46, "s", 30, AMBER, g, 0.5)
    txt(c, yen(PREM), 1472, yb - 34, "b", 54, AMBER, a * ap(t, amt), 0.5)
    txt(c, "Premium for a non-smoker in good health", 1824, 980, "r", 23, MUTED, a * ap(t, amt + 0.6), 1)


def s_fall(c, t, a, t0):
    T = lambda w, d=0: at("fall", w, d)
    head(c, t, a, t0, "How it works", "The earlier, the longer")
    q = a * ap(t, t0 + 0.2)
    first, mid, late, ev, suit, grow = (
        T("In the first"),
        T("At forty-five"),
        T("At sixty"),
        T("Every month"),
        T("And that suits"),
        T("as the children"),
    )
    X = lambda age: 150 + (age - 30) * 27.2
    Y = lambda r: 262 + r * 18.6  # the row of a death r years after the start
    rows = {0: first, 15: mid, 30: late}
    sweep = io(P(t, ev, T("away", 0.3))) * 35
    # the red dot runs up the diagonal, and its bar grows: the earlier the death, the longer the income
    v = 32 * (1 - io(P(t, t0 + 0.5, T("lasts", 0.3))))
    for g in range(30, 66, 5):
        txt(c, str(g), X(g), Y(35) + 34, "r", 23, MUTED, q, 0.5)
    txt(c, "age", X(30) - 26, Y(35) + 34, "r", 23, MUTED, q, 1)
    for r in range(35):
        on = a * (clamp(sweep - r) if r not in rows else max(clamp(sweep - r), ap(t, rows[r])))
        hot = r in rows
        rect(c, X(30), Y(r) + 5, X(30 + r) - X(30), 4, AMBER, on * (0.9 if hot else 0.35), 2)
        rect(c, X(30 + r), Y(r), X(65) - X(30 + r), 14, BLUE, on * (1 if hot else 0.42), 4)
        circ(c, X(30 + r), Y(r) + 7, 9 if hot else 4, RED, on)
    f = q * (1 - P(t, first, first + 0.3))
    rect(c, X(30), Y(v) + 5, X(30 + v) - X(30), 4, AMBER, f * 0.9, 2)
    rect(c, X(30 + v), Y(v), X(65) - X(30 + v), 14, BLUE, f, 4)
    circ(c, X(30 + v), Y(v) + 7, 11, RED, f)
    f = q * (1 - P(t, first - 0.1, first + 0.3)) * ap(t, t0 + 0.9)
    txt(c, "dies here", X(30 + v) + 8, Y(v) - 12, "s", 26, RED, f, 1) if v > 5 else None
    line(c, X(65) + 2, 236, X(65) + 2, Y(35) + 6, SOFT, q, 3, [10, 10])
    txt(c, "65", X(65) + 2, 226, "b", 28, WHITE, q, 0.5)
    k = 420 - int(round(12 * v)) if t < first else N - min(419, int(sweep * 12)) if t > ev else None
    f = q * (1 - P(t, first - 0.1, first + 0.3)) + a * ap(t, ev - 0.2) * (1 - P(t, suit - 0.3, suit + 0.1))
    if k:
        txt(c, "payments left", 1676, 146, "r", 34, MUTED, f, 1)
        txt(c, str(k), 1824, 146, "b", 72, BLUE, f, 1)
    for r, (t1, l1, n, kid) in enumerate(
        ((first, "dies in the first month", 420, 0.0), (mid, "dies at 45", 240, 0.62), (late, "dies at 60", 60, 1.0))
    ):
        f = a * ap(t, t1)
        y = Y(r * 15) + 7
        line(c, X(65) + 14, y, 1186, y, SOFT, f * 0.7, 2.5)
        txt(c, l1, 1204, y + 10, "s", 30, RED, f)
        txt(c, yen(n * INCOME), 1204, y + 74, "b", 58, WHITE, f)
        txt(c, f"{n} payments", 1204, y + 114, "r", 28, SOFT, f)
        g = a * ap(t, suit + r * 0.18)
        family(c, 1622, y + 112, 90, kid * io(P(t, grow, grow + 1.2)), BLUE, g)
    txt(c, "¥150,000 a month", X(65), Y(35) + 76, "s", 27, BLUE, q, 1)


def s_level(c, t, a, t0):
    T = lambda w, d=0: at("level", w, d)
    head(c, t, a, t0, "How it works", "Less and less at stake")
    q = a * ap(t, t0 + 0.2)
    up, fold, less, cost, dbl, lev = (
        T("His chance"),
        T("fourteen-fold"),
        T("But there is"),
        T("So the cost"),
        T("never even"),
        T("and one level"),
    )
    X0, pw = 452, 39.2
    X = lambda i: X0 + i * pw
    Q = [S["q"][12 * i] for i in range(35)]
    L = [INCOME * S["count"][12 * i] for i in range(35)]
    R = D["risk"]
    rows = (
        (392, 148, Q, RED, "Chance of dying", "in one year", up, 0.07),
        (604, 148, L, BLUE, "Left to pay", "if he dies at that age", less, 0.05),
        (908, 226, R, RED, "Cost of the risk", "in one year", cost, 0.05),
    )
    for r, (y0, H, V, col, l1, l2, s, lag) in enumerate(rows):
        f = q * lerp(0.4, 1, P(t, s - 0.2, s + 0.2))
        if r:
            txt(c, "×" if r == 1 else "=", 112, y0 - 52, "b", 46, WHITE, f, 0.5)
        txt(c, l1, 146, y0 - 62, "b", 36, col, f)
        txt(c, l2, 146, y0 - 24, "r", 26, SOFT, f)
        line(c, X0 - 8, y0 + 3, X(35) + 2, y0 + 3, MUTED, f, 2)
        top = max(V)
        for i, v in enumerate(V):
            e = out(P(t, s + i * lag, s + i * lag + 0.5))
            h = v / top * H * e
            rect(c, X(i) + 3, y0 - h, pw - 6, h, col, a * (0.92 if r < 2 else 1), 4)
    for g in range(30, 65, 5):
        txt(c, str(g), X(g - 30) + pw / 2, 946, "r", 24, MUTED, q, 0.5)
    txt(c, "64", X(34) + pw / 2, 946, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 14, 946, "r", 24, MUTED, q, 1)
    f = a * ap(t, up + 0.3)
    txt(c, f"{Q[0]:.2%}", X(0) + 3, 392 - 148 * Q[0] / max(Q) - 16, "s", 27, SOFT, f)
    f = a * ap(t, fold)
    txt(c, f"{Q[-1]:.2%}", X(35) - 3, 230, "s", 30, WHITE, f, 1)
    txt(c, "almost 14 times as high", X(35) - 112, 230, "s", 30, RED, f, 1)
    f = a * ap(t, less + 0.4)
    txt(c, yen(L[0]), X(0) + 3, 604 - 148 - 16, "s", 27, SOFT, f)
    f = a * ap(t, less + 1.6)
    txt(c, yen(L[-1]), X(35) - 3, 604 - 34, "s", 27, SOFT, f, 1)
    # the cost of the risk against the premium of a year
    K = 226 / max(R)
    yp = 908 - 12 * PREM * K
    g = a * ap(t, lev)
    for i, v in enumerate(R):
        if v < 12 * PREM:
            hatch(c, X(i) + 3, yp, pw - 6, 908 - v * K - yp, AMBER, g * 0.9)
    e = io(P(t, lev, lev + 1.5))
    line(c, X0 - 4, yp, lerp(X0 - 4, X(35), e), yp, AMBER, g, 6) if e > 0 else None
    f = a * ap(t, cost + 0.5)
    txt(c, yen(round(R[0], -3)), X(0) + 3, 908 - R[0] * K - 16, "s", 27, WHITE, f * (1 - P(t, lev - 0.2, lev + 0.2)))
    k = R.index(max(R))
    f = a * ap(t, dbl)
    txt(c, yen(round(R[k], -3)), X(k) + pw / 2, 908 - R[k] * K - 18, "s", 30, WHITE, f, 0.5)
    txt(
        c,
        yen(round(R[-1], -3)),
        X(35) - 3,
        908 - R[-1] * K - 16,
        "s",
        27,
        WHITE,
        f * (1 - P(t, lev - 0.2, lev + 0.2)),
        1,
    )
    txt(c, "Premium: ¥30,780 a year", X(0) + 3, yp - 18, "s", 30, AMBER, a * ap(t, lev + 0.2))


def s_guarantee(c, t, a, t0):
    T = lambda w, d=0: at("guarantee", w, d)
    head(c, t, a, t0, "How it works", "At least two years")
    q = a * ap(t, t0 + 0.2)
    one, so, past, last, mil = (
        T("One or two"),
        T("So at least"),
        T("even past"),
        T("A death in"),
        T("three point", -0.1),
    )
    # one row for each of the last 36 months of the cover, and one cell for each payment
    M0, pw, ph, n = 384, 19, 16.6, 36
    X = lambda m: 130 + (m - M0) * pw
    Y = lambda r: 262 + r * ph
    yb = Y(n) + 8
    s = P(t, t0 + 0.3, t0 + 1.5) * (n + 8)
    fill = lerp(0, G, io(P(t, past - 0.5, T("the cover", 0.5))))
    dim = P(t, last - 0.1, last + 0.4)
    for r in range(n):
        d, e = M0 + r, out(clamp((s - r) / 8))
        hot = clamp(P(t, one - 0.1, one + 0.3) * (1 - P(t, so - 0.3, so)) * (r >= n - 2) + dim * (r == n - 1))
        b = a * e * lerp(1, 0.3, max(dim, P(t, one - 0.1, one + 0.3) * (1 - P(t, so - 0.3, so))) * (1 - hot))
        if r:
            rect(c, X(M0), Y(r) + ph / 2 - 2, r * pw - 3, 4, AMBER, b * 0.8, 2)
        for m in range(d, max(N, d + G)):
            past_end = m >= N
            f = b * (clamp(fill - (m - N)) if past_end else 1)
            rect(c, X(m) + 1, Y(r) + 1, pw - 3, ph - 3, PURPLE if past_end else BLUE, f, 3)
        circ(c, X(d) - 1, Y(r) + ph / 2 - 0.5, 5, RED, b)
    line(c, X(N) - 1, 236, X(N) - 1, yb, SOFT, q, 3, [10, 10])
    txt(c, "the cover ends", X(N) - 12, 226, "s", 28, WHITE, q, 1)
    txt(c, "guaranteed", X(N) + 12, 226, "s", 28, PURPLE, a * ap(t, past - 0.3))
    for g in range(6):
        txt(c, str(62 + g), X(M0 + 12 * g) - (0 if g else -8), yb + 30, "r", 24, MUTED, q, 0.5)
    txt(c, "his age", X(M0) - 2, yb + 62, "r", 24, MUTED, q)
    f = a * ap(t, one) * (1 - P(t, so - 0.3, so))
    for r, w in ((n - 2, "2 payments"), (n - 1, "1 payment")):
        txt(c, w, X(N) + 18, Y(r) + 14 + (r - n + 1.5) * 20, "s", 28, BLUE, f)
    # the guarantee, and the smallest claim there is
    x = 1356
    f = a * ap(t, so)
    txt(c, "Guaranteed", x, 306, "r", 34, MUTED, f)
    txt(c, "2 years", x, 392, "b", 88, PURPLE, f)
    txt(c, "never fewer than 24 payments", x, 440, "r", 30, SOFT, f)
    txt(c, "or 5 years, chosen at the start", x, 484, "r", 27, MUTED, a * ap(t, so + 1.0))
    f = a * ap(t, last)
    line(c, x, 540, 1824, 540, LINE, f, 2)
    txt(c, "A death in the last month", x, 610, "s", 34, RED, f)
    for j in range(G):
        e = out(P(t, last + 0.5 + j * 0.05, last + 0.8 + j * 0.05))
        rect(c, x + j % 12 * 38, 644 + j // 12 * 44, 32, 36 * e, BLUE if j == 0 else PURPLE, a, 6)
    txt(c, "1 payment in the cover", x, 776, "s", 28, BLUE, a * ap(t, last + 0.5))
    txt(c, "23 after it", x + tw("1 payment in the cover", "s", 28) + 24, 776, "s", 28, PURPLE, a * ap(t, last + 1.0))
    txt(c, yen(G * INCOME), x, 866, "b", 78, WHITE, a * ap(t, mil))


def s_claim(c, t, a, t0):
    T = lambda w, d=0: at("claim", w, d)
    head(c, t, a, t0, "How it works", "Once the income starts")
    stop, cut, dies, heirs, once, bit, early = (
        T("the premiums stop"),
        T("And nothing"),
        T("if the person"),
        T("the heirs"),
        T("Or the family"),
        T("a little less"),
        T("because it comes"),
    )
    X = lambda age: 612 + (age - 30) * 33.6
    z, full = 28.6, 20 * 12 * INCOME  # a block is one year's income
    for r, (s, l1, l2, col) in enumerate(
        (
            (t0 + 0.2, "The premiums stop", "and the income starts", TEAL),
            (cut, "Nothing cuts it short", "the heirs get what is left", BLUE),
            (once, "Or all at once", "if the family prefers it", LIME),
        )
    ):
        y = 212 + r * 260
        yb = y + 190
        f = a * ap(t, s)
        card(c, 96, y, 1728, 240, mix(LINE, col, 0.8 * P(t, s, s + 0.3)), f, 20)
        txt(c, l1, 134, y + 56, "b", 36, WHITE, f)
        txt(c, l2, 134, y + 94, "r", 27, SOFT, f)
        for g in range(30, 66, 5):
            txt(c, str(g), X(g), yb + 34, "r", 22, MUTED, f, 0.5)
        # he dies at 45: fifteen years of premiums, and twenty of income
        for i in range(15):
            rect(c, X(30 + i) + 1, yb - 5, z, 5, AMBER, f, 2)
        circ(c, X(45) - 2, yb - 3, 8, RED, f)
        if r == 0:
            for i in range(20):
                e = out(P(t, t0 + 0.5 + i * 0.05, t0 + 0.9 + i * 0.05))
                rect(c, X(45 + i) + 2, yb - z * e, z, z * e, BLUE, f, 5)
            person(c, 174, yb + 14, 80, RED, f, 1)
            txt(c, "dies at 45", 224, yb + 2, "s", 27, RED, f)
            txt(c, "premiums", X(37.5), yb - 24, "s", 27, AMBER, f, 0.5)
            cross(c, X(45) - 2, yb - 42, 12, RED, f * ap(t, stop), P(t, stop, stop + 0.4))
            txt(c, "¥1,800,000 a year", X(65) - 2, yb - 50, "s", 28, BLUE, f * ap(t, t0 + 1.2), 1)
        elif r == 1:
            for i in range(20):
                j = i - 10
                e = io(P(t, heirs - 0.2 + j * 0.03, heirs + 0.5 + j * 0.03)) if j >= 0 else 0
                x1, y1 = X(55) + 2 + j // 2 * 33.6, yb - z - j % 2 * 33.6
                rect(c, lerp(X(45 + i) + 2, x1, e), lerp(yb - z, y1, e), z, z, BLUE, f, 5)
            g, k = P(t, dies, dies + 0.4), ap(t, heirs)
            person(c, 174, yb + 14, 80, mix(BLUE, MUTED, g), f, g)
            for i, h in enumerate((76, 70)):
                person(c, 254 + i * 68, yb + 14, h, mix(MUTED, BLUE, k), f * lerp(0.5, 1, k))
            line(c, X(55) - 2, yb - 100, X(55) - 2, yb + 4, SOFT, f * g, 3)
            txt(c, "dies at 55", X(55) - 16, yb - 80, "s", 27, SOFT, f * g, 1)
            txt(c, "the rest, at once", X(55) + 14, yb - 80, "s", 28, BLUE, f * ap(t, heirs + 0.6))
        else:
            left = lerp(20, 20 * D["lump"]["sum"] / full, io(P(t, bit, bit + 0.6)))
            for i in range(20):
                e = io(P(t, once + 0.5 + i * 0.03, once + 1.2 + i * 0.03))
                x = lerp(X(45 + i) + 2, X(45) + 2 + i // 4 * 33.6, e)
                y1 = lerp(yb - z, yb - z - i % 4 * 33.6, e)
                h = z * clamp(left - i)
                if h < z:
                    rect(c, x + 1, y1 + 1, z - 2, z - 2, LIME, f, 5, 2)
                    hatch(c, x + 1, y1 + 1, z - 2, z - 2 - h, LIME, f)
                rect(c, x, y1 + z - h, z, h, BLUE, f, 5)
            person(c, 174, yb + 14, 80, BLUE, f)
            for i, h in enumerate((45, 34)):
                person(c, 232 + i * 40, yb + 14, h, BLUE, f)
            x = X(50) + 32
            txt(c, yen(D["lump"]["sum"]), x, yb - 78, "b", 54, WHITE, f * ap(t, bit))
            txt(c, "instead of ¥36,000,000", x, yb - 36, "r", 28, SOFT, f * ap(t, bit + 0.3))
            txt(c, "less interest at 0.65% a year", x, yb + 2, "s", 28, LIME, f * ap(t, early))


CSVS = [
    ("model_point_table", "nine sample policies"),
    ("mort_table", "chance of dying, by sex and age"),
    ("rate_class_table", "four classes, by smoking and health"),
    ("lapse_table", "chance of lapsing, by policy year"),
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "IncomeTerm_JP_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("IncomeTerm_JP_S", "b", 66) + 46, 128, "built with modelx", TEAL, f, 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.12, da + 0.55 + i * 0.12))
        y = 343 + i * 124
        card(c, 96, y, 450, 100, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 43, "m", 25, WHITE, f)
        txt(c, l, 120, y + 77, "r", 23, MUTED, f)
        pts = [(548, y + 50), (614, y + 50), (690, 579)]
        pipe(c, pts, t + i * 0.13, AMBER, f * 0.9 * P(t, da + 0.25, da + 0.6), 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 690, 479, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 825, 563, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 825, 617, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(960, 579), (1060, 579)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1060, 479, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1205, 563, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1205, 617, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(
        (
            ("1", "Man of 30, covered to 65", "income for 2 years at least"),
            ("4", "Man of 30, covered to 60", "the family takes the lump sum"),
            ("6", "Smoker of 35, to 65", "income for 5 years at least"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 256 + i * 222
        pts = [(1350, 579), (1396, 579), (1396, y + 101), (1440, y + 101)]
        pipe(c, pts, t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1440, y, 384, 202, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1466, y + 50, "M", 29, WHITE, f)
        txt(c, l1, 1466, y + 92, "s", 26, TEAL, f)
        txt(c, l2, 1466, y + 126, "r", 23, SOFT, f)
        k = P(t, mo, mo + 2.2) * 24
        for j in range(24):
            rect(c, 1466 + j * 13.9, y + 152, 9.7, 24, mix(LINE, TEAL, clamp(k - j)), f, 3)


NOW = 300  # the month on screen: twenty-five years in, everyone is 55


def s_month(c, t, a, t0):
    T, U = (lambda w, d=0: at("month", w, d)), (lambda w, d=0: at("paid", w, d))
    head(c, t, a, t0, "The model", "One month, two counts")
    first, second, take, run, still, pay, die = (
        T("the policies in"),
        T("and the incomes"),
        T("Take a hundred"),
        T("twenty-five years"),
        T("Twenty-five thousand"),
        T("and pay"),
        T("Then, five"),
    )
    leave, join, paid, amt, lapse, rest = (
        U("Those five"),
        U("and their incomes"),
        U("So a thousand"),
        U("a hundred and fifty-one"),
        U("About a hundred"),
        U("The rest"),
    )
    pif, dead, inc = B["pif"], B["dead"][NOW], B["paying"]
    steps = (
        ("pols_if(300)", "policies in force", f"{pif[NOW]:,.2f}", TEAL, still),
        ("premiums(300)", "¥2,565 for each policy", mln(B["prem"][NOW]), AMBER, pay),
        ("pols_death(300)", "0.24% a year is 0.020% a month", f"{dead:,.2f}", RED, die),
        ("annuities_if(300)", "incomes in payment, the new ones too", f"{inc[NOW]:,.2f}", BLUE, join),
        ("claims(300)", "¥150,000 for each income", mln(B["claim"][NOW]), BLUE, paid),
        ("pols_lapse(300)", "5% a year is 0.43% a month", f"{B['lapsed'][NOW]:,.2f}", PINK, lapse),
        ("pols_if(301)", "in force, into the next month", f"{pif[NOW + 1]:,.2f}", TEAL, rest),
    )
    for i, (n, l, v, col, s) in enumerate(steps):
        h = P(t, s, s + 0.3)
        act = h * (1 - (P(t, steps[i + 1][4], steps[i + 1][4] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 824, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        txt(c, v, 894, y + 60, "b", 38, col, f * h, 1)
    cost = sum(B[k][NOW] for k in ("exp", "comm", "cexp", "aexp"))
    txt(
        c,
        f"Expenses and commission, {mln(cost)} this month, are left out of this picture.",
        96,
        976,
        "r",
        22,
        MUTED,
        a * ap(t, pay + 0.8),
    )
    # the clock
    m = month_at(t, [(run, 0), (still, NOW)])
    nxt = P(t, rest + 0.6, rest + 0.7)
    f = a * ap(t, take)
    txt(c, f"t = {int(m) + (nxt > 0.5)}", 1824, 100, "M", 40, mix(WHITE, TEAL, nxt), f, 1)
    txt(c, f"year {int(m) // 12 + 1}, everyone is {30 + int(m) // 12}", 1824, 146, "r", 27, MUTED, f, 1)
    # the two counts, the insurer above them, and the people and the money that move between the three
    ax, aw, bx, bw, y0, hh = 960, 446, 1520, 304, 452, 336
    q = a * ap(t, t0 + 0.3)
    f1, f2 = q * lerp(0.45, 1, P(t, first, first + 0.3)), q * lerp(0.45, 1, P(t, second, second + 0.3))
    pipe(c, [(ax + aw, 620), (bx, 620)], t, RED, q, part="line")
    pipe(c, [(ax + aw / 2, y0), (ax + aw / 2, 312)], t, AMBER, a * ap(t, pay), 3, 0.6, 7)
    pipe(c, [(bx + bw / 2, 312), (bx + bw / 2, y0)], t, BLUE, a * ap(t, paid), 4, 0.9, 8)
    pipe(c, [(ax + aw / 2, y0 + hh), (ax + aw / 2, 880)], t, PINK, a * ap(t, lapse), 2, 0.6, 6)
    card(c, ax, 236, bx + bw - ax, 76, LINE, q, 16, INK)
    txt(c, "The insurer", (ax + bx + bw) / 2, 285, "s", 32, WHITE, q, 0.5)
    f = a * ap(t, pay)
    txt(c, mln(B["prem"][NOW]), ax + aw / 2 + 24, 378, "b", 34, AMBER, f)
    txt(c, "in premiums", ax + aw / 2 + 24, 412, "r", 25, SOFT, f)
    txt(c, mln(B["claim"][NOW]), bx + bw / 2 - 24, 378, "b", 34, BLUE, a * ap(t, amt), 1)
    txt(c, "to the families", bx + bw / 2 - 24, 412, "r", 25, SOFT, a * ap(t, paid), 1)
    card(c, ax, y0, aw, hh, mix(LINE, TEAL, P(t, first, first + 0.3)), f1, 18)
    card(c, bx, y0, bw, hh, mix(LINE, BLUE, P(t, second, second + 0.3)), f2, 18)
    txt(c, "Policies in force", ax + 24, y0 + 46, "s", 29, WHITE, f1)
    txt(c, "Incomes in payment", bx + 22, y0 + 46, "s", 27, WHITE, f2)
    # the two numbers: the deaths move from one to the other, one at a time
    out_ = [clamp((t - leave - 0.1 - i * 0.22) / 0.01) for i in range(5)]
    in_ = [clamp((t - join - 0.1 - i * 0.22) / 0.01) for i in range(5)]
    gone = io(P(t, lapse, lapse + 1.0))
    v = pif[int(m)] - dead / 5 * sum(out_) - B["lapsed"][NOW] * gone
    w = (inc[int(m)] - B["dead"][int(m)]) + dead / 5 * sum(in_)
    f = a * ap(t, take)
    txt(c, f"{v:,.0f}", ax + 24, y0 + 116, "b", 64, TEAL, f)
    txt(c, f"{w:,.0f}", bx + 22, y0 + 116, "b", 64, BLUE, f)
    g = a * ap(t, still)
    for i in range(250):
        x, y = ax + 30 + i % 25 * 16.1, y0 + 156 + i // 25 * 17
        last = i == 249
        e = ap(t, still + i * 0.002, 0.3) * (1 - (gone if last else 0))
        circ(c, x, y, 5.6, TEAL, a * e)
        if last and 0 < gone < 1:  # one dot is a hundred policies, about what lapses in the month
            circ(c, lerp(x, ax + aw / 2, gone), lerp(y, 870, gone), 5.6, PINK, a)
    for i in range(10):
        circ(c, bx + 28 + i * 16.1, y0 + 156, 5.6, BLUE, a * ap(t, still + 0.3 + i * 0.03, 0.3))
    txt(c, "1 small dot = 100", bx + 22, y0 + hh - 24, "r", 23, MUTED, g)
    for i in range(5):
        s, e = leave + 0.1 + i * 0.22, join + 0.1 + i * 0.22
        u = io(P(t, s, e))
        hold = ap(t, die + 0.3 + i * 0.12)
        x = lerp(ax + aw - 100 + i * 19, bx + 30 + i * 19, u)
        y = lerp(y0 + 98, 620, clamp(u * 4)) if u < 0.5 else lerp(620, y0 + 196, clamp(u * 4 - 3))
        circ(c, x, y, 8, mix(RED, BLUE, P(u, 0.8, 1)), a * hold)
    txt(c, "5 die", (ax + aw + bx) / 2, 596, "s", 27, RED, a * ap(t, die), 0.5)
    txt(c, "5 more", bx + 132, y0 + 206, "s", 28, BLUE, a * ap(t, join + 1.3))
    txt(c, "About 100 lapse, and nothing is paid", ax + aw / 2 + 24, 872, "s", 28, PINK, a * ap(t, lapse))
    f = a * ap(t, rest)
    w_ = tw("The rest go on to month 301", "s", 30) + 48
    rect(c, ax, 906, w_, 50, TEAL, f * 0.16, 25)
    txt(c, "The rest go on to month 301", ax + 24, 941, "s", 30, TEAL, f)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    ends, go = T("the cover ends"), T("But the model")
    q = a * ap(t, t0 + 0.2)
    stop = film.EN["repeat"] - 1.0
    m = month_at(t, [(t0 + 0.5, NOW + 1), (ends, N), (go + 0.9, N), (stop, END - 1)])
    k = min(END - 1, int(m + 1e-6))
    pif, inc, paid = (lambda i: B["pif"][i]), (lambda i: B["paying"][i]), (lambda i: B["claim"][i])
    txt(c, f"t = {k}", 1824, 100, "M", 40, WHITE, q, 1)
    txt(c, f"year {k // 12 + 1}, everyone is {30 + k // 12}", 1824, 146, "r", 27, MUTED, q, 1)
    # the table: one line a month, and the newest at the bottom
    RH = 62
    card(c, 96, 226, 800, 710, LINE, q, 18)
    cols = (("t", 196, WHITE), ("pols_if", 400, TEAL), ("annuities_if", 638, BLUE), ("claims", 866, BLUE))
    for n, x, col in cols:
        txt(c, n, x, 276, "m", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 298, 880, 298, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 300, 800, 628))
    for i in range(max(NOW, k - 11), k + 1):
        y = 890 + (i - min(m, END - 1)) * RH
        vis = q * ap(t, t0 + 0.3) * lerp(1, 0.25, clamp((820 - y) / 560))
        tail = i >= N
        if i % 2:
            rect(c, 104, y - 42, 784, RH, (28, 44, 70), vis * 0.5, 8)
        for (n, x, col), v in zip(cols, (str(i), f"{pif(i) if i < N else 0:,.1f}", f"{inc(i):,.1f}", mln(paid(i)))):
            col = PURPLE if tail and col == BLUE else MUTED if tail and col == TEAL else col
            txt(c, v, x, y, "m" if n != "claims" else "r", 26, col, vis, 1)
    c.restore()
    # the two counts: first the whole policy, then closer, on the last months
    z = io(P(t, go - 0.1, go + 1.2))
    lo, hi = lerp(0, 396, z), lerp(END, END + 1, z)
    X0, pw = 984, 840
    X = lambda v: X0 + (v - lo) / (hi - lo) * pw
    top = lambda u, v: math.exp(lerp(math.log(u), math.log(v), z))
    w = X(1) - X(0)
    gap = 0 if w < 4 else min(4, 0.22 * w)
    for yb, H, f, mx, n, cur in (
        (520, 236, pif, top(1e5, 19000), "Policies in force", pif(k) if k < N else 0.0),
        (900, 270, inc, top(1760, 176), "Incomes in payment", inc(k)),
    ):
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(X0, yb - H, pw + 2, H + 2))
        for i in range(int(lo), min(k, N - 1 if f is pif else END - 1) + 1):
            h = f(i) / mx * H
            col = TEAL if f is pif else BLUE if i < N else PURPLE
            rect(c, X(i), yb - h, w - gap + (0.4 if gap == 0 else 0), h, col, q * (0.9 if f is pif else 1))
        c.restore()
        line(c, X0, yb + 2, X0 + pw, yb + 2, MUTED, q, 2)
        line(c, X(N) - gap / 2, yb - H, X(N) - gap / 2, yb, SOFT, a * ap(t, ends - 0.3), 3, [10, 10])
        col = TEAL if f is pif else BLUE if k < N else PURPLE
        txt(c, n, X0, yb - H - 24, "s", 30, WHITE, q)
        txt(c, f"{cur:,.0f}", X0 + pw, yb - H - 20, "b", 46, col, q, 1)
    f = q * (1 - P(z, 0, 0.4))
    for g in range(30, 66, 5):
        if X((g - 30) * 12) > X0 - 2:
            txt(c, str(g), X((g - 30) * 12), 938, "r", 23, MUTED, f, 0.5)
    for g in range(63, 68):
        txt(
            c,
            str(g),
            X((g - 30) * 12) + (8 if g == 63 else -8 if g == 67 else 0),
            938,
            "r",
            23,
            MUTED,
            q * P(z, 0.6, 1),
            0.5,
        )
    txt(c, "age", X0 - 24, 938, "r", 23, MUTED, q, 1)
    f = a * ap(t, go + 1.1)
    txt(c, "the cover ends", X(N) - 14, 312, "s", 27, WHITE, f, 1)
    l = f"{inc(N - 1):,.0f} in month {N - 1}"  # the blue bars are cut off: they go far above the picture
    v = tw(l, "s", 27) + 40
    rect(c, (X0 + X(N) - v) / 2, 742, v, 50, INK, f, 25)
    txt(c, l, (X0 + X(N)) / 2, 776, "s", 27, BLUE, f, 0.5)
    txt(c, "guaranteed payments", X0 + pw, 668, "s", 28, PURPLE, f, 1)
    txt(c, "still to be made", X0 + pw, 702, "r", 26, SOFT, f, 1)
    f = a * ap(t, stop - 0.2)
    x = X(END - 1) + (w - gap) / 2
    circ(c, x, 890, 15, WHITE, f, 3)
    line(c, x, 872, x, 784, WHITE, f, 2.5)
    txt(c, "the last payment", X0 + pw, 768, "s", 27, WHITE, f, 1)
    txt(c, "443 months, from sale to the last payment", 96, 976, "r", 24, SOFT, f)


def _fates():
    """when and how each of a thousand policies ends, spread as the model spreads them: 17 deaths, 839 lapses, and the rest"""
    order, r, k = np.random.default_rng(5).permutation(1000), {}, 0
    for key in ("dead", "lapsed"):
        cum = np.cumsum(S[key])
        n = round(1000 * cum[-1])
        for j in range(n):
            r[int(order[k])] = (int(np.argmax(cum >= (j + 0.5) / n * cum[-1])), key == "dead")
            k += 1
    return r


FATE = _fates()
CLAIMS = sorted(m for m, d in FATE.values() if d)  # the months of the 17 deaths
assert len(CLAIMS) == 17 and len(FATE) == 17 + 839, "the counters of the scene, 839, 144 and 17, are out of date"


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    yrs, lap, rest, only, avg = (
        T("In thirty-five"),
        T("eight hundred"),
        T("and a hundred"),
        T("Only seventeen"),
        T("twenty-six million"),
    )
    m = month_at(t, [(yrs, 0), (rest + 0.2, N)])
    fin, hot, after = P(t, rest + 0.2, rest + 0.8), P(t, only, only + 0.5), P(t, rest + 0.3, rest + 1.0)
    for i in range(1000):
        x, y = 107 + i % 50 * 22, 251 + i // 50 * 20.6
        e = ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        fm, d = FATE.get(i, (END, False))
        u = clamp((m - fm) / 9 + after)
        if u <= 0 or fm == END:
            circ(c, x, y, 7.5, TEAL, a * e * lerp(1, 0.5, hot))
        elif d:
            circ(c, x, y, 7.5 + 3.5 * math.sin(math.pi * u) + 3.5 * hot, mix(RED, BLUE, u), a)
        else:
            circ(c, x, y, 7.5, mix(PINK, DIM, P(u, 0.3, 1)), a * lerp(1, 0.32, P(u, 0.3, 1)))
    gone = [sum(1 for fm, d in FATE.values() if d == w and fm < m) for w in (False, True)]
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(30 + int(m) // 12), 1824, 146, "b", 72, WHITE, q, 1)
    for j, (n, l, v, col, tt) in enumerate(
        (
            ("Lapsed", "stopped paying", gone[0], PINK, yrs),
            ("In force", "still covered", 1000 - sum(gone), TEAL, t0 + 0.4),
            ("Claims", "the family gets an income", gone[1], BLUE, yrs),
        )
    ):
        f = a * ap(t, tt)
        y = 236 + j * 142
        h = (P(t, lap, lap + 0.3) * (1 - P(t, rest, rest + 0.3)), fin * (1 - hot), hot)[j]
        card(c, 1254, y, 570, 126, col, f, 18, mix(PANEL, col, 0.22 * h))
        txt(c, n if j != 1 or m < N else "Reached the end", 1290, y + 56, "s", 36, WHITE, f)
        txt(c, l if j != 1 or m < N else "nothing is paid", 1290, y + 95, "r", 25, MUTED, f)
        txt(c, f"{v:,}", 1790, y + 86, "b", 70, col, f, 1)
    # the seventeen incomes, from the death to the last payment
    X = lambda v: 166 + v / END * 1658
    Y = lambda j: 712 + j * 13.6
    f = a * ap(t, yrs)
    line(c, X(N), 694, X(N), Y(17) + 4, SOFT, f, 2, [8, 8])
    line(c, X(0), Y(17) + 6, X(END), Y(17) + 6, MUTED, f, 2)
    for g in range(30, 66, 5):
        txt(c, str(g), X((g - 30) * 12), Y(17) + 36, "r", 23, MUTED, f, 0.5)
    txt(c, "age", X(0) - 22, Y(17) + 36, "r", 23, MUTED, f, 1)
    end = after * (END - N)
    for j, cm in enumerate(CLAIMS):
        if m < cm:
            continue
        n = max(N, cm + G)
        rect(c, X(cm), Y(j), X(min(m, N)) - X(cm), 10, BLUE, a, 3)
        if n > N and end:
            rect(c, X(N) + 1, Y(j), X(min(n, N + end)) - X(N) - 1, 10, PURPLE, a, 3)
        circ(c, X(cm), Y(j) + 5, 5.5, RED, a)
    f = a * ap(t, only)
    txt(c, "17 claims", X(0), 776, "b", 50, BLUE, f)
    f = a * ap(t, avg)
    txt(c, mln(1e6 * sum(S["claim"]) / sum(S["dead"]) / 1e6), X(0), 866, "b", 64, WHITE, f)
    txt(c, "each, on average", X(0), 906, "r", 30, SOFT, f)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    pr, inc, yr19, over, so, matt, wo, two = (
        T("Premiums come"),
        T("The incomes"),
        T("and in year"),
        T("they overtake"),
        T("So early"),
        T("and interest"),
        T("Without it"),
        T("At two percent"),
    )
    n = len(YR["prem"])
    X0, BW, Z, K = 216, 29.4, 556, 0.0098
    X = lambda i: X0 + i * BW
    line(c, X0, Z, X(n), Z, MUTED, q, 2)
    for v in (30000, 20000, 10000, -10000, -20000, -30000):
        line(c, X0, Z - v * K, X(n), Z - v * K, LINE, q, 1.2)
        txt(c, yen(v), X0 - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    for i in range(n):
        g = lambda s0, d: out(P(t, s0 + i * d, s0 + i * d + 0.5))
        x, w = X(i) + 3, BW - 6
        rect(c, x, Z - YR["prem"][i] * K * g(pr, 0.05), w, YR["prem"][i] * K * g(pr, 0.05), AMBER, a, 3)
        v = YR["claim"][i] * K * g(inc, 0.06)
        rect(c, x, Z, w, v, BLUE if i < 35 else PURPLE, a, 3)
        if i < 35:
            rect(c, x, Z + v + 1, w, YR["cost"][i] * K * g(inc - 0.5, 0.06), MUTED, a * 0.9, 3)
    lx = X0
    for l, col in (("Premiums", AMBER), ("Incomes paid", BLUE), ("Expenses, commission", MUTED), ("Net", WHITE)):
        if col != WHITE:
            rect(c, lx, 218, 22, 22, col, q, 5)
        else:
            line(c, lx, 229, lx + 30, 229, WHITE, q, 5)
        txt(c, l, lx + 34 + (col == WHITE) * 8, 239, "s", 27, WHITE, q)
        lx += 34 + tw(l, "s", 27) + 44
    nt = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(n)]
    e = P(t, yr19 - 0.2, so)
    poly(c, nt, INK, a, 9, e)
    poly(c, nt, WHITE, a, 4, e)
    line(c, X(35), 262, X(35), 900, SOFT, q * 0.8, 2, [8, 9])
    txt(c, "cover ends", X(35) - 10, 292, "s", 24, SOFT, q, 1)
    # the incomes again, above the line, to see them cross the premiums
    f = a * ap(t, yr19 - 0.3)
    mir = [(X(i) + BW / 2, Z - YR["claim"][i] * K) for i in range(35)]
    p = P(t, yr19 - 0.3, over + 0.2)
    poly(c, mir[:24], BLUE, f * lerp(1, 0.55, P(t, so, so + 0.5)), 5, p, [3, 9])
    g = a * ap(t, over)
    x, y = mir[18]
    circ(c, x, y, 19, WHITE, g, 4)
    line(c, x + 8, y - 20, x + 34, 352, WHITE, g, 2.5)
    txt(c, "Year 19", x + 20, 312, "b", 32, WHITE, g)
    txt(c, "incomes overtake premiums", x + 20, 344, "r", 25, SOFT, g)
    for y_ in (1, 5, 10, 15, 20, 25, 30, 35):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 934, "r", 23, MUTED, q, 0.5)
    txt(c, "policy year", X0 - 14, 934, "r", 23, MUTED, q, 1)
    txt(c, "Expected amounts per year for one policy, Projection[1]", X0, 976, "r", 22, MUTED, q)
    # what the whole policy leaves, with interest at 0%, 1% and 2% a year
    x, w = 1372, 452
    f = a * ap(t, so)
    txt(c, "Premiums less payments", x, 262, "s", 31, WHITE, f)
    txt(c, "over the whole policy", x, 300, "r", 27, SOFT, f)
    base = D["with_interest"]["0"]
    for j, (k, l, s) in enumerate((("0", "no interest", wo), ("1", "1% a year", two - 0.5), ("2", "2% a year", two))):
        f = a * ap(t, matt + j * 0.2) * lerp(0.45, 1, P(t, s, s + 0.3))
        y = 336 + j * 178
        v = D["with_interest"][k]
        card(c, x, y, w, 162, mix(LINE, LIME if j else RED, P(t, s, s + 0.3)), f, 18)
        txt(c, l, x + 28, y + 48, "s", 29, LIME if j else SOFT, f)
        txt(c, yen(v), x + 28, y + 106, "b", 50, WHITE if j != 2 else LIME, f * ap(t, s))
        rect(c, x + 28, y + 126, w - 56, 14, INK, f, 7)
        rect(c, x + 28, y + 126, (w - 56) * v / base * out(P(t, s, s + 0.7)), 14, RED, f, 7)
    for i, l in enumerate(("Interest is added outside the model,", "which projects the cash flows alone.")):
        txt(c, l, x, 900 + i * 32, "r", 24, MUTED, a * ap(t, two + 0.5))


def s_whatif(c, t, a, t0):
    T = lambda w, d=0: at("whatif", w, d)
    head(c, t, a, t0, "The results", "Change one input")
    five, adds, lump, falls, smoke, dbl = (
        T("A guarantee"),
        T("adds just"),
        T("If every"),
        T("the total falls"),
        T("But for"),
        T("it almost"),
    )
    q = a * ap(t, t0 + 0.2)
    WI = D["what_if"]
    X0, K = 890, 620 / WI["smoker"]
    txt(c, "Expected income payments, one policy", 1824, 140, "r", 30, MUTED, q, 1)
    for i, (k, l, code, s, s2, col) in enumerate(
        (
            ("base", "The policy of this video", "Projection[1]", t0 + 0.3, t0 + 0.6, BLUE),
            ("guar5", "Five years guaranteed, not two", "guar_m: 24 → 60", five, adds, PURPLE),
            ("lump", "Every family takes the lump sum", "commutation: False → True", lump, falls, LIME),
            ("smoker", "A smoker in average health", "rate_class: smoker_standard", smoke, dbl, RED),
        )
    ):
        f = a * ap(t, t0 + 0.3 + i * 0.1) * lerp(0.35, 1, P(t, s, s + 0.3))
        y = 226 + i * 180
        card(c, 96, y, 1728, 160, mix(LINE, col, P(t, s, s + 0.3)), f, 20)
        txt(c, l, 134, y + 70, "s", 34, WHITE, f)
        txt(c, code, 134, y + 116, "m", 26, col if i else SOFT, f)
        e = out(P(t, s2 - 0.2, s2 + 0.7))
        v, b = WI[k] * K, WI["base"] * K
        if i == 0:
            rect(c, X0, y + 38, v * e, 84, BLUE, a, 8)
        else:
            rect(c, X0, y + 38, min(b, lerp(b, v, e)), 84, BLUE, f, 8)
            if v > b:
                rect(c, X0 + b, y + 38, (v - b) * e, 84, col, f, 4)
            else:
                hatch(c, X0 + lerp(b, v, e), y + 38, (b - v) * e, 84, col, f)
        g = a * ap(t, s2)
        pct = WI[k] / WI["base"] - 1
        txt(
            c,
            yen(round(WI[k], -3)),
            1786,
            y + (100 if i == 0 else 124),
            "s" if i else "b",
            30 if i else 44,
            SOFT if i else WHITE,
            g,
            1,
        )
        if i:
            txt(c, f"{'+' if pct > 0 else '−'}{abs(pct):.0%}", 1786, y + 84, "b", 56, col, g, 1)
    line(c, X0 + WI["base"] * K, 250, X0 + WI["base"] * K, 226 + 3 * 180 + 136, WHITE, q * 0.7, 2.5, [9, 9])
    txt(
        c,
        "The premium stays as it is in all four. In practice, a smoker pays a higher one.",
        96,
        976,
        "r",
        23,
        MUTED,
        a * ap(t, dbl + 0.3),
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
            ("IncomeTerm_JP_S", "the model", "the model"),
            ("product-spec.md", "its specification", "its specification"),
            ("sources.md", "its sources", "and its sources"),
        )
    ):
        v = ap(t, at("end", w_, -0.1))
        x = 420 + i * 370
        card(c, x, 664 + 16 * (1 - v), 340, 120, TEAL, a * v, 14, INK)
        txt(c, n, x + 170, 714 + 16 * (1 - v), "M", 28, WHITE, a * v, 0.5)
        txt(c, l, x + 170, 754 + 16 * (1 - v), "r", 25, MUTED, a * v, 0.5)
    v = ap(t, at("end", "in jplib"))
    txt(c, "jplib/products/income_guarantee", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "claim"), ("The model", "model", "repeat"), ("The results", "thousand", "whatif")],
)
