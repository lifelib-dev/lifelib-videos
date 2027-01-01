"""Variable Annuity explainer: the product as it is sold in South Korea, and the VA_KR_S model of krlib."""

import math

import skia

from videokit import *

# a little longer on the pictures whose last figures come with the last words
film = Film(
    __file__,
    hold=dict(
        product=0.4, net=0.4, fees=0.7, leaving=0.7, month=0.5, ledgers=0.8, life=1.0, cases=1.1, stay=0.9, cash=1.0
    ),
)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber what is paid in, teal the account (deeper for the bond fund), pink the pension, red
# the charges (paler inside the funds), lime what the funds earn, blue death, purple what the insurer adds, peach those who
# leave early, grey the insurer's own costs.
D = film.data
AGE0, T60, N, PREM, PAID = D["age0"], D["t"], D["n"], D["prem"], D["total"]
AV, IN, BACK, CHARGE = D["av"], D["paid"], D["back"], D["charge"]  # model point 1, at the end of each month
M_, CASES, CF, SUM, PENSION = D["month"], D["cases"], D["cf"], D["sum"], D["pension"]["net"]
BOND, PEACH, ROSE, GREY = (38, 146, 178), (251, 146, 90), (252, 176, 176), (120, 133, 152)
won = lambda v, d=0: f"{'−' if v < 0 else ''}₩{abs(v):,.{d}f}"
mil = lambda v, d=1: f"₩{v / 1e6:,.{d}f}m"


def person(c, x, y, s, col, a):
    """a head and shoulders, s wide, standing on y"""
    circ(c, x, y - s * 0.87, s * 0.25, col, a)
    p = skia.Path()
    p.moveTo(x - s / 2, y)
    p.cubicTo(x - s / 2, y - s * 0.74, x + s / 2, y - s * 0.74, x + s / 2, y)
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a))


def cross(c, x, y, s, col, a, w=5):
    line(c, x - s, y - s, x + s, y + s, col, a, w)
    line(c, x - s, y + s, x + s, y - s, col, a, w)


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


def mesh(c, X, Y, depth, col, a, n=20, p=1.0, hole=None, rows=2, w=2.6, sag=lambda u: 0.0):
    """a safety net that hangs from a rope: X(u) and Y(u) are the rope, and u runs from 0 to 1, drawn up to p"""
    if a < 0.004 or p <= 0:
        return
    at_ = lambda u, r: (X(u), Y(u) + sag(u) * (1 - 0.25 * r / rows) + depth(u) * r / rows)
    torn = lambda u: hole is not None and hole[0] < u < hole[1]
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        if u1 > p + 1e-9 or torn((u0 + u1) / 2):
            continue
        for r in range(rows):
            for q0, q1 in (((u0, r), (u1, r + 1)), ((u0, r + 1), (u1, r))):
                line(c, *at_(*q0), *at_(*q1), col, a * 0.6, w)
    for r, ww, al in ((0, 7, 1.0), (rows, 3.5, 0.75)):
        m = 120
        for lo, hi in ((0, p),) if hole is None else ((0, min(p, hole[0])), (hole[1], p)):
            if hi > lo:
                poly(c, [at_(lerp(lo, hi, j / m), r) for j in range(m + 1)], col, a * al, ww)


# ---------- the opening picture, which the cover image shows too ----------
FALL = ((0, 0), (0.16, 0.13), (0.27, 0.06), (0.47, 0.45), (0.57, 0.38), (0.8, 0.86), (0.88, 0.79), (1, 1))


def picture(c, x, y, w, h, a, up, down, net, roll, bars, bounce=0.0, lw=9):
    """a market that climbs (up) and falls (down), the net that catches it, and the pension after it (bars of 0 to 1)"""
    gy, ny = y + h, y + h * 0.63  # the ground, and the height of the net
    hit, end = 0.63, 0.745
    xs = lambda u: x + w * end * u
    dip = lambda u: 15 * 4 * u * (1 - u)
    sag = lambda u: max(0.0, bounce) * math.exp(-(((u - hit / end) / 0.16) ** 2))
    Yn = lambda u: ny + dip(u)
    line(c, x, gy, x + w, gy, MUTED, a * 0.8, 3)
    # the funds
    L = [(x + (0.01 + i / 24 * 0.47) * w, y + h * (0.93 - 0.87 * v / JAG[-1])) for i, v in enumerate(JAG)]
    top, hx = L[-1], x + hit * w
    low = Yn(hit / end) + bounce - lw * 0.5
    F_ = [(lerp(top[0], hx, u), lerp(top[1], low, v)) for u, v in FALL]

    def part(Q, p):
        n = clamp(p) * (len(Q) - 1)
        k = int(n)
        q = Q[: k + 1]
        if k < len(Q) - 1 and n > k:
            q = q + [(lerp(Q[k][0], Q[k + 1][0], n - k), lerp(Q[k][1], Q[k + 1][1], n - k))]
        return q

    Q = part(L, up)
    if down > 0:
        Q = Q + part(F_, down)[1:]
    if roll > 0:
        Q = Q + [(xs(u), Yn(u) - lw * 0.5) for u in (lerp(hit / end, 1, clamp(roll) * j / 8) for j in range(1, 9))]
    area(c, Q, [(u, gy) for u, _ in Q], TEAL, a * 0.26)
    for u in (x, x + end * w):
        line(c, u, ny - 12, u, gy, PURPLE, a * net, 8)
    mesh(c, xs, Yn, lambda u: h * 0.115 * (4 * u * (1 - u)) ** 0.45, PURPLE, a, 20, io(net), None, 2, 3 * lw / 9, sag)
    poly(c, Q, TEAL, a, lw)
    circ(c, *Q[-1], lw * 1.55, WHITE, a * P(up, 0, 0.05))
    # the pension
    n = len(bars)
    x0, x1 = x + w * 0.795, x + w
    st = (x1 - x0) / n
    for i, v in enumerate(bars):
        bh = h * 0.27
        f = a * (1 - 0.62 * i / n)
        rect(c, x0 + i * st, gy - bh, st * 0.72, bh, PINK, f * 0.3 * P(up, 0.1, 0.4), 4, 2)
        rect(c, x0 + i * st, gy - bh * clamp(v), st * 0.72, bh * clamp(v), PINK, f, 4)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "South Korea", 104, 236 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Variable", "Annuity")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 412 + i * 180 + 30 * (1 - v), "b", 176, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 728 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "krlib · VA_KR_S", 104, 806 + 20 * (1 - v), "m", 32, MUTED, a * v)
    x, y, w, h = 1090, 250, 734, 600
    pen, inv, net = T("a pension", -0.2), T("in investment", -0.3), T("with a safety", -0.2)
    hit = T("underneath", 0.45)
    s = t - hit
    bounce = 58 * math.exp(-2.6 * s) * math.sin(7.5 * s) if s > 0 else 0.0
    bars = [io(P(t, hit + 1.5 + i * 0.3, hit + 2.0 + i * 0.3)) for i in range(6)]
    picture(
        c,
        x,
        y,
        w,
        h,
        a * ap(t, 0.3),
        io(P(t, 0.5, inv + 1.3)),
        P(t, hit - 0.75, hit) ** 1.5,
        P(t, net, net + 0.9),
        io(P(t, hit + 1.0, hit + 1.7)),
        bars,
        bounce,
    )
    txt(c, "Investment funds", x + 6, y + 40, "b", 40, TEAL, a * ap(t, inv))
    txt(c, "Safety net", x + w * 0.3, y + h - 62, "b", 40, PURPLE, a * ap(t, net + 0.5), 0.5)
    txt(c, "Pension", x + w, y + h * 0.73 - 24, "b", 40, PINK, a * ap(t, pen), 1)


X_ = lambda x0, x1, u0, u1: lambda u: lerp(x0, x1, (u - u0) / (u1 - u0))  # a horizontal axis from u0 to u1


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Saving for a pension, in funds")
    pay, ten, all_, buy, bon, sto, his, then, pen, liv = (
        T(w, -0.1)
        for w in (
            "He pays in",
            "for ten years",
            "thirty-six million",
            "The money buys",
            "half in bonds",
            "half in stocks",
            "His account",
            "Then, at sixty",
            "a pension",
            "for as long",
        )
    )
    # the man, and what he pays in
    f = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 340, 718, mix(LINE, AMBER, P(t, pay, pay + 0.4)), f, 20)
    person(c, 266, 430, 150, SOFT, f)
    txt(c, "Man, 40", 266, 492, "s", 34, WHITE, f, 0.5)
    for l, y, k, z, col, s in (
        ("pays in", 578, "r", 28, SOFT, pay),
        (won(PREM), 644, "b", 56, AMBER, pay + 0.2),
        ("a month", 688, "r", 28, SOFT, pay + 0.2),
        ("for ten years:", 776, "r", 28, SOFT, ten),
        (won(PAID), 838, "b", 46, AMBER, all_),
        ("in all", 880, "r", 28, SOFT, all_),
    ):
        txt(c, l, 266, y, k, z, col, a * ap(t, s), 0.5)
    # his account, in one made-up market
    f = a * ap(t, t0 + 0.4)
    card(c, 460, 228, 1364, 718, mix(LINE, TEAL, P(t, buy, buy + 0.4)), f, 20)
    X = X_(520, 1786, 40, 92)
    V = lambda v: 660 - v / 47e6 * 330
    m = month_at(t, [(buy, 0), (his - 0.15, 104), (then - 0.35, T60)])
    stock = [b + s for b, s in D["funds"]]
    bond = [b for b, _ in D["funds"]]
    out_ = io(P(t, pen + 0.1, pen + 1.0))  # at sixty the account turns into the pension
    g = a * (1 - 0.7 * out_)
    U = [(X(40 + i / 12), V(v)) for i, v in upto(stock, m)]
    B = [(X(40 + i / 12), V(v)) for i, v in upto(bond, m)]
    line(c, X(40), V(0), X(60), V(0), MUTED, f, 2)
    if m > 0:
        area(c, B, [(x, V(0)) for x, _ in B], BOND, g * 0.85)
        area(c, U, B, TEAL, g * 0.8)
        poly(c, U, WHITE, g, 3.5)
        circ(c, *U[-1], 11, WHITE, g)
    txt(c, "His account", X(40) + 6, 292, "b", 38, TEAL, a * ap(t, buy))
    txt(c, "units in funds", X(40) + 6, 332, "r", 28, SOFT, a * ap(t, buy + 0.3))
    dim = 1 - 0.55 * out_
    txt(c, "bonds", X(57.3), V(9.5e6), "b", 31, WHITE, a * ap(t, max(bon, his + 1.3)) * dim, 0.5)
    txt(c, "stocks", X(51.6), V(26.4e6), "b", 31, INK, a * ap(t, max(sto, his + 0.5)) * dim, 0.5)
    for l, u, col, s in (("half bonds", 0, BOND, bon), ("half stocks", 1, TEAL, sto)):
        e = a * ap(t, s)
        rect(c, X(40) + 286, 268 + u * 40, 26, 26, col, e, 5)
        txt(c, l, X(40) + 322, 291 + u * 40, "s", 28, WHITE, e)
    # each year's money: what he pays in, and the pension
    Z, K = 880, 112 / (12 * PREM)
    line(c, X(40), Z, X(92), Z, MUTED, f, 2)
    for g_ in range(40, 91, 10):
        txt(c, str(g_) if g_ > 40 else "age 40", X(g_), Z + 38, "r", 25, MUTED, f, 0.5 if g_ > 40 else 0)
    bw = X(41) - X(40) - 5
    for i in range(10):
        e = ap(t, lerp(pay + 0.2, all_ + 0.2, i / 9), 0.35)
        rect(c, X(40 + i) + 1, Z - 12 * PREM * K * e, bw, 12 * PREM * K * e, AMBER, a * (e > 0), 3)
    txt(c, "paid in", X(45), Z - 12 * PREM * K - 16, "s", 28, AMBER, a * ap(t, ten), 0.5)
    e = ap(t, then)
    line(c, X(60), 268, X(60), Z, WHITE, a * e, 3, [10, 10])
    txt(c, "60", X(60) + 16, 300, "b", 44, WHITE, a * e)
    pn = PENSION * stock[-1] / AV[-1]
    for i in range(31):
        e = ap(t, pen + 0.35 + i * 0.075, 0.35)
        f = a * (1 if i < 25 else 1 - (i - 24) / 8)
        rect(c, X(60 + i) + 3, Z - pn * K * e, bw, pn * K * e, PINK, f * (e > 0), 3)
    arrow(c, X(60) + 70, 470, X(60) + 70, 768, PINK, a * ap(t, pen), 7, out_)
    e = a * ap(t, pen + 0.2)
    txt(c, "Pension", X(60) + 124, 506, "b", 58, PINK, e)
    txt(c, "one payment a year", X(60) + 124, 554, "r", 31, SOFT, e)
    e = a * ap(t, liv)
    txt(c, "for as long as he lives,", X(60) + 124, 634, "s", 37, WHITE, e)
    txt(c, "and for at least ten years", X(60) + 124, 682, "r", 31, SOFT, e)
    txt(
        c,
        "The ups and downs are made up for this video. From three years before the pension, at least 80% has to be in bonds.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, his),
    )


def s_net(c, t, a, t0):
    T = lambda w, d=0: at("net", w, d)
    head(c, t, a, t0, "The guarantees", "A net with a hole in it")
    bad, die, fam, six, pen, hole, cash, no = (
        T(w, -0.1)
        for w in (
            "from a bad",
            "If he dies",
            "his family",
            "If he reaches",
            "his pension is",
            "But there is",
            "if he cashes",
            "nothing is",
        )
    )
    q = a * ap(t, t0 + 0.2)
    card(c, 96, 228, 1016, 718, LINE, q, 20)
    X = X_(190, 1056, 40, 60)
    V = lambda v: 880 - v / 44e6 * 560
    grid(c, X(40), X(60), V, [(v, f"₩{v / 1e6:.0f}m") for v in (10e6, 20e6, 30e6, 40e6)], q)
    line(c, X(40), V(0), X(60), V(0), MUTED, q, 2)
    for g in range(40, 61, 5):
        txt(c, str(g), X(g), 922, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X(40) - 50, 922, "r", 24, MUTED, q, 0.5)
    # the net: what he has paid in
    Yn = lambda u: V(min(1.0, 2 * u) * PAID)
    uh, torn = (57 - 40) / 20, io(P(t, hole, hole + 0.5))
    balls = (  # words, age, colour, where the fall ends
        (fam, 53.5, BLUE, V(PAID)),
        (pen, 60, PURPLE, V(PAID)),
        (cash + 0.3, 57, PEACH, V(sum(D["falling"][203]))),
    )

    def sag(u):
        s = 0
        for tt, g, _, _ in balls[:2]:
            k = t - tt - 0.45
            if k > 0:
                s += 30 * math.exp(-3.2 * k) * math.sin(9 * k) * math.exp(-(((u - (g - 40) / 20) / 0.06) ** 2))
        return max(0.0, s)

    f = a * ap(t, t0 + 0.5)
    mesh(
        c,
        lambda u: X(40 + 20 * u),
        Yn,
        lambda u: 58 * min(1, 5 * u),
        AMBER,
        f,
        34,
        io(P(t, t0 + 0.5, t0 + 1.8)),
        (uh - 0.045 * torn, uh + 0.045 * torn) if torn > 0 else None,
        2,
        2,
        sag,
    )
    txt(c, "what he has paid in", X(43.6), V(28.5e6), "s", 29, AMBER, a * ap(t, t0 + 1.5), 0.5)
    # his account, in one falling market
    m = T60 * io(P(t, bad - 0.5, die - 0.1))
    L = [(X(40 + i / 12), V(v)) for i, v in upto([b + s for b, s in D["falling"]], m)]
    if m > 0:
        area(c, L, [(x, V(0)) for x, _ in L], TEAL, a * 0.25)
        poly(c, L, TEAL, a, 5)
        circ(c, *L[-1], 9, TEAL, a)
    txt(c, "his account, in a made-up market", X(51), V(4.4e6), "s", 29, TEAL, a * ap(t, bad + 1.2), 0.5)
    # three endings: two fall into the net, and one through the hole in it
    for i, (tt, g, col, y1) in enumerate(balls):
        k = P(t, tt, tt + (0.45 if i < 2 else 0.7)) ** 2
        y0 = 262
        on = a * ap(t, tt - 0.2, 0.2)
        s = t - tt - 0.45
        y = lerp(y0, y1, k) + (30 * math.exp(-3.2 * s) * math.sin(9 * s) if i < 2 and s > 0 else 0)
        line(c, X(g), y0, X(g), y, col, on * 0.55, 4, [3, 11])
        if i < 2:  # what the insurer adds
            e = ap(t, tt + 0.7)
            arrow(
                c,
                X(g),
                V(sum(D["falling"][min(T60 - 1, int((g - 40) * 12))])) - 8,
                X(g),
                V(PAID) + 22,
                col,
                a * e,
                7,
                e,
            )
        circ(c, X(g), y - 14, 15, col, on)
        circ(c, X(g), y - 14, 15, WHITE, on, 3)
    # and in words
    for i, (s0, s1, col, ti, l, tag, ok) in enumerate(
        (
            (
                die,
                fam,
                BLUE,
                "If he dies before 60",
                "At least what he has paid in",
                "every contract has to have it",
                1,
            ),
            (
                six,
                pen,
                PURPLE,
                "If he reaches 60",
                "A pension on at least that much",
                "optional since 2016, for a fee",
                1,
            ),
            (
                cash,
                no,
                PEACH,
                "If he cashes in before 60",
                "Nothing is guaranteed",
                "only the account, less a charge",
                0,
            ),
        )
    ):
        h = P(t, s0, s0 + 0.4)
        y = 228 + i * 246
        f = a * ap(t, t0 + 0.4 + i * 0.1) * lerp(0.35, 1, h)
        card(c, 1140, y, 684, 226, mix(LINE, col, h), f, 20)
        txt(c, ti, 1176, y + 62, "s", 32, col, f)
        e = a * ap(t, s1)
        txt(c, l, 1176, y + 124, "b", 38, WHITE, e)
        txt(c, tag, 1176, y + 182, "r", 28, SOFT, e)
        if ok:
            check(c, 1776, y + 54, 17, GREEN, e, P(t, s1 + 0.2, s1 + 0.6), 7)
        else:
            cross(c, 1776, y + 52, 14, RED, e, 7)


def s_fees(c, t, a, t0):
    T = lambda w, d=0: at("fees", w, d)
    head(c, t, a, t0, "What it costs", "Charges at three points")
    one, of3, two, most, nine, sml, thr, hal = (
        T(w, -0.1)
        for w in (
            "First, from",
            "of three hundred",
            "Second, from",
            "Most of that",
            "nine thousand",
            "however small",
            "Third, inside",
            "half a percent",
        )
    )
    w = 560
    for i, (s, ti, l, col) in enumerate(
        (
            (one, "From each premium", "before it reaches the funds", RED),
            (two, "From the account", "every month, by taking units away", RED),
            (thr, "Inside the funds", "day by day, in the price of a unit", ROSE),
        )
    ):
        x = 96 + i * 584
        h = P(t, s, s + 0.4)
        f = a * ap(t, t0 + 0.3 + i * 0.1) * lerp(0.4, 1, h)
        card(c, x, 228, w, 718, mix(LINE, col, h), f, 20)
        circ(c, x + 52, 282, 25, col, f * lerp(0.3, 1, h))
        txt(c, str(i + 1), x + 52, 292, "s", 29, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, ti, x + 94, 280, "b", 36, WHITE, f)
        txt(c, l, x + 94, 316, "r", 25, SOFT, f)
    # 1: a premium, in one bar
    Y0, H0 = 900, 500
    K = H0 / PREM
    e = io(P(t, of3, of3 + 0.9))
    x, bw = 136, 150
    rect(c, x, Y0 - H0 * e, bw, H0 * e, AMBER, a * (e > 0) * (1 - P(t, of3 + 1.0, of3 + 1.5)), 5)
    g = a * P(t, of3 + 1.0, of3 + 1.5)
    rect(c, x, Y0 - M_["into"] * K, bw, M_["into"] * K, TEAL, g, 5)
    rect(c, x, Y0 - H0, bw, M_["load"] * K - 4, RED, g, 5)
    txt(c, won(PREM), x + bw + 26, Y0 - H0 - 8, "b", 36, AMBER, a * ap(t, of3))
    for l, v, r, y in (
        ("for selling it", M_["acq"], D["rates"]["acq_charge"], 458),
        ("for running it", M_["admin"], D["rates"]["maint_charge_in"], 502),
    ):
        txt(c, f"{r:.2%}", x + bw + 26, y, "s", 27, RED, g)
        txt(c, l, x + bw + 124, y, "r", 27, SOFT, g)
    e = a * ap(t, T("about two hundred"))
    txt(c, won(M_["into"]), x + bw + 26, 690, "b", 52, TEAL, e)
    txt(c, "goes into the funds", x + bw + 26, 734, "r", 29, SOFT, e)
    # 2: the guarantee's fee, and how much of a small account it takes
    x = 96 + 584
    f = a * ap(t, most)
    txt(c, "Most of it: the guarantee at 60", x + 36, 392, "s", 30, PURPLE, f)
    e = a * ap(t, nine)
    txt(c, won(D["fixed"][0]), x + 36, 452, "b", 50, RED, e)
    txt(c, "a month for seven years", x + 36 + tw(won(D["fixed"][0]), "b", 50) + 14, 450, "r", 26, SOFT, e)
    txt(c, "and 0.25% of the account a year", x + 36, 494, "r", 26, SOFT, a * ap(t, nine + 0.9))
    f = a * ap(t, sml)
    txt(c, f"{won(D['fixed'][0])} as a share of the account", x + 36, 562, "s", 27, WHITE, f)
    Yb, Kb, n = 790, 190 / D["share"][0], 24
    line(c, x + 36, Yb, x + w - 36, Yb, MUTED, f, 2)
    st = (w - 72) / n
    for i in range(n):
        e = ap(t, sml + 0.1 + i * 0.04, 0.35)
        hh = max(2, D["share"][i] * Kb) * e
        rect(c, x + 36 + i * st, Yb - hh, st - 5, hh, RED, a * (e > 0), 3)
    txt(c, f"{D['share'][0]:.1%} in the first month", x + 36 + st + 8, Yb - 168, "s", 28, WHITE, a * ap(t, sml + 0.3))
    txt(c, f"{D['share'][11]:.1%} after a year", x + 36 + 11 * st, Yb - 36, "s", 28, WHITE, a * ap(t, sml + 0.8))
    for i, l in ((0, "month 1"), (11, "12"), (23, "24")):
        txt(c, l, x + 36 + ((i + 0.5) * st if i else 0), Yb + 30, "r", 23, MUTED, f, 0.5 if i else 0)
    wrap(
        c,
        (
            "Also: 0.07% a year for the guarantee at death,",
            "and ₩3,990 a month for running the contract",
            "once he has stopped paying in.",
        ),
        x + 36,
        864,
        "r",
        22,
        MUTED,
        a * ap(t, sml + 1.0),
    )
    # 3: the funds' own fee
    x = 96 + 2 * 584
    gr, ne = 3.0, 2.5
    K = 430 / gr
    e = io(P(t, thr + 0.1, thr + 0.9))
    bx, bw = x + 40, 150
    rect(c, bx, Y0 - gr * K * e, bw, gr * K * e, LIME, a * (e > 0) * (1 - ap(t, hal)), 5)
    g = a * ap(t, hal)
    rect(c, bx, Y0 - ne * K, bw, ne * K, TEAL, g, 5)
    rect(c, bx, Y0 - gr * K, bw, (gr - ne) * K - 4, ROSE, g, 5)
    f = a * ap(t, thr + 0.4)
    txt(c, "The funds earn 3% a year", bx, Y0 - gr * K - 26, "s", 30, LIME, f)
    txt(c, "0.5% a year", bx + bw + 26, 510, "b", 44, ROSE, g)
    txt(c, "bonds 0.4%, stocks 0.6%", bx + bw + 26, 550, "r", 25, SOFT, g)
    txt(c, "2.5% a year", bx + bw + 26, 700, "b", 52, TEAL, a * ap(t, hal + 0.5))
    txt(c, "reaches the account", bx + bw + 26, 744, "r", 29, SOFT, a * ap(t, hal + 0.5))
    txt(
        c,
        "The charges are taken from published Korean product documents. What the funds earn is an assumption of krlib.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, t0 + 0.6),
    )


def s_leaving(c, t, a, t0):
    T = lambda w, d=0: at("leaving", w, d)
    head(c, t, a, t0, "Cashing in early", "What he gets back")
    sur, fade, thr, noth, ten, less = (
        T(w, -0.1)
        for w in (
            "a surrender charge",
            "takes seven years",
            "In the first three",
            "and he gets nothing",
            "Even after ten",
            "he gets slightly",
        )
    )
    q = a * ap(t, t0 + 0.2)
    card(c, 96, 228, 1104, 718, LINE, q, 20)
    X = X_(210, 1164, 0, 144)
    V = lambda v: 652 - v * 322
    txt(c, "What he gets back, out of what he has paid in", 130, 284, "s", 31, WHITE, q)
    grid(c, X(0), X(144), V, [(v, f"{v:.0%}") for v in (0.25, 0.5, 0.75)], q)
    line(c, X(0), V(0), X(144), V(0), MUTED, q, 2)
    line(c, X(0), V(1), X(144), V(1), AMBER, q, 3, [12, 10])
    txt(c, "100%", X(0) - 14, V(1) + 8, "s", 23, AMBER, q, 1)
    for y in range(0, 13, 2):
        txt(c, str(y), X(12 * y), 924, "r", 24, MUTED, q, 0.5)
    txt(c, "years", X(0) - 58, 924, "r", 24, MUTED, q, 0.5)
    share = [b / i for b, i in zip(BACK, IN)]
    m = month_at(
        t, [(thr, 0), (noth + 0.2, 3), (ten, 12), (ten + 1.3, 84), (less + 0.1, 120), (EN["leaving"] + 0.4, 144)]
    )
    L = [(X(i), V(v)) for i, v in upto(share, m)]
    if m > 0:
        area(c, L, [(x, V(1)) for x, _ in L], RED, a * 0.16)
        poly(c, L, PEACH, a, 7)
        circ(c, *L[-1], 11, PEACH, a)
    e = a * ap(t, noth)
    circ(c, X(3), V(0), 14, WHITE, e, 4)
    txt(c, "nothing for three months", X(3) + 30, V(0) - 20, "s", 30, WHITE, e)
    # the charge itself
    Z, K = 886, 146 / CHARGE[0]
    line(c, X(0), Z, X(144), Z, MUTED, q, 2)
    for i in range(7):
        v = CHARGE[12 * i]
        e = ap(t, lerp(sur + 0.1, fade + 1.4, i / 6), 0.4)
        rect(c, X(12 * i) + 2, Z - v * K * e, X(12) - X(0) - 4, v * K * e, RED, a * (e > 0), 4)
    txt(c, won(CHARGE[0]), X(0) + 12, Z - 146 - 14, "b", 30, WHITE, a * ap(t, sur + 0.3))
    txt(c, "Surrender charge", X(49), Z - 128, "s", 31, RED, a * ap(t, sur))
    txt(c, "a seventh less every year", X(49), Z - 90, "r", 27, SOFT, a * ap(t, fade))
    txt(c, "gone after seven years", X(85.5), Z - 20, "s", 28, WHITE, a * ap(t, fade + 1.3))
    # in won
    f = a * ap(t, t0 + 0.35)
    card(c, 1224, 228, 600, 718, LINE, f, 20)
    txt(c, "He cashes in", 1260, 288, "b", 36, WHITE, f)
    for l, x, col in (("after", 1260, MUTED), ("has paid in", 1584, AMBER), ("gets back", 1790, PEACH)):
        txt(c, l, x, 352, "s", 26, col, f, 0 if x == 1260 else 1)
    line(c, 1256, 372, 1792, 372, LINE, f, 2)
    rows = (
        ("3 months", 3, noth),
        ("1 year", 12, ten),
        ("3 years", 36, ten + 0.6),
        ("7 years", 84, ten + 1.2),
        ("10 years", 120, less),
    )
    for i, (l, k, s) in enumerate(rows):
        y = 430 + i * 78
        e = a * ap(t, s)
        if i in (0, 4):
            rect(c, 1244, y - 47, 560, 68, PEACH, e * 0.16, 12)
        txt(c, l, 1260, y, "s", 31, WHITE, e)
        txt(c, f"{IN[k - 1]:,.0f}", 1584, y, "r", 30, AMBER, e, 1)
        txt(c, f"{BACK[k - 1]:,.0f}", 1790, y, "b", 32, PEACH if BACK[k - 1] else WHITE, e, 1)
    e = a * ap(t, less + 0.5)
    txt(c, won(BACK[119] - IN[119]), 1790, 842, "b", 56, WHITE, e, 1)
    txt(c, "after ten years of saving", 1790, 890, "r", 29, SOFT, e, 1)
    txt(
        c,
        "The model’s main case: the funds give 2.5% a year after their own fee.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, t0 + 0.6),
    )


CSVS = (
    "model_point_table",
    "mort_table",
    "lapse_table",
    "fund_table",
    "charge_table",
    "risk_prem_table",
    "return_scenario",
    "crediting_table",
)
CONTRACTS = (
    "man 40, the contract in this video",
    "as 1, a woman",
    "as 1, without the guarantee at 60",
    "as 1, with the funds at −1% a year",
    "as 1, with the funds at 3.75% a year",
    "man 55, five years of premiums",
    "woman 48, pension from 60",
    "man 35, who pays in extra",
    "woman 45, who takes money out",
    "woman 70, pension from 80",
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "VA_KR_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("VA_KR_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.6 + i * 0.07) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.07, da + 0.55 + i * 0.07))
        y = 236 + i * 88.5
        card(c, 96, y, 390, 64, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 41, "m", 25, SOFT, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(488, y + 32), (556, y + 32), (640, 570)], t + i * 0.13, AMBER, g, 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 640, 470, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 775, 554, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 775, 608, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(910, 570), (1010, 570)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1010, 470, 270, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1145, 554, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1145, 608, "m", 27, TEAL, f * h, 0.5)
    for i, l in enumerate(CONTRACTS):
        v = ap(t, pj + 0.4 + i * 0.1)
        f = a * v
        y = 228 + i * 72.2
        pipe(c, [(1280, 570), (1316, 570), (1316, y + 33), (1350, y + 33)], t + i * 0.17, TEAL, f, 2, 0.6, 5)
        card(c, 1350, y, 474, 66, TEAL, f, 11)
        txt(c, f"Projection[{i + 1}]", 1370, y + 27, "M", 21, WHITE, f)
        txt(c, l, 1370, y + 54, "r", 22, SOFT, f)
        k = P(t, mo, mo + 2.2) * 22
        for j in range(22):
            rect(c, 1572 + j * 10.6, y + 15, 7.4, 11, mix(LINE, TEAL, clamp(k - j)), f, 2)


STEP = [  # name, cell, note, value, colour, and the words that bring it up
    ("Premium", "prem_pp(0)", "the first of 120", M_["prem"], AMBER, "The premium"),
    ("Charges on it", "prem_charge_pp(0)", "8.67% of it", -M_["load"], RED, "its charges"),
    ("Into the funds", "prem_to_av_pp(0)", "buys units", M_["into"], TEAL, "and the rest"),
    ("Monthly charges", "mth_deduct_pp(0)", "₩9,000 of it for the guarantee", -M_["deduct"], RED, "The monthly"),
    ("The funds earn", "inv_income_pp(0)", "a month at 3% a year", M_["earned"], LIME, "The funds earn"),
    ("The funds’ fee", "mgmt_fee_pp(0)", "a month at 0.5% a year", -M_["fee"], ROSE, "and keep"),
    ("Left in the account", "av_pp(0)", "opens the next month", M_["av"], TEAL, "That leaves"),
    (
        "Contracts still open",
        "pols_if(1)",
        f"after deaths {M_['q']:.3%}, cash-ins {M_['w']:.1%}",
        f"{M_['open']:.1%}",
        WHITE,
        "Last, the model",
    ),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[1], t = 0", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "The first month", 1824, 138, "r", 27, SOFT, f, 1)
    on = [T(s[5], -0.1) for s in STEP]
    for i, (n, fn, l, v, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 7 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.05) * lerp(0.4, 1, h)
        y = 228 + i * 90.5
        card(c, 96, y, 950, 82, mix(LINE, col, h), f, 13, mix(PANEL, col, 0.2 * act))
        circ(c, 140, y + 41, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 140, y + 50, "s", 25, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 184, y + 36, "s", 30, WHITE, f)
        txt(c, fn, 184, y + 67, "m", 22, mix(SOFT, col, 0.5), f)
        txt(c, l, 184 + tw(fn, "m", 22) + 20, y + 67, "r", 22, SOFT, f)
        s = v if isinstance(v, str) else ("+" if i in (0, 4) else "−" if v < 0 else "") + f"₩{abs(v):,.0f}"
        txt(c, s, 1022, y + 56, "b", 41, col, f * h, 1)
    # the same month as a chart that starts at ₩255,000, so that the steps can be seen
    F0, Z, K = 255000, 862, 0.0108
    Y = lambda v: Z - (v - F0) * K
    w, X = 92, lambda i: 1106 + i * 99
    q = a * ap(t, t0 + 0.3)
    card(c, 1080, 228, 744, 716, LINE, q, 18)
    txt(c, "The account", 1114, 286, "b", 36, TEAL, q)
    txt(c, "bars start at ₩255,000", 1790, 286, "r", 23, MUTED, q, 1)
    line(c, X(0), Z, X(6) + w + 6, Z, MUTED, q, 2)
    a1 = M_["into"] - M_["deduct"]
    a2 = a1 + M_["earned"]
    bars = (  # name, from, to, colour, label
        ("premium", F0, M_["prem"], AMBER, "300,000"),
        ("charges", M_["prem"], M_["into"], RED, f"−{M_['load']:,.0f}"),
        ("in funds", F0, M_["into"], TEAL, f"{M_['into']:,.0f}"),
        ("monthly", M_["into"], a1, RED, f"−{M_['deduct']:,.0f}"),
        ("earned", a1, a2, LIME, f"+{M_['earned']:,.0f}"),
        ("fee", a2, M_["av"], ROSE, f"−{M_['fee']:,.0f}"),
        ("left", F0, M_["av"], TEAL, f"{M_['av']:,.0f}"),
    )
    for i, (n, v0, v1, col, s) in enumerate(bars):
        e = io(P(t, on[i], on[i] + 0.7))
        v = lerp(v0, v1, e)
        rect(c, X(i) + 4, min(Y(v0), Y(v)), w - 4, max(3, abs(Y(v) - Y(v0))), col, a * (e > 0), 4)
        g = a * P(e, 0.5, 1)
        txt(c, n, X(i) + w / 2 + 2, Z + 38, "s", 21, mix(MUTED, col, 0.8), q * lerp(0.5, 1, P(e, 0, 0.3)), 0.5)
        txt(c, s, X(i) + w / 2 + 2, Y(max(v0, v1)) - 14, "b", 21, WHITE, g, 0.5)
        if 0 < i:
            yy = Y(v0 if i not in (2, 6) else v1)
            line(c, X(i - 1) + w, yy, X(i) + 4, yy, SOFT, g * 0.7, 2, [5, 6])


L0, L1 = D["ledger"]["0"], D["ledger"][str(T60)]
ROWS = (  # section, row, insurer's ledger, funds' ledger, direction across the wall (1 is to the funds), words
    (0, "Premium", L0["premium"], 0, 0, "Most of each"),
    (0, "Into the funds", -L0["into"], L0["into"], 1, "crosses to the funds"),
    (0, "Charges on the account", L0["charges"], -L0["charges"], -1, "and the charges"),
    (
        0,
        "Costs, deaths, cash-ins",
        L0["gen"] - L0["premium"] + L0["into"] - L0["charges"],
        L0["sep"] - L0["into"] + L0["charges"],
        0,
        "cross back",
    ),
    (1, "The whole account", L1["whole"], -L1["whole"], -1, "so does the whole"),
    (1, "Pension and costs", L1["gen"] - L1["whole"], 0, 0, "to pay the pension"),
)


def s_ledgers(c, t, a, t0):
    T = lambda w, d=0: at("ledgers", w, d)
    head(c, t, a, t0, "The model", "Two accounts, two ledgers")
    law, apart, two, sixty, each, add, chk = (
        T(w, -0.1)
        for w in (
            "By law",
            "apart from",
            "So the model",
            "At sixty",
            "Each crossing",
            "so the two",
            "The model checks",
        )
    )
    xa, xb, xc, w, wc = 452, 944, 1436, 404, 388
    cols = (
        (xa, w, "The insurer’s money", "general account", "net_cf_gen", GREY, apart),
        (xb, w, "The funds", "separate account", "net_cf_sep", TEAL, law),
        (xc, wc, "The contract", "everything in and out", "net_cf", WHITE, add),
    )
    f = a * ap(t, t0 + 0.3)
    for x, ww, n, l, fn, col, s in cols:
        h = P(t, s, s + 0.4)
        g = f * lerp(0.35, 1, h)
        card(c, x, 228, ww, 718, mix(LINE, col, h), g, 20)
        txt(c, n, x + ww / 2, 278, "b", 35, WHITE if col is GREY else col, g, 0.5)
        txt(c, l, x + ww / 2, 314, "r", 25, SOFT, g, 0.5)
        txt(c, fn, x + ww / 2, 352, "m", 23, MUTED, g * ap(t, two if col is not WHITE else add), 0.5)
    # the wall between the two
    wx = (xa + w + xb) / 2
    g = a * ap(t, law)
    line(c, wx, 236, wx, 940, AMBER, g, 5, [4, 15])
    txt(c, "=", (xb + w + xc) / 2, 292, "b", 46, WHITE, a * ap(t, add), 0.5)
    rect(c, wx - 26, 250, 52, 52, INK, a * ap(t, add), 10)
    txt(c, "+", wx, 292, "b", 46, WHITE, a * ap(t, add), 0.5)
    rect(c, wx - 42, 322, 84, 40, INK, g, 8)
    txt(c, "by law", wx, 350, "s", 24, AMBER, g, 0.5)
    num = lambda v: "0" if abs(v) < 0.5 else f"{'+' if v > 0 else '−'}{abs(v):,.0f}"
    y = {0: 460, 1: 512, 2: 564, 3: 616, 4: 808, 5: 860}
    for i, l, l2 in ((0, "The first month", "t = 0"), (4, "At sixty", f"t = {T60}")):
        g = a * ap(t, two + 0.2 if i == 0 else sixty)
        txt(c, l, 96, y[i] - 52, "b", 30, AMBER, g)
        txt(c, l2, 96 + tw(l, "b", 30) + 16, y[i] - 52, "m", 24, MUTED, g)
    for i, (sec, l, va, vb, d, w_) in enumerate(ROWS):
        s = T(w_, -0.1) + (0.4 if w_ == "cross back" else 0)
        h = ap(t, s)
        yy = y[i]
        if d:  # a crossing: the same amount, out of one ledger and into the other
            k = ap(t, each) * (1 - 0.75 * P(t, add, add + 0.5))
            rect(c, xa + 14, yy - 37, xb + w - xa - 28, 50, WHITE, a * h * (0.06 + 0.13 * k), 10)
        txt(c, l, 96, yy, "s", 28, WHITE, a * h)
        for x, ww, v in ((xa, w, va), (xb, w, vb)):
            if v:
                txt(c, num(v), x + ww - 76, yy, "b", 33, LIME if v > 0 else RED, a * h, 1)
        if d:
            x0, x1 = (xa + w - 58, xb + 62) if d > 0 else (xb + 62, xa + w - 58)
            col = TEAL if d > 0 else RED if i == 2 else TEAL
            arrow(c, x0, yy - 11, x1, yy - 11, col, a * h, 6, io(P(t, s + 0.1, s + 0.7)))
            for j in range(3):
                v = (t * 0.55 + j / 3) % 1
                circ(c, lerp(x0, x1, v), yy - 11, 8, WHITE, a * h * math.sin(math.pi * v) * P(t, s + 0.7, s + 0.9))
        e = a * (ap(t, each + 0.3 + 0.15 * i) if d else ap(t, add))
        txt(c, num(va + vb), xc + wc - 92, yy, "b", 33, SOFT if d else LIME if va + vb > 0 else RED, e, 1)
    for i, (R, yy) in enumerate(((L0, 678), (L1, 922))):
        s = add + 0.3 + i * 0.35
        e = a * ap(t, s)
        for x, ww in ((xa, w), (xb, w), (xc, wc)):
            line(c, x + 40, yy - 44, x + ww - 40, yy - 44, LINE, e, 2)
        txt(c, "Total", 96, yy, "s", 28, WHITE, e)
        txt(c, num(R["gen"]), xa + w - 76, yy, "b", 35, WHITE, e, 1)
        txt(c, num(R["sep"]), xb + w - 76, yy, "b", 35, WHITE, e, 1)
        txt(c, num(R["net"]), xc + wc - 92, yy, "b", 35, WHITE, a * ap(t, s + 0.4), 1)
        check(c, xc + wc - 48, yy - 12, 16, GREEN, a, P(t, chk + 0.2 * i, chk + 0.2 * i + 0.4), 7)
    v = a * ap(t, chk + 0.3)
    wp = tw("check_net_cf()  true in all 960 months", "s", 25) + 44
    pill(c, 1824 - wp, 126, "check_net_cf()  true in all 960 months", GREEN, v, 25)
    txt(
        c,
        "In won, rounded, for one contract sold. By sixty, about nine in a hundred are left, so the amounts there are nine hundredths of one account.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, sixty),
    )


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    txt(c, "Projection[1]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.4), 1)
    q = a * ap(t, t0 + 0.15)
    x0, y0, pw, ph = 124, 400, 21.25, 41
    k = month_at(t, [(t0 + 0.2, 1), (T("nine hundred", -0.2), 14), (T("one hundred", 0.5), N)])
    for i in range(N):
        x, y = x0 + i // 12 * pw, y0 + i % 12 * ph
        o = clamp(k - i)
        col = AMBER if i < 120 else TEAL if i < T60 else PINK
        rect(c, x, y, pw - 3.5, ph - 5, mix(LINE, col, o), q * lerp(0.45, 0.95, o), 3)
    f = a * ap(t, t0 + 0.3)
    txt(c, "Each month opens with what the last one left.", 124, 312, "r", 34, SOFT, f)
    txt(c, f"{int(min(k, N))}", 1820, 316, "b", 104, WHITE, f, 1)
    txt(c, "months calculated", 1820, 360, "r", 28, MUTED, f, 1)
    for g in range(40, 120, 10):
        txt(
            c,
            str(g) if g > 40 else "age 40",
            x0 + (g - 40) * pw + (9 if g > 40 else 0),
            928,
            "r",
            24,
            MUTED,
            q,
            0.5 if g > 40 else 0,
        )
    txt(c, "119", 1820, 928, "r", 24, MUTED, q, 1)
    x = 124
    for l, col, m0 in (
        ("paying in", AMBER, 0),
        ("waiting for the pension", TEAL, 120),
        ("drawing the pension", PINK, T60),
    ):
        f = a * ap(t, t0 + 0.3) * lerp(0.45, 1, clamp(k - m0))
        rect(c, x, 960, 24, 24, col, f, 5)
        txt(c, l, x + 36, 981, "s", 27, WHITE, f)
        x += tw(l, "s", 27) + 84
    txt(c, "one column a year, one cell a month", 1820, 981, "r", 24, MUTED, q, 1)


AHEAD = next(i for i in range(T60) if AV[i] > IN[i]) + 1  # the number of months after which the account is ahead
TAKEN = [PENSION * (i + 1) for i in range(20)]  # the pension so far, payment by payment
FULL = next(i for i, v in enumerate(TAKEN) if v >= PAID)  # the payment that brings the premiums back, counted from 0


def s_life(c, t, a, t0):
    T = lambda w, d=0: at("life", w, d)
    head(c, t, a, t0, "The results", "One contract, if he stays")
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[1]", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "the funds give 2.5% a year after their fee", 1824, 138, "r", 27, SOFT, f, 1)
    whl, just, ahead, sixty, got, en, two, by, back = (
        T(w, -0.1)
        for w in (
            "While he pays in",
            "just below",
            "Then it pulls",
            "At sixty",
            "forty-three",
            "enough for",
            "two point two",
            "By seventy-six",
            "all his premiums",
        )
    )
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1268, 718, LINE, q, 20)
    X = X_(206, 1334, 40, 80)
    V = lambda v: 880 - v / 50e6 * 610
    grid(c, X(40), X(80), V, [(v, f"₩{v / 1e6:.0f}m") for v in (10e6, 20e6, 30e6, 40e6, 50e6)], q)
    line(c, X(40), V(0), X(80), V(0), MUTED, q, 2)
    for g in range(40, 81, 5):
        txt(c, str(g), X(g), 922, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X(40) - 50, 922, "r", 24, MUTED, q, 0.5)
    m = month_at(t, [(whl - 0.2, 0), (just + 1.1, 120), (ahead, 120), (sixty + 0.4, T60)])
    # the pension so far, as stairs
    bw = X(41) - X(40)
    n = month_at(
        t, [(en, 0), (two + 0.6, 1), (by - 0.3, 3), (by + 0.9, FULL + 1), (back + 0.5, FULL + 1), (back + 1.3, 20)]
    )
    for i, v in enumerate(TAKEN):
        e = clamp(n - i)
        hit = i == FULL
        rect(c, X(60 + i) + 2, V(v * e), bw - 4, V(0) - V(v * e), PINK, a * (e > 0) * (1 if i <= FULL else 0.45), 3)
        if hit:
            rect(c, X(60 + i) + 2, V(v * e), bw - 4, V(0) - V(v * e), WHITE, a * ap(t, back) * (e >= 1), 3, 4)
    txt(c, "pension so far", X(60.5), V(22.6e6), "s", 30, PINK, a * ap(t, by))
    # what he has paid in, and the account
    U = [(X(40 + i / 12), V(v)) for i, v in upto(AV, m)]
    I = [(X(40 + i / 12), V(v)) for i, v in upto(IN, m)]
    g = a * (m > 0)
    gone = P(t, en + 0.2, en + 1.0)
    area(c, U, [(x, V(0)) for x, _ in U], TEAL, g * lerp(0.42, 0.16, gone))
    poly(c, U, TEAL, g * lerp(1, 0.6, gone), 6)
    poly(c, I, AMBER, g, 5)
    if m >= 120:
        line(c, X(50), V(PAID), lerp(X(50), X(80), io(P(t, ahead, by + 0.3))), V(PAID), AMBER, a, 4, [14, 11])
    circ(c, *U[-1], 10, TEAL, g * lerp(1, 0.6, gone))
    txt(c, "paid in", X(43.9), V(20.5e6), "s", 31, AMBER, a * ap(t, whl + 1.0), 1)
    txt(c, "account", X(49.6), V(6.4e6), "s", 31, WHITE, a * ap(t, just + 0.4), 1)
    e = a * ap(t, got)
    line(c, X(60), V(AV[-1]), X(60), V(0), WHITE, e * 0.6, 2, [6, 8])
    # the facts
    for i, (s, col, ti, v, l) in enumerate(
        (
            (just + 0.5, TEAL, "Account at 50", mil(AV[119]), f"{won(IN[119] - AV[119])} below what he paid in"),
            (ahead + 0.3, TEAL, "Ahead of it after", f"{AHEAD // 12} years", f"and {AHEAD % 12} months"),
            (got, TEAL, "Account at 60", mil(AV[-1]), f"{AV[-1] / PAID - 1:.0%} more than he paid in"),
            (two - 0.2, PINK, "Pension", f"{mil(PENSION, 2)} a year", "for life, at least ten payments"),
            (back, PINK, "All premiums back", f"at {60 + FULL}", f"with payment number {FULL + 1}"),
        )
    ):
        h = ap(t, s)
        y = 228 + i * 145.5
        card(c, 1388, y, 436, 136, col, a * h, 16)
        txt(c, ti, 1414, y + 40, "s", 26, SOFT, a * h)
        txt(c, v, 1414, y + 88, "b", 46, col, a * h)
        txt(c, l, 1414, y + 118, "r", 22, SOFT, a * h)


LOW, MAIN, HIGH = (CASES[k] for k in "415")


def s_cases(c, t, a, t0):
    T = lambda w, d=0: at("cases", w, d)
    head(c, t, a, t0, "The results", "Three cases, by rule")
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[4], [1] and [5]", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "the same contract, at three returns", 1824, 138, "r", 27, SOFT, f, 1)
    kor, one, two, thr, bet, abv, low, ends, adds, bring = (
        T(w, -0.1)
        for w in (
            "In Korea",
            "minus one percent a year",
            "two and a half",
            "and three and",
            "In the better",
            "ends above",
            "At minus one",
            "twenty-six",
            "and the insurer",
            "to bring it",
        )
    )
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1012, 718, LINE, q, 20)
    X = X_(206, 950, 40, 60)
    V = lambda v: 880 - v / 56e6 * 610
    grid(c, X(40), X(60), V, [(v, f"₩{v / 1e6:.0f}m") for v in (10e6, 20e6, 30e6, 40e6, 50e6)], q)
    line(c, X(40), V(0), X(60), V(0), MUTED, q, 2)
    for g in range(40, 61, 5):
        txt(c, str(g), X(g), 922, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X(40) - 50, 922, "r", 24, MUTED, q, 0.5)
    e = io(P(t, t0 + 0.4, kor + 0.6))
    poly(c, [(X(40), V(0)), (X(50), V(PAID)), (X(60), V(PAID))], AMBER, a, 4, e, [14, 11])
    txt(c, "paid in", X(44.1), V(22e6), "s", 30, AMBER, a * ap(t, t0 + 1.2), 1)
    lines = ((LOW, SOFT, one, "−1%"), (MAIN, TEAL, two, "2.5%"), (HIGH, LIME, thr, "3.75%"))
    for d, col, s, l in lines:
        m = T60 * io(P(t, s, s + 1.5))
        L = [(X(40 + i / 12), V(v)) for i, v in upto(d["av"], m)]
        dim = 1 if d is LOW else lerp(1, 0.35, P(t, low, low + 0.4))
        if d is LOW:
            dim = lerp(1, 0.35, P(t, bet, bet + 0.4) * (1 - P(t, low, low + 0.4)))
        if m > 0:
            poly(c, L, col, a * dim, 6)
            circ(c, *L[-1], 10, col, a * dim)
        txt(c, l, X(60) + 22, V(d["av"][-1]) + 11, "b", 34, col, a * dim * ap(t, s + 1.2))
    rect(c, X(60) - 9, V(PAID), 18, V(LOW["av"][-1]) - V(PAID), PURPLE, a * ap(t, adds) * 0.55, 4)
    # the account at sixty, and the pension that it buys
    f = a * ap(t, t0 + 0.35)
    card(c, 1132, 228, 692, 718, LINE, f, 20)
    txt(c, "The account at 60", 1168, 288, "b", 36, WHITE, f)
    Z, K = 782, 400 / 56e6
    line(c, 1164, Z, 1792, Z, MUTED, f, 2)
    line(c, 1164, Z - PAID * K, 1792, Z - PAID * K, AMBER, f, 3, [12, 10])
    for i, (d, col, s, l) in enumerate(lines):
        x, bw = 1180 + i * 208, 168
        g = io(P(t, s + 0.9, s + 1.7))
        v = d["av"][-1]
        dim = (
            lerp(1, 0.4, P(t, low, low + 0.4))
            if d is not LOW
            else lerp(1, 0.4, P(t, bet, bet + 0.4) * (1 - P(t, low, low + 0.4)))
        )
        rect(c, x, Z - v * K * g, bw, v * K * g, col, a * (g > 0) * dim * 0.9, 5)
        inside = d is LOW
        txt(
            c,
            mil(v),
            x + bw / 2,
            Z - v * K + (44 if inside else -18),
            "b",
            34,
            INK if inside else WHITE,
            a * P(g, 0.7, 1) * dim,
            0.5,
        )
        txt(c, l, x + bw / 2, Z + 40, "s", 29, col, f * dim * lerp(0.4, 1, P(t, s, s + 0.4)), 0.5)
        if d is LOW:
            e = io(P(t, adds, adds + 0.9))
            hh = d["top"] * K * e
            rect(c, x, Z - v * K - hh, bw, hh, PURPLE, a * 0.4 * (e > 0), 5)
            rect(c, x, Z - v * K - hh, bw, hh, PURPLE, a * (e > 0), 5, 4)
            txt(c, f"+ {mil(d['top'])}", x + bw / 2, Z - v * K - hh / 2 + 12, "b", 30, WHITE, a * P(e, 0.6, 1), 0.5)
            txt(c, mil(PAID), x + bw / 2, Z - PAID * K - 18, "b", 34, WHITE, a * ap(t, bring + 0.3), 0.5)
        g = a * ap(t, bring + 0.5 + i * 0.12)
        txt(c, mil(d["pension"], 2), x + bw / 2, Z + 102, "b", 34, PINK, g, 0.5)
    g = a * ap(t, bring + 0.5)
    txt(c, "the yearly pension that this buys", 1478, Z + 142, "r", 26, SOFT, g, 0.5)
    txt(
        c,
        "The three returns of Korean illustrations: −1%, the industry’s average declared rate (2.50% for 2026), and one and a half times that rate.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, kor),
    )


MK = D["markets"]  # each random market's account, quarter by quarter, in units of ₩10,000
ENDS = [v[-1] * 1e4 for v in MK]
SHORT = [v < PAID for v in ENDS]
RTOP = 100e6
RX, RV = X_(206, 1066, 40, 60), lambda v: 880 - v / RTOP * 610
_fan = {}


def fan(short, col):
    """the account lines of the markets that fall short, or of the others, drawn once in each colour"""
    if (short, col) not in _fan:
        s = skia.Surface.MakeRasterN32Premul(W, H)
        c = s.getCanvas()
        c.clear(0)
        c.clipRect(skia.Rect.MakeLTRB(RX(40), RV(RTOP), RX(60) + 2, RV(0) + 2))
        for v, low in zip(MK, SHORT):
            if low == short:
                L = [(RX(40), RV(0))] + [(RX(40 + (i + 1) / 4), RV(x * 1e4)) for i, x in enumerate(v)]
                poly(c, L, col, 0.34 if col is PURPLE else 0.24, 1.6)
        _fan[short, col] = s.makeImageSnapshot()
    return _fan[short, col]


BIN = 4e6
HIST = [sum(i * BIN <= v < (i + 1) * BIN for v in ENDS) for i in range(int(RTOP / BIN))]
OVER = sum(v >= RTOP for v in ENDS)


def s_random(c, t, a, t0):
    T = lambda w, d=0: at("random", w, d)
    head(c, t, a, t0, "The results", "A thousand random markets")
    main, noth, here, same, more, falls, pays, one, many = (
        T(w, -0.1)
        for w in (
            "In the main case",
            "nothing",
            "Here are",
            "with the same",
            "In more than",
            "the account falls",
            "and the insurer",
            "One path",
            "It takes many",
        )
    )
    f = a * ap(t, here)
    txt(c, "a thousand extra runs of Projection[1], made for this video", 1824, 138, "r", 27, SOFT, f, 1)
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1248, 718, LINE, q, 20)
    grid(c, RX(40), RX(60), RV, [(v, f"₩{v / 1e6:.0f}m") for v in (20e6, 40e6, 60e6, 80e6, 100e6)], q)
    line(c, RX(40), RV(0), 1312, RV(0), MUTED, q, 2)
    for g in range(40, 61, 5):
        txt(c, str(g), RX(g), 922, "r", 24, MUTED, q, 0.5)
    txt(c, "age", RX(40) - 50, 922, "r", 24, MUTED, q, 0.5)
    # the thousand, and then the ones that end below what he has paid in
    k = io(P(t, here, same + 1.3))
    o = P(t, one, one + 0.4) * (1 - P(t, many, many + 0.5))
    p = P(t, more, more + 0.6)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, lerp(RX(40), RX(60) + 2, k), H))
    for short, col, al in ((False, TEAL, lerp(1, 0.4, p)), (True, TEAL, 1 - p), (True, PURPLE, p)):
        if k > 0 and al > 0:
            c.drawImage(fan(short, col), 0, 0, skia.SamplingOptions(), pt(WHITE, a * al * lerp(1, 0.15, o)))
    c.restore()
    poly(c, [(RX(40), RV(0)), (RX(50), RV(PAID)), (RX(60), RV(PAID))], AMBER, q, 4, 1, [14, 11])
    line(c, RX(60), RV(PAID), 1312, RV(PAID), AMBER, q, 4, [14, 11])
    txt(c, "paid in", RX(43.6), RV(25e6), "s", 29, AMBER, a * ap(t, t0 + 0.6), 1)
    # the main case
    m = T60 * io(P(t, t0 + 0.3, main + 0.9))
    L = [(RX(40 + i / 12), RV(v)) for i, v in upto(AV, m)]
    g = a * max(lerp(1, 0.55, P(t, here, here + 0.6)), ap(t, one))
    if m > 0:
        poly(c, L, WHITE, g, 6)
        circ(c, *L[-1], 9, WHITE, g)
    e = a * ap(t, main + 0.3) * max(1 - P(t, here, here + 0.4), o)
    txt(c, "the main case", RX(55), RV(54.3e6), "s", 31, WHITE, e, 0.5)
    e = a * ap(t, noth) * (1 - P(t, here, here + 0.4))
    txt(c, "the insurer adds nothing", RX(55), RV(49.2e6), "r", 27, SOFT, e, 0.5)
    # where they end
    x0 = RX(60) + 12
    S = 224 / max(HIST)
    for i, n in enumerate(HIST):
        e = io(P(t, more + 0.1 + abs(i - 9) * 0.02, more + 0.8 + abs(i - 9) * 0.02))
        y1, y0 = RV(i * BIN), RV((i + 1) * BIN)
        rect(
            c,
            x0,
            y0 + 1.5,
            n * S * e,
            y1 - y0 - 3,
            PURPLE if (i + 1) * BIN <= PAID else TEAL,
            a * lerp(1, 0.3, o) * (e > 0),
            3,
        )
    txt(c, "at 60", x0 + 112, 922, "r", 24, MUTED, a * ap(t, more), 0.5)
    # the facts
    X = 1368
    for s, y, h, col, ti, l1, l2 in (
        (here, 228, 172, TEAL, "1,000 markets", "the same average growth,", "with random swings added"),
        (
            more,
            420,
            172,
            PURPLE,
            f"{sum(SHORT)} fall short",
            "of what he has paid in,",
            f"by {mil(D['top'])} on average",
        ),
    ):
        e = a * ap(t, s)
        card(c, X, y, 456, h, col, e, 16)
        txt(c, ti, X + 28, y + 60, "b", 42, col, e)
        txt(c, l1, X + 28, y + 106, "r", 27, SOFT, e)
        txt(c, l2, X + 28, y + 142, "r", 27, SOFT, e)
    e = a * ap(t, pays)
    card(c, X, 612, 456, 100, PURPLE, e, 16)
    txt(c, "The insurer adds the rest", X + 28, 674, "s", 31, WHITE, e)
    e = a * ap(t, one)
    card(c, X, 732, 456, 214, WHITE, e, 16)
    txt(c, "One path", X + 28, 788, "b", 36, WHITE, e)
    txt(c, "how the guarantee works", X + 28, 824, "r", 27, SOFT, e)
    e = a * ap(t, many)
    txt(c, "Many paths", X + 28, 884, "b", 36, WHITE, e)
    txt(c, "what it costs", X + 28, 920, "r", 27, SOFT, e)
    txt(
        c,
        f"The swings are made up for this video: 20% a year for stocks, 5% for bonds. {OVER} of the markets end above ₩100m, off this chart.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, here),
    )


def _fates():
    """when each of a hundred contracts ends, in months, and how: whole contracts that follow the model's counts"""
    import random

    out_ = []
    for name, key in (("left", "left"), ("died", "died")):
        v = D[key]
        for k in range(round(100 * v[-1])):
            out_.append((min(T60 - 4, next(i for i, x in enumerate(v) if 100 * x >= k + 0.5)), name))
    out_ += [(10**6, "stays")] * (100 - len(out_))
    random.Random(8).shuffle(out_)
    return out_


FATE = _fates()
LEFT7, LEFT20 = (sum(w > m for w, _ in FATE) for m in (84, T60))


def s_stay(c, t, a, t0):
    T = lambda w, d=0: at("stay", w, d)
    head(c, t, a, t0, "The results", "Few are there to collect")
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[1], pols_if(t)", 1824, 96, "m", 27, MUTED, f, 1)
    few, kor, last, yrs, match, out_, nine, sixty = (
        T(w, -0.1)
        for w in (
            "Few do",
            "In Korea",
            "to last",
            "seven years",
            "and the model",
            "Out of a hundred",
            "nine are",
            "at sixty.",
        )
    )
    m = month_at(t, [(few, 0), (yrs + 0.4, 84), (out_, 84), (nine + 0.2, T60)])
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 880, 718, LINE, q, 20)
    for i, (when, how) in enumerate(FATE):
        r, j = divmod(i, 10)
        x, y = 166 + j * 82.5, 306 + r * 65.5
        gone = clamp((m - when) / 3 + 0.0) if when < 10**6 else 0
        e = ap(t, t0 + 0.2 + (r + j) * 0.03)
        col = PEACH if how == "left" else BLUE if how == "died" else TEAL
        person(
            c,
            x,
            y,
            46,
            mix(TEAL, col, P(gone, 0, 0.3)),
            a * e * lerp(1, 0.16 if how == "left" else 0.45, P(gone, 0.3, 1)),
        )
        if how == "stays":
            g = ap(t, nine + 0.1 + 0.05 * (i % 9))
            rect(c, x - 33, y - 57, 66, 64, PURPLE, a * g, 12, 4)
    # the same, as a curve
    f = a * ap(t, t0 + 0.3)
    card(c, 1000, 228, 824, 718, LINE, f, 20)
    left = sum(w > m for w, _ in FATE)
    txt(c, f"age {40 + int(m / 12)}", 1040, 300, "b", 46, SOFT, f)
    txt(c, str(left), 1788, 322, "b", 92, WHITE, f, 1)
    txt(c, "of 100 contracts still open", 1788, 364, "r", 27, MUTED, f, 1)
    X = X_(1110, 1788, 40, 60)
    V = lambda v: 870 - v * 440
    grid(c, X(40), X(60), V, [(v, f"{100 * v:.0f}") for v in (0.25, 0.5, 0.75, 1)], f)
    line(c, X(40), V(0), X(60), V(0), MUTED, f, 2)
    for g in range(40, 61, 5):
        txt(c, str(g), X(g), 912, "r", 24, MUTED, f, 0.5)
    txt(c, "age", X(40) - 48, 912, "r", 24, MUTED, f, 0.5)
    O = D["open"]
    L = [(X(40 + i / 12), V(O[i])) for i in range(int(m) + 1)]
    if m > int(m):
        L.append((X(40 + m / 12), V(lerp(O[int(m)], O[min(T60, int(m) + 1)], m - int(m)))))
    area(c, L, [(x, V(0)) for x, _ in L], TEAL, a * 0.3)
    poly(c, L, TEAL, a, 6)
    circ(c, *L[-1], 10, TEAL, f)
    e = a * ap(t, last)
    line(c, X(40), V(0.3), X(60), V(0.3), AMBER, e, 3, [12, 10])
    line(c, X(47), V(0), X(47), V(O[84]), WHITE, a * ap(t, yrs + 0.2), 3, [6, 8])
    wrap(c, ("Korea: about 3 in 10", "last seven years"), X(48.2), V(0.43), "s", 30, AMBER, e, 0, 1.25)
    e = a * ap(t, match)
    circ(c, X(47), V(O[84]), 15, WHITE, e, 4)
    txt(c, f"the model: {LEFT7}", X(46.7), V(0.05), "s", 29, WHITE, e, 1)
    e = a * ap(t, nine + 0.1)
    circ(c, X(60), V(O[T60]), 15, PURPLE, e, 5)
    txt(c, f"{LEFT20} left at 60", X(59.6), V(0.2), "s", 30, PURPLE, e, 1)
    txt(
        c,
        "The figure for Korea is for all variable policies: Financial Supervisory Service, 2016; Korea Insurance Research Institute, 2018.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, kor),
    )


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "Where the money goes")
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[1], result_cf()", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "expected amounts for one contract sold, undiscounted", 1824, 138, "r", 27, SOFT, f, 1)
    prem, less, leave, every, two, third, pens = (
        T(w, -0.1)
        for w in (
            "Premiums come",
            "but less",
            "as people leave",
            "And of every",
            "about two thirds",
            "and only",
            "to pensions",
        )
    )
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1140, 718, LINE, q, 20)
    n = 50
    X = X_(206, 1204, 40, 90)
    Z, K = 680, 122e-6
    for v in (3e6, 2e6, 1e6, -1e6):
        line(c, X(40), Z - v * K, X(90), Z - v * K, LINE, q, 1.5)
        txt(c, f"{'−' if v < 0 else ''}₩{abs(v) / 1e6:.0f}m", X(40) - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    line(c, X(40), Z, X(90), Z, MUTED, q, 2)
    for g in range(40, 91, 10):
        txt(c, str(g), X(g), 922, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X(40) - 50, 922, "r", 24, MUTED, q, 0.5)
    bw = X(41) - X(40)
    cost = [x + y for x, y in zip(CF["expenses"], CF["commissions"])]
    for i in range(n):
        e = io(P(t, prem + i * 0.09, prem + 0.5 + i * 0.09)) if i < 10 else 0
        h = CF["premiums"][i] * K * e
        rect(c, X(40 + i) + 2, Z - h, bw - 4, h, AMBER, a * (e > 0), 3)
        y = Z + 2
        e = io(P(t, leave - 0.2 + i * 0.03, leave + 0.4 + i * 0.03))
        for v, col in (
            (CF["claims_lapse"][i], PEACH),
            (CF["claims_annuity"][i], PINK),
            (CF["claims_death"][i], BLUE),
            (cost[i], GREY),
        ):
            h = v * K * e
            rect(c, X(40 + i) + 2, y, bw - 4, h, col, a * (e > 0))
            y += h
    txt(c, "premiums", X(45.4), Z - 176, "b", 36, AMBER, a * ap(t, prem + 0.9))
    txt(c, "paid to those who leave", X(45), Z + 168, "s", 30, PEACH, a * ap(t, leave + 0.3))
    txt(c, "pensions", X(66), Z + 76, "s", 30, PINK, a * ap(t, leave + 1.0))
    txt(c, "costs", X(40) + 4, Z + 168, "s", 30, SOFT, a * ap(t, leave + 0.6))
    # all that customers are paid
    f = a * ap(t, t0 + 0.4) * lerp(0.45, 1, P(t, every, every + 0.4))
    card(c, 1260, 228, 564, 718, mix(LINE, WHITE, P(t, every, every + 0.4)), f, 20)
    tot = SUM["claims_lapse"] + SUM["claims_annuity"] + SUM["claims_death"]
    txt(c, "Paid out to customers", 1296, 288, "b", 36, WHITE, f)
    txt(c, f"{mil(tot)} for each contract sold", 1296, 328, "r", 27, SOFT, f)
    H0, y = 540, 900
    for v, col, s, l, off in (
        (SUM["claims_lapse"], PEACH, two, "to those who left early", 0),
        (SUM["claims_annuity"], PINK, third, "in pensions", 0),
        (SUM["claims_death"], BLUE, pens, "at death", 4),
    ):
        h = H0 * v / tot
        e = io(P(t, s, s + 0.7))
        rect(c, 1296, y - h, 150, h - 3, col, f * lerp(0.15, 1, e), 4)
        g = a * P(e, 0.4, 1)
        z = 64 if v / tot > 0.1 else 32
        yy = y - h / 2 + (4 if z == 64 else off + 6)
        txt(c, f"{v / tot:.1%}", 1476, yy, "b", z, col, g)
        if z == 64:
            txt(c, l, 1476, yy + 42, "r", 29, SOFT, g)
        else:
            txt(c, l, 1476 + tw(f"{v / tot:.1%}", "b", z) + 14, yy, "r", 29, SOFT, g)
        y -= h
    txt(
        c,
        "Costs are the insurer’s expenses and commission. What the funds earn is not a cash flow of the contract, so it is not shown.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, leave),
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
            ("VA_KR_S", "the model", "the model"),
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
    txt(c, "krlib/products/variable_annuity", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "leaving"), ("The model", "model", "repeat"), ("The results", "life", "cash")],
)
