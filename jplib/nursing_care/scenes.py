"""Nursing Care explainer: the product, and the LTC_JP_S model of jplib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold=dict(count=0.7, steps=1.3, fates=0.5, lapse=1.4), gap=dict(thousand=2.3))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal policies in force that still pay it, purple care level 1 (the premiums stop),
# blue care level 2 (the lump sum), lime care level 3 (the yearly payments), red deaths, pink lapses, grey the insurer's costs.
D = film.data
G = D["G"]  # model point 1: male 60, 3,000,000 yen once and 600,000 yen a year; one value per policy month
N = D["n"]
AGE = {
    r["age"]: r for r in D["by_age"]
}  # by attained age: how many are in care, how many enter it, and one year's risk
PREM, LUMP, ANN = (
    12 * D["premium"],
    D["lump"],
    D["annuity"],
)  # yen: a year of premiums, the lump sum, one yearly payment
PAID, KEPT = D["total"]  # over the whole projection, as shipped and without lapses
YR = {
    k: [sum(G[k][i : i + 12]) for i in range(0, N, 12)] for k in ("prem", "exp", "cexp", "comm", "lump", "ann", "net")
}
YR["cost"] = [a + b + e for a, b, e in zip(YR["exp"], YR["cexp"], YR["comm"])]
YR["claim"] = [a + b for a, b in zip(YR["lump"], YR["ann"])]
LEVEL = (("Care level 1", PURPLE), ("Care level 2", BLUE), ("Care level 3", LIME))
yen = lambda v, d=0: f"{'−' if v < 0 else ''}¥{abs(v):,.{d}f}"
num = lambda v, d=0: f"{'−' if v < 0 else ''}{abs(v):,.{d}f}"


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def person(c, x, y, s, col, a=1.0, sw=0):
    """a head and shoulders, s = shoulder width, (x, y) = middle of the figure"""
    if a < 0.004:
        return
    circ(c, x, y - 0.42 * s, 0.27 * s, col, a, sw)
    p = skia.Path()
    p.moveTo(x - 0.5 * s, y + 0.62 * s)
    p.lineTo(x - 0.5 * s, y + 0.4 * s)
    p.cubicTo(x - 0.5 * s, y - 0.2 * s, x + 0.5 * s, y - 0.2 * s, x + 0.5 * s, y + 0.4 * s)
    p.lineTo(x + 0.5 * s, y + 0.62 * s)
    p.close()
    c.drawPath(p, pt(col, a, sw))


def dashbox(c, x, y, w, h, col, a, r=14, sw=3):
    if a > 0.004:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, [14, 11]))


def coin(c, x, y, r, col, a, fill=INK):
    circ(c, x, y, r, fill, a)
    circ(c, x, y, r, col, a, max(3, r * 0.09))
    txt(c, "¥", x, y + r * 0.38, "b", round(r * 1.06), col, a, 0.5)


def heart(c, x, y, s, col, a):
    """a heart, s = its width, (x, y) = its middle"""
    if a < 0.004:
        return
    p = skia.Path()
    p.moveTo(x, y + 0.46 * s)
    p.cubicTo(x - 0.62 * s, y + 0.04 * s, x - 0.52 * s, y - 0.44 * s, x - 0.24 * s, y - 0.44 * s)
    p.cubicTo(x - 0.1 * s, y - 0.44 * s, x - 0.02 * s, y - 0.34 * s, x, y - 0.24 * s)
    p.cubicTo(x + 0.02 * s, y - 0.34 * s, x + 0.1 * s, y - 0.44 * s, x + 0.24 * s, y - 0.44 * s)
    p.cubicTo(x + 0.52 * s, y - 0.44 * s, x + 0.62 * s, y + 0.04 * s, x, y + 0.46 * s)
    p.close()
    c.drawPath(p, pt(col, a))


def hall(c, x, y, s, col, a):
    """a town hall, s = its width, (x, y) = the middle of its base"""
    poly(
        c,
        [(x - s / 2, y - 0.58 * s), (x, y - 0.9 * s), (x + s / 2, y - 0.58 * s), (x - s / 2, y - 0.58 * s)],
        col,
        a,
        4,
    )
    for i in range(4):
        rect(c, x - 0.4 * s + i * 0.235 * s, y - 0.5 * s, 0.095 * s, 0.38 * s, col, a, 2)
    rect(c, x - s / 2, y - 0.08 * s, s, 0.08 * s, col, a, 2)


def hop(t, places, times, d=0.5, h=46):
    """where somebody is who hops from place to place, arriving at each at its time"""
    x, y = places[0]
    for (x0, y0), (x1, y1), s in zip(places, places[1:], times):
        v = P(t, s - d / 2, s + d / 2)
        if v > 0:
            x, y = lerp(x0, x1, io(v)), lerp(y0, y1, out(v)) - h * math.sin(math.pi * v)
    return x, y


def bend(c, p0, p1, lift, col, a, w=6, e=1.0):
    """an arrow along an arc that rises `lift` above the straight line, drawn up to fraction e"""
    if a < 0.004 or e <= 0.02:
        return
    f = lambda u: (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) - 4 * lift * u * (1 - u))
    pts = [f(j / 40 * e) for j in range(41)]
    an = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
    for v, z in ((INK, w + 8), (col, w)):
        poly(c, pts, v, a, z)
        for k in (2.55, -2.55):
            x, y = pts[-1]
            line(c, x, y, x + 20 * math.cos(an + k), y + 20 * math.sin(an + k), v, a, z)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
STAIR = [(1112, 176, ("Premiums", "stop")), (1364, 342, ("Lump", "sum")), (1616, 508, ("Yearly", "payments"))]


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    y0, w = 872, 236
    up = [T("pays when", -0.15), T("can no longer", -0.1), T("daily life", 0.1)]  # the person reaches each step
    q = a * ap(t, 0.3, 0.8)
    line(c, 1000, y0 + 3, 1852, y0 + 3, MUTED, q * 0.8, 3)
    for i, ((x, h, ls), (n, col)) in enumerate(zip(STAIR, LEVEL)):
        e = io(P(t, 0.5 + i * 0.22, 1.5 + i * 0.22))
        on = P(t, up[i], up[i] + 0.35)
        rect(c, x, y0 - h * e, w, h * e, mix(mix(PANEL, col, 0.45), col, on), q, 16)
        g = q * P(e, 0.75, 1) * lerp(0.75, 1, on)
        for j, s in enumerate(ls):
            txt(c, s, x + w / 2, y0 - h * e + 62 + j * 46, "b", 40, mix(WHITE, INK, on), g, 0.5)
        txt(c, n, x + w / 2, y0 + 50, "s", 32, col, q * ap(t, up[i]), 0.5)
    px, py = hop(t, [(1040, y0)] + [(x + w / 2, y0 - h) for x, h, _ in STAIR], up)
    person(c, px, py - 62, 92, WHITE, q)
    v = ap(t, 0.35, 0.8)
    txt(c, "Japan", 104, 316 + 26 * (1 - v), "s", 48, AMBER, a * v)
    for i, s in enumerate(("Nursing Care", "Insurance")):
        v = ap(t, 0.45 + i * 0.1, 0.8)
        txt(c, s, 93, 468 + i * 156 + 30 * (1 - v), "b", 146, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 742 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "jplib · LTC_JP_S", 104, 820 + 20 * (1 - v), "m", 32, MUTED, a * v)


# the seven grades, and the assessed care time a day that goes with each, in minutes: an index, not hours of real care
SCALE = [("1", 25, 32), ("2", 32, 50), ("1", 32, 50), ("2", 50, 70), ("3", 70, 90), ("4", 90, 110), ("5", 110, 132)]


def s_grades(c, t, a, t0):
    T = lambda w, d=0: at("grades", w, d)
    head(c, t, a, t0, "What it is", "Seven grades of care")
    q = a * ap(t, t0 + 0.2)
    pub, care, cash, need, town, given, sup, car, prv, bor, rea, pays = (
        T("public insurance", -0.1),
        T("It provides", 0.3),
        T("not cash", -0.05),
        T("Whoever needs"),
        T("by their city", -0.1),
        T("given one", -0.1),
        T("two support", -0.1),
        T("five care levels", -0.1),
        T("Private insurance", -0.1),
        T("borrows that", -0.1),
        T("When someone reaches"),
        T("it pays cash", 0.25),
    )
    # left: what each kind of insurance provides
    for y, tt, name, sub, on in (
        (236, pub, "Public insurance", "covers long-term care from age 40", 1 - 0.45 * P(t, prv, prv + 0.5)),
        (592, prv, "Private insurance", "uses the same grades", 1),
    ):
        f = a * ap(t, tt) * on
        card(c, 96, y, 620, 322, mix(LINE, WHITE, 0.55 if y > 500 else 0.2), f, 20)
        txt(c, name, 134, y + 66, "b", 44, WHITE, f)
        txt(c, sub, 134, y + 110, "r", 29, SOFT, f)
    f = a * ap(t, care) * (1 - 0.45 * P(t, prv, prv + 0.5))
    rect(c, 134, 374, 262, 150, INK, f, 16)
    rect(c, 134, 374, 262, 150, WHITE, f * 0.8, 16, 2.5)
    heart(c, 196, 450, 66, WHITE, f)
    txt(c, "Care", 250, 463, "b", 40, WHITE, f)
    f = a * ap(t, cash) * (1 - 0.45 * P(t, prv, prv + 0.5))
    dashbox(c, 416, 374, 262, 150, MUTED, f * 0.8, 16)
    coin(c, 478, 449, 33, MUTED, f * 0.8)
    txt(c, "Cash", 532, 463, "b", 40, MUTED, f)
    line(c, 436, 449, 658, 449, SOFT, f * P(t, cash + 0.15, cash + 0.4), 4) if t > cash + 0.15 else None
    f = a * ap(t, pays)
    e = ap(t, pays, 0.45)
    rect(c, 134, 730, 544, 150, BLUE, f, 16)
    coin(c, 206, 805, 42 * (1 + 0.25 * (1 - e)), WHITE, f, mix(BLUE, INK, 0.55))
    txt(c, "Cash", 272, 798, "b", 46, INK, f)
    txt(c, "from a set grade on", 272, 840, "s", 30, INK, f)
    # right: the scale
    X0, PW, CW, Y0, K = 806, 146, 128, 846, 4.5
    f = a * ap(t, need)
    person(c, 846, 322, 62, WHITE, f)
    g = a * ap(t, town)
    arrow(c, 894, 322, 960, 322, SOFT, g, 4, P(t, town, town + 0.3))
    hall(c, 1018, 356, 80, WHITE, g)
    txt(c, "City or town", 1078, 322, "b", 34, WHITE, g)
    txt(c, "assesses the need for care", 1078, 360, "r", 27, SOFT, g)
    line(c, X0 - 8, Y0 + 3, X0 + 7 * PW - 10, Y0 + 3, MUTED, a * ap(t, given), 2)
    hit = T("a set grade", 0.15)
    for i, (n, lo, hi) in enumerate(SCALE):
        s = sup + i * 0.22 if i < 2 else car + (i - 2) * 0.13
        e = out(P(t, s, s + 0.5))
        x = X0 + i * PW
        reach = P(t, hit + 0.05 + (i - 3) * 0.08, hit + 0.4 + (i - 3) * 0.08) if i > 2 else 0
        col = mix(SOFT, BLUE, reach)
        glow = P(t, bor, bor + 0.5)
        rect(c, x, Y0 - hi * K * e, CW, hi * K * e, col, a * lerp(0.2, 0.34, reach), 10)
        rect(c, x, Y0 - hi * K * e, CW, (hi - lo) * K * e, col, a * lerp(0.8, 1, max(glow, reach)), 10)
        rect(c, x + 1, Y0 - hi * K, CW - 2, hi * K, LINE, q * 0.8 * (1 - P(e, 0, 0.5)), 10, 2)
        g = a * P(e, 0.6, 1)
        txt(c, f"{lo}–{hi}" if i < 6 else "110+", x + CW / 2, Y0 - (lo + hi) / 2 * K + 9, "s", 25, INK, g, 0.5)
        txt(c, n, x + CW / 2, Y0 + 44, "b", 36, WHITE, g, 0.5)
    for i0, i1, s, l in ((0, 1, sup, "Support levels"), (2, 6, car, "Care levels")):
        f = a * ap(t, s + 0.3)
        xa, xb = X0 + i0 * PW, X0 + i1 * PW + CW
        line(c, xa, Y0 + 62, xb, Y0 + 62, SOFT, f, 2.5)
        txt(c, l, (xa + xb) / 2, Y0 + 96, "s", 29, SOFT, f, 0.5)
    txt(
        c,
        "In the columns: assessed care time a day in minutes, an index. Source: Ministry of Health, Labour and Welfare",
        1824,
        980,
        "r",
        21,
        MUTED,
        a * ap(t, car + 0.5),
        1,
    )
    pipe(c, [(798, 805), (716, 805)], t, WHITE, a * ap(t, bor), 2, 0.9, 6)
    # the person reaches a set grade
    top = [Y0 - hi * K for _, _, hi in SCALE]
    px, py = hop(
        t,
        [(770, Y0)] + [(X0 + i * PW + CW / 2, top[i]) for i in range(4)],
        [hit - 1.05 + i * 0.35 for i in range(4)],
        0.3,
        26,
    )
    person(c, px, py - 44, 64, WHITE, a * ap(t, rea - 0.35))
    f = a * ap(t, hit + 0.1)
    txt(c, "a set grade", X0 + 3 * PW + CW / 2, top[3] - 108, "b", 32, WHITE, f, 0.5)


NEED = [("No care needed", 524, TEAL)] + [(n, y, col) for (n, col), y in zip(LEVEL, (440, 356, 272))]


def s_ladder(c, t, a, t0):
    T = lambda w, d=0: at("ladder", w, d)
    head(c, t, a, t0, "How it works", "A ladder of benefits")
    txt(c, "Example policy: man, 60", 1824, 142, "r", 32, SOFT, a * ap(t, T("a man of")), 1)
    q = a * ap(t, t0 + 0.2)
    X = lambda g: 340 + (g - 60) * 42.3
    rungs, one, two, three = T("like a ladder", -0.2), T("one, his", -0.1), T("two, he", -0.1), T("three, yearly", -0.1)
    stop, good, lump, once, ann, six, lives, tenth, ends = (
        T("premiums stop"),
        T("for good"),
        T("he receives"),
        T("once."),
        T("payments begin"),
        T("six hundred"),
        T("as long as he"),
        T("tenth payment", 0.1),
        T("contract ends", -0.1),
    )
    g = month_at(
        t,
        [
            (t0 + 1.0, 60),
            (one, 80),
            (good + 0.4, 80),
            (two, 82),
            (once + 0.3, 82),
            (three, 84),
            (lives - 0.3, 84),
            (tenth, 93.6),
        ],
    )
    # the rungs, and the course of one life over them
    for i, (n, y, col) in enumerate(NEED):
        f = a * ap(t, t0 + 0.4 if i == 0 else rungs + i * 0.22)
        line(c, 340, y, 1824, y, LINE, f, 2)
        txt(c, n, 96, y + 9, "s", 28, col, f)
    when = (60, 80, 82, 84, 99)  # the age at which he reaches each rung
    for i, s in enumerate((t0, one, two, three)):
        (_, y, col), x = NEED[i], X(when[i])
        if t < s or g < when[i]:
            continue
        e = io(P(t, s, s + 0.4)) if i else 1
        if i:
            line(c, x, NEED[i - 1][1], x, lerp(NEED[i - 1][1], y, e), col, a, 7)
        if e == 1:
            line(c, x, y, X(min(g, when[i + 1])), y, col, a * ap(t, t0 + 0.8), 7)
    py = 524 - 84 * sum(io(P(t, s, s + 0.4)) for s in (one, two, three))
    person(c, X(g), py - 44, 58, WHITE, a * ap(t, t0 + 0.7))
    for s, g_, y, l, col in (
        (stop, 80, 440, "Premiums stop, for good", PURPLE),
        (lump + 0.3, 82, 356, "¥3,000,000, once", BLUE),
        (six, 84, 272, "¥600,000 a year while he lives, up to ten times", LIME),
    ):
        txt(c, l, X(g_) - 46, y - 16, "b", 36, col, a * ap(t, s), 1)
    # the money, to scale
    Z, K = 852, 236 / LUMP
    bw = 38
    txt(c, "He receives", 96, 748, "s", 28, WHITE, q)
    txt(c, "He pays", 96, Z + 17, "s", 28, AMBER, q)
    line(c, 340, Z, 1824, Z, MUTED, q, 2)
    for i in range(34):
        x = X(60 + i) + 2
        e = P(g, 60 + i, 60.6 + i)
        if i < 20:
            rect(c, x, Z + 3, bw, PREM * K * e, AMBER, a, 3)
        else:
            rect(c, x, Z + 3, bw, PREM * K, PURPLE, a * 0.22 * e, 3)
            rect(c, x + 1, Z + 4, bw - 2, PREM * K - 2, PURPLE, a * e, 3, 2)
    txt(c, "¥138,000 a year", X(60), Z + 54, "s", 30, AMBER, a * ap(t, t0 + 1.4))
    txt(c, "nothing more to pay", X(80) + 2, Z + 54, "s", 30, PURPLE, a * ap(t, good))
    e = out(P(t, lump, lump + 0.7))
    rect(c, X(82) + 2, Z - 236 * e, bw, 236 * e, BLUE, a, 6)
    txt(c, "¥3,000,000", X(82) - 14, Z - 236 + 34, "b", 42, BLUE, a * ap(t, lump + 0.3), 1)
    for i in range(10):  # the first payment comes at once, the others a year apart
        e = P(g, 84 + i - 0.35, 84 + i) if i else out(P(t, ann, ann + 0.5))
        h = ANN * K * e
        rect(c, X(84 + i) + 2, Z - h, bw, h, LIME, a, 6)
        txt(c, str(i + 1), X(84 + i) + 21, Z - h / 2 + 9, "b", 24, INK, a * P(e, 0.6, 1), 0.5)
    txt(c, "¥600,000 each", X(84) + 2, Z - ANN * K - 24, "b", 42, LIME, a * ap(t, six))
    for v in range(60, 95, 5):
        txt(c, str(v), X(v) + 21, 950, "r", 24, MUTED, q, 0.5)
    txt(c, "age", 322, 950, "r", 24, MUTED, q, 1)
    f = a * ap(t, ends)
    x = X(94) + 1
    line(c, x, 288, x, Z + 24, WHITE, f, 3, [9, 9])
    txt(c, "The contract ends", x - 18, 640, "b", 36, WHITE, f, 1)
    txt(
        c,
        "One possible course: the ages are an illustration. The amounts are drawn to scale.",
        96,
        986,
        "r",
        22,
        MUTED,
        q,
    )


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "How it works", "A level premium")
    q = a * ap(t, t0 + 0.2)
    pay, never, six, more, late, less, so, pays, novalue, stops, dies, back = (
        T("eleven thousand", -0.1),
        T("the price never", -0.1),
        T("In his sixties"),
        T("that is more", 0.1),
        T("From eighty", -0.1),
        T("it is less"),
        T("So the early"),
        T("pay for the late"),
        T("But there is no", 0.2),
        T("If he stops"),
        T("or dies"),
        T("nothing comes"),
    )
    X = lambda g: 226 + (g - 60) * 33.6
    Y = lambda v: 880 - v / 1000 * 1.28
    bw = 28
    for v in range(0, 401, 100):
        line(c, 226, Y(v * 1000), X(91) - 4, Y(v * 1000), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, yen(v * 1000), 208, Y(v * 1000) + 8, "r", 23, MUTED, q, 1)
    for g in range(60, 91, 5):
        txt(c, str(g), X(g) + bw / 2, 918, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X(91) - 4, 950, "r", 23, MUTED, q, 1)
    f = a * ap(t, pay)
    txt(c, "¥11,500 a month", 226, 296, "b", 58, AMBER, f)
    txt(c, "¥138,000 a year, for life", 228, 342, "r", 31, SOFT, a * ap(t, never))
    d = io(P(t, never, never + 1.2))
    for i in range(31):
        r = AGE[60 + i]
        s = six + i * 0.07 if i < 20 else late + (i - 20) * 0.09
        e = out(P(t, s, s + 0.6))
        x = X(60 + i)
        h1, h2 = r["lump"] * e, r["ann"] * e
        rect(c, x, Y(h1), bw, Y(0) - Y(h1), BLUE, a, 4)
        rect(c, x, Y(h1 + h2), bw, Y(h1) - Y(h1 + h2) - (1.5 if h1 > 9000 else 0), LIME, a, 4)
        if i < 20:
            hatch(c, x, Y(PREM), bw, Y(h1 + h2) - Y(PREM) - 2, AMBER, a * ap(t, more + i * 0.02) * 0.95)
    if d > 0.003:
        line(c, 226, Y(PREM), lerp(226, X(91) - 4, d), Y(PREM), AMBER, a, 6)
    txt(c, "Premium", X(60), Y(PREM) - 16, "s", 30, AMBER, a * P(d, 0.2, 0.5))
    f = a * ap(t, more + 0.2)
    rect(c, X(64.4), Y(81000), 218, 50, INK, f * 0.86, 12)
    txt(c, "Paid ahead", X(64.4) + 109, Y(81000) + 37, "b", 34, AMBER, f, 0.5)
    f = a * ap(t, six + 0.5)
    txt(c, "One year’s risk", 690, 262, "s", 30, WHITE, f)
    rect(c, 690, 283, 22, 22, BLUE, f, 5)
    txt(c, "lump sum", 722, 303, "r", 27, SOFT, f)
    rect(c, 690, 319, 22, 22, LIME, f, 5)
    txt(c, "yearly payments", 722, 339, "r", 27, SOFT, f)
    # what was paid ahead goes to the late years
    bend(
        c, (X(70.4), Y(90000)), (X(84.2), Y(196000)), 118, AMBER, a * ap(t, so, 0.3), 6, io(P(t, so + 0.1, pays + 0.5))
    )
    # two ages, then what happens without a claim
    z = P(t, novalue - 0.35, novalue)
    for i, (g_, s, l) in enumerate(((65, more, "Paid ahead"), (85, less, "Short by"))):
        f = a * ap(t, s) * (1 - z)
        y = 240 + i * 344
        v = AGE[g_]["lump"] + AGE[g_]["ann"]
        col = AMBER if i == 0 else WHITE
        card(c, 1330, y, 494, 316, mix(LINE, col, 0.7), f, 20)
        txt(c, f"At age {g_}", 1366, y + 60, "b", 38, WHITE, f)
        for j, (n, s_, cl) in enumerate((("Premium", PREM, AMBER), ("One year’s risk", v, WHITE))):
            txt(c, n, 1366, y + 118 + j * 50, "r", 28, SOFT, f)
            txt(c, yen(s_), 1788, y + 118 + j * 50, "s", 31, cl, f, 1)
        line(c, 1366, y + 196, 1788, y + 196, LINE, f, 2)
        txt(c, l, 1366, y + 262, "s", 33, col, f)
        txt(c, yen(abs(PREM - v)), 1788, y + 268, "b", 48, col, f, 1)
    f = a * ap(t, novalue)
    card(c, 1330, 240, 494, 660, LINE, f, 20)
    txt(c, "No cash value", 1366, 304, "b", 42, WHITE, f)
    for y, s, ls in ((338, stops, ("If he stops paying",)), (606, dies, ("If he dies without", "needing care"))):
        g = a * ap(t, s)
        for j, l in enumerate(ls):
            txt(c, l, 1366, y + 42 + j * 38, "r", 31, SOFT, g)
        y1 = y + 62 + 38 * (len(ls) - 1)
        g = a * ap(t, back + (0 if y < 400 else 0.15))
        dashbox(c, 1366, y1, 422, 140, SOFT, a * ap(t, s) * 0.8)
        txt(c, "¥0", 1577, y1 + 94, "b", 70, WHITE, g, 0.5)
    txt(
        c,
        "One year’s risk: the model’s chance of reaching care levels 2 and 3 at that age × what each pays, before expenses",
        226,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, six + 0.5),
    )


CSVS = [
    ("model_point_table", "who is insured, and for how much"),
    ("prevalence_table", "how many need care, by age"),
    ("grade_share_table", "how they split between the grades"),
    ("mort_table", "the chance of dying, by age"),
    ("lapse_table", "how many stop paying, by year"),
]
POINTS = [
    (1, "Man, 60", "the policy we just met"),
    (2, "Woman, 55", "the same benefits for ¥12,700"),
    (5, "Woman, 65", "yearly payments stop on recovery"),
    (6, "Man, 60", "with extra cover for dementia"),
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "LTC_JP_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 464, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.12, da + 0.55 + i * 0.12))
        y = 292 + i * 118
        card(c, 96, y, 440, 98, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 42, "m", 25, WHITE, f)
        txt(c, l, 120, y + 76, "r", 23, MUTED, f)
        pipe(
            c,
            [(538, y + 49), (604, y + 49), (680, 577)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 680, 477, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 815, 561, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 815, 615, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(950, 577), (1050, 577)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1050, 477, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1195, 561, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1195, 615, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(POINTS):
        f = a * ap(t, pj + 0.5 + i * 0.22)
        y = 226 + i * 180
        pipe(c, [(1340, 577), (1382, 577), (1382, y + 81), (1424, y + 81)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1424, y, 400, 162, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1450, y + 44, "M", 25, WHITE, f)
        txt(c, l1, 1798, y + 44, "s", 26, TEAL, f, 1)
        txt(c, l2, 1450, y + 84, "r", 22, SOFT, f)
        m = P(t, mo, mo + 2.0) * 24
        for j in range(24):
            rect(c, 1450 + j * 14.6, y + 112, 10.4, 24, mix(LINE, TEAL, clamp(m - j)), f, 3)


_r = np.random.default_rng(4)
SICK = [set(int(v) for v in _r.choice(100, k, replace=False)) for k in (4, 31)]  # who has a grade in each hundred


def s_count(c, t, a, t0):
    T = lambda w, d=0: at("count", w, d)
    head(c, t, a, t0, "The model", "How likely is care?")
    gov, y1, n1, y2, n2, cur, spl, half, two = (
        T("The government"),
        T("Between sixty"),
        T("about four", 0.1),
        T("From seventy"),
        T("thirty-one", -0.1),
        T("draws a curve", -0.1),
        T("splits it", -0.1),
        T("About half"),
        T("level two"),
    )
    for k, (s, s1, l, n) in enumerate(((y1, n1, "Age 65 to 74", 4), (y2, n2, "Age 75 and over", 31))):
        f = a * ap(t, gov + k * 0.2)
        x0 = 96 + k * 420
        txt(c, l, x0, 268, "s", 32, WHITE, f * lerp(0.5, 1, ap(t, s)))
        for i in range(100):
            x, y = x0 + 17 + i % 10 * 38, 318 + i // 10 * 42
            j = sorted(SICK[k]).index(i) if i in SICK[k] else -1
            on = P(t, s1 + j * 0.9 / n, s1 + j * 0.9 / n + 0.2) if j >= 0 else 0
            person(c, x, y, 26, mix(DIM, WHITE, on), f * lerp(0.55, 1, on))
        txt(c, f"{n} in 100", x0, 788, "b", 56, WHITE, a * ap(t, s1 + 0.3))
    f = a * ap(t, gov + 0.3)
    txt(c, "People with a grade, 31 March 2024", 96, 848, "r", 29, SOFT, f)
    txt(c, "Source: Ministry of Health, Labour and Welfare", 96, 884, "r", 22, MUTED, f)
    # the curve through the two figures, and its split
    X = lambda g: 1040 + (g - 60) * 19.2
    Y = lambda v: 866 - v * 560
    f = a * lerp(0.35, 1, ap(t, cur - 0.2)) * ap(t, t0 + 0.4)
    for v in (0, 0.25, 0.5, 0.75, 1):
        x = 1440 if v == 1 else 1040  # the top line leaves room for the key
        line(c, x, Y(v), 1808, Y(v), LINE if v else MUTED, f, 1.5 if v else 2)
        txt(c, f"{v:.0%}", 1024, Y(v) + 8, "r", 23, MUTED, f, 1)
    for g in range(60, 101, 10):
        txt(c, str(g), X(g), 904, "r", 24, MUTED, f, 0.5)
    txt(c, "age", 1808, 936, "r", 23, MUTED, f, 1)
    P_ = D["published"]
    dots = [(P_["prev_age_low"], P_["prev_rate_low"]), (P_["prev_age_high"], P_["prev_rate_high"])]
    L = [(g, AGE[g]["prev"]) for g in range(60, 101)]
    k = io(P(t, cur + 0.2, cur + 1.7)) * 40
    rows = [("Any grade", 1.0, WHITE, cur)] + [
        (f"{n} or above", D["share"][g], col, spl + 0.1 + i * 0.3)
        for i, ((n, col), g) in enumerate(zip(LEVEL, D["share"]))
    ]
    for i, (n, sh, col, s) in enumerate(rows):
        m = k if i == 0 else io(P(t, s, s + 1.0)) * 40
        pts = [(X(g), Y(v * sh)) for g, v in L]
        g_ = a * ap(t, s, 0.2)
        if i:
            area(c, pts[: int(m) + 1], [(x, Y(0)) for x, _ in pts[: int(m) + 1]], col, g_ * 0.13)
        poly(c, pts[:23], col, g_, 6, clamp(m / 22))
        if m > 22:
            poly(c, pts[22:], col, g_, 6, (m - 22) / 18, [2, 13])
        y = 250 + i * 42
        on = i == 2 and t > half
        f = a * ap(t, s)
        line(c, 1062, y, 1098, y, col, f, 6)
        txt(c, n, 1114, y + 10, "b" if on else "s", 29, col if on else WHITE, f)
    for (g, v), s, l in zip(dots, (n1, n2), ("4 in 100", "31 in 100")):
        f = a * ap(t, max(s + 0.5, 0))
        circ(c, X(g), Y(v), 11, INK, f)
        circ(c, X(g), Y(v), 11, WHITE, f, 5)
        txt(c, l, X(g) - 20, Y(v) - 20, "s", 27, WHITE, f, 1)
    f = a * ap(t, half)
    v = AGE[90]["prev"]
    e = io(P(t, half, half + 0.6))
    line(c, X(90), Y(0), X(90), Y(v * e), WHITE, f, 4)
    e = io(P(t, two - 0.3, two + 0.3))
    line(c, X(90), Y(0), X(90), Y(v * D["share"]["care2"] * e), BLUE, a * P(t, two - 0.3, two - 0.1), 12)
    f = a * ap(t, two)
    rect(c, X(90) - 128, Y(0.19) - 34, 110, 46, INK, f * 0.8, 10)
    txt(c, "half", X(90) - 73, Y(0.19), "b", 36, BLUE, f, 0.5)
    txt(
        c,
        "The two figures stand at 70 and 82, about the average age of each group. Above 82, the curve is the model’s assumption.",
        1824,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, cur + 0.8),
        1,
    )


def s_flow(c, t, a, t0):
    T = lambda w, d=0: at("flow", w, d)
    head(c, t, a, t0, "The model", "From a count to a flow")
    q = a * ap(t, t0 + 0.2)
    inn, ent, tank_, lev_, flow, drain, sooner, both, rise, dr, s70, s70n, s90, s90n, thr, up = (
        T("how many people"),
        T("how many enter"),
        T("Think of"),
        T("The count is"),
        T("People flow in"),
        T("and drain out"),
        T("die sooner"),
        T("So the flow in"),
        T("the rise"),
        T("the drain.", 0.1),
        T("At seventy", -0.1),
        T("about half a"),
        T("At ninety", -0.1),
        T("more than eleven", -0.1),
        T("three quarters"),
        T("only makes up"),
    )
    g = month_at(
        t,
        [(both, 80), (rise, 80), (rise + 0.7, 81), (s70 - 0.1, 81), (s70 + 0.8, 70), (s90 - 0.1, 70), (s90 + 1.6, 90)],
    )
    k = min(int(g), 99)
    lv = lerp(AGE[k]["level2"], AGE[k + 1]["level2"], g - k)
    x, y, w, h, K = 250, 356, 400, 484, 1200  # the tank, and its pixels per unit of the share in care
    f = a * ap(t, tank_ - 0.4)
    txt(c, "Age", 1700, 142, "r", 34, MUTED, f, 1)
    txt(c, str(k), 1824, 146, "b", 72, WHITE, f, 1)
    wet = P(t, lev_ - 0.7, lev_ + 0.5)
    c.save()
    c.translate(
        430 * (1 - io(P(t, both - 0.6, both + 0.3))), 0
    )  # it stands in the middle until the right half is needed
    tank(c, x, y, w, h, lv * K * io(wet), t, q, BLUE)
    for i in range(12):  # the people in care, who then become the level of the tank
        s = inn + 0.05 + i * 0.05
        person(c, x + 62 + i % 4 * 92, y + h - 48 - i // 4 * 84, 58, WHITE, a * ap(t, s, 0.3) * (1 - wet))
    e = a * ap(t, ent) * (1 - ap(t, tank_ + 0.5))
    for i in range(3):
        u = (t * 0.42 + i / 3) % 1
        person(c, 110 + 230 * u, 300, 50, WHITE, e * min(1, math.sin(math.pi * u) * 2.2))
    txt(c, "?", 372, 322, "b", 76, AMBER, e)
    f = a * ap(t, inn + 0.3)
    txt(c, "People in care", x + w / 2, 888, "s", 32, WHITE, f, 0.5)
    txt(c, "at care level 2 or above, of everyone that age", x + w / 2, 926, "r", 25, SOFT, a * ap(t, lev_), 0.5)
    top = y + h - lv * K
    f = a * ap(t, lev_ + 0.2)
    txt(c, f"{lv:.1%}", x + w - 30, top - 26, "b", 58, WHITE, f, 1)
    f = a * ap(t, flow)
    pipe(c, [(96, 300), (x + 90, 300), (x + 90, top - 6)], t, BLUE, f, 7, 0.5, 10)
    txt(c, "come to need care", 96, 268, "s", 31, BLUE, f)
    f = a * ap(t, drain)
    pipe(c, [(x + w + 2, 814), (748, 814), (748, 944)], t, RED, f, 5, 0.6, 10)
    txt(c, "those in care", x + w + 20, 752, "s", 31, RED, a * ap(t, sooner - 0.7))
    txt(c, "die sooner", x + w + 20, 788, "s", 31, RED, a * ap(t, sooner - 0.7))
    if rise - 0.1 < t < s70:  # what one year adds
        e = a * ap(t, rise) * (1 - P(t, s70 - 0.3, s70))
        h0 = y + h - AGE[80]["level2"] * K
        rect(c, x + 3, top, w - 6, h0 - top, WHITE, e * 0.85)
        txt(c, "the rise", x + w + 20, (h0 + top) / 2 + 10, "s", 31, WHITE, e)
    c.restore()
    # the flow in is the sum of the two
    X0 = 1000
    cols = (
        (X0, 232, "Flow in", "new, each year", WHITE, both),
        (X0 + 296, 232, "The rise", "in the count", BLUE, rise),
        (X0 + 592, 232, "The drain", "extra deaths", RED, dr),
    )
    for i, (x1, w1, l1, l2, col, s) in enumerate(cols):
        f = a * ap(t, s - 0.1)
        rect(c, x1, 236, w1, 124, mix(PANEL, col, 0.0 if i == 0 else 0.3), f, 16)
        rect(c, x1, 236, w1, 124, col, f, 16, 3)
        txt(c, l1, x1 + w1 / 2, 290, "b", 38, WHITE, f, 0.5)
        txt(c, l2, x1 + w1 / 2, 330, "r", 24, SOFT, f, 0.5)
        if i:
            txt(c, "=+"[i - 1], x1 - 32, 314, "b", 50, WHITE, f, 0.5)
    # and by age
    X = lambda g_: 1000 + (g_ - 60) * 24.3
    Y = lambda v: 904 - v * 3500
    f = a * ap(t, s70 - 0.2)
    txt(c, "Chance of reaching care level 2 within a year", X0, 428, "s", 30, WHITE, f)
    for v in (0, 0.05, 0.1):
        line(c, X(60) - 4, Y(v), X(91), Y(v), LINE if v else MUTED, f, 1.5 if v else 2)
        txt(c, f"{v:.0%}", X(60) - 16, Y(v) + 8, "r", 23, MUTED, f, 1)
    for g_ in range(60, 91, 5):
        txt(c, str(g_), X(g_) + 9.5, 940, "r", 24, MUTED, f, 0.5)
    for g_ in range(60, 91):
        r = AGE[g_]
        s = s70 + 0.1 + (g_ - 60) * 0.04 if g_ <= 70 else s90 + (g_ - 70) * 0.035
        e = out(P(t, s, s + 0.5))
        hot = P(t, up - 0.2, up + 0.3)
        rect(c, X(g_), Y(r["drain"] * e), 19.5, r["drain"] * 3500 * e, RED, a, 3)
        rect(c, X(g_), Y((r["drain"] + r["rise"]) * e) - 1, 19.5, r["rise"] * 3500 * e, BLUE, a * (1 - 0.45 * hot), 3)
    f = a * ap(t, s70n)
    txt(c, "0.5%", X(70) + 10, Y(AGE[70]["enter"]) - 20, "b", 40, WHITE, f, 0.5)
    f = a * ap(t, s90n + 0.1)
    txt(c, "11.6%", X(90) + 21, Y(AGE[90]["enter"]) - 20, "b", 46, WHITE, f * P(t, s90 + 0.9, s90 + 1.2), 1)
    f = a * ap(t, thr)
    brace(c, X(91) + 14, Y(AGE[90]["drain"]), Y(0), RED, f, 4)
    txt(c, "¾", X(91) + 26, Y(AGE[90]["drain"] / 2) + 16, "b", 46, RED, f)
    txt(
        c,
        "Before 65, the public scheme covers sixteen listed diseases only, so the model takes a fifth of the rate.",
        1824,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, s70 + 0.6),
        1,
    )


T300 = 300  # the month that is taken apart: twenty-five years on, for a thousand policies
V = {k: 1000 * v[T300] for k, v in G.items() if k != "pif"}
IF_ = [1000 * v for v in G["pif"]] + [0.0]
COSTS = V["exp"] + V["cexp"] + V["comm"]
STEPS = [
    (
        "premiums(300)",
        f"{V['act']:.2f} policies still paying × ¥11,500",
        V["prem"],
        AMBER,
        ("month", "Eighty-eight"),
        0,
    ),
    (
        "expenses, claim_expenses, commissions",
        "running the policies, handling claims, commission",
        -COSTS,
        MUTED,
        ("steps", "Running costs"),
        0,
    ),
    (
        'claims(300, "LUMP")',
        f"{V['lump'] / LUMP:.2f} just reached care level 2 × ¥3,000,000",
        -V["lump"],
        BLUE,
        ("steps", "lump sums"),
        0,
    ),
    (
        'claims(300, "ANNUITY")',
        f"{V['due']:.2f} yearly payments due × ¥600,000",
        -V["ann"],
        LIME,
        ("steps", "and the yearly"),
        0,
    ),
    (
        "pols_death(300)",
        f"{V['dead_act'] / (V['act'] - V['nW']):.2%} of those who pay, {V['dead_care'] / (V['W'] + V['nW']):.2%} of those in care",
        V["dead"],
        RED,
        ("steps", "Next come"),
        2,
    ),
    (
        "pols_lapse(300)",
        "3% a year, only among those who still pay",
        V["lapsed"],
        PINK,
        ("steps", "Then the lapses"),
        2,
    ),
    ("pols_term(300)", "the tenth payment made", V["tenth"], LIME, ("steps", "And any contract"), 2),
    ("pols_if(301)", "left for the next month", IF_[T300 + 1], TEAL, ("steps", "ends."), 2),
]
_r = np.random.default_rng(6)
LEFT = [int(v) for v in _r.choice(1000, 126, replace=False)]  # which of the thousand dots are still there
# the seat of each of the 126: 88 still pay, then 11 at care level 1, 10 at level 2 and 17 at level 3 or above
SEAT = [(1208 + i % 22 * 27.6, 366 + i // 22 * 27.6, TEAL) for i in range(88)]
SEAT += [(1208 + i * 27.6, 566, PURPLE) for i in range(11)]
SEAT += [(1228 + i * 27.6, 670, BLUE) for i in range(10)]
SEAT += [(1248 + i * 27.6, 774, LIME) for i in range(17)]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    tak, yrs, left, pay, care = T("Take a"), T("twenty-five"), T("A hundred and"), T("Eighty-eight"), T("The other")
    txt(c, "Projection[1], t = 300, × 1,000 policies", 1824, 96, "m", 27, MUTED, a * ap(t, yrs), 1)
    on = [at(*s[4], -0.1) for s in STEPS]
    on[7] += 0.45
    for i, (n, l, v, col, _, dp) in enumerate(STEPS):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 7 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.36, 1, h)
        y = 226 + i * 91
        card(c, 96, y, 1020, 80, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 140, y + 40, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 140, y + 49, "s", 25, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 184, y + 35, "M", 26, WHITE, f)
        txt(c, l, 184, y + 65, "r", 23, SOFT, f)
        txt(c, num(v, dp), 1090, y + 54, "b", 40, SOFT if col == MUTED else col, f * h, 1)
    # a thousand policies, and who is left of them
    f = a * ap(t, tak)
    txt(c, "1,000 policies", 1170, 262, "s", 30, SOFT, f * (1 - P(t, left, left + 0.3)))
    txt(c, "After 25 years: 126 left", 1170, 262, "s", 30, WHITE, a * ap(t, left))
    gone = P(t, yrs, left)
    rr = (i * 0.618 % 1 for i in range(1000))
    where = {d: k for k, d in enumerate(LEFT)}
    boxes = (
        (1170, 284, 654, 184, TEAL, "Still paying", "88", pay),
        (1170, 484, 654, 344, PURPLE, "In care, and paying nothing", "38", care),
        (1190, 588, 614, 222, BLUE, "Lump sum received", "27", care + 0.35),
        (1210, 692, 574, 104, LIME, "Yearly payments", "17", care + 0.6),
    )
    for x, y, w, h, col, l, n, s in boxes:
        f = a * ap(t, s)
        card(c, x, y, w, h, col, f, 16, mix(INK, col, 0.07))
    for i, u in enumerate(rr):
        x, y = 1178 + i % 40 * 16.3, 292 + i // 40 * 16.3 + 24
        e = a * ap(t, tak + 0.05 + (i % 40 + i // 40) * 0.008, 0.3)
        if i in where:
            k = where[i]
            sx, sy, col = SEAT[k]
            s = (pay if k < 88 else care) - 0.15 + (k % 22) * 0.012
            m = io(P(t, s, s + 0.7))
            hit = P(t, on[4], on[4] + 0.3) if k in (37, 108) else 0  # somebody dies, one who pays and one in care
            z = lerp(6, 9.5, m) + 3 * hit * (1 - P(t, on[4] + 0.3, on[4] + 1.2))
            circ(c, lerp(x, sx, m), lerp(y, sy, m), z, mix(mix(TEAL, col, m), RED, hit), e)
        else:
            g = clamp((gone - u * 0.8) / 0.2)
            circ(c, x, y, lerp(6, 3.5, g), mix(TEAL, DIM, g), e * lerp(1, 0.5, g) * (1 - P(t, pay - 0.5, pay)))
    for x, y, w, h, col, l, n, s in boxes:
        f = a * ap(t, s)
        txt(c, l, x + 26, y + 41, "s", 26, col, f)
        txt(c, n, x + w - 22, y + 46, "b", 40, WHITE, f, 1)
    for s, x, y, l, col in (
        (on[2], 1716, 630, f"{V['nL']:.2f} new", BLUE),
        (on[3], 1712, 734, f"{V['due']:.2f} due", LIME),
        (on[4], 1732, 326, f"{V['dead_act']:.2f} die", RED),
        (on[4] + 0.5, 1732, 526, f"{V['dead_care']:.2f} die", RED),
        (on[5], 1604, 326, f"{V['lapsed']:.2f} lapse", PINK),
        (on[6], 1583, 734, f"{V['tenth']:.2f} end", LIME),
    ):
        f = a * ap(t, s)
        w = tw(l, "s", 22) + 24
        rect(c, x - w, y - 25, w, 34, mix(INK, col, 0.22), f, 17)
        rect(c, x - w, y - 25, w, 34, col, f, 17, 2)
        txt(c, l, x - w / 2, y, "s", 22, WHITE, f, 0.5)
    # the month's money, to scale
    x0, k = 1236, 588 / (COSTS + V["lump"] + V["ann"])
    f = a * ap(t, on[0])
    txt(c, "In", 1222, 872, "s", 27, SOFT, f, 1)
    rect(c, x0, 846, V["prem"] * k * out(P(t, on[0], on[0] + 0.7)), 36, AMBER, a, 7)
    txt(c, "Out", 1222, 922, "s", 27, SOFT, a * ap(t, on[1]), 1)
    x = x0
    for v, col, s in ((COSTS, MUTED, on[1]), (V["lump"], BLUE, on[2]), (V["ann"], LIME, on[3])):
        rect(c, x, 896, max(0, v * k - 3) * out(P(t, s, s + 0.7)), 36, col, a, 7)
        x += v * k
    f = a * ap(t, on[3] + 0.8)
    txt(c, "net", 1560, 874, "s", 27, SOFT, f, 1)
    txt(c, yen(1000 * G["net"][T300]), 1824, 876, "b", 38, WHITE, f, 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    txt(c, "Projection[1], × 1,000 policies", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1 = T("And so it goes", 0.1), T("sixteen", 0.1)
    s = T300 + (N - 8 - T300) * io(P(t, s0, s1)) ** 1.5
    last = min(N - 1, int(s) + 7) if t > s0 else T300 + int(P(t, T("opens the"), T("opens the") + 0.1))
    cols = [
        ("t", 158, WHITE),
        ("age", 232, SOFT),
        ("in force", 388, TEAL),
        ("in care", 526, PURPLE),
        ("deaths", 656, RED),
        ("lapses", 782, PINK),
        ("tenth", 900, LIME),
        ("next month", 1068, TEAL),
        ("cash flow", 1262, WHITE),
    ]
    card(c, 96, 226, 1194, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1274, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1194, 630))
    nx = T("opens the", -0.1)
    for i in range(max(T300, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == T300 else ap(t, nx + 0.1 + min(i - T300 - 1, 6) * 0.2))
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1178, RH, (28, 44, 70), vis * 0.5, 8)
        for (n, x, col), v in zip(
            cols,
            (
                f"{i}",
                str(60 + i // 12),
                f"{IF_[i]:.3f}",
                f"{1000 * G['W'][i]:.3f}",
                f"{1000 * G['dead'][i]:.3f}",
                f"{1000 * G['lapsed'][i]:.3f}",
                f"{1000 * G['tenth'][i]:.3f}",
                f"{IF_[i + 1]:.3f}",
                num(round(1000 * G["net"][i])) if abs(1000 * G["net"][i]) >= 0.5 else "0",
            ),
        ):
            txt(c, v, x, y + 4, "M" if n == "next month" else "m", 24, col, vis, 1)
    for i in range(T300, T300 + 4):  # what is left at the end of a month opens the next one
        e = P(t, nx + (i - T300) * 0.35, nx + 0.45 + (i - T300) * 0.35)
        y = Y + (i - s) * RH + 52
        if y > 200:
            poly(
                c,
                [(1076, y - 4), (1084, y - 4), (1084, y + 24), (404, y + 24), (404, y + RH - 4), (397, y + RH - 4)],
                TEAL,
                a * 0.9,
                3,
                e,
            )
    c.restore()
    X = lambda i: 1410 + i / (N - 1) * 414
    F_ = lambda v: 850 - v * 400
    e = a * ap(t, t0 + 0.4)
    txt(c, f"{last + 1}", 1824, 330, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e, 1)
    line(c, 1410, 850, 1824, 850, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1410, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"{1000 * v:,.0f}", 1398, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in (60, 70, 80, 90, 100, 116):
        txt(c, str(g), min(X((g - 60) * 12), 1824), 884, "r", 23, MUTED, e, 0.5 if g < 110 else 1)
    idx = list(range(0, last, 6)) + [last]
    L1, L2 = [(X(i), F_(G["act"][i])) for i in idx], [(X(i), F_(G["pif"][i])) for i in idx]
    area(c, L1, [(x, 850) for x, _ in L1], TEAL, e * 0.28)
    area(c, L2, L1, PURPLE, e * 0.8)
    poly(c, L2, TEAL, e, 5)
    circ(c, *L2[-1], 9, TEAL, e)
    txt(c, "age", 1824, 918, "r", 23, MUTED, e, 1)
    txt(c, "In force", X(105), F_(0.72), "s", 28, TEAL, e)
    txt(c, "in care", X(300), F_(0.2), "s", 26, PURPLE, e)


def _fates(seed=109, K=1000):
    """A path for each of a thousand policies, as [(month, what happens)], that follows the model's expected counts.

    Whole policies move whenever an expected count, times a thousand, rounds up by one more. Who moves is drawn at random, and
    somebody who lives for nine years after the first yearly payment gets the tenth. 109 is a seed for which the totals
    are also the model's own, rounded: 604 lapse, 245 die first, and 151, 112 and 78 reach care levels 1, 2 and 3."""
    rng = np.random.default_rng(seed)
    cum = {k: np.round(np.cumsum(G[k]) * K).astype(int) for k in ("nW", "nL", "nN", "dead_act", "lapsed")}
    cum["dead_care"] = np.round(np.cumsum(G["dead_care"]) / np.sum(G["dead_care"]) * 139).astype(int)  # 151 less the 12
    path = {i: [] for i in range(K)}
    act, w, l, a = (
        list(rng.permutation(K)),
        [],
        [],
        [],
    )  # a: [policy, month of its first payment, whether it lasts to the tenth]
    done = dict.fromkeys(cum, 0)
    q = np.array([1 - (d / (x + y) if x + y else 0) for d, x, y in zip(G["dead_care"], G["W"], G["nW"])])
    for m in range(N):
        while done["nW"] < cum["nW"][m]:
            i = act.pop()
            w.append(i)
            path[i].append((m, "W"))
            done["nW"] += 1
        while done["nL"] < cum["nL"][m] and w:
            i = w.pop(rng.integers(len(w)))
            l.append(i)
            path[i].append((m, "L"))
            done["nL"] += 1
        while done["nN"] < cum["nN"][m] and l:
            i = l.pop(rng.integers(len(l)))
            s = np.prod(q[m : m + 108]) if m + 108 < N else 0
            a.append([i, m, rng.random() < s])
            path[i].append((m, "N"))
            done["nN"] += 1
        for v in [v for v in a if m == v[1] + 108]:
            path[v[0]].append((m, "tenth"))
            a.remove(v)
        while done["dead_care"] < cum["dead_care"][m]:
            who = [("w", i) for i in w] + [("l", i) for i in l] + [("a", v) for v in a if not v[2]]
            who = who or [("a", v) for v in a]
            if not who:
                break
            k, v = who[rng.integers(len(who))]
            {"w": w, "l": l, "a": a}[k].remove(v)
            path[v[0] if k == "a" else v].append((m, "dead"))
            done["dead_care"] += 1
        for k, s in (("dead_act", "dead"), ("lapsed", "lapsed")):
            while done[k] < cum[k][m] and act:
                path[act.pop()].append((m, s))
                done[k] += 1
    return path


PATH = {int(i): {s: m for m, s in v} for i, v in _fates().items()}  # what happens to each policy, and in which month
RUNG = {
    i: sum(k in v for k in ("W", "L", "N", "tenth")) for i, v in PATH.items()
}  # 0 no care, 1 to 3 care levels, 4 all ten
END_ = {i: max(v.values()) for i, v in PATH.items()}
FATE = [
    sorted((i for i, v in PATH.items() if "lapsed" in v), key=END_.get),
    sorted((i for i, v in PATH.items() if "lapsed" not in v and RUNG[i] == 0), key=END_.get),
    sorted((i for i, r in RUNG.items() if r), key=lambda i: (RUNG[i], END_[i])),
]
assert [len(v) for v in FATE] == [604, 245, 151] and [sum(r >= k for r in RUNG.values()) for k in (1, 2, 3, 4)] == [
    151,
    112,
    78,
    12,
]
COLS = (25, 10, 7)  # dots stand 25 high, so these are the widths of the three groups
PLACE = {}  # where each dot goes when they are sorted
for _k, _v in enumerate(FATE):
    for _j, _i in enumerate(_v):
        PLACE[_i] = (108 + (sum(COLS[:_k]) + _j // 25) * 25.4 + _k * 34, 358 + _j % 25 * 24)


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("fates", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    run, end, lap, ten, died, leaves, lump, yearly, avg, only = (
        at("thousand", "follow those"),
        T("In the end", -0.1),
        T("six hundred"),
        T("most of them"),
        T("Two hundred"),
        T("That leaves", 0.2),
        T("A hundred and twelve"),
        T("Seventy-eight"),
        T("and receive"),
        T("Only twelve"),
    )
    mi = (
        N * P(t, run, end - 0.1) ** 1.9
    )  # the clock runs while the narrator waits, and slowly at first, when most happens
    srt = io(P(t, end + 0.1, end + 1.3))
    txt(c, "Age", 1676, 142, "r", 34, MUTED, q, 1)
    txt(c, str(min(116, 60 + int(mi) // 12)), 1824, 146, "b", 72, WHITE, q, 1)
    # the narrator talks about one group after the other, then about fewer and fewer of those in care
    hot = (
        ap(t, lap, 0.4) * (1 - P(t, died - 0.3, died)),
        ap(t, died, 0.4) * (1 - P(t, leaves - 0.3, leaves)),
        ap(t, leaves, 0.4),
    )
    told = P(t, lap - 0.2, lap + 0.2)
    for i in range(1000):
        v, r = PATH[i], RUNG[i]
        x0, y0 = 108 + i % 40 * 28.6, 358 + i // 40 * 24
        x1, y1 = PLACE[i]
        gone = clamp((mi - END_[i]) / 14)
        if r:
            k = 2
            col = (TEAL, PURPLE, BLUE, LIME)[sum(v.get(s, 1e9) <= mi for s in ("W", "L", "N"))]
            z, al = lerp(8, 6.5, gone) + 2 * P(t, leaves, leaves + 0.4), 1
            for n, s in ((2, lump), (3, yearly), (4, only)):
                al *= lerp(1, 0.28, P(t, s, s + 0.4)) if r < n and (n - 1 == r) else 1
        else:
            k = 0 if "lapsed" in v else 1
            late = P(t, ten, ten + 0.4) if k == 0 and END_[i] >= 120 else 0
            col, z = mix(TEAL, (PINK, RED)[k], P(gone, 0, 0.15)), 8 - 1.5 * gone
            al = lerp(lerp(1, 0.55, gone), 1, hot[k]) * lerp(1, 0.3, late)
        al *= lerp(1, lerp(0.42, 1, hot[k]), told)
        circ(
            c, lerp(x0, x1, srt), lerp(y0, y1, srt), z, col, al * a * ap(t, t0 + 0.15 + (i % 40 + i // 40) * 0.01, 0.35)
        )
    cnt = [
        sum(END_[i] < mi for i in FATE[0]),
        sum(END_[i] < mi for i in FATE[1]),
        sum(PATH[i]["W"] < mi for i in FATE[2]),
    ]
    for k, (x, col, l, s) in enumerate(
        (
            (100, PINK, "stopped paying", lap),
            (769, RED, "died before care level 1", died),
            (1057, PURPLE, "reached care level 1", leaves),
        )
    ):
        f = q * lerp(1, lerp(0.5, 1, hot[k]), told)
        txt(c, str(cnt[k]), x, 282, "b", 62, col, f)
        txt(c, l, x, 322, "r", 24, SOFT, f)
    f = a * ap(t, ten + 0.1) * (1 - P(t, died - 0.3, died))
    early = sum(END_[i] < 120 for i in FATE[0])
    txt(c, f"{early} of them within ten years", 330, 322, "b", 28, PINK, f)
    # by age: what is still in force
    f = q * (1 - P(t, leaves - 0.4, leaves))
    X = lambda m: 1420 + m / 480 * 404
    Y = lambda v: 906 - v * 500
    if f > 0.004:
        txt(c, "Still in force, by age", 1420, 322, "s", 29, TEAL, f)
        m1 = min(int(mi), 480)
        for v in (0, 0.5, 1):
            line(c, 1420, Y(v), 1824, Y(v), LINE if v else MUTED, f, 1.5 if v else 2)
            txt(c, f"{1000 * v:,.0f}", 1406, Y(v) + 8, "r", 23, MUTED, f, 1)
        for g in range(60, 101, 10):
            txt(c, str(g), X((g - 60) * 12), 944, "r", 23, MUTED, f, 0.5)
        e = a * ap(t, ten) * (1 - P(t, died - 0.3, died))
        rect(c, X(0), Y(1), X(120) - X(0), Y(0) - Y(1), PINK, e * 0.2)
        txt(c, "ten years", X(60), Y(0) - 18, "s", 20, WHITE, e, 0.5)
        idx = list(range(0, m1, 6)) + [min(m1, N - 1)]
        L1, L2 = [(X(i), Y(G["act"][i])) for i in idx], [(X(i), Y(G["pif"][i])) for i in idx]
        area(c, L1, [(x, Y(0)) for x, _ in L1], TEAL, f * 0.28)
        area(c, L2, L1, PURPLE, f * 0.8)
        poly(c, L2, TEAL, f, 5)
        circ(c, *L2[-1], 9, TEAL, f)
    # the ladder, rung by rung
    f = a * ap(t, leaves + 0.1)
    brace(c, 1254, 348, 946, PURPLE, f, 3)
    line(c, 1254, 647, 1338, 647, PURPLE, f, 3)
    card(c, 1340, 236, 484, 714, PURPLE, f, 20)
    txt(c, "Of the 151 who needed care", 1372, 292, "s", 30, WHITE, f)
    for k, (n, l, l2, col, s) in enumerate(
        (
            (151, "premiums stop", "", PURPLE, leaves + 0.5),
            (112, "lump sum", "¥3,000,000 each", BLUE, lump),
            (78, "yearly payments", f"{sum(G['due']) / PAID['nN']:.1f} each, on average", LIME, yearly),
            (12, "all ten payments", "", LIME, only),
        )
    ):
        f = a * ap(t, s)
        y = 326 + k * 156
        w = tw(str(n), "b", 66)
        txt(c, str(n), 1372, y + 64, "b", 66, col, f)
        two = l2 != ""
        txt(c, l, 1372 + w + 20, y + (36 if two else 58), "s", 30, WHITE, f)
        txt(c, l2, 1372 + w + 20, y + 68, "r", 25, SOFT, a * ap(t, avg if k == 2 else s))
        rect(c, 1372, y + 88, 420, 26, INK, f, 8)
        rect(c, 1372, y + 88, 420 * n / 151 * out(P(t, s, s + 0.7)), 26, col, f, 8)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    first, com, then, eighty, over = (
        T("The first year"),
        T("commission and"),
        T("Then, for"),
        T("At eighty", -0.1),
        T("the claims overtake"),
    )
    X0, BW, Z, K = 210, 40, 500, 1.72e-3
    X = lambda i: X0 + i * BW
    line(c, X0, Z, X(40), Z, MUTED, q, 2)
    for v in (100, -100, -200):
        line(c, X0, Z - v * 1000 * K, X(40), Z - v * 1000 * K, LINE, q, 1.2)
        txt(c, yen(v * 1000), X0 - 14, Z - v * 1000 * K + 8, "r", 23, MUTED, q, 1)
    txt(c, "0", X0 - 14, Z + 8, "r", 23, MUTED, q, 1)
    show = lambda i: first - 0.2 if i == 0 else then + 0.1 + (i - 1) * 0.11 if i < 20 else eighty + (i - 20) * 0.05
    for i in range(40):
        g = lambda d: out(P(t, show(i) + d, show(i) + d + 0.5))
        x, w = X(i) + 4, BW - 8
        v = YR["prem"][i] * K * g(0)
        rect(c, x, Z - v, w, v, AMBER, a, 4)
        d2 = com - show(0) if i == 0 else 0.1
        y = Z
        for k, col in (("lump", BLUE), ("ann", LIME), ("cost", MUTED)):
            v = YR[k][i] * K * g(d2)
            rect(c, x, y + 1, w, v, col, a, 4 if v > 8 else 1)
            y += v
    x = 720
    for l, col in (
        ("Premiums", AMBER),
        ("Lump sums", BLUE),
        ("Yearly payments", LIME),
        ("Costs", MUTED),
        ("Net", WHITE),
    ):
        rect(c, x, 226, 22, 22, col, q, 5) if col != WHITE else line(c, x - 8, 237, x + 26, 237, WHITE, q, 5)
        txt(c, l, x + 34, 247, "s", 27, WHITE, q)
        x += 34 + tw(l, "s", 27) + 44
    nt = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(40)]
    np_ = (
        clamp(sum(clamp((t - show(i) - (com - first + 0.5 if i == 0 else 0.3)) / 0.1) for i in range(40)) - 1, 0, 39)
        / 39
    )
    poly(c, nt, WHITE, a, 4, np_)
    for g in (60, 65, 70, 75, 80, 85, 90, 95, 99):
        txt(c, str(g), X(g - 60) + BW / 2, 950, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 14, 950, "r", 24, MUTED, q, 1)
    f = a * ap(t, com + 0.2) * (1 - P(t, eighty - 0.3, eighty))
    x, y = X(1) + 18, 700
    txt(c, "The first year", x, y, "s", 30, WHITE, f)
    for j, (l, v, col) in enumerate(
        (
            ("premiums", YR["prem"][0], AMBER),
            ("commission", -YR["comm"][0], SOFT),
            ("setting up and running", -YR["exp"][0], SOFT),
        )
    ):
        txt(c, l, x, y + 46 + j * 40, "r", 28, SOFT, f)
        txt(c, yen(v), x + 470, y + 46 + j * 40, "s", 30, col, f, 1)
    # the years in which claims overtake premiums, enlarged
    f = a * ap(t, eighty - 0.2)
    for g, y0 in ((74, 560), (96, 560)):
        line(c, X(g - 60), Z + 6, 800 if g == 74 else 1824, y0, SOFT, f * 0.45, 2)
    card(c, 800, 560, 1024, 352, LINE, f, 20, INK)
    txt(c, "Premiums and claims, ages 74 to 95", 834, 608, "s", 28, WHITE, f)
    XX = lambda i: 840 + (i - 14) * 43.4
    YY = lambda v: 874 - v / 50000 * 225
    line(c, 834, 875, 1796, 875, MUTED, f, 2)
    for i in range(14, 36):
        e = f * ap(t, eighty + (i - 14) * 0.03)
        h1, h2 = YR["lump"][i], YR["ann"][i]
        rect(c, XX(i) + 3, YY(h1), 37, YY(0) - YY(h1), BLUE, e, 3)
        rect(c, XX(i) + 3, YY(h1 + h2), 37, YY(h1) - YY(h1 + h2) - 1, LIME, e, 3)
    L = [(XX(i) + 21.5, YY(YR["prem"][i])) for i in range(14, 36)]
    e = io(P(t, eighty, eighty + 1.0))
    poly(c, L, INK, f, 12, e)
    poly(c, L, AMBER, f, 6, e)
    g = a * ap(t, over)
    x, y = XX(20) + 21.5, YY((YR["prem"][19] + YR["prem"][20]) / 2)
    circ(c, XX(20), y + 2, 24, WHITE, g, 4)
    txt(c, "From 80, claims are larger", XX(20) + 52, 668, "b", 32, WHITE, g)
    line(c, XX(20) + 19, y - 16, XX(20) + 46, 672, WHITE, g, 2.5)
    for g_ in (75, 80, 85, 90, 95):
        txt(c, str(g_), XX(g_ - 60) + 21.5, 902, "r", 22, MUTED, f, 0.5)
    txt(c, "Projection[1], expected amounts per year for one policy, undiscounted", X0, 988, "r", 22, MUTED, q)


def s_lapse(c, t, a, t0):
    T = lambda w, d=0: at("lapse", w, d)
    head(c, t, a, t0, "The results", "If nobody left")
    q = a * ap(t, t0 + 0.2)
    tot, third, dep, off, sw, three, half = (
        T("claims take about"),
        T("about a third"),
        T("But that depends"),
        T("Switch the", -0.1),
        T("lapses off", 0.2),
        T("almost three times"),
        T("more than half"),
    )
    k = 760 / KEPT["prem"]
    shift = 442 * (1 - io(P(t, sw - 0.75, sw + 0.05)))  # the first card stands in the middle until the second one comes
    order = np.random.default_rng(12).permutation(1000)
    for p, (x0, d, name, s0) in enumerate(
        ((96, PAID, "With lapses, as modelled", t0 + 0.3), (980, KEPT, "Without lapses", off))
    ):
        f = a * ap(t, s0)
        x0 += shift if p == 0 else 0
        card(c, x0, 226, 844, 716, LINE if p == 0 else PURPLE, f, 20)
        txt(c, name, x0 + 36, 282, "b", 36, WHITE, f)
        on = 1 if p == 0 else 1 - io(P(t, sw, sw + 0.35))
        tx = x0 + 844 - 36 - 88
        rect(c, tx, 246, 88, 46, mix(DIM, PINK, on), f, 23)
        circ(c, tx + lerp(23, 65, on), 269, 18, WHITE, f)
        txt(c, "lapses on" if on > 0.5 else "lapses off", tx - 18, 279, "s", 27, mix(SOFT, PINK, on), f, 1)
        care, gone = round(1000 * d["nW"]), round(1000 * d["lapsed"])
        s1 = tot if p == 0 else three
        for j, i in enumerate(order):
            x, y = x0 + 44 + i % 40 * 12.6, 326 + i // 40 * 12.6
            if j < care:
                u = P(t, s1 + j / care * 0.9, s1 + j / care * 0.9 + 0.25)
                circ(c, x, y, 5 + 0.8 * u, mix(DIM, PURPLE, u), f)
            elif j < care + gone:
                u = P(t, dep + (j - care) / gone * 0.9, dep + (j - care) / gone * 0.9 + 0.25)
                circ(c, x, y, 4.6, mix(DIM, PINK, u * 0.8), f * lerp(0.6, 0.8, u))
            else:
                circ(c, x, y, 4.6, DIM, f * 0.6)
        g = a * ap(t, s1)
        txt(c, str(care), x0 + 582, 410, "b", 84, PURPLE, g)
        txt(c, "in 1,000", x0 + 582, 452, "s", 29, WHITE, g)
        txt(c, "reach care level 1", x0 + 582, 488, "r", 27, SOFT, g)
        if p == 0:
            g = a * ap(t, dep)
            txt(c, str(gone), x0 + 582, 570, "b", 56, PINK, g)
            txt(c, "lapse", x0 + 582, 606, "r", 27, SOFT, g)
        s2 = tot if p == 0 else T("Then the claims")
        g = a * ap(t, s2)
        claim = d["lump"] + d["ann"]
        txt(c, "Premiums", x0 + 36, 694, "s", 29, AMBER, g)
        txt(c, yen(round(d["prem"], -3)), x0 + 36 + d["prem"] * k, 694, "s", 29, SOFT, g, 1)
        rect(c, x0 + 36, 708, d["prem"] * k * out(P(t, s2, s2 + 0.7)), 44, AMBER, a, 8)
        txt(c, "Claims", x0 + 36, 806, "s", 29, WHITE, g)
        e = out(P(t, s2 + 0.25, s2 + 0.95))
        rect(c, x0 + 36, 820, d["lump"] * k * e - 2, 44, BLUE, a, 8)
        rect(c, x0 + 36 + d["lump"] * k * e, 820, d["ann"] * k * e, 44, LIME, a, 8)
        g = a * ap(t, third if p == 0 else half)
        txt(c, f"{claim / d['prem']:.0%}", x0 + 36 + claim * k + 22, 862, "b", 64, WHITE, g)
        txt(c, "of the premiums", x0 + 36 + claim * k + 168, 860, "r", 27, SOFT, g)
        txt(c, "lump sums", x0 + 70, 910, "r", 25, SOFT, a * ap(t, s2 + 0.4))
        rect(c, x0 + 38, 890, 22, 22, BLUE, a * ap(t, s2 + 0.4), 5)
        txt(c, "yearly payments", x0 + 250, 910, "r", 25, SOFT, a * ap(t, s2 + 0.4))
        rect(c, x0 + 218, 890, 22, 22, LIME, a * ap(t, s2 + 0.4), 5)
    txt(c, "Expected amounts for one policy over its whole life, undiscounted", 96, 986, "r", 22, MUTED, q)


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
            ("LTC_JP_S", "the model", "the model"),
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
    txt(c, "jplib/products/nursing_care", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "grades", "price"), ("The model", "model", "repeat"), ("The results", "thousand", "lapse")],
)
