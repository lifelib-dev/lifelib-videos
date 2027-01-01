"""Immediate Annuity (South Korea) explainer: the product, and the Immediate_KR_S model of krlib."""

import math

import skia

from videokit import *

film = Film(__file__, hold=dict(inherit=0.5, rate=0.5, dispute=0.6, model=0.4, cash=0.8, switch=0.6))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber his payment, the fund, and the money paid back, teal his income, lime
# interest, purple the part of the interest that stays in, blue money paid on death, pink money paid to people who
# cancel, red expenses and money that is missing. Of the three kinds of annuity, the one for life is teal, the
# inheritance type amber, and the fixed term light grey.
D = film.data
LIFE, FIXED, C, ORD, LOW, M, B, REAL = (D[k] for k in ("1", "9", "6", "7", "low", "now", "basis", "real"))
AGE, TERM, PRICE, N = int(B["age"]), int(B["term"]), B["price"], C["n"]
won = lambda v, d=0: f"{'−' if v < 0 else ''}₩{abs(v):,.{d}f}"  # not in the mono fonts, which have no ₩
pct = lambda v, d=1: f"{100 * v:.{d}f}%".replace("-", "−")


# ---------- shapes ----------
def cross(c, x, y, s, col, a=1.0, w=5, p=1.0):
    e, f = clamp(p * 2), clamp(p * 2 - 1)
    if e > 0:
        line(c, x - s, y - s, lerp(x - s, x + s, e), lerp(y - s, y + s, e), col, a, w)
    if f > 0:
        line(c, x + s, y - s, lerp(x + s, x - s, f), lerp(y - s, y + s, f), col, a, w)


def person(c, x, y, h, col, a, gone=0.0):
    """a small standing figure, (x, y) = between the feet, h = height; `gone` leaves only an outline"""
    if a < 0.004:
        return
    r = h * 0.2
    b = skia.RRect()
    b.setRectRadii(
        skia.Rect.MakeLTRB(x - r, y - h * 0.64, x + r, y), [(r, r), (r, r), (h * 0.05, h * 0.05), (h * 0.05, h * 0.05)]
    )
    for p in (pt(col, a * lerp(1, 0.1, gone)), pt(col, a * 0.6 * gone, 2.5)):
        c.drawCircle(x, y - h * 0.84, h * 0.16, p)
        c.drawRRect(b, p)


def dashed(c, x, y, w, h, col, a, r=8, sw=2.5):
    """the outline of a box that is empty"""
    if a > 0.004:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, True, [9, 10]))


def shield(c, x, y, s, col, a):
    """a shield, (x, y) = its centre, s = half its width"""
    p = skia.Path()
    p.moveTo(x, y - s * 1.2)
    p.quadTo(x + s * 0.5, y - s * 0.85, x + s, y - s * 0.85)
    p.cubicTo(x + s, y + s * 0.35, x + s * 0.55, y + s * 0.95, x, y + s * 1.25)
    p.cubicTo(x - s * 0.55, y + s * 0.95, x - s, y + s * 0.35, x - s, y - s * 0.85)
    p.quadTo(x - s * 0.5, y - s * 0.85, x, y - s * 1.2)
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a * 0.22))
        c.drawPath(p, pt(col, a, 4))


def scales(c, x, y, s, col, a):
    """a pair of scales, (x, y) = the middle of the beam, s = half its width"""
    line(c, x, y - s * 0.25, x, y + s * 1.35, col, a, 4)
    line(c, x - s * 0.5, y + s * 1.35, x + s * 0.5, y + s * 1.35, col, a, 4)
    line(c, x - s, y, x + s, y, col, a, 4)
    for e in (-1, 1):
        px = x + e * s
        for d in (-0.38, 0.38):
            line(c, px, y, px + d * s, y + s * 0.72, col, a, 2.5)
        if a > 0.004:
            c.drawArc(skia.Rect.MakeXYWH(px - s * 0.45, y + s * 0.42, s * 0.9, s * 0.6), 0, 180, True, pt(col, a))


def court(c, x, y, s, col, a):
    """a building with columns, (x, y) = its centre, s = half its width"""
    p = skia.Path()
    p.moveTo(x - s * 1.05, y - s * 0.35)
    p.lineTo(x, y - s)
    p.lineTo(x + s * 1.05, y - s * 0.35)
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a))
    for i in range(4):
        rect(c, x - s * 0.88 + i * s * 0.507, y - s * 0.2, s * 0.24, s * 0.82, col, a, 2)
    rect(c, x - s * 1.05, y + s * 0.72, s * 2.1, s * 0.2, col, a, 2)


def coin(c, x, y, r, col, a):
    circ(c, x, y, r, col, a)
    txt(c, "₩", x, y + r * 0.42, "b", r * 1.15, INK, a, 0.5)


def label(c, x, y, s, col, a, z=26, al=0.5):
    """a text on a dark rounded plate; (x, y) = its anchor and baseline"""
    w = tw(s, "s", z) + z * 1.1
    rect(c, x - al * w, y - z * 1.12, w, z * 1.62, INK, a, 10)
    rect(c, x - al * w, y - z * 1.12, w, z * 1.62, col, a, 10, 2.5)
    txt(c, s, x - al * w + z * 0.55, y, "s", z, WHITE, a)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "South Korea", 104, 236 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Immediate", "Annuity")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 412 + i * 180 + 30 * (1 - v), "b", 176, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 728 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "krlib · Immediate_KR_S", 104, 806 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # one payment, and an income from the next month on
    Z, X, n = 790, lambda i: 1296 + i * 20.2, 28
    f = a * ap(t, 0.5, 0.8)
    line(c, 1040, Z, 1856, Z, MUTED, f, 3)
    pay, go, gap = T("one payment", -0.1), T("into a", 0.1), T("starting", 0.1)
    e = out(P(t, 0.6, 1.5))
    rect(c, 1054, Z - 430 * e, 112, 430 * e, AMBER, a, 8)
    txt(c, "₩", 1110, Z - 190, "b", 84, INK, a * ap(t, 1.3), 0.5)
    for i in range(n):
        e = out(P(t, go + i * 0.085, go + 0.45 + i * 0.085))
        rect(c, X(i), Z - 128 * e, 14.5, 128 * e, TEAL, a * min(1, (n - i) / 9), 3)
    f = a * ap(t, gap)
    for x in (1166, X(0)):
        line(c, x, Z - 176, x, Z - 150, WHITE, f, 3)
    line(c, 1166, Z - 163, lerp(1166, X(0), out(P(t, gap, gap + 0.5))), Z - 163, WHITE, f, 3)
    txt(c, "1 month", (1166 + X(0)) / 2, Z - 194, "s", 30, WHITE, f, 0.5)
    txt(c, "One payment", 1110, Z + 54, "s", 34, AMBER, a * ap(t, pay), 0.5)
    txt(c, "A monthly income", X(0), Z + 54, "s", 34, TEAL, a * ap(t, go + 0.3))


KINDS = (
    # name, in Korean, when it is named, when its amount is, and the amount
    ("For life", "jongsin yeongeum", "For life", "four hundred", LIFE["income"][0]),
    ("For a fixed term", "hwakjeong-gigan yeongeum", "For a fixed", "eight hundred", FIXED["income"][0]),
    ("Only the interest", "sangsok yeongeum", "Or only", "a hundred and fifty", C["income"][0]),
)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is: jeuksi yeongeum", "Three kinds of income")
    man, pays, ch, small, back = (
        T(w, -0.1) for w in ("Take", "who pays", "He can choose", "That looks", "he gets his")
    )
    # him and his payment, large at first and then at the top of the page
    g = io(P(t, ch - 0.1, ch + 0.8))
    f = a * ap(t, man)
    px, py, ph = lerp(650, 1482, g), lerp(806, 190, g), lerp(350, 112, g)
    line(c, 480, 806, 1440, 806, MUTED, f * (1 - P(g, 0, 0.3)), 3)
    person(c, px, py, ph, TEAL, f)
    txt(c, str(AGE), lerp(650, 1426, g), lerp(420, 166, g), "b", lerp(64, 40, g), WHITE, f, 0.5)
    f = a * ap(t, pays)
    bx, by, bw, bh = lerp(800, 1524, g), lerp(606, 110, g), lerp(560, 300, g), lerp(200, 80, g)
    u = 60 * (1 - out(P(t, pays, pays + 0.6)))
    rect(c, bx, by - u, bw, bh, AMBER, f, lerp(16, 12, g))
    txt(c, won(PRICE), bx + bw / 2, by - u + bh * lerp(0.56, 0.68, g), "b", lerp(72, 39, g), INK, f, 0.5)
    txt(c, "paid once", bx + bw / 2, by - u + 160, "r", 34, INK, f * (1 - P(g, 0, 0.25)), 0.5)
    # the three kinds, on one scale
    X0, yr = 700, 31.2
    k = 150 / FIXED["income"][0]
    for j, (n, kr, w1, w2, v) in enumerate(KINDS):
        s1, s2 = T(w1, -0.1), T(w2, -0.1)
        on = ap(t, s1)
        f = a * ap(t, ch + 0.5 + j * 0.15) * lerp(0.34, 1, on)
        y = 222 + j * 246
        card(c, 96, y, 1728, 234, mix(LINE, TEAL, on * 0.8), f, 18)
        txt(c, n, 128, y + 58, "s", 40, WHITE, f)
        txt(c, kr, 128, y + 94, "r", 26, MUTED, f)
        g2 = a * ap(t, s2)
        txt(c, won(v), 126, y + 168, "b", 64, TEAL, g2)
        txt(c, "a month", 126 + tw(won(v), "b", 64) + 16, y + 168, "r", 29, SOFT, g2)
        Z = y + 192
        years = (35, TERM, TERM)[j]
        line(c, X0 - 8, Z, X0 + 35 * yr + 10, Z, MUTED, f, 2)
        for i in range(0, 36, 5):
            txt(c, str(AGE + i), X0 + i * yr, Z + 30, "r", 23, MUTED, f, 0.5)
        for i in range(years * 4):
            e = out(P(t, s2 + i * 0.012, s2 + 0.35 + i * 0.012))
            h = v * k * e
            rect(c, X0 + i * yr / 4 + 1, Z - h, yr / 4 - 2.2, h, TEAL, a * (min(1, (140 - i) / 48) if j == 0 else 1), 2)
    txt(c, "his age", X0 - 24, 222 + 222, "r", 23, MUTED, a * ap(t, ch + 0.6), 1)
    # for life: at least ten years
    Z, s = 222 + 192, T("For life", 1.1)
    f = a * ap(t, s)
    yb, xe = Z - KINDS[0][4] * k - 18, X0 + TERM * yr - 2
    line(c, X0, yb, xe, yb, WHITE, f, 2.5)
    for x in (X0, xe):
        line(c, x, yb - 8, x, yb + 8, WHITE, f, 2.5)
    txt(c, "for ten years at least, even if he dies", X0, yb - 20, "r", 27, SOFT, f)
    f = a * ap(t, T("For a fixed", 1.4))
    txt(c, "then nothing more", X0 + TERM * yr + 24, 468 + 180, "r", 27, SOFT, f)
    # interest only: small, and then the payment comes back
    Z = 714 + 192
    x = X0 + TERM * yr + 8
    h = C["income"][0] * k
    f = a * ap(t, small) * (1 - ap(t, back - 0.5))
    label(c, X0 + TERM * yr / 2, Z - h - 30, "small", WHITE, f, 30)
    e = out(P(t, back, back + 0.6))
    f = a * ap(t, back, 0.3)
    rect(c, x, Z - 150 - 50 * (1 - e), 380, 150, AMBER, f, 10)
    txt(c, won(B["back"]), x + 190, Z - 76 - 50 * (1 - e), "b", 50, INK, f, 0.5)
    txt(c, "back after ten years", x + 190, Z - 34 - 50 * (1 - e), "r", 28, INK, f, 0.5)
    txt(c, "(the block is not drawn to scale)", x + 400, Z - 12, "r", 24, MUTED, f)
    txt(c, "Example amounts in krlib, not a quote", 1824, 986, "r", 24, MUTED, a * ap(t, ch + 0.8), 1)


def s_inherit(c, t, a, t0):
    T = lambda w, d=0: at("inherit", w, d)
    head(c, t, a, t0, "What it is", "The inheritance type")
    fam, dies, get, ten, us, kor, most, three = (
        T(w, -0.1)
        for w in ("because", "If he dies", "they get", "ten percent", "In the US", "In one Korean", "want an", "almost")
    )
    # the fund goes to his family, with a tenth of his payment on top
    Z, k = 838, 400 / C["fund"][60]
    line(c, 96, Z, 1010, Z, MUTED, a * ap(t, t0 + 0.2), 3)
    gone = P(t, dies + 0.2, dies + 0.7)
    f = a * ap(t, t0 + 0.3)
    person(c, 176, Z - 2, 250, TEAL, f, gone)
    cross(c, 176, Z - 120, 42, RED, a * (t > dies), 10, gone)
    bx, bw, hf, hd = 290, 330, C["fund"][60] * k, B["db"] * PRICE * k
    rect(c, bx, Z - hf * out(P(t, t0 + 0.4, t0 + 1.0)), bw, hf * out(P(t, t0 + 0.4, t0 + 1.0)), AMBER, a, 8)
    txt(c, "his fund", bx + bw / 2, Z - 190, "s", 40, INK, f * (1 - ap(t, get)), 0.5)
    g = a * ap(t, get)
    txt(c, won(C["fund"][60]), bx + bw / 2, Z - 200, "b", 46, INK, g, 0.5)
    txt(c, "in the fund", bx + bw / 2, Z - 158, "r", 30, INK, g, 0.5)
    e = out(P(t, ten, ten + 0.5))
    g = a * ap(t, ten, 0.3)
    yd = Z - hf - 5 - hd - 60 * (1 - e)
    rect(c, bx, yd, bw, hd, BLUE, g, 8)
    txt(c, won(B["db"] * PRICE), bx + bw / 2, yd + 31, "s", 29, INK, g, 0.5)
    txt(c, "ten percent of his payment", bx, yd - 18, "r", 28, SOFT, g)
    lit = lerp(0.3, 1, ap(t, fam + 0.3))
    for x, h in ((800, 232), (896, 216), (972, 136)):
        person(c, x, Z - 2, h, BLUE, a * ap(t, t0 + 0.5) * lit)
    txt(c, "his family", 880, Z + 42, "r", 28, SOFT, a * ap(t, fam + 0.3), 0.5)
    txt(c, "He dies after five years, for example", 96, Z + 42, "r", 28, SOFT, a * ap(t, dies + 0.3))
    arrow(c, 640, Z - 120, 734, Z - 120, BLUE, a * (t > get), 6, io(P(t, get + 0.1, get + 0.6)))
    f = a * ap(t, ten + 0.5)
    txt(c, won(C["fund"][60] + B["db"] * PRICE), 1010, Z - 322, "b", 56, BLUE, f, 1)
    txt(c, "paid to them in all", 1010, Z - 280, "r", 28, SOFT, f, 1)
    # what people choose
    line(c, 1070, 236, 1070, 920, LINE, a * ap(t, us), 2)
    Z, H_ = 838, 520
    for x, n, s, parts in (
        (
            1140,
            "In the US",
            us,
            ((0.72, "For life", "72%", TEAL, most), (0.28, "the other kinds", "", DIM, most + 0.2)),
        ),
        (
            1498,
            "In one Korean study",
            kor,
            (
                (0.736, "Inheritance type", "73.6%", AMBER, three),
                (0.182, "For life", "18.2%", TEAL, three + 0.5),
                (0.082, "Fixed term", "8.2%", SOFT, three + 0.7),
            ),
        ),
    ):
        txt(c, n, x + 155, 292, "s", 34, WHITE, a * ap(t, s), 0.5)
        y = Z
        for v, l, p, col, s1 in parts:
            h = H_ * v
            e = out(P(t, s1, s1 + 0.6))
            g = a * ap(t, s1 + 0.2)
            y -= h
            rect(c, x, y + (1 - e) * h, 310, h * e - 4, col, a * ap(t, s1, 0.2), 8)
            if v > 0.5:
                txt(c, p, x + 155, y + h / 2 + 4, "b", 84, INK, g, 0.5)
                txt(c, l, x + 155, y + h / 2 + 50, "s", 33, INK, g, 0.5)
            else:
                txt(c, f"{l}  {p}".strip(), x + 155, y + h / 2 + 8, "s", 30, WHITE if col == DIM else INK, g, 0.5)
    f = a * ap(t, kor + 0.5)
    txt(c, "Korea: 1,414 contracts of one insurer, 2008 to 2010", 1824, 936, "r", 24, MUTED, f, 1)
    txt(c, "US: the share quoted in the same study", 1824, 968, "r", 24, MUTED, f, 1)


def s_fund(c, t, a, t0):
    T = lambda w, d=0: at("fund", w, d)
    head(c, t, a, t0, "His payment", "Where the money goes")
    exp, cov, rest, earn, mon, here = (
        T(w, -0.1) for w in ("First", "and about", "The rest", "It earns", "declares", "here, two")
    )
    X0, WB, y0, h0 = 96, 1728, 236, 96
    we, wc = B["load"] * WB, B["cover"] * WB
    f = a * ap(t, t0 + 0.25)
    dashed(c, X0, y0, WB, h0, LINE, a * ap(t, exp), 10)
    # what is taken out at the start
    for x, w, xt, s, col, l, v in (
        (X0, we, X0, exp, RED, "for expenses", B["load"]),
        (X0 + we, wc, 640, cov, BLUE, "for the cover on death", B["cover"]),
    ):
        p = io(P(t, s, s + 0.8))
        rect(c, lerp(x, xt, p), lerp(y0, 394, p), w, h0, mix(AMBER, col, P(t, s, s + 0.3)), f, 6 * p)
        g = a * ap(t, s + 0.5)
        txt(c, f"{100 * v:.2f}".rstrip("0") + "%", xt + w + 24, 442, "b", 54, col, g)
        txt(c, l, xt + w + 24 + tw(f"{100 * v:.2f}".rstrip("0") + "%", "b", 54) + 16, 442, "r", 31, WHITE, g)
        txt(c, won(v * PRICE), xt + w + 24, 486, "s", 32, SOFT, g)
    # and the rest, which goes into the fund
    p = io(P(t, rest, rest + 1.0))
    x, w = X0 + we + wc, WB - we - wc
    y, h = lerp(y0, 560, p), lerp(h0, 168, p)
    g = a * ap(t, t0 + 0.4) * (1 - ap(t, rest + 0.7))  # where it will go
    dashed(c, x, 560, w, 168, LINE, g, 10)
    txt(c, "the fund", x + w / 2, 662, "b", 50, DIM, g * (1 - P(t, rest, rest + 0.4)), 0.5)
    glow = ap(t, earn)
    for i in range(34):  # interest, rising from the fund
        u = (t * 0.42 + 43758.5 * math.sin(i * 12.9898)) % 1
        xb = x + w * (i + 0.5 + 0.4 * math.sin(i * 78.233)) / 34
        circ(c, xb, y + 6 - 58 * u, 7, LIME, a * glow * min(1, 5 * u) * (1 - u))
    rect(c, x, y, w, h, AMBER, f, 10)
    txt(c, "He pays " + won(PRICE), X0 + WB / 2, y0 + 65, "b", 50, INK, f * (1 - P(t, rest, rest + 0.3)), 0.5)
    txt(c, "He paid " + won(PRICE), X0 + WB / 2, y0 + 65, "b", 50, DIM, a * ap(t, rest + 0.5), 0.5)
    g = a * ap(t, rest + 0.7)
    txt(c, won(C["fund"][0]), x + w / 2, y + 92, "b", 76, INK, g, 0.5)
    txt(c, "in the fund at the start", x + w / 2, y + 138, "r", 32, INK, g, 0.5)
    dashed(c, X0, 560, we + wc - 8, 168, RED, a * ap(t, rest + 0.8), 8)
    # the rate
    f = a * ap(t, earn)
    txt(c, "The declared rate", 96, 826, "s", 34, WHITE, f)
    txt(c, "set by the insurer each month", 96, 866, "r", 28, SOFT, a * ap(t, mon))
    txt(c, pct(B["rate"]), 96, 952, "b", 84, LIME, a * ap(t, here))
    txt(c, "a year", 96 + tw(pct(B["rate"]), "b", 84) + 18, 952, "r", 32, SOFT, a * ap(t, here))
    for i in range(12):
        s = mon + i * 0.1
        xm = 640 + i * 99.2
        g = a * ap(t, mon - 0.2 + i * 0.03)
        on = ap(t, s + 0.3)
        card(c, xm, 794, 92, 156, mix(LINE, LIME, on), g, 12, INK)
        rect(c, xm, 794, 92, 44, mix(LINE, LIME, on), g, 12)
        rect(c, xm, 818, 92, 20, mix(LINE, LIME, on), g)
        txt(c, f"{i + 1}", xm + 46, 827, "s", 27, mix(WHITE, INK, on), g, 0.5)
        txt(c, pct(B["rate"]), xm + 46, 908, "s", 32, LIME, a * ap(t, here + i * 0.05), 0.5)
    txt(c, "month", 624, 827, "r", 26, MUTED, a * ap(t, mon), 1)


def s_deduct(c, t, a, t0):
    T = lambda w, d=0: at("deduct", w, d)
    head(c, t, a, t0, "His income", "Part of the interest stays in")
    but, st, to, ten, part, first, rest = (
        T(w, -0.1)
        for w in ("But he", "The fund starts", "and has to", "in ten years", "part of", "at first", "He gets")
    )
    # the fund on its way to his payment
    xl, xr, yt, yb, v0, v1 = 190, 1000, 262, 850, 94.4e6, 100.6e6
    X = lambda m: xl + m / N * (xr - xl)
    Y = lambda v: yb - (v - v0) / (v1 - v0) * (yb - yt)
    low = Y(C["fund"][0])
    f = a * ap(t, t0 + 0.2)
    line(c, xl, yb, xr + 14, yb, MUTED, f, 2)
    rect(c, xl, low, xr - xl, yb - low, AMBER, f, 4)
    txt(c, won(C["fund"][0]) + " in the fund at the start", xl + 18, yb - 20, "s", 32, INK, f)
    f = a * ap(t, to)
    line(c, xl, Y(1e8), lerp(xl, xr, io(P(t, to, to + 0.9))), Y(1e8), AMBER, f, 4, [12, 12])
    txt(c, won(1e8), xr, Y(1e8) - 18, "b", 46, AMBER, a * ap(t, to + 0.4), 1)
    for y in range(0, 11, 2):
        txt(c, str(y), X(12 * y), yb + 38, "r", 26, MUTED, f, 0.5)
    txt(c, "years", xl - 30, yb + 38, "r", 26, MUTED, f, 1)
    f = a * ap(t, ten) * (1 - ap(t, part + 0.9))
    ym = (Y(1e8) + low) / 2
    brace(c, xr - 20, Y(1e8) + 8, low - 8, WHITE, f, 4)
    txt(c, won(PRICE - C["fund"][0]), xr - 50, ym, "b", 56, WHITE, f, 1)
    txt(c, "to make up in ten years", xr - 50, ym + 44, "r", 30, SOFT, f, 1)
    # the month's interest comes out of the fund, and is divided
    Z, x, w, k = 850, 1160, 250, 490 / C["interest"][0]
    hi, hs = C["interest"][0] * k, C["stays"][0] * k
    e = out(P(t, t0 + 0.4, t0 + 1.2))
    cut = io(P(t, part, part + 0.7))
    got = io(P(t, rest, rest + 0.6))
    f = a * ap(t, t0 + 0.3)
    yp = (low + yb) / 2
    pipe(c, [(xr + 6, yp), (x - 8, yp)], t, LIME, f * (1 - ap(t, part - 0.3)), 3, 0.8, 9)
    line(c, 1110, Z, 1824, Z, MUTED, f, 3)
    txt(c, "Interest in the first month", x - 2, 262, "s", 32, LIME, f)
    txt(c, won(C["interest"][0]), x - 2, 326, "b", 58, LIME, a * ap(t, T("a hundred and ninety", -0.1)))
    if cut == 0:
        rect(c, x, Z - hi * e, w, hi * e, LIME, a, 8)
    else:
        rect(c, x, Z - hi - 10 * cut, w, hi - hs, mix(LIME, TEAL, got), a, 8)
        rect(c, x, Z - hs, w, hs, mix(LIME, PURPLE, cut), a, 8)
    txt(c, won(C["stays"][0]), x + w / 2, Z - hs / 2 + 2, "b", 40, INK, a * ap(t, first), 0.5)
    txt(c, "stays in", x + w / 2, Z - hs / 2 + 34, "r", 27, INK, a * ap(t, first), 0.5)
    # he waits for it, and then gets the rest
    person(c, 1690, Z - 2, 236, TEAL, f)
    ya = 700
    stop = a * ap(t, but) * (1 - ap(t, rest))
    arrow(c, x + w + 18, ya, x + w + 100, ya, LIME, stop, 6)
    cross(c, x + w + 140, ya, 19, RED, stop, 7, P(t, T("not get", -0.1), T("not get", 0.3)))
    pipe(c, [(x + w + 10, ya), (1630, ya)], t, TEAL, a * ap(t, rest), 4, 0.7, 9)
    f = a * ap(t, rest)
    txt(c, won(C["income"][0]), 1690, 540, "b", 62, TEAL, f, 0.5)
    txt(c, "his monthly income", 1690, 582, "r", 29, SOFT, f, 0.5)
    u = io(P(t, part, part + 2.6)) * N
    if u > 0:
        up = [(X(i), Y(C["fund"][i])) for i in range(int(u) + 1)]
        q = int(u)
        if q < N:
            up.append((X(u), Y(lerp(C["fund"][q], C["fund"][q + 1], u - q))))
        area(c, up, [(px, low) for px, _ in up], PURPLE, a * 0.92)
        poly(c, up, WHITE, a, 5)
        circ(c, *up[-1], 10, WHITE, a)
        tip = (up[-1][0] + 14, up[-1][1])
        pipe(c, [(x - 8, yp), (1052, yp), (1052, tip[1]), tip], t, PURPLE, a * cut, 7, 0.45, 9)
    f = a * ap(t, first + 0.9)
    txt(c, won(sum(C["stays"])), X(116), Y(96.9e6), "b", 48, INK, f, 1)
    txt(c, "stays in over ten years", X(116), Y(96.9e6) + 42, "r", 30, INK, f, 1)
    note = "The scale starts at ₩94.4 million. What stays in adds up to exactly what was taken at the start."
    txt(c, note, 96, 968, "r", 25, MUTED, a * ap(t, first + 0.6))


def s_rate(c, t, a, t0):
    T = lambda w, d=0: at("rate", w, d)
    head(c, t, a, t0, "His income", "When the rate falls")
    less, more, half, real, fell, guar, prot, nots = (
        T(w, -0.1)
        for w in (
            "The fund earns",
            "and more",
            "cut in half",
            "It has happened",
            "fell by",
            "There was",
            "But it",
            "not the income",
        )
    )
    # a month's interest at two rates
    Z, k, w = 838, 500 / C["interest"][0], 230
    f = a * ap(t, t0 + 0.2)
    line(c, 96, Z, 760, Z, MUTED, f, 3)
    x1, x2 = 110, 500
    hi, hs = C["interest"][0] * k, C["stays"][0] * k
    rect(c, x1, Z - hi, w, hi - hs - 3, TEAL, f, 8)
    rect(c, x1, Z - hs, w, hs, PURPLE, f, 8)
    txt(c, won(C["income"][0]), x1 + w / 2, Z - hs - 200, "b", 46, INK, f, 0.5)
    txt(c, "his income", x1 + w / 2, Z - hs - 160, "r", 29, INK, f, 0.5)
    txt(c, won(C["stays"][0]), x1 + w / 2, Z - hs / 2 + 2, "b", 38, INK, f, 0.5)
    txt(c, "stays in", x1 + w / 2, Z - hs / 2 + 34, "r", 27, INK, f, 0.5)
    txt(c, pct(B["rate"]), x1 + w / 2, Z + 56, "b", 46, LIME, f, 0.5)
    # the second column starts as a copy, and is hit from above and from below
    d1, d2 = io(P(t, less, less + 1.1)), io(P(t, more, more + 0.9))
    top = lerp(hi, LOW["interest"][0] * k, d1)
    bot = lerp(hs, LOW["stays"][0] * k, d2)
    g = a * ap(t, T("And if", 0.5))
    dashed(c, x2, Z - hi, w, hi, MUTED, g * P(d1, 0, 0.3), 8)
    rect(c, x2, Z - top, w, top - bot - 3, TEAL, g, 8)
    rect(c, x2, Z - bot, w, bot, PURPLE, g, 8)
    txt(c, pct(lerp(B["rate"], LOW["rate"], d1)), x2 + w / 2, Z + 56, "b", 46, mix(LIME, RED, d1), g, 0.5)
    txt(c, "a year", (x1 + w + x2) / 2, Z + 56, "r", 28, MUTED, f, 0.5)
    yc = Z - (top + bot) / 2
    f = a * ap(t, half)
    txt(c, won(LOW["income"][0]), x2 + w / 2, yc + 4, "b", 46, INK, f, 0.5)
    txt(c, "his income", x2 + w / 2, yc + 44, "r", 29, INK, f, 0.5)
    f = a * ap(t, more + 0.6)
    txt(c, won(LOW["stays"][0]), x2 + w / 2, Z - bot / 2 + 2, "b", 38, INK, f, 0.5)
    txt(c, "stays in", x2 + w / 2, Z - bot / 2 + 34, "r", 27, INK, f, 0.5)
    for s, y, l1, l2, n in (
        (less, Z - hi + 76, "the fund", "earns less", "1"),
        (more, Z - 76, "more of it", "stays in", "2"),
    ):
        f = a * ap(t, s)
        circ(c, x2 + w + 44, y, 23, RED, f)
        txt(c, n, x2 + w + 44, y + 10, "b", 28, INK, f, 0.5)
        txt(c, l1, x2 + w + 80, y - 6, "s", 28, WHITE, f)
        txt(c, l2, x2 + w + 80, y + 28, "s", 28, WHITE, f)
    f = a * ap(t, half)
    arrow(c, x1 + w + 24, Z - hs - 176, x2 - 24, yc + 10, RED, f, 5, io(P(t, half, half + 0.5)))
    label(c, (x1 + w + x2) / 2, Z - hs - 214, "half", RED, f, 38, 0.5)
    txt(c, "Interest in the first month", 96, 250, "s", 32, WHITE, a * ap(t, t0 + 0.3))
    f = a * ap(t, T("And if", 0.5))
    txt(c, "1.5% is an added run, not part of krlib", 96, 968, "r", 25, MUTED, f)
    # a real contract
    line(c, 1000, 236, 1000, 960, LINE, a * ap(t, real), 2)
    f = a * ap(t, real)
    txt(c, "One customer’s monthly income", 1060, 250, "s", 32, WHITE, f)
    txt(c, "₩1 billion, paid once in September 2012", 1060, 290, "r", 27, SOFT, f)
    Z, k = 700, 300 / REAL["income"][0]
    line(c, 1050, Z, 1824, Z, MUTED, f, 2)
    for i, v in enumerate(REAL["income"]):
        s = T("from 2012", 0.1) + i * 0.34
        e = out(P(t, s, s + 0.45))
        x = 1060 + i * 128
        last = i == len(REAL["income"]) - 1
        rect(c, x, Z - v * k * e, 112, v * k * e, TEAL, a, 6)
        txt(c, f"{v / 100:.2f}", x + 56, Z - v * k - 14, "b", 34, WHITE, a * ap(t, s + 0.2), 0.5)
        txt(c, str(REAL["year0"] + i), x + 56, Z + 36, "r", 25, MUTED, f, 0.5)
    txt(c, "million won a month, from October of each year", 1824, Z + 74, "r", 25, MUTED, f, 1)
    f = a * ap(t, fell)
    txt(c, "−55%", 1824, 420, "b", 92, RED, f, 1)
    # the guarantee protects the fund only
    f = a * ap(t, guar)
    card(c, 1060, 804, 764, 156, mix(LINE, LIME, ap(t, guar)), f, 18)
    shield(c, 1124, 880, 40, LIME, f)
    txt(c, "Guaranteed minimum rate: 2.5% a year", 1192, 860, "s", 31, WHITE, f)
    g = a * ap(t, prot)
    check(c, 1206, 910, 12, LIME, g, P(t, prot, prot + 0.35), 5)
    txt(c, "on the fund", 1234, 920, "r", 30, WHITE, g)
    g = a * ap(t, nots)
    cross(c, 1462, 910, 12, RED, g, 5, P(t, nots, nots + 0.35))
    txt(c, "on the income", 1488, 920, "r", 30, WHITE, g)


def s_dispute(c, t, a, t0):
    T = lambda w, d=0: at("dispute", w, d)
    head(c, t, a, t0, "The dispute", "What the contract did not say")
    no, com, side, ref, wnt, sup, told, pay, later, tod = (
        T(w, -0.1)
        for w in (
            "did not",
            "In 2017",
            "the insurer should",
            "Others refused",
            "and it went",
            "In 2025",
            "customers should",
            "but the insurers",
            "A year later",
            "Today",
        )
    )
    # the contract: one sentence, and what was missing from it
    x, y, w, h = 96, 232, 720, 732
    f = a * ap(t, t0 + 0.2)
    paper, pen = (232, 237, 243), (30, 41, 59)
    rect(c, x, y, w, h, paper, f, 10)
    txt(c, "The contract", x + 48, y + 76, "b", 42, pen, f)
    txt(c, "its words on the income, translated", x + 48, y + 116, "r", 26, DIM, f)
    grey = (190, 200, 212)
    for i, v in enumerate((1, 0.93, 0.97, 0.55)):
        rect(c, x + 48, y + 156 + i * 30, (w - 96) * v, 12, grey, f, 6)
    txt(c, "“… a monthly annuity,", x + 48, y + 344, "s", 40, pen, f)
    txt(c, "calculated on the fund", x + 48, y + 396, "s", 40, pen, f)
    new = ap(t, tod)
    end = x + 48 + tw("calculated on the fund", "s", 40)
    txt(c, ".”", end, y + 396, "s", 40, pen, f * (1 - new))
    txt(c, ",", end, y + 396, "s", 40, pen, f * new)
    g = a * ap(t, no) * (1 - new)
    dashed(c, x + 40, y + 424, w - 80, 128, RED, g, 10, 3.5)
    txt(c, "nothing about the part", x + w / 2, y + 480, "s", 34, (200, 50, 50), g, 0.5)
    txt(c, "that stays in", x + w / 2, y + 524, "s", 34, (200, 50, 50), g, 0.5)
    g = a * new
    rect(c, x + 32, y + 420, (w - 64) * out(P(t, tod, tod + 0.6)), 132, PURPLE, a * 0.5 * (t > tod), 10)
    txt(c, "excluding the money set aside", x + 48, y + 474, "s", 40, pen, g)
    txt(c, "to pay the maturity benefit.”", x + 48, y + 526, "s", 40, pen, g)
    txt(c, "added to the contract in 2018", x + 48, y + 592, "r", 28, (110, 70, 190), g)
    for i, v in enumerate((0.96, 1, 0.9)):
        rect(c, x + 48, y + 630 + i * 30, (w - 96) * v, 12, grey, f, 6)
    # the story, year by year
    X0, x1 = 900, 1824
    rows = (
        (
            com,
            "2017",
            "The supervisor’s dispute committee",
            ((side, "the insurer should pay the interest in full", TEAL),),
            TEAL,
        ),
        (ref, "2018", "Other insurers refuse", ((wnt, "and it goes to court", SOFT),), RED),
        (
            sup,
            "2025",
            "The Supreme Court",
            ((told, "customers should have been told", TEAL), (pay, "but insurers need not pay the difference", RED)),
            WHITE,
        ),
        (later, "2026", "17 insurers", ((later + 1.2, "agree to pay some compensation anyway", AMBER),), AMBER),
    )
    ys, hs_ = (232, 406, 580, 790), (156, 156, 192, 156)
    mid = [yy + hh / 2 for yy, hh in zip(ys, hs_)]
    down = month_at(
        t,
        [
            (com, mid[0]),
            *((k, m) for s0, m0, m in zip((ref, sup, later), mid, mid[1:]) for k, m in ((s0 - 0.3, m0), (s0 + 0.3, m))),
        ],
    )
    line(c, X0 + 52, mid[0], X0 + 52, down, DIM, a * ap(t, com), 4)
    for j, ((s0, yr, l, subs, col), yy, hh) in enumerate(zip(rows, ys, hs_)):
        f = a * ap(t, s0)
        u = 16 * (1 - ap(t, s0))
        cx, cy = X0 + 52, yy + hh / 2
        card(c, 1030, yy + u, x1 - 1030, hh, mix(LINE, col, 0.7), f, 16)
        circ(c, cx, cy, 50, INK, f)
        circ(c, cx, cy, 50, col, f, 3)
        if j == 0:
            scales(c, cx, cy - 16, 26, col, f)
        elif j == 1:
            cross(c, cx, cy, 19, col, f, 8, P(t, s0 + 0.1, s0 + 0.5))
        elif j == 2:
            court(c, cx, cy + 1, 27, col, f)
        else:
            coin(c, cx, cy, 30, col, f)
        txt(c, yr, 1062, yy + 62 + u, "b", 44, mix(WHITE, col, 0.4), f)
        txt(c, l, 1190, yy + 60 + u, "s", 34, WHITE, f)
        for i, (s1, sub, cl) in enumerate(subs):
            g = a * ap(t, s1)
            txt(c, sub, 1190, yy + 110 + i * 44 + u, "r", 31, cl, g)


CSVS = (
    ("model_point_table.csv", "10 example contracts"),
    ("charge_table.csv", "what is taken at the start"),
    ("crediting_table.csv", "declared and minimum rates"),
    ("mort_table.csv", "death rates, by age and sex"),
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Immediate_KR_S")
    sp, da, pj, mo, ev, six, wi, wo = (
        T(w, -0.1)
        for w in (
            "two spaces",
            "Data reads",
            "Projection takes",
            "month by",
            "Even the",
            "contracts six",
            "with the deduction",
            "and without",
        )
    )
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("Immediate_KR_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, (n, l) in enumerate(CSVS):
        h = P(t, da + 0.25 + i * 0.12, da + 0.6 + i * 0.12)
        f = a * ap(t, t0 + 0.6 + i * 0.1) * lerp(0.5, 1, h)
        y = 232 + i * 182
        card(c, 96, y, 440, 130, mix(LINE, AMBER, h * 0.6), f, 14, INK)
        txt(c, n, 124, y + 57, "M", 26, WHITE, f)
        txt(c, l, 124, y + 98, "r", 26, SOFT, f)
        g = f * P(t, da + 0.25, da + 0.6)
        pipe(c, [(536, y + 65), (600, y + 65), (600, 570), (672, 570)], t + i * 0.4, AMBER, g, 3, 0.55, 6)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.5, 1, P(t, sp, sp + 0.4))
    card(c, 672, 470, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 807, 554, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 807, 608, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.5, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(942, 570), (1040, 570)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1040, 470, 300, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1190, 554, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1190, 608, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l1, l2, col) in enumerate(
        (
            (1, "For life", "paid for ten years at least", TEAL),
            (6, "The inheritance type", "with the deduction", PURPLE),
            (7, "The inheritance type", "without the deduction", RED),
            (9, "For a fixed term", "here, ten years", TEAL),
        )
    ):
        pair = k in (6, 7)
        hot = ap(t, six) if pair else 0
        f = a * ap(t, pj + 0.6 + i * 0.25) * (1 if pair else lerp(1, 0.35, ap(t, ev)))
        y = 232 + i * 182
        edge = mix(TEAL, col, hot)
        pipe(c, [(1340, 570), (1388, 570), (1388, y + 80), (1436, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1436, y, 388, 160, edge, f, 16, mix(PANEL, edge, 0.2 * hot))
        txt(c, f"Projection[{k}]", 1462, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1462, y + 76, "s", 26, WHITE, f)
        g = f * (1 if not pair else ap(t, wi if k == 6 else wo))
        txt(c, l2, 1462, y + 106, "s" if pair else "r", 24, col if pair else SOFT, g)
        n = 24
        u = P(t, mo - 0.2, mo + 1.5) * n
        for j in range(n):
            rect(c, 1462 + j * 14.2, y + 122, 10, 20, mix(LINE, edge, clamp(u - j)), f, 3)


Q = M["t"]  # the month shown step by step
FUND, GETS, STAYS, INC = (C[k][Q] for k in ("fund", "interest", "stays", "income"))
NEXT = C["fund"][Q + 1]
TOFAM = NEXT + B["db"] * PRICE
STEP = (
    # the cell, what it is, its value, its colour, and the words that switch it on
    (f"av_pp({Q})", "the fund at the start of the month", f"{FUND:,.2f}", AMBER, "The fund earns"),
    (
        f"crediting_rate_mth({Q})",
        f"2.5% a year, for one month: {GETS:,.2f} of interest",
        pct(M["rate"], 4),
        LIME,
        "its interest",
    ),
    (f"retention_pp({Q})", "the part of the interest that stays in", f"{STAYS:,.2f}", PURPLE, "part of it"),
    (f"annuity_pp({Q})", "the rest of the interest: his income", f"{INC:,.2f}", TEAL, "and the rest"),
    (f"payment_factor({Q})", "the chance that the contract is still running", pct(M["pf"], 3), WHITE, "eighty-nine"),
    (f"annuity_payments({Q})", f"{INC:,.2f} × {pct(M['pf'], 3)}", f"{M['ann']:,.2f}", TEAL, "and pays it"),
    (f'claims({Q}, "DEATH")', f"{pct(M['die'], 5)} × {TOFAM:,.2f}", f"{M['death']:,.2f}", BLUE, "and their families"),
    (f'claims({Q}, "LAPSE")', f"{pct(M['leave'], 5)} × {NEXT:,.2f}", f"{M['lapse']:,.2f}", PINK, "and take out"),
    (f"net_cf({Q})", "all that the insurer pays out, with its expenses", f"−{-M['net']:,.2f}", WHITE, "and adds"),
)


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    one = T("Take one")
    txt(c, f"Projection[6], t = {Q}", 1824, 96, "m", 27, MUTED, a * ap(t, one), 1)
    on = [T(s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _) in enumerate(STEP):
        s0 = T("the same", -0.1) + i * 0.1
        w = P(t, s0, s0 + 0.12) * (1 - P(t, s0 + 0.3, s0 + 0.8))  # a glance down the list first
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < len(STEP) - 1 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.05) * lerp(0.4, 1, max(h, w))
        y = 226 + i * 83
        card(c, 96, y, 1060, 73, mix(LINE, col, max(h, w)), f, 12, mix(PANEL, col, 0.2 * max(act, w)))
        circ(c, 138, y + 36.5, 19, col, f * lerp(0.25, 1, max(h, w)))
        txt(c, str(i + 1), 138, y + 45, "s", 24, INK if max(h, w) > 0.5 else WHITE, f, 0.5)
        txt(c, n, 176, y + 33, "M", 25, WHITE, f)
        txt(c, l, 176, y + 61, "r", 23, SOFT, f)
        txt(c, v, 1130, y + 49, "b", 37, col, f * h, 1)
    # what can happen in the month, each with its chance and its amount
    x, w = 1216, 608
    f = a * ap(t, one)
    txt(c, f"Year {Q // 12 + 1}", x, 276, "b", 46, WHITE, f)
    txt(c, f"he is {M['age']:.0f}", x, 318, "r", 29, SOFT, f)
    person(c, x + 578, 322, 96, TEAL, f)
    mul = T("multiplies each", -0.1)
    rows = (
        ("The contract is running", "his income", M["pf"], 3, INC, TEAL, T("With a chance", -0.1), on[5]),
        ("He dies this month", "to his family", M["die"], 5, TOFAM, BLUE, T("A few people", -0.1), on[6]),
        ("He cancels this month", "with no charge", M["leave"], 5, NEXT, PINK, T("A few cancel", -0.1), on[7]),
    )
    for j, (n, l, ch, dp, v, col, s1, s2) in enumerate(rows):
        y = 346 + j * 148
        f = a * ap(t, t0 + 0.5 + j * 0.1) * lerp(0.35, 1, ap(t, s1))
        card(c, x, y, w, 134, mix(LINE, col, ap(t, s1)), f, 16)
        ix = x + 52
        person(c, ix, y + 116, 98, col if j != 1 else TEAL, f, j == 1)
        if j == 1:
            cross(c, ix, y + 66, 24, RED, f, 6, P(t, s1 + 0.3, s1 + 0.8))
        elif j == 2:
            arrow(c, ix + 26, y + 62, ix + 50, y + 62, PINK, f, 4, P(t, s1 + 0.3, s1 + 0.7))
        txt(c, n, x + 120, y + 38, "s", 30, WHITE, f)
        p = P(t, mul + j * 0.28, mul + 0.35 + j * 0.28)
        cs = pct(ch, dp)
        txt(c, cs, x + 120, y + 78, "b", 29, WHITE, a * ap(t, s1 + 0.1))
        txt(c, "×", x + 131 + tw(cs, "b", 29), y + 78, "r", 29, SOFT, a * p)
        txt(c, won(v, 2), x + 160 + tw(cs, "b", 29), y + 78, "b", 29, col, a * ap(t, s2))
        txt(c, l, x + 120, y + 114, "r", 25, SOFT, a * ap(t, s2))
        txt(c, won(ch * v, 2), x + w - 24, y + 117, "b", 38, col, a * p, 1)
    f = a * ap(t, on[8])
    txt(c, "+ expenses, 0.8%", x + 24, 830, "r", 27, SOFT, f)
    txt(c, won(M["exp"], 2), x + w - 24, 830, "b", 32, RED, f, 1)
    line(c, x, 854, x + w, 854, MUTED, f, 2)
    txt(c, "Paid out,", x, 898, "s", 30, WHITE, f)
    txt(c, "on average", x, 936, "s", 30, WHITE, f)
    txt(c, won(-M["net"], 2), x + w - 24, 926, "b", 56, WHITE, f, 1)


def page(c, x, y, h, col, a, gone=0.0):
    """a small contract, (x, y) = its top left corner, h = its height; `gone` leaves only an outline"""
    w = h * 0.74
    rect(c, x, y, w, h, (232, 237, 243), a * (1 - gone), 6)
    for i, v in enumerate((0.5, 0.72, 0.66, 0.72)):
        rect(c, x + w * 0.14, y + h * (0.16 + i * 0.13), w * v, h * 0.045, (160, 172, 188), a * (1 - gone), 2)
    rect(c, x, y, w, h, col, a * gone, 6, 3)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    go, end = T("for a hundred", 0.3), T("at exactly")
    by, five, oth = (T(w, -0.1) for w in ("By then", "one contract", "The others"))
    RH, Y = 78, 308
    s = month_at(t, [(go, 0), (end, N - 8)])
    last = min(N - 1, int(s) + int(clamp((t - t0 - 0.3) / 0.2 + 1, 0, 7)))
    cols = (
        ("t", 168, "m", WHITE),
        ("age", 246, "m", SOFT),
        ("fund", 446, "m", AMBER),
        ("interest", 588, "m", LIME),
        ("stays in", 728, "m", PURPLE),
        ("income", 870, "m", TEAL),
        ("running", 1012, "m", WHITE),
        ("paid out", 1218, "M", WHITE),
    )
    card(c, 96, 226, 1146, 710, LINE, q, 18)
    for n, x, _, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1226, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1146, 630))
    for i in range(int(s), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * ap(t, t0 + 0.3 + min(i, 7) * 0.2)
        rect(
            c,
            104,
            y - 50,
            1130,
            RH,
            (28, 44, 70) if i < N - 1 else mix(PANEL, AMBER, 0.3),
            vis * (0.55 if i % 2 else 0.1) if i < N - 1 else vis,
            8,
        )
        row = (
            f"{i}",
            f"{AGE + i // 12}",
            f"{C['fund'][i]:,.0f}",
            f"{C['interest'][i]:,.0f}",
            f"{C['stays'][i]:,.0f}",
            f"{C['income'][i]:,.0f}",
            pct(C["run"][i], 2),
            f"{C['out'][i]:,.0f}",
        )
        for (_, x, k, col), v in zip(cols, row):
            txt(c, v, x, y + 4, k, 25, col, vis, 1)
    c.restore()
    e = a * ap(t, t0 + 0.3)
    txt(c, f"{last + 1}", 1824, 300, "b", 100, WHITE, e, 1)
    txt(c, "months calculated", 1824, 344, "r", 28, MUTED, e, 1)
    # the fund, month by month
    x0, x1, yt, yb = 1330, 1824, 458, 660
    X = lambda m: x0 + m / N * (x1 - x0)
    F_ = lambda v: yb - (v - 94.4e6) / 5.6e6 * (yb - yt)
    line(c, x0, yb, x1, yb, MUTED, e, 2)
    line(c, x0, F_(1e8), x1, F_(1e8), AMBER, e, 3, [10, 10])
    done = ap(t, end)
    m = lerp(last, N, done if last == N - 1 else 0)
    up = [(X(i), F_(C["fund"][i])) for i in range(int(m) + 1)]
    low = F_(C["fund"][0])
    rect(c, x0, low, X(m) - x0, yb - low, AMBER, e)
    area(c, up, [(px, low) for px, _ in up], PURPLE, e)
    poly(c, up, WHITE, e, 4)
    circ(c, *up[-1], 8, WHITE, e)
    txt(c, "The fund", x0, 440, "s", 28, WHITE, e)
    txt(c, won(C["fund"][int(m)]), x1, 438, "b", 46, AMBER, e, 1)
    # one in five has ended early
    f = a * ap(t, by)
    txt(c, "Out of five contracts, after ten years", x0, 736, "s", 28, WHITE, f)
    out_ = ap(t, five)
    for i in range(5):
        x = x0 + i * 102
        gone = out_ if i == 4 else 0
        page(c, x, 760, 116, PINK, f, gone)
        if i < 4:
            coin(c, x + 64, 856, 27, AMBER, a * ap(t, oth + i * 0.12))
    g = a * out_
    txt(c, f"{C['left']:.0%} cancelled, and {C['died']:.0%} died", x1, 916, "r", 27, SOFT, g, 1)
    txt(c, "Projection[6]: one row for every month, in won", 96, 972, "r", 25, MUTED, q)


CHART = (("9", "Fixed term", SOFT), ("6", "Inheritance type", AMBER), ("1", "For life", TEAL))


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "Three ways to pay it back")
    fix, dn, inh, once, lif, there, goes, most = (
        T(w, -0.1)
        for w in (
            "The fixed",
            "and is done",
            "The inheritance",
            "and then most",
            "The income",
            "to get there",
            "But it goes",
            "and pays the most",
        )
    )
    q = a * ap(t, t0 + 0.2)
    x0, x1, yt, yb, NY = 210, 1390, 250, 860, 40
    X = lambda y: x0 + y / NY * (x1 - x0)
    Y = lambda v: yb - v / 142e6 * (yb - yt)
    txt(c, "Paid to one customer so far, on average", x0, 238, "s", 28, WHITE, q)
    line(c, x0, yb, x1, yb, MUTED, q, 2)
    for v in (0, 50, 100):
        if v:
            line(
                c,
                x0,
                Y(v * 1e6),
                x1,
                Y(v * 1e6),
                LINE if v < 100 else WHITE,
                q,
                1.5 if v < 100 else 3,
                None if v < 100 else [11, 11],
            )
        txt(c, f"₩{v}m" if v else "0", x0 - 18, Y(v * 1e6) + 9, "r", 26, WHITE if v == 100 else MUTED, q, 1)
    for y in range(0, NY + 1, 10):
        txt(c, str(y), X(y), yb + 38, "r", 26, MUTED, q, 0.5)
        txt(c, f"age {AGE + y}", X(y), yb + 72, "r", 24, DIM, q, 0.5)
    txt(c, "years", x0 - 34, yb + 38, "r", 26, MUTED, q, 1)
    txt(c, "his payment", x1, Y(1e8) + 36, "r", 27, WHITE, q, 1)
    # how far each line has come, in months
    cross_y = LIFE["even_mean"]
    far = {
        "9": month_at(t, [(fix + 0.2, 0), (dn + 0.9, N)]),
        "6": month_at(t, [(inh + 0.2, 0), (once, N)]),
        "1": month_at(t, [(lif + 0.1, 0), (there, cross_y), (goes, cross_y), (most + 0.2, NY * 12)]),
    }
    jump = io(P(t, once + 0.05, once + 0.8))
    for key, name, col in CHART:
        u = far[key]
        if u <= 0:
            continue
        cum = D[key]["cum"]
        pts = [(X(i / 12), Y(cum[i])) for i in range(0, int(u) + 1)]
        if key == "6" and u >= N:  # everything but the payment at the end, and then that too
            before = cum[N] - D["6"]["mat"]
            pts = pts[:-1] + [(X(10), Y(before)), (X(10), Y(lerp(before, cum[N], jump)))]
        poly(c, pts, INK, a * 0.5, 13)
        poly(c, pts, col, a, 7)
        circ(c, *pts[-1], 11, col, a)
        if key != "1":
            g = a * ap(t, most + 0.2) * 0.55
            line(c, X(10) + 14, Y(cum[-1]), x1, Y(cum[-1]), col, g, 2.5, [3, 9])
    # labels beside the lines
    f = a * ap(t, fix + 0.4) * (1 - P(t, lif, lif + 0.4) * 0.55)
    txt(c, "fixed term", X(5) - 26, Y(66e6), "s", 30, SOFT, f, 1)
    f = a * ap(t, inh + 0.4)
    txt(c, "inheritance type", X(10) + 22, Y(20e6), "s", 30, AMBER, f)
    f = a * ap(t, once + 0.5)
    brace(c, X(10) + 34, Y(C["cum"][N]) + 4, Y(C["cum"][N] - C["mat"]), AMBER, f * (1 - ap(t, lif)), 3)
    txt(c, "at once", X(10) + 52, Y(70e6), "s", 34, AMBER, f * (1 - ap(t, lif)))
    u = far["1"]
    if u > 0:
        i = min(int(u), NY * 12 - 1)
        px, py = X(u / 12), Y(lerp(LIFE["cum"][i], LIFE["cum"][i + 1], u - int(u)))
        f = a * ap(t, lif + 0.1)
        person(c, px, py - 14, 78, WHITE, f)
        txt(c, str(AGE + int(u / 12 + 0.001)), px, py - 104, "b", 34, WHITE, f, 0.5)
    f = a * ap(t, there)
    xc = X(cross_y / 12)
    line(c, xc, Y(1e8) + 16, xc, yb, TEAL, f, 3, [6, 9])
    label(c, xc, Y(52e6), "22 years", TEAL, f, 36)
    for key, name, col in CHART:
        v = D[key]["cum"][-1]
        s = {"9": dn, "6": once + 0.8, "1": most + 0.3}[key]
        y = Y(v) + {"9": 16, "6": 2, "1": 10}[key]
        g = a * ap(t, max(s, most if key != "1" else s))
        txt(c, name, x1 + 26, y, "s", 30, col, g)
        txt(c, f"₩{v / 1e6:.0f}m", 1824, y, "b", 42, col, g, 1)
    note = "Expected payments in Projection[9], [6] and [1], added up, without expenses and not discounted. The income for life goes on to age 110."
    txt(c, note, 96, 978, "r", 24, MUTED, q)


def s_switch(c, t, a, t0):
    T = lambda w, d=0: at("switch", w, d)
    head(c, t, a, t0, "The results", "With and without the deduction")
    flip, up_, never, still, owes, miss, comes = (
        T(w, -0.1)
        for w in ("Flip", "goes up", "But the fund", "it still holds", "and the insurer", "The missing", "has to come")
    )
    # the switch
    p = io(P(t, flip + 0.15, flip + 0.65))
    f = a * ap(t, t0 + 0.2)
    card(c, 96, 226, 700, 190, mix(PURPLE, RED, p), f, 18)
    txt(c, "retention_basis", 132, 282, "M", 30, WHITE, f)
    txt(c, "Projection[6]" if p < 0.5 else "Projection[7]", 764, 282, "m", 27, MUTED, f, 1)
    rect(c, 132, 318, 124, 64, mix(mix(PANEL, PURPLE, 0.45), mix(PANEL, RED, 0.45), p), f, 32)
    rect(c, 132, 318, 124, 64, mix(PURPLE, RED, p), f, 32, 3)
    circ(c, lerp(164, 224, p), 350, 24, WHITE, f)
    for g, n, l, col in (
        (1 - p, "as_designed", "with the deduction", PURPLE),
        (p, "as_ordered", "without the deduction", RED),
    ):
        g = P(g, 0.5, 1)
        txt(c, n, 288, 348, "M", 30, col, f * g)
        txt(c, l, 288, 386, "r", 28, SOFT, f * g)
    # his income, before and after
    Z, k, w = 896, 340 / ORD["income"][0], 260
    line(c, 96, Z, 796, Z, MUTED, f, 3)
    h1, h2 = C["income"][0] * k, lerp(C["income"][0], ORD["income"][0], io(P(t, up_, up_ + 0.8))) * k
    txt(c, "His income each month", 96, 490, "s", 30, WHITE, f)
    rect(c, 140, Z - h1, w, h1, TEAL, f * lerp(1, 0.55, p), 8)
    txt(c, won(C["income"][0]), 140 + w / 2, Z - 120, "b", 48, INK, f, 0.5)
    txt(c, "with", 140 + w / 2, Z + 42, "r", 30, PURPLE, f, 0.5)
    g = a * ap(t, T("runs without", -0.1))
    rect(c, 490, Z - h2, w, h2, TEAL, g, 8)
    txt(
        c,
        won(lerp(C["income"][0], ORD["income"][0], io(P(t, up_, up_ + 0.8)))),
        490 + w / 2,
        Z - 120,
        "b",
        48,
        INK,
        g,
        0.5,
    )
    txt(c, "without", 490 + w / 2, Z + 42, "r", 30, RED, g, 0.5)
    label(c, 490 + w / 2, Z - h2 - 30, "+23%", TEAL, a * ap(t, T("twenty-three", -0.1)), 44)
    # the two funds
    xl, xr, yt, yb, v0, v1 = 900, 1420, 262, 896, 94.4e6, 100.6e6
    X = lambda m: xl + m / N * (xr - xl)
    Y = lambda v: yb - (v - v0) / (v1 - v0) * (yb - yt)
    low = Y(C["fund"][0])
    line(c, xl, yb, xr + 10, yb, MUTED, f, 2)
    pts = [(X(i), Y(v)) for i, v in enumerate(C["fund"])]
    g = f * lerp(1, 0.3, ap(t, never))
    area(c, pts, [(px, low) for px, _ in pts], PURPLE, g * 0.9)
    poly(c, pts, WHITE, g, 4)
    rect(c, xl, low, xr - xl, yb - low, AMBER, f, 2)
    line(c, xl, Y(1e8), xr, Y(1e8), AMBER, f, 4, [12, 12])
    txt(c, "The fund", xl, 262, "s", 30, WHITE, f)
    for y in range(0, 11, 2):
        txt(c, str(y), X(12 * y), yb + 42, "r", 26, MUTED, f, 0.5)
    txt(c, "years", xl - 30, yb + 42, "r", 26, MUTED, f, 1)
    flat = io(P(t, never + 0.2, never + 1.6))
    line(c, xl, low, lerp(xl, xr, flat), low, WHITE, a * (flat > 0), 7)
    txt(c, "without the deduction", xl + 20, low - 22, "s", 28, WHITE, a * ap(t, never + 0.9))
    f2 = a * ap(t, owes)
    txt(c, won(1e8), 1824, Y(1e8) + 14, "b", 48, AMBER, f2, 1)
    txt(c, "owed to him after ten years", 1824, Y(1e8) + 54, "r", 27, SOFT, f2, 1)
    f2 = a * ap(t, still)
    txt(c, won(ORD["fund"][-1]), 1824, low + 14, "b", 48, AMBER, f2, 1)
    txt(c, "in the fund", 1824, low + 54, "r", 27, SOFT, f2, 1)
    e = out(P(t, miss, miss + 0.6))
    hh = (low - Y(1e8)) * e
    hatch(c, xr - 66, low - hh, 66, hh, RED, a)
    rect(c, xr - 66, low - hh, 66, hh, RED, a, 4, 4)
    f2 = a * ap(t, miss + 0.2)
    txt(c, won(PRICE - ORD["fund"][-1]), 1824, (low + Y(1e8)) / 2 + 20, "b", 54, RED, f2, 1)
    txt(c, "missing", 1824, (low + Y(1e8)) / 2 + 60, "r", 30, SOFT, f2, 1)
    txt(c, "paid by the insurer itself", 1824, (low + Y(1e8)) / 2 + 100, "s", 28, RED, a * ap(t, comes), 1)
    txt(c, "The picture of the fund starts at ₩94.4 million.", 1824, 978, "r", 24, MUTED, f, 1)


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
            ("Immediate_KR_S", "the model", "the model"),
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
    txt(c, "krlib/products/immediate_annuity", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "dispute"), ("The model", "model", "repeat"), ("The results", "cash", "switch")],
)
