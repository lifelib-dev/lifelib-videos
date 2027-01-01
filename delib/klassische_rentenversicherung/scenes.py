"""Classic Deferred Annuity explainer: the product, and the RV_DE_S model of delib."""

import numpy as np
import skia

from videokit import *

film = Film(__file__)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber what he pays in, lime the guaranteed savings and their interest, purple the
# surplus, teal the pension, and pale teal the lump sum that can replace it. Pink is for cancellations and what they
# pay, blue for death and what the family gets, red for charges and expenses, and white for the contracts in force.
D = film.data
S = D["1"]  # the contract of the video, one value per month or per year
C, M = D["67"], D["made"]  # the day he turns 67, and where his savings come from
T0, N, PREM, AGE0, NP = S["T"], S["n"], S["prem"], S["age0"], int(S["term"])  # the pension starts in month 204
V, A = [0.0] + S["V"], [0.0] + S["A"]  # the two accounts after 0, 1, ... 17 years
PENSION, PAID = C["pension"], M["paid"]
PALE = (176, 234, 226)
eur = lambda v, d=0: f"{'−' if v < 0 else ''}€{abs(v):,.{d}f}"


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


def hill(c, X, Y, k, years, a, part=1.0):
    """his savings up to `years`: guaranteed in lime, with the surplus in purple on top. X(year), Y = ground"""
    if years < 0.1 or a < 0.004:
        return
    ys = [i for i in range(int(years) + 1)] + ([years] if years % 1 > 1e-6 else [])
    val = lambda L, y: lerp(L[int(y)], L[min(NP, int(y) + 1)], y % 1)
    low = [(X(y), Y - val(V, y) * k) for y in ys]
    top = [(X(y), Y - (val(V, y) + val(A, y)) * k) for y in ys]
    area(c, low, [(x, Y) for x, _ in low], LIME, a * 0.3 * part)
    area(c, top, low, PURPLE, a * 0.55 * part)
    poly(c, low, LIME, a * part, 4)
    poly(c, top, PURPLE, a * part, 4)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "Germany", 104, 204 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Classic", "Deferred", "Annuity")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 95, 352 + i * 156 + 30 * (1 - v), "b", 156, WHITE, a * v)
    v = ap(t, 0.9, 0.8)
    txt(c, "Klassische Rentenversicherung", 103, 752 + 20 * (1 - v), "s", 46, SOFT, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 832 + 20 * (1 - v), "r", 44, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "delib · RV_DE_S", 104, 898 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # seventeen premiums, the savings that they build, and a pension that goes on: one bar a year
    Y, k, pw = 790, 96 / PREM, 17.2
    X = lambda i: 1030 + i * pw
    s0, s1 = T("turns years"), T("into a pension")
    grow = NP * io(P(t, s0 - 0.1, s1 + 0.3))
    top = Y - (V[-1] + A[-1]) * 500 / 58_789
    hill(c, X, Y, 500 / 58_789, grow, a, 1 - 0.4 * P(t, s1 + 0.6, s1 + 2.2))
    for i in range(NP):
        h = PREM * k * out(clamp(grow - i))
        rect(c, X(i) + 2, Y - h, pw - 4, h, AMBER, a, 3)
    line(c, 1012, Y, 1850, Y, MUTED, a * ap(t, 0.5), 3)
    for j in range(30):
        x = X(NP + j) + 2
        land = s1 + 0.6 + j * 0.05
        h = 12 * PENSION * k * out(P(t, land, land + 0.5))
        rect(c, x, Y - h, pw - 4, h, TEAL, a * (1 - 0.95 * io(P(j, 12, 31))), 3)
        if j % 2 == 0:
            fly(c, (X(NP), top), ((X(NP) + x) / 2 + 40, 230), (x + 6, Y - h), P(t, land - 0.85, land), 7, TEAL, a)
    txt(c, "Pay in, year after year", X(0), Y + 54, "s", 34, AMBER, a * ap(t, s0 + 0.2))
    txt(c, "A pension for life", X(47), Y + 54, "s", 34, TEAL, a * ap(t, s1 + 0.5), 1)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Seventeen years in, then a pension for life")
    q = a * ap(t, t0 + 0.2)
    Y, k, pw, LAST = 880, 150 / PREM, 36.6, 45
    X = lambda i: 150 + i * pw
    gets, lives, two = T("Then he gets"), T("for as long"), T("Two things", -0.1)
    g = month_at(t, [(T("Every year"), 0), (T("he pays", 0.6), NP - 1), (gets, NP), (lives, NP), (two, 40)])
    line(c, 130, Y, 1824, Y, MUTED, q, 2)
    for i in range(0, LAST + 1, 5):
        txt(c, str(AGE0 + i), X(i) + 14, Y + 38, "r", 25, MUTED, q, 0.5)
    txt(c, "67", X(NP) + 14, Y + 38, "b", 27, TEAL, a * ap(t, gets), 0.5)
    txt(c, "age", 130, Y + 38, "r", 25, MUTED, q, 1)
    note = "one bar = one year. The savings behind them are drawn at a tenth of the scale."
    txt(c, note, X(0), Y + 84, "r", 25, MUTED, a * ap(t, T("Every year", 0.8)))
    started = P(t, T("Every year", -0.2), T("Every year", 0.3))
    lift = io(P(t, gets - 0.1, gets + 0.7))
    hill(c, X, Y, k / 10, min(NP, g + started * (g < NP)), a, 1 - 0.55 * P(t, lives, lives + 2.0) * (1 - ap(t, two)))
    for i in range(LAST + 1):
        v, col = (PREM, AMBER) if i < NP else (12 * PENSION, TEAL)
        e = started if i == 0 else lift if i == NP else out(clamp((g - i) * 1.6 + 1))
        if i > NP and t < lives:
            e = 0
        if i > 40:
            e = out(P(t, two + (i - 41) * 0.06, two + 0.4 + (i - 41) * 0.06))
        h = v * k * e
        rect(c, X(i), Y - h, 28, h, col, a * (1 - 0.9 * io(P(i, 32, 47))), 4)
    # he walks on the premiums, and the first payment of the pension carries him on
    f = a * ap(t, T("a man"))
    px = X(g) + 14
    walk = lerp(PREM * started, 12 * PENSION, lift) * k
    person(c, px, Y - walk - 4, 92, WHITE, f)
    txt(c, str(AGE0 + int(g + 0.02)), px, Y - walk - 108, "b", 34, WHITE, f, 0.5)
    f = a * ap(t, T("he pays"))
    txt(c, f"{eur(PREM)} a year", X(0), 300, "b", 60, AMBER, f)
    txt(c, "for seventeen years", X(0), 348, "r", 33, SOFT, f)
    f = a * ap(t, T("two hundred", 0.1))
    txt(c, f"{eur(PENSION)} a month", X(NP), 300, "b", 60, TEAL, f)
    txt(c, "for as long as he lives", X(NP), 348, "r", 33, SOFT, f)
    # the two promises of the day he signs
    for x, w, l1, l2, col, s in (
        (X(0), 540, "Interest on his savings", "at least 1% a year", LIME, T("interest on", -0.1)),
        (X(NP), 760, "A rate for turning them into a pension", "at least €28 a month for every €10,000", TEAL, T("and a minimum", -0.1)),
    ):
        f = a * ap(t, two if col == LIME else two + 0.15) * lerp(0.35, 1, P(t, s, s + 0.3))
        h = P(t, s, s + 0.3)
        card(c, x, 392, w, 118, mix(LINE, col, h), f, 16, mix(INK, col, 0.12 * h), 2.5)
        lock(c, x + 50, 458, 36, mix(MUTED, col, h), f)
        txt(c, l1, x + 92, 442, "s", 31, WHITE, f)
        txt(c, l2, x + 92, 484, "r", 30, col, a * ap(t, s + 0.2))
    f = a * ap(t, T("interest on"))
    yy = Y - lerp(V[11], V[12], 0.5) * k / 10
    line(c, X(11.5), 514, X(11.5), yy - 12, LIME, f, 2.5, [5, 8])
    circ(c, X(11.5), yy, 9, LIME, f)
    f = a * ap(t, T("and a minimum"))
    line(c, X(NP) - 5, 514, X(NP) - 5, Y, TEAL, f, 3, [6, 8])


# the highest rate that the law allowed for a new contract: from when, and the rate in %
LAW = ((1994.5, 4), (2000.5, 3.25), (2004, 2.75), (2007, 2.25), (2012, 1.75), (2015, 1.25), (2017, 0.9), (2022, 0.25), (2025, 1))
NOW = 2027


def s_rate(c, t, a, t0):
    T = lambda w, d=0: at("rate", w, d)
    head(c, t, a, t0, "The first guarantee", "Interest, fixed on the day he signs")
    f = a * ap(t, t0 + 0.2)
    law, four, one, sign, allof = (
        T(w, -0.1) for w in ("The law", "four percent", "one percent", "But once", "So the twenty")
    )
    X = lambda y: 168 + (y - 1994.5) * 24.4
    Y = lambda r: 890 - r * 130
    xr = 1740
    txt(c, "The most that a new contract can promise, % a year", 96, 258, "s", 31, WHITE, a * ap(t, law))
    for r in range(5):
        line(c, X(1994.5), Y(r), xr, Y(r), MUTED if r == 0 else LINE, f * (1 if r == 0 else 0.8), 2 if r == 0 else 1.5)
        txt(c, str(r), 148, Y(r) + 9, "r", 26, MUTED, f, 1)
    for y in range(1995, 2060, 5):
        txt(c, str(y), X(y), Y(0) + 36, "r", 24, MUTED if y < NOW else DIM, f, 0.5)
    # the staircase, from 1994 to today
    u = month_at(t, [(four - 0.3, 1994.5), (four + 0.9, 2000.5), (one - 0.2, 2024.9), (one + 0.5, NOW)])
    for (y0, r), (y1, _) in zip(LAW, LAW[1:] + ((NOW, 1),)):
        if u <= y0:
            continue
        x1 = X(min(u, y1))
        rect(c, X(y0), Y(r), x1 - X(y0), Y(0) - Y(r), LIME, a * 0.2)
        line(c, X(y0) + 2, Y(r), x1 - 2, Y(r), LIME, a, 6)
        g = a * P(u, y0, y0 + 1) * (1 - (y0 == 2025) * ap(t, allof))
        txt(c, f"{r:g}%", (X(y0) + X(y1)) / 2, Y(r) - 16, "b", 30 if r == 4 or y0 == 2025 else 25, WHITE, g, 0.5)
    g = a * ap(t, one)
    line(c, X(NOW), 300, X(NOW), Y(0), MUTED, g, 2, [4, 8])
    txt(c, "today", X(NOW), 288, "r", 26, SOFT, g, 0.5)
    # each contract keeps the rate of the day it was signed
    e = io(P(t, sign + 0.4, sign + 1.7))
    line(c, X(2026), Y(1), lerp(X(2026), xr, e), Y(1), LIME, a * P(t, sign, sign + 0.3), 7)
    circ(c, X(2026), Y(1), 12, WHITE, a * ap(t, sign))
    for j, (y, r, l) in enumerate(
        (
            (1998, 4, "signed in the late nineties: 4%"),
            (2002, 3.25, ""),
            (2005, 2.75, "signed in 2005: 2.75%"),
            (2009, 2.25, ""),
            (2013.5, 1.75, ""),
            (2016, 1.25, ""),
            (2019, 0.9, ""),
            (2023, 0.25, ""),
        )
    ):
        s = allof + j * 0.14
        e = io(P(t, s, s + 1.2))
        g = a * P(t, s, s + 0.3)
        line(c, X(y), Y(r), lerp(X(y), xr, e), Y(r), LIME, g * 0.75, 4)
        circ(c, X(y), Y(r), 8, LIME, g)
        txt(c, l, xr - 8, Y(r) - 16, "s", 28, SOFT, a * ap(t, s + 0.9), 1)
    g = a * ap(t, T("his rate"))
    rect(c, 1356, Y(1) - 25, 384, 50, INK, g, 25)
    rect(c, 1356, Y(1) - 25, 384, 50, LIME, g, 25, 3)
    lock(c, 1386, Y(1) + 4, 24, LIME, g)
    txt(c, "his contract: 1%, for life", 1412, Y(1) + 9, "s", 26, WHITE, g)
    g = a * ap(t, allof)
    txt(c, "19.8 million", 1072, 276, "b", 62, WHITE, g)
    x = 1072 + tw("19.8 million", "b", 62) + 22
    txt(c, "classic annuities in force", x, 247, "s", 29, WHITE, g)
    txt(c, "in Germany, 2025 (GDV)", x, 281, "r", 25, MUTED, g)
    note = "The Höchstrechnungszins caps the rate that an insurer reserves with. A contract can promise less."
    txt(c, note, 96, 966, "r", 24, MUTED, a * ap(t, one))


def s_surplus(c, t, a, t0):
    T = lambda w, d=0: at("surplus", w, d)
    head(c, t, a, t0, "How his savings grow", "The guarantee, and the surplus")
    dec, part, top, one, rest, old, non = (
        T(w, -0.1)
        for w in ("here, two", "The guarantee", "not on top", "One percent", "and the rest", "An older", "gets nothing")
    )
    K, Y0, R = 165, 890, 100 * S["declared"]  # pixels for one percent
    x, w = 300, 184
    f = a * ap(t, t0 + 0.2)
    line(c, 96, Y0, 560, Y0, MUTED, f, 2)
    # the declared rate, and the guarantee inside it
    e = out(P(t, dec - 0.1, dec + 0.7))
    h = P(t, part, part + 0.4)
    p = P(t, rest, rest + 0.4)
    q = a * ap(t, T("the insurer"))  # an outline, until the rate is said
    rect(c, x + 2, Y0 - R * K + 2, w - 4, R * K - 4, SOFT, q * 0.7 * (1 - e), 8, 4)
    txt(c, "?", x + w / 2, Y0 - R * K / 2 + 34, "b", 96, SOFT, q * (1 - P(t, dec - 0.1, dec + 0.1)), 0.5)
    rect(c, x, Y0 - R * K * e, w, R * K * e, SOFT, a * (1 - p), 8)
    rect(c, x, Y0 - K, w, K, LIME, a * h, 8)
    rect(c, x, Y0 - R * K, w, (R - 1) * K, PURPLE, a * p, 8)
    brace_x = x - 24
    line(c, brace_x, Y0 - R * K, brace_x, Y0, SOFT, q, 3)
    for y in (Y0 - R * K, Y0):
        line(c, brace_x, y, brace_x + 12, y, SOFT, q, 3)
    txt(c, "2.55%", brace_x - 20, Y0 - R * K / 2 + 8, "b", 50, WHITE, a * ap(t, dec), 1)
    txt(c, "declared", brace_x - 20, Y0 - R * K / 2 + 46, "r", 29, SOFT, q, 1)
    g = a * ap(t, part + 0.1)
    txt(c, "1%", x + w / 2, Y0 - 76, "b", 50, INK, g, 0.5)
    txt(c, "guaranteed", x + w / 2, Y0 - 38, "s", 28, INK, g, 0.5)
    g = a * ap(t, rest)
    txt(c, "1.55%", x + w / 2, Y0 - K * 1.775 + 2, "b", 50, INK, g, 0.5)
    txt(c, "surplus", x + w / 2, Y0 - K * 1.775 + 40, "s", 28, INK, g, 0.5)
    g = a * ap(t, top, 0.3) * (1 - P(t, one - 0.3, one))
    yy = Y0 - (R + 1) * K - 8
    rect(c, x, yy, w, K, LIME, g * 0.18, 8)
    rect(c, x, yy, w, K, LIME, g * 0.8, 8, 2.5)
    cross(c, x + w / 2, yy + K / 2, 42, RED, a * ap(t, top + 0.25, 0.3) * (1 - P(t, one - 0.3, one)), 9)
    txt(c, "not on top", x + w + 22, yy + K / 2 + 11, "s", 31, RED, g)
    # into the two accounts
    xt, wt, ht = 672, 320, 218
    for s, y, yc, xb, col, l, v in (
        (rest, 312, Y0 - K * 1.775, 548, PURPLE, "The surplus account", S["bonus"][0]),
        (one, 654, Y0 - K / 2, 600, LIME, "His guaranteed savings", S["interest"][0]),
    ):
        g = a * ap(t, s)
        pipe(c, [(x + w + 4, yc), (xb, yc), (xb, y - 34), (xt + wt / 2, y - 34), (xt + wt / 2, y + 8)], t, col, g, 6, 0.5, 7)
        lev = (78 if col == LIME else 34) * out(P(t, s + 0.5, s + 3.5))
        tank(c, xt, y, wt, ht, lev, t, g, col)
        txt(c, "first year", xt + wt / 2, y + 62, "r", 27, SOFT, a * ap(t, s + 0.6), 0.5)
        txt(c, f"+{eur(v, 2)}", xt + wt / 2, y + 108, "b", 42, col, a * ap(t, s + 0.6), 0.5)
        txt(c, l, xt + wt / 2, y + ht + 38, "s", 29, col, g, 0.5)
    # a contract that was promised more than the insurer declares
    f = a * ap(t, old)
    xo, xc = 1100, 1150
    card(c, xo, 236, 1824 - xo, 712, LINE, f, 20)
    txt(c, "An older contract", xo + 44, 296, "s", 38, WHITE, f)
    txt(c, "signed in 2005", xo + 44, 340, "r", 31, SOFT, f)
    G = 100 * D["old"]["guaranteed"]
    e = out(P(t, old + 0.1, old + 0.9))
    line(c, xo + 30, Y0, 1794, Y0, MUTED, f, 2)
    rect(c, xc, Y0 - G * K * e, w, G * K * e, LIME, a, 8)
    g = a * ap(t, T("guaranteed two"))
    txt(c, "2.75%", xc + w / 2, Y0 - 76, "b", 50, INK, g, 0.5)
    txt(c, "guaranteed", xc + w / 2, Y0 - 38, "s", 28, INK, g, 0.5)
    yd = Y0 - R * K
    line(c, xc - 24, yd, 1794, yd, WHITE, f, 3, [8, 9])
    txt(c, "declared: 2.55%", 1794, yd + 44, "s", 31, WHITE, f, 1)
    g = a * ap(t, non)
    txt(c, "The guarantee counts.", xc + w + 40, 640, "s", 34, LIME, g)
    wrap(c, ("It is already more than the", "insurer declares, so there is", "no surplus to add."), xc + w + 40, 692, "r", 30, SOFT, g)
    txt(c, "2.55% is the model’s assumption, close to the market’s averages for 2026.", 96, 968, "r", 24, MUTED, a * ap(t, dec + 0.6))


def s_account(c, t, a, t0):
    T = lambda w, d=0: at("account", w, d)
    head(c, t, a, t0, "How his savings grow", "Charges out, interest in")
    sale, first, saved, by, gain = (
        T(w, -0.1) for w in ("The cost of", "comes out of", "only sixteen", "By sixty-seven", "His gain")
    )
    f = a * ap(t, t0 + 0.2)
    # the cost of the sale: a slice of all seventeen premiums, taken from the first one
    x0, w = 96, 660
    txt(c, "The cost of the sale: 2.5% of all 17 premiums", x0, 262, "s", 31, WHITE, a * ap(t, sale))
    k = w / PREM
    cost, other, kept = S["sale"][0], PREM - S["sale"][0] - S["saved"][0], S["saved"][0]
    landed = 0
    for j in range(NP):
        x = x0 + j * 39.2
        g = a * ap(t, t0 + 0.3 + j * 0.03)
        rect(c, x, 296, 32, 62, AMBER, g, 4)
        hot = ap(t, sale + 0.5 + j * 0.05, 0.3)
        rect(c, x, 296, 32, 12, RED, a * hot, 3)
        s = first + 0.1 + j * 0.05
        v = io(P(t, s, s + 0.7))
        landed += v > 0.98
        if 0 < v < 1:
            xt = x0 + (j + 0.5) * cost / NP * k - 16
            xx, yy = curve((x, 296), (xt, 320), (xt, 470), v)
            rect(c, xx, yy, 32, 12, RED, a, 3)
    y = 452
    txt(c, "His first premium", x0 + w - tw(eur(PREM), "b", 34) - 16, y - 20, "s", 29, WHITE, f, 1)
    txt(c, eur(PREM), x0 + w, y - 20, "b", 34, AMBER, f, 1)
    rect(c, x0, y, w, 84, AMBER, f * (1 - P(t, saved + 0.2, saved + 0.6)), 8)
    wc = cost * k * (landed / NP if t < first + 2 else 1)
    rect(c, x0, y, wc, 84, RED, a, 8)
    e = out(P(t, saved - 0.5, saved + 0.1))
    rect(c, x0 + cost * k + 3, y, (other * k - 3) * e, 84, mix(RED, INK, 0.35), a, 3)
    e = out(P(t, saved, saved + 0.6))
    rect(c, x0 + (cost + other) * k + 3, y, (kept * k - 3) * e, 84, LIME, a, 8)
    g = a * ap(t, first + 1.3)
    txt(c, eur(cost), x0 + cost * k / 2, y + 55, "b", 38, INK, g, 0.5)
    txt(c, "the sale", x0 + cost * k / 2, y + 122, "r", 28, RED, g, 0.5)
    g = a * ap(t, saved + 0.3)
    txt(c, eur(kept), x0 + w - kept * k / 2, y + 55, "b", 38, INK, g, 0.5)
    txt(c, "saved", x0 + w - kept * k / 2, y + 122, "r", 28, LIME, g, 0.5)
    txt(c, f"{eur(other)} running costs, and cover for his death", x0, y + 160, "r", 25, MUTED, g)
    # over the seventeen years, the interest pays for the charges
    g = a * ap(t, by)
    txt(c, "Over the seventeen years", x0, 690, "s", 31, WHITE, g)
    k2 = w / M["interest"]
    for yy, l, v, col, s in (
        (712, "all charges", M["charges"], RED, by + 0.3),
        (818, "guaranteed interest", M["interest"], LIME, T("the guaranteed interest", 0.1)),
    ):
        rect(c, x0, yy, v * k2 * out(P(t, s, s + 0.7)), 84, col, a, 8)
        txt(c, l, x0 + 24, yy + 53, "s", 30, INK, a * ap(t, s + 0.3))
        txt(c, eur(v), x0 + v * k2 - 24, yy + 55, "b", 38, INK, a * ap(t, s + 0.5), 1)
    note = "Running costs: 4% of each premium and 0.2% of his savings a year. All the charges are the model’s assumptions."
    txt(c, note, 96, 968, "r", 24, MUTED, a * ap(t, saved + 0.5))
    # year by year: what he has paid in, and what he has
    u = month_at(t, [(t0 + 0.2, 0), (saved, 0), (saved + 0.6, 1), (by, 1), (by + 2.6, NP)])
    X, Y, kk = lambda i: 966 + i * 50.4, 890, 600 / 60_000
    for v in (0, 20_000, 40_000, 60_000):
        line(c, 952, Y - v * kk, 1824, Y - v * kk, MUTED if v == 0 else LINE, f, 2 if v == 0 else 1.5)
        txt(c, eur(v) if v else "0", 938, Y - v * kk + 8, "r", 24, MUTED, f, 1)
    for i in range(NP):
        e = clamp(u - i)
        rect(c, X(i), Y - S["V"][i] * kk * e, 42, S["V"][i] * kk * e, LIME, a, 3)
        hot = ap(t, gain)
        h = S["A"][i] * kk * e
        rect(c, X(i), Y - S["V"][i] * kk * e - h, 42, h, PURPLE, a * lerp(0.75, 1, hot), 3)
        line(c, X(i) - 4, Y - S["paid"][i] * kk, X(i) + 46, Y - S["paid"][i] * kk, AMBER, a * P(u, i, i + 0.5), 5)
        if i in (0, 5, 10, 16):
            txt(c, str(AGE0 + 1 + i), X(i) + 21, Y + 36, "r", 24, MUTED, f, 0.5)
    txt(c, "age", 938, Y + 36, "r", 24, MUTED, f, 1)
    i = max(1, min(NP, int(u + 0.02)))
    for j, (l, v, col, s) in enumerate(
        (
            ("Surplus", A[i], PURPLE, saved + 0.2),
            ("Guaranteed savings", V[i], LIME, saved + 0.2),
            ("He has paid in", S["paid"][i - 1], AMBER, saved + 0.2),
        )
    ):
        g = a * ap(t, s)
        y = 342 + j * 48
        (line(c, 986, y - 10, 1014, y - 10, col, g, 6) if j == 2 else rect(c, 986, y - 24, 28, 28, col, g, 5))
        txt(c, l, 1030, y, "s", 30, WHITE, g)
        txt(c, eur(v), 1482, y, "b", 34, col, g, 1)
    g = a * ap(t, gain)
    top = Y - (V[-1] + A[-1]) * kk
    rect(c, X(16) - 4, top - 4, 50, S["A"][16] * kk + 8, WHITE, g, 5, 3)
    txt(c, eur(V[-1] + A[-1]), 1824, 272, "b", 38, WHITE, g, 1)


def s_leave(c, t, a, t0):
    T = lambda w, d=0: at("leave", w, d)
    head(c, t, a, t0, "How it works", "If he stops early")
    dies, back, cans, eight, stop, ten = (
        T(w, -0.1)
        for w in ("If he dies", "his family", "If he cancels", "but for the", "Or he can", "After ten")
    )
    dim = lambda s: a * lerp(0.3, 1, ap(t, s)) * ap(t, t0 + 0.2)
    # a death: the premiums go back to the family
    f = dim(dies)
    x, w = 96, 400
    card(c, x, 236, w, 704, mix(LINE, BLUE, P(t, dies, dies + 0.3)), f, 20)
    txt(c, "If he dies", x + 32, 298, "s", 38, WHITE, f)
    txt(c, "before he is 67", x + 32, 340, "r", 29, SOFT, f)
    g = a * ap(t, back)
    family(c, x + w / 2, 664, 184, BLUE, g)
    for j in range(5):
        s = back + 0.2 + j * 0.1
        v = io(P(t, s, s + 0.8))
        rect(c, x + 73 + j * 52, lerp(372, 392, v), 46, 46, AMBER, a * P(v, 0, 0.2), 5)
    txt(c, "after five premiums", x + w / 2, 752, "r", 29, SOFT, g, 0.5)
    txt(c, f"{eur(S['dead'][4])} back", x + w / 2, 814, "b", 50, BLUE, g, 0.5)
    txt(c, "to the family, without interest", x + w / 2, 862, "r", 26, SOFT, g, 0.5)
    # a cancellation: the difference to what he has paid in, year by year
    f = dim(cans)
    x, w = 526, 800
    card(c, x, 236, w, 704, mix(LINE, PINK, P(t, cans, cans + 0.3)), f, 20)
    txt(c, "If he cancels", x + 32, 298, "s", 38, WHITE, f)
    txt(c, "what he gets back, compared with what he has paid in", x + 32, 340, "r", 29, SOFT, f)
    gap = [v - p for v, p in zip(S["cash"], S["paid"])]
    X, Z, k = lambda i: x + 46 + i * 42, 716, 306 / gap[-1]
    line(c, x + 32, Z, x + w - 28, Z, AMBER, f, 4)
    txt(c, "what he has paid in", x + 46, Z - 18, "s", 27, AMBER, a * ap(t, cans + 0.2))
    u = month_at(t, [(cans + 0.3, 0), (eight, 1), (T("that is less", 0.2), 8), (stop - 0.4, NP)])
    for i, v in enumerate(gap):
        e = out(clamp(u - i))
        rect(c, X(i), Z if v < 0 else Z - v * k * e, 34, abs(v) * k * e, PINK, a * (1 if v < 0 else 0.8), 3)
        if i in (0, 4, 8, 12, 16):
            txt(c, str(i + 1) if i else "year 1", X(i) + 17, 838, "r", 24, MUTED, f, 0.5)
    g = a * P(u, 4, 5)
    txt(c, eur(gap[3]), X(3) + 17, Z - gap[3] * k + 36, "b", 30, PINK, g, 0.5)
    g = a * P(u, 15.5, 16.8)
    txt(c, f"+{eur(gap[-1])}", X(16) + 34, Z - gap[-1] * k - 16, "b", 34, PINK, g, 1)
    rect(c, X(0) + 1.5, Z + 2, 31, (S["paid"][0] - S["early"]) * k, WHITE, a * ap(t, eight) * 0.75, 3, 2)
    g = a * ap(t, eight + 0.3)
    note = ("The law spreads the cost of the sale over five years here.",)
    note += (f"Without that, he would lose {eur(S['paid'][0] - S['early'])} in the first year, not {eur(-gap[0])}.",)
    wrap(c, note, x + 32, 888, "r", 24, SOFT, g)
    # no more premiums: a smaller pension
    f = dim(stop)
    x, w = 1356, 468
    card(c, x, 236, w, 704, mix(LINE, TEAL, P(t, stop, stop + 0.3)), f, 20)
    txt(c, "If he stops paying", x + 32, 298, "s", 38, WHITE, f)
    txt(c, "he keeps a smaller pension", x + 32, 340, "r", 29, SOFT, f)
    k = 330 / PENSION
    line(c, x + 32, 800, x + w - 32, 800, MUTED, f, 2)
    for j, (v, l, s) in enumerate(((PENSION, "17 premiums", stop + 0.3), (D["runs"]["stop"]["pension"], "10 premiums", ten))):
        xx = x + 62 + j * 186
        h = v * k * out(P(t, s, s + 0.7))
        rect(c, xx, 800 - h, 158, h, TEAL, a * (0.55 if j == 0 else 1), 8)
        g = a * ap(t, s + 0.3)
        txt(c, eur(v), xx + 79, 800 - v * k + 56, "b", 46, INK, g, 0.5)
        txt(c, "a month", xx + 79, 800 - v * k + 90, "s", 25, INK, g, 0.5)
        txt(c, l, xx + 79, 838, "s", 26, WHITE, g, 0.5)
    txt(c, "An added run, not part of delib", x + w / 2, 906, "r", 25, MUTED, a * ap(t, ten), 0.5)


def s_convert(c, t, a, t0):
    T = lambda w, d=0: at("convert", w, d)
    head(c, t, a, t0, "The second guarantee", "From savings to a pension")
    fac, least, new, too, makes, sur = (
        T(w, -0.1) for w in ("The annuity factor", "He was promised", "In our example", "so he does", "That makes", "Surplus adds")
    )
    f = a * ap(t, t0 + 0.2)
    # his savings, cut into pieces of ten thousand euros
    FUND = C["capital"]
    x0, k, gap = 96, 1640 / FUND, 17.6
    cut = io(P(t, fac, fac + 1.0))
    txt(c, "His savings at 67", x0, 262, "s", 32, WHITE, f)
    txt(c, eur(FUND), 1824, 262, "b", 44, WHITE, f, 1)
    parts = ((0, C["V"], LIME), (C["V"], M["A"], PURPLE), (C["V"] + M["A"], C["hidden"], mix(PURPLE, WHITE, 0.55)))
    e = out(P(t, t0 + 0.3, t0 + 1.1))
    X = lambda v: x0 + v * k * 1728 / 1640 * (1 - cut) + cut * (v * k + int(min(v, FUND - 1) / 10_000) * gap)
    for v0, v, col in parts:
        v1, u = v0 + v, v0
        while u < v1 - 1e-6:  # one piece at a time, so that the cuts can open
            w = min(v1, (int(u / 10_000 + 1e-9) + 1) * 10_000)
            s = k * lerp(1728 / 1640, 1, cut)
            rect(c, X(u), 288, (w - u) * s * e, 74, col, a, 3)
            u = w
    l = f"{eur(C['V'])} guaranteed savings"
    txt(c, l, x0, 398, "r", 27, LIME, f * ap(t, t0 + 0.6))
    g = f * ap(t, t0 + 0.8)
    l1, l2 = f"{eur(M['A'])} surplus", f"{eur(C['hidden'])} from hidden reserves"
    txt(c, l2, 1824, 398, "r", 27, mix(PURPLE, WHITE, 0.55), g, 1)
    txt(c, l1, 1824 - tw(l2, "r", 27) - 34, 398, "r", 27, PURPLE, g, 1)
    # the factor: so many euros a month for each piece
    flip = io(P(t, too, too + 0.5))
    fly_ = P(t, makes - 0.1, makes + 0.9)
    for j in range(6):
        v0, v1 = j * 10_000, min(FUND, (j + 1) * 10_000)
        xm = (X(v0) + X(v0) + (v1 - v0) * k) / 2
        g = a * ap(t, fac + 0.7 + j * 0.06)
        arrow(c, xm, 424, xm, 470, MUTED, g, 3)
        g2 = a * ap(t, least + j * 0.05)
        part = (v1 - v0) / 10_000
        v = lerp(C["promised"], C["applied"], flip) * part
        rect(c, xm - 104, 486, 208, 92, mix(INK, TEAL, 0.22), g, 16)
        rect(c, xm - 104, 486, 208, 92, mix(LINE, TEAL, ap(t, least)), g, 16, 2.5)
        txt(c, f"€{v:.0f}" if j < 5 else f"€{v:.2f}", xm, 532, "b", 42, TEAL, g2, 0.5)
        txt(c, "a month", xm, 564, "r", 25, SOFT, g2, 0.5)
        txt(c, "?", xm, 546, "b", 46, MUTED, g * (1 - ap(t, least, 0.2)), 0.5)
    # promised, or today's: the higher one counts
    for j, (x, s, l1, l2, v) in enumerate(
        (
            (96, least, "Promised when he signed", "at least", C["promised"]),
            (984, new, "For new customers, when he is 67", "", C["current"]),
        )
    ):
        g = a * ap(t, s)
        win = ap(t, too) if j else 0
        lose = 0 if j else 0.55 * ap(t, too)
        card(c, x, 616, 840, 122, mix(LINE, TEAL, max(win, 1 - j) * (1 - lose)), g, 18, mix(PANEL, TEAL, 0.24 * win), 2.5)
        if j:
            circ(c, x + 62, 677, 27, mix(DIM, TEAL, win), g)
            check(c, x + 62, 677, 13, INK, g, win, 6)
        else:
            lock(c, x + 62, 686, 40, TEAL, g * (1 - lose))
        txt(c, l1, x + 116, 667, "s", 33, WHITE, g * (1 - lose * 0.6))
        txt(c, "euros a month for every €10,000", x + 116, 709, "r", 28, SOFT, g * (1 - lose * 0.6))
        txt(c, l2, x + 810 - tw(f"{v:.0f}", "b", 64) - 16, 696, "r", 30, SOFT, g * (1 - lose), 1)
        txt(c, f"{v:.0f}", x + 810, 700, "b", 64, TEAL, g * (1 - lose), 1)
    # his pension
    k2 = 1000 / PENSION
    y = 780
    for j in range(6):
        v0, v1 = j * 10_000, min(FUND, (j + 1) * 10_000)
        xm = X(v0) + (v1 - v0) * k / 2
        w = (v1 - v0) / 10_000 * C["applied"] * k2
        v = io(clamp(fly_ * 1.35 - j * 0.07))
        xx = lerp(xm - 104, x0 + j * C["applied"] * k2, v)
        yy, hh, ww = lerp(486, y, v), lerp(92, 118, v), lerp(208, w + 1, v)
        if t > makes - 0.1:
            rect(c, xx, yy, ww, hh, TEAL, a * P(v, 0, 0.15), 16 * (1 - v))
    g = a * ap(t, makes + 0.8)
    txt(c, eur(C["guar"]), x0 + 30, y + 74, "b", 60, INK, g)
    txt(c, "a month, guaranteed for life", x0 + 30 + tw(eur(C["guar"]), "b", 60) + 20, y + 72, "s", 33, INK, g)
    w1, w2 = C["guar"] * k2, C["sur"] * k2
    e = out(P(t, sur, sur + 0.6))
    rect(c, x0 + w1 + 4, y, (w2 - 4) * e, 118, PURPLE, a, 4)
    txt(c, f"+{eur(C['sur'])}", x0 + w1 + w2 / 2 + 2, y + 70, "b", 33, INK, a * ap(t, sur + 0.3), 0.5)
    g = a * ap(t, sur + 0.5)
    txt(c, f"= {eur(PENSION)} a month", x0 + w1 + w2 + 32, y + 64, "b", 56, WHITE, g)
    txt(c, "the surplus part can change", x0 + w1 + w2 + 32, y + 106, "r", 27, PURPLE, g)
    note = "28 and 32 are the model’s assumptions. Averages in the market in 2025: 24 to 27 promised, 27 to 30 for new pensions."
    txt(c, note, 96, 958, "r", 24, MUTED, a * ap(t, new + 0.6))


def s_choice(c, t, a, t0):
    T = lambda w, d=0: at("choice", w, d)
    head(c, t, a, t0, "At sixty-seven", "A pension, or the money?")
    once, three, tax, ten, dies = (
        T(w, -0.1) for w in ("Or he takes", "three in ten", "Either way", "And the pension", "if he dies")
    )
    gain = C["capital"] - PAID
    for j, (x, s, col, l1, v, l2) in enumerate(
        (
            (96, t0 + 0.2, TEAL, "The pension", eur(PENSION), "a month, for life"),
            (974, once, PALE, "The money", eur(C["capital"]), "at once"),
        )
    ):
        f = a * ap(t, s)
        card(c, x, 236, 850, 372, col, f, 20)
        txt(c, l1, x + 36, 300, "s", 38, WHITE, f)
        txt(c, v, x + 36, 374, "b", 62, col, f)
        txt(c, l2, x + 36 + tw(v, "b", 62) + 18, 374, "r", 32, SOFT, f)
        g = a * ap(t, three)
        for i in range(7 if j == 0 else 3):
            person(c, x + (806 if j else 812) - ((2 if j else 6) - i) * 38, 318, 62, col, a * ap(t, three + i * 0.05))
        txt(c, "7 in 10" if j == 0 else "3 in 10", x + 826, 364, "b", 32, col, g, 1)
        # the part that is taxed: 17% of each payment, or half of the gain
        g = a * ap(t, tax + j * 0.25)
        xb, wb, y = x + 36, 778, 436
        rect(c, xb, y, wb, 62, col, g * 0.42, 8)
        share = 0.17 if j == 0 else gain / 2 / C["capital"]
        e = out(P(t, tax + 0.3 + j * 0.25, tax + 1.0 + j * 0.25))
        if j:
            rect(c, xb + wb * PAID / C["capital"], y, wb * gain / C["capital"], 62, PURPLE, g * 0.5, 8)
        rect(c, xb + wb * (1 - share * e), y, wb * share * e, 62, WHITE, g, 8)
        l = "17% of each payment is taxed" if j == 0 else "half of the gain is taxed"
        txt(c, l, xb + wb, y + 104, "s", 31, WHITE, g, 1)
        l = "at his own tax rate" if j == 0 else "after twelve years, and from age 62"
        txt(c, l, xb + wb, y + 141, "r", 26, SOFT, g, 1)
        if j:
            txt(c, f"{eur(PAID)} paid in", xb + 20, y + 41, "s", 27, WHITE, g)
            txt(c, "gain", xb + wb * (PAID / C["capital"] + 0.036), y + 41, "s", 25, WHITE, g, 0.5)
        else:
            txt(c, "not taxed", xb + 20, y + 41, "s", 27, WHITE, g)
            txt(c, "17%", xb + wb * (1 - share / 2), y + 43, "b", 32, INK, a * ap(t, tax + 0.8), 0.5)
    # the first ten years are paid in any case
    f = a * ap(t, ten)
    X, Y, h = lambda i: 176 + i * 45.4, 880, 120
    died = ap(t, dies, 0.4)
    txt(c, "The pension, year by year", 96, 672, "s", 32, WHITE, f)
    line(c, 160, Y, 1824, Y, MUTED, f, 2)
    rect(c, X(0) - 8, Y - h - 26, 10 * 45.4 + 8, h + 26, TEAL, f * 0.14, 12)
    txt(c, "ten years, whatever happens", X(0), Y - h - 42, "s", 28, TEAL, a * ap(t, T("at least ten")))
    fam = T("his family")
    for i in range(36):
        e = out(P(t, ten + 0.2 + i * 0.03, ten + 0.7 + i * 0.03))
        col, b = TEAL, 1 - 0.9 * io(P(i, 24, 37))
        if i > 3:
            if i < 10:
                col = mix(TEAL, BLUE, ap(t, fam + (i - 4) * 0.07))
            else:
                b *= 1 - 0.86 * died
        rect(c, X(i), Y - h * e, 37, h * e, col, a * b, 4)
        if i % 5 == 0:
            txt(c, str(67 + i), X(i) + 18, Y + 36, "r", 24, MUTED, f, 0.5)
    txt(c, "age", 160, Y + 36, "r", 24, MUTED, f, 1)
    g = a * died
    xd = X(4) - 4
    line(c, xd, Y - h - 20, xd, Y, WHITE, g, 3, [6, 8])
    g = a * ap(t, fam)
    family(c, X(10) + 44, Y - 8, 96, BLUE, g)
    txt(c, "He dies at 71:", X(10) + 16, Y - h - 42, "s", 31, WHITE, g)
    txt(c, "his family gets the other six years", X(10) + 28 + tw("He dies at 71:", "s", 31), Y - h - 42, "s", 31, BLUE, g)


CSVS = ("model_point_table", "mort_table", "decl_rate_table", "rentenfaktor_table")
CSVS += ("charge_table", "lapse_table", "freq_load_table", "param_table")


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "RV_DE_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("RV_DE_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.05) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.08, da + 0.55 + i * 0.08))
        y = 252 + i * 84
        card(c, 96, y, 400, 62, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 40, "m", 24, SOFT, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(498, y + 31), (570, y + 31), (640, 578)], t + i * 0.13, AMBER, g, 2, 0.6, 5)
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
            (1, "Seventeen premiums", "the contract in this video"),
            (2, "One premium of €50,000", "paid at 55, pension at 67"),
            (6, "Signed in 2005", "with 2.75% guaranteed"),
            (13, "The guarantees at work", "minimum savings and factor"),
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


def dial(c, x, y, r, ticks, hand, col, a):
    """a clock face with `ticks` marks, and its hand after `hand` of them"""
    circ(c, x, y, r, INK, a)
    circ(c, x, y, r, col, a, 5)
    u = lambda i, d: (x + d * np.sin(2 * np.pi * i / ticks), y - d * np.cos(2 * np.pi * i / ticks))
    for i in range(ticks):
        line(c, *u(i, r - 13), *u(i, r - 7), SOFT, a, 3)
    line(c, x, y, *u(hand, r - 22), col, a, 6)
    circ(c, x, y, 7, col, a)


def s_clocks(c, t, a, t0):
    T = lambda w, d=0: at("clocks", w, d)
    head(c, t, a, t0, "The model", "Two clocks")
    mon, prem, intr, sur, peo, die, can, lat, who = (
        T(w, -0.1)
        for w in (
            "Money moves",
            "a premium",
            "and interest",
            "and surplus",
            "People move",
            "some die",
            "some cancel",
            "and later",
            "Whoever leaves",
        )
    )
    R = D["year"]
    k = R["k"]
    m0 = 12 * k
    m = month_at(t, [(peo + 0.2, 0), (lat - 0.1, 12)])  # the months of the year go by
    panels = (
        (96, mon, AMBER, 1, io(P(t, who - 0.6, who)), "The year", "k", "Money moves once a year."),
        (980, peo, WHITE, 12, m, "The month", "t", "People move every month."),
    )
    for x, s, col, _, hand, l1, sym, l2 in panels:
        f = a * ap(t, t0 + 0.2) * lerp(0.45, 1, ap(t, s))
        card(c, x, 236, 844, 560, mix(LINE, col, P(t, s, s + 0.3)), f, 20)
        dial(c, x + 92, 326, 56, 12, hand, col, f)
        txt(c, f"{l1}, {sym}", x + 176, 318, "s", 38, WHITE, f)
        txt(c, l2, x + 176, 362, "r", 29, SOFT, f)
        v = k if sym == "k" else m0 + min(11, int(m + 1e-6))
        txt(c, f"{sym} = {v}", x + 812, 338, "M", 40, col, f, 1)
    # the money of one year
    e = lambda v, sign="": f"{sign}{v:,.2f}"
    rows = (
        (f"av_pp({k})", "guaranteed savings", e(R["V0"]), LIME, mon + 0.4),
        (f"prem_to_av_pp({k})", "the net premium", e(R["saved"], "+"), AMBER, prem),
        (f"int_credited_pp({k})", "interest of 1%", e(R["interest"], "+"), LIME, intr),
        (f"av_pp({k + 1})", "a year later", e(R["V1"]), LIME, intr + 0.4),
        (f"av_sur_pp({k})", "the surplus account", e(R["A0"]), PURPLE, sur - 0.1),
        (f"bonus_credited_pp({k})", "surplus of the year", e(R["bonus"], "+"), PURPLE, sur + 0.1),
        (f"av_sur_pp({k + 1})", "a year later", e(R["A1"]), PURPLE, sur + 0.4),
    )
    for i, (n, l, v, col, s) in enumerate(rows):
        y = 436 + i * 50 + (14 if i > 3 else 0)
        f = a * ap(t, t0 + 0.4 + i * 0.05) * lerp(0.35, 1, ap(t, s))
        if i in (3, 6):
            line(c, 128, y - 33, 908, y - 33, LINE, f, 2)
        txt(c, n, 128, y, "M" if i in (3, 6) else "m", 24, WHITE, f)
        txt(c, l, 466, y, "r", 26, SOFT, f)
        txt(c, v, 908, y, "b", 32, col, a * ap(t, s), 1)
    # the people of its first month, and then of all twelve
    i = m0 + min(11, int(m + 1e-6))
    rows = (
        (f"pols_if({i})", "contracts in force", f"{S['l'][i]:.6f}", WHITE, peo + 0.2),
        (f"pols_death({i})", "deaths", f"−{S['die'][i]:.6f}", BLUE, die),
        (f"pols_lapse({i})", "cancellations", f"−{S['leave'][i]:.6f}", PINK, can),
        (f"pols_if({i + 1})", "a month later", f"{S['l'][i + 1]:.6f}", WHITE, can + 0.4),
    )
    for j, (n, l, v, col, s) in enumerate(rows):
        y = 436 + j * 50
        f = a * ap(t, t0 + 0.5 + j * 0.05) * lerp(0.35, 1, ap(t, s))
        if j == 3:
            line(c, 1012, y - 33, 1792, y - 33, LINE, f, 2)
        txt(c, n, 1012, y, "M" if j == 3 else "m", 24, WHITE, f)
        txt(c, l, 1350, y, "r", 26, SOFT, f)
        txt(c, v, 1792, y, "b", 32, col, a * ap(t, s), 1)
    for j in range(12):
        xx = 1012 + j * 65.4
        on = ap(t, peo) * clamp(m - j + 0.2)
        rect(c, xx, 626, 58, 46, mix(INK, WHITE, 0.85 * on), a * ap(t, t0 + 0.5) * lerp(0.5, 1, on), 7)
        rect(c, xx, 626, 58, 46, LINE, a * ap(t, t0 + 0.5), 7, 2)
        txt(c, str(m0 + j), xx + 29, 658, "s", 25, INK if on > 0.5 else MUTED, a * ap(t, t0 + 0.5), 0.5)
    f = a * ap(t, t0 + 0.6) * lerp(0.35, 1, ap(t, lat))
    line(c, 1012, 704, 1792, 704, LINE, f, 2)
    txt(c, "annuity_payments(t)", 1012, 754, "m", 24, WHITE, f)
    txt(c, "the pensions, from t = 204", 1350, 754, "r", 26, TEAL, f)
    # the two clocks meet at the end of the year
    f = a * ap(t, who)
    card(c, 96, 820, 1728, 132, WHITE, f, 20, mix(PANEL, WHITE, 0.05))
    txt(c, f"Whoever leaves between months {m0} and {m0 + 11}", 128, 878, "s", 31, WHITE, f)
    txt(c, f"is paid the value at the end of year {k}", 128, 920, "r", 29, SOFT, f)
    for x, n, l, v, col, d in (
        (890, f"cv_pp({k})", "on a cancellation", R["cash"], PINK, 0.5),
        (1370, f"db_pp({k})", "on a death", R["dead"], BLUE, 0.8),
    ):
        g = a * ap(t, who + d)
        line(c, x - 36, 842, x - 36, 930, LINE, g, 2)
        txt(c, n, x, 876, "M", 26, WHITE, g)
        txt(c, l, x, 918, "r", 27, SOFT, g)
        txt(c, eur(v), x + 420, 902, "b", 44, col, g, 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    s0, up, ru, ten, both = (
        T("repeats for", 0.3),
        T("one hundred and twenty", 0.9),
        T("In month", -0.1),
        T("For ten years", -0.1),
        T("So the model", -0.1),
    )
    RH, Y = 78, 308
    # down to the last month, and then back to the one in which the pension starts
    s = month_at(t, [(s0, 0), (up, N - 8), (ru, N - 8), (T("the savings become", 0.2), T0 - 4)])
    seen = month_at(t, [(s0, 0), (up, N)])
    last = min(N - 1, int(seen))
    cols = [
        ("t", 170, WHITE),
        ("age", 240, SOFT),
        ("people", 404, WHITE),
        ("pensions", 562, TEAL),
        ("premiums", 732, AMBER),
        ("annuity", 888, TEAL),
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
        key = TEAL if i >= T0 else AMBER if i % 12 == 0 else None
        if i % 2 or key == AMBER:
            rect(c, 104, y - 50, 1144, RH, mix(PANEL, key or MUTED, 0.16), vis * 0.7, 8)
        nt = S["net"][i]
        row = (
            f"{i}",
            str(AGE0 + i // 12),
            f"{S['l'][i]:.6f}",
            f"{S['pens'][i]:.6f}",
            f"{S['prems'][i]:,.2f}",
            f"{S['incs'][i]:,.2f}",
            f"{S['db'][i] + S['sv'][i] + S['lump'][i]:,.2f}",
            f"{'−' if nt < 0 else ''}{abs(nt):,.2f}",
        )
        for (n, x, col), v in zip(cols, row):
            zero = n != "t" and float(v.replace(",", "").replace("−", "-")) == 0
            txt(c, "–" if zero else v, x, y + 4, "M" if n == "net" else "m", 24, DIM if zero else col, vis, 1)
    c.restore()
    # the whole run
    e = a * ap(t, s0 - 0.3)
    txt(c, f"{last + 1:,}", 1824, 302, "b", 84, WHITE, e, 1)
    txt(c, "months calculated", 1824, 342, "r", 27, MUTED, e, 1)
    X = lambda i: 1400 + i / N * 424
    F_ = lambda v: 560 - v * 180
    line(c, 1400, 560, 1824, 560, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1400, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"{v:.0%}", 1386, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in (50, 67, 90, 121):
        txt(c, str(g), X((g - 50) * 12), 592, "r", 23, mix(MUTED, TEAL, ap(t, ru)) if g == 67 else MUTED, e, 0.5)
    idx = sorted({*range(0, last, 6), *(i for i in (T0 - 1, T0) if i <= last), last})
    L = [(X(i), F_(S["l"][i])) for i in idx]
    area(c, L, [(x, 560) for x, _ in L], WHITE, e * 0.1)
    poly(c, L, WHITE, e, 5)
    circ(c, *L[-1], 7, WHITE, e)
    if last > T0:
        poly(c, [(X(i), F_(S["pens"][i])) for i in range(T0, last, 6)], TEAL, e, 4)
    txt(c, "contracts in force", X(T0) + 16, F_(0.74), "s", 24, WHITE, e)
    f = a * ap(t, ru)
    line(c, X(T0), F_(1), X(T0), 560, TEAL, f, 3, [6, 8])
    # the first fifteen years of the pension, enlarged
    f = a * ap(t, ru + 0.5)
    card(c, 1314, 622, 510, 314, TEAL, f, 16, INK)
    txt(c, "The start of the pension, enlarged", 1336, 658, "s", 24, WHITE, f)
    X2 = lambda i: 1404 + (i - T0 + 12) / 192 * 400
    Y2 = lambda v: 896 - (v - 0.28) / 0.065 * 196
    for v in (0.28, 0.30, 0.32):
        line(c, 1400, Y2(v), 1804, Y2(v), LINE, f, 1.5)
        txt(c, f"{v:.0%}", 1388, Y2(v) + 8, "r", 21, MUTED, f, 1)
    for g in (67, 72, 77, 82):
        txt(c, str(g), X2((g - 50) * 12), 924, "r", 21, MUTED, f, 0.5)
    h = ap(t, ten)
    rect(c, X2(T0), Y2(0.345), X2(T0 + 120) - X2(T0), 196, TEAL, a * h * 0.14)
    i1 = lerp(T0, T0 + 180, io(P(t, ru + 0.7, ru + 2.2)))
    p1 = [(X2(i), Y2(S["l"][i])) for i in range(T0, int(i1) + 1, 3)]
    p2 = [(X2(i), Y2(S["pens"][i])) for i in range(T0, T0 + int((i1 - T0) * h) + 1, 3)]
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(1400, 676, 1804, 898))
    poly(c, p1, WHITE, f, 5)
    poly(c, p2, TEAL, f, 6)
    c.restore()
    txt(c, "pensions due", X2(T0) + 8, Y2(0.3365) - 10, "s", 23, TEAL, a * ap(t, T("every payment")))
    txt(c, "people alive", X2(T0 + 4), Y2(0.3155), "s", 23, WHITE, a * ap(t, both - 0.6))


def _fates():
    """when each of 1,000 contracts ends before 67, and how: 485 cancelled, 35 died, 144 take the money. None if it
    becomes a pension"""
    ends, total = [], dict(leave=0.0, die=0.0)
    for m in range(T0):
        for k in total:
            n0 = round(total[k])
            total[k] += 1000 * S[k][m]
            ends += [(m, k)] * (round(total[k]) - n0)
    ends += [(T0, "money")] * round(1000 * D["reach"]["money"])
    f = [None] * 1000
    for i, e in zip(np.random.default_rng(67).permutation(1000), ends):
        f[i] = e
    return f


FATE = _fates()
GONE = {k: [sum(1 for e in FATE if e and e[1] == k and e[0] < m) for m in range(T0 + 1)] for k in ("leave", "die")}
MONEY = sum(1 for e in FATE if e and e[1] == "money")


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand contracts")
    q = a * ap(t, t0 + 0.2)
    take, jump, brk, five, four, seven, rest = (
        T(w, -0.1)
        for w in ("In the model", "with a jump", "when a tax", "Thirty-five", "Four hundred and eighty reach", "seven in ten", "and the rest")
    )
    mi = month_at(t, [(take, 0), (jump, 130), (brk, 144), (T("begins", 0.3), 150), (five + 0.6, T0)])
    k = int(mi)
    fin, mon = io(P(t, seven, seven + 0.7)), io(P(t, rest, rest + 0.7))
    for i in range(1000):
        x, y = 107 + i % 50 * 22, 246 + i // 50 * 22
        e = ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        m, how = FATE[i] or (T0 + 1, None)
        u = clamp((mi - m) / 8)
        if how in (None, "money") or u <= 0:
            hot, col = (fin, TEAL) if how is None else (mon, PALE)
            circ(c, x, y, 7.5 + 1.5 * hot, mix(WHITE, col, hot), a * e)
        elif how == "leave":
            circ(c, x, y, 7.5, mix(PINK, DIM, P(u, 0.3, 1) * 0.72), a * lerp(1, 0.5, P(u, 0.3, 1)))
        else:
            circ(c, x, y, 7.5, BLUE, a * lerp(1, 0.9, P(u, 0.3, 1)))
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(AGE0 + k // 12), 1824, 146, "b", 72, WHITE, q, 1)
    lp, dd = GONE["leave"][k], GONE["die"][k]
    got = ap(t, four)
    for j, (n, l, v, col, s) in enumerate(
        (
            ("Cancelled", "paid the surrender value", lp, PINK, take),
            ("Died", "premiums back to the family", dd, BLUE, take),
            ("In force" if t < four else "Reach 67", "on the way to 67" if t < four else "and can choose", 1000 - lp - dd, WHITE, t0 + 0.4),
        )
    ):
        f = a * ap(t, s)
        y = 232 + j * 118
        card(c, 1254, y, 570, 104, col, f, 18, mix(PANEL, col, 0.14 * got if j == 2 else 0))
        txt(c, n, 1284, y + 48, "s", 34, WHITE, f)
        txt(c, l, 1284, y + 83, "r", 26, SOFT, f)
        txt(c, f"{v:,}", 1796, y + 73, "b", 60, col, f, 1)
    for j, (l, v, col, s) in enumerate(
        (("take the pension", 1000 - lp - dd - MONEY, TEAL, seven), ("take the money", MONEY, PALE, rest))
    ):
        f = a * ap(t, s)
        x = 1254 + j * 291
        card(c, x, 586, 279, 100, col, f, 18, mix(PANEL, col, 0.2))
        txt(c, f"{v}", x + 24, 640, "b", 46, col, f)
        txt(c, l, x + 24, 672, "r", 25, SOFT, f)
    # the model's cancellation rates
    X, kh, Z = (lambda i: 196 + i * 96), 21, 926
    f = a * ap(t, take)
    line(c, 180, Z, 1824, Z, MUTED, f, 2)
    txt(c, "Cancelled each year, % of the contracts in force", 180, 738, "s", 29, WHITE, f)
    txt(c, "the model’s assumptions: no figures by year were found", 180 + tw("Cancelled each year, % of the contracts in force", "s", 29) + 24, 738, "r", 25, MUTED, f)
    for i, r in enumerate(S["lapse"]):
        s = take + 0.1 + i * 0.05
        h = r * 100 * kh * out(P(t, s, s + 0.5))
        hot = ap(t, jump) if i == 11 else 0
        rect(c, X(i), Z - h, 80, h, PINK, a * lerp(0.55, 1, max(hot, float(i == min(NP - 1, k // 12)) * (t < five))), 4)
        txt(c, f"{r * 100:g}%", X(i) + 40, Z - r * 100 * kh - 10, "b", 25, WHITE, a * ap(t, s + 0.3), 0.5)
        if i % 2 == 0:
            txt(c, str(i + 1), X(i) + 40, Z + 34, "r", 24, MUTED, f, 0.5)
    txt(c, "year", 172, Z + 34, "r", 24, MUTED, f, 1)
    g = a * ap(t, brk)
    txt(c, "from here, half of the gain is tax-free", 1824, 796, "s", 25, WHITE, g, 1)
    line(c, X(12) - 8, 812, X(12) - 8, Z, WHITE, g, 2.5, [6, 8])


def s_promise(c, t, a, t0):
    T = lambda w, d=0: at("promise", w, d)
    head(c, t, a, t0, "The results", "How much of his pension was certain?")
    f = a * ap(t, t0 + 0.2)
    day, two, frm, fac, low, hun, flo = (
        T(w, -0.1)
        for w in (
            "On the day",
            "two thirds",
            "from surplus",
            "and from a better",
            "With lower",
            "a hundred and seventy",
            "The promise",
        )
    )
    L, sure = D["runs"]["low"], D["floor"]
    Y, k, w = 896, 500 / PENSION, 270
    yb = Y - sure * k
    line(c, 96, Y, 1824, Y, MUTED, f, 2)
    for j, (x, q, l1, l2, s, when) in enumerate(
        (
            (130, C, "In this video", f"declared 2.55%, and new customers get {C['current']:.0f}", t0 + 0.3, (frm, fac, frm + 0.5)),
            (1000, L, "With lower rates", f"declared 1.5%, and new customers get {L['current']:.2f}", low, (low + 0.5,) * 3),
        )
    ):
        g = a * ap(t, s)
        txt(c, l1, x, 256, "s", 36, WHITE, g)
        txt(c, l2, x, 298, "r", 28, SOFT, g)
        e = out(P(t, s + 0.1, s + 0.8))
        known = ap(t, day) if j == 0 else 1  # the part that was promised shows in the whole
        if j == 0:
            rect(c, x, Y - q["pension"] * k * e, w, q["pension"] * k * e, TEAL, a * lerp(1, 0.22, known), 8)
        rect(c, x, Y - sure * k * e, w, sure * k * e, LIME, a * known, 8)
        g = a * (ap(t, day + 0.3) if j == 0 else ap(t, s + 0.4))
        lock(c, x + w / 2 - 66, Y - sure * k / 2 - 8, 34, INK, g)
        txt(c, eur(sure), x + w / 2 - 34, Y - sure * k / 2 + 6, "b", 50, INK, g)
        txt(c, "promised", x + w / 2, Y - sure * k / 2 + 52, "s", 30, INK, g, 0.5)
        # the rest: surplus in the savings, a factor above the promised one, and surplus on the pension itself
        base, yl = yb, yb - 12
        for v, col, l, s2 in (
            ((q["capital"] - q["V"]) * q["promised"] / 10_000, PURPLE, "surplus in his savings", when[0]),
            (q["capital"] * (q["applied"] - q["promised"]) / 10_000, TEAL, "a factor of 32, not 28", when[1]),
            (q["sur"], mix(PURPLE, WHITE, 0.45), "surplus on the pension", when[2]),
        ):
            if v < 0.01:
                continue
            g = a * ap(t, s2)
            rect(c, x, base - v * k + 3, w, v * k - 3, col, g, 4)
            ym = base - v * k / 2
            yl = min(yl, ym + 11)
            poly(c, [(x + w + 8, ym), (x + w + 24, ym), (x + w + 40, yl - 11)], col, g, 3)
            txt(c, f"+{eur(v)}", x + w + 52, yl, "b", 34, col, g)
            txt(c, l, x + w + 148, yl, "r", 29, WHITE, g)
            base, yl = base - v * k, yl - 42
        g = a * (ap(t, s + 0.5) if j == 0 else ap(t, hun))
        txt(c, f"{eur(q['pension'])} a month", x, Y - q["pension"] * k - 20, "b", 46, WHITE, g)
    g = a * ap(t, two)
    txt(c, "two thirds of his pension", 452, Y - sure * k / 2 - 4, "s", 32, LIME, g)
    txt(c, "was certain on the day he signed", 452, Y - sure * k / 2 + 36, "r", 28, SOFT, g)
    g = a * ap(t, low + 0.8)
    txt(c, "here, the promised factor", 1322, Y - sure * k / 2 - 4, "s", 32, LIME, g)
    txt(c, "of 28 is the one that counts", 1322, Y - sure * k / 2 + 36, "r", 28, SOFT, g)
    g = a * ap(t, flo)
    line(c, 96, yb, lerp(96, 1824, io(P(t, flo, flo + 0.9))), yb, LIME, a * P(t, flo, flo + 0.2), 6, [14, 12])
    txt(c, "the floor", 1824, yb + 42, "s", 32, LIME, g, 1)
    note = "The lower rates are delib’s own low scenarios. This contract with both of them is an added run."
    txt(c, note, 96, 966, "r", 24, MUTED, a * ap(t, low))


Y71 = {
    k: [sum(S[k][12 * i : 12 * i + 12]) for i in range(N // 12)]
    for k in ("prems", "incs", "db", "sv", "lump", "exp", "net")
}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    n = N // 12
    X0, BW, Z, kk = 196, 22.9, 366, 0.0315
    X = lambda i: X0 + i * BW
    t1, t2, t3, t4 = T("For seventeen", 0.2), T("and more"), T("At sixty-seven", -0.1), T("and then the", -0.1)
    tot, o, intr = T("In all", -0.1), T("and forty-five", -0.1), T("Interest", -0.1)
    line(c, X0, Z, X(n), Z, MUTED, q, 2)
    for v in (3, 0, -3, -6, -9):
        y = Z - v * 1000 * kk
        line(c, X0, y, X(n), y, LINE, q * (v != 0), 1.2)
        txt(c, f"{'−' if v < 0 else ''}€{abs(v)}k" if v else "0", X0 - 14, y + 8, "r", 24, MUTED, q, 1)
    for i in range(n):
        x, w = X(i) + 2, BW - 4
        g = lambda s, d, j=i: out(P(t, s + j * d, s + j * d + 0.5))
        h = Y71["prems"][i] * kk * (g(t1, 0.05) if i < NP else 0)
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        y = Z
        for v, col, e in (
            (Y71["exp"][i], RED, g(t1 + 0.1, 0.05) if i < NP else g(t4 + 0.1, 0.03, i - NP)),
            (Y71["sv"][i], PINK, g(t2, 0.05) if i < NP else 0),
            (Y71["db"][i], BLUE, g(t2 + 0.2, 0.05) if i < NP else 0),
            (Y71["lump"][i], PALE, out(P(t, t3 + 0.2, t3 + 0.9))),
            (Y71["incs"][i], TEAL, g(t4 + 0.1, 0.03, i - NP) if i >= NP else 0),
        ):
            v *= kk * e
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - (1 if v > 3 else 0)), col, a, 2 if v > 4 else 0)
            y += v
    x = X0
    for l, col, s in (
        ("Premiums", AMBER, t1),
        ("Expenses", RED, t1 + 0.3),
        ("To those who cancel", PINK, t2),
        ("On death", BLUE, t2 + 0.3),
        ("Lump sums", PALE, t3 + 0.1),
        ("Pensions", TEAL, t4 + 0.1),
    ):
        e = a * ap(t, s)
        rect(c, x, 216, 24, 24, col, e, 5)
        txt(c, l, x + 38, 238, "s", 29, WHITE, e)
        x += tw(l, "s", 29) + 96
    for g in (50, 67, 80, 90, 100, 110, 120):
        txt(c, str(g), X(g - 50) + BW / 2, 700, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 14, 700, "r", 24, MUTED, q, 1)
    g = a * ap(t, t3 + 0.5)
    txt(c, f"{eur(Y71['lump'][NP - 1])} to those who take the money", X(NP) + 16, Z + 9_000 * kk, "s", 29, PALE, g)
    g = a * ap(t, t4 + 0.5)
    txt(c, f"{eur(Y71['incs'][NP])} a year at first, and level for ten years", X(NP) + 16, Z + 78, "s", 29, TEAL, g)
    # the whole contract in two bars
    f = a * ap(t, tot)
    gin, gout = D["total"]["prems"], D["total"]["out"]
    x0, k = 430, 1170 / gout
    y1, y2, h = 764, 846, 62
    for l, v, y, s in (("In", gin, y1, tot), ("Out", gout, y2, o)):
        g = a * ap(t, s)
        txt(c, l, 96, y + 44, "s", 34, WHITE, f)
        txt(c, eur(v), x0 - 24, y + 45, "b", 40, WHITE, g, 1)
    x1, x2 = x0 + gin * k, x0 + gout * k
    rect(c, x0, y1, gin * k * out(P(t, tot, tot + 0.7)), h, AMBER, a, 5)
    e = out(P(t, o, o + 0.8))
    x = x0
    for name, col in (("incs", TEAL), ("sv", PINK), ("lump", PALE), ("exp", RED), ("db", BLUE)):
        v = D["total"][name]
        rect(c, x, y2, max(0, v * k * e - 2), h, col, a, 5)
        if v > 5000:
            txt(c, eur(v), x + 18, y2 + 42, "s", 31, INK, a * ap(t, o + 0.5))
        x += v * k * e
    g = a * ap(t, intr)
    hatch(c, x1 + 3, y1, x2 - x1 - 3, h, LIME, g)
    rect(c, x1 + 3, y1, x2 - x1 - 3, h, LIME, g, 5, 2.5)
    txt(c, eur(gout - gin), (x1 + x2) / 2, y1 + 42, "b", 33, LIME, g, 0.5)
    txt(c, "from interest", x2 + 18, y1 + 42, "s", 32, LIME, g)
    txt(c, "Projection[1]: expected amounts for one contract, by policy year, undiscounted", 96, 966, "r", 25, MUTED, q)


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
            ("RV_DE_S", "the model", "the model"),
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
    txt(c, "delib/products/klassische_rentenversicherung", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "choice"), ("The model", "model", "repeat"), ("The results", "thousand", "cash")],
)
