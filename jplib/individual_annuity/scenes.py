"""Individual Annuity explainer: the product, and the Annuity_JP_S model of jplib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premiums, lime the fund and its interest, teal the income, pink what a
# cancellation pays, blue money paid on death, red charges and expenses, white the contracts in force. Purple is the
# income for life, and the people alive.
D = film.data
S = D["1"]  # the contract of the video, one value per month
L9 = D["9"]  # the same contract, with an income for life
M = D["made"]  # where the fund at 65 comes from
T0, B, PREM, AGE0 = S["T"], S["B"], S["prem_pp"], S["age0"]  # the income starts in month 420, when he is 65
NP, K, GAP_Y = int(S["term"]), int(S["k"]), int(S["gap"])  # 30 premiums, 10 payments, 5 years between them
PAID, GOT = PREM * NP, B * K
NET = M["prem"] - M["load"]
yen = lambda v, d=0: f"{'−' if v < 0 else ''}¥{abs(v):,.{d}f}"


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


def house(c, x, y, s, col, a):
    """a house, s = width, (x, y) = bottom left"""
    if a < 0.004:
        return
    p = skia.Path()
    for i, (u, v) in enumerate(((0, -0.5), (0.5, -0.95), (1, -0.5), (0.88, -0.5), (0.88, 0), (0.12, 0), (0.12, -0.5))):
        (p.lineTo if i else p.moveTo)(x + u * s, y + v * s)
    p.close()
    c.drawPath(p, pt(col, a))
    c.drawPath(p, pt(col, a, s * 0.06))
    rect(c, x + s * 0.41, y - s * 0.3, s * 0.18, s * 0.3, INK, a * 0.75, 3)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "Japan", 104, 236 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Individual", "Annuity")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 412 + i * 180 + 30 * (1 - v), "b", 176, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 728 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "jplib · Annuity_JP_S", 104, 806 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # thirty premiums, five years of waiting, ten payments: one bar a year, to scale
    Y, k = 790, 0.00072
    X = lambda i: 1040 + i * 17.8
    line(c, 1020, Y, 1850, Y, MUTED, a * ap(t, 0.5), 3)
    s0, s1 = T("turns years"), T("into an income")
    for i in range(NP):
        h = PREM * k * out(P(t, s0 + i * 0.045, s0 + i * 0.045 + 0.5))
        rect(c, X(i), Y - h, 13, h, AMBER, a, 3)
    for j in range(K):
        x = X(NP + GAP_Y + j)
        land = s1 + 0.55 + j * 0.13
        h = B * k * out(P(t, land, land + 0.6))
        rect(c, x, Y - h, 13, h, TEAL, a, 3)
        for n in range(3):
            p0, p1 = (X(3 * j + n) + 6, Y - PREM * k), ((X(3 * j) + x) / 2, 230)
            v = P(t, land - 1.0 + n * 0.1, land + n * 0.1)
            fly(c, p0, p1, (x + 6, Y - B * k), v, 7, mix(AMBER, TEAL, P(t, land - 0.6, land)), a)
    txt(c, "Pay in, year after year", X(0), Y + 54, "s", 34, AMBER, a * ap(t, s0 + 0.2))
    txt(c, "Income", X(45) - 5, Y + 54, "s", 34, TEAL, a * ap(t, s1 + 0.5), 1)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Thirty years in, ten years out")
    q = a * ap(t, t0 + 0.2)
    Y, k = 872, 0.00077
    X = lambda i: 150 + i * 37
    gets, signs = T("he gets"), T("It is all")
    g = month_at(
        t,
        [
            (T("Every year"), 0),
            (T("For five"), 30),
            (T("he pays nothing"), 31),
            (T("Then, from", 0.3), 35),
            (gets, 35),
            (T("for ten years", 0.9), 44.4),
        ],
    )
    line(c, 130, Y, 1824, Y, MUTED, q, 2)
    for i in range(0, 50, 5):
        txt(c, str(AGE0 + i), X(i) + 14, Y + 38, "r", 25, MUTED, q, 0.5)
    txt(c, "age", 130, Y + 38, "r", 25, MUTED, q, 1)
    txt(c, "one bar = one year, all at the same scale", X(0), Y + 82, "r", 25, MUTED, a * ap(t, T("Every year", 0.8)))
    started = P(t, T("Every year", -0.2), T("Every year", 0.3))
    lift = io(P(t, gets - 0.15, gets + 0.75))
    for i in range(NP + GAP_Y + K):
        v, col = (PREM, AMBER) if i < NP else (B, TEAL) if i >= NP + GAP_Y else (0, AMBER)
        e = started if i == 0 else lift if i == NP + GAP_Y else out(clamp((g - i) * 1.6 + 0.6))
        if i > NP + GAP_Y and t < gets + 0.6:
            e = 0
        rect(c, X(i), Y - v * k * e, 29, v * k * e, col, a, 4)
    # he walks on the premiums, down to the ground, and the first payment lifts him up
    up = PREM * k * started * (1 - io(P(g, 29.5, 30.3))) + B * k * lift
    f = a * ap(t, T("a man"))
    px = X(min(g, NP + GAP_Y + K - 1)) + 14
    person(c, px, Y - up - 4, 92, WHITE, f)
    txt(c, str(AGE0 + int(g + 0.02)), px, Y - up - 108, "b", 34, WHITE, f, 0.5)
    fixed = ap(t, signs)
    f = a * ap(t, T("he pays a hundred"))
    txt(c, f"{yen(PREM)} a year", X(0), 462, "b", 62, AMBER, f)
    txt(c, "30 premiums", X(0), 510, "r", 34, SOFT, f)
    lock(c, X(0) + tw(f"{yen(PREM)} a year", "b", 62) + 46, 446, 38, AMBER, a * fixed)
    f = a * ap(t, T("he pays nothing"))
    for n, s in enumerate(("no premiums,", "still growing")):
        txt(c, s, X(32) + 10, 664 + n * 36, "s", 26, LIME, f * (ap(t, T("and the money")) if n else 1), 0.5)
    f = a * ap(t, T("he gets six", 0.3))
    txt(c, f"{yen(B)} a year", X(35) - 28, 462, "b", 62, TEAL, f, 1)
    txt(c, "10 payments", X(35) - 28, 510, "r", 34, SOFT, f, 1)
    lock(c, X(35) - 28 - tw(f"{yen(B)} a year", "b", 62) - 44, 446, 38, TEAL, a * fixed)
    f = a * fixed
    txt(c, "Both are fixed on the day he signs", X(0), 300, "s", 40, WHITE, f)


def s_tax(c, t, a, t0):
    T = lambda w, d=0: at("tax", w, d)
    head(c, t, a, t0, "Why people buy it", "A tax deduction of its own")
    f = a * ap(t, t0 + 0.25)
    for i in range(4):
        col = mix(DIM, TEAL, ap(t, T("a quarter", 0.1)) if i == 0 else 0)
        house(c, 104 + i * 150, 396, 112, col, f * (1 if i == 0 else 0.6))
    txt(c, "23.2%", 720, 346, "b", 76, TEAL, a * ap(t, T("a quarter")))
    txt(c, "of households", 720, 390, "r", 31, SOFT, a * ap(t, T("a quarter")))
    txt(c, "Japan Institute of Life Insurance, 2024 survey", 104, 442, "r", 24, MUTED, f)
    f = a * ap(t, T("One reason"))
    txt(c, "Deductions from taxable income", 96, 546, "s", 34, WHITE, f)
    own = P(t, T("the premiums have"), T("the premiums have", 0.5))
    for i, (s, h) in enumerate(
        (("Life insurance", 78), ("Medical and care insurance", 78), ("Individual annuities", 172))
    ):
        y = 576 + i * 94
        g = f * ap(t, T("One reason", 0.2 + i * 0.12))
        hot, dim = (own, 0) if i == 2 else (0, own)
        rect(c, 96, y, 820, h, mix(PANEL, AMBER, 0.2 * hot), g * (1 - 0.35 * dim), 14)
        rect(c, 96, y, 820, h, mix(LINE, AMBER, hot), g * (1 - 0.35 * dim), 14, 2.5)
        txt(c, s, 128, y + 51, "s", 34, WHITE, g * (1 - 0.45 * dim))
    txt(c, "up to ¥40,000 a year", 128, 576 + 188 + 128, "b", 54, AMBER, a * ap(t, T("a deduction")))
    # the rules, and how the contract of the video meets them
    f = a * ap(t, T("But the contract"))
    x, w = 990, 834
    card(c, x, 236, w, 700, LINE, f, 20)
    txt(c, "To qualify", x + 40, 306, "s", 40, WHITE, f)
    txt(c, "this contract", x + w - 46, 306, "r", 29, MUTED, f, 1)
    for i, (l1, l2, v, n, w_) in enumerate(
        (
            ("Premiums", "for 10 years or more", "30", "years", "at least ten"),
            ("The income starts", "at 60 or later", "65", "at", "an income that"),
            ("The income lasts", "10 years or more", "10", "years", "and lasts"),
        )
    ):
        y = 342 + i * 152
        s = T(w_)
        g = f * lerp(0.35, 1, P(t, s, s + 0.3))
        rect(c, x + 28, y, w - 56, 132, INK, f * 0.8, 14)
        rect(c, x + 28, y, w - 56, 132, TEAL, a * ap(t, s), 14, 2.5)
        circ(c, x + 92, y + 66, 32, mix(DIM, TEAL, P(t, s, s + 0.3)), g)
        check(c, x + 92, y + 66, 15, INK, g, P(t, s + 0.1, s + 0.45), 6)
        txt(c, l1, x + 152, y + 58, "s", 36, WHITE, g)
        txt(c, l2, x + 152, y + 101, "r", 31, SOFT, g)
        g = a * ap(t, s + 0.35)
        xn = x + w - 62
        if n == "years":
            txt(c, n, xn, y + 88, "r", 31, SOFT, g, 1)
            xn -= tw(n, "r", 31) + 12
        txt(c, v, xn, y + 88, "b", 68, TEAL, g, 1)
        if n == "at":
            txt(c, n, xn - tw(v, "b", 68) - 12, y + 88, "r", 31, SOFT, g, 1)
    f = a * ap(t, T("or more", 0.1))
    note = ("It must also be paid to the policyholder or the spouse,", "and that person must be the one insured.")
    wrap(c, note, x + 40, 850, "r", 28, SOFT, f)


def s_fund(c, t, a, t0):
    T = lambda w, d=0: at("fund", w, d)
    head(c, t, a, t0, "How it works", "What happens to the money")
    ex, fu, di, st, en = (T(w, -0.1) for w in ("Six and", "The rest", "If he dies", "Anything more", "By sixty-five"))
    back = 1 - P(t, en - 0.2, en + 0.2)
    f = a * ap(t, t0 + 0.2)
    u = month_at(t, [(fu + 0.3, 0), (di, 240), (en, 240), (en + 2.6, T0)])
    dead = ap(t, T("dies"), 0.4) * back
    # each premium: 6.5% to expenses, the rest into the fund
    x, y, w, h = 320, 430, 320, 420
    cx = x + w / 2
    flow = (1 - P(t, di - 0.3, di)) * P(t, fu, fu + 0.3) + P(t, en, en + 0.3) * (u < NP * 12)
    for part in ("line", "dots"):
        g = f if part == "line" else a * flow
        pipe(c, [(396, 284), (cx, 284), (cx, 440)], t, AMBER, g, 4, 0.7, 8, part)
        g = a * ap(t, ex) * (1 if part == "line" else max(flow, t < fu))
        pipe(c, [(cx, 284), (640, 284)], t, RED, g, 3, 0.7, 7, part)
    card(c, 96, 236, 300, 96, AMBER, f, 14, INK)
    txt(c, "Premium", 120, 274, "r", 27, SOFT, f)
    txt(c, f"{yen(PREM)} a year", 120, 314, "s", 32, AMBER, f)
    g = a * ap(t, ex)
    card(c, 640, 236, 346, 96, RED, g, 14, INK)
    txt(c, "Expenses, 6.5%", 664, 274, "r", 27, SOFT, g)
    txt(c, f"{yen(M['load'] / NP)} a year", 664, 314, "s", 32, RED, g)
    k = 372 / M["fund"]
    i = int(u)
    fund = lerp(S["fund"][i], S["fund"][min(i + 1, T0)], u - i)
    c.drawPath(cup(x, y, w, h), pt(INK, f * 0.6))
    liquid(c, x, y, w, h, fund * k, t, f, LIME)
    liquid(c, x, y, w, h, min(u / 12, NP) * NET / NP * k, t, f, AMBER)
    c.drawPath(cup(x, y, w, h), pt(SOFT, f * 0.85, 5, True))
    g = a * ap(t, fu)
    txt(c, "Age", 96, 566, "r", 30, MUTED, g)
    txt(c, str(AGE0 + int(u / 12 + 1e-6)), 92, 664, "b", 104, WHITE, g)
    txt(c, "The fund", x, 902, "s", 31, LIME, g)
    txt(c, yen(fund), x + w, 902, "s", 31, WHITE, g, 1)
    g = a * ap(t, T("and earns")) * (1 - P(t, di - 0.2, di + 0.1))
    txt(c, "+1%", 672, 590, "b", 68, LIME, g)
    txt(c, "interest a year", 672, 634, "r", 30, SOFT, g)
    # one of four dies at 50: what he paid goes to his family, and the rest stays with the other three
    stay = ap(t, T("for those who")) * back
    for j in range(4):
        col = mix(WHITE, BLUE, dead) if j == 0 else mix(WHITE, LIME, stay)
        person(c, 114 + j * 48, 850, 86, col, a * ap(t, fu + j * 0.06) * (1 - 0.35 * dead * (j == 0)))
    cross(c, 114, 808, 24 * dead, RED, a * dead, 5)
    g = a * ap(t, T("his family")) * back
    pipe(c, [(x + w + 4, 530), (700, 530)], t, BLUE, g, 2, 1.1, 7)
    card(c, 700, 432, 286, 196, BLUE, g, 16, INK)
    txt(c, "To his family", 724, 478, "s", 30, WHITE, g)
    txt(c, yen(S["paid"][240]), 724, 535, "b", 44, BLUE, g)
    txt(c, "his 20 premiums,", 724, 576, "r", 27, SOFT, g)
    txt(c, "without interest", 724, 608, "r", 27, SOFT, g * ap(t, T("without")))
    g = a * ap(t, T("stays in")) * back
    card(c, 700, 652, 286, 146, LIME, g, 16, INK)
    txt(c, "Stays in the fund", 724, 698, "s", 30, WHITE, g)
    txt(c, yen(S["fund"][240] - S["paid"][240]), 724, 756, "b", 44, LIME, g)
    # the same thing in yen, over the 35 years
    x0, ww = 1060, 532
    k = ww / M["fund"]
    grown = T("has grown", -0.2)
    rows = (
        ("He pays in", "", M["prem"], 0, AMBER, t0 + 0.5, ""),
        ("Expenses", "6.5%", -M["load"], M["prem"], RED, ex, ""),
        ("Interest", "1% a year", M["interest"], NET, LIME, T("and earns"), "+"),
        ("Left by those who died", "", M["left"], NET + M["interest"], BLUE, st, "+"),
        ("In the fund at 65", "", M["fund"], 0, LIME, grown, ""),
    )
    for j, (l, n, v, base, col, s, sign) in enumerate(rows):
        g = a * ap(t, s)
        yy = 236 + j * 138 + (20 if j == 4 else 0)
        txt(c, l, x0, yy + 34, "s", 33, WHITE, g)
        txt(c, n, x0 + tw(l, "s", 33) + 18, yy + 34, "r", 28, MUTED, g)
        rect(c, x0, yy + 54, ww, 44, LINE, g * 0.35, 5)
        e = out(P(t, s + 0.1, s + 0.8))
        if j < 4 and base:
            line(c, x0 + base * k, yy - 40, x0 + base * k, yy + 54, MUTED, g * 0.8, 2, [4, 7])
        rect(c, x0 + (base if v > 0 else base + v * e) * k, yy + 54, max(4, abs(v) * k) * e, 44, col, a, 4)
        txt(c, f"{sign}{yen(v)}", 1824, yy + 90, "b", 40, col, g, 1)
    line(c, x0, 236 + 4 * 138 - 6, 1824, 236 + 4 * 138 - 6, MUTED, a * ap(t, grown), 2)
    txt(c, "6.5% is the model’s assumption, set to match a published example.", x0, 958, "r", 24, MUTED, a * ap(t, ex))


def s_cancel(c, t, a, t0):
    T = lambda w, d=0: at("cancel", w, d)
    head(c, t, a, t0, "How it works", "If he cancels")
    y1, ch, ce, gr = (T(w, -0.1) for w in ("In the first", "A charge", "And there is", "The growth"))
    # the picture starts with two years, then steps back to 13, and to all 35
    z1, z2 = io(P(t, ch - 0.1, ch + 1.3)), io(P(t, ce - 0.1, ce + 1.5))
    scale = lambda v: math.exp(lerp(lerp(math.log(v[0]), math.log(v[1]), z1), math.log(v[2]), z2))
    U, V = scale((24, 156, T0)), scale((0.4e6, 2.5e6, 6.6e6))
    x0, xr = 190, 1140
    X = lambda m: x0 + m / U * (xr - x0)
    Y = lambda v: 896 - v / V * 580
    f = a * ap(t, t0 + 0.2)
    m = month_at(
        t,
        [
            (T("And if"), 0),
            (y1 + 0.2, 11),
            (y1 + 1.5, 11.99),
            (ch, 12),
            (T("away", 0.2), 130),
            (ce, 138),
            (T("than he has", 0.3), T0),
        ],
    )
    i = int(m)
    line(c, x0, 896, xr, 896, MUTED, f, 2)
    txt(c, "0", 174, 904, "r", 25, MUTED, f, 1)
    for v in [1e5 * j for j in range(1, 5)] + [1e6 * j for j in range(1, 7)]:
        g = f * P(Y(v), 300, 320) * (1 - P(V, 0.6e6, 1.2e6) * (v < 1e6))
        line(c, x0, Y(v), xr, Y(v), LINE, g, 1.5)
        txt(c, f"¥{v / 1e6:.0f}m" if v >= 1e6 else f"¥{v / 1e3:.0f}k", 174, Y(v) + 8, "r", 25, MUTED, g, 1)
    for g in range(30, 66):
        d = 1 if g % 5 == 0 else 1 - P(U, 30, 50)
        txt(c, str(g), X((g - 30) * 12), 934, "r", 25, MUTED, f * d * (1 - P(X((g - 30) * 12), xr + 2, xr + 30)), 0.5)
    txt(c, "age", x0 - 34, 934, "r", 25, MUTED, f, 1)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(178, 290, xr + 16, 912))
    us = sorted(set(range(0, i + 1, 3)) | {v for v in (11, 12, 120, 148, 149, i) if v <= i})
    at_ = lambda k, v: [(X(j), Y(S[k][min(j, 419 if k == "cash" else T0)])) for j in v]
    low, top = [j for j in us if j <= 120], [j for j in us if j >= 149]
    area(c, at_("fund", low), at_("cash", low), RED, a * 0.32)
    area(c, at_("fund", top), at_("paid", top), LIME, a * lerp(0.16, 0.36, ap(t, gr)))
    for k, col, w in (("paid", AMBER, 12), ("fund", LIME, 5), ("cash", PINK, 5)):
        p = at_(k, us)
        poly(c, p, col, a * (0.75 if k == "paid" else 1), w)
        circ(c, *p[-1], 8, col, f)
    c.restore()
    xl = x0
    for l, col in (("Paid in", AMBER), ("The fund", LIME), ("What he gets", PINK)):
        line(c, xl, 260, xl + 34, 260, col, f, 7)
        txt(c, l, xl + 50, 271, "s", 31, WHITE, f)
        xl += tw(l, "s", 31) + 100
    g = a * ap(t, y1 + 0.3) * (1 - P(t, ch - 0.1, ch + 0.3))
    txt(c, "nothing for a year", X(11) - 14, 868, "s", 31, PINK, g, 1)
    g = a * ap(t, ch + 1.4) * (1 - P(t, ce - 0.2, ce + 0.2))
    txt(c, "The charge", 232, 466, "s", 36, RED, g)
    txt(c, "¥162,000 after one year,", 232, 510, "r", 30, SOFT, g)
    txt(c, "nothing after ten", 232, 550, "r", 30, SOFT, g * ap(t, T("to fade")))
    line(c, 366, 572, 452, 738, RED, g, 2.5)
    g = a * ap(t, T("he never"))
    wrap(c, ("Never more than", "he has paid in"), 838, 660, "s", 34, PINK, g)
    line(c, 940, 618, 940, 482, PINK, g, 2.5)
    g = a * ap(t, gr)
    txt(c, "Growth he would not get:", 800, 350, "r", 30, SOFT, g, 1)
    txt(c, f"{yen(S['fund'][408] - S['paid'][408])} at 64", 800, 394, "s", 36, LIME, g, 1)
    line(c, 818, 382, X(392), Y(5.72e6), LIME, g, 2.5)
    # the same in numbers
    x = 1206
    card(c, x, 236, 618, 712, LINE, f, 20)
    txt(c, "If he cancels", x + 32, 292, "s", 31, WHITE, f)
    txt(c, "paid in", x + 372, 292, "s", 30, AMBER, f, 1)
    txt(c, "gets back", x + 588, 292, "s", 30, PINK, f, 1)
    rows = (
        ("in year one", PREM, 0, y1 + 0.9),
        ("at 35", S["paid"][60], S["cash"][60], ch + 1.0),
        ("at 40", S["paid"][120], S["cash"][120], T("away")),
        ("at 50", S["paid"][240], S["cash"][240], T("he never", 0.2)),
        ("at 64", S["paid"][408], S["cash"][408], T("than he has", 0.2)),
    )
    for j, (l, v0, v1, s) in enumerate(rows):
        g = a * ap(t, s)
        y = 316 + j * 96
        line(c, x + 26, y, x + 592, y, LINE, f, 1.5)
        txt(c, l, x + 32, y + 60, "r", 31, WHITE, g)
        txt(c, yen(v0), x + 372, y + 60, "r", 32, AMBER, g, 1)
        txt(c, yen(v1), x + 588, y + 61, "b", 36, PINK, g, 1)
        u = (6, 60, 120, 240, 408)[j]
        if m >= u:
            circ(c, X(u), Y(v1), 10, INK, g)
            circ(c, X(u), Y(v1), 10, PINK, g, 4)
    g = a * ap(t, gr)
    rect(c, x + 20, 812, 578, 118, mix(PANEL, LIME, 0.2), g, 14)
    rect(c, x + 20, 812, 578, 118, LIME, g, 14, 2.5)
    txt(c, "If he waits", x + 40, 863, "s", 32, WHITE, g)
    txt(c, "in the fund at 65", x + 40, 904, "r", 28, SOFT, g)
    txt(c, yen(M["fund"]), x + 576, 888, "b", 48, LIME, g, 1)


def s_payout(c, t, a, t0):
    T = lambda w, d=0: at("payout", w, d)
    head(c, t, a, t0, "At sixty-five", "The fund becomes an income")
    f = a * ap(t, t0 + 0.2)
    words = ("The insurer", "and spreads", "With a little", "they come", "eighteen", "And they are", "If he dies")
    keep, sp, more, tot, pc, cert, dies = (T(w, -0.1) for w in words)
    X0, k, h = 356, 1366 / GOT, 78
    chg = D["basis"]["annuitisation_charge"] * M["fund"]
    part = (M["fund"] - chg) / K
    y1, y2, y3 = 232, 332, 432
    # the fund, less 1%
    txt(c, "The fund", 96, y1 + 50, "s", 35, LIME, f)
    cut = ap(t, keep)
    gone = io(P(t, sp + 0.3, sp + 1.7))
    w = M["fund"] * k * out(P(t, t0 + 0.3, t0 + 1.0))
    rect(c, X0, y1, w - chg * k, h, LIME, a * lerp(1, 0.25, gone), 6)
    rect(c, X0 + w - chg * k + 10 * cut, y1, chg * k, h, mix(LIME, RED, cut), f, 3)
    txt(c, "1%", X0 + w + 26, y1 + 54, "b", 44, RED, a * cut)
    # ten equal parts fly to the ten years from 65 to 74, and a little interest joins each
    grow = io(P(t, more + 0.2, more + 1.3))
    fam_ = T("go to his", -0.1)
    for j in range(K):
        x = 96 + j * 174.2
        cx = x + 80
        s = sp + 0.15 + j * 0.1
        v = io(P(t, s, s + 0.9))
        fam = ap(t, fam_ + (j - 3) * 0.07) if j > 2 else 0
        g = a * ap(t, T("becomes") + j * 0.05) * (1 - v)
        rect(c, x, 732, 160, 92, LINE, g * 0.25, 14)
        rect(c, x, 732, 160, 92, MUTED, g * 0.6, 14, 2)
        txt(c, str(AGE0 + NP + GAP_Y + j), cx, 866, "r", 29, MUTED, a * ap(t, T("becomes") + j * 0.05), 0.5)
        col = mix(TEAL, BLUE, fam)
        if v > 0:
            bx, by = lerp(X0 + j * part * k, x, v), lerp(y1, 732, v)
            bw, bh = lerp(part * k, 160, v), lerp(h, 92, v)
            rect(c, bx, by, bw, bh, mix(LIME, mix(PANEL, col, 0.24), v), a, 14 * v)
            rect(c, bx, by, bw, bh, mix(LIME, col, v), a, 14 * v, 2.5)
            txt(c, yen(lerp(part, B, grow)), cx, 789, "s", 31, WHITE, a * P(t, s + 0.8, s + 1.1), 0.5)
        up = ap(t, more + 0.1 + j * 0.04) * (1 - P(t, tot + 0.2, tot + 0.6))
        txt(c, f"+{yen(B - part)}", cx, 712 - 8 * up, "s", 29, LIME, a * up, 0.5)
    txt(
        c,
        "interest at 0.65% a year, until each is paid",
        96,
        660,
        "s",
        32,
        LIME,
        a * ap(t, more) * (1 - P(t, tot + 0.2, tot + 0.6)),
    )
    txt(c, yen(M["fund"]), X0 + 26, y1 + 54, "b", 44, mix(INK, WHITE, P(gone, 0.4, 0.6)), f * ap(t, T("becomes", -0.3)))
    # the ten together, against what he paid
    g = a * ap(t, tot)
    e = out(P(t, tot + 0.1, tot + 1.0))
    txt(c, "Ten payments", 96, y2 + 50, "s", 35, TEAL, g)
    rect(c, X0, y2, GOT * k * e, h, TEAL, a, 6)
    for j in range(1, K):
        if e * K > j:
            line(c, X0 + j * B * k, y2 + 56, X0 + j * B * k, y2 + h - 2, INK, a * 0.8, 3)
    txt(c, yen(GOT), X0 + 26, y2 + 52, "b", 44, INK, g * ap(t, tot + 0.3))
    g = a * ap(t, pc)
    txt(c, "He paid", 96, y3 + 50, "s", 35, AMBER, g)
    rect(c, X0, y3, PAID * k * out(P(t, pc, pc + 0.7)), h, AMBER, a, 6)
    txt(c, yen(PAID), X0 + 26, y3 + 54, "b", 44, INK, g * ap(t, pc + 0.2))
    xe = X0 + PAID * k
    line(c, xe, y2 - 6, xe, y3 + h, WHITE, g, 3, [6, 8])
    txt(c, f"+{GOT / PAID - 1:.0%}", (xe + X0 + GOT * k) / 2, y3 + 60, "b", 62, WHITE, a * ap(t, pc + 0.3), 0.5)
    # certain: to him while he lives, and then to his family
    died = ap(t, dies + 0.3, 0.5)
    for j in range(K):
        cx = 96 + j * 174.2 + 80
        fam = ap(t, fam_ + (j - 3) * 0.07) if j > 2 else 0
        person(c, cx, 716, 112, WHITE, a * ap(t, cert + 0.1 + j * 0.06) * (1 - (died if j > 2 else 0)))
        person(c, cx - 22, 716, 104, BLUE, a * fam)
        person(c, cx + 26, 716, 68, BLUE, a * fam)
    cross(c, 96 + 3 * 174.2 + 80, 664, 26, RED, a * ap(t, dies + 0.3) * (1 - P(t, fam_ - 0.3, fam_)), 7)
    for l, j0, j1, col, s in (
        ("3 payments to him", 0, 2, TEAL, T("after the third")),
        ("7 to his family", 3, 9, BLUE, T("the other seven")),
    ):
        g = a * ap(t, s)
        xa, xb = 96 + j0 * 174.2, 96 + j1 * 174.2 + 160
        line(c, xa, 890, xb, 890, col, g, 5)
        txt(c, l, (xa + xb) / 2, 933, "s", 35, col, g, 0.5)
    note = "each year as it falls due, or all at once at its value on that day"
    txt(c, note, 96 + 6 * 174.2 + 80, 970, "r", 26, MUTED, a * ap(t, T("go to his", 0.3)), 0.5)


CSVS = ("model_point_table", "mort_table", "mort_anchor_table", "lapse_table", "pricing_table", "expense_table")
CSVS += ("commute_factor_table",)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Annuity_JP_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("Annuity_JP_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.09, da + 0.55 + i * 0.09))
        y = 295 + i * 84
        card(c, 96, y, 400, 62, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 40, "m", 24, SOFT, f)
        pipe(
            c,
            [(498, y + 31), (570, y + 31), (640, 578)],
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
    txt(c, f"{D['points']} example contracts", 1180, 716, "r", 25, SOFT, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(
        (
            (1, "Income for ten years", "the contract in this video"),
            (5, "One sum instead", "the whole value taken at 65"),
            (6, "A smaller death benefit", "70% of the premiums paid"),
            (9, "Income for life", "at least ten payments"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 240 + i * 176
        pipe(c, [(1330, 578), (1390, 578), (1390, y + 80), (1450, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1450, y, 374, 160, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1476, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1476, y + 76, "s", 25, TEAL, f)
        txt(c, l2, 1476, y + 106, "r", 24, SOFT, f)
        N = 24
        k = P(t, mo, mo + 1.9) * N
        for j in range(N):
            rect(c, 1476 + j * 13.6, y + 122, 9.5, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)


MO = (12, T0)


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    l = S["l"]
    one = lambda *ks: [f"{sum(S[k][m] for k in ks):,.2f}" for m in MO]
    st = [
        (
            "pols_if(t)",
            "contracts still in force, out of 1 at the start",
            [f"{l[m]:.6f}" for m in MO],
            WHITE,
            "First, the",
        ),
        ("premiums(t)", "the yearly premium × the contracts in force", one("prem"), AMBER, "a premium in"),
        ('claims(t, "ANNUITY")', "the yearly payment × the contracts in force", one("inc"), TEAL, "a payment out"),
        (
            "expenses(t) + claim_expenses(t)",
            "keeping the contracts, and handling the claims",
            one("exp", "cexp"),
            RED,
            "Then expenses",
        ),
        ("commissions(t)", "2% of the premium, after 40% of the first one", one("comm"), RED, "and commission"),
        ('claims(t, "DEATH")', "the premiums paid so far × the deaths", one("db"), BLUE, "first deaths"),
        ('claims(t, "LAPSE")', "the surrender value × the cancellations", one("sv"), PINK, "then cancellations"),
        ("pols_if(t + 1)", "carried into the next month", [f"{l[m + 1]:.6f}" for m in MO], WHITE, "What is left"),
    ]
    on = [T(s[4], -0.1) for s in st]
    h2 = [a * ap(t, T("one with a premium", -0.1)), a * ap(t, T("one with an annuity", -0.1))]
    for m, x, f in zip(MO, (1012, 1242), h2):
        txt(c, f"t = {m}", x, 244, "M", 30, WHITE, f, 1)
    for i, (n, d, v, col, _) in enumerate(st):
        s0 = T("in the same", 0.1) + i * 0.16
        w = P(t, s0, s0 + 0.15) * (1 - P(t, s0 + 0.4, s0 + 1.1))  # a glance down the list first
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 7 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.4, 1, max(h, w))
        y = 262 + i * 88
        card(c, 96, y, 1168, 77, mix(LINE, col, max(h, w)), f, 13, mix(PANEL, col, 0.2 * max(act, w)))
        circ(c, 138, y + 38.5, 20, col, f * lerp(0.25, 1, max(h, w)))
        txt(c, str(i + 1), 138, y + 47, "s", 25, INK if max(h, w) > 0.5 else WHITE, f, 0.5)
        txt(c, n, 178, y + 34, "M", 26, WHITE, f)
        txt(c, d, 178, y + 64, "r", 24, SOFT, f)
        for x, s in zip((1012, 1242), v):
            zero = float(s.replace(",", "")) == 0
            txt(c, "–" if zero else s, x, y + 51, "b", 36, DIM if zero else col, f * h, 1)
    # the policy years that the two months open, month by month
    for j, (m, ttl) in enumerate(zip(MO, ("From 31 to 32", "From 65 to 66"))):
        y0 = 236 + j * 366
        up, col = j == 0, (AMBER, TEAL)[j]
        f = h2[j]
        txt(c, ttl, 1330, y0 + 26, "s", 34, WHITE, f)
        txt(c, "net cash flow of each month", 1330, y0 + 64, "r", 27, SOFT, f)
        z = y0 + (292 if up else 98)
        kk = 184 / abs(S["net"][T0])
        line(c, 1330, z, 1824, z, MUTED, f, 2)
        e = out(P(t, on[1 if up else 2], on[1 if up else 2] + 0.7))
        for q in range(12):
            x = 1334 + q * 41.2
            v = S["net"][m + q]
            g = e if q == 0 else ap(t, on[7] + 0.1 + q * 0.08)
            hh = max(4, abs(v) * kk) * g
            rect(c, x, z - hh if v > 0 else z, 32, hh, col if q == 0 else RED, a * (g > 0), 3)
        g = a * ap(t, on[7] - 0.1)
        v = S["net"][m]
        yy = z - 92 if up else z + 110
        txt(c, ("+" if v > 0 else "") + yen(v), 1400, yy, "b", 54, col, g)
        txt(
            c,
            "then only expenses and exits" if up else "then only expenses",
            1400,
            yy + 44,
            "r",
            29,
            SOFT,
            a * ap(t, on[7] + 0.5),
        )


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    s0, up, ru, nob = T("Repeat that", 0.4), T("seventy-five", 0.9), T("But at", -0.2), T("Nobody")
    N, RH, Y = S["n"], 78, 308
    # down to the last month, and then back to the one where the income starts
    s = month_at(
        t, [(s0, 0), (up, N - 8), (ru, N - 8), (T("the rules", 0.2), T0 - 4), (nob, T0 - 4), (T("The model", 1.0), T0)]
    )
    seen = month_at(t, [(s0, 0), (up, N)])
    last = min(N - 1, int(seen))
    cols = [
        ("t", 170, WHITE),
        ("age", 240, SOFT),
        ("contracts", 404, WHITE),
        ("alive", 552, PURPLE),
        ("premiums", 732, AMBER),
        ("annuity", 906, TEAL),
        ("exits", 1040, PINK),
        ("net", 1232, WHITE),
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
        key = None if i % 12 else AMBER if i < 12 * NP else TEAL if T0 <= i < T0 + 12 * K else None
        if i % 2 or key:
            rect(
                c, 104, y - 50, 1144, RH, mix(PANEL, key, 0.28) if key else (28, 44, 70), vis * (0.9 if key else 0.5), 8
            )
        out_ = S["db"][i] + S["sv"][i]
        nt = S["net"][i]
        for (n, x, col), v in zip(
            cols,
            (
                f"{i}",
                str(AGE0 + i // 12),
                f"{S['l'][i]:.6f}",
                f"{S['alive'][i]:.6f}",
                f"{S['prem'][i]:,.2f}",
                f"{S['inc'][i]:,.2f}",
                f"{out_:,.2f}",
                f"{'−' if nt < 0 else ''}{abs(nt):,.2f}",
            ),
        ):
            zero = v == "0.00"
            txt(c, "–" if zero else v, x, y + 4, "M" if n == "net" else "m", 24, DIM if zero else col, vis, 1)
    c.restore()
    X = lambda i: 1400 + i / N * 424
    F_ = lambda v: 760 - v * 290
    e = a * ap(t, s0 - 0.3)
    txt(c, f"{last + 1:,}", 1824, 310, "b", 92, WHITE, e, 1)
    txt(c, "months calculated", 1824, 352, "r", 27, MUTED, e, 1)
    f = a * ap(t, ru + 0.3)
    rect(c, X(T0), F_(1), X(N) - X(T0), 760 - F_(1), TEAL, f * 0.16)
    line(c, X(T0), F_(1) - 14, X(T0), 760, TEAL, f, 3, [6, 8])
    line(c, 1400, 760, 1824, 760, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1400, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"{v:.0%}", 1386, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in (30, 45, 65, 75):
        txt(c, str(g), X((g - 30) * 12), 794, "r", 24, mix(MUTED, TEAL, ap(t, ru + 0.3)) if g == 65 else MUTED, e, 0.5)
    idx = list(range(0, last, 6)) + [last]
    for k, col, w in (("alive", PURPLE, "So people"), ("l", WHITE, "but the number")):
        L = [(X(i), F_(S[k][i])) for i in idx]
        area(c, L, [(x, 760) for x, _ in L], col, e * 0.12)
        poly(c, L, col, e, 5)
        circ(c, *L[-1], 8, col, e)
        h = ap(t, T(w))
        poly(c, [(X(i), F_(S[k][i])) for i in range(T0, N, 6)] + L[-1:], col, a * h, 5 + 6 * h)
    txt(c, "people alive", X(190), F_(0.99) - 16, "s", 26, PURPLE, e)
    txt(c, "contracts in force", X(8), F_(0.14), "s", 26, WHITE, e)
    for i, (l, s_, col) in enumerate(
        (("No more cancelling", nob, PINK), ("Ten payments, whoever is alive", T("and the ten"), TEAL))
    ):
        f = a * ap(t, s_)
        y = 826 + i * 60
        rect(c, 1330, y, 494, 50, INK, f, 25)
        rect(c, 1330, y, 494, 50, col, f, 25, 2.5)
        cross(c, 1362, y + 25, 9, col, f, 4) if i == 0 else check(c, 1362, y + 25, 10, col, f)
        txt(c, l, 1388, y + 34, "s", 26, WHITE, f)


def _fates():
    """the month in which each of 1,000 contracts ends before 65, and how: 657 cancelled, 38 died, 305 reach the income"""
    ends, total = [], dict(leave=0.0, die=0.0)
    for m in range(T0):
        for k in total:
            n0 = round(total[k])
            total[k] += 1000 * S[k][m]
            ends += [(m, k)] * (round(total[k]) - n0)
    f = [None] * 1000
    for i, e in zip(np.random.default_rng(65).permutation(1000), ends):
        f[i] = e
    return f


FATE = _fates()
GONE = {k: [sum(1 for e in FATE if e and e[1] == k and e[0] < m) for m in range(T0 + 1)] for k in ("leave", "die")}


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand contracts")
    q = a * ap(t, t0 + 0.2)
    six, ea, by, only = T("six percent", -0.1), T("easing"), T("By sixty-five", -0.1), T("Only about", -0.1)
    mi = month_at(
        t,
        [
            (six, 0),
            (T("first year", 0.4), 12),
            (T("to three", -0.1), 12),
            (T("after ten", 0.6), 126),
            (T("It adds", -0.2), 130),
            (by + 1.1, T0),
        ],
    )
    k = int(mi)
    fin = io(P(t, only, only + 0.9))
    for i in range(1000):
        x, y = 107 + i % 50 * 22, 246 + i // 50 * 22
        e = ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        m, how = FATE[i] or (T0 + 1, None)
        u = clamp((mi - m) / (5 if m < 130 else 14))
        if u <= 0:
            circ(c, x, y, 7.5 + 1.5 * fin, mix(WHITE, TEAL, fin), a * e)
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
                "reach the income" if fin > 0.5 else "on the way to 65",
                1000 - lp - dd,
                mix(WHITE, TEAL, fin),
                t0 + 0.4,
            ),
            ("Cancelled", "paid the surrender value", lp, PINK, six),
            ("Died", "premiums back to the family", dd, BLUE, six),
        )
    ):
        f = a * ap(t, tt)
        y = 232 + j * 152
        card(c, 1254, y, 570, 134, col, f, 18, mix(PANEL, col, 0.22 * (fin if j == 0 else 0)))
        txt(c, n, 1288, y + 60, "s", 38, WHITE, f)
        txt(c, l, 1288, y + 102, "r", 28, SOFT, f)
        txt(c, f"{v:,}", 1792, y + 91, "b", 70, col, f, 1)
    # the model's cancellation rates
    X, kh, Z = (lambda i: 190 + i * 46.6), 23, 926
    f = a * ap(t, T("In the model"))
    line(c, 180, Z, 1824, Z, MUTED, f, 2)
    txt(c, "Cancelled each year, % of the contracts in force", 1824, 744, "s", 30, WHITE, f, 1)
    txt(
        c,
        "the model’s assumption: on average 3.4%, like the whole market in fiscal 2024",
        1824,
        784,
        "r",
        26,
        MUTED,
        f,
        1,
    )
    for i, r in enumerate(S["lapse"]):
        s = six + 0.05 if i == 0 else ea + (i - 1) * 0.03
        h = r * 100 * kh * out(P(t, s, s + 0.5))
        rect(c, X(i), Z - h, 38, h, PINK, a * (1 if i == min(34, k // 12) and t > six else 0.55), 4)
        if i in (0, 3, 10, 30):
            txt(c, f"{r:.0%}", X(i) + 19, Z - r * 100 * kh - 12, "b", 29, WHITE, a * ap(t, s + 0.3), 0.5)
        if i % 5 == 0:
            txt(c, str(AGE0 + i), X(i) + 19, Z + 35, "r", 24, MUTED, f, 0.5)
    txt(c, "age", 166, Z + 35, "r", 24, MUTED, f, 1)


def s_pair(c, t, a, t0):
    T = lambda w, d=0: at("pair", w, d)
    head(c, t, a, t0, "The results", "Ten years, or for life?")
    q = a * ap(t, t0 + 0.2)
    life, sm, more, last, half = (
        T(w, -0.1) for w in ("an income for life", "But it is", "To get more", "eighty-seven", "about half")
    )
    X = lambda g: 210 + (g - 65) / 30 * 930
    Y = lambda v: 890 - v / 8.8e6 * 600
    line(c, 210, 890, 1140, 890, MUTED, q, 2)
    for v in (2, 4, 6, 8):
        line(c, 210, Y(v * 1e6), 1140, Y(v * 1e6), LINE, q, 1.5)
        txt(c, f"¥{v}m", 194, Y(v * 1e6) + 8, "r", 25, MUTED, q, 1)
    for g in range(65, 96, 5):
        txt(c, str(g), X(g), 927, "r", 25, MUTED, q * (1 - ap(t, last) * (g == 85)), 0.5)
    txt(c, "age", 176, 927, "r", 25, MUTED, q, 1)
    txt(c, "What he has received so far", 210, 252, "s", 32, WHITE, q)
    ten = lambda g: B * min(K, int(g - 65) + 1)
    lif = lambda g: L9["B"] * (int(g - 65) + 1)

    def steps(fn, g1):
        p = [(X(65), Y(0)), (X(65), Y(fn(65)))]
        for g in range(66, int(g1) + 1):
            p += [(X(g), Y(fn(g - 1))), (X(g), Y(fn(g)))]
        return p + [(X(g1), Y(fn(int(g1))))]

    g1 = month_at(t, [(t0 + 0.5, 65), (T("a choice", 0.4), 95)])
    g2 = month_at(
        t,
        [
            (life, 65),
            (T("ten payments"), 75),
            (sm, 75),
            (more, 84),
            (last + 0.1, 87),
            (T("In the model"), 87),
            (half, 95),
        ],
    )
    if g2 > 87:
        pts = [p for p in steps(lif, g2) if p[0] >= X(87) - 0.1]
        area(c, pts, [(x, Y(GOT)) for x, _ in pts], PURPLE, a * 0.3)
    poly(c, steps(ten, g1), TEAL, a, 6)
    if t > life:
        poly(c, steps(lif, g2), PURPLE, a, 6)
        circ(c, X(g2), Y(lif(g2)), 9, PURPLE, a)
    txt(c, f"{yen(GOT)} in all", X(75) + 4, Y(GOT) - 20, "s", 32, TEAL, a * ap(t, T("a choice", 0.3)))
    f = a * ap(t, last)
    line(c, X(87), Y(lif(87)) + 16, X(87), 890, WHITE, f, 3, [6, 8])
    circ(c, X(87), Y(lif(87)), 15, WHITE, f, 4)
    rect(c, X(87) - 35, 898, 70, 44, WHITE, f, 10)
    txt(c, "87", X(87), 932, "b", 34, INK, f, 0.5)
    txt(c, "23 payments:", X(87) - 24, 800, "r", 29, SOFT, f, 1)
    txt(c, yen(lif(87)), X(87) - 24, 840, "s", 34, PURPLE, f, 1)
    txt(c, "Priced on today’s rates. The real amount is set when he is 65.", 210, 972, "r", 25, MUTED, a * ap(t, sm))
    # the two contracts
    x = 1216
    for j, (n, l, v, col, s, pid) in enumerate(
        (
            ("Ten years", "ten payments", B, TEAL, t0 + 0.4, 1),
            ("For life", "at least ten payments", L9["B"], PURPLE, life, 9),
        )
    ):
        f = a * ap(t, s)
        y = 232 + j * 168
        card(c, x, y, 608, 150, col, f, 18)
        txt(c, n, x + 32, y + 56, "s", 38, WHITE, f)
        txt(c, l, x + 32, y + 95, "r", 28, SOFT, f * (1 if j == 0 else ap(t, T("with the first"))))
        txt(c, f"Projection[{pid}]", x + 32, y + 129, "m", 24, MUTED, f)
        g = f if j == 0 else a * ap(t, T("two hundred", -0.1))
        txt(c, yen(v), x + 576, y + 84, "b", 56, col, g, 1)
        txt(c, "a year", x + 576, y + 123, "r", 28, SOFT, g, 1)
    f = a * ap(t, T("In the model"))
    n87 = round(100 * L9["alive"][22] / L9["alive"][0])
    txt(c, "100 men alive at 65", x, 636, "s", 34, WHITE, f)
    for i in range(100):
        e = ap(t, half + (i // 20) * 0.08 + (i % 20) * 0.015)
        person(c, x + 14 + i % 20 * 30.5, 722 + i // 20 * 45, 39, mix(WHITE, PURPLE if i < n87 else DIM, e), f)
    txt(c, f"{n87} reach 87", x, 966, "b", 46, PURPLE, a * ap(t, half))


Y45 = {
    k: [sum(S[k][12 * i : 12 * i + 12]) for i in range(45)]
    for k in ("prem", "inc", "db", "sv", "exp", "cexp", "comm", "net")
}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z, kk = 210, 35.8, 500, 0.00108
    X = lambda i: X0 + i * BW
    t1, t2, t3 = T("For thirty", 0.2), T("and more"), T("Then come", -0.1)
    tot, o, intr = T("In total", -0.1), T("pays out", -0.1), T("Interest", -0.1)
    cost = [sum(v) for v in zip(Y45["exp"], Y45["cexp"], Y45["comm"])]
    line(c, X0, Z, X(45), Z, MUTED, q, 2)
    for v in (150, 100, 50, 0, -50, -100, -150, -200):
        y = Z - v * 1000 * kk
        line(c, X0, y, X(45), y, LINE, q * (v != 0), 1.2)
        if v % 100 == 0:
            txt(c, f"{'−' if v < 0 else ''}¥{abs(v)}k" if v else "0", X0 - 14, y + 8, "r", 24, MUTED, q, 1)
    for i in range(45):
        x, w = X(i) + 3, BW - 6
        g = lambda s, d, j=i: out(P(t, s + j * d, s + j * d + 0.5))
        h = Y45["prem"][i] * kk * g(t1, 0.045)
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        y = Z
        for v, col, e in (
            (cost[i], RED, g(t1 + 0.1, 0.045)),
            (Y45["sv"][i], PINK, g(t2, 0.045)),
            (Y45["db"][i], BLUE, g(t2 + 0.2, 0.045)),
            (Y45["inc"][i], TEAL, g(t3 + 0.2, 0.1, i - 35) if i > 34 else 0),
        ):
            v *= kk * e
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - (1 if v > 3 else 0)), col, a, 2 if v > 4 else 0)
            y += v
    nt = [(X(i) + BW / 2, Z - Y45["net"][i] * kk) for i in range(45)]
    p = (P(t, t2 + 0.6, t2 + 2.4) * 34 + P(t, t3 + 0.3, t3 + 1.4) * 10) / 44
    poly(c, nt, INK, a * 0.7, 9, p)
    poly(c, nt, WHITE, a, 4.5, p)
    x = X0
    for l, col, s in (
        ("Premiums", AMBER, t1),
        ("Expenses, commission", RED, t1 + 0.3),
        ("To those who cancel", PINK, t2),
        ("On death", BLUE, t2 + 0.3),
        ("Net", WHITE, t2 + 0.6),
        ("Ten payments", TEAL, t3 + 0.2),
    ):
        e = a * ap(t, s)
        rect(c, x, 225, 24, 24, col, e, 5) if l != "Net" else line(c, x, 237, x + 26, 237, col, e, 6)
        txt(c, l, x + 38, 247, "s", 29, WHITE, e)
        x += tw(l, "s", 29) + 84
    for y_ in (1, 5, 10, 15, 20, 25, 30, 35, 40, 45):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 754, "r", 24, MUTED, q, 0.5)
    txt(c, "year", X0 - 14, 754, "r", 24, MUTED, q, 1)
    # the whole contract in two bars
    f = a * ap(t, tot)
    gin = sum(S["prem"])
    outs = [(sum(S[k_]), col) for k_, col in (("inc", TEAL), ("sv", PINK), ("db", BLUE))] + [(sum(cost), RED)]
    gout = sum(v for v, _ in outs)
    x0, k = 430, 1170 / gout
    y1, y2, h = 796, 870, 58
    for l, v, y, s in (("In", gin, y1, tot), ("Out", gout, y2, o)):
        g = a * ap(t, s)
        txt(c, l, 96, y + 42, "s", 34, WHITE, f)
        txt(c, yen(v), x0 - 24, y + 43, "b", 37, WHITE, g, 1)
    x1, x2 = x0 + gin * k, x0 + gout * k
    rect(c, x0, y1, gin * k * out(P(t, tot, tot + 0.7)), h, AMBER, a, 5)
    e = out(P(t, o, o + 0.8))
    x = x0
    for v, col in outs:
        rect(c, x, y2, max(0, v * k * e - 2), h, col, a, 5)
        if v > 1e6:
            txt(c, yen(v), x + 18, y2 + 41, "s", 31, INK, a * ap(t, o + 0.5))
        x += v * k * e
    g = a * ap(t, intr)
    hatch(c, x1 + 3, y1, x2 - x1 - 3, h, LIME, g)
    rect(c, x1 + 3, y1, x2 - x1 - 3, h, LIME, g, 5, 2.5)
    txt(c, yen(gout - gin), (x1 + x2) / 2, y1 + 40, "b", 29, LIME, g, 0.5)
    txt(c, "from interest", x2 + 18, y1 + 41, "s", 32, LIME, g)
    txt(c, "Projection[1]: expected amounts for one contract, by policy year, undiscounted", 96, 970, "r", 25, MUTED, q)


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
            ("Annuity_JP_S", "the model", "the model"),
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
    txt(c, "jplib/products/individual_annuity", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "payout"), ("The model", "model", "repeat"), ("The results", "thousand", "cash")],
)
