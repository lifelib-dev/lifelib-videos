"""Variable Annuity explainer: the product, and the VA_US_S model of uslib."""

import math

import skia

from videokit import *

film = Film(__file__)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal account (deeper for the bond fund), red charges, lime growth, pink the income base, blue the death base, purple the insurer's own money.
D = film.data
A_, F_, B_, MO, EX, CF, MK = (
    D["1"],
    D["3"],
    D["b"],
    D["month"],
    D["excess"],
    D["cf"],
    D["mk"],
)  # model point 1, model point 3 (falling market), model point 1 in one bumpy market
BOND, PEACH, AGE0, PREM, INC, INCF = (38, 146, 178), (251, 146, 90), 60, 1e5, max(A_["gawa"]), max(F_["gawa"])


class Plot:
    """a chart area: u (age or contract year; month 0 is at u0) runs from x0 to x1, the value from y1 (bottom) up to y0"""

    def __init__(s, x0, y0, x1, y1, u0, u1, v1, v0=0.0):
        s.x0, s.y0, s.x1, s.y1, s.u0, s.u1, s.v1, s.v0 = x0, y0, x1, y1, u0, u1, v1, v0

    def X(s, u):
        return lerp(s.x0, s.x1, (u - s.u0) / (s.u1 - s.u0))

    def Y(s, v):
        return lerp(s.y1, s.y0, (v - s.v0) / (s.v1 - s.v0))

    def axes(s, c, a, vs, us, f=lambda v: f"${v / 1000:,.0f}k" if v else "$0", xl=None):
        for v in vs:
            b = v == s.v0
            line(c, s.x0, s.Y(v), s.x1, s.Y(v), MUTED if b else LINE, a, 2 if b else 1.5)
            txt(c, f(v), s.x0 - 14, s.Y(v) + 8, "r", 22, MUTED, a, 1)
        for u in us:
            txt(c, str(u), s.X(u), s.y1 + 34, "r", 22, MUTED, a, 0.5)
        if xl:
            txt(c, xl, s.x1, s.y1 + 64, "r", 22, MUTED, a, 1)

    def curve(s, v, v0, k):
        """month-end values v after the opening value v0, up to month k"""
        n = min(int(k), len(v))
        L = [(s.X(s.u0), s.Y(v0))] + [(s.X(s.u0 + (i + 1) / 12), s.Y(v[i])) for i in range(n)]
        if k > n and n < len(v):
            L.append((s.X(s.u0 + k / 12), s.Y(lerp(v[n - 1] if n else v0, v[n], k - n))))
        return L

    def stair(s, v, v0, k):
        """the same for a value that jumps, and stays level in between"""
        L, p = [(s.X(s.u0), s.Y(v0))], v0
        for i in range(min(int(k + 0.8), len(v))):
            if v[i] != p:
                x = s.X(s.u0 + (i + 1) / 12)
                L += [(x, s.Y(p)), (x, s.Y(v[i]))]
                p = v[i]
        return L + [(max(L[-1][0], s.X(s.u0 + k / 12)), s.Y(p))]

    def fill(s, c, L, col, a):
        area(c, L, [(x, s.y1) for x, _ in L], col, a)


def ghost(c, x, y, w, h, lev, t, a, col):
    """a benefit base: a dashed container, so it reads as a record and not as money"""
    c.drawPath(cup(x, y, w, h), pt(INK, a * 0.6))
    liquid(c, x, y, w, h, lev, t, a * 0.55, col)
    c.drawPath(cup(x, y, w, h), pt(col, a * 0.95, 5, False, [16, 13]))


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    q = ap(t, 0.3, 0.8)
    x, y, w, h = 1290, 250, 440, 600
    g = T("guarantees", -0.1)
    m = T("in the markets")
    lv = (
        lambda s: 300 * io(P(s, 0.8, 3.3))
        + 120 * io(P(s, 3.9, g + 0.3))
        - 215 * io(P(s, g + 0.8, g + 2.6))
        + 95 * io(P(s, g + 2.9, g + 4.8))
        + 7 * wig(s * 0.5) * P(s, 2.6, 4.0)
    )
    lev = max(0, lv(t))
    top = max([lev] + [lv(i / 15) for i in range(int(t * 15) + 1)])
    s = y + h - lev
    e = a * ap(t, g)  # top: the highest level so far
    c.drawPath(cup(x, y, w, h), pt(INK, a * q * 0.6))
    hatch(c, x + 3, y + h - top, w - 6, top - lev + 6, PURPLE, e)
    liquid(c, x, y, w, h, lev, t, a * q)
    for i in range(6):
        v = (t * 0.8 + i / 6) % 1
        circ(
            c,
            x + w / 2 + 12 * math.sin(i * 2.1),
            lerp(150, s, v * v),
            9,
            AMBER,
            a * q * min(1, 6 * v) * (1 - P(t, 3.2, 3.6)) * P(t, 0.6, 0.9),
        )
    poly(
        c,
        [(x + j / 90 * w, y + h - lev * 0.45 - 62 * wig(j / 90 * 1.7 + 2.0)) for j in range(91)],
        WHITE,
        a * ap(t, m),
        6,
        io(P(t, m, m + 1.6)),
    )
    c.drawPath(cup(x, y, w, h), pt(SOFT, a * q * 0.85, 5, True))
    line(c, x - 50, y + h - top, x + w + 50, y + h - top, PINK, e, 6, [18, 14])
    txt(c, "Guarantee", x - 68, y + h - top + 12, "s", 36, PINK, e, 1)
    v = ap(t, 0.5, 0.8)
    for i, s_ in enumerate(("Variable", "Annuity")):
        txt(c, s_, 96, 440 + i * 170 + 30 * (1 - v), "b", 172, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 710 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uslib · VA_US_S", 104, 790 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Savings in the markets, with guarantees")
    ac, ow, rk, ad, inc, dth, ba, pa, no, fall, stay = (
        T(w)
        for w in (
            "into an",
            "chooses",
            "and takes",
            "The insurer",
            "an income",
            "and a minimum",
            "Each is",
            "a number",
            "not money",
            "When the",
            "the base does",
        )
    )
    x, y, w, h = 600, 320, 400, 600
    q = a * ap(t, t0 + 0.2)
    lev = (
        400 * io(P(t, ac - 0.7, ac + 1.0))
        + 62 * wig((t - rk) * 0.3) * P(t, rk, rk + 0.8) * (1 - P(t, ba - 1.6, ba - 0.4))
        - 165 * io(P(t, fall, stay + 0.4))
    )
    s = y + h - lev
    f = a * ap(t, t0 + 0.3)
    pipe(c, [(496, 290), (800, 290), (800, s)], t, AMBER, f * (1 - P(t, rk, rk + 0.5)), 6, 0.5)
    card(c, 96, 236, 400, 128, AMBER, f, 16)
    txt(c, "Savings", 124, 290, "s", 34, WHITE, f)
    txt(c, "paid in once", 124, 332, "r", 26, SOFT, f)
    txt(c, "$100,000", 468, 292, "b", 42, AMBER, f, 1)
    b0 = a * P(t, ba, ba + 0.5)
    hatch(c, x + 3, 520, w - 6, max(0, s - 520 + 8), PURPLE, a * P(t, fall, fall + 0.6))
    tank(c, x, y, w, h, lev, t, q)
    txt(c, "Account", x + w / 2, 884, "b", 44, WHITE, q, 0.5)
    f = a * ap(t, ow)
    txt(c, "The owner chooses the funds,", 96, 462, "s", 28, WHITE, f)
    for i, (n, pc, col, am, seed) in enumerate(
        (("Equity fund", "60%", TEAL, 1.0, 0.0), ("Bond fund", "40%", BOND, 0.3, 3.0))
    ):
        f = a * ap(t, ow + 0.25 + i * 0.3)
        yy = 488 + i * 146
        pipe(c, [(496, yy + 62), (597, yy + 62)], t + i * 0.3, col, f, 2, 0.7, 6)
        card(c, 96, yy, 400, 124, col, f, 16)
        txt(c, n, 124, yy + 46, "s", 30, WHITE, f)
        txt(c, pc, 468, yy + 48, "b", 36, col, f, 1)
        L = [(124 + j / 90 * 344, yy + 88 - 24 * am * wig(t * 0.2 + seed - (1 - j / 90) * 1.2)) for j in range(91)]
        poly(c, L, col, f, 4)
        circ(c, *L[-1], 6, col, f)
    txt(c, "and takes the investment risk", 96, 822, "s", 28, WHITE, a * ap(t, rk))
    for i, (tt, yy, col, n, l, g) in enumerate(
        (
            (inc, 236, PINK, "An income for life", "even after the account runs out", "GLWB"),
            (dth, 672, BLUE, "A minimum payment at death", "even if the markets have fallen", "GMDB"),
        )
    ):
        f = a * ap(t, ad + 0.2 + i * 0.4)
        card(c, 1120, yy, 704, 168, mix(LINE, col, P(t, tt, tt + 0.3)), f, 18)
        txt(c, f"Guarantee {i + 1}", 1150, yy + 42, "s", 25, col, f)
        f = a * ap(t, tt)
        txt(c, n, 1150, yy + 96, "b", 40, WHITE, f)
        txt(c, l, 1150, yy + 140, "r", 27, SOFT, f)
        txt(c, g, 1796, yy + 42, "m", 25, col, f, 1)
    gl = P(t, stay, stay + 0.3) * (0.5 + 0.5 * math.cos((t - stay) * 7)) * (1 - P(t, stay + 1.6, stay + 2.0))
    for yy, col, n, ty, cy0, cy1 in (
        (509, PINK, "Income base", 488, 404, 509),
        (531, BLUE, "Death base", 574, 672, 531),
    ):
        p = io(P(t, ba, ba + 1.1))
        line(c, 1472, cy0, 1472, lerp(cy0, cy1, P(t, ba, ba + 0.4)), col, b0, 3, [9, 9])
        line(c, 1824, yy, lerp(1824, x - 30, p), yy, col, b0, 5 + 4 * gl, [18, 12])
        f = a * ap(t, ba + 0.5)
        txt(c, n, 1120, ty, "s", 32, col, f)
        txt(c, "$100,000", 1824, ty, "b", 32, col, f, 1)
        lock(c, 1120 + tw(n, "s", 32) + 34, ty - 8, 26, col, a * ap(t, stay))
    f = a * ap(t, pa)
    txt(c, "Benefit base: a number on paper,", 1120, 914, "s", 32, WHITE, f)
    txt(c, "not money in the account", 1120, 958, "s", 32, WHITE, a * ap(t, no))
    f = a * ap(t, fall + 0.3)
    txt(c, "Markets fall", x + w / 2, s + 58, "s", 34, WHITE, f, 0.5)


BUMP = "An example market made up for this video, run through VA_US_S"


def s_income(c, t, a, t0):
    T = lambda w, d=0: at("income", w, d)
    head(c, t, a, t0, "How it works", "The income base")
    G = Plot(200, 250, 1290, 890, 0, 10, 2e5, 8e4)
    q = a * ap(t, t0 + 0.2)
    st, ev, bo, an, wo, up, lk, ls = (
        T(w)
        for w in (
            "starts at",
            "Every year",
            "it gains",
            "And on each",
            "if the account",
            "the base steps",
            "So gains",
            "and losses",
        )
    )
    k = month_at(t, [(ev, 0), (an, 29), (up - 0.3, 36.5), (lk - 0.2, 60), (ls - 0.2, 72), (EN["income"] - 0.1, 120)])
    G.axes(c, q, range(80000, 200001, 20000), range(11), xl="contract years")
    Lc = G.curve(B_["av"], PREM, k)
    Lb = G.stair(B_["gwb"], PREM, k)
    G.fill(c, Lc, TEAL, q * 0.16)
    poly(c, Lc, TEAL, q * ap(t, ev), 5)
    f = a * ap(t, st)
    poly(c, Lb, PINK, f, 7)
    circ(c, *Lb[-1], 10, PINK, f)
    circ(c, *Lc[-1], 8, TEAL, q * ap(t, ev))
    for y_ in range(1, 11):
        m = 12 * y_ - 1
        if k <= m + 0.2:
            continue
        e = a * min(1, (k - m - 0.2) / 0.8)
        x, v, s = G.X(y_), B_["gwb"][m], m in B_["su"]
        n, col = ("step-up", WHITE) if s else ("bonus", PINK)
        yv = G.Y(v)  # the label keeps clear of the account line
        if s:
            circ(c, x, yv, 17, WHITE, e, 4)
        if y_ < 5:
            line(c, x, yv - (20 if s else 8), x, yv - 40, col, e * 0.7, 2)
        xl, yl, al = (
            (x + 2, yv - 48, 1)
            if s and y_ < 5
            else (x, yv - 48, 0.5) if y_ < 5 else (x + 58, yv - 48, 0.5) if y_ == 5 else (G.X(y_ + 0.5), yv - 13, 0.5)
        )
        txt(c, n, xl, yl, "s", 25, col, e * (y_ < 10), al)
    for x, n, col, tt in ((226, "Income base", PINK, st), (480, "Account", TEAL, ev)):
        f = a * ap(t, tt + 0.1)
        line(c, x, 281, x + 34, 281, col, f, 6)
        txt(c, n, x + 48, 290, "s", 28, col, f)
    for i, (tt, n, l1, l2) in enumerate(
        (
            (st, "Starts at the premium", "$100,000", ""),
            (bo, "6% bonus", "every year without", "a withdrawal"),
            (up, "Step-up", "on an anniversary, to the", "account, if it is higher"),
        )
    ):
        f = a * ap(t, tt)
        yy = 250 + i * 176
        card(c, 1360, yy, 464, 156, PINK if i < 2 else WHITE, f, 16)
        txt(c, n, 1388, yy + 54, "b", 34, WHITE, f)
        txt(
            c,
            l1,
            1388,
            yy + (98 if l2 else 108),
            "b" if i == 0 else "r",
            34 if i == 0 else 27,
            PINK if i == 0 else SOFT,
            f,
        )
        txt(c, l2, 1388, yy + 132, "r", 27, SOFT, f)
    f = a * ap(t, lk)
    lock(c, 1386, 830, 34, PINK, f)
    txt(c, "Gains are locked in,", 1420, 838, "s", 34, WHITE, f)
    txt(c, "losses are ignored", 1420, 884, "s", 34, WHITE, a * ap(t, ls))
    txt(c, BUMP + ". The bonus period is ten years, and restarts at a step-up.", 200, 980, "r", 22, MUTED, q)


def s_payout(c, t, a, t0):
    T = lambda w, d=0: at("payout", w, d)
    head(c, t, a, t0, "How it works", "An income for life")
    q = a * ap(t, t0 + 0.2)
    f4, f5, mu, li, ou, ke, mo, sh = (
        T(w)
        for w in (
            "four percent",
            "five and",
            "That much",
            "for life",
            "If the account",
            "the insurer keeps",
            "But take",
            "and the guarantee",
        )
    )
    R = [r for r in D["rates"] if r[0] >= 60]
    txt(c, "Yearly income, as a share of the income base", 96, 262, "s", 30, WHITE, q)
    line(c, 96, 536, 900, 536, MUTED, q, 2)
    for i, (g, r) in enumerate(R):
        x = 104 + i * 160
        hh = r / 0.062 * 196 * out(P(t, t0 + 0.3 + i * 0.08, t0 + 0.9 + i * 0.08))
        on = max(P(t, f4, f4 + 0.3) * (1 - P(t, f5 - 0.3, f5)) if g == 60 else 0, P(t, f5, f5 + 0.3) if g == 70 else 0)
        col = mix(DIM, PINK, on)
        rect(c, x, 536 - hh, 140, hh, col, q, 6)
        txt(c, f"{r:.2%}", x + 70, 536 - hh - 14, "b", 30, mix(SOFT, WHITE, on), q, 0.5)
        e = R[i + 1][0] - 1 if i < 4 else None
        txt(c, f"{g}–{e}" if e else f"{g}+", x + 70, 572, "s", 26, mix(MUTED, WHITE, on), q, 0.5)
    txt(c, "age when the income starts", 900, 608, "r", 23, MUTED, q, 1)
    card(c, 980, 236, 844, 372, PINK, q, 18)
    gw = INC / R[2][1]
    line(c, 1016, 456, 1788, 456, LINE, q, 2)
    for x, n, f in (
        (1016, "starting at", q),
        (1172, "income base", q),
        (1408, "rate", a * ap(t, f4)),
        (1600, "a year", a * ap(t, mu)),
    ):
        txt(c, n, x, 296, "r", 25, SOFT, f)
    txt(c, "for life", 1600 + tw("a year ", "r", 25), 296, "s", 25, PINK, a * ap(t, li))
    for y, g, bs, r, tt in ((406, 60, PREM, R[0][1], f4), (544, 70, gw, R[2][1], f5)):
        txt(c, str(g), 1016, y, "b", 46, WHITE, q)
        txt(c, usd(bs), 1172, y, "b", 40, PINK, q)
        f = a * ap(t, tt)
        txt(c, "×", 1384, y - 2, "b", 34, MUTED, f, 0.5)
        txt(c, f"{r:.2%}", 1408, y, "b", 40, WHITE, f)
        f = a * ap(t, mu)
        txt(c, "=", 1566, y - 2, "b", 34, MUTED, f, 0.5)
        txt(c, usd(bs * r), 1600, y, "b", 52, WHITE, f)
    Z, BWD, X0 = 930, 34, 96
    k = month_at(t, [(mu, 0), (li + 1.0, 9.99), (ou + 0.2, 10), (mo - 0.2, 31)])
    K = 128 / INC
    txt(c, "Paid each year, starting at 70", 96, 700, "s", 30, WHITE, a * ap(t, mu))
    line(c, 96, Z, 96 + 31 * BWD, Z, MUTED, a * ap(t, mu), 2)
    for i in range(31):
        g, e = 70 + i, a * clamp((k - i) * 1.5)
        w = A_["wd"][120 + 12 * i]
        p = A_["pay"][120 + 12 * i]
        x = X0 + i * BWD
        if e > 0:
            rect(c, x + 2, Z - w * K, BWD - 5, w * K, TEAL, e, 3)
            rect(c, x + 2, Z - p * K, BWD - 5, p * K, PURPLE, e, 3)
        if g % 5 == 0:
            txt(c, str(g), x + BWD / 2, 964, "r", 23, MUTED, a * ap(t, mu), 0.5)
    txt(c, "from the account", X0 + 5 * BWD, 780, "s", 27, TEAL, a * ap(t, mu + 0.6), 0.5)
    txt(c, "from the insurer", X0 + 20.5 * BWD, 780, "s", 27, PURPLE, a * ap(t, ke), 0.5)
    f = a * ap(t, mo)
    card(c, 1240, 652, 584, 320, RED, f, 18)
    txt(c, "Taking out more", 1272, 706, "b", 34, WHITE, f)
    txt(c, f"{usd(EX['wd'])} at {EX['age']}, against a limit of {usd(EX['limit'])}", 1272, 752, "r", 27, SOFT, f)
    f = a * ap(t, sh)
    txt(c, "Yearly income for life", 1272, 822, "r", 27, SOFT, f)
    txt(c, usd(EX["limit"]), 1272, 888, "b", 50, SOFT, f)
    arrow(c, 1466, 872, 1530, 872, RED, f, 5, P(t, sh + 0.2, sh + 0.6))
    txt(c, usd(EX["gawa1"]), 1558, 888, "b", 50, PINK, a * ap(t, sh + 0.3))
    txt(c, f"{EX['gawa1'] / EX['limit'] - 1:.0%}".replace("-", "−"), 1272, 940, "s", 30, RED, a * ap(t, sh + 0.4))


def s_death(c, t, a, t0):
    T = lambda w, d=0: at("death", w, d)
    head(c, t, a, t0, "How it works", "The death guarantee")
    G = Plot(200, 250, 1290, 890, 60, 82, 2e5)
    q = a * ap(t, t0 + 0.2)
    gr, de, fa, wh, bu, pr = (
        T(w) for w in ("growing", "At death", "the family", "whichever", "But if", "this promise")
    )
    dry = B_["dry"]
    G.axes(c, q, range(0, 200001, 50000), range(60, 83, 4), xl="attained age")
    line(c, G.X(70), G.y1, G.X(70), 262, DIM, q, 2, [6, 8])
    txt(c, "income starts", G.X(70) + 12, 872, "r", 23, MUTED, q)
    k0 = month_at(t, [(T("has its"), 0), (de - 0.3, dry - 1)])
    k = month_at(t, [(de, 0), (wh + 1.0, dry - 14), (bu + 0.2, dry - 12), (pr - 0.1, dry + 0.99)])
    Lb = G.stair(B_["rb"], PREM, k0)
    L = G.curve(B_["av"], PREM, k)
    f = a * ap(t, de)
    M = [(x, min(y, G.Y(v))) for (x, y), v in zip(L, [PREM] + B_["db"])]
    k_ = min(int(k), dry)
    up = [(G.X(60 + i / 12), G.Y(max(B_["db"][i - 1] if i else PREM, 0))) for i in range(k_ + 1)]
    lo = L[: k_ + 1]
    G.fill(c, L, TEAL, f * 0.4)
    area(c, up, lo, PURPLE, f * 0.3)
    poly(c, L, TEAL, f, 4)
    poly(c, Lb, BLUE, q, 4, 1, [14, 11])
    poly(c, up, BLUE, f, 8)
    if k > dry:
        e = a * P(k, dry, dry + 0.9)
        xd = G.X(60 + dry / 12)
        line(c, xd, up[-1][1], xd, G.y1, BLUE, e, 8)
        circ(c, xd, G.y1, 15, RED, e, 5)
    txt(c, "Death base", G.X(60.5), G.Y(B_["rb"][60]) - 90, "s", 28, BLUE, a * ap(t, gr) * (1 - P(t, de, de + 0.4)))
    txt(c, "Account", G.X(65.1), G.Y(60000), "s", 30, WHITE, f * P(k, 90, 110))
    txt(c, "paid by the insurer", G.X(74.55), G.Y(118000), "s", 28, WHITE, f * P(k, 180, 200), 0.5)
    txt(c, "Death benefit", G.X(73.4), G.Y(188500), "s", 30, BLUE, f * P(k, 170, 190), 0.5)
    txt(c, "account", G.X(79.25), G.Y(26000), "s", 26, RED, a * ap(t, pr - 0.1))
    txt(c, "runs out", G.X(79.25), G.Y(16000), "s", 26, RED, a * ap(t, pr - 0.1))
    for i, (tt, col, n, l1, l2) in enumerate(
        (
            (gr, BLUE, "Death base", "grows 6% a year until age 80,", "less withdrawals"),
            (fa, WHITE, "Death benefit", "the death base or the account,", "whichever is higher"),
            (pr, RED, "Account empty", "the death guarantee ends,", "the income goes on"),
        )
    ):
        f = a * ap(t, tt)
        yy = 250 + i * 196
        card(c, 1360, yy, 464, 172, col, f, 16)
        txt(c, n, 1388, yy + 58, "b", 36, WHITE, f)
        txt(c, l1, 1388, yy + 104, "r", 27, SOFT, f)
        txt(c, l2, 1388, yy + 140, "r", 27, SOFT, f)
    txt(c, BUMP, 200, 980, "r", 22, MUTED, q)


yearly = lambda s, n: [sum(s[i * 12 : i * 12 + 12]) for i in range(n)]
FA_ = [x + y for x, y in zip(yearly(F_["ac"], 10), yearly(F_["fe"], 10))]
FG_ = [x + y for x, y in zip(yearly(F_["fg"], 10), yearly(F_["fd"], 10))]


def s_charges(c, t, a, t0):
    T = lambda w, d=0: at("charges", w, d)
    head(c, t, a, t0, "How it works", "What it costs")
    so, as_, ex, gu, pb, wh, sh, th, lv, al = (
        T(w)
        for w in (
            "Some are",
            "the insurer's",
            "and the funds'",
            "But the guarantee",
            "a percentage of the bases",
            "So when",
            "the account shrinks",
            "and those",
            "Leaving",
            "also costs",
        )
    )
    for tt, y, n, col in ((so, 262, "account", TEAL), (gu, 534, "bases", PINK)):
        f = a * ap(t, tt)
        txt(c, "A percentage of the ", 96, y, "s", 32, WHITE, f)
        txt(c, n, 96 + tw("A percentage of the ", "s", 32), y, "s", 32, col, f)
        txt(c, "each year", 860, y, "r", 25, MUTED, f, 1)
    for tt, y, n, l, v, col, cl in (
        (as_, 282, "Asset charge", "the insurer’s risk charge and administration", "1.30%", PEACH, SOFT),
        (ex, 388, "Fund expenses", "0.95% for equity, 0.65% for bonds", "0.83%", PEACH, SOFT),
        (pb, 554, "Income guarantee fee", "of the income base", "1.25%", RED, PINK),
        (pb + 0.4, 660, "Death guarantee fee", "of the death base", "0.90%", RED, BLUE),
    ):
        f = a * ap(t, tt)
        card(c, 96, y, 764, 92, col, f, 14)
        txt(c, n, 124, y + 41, "s", 30, WHITE, f)
        txt(c, l, 124, y + 74, "r", 24, cl, f)
        txt(c, v, 832, y + 60, "b", 42, col, f, 1)
    f = a * ap(t, lv)
    txt(c, "A surrender charge", 96, 806, "s", 32, WHITE, f)
    txt(c, "by year of leaving", 860, 806, "r", 25, MUTED, f, 1)
    card(c, 96, 826, 764, 146, RED, f, 14)
    for i, v in enumerate(D["cdsc"]):
        x = 122 + i * 90
        hh = v / 0.085 * 62 * ap(t, al + i * 0.06)
        rect(c, x, 932 - hh, 78, max(hh, 2), RED, f, 4)
        txt(c, f"{v:.1%}" if v else "0%", x + 39, 932 - hh - 8, "s", 22, WHITE, f * ap(t, al + i * 0.06), 0.5)
        txt(c, str(i + 1) if i < 7 else "8+", x + 39, 960, "r", 21, MUTED, f, 0.5)
    q = a * ap(t, t0 + 0.2)
    k = 120 * io(P(t, wh + 0.3, th + 1.2))
    val = lambda v: lerp(v[int(k) - 1] if k >= 1 else PREM, v[min(int(k), 119)], k - int(k))
    u = k / 120
    for tt, y, col, r in (
        (as_, 328, PEACH, lerp(7, 4, u)),
        (ex, 434, PEACH, lerp(7, 4, u)),
        (pb, 600, RED, lerp(7, 9, u)),
        (pb + 0.4, 706, RED, lerp(7, 9, u)),
    ):
        pipe(c, [(1005, 520), (932, 520), (932, y), (864, y)], t + y * 0.01, col, a * ap(t, tt), 4, 0.5, r)
    for x, n, col, v, e in (
        (1010, "Account", TEAL, val(F_["av"]), 1),
        (1308, "Death base", BLUE, val(F_["rb"]), lerp(0.4, 1, P(t, pb, pb + 0.4))),
        (1606, "Income base", PINK, val(F_["gwb"]), lerp(0.4, 1, P(t, pb, pb + 0.4))),
    ):
        lev = v / 2e5 * 310
        (tank(c, x, 236, 210, 310, lev, t, q) if col == TEAL else ghost(c, x, 236, 210, 310, lev, t, q * e, col))
        txt(c, n, x + 105, 582, "s", 27, col, q * e, 0.5)
        txt(c, usd(v), x + 105, 620, "b", 32, WHITE, q * e, 0.5)
    f = a * ap(t, wh)
    txt(c, "Charges each year", 960, 680, "s", 28, RED, f)
    txt(c, "when equity falls 0.75% a month, and bonds 0.25%", 1824, 680, "r", 24, SOFT, f, 1)
    H = Plot(1060, 716, 1720, 900, 0, 10, 4000)
    H.axes(c, f, (0, 2000, 4000), range(11), lambda v: f"${v:,}", "contract years")
    n = clamp(k / 12, 0, 10)
    for V, col, nm, w_ in ((FA_, PEACH, "on the account", 5), (FG_, RED, "on the bases", 5 + 3 * P(t, th, th + 0.4))):
        Q = [(H.X(i + 0.5), H.Y(v)) for i, v in enumerate(V)]
        e = f * P(n, 0, 1)
        z = poly(c, Q, col, e, w_, clamp(n / 10, 0.001))
        if z:
            circ(c, *z, 9, col, e)
            e *= P(n, 5, 6.5)
            yl = min(z[1], 860)
            txt(c, nm.split(" ")[0] + " the", z[0] + 20, yl - 2, "s", 24, col, e)
            txt(c, nm.split(" ")[-1], z[0] + 20, yl + 26, "s", 24, col, e)


CSVS = [
    "model_point_table",
    "return_scenario",
    "fund_table",
    "mort_table",
    "gawa_pct_table",
    "cdsc_table",
    "rate_scenario",
    "transaction_table",
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "VA_US_S")
    sp, da, one, pj, mo = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("and one of"),
        T("Projection takes", -0.1),
        T("and projects"),
    )
    f = a * ap(t, T("is built"))
    pill(c, 430, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.05) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.07, da + 0.5 + i * 0.07))
        y = 238 + i * 90
        h = P(t, one, one + 0.35) * (i == 1)
        card(c, 96, y, 380, 64, mix(LINE, LIME, h), f, 10, mix(INK, LIME, 0.16 * h))
        txt(c, n + ".csv", 118, y + 41, "m", 23, mix(SOFT, WHITE, h), f)
        pipe(
            c,
            [(478, y + 32), (560, y + 32), (640, 578)],
            t + i * 0.13,
            AMBER if h < 0.5 else LIME,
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
    txt(c, "fund returns, by fund and month", 600, 334, "s", 25, LIME, a * ap(t, one))
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(910, 578), (1030, 578)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1030, 478, 300, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1180, 562, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1180, 616, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l) in enumerate(
        (
            (1, "base market, income from 70"),
            (3, "falling market, income from 70"),
            (4, "base market, a large withdrawal"),
            (8, "base market, never takes income"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 238 + i * 179
        pipe(c, [(1330, 578), (1385, 578), (1385, y + 80), (1440, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1440, y, 384, 160, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1464, y + 43, "M", 27, WHITE, f)
        txt(c, l, 1464, y + 80, "r", 21.5, SOFT, f)
        N = 24
        k_ = P(t, mo, mo + 2.0) * N
        for j in range(N):
            rect(c, 1464 + j * 14.1, y + 108, 10, 24, mix(LINE, TEAL, clamp(k_ - j)), f, 3)


M_ = MO["t"]
m_ = lambda k: A_[k][M_]
STEP = [
    (
        "gross_inv_income_pp",
        f"the funds’ return: {MO['ret']['1']:.2%} and {MO['ret']['2']:.2%}",
        m_("gross"),
        LIME,
        "The funds",
    ),
    (
        "asset_charge_pp + fund_expense_pp",
        "a month of the yearly rates, on the account",
        -m_("ac") - m_("fe"),
        RED,
        "The asset",
    ),
    (
        "fee_glwb_pp + fee_gmdb_pp",
        f"{m_('fg'):.2f} + {m_('fd'):.2f}, on bases of 106,000 each",
        -m_("fg") - m_("fd"),
        RED,
        "then the",
    ),
    ("av_pp", "the account closes the month", m_("av"), TEAL, "The account closes"),
    ("rb_pp", "the death base: 106,000 plus 6%", m_("rb"), BLUE, "The death"),
    ("bonus_pp", "the income base: 106,000 plus the bonus", m_("bonus"), PINK, "The income"),
    ("gwb_pp", "the higher of 112,000 and the account", m_("gwb"), PINK, "so the base"),
]
sgn = lambda v: f"{'+' if v > 0 else '−'}{abs(v):,.2f}"


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, f"Projection[1], t = {M_}", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    txt(c, "the second anniversary", 1824, 134, "r", 27, SOFT, a * ap(t, T("Take the", 0.2)), 1)
    on = [T(s[4], -0.1) for s in STEP]
    q0 = a * ap(t, t0 + 0.4)
    q = a * ap(t, T("Take the"))
    for i, (n, l, val, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 940, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        txt(c, sgn(val) if i in (0, 1, 2, 5) else f"{val:,.2f}", 1010, y + 60, "b", 40, col, f * h, 1)
    y, hh, w, bot = 262, 560, 190, 822
    K = hh / 14000
    up = on[6] + 0.3
    ev = (
        ((on[0], m_("gross"), LIME), (on[1], -m_("ac") - m_("fe"), RED), (on[2], -m_("fg") - m_("fd"), RED)),
        ((on[4], m_("rb") - MO["rb0"], BLUE),),
        ((on[5], m_("bonus"), PINK), (up, m_("gwb") - MO["gwb1"], PINK)),
    )
    xs = (1110, 1372, 1634)
    lv = []
    for x, n, col, v0, E_ in zip(
        xs, ("Account", "Death base", "Income base"), (TEAL, BLUE, PINK), (MO["open"], MO["rb0"], MO["gwb0"]), ev
    ):
        v = v0 + sum(dv * io(P(t, s, s + 1.0)) for s, dv, _ in E_)
        L = (v - 1e5) * K
        lv.append(L)
        (tank(c, x, y, w, hh, L, t, q0) if n == "Account" else ghost(c, x, y, w, hh, L, t, q0, col))
        poly(c, [(x - 4 + j * (w + 8) / 8, bot - 34 + (7 if j % 2 else -7)) for j in range(9)], DARK, q0, 8)
        txt(c, n, x + w / 2, 872, "s", 30, col, q0, 0.5)
        txt(c, f"{v:,.2f}", x + w / 2, 922, "b", 36, WHITE, q, 0.5)
        for s, dv, cl in E_:
            e = a * ap(t, s, 0.3) * (1 - P(t, s + 1.9, s + 2.3))
            l = sgn(dv)
            z = tw(l, "b", 32)
            rect(c, x + w / 2 - z / 2 - 16, 578, z + 32, 58, INK, e * 0.92, 14)
            txt(c, l, x + w / 2, 618, "b", 32, cl, e, 0.5)
    e = a * ap(t, T("The account is"))
    y_ = bot - lv[0]
    line(
        c,
        xs[0] - 14,
        y_,
        lerp(xs[0], xs[2] + w + 14, io(P(t, T("The account is"), T("still higher", 0.3)))),
        y_,
        WHITE,
        e,
        4,
        [12, 10],
    )
    txt(c, "The columns start at $100,000", 1467, 972, "r", 23, MUTED, q0, 0.5)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.15)
    N, dry = D["n"], A_["dry"]
    x0, y0, pw, ph = 150, 400, 27, 40
    op, go = T("opens the"), T("for seven")
    k = month_at(t, [(op, M_ + 1), (go, M_ + 4), (T("one hundred", 0.2), N)])
    cell = lambda i: (x0 + i // 12 * pw, y0 + i % 12 * ph)
    for i in range(N):
        x, y = cell(i)
        on = clamp(k - i)
        rect(
            c,
            x,
            y,
            pw - 4,
            ph - 5,
            mix(LINE, BOND if i < 120 else TEAL if i < dry + 12 else PURPLE, on),
            q * lerp(0.45, 0.95, on),
            4,
        )
    for x, l, tt in ((150, f"t = {M_} closes at", T("Each closing")), (720, f"t = {M_ + 1} opens at", op)):
        f = a * ap(t, tt)
        card(c, x, 236, 430, 124, TEAL, f, 16)
        txt(c, l, x + 28, 284, "r", 28, SOFT, f)
        txt(c, f"{m_('av'):,.2f}", x + 28, 336, "b", 44, WHITE, f)
    arrow(c, 598, 298, 702, 298, TEAL, a * ap(t, op - 0.2), 5, P(t, op - 0.2, op + 0.2))
    (xa, ya), (xb, yb) = cell(M_), cell(M_ + 1)
    e = a * ap(t, op) * (1 - P(t, go + 0.6, go + 1.0))
    rect(c, xa - 4, ya - 4, pw + 4, ph + 3, WHITE, e, 6, 3)
    rect(c, xb - 4, yb - 4, pw + 4, ph + 3, WHITE, e, 6, 3)
    f = a * ap(t, go - 0.3)
    txt(c, f"{int(min(k, N))}", 1766, 316, "b", 104, WHITE, f, 1)
    txt(c, "months calculated", 1766, 360, "r", 28, MUTED, f, 1)
    for g in range(60, 120, 10):
        txt(c, str(g), x0 + (g - 60) * pw + 11, 912, "r", 24, MUTED, q, 0.5)
    txt(c, "119", x0 + 59 * pw + 11, 912, "r", 24, MUTED, q, 0.5)
    x = 150
    z = 966
    for l, col, m0 in (
        ("saving", BOND, 0),
        ("income from the account", TEAL, 120),
        ("income from the insurer", PURPLE, dry + 12),
    ):
        f = a * ap(t, t0 + 0.3) * lerp(0.45, 1, clamp(k - m0))
        rect(c, x, z - 21, 24, 24, col, f, 5)
        txt(c, l, x + 36, z, "s", 27, WHITE, f)
        x += tw(l, "s", 27) + 84
    txt(c, "one column a year, one cell a month", 1766, z, "r", 24, MUTED, q, 1)


def s_life(c, t, a, t0):
    T = lambda w, d=0: at("life", w, d)
    head(c, t, a, t0, "The results", "One contract, for life")
    G = Plot(200, 250, 1824, 690, 60, 100, 2e5)
    q = a * ap(t, t0 + 0.2)
    dry = A_["dry"]
    go, ten, ch, bu, sev, nin, s9, run, fr, lo = (
        T(w)
        for w in (
            "A hundred",
            "For ten",
            "charges take",
            "but the income",
            "At seventy,",
            "about nine",
            "At seventy-nine",
            "the account runs",
            "From then",
            "for as long",
        )
    )
    k = month_at(
        t,
        [
            (ten, 0),
            (sev - 0.3, 120),
            (nin + 0.3, 121),
            (s9, 150),
            (run + 0.6, dry + 0.99),
            (fr, dry + 2),
            (T("lives", 0.4), 480),
        ],
    )
    G.axes(c, q, range(0, 200001, 50000), range(60, 101, 5))
    f = a * ap(t, go)
    kb = min(k, dry - 0.5)
    L = G.curve(A_["av"], PREM, min(k, dry + 1))
    G.fill(c, L, TEAL, f * 0.4)
    poly(c, L, TEAL, f, 5)
    Lr, Lg = G.stair(A_["rb"], PREM, kb), G.stair(A_["gwb"], PREM, kb)
    poly(c, Lr, BLUE, f, 4, 1, [14, 11])
    poly(c, Lg, PINK, f, 4, 1, [14, 11])
    circ(c, *L[-1], 9, TEAL, f * (1 - P(k, dry, dry + 2)))
    f = a * ap(t, go) * (1 - P(t, ten + 0.2, ten + 0.7))
    circ(c, G.X(60), G.Y(PREM), 15, AMBER, f, 5)
    txt(c, "$100,000 paid in", G.X(60) + 30, G.Y(PREM) - 20, "s", 30, AMBER, f)
    n10 = lambda s: sum(A_[s][:120])
    gr = n10("gross")
    cg = sum(n10(x) for x in ("ac", "fe", "fg", "fd", "mf"))
    f = a * ap(t, ch)
    for y, n, v, col, tt in (
        (548, "Growth, 10 years", "+" + usd(gr), LIME, ch - 0.5),
        (592, "Charges", "−" + usd(cg), RED, ch),
        (636, "Income base", "+" + usd(A_["gwb"][119] - PREM), PINK, bu),
    ):
        e = a * ap(t, tt)
        txt(c, n, 222, y, "s", 25, WHITE, e)
        txt(c, v, 590, y, "b", 28, col, e, 1)
    f = a * P(k, 104, 118)
    txt(c, "Income base", G.X(69.95), G.Y(118500), "s", 28, PINK, f, 1)
    txt(c, "Death base", G.X(69.4), G.Y(183000), "s", 28, BLUE, f, 1)
    txt(c, "Account", 222, 502, "s", 28, WHITE, a * P(k, 40, 60))
    Z, K = 912, 128 / INC
    line(c, G.x0, Z, G.x1, Z, MUTED, q, 2)
    f = a * ap(t, sev)
    txt(c, "Income each year", 222, 830, "s", 28, WHITE, f)
    e = a * ap(t, nin)
    txt(c, usd(INC), 222, 884, "b", 44, WHITE, e)
    txt(c, "a year", 222 + tw(usd(INC), "b", 44) + 14, 884, "r", 28, SOFT, e)
    for i in range(30):
        m = 120 + 12 * i
        h = clamp((k - m) / 3)
        x0, x1 = G.X(70 + i) + 2, G.X(71 + i) - 3
        w, p = A_["wd"][m], A_["pay"][m]
        if h > 0:
            rect(c, x0, Z - w * K * h, x1 - x0, w * K * h, TEAL, a, 3)
            rect(c, x0, Z - p * K * h, x1 - x0, p * K * h, PURPLE, a, 3)
    for g in range(60, 101, 5):
        txt(c, str(g), G.X(g), 946, "r", 22, MUTED, q, 0.5)
    e = a * ap(t, run)
    xd = G.X(60 + (dry + 1) / 12)
    circ(c, xd, G.y1, 16, RED, e, 5)
    txt(c, "the account runs dry at 79", xd + 26, G.y1 - 26, "s", 30, RED, e)
    line(c, xd, G.y1 + 46, xd, Z, RED, e * 0.7, 2, [6, 8])
    txt(c, "from the account", (G.X(70) + G.X(79)) / 2, 770, "s", 27, TEAL, a * ap(t, nin), 0.5)
    txt(c, "from the insurer, for life", (G.X(80) + G.X(100)) / 2, 770, "s", 27, PURPLE, a * ap(t, fr + 0.3), 0.5)
    txt(c, "attained age", 1824, 978, "r", 22, MUTED, q, 1)
    txt(c, "Projection[1], the base market, for a contract that stays in force", 200, 978, "r", 22, MUTED, q)


def s_falling(c, t, a, t0):
    T = lambda w, d=0: at("falling", w, d)
    head(c, t, a, t0, "The results", "In a falling market")
    run, sv, bu, ni, lo, nw = (
        T(w) for w in ("the account", "seventy-one", "But the income", "nine thousand", "The market's", "is now")
    )
    for i, (d, x, ti, su, inc) in enumerate(
        (
            (A_, 190, "Base market", "equity about +6% a year, bonds about +2%", INC),
            (F_, 1110, "Falling market", "equity about −9% a year, bonds about −3%", INCF),
        )
    ):
        G = Plot(x, 340, x + 714, 640, 60, 90, 2e5)
        dry = d["dry"]
        q = a * ap(t, t0 + 0.15 + i * 0.2)
        k = (
            360
            if i == 0
            else month_at(
                t,
                [
                    (T("In a"), 0),
                    (sv + 0.2, dry + 1),
                    (bu, dry + 2),
                    (T("a year", 0.2), 200),
                    (lo + 0.3, 220),
                    (nw + 0.8, 360),
                ],
            )
        )
        txt(c, ti, x, 262, "b", 38, WHITE, q)
        txt(c, su, x, 300, "r", 25, SOFT, q)
        G.axes(c, q, range(0, 200001, 50000), range(60, 91, 5))
        L = G.curve(d["av"], PREM, min(k, dry + 1))
        G.fill(c, L, TEAL, q * 0.4)
        poly(c, L, TEAL, q, 5)
        poly(c, G.stair(d["gwb"], PREM, min(k, dry - 0.5)), PINK, q, 4, 1, [14, 11])
        txt(c, "Income base", G.X(60.5), G.Y(168000), "s", 26, PINK, q * P(k, 60, 90))
        txt(c, "Account", G.X(60.8), G.Y(14000), "s", 26, WHITE, q * P(k, 60, 90))
        e = q * P(k, dry, dry + 0.9)
        xd = G.X(60 + (dry + 1) / 12)
        circ(c, xd, G.y1, 14, RED, e, 5)
        txt(c, f"dry at {60 + dry // 12}", xd + 14, G.y1 - 26, "s", 30, RED, e)
        Z, K = 872, 100 / INC
        line(c, G.x0, Z, G.x1, Z, MUTED, q, 2)
        for j in range(20):
            m = 120 + 12 * j
            h = clamp((k - m) / 3)
            x0, x1 = G.X(70 + j) + 2, G.X(71 + j) - 3
            w, p = d["wd"][m], d["pay"][m]
            if h > 0:
                rect(c, x0, Z - w * K * h, x1 - x0, w * K * h, TEAL, q, 3)
                rect(c, x0, Z - p * K * h, x1 - x0, p * K * h, PURPLE, q, 3)
        e = q if i == 0 else a * ap(t, ni)
        txt(c, usd(inc), x, 800, "b", 42, WHITE, e)
        txt(c, "a year for life", x, 836, "r", 25, SOFT, e)
        f = q * (1 if i == 0 else ap(t, nw))
        p0 = next(m for m, v in enumerate(d["pay"]) if v) // 12 + 60
        txt(c, f"paid by the insurer from {p0}", G.X(90), 748, "s", 27, PURPLE, f, 1)
        for g in range(60, 91, 5):
            txt(c, str(g), G.X(g), 906, "r", 22, MUTED, q, 0.5)
        txt(c, f"Projection[{1 if i == 0 else 3}]", x, 950, "m", 23, MUTED, q)
        txt(c, "attained age", G.x1, 950, "r", 22, MUTED, q, 1)


RX = Plot(200, 270, 1290, 640, 60, 110, 5e5)
_fan = []


def fan():
    """every random market's account line, drawn once"""
    if not _fan:
        s = skia.Surface.MakeRasterN32Premul(W, H)
        c = s.getCanvas()
        c.clear(0)
        c.clipRect(skia.Rect.MakeLTRB(RX.x0, RX.y0 - 8, RX.x1, RX.y1 + 2))
        n10 = min(len(MK[0]["av"]), 200)
        for m in MK:
            L = [(RX.x0, RX.Y(PREM))]
            for i in range(n10):
                L.append((RX.X(60 + (i + 1) / 4), RX.Y(m["av"][i])))
                if m["av"][i] == 0:
                    break
            poly(c, L, TEAL, 0.3, 1.6)
        _fan.append(s.makeImageSnapshot())
    return _fan[0]


DRY = [m["dry"] / 12 + 60 for m in MK]
HI = [sum(g <= d < g + 1 for d in DRY) for g in range(60, 111)]
LOW, MED = min(m["inc"] for m in MK), sorted(DRY)[len(DRY) // 2]


def s_random(c, t, a, t0):
    T = lambda w, d=0: at("random", w, d)
    head(c, t, a, t0, "The results", "Four hundred random markets")
    q = a * ap(t, t0 + 0.2)
    he, sm, inc, dr, ea, pa, one, many, co = (
        T(w)
        for w in (
            "Here are",
            "with the same",
            "The income",
            "The account",
            "the early",
            "past a",
            "One path",
            "It takes",
            "what it costs",
        )
    )
    RX.axes(c, q, range(0, 500001, 100000), ())
    txt(c, "Account", 200, 244, "s", 30, WHITE, q)
    x = lerp(RX.x0, RX.x1, io(P(t, he, sm + 1.6)))
    o = P(t, one, one + 0.4) * (1 - P(t, many, many + 0.5))
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, x, H))
    c.drawImage(fan(), 0, 0, skia.SamplingOptions(), pt(WHITE, a * lerp(1, 0.22, o)))
    c.restore()
    L = RX.curve(A_["av"], PREM, A_["dry"] + 1)
    poly(
        c,
        L,
        WHITE,
        a * max(ap(t, one), lerp(1, 0.3, P(t, he, he + 0.6))) * lerp(1, 0.85, P(t, many, many + 0.5)),
        6,
        clamp(io(P(t, t0 + 0.3, t0 + 1.9)), 0.001),
    )
    txt(
        c,
        "the base market",
        RX.X(71.3),
        RX.Y(122000),
        "s",
        27,
        WHITE,
        a * max(o, ap(t, t0 + 1.2) * (1 - P(t, he, he + 0.4))),
    )
    H_ = Plot(200, 760, 1290, 910, 60, 110, 55)
    f = a * ap(t, t0 + 0.4)
    line(c, H_.x0, H_.y1, H_.x1, H_.y1, MUTED, f, 2)
    txt(c, "When the account runs dry", 200, 726, "s", 30, WHITE, a * ap(t, dr))
    txt(c, "number of markets, by age", 1290, 726, "r", 24, MUTED, a * ap(t, dr), 1)
    for g in range(60, 111, 10):
        line(c, H_.X(g), RX.y0, H_.X(g), H_.y1, LINE, f * 0.6, 1.2, [4, 8])
        txt(c, str(g), H_.X(g), 944, "r", 23, MUTED, f, 0.5)
    for i, n in enumerate(HI):
        s = lerp(dr + 0.3, pa + 0.5, i / 50)
        h = (H_.y1 - H_.Y(n)) * out(P(t, s, s + 0.4))
        if n:
            rect(
                c,
                H_.X(60 + i) + 2,
                H_.y1 - max(h, 3 if t > s else 0),
                H_.X(1) - H_.X(0) - 4,
                max(h, 3 if t > s else 0),
                PURPLE,
                a,
                3,
            )
    txt(c, "attained age", 1290, 976, "r", 22, MUTED, f, 1)
    txt(c, "Random swings made up for this video: 16% a year for equity, 5% for bonds", 200, 976, "r", 22, MUTED, f)
    X = 1360
    for tt, y, h, col, k, l1, l2 in (
        (he, 236, 160, TEAL, "400 random markets", "the same average growth", "as the base market"),
        (inc, 416, 160, PINK, "Income from 70", f"never below {usd(LOW)} a year,", "in any of the 400"),
        (
            dr,
            596,
            160,
            PURPLE,
            f"Dry between {int(min(DRY))} and {int(max(DRY))}",
            f"by {int(MED)} in half of the markets,",
            "past 100 in only a few",
        ),
    ):
        f = a * ap(t, tt)
        card(c, X, y, 464, h, col, f, 16)
        txt(c, k, X + 28, y + 56, "b", 36, WHITE, f)
        txt(c, l1, X + 28, y + 100, "r", 27, SOFT, f)
        txt(c, l2, X + 28, y + 136, "r", 27, SOFT, f)
    f = a * ap(t, one)
    card(c, X, 776, 464, 168, WHITE, f, 16)
    txt(c, "One path: how it works", X + 28, 842, "s", 32, WHITE, f)
    txt(c, "Many paths: what it costs", X + 28, 900, "s", 32, WHITE, a * ap(t, many))


NY, BW, CX = 46, 35, 212
Y_ = {k: yearly(v, NY) for k, v in CF.items() if k != "pols_if"}


def ybars(c, a, Z, K, ticks, note, y=944):
    line(c, CX, Z, CX + NY * BW, Z, MUTED, a, 2)
    for v in ticks:
        line(c, CX, Z - v * K, CX + NY * BW, Z - v * K, LINE, a, 1.2)
        txt(c, f"{'−' if v < 0 else ''}${abs(v):,}", CX - 14, Z - v * K + 8, "r", 22, MUTED, a, 1)
    for g in range(60, 106, 5):
        txt(c, str(g), CX + (g - 60) * BW, y, "r", 23, MUTED, a, 0.5)
    txt(c, "attained age", CX + NY * BW, y + 34, "r", 22, MUTED, a, 1)
    txt(c, note, CX, y + 34, "r", 22, MUTED, a)


def key(c, x, y, l, col, e, bar=True):
    rect(c, x, y - 20, 22, 22, col, e, 5) if bar else line(c, x - 8, y - 9, x + 24, y - 9, col, e, 4)
    txt(c, l, x + 34, y, "s", 26, WHITE, e)
    return x + 34 + tw(l, "s", 26) + 32


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The cash flows")
    q = a * ap(t, t0 + 0.2)
    ch, ow, so, by, pr, su, de, inc = (
        T(w)
        for w in (
            "the chance",
            "Owners with",
            "so the model",
            "by up",
            "The premium",
            "as surrenders",
            "death benefits",
            "and income",
        )
    )
    G = Plot(CX, 262, 860, 392, 60, 106, 1.0)
    pw = io(P(t, ch, ow + 0.2))
    e = 552 * pw
    L = [(G.X(60 + i / 12), G.Y(A_["pif"][i])) for i in range(0, int(e) + 1, 3)]
    line(c, G.x0, G.y1, G.x1, G.y1, MUTED, q, 2)
    txt(c, "100%", CX - 14, 270, "r", 22, MUTED, q, 1)
    txt(c, "0%", CX - 14, 400, "r", 22, MUTED, q, 1)
    G.fill(c, L, WHITE, q * 0.14)
    poly(c, L, WHITE, q, 5)
    txt(c, "Chance the contract is still in force", G.X(68), 284, "s", 27, WHITE, a * ap(t, ch))
    for g in (60, 70, 80, 90, 100):
        txt(c, str(g), G.X(g), 420, "r", 21, MUTED, q, 0.5)
    f = a * ap(t, ow)
    x0, wd, Yb, K = 1010, 74, 392, 108 / 0.25
    txt(c, "Yearly surrender rate", x0, 250, "s", 27, WHITE, f)
    txt(c, "at the start of each contract year", x0, 284, "r", 22, MUTED, f)
    line(c, x0, Yb, 1824, Yb, MUTED, f, 2)
    p = io(P(t, so, by + 0.7))
    for i in range(10):
        b, u = A_["base"][12 * i], A_["lapse"][12 * i]
        x = x0 + 8 + i * 81
        v = lerp(b, u, p)
        rect(c, x, Yb - b * K, wd - 8, b * K, SOFT, f * 0.28, 4)
        rect(c, x, Yb - v * K, wd - 8, v * K, WHITE, f, 4)
        txt(c, str(i + 1), x + 33, 420, "r", 21, MUTED, f, 0.5)
        txt(c, f"{v:.1%}", x + 33, Yb - b * K - 8, "s", 20, WHITE, f, 0.5)
    rect(c, 1010, 306, 22, 22, SOFT, f * 0.4, 5)
    txt(c, "before", 1042, 326, "r", 24, SOFT, f)
    rect(c, 1146, 306, 22, 22, WHITE, a * ap(t, so), 5)
    txt(c, "adjusted for the guarantee", 1178, 326, "r", 24, SOFT, a * ap(t, so))
    Z, K = 580, 0.0235
    ybars(c, a * ap(t, t0 + 0.3), Z, K, (-5000, -10000), "")
    txt(
        c,
        "Projection[1], amounts per year for a contract that stays in force",
        CX,
        978,
        "r",
        22,
        MUTED,
        a * ap(t, t0 + 0.3) * (1 - P(pw, 0.2, 0.5)),
    )
    txt(
        c,
        "Projection[1], expected amounts per year for one contract, undiscounted",
        CX,
        978,
        "r",
        22,
        MUTED,
        a * P(pw, 0.5, 0.8),
    )
    g = lambda s, i: out(P(t, s + i * 0.008, s + i * 0.008 + 0.5))
    h = 100 * out(P(t, t0 + 0.4, t0 + 1.1))
    rect(c, CX + 3, Z - h, BW - 6, h, AMBER, a, 3)
    poly(c, [(CX - 4 + j * 7, Z - 52 + (5 if j % 2 else -5)) for j in range(7)], DARK, a * P(t, t0 + 0.8, t0 + 1.1), 8)
    txt(c, "Premium $100,000", CX + 46, Z - 74, "s", 27, AMBER, a * ap(t, t0 + 0.6))
    for i in range(NY):
        x, y, m = CX + i * BW + 3, Z, 12 * i
        paid = lerp(
            A_["wd"][m] + A_["pay"][m], Y_["withdrawals"][i] + Y_["glwb_payments"][i], io(P(pw * (NY + 8), i, i + 8))
        ) * out(P(t, t0 + 0.4 + i * 0.01, t0 + 0.9 + i * 0.01))
        for v, col in (
            (Y_["claims_lapse"][i] * g(su, i), TEAL),
            (Y_["claims_death"][i] * g(de, i), BLUE),
            (paid, PINK),
            (Y_["expenses"][i] * g(inc + 0.3, i), MUTED),
        ):
            v *= K
            rect(c, x, y + (1 if y > Z else 0), BW - 6, max(0, v - 1), col, a, 2)
            y += v
    x = 700
    for l, col, s in (
        ("Surrenders", TEAL, su),
        ("Death benefits", BLUE, de),
        ("Income", PINK, t0 + 0.5),
        ("Expenses", MUTED, inc + 0.3),
    ):
        x = key(c, x, 516, l, col, a * ap(t, s))


def s_net(c, t, a, t0):
    T = lambda w, d=0: at("net", w, d)
    head(c, t, a, t0, "The results", "The insurer’s own view")
    q = a * ap(t, t0 + 0.2)
    S_ = lambda k: sum(CF[k])
    tot = S_("claims_lapse") + S_("claims_death") + S_("withdrawals") + S_("glwb_payments")
    own = S_("gmdb") + S_("glwb_payments")
    ow, iv, ch, wl, wh, st, ju, be = (
        T(w)
        for w in (
            "the owner's",
            "The insurer's own",
            "Charges come",
            "while the",
            "When it",
            "they stop",
            "just as",
            "begin",
        )
    )
    W_ = 1612
    e = io(P(t, ow, ow + 0.9))
    xs = CX + W_ * (1 - own / tot)
    txt(c, "Paid to the owner and the family, over the whole projection", CX, 254, "s", 28, WHITE, q)
    rect(c, CX, 276, W_, 66, SOFT, q * (1 - e), 10)
    rect(c, CX, 276, xs - CX - 3, 66, TEAL, q * e, 10)
    rect(c, xs + 3, 276, CX + W_ - xs - 3, 66, PURPLE, q * e, 10)
    txt(c, f"{1 - own / tot:.0%} from the account", CX + 24, 320, "s", 29, INK, q * e)
    txt(c, f"{own / tot:.0%} from the insurer", (xs + CX + W_) / 2, 320, "s", 29, INK, q * e, 0.5)
    K, Z = 0.066, 706
    f = a * ap(t, iv)
    ybars(
        c,
        f,
        Z,
        K,
        (3000, 2000, 1000, -1000, -2000),
        "Projection[1], expected amounts per year for one contract, undiscounted",
    )
    g = lambda s, i: out(P(t, s + i * 0.06, s + i * 0.06 + 0.5))
    LR = (253, 170, 170)
    VI = (128, 96, 214)
    for i in range(NY):
        x, y = CX + i * BW + 3, Z
        for k_, col, s in (("asset_charges", PEACH, ch), ("fees_glwb", RED, ch), ("fees_gmdb", LR, ch)):
            v = Y_[k_][i] * K * g(s, i)
            rect(c, x, y - v, BW - 6, max(0, v - 1), col, a, 2)
            y -= v
        y = Z
        for k_, col, s in (("glwb_payments", PURPLE, ju - 1.4), ("gmdb", VI, ch + 0.4), ("expenses", MUTED, ch + 0.4)):
            v = Y_[k_][i] * K * g(s, i)
            rect(c, x, y + 1, BW - 6, max(0, v - 1), col, a, 2)
            y += v
    e = a * ap(t, wh)
    x = CX + 19 * BW
    line(c, x, 470, x, 880, WHITE, e, 3, [10, 9])
    txt(c, "the account runs dry", x + 16, 492, "s", 28, WHITE, e)
    for i, v in enumerate(Y_["ga"]):
        e = a * ap(t, ju + 0.5 + i * 0.012, 0.2)
        line(c, CX + i * BW + 5, Z - v * K, CX + i * BW + BW - 6, Z - v * K, WHITE, e, 5)
    x = CX
    for l, col, s in (("Asset charge", PEACH, ch), ("Income guarantee fee", RED, ch), ("Death guarantee fee", LR, ch)):
        x = key(c, x, 412, l, col, a * ap(t, s))
    x = CX
    for l, col, s in (
        ("Death guarantee", VI, ch + 0.4),
        ("Expenses", MUTED, ch + 0.4),
        ("Income payments", PURPLE, ju - 0.3),
    ):
        x = key(c, x, 908, l, col, a * ap(t, s))
    key(c, x + 8, 908, "Net", WHITE, a * ap(t, ju + 0.5), False)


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
            ("VA_US_S", "the model", "the model"),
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
    txt(c, "uslib/products/variable_annuity", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(), [("The product", "product", "charges"), ("The model", "model", "repeat"), ("The results", "life", "net")]
)
