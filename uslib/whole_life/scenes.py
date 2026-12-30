"""Whole Life explainer: the product, and the WholeLife_US_S model of uslib."""

import math

import skia

from videokit import *

film = Film(__file__, hold=dict(anniv=0.5, pair=1.7, cash=1.3))
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal cash value, blue death benefit, purple amount at risk, lime interest, red the cost of the risk,
# pink the dividend and what it buys.
D = film.data
A_, R_, ON = (
    D["2"],
    D["5"],
    D["on"],
)  # one policy (male 45, $100,000) three ways: dividends buy additions, dividends lower the premium,
F0, NM = 1e5, 660  # and dividends paid on the additions too. One value per policy month.
# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
YE = lambda age: 12 * (age - 45) - 1  # the policy month that ends on that birthday
QX = [D["q"][str(g)] * F0 for g in range(45, 101)]  # one year's death cost of the whole $100,000, at each age


def grid(c, x0, x1, Y, ticks, a, z=23):
    for v, l in ticks:
        line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, a, 1.5 if v else 2)
        txt(c, l, x0 - 14, Y(v) + 8, "r", z, MUTED, a, 1)


def ages(c, X, y, gs, a, lab=None):
    for g in gs:
        txt(c, str(g), X(g), y, "r", 24, MUTED, a, 0.5)
    if lab:
        txt(c, "age", X(gs[-1]) + 14, y + 36, "r", 23, MUTED, a, 1)


def key(c, x, y, l, col, a, z=26):
    rect(c, x, y - 20, 22, 22, col, a, 5)
    txt(c, l, x + 33, y, "s", z, WHITE, a)


def padlock(c, x, y, s, col, a, op):
    """a padlock whose shackle is lifted by op (1 open, 0 shut)"""
    c.drawArc(
        skia.Rect.MakeXYWH(x - s * 0.3, y - s * (0.85 + 0.28 * op), s * 0.6, s * 0.9),
        180,
        180,
        False,
        pt(col, a, s * 0.16),
    )
    line(c, x - s * 0.3, y - s * (0.4 + 0.28 * op), x - s * 0.3, y - s * 0.3, col, a, s * 0.16)
    line(c, x + s * 0.3, y - s * (0.4 + 0.28 * op), x + s * 0.3, y - s * (0.3 + 0.28 * op), col, a, s * 0.16)
    rect(c, x - s / 2, y - s * 0.35, s, s * 0.8, col, a, s * 0.15)


def s_title(c, t, a, t0):
    q = ap(t, 0.3, 0.8)
    x, y, w, h = 1240, 350, 440, 520
    lev = h * (0.12 + 0.66 * io(P(t, 0.8, 7.2)))
    pipe(c, [(1030, 700), (x - 3, 700)], t, AMBER, a * ap(t, at("title", "for a premium") - 0.9), 4, 0.5, 10)
    c.drawPath(cup(x, y, w, h), pt(INK, a * q * 0.6))
    hatch(c, x, y, w, h - lev + 9, PURPLE, a * q * P(t, 1.0, 2.0))
    liquid(c, x, y, w, h, lev, t, a * q)
    c.drawPath(cup(x, y, w, h), pt(SOFT, a * q * 0.85, 5, True))
    for i in range(9):
        e = ap(t, 2.4 + i * 0.5, 0.6)
        rect(c, x + 4, y - 26 - i * 18 - 40 * (1 - e), w - 8, 14, PINK, a * e * 0.95, 4)
    line(c, x - 50, y, x + w + 50, y, BLUE, a * ap(t, 0.9), 6)
    v = ap(t, 0.5, 0.8)
    txt(c, "Whole", 96, 440 + 30 * (1 - v), "b", 172, WHITE, a * v)
    txt(c, "Life", 96, 610 + 30 * (1 - v), "b", 172, WHITE, a * v)
    v = ap(t, at("title", "Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 710 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, at("title", "how lifelib"))
    txt(c, "uslib · WholeLife_US_S", 104, 790 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Three things, set for good")
    lk = T("The insurer")
    txt(c, "Example policy: male, 45", 1824, 170, "r", 28, SOFT, a * ap(t, T("three things")), 1)
    ts = (T("the premium", -0.1), T("the death benefit", -0.1), T("and a cash value"))
    for i, (n, v, l, col) in enumerate(
        (
            ("Premium", "$1,800 a year", "the same amount, up to age 100", AMBER),
            ("Death benefit", "$100,000", "paid whenever death comes", BLUE),
            ("Cash value", "Year by year", "a table printed in the contract", TEAL),
        )
    ):
        x = 96 + i * 588
        on = P(t, ts[i], ts[i] + 0.4)
        f = a * ap(t, t0 + 0.3 + i * 0.1) * lerp(0.5, 1, out(on))
        s = P(t, lk + i * 0.2, lk + 0.3 + i * 0.2)
        card(c, x, 232, 552, 710, mix(LINE, col, on), f, 20, sw=2 + 2 * s)
        txt(c, n, x + 36, 300, "s", 34, SOFT, f)
        txt(c, v, x + 36, 372, "b", 54, col, f)
        txt(c, l, x + 36, 418, "r", 27, SOFT, f)
        padlock(c, x + 492, 306, 46, mix(MUTED, WHITE, s), a * ap(t, lk - 0.5, 0.4), 1 - io(s))
        circ(
            c,
            x + 492,
            304,
            44 + 40 * out(P(t, lk + 0.2 + i * 0.2, lk + 0.9 + i * 0.2)),
            col,
            a * (1 - P(t, lk + 0.2 + i * 0.2, lk + 0.9 + i * 0.2)) * s,
            4,
        )
        e = lambda d, w=0.5: out(P(t, ts[i] + d, ts[i] + d + w))
        X = lambda g: x + 36 + (g - 45) / 55 * 480
        if i < 2:
            line(c, x + 36, 850, x + 516, 850, MUTED, f, 2)
            [txt(c, s_, X(g), 890, "r", 24, MUTED, f, al) for s_, g, al in (("age 45", 45, 0), ("100", 100, 1))]
        if i == 0:
            for j in range(55):
                z = 260 * e(0.1 + j * 0.016)
                rect(c, X(45 + j) + 1, 850 - z, 6.4, z, AMBER, f, 2)
        elif i == 1:
            z = 480 * io(P(t, ts[1] + 0.1, ts[1] + 1.3))
            rect(c, x + 36, 590, z, 260, BLUE, f * 0.24)
            line(c, x + 36, 590, x + 36 + z, 590, BLUE, f, 7) if z > 1 else None
        else:
            for j, y in enumerate((1, 10, 20, 30, 40, 55)):
                g = f * e(0.1 + j * 0.16)
                v = A_["cv"][12 * y - 1]
                yy = 500 + j * 72
                txt(c, f"Year {y}", x + 36, yy, "r", 28, SOFT, g)
                txt(c, usd(v), x + 516, yy, "b", 30, WHITE, g, 1)
                rect(c, x + 36, yy + 16, 480, 9, INK, g, 4.5)
                rect(c, x + 36, yy + 16, max(9, 480 * v / F0) * e(0.1 + j * 0.16, 0.8), 9, TEAL, g, 4.5)


def s_level(c, t, a, t0):
    T = lambda w, d=0: at("level", w, d)
    head(c, t, a, t0, "How it works", "A level premium")
    q = a * ap(t, t0 + 0.2)
    G = 1800.0
    X = lambda g: 200 + (g - 45) / 40 * 1050
    Y = lambda v: 866 - v / 6500 * 560
    cx = 72 + (G - QX[27]) / (QX[28] - QX[27])
    grid(c, 200, 1250, Y, ((0, "$0"), (2000, "$2,000"), (4000, "$4,000"), (6000, "$6,000")), q)
    ages(c, X, 904, (45, 55, 65, 75, 85), q)
    txt(c, "age", 1250, 940, "r", 23, MUTED, q, 1)
    p = io(P(t, T("The risk"), T("but the premium", -0.1))) * 40
    L = [(X(45 + j), Y(QX[j])) for j in range(41)]
    f = a * ap(t, T("So in the"))
    lo, hi = L[:28] + [(X(cx), Y(G))], [(X(cx), Y(G))] + L[28:]
    e = io(P(t, T("the owner pays"), T("The extra", -0.2))) * (len(lo) - 1)
    k = int(e)
    z = lo[: k + 1] + (
        [(lerp(lo[k][0], lo[k + 1][0], e - k), lerp(lo[k][1], lo[k + 1][1], e - k))] if k < len(lo) - 1 else []
    )
    area(c, [(x, Y(G)) for x, _ in z], z, TEAL, a * 0.38)
    txt(c, "Set aside", X(56.4), Y(1000) + 8, "b", 36, WHITE, a * ap(t, T("The extra")), 0.5)
    g = a * ap(t, T("for later"))
    area(c, hi, [(x, Y(G)) for x, _ in hi], RED, g * 0.3)
    txt(c, "Paid from what", X(72.6), Y(4000) - 54, "s", 29, WHITE, g, 1)
    txt(c, "was set aside", X(72.6), Y(4000) - 16, "s", 29, WHITE, g, 1)
    line(c, X(73.2), Y(4000) - 30, X(79.6), Y(2700), WHITE, g * 0.8, 2.5)
    circ(c, X(79.6), Y(2700), 6, WHITE, g)
    u = a * ap(t, T("but the premium", -0.1))
    d = io(P(t, T("but the premium"), T("stays put", 0.4)))
    line(c, 200, Y(G), 200 + 1050 * d, Y(G), AMBER, u, 7) if d > 0.003 else None
    tip = poly(c, L, RED, q, 7, p / 40)
    if tip and p > 0.1:
        circ(c, *tip, 10, RED, q)
    txt(c, "Premium $1,800", X(45) + 8, Y(2000) - 11, "s", 29, AMBER, u)
    txt(c, "Cost of one year’s risk", X(83.6), Y(6000) - 14, "s", 29, RED, q * P(p, 32, 39), 1)
    for i, (g_, w_, l, col) in enumerate(
        ((50, "So in the", "Set aside", TEAL), (80, "when the premium", "Short by", RED))
    ):
        f = a * ap(t, T(w_))
        y = 240 + i * 344
        v = QX[g_ - 45]
        card(c, 1340, y, 484, 316, col, f, 20)
        txt(c, f"At age {g_}", 1376, y + 60, "b", 38, WHITE, f)
        for j, (n, s, cl) in enumerate((("Premium", usd(G), AMBER), ("One year’s risk", usd(v), RED))):
            txt(c, n, 1376, y + 118 + j * 50, "r", 29, SOFT, f)
            txt(c, s, 1788, y + 118 + j * 50, "s", 32, cl, f, 1)
        line(c, 1376, y + 196, 1788, y + 196, LINE, f, 2)
        txt(c, l, 1376, y + 264, "s", 33, col, f)
        txt(c, usd(abs(G - v)), 1788, y + 270, "b", 54, col, f, 1)
        line(c, X(g_), Y(G), X(g_), Y(v), WHITE, f, 3, [7, 8])
        circ(c, X(g_), Y(v), 8, WHITE, f)
        circ(c, X(g_), Y(G), 8, WHITE, f)
    txt(
        c,
        "One year’s risk: $100,000 × the policy’s mortality rate at that age, before expenses",
        200,
        972,
        "r",
        23,
        MUTED,
        a * ap(t, T("than the risk")),
    )


def s_value(c, t, a, t0):
    T = lambda w, d=0: at("value", w, d)
    head(c, t, a, t0, "How it works", "The cash value")
    q = a * ap(t, t0 + 0.2)
    i = month_at(
        t, [(T("is the cash value", -0.6), 0), (T("and grows", -0.1), YE(63)), (T("the two are", 0.3), NM - 1)]
    )
    k = int(i)
    cv = A_["cv"][k] * P(i, 0, 1)
    x, y, w, h = 200, 310, 400, 600
    lev = cv / F0 * h
    s = y + h - lev
    full = P(i, 652, NM - 1)
    c.drawPath(cup(x, y, w, h), pt(INK, q * 0.6))
    c.save()
    c.clipPath(cup(x, y, w, h), True)
    hatch(c, x, y, w, min(s - y + 9, h), PURPLE, q)
    c.restore()
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    liquid(c, x, y, w, h, lev + 7 * full, t, q)
    c.restore()
    c.drawPath(cup(x, y, w, h), pt(SOFT, q * 0.85, 5, True))
    line(c, x - 60, y, x + w + 60, y, BLUE, q, 7)
    txt(c, "Death benefit $100,000", x - 60, y - 24, "s", 32, BLUE, q)
    g = q * P(s - y, 92, 132)
    brace(c, x + w + 34, y + 10, s - 6, PURPLE, g, 4)
    txt(c, "Amount at risk", x + w + 56, (y + s) / 2 + 4, "s", 32, PURPLE, g)
    txt(c, usd(F0 - cv), x + w + 56, (y + s) / 2 + 42, "r", 28, PURPLE, g)
    g = a * ap(t, T("is the cash value"))
    ya = min(max(s + 26, y + 40), y + h - 32)
    txt(c, "Cash value", x + w + 56, ya, "s", 32, TEAL, g)
    txt(c, usd(cv), x + w + 56, ya + 38, "r", 28, TEAL, g)
    for j in range(6):
        z = P(t, T("the two are", 0.2 + j * 0.08), T("the two are", 1.2 + j * 0.08))
        sparkle(c, x + 30 + j * 68, y + 2, 30 * math.sin(math.pi * z), WHITE, a)
    ag = str(45 + (k + 1) // 12)
    txt(c, "Age", 1824 - tw(ag, "b", 72) - 20, 142, "r", 34, MUTED, q, 1)
    txt(c, ag, 1824, 146, "b", 72, WHITE, q, 1)
    yb = lerp(896, 600, io(P(t, T("An owner", -0.7), T("An owner", 0.1))))
    X = lambda m: 1090 + m / (NM - 1) * 734
    Y = lambda v: yb - v / F0 * (yb - 310)
    grid(c, 1090, 1824, Y, ((0, "$0"), (50000, "$50k")), q)
    line(c, 1090, Y(F0), 1824, Y(F0), BLUE, q, 5)
    txt(c, "$100k", 1076, Y(F0) + 8, "r", 23, MUTED, q, 1)
    ages(c, lambda g: X((g - 45) * 12), yb + 38, (45, 55, 65, 75, 85, 100), q)
    L = [(1090, Y(0))] + [(X(m), Y(A_["cv"][m])) for m in list(range(0, k, 6)) + [k]]
    if i > 0:
        area(c, L, [(p[0], Y(0)) for p in L], TEAL, q * 0.22)
        poly(c, L, TEAL, q, 6)
        circ(c, *L[-1], 10, TEAL, q)
    txt(c, "Guaranteed cash value", 1110, Y(50000) - 18, "s", 29, TEAL, a * ap(t, T("is the cash value")))
    f = a * ap(t, T("An owner"))
    card(c, 1060, 682, 372, 262, TEAL, f, 18)
    txt(c, "Leave", 1090, 738, "b", 38, WHITE, f)
    txt(c, "and take the cash value", 1090, 776, "r", 26, SOFT, f)
    for j, yr in enumerate((1, 10, 20)):
        g = f * ap(t, T("can take", j * 0.15))
        txt(c, f"after {yr} year" + "s" * (yr > 1), 1090, 828 + j * 40, "r", 26, SOFT, g)
        txt(c, usd(A_["cv"][12 * yr - 1]), 1402, 828 + j * 40, "s", 28, TEAL, g, 1)
    f = a * ap(t, T("One who"))
    card(c, 1452, 682, 372, 262, AMBER, f, 18)
    txt(c, "Stay", 1482, 738, "b", 38, WHITE, f)
    txt(c, "and borrow against it", 1482, 776, "r", 26, SOFT, f)
    txt(c, "6%", 1482, 854, "b", 66, AMBER, f)
    txt(c, "loan interest a year,", 1482, 890, "r", 24, SOFT, f)
    txt(c, "in this design", 1482, 919, "r", 24, SOFT, f)


def s_dividend(c, t, a, t0):
    T = lambda w, d=0: at("dividend", w, d)
    head(c, t, a, t0, "Dividends", "When things turn out better")
    g4, mo, be, sh, dv, ng = (
        T("four percent"),
        T("and a conservative"),
        T("When things"),
        T("the insurer shares"),
        T("as a dividend"),
        T("And it is"),
    )
    X0, BW = 470, 640
    pp = []
    st = (T("interest, mortality"), T("mortality, and"), T("and expenses"))
    for i, (n, l, tt, gu, ac, col, gl, al) in enumerate(
        (
            ("Interest", "earned on the cash value", g4, 4 / 6, 1.0, LIME, "4% guaranteed", "6% on the dividend scale"),
            ("Mortality", "the death claims to pay", mo, 1.0, 0.7, PURPLE, "the guaranteed table", "70% of the table"),
            ("Expenses", "of running the policy", st[2] - 0.15, 0, 0, SOFT, "", ""),
        )
    ):
        y = 238 + i * 236
        f = a * ap(t, t0 + 0.3 + i * 0.1) * lerp(0.6, 1, ap(t, tt))
        b = a * ap(t, tt)
        hot = P(t, st[i], st[i] + 0.3) * (1 - P(t, st[i] + 1.0, st[i] + 1.5) * 0.7)
        rect(c, 96, y, 1064, 212, mix(PANEL, col, 0.1 * hot), f, 20)
        rect(c, 96, y, 1064, 212, mix(LINE, col, hot), f, 20, 2 + hot)
        txt(c, n, 130, y + 96, "b", 42, WHITE, f)
        txt(c, l, 130, y + 138, "r", 25, SOFT, f)
        if i < 2:
            e1 = out(P(t, tt, tt + 0.8))
            e2 = io(P(t, be + 0.2 + i * 0.25, be + 1.3 + i * 0.25))
            g = a * P(t, be + 0.2, be + 0.6)
            W1, W2 = BW * gu, BW * ac
            rect(c, X0, y + 32, W1 * e1, 62, DIM, b, 8)
            txt(c, gl, X0 + 18, y + 72, "s", 27, WHITE, b * P(e1, 0.7, 1))
            rect(c, X0, y + 112, W2 * e2, 62, col, g, 8)
            txt(c, al, X0 + 18, y + 152, "s", 27, INK, g * P(e2, 0.7, 1))
            z = a * ap(t, sh + i * 0.2)
            xa, xb = min(W1, W2) + X0, max(W1, W2) + X0
            rect(c, xa + 2, y + 112, xb - xa - 2, 62, PINK, z, 8)
            txt(c, ("2% more", "30% less")[i], (xa + xb) / 2 + 1, y + 152, "b", 28, INK, z, 0.5)
            yb = y + 143
        else:
            e = out(P(t, tt, tt + 0.7))
            rect(c, X0, y + 76, 110 * e, 62, PINK, b, 8)
            txt(c, "$25 a year, a flat margin", X0 + 134, y + 117, "s", 29, WHITE, b)
            yb = y + 107
        pp.append(
            (
                [(1162, yb), (1250, yb), (1250, 592), (1338, 592)],
                t + i * 0.21,
                PINK,
                a * ap(t, (dv - 0.3) if i < 2 else tt + 0.2),
                4,
                0.5,
                7,
            )
        )
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    rect(c, 1340, 440, 484, 304, LINE, a * ap(t, t0 + 0.6), 24, 2)
    u = a * ap(t, T("built on")) * (1 - P(t, be, be + 0.4))
    rect(c, 1340, 440, 484, 304, DIM, u * 0.3, 24)
    txt(c, "Guarantees", 1582, 584, "b", 62, WHITE, u, 0.5)
    txt(c, "assume the cautious case", 1582, 638, "r", 29, SOFT, u, 0.5)
    f = a * ap(t, dv - 0.1)
    card(c, 1340, 440, 484, 304, PINK, f, 24, mix(PANEL, PINK, 0.14), 3)
    txt(c, "Dividend", 1582, 566, "b", 76, PINK, f, 0.5)
    txt(c, "declared by the insurer, once a year", 1582, 624, "r", 26, SOFT, f, 0.5)
    g = a * ap(t, ng)
    z = 1 + 0.12 * (1 - ap(t, ng, 0.35))
    c.save()
    c.translate(1582, 690)
    c.scale(z, z)
    rect(c, -150, -30, 300, 60, INK, g, 30)
    rect(c, -150, -30, 300, 60, AMBER, g, 30, 3)
    txt(c, "Not guaranteed", 0, 11, "s", 32, AMBER, g, 0.5)
    c.restore()
    txt(c, "Rates of the example policy", 1824, 170, "r", 28, SOFT, a * ap(t, g4), 1)


C_, I_ = D["3"], D["4"]  # the same policy with dividends paid in cash, and left to earn interest


def s_options(c, t, a, t0):
    T = lambda w, d=0: at("options", w, d)
    head(c, t, a, t0, "Dividends", "Four ways to use one")
    de = T("But by default")
    dim = 1 - 0.55 * P(t, de, de + 0.5)
    for i, (n, l, tt, ks, col, mx) in enumerate(
        (
            (
                "Take it in cash",
                "paid out every year",
                T("in cash", -0.3),
                [C_["cash"][12 * y + 11] for y in range(55)],
                PINK,
                2200,
            ),
            (
                "Lower the next premium",
                "and pay less each year",
                T("use it"),
                [R_["npa"][12 * y] for y in range(55)],
                AMBER,
                1800,
            ),
            (
                "Leave it with the insurer",
                "and earn interest on it",
                T("or leave"),
                [I_["acc"][12 * y + 11] for y in range(55)],
                LIME,
                251045,
            ),
        )
    ):
        y = 238 + i * 240
        f = a * ap(t, t0 + 0.3 + i * 0.1) * lerp(0.4, 1, ap(t, tt)) * dim
        card(c, 96, y, 700, 216, col, f, 20)
        txt(c, n, 130, y + 62, "b", 34, WHITE, f)
        txt(c, l, 130, y + 102, "r", 26, SOFT, f)
        e = P(t, tt + 0.1, tt + 1.4) * 55
        for j, v in enumerate(ks):
            z = v / mx * (92 if i < 2 else 66) * out(clamp(e - j))
            rect(c, 520 + j * 4.5, y + 188 - z, 3.4, z, col, f, 1)
        line(c, 518, y + 189, 768, y + 189, MUTED, f, 2)
        txt(
            c,
            ("the dividend, by year", "the premium, by year", "the balance, by year")[i],
            130,
            y + 186,
            "r",
            23,
            MUTED,
            f,
        )
    x0, y0, w = 836, 238, 988
    q = a * ap(t, de)
    f = a * ap(t, t0 + 0.6)
    card(c, x0, y0, w, 696, mix(LINE, PINK, ap(t, de)), f * lerp(0.5, 1, ap(t, de)), 24, sw=3)
    txt(c, "Buy paid-up additions", x0 + 40, y0 + 66, "b", 44, WHITE, f * lerp(0.4, 1, ap(t, de)))
    pw = tw("the default", "s", 25) + 44
    pill(c, x0 + w - 40 - pw, y0 + 26, "the default", PINK, q)
    X = lambda m: x0 + 130 + m / NM * 560
    Y = lambda v: 880 - v / 190000 * 510
    grid(c, x0 + 130, x0 + 690, Y, ((0, "$0"), (50000, "$50k"), (100000, "$100k"), (150000, "$150k")), q)
    ages(c, lambda g: X((g - 45) * 12), 914, (45, 55, 65, 75, 85, 100), q)
    rect(c, X(0), Y(F0), X(NM) - X(0), Y(0) - Y(F0), BLUE, q * 0.3)
    line(c, X(0), Y(F0), X(NM), Y(F0), BLUE, q, 4)
    txt(c, "The policy: $100,000", X(NM / 2), Y(25000) + 10, "s", 32, BLUE, q, 0.5)
    b0, b1 = T("it buys"), T("each paid for")
    e = P(t, b0, b1 + 0.9) * 55
    base = F0
    for y in range(1, 55):  # each year's purchase is one band: bought once, in force from then on
        v = A_["buy"][12 * y + 11]
        g = out(clamp((e - y) / 2))
        xa = X(12 * y + 12)
        yy = Y(base + v)
        base += v
        if g > 0 and xa < X(NM):
            rect(
                c,
                xa,
                yy - 24 * (1 - g),
                X(NM) - xa,
                max(1.4, Y(base - v) - yy - 0.9),
                PINK if y % 2 else mix(PINK, WHITE, 0.28),
                q * g,
            )
    xr = x0 + 718
    f = a * ap(t, T("small blocks", 0.2))
    txt(c, "Additions", xr, Y(141000) - 14, "b", 32, PINK, f)
    for j, s in enumerate(("each band is one", "dividend, spent", "once, on coverage", "for life")):
        txt(c, s, xr, Y(141000) + 24 + j * 33, "r", 25, SOFT, f)
    f = a * ap(t, T("They raise"))
    brace(c, xr - 14, Y(183675) + 2, Y(F0) - 3, PINK, f, 4) if f > 0.01 else None
    txt(c, "+$83,675 by 100", xr, Y(183675) + 14, "s", 29, WHITE, f)
    f = a * ap(t, T("and carry"))
    L = [(X(m), Y(F0 + A_["puacv"][m])) for m in range(23, NM, 12)]
    poly(c, L, DARK, f * 0.75, 11, io(P(t, T("and carry"), T("and carry", 1.4))))
    poly(c, L, TEAL, f, 6, io(P(t, T("and carry"), T("and carry", 1.4))))
    txt(c, "their cash value", X(330), Y(150000) - 14, "s", 27, TEAL, f, 0.5)
    line(c, X(352), Y(150000) - 4, X(420), Y(F0 + A_["puacv"][420]) - 8, TEAL, f, 2.5)


CSVS = ["model_point_table", "cv_table", "nsp_table", "np_guar_table", "mort_table", "premium_rates"]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "WholeLife_US_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pp = []
    f = a * ap(t, T("is built"))
    pill(c, 640, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.1, da + 0.55 + i * 0.1))
        y = 294 + i * 100
        card(c, 96, y, 380, 68, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 43, "m", 24, SOFT, f)
        pp.append(
            (
                [(478, y + 34), (560, y + 34), (638, 578)],
                t + i * 0.13,
                AMBER,
                f * 0.9 * P(t, da + 0.25, da + 0.6),
                2,
                0.6,
                5,
            )
        )
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    pp = []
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
    for i, (n, l1, l2) in enumerate(
        (
            (2, "Dividends buy additions", "male 45, $100,000"),
            (5, "Dividends lower the premium", "male 45, $100,000"),
            (9, "Paid for in ten years", "male 45, $100,000"),
            (11, "Final expense, no dividends", "male 65, $15,000"),
        )
    ):
        s = ap(t, pj + 0.6 + i * 0.25)
        f = a * s
        y = 240 + i * 176
        pp.append(([(1332, 578), (1390, 578), (1390, y + 80), (1448, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6))
        card(c, 1450, y, 374, 160, TEAL, f, 16)
        txt(c, f"Projection[{n}]", 1476, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1476, y + 76, "s", 23, TEAL, f)
        txt(c, l2, 1476, y + 106, "r", 23, SOFT, f)
        N = 24
        k = P(t, mo, mo + 2.0) * N
        for j in range(N):
            rect(c, 1476 + j * 13.6, y + 122, 9.5, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]


def s_year(c, t, a, t0):
    T = lambda w, d=0: at("year", w, d)
    head(c, t, a, t0, "The model", "Yearly contract, monthly steps")
    txt(c, "Projection[2], policy year 10", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    X = lambda m: 470 + m * 113.0
    q = a * ap(t, t0 + 0.3)
    yr, mn, pm, ev, an = (
        T("The contract runs"),
        T("but the model runs"),
        T("The premium arrives"),
        T("Every month"),
        T("Then comes"),
    )
    s = lerp(0, 0.9, io(P(t, pm - 0.2, ev - 0.2))) + 10.1 * P(t, ev, an - 0.1) ** 1.05 + io(P(t, an - 0.1, an + 0.8))
    live = P(t, pm - 0.3, pm)
    on = lambda m: out(clamp((s - m) * 2.2)) * live
    b = 1 - P(t, pm - 0.6, pm - 0.2)
    f = a * ap(t, yr) * b
    e = io(P(t, yr, yr + 0.9))
    x1 = lerp(X(0), X(11) + 101, e)
    line(c, X(0), 216, x1, 216, AMBER, f, 5)
    line(c, X(0), 206, X(0), 226, AMBER, f, 5)
    line(c, x1, 206, x1, 226, AMBER, f, 5)
    txt(c, "one year of the contract", X(11) + 101, 194, "s", 27, AMBER, f, 1)
    rows = (
        (232, 136, "Premium", "once a year", AMBER, pm),
        (380, 172, "Policies in force", "of 1,000 at the start", WHITE, T("a few policies")),
        (564, 196, "Cash value", f"+${A_['cv'][109] - A_['cv'][108]:.2f} every month", TEAL, T("and the cash value")),
        (772, 136, "Dividend", "once a year", PINK, an),
    )
    for y, h, n, l, col, tt in rows:
        f = q * lerp(0.5, 1, P(t, tt - 0.2, tt + 0.2))
        rect(c, 96, y, 1728, h, PANEL, f * 0.75, 16)
        txt(c, n, 128, y + h / 2 - 4, "b", 35, col, f)
        txt(c, l, 128, y + h / 2 + 32, "r", 25, SOFT, f)
    hi = min(11, int(s))
    rect(c, X(hi) - 4, 228, 109, 684, WHITE, a * live * 0.07, 12)
    n0 = A_["pif"][108]
    for m in range(12):
        e = on(m) * a
        x = X(m)
        i = 108 + m
        w = 101
        z = P(t, mn + m * 0.1, mn + 0.25 + m * 0.1) * b
        now = m == hi and live
        rect(c, x - 4, 228, 109, 684, TEAL, a * z * 0.1, 12)
        txt(
            c,
            str(m + 1),
            x + w / 2,
            950,
            "s" if now or z > 0.5 else "r",
            26,
            WHITE if now else mix(MUTED, WHITE, z),
            q,
            0.5,
        )
        if m == 0:
            rect(c, x, 257, w, 86, AMBER, e, 10)
            txt(c, "$1,800", x + w / 2, 310, "b", 27, INK, e, 0.5)
        else:
            circ(c, x + w / 2, 300, 4, DIM, q)
        txt(c, f"{1000 * A_['pif'][i] / n0:,.0f}", x + w / 2, 424, "s", 29, WHITE, e, 0.5)
        dq, lq = 1000 * A_["dead"][i] / n0, 1000 * A_["left"][i] / n0
        k = 46
        u = out(clamp((s - m) * 1.5 - 0.3)) * live
        rect(c, x + 22, 444, 57, lq * k * u, SOFT, a * 0.62, 3)
        rect(c, x + 22, 444 + lq * k * u + 2, 57, dq * k * u, PURPLE, a * u, 2)
        v = A_["cv"][i]
        z = 132 * v / 11200 * on(m)
        rect(c, x + 6, 746 - z, w - 12, z, TEAL, a * (0.55 + 0.45 * (m == hi)), 6)
        txt(c, usd(v), x + 50.5, 746 - z - 11, "s", 23, WHITE, a * out(clamp((s - m) * 2.2 - 1)) * live, 0.5)
        if m == 11:
            g = a * out(clamp((s - 11) * 1.2))
            rect(c, x, 797, w, 86, PINK, g, 10)
            txt(c, "$326", x + w / 2, 851, "b", 30, INK, g, 0.5)
            z = P(t, an + 0.5, an + 1.5)
            sparkle(c, x + w - 4, 800, 40 * math.sin(math.pi * z), WHITE, a * (1 - z))
        else:
            circ(c, x + w / 2, 840, 4, DIM, q)
    f = a * ap(t, T("by death"))
    key(c, 1200, 208, "deaths, 0.2 a month", PURPLE, f, 25)
    key(
        c,
        1824 - 33 - tw("surrenders, 1.7 a month", "s", 25),
        208,
        "surrenders, 1.7 a month",
        mix(PANEL, SOFT, 0.7),
        a * ap(t, T("or surrender")),
        25,
    )
    txt(c, "month", 440, 950, "r", 26, MUTED, q, 1)


STEP = [
    (
        "div_int(119)",
        "(6% − 4%) × (9,500 opening cash value + 1,300 net premium)",
        A_["dint"][119],
        LIME,
        "Interest above",
    ),
    ("div_mort(119)", "(0.320% − 0.224%) × 88,800 at risk", A_["dmort"][119], PURPLE, "Lower mortality"),
    ("div_exp(119)", "a flat margin", A_["dexp"][119], SOFT, "and lower expenses"),
    ("div_credited(119)", "the dividend, all three together", A_["div"][119], PINK, "That makes"),
    ("nsp(55)", "the price of $1 of paid-up insurance at age 55", D["nsp"]["55"], WHITE, "forty-two cents"),
    ("pua_face_purch(119)", "326.25 ÷ 0.42", A_["buy"][119], PINK, "So the dividend"),
    ('claim_pp(120, "DEATH")', "the death benefit from the next month on", A_["db"][120], BLUE, "to the death benefit"),
]


def s_anniv(c, t, a, t0):
    T = lambda w, d=0: at("anniv", w, d)
    head(c, t, a, t0, "The model", "The anniversary, step by step")
    txt(c, "Projection[2], t = 119", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    on = [T(s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 1020, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        txt(c, f"{v:,.2f}", 1090, y + 60, "b", 42, col, f * h, 1)
    K, B, xa, xb, xc = 0.8, 930, 1190, 1440, 1660
    m = P(t, on[3], on[3] + 0.7)
    y = B
    q = a * ap(t, t0 + 0.4)
    line(c, 1176, B, 1824, B, MUTED, q, 2)
    for i in range(3):
        h = STEP[i][2] * K * io(P(t, on[i], on[i] + 0.9))
        y -= h
        rect(c, xa, y, 150, h - (0 if i == 0 else 1), mix(STEP[i][3], PINK, m), a)
        l = f"{STEP[i][2]:,.2f}"
        if i < 2:
            txt(c, l, xa + 75, y + h / 2 + 10, "s", 28, INK, a * P(t, on[i] + 0.5, on[i] + 0.9) * (1 - m), 0.5)
        else:
            txt(c, l, xa + 75, y - 12, "s", 28, SOFT, a * P(t, on[i] + 0.5, on[i] + 0.9) * (1 - m), 0.5)
    f = a * ap(t, on[3] + 0.2)
    txt(c, "The dividend", xa + 75, y - 54, "s", 25, SOFT, f, 0.5)
    txt(c, "$326.25", xa + 75, y - 16, "b", 36, PINK, f, 0.5)
    top = B - STEP[3][2] * K
    f = a * ap(t, on[4])
    arrow(c, xa + 162, B - 130, xb - 12, B - 130, WHITE, f, 3.5, io(P(t, on[4], on[4] + 0.7)))
    txt(c, "÷ 0.42", xa + 200, B - 150, "s", 27, WHITE, f, 0.5)
    e = io(P(t, on[5], on[5] + 1.5))
    hb = lerp(STEP[3][2] * K, STEP[5][2] * K, e)
    f = a * ap(t, on[5])
    rect(c, xb, B - hb, 150, hb, PINK, f)
    txt(c, "buys", xb + 75, B - hb - 54, "s", 25, SOFT, f, 0.5)
    txt(c, f"${STEP[3][2] / lerp(1, D['nsp']['55'], e):,.2f}", xb + 75, B - hb - 16, "b", 36, PINK, f, 0.5)
    for i, s in enumerate(("of paid-up", "insurance")):
        txt(c, s, xb + 75, B - 300 + i * 32, "s", 26, INK, f * P(e, 0.6, 1), 0.5)
    g = q * lerp(0.45, 1, P(t, on[6] - 0.3, on[6]))
    s1, s2 = 836, 836 - A_["pua"][118] * 0.1
    hn = STEP[5][2] * 0.1  # the additions are drawn at ten dollars a pixel, the $100,000 below them is cut short
    rect(c, xc, s1, 164, B - s1, BLUE, g * 0.9)
    txt(c, "$100,000", xc + 82, 880, "s", 28, INK, g, 0.5)
    rect(c, xc, s2, 164, s1 - s2 - 2, PINK, g * 0.55)
    for k in range(9):
        x = xc + k * 18.2
        line(c, x, 900 + 8 * (k % 2), x + 18.2, 900 + 8 * ((k + 1) % 2), DARK, g, 4)
    for i, s in enumerate(("bought", "in earlier", "years")):
        txt(c, s, xc + 82, (s1 + s2) / 2 - 22 + i * 32, "s", 26, WHITE, g, 0.5)
    e = io(P(t, on[6], on[6] + 1.0))
    f = a * P(t, on[6], on[6] + 0.15)
    rect(
        c,
        lerp(xb, xc, e),
        lerp(B - 621, s2 - hn - 1, e),
        lerp(150, 164, e),
        lerp(621, hn, e),
        PINK,
        f * lerp(0.8, 1, e),
    )
    z = P(t, on[6] + 0.9, on[6] + 1.7)
    txt(c, "+776.79", xc + 82, s2 - hn / 2 + 9, "b", 30, INK, a * P(e, 0.8, 1), 0.5)
    txt(c, "Death benefit", xc + 82, s2 - hn - 62, "s", 25, SOFT, g, 0.5)
    txt(c, "$105,018", xc + 82, s2 - hn - 24, "b", 36, BLUE, a * P(e, 0.8, 1), 0.5)
    rect(c, xc - 14 * z, s2 - hn - 1 - 14 * z, 164 + 28 * z, hn + 28 * z, PINK, a * (1 - z) * P(e, 0.9, 1), 4, 4)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    m0 = 113
    nx = T("starts from there", -0.35)
    s0, s1 = T("And so it goes", -0.1), T("one hundred", 0.5)
    L_ = 120 + (NM - 121) * io(P(t, s0, s1)) ** 1.7
    s = max(m0, L_ - 9)
    last = min(NM - 1, int(L_ + 1e-6)) if t > nx else 119
    RH, Y = 62, 306
    cols = [
        ("t", 176, WHITE),
        ("age", 262, SOFT),
        ("cash value", 460, TEAL),
        ("dividend", 650, PINK),
        ("additions", 860, PINK),
        ("death benefit", 1124, BLUE),
    ]
    card(c, 96, 226, 1068, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1148, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1068, 630))
    ln = P(t, T("starts from there", -0.3), T("starts from there", 0.4))
    y = Y + (119 - s) * RH + 42
    for i in range(max(0, int(s) - 1), last + 1):
        yy = Y + (i - s) * RH + 42
        an = i % 12 == 11
        vis = q * (ap(t, nx + 0.2, 0.3) if i == 120 else 1)
        if an:
            rect(c, 104, yy - 41, 1052, RH - 4, PINK, q * 0.17, 8)
        for (n, x, col), v in zip(
            cols,
            (
                f"{i:,}",
                str(45 + i // 12),
                f"{A_['cv'][i]:,.2f}",
                f"{A_['div'][i]:,.2f}" if an else "–",
                f"{A_['pua'][i]:,.2f}",
                f"{A_['db'][i]:,.2f}",
            ),
        ):
            txt(
                c, v, x, yy, "M" if an and n in ("dividend", "additions") else "m", 25, DIM if v == "–" else col, vis, 1
            )
    f = a * (1 - P(t, s0 + 0.5, s0 + 0.9))
    poly(c, [(872, y - 8), (930, y - 8), (930, y + RH - 8), (944, y + RH - 8)], WHITE, f, 3.5, ln)
    rect(c, 942, y + RH - 34, 196, 46, WHITE, f * P(ln, 0.7, 1), 8, 3)
    c.restore()  # this year's additions are in the next month's death benefit
    X = lambda m: 1330 + (m + 1) / NM * 494
    F_ = lambda v: 850 - v / 200000 * 420
    e = a * ap(t, t0 + 0.4)
    txt(c, f"{last + 1:,}", 1824, 326, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 372, "r", 28, MUTED, e, 1)
    grid(c, 1330, 1824, F_, ((0, "$0"), (100000, "$100k"), (200000, "$200k")), e, 22)
    ages(c, lambda g: 1330 + (g - 45) / 55 * 494, 884, (45, 55, 65, 75, 85, 100), e)
    ms = list(range(0, last, 12)) + [last]
    U = [(1330, F_(F0))] + [(X(m), F_(F0 + A_["pua"][m])) for m in ms]
    V = [(1330, F_(0))] + [(X(m), F_(A_["csv"][m])) for m in ms]
    area(c, V, [(p[0], 850) for p in V], TEAL, e * 0.22)
    poly(c, U, BLUE, e, 5)
    poly(c, V, TEAL, e, 5)
    circ(c, *U[-1], 8, BLUE, e)
    circ(c, *V[-1], 8, TEAL, e)
    txt(c, "Death benefit", 1342, F_(F0) - 48, "s", 26, BLUE, e)
    txt(c, "Cash value, with additions", 1812, 832, "s", 23, WHITE, e * P(last, 480, 560), 1)
    f = a * ap(t, T("the cash value meets"))
    z = P(t, T("the cash value meets"), T("the cash value meets", 1.1))
    circ(c, X(659), F_(183675), 12 + 34 * z, WHITE, f * (1 - z), 4)
    circ(c, X(659), F_(183675), 13, WHITE, f, 4)
    sparkle(c, X(659), F_(183675), 44 * math.sin(math.pi * z), WHITE, a)
    f = a * ap(t, T("and the model pays"))
    txt(c, "Pays out", 1810, 724, "s", 26, SOFT, f, 1)
    txt(c, "$183,675", 1810, 768, "b", 40, WHITE, f, 1)
    txt(
        c,
        "The model ends at age 100. The contract itself can run to 121.",
        1824,
        950,
        "r",
        22,
        MUTED,
        a * ap(t, T("one hundred")),
        1,
    )


def s_pair(c, t, a, t0):
    T = lambda w, d=0: at("pair", w, d)
    head(c, t, a, t0, "The results", "One policy, two choices")
    q = a * ap(t, T("two policies", -0.2))
    N = NM - 1
    two, eb, ec = T("In the other"), T("eighty-three"), EN["pair"] + 0.3
    e = a * ap(t, T("two policies", -0.1))
    w = pill(c, 1160, 60, "Buy additions", PINK, e)
    pill(c, 1160 + w + 20, 60, "Lower the premium", AMBER, e)
    txt(c, "Male, 45, $100,000, the same dividends", 1160, 154, "r", 26, SOFT, a * ap(t, T("Same person")))
    ia = lerp(0, YE(85), io(P(t, T("the dividends buy", -0.2), T("eighty-five", 0.4)))) + (N - YE(85)) * io(
        P(t, T("nothing left", 0.2), ec - 0.1)
    )
    ib = lerp(0, YE(83) + 1, io(P(t, two + 0.2, eb + 0.2))) + (N - YE(83) - 1) * io(
        P(t, T("nothing left", 0.2), ec - 0.1)
    )

    def chart(x0, x1, y0, y1, M, title, ticks, fa, fb, step):
        X = lambda i: x0 + i / N * (x1 - x0)
        Y = lambda v: y1 - v / M * (y1 - y0)
        txt(c, title, x0, y0 - 30, "s", 32, WHITE, q)
        grid(c, x0, x1, Y, ticks, q)
        ages(c, lambda g: X(min(N, (g - 45) * 12)), y1 + 36, (45, 55, 65, 75, 85, 100), q, "age")
        for f, k, col, W_ in ((fa, ia, PINK, 7), (fb, ib, AMBER, 7)):
            if k > 0:
                L = []
                for y in range(int(k) // 12 + 1):
                    if step:
                        L += [(X(12 * y), Y(f(12 * y))), (X(min(k, 12 * y + 12)), Y(f(12 * y)))]
                    else:
                        L.append((X(12 * y), Y(f(12 * y))))
                if not step:
                    L.append((X(k), Y(f(int(k)))))
                if not step:
                    area(c, L, [(p[0], Y(F0)) for p in L], col, q * (0.2 if f is fa else 0))
                poly(c, L, col, q, W_)
                circ(c, *L[-1], 10, col, q)
        return X, Y

    db = lambda D_: (lambda m: F0 + (D_["pua"][m] if m else 0))
    X, Y = chart(
        200,
        900,
        316,
        786,
        2000,
        "The premium, each year",
        ((0, "$0"), (500, "$500"), (1000, "$1,000"), (1500, "$1,500"), (2000, "$2,000")),
        lambda m: A_["npa"][m],
        lambda m: R_["npa"][m],
        True,
    )
    X2, Y2 = chart(
        1160,
        1824,
        316,
        786,
        200000,
        "The death benefit",
        ((0, "$0"), (50000, "$50k"), (100000, "$100k"), (150000, "$150k"), (200000, "$200k")),
        db(A_),
        db(R_),
        False,
    )
    f = (
        a * ap(t, T("Same person")) * (1 - P(t, T("the dividends buy", -0.2), T("the dividends buy", 0.3)))
    )  # both start from the same place
    for x, y, l in ((X(0), Y(1800), "$1,800"), (X2(0), Y2(F0), "$100,000")):
        circ(c, x, y, 10, WHITE, f)
        txt(c, l, x + 24, y - 16, "s", 28, WHITE, f)
    f = a * ap(t, T("eighty-five", 0.1))
    m = YE(85)
    v = F0 + A_["pua"][m]
    circ(c, X2(m), Y2(v), 18, WHITE, f, 4)
    txt(c, f"{usd(v)} at 85", X2(m) - 30, Y2(v) - 26, "b", 34, PINK, f, 1)
    line(c, X2(m), Y2(F0) - 4, X2(m), Y2(v) + 22, WHITE, f, 3, [7, 8])
    txt(c, "+51%", X2(m) + 16, Y2(122000), "b", 34, WHITE, f)
    f = a * ap(t, eb)
    m = YE(83) + 1
    circ(c, X(m), Y(0), 18, WHITE, f, 4)
    txt(c, "Nothing to pay", X(m) + 26, Y(290), "b", 32, AMBER, f)
    txt(c, "from 83", X(m) + 26, Y(290) + 38, "s", 28, AMBER, f)
    f = a * ap(t, ec - 0.2)
    for x0, x1, l, k in (
        (200, 900, "Paid in by 100", (sum(A_["npa"][::12]), sum(R_["npa"][::12]))),
        (1160, 1824, "Paid out at 100", (A_["mat"][N] / A_["pif_end"], R_["mat"][N] / R_["pif_end"])),
    ):
        rect(c, x0, 884, x1 - x0, 72, PANEL, f * 0.9, 14)
        txt(c, l, x0 + 28, 930, "r", 28, SOFT, f)
        txt(c, usd(k[0]), x1 - 210, 932, "b", 34, PINK, f, 1)
        txt(c, usd(k[1]), x1 - 28, 932, "b", 34, AMBER, f, 1)


def s_switch(c, t, a, t0):
    T = lambda w, d=0: at("switch", w, d)
    head(c, t, a, t0, "The results", "Dividends on the additions")
    q = a * ap(t, t0 + 0.2)
    of, sw = T("The model leaves"), T("one setting", 0.5)
    u = io(P(t, sw, sw + 0.5))
    card(c, 96, 232, 760, 388, mix(LINE, PINK, u), q, 20)
    txt(c, "What the setting adds", 128, 288, "s", 29, SOFT, a * ap(t, t0 + 0.4))
    nodes = (("Additions", "with cash value"), ("Dividend", "of their own"), ("Buys more", "additions"))
    for i in range(3):
        x0 = 128 + i * 238
        f = a * ap(t, T("Additions can") + i * 0.35)
        lit = max(u, 0)
        card(c, x0, 326, 212, 150, mix(MUTED, PINK, lerp(0.35, 1, lit)), f, 16, mix(INK, PINK, 0.16 * lit))
        txt(c, nodes[i][0], x0 + 106, 396, "b", 32, WHITE, f, 0.5)
        txt(c, nodes[i][1], x0 + 106, 434, "r", 23, SOFT, f, 0.5)
        if i < 2:
            arrow(c, x0 + 214, 401, x0 + 234, 401, PINK, f, 3.5)
    f = a * ap(t, T("dividends of their own", 0.2))
    pts = [(710, 480), (710, 548), (234, 548), (234, 482)]
    poly(c, pts, mix(DIM, PINK, u), f, 4)
    arrow(c, 234, 510, 234, 484, mix(DIM, PINK, u), f, 4)
    txt(c, "every year", 472, 584, "r", 25, SOFT, f, 0.5)
    if u > 0.01:
        pipe(c, pts, t, PINK, a * u, 6, 0.45, 8)
    f = a * ap(t, of)
    card(c, 96, 650, 760, 286, mix(LINE, TEAL, u), f, 20, INK, 2 + u)
    txt(c, "Projection.pua_div_on", 136, 730, "M", 34, WHITE, f)
    txt(c, "one setting, off as shipped", 136, 776, "r", 27, SOFT, f)
    rect(c, 136, 822, 128, 68, mix(DIM, TEAL, u), f, 34)
    circ(c, lerp(170, 230, u), 856, 26, WHITE, f)
    txt(c, "False", 292, 869, "M", 38, SOFT, f * (1 - u))
    txt(c, "True", 292, 869, "M", 38, TEAL, f * u)
    X = lambda m: 1040 + (m + 1) / NM * 600
    Y = lambda v: 880 - v / 150000 * 560
    txt(c, "Additions bought by dividends", 1040, 268, "s", 32, WHITE, q)
    grid(c, 1040, 1640, Y, ((0, "$0"), (50000, "$50k"), (100000, "$100k"), (150000, "$150k")), q)
    ages(c, lambda g: 1040 + (g - 45) / 55 * 600, 918, (45, 55, 65, 75, 85, 100), q)
    txt(c, "age", 1640, 952, "r", 23, MUTED, q, 1)
    L = [(1040, Y(0))] + [(X(m), Y(A_["pua"][m])) for m in range(11, NM, 12)]
    M_ = [(1040, Y(0))] + [(X(m), Y(ON["pua"][m])) for m in range(11, NM, 12)]
    e1 = io(P(t, t0 + 0.4, of))
    e2 = io(P(t, sw + 0.3, T("sixty percent")))
    n = max(2, int(e2 * 55) + 1)
    area(c, [(x, y) for x, y in M_[:n]], L[:n], PINK, a * 0.3 * P(e2, 0, 0.1))
    poly(c, L, PINK, q, 6, e1)
    poly(c, M_, WHITE, q, 6, e2)
    f = a * ap(t, of)
    txt(c, usd(A_["pua"][659]), 1662, Y(A_["pua"][659]) + 4, "b", 36, PINK, f)
    txt(c, "off", 1662, Y(A_["pua"][659]) + 38, "r", 26, SOFT, f)
    f = a * ap(t, T("sixty percent", -0.5))
    txt(c, usd(ON["pua"][659]), 1662, Y(ON["pua"][659]) + 4, "b", 36, WHITE, f)
    txt(c, "on", 1662, Y(ON["pua"][659]) + 38, "r", 26, SOFT, f)
    f = a * ap(t, T("sixty percent"))
    z = 1 + 0.15 * (1 - ap(t, T("sixty percent"), 0.4))
    c.save()
    c.translate(1250, 442)
    c.scale(z, z)
    txt(c, "+60%", 0, 0, "b", 100, WHITE, f, 0.5)
    c.restore()
    txt(c, "by age 100", 1250, 488, "r", 28, SOFT, f, 0.5)


YR = {
    k: [sum(A_[k][i * 12 : i * 12 + 12]) for i in range(55)]
    for k in ("prem", "death", "surr", "exp", "tax", "net", "mat")
}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    X0, BW = 200, 1624 / 55
    X = lambda i: X0 + i * BW
    q = a * ap(t, t0 + 0.2)
    PAY = mix(TEAL, WHITE, 0.6)
    e = io(P(t, T("the chance"), T("after deaths", 1.6)))
    I = lambda v: 372 - v * 130
    line(c, X0, 372, X(55), 372, MUTED, q, 2)
    txt(c, "100%", X0 - 14, 250, "r", 22, MUTED, q, 1)
    txt(c, "0%", X0 - 14, 380, "r", 22, MUTED, q, 1)
    L = [(X(i), I(A_["pif"][i * 12] if i < 55 else A_["pif_end"])) for i in range(56)]
    n = max(1, int(e * 55)) + 1
    if e > 0:
        area(c, L[:n], [(x, 372) for x, _ in L[:n]], WHITE, q * 0.14)
        poly(c, L, WHITE, q, 5, e)
    txt(c, "Chance the policy is still in force", X(13), 262, "s", 28, WHITE, a * ap(t, T("the chance")))
    t1, t2, t3, t4, t5 = T("premiums in"), T("claims,"), T("surrenders,"), T("and expenses"), T("And whoever")
    r = io(P(t, t5, t5 + 1.2))
    K, Z = lerp(0.105, 0.0385, r), lerp(650, 566, r)
    f = a * ap(t, t0 + 0.3)
    line(c, X0, Z, X(55), Z, MUTED, f, 2)
    for v, w in (
        (1500, 1 - r * 2),
        (-1000, 1 - r * 2),
        (-2000, 1 - r * 2),
        (-2500, r * 4 - 3),
        (-5000, r * 4 - 3),
        (-7500, r * 4 - 3),
    ):
        line(c, X0, Z - v * K, X(55), Z - v * K, LINE, f * w, 1.2)
        txt(c, f"{'−' if v < 0 else ''}${abs(v):,}", X0 - 14, Z - v * K + 8, "r", 22, MUTED, f * w, 1)
    g = lambda s, i: out(P(t, s + i * 0.012, s + i * 0.012 + 0.5))
    for i in range(55):
        x = X(i) + 3
        w = BW - 6
        h = (
            lerp(A_["gp"][0], YR["prem"][i], io(P(e * 61, i, i + 6)))
            * K
            * out(P(t, t0 + 0.3 + i * 0.01, t0 + 0.8 + i * 0.01))
        )
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        y = Z
        for k, col, s in (("death", BLUE, t2), ("surr", TEAL, t3), ("et", MUTED, t4), ("mat", PAY, t5 + 1.0)):
            v = (YR["exp"][i] + YR["tax"][i] if k == "et" else YR[k][i]) * K * g(s if k != "mat" else s - i * 0.012, i)
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - 1), col, a, 2)
            y += v
    for l, col, s, x in (
        ("Premiums", AMBER, t0 + 0.5, 640),
        ("Death claims", BLUE, t2, 830),
        ("Surrenders", TEAL, t3, 1060),
        ("Expenses, premium tax", MUTED, t4, 1270),
    ):
        key(c, x, 440, l, col, a * ap(t, s))
    f2 = a * ap(t, t4, 0.3)
    NL = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(55)]
    poly(c, NL[:54], WHITE, f2, 4, io(P(t, t4, t4 + 0.8)))
    poly(c, NL[53:], WHITE, f2, 4, io(P(t, t5 + 1.3, t5 + 1.9)))
    line(c, 1640, 432, 1680, 432, WHITE, f2, 4)
    txt(c, "Net", 1692, 440, "s", 26, WHITE, f2)
    f2 = a * ap(t, t5 + 1.2)
    txt(c, "Paid out in full at 100", X(54) - 24, Z + 6080 * K, "b", 32, PAY, f2, 1)
    txt(
        c,
        f"to the {100 * A_['pif_end']:.0f}% of policies still in force",
        X(54) - 24,
        Z + 6080 * K + 38,
        "r",
        25,
        SOFT,
        f2,
        1,
    )
    for y_ in (1, 10, 20, 30, 40, 50, 55):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 950, "r", 23, MUTED, f, 0.5)
    txt(c, "policy year", X(55), 982, "r", 22, MUTED, f, 1)
    txt(c, "Projection[2], expected amounts per year for one policy, undiscounted", X0, 982, "r", 22, MUTED, f)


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
            ("WholeLife_US_S", "the model", "the model"),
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
    txt(c, "uslib/products/whole_life", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "options"), ("The model", "model", "repeat"), ("The results", "pair", "cash")],
)
