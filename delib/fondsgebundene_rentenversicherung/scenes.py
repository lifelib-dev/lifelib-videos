"""Unit-Linked Deferred Annuity explainer: the product as it is sold in Germany, and the FRV_DE_S model of delib."""

import math

import skia

from videokit import *

# a little longer on the pictures whose last figures come with the last words
film = Film(
    __file__,
    hold=dict(
        product=0.5,
        rate=0.6,
        charges=0.5,
        leaving=0.6,
        tax=0.6,
        month=0.4,
        split=1.3,
        repeat=0.5,
        life=0.9,
        costs=0.9,
        random=0.9,
        stay=0.7,
        insurer=0.9,
    ),
)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber what is paid in, teal the units and the fund, lime what the fund earns, red the
# insurer's charges (paler the fund's own costs), purple the rate that is guaranteed, pink the pension, peach those who leave
# early, blue death, grey the insurer's own costs.
D = film.data
AGE0, N, PREM, TOTAL = D["age0"], D["n"], D["prem"], D["total"]
AV, PAID, PRICE, UNITS = D["av"], D["paid"], D["price"], D["units"]  # model point 1, at the end of each month
MK1, CH, M_, SUM = D["first_market"], D["charge"], D["month"], D["sum"]
RATE, PENSION = D["rate"]["guar"], D["rate"]["pension"]
TAKEN = D["taken"]  # what the insurer's charges take out of the fund in each month, and below the fund's own costs
OWN = [
    ((AV[i - 1] if i else 0) + CH["into"][0 if i < CH["acq_months"] else 2])
    * (1.05 ** (1 / 12) - (1.05 - CH["ter"]) ** (1 / 12))
    for i in range(N)
]
PEACH, ROSE, GREY = (251, 146, 90), (252, 176, 176), (120, 133, 152)
eur = lambda v, d=0: f"{'−' if v < 0 else ''}€{abs(v):,.{d}f}"
X_ = lambda x0, x1, u0, u1: lambda u: lerp(x0, x1, (u - u0) / (u1 - u0))  # a horizontal axis from u0 to u1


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


def upto(v, m, first=0.0):
    """the points (month, value) of a series of month-end values, up to month m, which may fall between two months"""
    k = min(int(m), len(v))
    L = [(0, first)] + [(i + 1, v[i]) for i in range(k)]
    if m > k and k < len(v):
        L.append((m, lerp(L[-1][1], v[k], m - k)))
    return L


def stack(c, x, y, w, n, h, col, a, gap=2.5):
    """a pile of n units standing on y. Their number is what the insurer owes, and h, how thick one is, its price"""
    g = min(gap, h * 0.3)
    for i in range(math.ceil(n - 1e-9)):
        e = min(1, n - i)
        rect(c, x, y - (i + e) * h + g / 2, w, max(0.6, h * e - g), col, a, min(3, h * 0.2))


def gate(c, x, y, w, h, a, col=PURPLE, s=0.62, fill=0.16):
    """a gate with a padlock on it: the rate at which the fund turns into a pension"""
    if a < 0.004:
        return
    rect(c, x, y, w, h, INK, a * 0.85, w * 0.24)
    rect(c, x, y, w, h, col, a * fill, w * 0.24)
    rect(c, x, y, w, h, col, a, w * 0.24, max(3, w * 0.06))
    lock(c, x + w / 2, y + h / 2 + w * s * 0.12, w * s, col, a)


# ---------- the opening picture, which the cover image shows too ----------
MARKET = (1, 1.25, 1.1, 1.45, 1.7, 2.05, 1.5, 1.28, 1.7, 2.1, 2.5, 2.35, 2.75)  # a made-up price of a unit


def picture(c, x, y, w, h, a, up, lock_, pay, n=13):
    """units that pile up while their price goes up and down, the gate with the rate, and the pension after it"""
    gy, end, gx, gw = y + h, 0.5, 0.545, 0.125
    line(c, x, gy, x + w, gy, MUTED, a * 0.8, 3)
    st = end * w / n
    k = h * 0.9 / (n * MARKET[-1])
    for i in range(n):
        e = out(clamp(up * (n + 2) - i, 0, 2) / 2)
        stack(c, x + i * st, gy - 3, st * 0.8, i + 1, MARKET[i] * k * e, TEAL, a * (e > 0.01), 4)
    gate(c, x + gx * w, gy - h * 0.5, gw * w, h * 0.5, a * lock_)
    m = len(pay)
    x0 = x + w * 0.71
    sp = (x + w - x0) / m
    for i, v in enumerate(pay):
        bh = h * 0.24
        f = a * (1 - 0.62 * i / m)
        rect(c, x0 + i * sp, gy - 3 - bh * clamp(v), sp * 0.72, bh * clamp(v), PINK, f, 4)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "Germany", 104, 236 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Unit-Linked", "Deferred", "Annuity")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 96, 384 + i * 148 + 30 * (1 - v), "b", 146, WHITE, a * v)
    v = ap(t, 0.95, 0.8)
    txt(c, "Fondsgebundene Rentenversicherung", 104, 764 + 20 * (1 - v), "s", 42, SOFT, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 854 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "delib · FRV_DE_S", 104, 926 + 20 * (1 - v), "m", 32, MUTED, a * v)
    x, y, w, h = 1040, 250, 784, 600
    pen, inv, unit = T("a pension", -0.2), T("in investment", -0.2), T("with a unit", -0.2)
    pay = [io(P(t, unit + 1.0 + i * 0.22, unit + 1.5 + i * 0.22)) for i in range(7)]
    picture(c, x, y, w, h, a * ap(t, 0.3), P(t, 0.5, inv + 2.2), ap(t, unit, 0.6), pay)
    txt(c, "Fund", x + 6, y + 190, "b", 44, TEAL, a * ap(t, inv))
    txt(c, "Rate", x + w * 0.6075, y + h * 0.5 - 22, "b", 44, PURPLE, a * ap(t, unit + 0.2), 0.5)
    txt(c, "Pension", x + w, y + h * 0.76 - 30, "b", 44, PINK, a * ap(t, max(pen, unit + 1.1)), 1)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Saving for a pension in a fund")
    pay, thi, all_, buy, six, pen, liv, owe, noe, fal, his = (
        T(w, -0.1)
        for w in (
            "He pays in",
            "for thirty",
            "seventy-two",
            "The money buys",
            "At sixty-seven",
            "turns into",
            "for as long",
            "owes him units",
            "not euros",
            "If their price",
            "the loss is",
        )
    )
    # the man, and what he pays in
    f = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 340, 718, mix(LINE, AMBER, P(t, pay, pay + 0.4)), f, 20)
    person(c, 266, 430, 150, SOFT, f)
    txt(c, f"Man, {AGE0}", 266, 492, "s", 34, WHITE, f, 0.5)
    for l, y, k, z, col, s in (
        ("pays in", 578, "r", 28, SOFT, pay),
        (eur(PREM), 650, "b", 64, AMBER, pay + 0.2),
        ("a month", 694, "r", 28, SOFT, pay + 0.2),
        ("for thirty years:", 782, "r", 28, SOFT, thi),
        (eur(TOTAL), 846, "b", 54, AMBER, all_),
        ("in all", 888, "r", 28, SOFT, all_),
    ):
        txt(c, l, 266, y, k, z, col, a * ap(t, s), 0.5)
    # his units, year by year, in one made-up market: how many, and how thick
    f = a * ap(t, t0 + 0.4)
    card(c, 460, 228, 1364, 718, mix(LINE, TEAL, P(t, buy, buy + 0.4)), f, 20)
    X = X_(504, 1786, 37, 91)
    Y0, K, U = 700, 375 / 124e3, 20  # the ground, pixels for a euro, and units in one brick
    m = month_at(t, [(buy + 0.1, 0), (six + 0.2, N)])
    bw = X(38) - X(37) - 5
    peak, low = 18, 21  # the years before and after the fall, counted from 1
    line(c, X(37), Y0, X(67), Y0, MUTED, f, 2)
    for i in range(30):
        e = clamp(m / 12 - i)
        if e <= 0:
            continue
        j = 12 * i + 11
        dim = lerp(1, 0.32, ap(t, owe)) if i + 1 not in (peak, low) else 1
        stack(c, X(37 + i) + 2, Y0 - 1, bw, MK1["units"][j] / U, MK1["price"][j] * U * K * e, TEAL, a * dim)
    txt(c, "His units in the fund", X(37) + 4, 290, "b", 38, TEAL, a * ap(t, buy))
    txt(c, "one brick is 20 units, as thick as their price", X(37) + 4, 330, "r", 27, SOFT, a * ap(t, buy + 0.4))
    # the money in and out, year by year
    Z, KZ = 872, 92 / (12 * PREM)
    line(c, X(37), Z, X(91), Z, MUTED, f, 2)
    for g in range(37, 91, 10):
        txt(c, str(g) if g > 37 else "age 37", X(g), Z + 40, "r", 25, MUTED, f, 0.5 if g > 37 else 0)
    for i in range(30):
        e = ap(t, lerp(pay + 0.2, all_ + 0.3, i / 29), 0.35)
        rect(c, X(37 + i) + 2, Z - 12 * PREM * KZ * e, bw, 12 * PREM * KZ * e, AMBER, a * (e > 0), 3)
    txt(c, "paid in", X(52), Z - 12 * PREM * KZ - 14, "s", 27, AMBER, a * ap(t, thi), 0.5)
    e = ap(t, six)
    line(c, X(67) - 2, 268, X(67) - 2, Z, WHITE, a * e, 3, [10, 10])
    txt(c, "67", X(67) + 14, 300, "b", 44, WHITE, a * e)
    pn = 12 * MK1["av"][-1] / 10000 * RATE
    for i in range(24):
        e = ap(t, lerp(pen + 0.2, liv + 1.0, i / 23), 0.35)
        rect(
            c,
            X(67 + i) + 3,
            Z - pn * KZ * e,
            bw,
            pn * KZ * e,
            PINK,
            a * (e > 0) * (1 if i < 17 else 1 - (i - 16) / 9),
            3,
        )
    txt(c, "Pension", X(67) + 14, Z - pn * KZ - 62, "b", 46, PINK, a * ap(t, pen + 0.1))
    txt(c, "every month, for life", X(67) + 14, Z - pn * KZ - 20, "r", 28, SOFT, a * ap(t, liv))
    # the fall: more units, and less money
    for yr, s, col in ((peak, owe, WHITE), (low, fal, RED)):
        xs, top = X(37 + yr) - (X(38) - X(37)) / 2, Y0 - MK1["av"][12 * yr - 1] * K
        txt(c, f"at {37 + yr}", xs, top - (16 if yr == peak else 42), "s", 27, col, a * ap(t, s), 0.5)
    e = a * ap(t, owe)
    x0, x1 = X(67) + 26, 1790
    card(c, x0, 340, x1 - x0, 262, PURPLE, e, 16, INK)
    for q, (yr, s) in enumerate(((peak, owe), (low, fal + 0.1))):
        j, x, g = 12 * yr - 1, (x1 - 210, x1 - 24)[q], a * ap(t, s)
        txt(c, f"at {37 + yr}", x, 386, "s", 28, WHITE, g, 1)
        for i, (v, col, s2) in enumerate(
            (
                (f"{MK1['units'][j]:,.0f}", PURPLE, s),
                (eur(MK1["price"][j]), WHITE if q == 0 else RED, s + 0.15),
                (eur(MK1["av"][j]), TEAL if q == 0 else RED, noe if q == 0 else his),
            )
        ):
            txt(c, v, x, 448 + i * 62, "b", 39, col, a * ap(t, s2), 1)
    for i, (l, s) in enumerate((("units", owe), ("price", owe + 0.15), ("worth", noe))):
        txt(c, l, x0 + 24, 447 + i * 62, "r", 29, SOFT, a * ap(t, s))
    lock(c, x0 + 128, 440, 28, PURPLE, e)
    txt(
        c,
        "The ups and downs of the fund are made up for this video.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, buy),
    )


def s_rate(c, t, a, t0):
    T = lambda w, d=0: at("rate", w, d)
    head(c, t, a, t0, "The guarantee", "The rate, and only the rate")
    rate, evy, get, life, fix, thi, hig, that, how, nob = (
        T(w, -0.1)
        for w in (
            "the rate. For",
            "For every ten",
            "he gets at least",
            "for life",
            "That is fixed",
            "thirty years",
            "If the rate",
            "he gets that",
            "But how many",
            "nobody can",
        )
    )
    # ten thousand euros, through the gate
    q = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 912, 356, mix(LINE, PURPLE, P(t, rate, rate + 0.4)), q, 20)
    gate(c, 452, 296, 132, 196, a * lerp(0.35, 1, ap(t, rate)) * ap(t, t0 + 0.5))
    txt(c, "the rate", 518, 536, "b", 34, PURPLE, a * ap(t, rate), 0.5)
    txt(c, "Rentenfaktor", 518, 566, "r", 24, SOFT, a * ap(t, rate + 0.3), 0.5)
    e = a * ap(t, evy)
    stack(c, 150, 490, 190, 10, 17.6, TEAL, e, 4)
    rect(c, 160, 378, 170, 52, INK, e, 10)
    txt(c, "€10,000", 245, 416, "b", 38, WHITE, e, 0.5)
    txt(c, "in the fund", 245, 536, "r", 28, SOFT, e, 0.5)
    arrow(c, 362, 402, 430, 402, SOFT, e, 6, io(P(t, evy + 0.5, evy + 1.0)))
    arrow(c, 606, 402, 668, 402, SOFT, a * ap(t, get), 6, io(P(t, get, get + 0.5)))
    e = a * ap(t, get + 0.2)
    circ(c, 752, 402, 62, PINK, e)
    txt(c, eur(RATE), 752, 418, "b", 46, INK, e, 0.5)
    txt(c, "a month, at least", 752, 536, "r", 28, SOFT, e, 0.5)
    for i in range(5):
        g = a * ap(t, life - 0.1 + i * 0.12) * (1 - 0.17 * i)
        circ(c, 842 + i * 33, 402, 20 - i * 1.6, PINK, g)
    txt(c, "for life", 912, 462, "r", 28, SOFT, a * ap(t, life), 0.5)
    # thirty years on
    q = a * ap(t, t0 + 0.35) * lerp(0.4, 1, P(t, fix, fix + 0.4))
    card(c, 1032, 228, 792, 356, mix(LINE, PURPLE, P(t, fix, fix + 0.4)), q, 20)
    X = X_(1114, 1700, 37, 67)
    V = lambda v: 490 - (v - 20) / 9 * 176
    line(c, X(37) - 20, 498, X(67) + 60, 498, MUTED, q, 2)
    for g, l in ((37, "he signs at 37"), (67, "67")):
        txt(c, l, X(g) + (-20 if g == 37 else 0), 540, "r", 27, SOFT, q, 0 if g == 37 else 0.5)
    k = io(P(t, fix + 0.1, thi + 0.9))
    line(c, X(37), V(25), lerp(X(37), X(67), k), V(25), PURPLE, a * (k > 0), 7)
    lock(c, X(37), V(25) + 2, 44, PURPLE, a * ap(t, fix))
    txt(c, "at least €25", X(50), V(25) + 48, "b", 34, PURPLE, a * ap(t, fix + 0.5), 0.5)
    e = a * ap(t, hig)
    circ(c, X(67), V(25), 13, PURPLE, a * (k >= 1))
    arrow(c, X(67), V(25) - 20, X(67), V(28) + 22, WHITE, e, 5, io(P(t, hig, hig + 0.6)))
    circ(c, X(67), V(28), 15, WHITE, a * ap(t, hig + 0.4))
    txt(c, "if the rate is higher then, such as €28", X(67) - 30, V(28) + 9, "r", 28, SOFT, e, 1)
    check(c, X(67) + 52, V(28), 18, GREEN, a, P(t, that, that + 0.4), 8)
    # how many ten thousands
    q = a * ap(t, t0 + 0.45) * lerp(0.4, 1, P(t, how, how + 0.4))
    card(c, 96, 608, 1728, 338, mix(LINE, TEAL, P(t, how, how + 0.4)), q, 20)
    txt(c, "How many ten thousands?", 136, 666, "b", 36, WHITE, q)
    txt(c, "one block is €10,000, and €25 a month", 1784, 664, "r", 27, SOFT, a * ap(t, how + 0.2), 1)
    for i, n in enumerate((7, 13, 28)):
        y, s = 738 + i * 72, how + 0.35 + i * 0.35
        e = a * ap(t, s)
        txt(c, eur(n * 1e4), 312, y + 11, "b", 34, TEAL, e, 1)
        for j in range(n):
            g = ap(t, s + 0.15 + j * 0.022, 0.3)
            rect(c, 346 + j * 39, y - 18 + 10 * (1 - g), 32, 36, TEAL, a * g, 6)
        txt(c, f"{eur(n * RATE)} a month", 1784, y + 12, "b", 38, PINK, a * ap(t, s + 0.45), 1)
    for i in range(3):
        txt(c, "?", 346 + (7, 13, 28)[i] * 39 + 18, 738 + i * 72 + 15, "b", 44, WHITE, a * ap(t, nob + i * 0.08), 0.5)
    txt(
        c,
        "€25 is an assumption of delib. In one insurer’s documents of 2024, the rate for the same age and term is €22.91.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, get),
    )


def s_charges(c, t, a, t0):
    T = lambda w, d=0: at("charges", w, d)
    head(c, t, a, t0, "What it costs", "Charges come off first")
    off, run, fiv, sel, all_, buy, sma, own = (
        T(w, -0.1)
        for w in (
            "Charges come",
            "eight pays",
            "For the first five",
            "thirty more",
            "eighteen hundred",
            "only a hundred",
            "Then, every month",
            "And the fund",
        )
    )
    # one payment, cut into three
    q = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 564, 718, mix(LINE, AMBER, P(t, off, off + 0.4)), q, 20)
    txt(c, f"One payment of {eur(PREM)}", 136, 288, "b", 36, AMBER, q)
    k, y = 590 / PREM, 318
    for v, s, col, l1, l2, z in (
        (CH["admin"], run, RED, "for running it", "", 42),
        (CH["acq"], sel, RED, "for selling it", "first five years only", 42),
        (CH["into"][0], buy, TEAL, "", "buys units", 72),
    ):
        h, e = v * k, io(P(t, s, s + 0.6))
        rect(c, 136 + 30 * e * (col == RED), y + 1.5, 170, h - 3, mix(AMBER, col, e), a * ap(t, t0 + 0.4), 5)
        m = y + h / 2 + (0 if h > 60 else -2)
        g = a * ap(t, s + 0.15)
        txt(c, eur(v), 366, m + 14, "b", z, col, g)
        txt(c, l1, 374 + tw(eur(v), "b", z), m + 13, "r", 30, WHITE, g)
        txt(c, l2, 368, m + 54, "r", 27 if col == RED else 32, SOFT, g)
        y += h
    X = X_(760, 1784, 37, 67)
    bw = X(38) - X(37) - 5
    # what each payment puts into the fund, over the thirty years
    q = a * ap(t, t0 + 0.35)
    f = q * lerp(0.45, 1, P(t, fiv, fiv + 0.4))
    card(c, 684, 228, 1140, 350, mix(LINE, AMBER, P(t, fiv, fiv + 0.4)), f, 20)
    txt(c, "What a payment puts into the fund", 724, 284, "b", 34, WHITE, f)
    Y0, K = 524, 158 / PREM
    for i in range(30):
        g, sell = a * ap(t, t0 + 0.5 + i * 0.02), i < CH["acq_months"] // 12
        x, into = X(37 + i) + 2, CH["into"][0] if sell else CH["into"][2]
        e1, e2 = ap(t, run + i * 0.01), ap(t, sel) if sell else 1
        rect(c, x, Y0 - PREM * K, bw, PREM * K, AMBER, g, 3)
        rect(c, x, Y0 - PREM * K, bw, CH["admin"] * K, RED, g * e1, 2)
        if sell:
            rect(c, x, Y0 - (PREM - CH["admin"]) * K, bw, CH["acq"] * K, RED, g * e2, 2)
        rect(c, x, Y0 - into * K, bw, into * K, TEAL, g * ap(t, buy + 0.2 + i * 0.02), 3)
    line(c, X(37), Y0, X(67), Y0, MUTED, f, 2)
    for u, v in ((39.5, CH["into"][0]), (54.5, CH["into"][2])):
        e = a * ap(t, buy + (0.5 if u < 42 else 0.9))
        rect(c, X(u) - 54, Y0 - 90, 108, 50, INK, e, 10)
        txt(c, eur(v), X(u), Y0 - 53, "b", 36, TEAL, e, 0.5)
    e = a * ap(t, all_)
    line(c, X(37) + 2, 346, X(42) - 3, 346, RED, a * ap(t, sel), 4)
    txt(c, f"{eur(CH['acq_total'])} for selling it", X(42) + 14, 352, "b", 31, RED, e)
    txt(
        c,
        "2.5% of all he will pay in",
        X(42) + 14 + tw(f"{eur(CH['acq_total'])} for selling it", "b", 31) + 20,
        352,
        "r",
        27,
        SOFT,
        e,
    )
    # what comes out of the fund, month by month
    f = q * lerp(0.45, 1, P(t, sma, sma + 0.4))
    card(c, 684, 602, 1140, 344, mix(LINE, RED, P(t, sma, sma + 0.4)), f, 20)
    txt(c, "What comes out of the fund each month", 724, 658, "b", 34, WHITE, f)
    Y0, K = 892, 206 / 82
    line(c, X(37), Y0, X(67), Y0, MUTED, f, 2)
    x = lambda i: X(37 + i / 12)
    red = [(x(i), Y0 - TAKEN[i] * K) for i in range(0, N, 3)] + [(x(N), Y0 - TAKEN[-1] * K)]
    top = [(x(i), Y0 - (TAKEN[i] + OWN[i]) * K) for i in range(0, N, 3)] + [(x(N), Y0 - (TAKEN[-1] + OWN[-1]) * K)]
    for lo, up, col, s in (([(p, Y0) for p, _ in red], red, RED, sma), (red, top, ROSE, own)):
        n = max(0, round(len(red) * io(P(t, s, s + 1.3))))
        area(c, up[:n], lo[:n], col, a * 0.95)
    for l1, l2, col, yy, s in (
        ("The insurer takes units:", "€3 a month, and 0.30% of the fund a year", RED, 706, sma + 0.2),
        ("The fund’s own costs, in its price:", "0.45% a year", ROSE, 746, own + 0.1),
    ):
        txt(c, l1, 724, yy, "s", 27, col, a * ap(t, s))
        txt(c, l2, 724 + tw(l1, "s", 27) + 12, yy, "r", 27, SOFT, a * ap(t, s))
    txt(c, eur(TAKEN[-1]), X(66.7), Y0 - 20, "b", 30, INK, a * ap(t, sma + 1.1), 1)
    txt(c, eur(OWN[-1]), X(66.7), Y0 - TAKEN[-1] * K - 26, "b", 30, INK, a * ap(t, own + 1.1), 1)
    for g in range(37, 68, 10):
        for yy in (560, 928):
            txt(
                c,
                str(g) if g > 37 else "age 37",
                X(g) - (2 if g == 67 else 0),
                yy,
                "r",
                24,
                MUTED,
                q,
                0.5 if 37 < g < 67 else g > 37,
            )
    txt(
        c,
        "One of four price lists in delib, a tariff with full commission. The fund earns 5% a year.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, run),
    )


def s_leaving(c, t, a, t0):
    T = lambda w, d=0: at("leaving", w, d)
    head(c, t, a, t0, "Before sixty-seven", "If he leaves, or dies")
    lea, wor, yr1, cat, die, fam, mor = (
        T(w, -0.1)
        for w in (
            "He can leave",
            "what his units",
            "after one year",
            "and it takes",
            "If he dies",
            "his family",
            "whichever",
        )
    )
    during = lambda s, e: P(t, s, s + 0.3) * (1 - P(t, e, e + 0.3))  # 1 from the moment s to the moment e
    hot = {1: during(yr1, cat), 8: during(cat + 0.6, die)}  # the year that is being spoken of
    # the fund as a share of what he has paid in, at the end of each year
    q = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 1010, 718, mix(mix(LINE, PEACH, P(t, lea, lea + 0.4)), BLUE, P(t, die, die + 0.4)), q, 20)
    txt(c, "What his units are worth", 136, 290, "b", 38, TEAL, q)
    txt(c, "for every €100 he has paid in, after each year", 136, 330, "r", 27, SOFT, q)
    X = X_(190, 1066, 0, 10)
    Y0, K = 872, 4.55
    line(c, X(0), Y0, X(10), Y0, MUTED, q, 2)
    bw = X(1) - X(0) - 16
    fill = [io(P(t, fam + i * 0.08, fam + 0.5 + i * 0.08)) for i in range(10)]
    for i in range(10):
        v = 100 * AV[12 * i + 11] / PAID[12 * i + 11]
        x, e = X(i) + 8, ap(t, wor + 0.1 + i * 0.09, 0.6)
        rest = during(yr1, die) * (1 - hot.get(i + 1, 0))
        dim = lerp(1, 0.45, rest)
        rect(c, x, Y0 - v * K * e, bw, v * K * e, TEAL, a * dim * (e > 0), 5)
        if v < 99.5:
            g = P(t, wor + 0.6 + i * 0.09, wor + 1.1 + i * 0.09)
            h = (100 - v) * K
            hatch(c, x, Y0 - 100 * K, bw, h - 3, RED, a * g * dim * (1 - fill[i]))
            rect(c, x, Y0 - v * K - 3 - (h - 3) * fill[i], bw, (h - 3) * fill[i], BLUE, a * (fill[i] > 0), 5)
        g = a * ap(t, wor + 0.5 + i * 0.09) * lerp(1, 0.6, rest)
        txt(c, f"{v:.0f}", x + bw / 2, Y0 - 22, "b", 34, INK, g, 0.5)
        txt(c, str(i + 1), x + bw / 2, Y0 + 40, "r", 26, mix(MUTED, WHITE, hot.get(i + 1, 0)), q, 0.5)
    txt(c, "year", X(0) - 8, Y0 + 40, "r", 26, MUTED, q, 1)
    e = io(P(t, wor + 0.2, wor + 1.2))
    line(c, X(0), Y0 - 100 * K, lerp(X(0), X(10), e), Y0 - 100 * K, AMBER, a * (e > 0), 4)
    txt(c, "€100", X(0) - 14, Y0 - 100 * K + 9, "b", 27, AMBER, a * ap(t, wor + 0.2), 1)
    txt(c, "paid in", X(0) + 8, Y0 - 100 * K - 16, "s", 27, AMBER, a * ap(t, wor + 0.4))
    txt(
        c,
        "level after 7 years and 11 months",
        X(8) - 12,
        Y0 - 100 * K - 16,
        "s",
        27,
        WHITE,
        a * ap(t, cat + 0.5) * (1 - P(t, die, die + 0.3)),
        1,
    )
    # the same in euros
    q = a * ap(t, t0 + 0.35)
    card(c, 1130, 228, 694, 718, LINE, q, 20)
    cols = ((1390, "paid in", AMBER, lea), (1592, "he leaves", PEACH, wor), (1794, "he dies", BLUE, fam))
    for x, l, col, s in cols:
        txt(c, l, x, 300, "b", 33, col, q * lerp(0.35, 1, ap(t, s)), 1)
    txt(c, "years", 1206, 300, "r", 27, MUTED, q, 0.5)
    line(c, 1160, 328, 1794, 328, LINE, q, 2)
    for i, yr in enumerate((1, 3, 5, 8, 10)):
        y, j = 390 + i * 76, 12 * yr - 1
        av, pd = AV[j], PAID[j]
        rect(c, 1148, y - 46, 658, 66, WHITE, a * hot.get(yr, 0) * 0.09, 10)
        txt(c, str(yr), 1206, y, "r", 32, SOFT, q, 0.5)
        for (x, _, col, s), v in zip(cols, (pd, av, max(av, pd))):
            on = s + 0.15 + i * 0.1
            txt(c, eur(v), x, y, "b", 36, mix(WHITE, col, 1 if x < 1400 else 0.6), a * ap(t, on), 1)
    e = a * ap(t, lea)
    line(c, 1160, 752, 1794, 752, LINE, q, 2)
    for l, col, y, s, b in (
        ("If he leaves:", PEACH, 802, wor, "what his units are worth"),
        ("If he dies:", BLUE, 852, fam, "the fund, or all he has paid in,"),
    ):
        txt(c, l, 1160, y, "s", 29, col, a * ap(t, s))
        txt(c, b, 1160 + tw(l, "s", 29) + 12, y, "r", 29, SOFT, a * ap(t, s))
    txt(c, "whichever is more", 1160 + tw("If he dies:", "s", 29) + 12, 890, "r", 29, SOFT, a * ap(t, mor))
    txt(
        c,
        "The model’s main case: the fund earns 5% a year. This price list has no extra charge for leaving. The cover at death costs him at most 15 cents a month.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, lea),
    )


def s_tax(c, t, a, t0):
    T = lambda w, d=0: at("tax", w, d)
    head(c, t, a, t0, "Tax", "Why patience pays")
    sav, s62, twe, one, hal, wai, sev = (
        T(w, -0.1)
        for w in (
            "While he saves",
            "From sixty-two",
            "after at least",
            "he can take",
            "at most half",
            "Or he waits",
            "and only seventeen",
        )
    )
    # the years, and what has to be met
    q = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 1728, 296, LINE, q, 20)
    X = X_(470, 1784, 37, 92)
    rows = (  # name, from, to, colour, the words on the bar, and when
        ("His contract", 37, 67, TEAL, "no tax while he saves", sav),
        ("At least twelve years", 49, 67, GREEN, "", twe),
        ("Sixty-two or older", 62, 67, GREEN, "", s62),
    )
    for i, (n, g0, g1, col, l, s) in enumerate(rows):
        y = 264 + i * 62
        e = io(P(t, s, s + 0.9))
        txt(c, n, 136, y + 32, "s", 30, WHITE, q * lerp(0.45, 1, P(t, s, s + 0.3)))
        rect(c, X(g0), y, (X(g1) - X(g0)) * e, 44, col, a * (e > 0), 8)
        txt(c, l, X(g0) + 24, y + 32, "s", 28, INK, a * P(e, 0.5, 1))
        if i:
            check(c, X(g1) + 36, y + 22, 15, GREEN, a, P(t, s + 0.7, s + 1.0), 7)
    e = io(P(t, wai, wai + 1.1))
    rect(c, X(67) + 4, 264, (X(82) - X(67) - 6) * min(1, e * 25 / 15), 44, PINK, a * (e > 0), 8)
    for j in range(15, 25):
        rect(c, X(67 + j) + 2, 264, X(1) - X(0) - 5, 44, PINK, a * clamp(e * 26 - j) * (1 - (j - 14) / 12), 4)
    for k, l in enumerate(("Both are met: at most half", "of the gain is taxed")):
        txt(c, l, X(67) + 76, 352 + k * 40, "s", 29, GREEN, a * ap(t, one))
    txt(c, "pension, for life", X(67) + 24, 297, "s", 28, INK, a * P(e, 0.5, 1))
    for g in (37, 49, 62, 67):
        line(c, X(g), 448, X(g), 458, MUTED, q, 2)
        txt(c, str(g), X(g), 492, "r", 27, SOFT, q, 0.5)
    txt(c, "his age", 136, 492, "r", 27, MUTED, q)
    line(c, X(37), 452, X(92), 452, MUTED, q, 2)
    # the two ways out of it: what counts as income
    gain = AV[-1] - TOTAL
    full = 772
    for i, (x0, ti, col, s, parts) in enumerate(
        (
            (
                96,
                "One sum",
                TEAL,
                one,
                (
                    (TOTAL, AMBER, "paid in: free", eur(TOTAL), one + 0.3, 0),
                    (gain / 2, LIME, "gain: free", eur(gain / 2), one + 0.7, 0),
                    (gain / 2, LIME, "taxed", eur(gain / 2), hal + 0.1, 1),
                ),
            ),
            (
                972,
                "Or a pension",
                PINK,
                wai,
                (
                    (0.83 * PENSION, PINK, "83%: free", eur(0.83 * PENSION), wai + 0.5, 0),
                    (0.17 * PENSION, PINK, "taxed", eur(0.17 * PENSION), sev + 0.2, 1),
                ),
            ),
        )
    ):
        q = a * ap(t, t0 + 0.4 + i * 0.1) * lerp(0.4, 1, P(t, s, s + 0.4))
        card(c, x0, 548, 852, 398, mix(LINE, col, P(t, s, s + 0.4)), q, 20)
        txt(c, ti, x0 + 40, 610, "b", 40, WHITE, q)
        txt(
            c,
            f"{eur(AV[-1])} at 67" if i == 0 else f"{eur(PENSION)} a month from 67",
            x0 + 812,
            608,
            "b",
            34,
            col,
            q,
            1,
        )
        x, tot = x0 + 40, sum(p[0] for p in parts)
        for v, cl, l, m, on, tax in parts:
            w = v / tot * full
            e = a * ap(t, on)
            rect(c, x + 2, 690, w - 4, 96, cl, e * (0.28 if tax else 1), 8)
            if tax:
                hatch(c, x + 2, 690, w - 4, 96, WHITE, e)
                rect(c, x + 2, 690, w - 4, 96, WHITE, e, 8, 4)
            txt(c, m, x + w / 2, 672, "b", 36, WHITE if tax else cl, e, 0.5)
            txt(c, l, x + w / 2, 748, "s", 29, WHITE if tax else INK, e, 0.5)
            x += w
        for k, (l, on) in enumerate(
            (
                ("At most half of the gain counts as income,", hal + 0.5),
                ("all of it in the year he is paid.", hal + 0.5),
            )
            if i == 0
            else (
                ("17% counts as income. His age when the pension", sev + 0.5),
                ("starts sets that share, and it never changes.", sev + 0.5),
            )
        ):
            txt(c, l, x0 + 40, 858 + k * 42, "r", 30, SOFT, a * ap(t, on))
    txt(
        c,
        "Contracts signed since 2012, as the law stands in January 2027. “At most”, because 15% of a gain made in funds is free of tax on top.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, sav),
    )


CSVS = ("model_point_table", "mort_table", "lapse_table", "charge_table", "fund_scenario_table", "rentenfaktor_table")
CONTRACTS = (  # the thirteen model points
    "man 37, the contract in this video",
    "woman 50, €50,000 at once",
    "man 30, pays every three months",
    "woman 45, more cover at death",
    "man 25, the dearest price list",
    "man 30, eight years into it",
    "woman 40, stops paying after ten years",
    "man 47, safer funds at the end",
    "woman 35, pays in extra, takes some out",
    "man 28, payments rise by 3% a year",
    "woman 35, a tariff without commission",
    "man 55, a market that falls",
    "woman 42, pension from 70",
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "FRV_DE_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("FRV_DE_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.6 + i * 0.07) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.07, da + 0.55 + i * 0.07))
        y = 262 + i * 110
        card(c, 96, y, 410, 72, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 45, "m", 26, SOFT, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(508, y + 36), (570, y + 36), (640, 573)], t + i * 0.13, AMBER, g, 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 640, 473, 260, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 770, 557, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 770, 611, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(900, 573), (990, 573)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 990, 473, 260, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1120, 557, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1120, 611, "m", 27, TEAL, f * h, 0.5)
    for i, l in enumerate(CONTRACTS):
        f = a * ap(t, pj + 0.4 + i * 0.08)
        y = 228 + i * 55.6
        pipe(c, [(1250, 573), (1284, 573), (1284, y + 25), (1314, y + 25)], t + i * 0.17, TEAL, f, 2, 0.6, 5)
        card(c, 1314, y, 510, 50, TEAL, f, 10)
        txt(c, f"[{i + 1}]", 1330, y + 29, "M", 21, WHITE, f)
        txt(c, l, 1394, y + 29, "r", 22, SOFT, f)
        k = P(t, mo + i * 0.03, mo + 2.0 + i * 0.03) * 40
        for j in range(40):
            rect(c, 1332 + j * 12, y + 39, 9, 4, mix(LINE, TEAL, clamp(k - j)), f, 2)


STEP = [  # name, cells, note, value, colour, and the words that bring it up
    ("He pays", "prem_pp(0)", "", eur(M_["prem"]), AMBER, "In the first month"),
    (
        "Charges on it",
        "charge_acq_pp(0), charge_admin_prem_pp(0)",
        "",
        f"−€{M_['prem'] - M_['into']:.0f}",
        RED,
        "a hundred and sixty",
    ),
    ("He buys units", "units_bought_pp(0)", "€162 at €100 each", f"+{M_['bought']:.4f}", TEAL, "one point six two"),
    (
        "The price goes up",
        "unit_price(0)",
        "5% a year, less the fund’s costs",
        eur(M_["price"], 2),
        LIME,
        "The price goes up",
    ),
    (
        "Charges take units away",
        "units_cancelled_pp(0)",
        "€3.04 at that price",
        f"−{M_['off']:.4f}",
        RED,
        "Then the charges",
    ),
    ("What is left", "units_pp(1)", f"worth {eur(M_['av'], 2)}", f"{M_['units']:.4f}", TEAL, "What is left"),
    (
        "Contracts still open",
        "pols_if(1)",
        "after deaths 0.005%, leavers 0.51%",
        f"{M_['left']:.2%}",
        WHITE,
        "Last, the model",
    ),
]


def coin(c, x, y, r, col, a, share=1.0, start=-90.0, off=0.0):
    """a unit, or a share of one: a round coin, or a slice of it, moved outwards by off"""
    if a < 0.004 or share <= 0:
        return
    if share >= 0.9999:
        circ(c, x, y, r, col, a)
        return
    an = math.radians(start + share * 180)
    o = skia.Rect.MakeXYWH(x - r + off * math.cos(an), y - r + off * math.sin(an), 2 * r, 2 * r)
    c.drawArc(o, start, share * 360, True, pt(col, a))


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, counted in units")
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[1], t = 0", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "The first month", 1824, 138, "r", 27, SOFT, f, 1)
    on = [T(s[5], -0.1) for s in STEP]
    for i, (n, fn, l, v, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.05) * lerp(0.4, 1, h)
        y = 228 + i * 103.4
        card(c, 96, y, 980, 94, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 144, y + 47, 22, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 144, y + 56, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 192, y + 41, "s", 32, WHITE, f)
        txt(c, fn, 192, y + 75, "m", 23, mix(SOFT, col, 0.5), f)
        txt(c, l, 192 + tw(fn, "m", 23) + 22, y + 75, "r", 24, SOFT, f)
        txt(c, v, 1048, y + 63, "b", 45, col, f * h, 1)
    # the units themselves
    q = a * ap(t, t0 + 0.3)
    buy, up, off, lef, las = on[2], on[3], on[4], on[5], on[6]
    card(c, 1110, 228, 714, 500, mix(LINE, TEAL, P(t, buy, buy + 0.4)), q, 20)
    txt(c, "His units", 1150, 290, "b", 38, TEAL, q)
    gone = io(P(t, off + 0.2, off + 1.0))
    num = lerp(M_["bought"], M_["units"], gone) * P(t, buy, buy + 0.5)
    txt(c, f"{num:.2f}", 1784, 298, "b", 60, TEAL, a * ap(t, buy), 1)
    R, y, sliver = 122, 512, M_["off"]
    for x in (1308, 1626):
        circ(c, x, y, R + 9, LINE, q, 2)
    circ(c, 1308, y, R + 9, LIME, a * io(P(t, up, up + 0.6)) * (1 - 0.6 * P(t, off, off + 0.4)), 4)
    e = ap(t, buy + 0.1, 0.6)
    coin(c, 1308, y, R * e, TEAL, a * e)
    e = ap(t, buy + 0.35, 0.6)
    coin(c, 1626, y, R * e, TEAL, a * e, 0.62 - sliver * (t >= off))
    if t >= off:
        col = mix(TEAL, RED, P(t, off, off + 0.3))
        coin(c, 1626, y, R * e, col, a * e, sliver, -90 + (0.62 - sliver) * 360, 46 * gone)
    txt(c, "1 unit", 1308, y + 12, "b", 36, INK, a * ap(t, buy + 0.5), 0.5)
    txt(c, "0.62", 1666, y + 30, "b", 36, INK, a * ap(t, buy + 0.7) * (1 - P(t, off + 0.3, off + 0.6)), 0.5)
    txt(c, "0.59", 1666, y + 30, "b", 36, INK, a * P(t, off + 0.7, off + 1.0), 0.5)
    txt(c, "0.03", 1518, y + R + 4, "b", 34, RED, a * ap(t, off + 0.6), 1)
    p = lerp(M_["open"], M_["price"], io(P(t, up, up + 0.7)))
    txt(c, "the price of one unit:", 1150, 700, "r", 30, SOFT, q)
    txt(
        c,
        eur(p, 2),
        1150 + tw("the price of one unit:", "r", 30) + 14,
        702,
        "b",
        36,
        mix(WHITE, LIME, P(t, up, up + 0.4)),
        q,
    )
    txt(c, f"worth {eur(M_['av'], 2)}", 1784, 344, "s", 31, TEAL, a * ap(t, lef + 0.1), 1)
    # and the contracts that end
    card(
        c, 1110, 752, 714, 194, mix(LINE, WHITE, 0.6 * P(t, las, las + 0.4)), q * lerp(0.4, 1, P(t, las, las + 0.4)), 20
    )
    txt(c, "Of 200 contracts,", 1150, 806, "s", 30, WHITE, a * ap(t, las))
    txt(c, "one leaves", 1150 + tw("Of 200 contracts, ", "s", 30), 806, "s", 30, PEACH, a * ap(t, las + 0.5))
    for i in range(200):
        x, yy = 1160 + (i % 50) * 12.72, 842 + i // 50 * 24
        k = ap(t, las + 0.7) if i == 137 else 0
        circ(c, x, yy, 4.6 + 3.2 * k, mix(SOFT, PEACH, k), a * ap(t, las + 0.1 + i * 0.001) * (1 if i == 137 else 0.75))


def s_split(c, t, a, t0):
    T = lambda w, d=0: at("split", w, d)
    head(c, t, a, t0, "The model", "Whose money is it?")
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[1].result_cf()", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "For each contract sold, until 67", 1824, 138, "r", 27, SOFT, f, 1)
    sav, alm, thou, fou, why, lea, chg, cst = (
        T(w, -0.1)
        for w in (
            "The fund is",
            "almost everything",
            "sixty-five",
            "only four",
            "That is why",
            "leaves the fund",
            "It counts",
            "and the costs",
        )
    )
    paid = SUM["claims_maturity"] + SUM["claims_lapse"] + SUM["claims_death"]
    dim = lerp(1, 0.5, P(t, lea, lea + 0.5))
    # everything that is paid out, and where it comes from
    q = a * ap(t, t0 + 0.25) * dim
    card(c, 96, 228, 1728, 350, mix(LINE, TEAL, P(t, sav, sav + 0.4)), q, 20)
    txt(c, "Paid out", 136, 288, "b", 38, WHITE, q)
    txt(c, eur(paid), 1784, 290, "b", 46, WHITE, q * ap(t, thou), 1)
    x, K = 136, 1648 / paid
    for i, (n, v, col) in enumerate(
        (
            ("when he is 67", SUM["claims_maturity"], PINK),
            ("to those who leave", SUM["claims_lapse"], PEACH),
            ("deaths", SUM["claims_death"], BLUE),
        )
    ):
        e = io(P(t, t0 + 0.5 + i * 0.25, t0 + 1.2 + i * 0.25))
        rect(c, x + 1, 316, v * K * e - 2, 84, col, q * (e > 0), 6)
        g = q * P(e, 0.7, 1)
        if i < 2:
            txt(c, n, x + 24, 368, "s", 30, INK, g)
            txt(c, eur(v), x + v * K - 24, 370, "b", 34, INK, g, 1)
        x += v * K
    txt(c, f"deaths {eur(SUM['claims_death'])}", 1784, 432, "s", 27, BLUE, q * ap(t, t0 + 1.5), 1)
    e = io(P(t, alm, alm + 1.1))
    rect(c, 137, 456, 1646 * e, 60, TEAL, q * (e > 0), 6)
    txt(c, "from the saver’s own units", 160, 497, "s", 30, INK, q * P(e, 0.4, 0.7))
    txt(c, eur(SUM["av_releases"]), 1740, 499, "b", 34, INK, q * P(e, 0.9, 1) * ap(t, thou), 1)
    e = ap(t, fou)
    rect(c, 1780, 450, 4, 72, WHITE, q * e)
    l = "from the insurer, thinner than this line"
    txt(c, l, 1784, 559, "r", 28, SOFT, q * ap(t, fou + 0.3), 1)
    txt(c, "€4", 1784 - tw(l, "r", 28) - 14, 560, "b", 38, WHITE, q * e, 1)
    # the insurer's own cash flow
    h = P(t, why, why + 0.4)
    q = a * ap(t, t0 + 0.35) * lerp(0.4, 1, h)
    card(c, 96, 602, 1728, 344, mix(LINE, GREEN, h), q, 20)
    txt(c, "The insurer’s own cash flow", 136, 662, "b", 38, WHITE, q)
    txt(c, "net_cf", 1784, 660, "m", 28, GREEN, q, 1)
    chin = (
        ("for selling", SUM["charge_acq"]),
        ("for running", SUM["charge_admin_prem"]),
        ("out of the fund", SUM["charge_admin_fund"] + SUM["charge_policy_fee"] + SUM["charge_risk"]),
    )
    cout = (("commission", SUM["commissions"]), ("other", SUM["expenses"]), ("", SUM["death_strain"]))
    K = 1180 / sum(v for _, v in chin)
    for j, (l, parts, col, s) in enumerate((("charges in", chin, RED, chg), ("costs out", cout, GREY, cst))):
        y, x = 692 + j * 78, 360
        txt(c, l, 136, y + 42, "s", 32, col if j == 0 else SOFT, q)
        for i, (n, v) in enumerate(parts):
            e = io(P(t, s + i * 0.2, s + 0.6 + i * 0.2))
            rect(c, x + 1, y, max(2, v * K - 2) * e, 62, col, a * (e > 0), 6)
            if n:
                txt(c, n, x + 18, y + 41, "s", 27, INK, a * P(e, 0.6, 1))
                txt(c, eur(v), x + v * K - 16, y + 42, "b", 30, INK, a * P(e, 0.8, 1), 1)
            x += v * K
        txt(c, eur(sum(v for _, v in parts)), 1784, y + 46, "b", 42, col if j == 0 else SOFT, a * ap(t, s + 0.8), 1)
    e, x = io(P(t, cst + 0.9, cst + 1.5)), 360 + sum(v for _, v in cout) * K
    rect(c, x + 1, 848, (SUM["net_cf"] * K - 2) * e, 62, GREEN, a * (e > 0), 6)
    txt(c, "left", x + 18, 889, "s", 30, INK, a * P(e, 0.6, 1))
    txt(c, eur(SUM["net_cf"]), x + SUM["net_cf"] * K - 16, 890, "b", 32, INK, a * P(e, 0.8, 1), 1)
    e = ap(t, cst + 1.5)
    check(c, 152, 882, 14, GREEN, a, P(t, cst + 1.5, cst + 1.9), 6)
    txt(c, "check_net_cf()", 184, 890, "m", 26, SOFT, a * e)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    f = a * ap(t, t0 + 0.3)
    txt(c, "Projection[1], t = 0 to 359", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "360 months", 1824, 138, "r", 27, SOFT, f, 1)
    card(c, 96, 228, 1728, 718, LINE, f, 20)
    X = X_(140, 1330, 37, 67)
    Y0, K, U = 880, 590 / AV[-1], 20
    m = month_at(t, [(T("repeats", -0.2), 1), (film.EN["repeat"] + 0.1, N)])
    line(c, X(37), Y0, X(67), Y0, MUTED, f, 2)
    bw = X(38) - X(37) - 6
    for i in range(30):
        e = clamp(m / 12 - i)
        if e > 0:
            j = 12 * i + 11
            stack(
                c,
                X(37 + i) + 3,
                Y0 - 1,
                bw,
                UNITS[j] / U,
                PRICE[j] * U * K * out(e),
                TEAL,
                f * (0.55 if m >= 12 * i + 13 else 1),
            )
    for g in range(37, 68, 10):
        txt(c, str(g) if g > 37 else "age 37", X(g), Y0 + 42, "r", 26, MUTED, f, 0.5 if g > 37 else 0)
    k = max(0, min(N, round(m)) - 1)
    txt(c, "one brick is 20 units", X(37) + 4, 300, "r", 28, SOFT, f)
    txt(c, "as thick as their price", X(37) + 4, 338, "r", 28, SOFT, f)
    for i, (l, v, col) in enumerate(
        (
            ("month", f"{k + 1}", WHITE),
            ("units", f"{UNITS[k]:,.2f}", TEAL),
            ("price of one", eur(PRICE[k], 2), LIME),
            ("worth", eur(AV[k]), TEAL),
        )
    ):
        y = 330 + i * 156
        txt(c, l, 1400, y, "r", 32, SOFT, f)
        txt(c, v, 1400, y + 70, "b", 72 if i else 84, col, f)


def s_life(c, t, a, t0):
    T = lambda w, d=0: at("life", w, d)
    head(c, t, a, t0, "The results", "One contract, if he stays")
    txt(c, "Projection[1]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.4), 1)
    txt(c, "The fund earns 5% a year", 1824, 138, "r", 27, SOFT, a * ap(t, T("The fund is assumed", -0.1)), 1)
    fiv, fst, hold, pul, six, rea, twe, pen = (
        T(w, -0.1)
        for w in (
            "The fund is assumed",
            "At first",
            "hold it below",
            "Then it pulls",
            "At sixty-seven",
            "it has reached",
            "At twenty-five",
            "that is a pension",
        )
    )
    q = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 1174, 718, LINE, q, 20)
    # first a close look at ten years, then all thirty
    z = io(P(t, pul - 0.1, pul + 1.3))
    yrs, top = lerp(10, 30, z), math.exp(lerp(math.log(29e3), math.log(141e3), z))
    X = X_(250, 1226, 0, yrs)
    Y0 = 872
    Y = lambda v: Y0 - v / top * 540
    m = month_at(t, [(fiv, 0), (hold + 1.2, 118), (pul, 120), (rea + 0.2, N)])
    for v in (1e4, 2e4, 5e4, 1e5):
        g = q * ((1 - P(z, 0, 0.5)) if v < 3e4 else P(z, 0.5, 1))
        if Y(v) > 300:
            line(c, X(0), Y(v), 1226, Y(v), LINE, g, 1.5)
            txt(c, eur(v), X(0) - 14, Y(v) + 9, "r", 25, MUTED, g, 1)
    line(c, X(0), Y0, 1226, Y0, MUTED, q, 2)
    for u in (0, 5, 10, 20, 30):
        if X(u) <= 1228:
            g = q * ((1 - P(z, 0, 0.5)) if u == 5 else P(z, 0.5, 1) if u > 10 else 1)
            txt(c, str(37 + u) if u else "age 37", X(u), Y0 + 42, "r", 25, MUTED, g, 0.5 if u else 0)
    fu = [(X(k / 12), Y(v)) for k, v in upto(AV, m)]
    pa = [(X(k / 12), Y(v)) for k, v in upto(PAID, m)]
    cut = min(len(fu), 96)
    area(c, fu, [(fu[0][0], Y0), (fu[-1][0], Y0)], TEAL, q * 0.24)
    area(c, pa[:cut], fu[:cut], RED, q * 0.75)
    area(c, fu[95:], pa[95:], LIME, q * 0.35)
    poly(c, pa, AMBER, q, 5)
    poly(c, fu, TEAL, q, 7)
    g = a * ap(t, hold) * (1 - P(z, 0, 0.3))
    txt(c, "paid in", X(4.1) - 20, Y(PAID[49]) - 26, "s", 30, AMBER, a * ap(t, fst) * (1 - P(z, 0, 0.3)), 1)
    txt(c, "his fund, after the charges", X(5) + 30, Y(AV[59]) + 52, "s", 30, TEAL, g)
    e = a * ap(t, pul + 0.9)
    u = 95 / 12
    circ(c, X(u), Y(AV[94]), 9, WHITE, e)
    line(c, X(u), Y(AV[94]) - 14, X(u), Y(AV[94]) - 96, WHITE, e * 0.8, 2, [5, 6])
    txt(c, "level at 44", X(u), Y(AV[94]) - 112, "s", 28, WHITE, e, 0.5)
    e = a * ap(t, rea)
    txt(c, eur(TOTAL), 1214, Y(TOTAL) + 92, "b", 42, AMBER, e, 1)
    txt(c, "paid in", 1214, Y(TOTAL) + 130, "s", 29, AMBER, e, 1)
    txt(c, eur(AV[-1]), 1180, Y(AV[-1]) + 8, "b", 54, TEAL, e, 1)
    circ(c, X(30), Y(AV[-1]), 11, TEAL, e)
    # from the fund to the pension
    q = a * ap(t, t0 + 0.35) * lerp(0.4, 1, P(t, six, six + 0.4))
    card(c, 1294, 228, 530, 718, mix(LINE, PINK, P(t, pen, pen + 0.4)), q, 20)
    cx = 1559
    txt(c, "At 67", cx, 290, "b", 40, WHITE, q, 0.5)
    n = AV[-1] / 1e4
    for i in range(13):
        e = ap(t, rea + 0.2 + i * 0.05, 0.35)
        rect(c, 1332 + i * 35, 326 + 10 * (1 - e), 30 * min(1, n - i), 50, TEAL, a * e, 5)
    txt(c, "almost thirteen times €10,000", cx, 416, "r", 29, SOFT, a * ap(t, rea + 0.9), 0.5)
    arrow(c, cx, 440, cx, 472, SOFT, a * ap(t, twe), 5, io(P(t, twe, twe + 0.4)))
    gate(c, cx - 52, 488, 104, 150, q * lerp(0.4, 1, ap(t, twe)))
    txt(c, "€25", cx - 76, 560, "b", 42, PURPLE, a * ap(t, twe), 1)
    txt(c, "for each", cx - 76, 596, "r", 27, SOFT, a * ap(t, twe + 0.2), 1)
    txt(c, "at least,", cx + 76, 560, "r", 27, SOFT, a * ap(t, twe + 0.4))
    txt(c, "for life", cx + 76, 596, "r", 27, SOFT, a * ap(t, twe + 0.4))
    arrow(c, cx, 652, cx, 686, SOFT, a * ap(t, pen), 5, io(P(t, pen, pen + 0.4)))
    e = ap(t, pen + 0.3)
    txt(c, eur(PENSION), cx, 808 + 14 * (1 - e), "b", 118, PINK, a * e, 0.5)
    txt(c, "a month", cx, 866, "r", 36, SOFT, a * e, 0.5)


def s_costs(c, t, a, t0):
    T = lambda w, d=0: at("costs", w, d)
    head(c, t, a, t0, "The results", "What the charges cost him")
    wout, amt, fiv, bec, ger, mor, thr = (
        T(w, -0.1)
        for w in (
            "Without them",
            "a hundred and sixty-four",
            "His five percent",
            "three point seven",
            "and in Germany",
            "More than half",
            "three quarters",
        )
    )
    C = D["costs"]
    parts = (  # what each charge takes, in the order in which they are added
        ("Selling it", "2.5% of all payments", RED, 0.95),
        ("Running it", "4% of each payment", RED, 0.72),
        ("€3 a month", "and the cover at death", RED, 0.5),
        ("The insurer’s share", "0.30% a year", RED, 1),
        ("The fund’s costs", "0.45% a year", ROSE, 1),
    )
    q = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 1010, 718, LINE, q, 20)
    X, Y0 = X_(232, 1062, 0, N), 872
    Y = lambda v: Y0 - v * 548 / 170e3
    for v in (5e4, 1e5, 1.5e5):
        line(c, X(0), Y(v), X(N), Y(v), LINE, q, 1.5)
        txt(c, eur(v), X(0) - 14, Y(v) + 9, "r", 25, MUTED, q, 1)
    line(c, X(0), Y0, X(N), Y0, MUTED, q, 2)
    for g in range(37, 68, 10):
        txt(c, str(g) if g > 37 else "age 37", X(12 * (g - 37)), Y0 + 42, "r", 25, MUTED, q, 0.5 if g > 37 else 0)
    P_ = [[(X(0), Y0)] + [(X(i + 1), Y(v[i])) for i in range(2, N, 3)] for v in C]
    k = io(P(t, t0 + 0.4, t0 + 1.9))
    n = max(2, round(len(P_[5]) * k))
    area(c, P_[5][:n], [(p, Y0) for p, _ in P_[5][:n]], TEAL, q * 0.3)
    for i, (_, _, col, al) in enumerate(parts):
        e = io(P(t, mor - 0.6 + i * 0.16, mor + 0.1 + i * 0.16))
        w = io(P(t, wout, wout + 1.2))
        nn = max(2, round(len(P_[0]) * w))
        area(c, P_[i][:nn], P_[i + 1][:nn], RED, q * 0.34 * (w > 0) * (1 - e))
        area(c, P_[i], P_[i + 1], col, q * al * e * (1 if i > 2 else lerp(1, 0.62, P(t, thr, thr + 0.4))))
    poly(c, P_[5], TEAL, q, 7, k)
    poly(c, P_[0], WHITE, a, 4, io(P(t, wout, wout + 1.2)), [14, 10])
    e = a * ap(t, t0 + 1.7)
    txt(c, "his fund", X(N) - 16, 742, "s", 32, TEAL, e, 1)
    txt(c, eur(C[5][-1]), X(N) - 16, 796, "b", 50, TEAL, e, 1)
    e = a * ap(t, amt)
    txt(c, "without charges", X(N) - 92, Y(C[0][-1]) - 38, "s", 32, WHITE, a * ap(t, wout + 0.4), 1)
    txt(c, eur(C[0][-1]), X(N) - 92, Y(C[0][-1]) + 16, "b", 50, WHITE, e, 1)
    # the same in percent a year
    x0 = 1130
    h = P(t, fiv, fiv + 0.4)
    q = a * ap(t, t0 + 0.35) * lerp(0.4, 1, h)
    card(c, x0, 228, 694, 252, mix(LINE, LIME, h * 0.7), q, 20)
    txt(c, "What a year earns him", x0 + 36, 282, "b", 34, WHITE, q)
    txt(c, "5.0%", x0 + 36, 370, "b", 80, LIME, a * ap(t, fiv))
    arrow(c, x0 + 254, 343, x0 + 322, 343, SOFT, a * ap(t, bec), 6, io(P(t, bec, bec + 0.4)))
    txt(c, f"{D['earned']['own']:.1%}", x0 + 354, 370, "b", 80, TEAL, a * ap(t, bec + 0.1))
    for i, l in enumerate(("a gap of 1.3 points. Insurers have to show it,", "before he signs, as the Effektivkosten")):
        txt(c, l, x0 + 36, 418 + i * 38, "r", 29, SOFT, a * ap(t, ger + 0.2))
    # where it went
    h = P(t, mor - 0.6, mor - 0.2)
    q = a * ap(t, t0 + 0.45) * lerp(0.4, 1, h)
    card(c, x0, 504, 694, 442, mix(LINE, RED, h), q, 20)
    lost = C[0][-1] - C[5][-1]
    txt(c, "Where it went", x0 + 36, 562, "b", 34, WHITE, q)
    txt(c, eur(lost), x0 + 658, 564, "b", 40, WHITE, a * ap(t, mor - 0.4), 1)
    for i, (l, m, col, al) in enumerate(parts):
        v, y = C[i][-1] - C[i + 1][-1], 588 + i * 68 + (10 if i > 2 else 0)
        e = io(P(t, mor - 0.5 + i * 0.16, mor + 0.1 + i * 0.16))
        g = a * P(e, 0.3, 1) * (1 if i > 2 else lerp(1, 0.55, P(t, thr, thr + 0.4)))
        rect(c, x0 + 36, y + 2, 14, 54, col, g * al, 4)
        txt(c, l, x0 + 66, y + 26, "s", 27, WHITE, g)
        txt(c, m, x0 + 66, y + 55, "r", 23, SOFT, g)
        rect(c, x0 + 348, y + 12, 108 * v / 10400 * e, 34, col, g * al, 4)
        txt(c, eur(v), x0 + 572, y + 40, "b", 31, WHITE, g, 1)
    e = a * ap(t, mor + 0.7)
    y = 588 + 3 * 68 + 10
    brace(c, x0 + 592, y + 4, y + 124, WHITE, e)
    txt(c, f"{(C[3][-1] - C[5][-1]) / lost:.0%}", x0 + 636, y + 62, "b", 34, WHITE, e, 0.5)
    txt(c, "of it", x0 + 636, y + 94, "r", 26, SOFT, e, 0.5)
    txt(
        c,
        "The gap is the model’s own measure, not the legal one. Runs without charges are not part of delib. On its other price lists, the gap is 0.8 or 2.8 points.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, wout),
    )


MK = D["markets"]
ENDS = sorted(100 * v[-1] / 1e4 * RATE for v in MK)  # the pensions, from the worst market to the best
share = lambda L, p: lerp(
    L[int(p * 999)], L[int(p * 999) + 1], p * 999 % 1
)  # a share p of the sorted values lies below it
MARG = sorted(D["margins"])
FAN = X_(206, 860, 37, 67)
FY = lambda v: 872 - v * 560 / 420e3


def _fan():
    """the thousand funds, drawn once"""
    s = skia.Surface(W, H)
    c = s.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    c.clipRect(skia.Rect.MakeLTRB(FAN(37), 312, 868, 874))
    for v in MK:
        poly(c, [(FAN(37), FY(0))] + [(FAN(37.5 + i / 2), FY(100 * x)) for i, x in enumerate(v)], TEAL, 0.16, 1.6)
    return s.makeImageSnapshot()


FAN_IMG = _fan()
band = lambda i, k: sorted(v[i] for v in MK)[k] * 100
BANDS = [[(FAN(37), FY(0))] + [(FAN(37.5 + i / 2), FY(band(i, k))) for i in range(60)] for k in (100, 500, 900)]


def s_random(c, t, a, t0):
    T = lambda w, d=0: at("random", w, d)
    head(c, t, a, t0, "The results", "A thousand random markets")
    tho, rate, pen, mid, low, hig = (
        T(w, -0.1)
        for w in (
            "a thousand random",
            "The rate is the same",
            "The pension is not",
            "In the middle",
            "In the worst",
            "In the best",
        )
    )
    q = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 796, 718, mix(LINE, TEAL, P(t, tho, tho + 0.4)), q, 20)
    txt(c, "What his fund could be worth", 136, 288, "b", 34, TEAL, q)
    for v in (1e5, 2e5, 3e5, 4e5):
        line(c, FAN(37), FY(v), FAN(67), FY(v), LINE, q, 1.5)
        txt(c, f"€{v / 1000:,.0f}k", FAN(37) - 14, FY(v) + 9, "r", 25, MUTED, q, 1)
    line(c, FAN(37), 872, FAN(67), 872, MUTED, q, 2)
    for g in range(37, 68, 10):
        txt(c, str(g) if g > 37 else "age 37", FAN(g), 914, "r", 25, MUTED, q, 0.5 if g > 37 else 0)
    e = io(P(t, tho, tho + 2.4))
    if e > 0:
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(FAN(37), 300, (FAN(67) - FAN(37)) * e + 4, 580))
        c.drawImage(FAN_IMG, 0, 0, skia.SamplingOptions(), pt(WHITE, q))
        c.restore()
    for pts, s in zip(BANDS, (low, mid, hig)):
        poly(c, pts, WHITE, a * ap(t, s), 5)
    # through the same gate
    cx, g = 966, a * ap(t, t0 + 0.4) * lerp(0.35, 1, P(t, rate, rate + 0.4))
    pipe(c, [(896, 575), (1036, 575)], t, TEAL, g * P(t, rate, rate + 0.4), 3, 0.8, 6, "dots")
    gate(c, cx - 50, 500, 100, 150, g)
    txt(c, "€25", cx, 470, "b", 46, PURPLE, g, 0.5)
    txt(c, "for every", cx, 690, "r", 26, SOFT, g, 0.5)
    txt(c, "€10,000", cx, 722, "r", 26, SOFT, g, 0.5)
    # a thousand pensions
    q = a * ap(t, t0 + 0.35) * lerp(0.4, 1, P(t, pen, pen + 0.4))
    card(c, 1040, 228, 784, 718, mix(LINE, PINK, P(t, pen, pen + 0.4)), q, 20)
    txt(c, "His pension, from worst to best", 1080, 288, "b", 34, PINK, q)
    X = X_(1080, 1784, 0, 1000)
    Y = lambda v: 872 - v * 560 / 1120
    line(c, X(0), 872, X(1000), 872, MUTED, q, 2)
    e = io(P(t, pen, pen + 1.3))
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(X(0), 312, X(1000), 872))
    for i in range(0, 1000, 4):
        v = sum(ENDS[i : i + 4]) / 4
        grp = low if i < 100 else hig if i >= 900 else None
        col = PINK if grp is None else mix(PINK, WHITE, 0.55 * P(t, grp, grp + 0.4))
        rect(c, X(i), Y(v * e), X(4) - X(0) + 0.4, v * e / 2, col, a * (e > 0) * 0.85)
    c.restore()
    under = sum(v < TOTAL / 1e4 * RATE for v in ENDS)
    for k, s, l, al, dx, up in (
        (100, low, "a tenth get less", 0, 14, 74),
        (500, mid, "the middle", 0.5, 0, 24),
        (900, hig, "a tenth get more", 1, -14, 24),
    ):
        v = share(ENDS, k / 1000)
        x, y, e = X(k), Y(v), a * ap(t, s)
        line(c, x, 872, x, y - (up + 60 if al == 0 else 12), WHITE, e, 3)
        txt(c, eur(v), x + dx, y - up - 34, "b", 50, WHITE, e, al)
        txt(c, l, x + dx + (2 if al == 0 else 0), y - up, "r", 26, SOFT, e, al)
    txt(
        c,
        f"In {under} of the 1,000, his fund is worth less than he paid in.",
        1080,
        920,
        "r",
        26,
        SOFT,
        a * ap(t, low + 0.8),
    )
    txt(
        c,
        "The random markets are not part of delib: they swing by 15% a year around the model’s own growth of 5% a year, and were made up for this video.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, tho),
    )


def _exits():
    """the month in which each contract of a thousand ends, in order, and how: 1 leaves, 2 dies"""
    o, l, d = [], 0, 0
    for i in range(N):
        while l < round(1000 * D["left"][i]):
            o.append((i + 1, 1))
            l += 1
        while d < round(1000 * D["died"][i]):
            o.append((i + 1, 2))
            d += 1
    return o


EXITS = _exits()


def s_stay(c, t, a, t0):
    T = lambda w, d=0: at("stay", w, d)
    head(c, t, a, t0, "The results", "Who is still there at sixty-seven")
    six, few, jmp, tax, out_, abt = (
        T(w, -0.1)
        for w in (
            "six in every",
            "then fewer",
            "until a jump",
            "when the tax",
            "Out of a thousand",
            "about three hundred",
        )
    )
    m = month_at(t, [(six, 0), (few, 60), (jmp, 276), (jmp + 0.3, 300), (tax + 0.9, 312), (out_ + 0.4, N)])
    q = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 930, 718, LINE, q, 20)
    txt(c, "A thousand contracts", 136, 290, "b", 36, WHITE, q)
    txt(c, f"age {37 + int(min(m, N) // 12)}", 986, 292, "b", 44, WHITE, q, 1)
    gone = sum(x <= m for x, _ in EXITS)
    end = 7 * P(t, out_ + 0.4, out_ + 0.9)  # lets the last ones finish
    fin = P(t, abt, abt + 0.5)
    for i in range(1000):  # the first to go are at the far right
        k = 999 - i
        x, y = 142 + i // 25 * 21.3, 334 + i % 25 * 20.6
        v = ap(t, t0 + 0.3 + (i // 25) * 0.012)
        if k < gone:
            j = P(m + end, EXITS[k][0], EXITS[k][0] + 7)
            kind = (PEACH, BLUE)[EXITS[k][1] - 1]
            circ(c, x, y, lerp(9.5, 5.4, j), mix(WHITE, kind, clamp(j * 3)), q * v * lerp(1, 0.6, j))
        else:
            circ(c, x, y, 8, mix(TEAL, PINK, fin), q * v)
    nl, nd = sum(e == 1 for _, e in EXITS[:gone]), sum(e == 2 for _, e in EXITS[:gone])
    for x, l, v, col in (
        (256, "still there", 1000 - gone, mix(TEAL, PINK, fin)),
        (600, "left", nl, PEACH),
        (854, "died", nd, BLUE),
    ):
        txt(c, f"{v:,}", x, 914, "b", 44, col, q, 1)
        txt(c, l, x + 14, 912, "r", 30, SOFT, q)
    # how many leave in each year
    q = a * ap(t, t0 + 0.35)
    card(c, 1050, 228, 774, 718, mix(LINE, PEACH, P(t, six, six + 0.4)), q, 20)
    txt(c, "How many leave in a year", 1090, 290, "b", 36, PEACH, q)
    txt(c, "of every hundred still there", 1090, 328, "r", 27, SOFT, q)
    X, Y0, K = X_(1090, 1784, 37, 67), 872, 440 / 0.075
    line(c, X(37), Y0, X(67), Y0, MUTED, q, 2)
    for i, r in enumerate(D["leave_rate"]):
        e = (clamp(m / 12 - i + 0.6) if m < N else 1) * P(t, six, six + 0.4)
        now = m < N and int(m // 12) == i and t > six
        rect(
            c,
            X(37 + i) + 2,
            Y0 - r * K * out(e),
            X(38) - X(37) - 4,
            r * K * out(e),
            mix(PEACH, WHITE, 0.55 * now),
            a * (e > 0) * (1 if now or i == 25 or i < 5 else 0.72),
            4,
        )
    for g in (37, 47, 57, 62, 67):
        txt(
            c,
            str(g) if g > 37 else "age 37",
            X(g + 0.5) if g == 62 else X(g),
            Y0 + 42,
            "r",
            25,
            mix(MUTED, WHITE, g == 62 and P(t, jmp, jmp + 0.4)),
            q,
            0 if g == 37 else 1 if g == 67 else 0.5,
        )
    txt(c, "6", X(39.5), Y0 - 0.06 * K - 18, "b", 40, WHITE, a * ap(t, six + 0.4), 0.5)
    txt(c, "3", X(44.5), Y0 - 0.03 * K - 18, "b", 40, WHITE, a * ap(t, few + 0.3), 0.5)
    txt(c, "2", X(48), Y0 - 0.02 * K - 18, "b", 40, WHITE, a * ap(t, few + 0.6), 0.5)
    txt(c, "3", X(55.5), Y0 - 0.03 * K - 18, "b", 40, WHITE, a * ap(t, few + 1.2), 0.5)
    e = a * ap(t, jmp + 0.5)
    txt(c, "7.5", X(61.6), Y0 - 0.075 * K + 34, "b", 40, WHITE, e, 1)
    txt(c, "at 62: the tax rule is met", X(61.6), Y0 - 0.075 * K + 72, "r", 27, SOFT, a * ap(t, tax), 1)


def s_insurer(c, t, a, t0):
    T = lambda w, d=0: at("insurer", w, d)
    head(c, t, a, t0, "The results", "What the insurer earns")
    spe, sal, ear, stay, evn, end_, two, bad, wor, los = (
        T(w, -0.1)
        for w in (
            "it spends",
            "most of it",
            "It earns that",
            "but only if",
            "it breaks even",
            "In the end",
            "two thousand euros for each",
            "In a bad",
            "But even",
            "The losses",
        )
    )
    q = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 1010, 718, LINE, q, 20)
    txt(c, "The insurer’s money so far", 136, 290, "b", 36, WHITE, q)
    txt(c, "for each contract sold", 136, 328, "r", 27, SOFT, q)
    X = X_(226, 1062, 0, N)
    Y = lambda v: 606 - v * 250 / 2200
    for v in (-2000, -1000, 1000, 2000):
        line(c, X(0), Y(v), X(N), Y(v), LINE, q, 1.5)
        txt(c, eur(v), X(0) - 14, Y(v) + 9, "r", 25, MUTED, q, 1)
    line(c, X(0), Y(0), X(N), Y(0), MUTED, q, 2.5)
    txt(c, "€0", X(0) - 14, Y(0) + 9, "r", 25, MUTED, q, 1)
    for g in range(37, 68, 10):
        txt(c, str(g) if g > 37 else "age 37", X(12 * (g - 37)), 914, "r", 25, MUTED, q, 0.5 if g > 37 else 0)
    m = month_at(t, [(ear, 1), (stay, 40), (evn + 0.6, 101), (end_, 130), (two + 0.3, N)])
    # the first day, then month by month
    e = io(P(t, spe, spe + 0.6))
    st, se = D["start"]["commission"], D["start"]["setup"]
    k2 = 1 - P(t, ear + 0.3, ear + 1.1)
    for v0, v1, l, s in (
        (0, -st, f"{eur(st)} commission", sal),
        (-st, -st - se, f"{eur(se)} setting it up", sal + 0.25),
    ):
        rect(c, X(0) + 2, Y(v0) + 1, 74, (Y(v1) - Y(v0) - 2) * e, GREY, a * (e > 0) * lerp(0.25, 1, k2), 4)
        g, y = a * ap(t, s), (Y(v0) + Y(v1)) / 2
        line(c, X(0) + 84, y, X(0) + 176, y, MUTED, g * 0.8, 2)
        rect(c, X(0) + 182, y - 22, tw(l, "s", 30) + 16, 44, PANEL, g)
        txt(c, l, X(0) + 190, y + 11, "s", 30, WHITE, g)
    L = [(X(i + 1), Y(D["net"][i])) for i in range(N)]
    k = min(N, max(1, int(m)))
    if t > ear:
        pts = L[:k] + ([(X(m), Y(lerp(D["net"][k - 1], D["net"][k], m - k)))] if k < N else [])
        neg, pos = [p for p in pts if p[1] >= Y(0)], [p for p in pts if p[1] <= Y(0)]
        area(c, [(p[0], Y(0)) for p in neg], neg, RED, a * 0.35)
        area(c, pos, [(p[0], Y(0)) for p in pos], GREEN, a * 0.35)
        poly(c, neg + pos[:1], RED, a, 7)
        poly(c, neg[-1:] + pos, GREEN, a, 7)
    e = a * ap(t, evn + 0.6)
    circ(c, X(101), Y(0), 11, WHITE, e)
    txt(c, "even in the ninth year", X(101) + 6, Y(0) - 28, "b", 32, WHITE, e, 1)
    e = a * ap(t, two + 0.3)
    circ(c, X(N), Y(D["net"][-1]), 11, GREEN, e)
    txt(c, eur(SUM["net_cf"]), X(N) - 30, Y(D["net"][-1]) - 26, "b", 52, GREEN, e, 1)
    # the thousand markets once more
    h = P(t, bad, bad + 0.4)
    q = a * ap(t, t0 + 0.35) * lerp(0.4, 1, h)
    card(c, 1130, 228, 694, 718, mix(LINE, GREEN, h), q, 20)
    txt(c, "In a thousand random markets", 1170, 290, "b", 36, WHITE, q)
    txt(c, "what it earns, from worst to best", 1170, 328, "r", 27, SOFT, q)
    X = X_(1170, 1784, 0, 1000)
    Y = lambda v: 700 - v * 300 / 6000
    line(c, X(0), 700, X(1000), 700, MUTED, q, 2.5)
    e = io(P(t, bad, bad + 1.2))
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(X(0), 350, X(1000), 702))
    for i in range(0, 1000, 4):
        v = sum(MARG[i : i + 4]) / 4
        rect(c, X(i), Y(v * e), X(4) - X(0) + 0.4, v * e / 20, GREEN, a * (e > 0) * 0.85)
    c.restore()
    e = a * ap(t, wor + 0.3)
    circ(c, X(0) + 4, Y(MARG[0]), 9, WHITE, e)
    line(c, X(0) + 4, Y(MARG[0]), X(0) + 4, 546, WHITE, e, 3)
    txt(c, eur(MARG[0]), X(0) + 18, 536, "b", 50, WHITE, e)
    txt(c, "in the worst market", X(0) + 20, 572, "r", 26, SOFT, e)
    under = sum(v < TOTAL / 1e4 * RATE for v in ENDS)
    for i, (l, v, col, s) in enumerate(
        (
            ("markets where it loses money", "0", GREEN, wor + 1.0),
            ("markets where the saver does", f"{under}", RED, los),
        )
    ):
        y = 796 + i * 76
        txt(c, l, 1170, y, "r", 32, SOFT, a * ap(t, s))
        txt(c, v, 1784, y + 4, "b", 54, col, a * ap(t, s + 0.1), 1)
    txt(
        c,
        "The model stops at sixty-seven. What the promised rate may cost the insurer after that, and the profit it shares with its customers, are not in these figures.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, two),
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
            ("FRV_DE_S", "the model", "the model"),
            ("product-spec.md", "its specification", "its specification"),
            ("sources.md", "its sources", "and its sources"),
        )
    ):
        v = ap(t, at("end", w_, -0.1))
        x = 420 + i * 370
        card(c, x, 664 + 16 * (1 - v), 340, 120, TEAL, a * v, 14, INK)
        txt(c, n, x + 170, 714 + 16 * (1 - v), "M", 28, WHITE, a * v, 0.5)
        txt(c, l, x + 170, 754 + 16 * (1 - v), "r", 25, MUTED, a * v, 0.5)
    v = ap(t, at("end", "in delib"))
    txt(c, "delib/products/fondsgebundene_rentenversicherung", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


CHAPTERS = [("The product", "product", "tax"), ("The model", "model", "repeat"), ("The results", "life", "insurer")]
frame = film.play(globals(), CHAPTERS)
