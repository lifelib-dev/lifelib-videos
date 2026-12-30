"""Fixed Indexed Annuity explainer: the product, and the FIA_US_S model of uslib."""

import math

import skia

from videokit import *

film = Film(__file__, hold=dict(credit=1.6))
at = film.at

ORANGE = (251, 146, 60)
# ---------- data ----------
# Colours keep one meaning throughout: amber the payment and the bonus, teal the account, red charges, lime interest credited, pink the stock index, purple the benefit base (hatched, as it is not money),
# blue the lifetime income (hatched where the insurer pays it), orange death benefits, grey expenses, white the contracts in force.
D = film.data
C_, X_, N_ = (
    D["c"],
    D["x"],
    D["no_rider"],
)  # the example contract; the same with 5% too much taken every year; and without the income rider
Y_, XY = C_["y"], X_["y"]  # by contract year, read at the anniversary that closes it


def bar(c, x, w, y0, y1, col, a, r=4):
    """a column from its base y0 to its data end y1, where the corners are round"""
    h = abs(y1 - y0)
    if h < 0.5 or a < 0.004:
        return
    r = min(r, h, w / 2)
    s = 1 if y1 > y0 else -1
    p = skia.Path()
    p.moveTo(x, y0)
    p.lineTo(x, y1 - s * r)
    p.quadTo(x, y1, x + r, y1)
    p.lineTo(x + w - r, y1)
    p.quadTo(x + w, y1, x + w, y1 - s * r)
    p.lineTo(x + w, y0)
    p.close()
    c.drawPath(p, pt(col, a))


def dashed(c, x, y, w, h, col, a, sw=4, r=4):
    if a > 0.004 and h > 1:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, True, [14, 11]))


def stripes(c, x, y, w, h, col, a, d=11):
    """a small filled area drawn in stripes: money that comes from the insurer, not from the account"""
    if h < 0.5 or a < 0.004:
        return
    rect(c, x, y, w, h, col, a * 0.22, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    k = -h
    while k < w:
        line(c, x + k, y + h, x + k + h, y, col, a * 0.9, 2.5)
        k += d
    c.restore()


def column(c, x, yb, w, h, h1, h2, a, fr):
    """the benefit base: h px up to the last anniversary, then the two additions of this one, h1 and h2, which stand out while fr > 0"""
    hatch(c, x, yb - h - h1 - h2, w, h + h1 + h2, PURPLE, a * 1.15)
    for v0, v1, col in ((h, h + h1, AMBER), (h + h1, h + h1 + h2, LIME)):
        if v1 - v0 > 0.5:
            rect(c, x, yb - v1, w, v1 - v0, INK, a * fr)
            rect(c, x, yb - v1 + 1, w, v1 - v0 - 2, col, a * fr, 3)
    dashed(c, x, yb - h - h1 - h2, w, h + h1 + h2, PURPLE, a)


def person(c, x, y, s, col, a):
    """the owner, s = height, (x, y) = centre"""
    circ(c, x, y - s * 0.26, s * 0.2, col, a)
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeXYWH(x - s * 0.36, y, s * 0.72, s * 0.9), s * 0.34, s * 0.34)
    if a > 0.004:
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(x - s, y - s, 2 * s, 1.5 * s))
        c.drawPath(p, pt(col, a))
        c.restore()


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    q = ap(t, 0.3, 0.8)
    x, y, w, h = 1190, 420, 420, 480
    pay = at("title", "can pay", -0.1)
    lev = 350 * io(P(t, 0.8, pay)) - 110 * io(P(t, pay, pay + 6))
    f = a * ap(t, pay)
    pipe(c, [(x + w + 3, y + h - 76), (1960, y + h - 76)], t, BLUE, f, 6, 0.38, 12)
    tank(c, x, y, w, h, lev, t, a * q)
    e = poly(c, [(1040 + i / 24 * 760, 350 - v * 390) for i, v in enumerate(JAG)], PINK, a * q, 7, io(P(t, 0.9, 5.4)))
    if e:
        circ(c, *e, 13, PINK, a * q)
    for i, l in enumerate(("Fixed", "Indexed", "Annuity")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, l, 96, 360 + i * 158 + 30 * (1 - v), "b", 160, WHITE, a * v)
    v = ap(t, at("title", "Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 780 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, at("title", "how lifelib"))
    txt(c, "uslib · FIA_US_S", 104, 860 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_deposit(c, t, a, t0):
    T = lambda w, d=0: at("deposit", w, d)
    head(c, t, a, t0, "What it is", "One payment, plus a bonus")
    q = a * ap(t, t0 + 0.2)
    pay, bon, ear, ten, ov = (
        T("a hundred thousand", -0.1),
        T("adds a seven"),
        T("But the bonus"),
        T("ten percent"),
        T("over ten"),
    )
    x, y, w, h = 440, 390, 340, 520
    k = 420 / 107000
    lev = 1e5 * k * io(P(t, pay + 0.2, pay + 2.4))
    b = 7000 * k * io(P(t, bon, bon + 1.2))
    won = 10 * P(t, ten, ov + 1.1)
    f = a * ap(t, T("a single"))
    card(c, 96, 250, 290, 128, AMBER, f)
    txt(c, "$100,000", 241, 314, "b", 50, WHITE, f, 0.5)
    txt(c, "one payment, at 62", 241, 353, "r", 26, SOFT, f, 0.5)
    pipe(
        c,
        [(388, 314), (x + w / 2, 314), (x + w / 2, y + h - lev)],
        t,
        AMBER,
        a * P(t, pay - 0.1, pay + 0.3) * (1 - P(t, pay + 2.6, pay + 3.2)),
        8,
        0.5,
    )
    c.drawPath(cup(x, y, w, h), pt(INK, q * 0.6))
    liquid(c, x, y, w, h, lev + b, t, q, AMBER)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x + w * won / 10, y, w, h))
    liquid(c, x, y, w, h, lev + b, t, q, tuple(map(int, mix(AMBER, INK, 0.62))))
    c.restore()
    liquid(c, x, y, w, h, lev, t, q, INK)
    liquid(c, x, y, w, h, lev, t, q)
    c.drawPath(cup(x, y, w, h), pt(SOFT, q * 0.85, 5, True))
    txt(c, "Account", x + w / 2, y + h - 96, "b", 40, WHITE, q, 0.5)
    txt(c, usd((lev + b) / k), x + w / 2, y + h - 40, "b", 50, WHITE, q * P(lev, 20, 60), 0.5)
    f = a * ap(t, bon + 0.3)
    txt(c, "Bonus, 7%", x + w + 26, y + h - 428, "s", 32, AMBER, f)
    txt(c, "$7,000", x + w + 26, y + h - 384, "b", 38, AMBER, f)
    X = lambda i: 1112 + i * 64.0
    Y = lambda v: 870 - v * 390
    f = a * ap(t, ear)
    txt(c, "How much of the bonus is earned", 1060, 300, "s", 36, WHITE, f)
    wrap(c, ("Whoever leaves early gives back the rest.",), 1060, 344, "r", 27, SOFT, a * ap(t, T("has to be")))
    for v, l in ((0, "0%"), (0.5, "50%"), (1, "100%")):
        line(c, 1104, Y(v), 1824, Y(v), LINE if v else MUTED, f, 1.5)
        txt(c, l, 1092, Y(v) + 8, "r", 24, MUTED, f, 1)
    for i in range(11):
        e = a * ap(t, ear + 0.2 + i * 0.05)
        v = Y_["vest"][i]
        hatch(c, X(i), Y(1), 54, 390, AMBER, e * 0.8)
        z = out(clamp(won - i + 1)) if i else 1
        bar(c, X(i), 54, Y(0), Y(v * z), AMBER, a)
        txt(c, str(i + 1), X(i) + 27, 906, "r", 24, MUTED, f, 0.5)
        if i in (5, 10):
            txt(c, f"{v * 100:.0f}%", X(i) + 27, Y(v) - 14, "b", 28, AMBER, a * P(z, 0.8, 1), 0.5)
    txt(c, "contract year", 1824, 942, "r", 23, MUTED, f, 1)


IDX = [100.0]
for r_ in Y_["ret"][:20]:
    IDX.append(IDX[-1] * (1 + r_))  # the index at each anniversary, from the model's own path
AVG = [sum(Y_[k][:20]) / 20 for k in ("ret", "cr")]


def s_credit(c, t, a, t0):
    T = lambda w, d=0: at("credit", w, d)
    head(c, t, a, t0, "How it works", "Following the index")
    go = T("If the index", -0.5)
    txt(c, "S&P 500 price index, dividends not included", 1824, 170, "r", 28, PINK, a * ap(t, T("a stock index")), 1)
    f0 = a * (1 - P(t, go, go + 0.4))
    if f0 > 0:  # the idea
        x, y, w, h = 220, 350, 330, 540
        q = f0 * ap(t, t0 + 0.2)
        ea = T("it earns")
        lev = 300 + 34 * io(P(t, ea + 0.8, go))
        g = f0 * ap(t, T("But once"))
        pipe(
            c,
            [(1118, 420), (860, 420), (860, 290), (x + w / 2, 290), (x + w / 2, y + h - lev)],
            t,
            LIME,
            g,
            11,
            0.3,
            10,
        )
        txt(c, "interest, once a year", 705, 266, "s", 34, LIME, g, 0.5)
        tank(c, x, y, w, h, lev, t, q)
        txt(c, "Account", x + w / 2, y + h - 40, "b", 40, WHITE, q, 0.5)
        f = f0 * ap(t, T("The money", 0.3))
        card(c, 1120, 350, 700, 540, PINK, f, 20)
        txt(c, "Stock index", 1156, 412, "s", 38, PINK, f)
        e = poly(
            c, [(1160 + i / 24 * 610, 800 - v * 480) for i, v in enumerate(JAG)], PINK, f, 7, io(P(t, t0 + 0.5, go))
        )
        if e:
            circ(c, *e, 12, PINK, f)
        g = f0 * ap(t, T("not invested"))
        line(c, x + w + 26, 740, 1090, 740, SOFT, g, 4, [16, 13])
        r = 26 * out(P(t, T("not invested"), T("not invested", 0.5)))
        rect(c, 802, 704, 72, 72, (12, 27, 46), g)
        line(c, 838 - r, 740 - r, 838 + r, 740 + r, RED, g, 9)
        line(c, 838 - r, 740 + r, 838 + r, 740 - r, RED, g, 9)
        txt(c, "not invested in stocks", 838, 826, "s", 34, WHITE, g, 0.5)
    f = a * ap(t, go + 0.3)
    if f <= 0:
        return
    a1, c1, a2, c2, a3, a4, c4 = (
        T("rises twelve"),
        T("stops the credit"),
        T("falls", -0.1),
        T("holds the credit"),
        T("And if it", -0.2),
        T("rises three"),
        T("account is credited"),
    )
    zs = T("credited all")
    u = io(P(t, zs, zs + 1.3))
    st = lerp(360, 73, u)
    X = lambda i: 206 + i * st
    EY = 1666
    Z, K = 748, lerp(14, 10.4, u)
    lo, hi = 96, lerp(132, 366, u)
    YI = lambda v: 440 - (v - lo) / (hi - lo) * 172
    RT, CR = Y_["ret"], Y_["cr"]
    for v, w in [(v, 1 - P(u, 0, 0.3)) for v in (100, 110, 120, 130)] + [(v, P(u, 0.7, 1)) for v in (100, 200, 300)]:
        line(c, 200, YI(v), EY, YI(v), LINE, f * w, 1.4)
        txt(c, str(v), 186, YI(v) + 8, "r", 24, MUTED, f * w, 1)
    txt(c, "Index, 100 at the start", 206, 262, "s", 28, PINK, f)
    for v in (20, 10, -10):
        w = P(u, 0.7, 1) if v == 20 else 1
        line(c, 200, Z - v * K, EY, Z - v * K, LINE, f * w, 1.2)
        txt(c, f"{'+' if v > 0 else '−'}{abs(v)}%", 186, Z - v * K + 8, "r", 24, MUTED, f * w, 1)
    line(c, 200, Z, EY, Z, MUTED, f, 2)
    txt(c, "0%", 186, Z + 8, "r", 24, MUTED, f, 1)
    xx = 206
    av = a * ap(t, zs + 1.2)
    for l, col, m in (("Index, change over the year", PINK, AVG[0]), ("Interest credited", LIME, AVG[1])):
        rect(c, xx, 484, 22, 22, col, f, 5)
        txt(c, l, xx + 34, 504, "s", 27, WHITE, f)
        xx += 34 + tw(l, "s", 27) + 16
        s_ = f"{m * 100:.2f}% on average"
        txt(c, s_, xx, 504, "b", 27, col, av)
        xx += tw(s_, "b", 27) + 60
    k = (
        io(P(t, a1, a1 + 0.9))
        + io(P(t, a2, a2 + 0.9))
        + io(P(t, a3, a3 + 0.45))
        + io(P(t, a4, a4 + 0.8))
        + 16 * io(P(t, zs + 0.1, zs + 1.4))
    )
    L = [(X(i), YI(v)) for i, v in enumerate(IDX)]
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(150, 200, EY + 10 - 150, 760))
    e = poly(c, L, PINK, f, 6, max(0.0004, k / 20))
    for i, v in enumerate(L):
        if i <= k + 0.001:
            circ(c, *v, 7, PINK, f)
    if e:
        circ(c, *e, 10, PINK, f)
    bw = min(104, st * 0.41)
    x0 = (st - 2 * bw - 2) / 2
    sw = lambda i: zs + 0.15 + i * 0.05
    for i, s, e_ in ((0, a1 - 0.5, a2 - 0.3), (1, a2 - 0.2, a3 - 0.1), (3, a4 - 0.2, zs)):
        rect(c, X(i) + 6, 526, st - 12, 366, WHITE, a * P(t, s, s + 0.3) * (1 - P(t, e_, e_ + 0.3)) * 0.07, 10)
    tm = {0: (a1, c1), 1: (a2, c2), 2: (a3, a3 + 0.25), 3: (a4, c4)}
    for i in range(20):
        p_, l_ = tm.get(i, (sw(i), sw(i) + 0.15))
        bar(c, X(i) + x0, bw, Z, Z - RT[i] * 100 * K * out(P(t, p_, p_ + 0.7)), PINK, a)
        bar(c, X(i) + x0 + bw + 2, bw, Z, Z - CR[i] * 100 * K * out(P(t, l_, l_ + 0.7)), LIME, a)
        if i in (0, 4, 9, 14, 19) or i < 4:
            txt(c, str(i + 1), X(i) + st / 2, 920, "r", 24, MUTED, f * (1 if i in (0, 4, 9, 14, 19) else 1 - u), 0.5)
    for i in (0, 1, 3):
        r, v = RT[i] * 100, CR[i] * 100
        p_, l_ = tm[i]
        g = 1 - P(u, 0, 0.3)
        xa, xb = X(i) + x0, X(i) + x0 + bw + 2
        yp, yl = ((Z - r * K - 16, Z - v * K - 16), (Z - r * K - 6, Z - 16), 0, (Z + 46, Z + 46))[i]
        txt(
            c,
            f"{'+' if r > 0 else '−'}{abs(r):.0f}%",
            xb + 12 if i == 1 else xa + bw / 2,
            yp,
            "b",
            40,
            PINK,
            a * ap(t, p_ + 0.3) * g,
            0 if i == 1 else 0.5,
        )
        txt(
            c,
            "5.25%" if i == 0 else f"{v:.0f}%",
            xb + 4 if i == 0 else xb + bw / 2,
            yl,
            "b",
            40,
            LIME,
            a * ap(t, l_ + 0.3) * g,
            0 if i == 0 else 0.5,
        )
    c.restore()
    tc, tf_ = T("a cap"), T("a floor")
    e = a * ap(t, tc)
    line(c, 200, Z - 5.25 * K, lerp(200, EY, out(P(t, tc, tc + 0.8))), Z - 5.25 * K, WHITE, e, 3, [12, 10])
    txt(c, "cap 5.25%", EY + 14, Z - 5.25 * K + 8, "s", 26, WHITE, e)
    e = a * ap(t, tf_)
    line(c, 200, Z, lerp(200, EY, out(P(t, tf_, tf_ + 0.8))), Z, WHITE, e, 4)
    txt(c, "floor 0%", EY + 14, Z + 8, "s", 26, WHITE, e)
    txt(c, "contract year", EY, 952, "r", 23, MUTED, f, 1)
    txt(
        c,
        "The index path is the model’s own example. The insurer can change the cap each year, but never below 0.25%.",
        206,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, T("a cap", 1)),
    )


BB, AV = [1e5] + Y_["bb"], [107000.0] + Y_[
    "av"
]  # benefit base and account after each anniversary; first, the start of the contract


def s_base(c, t, a, t0):
    T = lambda w, d=0: at("base", w, d)
    V = lambda w, d=0: at("charge", w, d)
    head(c, t, a, t0, "The income rider", "A second number: the benefit base")
    sec, ds, t5, t15, r0 = (
        T("a second"),
        T("In this design"),
        T("five percent"),
        T("one and a half"),
        T("interest credited", 0.7),
    )
    pr, ju, tk = V("The rider has", 0.1), V("just under"), V("taken out")
    yr = lambda j: (
        (t5, t5 + 0.9, t15, t15 + 1.1, r0)
        if j == 1
        else (lambda s: (s, s + 0.2, s + 0.14, s + 0.4, s + 0.47 + (0.6 if j == 7 else 0)))(r0 + (j - 2) * 0.47)
    )
    n = max([0] + [j for j in range(1, 8) if t >= yr(j)[0]])
    u = yr(max(n, 1))
    pa, pl = io(P(t, u[0], u[1])), io(P(t, u[2], u[3]))
    m = max(n, 1)
    ro, sk = Y_["roll"][m - 1] * pa, Y_["stk"][m - 1] * pl
    b0 = BB[m - 1]
    av = lerp(AV[m - 1], AV[m], pl)
    fr = 1 - P(t, u[4] - 0.01, u[4] + 0.3) if n in (0, 7) else 1.0
    x1, x2, y, w, hh = 190, 520, 336, 230, 550
    k = hh / 195000
    q = a * ap(t, t0 + 0.2)
    e = a * ap(t, sec)
    yb = y + hh
    tank(c, x1, y, w, hh, av * k, t, q)
    txt(c, "Account", x1 + w / 2, yb + 44, "s", 32, TEAL, q, 0.5)
    txt(c, usd(av), x1 + w / 2, yb - av * k - 22, "b", 38, WHITE, q, 0.5)
    column(c, x2, yb, w, b0 * k, ro * k, sk * k, e, fr)
    tot = (b0 + ro + sk) * k
    txt(c, "Benefit base", x2 + w / 2, yb + 44, "s", 32, PURPLE, e, 0.5)
    txt(c, usd(b0 + ro + sk), x2 + w / 2, yb - tot - 22, "b", 38, WHITE, e, 0.5)
    f = a * ap(t, T("It is not"))
    rect(c, x2 + 20, yb - 96, w - 40, 56, INK, f * 0.9, 10)
    txt(c, "not money", x2 + w / 2, yb - 58, "s", 30, WHITE, f, 0.5)
    f = a * ap(t, t5)
    txt(
        c,
        "At the start" if n == 0 else f"After {n} year{'s' if n > 1 else ''}",
        96,
        262,
        "s",
        34,
        WHITE,
        a * ap(t, t0 + 0.4),
    )
    # right, first: what the base is for
    g = 1 - P(t, ds - 0.1, ds + 0.3)
    f = a * ap(t, T("lifetime income")) * g
    X0 = 900
    card(c, X0 + 90, 470, 640, 170, BLUE, f, 18)
    txt(c, "Income for life", X0 + 124, 544, "b", 46, WHITE, f)
    txt(c, "an optional rider, added to the contract", X0 + 124, 596, "r", 28, SOFT, f)
    f = a * ap(t, T("It only sets"), 0.3) * g
    arrow(c, x2 + w + 26, 555, X0 + 72, 555, PURPLE, f, 6, out(P(t, T("It only sets"), T("It only sets", 0.7))))
    txt(c, "sets the size", (x2 + w + X0 + 100) / 2, 526, "s", 26, PURPLE, f, 0.5)
    # then: how it grows, and what the rider costs
    f = a * ap(t, ds)
    card(c, X0, 232, 924, 340, LINE, f, 18)
    rows = (
        ("The payment", "$100,000", WHITE, ds + 0.3),
        ("5% of the payment", "+$5,000", AMBER, t5),
        (f"1.5 × the interest credited, {usd(Y_['ic'][0])}", f"+{usd(Y_['stk'][0])}", LIME, t15),
        ("Benefit base after one year", usd(Y_["bb"][0]), PURPLE, t15 + 1.2),
    )
    for i, (n_, v, col, tt) in enumerate(rows):
        g = a * ap(t, tt)
        yy = 292 + i * 72 + (18 if i == 3 else 0)
        txt(c, n_, X0 + 34, yy, "s" if i == 3 else "r", 30, WHITE if i == 3 else SOFT, g)
        txt(c, v, X0 + 890, yy + 4, "b", 42, col, g, 1)
        if i == 3:
            line(c, X0 + 34, yy - 50, X0 + 890, yy - 50, MUTED, g, 2)
    f = a * ap(t, pr)
    card(c, X0, 596, 924, 338, mix(LINE, RED, P(t, pr, pr + 0.4)), f, 18)
    txt(c, "The rider’s price", X0 + 34, 652, "s", 34, WHITE, f)
    txt(c, "0.95% of the benefit base, every year", X0 + 34, 692, "r", 27, SOFT, a * ap(t, ju))
    XB = lambda j: X0 + 44 + j * 121
    YB = lambda v: 884 - v / 1700 * 138
    line(c, X0 + 34, 884, X0 + 890, 884, MUTED, f, 2)
    s7 = lambda j: ju + 0.5 + j * 0.5
    for j in range(7):
        v = Y_["fee"][j]
        z = out(P(t, s7(j), s7(j) + 0.6))
        bar(c, XB(j), 106, 884, 884 - (884 - YB(v)) * z, RED, f)
        txt(c, str(j + 1) if j else "year 1", XB(j) + 53, 916, "r", 23, MUTED, f, 0.5)
        txt(c, usd(v), XB(j) + 53, YB(v) - 12, "b", 27, RED, f * P(z, 0.7, 1), 0.5)
    f = a * P(t, tk, tk + 0.3)
    pipe(c, [(x1 - 3, yb - 60), (96, yb - 60)], t, RED, f, 3, 0.7, 9)
    txt(c, "charge", 98, yb - 84, "s", 26, RED, f)
    txt(
        c,
        "5% in years 1 to 10, then 2% to year 20, until the income starts. If the account is ever higher on an anniversary, the base rises to it.",
        96,
        980,
        "r",
        22,
        MUTED,
        a * ap(t, T("In this design", 1)),
    )


def s_income(c, t, a, t0):
    T = lambda w, d=0: at("income", w, d)
    head(c, t, a, t0, "The income rider", "Income for life")
    q = a * ap(t, T("the income begins"))
    ag, sv, pct, ev, po, bu, ru, ins = (
        T("The age sets"),
        T("at seventy"),
        T("five point two"),
        T("every year"),
        T("The payments come"),
        T("But if"),
        T("runs out"),
        T("the insurer keeps"),
    )
    X = lambda i: 104 + i * 160.0
    Y = lambda v: 800 - v / 0.06 * 460
    f = a * ap(t, ag)
    txt(c, "Paid each year, as a share of the benefit base", 96, 262, "s", 32, WHITE, f)
    line(c, 96, Y(0), 880, Y(0), MUTED, f, 2)
    for i, (lo, hi, r, _) in enumerate(D["payout"]):
        s = ag + 0.2 + i * 0.14
        h = P(t, sv, sv + 0.4)
        al = 1 if i == 3 else lerp(1, 0.38, h)
        bar(c, X(i), 128, Y(0), Y(r * out(P(t, s, s + 0.7))), BLUE, f * al, 5)
        txt(c, f"{r * 100:.1f}%", X(i) + 64, Y(r) - 16, "b", 36, WHITE, f * al * ap(t, s + 0.4), 0.5)
        txt(
            c,
            "80 +" if hi > 100 else f"{lo:.0f}–{hi:.0f}",
            X(i) + 64,
            838,
            "s" if i == 3 else "r",
            27,
            WHITE if i == 3 and h > 0.5 else MUTED,
            f,
            0.5,
        )
    txt(c, "age when the income starts (one life)", 880, 878, "r", 24, MUTED, f, 1)
    xx = 96
    for s, col, tt in (
        ("5.2%", BLUE, pct),
        ("×", MUTED, T("of the benefit")),
        (usd(BB[8]), PURPLE, T("of the benefit")),
        ("=", MUTED, ev),
        (f"{usd(Y_['lw'][7])} a year", WHITE, ev),
    ):
        txt(c, s, xx, 958, "b", 52, col, a * ap(t, tt))
        xx += tw(s, "b", 52) + 20
    # right: who pays it
    x, y, w, h = 1050, 270, 270, 400
    k = 300 / AV[8]
    lev = AV[8] * k * (1 - 0.4 * io(P(t, po, bu)) - 0.6 * io(P(t, bu, ru + 0.2)))
    ox, oy = 1690, 560
    f = a * P(t, po - 0.1, po + 0.3) * (1 - P(t, ru, ru + 0.4))
    pipe(c, [(x + w + 3, y + h - 60), (ox - 86, y + h - 60)], t, BLUE, f, 6, 0.5, 10)
    f = a * ap(t, ins - 0.3)
    pipe(c, [(1492, 864), (ox, 864), (ox, 748)], t, BLUE, f, 6, 0.5, 10)
    hatch(c, 1010, 804, 480, 120, BLUE, f)
    rect(c, 1010, 804, 480, 120, BLUE, f * 0.8, 0, 3)
    rect(c, 1034, 834, 432, 60, INK, f * 0.85, 10)
    txt(c, "The insurer’s own money", 1250, 875, "s", 32, WHITE, f, 0.5)
    tank(c, x, y, w, h, lev, t, q)
    txt(c, "Account", x + w / 2, y + h + 46, "s", 32, TEAL, q, 0.5)
    txt(c, "empty", x + w / 2, y + h / 2 + 10, "s", 34, MUTED, a * ap(t, ru + 0.3), 0.5)
    person(c, ox, oy, 150, SOFT, q)
    txt(c, "Owner", ox, 716, "s", 32, WHITE, q, 0.5)
    f = a * ap(t, ev)
    txt(c, f"{usd(Y_['lw'][7])}", ox, 404, "b", 46, BLUE, f, 0.5)
    txt(c, "every year, for life", ox, 446, "r", 28, SOFT, a * ap(t, T("for life")), 0.5)


def s_leave(c, t, a, t0):
    T = lambda w, d=0: at("leave", w, d)
    head(c, t, a, t0, "How it works", "Leaving early")
    q = a * ap(t, t0 + 0.2)
    tc, tb, tm, tg, td = (
        T("a surrender charge"),
        T("the part"),
        T("an adjustment"),
        T("But there is"),
        T("And if the owner"),
    )
    X = lambda i: 214 + i * 84.0
    Y = lambda v: 880 - v / 130000 * 560
    f = q
    txt(c, "What the owner of the example contract would receive", 96, 250, "s", 30, WHITE, f)
    for v in (0, 50000, 100000):
        line(c, 204, Y(v), 1136, Y(v), LINE if v else MUTED, f, 1.4)
        txt(c, f"${v // 1000}k" if v else "$0", 190, Y(v) + 8, "r", 24, MUTED, f, 1)
    lx = 204
    for l, col, tt, ht in (
        ("Paid", TEAL, t0 + 0.4, 0),
        ("Surrender charge", RED, tc, 0),
        ("Bonus not yet earned", AMBER, tb, 0),
        ("Rate adjustment", MUTED, tm, 0),
    ):
        e = a * ap(t, tt)
        rect(c, lx, 280, 22, 22, col, e, 5)
        txt(c, l, lx + 32, 300, "s", 25, WHITE, e)
        lx += tw(l, "s", 25) + 62
    for i in range(11):
        z = out(P(t, t0 + 0.3 + i * 0.05, t0 + 1 + i * 0.05))
        s1, s2, s3 = (out(P(t, u + i * 0.05, u + 0.6 + i * 0.05)) for u in (tc, tb, tm))
        v = Y_["av"][i] * z
        x = X(i)
        top = v
        for d_, s_, col in ((Y_["sc"][i], s1, RED), (Y_["cb"][i], s2, AMBER), (-Y_["mva"][i], s3, MUTED)):
            if d_ * s_ * 560 / 130000 > 1:
                rect(c, x, Y(top), 66, Y(top - d_ * s_) - Y(top) - 2, col, a, 3)
                top -= d_ * s_
        bar(c, x, 66, Y(0), Y(top), TEAL, a, 3 if top < v else 4)
        txt(c, str(i + 1), x + 33, 916, "r", 24, MUTED, f, 0.5)
    txt(c, "leaving at the end of contract year", 1136, 950, "r", 23, MUTED, f, 1)
    e = a * ap(t, tg)
    p = out(P(t, tg, tg + 1.2))
    L = [v for i in range(11) for v in ((X(i) - 9, Y(Y_["mgv"][i])), (X(i) + 75, Y(Y_["mgv"][i])))]
    poly(c, L, INK, e, 9, p)
    poly(c, L, WHITE, e, 4, p, [13, 9])
    f = a * ap(t, tg + 0.5)
    rect(c, X(2) - 9, Y(Y_["mgv"][2]) + 22, tw("guaranteed minimum", "s", 27) + 36, 52, INK, f, 10)
    txt(c, "guaranteed minimum", X(2) + 9, Y(Y_["mgv"][2]) + 57, "s", 27, WHITE, f)
    X0, W_ = 1200, 624
    y2 = 1
    f = a * ap(t, tc - 0.3)
    card(c, X0, 232, W_, 478, LINE, f, 18)
    txt(c, "Leaving after two years", X0 + 32, 292, "s", 34, WHITE, f)
    rows = (
        ("Account", usd(Y_["av"][y2]), TEAL, tc - 0.1),
        ("Surrender charge, 9%", "−" + usd(Y_["sc"][y2]), RED, tc + 0.3),
        ("Bonus not yet earned, 90%", "−" + usd(Y_["cb"][y2]), AMBER, tb + 0.2),
        ("Interest rate adjustment", "−" + usd(-Y_["mva"][y2]), SOFT, tm + 0.2),
        ("Paid", usd(Y_["csv"][y2]), WHITE, tm + 1.1),
    )
    for i, (n, v, col, tt) in enumerate(rows):
        g = a * ap(t, tt)
        yy = 356 + i * 66 + (20 if i == 4 else 0)
        txt(c, n, X0 + 32, yy, "s" if i == 4 else "r", 28, WHITE if i == 4 else SOFT, g)
        txt(c, v, X0 + W_ - 32, yy + 4, "b", 40, col, g, 1)
        if i == 4:
            line(c, X0 + 32, yy - 50, X0 + W_ - 32, yy - 50, MUTED, g, 2)
    g = a * ap(t, tg + 0.3)
    txt(c, "never less than the guaranteed minimum", X0 + 32, 684, "r", 25, SOFT, g)
    f = a * ap(t, td)
    card(c, X0, 734, W_, 200, ORANGE, f, 18)
    txt(c, "If the owner dies instead", X0 + 32, 792, "s", 34, WHITE, f)
    txt(c, "the whole account,", X0 + 32, 848, "r", 28, SOFT, a * ap(t, T("the whole")))
    txt(c, "with no charges", X0 + 32, 886, "r", 28, SOFT, a * ap(t, T("with no")))
    txt(c, usd(Y_["av"][y2]), X0 + W_ - 32, 876, "b", 54, ORANGE, a * ap(t, T("the whole")), 1)
    txt(
        c,
        "Each year, 10% of the account is free of these charges. Interest rates rise from 3% to 4% on this path. From year 8, the account also pays the income.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, tc + 1),
    )


CSVS = [
    "model_point_table",
    "mort_table",
    "surr_charge_table",
    "rollup_table",
    "payout_rate_table",
    "rate_scenario",
    "withdrawal_table",
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "FIA_US_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 450, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.09, da + 0.55 + i * 0.09))
        y = 282 + i * 87
        card(c, 96, y, 380, 66, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 42, "m", 23, SOFT, f)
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
    for i, (n, l) in enumerate(
        ((5, "Income for two lives"), (6, "No income rider"), (7, "Takes 5% too much"), (9, "Income from age 85"))
    ):
        s = ap(t, pj + 0.6 + i * 0.25)
        f = a * s
        y = 252 + i * 172
        pipe(c, [(1330, 578), (1390, 578), (1390, y + 77), (1450, y + 77)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1450, y, 374, 154, TEAL, f, 16)
        txt(c, f"Projection[{n}]", 1476, y + 47, "M", 28, WHITE, f)
        txt(c, l, 1476, y + 84, "s", 25, TEAL, f)
        N = 24
        k = P(t, mo, mo + 2.0) * N
        for j in range(N):
            rect(c, 1476 + j * 13.6, y + 108, 9.5, 22, mix(LINE, TEAL, clamp(k - j)), f, 3)


E8 = 7  # contract year 8: its anniversary is month t = 95
STEP = [
    (
        "index_return(95)",
        "the index over the contract year",
        f"+{Y_['ret'][E8] * 100:.1f}%",
        PINK,
        "month",
        "The index is up",
    ),
    (
        "index_credit_pp(95)",
        f"the cap, 5.25%, on {AV[E8]:,.2f} in the account",
        f"{Y_['ic'][E8]:,.2f}",
        LIME,
        "month",
        "so the cap",
    ),
    (
        "rider_charge_pp(95)",
        f"0.95% of the benefit base so far, {BB[E8]:,.2f}",
        f"{Y_['fee'][E8]:,.2f}",
        RED,
        "month",
        "The rider charge",
    ),
    (
        "benefit_base_pp(95)",
        f"plus 5,000.00, plus 1.5 × the credit",
        f"{BB[E8 + 1]:,.2f}",
        PURPLE,
        "month",
        "And the benefit",
    ),
    (
        "lw_pp(95)",
        "the guaranteed income: 5.2% of the benefit base",
        f"{Y_['lw'][E8]:,.2f}",
        BLUE,
        "begin",
        "so the income",
    ),
    ("av_pp(95)", "what is left in the account", f"{AV[E8 + 1]:,.2f}", TEAL, "begin", "That leaves"),
    ("phase(95)", "until now: ACCUM, the saving years", "INCOME", WHITE, "begin", "And the contract"),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One anniversary, step by step")
    txt(c, "Projection[9], income from 70 · t = 95", 1824, 96, "m", 26, MUTED, a * ap(t, T("Take the")), 1)
    on = [at(s[4], s[5], -0.1) for s in STEP]
    f = a * ap(t, T("Take the"))
    txt(c, "end of contract year 8", 1824, 134, "r", 26, MUTED, f, 1)
    for i, (n, l, v, col, _, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 940, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 22, SOFT, f)
        txt(c, v, 1012, y + 60, "b", 42, col, f * h, 1)
    q = a * ap(t, t0 + 0.4)
    y, w, hh = 340, 260, 540
    k = hh / 205000
    x1, x2 = 1180, 1552
    yb = y + hh
    cr = Y_["ic"][E8] * io(P(t, on[1] + 0.9, on[1] + 2.2))
    fe = Y_["fee"][E8] * io(P(t, on[2] + 0.3, on[2] + 1.6))
    pay = Y_["lw"][E8] * io(P(t, on[4] + 0.5, on[4] + 2.6))
    ro = 5000 * io(P(t, on[3] + 0.3, on[3] + 1.1))
    sk = Y_["stk"][E8] * io(P(t, on[3] + 1.1, on[3] + 2.2))
    av = AV[E8] + cr - fe - pay
    f = a * P(t, on[1] + 0.4, on[1] + 0.7) * (1 - P(t, on[1] + 2.4, on[1] + 2.8))
    pipe(
        c, [(1039, 376), (1096, 376), (1096, 300), (x1 + w / 2, 300), (x1 + w / 2, yb - av * k)], t, LIME, f, 8, 0.55, 8
    )
    for j, col in ((2, RED), (4, BLUE)):
        f = a * P(t, on[j] + 0.2, on[j] + 0.5) * (1 - P(t, on[j] + 2.6, on[j] + 3))
        yy = 226 + j * 104 + 46
        pipe(c, [(x1 - 3, yb - 60), (1108, yb - 60), (1108, yy), (1039, yy)], t, col, f, 5, 0.6, 8)
    g = P(t, on[1] + 0.9, on[1] + 1.2) * (1 - P(t, on[2], on[2] + 0.4))
    c.drawPath(cup(x1, y, w, hh), pt(INK, q * 0.6))
    liquid(c, x1, y, w, hh, av * k, t, q)
    if g > 0:
        liquid(c, x1, y, w, hh, av * k, t, q * g, LIME)
        liquid(c, x1, y, w, hh, (av - cr) * k, t, q * g, INK)
        liquid(c, x1, y, w, hh, (av - cr) * k, t, q * g)
    c.drawPath(cup(x1, y, w, hh), pt(SOFT, q * 0.85, 5, True))
    m1 = T("The contract")
    an = T("on its anniv")
    for i in range(12):
        h = P(t, m1 + i * 0.14, m1 + i * 0.14 + 0.2) if i < 11 else P(t, an, an + 0.3)
        rect(c, x1 + i * 53, 190, 45, 24, mix(LINE, TEAL if i == 11 else MUTED, h * (1 if i == 11 else 0.55)), q, 5)
    txt(c, "month t = 84", x1, 250, "r", 24, MUTED, q)
    txt(c, "t = 95, the anniversary", x1 + 11 * 53 + 45, 250, "s", 24, TEAL, a * ap(t, an), 1)
    txt(c, "Account", x1 + w / 2, yb + 44, "s", 30, TEAL, q, 0.5)
    txt(c, usd(av), x1 + w / 2, yb - av * k - 22, "b", 40, WHITE, q, 0.5)
    b0 = BB[E8]
    tot = (b0 + ro + sk) * k
    column(c, x2, yb, w, b0 * k, ro * k, sk * k, q, 1 - P(t, on[4], on[4] + 0.4))
    txt(c, "Benefit base", x2 + w / 2, yb + 44, "s", 30, PURPLE, q, 0.5)
    txt(c, usd(b0 + ro + sk), x2 + w / 2, yb - tot - 22, "b", 40, WHITE, q, 0.5)


M_ = C_["m"]
PIF = M_["pif"]


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    s0, s1, die = T("So the model", 0.2), T("twenty-one", 0.3), T("But some owners")
    s = 93.6 + 1.6 * P(t, t0, die) + 605.9 * io(P(t, s0, s1)) ** 1.5
    RH, Y0 = 78, 308
    last = min(707, int(s) + 8)
    cols = [
        ("t", 168, WHITE),
        ("age", 258, SOFT),
        ("in force", 452, WHITE),
        ("credit", 628, LIME),
        ("charge", 806, RED),
        ("income", 984, BLUE),
        ("account", 1212, TEAL),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    h = P(t, die, die + 0.4) * (1 - P(t, s0 - 0.2, s0 + 0.4))
    rect(c, 296, 234, 172, 694, WHITE, q * h * 0.1, 10)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(0, int(s) - 1), min(708, int(s) + 10)):
        y = Y0 + (i - s) * RH + 52
        an = i % 12 == 11
        if an:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), q * 0.9, 8)
        for (n, x, col), v in zip(
            cols,
            (
                f"{i:,}",
                str(62 + (i + 1) // 12),
                f"{PIF[i] * 100:.2f}%",
                f"{M_['ic'][i]:,.2f}",
                f"{-M_['fee'][i]:,.2f}".replace("-", "−") if M_["fee"][i] else "0.00",
                f"{M_['paid'][i]:,.2f}",
                f"{M_['av'][i]:,.2f}",
            ),
        ):
            txt(
                c,
                v,
                x,
                y + 4,
                "M" if n in ("account", "in force") else "m",
                24,
                col,
                q * (0.35 if v == "0.00" else 1),
                1,
            )
    c.restore()
    txt(c, f"{last + 1:,}", 1824, 326, "b", 104, WHITE, q, 1)
    txt(c, "months calculated", 1824, 372, "r", 28, MUTED, q, 1)
    X = lambda i: 1380 + i / 707 * 424
    F_ = lambda v: 860 - v * 350
    e = a * ap(t, die)
    txt(c, "Contracts still in force", 1300, 470, "s", 28, WHITE, e)
    line(c, 1380, 860, 1804, 860, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1380, F_(v), 1804, F_(v), LINE, e, 1.5)
    for v in (0, 0.5, 1):
        txt(c, f"{v * 100:.0f}%", 1368, F_(v) + 8, "r", 23, MUTED, e, 1)
    for g in (62, 80, 100, 121):
        txt(c, str(g), X((g - 62) * 12), 894, "r", 23, MUTED, e, 0.5)
    txt(c, "age", 1354, 894, "r", 23, MUTED, e, 1)
    L = [(X(i), F_(PIF[i])) for i in list(range(0, last, 6)) + [last]]
    area(c, L, [(x, 860) for x, _ in L], WHITE, e * 0.14)
    poly(c, L, WHITE, e, 5)
    circ(c, *L[-1], 9, WHITE, e)


def lifechart(c, t, a, d, x0, x1, k, last):
    """the benefit base, the account, the yearly income and the phase of contract d between x0 and x1, revealed up to k contract years; last = the phase it ends in, from contract year 22"""
    y = d["y"]
    X = lambda i: x0 + i / 38 * (x1 - x0)
    st = (x1 - x0) / 38
    Y = lambda v: 640 - v / 200000 * 370
    Z, K = 838, 118 / 10000
    n = int(k)
    kl = min(k, 22.0) if last == "TERMINATED" else k
    for v in (0, 1e5, 2e5):
        line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, a, 1.4)
        txt(c, f"${v / 1000:.0f}k" if v else "$0", x0 - 14, Y(v) + 8, "r", 23, MUTED, a, 1)
    line(c, x0, Z, x1, Z, MUTED, a, 2)
    line(c, x0, Z - 10000 * K, x1, Z - 10000 * K, LINE, a, 1.4)
    txt(c, "$10k", x0 - 14, Z - 10000 * K + 8, "r", 23, MUTED, a, 1)
    txt(c, "$0", x0 - 14, Z + 8, "r", 23, MUTED, a, 1)
    for g in (62, 70, 80, 90, 100):
        txt(c, str(g), X(g - 62), 938, "r", 23, MUTED, a, 0.5)
    txt(c, "age", x0 - 26, 938, "r", 23, MUTED, a, 1)
    txt(c, "Yearly income", x0 + 8, 696, "s", 26, BLUE, a)

    def steps(w):  # both stand still between anniversaries
        q = []
        for i in range(min(int(kl), 37) + 1):
            q += [(X(i), Y(w[i])), (X(min(i + 1, kl, 38)), Y(w[i]))]
        return q + ([(X(kl), Y(w[int(kl)]))] if kl == int(kl) else [])

    if k > 0:
        for w, col, al, sw in (([107000.0] + y["av"], TEAL, 0.3, 4), ([1e5] + y["bb"], PURPLE, 0.1, 5)):
            L = steps(w)
            area(c, L, [(p[0], Y(0)) for p in L], col, a * al)
            poly(c, L, col, a, sw)
    w = max(3, st - 3)
    for i in range(1, min(n, 37) + 1):  # the payment made at the anniversary that ends contract year i
        p = y["paid"][i - 1] * K * out(P(k, i, i + 0.9))
        if p > 0:
            bar(c, X(i), w, Z, Z - p, BLUE, a) if y["own"][i - 1] > 0 else stripes(c, X(i), Z - p, w, p, BLUE, a)
    for l, i0, i1, col in (
        ("ACCUM", 0, 8, TEAL),
        ("INCOME", 8, 22, BLUE),
        (last, 22, 38, BLUE if last == "DEPLETED" else RED),
    ):
        if k > i0:
            xa, xb = X(i0), X(min(i1, k))
            rect(c, xa + 1, 864, xb - xa - 2, 38, mix(INK, col, 0.28), a, 5)
            txt(c, l, (xa + xb) / 2, 890, "M", 21, WHITE, a * P(xb - xa, tw(l, "M", 21) + 14, tw(l, "M", 21) + 30), 0.5)
    return X, Y


def s_life(c, t, a, t0):
    T = lambda w, d=0: at("life", w, d)
    V = lambda w, d=0: at("pair", w, d)
    v0 = V("But it matters", -0.4)
    b = P(t, v0, v0 + 0.5)
    head(c, t, a * (1 - P(t, v0, v0 + 0.25)), t0, "The results", "One contract, for life")
    head(c, t, a * P(t, v0 + 0.25, v0 + 0.6), v0 + 0.25, "The results", "Five percent too much")
    a7, em, bu, fr, fo = T("At seventy", 0.3), T("it is empty"), T("But the income"), T("From here"), T("for as long")
    q = a * ap(t, t0 + 0.3)
    mv = io(P(t, v0, v0 + 1.1))
    say = V("Say the owner")
    k = 8 * io(P(t, T("follow this"), a7)) + 14 * P(t, a7, em) + 16 * P(t, bu, T("owner lives", 0.4))
    X, Y = lifechart(c, t, q, C_, 196, lerp(1800, 922, mv), k, "DEPLETED")
    txt(c, "Projection[9], income from 70", 1824, 96, "m", 26, MUTED, q * (1 - b), 1)
    yl = Y(BB[8]) + 42
    f = q * P(k, 8, 9.5)
    txt(c, "Benefit base", X(8.7), yl, "s", 28, PURPLE, f)
    txt(c, usd(BB[8]), X(8.7) + tw("Benefit base ", "s", 28) + 8, yl, "b", 28, WHITE, f)
    txt(c, "Account", X(0.4), Y(30000), "s", 28, TEAL, q * P(k, 3, 4))
    f = q * (1 - P(t, v0, v0 + 0.4))
    txt(
        c,
        f"{usd(Y_['lw'][7])} a year, from the account",
        X(8) + 4,
        700,
        "s",
        26,
        WHITE,
        f * ap(t, T("the income begins")),
    )
    g = q * ap(t, em)
    circ(c, X(22), Y(0), 11, INK, g)
    circ(c, X(22), Y(0), 11, TEAL, g, 4)
    txt(c, "empty at 84", X(22) + 20, Y(0) - 18, "s", 27, TEAL, g)
    txt(c, "from the insurer", X(22) + 8, 700, "s", 26, BLUE, f * ap(t, fr))
    g = f * ap(t, fo)
    arrow(c, X(33), 692, X(37.6), 692, BLUE, g, 5, out(P(t, fo, fo + 0.8)))
    txt(c, "for life", X(32.6), 700, "s", 26, BLUE, g, 1)
    if b > 0:  # beside it, the contract that takes too much
        f = a * ap(t, say)
        ea, ow = V("Each time"), V("the payments")
        k2 = (
            8 * io(P(t, say, say + 1.5))
            + 13 * P(t, ea, V("This account is", 1.2))
            + P(t, V("at eighty-four"), V("at eighty-four", 0.7))
            + 16 * P(t, ow, ow + 0.8)
        )
        X2, _ = lifechart(c, t, f, X_, 1078, 1804, k2, "TERMINATED")
        txt(c, "Takes the guaranteed income", X(0), 240, "s", 32, WHITE, a * ap(t, v0 + 0.8))
        txt(c, "Takes 5% more, every year", X2(0), 240, "s", 32, WHITE, a * ap(t, V("five percent more")))
        txt(c, "Benefit base", X2(8.7), yl + 16, "s", 28, PURPLE, f * P(k2, 8, 9.5))
        txt(c, "each excess cuts it", X2(8.7), yl + 50, "s", 24, RED, f * ap(t, V("the excess")))
        txt(c, "Account", X2(0.4), Y(30000), "s", 28, TEAL, f * P(k2, 3, 4))
        g = a * ap(t, V("too."))
        circ(c, X2(22), Y(0), 11, INK, g)
        circ(c, X2(22), Y(0), 11, RED, g, 4)
        txt(
            c,
            "emptied by the owner" if t > V("the owner emptied") else "empty at 84",
            X2(22) + 20,
            Y(0) - 18,
            "s",
            27,
            RED,
            g,
        )
        txt(c, "no more income", X2(30), 790, "s", 30, RED, a * ap(t, ow), 0.5)
        g = a * ap(t, V("So the guarantee"))
        s7 = lambda y: usd(sum(y["paid"][7:21]))
        txt(c, f"{s7(Y_)} by age 83, then {usd(Y_['lw'][7])} a year for life", X(0), 986, "s", 28, WHITE, g)
        txt(c, f"{s7(XY)} by age 83, then nothing", X2(0), 986, "s", 28, WHITE, g)


CF = C_["cf"]


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    X0, BW, NY = 206, 36, 45
    X = lambda i: X0 + i * BW
    q = a * ap(t, t0 + 0.2)
    ou, pr, inc, su, de, ex, few, dry, four = (
        T("Out come"),
        T("one premium"),
        T("then decades"),
        T("surrenders,"),
        T("and death"),
        T("out."),
        T("Few owners"),
        T("So when"),
        T("four in ten"),
    )
    I = lambda v: 404 - v * 150
    line(c, X0, 404, X(NY), 404, MUTED, q, 2)
    txt(c, "100%", X0 - 14, 262, "r", 23, MUTED, q, 1)
    txt(c, "0%", X0 - 14, 412, "r", 23, MUTED, q, 1)
    e = io(P(t, T("every amount"), T("in force", 0.8)))
    pf = lambda p: [(X(i / 12), I(p[i])) for i in range(0, NY * 12 + 1, 6)]
    L = pf(PIF)
    n = max(1, int(e * (len(L) - 1))) + 1
    if e > 0:
        m = L[:n] + [poly(c, L, WHITE, q, 5, e)]
        area(c, m, [(x, 404) for x, _ in m], WHITE, q * 0.12)
    txt(c, "Contracts still in force", X(5.4), 258, "s", 28, WHITE, a * ap(t, T("every amount")))
    f = a * ap(t, few)
    poly(c, pf(N_["m"]["pif"]), MUTED, f, 4, io(P(t, few, few + 1.6)), [12, 9])
    txt(c, "without the income rider: a third leave in year 11", X(0.4), 390, "r", 24, SOFT, a * ap(t, few + 0.6))
    e = a * ap(t, dry)
    xd, yd = X(263 / 12), I(PIF[263])
    line(c, xd, 236, xd, 404, SOFT, e, 2.5, [9, 8])
    txt(c, "the account runs dry, at 84", xd + 16, 258, "s", 28, TEAL, e)
    circ(c, xd, yd, 11, WHITE, e)
    txt(c, f"{PIF[263] * 100:.0f}% still in force", xd + 20, yd - 12, "b", 34, WHITE, a * ap(t, four))
    # the flows: at full size for the premium, then closer
    zo = io(P(t, inc - 0.5, inc + 0.5))
    K = math.exp(lerp(math.log(190 / 1e5), math.log(0.0208), zo))
    Z = lerp(700, 652, zo)
    T0 = 486
    f = a * ap(t, ou)
    line(c, X0, Z, X(NY), Z, MUTED, f, 2)
    txt(c, "$0", X0 - 14, Z + 8, "r", 23, MUTED, f, 1)
    for v, w in ((1e5, 1 - zo), (5e4, 1 - zo), (5000, zo), (-5000, zo), (-10000, zo)):
        if Z - v * K > T0 - 4:
            line(c, X0, Z - v * K, X(NY), Z - v * K, LINE, f * w, 1.2)
            txt(c, f"{'−' if v < 0 else ''}${abs(v):,.0f}", X0 - 14, Z - v * K + 8, "r", 23, MUTED, f * w, 1)
    hp = CF["prem"][0] * K * out(P(t, pr, pr + 0.8))
    top = max(T0, Z - hp)
    bar(c, X(0) + 3, BW - 6, Z, top, AMBER, a, 4 if top > T0 else 0.1)
    e = a * ap(t, pr + 0.4)
    if top <= T0:
        poly(
            c,
            [(X(0) - 2, T0 + 40), (X(0) + 13, T0 + 26), (X(0) + 23, T0 + 40), (X(0) + 38, T0 + 26)],
            (12, 25, 43),
            a * P(zo, 0.2, 0.6),
            7,
        )
    ly = max(T0 + 26, Z - hp + 28)
    txt(c, "$100,000", X(1) + 8, ly, "b", 32, AMBER, e)
    txt(c, "the premium, in year 1", X(1) + 18 + tw("$100,000", "b", 32), ly, "r", 26, SOFT, e)
    g = lambda s, i: out(P(t, s + i * 0.012, s + i * 0.012 + 0.5))
    lx = 492
    for key, l, col, s in (
        ("own", "Income from the account", BLUE, inc),
        ("ins", "Income from the insurer", BLUE, inc + 0.3),
        ("surr", "Surrenders", TEAL, su),
        ("death", "Death benefits", ORANGE, de),
        ("exp", "Expenses", MUTED, ex),
    ):
        e = a * ap(t, s)
        stripes(c, lx, 440, 22, 22, col, e, 8) if key == "ins" else rect(c, lx, 440, 22, 22, col, e, 5)
        txt(c, l, lx + 32, 460, "s", 25, WHITE, e)
        lx += tw(l, "s", 25) + 66
    for i in range(NY):
        y = Z + 2
        for key, col, s in (
            ("own", BLUE, inc),
            ("ins", None, inc),
            ("surr", TEAL, su),
            ("death", ORANGE, de),
            ("exp", MUTED, ex),
        ):
            v = CF[key][i] * K * g(s, i)
            if v < 1.2:
                continue
            (
                rect(c, X(i) + 3, y, BW - 6, max(0.8, v - 2), col, a, min(3, v / 3))
                if col
                else stripes(c, X(i) + 3, y, BW - 6, v - 2, BLUE, a)
            )
            y += v
    for y_ in (1, 10, 20, 30, 40):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 918, "r", 23, MUTED, f, 0.5)
    txt(c, "contract year", X(NY), 918, "r", 23, MUTED, f, 1)
    txt(
        c,
        "Projection[9], income from 70: expected amounts per year for one contract, undiscounted, without the insurer’s investment income",
        X0,
        974,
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
            ("FIA_US_S", "the model", "the model"),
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
    txt(c, "uslib/products/fixed_indexed_annuity", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(), [("The product", "deposit", "leave"), ("The model", "model", "repeat"), ("The results", "life", "cash")]
)
