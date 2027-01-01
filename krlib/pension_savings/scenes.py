"""Pension Savings explainer: the product, and the Pension_KR_S model of krlib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber what he pays in, lime the account and its interest, teal the income, pink
# cancellations and what they pay, blue life and death: who is alive, and what a family gets. Purple is tax, red charges
# and expenses, white the contracts in force.
D = film.data
S = D["1"]  # the contract of the video, one value per month
RUN = D["runs"]  # its income, and that of the same contract with one thing changed
T0, N, INC, PREM, AGE0 = S["T"], S["n"], S["inc"], S["prem"], S["age0"]  # the income starts in month 300, at 65
NP, GAP_Y, G = int(S["term"]), int(S["gap"]), int(S["guar"])  # 20 years of premiums, 5 without, 10 guaranteed
FUND, PAID = D["made"]["fund"], D["made"]["paid"]
CREDIT = 12 * S["credit"][0]  # the tax credit of a year
won = lambda v, d=0: f"{'−' if v < 0 else ''}₩{abs(v):,.{d}f}"


# ---------- shapes ----------
def cross(c, x, y, s, col, a=1.0, w=4):
    line(c, x - s, y - s, x + s, y + s, col, a, w)
    line(c, x - s, y + s, x + s, y - s, col, a, w)


def curve(p0, p1, p2, v):
    """the point at v, from 0 to 1, on a curve from p0 to p2 pulled towards p1"""
    return [(1 - v) ** 2 * i + 2 * v * (1 - v) * j + v * v * k for i, j, k in zip(p0, p1, p2)]


def fly(c, p0, p1, p2, v, r, col, a):
    """a dot on its way from p0 to p2"""
    if 0 < v < 1:
        circ(c, *curve(p0, p1, p2, v), r, col, a * min(1, 8 * v, 8 * (1 - v)))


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


def family(c, x, y, h, col, a):
    """a grown-up and a child, (x, y) = between them, h = height"""
    person(c, x - h * 0.2, y, h, col, a)
    person(c, x + h * 0.27, y, h * 0.66, col, a)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "South Korea", 104, 236 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Pension", "Savings")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 412 + i * 180 + 30 * (1 - v), "b", 176, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 728 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "krlib · Pension_KR_S", 104, 806 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # twenty years of premiums, the account that they build, and an income that goes on: one bar a year
    Y, k, pw = 790, 190 / INC, 14.7
    X = lambda i: 1040 + i * pw
    s0, s1 = T("turns monthly"), T("into an income")
    grow = io(P(t, s0, s1 + 0.3)) * 25
    top = lambda y: Y - S["av"][min(T0, int(y * 12))] / FUND * 500
    hill = [(X(y / 4), top(y / 4)) for y in range(int(grow * 4) + 1)]
    paid = 1 - 0.45 * P(t, s1 + 0.6, s1 + 2.2)  # the account gives way to the income
    area(c, hill, [(x, Y) for x, _ in hill], LIME, a * 0.24 * paid)
    for i in range(NP):
        h = PREM * k * out(clamp(grow - i))
        rect(c, X(i) + 1.5, Y - h, pw - 3, h, AMBER, a, 3)
    poly(c, hill, INK, a * paid, 12)
    poly(c, hill, LIME, a * paid, 5)
    line(c, 1020, Y, 1850, Y, MUTED, a * ap(t, 0.5), 3)
    for j in range(29):
        x = X(NP + GAP_Y + j) + 1.5
        land = s1 + 0.55 + j * 0.05
        h = INC * k * out(P(t, land, land + 0.5))
        rect(c, x, Y - h, pw - 3, h, TEAL, a * (1 - 0.95 * io(P(j, 12, 29))), 3)
        if j % 2 == 0:
            p0 = (X(25), top(25))
            fly(c, p0, ((p0[0] + x) / 2 + 40, 230), (x + 6, Y - INC * k), P(t, land - 0.85, land), 7, LIME, a)
    txt(c, "Pay in, month after month", X(0), Y + 54, "s", 34, AMBER, a * ap(t, s0 + 0.2))
    txt(c, "Income for life", X(54), Y + 54, "s", 34, TEAL, a * ap(t, s1 + 0.5), 1)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Twenty years in, then an income for life")
    q = a * ap(t, t0 + 0.2)
    txt(c, "Yeongeum jeochuk boheom: tax-qualified pension savings insurance", 96, 240, "r", 29, MUTED, q)
    Y, k, pw = 872, 250 / RUN["three"]["inc"], 27.6
    X = lambda i: 150 + i * pw
    gets, notf = T("he gets"), T("The income is", -0.1)
    g = month_at(
        t,
        [
            (T("Every month"), 0),
            (T("For five"), 20),
            (T("he pays nothing"), 21),
            (T("Then, from", 0.3), 25),
            (gets, 25),
            (T("a month. The", 0.4), 54),
        ],
    )
    line(c, 130, Y, 1824, Y, MUTED, q, 2)
    for i in range(0, 61, 5):
        txt(c, str(AGE0 + i), X(i) + 11, Y + 38, "r", 25, MUTED, q, 0.5)
    txt(c, "age", 130, Y + 38, "r", 25, MUTED, q, 1)
    txt(
        c,
        "one bar = one year, and its height = what goes in or comes out in a month",
        X(0),
        Y + 82,
        "r",
        25,
        MUTED,
        a * ap(t, T("Every month", 0.8)),
    )
    # the income with the rate at its minimum, at 3%, and back at 2.15%
    low, high = RUN["minimum"]["inc"] / INC, RUN["three"]["inc"] / INC
    up = T("it depends", 0.5)
    sway = month_at(
        t,
        [
            (notf + 0.1, 1),
            (notf + 0.9, low),
            (up, low),
            (up + 0.9, high),
            (T("along the way", 0.5), high),
            (EN["product"] + 0.1, 1),
        ],
    )
    started = P(t, T("Every month", -0.2), T("Every month", 0.3))
    lift = io(P(t, gets - 0.15, gets + 0.7))
    for i in range(61):
        v, col = (PREM, AMBER) if i < NP else (INC * sway, TEAL) if i >= NP + GAP_Y else (0, AMBER)
        e = started if i == 0 else lift if i == NP + GAP_Y else out(clamp((g - i) * 1.6 + 1))
        if i > 54:
            e = out(P(t, T("a month. The", 0.4) + (i - 54) * 0.05, T("a month. The", 0.8) + (i - 54) * 0.05))
        if i > NP + GAP_Y and t < gets + 0.55:
            e = 0
        rect(c, X(i), Y - v * k * e, 22, v * k * e, col, a * (1 - 0.9 * io(P(i, 46, 62))), 4)
    # he walks on the premiums, down to the ground, and the first payment lifts him up
    walk = PREM * k * started * (1 - io(P(g, 19.5, 20.3))) + INC * sway * k * lift
    f = a * ap(t, T("a man"))
    px = X(g) + 11
    person(c, px, Y - walk - 4, 92, WHITE, f)
    txt(c, str(AGE0 + int(g + 0.02)), px, Y - walk - 108, "b", 34, WHITE, f, 0.5)
    f = a * ap(t, T("he pays five"))
    label = f"{won(PREM)} a month"
    txt(c, label, X(0), 402, "b", 58, AMBER, f)
    txt(c, "for twenty years", X(0), 450, "r", 33, SOFT, f)
    lock(c, X(0) + tw(label, "b", 58) + 44, 387, 36, AMBER, a * ap(t, T("The premiums are")))
    f = a * ap(t, T("he pays nothing"))
    for n, s in enumerate(("no premiums,", "still growing")):
        txt(c, s, X(24.6), 626 + n * 35, "s", 26, LIME, f * (ap(t, T("and the money")) if n else 1), 1)
    f = a * ap(t, T("five hundred and", 0.1))
    label = f"{won(INC)} a month"
    txt(c, label, X(25), 402, "b", 58, TEAL, f)
    txt(c, "for life, if the rate stays at 2.15% a year", X(25), 450, "r", 33, SOFT, f)
    for v, l, s in ((high, "with a rate of 3%", up + 0.5), (low, "at the guaranteed minimum", notf + 0.6)):
        y = Y - INC * v * k
        f = a * ap(t, s)
        line(c, X(25) - 6, y, 1824, y, LIME, f, 2.5, [8, 9])
        s_ = f"{won(INC * v)} {l}"
        yy = y - 20 if v > 1 else y
        rect(c, X(26) - 16, yy - 24, tw(s_, "s", 28) + 32, 48, INK, f * 0.88, 24)
        txt(c, s_, X(26), yy + 10, "s", 28, LIME, f)
    txt(c, "Added runs, not part of krlib", 1824, Y + 82, "r", 25, MUTED, a * ap(t, notf + 0.6), 1)


def s_tax(c, t, a, t0):
    T = lambda w, d=0: at("tax", w, d)
    head(c, t, a, t0, "Why people buy it", "Tax back now, a little tax later")
    f = a * ap(t, t0 + 0.25)
    txt(c, "8.4 million", 96, 312, "b", 78, WHITE, f)
    txt(c, "savers", 96 + tw("8.4 million", "b", 78) + 22, 312, "s", 40, WHITE, f)
    x = 800
    g = a * ap(t, T("pension savings plan", -0.2))
    for v, l, col in (
        (114.1, "with insurers, ₩114 trillion", WHITE),
        (61.3, "in funds, ₩61 trillion", SOFT),
        (22.8, "other", MUTED),
    ):
        w = v / 198.2 * 1024
        rect(c, x, 252, w - 4, 34, col, g * (0.9 if v > 100 else 0.55), 5)
        txt(c, l, x + 2, 318, "r", 27, col, g)
        x += w
    txt(c, "Financial Supervisory Service, end of 2025", 96, 356, "r", 24, MUTED, f)
    # three bars of the same length: what he pays in, and the two ways to take it out. Purple is the part for the tax
    x0, w, h = 800, 720, 92
    back, pens, early = T("sixteen and", -0.1), T("Paid out", -0.1), T("Taken out", -0.1)
    rows = (
        (T("The main reason", 0.2), 412, "He pays in", f"{won(12 * PREM)} a year", AMBER, 0.165),
        (pens, 606, "Paid out as a pension", "bit by bit, from 55", TEAL, 0.055),
        (early, 796, "Taken out early", "before 55, or over a yearly limit", PINK, 0.165),
    )
    for j, (s, y, l1, l2, col, r) in enumerate(rows):
        f = a * ap(t, s)
        sl = w * r
        e = out(P(t, s, s + 0.6))
        first = f if j == 0 else a * ap(t, T("In return") + (j - 1) * 0.5)
        rect(c, x0, y, w, h, col, first * 0.5 * (1 - e), 8, 2.5)
        txt(c, l1, 96, y + 44, "s", 38, WHITE, first)
        txt(c, l2, 96, y + 84, "r", 30, SOFT, first)
        rect(c, x0, y, (w - sl) * e, h, col, a, 8)
        if j == 0:  # the slice comes back to him
            v = io(P(t, back + 0.1, back + 1.3))
            x, yy = lerp(x0 + w - sl, 620, v), y - 74 * math.sin(math.pi * v)
            hatch(c, x0 + w - sl + 5, y, (sl - 5) * e, h, AMBER, a * P(v, 0, 0.2))
            rect(c, x, yy, sl - 5, h, mix(AMBER, PURPLE, P(t, back - 0.2, back + 0.3)), a * (e > 0.99 or v > 0), 8)
            rect(c, x0 + (w - sl) * min(1, e), y, sl * clamp(e * 2 - 1), h, AMBER, a * (e < 1), 8)
        else:  # the slice goes to the state
            v = io(P(t, s + 0.9, s + 1.7))
            rect(c, x0 + w - sl + 5 + 34 * v, y, (sl - 5) * e, h, mix(col, PURPLE, P(t, s + 0.5, s + 1.0)), a, 8)
    person(c, 590, 412 + h, 92, WHITE, a * ap(t, rows[0][0]))
    g = a * ap(t, back + 0.9)
    txt(c, f"+{won(CREDIT)}", 1824, 412 + 44, "b", 46, PURPLE, g, 1)
    txt(c, "a year, 16.5% back", 1824, 412 + 84, "r", 29, SOFT, g, 1)
    note = "On up to ₩6 million a year. 13.2% for those who earn more than ₩55 million a year."
    txt(c, note, x0, 412 + 128, "r", 24, MUTED, g)
    g = a * ap(t, T("five and a half", -0.1))
    txt(c, "5.5% tax", 1824, 606 + 44, "b", 46, PURPLE, g, 1)
    txt(c, "at most", 1824, 606 + 84, "r", 29, SOFT, g, 1)
    note = "4.4% from 70, and 3.3% from 80 or for a lifelong income. Up to ₩15 million a year."
    txt(c, note, x0, 606 + 128, "r", 24, MUTED, g)
    g = a * ap(t, early + 1.0)
    txt(c, "16.5% tax", 1824, 796 + 44, "b", 46, PURPLE, g, 1)
    txt(c, "on all of it", 1824, 796 + 84, "r", 29, SOFT, g, 1)
    txt(c, "Rates of January 2027, with the local income tax", 96, 960, "r", 24, MUTED, a * ap(t, back))


def s_account(c, t, a, t0):
    T = lambda w, d=0: at("account", w, d)
    head(c, t, a, t0, "How it works", "Where the money goes")
    ch, th, rest, earn, fall, floor, by = (
        T(w, -0.1)
        for w in ("four and a half", "then three", "The rest", "and earns", "It can fall", "but never", "By sixty-five")
    )
    f = a * ap(t, t0 + 0.2)
    u = month_at(t, [(rest + 0.4, 0), (fall, 110), (by, 140), (EN["account"] - 0.2, T0)])
    # the money: a premium, its charges, and the account that fills up
    x, y, w, h = 320, 430, 320, 420
    cx = x + w / 2
    pays = u < 12 * NP
    for part in ("line", "dots"):
        g = f if part == "line" else a * P(t, rest, rest + 0.3) * pays
        pipe(c, [(396, 284), (cx, 284), (cx, 440)], t, AMBER, g, 4, 0.7, 8, part)
        g = a * ap(t, ch) * (1 if part == "line" else pays)
        pipe(c, [(cx, 284), (640, 284)], t, RED, g, 3, 0.7, 7, part)
    card(c, 96, 236, 300, 96, AMBER, f, 14, INK)
    txt(c, "Premium", 120, 274, "r", 27, SOFT, f)
    txt(c, f"{won(PREM)} a month", 120, 313, "s", 27, AMBER, f)
    g = a * ap(t, T("Charges", -0.1))
    card(c, 640, 236, 346, 150, RED, g, 14, INK)
    txt(c, "Charges", 664, 276, "s", 30, WHITE, g)
    txt(c, "4.5% for seven years", 664, 318, "r", 28, RED, a * ap(t, ch))
    txt(c, "3% until he is sixty", 664, 358, "r", 28, RED, a * ap(t, th))
    k = 372 / FUND
    i = int(u)
    v = lerp(S["av"][i], S["av"][min(i + 1, T0)], u - i)
    net = lambda m: PREM * (m * (1 - S["charge"][1]) - min(m, 84) * (S["charge"][0] - S["charge"][1]))
    c.drawPath(cup(x, y, w, h), pt(INK, f * 0.6))
    liquid(c, x, y, w, h, v * k, t, f, LIME)
    liquid(c, x, y, w, h, net(min(u, 12 * NP)) * k, t, f, AMBER)
    c.drawPath(cup(x, y, w, h), pt(SOFT, f * 0.85, 5, True))
    g = a * ap(t, rest)
    txt(c, "Age", 96, 566, "r", 30, MUTED, g)
    txt(c, str(AGE0 + int(u / 12 + 1e-6)), 92, 664, "b", 104, WHITE, g)
    txt(c, "The account", 96, 760, "s", 28, LIME, g)
    txt(c, won(v), 96, 800, "s", 28, WHITE, g)
    g = a * ap(t, earn)
    pipe(c, [(1060, 470), (820, 470), (820, 600), (x + w + 4, 600)], t, LIME, g, 5, 0.5, 7)
    txt(c, "interest,", 700, 652, "s", 30, LIME, g)
    txt(c, "month by month", 700, 690, "r", 28, SOFT, g)
    # the declared rate, and the minimum under it
    x0, x1, y0, yk = 1126, 1824, 560, 86
    X, Y = lambda m: x0 + m / T0 * (x1 - x0), lambda r: y0 - r * 100 * yk
    txt(c, "The rate, % a year", 1060, 256, "s", 30, WHITE, g)
    for r in (0, 1, 2, 3):
        line(c, x0, Y(r / 100), x1, Y(r / 100), MUTED if r == 0 else LINE, g, 2 if r == 0 else 1.5)
        txt(c, str(r), x0 - 16, Y(r / 100) + 8, "r", 24, MUTED, g, 1)
    for q in (40, 45, 50, 55, 60, 65):
        txt(c, str(q), X((q - 40) * 12), y0 + 34, "r", 24, MUTED, g, 0.5 if q < 65 else 1)
    drop = io(P(t, fall, fall + 1.0)) * (1 - io(P(t, by - 0.2, by + 0.5)))
    rate = lambda m: S["rate"] - 0.019 * drop * io(P(m, 30, 96))
    low = lambda m: S["floor"][min(24, int(m // 12))]
    e = P(t, earn + 0.1, T("declares", 1.0))
    ms = [m for m in range(0, T0 + 1, 3) if m <= e * T0]
    poly(c, [(X(m), Y(rate(m))) for m in ms], LIME, g * (1 - 0.65 * drop), 5, 1, None if drop < 0.02 else [10, 10])
    if drop > 0.02:
        poly(c, [(X(m), Y(max(rate(m), low(m)))) for m in ms], LIME, g, 6)
    txt(c, "2.15%", X(6), Y(0.0215) - 20, "b", 42, LIME, a * ap(t, T("two point", -0.1)))
    txt(c, "declared for one month at a time", X(6) + 142, Y(0.0215) - 22, "r", 26, SOFT, a * ap(t, T("declares")))
    fl = a * ap(t, floor)
    steps = [(X(m), Y(r)) for r, m0, m1 in ((0.0125, 0, 60), (0.01, 60, 120), (0.005, 120, 300)) for m in (m0, m1)]
    poly(c, steps, WHITE, fl, 4, P(t, floor, floor + 0.9), [4, 9])
    txt(c, "the guaranteed minimum:", X(128), Y(0.0125) + 4, "s", 26, WHITE, fl)
    txt(c, "1.25%, 1%, then 0.5%", X(128), Y(0.0125) + 38, "r", 26, SOFT, fl)
    # from what he pays in to what he has at 65
    xb, wb = 1060, 470
    kb = wb / FUND
    M = D["made"]
    rows = (
        ("He pays in", M["paid"], 0, AMBER, by, ""),
        ("Charges", -M["charges"], M["paid"], RED, by + 0.5, ""),
        ("Interest", M["interest"], M["paid"] - M["charges"], LIME, by + 1.0, "+"),
        ("The account at 65", FUND, 0, LIME, T("has grown", -0.1), ""),
    )
    for j, (l, v, base, col, s, sign) in enumerate(rows):
        g = a * ap(t, s)
        yy = 636 + j * 84
        txt(c, l, xb, yy + 24, "s", 28, WHITE, g)
        rect(c, xb, yy + 36, wb, 32, LINE, g * 0.35, 5)
        e = out(P(t, s + 0.1, s + 0.7))
        rect(c, xb + (base if v > 0 else base + v * e) * kb, yy + 36, max(4, abs(v) * kb) * e, 32, col, a, 4)
        txt(c, f"{sign}{won(v)}", 1824, yy + 64, "b", 36, col, g, 1)
    note = "After sixty, 0.67% of the old premium comes out of the account each month."
    txt(c, note, 96, 958, "r", 24, MUTED, a * ap(t, th + 0.5))


def s_leave(c, t, a, t0):
    T = lambda w, d=0: at("leave", w, d)
    head(c, t, a, t0, "How it works", "If he leaves early")
    dies, cans, aft, tax, eff = (
        T(w, -0.1) for w in ("If he dies", "If he cancels", "After a little", "But now", "In effect")
    )
    even = next(m for m in range(1, T0) if S["av"][m] >= S["paid"][m])
    # the picture starts with six years, then steps back to all twenty-five
    z = io(P(t, tax - 0.5, tax + 0.9))
    U, V = math.exp(lerp(math.log(78), math.log(T0), z)), math.exp(lerp(math.log(41e6), math.log(172e6), z))
    x0, xr = 190, 1050
    X = lambda m: x0 + m / U * (xr - x0)
    Y = lambda v: 896 - v / V * 580
    f = a * ap(t, t0 + 0.2)
    line(c, x0, 896, xr, 896, MUTED, f, 2)
    txt(c, "0", 174, 904, "r", 25, MUTED, f, 1)
    for v in (10, 20, 30, 40, 50, 100, 150):
        g = f * P(Y(v * 1e6), 296, 316) * (1 if v in (50, 100, 150) else 1 - P(z, 0.1, 0.6))
        line(c, x0, Y(v * 1e6), xr, Y(v * 1e6), LINE, g, 1.5)
        txt(c, f"₩{v}m", 174, Y(v * 1e6) + 8, "r", 25, MUTED, g, 1)
    for q in range(40, 66):
        d = 1 if q % 5 == 0 else 1 - P(z, 0.05, 0.4)
        txt(c, str(q), X((q - 40) * 12), 934, "r", 25, MUTED, f * d * (1 - P(X((q - 40) * 12), xr + 2, xr + 30)), 0.5)
    txt(c, "age", x0 - 34, 934, "r", 25, MUTED, f, 1)
    last = min(T0, U)
    m = last * P(t, t0 + 0.4, t0 + 1.7)
    us = sorted({j for j in range(0, int(m) + 1, 2 if z < 0.5 else 4)} | {int(m)})
    L = {k: [(X(j), Y(S[k][j])) for j in us] for k in ("av", "paid")}
    net = [(X(j), Y(S["av"][j] - S["tax"][j])) for j in us]
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(178, 290, xr + 12, 912))
    cut = P(t, tax + 0.7, tax + 1.5)
    if cut and len(us) > 1:
        area(c, L["av"], net, PURPLE, a * 0.34 * cut)
        poly(c, net, PINK, a * cut, 5)
    poly(c, L["paid"], AMBER, a * 0.8, 10)
    poly(c, L["av"], LIME, a, 5)
    c.restore()
    xl = x0
    for l, col, s in (("Paid in", AMBER, t0), ("The account", LIME, t0), ("After the tax", PINK, tax + 0.7)):
        g = f * ap(t, s)
        line(c, xl, 260, xl + 34, 260, col, g, 7)
        txt(c, l, xl + 50, 271, "s", 31, WHITE, g)
        xl += tw(l, "s", 31) + 100
    # two ways out, and the same payment
    near = 1 - P(t, tax - 0.5, tax - 0.1)
    for s, mm, col, l1 in ((dies, 15, BLUE, "To his family"), (cans, 36, PINK, "To him")):
        g = a * ap(t, s) * near
        xx, yy = X(mm), Y(S["av"][mm])
        circ(c, xx, yy, 12, INK, g)
        circ(c, xx, yy, 12, col, g, 5)
        line(c, xx, yy + 16, xx, 836, col, g, 2.5, [5, 8])
        if col == BLUE:
            family(c, xx, 888, 50, col, g)
        else:
            person(c, xx, 888, 50, col, g)
        xt = xx + (36 if col == BLUE else 24)
        txt(c, l1, xt, 838, "s", 27, col, g)
        txt(c, won(S["av"][mm]), xt, 874, "r", 27, WHITE, g)
    g = a * ap(t, aft) * near
    xx = X(even)
    line(c, xx, Y(S["av"][even]) - 12, xx, 372, WHITE, g, 3, [6, 8])
    txt(c, "more than he has paid in", xx - 16, 372, "s", 29, WHITE, g, 1)
    txt(c, f"from month {even}", xx - 16, 410, "r", 27, SOFT, g, 1)
    x, w = 1116, 708
    for j, (s, col, l1, l2, l3) in enumerate(
        (
            (dies, BLUE, "If he dies", "His family gets the account,", "with no life cover on top"),
            (cans, PINK, "If he cancels", "He gets the account too,", "with no surrender charge here"),
        )
    ):
        g = a * ap(t, s) * near
        y = 300 + j * 300
        card(c, x, y, w, 260, col, g, 20)
        (family if j == 0 else person)(c, x + 120, y + 204, 150, col, g)
        txt(c, l1, x + 222, y + 84, "s", 42, WHITE, g)
        txt(c, l2, x + 222, y + 146, "r", 32, LIME, g)
        txt(c, l3, x + 222, y + 194, "r", 32, SOFT, g)
    # a cancellation after ten years, in numbers
    m10, r = 120, D["1"]["tax"][120] / S["av"][120]
    paid, av, tx = S["paid"][m10], S["av"][m10], S["tax"][m10]
    back, grown = sum(S["credit"][:m10]), av - paid
    f = a * ap(t, tax + 0.2)
    card(c, x, 236, w, 704, LINE, f, 20)
    txt(c, "If he cancels after ten years", x + 36, 296, "s", 34, WHITE, f)
    k = (w - 72) / av
    xb = x + 36
    rows = (
        ("He has paid in", paid, AMBER, tax + 0.4),
        ("The account", av, LIME, tax + 0.7),
        ("After the tax", av - tx, PINK, tax + 1.6),
    )
    for j, (l, v, col, s) in enumerate(rows):
        g = a * ap(t, s)
        y = 326 + j * 128
        txt(c, l, xb, y + 36, "r", 30, SOFT, g)
        txt(c, won(v), x + w - 36, y + 38, "b", 40, col, g, 1)
        e = out(P(t, s, s + 0.7))
        if j == 1:
            rect(c, xb, y + 54, paid * k * e, 44, AMBER, a, 5)
            rect(c, xb + paid * k + 3, y + 54, (grown * k - 3) * clamp(e * 3 - 2), 44, LIME, a, 3)
        else:
            rect(c, xb, y + 54, v * k * e, 44, col, a, 5)
        if j == 2:
            rect(c, xb + v * k + 4, y + 54, (tx * k - 4) * e, 44, PURPLE, a, 5)
    g = a * ap(t, T("sixteen and", -0.1))
    txt(c, "16.5%", xb + (av - tx / 2) * k, 326 + 2 * 128 + 86, "b", 31, INK, g, 0.5)
    g = a * ap(t, eff)
    rect(c, x + 20, 722, w - 40, 200, mix(PANEL, PURPLE, 0.16), g, 14)
    rect(c, x + 20, 722, w - 40, 200, PURPLE, g, 14, 2.5)
    for j, (l, v, k_, s) in enumerate(
        (
            ("The tax", tx, "s", eff),
            ("his tax credits so far", back, "r", T("his tax credits")),
            ("16.5% of the growth", tx - back, "r", T("along with")),
        )
    ):
        g = a * ap(t, s)
        y = 770 + j * 58
        txt(
            c,
            l if j == 0 else ("= " if j == 1 else "+ ") + l,
            xb + (0 if j == 0 else 8),
            y,
            k_,
            31,
            WHITE if j == 0 else SOFT,
            g,
        )
        txt(c, won(v), x + w - 44, y, "b", 36, PURPLE if j == 0 else WHITE, g, 1)
    assert abs(tx - back - r * grown) < 1


def s_payout(c, t, a, t0):
    T = lambda w, d=0: at("payout", w, d)
    head(c, t, a, t0, "At sixty-five", "The account becomes an income")
    gu, cho, ten, life, stops, dies, rest = (
        T(w, -0.1)
        for w in (
            "First, a",
            "Then, a choice",
            "Over ten years",
            "For life",
            "but it never",
            "And if he dies",
            "his family gets",
        )
    )
    f = a * ap(t, t0 + 0.2)
    # the account, never less than what he paid in
    X0, k = 400, 940 / FUND
    e = out(P(t, t0 + 0.3, t0 + 1.0))
    txt(c, "The account at 65", 96, 284, "s", 32, LIME, f)
    rect(c, X0, 236, FUND * k * e, 74, LIME, a, 6)
    txt(c, won(FUND), X0 + 24, 287, "b", 42, INK, f * ap(t, t0 + 0.5))
    g = a * ap(t, gu)
    txt(c, "He has paid in", 96, 376, "s", 32, AMBER, g)
    rect(c, X0, 328, PAID * k * out(P(t, gu, gu + 0.7)), 74, AMBER, a, 6)
    txt(c, won(PAID), X0 + 24, 379, "b", 42, INK, g * ap(t, gu + 0.2))
    g = a * ap(t, T("at least", -0.1))
    xg = X0 + D["floor_fund"] * k
    line(c, xg, 228, xg, 424, WHITE, g, 3.5, [6, 8])
    txt(c, "at least 100.1% of it", xg + 20, 375, "s", 29, WHITE, g)
    g = a * ap(t, T("at least", 0.5))
    card(c, 1452, 236, 372, 166, WHITE, g, 14, INK)
    txt(c, "When it counts: Projection[6]", 1474, 276, "s", 23, WHITE, g)
    txt(c, "five years at the minimum rate", 1474, 308, "r", 23, MUTED, g)
    txt(c, won(D["6"]["av"]), 1474, 348, "s", 27, LIME, g)
    txt(c, "raised to", 1474 + tw(won(D["6"]["av"]), "s", 27) + 12, 348, "r", 23, SOFT, g)
    txt(c, won(D["6"]["fund"]), 1474, 384, "s", 27, WHITE, g)
    # the choice, one bar a year, both at the same scale
    TEN = RUN["ten"]["inc"]
    pw, kh = 39, 178 / TEN
    X = lambda j: X0 + j * pw
    died, fam = ap(t, dies + 0.3, 0.4), T("his family gets")
    for j, (y, v, l1, l2, s) in enumerate(
        ((694, TEN, "Over ten years", "a month", ten), (872, INC, "For life", "a month", life))
    ):
        g = a * ap(t, s)
        q = a * ap(t, cho + j * 0.15)
        txt(c, l1, 96, y - 92, "s", 36, WHITE, q)
        txt(c, won(v), 96, y - 44, "b", 44, TEAL, g)
        txt(c, l2, 96, y - 8, "r", 27, SOFT, g)
        line(c, X0 - 6, y, 1824, y, MUTED, q, 2)
        for i in range(10 if j == 0 else 36):
            s_ = s + 0.1 + i * 0.06
            if j == 1 and i > 12:
                s_ = stops + (i - 13) * 0.035
            h = v * kh * out(P(t, s_, s_ + 0.5))
            col, b = TEAL, 1 - 0.9 * io(P(i, 26, 37)) if j == 1 else 1
            if i > 4:
                if i < 10:
                    col = mix(TEAL, BLUE, ap(t, fam + (i - 5) * 0.08))
                else:
                    b *= 1 - 0.86 * died
            rect(c, X(i) + 2, y - h, pw - 5, h, col, a * b, 4)
    g = a * ap(t, stops + 0.5) * (1 - died)
    txt(c, "for as long as he lives", 1824, 872 - INC * kh - 20, "s", 29, TEAL, g, 1)
    for i in range(0, 36, 5):
        txt(c, str(65 + i), X(i) + 17, 908, "r", 25, MUTED, a * ap(t, cho), 0.5)
    txt(c, "age", X0 - 20, 908, "r", 25, MUTED, a * ap(t, cho), 1)
    # a death at 70: the rest of the ten years goes to the family, in both
    g = a * ap(t, dies + 0.2)
    xd = X(5)
    line(c, xd, 498, xd, 872, WHITE, g, 3, [6, 8])
    person(c, xd, 490, 62, WHITE, g)
    cross(c, xd, 462, 17, RED, g, 5)
    txt(c, "If he dies at 70", xd - 32, 478, "s", 28, WHITE, g, 1)
    g = a * ap(t, fam)
    family(c, X(10) + 40, 618, 74, BLUE, g)
    txt(c, "to his family,", X(10) + 84, 580, "s", 30, BLUE, g)
    txt(c, "until the ten years are over", X(10) + 84, 616, "r", 27, SOFT, g)
    note = (
        "The income over ten years is an added run, not part of krlib. In both, 0.5% of each payment goes to charges."
    )
    txt(c, note, 96, 966, "r", 24, MUTED, a * ap(t, ten))


CSVS = ("model_point_table", "mort_table", "mort_anchor_table", "lapse_table", "decl_rate_table", "guar_rate_table")
CSVS += ("pricing_table", "expense_table", "tax_table")


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Pension_KR_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("Pension_KR_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.05) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.07, da + 0.55 + i * 0.07))
        y = 236 + i * 79
        card(c, 96, y, 400, 60, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 39, "m", 24, SOFT, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(498, y + 30), (570, y + 30), (640, 578)], t + i * 0.13, AMBER, g, 2, 0.6, 5)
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
    txt(c, f"{D['points']} example contracts", 1180, 716, "r", 25, SOFT, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(
        (
            (1, "Income for life", "the contract in this video"),
            (4, "Income for twenty years", "from 60, and no longer"),
            (6, "The guarantee at work", "five years at the lowest rate"),
            (9, "A break of two years", "no premiums, and a loan"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 240 + i * 176
        pipe(c, [(1330, 578), (1390, 578), (1390, y + 80), (1450, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1450, y, 374, 160, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1476, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1476, y + 76, "s", 25, TEAL, f)
        txt(c, l2, 1476, y + 106, "r", 24, SOFT, f)
        k = P(t, mo, mo + 1.9) * 24
        for j in range(24):
            rect(c, 1476 + j * 13.6, y + 122, 9.5, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    M = D["month"]
    m, l = M["t"], S["l"]
    st = [
        ("av_pp(t)", "the account when the month starts", f"{M['start']:,.0f}", LIME, "Take the first"),
        ("prem_to_av_pp(t)", "the premium of 500,000, less 4.5%", f"+{M['prem']:,.0f}", AMBER, "A premium"),
        ("credit_rate_mth(t)", "a month of interest, at 2.15% a year", f"+{M['interest']:,.0f}", LIME, "and interest"),
        ("av_pp(t + 1)", "the account when the month ends", f"{M['end']:,.0f}", LIME, "is added"),
        ("pols_if(t)", "contracts in force, out of 1 at the start", f"{l[m]:.6f}", WHITE, "Then come"),
        ("pols_death(t)", "those that end with his death", f"−{S['die'][m]:.6f}", BLUE, "first deaths"),
        ("pols_lapse(t)", "those that he cancels", f"−{S['leave'][m]:.6f}", PINK, "then cancellations"),
        ("pols_if(t + 1)", "carried into the next month", f"{l[m + 1]:.6f}", WHITE, "What is left"),
    ]
    on = [T(s[4], -0.1) for s in st]
    f = a * ap(t, t0 + 0.2)
    txt(c, f"t = {m}", 1092, 174, "M", 40, WHITE, a * ap(t, on[0]), 1)
    Y = lambda i: 272 + i * 79 + (54 if i > 3 else 0)
    txt(c, "One account, in won", 96, 252, "s", 28, LIME, f)
    txt(c, "All contracts", 96, Y(4) - 18, "s", 28, WHITE, f)
    for i, (n, d, v, col, _) in enumerate(st):
        s0 = T("in the same", 0.1) + i * 0.16
        w = P(t, s0, s0 + 0.15) * (1 - P(t, s0 + 0.4, s0 + 1.1))  # a glance down the list first
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 7 else 0))
        g = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.4, 1, max(h, w))
        y = Y(i)
        card(c, 96, y, 996, 70, mix(LINE, col, max(h, w)), g, 13, mix(PANEL, col, 0.2 * max(act, w)))
        circ(c, 138, y + 35, 20, col, g * lerp(0.25, 1, max(h, w)))
        txt(c, str(i + 1), 138, y + 43.5, "s", 25, INK if max(h, w) > 0.5 else WHITE, g, 0.5)
        txt(c, n, 178, y + 31, "M", 25, WHITE, g)
        txt(c, d, 178, y + 59, "r", 24, SOFT, g)
        txt(c, v, 1068, y + 48, "b", 37, col, g * h, 1)
    # the account as a tank, and what one exit is paid
    x, y, w, h = 1330, 262, 300, 250
    act = P(t, on[1], on[1] + 0.3)
    both, no = T("Both are", -0.1), T("So until", -0.1)
    f = a * ap(t, on[0])
    lev = 150 + 22 * io(P(t, on[1] + 0.3, on[1] + 1.1)) + 16 * io(P(t, on[2] + 0.3, on[2] + 1.1))
    pipe(c, [(1480, 205), (1480, 272)], t, AMBER, a * act * (1 - P(t, on[2], on[2] + 0.4)), 2, 1.0, 8, "dots")
    pipe(
        c, [(1750, 330), (1640, 330)], t, LIME, a * P(t, on[2], on[2] + 0.3) * (1 - P(t, on[4], on[4] + 0.4)), 2, 1.0, 8
    )
    tank(c, x, y, w, h, lev, t, f, LIME)
    txt(c, "premium", 1500, 226, "s", 27, AMBER, a * act)
    txt(c, "interest", 1664, 306, "s", 27, LIME, a * P(t, on[2], on[2] + 0.3))
    end = P(t, on[3], on[3] + 0.3)
    txt(c, won(lerp(M["start"], M["end"], end)), 1480, 412, "b", 38, INK, f, 0.5)
    for j, (s, l1, l2, col) in enumerate(
        ((on[5], "One death", "to the family", BLUE), (on[6], "One cancellation", "to him", PINK))
    ):
        g = a * ap(t, s)
        xx = 1160 + j * 342
        xm = xx + 161
        pipe(c, [(1480, 516), (1480, 556), (xm, 556), (xm, 600)], t, LIME, g, 3, 0.7, 7)
        card(c, xx, 600, 322, 214, mix(LINE, col, 1), g, 18)
        (family if j == 0 else person)(c, xx + 46, 696, 66, col, g)
        txt(c, l1, xx + 84, 656, "s", 27, WHITE, g)
        txt(c, l2, xx + 84, 690, "r", 26, SOFT, g)
        txt(c, won(M["each"][j]), xx + 161, 778, "b", 42, col, a * ap(t, both), 0.5)
    g = a * ap(t, both + 0.4)
    circ(c, 1492, 764, 27, WHITE, g)
    txt(c, "=", 1492, 778, "b", 44, INK, g, 0.5)
    g = a * ap(t, no)
    rect(c, 1160, 844, 664, 104, mix(PANEL, LIME, 0.16), g, 16)
    rect(c, 1160, 844, 664, 104, LIME, g, 16, 2.5)
    txt(c, "No life insurance before 65", 1492, 890, "s", 34, WHITE, g, 0.5)
    txt(c, "a death and a cancellation cost the insurer the same", 1492, 928, "r", 25, SOFT, g, 0.5)


def s_factor(c, t, a, t0):
    T = lambda w, d=0: at("factor", w, d)
    head(c, t, a, t0, "The model", "From an account to an income")
    R = D["price"]
    div, pr, i1, i2, ins, own, ma = (
        T(w, -0.1)
        for w in (
            "The model divides",
            "the price of",
            "on interest",
            "on how long",
            "Insurers publish",
            "so lifelib",
            "to match",
        )
    )
    f = a * ap(t, t0 + 0.3)
    txt(c, "t = 300", 1824, 174, "M", 40, WHITE, f, 1)
    # the division, from top to bottom
    x, w = 96, 620
    card(c, x, 236, w, 132, LIME, f, 18)
    txt(c, "The account", x + 32, 290, "s", 34, WHITE, f)
    txt(c, "av_pp(300)", x + 32, 336, "m", 26, MUTED, f)
    txt(c, won(FUND), x + w - 32, 318, "b", 44, LIME, f, 1)
    g = a * ap(t, div)
    txt(c, "÷", x + 56, 446, "b", 76, WHITE, g, 0.5)
    g = a * ap(t, pr)
    card(c, x + 112, 388, w - 112, 132, TEAL, g, 18, mix(PANEL, TEAL, 0.16))
    txt(c, "₩1 a year, for life", x + 140, 442, "s", 29, WHITE, g)
    txt(c, "annuity_due_factor()", x + 140, 490, "m", 24, MUTED, g)
    txt(c, f"₩{R['factor']:.2f}", x + w - 32, 446, "b", 46, TEAL, g, 1)
    g = a * ap(t, pr + 0.9)
    txt(c, "less the charge of 0.5%", x + 112, 572, "r", 29, SOFT, g)
    txt(c, "=", x + 56, 682, "b", 76, WHITE, g, 0.5)
    card(c, x + 112, 604, w - 112, 152, TEAL, g, 18)
    txt(c, won(S["B"]), x + 140, 668, "b", 46, TEAL, g)
    txt(c, "a year", x + w - 32, 668, "r", 30, SOFT, g, 1)
    txt(c, won(INC), x + 140, 728, "b", 46, TEAL, g)
    txt(c, "a month", x + w - 32, 728, "r", 30, SOFT, g, 1)
    # one won a year, cut by interest and then by survival
    X0, pw, Y0, kh = 812, 18.1, 560, 268
    txt(c, "₩1 a year from 65, and what it is worth on that day", X0, 262, "s", 30, WHITE, a * ap(t, pr))
    line(c, X0 - 6, Y0, 1824, Y0, MUTED, a * ap(t, pr), 2)
    for j, (v, alive) in enumerate(zip(R["disc"], R["alive"])):
        s = pr + 0.1 + j * 0.012
        u = max(float(j < G), alive) * v
        xx = X0 + j * pw
        full = kh * out(P(t, s, s + 0.5))
        rect(c, xx, Y0 - full, pw - 4, full, SOFT, a * lerp(0.5, 0.13, P(t, i1, i1 + 0.5)), 2)
        rect(
            c,
            xx,
            Y0 - kh * lerp(1, v, io(P(t, i1, i1 + 0.9))),
            pw - 4,
            kh * lerp(1, v, io(P(t, i1, i1 + 0.9))),
            LIME,
            a * P(t, i1, i1 + 0.4) * lerp(0.85, 0.3, P(t, i2, i2 + 0.5)),
            2,
        )
        cut = io(P(t, i2, i2 + 1.0))
        rect(c, xx, Y0 - kh * lerp(v, u, cut), pw - 4, kh * lerp(v, u, cut), TEAL, a * P(t, i2, i2 + 0.4), 2)
        if j % 5 == 0:
            txt(c, str(65 + j), xx + 7, Y0 + 34, "r", 24, MUTED, a * ap(t, pr), 0.5)
    rect(c, 1384, 276, 440, 142, INK, a * 0.8 * ap(t, i1), 14)
    for j, (s, l, col) in enumerate(
        ((i1, "worth less the later it comes", LIME), (i2, "and only paid while he lives", TEAL))
    ):
        g = a * ap(t, s)
        rect(c, 1400, 290 + j * 42, 22, 22, col, g, 5)
        txt(c, l, 1434, 310 + j * 42, "r", 28, WHITE, g)
    g = a * ap(t, i2 + 0.8)
    txt(c, f"these add up to {R['factor']:.2f}", 1434, 400, "s", 28, TEAL, g)
    # the life table: five published rates, and the curve that lifelib drew
    L = D["table"]
    x1, x2, yb = 872, 1296, 900
    X, Yq = (
        lambda g: x1 + (g - 35) / 60 * (x2 - x1),
        lambda q: yb - math.log10(q / 0.0004) / math.log10(0.06 / 0.0004) * 210,
    )
    g = a * ap(t, ins)
    txt(c, "Deaths in a year, men with an annuity", X0, 666, "s", 28, WHITE, g)
    line(c, x1, yb, x2, yb, MUTED, g, 2)
    for q, s in ((0.001, "0.1%"), (0.01, "1%")):
        line(c, x1, Yq(q), x2, Yq(q), LINE, g, 1.5)
        txt(c, s, x1 - 12, Yq(q) + 8, "r", 23, MUTED, g, 1)
    for q in (40, 50, 60, 70, 80, 90):
        txt(c, str(q), X(q), yb + 32, "r", 23, MUTED, g, 0.5)
    poly(c, [(X(q), Yq(v)) for q, v in L["fitted"]], TEAL, a * ap(t, own), 5, out(P(t, own, own + 1.0)))
    for j, (q, v) in enumerate(L["published"]):
        circ(c, X(q), Yq(v), 9, AMBER, a * ap(t, ins + 0.3 + j * 0.12))
    circ(c, x1 + 26, 704, 9, AMBER, g)
    txt(c, "published by two insurers", x1 + 44, 713, "r", 25, SOFT, g)
    h = a * ap(t, own)
    line(c, x1 + 14, 738, x1 + 38, 738, TEAL, h, 5)
    txt(c, "lifelib’s own table", x1 + 50, 747, "r", 25, SOFT, h)
    g = a * ap(t, ma)
    x = 1346
    card(c, x, 632, 1824 - x, 316, WHITE, g, 18)
    txt(c, "Account ÷ yearly income", x + 28, 682, "s", 30, WHITE, g)
    for j, (l, v, col) in enumerate(
        (("a published example", "23.70", AMBER), ("lifelib’s table", f"{R['implied']:.2f}", TEAL))
    ):
        txt(c, l, x + 28, 742 + j * 56, "r", 28, SOFT, g)
        txt(c, v, 1796, 744 + j * 56, "b", 42, col, g, 1)
    g = a * ap(t, ma + 0.7)
    line(c, x + 26, 828, 1798, 828, LINE, g, 2)
    words = (
        "A price for long lives: here a man of",
        f"65 has {L['years']:.0f} more years on average, not",
        "20 as in Korea’s own life table.",
    )
    wrap(c, words, x + 28, 866, "r", 23, SOFT, g)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    s0, up, ru, nob, tb = (
        T("runs for", 0.3),
        T("one hundred and twenty", 0.9),
        T("After sixty", -0.2),
        T("nobody"),
        T("The tax has", -0.1),
    )
    RH, Y = 78, 308
    # down to the last month, and then back to the one where the income starts
    s = month_at(
        t,
        [
            (s0, 0),
            (up, N - 8),
            (ru, N - 8),
            (T("nobody", 0.1), T0 - 4),
            (T("the payments"), T0 - 4),
            (T("So it counts", 1.0), T0),
        ],
    )
    seen = month_at(t, [(s0, 0), (up, N)])
    last = min(N - 1, int(seen))
    cols = [
        ("t", 170, WHITE),
        ("age", 240, SOFT),
        ("contracts", 404, WHITE),
        ("alive", 552, BLUE),
        ("premiums", 732, AMBER),
        ("annuity", 906, TEAL),
        ("exits", 1066, PINK),
        ("net", 1236, WHITE),
    ]
    card(c, 96, 226, 1160, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1240, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1160, 630))
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * ap(t, t0 + 0.4 + min(i, 8) * 0.1)
        key = TEAL if i >= T0 else AMBER if i < 12 * NP else None
        if i % 2:
            rect(c, 104, y - 50, 1144, RH, mix(PANEL, key or MUTED, 0.16), vis * 0.7, 8)
        ex = S["db"][i] + S["sv"][i]
        nt = S["net"][i]
        row = (
            f"{i}",
            str(AGE0 + i // 12),
            f"{S['l'][i]:.6f}",
            f"{S['alive'][i]:.6f}",
            f"{S['prems'][i]:,.0f}",
            f"{S['incs'][i]:,.0f}",
            f"{ex:,.0f}",
            f"{'−' if nt < 0 else ''}{abs(nt):,.0f}",
        )
        for (n, x, col), v in zip(cols, row):
            zero = v == "0" and n not in ("t", "net")
            txt(c, "–" if zero else v, x, y + 4, "M" if n == "net" else "m", 24, DIM if zero else col, vis, 1)
    c.restore()
    X = lambda i: 1400 + i / N * 424
    F_ = lambda v: 740 - v * 290
    e = a * ap(t, s0 - 0.3)
    txt(c, f"{last + 1:,}", 1824, 310, "b", 92, WHITE, e, 1)
    txt(c, "months calculated", 1824, 352, "r", 27, MUTED, e, 1)
    f = a * ap(t, ru + 0.3)
    rect(c, X(T0), F_(1), X(T0 + 12 * G) - X(T0), 290, TEAL, f * 0.16)
    line(c, X(T0), F_(1) - 14, X(T0), 740, TEAL, f, 3, [6, 8])
    line(c, 1400, 740, 1824, 740, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1400, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"{v:.0%}", 1386, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in (40, 65, 90, 120):
        txt(c, str(g), X((g - 40) * 12), 774, "r", 24, mix(MUTED, TEAL, ap(t, ru + 0.3)) if g == 65 else MUTED, e, 0.5)
    idx = list(range(0, last, 6)) + [last]
    for k, col, w in (("alive", BLUE, "people"), ("l", WHITE, "and contracts")):
        L = [(X(i), F_(S[k][i])) for i in idx]
        area(c, L, [(x, 740) for x, _ in L], col, e * 0.1)
        poly(c, L, col, e, 5)
        circ(c, *L[-1], 8, col, e)
        h = ap(t, T(w)) * (1 - 0.7 * ap(t, tb))
        poly(c, L, col, a * h, 5 + 5 * h)
    txt(c, "people alive", 1824, F_(1) - 14, "s", 26, BLUE, e, 1)
    txt(c, "contracts", X(12), F_(0.25), "s", 24, WHITE, e)
    txt(c, "in force", X(12), F_(0.15), "s", 24, WHITE, e)
    f0 = 1 - ap(t, tb, 0.4)
    for i, (l, s_, col) in enumerate(
        (("No more cancelling", nob, PINK), ("Ten years, whoever is alive", T("and for ten"), TEAL))
    ):
        f = a * ap(t, s_) * f0
        y = 812 + i * 62
        rect(c, 1330, y, 494, 50, INK, f, 25)
        rect(c, 1330, y, 494, 50, col, f, 25, 2.5)
        cross(c, 1362, y + 25, 9, col, f, 4) if i == 0 else check(c, 1362, y + 25, 10, col, f)
        txt(c, l, 1388, y + 34, "s", 26, WHITE, f)
    f = a * ap(t, tb + 0.15)
    card(c, 1314, 790, 510, 150, PURPLE, f, 16, mix(PANEL, PURPLE, 0.14))
    txt(c, "result_tax()", 1338, 830, "M", 27, WHITE, f)
    txt(c, "a table of its own", 1800, 829, "r", 25, SOFT, f, 1)
    txt(c, "his tax credits, and the tax that he pays", 1338, 872, "r", 25, SOFT, a * ap(t, T("it is between", -0.1)))
    txt(c, "not in net_cf(t), the insurer’s cash flow", 1338, 912, "r", 25, SOFT, a * ap(t, T("not the", -0.1)))


def _fates():
    """when each of 1,000 contracts ends before 65, and how: 365 cancelled, 25 died, 610 reach the income. None if it
    does, and True if it would not at the cancellation rates of ordinary savings"""
    ends, total = [], dict(leave=0.0, die=0.0)
    for m in range(T0):
        for k in total:
            n0 = round(total[k])
            total[k] += 1000 * S[k][m]
            ends += [(m, k)] * (round(total[k]) - n0)
    f = [None] * 1000
    order = np.random.default_rng(65).permutation(1000)
    for i, e in zip(order, ends):
        f[i] = e
    more = set(order[len(ends) : 1000 - round(1000 * RUN["savings"]["l"])].tolist())
    return f, more


FATE, MORE = _fates()
GONE = {k: [sum(1 for e in FATE if e and e[1] == k and e[0] < m) for m in range(T0 + 1)] for k in ("leave", "die")}


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand contracts")
    q = a * ap(t, t0 + 0.2)
    four, few, bef, six, sav, would = (
        T(w, -0.1)
        for w in ("four percent", "and fewer", "Before the", "Six hundred", "At the rates", "fewer than four")
    )
    mi = month_at(t, [(four, 0), (T("first year", 0.4), 12), (few, 12), (bef, 60), (T("twenty-five die", 0.7), T0)])
    k = int(mi)
    fin = io(P(t, six, six + 0.8))
    gone = io(P(t, would, would + 0.9))
    for i in range(1000):
        x, y = 107 + i % 50 * 22, 246 + i // 50 * 22
        e = ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        m, how = FATE[i] or (T0 + 1, None)
        u = clamp((mi - m) / (5 if m < 130 else 14))
        if u <= 0:
            r, col = 7.5 + 1.5 * fin, mix(WHITE, TEAL, fin)
            g = gone if i in MORE else 0
            circ(c, x, y, r, col, a * e * (1 - g))
            circ(c, x, y, 7.5, PINK, a * g, 2.5)
        elif how == "leave":
            circ(c, x, y, 7.5, mix(PINK, DIM, P(u, 0.3, 1) * 0.72), a * lerp(1, 0.5, P(u, 0.3, 1)))
        else:
            circ(c, x, y, 7.5, BLUE, a * lerp(1, 0.9, P(u, 0.3, 1)))
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(AGE0 + k // 12), 1824, 146, "b", 72, WHITE, q, 1)
    lp, dd = GONE["leave"][k], GONE["die"][k]
    for j, (n, l, v, col, tt) in enumerate(
        (
            (
                "In force",
                "make it to the income" if fin > 0.5 else "on the way to 65",
                1000 - lp - dd,
                mix(WHITE, TEAL, fin),
                t0 + 0.4,
            ),
            ("Cancelled", "paid the account", lp, PINK, four),
            ("Died", "the account to the family", dd, BLUE, four),
        )
    ):
        f = a * ap(t, tt)
        y = 232 + j * 152
        card(c, 1254, y, 570, 134, col, f, 18, mix(PANEL, col, 0.22 * (fin if j == 0 else 0)))
        txt(c, n, 1288, y + 60, "s", 38, WHITE, f)
        txt(c, l, 1288, y + 102, "r", 28, SOFT, f)
        txt(c, f"{v:,}", 1792, y + 91, "b", 70, col, f, 1)
    # the model's cancellation rates, and its comparison with ordinary savings
    X, kh, Z = (lambda i: 190 + i * 41.5), 17, 926
    f = a * ap(t, T("In the model"))
    line(c, 180, Z, 1236, Z, MUTED, f, 2)
    txt(c, "Cancelled each year, % of the contracts in force", 180, 728, "s", 28, WHITE, f)
    for i, (r, r2) in enumerate(zip(S["lapse"], RUN["savings"]["lapse"])):
        s = four + 0.05 if i == 0 else few + (i - 1) * 0.03
        h, h2 = r * 100 * kh * out(P(t, s, s + 0.5)), r2 * 100 * kh * out(P(t, sav + i * 0.02, sav + 0.5 + i * 0.02))
        rect(c, X(i), Z - h2, 33, h2, SOFT, a * P(t, sav, sav + 0.3) * 0.9, 4, 2.5)
        rect(c, X(i), Z - h, 33, h, PINK, a * (1 if i == min(24, k // 12) and t > six else 0.6), 4)
        if i in (0, 5, 10, 20):
            s_ = f"{r * 100:g}%"
            txt(
                c,
                s_,
                X(i) + 16,
                Z - r * 100 * kh - 10,
                "b",
                25,
                WHITE,
                a * ap(t, s + 0.3) * (1 - P(t, sav, sav + 0.3)),
                0.5,
            )
            txt(c, f"{r2:.0%}", X(i) + 16, Z - r2 * 100 * kh - 10, "b", 25, SOFT, a * ap(t, sav + 0.4), 0.5)
        if i % 5 == 0:
            txt(c, str(AGE0 + i), X(i) + 16, Z + 35, "r", 24, MUTED, f, 0.5)
    txt(c, "age", 166, Z + 35, "r", 24, MUTED, f, 1)
    f = a * ap(t, sav)
    card(c, 1254, 706, 570, 256, SOFT, f, 18, INK)
    txt(c, "At the rates of ordinary savings", 1288, 756, "s", 30, WHITE, f)
    txt(c, "There, no tax keeps people in.", 1288, 796, "r", 25, SOFT, f)
    txt(c, "An added run, with krlib’s rates.", 1288, 830, "r", 24, MUTED, f)
    g = a * ap(t, would)
    txt(c, "make it", 1288, 926, "s", 34, TEAL, g)
    txt(c, f"{round(1000 * RUN['savings']['l'])}", 1792, 926, "b", 78, TEAL, g, 1)
    txt(c, "krlib’s assumptions: no figures by year are public", 1236, 768, "r", 24, MUTED, a * ap(t, few), 1)


def s_rate(c, t, a, t0):
    T = lambda w, d=0: at("rate", w, d)
    head(c, t, a, t0, "The results", "What could change his income?")
    q = a * ap(t, t0 + 0.2)
    ab, th, mn, tw_, gr, se, rest = (
        T(w, -0.1)
        for w in (
            "Above all",
            "At three",
            "At the guaranteed",
            "The rate works",
            "it grows",
            "and it sets",
            "Next to that",
        )
    )
    cols = (("minimum", "the minimum", mn), ("base", "2.15%", t0 + 0.4), ("three", "3%", th))
    # the same rate moves two things: the account, and the income that it buys
    for j, (l, key, kh, y0, col, s1) in enumerate(
        (
            ("The account at 65", "fund", 190 / RUN["three"]["fund"], 500, LIME, gr),
            ("The income it buys, a month", "inc", 268 / RUN["three"]["inc"], 892, TEAL, se),
        )
    ):
        hot = ap(t, s1, 0.4) * (1 - ap(t, se if j == 0 else rest, 0.4) * 0.6)
        rect(c, 84, y0 - (268 if j == 0 else 336), 950, 284 if j == 0 else 352, mix(PANEL, col, 0.2), a * hot * 0.8, 18)
        txt(c, l, 104, y0 - (232 if j == 0 else 300), "s", 30, col, q)
        line(c, 104, y0, 1014, y0, MUTED, q, 2)
        for i, (k, _, s) in enumerate(cols):
            v = RUN[k][key]
            g = a * ap(t, s + 0.15 * j)
            h = v * kh * out(P(t, s + 0.15 * j, s + 0.15 * j + 0.7))
            x = 300 + i * 242
            rect(c, x, y0 - h, 206, h, col, a * (1 if k == "base" else 0.72), 6)
            s_ = f"₩{v / 1e6:.1f}m" if j == 0 else won(v)
            txt(c, s_, x + 103, y0 - h + 42, "b", 34, INK, g, 0.5)
            if j:
                each = a * ap(t, se + 0.5)
                txt(c, f"{won(1e6 * v / RUN[k]['fund'])} for", x + 103, y0 - 40, "r", 24, INK, each, 0.5)
                txt(c, "every million", x + 103, y0 - 12, "r", 24, INK, each, 0.5)
            if k != "base":
                txt(
                    c,
                    f"{'+' if v > RUN['base'][key] else '−'}{abs(v / RUN['base'][key] - 1):.0%}",
                    x + 103,
                    y0 - v * kh - 14,
                    "b",
                    34,
                    WHITE,
                    a * ap(t, s1 + 0.2),
                    0.5,
                )
    for i, (k, l, s) in enumerate(cols):
        g = a * ap(t, s)
        txt(c, l, 403 + i * 242, 932, "s", 28, WHITE, g, 0.5)
        txt(
            c,
            {"minimum": "1.25% to 0.5%", "base": "as in the video", "three": "all the way"}[k],
            403 + i * 242,
            964,
            "r",
            24,
            SOFT,
            g,
            0.5,
        )
    txt(c, "The rate", 104, 932, "s", 28, WHITE, a * ap(t, ab))
    # the same change beside three others
    f = a * ap(t, ab)
    x0, xc, kk = 1120, 1500, 8.0
    txt(c, "The change in his income", x0, 262, "s", 32, WHITE, f)
    line(c, xc, 290, xc, 900, MUTED, f, 2)
    rows = (
        ("The interest rate", "", ("minimum", "three"), ab + 0.2),
        ("A woman in his place", "Projection[2]", ("woman",), rest),
        ("A newer life table", "Projection[7]", ("newer",), rest + 0.25),
        ("Twenty years guaranteed", "an added run", ("twenty",), rest + 0.5),
    )
    for j, (l, src, ks, s) in enumerate(rows):
        g = a * ap(t, s)
        y = 306 + j * 152
        txt(c, l, x0, y + 30, "s", 29, WHITE, g)
        txt(c, src, 1824, y + 30, "m" if "[" in src else "r", 24, MUTED, g, 1)
        rect(c, x0, y + 50, 704, 56, LINE, g * 0.3, 6)
        for k in ks:
            d = 100 * (RUN[k]["inc"] / INC - 1)
            s_ = {"minimum": mn, "three": th}.get(k, s) + 0.1
            w = abs(d) * kk * out(P(t, s_, s_ + 0.7))
            col = TEAL if d > 0 else PINK
            rect(c, xc if d > 0 else xc - w, y + 50, w, 56, col, a, 5)
            lab = f"{'+' if d > 0 else '−'}{abs(d):.0f}%"
            g = a * ap(t, s_ + 0.3)
            if abs(d) > 20:
                txt(c, lab, xc + (w - 14 if d > 0 else 14 - w), y + 90, "b", 34, INK, g, 1 if d > 0 else 0)
            else:
                txt(c, lab, xc - w - 14, y + 90, "b", 34, PINK, g, 1)
    line(c, xc, 356, xc, 412, INK, f * 0.5, 2)
    txt(c, "A rate of 3%, the minimum and twenty years guaranteed", 1824, 932, "r", 24, MUTED, a * ap(t, th), 1)
    txt(c, "are added runs, not part of krlib.", 1824, 964, "r", 24, MUTED, a * ap(t, th), 1)


YR = {k: [sum(S[k][12 * i : 12 * i + 12]) for i in range(N // 12)] for k in ("prems", "incs", "db", "sv", "exp", "net")}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    n = len(YR["net"])
    X0, BW, Z, kk = 210, 1614 / n, 472, 196 / 6e6
    X = lambda i: X0 + i * BW
    t1, t2, t3, t4 = T("For twenty", 0.2), T("and more"), T("Then come", -0.1), T("and then fading", -0.2)
    tot, o, intr = T("In total", -0.1), T("and a hundred", -0.1), T("Interest", -0.1)
    line(c, X0, Z, X(n), Z, MUTED, q, 2)
    for v in (6, 4, 2, 0, -2, -4):
        y = Z - v * 1e6 * kk
        line(c, X0, y, X(n), y, LINE, q * (v != 0), 1.2)
        txt(c, f"{'−' if v < 0 else ''}₩{abs(v)}m" if v else "0", X0 - 14, y + 8, "r", 24, MUTED, q, 1)
    for i in range(n):
        x, w = X(i) + 2, BW - 4
        g = lambda s, d, j=i: out(P(t, s + j * d, s + j * d + 0.5))
        h = YR["prems"][i] * kk * g(t1, 0.06)
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        y = Z
        inc = g(t3 + 0.2, 0.09, i - 25) if 25 <= i < 35 else g(t4, 0.03, i - 35) if i >= 35 else 0
        for v, col, e in (
            (YR["incs"][i], TEAL, inc),
            (YR["sv"][i], PINK, g(t2, 0.05)),
            (YR["db"][i], BLUE, g(t2 + 0.2, 0.05)),
            (YR["exp"][i], RED, g(t2 + 0.4, 0.05) if i < 25 else inc),
        ):
            v *= kk * e
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - (1 if v > 3 else 0)), col, a, 2 if v > 4 else 0)
            y += v
    nt = [(X(i) + BW / 2, Z - YR["net"][i] * kk) for i in range(n)]
    p = (P(t, t2 + 0.6, t2 + 2.4) * 24 + P(t, t3 + 0.3, t3 + 1.3) * 10 + P(t, t4, t4 + 1.5) * (n - 35)) / (n - 1)
    poly(c, nt, INK, a * 0.7, 9, p)
    poly(c, nt, WHITE, a, 4.5, p)
    x = X0
    for l, col, s in (
        ("Premiums", AMBER, t1),
        ("To those who cancel", PINK, t2),
        ("On death", BLUE, t2 + 0.3),
        ("Expenses", RED, t2 + 0.5),
        ("Net", WHITE, t2 + 0.7),
        ("Income", TEAL, t3 + 0.2),
    ):
        e = a * ap(t, s)
        rect(c, x, 225, 24, 24, col, e, 5) if l != "Net" else line(c, x, 237, x + 26, 237, col, e, 6)
        txt(c, l, x + 38, 247, "s", 29, WHITE, e)
        x += tw(l, "s", 29) + 84
    for g in range(40, 121, 10):
        txt(c, str(g), X(g - 40) + BW / 2, 656, "r", 24, mix(MUTED, WHITE, 0), q, 0.5)
    txt(c, "age", X0 - 14, 656, "r", 24, MUTED, q, 1)
    # the whole contract in two bars
    f = a * ap(t, tot)
    M = D["total"]
    gin, gout = M["prems"], M["out"]
    outs = [(M[k_], col) for k_, col in (("incs", TEAL), ("sv", PINK), ("db", BLUE), ("exp", RED))]
    x0, k = 460, 1364 / gout
    y1, y2, h = 706, 792, 64
    for l, v, y, s in (("In", gin, y1, tot), ("Out", gout, y2, o)):
        g = a * ap(t, s)
        txt(c, l, 96, y + 45, "s", 34, WHITE, f)
        txt(c, won(v), x0 - 24, y + 46, "b", 37, WHITE, g, 1)
    x1, x2 = x0 + gin * k, x0 + gout * k
    rect(c, x0, y1, gin * k * out(P(t, tot, tot + 0.7)), h, AMBER, a, 5)
    e = out(P(t, o, o + 0.8))
    x = x0
    for v, col in outs:
        rect(c, x, y2, max(0, v * k * e - 2), h, col, a, 5)
        if v > 1e7:
            s_ = f"₩{v / 1e6:.1f} million" + (" of income" if col == TEAL else "")
            txt(c, s_, x + 18, y2 + 43, "s", 31 if v > 5e7 else 24, INK, a * ap(t, o + 0.5))
        x += v * k * e
    g = a * ap(t, intr)
    hatch(c, x1 + 3, y1, x2 - x1 - 3, h, LIME, g)
    rect(c, x1 + 3, y1, x2 - x1 - 3, h, LIME, g, 5, 2.5)
    txt(c, f"{won(gout - gin)} from interest", (x1 + x2) / 2, y1 + 43, "b", 32, LIME, g, 0.5)
    g = a * ap(t, T("to cover", -0.1))
    s_ = f"At 2.15% a year it does, and ₩{D['left'] / 1e6:.1f} million is left for the insurer, in the money of the first day."
    txt(c, s_, 96, 916, "s", 29, LIME, g)
    txt(c, "Projection[1]: expected amounts for one contract, by year", 96, 964, "r", 25, MUTED, q)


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
            ("Pension_KR_S", "the model", "the model"),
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
    txt(c, "krlib/products/pension_savings", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "payout"), ("The model", "model", "repeat"), ("The results", "thousand", "cash")],
)
