"""Foreign-Currency Whole Life explainer: the product, and the FXWholeLife_JP_S model of jplib."""

import math

import skia

from videokit import *

film = Film(__file__, hold=dict(currency=0.6, designs=0.4, value=0.5, cash=1.0))
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: purple yen, teal dollars and the account held in them, amber what the owner pays and
# the target set on it, lime interest, blue the death benefit, red charges, pink the market value adjustment. The three
# paths for the yen are white, green and pink.
D = film.data
L_, S_ = D["level"], D["single"]  # model point 1, a premium a month, and model point 3, a single premium with a target
M_ = D["month"]  # one month of model point 1, in dollars and in yen
W_ = D["paths"]  # model point 3 on three paths for the yen
TTM, FEE = M_["rate"], M_["fee"]  # the market rate in yen for a dollar, and the insurer's half a yen
IN, OUT = TTM + FEE, TTM - FEE  # the rates for money coming in and going out
PAID, GOAL = D["paid_jpy"], D["target_jpy"]
FACE = 1e5
yen = lambda v: f"{'−' if v < 0 else ''}¥{abs(v):,.0f}"


def coin(c, x, y, r, f, a=1.0):
    """a coin that turns over: yen at f = 0, edge-on halfway, dollars at f = 1"""
    if a < 0.004:
        return
    col, sign = (PURPLE, "¥") if f < 0.5 else (TEAL, "$")
    c.save()
    c.translate(x, y)
    c.scale(max(0.08, abs(math.cos(math.pi * f))), 1)
    circ(c, 0, 0, r, mix(col, INK, 0.62), a)
    circ(c, 0, 0, r * 0.93, col, a, r * 0.14)
    txt(c, sign, 0, r * 0.4, "b", r * 1.12, WHITE, a, 0.5)
    c.restore()


def coins(c, x0, x1, y, gate, t, a, back=False, n=3, sp=0.24, r=25):
    """coins on their way from x0 to x1, which turn over at the gate"""
    for i in range(n):
        v = (t * sp + i / n) % 1
        x = lerp(x0, x1, v)
        f = io(P(x, gate - 44, gate + 44))
        coin(c, x, y, r, 1 - f if back else f, a * min(1, 9 * v, 9 * (1 - v)))


def person(c, x, y, s, col, a):
    """a head and shoulders, s wide, standing on y"""
    circ(c, x, y - s * 0.87, s * 0.25, col, a)
    p = skia.Path()
    p.moveTo(x - s / 2, y)
    p.cubicTo(x - s / 2, y - s * 0.74, x + s / 2, y - s * 0.74, x + s / 2, y)
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a))


def grid(c, x0, x1, Y, ticks, a, z=23):
    for v, l in ticks:
        line(c, x0, Y(v), x1, Y(v), LINE, a, 1.5)
        txt(c, l, x0 - 14, Y(v) + 8, "r", z, MUTED, a, 1)


def padlock(c, x, y, s, col, a, op):
    """a padlock whose shackle is lifted by op (1 open, 0 shut)"""
    u = s * 0.28 * op
    c.drawArc(
        skia.Rect.MakeXYWH(x - s * 0.3, y - s * 0.85 - u, s * 0.6, s * 0.9), 180, 180, False, pt(col, a, s * 0.16)
    )
    line(c, x - s * 0.3, y - s * 0.4 - u, x - s * 0.3, y - s * 0.3, col, a, s * 0.16)
    line(c, x + s * 0.3, y - s * 0.4 - u, x + s * 0.3, y - s * 0.3 - u, col, a, s * 0.16)
    rect(c, x - s / 2, y - s * 0.35, s, s * 0.8, col, a, s * 0.15)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    jp, us = T("sold in Japan", -0.2), T("but written in", -0.1)
    x, y, w, h, Z = 1235, 560, 460, 370, 420
    q = a * ap(t, 0.3, 0.8)
    lev = h * (0.06 + 0.74 * io(P(t, us + 0.6, EN["title"] + 0.3)))
    s = y + h - lev
    c.drawPath(cup(x, y, w, h), pt(INK, q * 0.6))
    for i in range(6):  # yen falling in, and turning into dollars as they cross the line
        v = (t - jp + 0.5) * 0.3 - i / 6
        if v > 0:
            yy = lerp(-60, s + 60, v % 1)
            coin(c, x + w / 2 + (-108, 76, -24, 92, -72, 20)[i], yy, 46, io(P(yy, Z - 56, Z + 56)), q)
    liquid(c, x, y, w, h, lev, t, q)
    c.drawPath(cup(x, y, w, h), pt(SOFT, q * 0.85, 5, True))
    f = a * ap(t, us)
    k = io(P(t, us, us + 0.8))
    for s_ in (1, -1):
        m = x + w / 2
        line(c, m, Z, m + s_ * 350 * k, Z, SOFT, f * 0.8, 3, [12, 12])
    txt(c, "Japanese yen", 1824, Z - 34, "s", 32, PURPLE, a * ap(t, jp), 1)
    txt(c, "US dollars", 1824, Z + 56, "s", 32, TEAL, a * ap(t, T("almost always", -0.1)), 1)
    v = ap(t, 0.3, 0.8)
    txt(c, "Japan", 104, 222 + 30 * (1 - v), "s", 46, AMBER, a * v)
    for i, l in enumerate(("Foreign-", "Currency", "Whole Life")):
        v = ap(t, 0.4 + i * 0.1, 0.8)
        txt(c, l, 96, 374 + i * 154 + 30 * (1 - v), "b", 150, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 782 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "jplib · FXWholeLife_JP_S", 104, 856 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Yen outside, dollars inside")
    pay, turn, ins, pr, ac, db, back = (
        T("The owner pays", 0.2),
        T("and the insurer", 0.1),
        T("Inside the policy", -0.1),
        T("the premium", -0.1),
        T("the account", -0.1),
        T("and the death", 0.1),
        T("And when money", -0.1),
    )
    txt(c, "Example policy: male, 40", 1824, 170, "r", 28, SOFT, a * ap(t, pay), 1)
    y = 660
    for x, s_ in ((96, pay), (1444, back)):  # the yen on both sides
        h = P(t, s_, s_ + 0.4)
        f = a * ap(t, t0 + 0.3) * lerp(0.5, 1, h)
        card(c, x, 232, 380, 710, mix(LINE, PURPLE, h), f, 20, mix(PANEL, PURPLE, 0.1 * h))
        txt(c, "In yen", x + 190, 296, "b", 40, PURPLE, f, 0.5)
    h = P(t, ins, ins + 0.5)
    f = a * ap(t, t0 + 0.4) * lerp(0.55, 1, P(t, turn, turn + 0.4))
    card(c, 560, 232, 800, 710, mix(LINE, TEAL, h), f, 20, mix(PANEL, TEAL, 0.1 * h), 2 + 2 * h)
    txt(c, "The policy: in US dollars", 960, 296, "b", 40, TEAL, f, 0.5)
    f = a * ap(t, pay)
    person(c, 286, 530, 130, SOFT, f)
    txt(c, "The owner pays", 286, 610, "s", 32, WHITE, f, 0.5)
    txt(c, yen(L_["prem"][0] * IN), 286, 694, "b", 72, PURPLE, f, 0.5)
    txt(c, "a month, for 20 years", 286, 742, "r", 28, SOFT, f, 0.5)
    # the account, with the death benefit as a line over it
    tx, tw_, ty, th = 790, 340, 430, 440
    q = a * ap(t, t0 + 0.5) * lerp(0.5, 1, P(t, ac, ac + 0.3))
    lev = th * (0.1 + 0.52 * io(P(t, turn + 0.9, EN["product"])))
    line(c, 476, y, tx, y, LINE, a * ap(t, turn), 5)
    line(c, tx + tw_, y, 1444, y, LINE, a * ap(t, back), 5)
    tank(c, tx, ty, tw_, th, lev, t, q)
    txt(c, "Account", 960, ty + th - 30, "b", 40, WHITE, a * ap(t, ac), 0.5)
    f = a * ap(t, db)
    k = io(P(t, db, db + 0.6))
    line(c, 960 - 215 * k, ty, 960 + 215 * k, ty, BLUE, f, 7)
    txt(c, "Death benefit  $100,000", 960, ty - 32, "b", 38, BLUE, f, 0.5)
    f = a * ap(t, pr)
    txt(c, "Premium", 676, y - 92, "s", 29, AMBER, f, 0.5)
    txt(c, usd(L_["prem"][0], 2), 676, y - 46, "b", 42, AMBER, f, 0.5)
    txt(c, f"at ¥{IN:.2f}", 676, y + 62, "r", 26, SOFT, f, 0.5)
    txt(c, "to the dollar", 676, y + 94, "r", 26, SOFT, f, 0.5)
    coins(c, 476, tx + 8, y, 560, t, a * ap(t, turn))
    coins(c, tx + tw_ - 8, 1444, y, 1360, t, a * ap(t, back), True)
    f = a * ap(t, back + 0.3)
    txt(c, f"at ¥{OUT:.2f}", 1245, y + 62, "r", 26, SOFT, f, 0.5)
    txt(c, "to the dollar", 1245, y + 94, "r", 26, SOFT, f, 0.5)
    f = a * ap(t, back + 0.2)
    for dx, s_ in ((-52, 104), (52, 104), (0, 130)):
        person(c, 1634 + dx * 1.35, 530, s_, SOFT if dx == 0 else DIM, f)
    txt(c, "The family receives", 1634, 610, "s", 32, WHITE, f, 0.5)
    txt(c, yen(FACE * OUT), 1634, 688, "b", 56, PURPLE, f, 0.5)
    txt(c, "when the insured dies", 1634, 742, "r", 28, SOFT, f, 0.5)


# The rates on new single-premium whole life in Japan from 16 to 31 August 2026, in yen and in US dollars. They are from the
# product specifications of jplib's whole_life (its source S12) and fx_whole_life (S4).
RATES = (2.44, 4.72)
STRONG = 120.0  # yen paid out for a dollar, in the example of a stronger yen


def s_currency(c, t, a, t0):
    T = lambda w, d=0: at("currency", w, d)
    head(c, t, a, t0, "Why dollars", "The appeal, and the price")
    on = T("The appeal", -0.1), T("The price", -0.1), T("And each", -0.1)
    X = [96 + i * 588 for i in range(3)]
    for x, s_, n, l, col in zip(
        X,
        on,
        ("Dollars earn more", "The yen can move", "Conversions cost"),
        ("the rate on a single payment", "what $100,000 is worth in yen", "there and back, at the same rate"),
        (LIME, PURPLE, RED),
    ):
        h = P(t, s_, s_ + 0.4)
        f = a * ap(t, t0 + 0.3) * lerp(0.45, 1, h)
        card(c, x, 232, 552, 710, mix(LINE, col, h), f, 20)
        txt(c, n, x + 36, 302, "b", 42, WHITE, f)
        txt(c, l, x + 36, 346, "r", 27, SOFT, f)
    # interest
    s_ = T("dollars earn", -0.1)
    line(c, X[0] + 36, 826, X[0] + 516, 826, MUTED, a * ap(t, on[0]), 2)
    for i, (v, n, col) in enumerate(zip(RATES, ("in yen", "in US dollars"), (PURPLE, TEAL))):
        e = out(P(t, s_ + (1 - i) * 0.5, s_ + (1 - i) * 0.5 + 0.8))
        x = X[0] + 76 + i * 236
        rect(c, x, 826 - v * 78 * e, 164, v * 78 * e, col, a, 6)
        f = a * P(e, 0.4, 0.9)
        txt(c, f"{v:.2f}%", x + 82, 826 - v * 78 * e - 22, "b", 52, WHITE, f, 0.5)
        txt(c, n, x + 82, 868, "s", 29, col, f, 0.5)
    txt(c, "new contracts in Japan, August 2026", X[0] + 276, 916, "r", 23, MUTED, a * ap(t, s_ + 0.6), 0.5)
    # the exchange rate
    f = a * ap(t, on[1])
    k = io(P(t, T("If the yen"), T("buy fewer yen", 0.5)))
    r = lerp(OUT, STRONG, k)
    x = X[1] + 36
    txt(c, "One dollar buys", x, 452, "r", 29, SOFT, f)
    txt(c, f"¥{r:.0f}", x + 480, 462, "b", 66, WHITE, f, 1)
    line(c, x, 498, x + 480, 498, LINE, f, 2)
    txt(c, "In dollars", x, 560, "s", 28, TEAL, f)
    txt(c, "$100,000", x + 480, 560, "b", 36, WHITE, f, 1)
    rect(c, x, 578, 480, 64, TEAL, f, 8)
    txt(c, "In yen", x, 712, "s", 28, PURPLE, f)
    txt(c, yen(round(FACE * r, -3)), x + 480, 712, "b", 36, WHITE, f, 1)
    z = 480 * r / OUT
    rect(c, x, 730, 480, 64, PURPLE, f * 0.22, 8)
    rect(c, x, 730, z, 64, PURPLE, f, 8)
    f = a * ap(t, T("buy fewer yen", 0.4))
    txt(c, f"{STRONG / OUT - 1:.0%}".replace("-", "−"), x + 466, 774, "b", 33, WHITE, f, 1)
    txt(c, "when the yen gets stronger", x + 240, 868, "s", 30, SOFT, a * ap(t, T("If the yen")), 0.5)
    # a round trip
    x, s_ = X[2] + 276, T("a round trip", -0.2)
    v0 = 1e6
    for i, (v, n, y, d) in enumerate(
        (
            (v0, "", 448, on[2]),
            (v0 / IN, f"buy at ¥{IN:.2f}", 592, on[2] + 1.0),
            (v0 / IN * OUT, f"sell at ¥{OUT:.2f}", 736, s_ + 0.3),
        )
    ):
        f = a * ap(t, d)
        coin(c, x - 170, y - 16, 34, i % 2, f)
        txt(c, usd(v, 2) if i == 1 else yen(v), x - 112, y, "b", 50, (PURPLE, TEAL, PURPLE)[i], f)
        if i:
            arrow(c, x - 170, y - 110, x - 170, y - 64, MUTED, f, 4)
            txt(c, n, x - 112, y - 74, "r", 27, SOFT, f)
    f = a * ap(t, T("loses six", -0.1))
    txt(c, f"{OUT / IN - 1:.1%}".replace("-", "−"), x, 858, "b", 76, RED, f, 0.5)
    txt(c, f"with the market rate at ¥{TTM:.2f} all along", x, 916, "r", 23, MUTED, a * ap(t, T("even if", -0.1)), 0.5)


def s_designs(c, t, a, t0):
    T = lambda w, d=0: at("designs", w, d)
    head(c, t, a, t0, "Two designs", "Pay every month, or pay once")
    w1, w2 = T("In one", -0.1), T("In the other", -0.1)
    N = 30  # years shown
    for j, (x, s_, n, l) in enumerate(
        (
            (96, w1, "Pay every month", "for a fixed death benefit"),
            (984, w2, "Pay once", "and the account is the death benefit"),
        )
    ):
        h = P(t, s_, s_ + 0.4)
        f = a * ap(t, t0 + 0.3 + j * 0.1) * lerp(0.45, 1, h)
        card(c, x, 232, 840, 710, mix(LINE, AMBER, h), f, 20)
        txt(c, n, x + 36, 298, "b", 42, WHITE, f)
        g = a * ap(t, (T("for a fixed"), T("And the death", -0.1))[j])
        txt(c, l, x + 804, 296, "r", 28, BLUE, g, 1)
        # the account and the death benefit, in dollars
        X = lambda y_: x + 44 + y_ / N * 752
        Y0, K = 586, (210 / 1e5, 210 / 4e5)[j]
        V = (L_ if j == 0 else S_)["av"]
        pp = (T("the owner pays every", 0.1), T("the owner pays once", 0.1))[j]
        q = a * ap(t, pp)
        line(c, X(0), Y0, X(N), Y0, MUTED, f, 2)
        e = io(P(t, pp + 0.3, (T("The interest rate", 0.6), T("And the death", 1.2))[j]))
        m = int(e * N * 12)
        L = [(X(i / 12), Y0 - V[max(i, 1)] * K) for i in range(0, m + 1, 3)] + [(X(m / 12), Y0 - V[max(m, 1)] * K)]
        area(c, L, [(u, Y0) for u, _ in L], TEAL, q * 0.35)
        poly(c, L, TEAL, q, 5)
        txt(c, "Account", X(N) - 14, Y0 - 20, "s", 27, TEAL, q * P(e, 0.7, 1), 1)
        paid = 20 if j == 0 else 1  # years with a payment
        for y_ in range(paid):
            g = ap(t, pp + y_ * 0.05, 0.3)
            rect(c, X(y_) + 2, Y0 + 10, 752 / N - 4, 26 * g, AMBER, a * g, 3)
        txt(c, ("for 20 years", "one payment of $100,000")[j], X(paid) + 14, Y0 + 32, "s", 26, AMBER, q)
        if j == 0:
            g = a * ap(t, T("for a fixed", -0.1))
            k = io(P(t, T("for a fixed", -0.1), T("for a fixed", 0.7)))
            line(c, X(0), Y0 - 210, X(0) + 752 * k, Y0 - 210, BLUE, g, 6)
            txt(c, "Death benefit $100,000", X(0) + 6, Y0 - 172, "s", 27, BLUE, g)
        else:
            g = a * ap(t, T("And the death", -0.1))
            poly(c, [(u, v - 7) for u, v in L], BLUE, g, 6)
            txt(c, "Death benefit", X(17.5), Y0 - 152, "s", 27, BLUE, g, 1)
        # the interest rate
        R = lambda v: 846 - (v - 3) * 48
        s1 = (T("The interest rate", -0.1), T("The rate is locked", -0.1))[j]
        g = a * ap(t, s1)
        line(c, x + 36, 656, x + 804, 656, LINE, f, 2)
        txt(c, "Interest rate", x + 36, 706, "s", 29, LIME, g)
        txt(c, ("for illustration: set every month", "locked at the start")[j], x + 804, 706, "r", 27, SOFT, g, 1)
        if j == 0:
            mk = [3.9 + 0.95 * wig(i / 360 * 1.15 + 0.06) - 1.1 * i / 360 for i in range(361)]
            e = io(P(t, s1 + 0.1, T("here, three", 0.9)))
            fl = T("but never falls", -0.1)
            b = a * ap(t, fl)
            poly(c, [(X(i / 12), R(mk[i])) for i in range(0, 361, 3)], LIME, g * 0.35, 3, e, [7, 9])
            poly(c, [(X(i / 12), R(max(3, mk[i]))) for i in range(0, 361, 3)], LIME, g, 6, e)
            line(c, X(0), R(3) + 7, X(N), R(3) + 7, WHITE, b, 4)
            txt(c, "Floor 3.00%", X(0) + 6, R(3) + 54, "b", 34, WHITE, a * ap(t, T("here, three", -0.1)))
        else:
            e = io(P(t, s1 + 0.1, T("for fifteen", 0.9)))
            poly(c, [(X(0), R(4.72)), (X(15), R(4.72))], LIME, g, 7, e)
            z = a * ap(t, T("here, at", -0.1))
            txt(c, "4.72%", X(7.5) + 36, R(4.72) + 76, "b", 54, WHITE, z, 0.5)
            padlock(c, X(7.5) - 86, R(4.72) + 60, 42, LIME, g, 1 - io(P(t, s1 + 0.3, s1 + 0.8)))
            b = a * ap(t, T("for fifteen", 0.8))
            line(c, X(15), R(5.2), X(15), 900, SOFT, b, 3, [8, 9])
            txt(c, "15 years", X(15) - 14, 900, "r", 26, SOFT, b, 1)
            txt(c, "then a new rate is set", X(15) + 20, R(4.72) + 70, "r", 27, SOFT, b)


def s_leave(c, t, a, t0):
    T = lambda w, d=0: at("leave", w, d)
    head(c, t, a, t0, "Leaving early", "What a surrender costs")
    s1, s2 = T("A surrender", -0.1), T("The single-payment", -0.1)
    for x, w, s_, n, l, col in (
        (96, 800, s1, "Surrender charge", "taken from the account, in both designs", RED),
        (928, 896, s2, "Market value adjustment", "only for the single payment", PINK),
    ):
        h = P(t, s_, s_ + 0.4)
        f = a * ap(t, t0 + 0.3) * lerp(0.45, 1, h)
        card(c, x, 232, w, 710, mix(LINE, col, h), f, 20)
        txt(c, n, x + 36, 302, "b", 42, WHITE, f)
        txt(c, l, x + 36, 346, "r", 27, SOFT, f)
    Z = 846
    f = a * ap(t, s1)
    line(c, 132, Z, 860, Z, MUTED, f, 2)
    for y_, v in enumerate(D["leave"]["scale"]):
        e = out(P(t, T("starts at", -0.1) + y_ * 0.2, T("starts at", 0.5) + y_ * 0.2))
        x = 132 + y_ * 66.2
        if v:
            rect(c, x + 5, Z - v * 5600 * e, 56, v * 5600 * e, RED, a, 5)
        else:
            check(c, x + 33, Z - 26, 16, GREEN, a * e, e, 6)
        txt(
            c,
            f"{100 * v:.1f}%" if v else "0",
            x + 33,
            Z - (v * 5600 + 14 if v else 56),
            "s",
            24,
            WHITE,
            a * P(e, 0.5, 1),
            0.5,
        )
        txt(c, str(y_ + 1) if v else "11+", x + 33, Z + 36, "r", 25, MUTED, f, 0.5)
    txt(c, "policy year", 860, Z + 72, "r", 24, MUTED, f, 1)
    # leaving after three years, by the move in interest rates
    B = D["leave"]["av"] * (1 - D["leave"]["sc"])
    Y = lambda v: 626 - (v - B) * 0.0098
    f = a * ap(t, s2 + 0.5)
    X = lambda i: 964 + i * 206
    line(c, 964, Y(B), 1788, Y(B), WHITE, f, 4)
    up, dn = T("If interest", -0.1), T("If they have", -0.1)
    for i, (k, n, s_, pay) in enumerate(
        (
            ("-2", ("rates down", "2 points"), dn, T("it pays more")),
            ("-1", ("rates down", "1 point"), dn, T("it pays more")),
            ("1", ("rates up", "1 point"), up, T("leaving pays")),
            ("2", ("rates up", "2 points"), up, T("leaving pays")),
        )
    ):
        v = D["leave"]["cv"][k]
        e = io(P(t, pay - 0.3, pay + 0.6))
        x = X(i) + 22
        y0, y1 = Y(B), Y(lerp(B, v, e))
        rect(c, x, min(y0, y1), 162, abs(y1 - y0), PINK, a * (e > 0), 5)
        line(c, 964, Y(B), 1788, Y(B), WHITE, f, 4)
        q = a * ap(t, s_ + (i % 2) * 0.15)
        wrap(c, n, x + 81, Y(B) + (42 if v > B else -56), "s", 27, WHITE, q, 0.5, 1.28)
        txt(c, usd(v), x + 81, Y(v) + (-20 if v > B else 46), "b", 38, WHITE, a * P(e, 0.5, 1), 0.5)
    txt(c, f"{usd(B)} without it", 1376, Y(B) - 26, "b", 40, WHITE, f * (1 - P(t, up - 0.4, up)), 0.5)
    txt(c, "pays less", X(2) + 184, 476, "b", 40, PINK, a * ap(t, T("leaving pays", 0.3)), 0.5)
    txt(c, "pays more", X(0) + 184, 806, "b", 40, PINK, a * ap(t, T("it pays more", 0.2)), 0.5)
    txt(
        c,
        f"$100,000 paid, left after three years: {usd(B)} before the adjustment",
        1376,
        908,
        "r",
        25,
        SOFT,
        a * ap(t, s2 + 0.7),
        0.5,
    )


# The scene on the target runs on a made-up exchange rate, so that the checks have something to follow.
_K = [(0, 159.4), (9, 163.5), (20, 151.5), (30, 158.5), (42, 168.0), (54, 155.0), (66, 143.5), (78, 139.0)]
MADE = [month_at(m, _K) + 0.9 * wig(m / 30) for m in range(73)]
WORTH = [W_["holds"]["usd"][max(m, 1)] * (MADE[m] - FEE) for m in range(73)]
HIT = next(m for m in range(12, 73) if WORTH[m] >= GOAL)


def s_target(c, t, a, t0):
    T = lambda w, d=0: at("target", w, d)
    head(c, t, a, t0, "An option", "A target in yen")
    q = a * ap(t, t0 + 0.3)
    X0, X1 = 200, 1330
    X = lambda m: X0 + m / 72 * (X1 - X0)
    Y = lambda v: 880 - (v / 1e6 - 13.5) * 126
    fy, ck, hit, sw, lk = (
        T("After the first", -0.1),
        T("the insurer keeps", -0.1),
        T("Once that reaches", -0.1),
        T("the contract switches", -0.1),
        T("and the gain", -0.1),
    )
    card(c, 96, 232, 1268, 710, LINE, q, 20)
    txt(c, "A made-up exchange rate, for illustration", 1824, 170, "r", 28, SOFT, a * ap(t, fy), 1)
    for v in (14, 15, 16, 17, 18):
        line(c, X0, Y(v * 1e6), X1, Y(v * 1e6), LINE, q, 1.5)
        txt(c, f"¥{v}M", X0 - 14, Y(v * 1e6) + 8, "r", 23, MUTED, q, 1)
    for y_ in range(7):
        txt(c, str(y_), X(12 * y_), 916, "r", 23, MUTED, q, 0.5)
    txt(c, "years", X1 - 20, 916, "r", 23, MUTED, q, 1)
    f = a * ap(t, fy)
    rect(c, X(0), 262, X(12) - X(0), 618, DIM, f * 0.28)
    wrap(c, ["first year:", "no checks"], X(6), 484, "s", 27, SOFT, f, 0.5, 1.3)
    line(c, X0, Y(PAID), X1, Y(PAID), AMBER, q, 4)
    txt(c, f"Paid {yen(PAID)}", X1, Y(PAID) + 36, "s", 28, AMBER, q, 1)
    f = a * ap(t, T("with a target", -0.1))
    k = io(P(t, T("with a target", -0.1), T("with a target", 0.8)))
    line(c, X0, Y(GOAL), X0 + (X1 - X0) * k, Y(GOAL), AMBER, f, 5, [16, 13])
    m = month_at(
        t,
        [
            (t0 + 0.9, 0),
            (fy + 0.2, 11),
            (ck, 14),
            (hit, HIT - 4),
            (hit + 0.9, HIT),
            (sw + 0.2, HIT),
            (EN["target"], 72),
        ],
    )
    k = int(m)
    V = lambda u: lerp(WORTH[int(u)], WORTH[min(72, int(u) + 1)], u - int(u))
    L = [(X(i), Y(WORTH[i])) for i in range(min(k, HIT) + 1)] + ([(X(m), Y(V(m)))] if m < HIT else [])
    poly(c, L, PURPLE, q, 7)
    if m > HIT:
        G = [(X(i), Y(WORTH[i])) for i in range(HIT, k + 1)] + [(X(m), Y(V(m)))]
        poly(c, G, MUTED, a * 0.55, 4, 1, [9, 11])
        line(c, X(HIT), Y(WORTH[HIT]), X(m), Y(WORTH[HIT]), PURPLE, a, 8)
        txt(c, "had it stayed in dollars", X1, Y(WORTH[66]) + 46, "r", 25, MUTED, a * P(m, 66, 72), 1)
    for i in range(13, min(k, HIT) + 1):  # the checks, drawn once a month
        g = a * P(m, i - 0.5, i + 0.5)
        circ(c, X(i), Y(WORTH[i]), 5.5, WHITE, g)
    u = P(t, hit + 0.9, hit + 1.7)
    circ(c, X(HIT), Y(WORTH[HIT]), 16 + 60 * out(u), AMBER, a * (1 - u) * (u > 0), 6)
    circ(c, X(HIT), Y(WORTH[HIT]), 13, AMBER, a * (u > 0))
    txt(
        c,
        "what the contract would pay out, in yen",
        X(13) + 10,
        Y(14.05e6),
        "s",
        27,
        PURPLE,
        a * ap(t, T("what the contract", -0.1)),
    )
    f = a * ap(t, lk)
    padlock(c, X(66), Y(WORTH[HIT]) - 46, 42, WHITE, f, 1 - io(P(t, lk + 0.2, lk + 0.7)))
    # what the contract is in
    f = a * ap(t, t0 + 0.5)
    h = io(P(t, sw + 0.1, sw + 0.9))
    card(c, 1396, 232, 428, 372, mix(TEAL, PURPLE, h), f, 20)
    txt(c, "The contract is in", 1610, 290, "r", 29, SOFT, f, 0.5)
    coin(c, 1610, 410, 84, 1 - h, f)
    txt(c, "US dollars" if h < 0.5 else "yen", 1610, 556, "b", 50, TEAL if h < 0.5 else PURPLE, f * abs(1 - 2 * h), 0.5)
    tg = T("with a target", -0.1)
    f = a * ap(t, t0 + 0.6) * lerp(0.45, 1, ap(t, tg))
    card(c, 1396, 636, 428, 306, mix(LINE, AMBER, ap(t, tg)), f, 20)
    txt(c, "Target", 1428, 700, "s", 34, WHITE, f)
    f = a * ap(t, T("here a hundred", -0.1))
    txt(c, f"{D['target']:.0%}", 1792, 712, "b", 72, AMBER, f, 1)
    txt(c, "of the payment", 1792, 752, "r", 26, SOFT, f, 1)
    txt(c, yen(GOAL), 1792, 822, "b", 46, WHITE, f, 1)
    txt(c, f"locked in: +{yen(GOAL - PAID)}", 1792, 896, "s", 30, GREEN, a * ap(t, lk), 1)


CSVS = ("model_point_table", "mort_table", "lapse_table", "charge_table", "fx_path_table")
POLICIES = (
    "premiums for 20 years",
    "a lower premium, less back on leaving",
    "one payment, with a target in yen",
    "the same, cashed in at the target",
    "premiums for life, interest at 3.5%",
    "unpaid premiums become a loan",
    "a yen that gets stronger",
    "no yen: dollars in, dollars out",
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "FXWholeLife_JP_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("FXWholeLife_JP_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.09, da + 0.55 + i * 0.09))
        y = 331 + i * 102
        card(c, 96, y, 390, 70, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 44, "m", 24, SOFT, f)
        pipe(
            c,
            [(488, y + 35), (566, y + 35), (640, 570)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 640, 470, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 775, 554, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 775, 608, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(910, 570), (1010, 570)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1010, 470, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1155, 554, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1155, 608, "m", 27, TEAL, f * h, 0.5)
    for i, l in enumerate(POLICIES):
        s = ap(t, pj + 0.5 + i * 0.13)
        f = a * s
        y = 226 + i * 90
        pipe(c, [(1300, 570), (1346, 570), (1346, y + 39), (1392, y + 39)], t + i * 0.2, TEAL, f, 2, 0.6, 5)
        card(c, 1392, y, 432, 78, TEAL, f, 12)
        txt(c, f"Projection[{i + 1}]", 1414, y + 29, "M", 23, WHITE, f)
        txt(c, l, 1414, y + 55, "r", 22, SOFT, f)
        N = 40
        k = P(t, mo, mo + 2.2) * N
        for j in range(N):
            rect(c, 1414 + j * 9.75, y + 64, 6.6, 6, mix(LINE, TEAL, clamp(k - j)), f, 2)


CHARGES = M_["init"] + M_["maint"] + M_["coi"]
STEP = [  # name, cell, note, value, colour, and the words that bring it up
    ("Premium", "prem_due_pp(60)", "one of 240 payments", M_["prem"], AMBER, "The premium comes", 0),
    ("Premium charge", "charge_init(60)", "13% of the premium", -M_["init"], RED, "Three charges", 0),
    ("Maintenance charge", "charge_maint(60)", "a month at 0.50% a year", -M_["maint"], RED, "Three charges", 0.35),
    ("Cost of insurance", "charge_coi(60)", f"on {usd(M_['at_risk'])} at risk", -M_["coi"], RED, "Three charges", 0.7),
    ("Interest", "credit_rate_mth(60)", "a month at 3.00% a year", M_["int"], LIME, "and interest", 0),
    ("Closing balance", "av_pp(61)", "opens the next month", M_["close"], TEAL, "That gives", 0.3),
    (
        "What a surrender pays",
        "cv_pp(61)",
        f"after a {M_['sc']:.1%} surrender charge",
        M_["cv"],
        WHITE,
        "and what a",
        0.1,
    ),
    (
        "Policies still in force",
        "pols_if(61)",
        f"after deaths {M_['q']:.3%}, surrenders {M_['w']:.2%}",
        f"{M_['pif1']:.2%}",
        BLUE,
        "Last come",
        0,
    ),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    f = a * ap(t, T("Take the"))
    txt(c, "Projection[1], t = 60", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "First month of year 6, in US dollars", 1824, 138, "r", 27, SOFT, f, 1)
    on = [T(s[5], s[6] - 0.1) for s in STEP]
    for i, (n, fn, l, v, col, _, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 7 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.4, 1, h)
        y = 228 + i * 90
        card(c, 96, y, 1010, 79, mix(LINE, col, h), f, 13, mix(PANEL, col, 0.2 * act))
        circ(c, 138, y + 40, 19, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 138, y + 48, "s", 24, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 178, y + 35, "s", 29, WHITE, f)
        txt(c, fn, 178, y + 64, "m", 21, mix(SOFT, col, 0.5), f)
        txt(c, l, 178 + tw(fn, "m", 21) + 18, y + 64, "r", 21, SOFT, f)
        s = v if isinstance(v, str) else ("+" if i == 4 else "−" if v < 0 else "") + f"{abs(v):,.2f}"
        txt(c, s, 1080, y + 54, "b", 40, col, f * h, 1)
    # the same month as a chart that starts at $10,750, so that the steps can be seen
    B0, Z, K = 10750, 790, 0.84
    Y = lambda v: Z - (v - B0) * K
    X = lambda i: 1154 + i * 110
    w = 108
    q = a * ap(t, t0 + 0.3)
    card(c, 1142, 228, 682, 619, LINE, q, 18)
    txt(c, "The account", 1172, 282, "b", 34, TEAL, q)
    line(c, X(0) + 4, Z, X(5) + w - 4, Z, MUTED, q, 2)
    o, pr, cl = M_["open"], M_["open"] + M_["prem"], M_["close"]
    lo = pr - CHARGES
    e = [ap(t, T("Take the"))] + [io(P(t, on[i], on[j] + 0.6)) for i, j in ((0, 0), (1, 3), (4, 4), (5, 5), (6, 6))]
    bars = (
        ("opening", B0, o, TEAL, usd(o)),
        ("premium", o, pr, AMBER, f"+{M_['prem']:,.0f}"),
        ("charges", pr, lo, RED, f"−{CHARGES:,.0f}"),
        ("interest", lo, cl, LIME, f"+{M_['int']:,.0f}"),
        ("closing", B0, cl, TEAL, usd(cl)),
        ("surrender", B0, M_["cv"], WHITE, usd(M_["cv"])),
    )
    for i, (n, v0, v1, col, s) in enumerate(bars):
        v = lerp(v0, v1, e[i])
        rect(c, X(i) + 6, min(Y(v0), Y(v)), w - 12, abs(Y(v) - Y(v0)), col, a * (e[i] > 0), 4)
        g = a * P(e[i], 0.5, 1)
        txt(c, n, X(i) + w / 2, Z + 36, "s", 23, mix(MUTED, col, 0.8), q * lerp(0.5, 1, P(e[i], 0, 0.3)), 0.5)
        if i == 5:  # what the surrender charge takes, on top of what is paid
            hatch(c, X(5) + 6, Y(cl), w - 12, Y(v1) - Y(cl), RED, g)
            txt(c, f"−{cl - v1:,.0f}", X(i) + w / 2, (Y(cl) + Y(v1)) / 2 + 2, "b", 29, WHITE, g, 0.5)
            txt(c, "charge", X(i) + w / 2, (Y(cl) + Y(v1)) / 2 + 32, "r", 22, WHITE, g, 0.5)
            txt(c, s, X(i) + w / 2, Y(v1) + 34, "b", 25, INK, g, 0.5)
            continue
        txt(c, s, X(i) + w / 2, Y(max(v0, v1)) - 14, "b", 28, WHITE, g, 0.5)
        if 0 < i < 5:
            line(
                c, X(i - 1) + w - 4, Y(v0 if i < 4 else cl), X(i) + 4, Y(v0 if i < 4 else cl), SOFT, g * 0.7, 2, [5, 6]
            )
    txt(c, "bars start at $10,750", 1794, 282, "r", 23, MUTED, q, 1)
    # the exits
    for i, (p, s_, v, col) in enumerate(
        (("first deaths", "Deaths", f"{M_['q']:.3%}", BLUE), ("then surrenders", "Surrenders", f"{M_['w']:.2%}", TEAL))
    ):
        f = a * ap(t, t0 + 0.5) * lerp(0.4, 1, ap(t, T(p, -0.1)))
        x = 1142 + i * 347
        card(c, x, 858, 335, 79, mix(LINE, col, ap(t, T(p, -0.1))), f, 13)
        txt(c, s_, x + 24, 907, "s", 28, WHITE, f)
        txt(c, v, x + 311, 909, "b", 34, col, a * ap(t, T(p, -0.1)), 1)


def s_yen(c, t, a, t0):
    T = lambda w, d=0: at("yen", w, d)
    head(c, t, a, t0, "The model", "Three exchange rates")
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[1], t = 60", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "The same month, for one policy sold", 1824, 138, "r", 27, SOFT, f, 1)
    p, b, x_, g_ = (
        T("Premiums convert", -0.1),
        T("Benefits, at", -0.1),
        T("And the insurer's", -0.1),
        T("The gaps", -0.1),
    )
    lanes = (  # top to bottom by rate
        ("Premiums", 0, IN, "premiums_jpy(60)", AMBER, p, T("half a yen above", -0.1)),
        ("Expenses", 2, TTM, "expenses_jpy(60)", SOFT, x_, T("at the market rate", -0.1)),
        ("Benefits", 1, OUT, "benefits_jpy(60)", BLUE, b, T("half a yen below", -0.1)),
    )
    GX = 690
    Y = lambda i: 340 + i * 236
    three = T("and it uses", 0.2)
    for i, (n, k, r, fn, col, s_, rt) in enumerate(lanes):
        y = Y(i)
        h = P(t, s_, s_ + 0.4)
        f = a * ap(t, t0 + 0.3 + i * 0.1) * lerp(0.5, 1, h)
        line(c, 400, y, 980, y, LINE, f, 5)
        card(c, 96, y - 74, 304, 148, mix(LINE, col, h), f, 16)
        txt(c, n, 126, y - 18, "s", 32, col, f)
        txt(c, usd(M_["usd"][k], 2), 126, y + 42, "b", 46, WHITE, f)
        card(c, 980, y - 74, 304, 148, mix(LINE, PURPLE, h), f, 16)
        txt(c, yen(M_["jpy"][k]), 1254, y + 8, "b", 50, PURPLE, a * ap(t, rt + 0.5), 1)
        txt(c, fn, 1254, y + 50, "m", 20, mix(SOFT, PURPLE, 0.4), f, 1)
        coins(c, 400, 980, y, GX, t + i * 0.65, a * ap(t, s_ + 0.2), True, sp=0.2)
        g = a * ap(t, three + i * 0.15)
        hot = P(t, rt, rt + 0.3)
        s = f"¥{r:.2f}"
        w = tw(s, "b", 40) + 52
        rect(c, GX - w / 2, y - 102, w, 62, mix(INK, col, 0.22 * hot), g, 31)
        rect(c, GX - w / 2, y - 102, w, 62, mix(DIM, col, hot), g, 31, 3)
        txt(c, s, GX, y - 57, "b", 40, WHITE, g, 0.5)
    txt(c, "market rate", GX + 114, Y(1) - 62, "r", 27, SOFT, a * ap(t, lanes[1][6]))
    for i, (s_, l) in enumerate(((lanes[0][6], "+ ¥0.50"), (lanes[2][6], "− ¥0.50"))):
        f = a * ap(t, s_ + 0.1)
        y0, y1 = Y(i) + 36, Y(i + 1) - 112
        line(c, GX, y0, GX, y1, RED, f, 4)
        for yy, d in ((y0, 1), (y1, -1)):
            line(c, GX - 10, yy + 11 * d, GX, yy, RED, f, 4)
            line(c, GX + 10, yy + 11 * d, GX, yy, RED, f, 4)
        txt(c, l, GX + 24, (y0 + y1) / 2 + 10, "b", 30, RED, f)
    # what the gaps add up to
    f = a * ap(t, t0 + 0.6) * lerp(0.45, 1, ap(t, g_))
    x = 1330
    card(c, x, 266, 494, 620, mix(LINE, RED, ap(t, g_)), f, 20)
    txt(c, "The insurer’s fee", x + 34, 328, "b", 40, WHITE, f)
    txt(c, "fx_spread_jpy(60)", x + 34, 366, "m", 21, mix(SOFT, RED, 0.5), f)
    for i, (n, v, col) in enumerate((("Premiums", M_["usd"][0], AMBER), ("Benefits", M_["usd"][1], BLUE))):
        f = a * ap(t, g_ + 0.2 + i * 0.4)
        y = 436 + i * 106
        txt(c, n, x + 34, y, "s", 29, col, f)
        txt(c, f"{usd(v, 2)} × ¥0.50", x + 34, y + 38, "r", 26, SOFT, f)
        txt(c, yen(v * FEE), x + 460, y + 24, "b", 42, WHITE, f, 1)
    f = a * ap(t, T("the insurer's fee", -0.1))
    line(c, x + 34, 616, x + 460, 616, LINE, f, 2)
    txt(c, "This month", x + 34, 676, "s", 30, WHITE, f)
    txt(c, yen(M_["earned"]), x + 460, 684, "b", 58, RED, f, 1)
    f = a * ap(t, T("for the exchange", -0.1))
    line(c, x + 34, 734, x + 460, 734, LINE, f, 2)
    txt(c, "All 840 months", x + 34, 794, "s", 30, WHITE, f)
    txt(c, yen(M_["earned_all"]), x + 460, 798, "b", 44, RED, f, 1)
    txt(c, "for one policy sold", x + 460, 844, "r", 24, MUTED, f, 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    M0, N = M_["t"], L_["n"]
    s0, s1 = T("and so on", 0.1), T("one hundred", 0.5)
    s = M0 + (N - 8 - M0) * io(P(t, s0, s1)) ** 1.7
    RH, Y = 78, 308
    last = min(N - 1, int(s) + 7) if t > s0 else M0 + int(P(t, T("opens the next", -0.3), s0) * 7)
    cols = [
        ("t", 172, WHITE),
        ("age", 248, SOFT),
        ("opening", 428, SOFT),
        ("premium", 562, AMBER),
        ("charges", 694, RED),
        ("interest", 830, LIME),
        ("closing", 1016, TEAL),
        ("surrender", 1214, WHITE),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(M0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.4) if i == M0 else ap(t, T("opens the next", -0.3) + min(i - M0 - 1, 6) * 0.28))
        if i % 2:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        ch_ = L_["charge_init"][i] + L_["charge_maint"][i] + L_["charge_coi"][i]
        for (n, x, col), v in zip(
            cols,
            (
                f"{i}",
                str(L_["age0"] + i // 12),
                f"{L_['av'][i]:,.2f}",
                f"{L_['prem'][i]:,.2f}",
                f"{ch_:,.2f}",
                f"{L_['int'][i]:,.2f}",
                f"{L_['av'][i + 1]:,.2f}",
                f"{L_['cv'][i + 1]:,.2f}",
            ),
        ):
            txt(
                c,
                v,
                x,
                y + 4,
                "M" if n == "closing" else "m",
                24,
                col,
                vis * (0.4 if n == "premium" and not L_["prem"][i] else 1),
                1,
            )
    for i in range(M0, M0 + 2):  # the closing balance of a month opens the next
        e = P(t, T("opens the next", -0.2 + (i - M0) * 0.5), T("opens the next", 0.4 + (i - M0) * 0.5)) * (
            1 - P(t, s0, s0 + 0.3)
        )
        y = Y + (i - s) * RH + 52
        poly(
            c,
            [(1024, y - 4), (1034, y - 4), (1034, y + 25), (444, y + 25), (444, y + RH - 4), (434, y + RH - 4)],
            TEAL,
            a * 0.9,
            3,
            e,
        )
    c.restore()
    X = lambda i: 1400 + i / (N - 1) * 424
    F_ = lambda v: 850 - v / 130000 * 400
    e = a * ap(t, s0 - 0.6)
    txt(c, f"{last + 1}", 1824, 330, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e, 1)
    line(c, 1400, 850, 1824, 850, MUTED, e, 2)
    grid(c, 1400, 1824, F_, [(v, f"${v // 1000}k") for v in (50000, 100000)], e, 22)
    for g in range(40, 110, 20):
        txt(c, str(g), X((g - L_["age0"]) * 12), 884, "r", 23, MUTED, e, 0.5)
    L = [(X(i), F_(L_["av"][i])) for i in list(range(0, last, 12)) + [last]]
    area(c, L, [(x, 850) for x, _ in L], TEAL, e * 0.22)
    poly(c, L, TEAL, e, 5)
    circ(c, *L[-1], 9, TEAL, e)
    txt(c, "Account", 1400, 430, "s", 27, TEAL, e)
    txt(c, "age", 1824, 918, "r", 23, MUTED, e, 1)
    f = e * P(last, 240, 300)
    line(c, X(240), 850, X(240), F_(L_["av"][240]), AMBER, f, 3, [5, 8])
    txt(c, "premiums end at 60", X(240) + 14, 836, "s", 24, AMBER, f)


def s_value(c, t, a, t0):
    T = lambda w, d=0: at("value", w, d)
    head(c, t, a, t0, "The results", "Fifty years, in dollars")
    txt(c, "Monthly premiums: male, 40, $100,000", 1824, 170, "r", 28, SOFT, a * ap(t, t0 + 0.5), 1)
    q = a * ap(t, t0 + 0.2)
    X0, X1, Z = 210, 1300, 880
    X = lambda m: X0 + m / 600 * (X1 - X0)
    Y = lambda v: Z - v / 1e5 * 600
    tw20, go, dt, fee, fit = (
        T("After twenty", -0.1),
        T("Then it keeps", -0.1),
        T("The dots", -0.1),
        T("so lifelib", -0.1),
        T("The fit is", -0.1),
    )
    grid(c, X0, X1, Y, [(v, f"${v // 1000}k" if v else "$0") for v in (0, 25000, 50000, 75000, 100000)], q)
    for g in range(0, 51, 10):
        txt(c, str(g), X(12 * g), 918, "r", 24, MUTED, q, 0.5)
    txt(c, "years since the start", X1, 952, "r", 23, MUTED, q, 1)
    m = month_at(t, [(t0 + 0.6, 0), (tw20 + 0.9, 240), (go, 240), (dt - 0.2, 600)])
    k = int(m)
    paid = lambda i: L_["prem"][0] * min(i, 240)
    poly(
        c,
        [(X(0), Y(0)), (X(min(m, 240)), Y(paid(min(m, 240))))] + ([(X(m), Y(paid(240)))] if m > 240 else []),
        AMBER,
        q,
        6,
    )
    L = [(X(i), Y(L_["cv"][i])) for i in list(range(0, k, 6)) + [k]]
    area(c, L, [(x, Z) for x, _ in L], TEAL, q * 0.16)
    poly(c, L, TEAL, q, 7)
    txt(c, "What was paid in", X(252) + 10, Y(paid(240)) + 44, "s", 29, AMBER, a * ap(t, go))
    txt(c, "What a surrender pays", X(206), Y(68500), "s", 29, TEAL, a * ap(t, tw20 - 0.5), 1)
    f = a * ap(t, tw20 + 0.8)
    circ(c, X(240), Y(L_["cv"][240]), 20, WHITE, f * (1 - P(t, dt, dt + 0.4)), 4)
    for i, (y_, v) in enumerate(D["published"].items()):
        s = dt + 0.1 + i * 0.12
        e = ap(t, s, 0.35)
        mm = 12 * int(y_)
        circ(c, X(mm), Y(v), 13 * (1.5 - 0.5 * e), INK, a * e)
        circ(c, X(mm), Y(v), 10 * (1.5 - 0.5 * e), WHITE, a * e)
        g = a * ap(t, fit + i * 0.07)
        d = L_["cv"][mm] / v - 1
        l = "0.0%" if abs(d) < 5e-4 else f"{d:+.1%}".replace("-", "−")
        txt(
            c,
            l,
            X(mm) + (20 if mm < 240 else -18),
            Y(v) + (28 if mm < 240 else -20),
            "s",
            25,
            WHITE,
            g,
            0 if mm < 240 else 1,
        )
    f = a * ap(t, dt)
    circ(c, X(300) + 12, 752, 11, WHITE, f)
    txt(c, "one insurer’s published values", X(300) + 38, 761, "s", 27, WHITE, f)
    f = a * ap(t, fit)
    txt(c, "%", X(300) + 12, 805, "s", 27, WHITE, f, 0.5)
    txt(c, "how far the model is from them", X(300) + 38, 805, "r", 27, SOFT, f)
    # twenty years
    x = 1352
    f = a * ap(t, tw20 + 0.6)
    card(c, x, 232, 472, 250, LINE, f, 20)
    txt(c, "After 20 years", x + 34, 290, "b", 38, WHITE, f)
    for i, (n, v, col) in enumerate((("paid in", paid(240), AMBER), ("surrender pays", L_["cv"][240], TEAL))):
        txt(c, n, x + 34, 362 + i * 68, "r", 30, SOFT, f)
        txt(c, usd(v), x + 438, 364 + i * 68, "b", 46, col, f, 1)
    f = a * ap(t, T("Insurers rarely", -0.1))
    card(c, x, 510, 472, 432, RED, f, 20)
    txt(c, "The charges", x + 34, 568, "b", 38, WHITE, f)
    txt(c, "worked out from the dots", x + 34, 606, "r", 27, SOFT, a * ap(t, fee))
    ch_ = D["charges"]
    for i, (v, l) in enumerate(
        (
            (f"{ch_['prem_charge_early']:.0%}", "of premiums, for 2 years"),
            (f"{ch_['prem_charge_late']:.0%}", "of premiums after that"),
            (f"{ch_['maint_rate']:.1%}", "of the account a year"),
        )
    ):
        g = a * ap(t, fee + 0.1 + i * 0.3)
        y = 690 + i * 70
        txt(c, v, x + 142, y, "b", 46, RED, g, 1)
        txt(c, l, x + 162, y - 3, "r", 25, SOFT, g)
    txt(c, "and the cost of insurance", x + 34, 898, "r", 27, SOFT, a * ap(t, fee + 1.0))


NM = 96
ROADS = (  # path, colour, its words in the line, and what the card says
    ("holds", WHITE, "If the exchange", "after four years", "The rate holds"),
    ("weaker", GREEN, "If the yen", "after three years", "The yen gets weaker"),
    ("stronger", PINK, "If it gets", "after more than", "The yen gets stronger"),
)


def span(m):
    y, r = divmod(m, 12)
    return f"{y} years" + (f", {r} months" if r else "")


def s_paths(c, t, a, t0):
    T = lambda w, d=0: at("paths", w, d)
    head(c, t, a, t0, "The results", "One contract, three paths for the yen")
    q = a * ap(t, t0 + 0.2)
    X0, X1 = 210, 1290
    X = lambda m: X0 + m / NM * (X1 - X0)
    R = lambda v: 470 - (v - 125) / 65 * 200
    Y = lambda v: 880 - (v / 1e6 - 14) * 80
    txt(c, "Yen for one dollar", X0, 246, "s", 28, WHITE, q)
    grid(c, X0, X1, R, [(v, f"¥{v}") for v in (130, 160, 190)], q)
    txt(c, "What a surrender would pay, in yen", X0, 538, "s", 28, WHITE, q)
    grid(c, X0, X1, Y, [(v * 1e6, f"¥{v}M") for v in (14, 15, 16, 17, 18)], q)
    for g in range(0, 9):
        txt(c, str(g), X(12 * g), 918, "r", 24, MUTED, q, 0.5)
    txt(c, "years since the start", X1, 952, "r", 23, MUTED, q, 1)
    f = a * ap(t, T("with a target", -0.1))
    line(
        c,
        X0,
        Y(GOAL),
        X0 + (X1 - X0) * io(P(t, T("with a target", -0.1), T("with a target", 0.7))),
        Y(GOAL),
        AMBER,
        f,
        5,
        [16, 13],
    )
    txt(c, f"target {yen(GOAL)}", X(86), Y(GOAL) - 16, "s", 27, AMBER, f, 1)
    three = T("and three paths", 0.1)
    dl = T("In dollars", -0.1)
    for i, (k, col, w0, w1, n) in reversed(list(enumerate(ROADS))):
        W0 = W_[k]
        s_, e_ = T(w0, -0.1), T(w1, 0.3)
        r = [(X(m), R(W0["rate"][min(NM - 1, max(0, m - d))])) for m in range(NM + 1) for d in (1, 0)]
        poly(
            c,
            r,
            col,
            a * ap(t, three + i * 0.3) * lerp(0.55, 1, P(t, s_, s_ + 0.3)),
            5,
            io(P(t, three + i * 0.3, three + i * 0.3 + 1.1)),
        )
        hit = W0["hit"]
        e = io(P(t, s_, e_))
        p = [(X(m), Y(W0["jpy"][m])) for m in range(1, hit + 1)]
        poly(c, p, col, a, 6, e)
        g = a * ap(t, e_ - 0.15, 0.3)
        line(c, X(hit), Y(W0["jpy"][hit]), X(hit), 880, col, g, 3, [5, 9])
        circ(c, X(hit), Y(W0["jpy"][hit]), 15, INK, g)
        circ(c, X(hit), Y(W0["jpy"][hit]), 12, col, g)
        y = 232 + i * 136
        f = a * ap(t, t0 + 0.4 + i * 0.1) * lerp(0.4, 1, P(t, s_, s_ + 0.3))
        card(c, 1340, y, 484, 122, mix(LINE, col, P(t, s_, s_ + 0.4)), f, 16)
        txt(c, n, 1370, y + 46, "r", 28, SOFT, f)
        txt(c, span(hit), 1370, y + 96, "b", 42, col, a * ap(t, e_ - 0.2))
    # the same contract in dollars
    f = a * ap(t, t0 + 0.7) * lerp(0.4, 1, P(t, dl, dl + 0.3))
    card(c, 1340, 640, 484, 302, mix(LINE, TEAL, P(t, dl, dl + 0.4)), f, 16)
    txt(c, "In dollars: all the same", 1370, 690, "s", 30, TEAL, f)
    U = W_["holds"]["usd"]
    x = lambda m: 1382 + m / NM * 400
    v = lambda u: 900 - (u - 80000) / 60000 * 176
    line(c, x(0), 912, x(NM), 912, MUTED, f, 2)
    e = io(P(t, dl, dl + 1.1))
    poly(c, [(x(m), v(U[m])) for m in range(1, NM + 1)], TEAL, a, 7, e)
    for k, col, *_ in ROADS:
        m = W_[k]["hit"]
        circ(c, x(m), v(U[m]), 12, col, a * ap(t, T("nothing is", 0.1) + m / 300))
    txt(
        c,
        "The stronger yen is the path that comes with jplib. The weaker one is its mirror image, added for this video.",
        X0,
        985,
        "r",
        22,
        MUTED,
        q,
    )


OUTS = (
    (("claims_death",), BLUE, "Death benefits"),
    (("claims_lapse",), TEAL, "Surrenders"),
    (("conversions",), PURPLE, "Switched to yen"),
    (("commissions", "expenses", "claim_expenses"), DIM, "Commission, expenses"),
)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    lv, out1 = T("With monthly", -0.1), T("and goes out", -0.1)
    sg, lea, six, tg, rest = (
        T("With a single", -0.1),
        T("and soon leaves", -0.1),
        T("Six in ten", -0.1),
        T("Then the target", -0.1),
        T("and the rest", -0.1),
    )
    leg = [("Premiums", AMBER)] + [(n, col) for _, col, n in OUTS]
    for row, y in ((leg[:3], 112), (leg[3:], 160)):
        x = 1824
        for n, col in reversed(row):
            x -= tw(n, "s", 26)
            txt(c, n, x, y, "s", 26, WHITE, a * ap(t, t0 + 0.5))
            rect(c, x - 34, y - 20, 22, 22, col, a * ap(t, t0 + 0.5), 5)
            x -= 72
    for j, (S, x0, ny, s_, n, l, K, ticks) in enumerate(
        (
            (L_, 96, 70, lv, "A premium every month", "70 years", 0.06, (2000, 0, -2000)),
            (S_, 976, 5, sg, "A single payment, with a target", "5 years", 0.0019, (100000, 50000, 0, -50000)),
        )
    ):
        h = P(t, s_, s_ + 0.4)
        f = a * ap(t, t0 + 0.3 + j * 0.1) * lerp(0.45, 1, h)
        card(c, x0, 232, 848, 710, mix(LINE, SOFT, h * 0.6), f, 20)
        txt(c, n, x0 + 36, 292, "b", 38, WHITE, f)
        txt(c, l, x0 + 812, 292, "r", 30, SOFT, f, 1)
        XA, XB = x0 + 122, x0 + 812
        X = lambda y_: XA + y_ / ny * (XB - XA)
        # in force
        I = lambda v: 452 - v * 110
        fi = (s_ + 0.3, (out1 + 2.2, tg)[j])
        txt(c, "in force", XA - 16, 412, "r", 23, MUTED, f, 1)
        line(c, XA, 452, XB, 452, MUTED, f, 2)
        mm = min(ny * 12, S["n"]) if j == 0 else 52
        e = io(P(t, *fi))
        L = [(X(m / 12), I(S["pif"][m])) for m in range(0, mm + 1)]
        u = int(e * mm)
        if e > 0:
            V = L[: u + 1] + [
                (lerp(L[u][0], L[min(u + 1, mm)][0], e * mm - u), lerp(L[u][1], L[min(u + 1, mm)][1], e * mm - u))
            ]
            area(c, V, [(xx, 452) for xx, _ in V], WHITE, a * 0.16)
            poly(c, V, WHITE, a, 5)
        # cash flows by policy year
        Z = (690, 704)[j]
        for v in ticks:
            line(c, XA, Z - v * K, XB, Z - v * K, LINE if v else MUTED, f, 1.5 if v else 2)
            lab = usd(v) if j == 0 or v == 0 else f"{'−' if v < 0 else ''}${abs(v) // 1000}k"
            txt(c, lab, XA - 16, Z - v * K + 8, "r", 23, MUTED, f, 1)
        w = (XB - XA) / ny
        gp = 1.2 if j == 0 else 16
        for y_ in range(ny):
            b = s_ + 0.4 + (y_ * 0.055 if j == 0 else 0)
            v = S["cf"]["premiums"][y_] * K * out(P(t, b, b + 0.5))
            rect(c, X(y_) + gp, Z - v, w - 2 * gp, v, AMBER, a, 1.5 if j == 0 else 5)
            b = out1 + y_ * 0.03 if j == 0 else (lea + y_ * 0.25 if y_ < 4 else rest)
            g = out(P(t, b, b + 0.5))
            yy = Z
            for ks, col, _ in OUTS:
                v = sum(S["cf"][k][y_] for k in ks) * K * g
                rect(c, X(y_) + gp, yy, w - 2 * gp, v, col, a, 1)
                yy += v
        for y_ in range(0, 71, 10) if j == 0 else range(6):
            txt(c, str(y_), X(y_), 912, "r", 23, MUTED, f, 0.5)
    X = lambda y_: 1098 + y_ / 5 * 690
    txt(c, "$100,000 in", X(1) + 6, 704 - 158, "s", 30, AMBER, a * ap(t, sg + 0.9))
    f = a * ap(t, six)
    left, yb = D["six_in_ten"], 804
    line(c, X(0) + 16, yb, X(4) - 16, yb, WHITE, f, 3)
    line(c, X(0) + 16, yb, X(0) + 16, yb - 10, WHITE, f, 3)
    line(c, X(4) - 16, yb, X(4) - 16, yb - 10, WHITE, f, 3)
    txt(c, f"{left:.0%} surrendered", X(2), yb + 42, "b", 36, WHITE, f, 0.5)
    txt(c, "Japan’s regulator: about 60%", X(2), yb + 74, "r", 24, SOFT, a * ap(t, T("in line with", -0.1)), 0.5)
    f = a * ap(t, rest)
    txt(c, f"{D['converted']:.0%}", X(4.5), yb + 34, "b", 36, PURPLE, f, 0.5)
    txt(c, "switched", X(4.5), yb + 66, "r", 25, PURPLE, f, 0.5)
    txt(
        c,
        "Projection[1] and Projection[3]: expected amounts for one policy sold, by policy year, undiscounted",
        96,
        985,
        "r",
        22,
        MUTED,
        a * ap(t, t0 + 0.6),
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
            ("FXWholeLife_JP_S", "the model", "the model"),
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
    txt(c, "jplib/products/fx_whole_life", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "target"), ("The model", "model", "repeat"), ("The results", "value", "cash")],
)
