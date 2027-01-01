"""Long-Term Care Annuity explainer: the product, and the Pflege_DE_S model of delib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold=dict(steps=0.9, fates=0.5, unisex=0.9), gap=dict(thousand=2.4))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premiums, teal the healthy and the policies in force, five blues the care
# grades (the lighter the blue, the higher the grade), lime the annuity, red deaths, pink cancellations, grey costs.
D = film.data
G = D["G"]  # model point 1: a woman of 45, one value per policy month
N = D["n"]
GR = [(59, 89, 147), (64, 114, 197), (76, 142, 239), (117, 176, 255), (181, 215, 255)]
PCT = D["pct"]
eur = lambda v, d=0: f"{'−' if v < 0 else ''}€{abs(v):,.{d}f}"
num = lambda v, d=0: f"{'−' if v < 0 else ''}{abs(v):,.{d}f}"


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


def badge(c, x, y, r, g, a, text=True):
    """a care grade, g = 1 to 5, as a disc in its blue"""
    circ(c, x, y, r, GR[g - 1], a)
    if text:
        txt(c, str(g), x, y + r * 0.37, "b", round(r * 1.06), INK if g > 3 else WHITE, a, 0.5)


def pointer(c, x, y, s, col, a):
    """a small triangle that points down to (x, y)"""
    if a < 0.004:
        return
    p = skia.Path()
    p.moveTo(x - s, y - 1.5 * s)
    p.lineTo(x + s, y - 1.5 * s)
    p.lineTo(x, y)
    p.close()
    c.drawPath(p, pt(col, a))


def skyline(c, x0, y0, bw, k, a, seen, course=((2, 4), (3, 4), (4, 4), (3, 3), (5, 5)), r=30):
    """monthly payments that follow the care grade: seen(i) from 0 to 1 is how far bar i has come"""
    i, tops = 0, []
    for g, m in course:
        x1 = x0 + i * bw
        for _ in range(m):
            h = 1000 * PCT[g - 1] * k * out(seen(i))
            rect(c, x0 + i * bw, y0 - h, bw - 6, h, LIME, a * clamp(seen(i) * 3), 5)
            i += 1
        x2 = x0 + i * bw - 6
        badge(c, (x1 + x2) / 2, y0 + 20 + r, r, g, a * clamp(seen(i - m) * 2))
        tops.append(((x1 + x2) / 2, y0 - 1000 * PCT[g - 1] * k))
    return tops


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.35, 0.8)
    txt(c, "Germany", 104, 268 + 26 * (1 - v), "s", 48, AMBER, a * v)
    for i, s in enumerate(("Long-Term Care", "Annuity")):
        v = ap(t, 0.45 + i * 0.1, 0.8)
        txt(c, s, 95, 414 + i * 146 + 30 * (1 - v), "b", 134, WHITE, a * v)
    v = ap(t, 0.75, 0.8)
    txt(c, "Pflegerentenversicherung", 102, 650 + 24 * (1 - v), "s", 54, SOFT, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 768 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "delib · Pflege_DE_S", 104, 846 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # a payment every month, as large as the care grade says
    s0, s1 = 0.9, T("Here is", 0.2)
    x0, y0, bw, k = 1196, 800, 31.4, 0.47
    line(c, x0 - 14, y0 + 2, x0 + 20 * bw + 8, y0 + 2, SOFT, a * ap(t, 0.5), 3)
    step = lambda i: s0 + (s1 - s0) * i / 19
    tops = skyline(c, x0, y0, bw, k, a, lambda i: P(t, step(i), step(i) + 0.45))
    first = (0, 4, 8, 12, 15)
    px, py = tops[0]
    for j in range(1, 5):  # she goes up and down with her grade
        u = io(P(t, step(first[j]), step(first[j]) + 0.6))
        px, py = lerp(px, tops[j][0], u), lerp(py, tops[j][1], u) - 46 * math.sin(math.pi * u)
    person(c, px, py - 62, 92, WHITE, a * ap(t, s0 + 0.2))


# the assessment: what is scored, at most how many points each part gives, and the points of the person on screen
AREAS = (
    ("Washing, dressing, eating", 40, 30),
    ("Illness and treatment", 20, 10),
    ("Thinking and behaviour", 15, 7.5),
    ("Daily life and contacts", 15, 7.5),
    ("Moving around", 10, 5),
)
LINES = (0, 15, 30, 50, 70, 90, 100)  # the points at which the grades begin, from 1 January 2027
SX = lambda s: 96 + s * 17.28


def s_grades(c, t, a, t0):
    T = lambda w, d=0: at("grades", w, d)
    head(c, t, a, t0, "What it is", "Five care grades")
    comp, need, sco, lead, five, pub, full, home, pay, prv = (
        T("compulsory", -0.1),
        T("When someone", 0.1),
        T("an assessor", -0.05),
        T("and that leads", -0.1),
        T("one of five", -0.05),
        T("The public scheme", -0.1),
        T("but not the", -0.05),
        T("In a nursing", -0.1),
        T("more than three", -0.05),
        T("A private annuity", -0.05),
    )
    # everybody is insured, and one of them comes to need help
    z = 1 - P(t, sco - 0.5, sco - 0.1)
    for i in range(16):
        e = ap(t, t0 + 0.25 + i * 0.03)
        one = i == 4
        u = io(P(t, sco - 0.6, sco + 0.1)) if one else 0
        x, y, s = lerp(150 + i * 108, 176, u), lerp(470, 330, u), lerp(74, 108, u)
        on = ap(t, need, 0.3) if one else 0
        person(c, x, y, s * (1 + 0.16 * on * (1 - u)), mix(TEAL, GR[2], on), a * e * (1 if one else z))
    f = a * ap(t, comp) * z
    rect(c, 96, 540, 1728 * out(P(t, comp, comp + 0.6)), 8, TEAL, a * z, 4)
    txt(c, "Care insurance is compulsory", 960, 622, "b", 46, WHITE, f, 0.5)
    txt(c, "Pflegeversicherung, since 1995", 960, 672, "r", 32, SOFT, f, 0.5)
    # the assessment
    f = a * ap(t, sco - 0.1)
    card(c, 96, 222, 900, 276, LINE, f, 18)
    person(c, 176, 330, 108, GR[2], f)
    txt(c, "an example", 176, 458, "r", 24, MUTED, f, 0.5)
    tot = 0
    for i, (l, mx_, v) in enumerate(AREAS):
        s = sco + 0.25 + i * 0.16
        y = 246 + i * 49
        e = out(P(t, s, s + 0.5))
        txt(c, l, 268, y + 27, "s", 27, WHITE, f)
        rect(c, 640, y + 4, mx_ * 5.8, 30, LINE, f, 6)
        rect(c, 640, y + 4, v * 5.8 * e, 30, GR[2], f, 6)
        txt(c, f"{v:g} of {mx_}", 640 + mx_ * 5.8 + 12, y + 27, "r", 24, SOFT, f)
        tot += v * e
    u = ap(t, sco + 0.4)
    txt(c, f"{tot:.0f}", SX(60), 408, "b", 160, WHITE, a * u, 0.5)
    txt(c, "points", SX(60), 462, "r", 38, SOFT, a * u, 0.5)
    for i, l in enumerate(("The Medical Service", "assesses the need,", "not the insurer.")):
        txt(c, l, 1400, 330 + i * 46, "s" if i == 0 else "r", 33, WHITE if i == 0 else SOFT, a * ap(t, sco + 0.7))
    # the scale
    f = a * ap(t, lead)
    y0, h = 560, 78
    hit = ap(t, pub - 0.4, 0.4)
    for g in range(6):
        x, w = SX(LINES[g]), SX(LINES[g + 1]) - SX(LINES[g]) - 5
        e = ap(t, five + g * 0.1, 0.35) if g else 1
        on = (1 if g == 3 else 1 - 0.55 * hit) if g else 0.6
        col = GR[g - 1] if g else DIM
        rect(c, x, y0, w, h, mix(INK, col, 0.35 + 0.65 * e if g else 0.3), f * on, 10)
        ink = INK if g > 3 and e > 0.5 else WHITE
        txt(c, f"Grade {g}" if g else "no grade", x + w / 2, y0 + 50, "b", 32 if g else 27, ink, f * on, 0.5)
    for s in LINES:
        txt(c, str(s), SX(s) - (0 if s in (0, 100) else 2.5), y0 + h + 32, "s", 25, SOFT, f, {0: 0, 100: 1}.get(s, 0.5))
    v = ap(t, lead + 0.1)
    pointer(c, SX(60), y0 - 8 - 26 * (1 - v), 17, WHITE, a * v)
    # who pays for a month in a nursing home
    f = a * ap(t, pub)
    K, Y, H_ = 1728 / (D["published"]["scheme"] + sum(D["published"]["home"])), 772, 78
    txt(c, "A month in a nursing home, at grade 3", 96, 738, "s", 32, WHITE, a * ap(t, pub))
    w0 = D["published"]["scheme"] * K
    rect(c, 96, Y, (w0 - 5) * out(P(t, pub, pub + 0.7)), H_, GR[2], a, 10)
    txt(c, "the public scheme", 96 + w0 / 2, Y + 33, "s", 26, WHITE, a * ap(t, pub + 0.3), 0.5)
    txt(c, eur(D["published"]["scheme"]), 96 + w0 / 2, Y + 66, "b", 32, WHITE, a * ap(t, pub + 0.3), 0.5)
    x = 96 + w0
    gap = sum(D["published"]["home"]) * K
    e = ap(t, full, 0.5)
    dashbox(c, x, Y, gap, H_, SOFT, a * e * (1 - ap(t, home + 0.3)), 10)
    txt(c, "?", x + gap / 2, Y + 58, "b", 56, SOFT, a * e * (1 - ap(t, home + 0.1)), 0.5)
    for i, (v, l) in enumerate(zip(D["published"]["home"], ("care", "room and meals", "building"))):
        s = home + 0.25 + i * 0.25
        e = out(P(t, s, s + 0.5))
        rect(c, x, Y, (v * K - 5) * e, H_, mix(INK, WHITE, 0.82 - i * 0.14), a, 10)
        txt(c, l, x + v * K / 2, Y + 33, "s", 26, INK, a * ap(t, s + 0.2), 0.5)
        txt(c, eur(v), x + v * K / 2, Y + 66, "b", 32, INK, a * ap(t, s + 0.2), 0.5)
        x += v * K
    f = a * ap(t, pay)
    txt(c, f"Residents pay {eur(sum(D['published']['home']))} themselves", 1824, 738, "b", 38, WHITE, f, 1)
    # the private annuity takes over a part of it
    f = a * ap(t, prv)
    w = 1000 * PCT[2] * K
    u = out(P(t, prv, prv + 0.7))
    rect(c, 96 + w0, Y + H_ + 12, w * u, 62, LIME, a, 10)
    txt(c, "A private annuity helps to pay", 96 + w0 + w + 20, Y + H_ + 54, "b", 34, LIME, f)
    txt(
        c,
        "Points since 1 January 2027. Home: German average in the first year, 1 July 2026 (vdek), after the scheme’s 15% supplement to the care costs.",
        96,
        988,
        "r",
        21,
        MUTED,
        a * ap(t, lead),
    )


# one possible course, as (age from, age to, care grade), where 0 is healthy
COURSE = (
    (72, 74, 0),
    (74, 75, 3),
    (75, 76, 2),
    (76, 77, 1),
    (77, 80.5, 0),
    (80.5, 82, 2),
    (82, 83.5, 3),
    (83.5, 85, 4),
    (85, 86.5, 5),
)
WOMAN = "Example policy: woman, 45"


def s_pays(c, t, a, t0):
    T = lambda w, d=0: at("pays", w, d)
    head(c, t, a, t0, "How it works", "One amount, five steps")
    txt(c, WOMAN, 1824, 142, "r", 32, SOFT, a * ap(t, T("a woman of")), 1)
    one = T("She agrees", 0.3)
    cue = [
        T("And at grade one", 0.3),
        T("At two", -0.05),
        T("At three, half", -0.05),
        T("At grade four", 0.1),
        T("At grade five", 0.1),
    ]
    fol, up, life, whi, no, rec, stp, again = (
        T("The annuity follows", -0.1),
        T("up and down", -0.05),
        T("for life", 0.5),
        T("While it is", -0.05),
        T("she pays no", -0.05),
        T("If she recovers", -0.05),
        T("it stops", -0.05),
        T("the premiums start", -0.05),
    )
    # the ladder
    X0, CW, GP, Y0, K = 96, 124, 20, 852, 0.54
    f = a * ap(t, one)
    yt = Y0 - 1000 * K
    xr = X0 + 5 * CW + 4 * GP
    line(c, X0, yt, xr, yt, WHITE, f, 3, [12, 10])
    txt(c, "The agreed amount: €1,000 a month", X0, yt - 64, "s", 33, WHITE, f)
    txt(c, "vereinbarte Pflegerente", X0, yt - 24, "r", 26, MUTED, f)
    line(c, X0 - 6, Y0 + 2, xr + 6, Y0 + 2, MUTED, a * ap(t, t0 + 0.3), 2)
    for g in range(1, 6):
        x = X0 + (g - 1) * (CW + GP)
        badge(c, x + CW / 2, Y0 + 40, 26, g, a * ap(t, t0 + 0.3 + g * 0.06))
        e = out(P(t, cue[g - 1], cue[g - 1] + 0.6))
        h = 1000 * PCT[g - 1] * K * e
        q = a * ap(t, cue[g - 1])
        if g > 1:
            rect(c, x, Y0 - h, CW, h, LIME, a, 10)
            txt(c, f"{PCT[g - 1]:.0%}", x + CW / 2, Y0 - h + 50, "b", 38, INK, q * P(e, 0.5, 1), 0.5)
            if g < 5:
                txt(c, eur(1000 * PCT[g - 1]), x + CW / 2, Y0 - h - 18, "b", 42, WHITE, q, 0.5)
            else:
                txt(c, "€1,000", x + CW / 2, Y0 - h + 100, "b", 34, INK, q * P(e, 0.5, 1), 0.5)
        else:
            dashbox(c, x + 2, Y0 - 46, CW - 4, 44, MUTED, q, 10, 2.5)
            txt(c, "€0", x + CW / 2, Y0 - 64, "b", 42, SOFT, q, 0.5)
    txt(c, "care grade", (X0 + xr) / 2, Y0 + 98, "r", 26, MUTED, a * ap(t, t0 + 0.3), 0.5)
    # until the course begins: the grade that the narrator names, and what she gets
    z = a * (1 - P(t, fol - 0.45, fol - 0.15))
    person(c, 1372, 520, 220, WHITE, z * ap(t, t0 + 0.3))
    order = (5, 4, 3, 2, 1)
    for j, g in enumerate(order):
        q = (
            z
            * ap(t, cue[g - 1], 0.3)
            * (1 - (P(t, cue[order[j + 1] - 1] - 0.15, cue[order[j + 1] - 1]) if j < 4 else 0))
        )
        badge(c, 1500, 392, 62, g, q)
        txt(c, f"Grade {g}", 1372, 748, "b", 50, WHITE, q, 0.5)
        txt(c, f"{eur(1000 * PCT[g - 1])} a month", 1372, 830, "b", 66, LIME if g > 1 else SOFT, q, 0.5)
    q = z * ap(t, t0 + 0.5) * (1 - P(t, cue[4] - 0.15, cue[4]))
    txt(c, "Healthy today", 1372, 748, "b", 50, TEAL, q, 0.5)
    # one possible course
    X = lambda g: 920 + (g - 72) * 54
    f = a * ap(t, fol - 0.2)
    Y1, K1 = 700, 0.36
    txt(c, "One possible course", 920, 250, "s", 33, WHITE, f)
    now = month_at(t, [(fol, 72), (up + 0.25, 76.6), (life + 0.1, 87)])
    line(c, 912, Y1 + 2, 1832, Y1 + 2, MUTED, f, 2)
    wai = ap(t, whi) * (1 - ap(t, rec - 0.1))
    bac = ap(t, rec)
    for g in range(72, 88, 4):
        txt(c, str(g), X(g), 868, "r", 25, MUTED, f, 0.5)
    txt(c, "age", X(87.6), 868, "r", 25, MUTED, f, 0.5)
    txt(c, "annuity", 1824, Y1 - 14, "s", 27, LIME, f, 1)
    txt(c, "premium", 1824, Y1 + 85, "s", 27, AMBER, f, 1)
    for i in range(58):  # a quarter of a year each
        g0 = 72 + i / 4
        if g0 >= now:
            break
        gr = next(g for p, q, g in COURSE if p <= g0 < q)
        e = out(P(now, g0, g0 + 0.5))
        h = 1000 * PCT[gr - 1] * K1 * e if gr else 0
        hot = 1 - 0.55 * bac * (1 if not 74 <= g0 < 80.5 else 0)
        rect(c, X(g0), Y1 - h, 10.6, h, LIME, a * hot, 3)
        if h == 0:  # the premium is due
            pul = (
                bac
                * (76 <= g0 < 80.5)
                * 6
                * math.sin(math.pi * P(t, again + (g0 - 76) * 0.12, again + 0.5 + (g0 - 76) * 0.12))
            )
            rect(c, X(g0), Y1 + 62 - pul, 10.6, 26 + 2 * pul, AMBER, a * e * (1 - 0.5 * wai) * hot, 3)
    for p, q, g in COURSE:
        e = ap(t, t0) * P(now, p + 0.2, p + 0.7)
        if g and e > 0:
            hot = 1 - 0.55 * bac * (p >= 80)
            badge(c, X((p + q) / 2) - 2, Y1 - 1000 * PCT[g - 1] * K1 - 34, 24, g, a * e * hot)
            if PCT[g - 1]:
                dashbox(c, X(p), Y1 + 62, X(q) - X(p) - 3, 26, WHITE, a * wai * ap(t, no), 6, 2.5)
    txt(c, "no premiums", X(83.5), Y1 + 128, "s", 28, WHITE, a * wai * ap(t, no), 0.5)
    g = a * ap(t, stp)
    txt(c, "recovered", X(78.75), Y1 - 64, "s", 30, TEAL, g, 0.5)
    txt(c, "no annuity", X(78.75), Y1 - 26, "r", 27, SOFT, g, 0.5)
    txt(c, "premiums again", X(78.4), Y1 + 128, "s", 28, AMBER, a * ap(t, again), 0.5)
    txt(
        c,
        "The course is an illustration. The amounts are drawn to scale, the premiums larger. The annuity is the same at home and in a nursing home.",
        96,
        988,
        "r",
        21,
        MUTED,
        a * ap(t, fol),
    )


CROWD = [int(v) for v in np.random.default_rng(3).permutation(100)]  # who needs care first, in a crowd of a hundred


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "How it works", "One premium, for life")
    txt(c, WOMAN, 1824, 142, "r", 32, SOFT, a * ap(t, t0 + 0.2), 1)
    pay, same, risk, early, past, so, late, can, two, max_, dies = (
        T("about sixty-four", -0.05),
        T("The premium stays", -0.05),
        T("while the risk", -0.05),
        T("In their early", -0.05),
        T("Past ninety", -0.05),
        T("So the early", -0.05),
        T("pay for the late", -0.05),
        T("If she cancels", -0.05),
        T("nothing in the", -0.05),
        T("and never more", -0.05),
        T("And there is no", -0.05),
    )
    q = a * ap(t, t0 + 0.2)
    X0, BW, Y0, K = 186, 21.9, 884, 1.52
    X = lambda g: X0 + (g - 45) * BW
    for v in (0, 100, 200, 300):
        crowd = 0.8 * ap(t, early) if v > 100 else 0  # the lines step back behind the people
        line(c, X0, Y0 - v * K, X(95), Y0 - v * K, LINE if v else MUTED, q * (1 - crowd), 1.3 if v else 2)
        txt(c, eur(v), X0 - 14, Y0 - v * K + 8, "r", 24, MUTED, q, 1)
    for g in range(45, 96, 10):
        txt(c, str(g), X(g), Y0 + 36, "r", 25, MUTED, q, 0.5)
    txt(c, "age", X0 - 30, Y0 + 36, "r", 24, MUTED, q, 1)
    # what the annuities cost, a month and per policy still in force, against the level premium
    yl = Y0 - D["premium"] * K
    dim = 1 - 0.62 * max(ap(t, early) * (1 - ap(t, so)), 0)
    cost = [sum(G["ANNUITY"][i * 12 : i * 12 + 12]) / sum(G["pif"][i * 12 : i * 12 + 12]) for i in range(50)]
    e = ap(t, so)
    for i, v in enumerate(cost):
        s = risk + i * 0.022
        h = v * K * out(P(t, s, s + 0.5))
        rect(c, X(45 + i) + 1.5, Y0 - h, BW - 4, h, LIME, a * dim, 3)
    if e > 0:  # above the bars and below the premium
        ahead = skia.Path()
        for i, v in enumerate(cost):
            if v < D["premium"]:
                ahead.addRect(skia.Rect.MakeLTRB(X(45 + i), yl, X(46 + i), Y0 - v * K))
        c.save()
        c.clipPath(ahead, True)
        hatch(c, X0, yl, X(95) - X0, Y0 - yl, AMBER, a * e)
        c.restore()
    e = io(P(t, same, same + 0.9))
    line(c, X0, yl, lerp(X0, X(95), e), yl, AMBER, a * P(t, same, same + 0.2), 7)
    f = a * ap(t, pay)
    txt(c, "€64.20 a month", X0 + 14, yl - 22, "b", 46, AMBER, f)
    txt(c, "annuities a month, per policy in force", X(95), 236, "s", 27, LIME, a * ap(t, risk + 0.5) * dim, 1)
    # the risk, as counted in the whole population
    for k, ((l, n_), s) in enumerate(zip(D["published"]["need"].items(), (early, past))):
        f = a * ap(t, s)
        x, y = X0 + 20 + k * 352, 292
        txt(c, l, x, y - 26, "s", 30, WHITE, f)
        for i in range(100):
            on = P(t, s + 0.2 + CROWD[i] * 0.008, s + 0.4 + CROWD[i] * 0.008) if CROWD[i] < n_ else 0
            person(c, x + 13 + i % 10 * 28, y + 14 + i // 10 * 29, 20, mix(DIM, WHITE, on), f)
        txt(c, f"{n_} in 100", x, y + 348, "b", 42, WHITE, a * ap(t, s + 0.5))
        txt(c, "need care", x + tw(f"{n_} in 100", "b", 42) + 14, y + 348, "r", 28, SOFT, a * ap(t, s + 0.5))
    # the early years pay for the late ones
    f = a * ap(t, so)
    u = io(P(t, late, late + 0.7))
    p0, p1 = (X(61), yl + 34), (X(86), Y0 - 210)
    arc = lambda v: (lerp(p0[0], p1[0], v), lerp(p0[1], p1[1], v) - 4 * 78 * v * (1 - v))
    if u > 0.02:
        pts = [arc(j / 40 * u) for j in range(41)]
        poly(c, pts, INK, f, 16)
        poly(c, pts, AMBER, f, 7)
        (xa, ya), (xb, yb) = pts[-3], pts[-1]
        an = math.atan2(yb - ya, xb - xa)
        for s in (2.5, -2.5):
            line(c, xb, yb, xb + 26 * math.cos(an + s), yb + 26 * math.sin(an + s), INK, f, 16)
        for s in (2.5, -2.5):
            line(c, xb, yb, xb + 26 * math.cos(an + s), yb + 26 * math.sin(an + s), AMBER, f, 7)
    w = tw("paid ahead", "b", 30) + 28
    rect(c, X(48.4), yl + 22, w, 46, INK, f * 0.85, 8)
    txt(c, "paid ahead", X(48.4) + 14, yl + 55, "b", 30, AMBER, f)
    # what she gets back
    f = a * ap(t, can)
    x0, x1, yb, yt = 1400, 1790, 612, 372
    card(c, 1332, 226, 492, 452, PINK, f, 18, mix(INK, PINK, 0.07))
    txt(c, "If she cancels", 1360, 276, "b", 36, WHITE, f)
    txt(c, "she gets back, of her premiums", 1360, 314, "r", 27, SOFT, f)
    XX = lambda y: x0 + y / 45 * (x1 - x0)
    YY = lambda v: yb - v * (yb - yt)
    dashbox(c, x0, yt, x1 - x0, yb - yt, DIM, f, 2, 2)
    txt(c, "100%", x0 + 30, yt + 28, "r", 23, MUTED, f)
    u = 2 / 45 * P(t, can + 0.3, two + 0.3) + 43 / 45 * io(P(t, two + 0.9, max_ + 0.4))  # it waits at two years
    b = [(0, 0.0)] + [(y, D["back"][y - 1]) for y in range(1, 46)]
    pts = []
    for (y_, _), (y2, v2) in zip(b, b[1:]):  # each year's rate holds for the whole year
        if y2 <= 45 * u + 1:
            pts += [(XX(y_), YY(v2)), (XX(min(y2, 45 * u + 1e-6) if u < 1 else y2), YY(v2))]
    if len(pts) > 1:
        area(c, pts, [(x, yb) for x, _ in pts], PINK, a * 0.45)
        poly(c, pts, PINK, f, 4)
    line(c, x0, yb, x1, yb, MUTED, f, 2)
    for y in (0, 10, 20, 30, 40):
        txt(c, f"year {y}" if y == 40 else str(y), XX(y), yb + 30, "r", 23, MUTED, f, 0.5)
    g = a * ap(t, two)
    rect(c, x0, yt, XX(2) - x0, yb - yt, PINK, g * 0.35, 2)
    txt(c, "€0 in the first two years", x0 + 30, yt + 64, "s", 25, WHITE, g * (1 - P(t, max_ - 0.45, max_ - 0.15)))
    g = a * ap(t, max_)
    txt(c, "at most 70%", x1 - 8, YY(0.7) - 16, "b", 34, WHITE, g, 1)
    f = a * ap(t, dies)
    card(c, 1332, 700, 492, 222, RED, f, 18, mix(INK, RED, 0.07))
    txt(c, "When she dies", 1360, 750, "b", 36, WHITE, f)
    dashbox(c, 1360, 780, 436, 110, mix(WHITE, RED, 0.5), f, 12)
    txt(c, "no death benefit", 1578, 847, "b", 40, WHITE, f, 0.5)
    txt(
        c,
        "People in need of care, December 2025: Federal Statistical Office. The premium and the cancellation values are delib’s: no German price list was found.",
        96,
        988,
        "r",
        21,
        MUTED,
        a * ap(t, early),
    )


CSVS = [
    ("model_point_table", "who is insured, and for how much"),
    ("benefit_scale_table", "what each care grade pays"),
    ("incidence_table", "how many come to need care, by age"),
    ("care_table", "from grade to grade, and deaths in care"),
    ("mort_table", "the chance of dying, by age"),
    ("lapse_table", "how many cancel, by year"),
    ("surrender_table", "what they get back"),
    ("expense_table", "what the policies cost to run"),
    ("basis_table", "interest, and the margins in the price"),
]
POINTS = [
    (1, "Woman, 45", "the policy we just met"),
    (2, "Man, 45", "same cover, same premium"),
    (6, "Woman, 60", "one single premium at the start"),
    (12, "Woman, 83", "28 years on, in care at grade 3"),
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Pflege_DE_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 560, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.07) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.1, da + 0.55 + i * 0.1))
        y = 222 + i * 84
        card(c, 96, y, 470, 74, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 31, "m", 24, WHITE, f)
        txt(c, l, 120, y + 60, "r", 22, MUTED, f)
        pipe(
            c,
            [(568, y + 37), (624, y + 37), (694, 595)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 694, 495, 262, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 825, 579, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 825, 633, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(956, 595), (1050, 595)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1050, 495, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1195, 579, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1195, 633, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(POINTS):
        f = a * ap(t, pj + 0.5 + i * 0.22)
        y = 224 + i * 184
        pipe(c, [(1340, 595), (1382, 595), (1382, y + 82), (1424, y + 82)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1424, y, 400, 164, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1448, y + 44, "M", 23, WHITE, f)
        txt(c, l1, 1802, y + 44, "s", 25, TEAL, f, 1)
        txt(c, l2, 1450, y + 86, "r", 23, SOFT, f)
        m = P(t, mo, mo + 2.0) * 24
        for j in range(24):
            rect(c, 1450 + j * 14.6, y + 114, 10.4, 24, mix(LINE, TEAL, clamp(m - j)), f, 3)
    txt(c, "fourteen sample policies in all", 1824, 984, "r", 24, MUTED, a * ap(t, pj + 1.5), 1)


def s_states(c, t, a, t0):
    T = lambda w, d=0: at("states", w, d)
    head(c, t, a, t0, "The model", "Six groups, and the ways between them")
    six, hea, five, come, most, stroke, up, down, die, worse, nine = (
        T("six groups", -0.1),
        T("the healthy", -0.05),
        T("and the five", -0.05),
        T("some of the healthy", -0.1),
        T("Most start", -0.05),
        T("but a stroke", -0.05),
        T("one grade up", -0.05),
        T("one grade down", -0.05),
        T("or die", -0.05),
        T("Getting worse", -0.05),
        T("And at grade five", -0.05),
    )
    HX, HW, HY, HH = 96, 260, 420, 250
    BX = lambda g: 520 + (g - 1) * 279.5
    BW = 186
    mid = lambda g: BX(g) + BW / 2
    last = P(t, nine, nine + 0.4)
    calm = 1 - 0.5 * last
    # new cases, from the healthy to any grade
    f = a * ap(t, come)
    top = 286
    lo = ap(t, most) * (1 - ap(t, stroke))
    hi = ap(t, stroke) * (1 - ap(t, up - 0.3))
    for part in ("line", "dots"):
        for g in range(5, 0, -1):
            v = D["enter"][g - 1]
            e = ap(t, come + 0.15 * g)
            hot = (lo if g < 3 else hi) * 0.9
            pts = [(HX + 130, HY), (HX + 130, top), (mid(g), top), (mid(g), HY - 6)]
            if part == "line":
                poly(c, pts, LINE, a * e * calm, 5)
            else:
                pipe(c, pts, t + g * 0.21, GR[g - 1], a * e * calm, max(1, round(v * 13)), 0.3, 9, "dots")
    for g in range(1, 6):
        hot = lo if g < 3 else hi
        s = f"{D['enter'][g - 1]:.0%}"
        f = a * ap(t, come + 0.15 * g) * lerp(1, 0.4, (lo + hi) * (1 - hot)) * calm
        txt(c, s, mid(g) + 18, 366, "b", lerp(38, 48, hot), mix(SOFT, WHITE, hot), f)
    txt(c, "come to need care: where they start", HX + 156, top - 18, "s", 28, SOFT, a * ap(t, come) * calm)
    # the healthy, and the five care grades
    f = a * ap(t, six)
    h = ap(t, hea) * (1 - ap(t, five) * 0.5)
    rect(c, HX, HY, HW, HH, mix(INK, TEAL, 0.2 + 0.2 * h), f * lerp(1, 0.6, last), 20)
    rect(c, HX, HY, HW, HH, TEAL, f * lerp(1, 0.6, last), 20, 3)
    for i in range(6):
        person(c, HX + 62 + i % 3 * 68, HY + 66 + i // 3 * 74, 46, TEAL, f * lerp(1, 0.6, last))
    txt(c, "Healthy", HX + HW / 2, HY + 222, "b", 38, WHITE, f * lerp(1, 0.6, last), 0.5)
    for g in range(1, 6):
        e = ap(t, max(six + 0.1 + g * 0.06, 0))
        on = ap(t, five + g * 0.13)
        x = BX(g)
        q = a * e * (1 if g == 5 else calm)
        rect(c, x, HY, BW, HH, mix(INK, GR[g - 1], lerp(0.35, 1, on)), q, 20)
        ink = INK if g > 3 else WHITE
        txt(c, "Grade", x + BW / 2, HY + 50, "s", 30, ink, q, 0.5)
        txt(c, str(g), x + BW / 2, HY + 160, "b", 118, ink, q, 0.5)
        txt(c, eur(1000 * PCT[g - 1]), x + BW / 2, HY + 222, "b", 36, ink, q * on, 0.5)
    # one grade up, one grade down
    hot = ap(t, worse) * (1 - last)
    for g in range(1, 6):
        x = BX(g)
        if g < 5:
            f = a * ap(t, up + 0.08 * g) * calm
            arrow(c, x + BW + 10, HY + 92, x + 279.5 - 12, HY + 92, WHITE, f, lerp(5, 9, hot))
            txt(c, f"{D['worse'][g - 1]:.0%}", x + BW + 47, HY + 72, "b", lerp(33, 36, hot), WHITE, f, 0.5)
        f = a * ap(t, down + 0.08 * g) * calm * lerp(1, 0.7, hot)
        x1 = x - 12
        x2 = BX(g - 1) + BW + 10 if g > 1 else HX + HW + 12
        arrow(c, x1, HY + 184, x2, HY + 184, TEAL, f, 4)
        txt(c, f"{D['better'][g - 1]:.0%}", (x1 + x2) / 2, HY + 224, "b", 30, TEAL, f, 0.5)
    # deaths
    f = a * ap(t, die)
    DY = 862
    for g in range(0, 6):
        x = mid(g) if g else HX + 180
        v = D["dying"][g - 1] if g else 1
        k = last if g == 5 else 0
        q = f * (1 if g == 5 else calm)
        pipe(c, [(x, HY + HH + 4), (x, DY - 4)], t + g * 0.17, RED, q, 1 + round(v / 2), 0.25 + 0.06 * v, 8 + k * 3)
        txt(c, f"×{v:g}", x - 20, 786 + 10 * k, "b", lerp(44, 84, k), mix(RED, WHITE, 0.35), q, 1)
    rect(c, 222, DY, 1602, 62, mix(INK, RED, 0.75), f, 14)
    txt(
        c,
        "Deaths, as a multiple of the rate for a healthy person of the same age",
        1023,
        DY + 41,
        "s",
        30,
        WHITE,
        f,
        0.5,
    )
    f = a * ap(t, die + 0.25) * calm
    pipe(c, [(HX + 50, HY + HH + 4), (HX + 50, DY - 4)], t, PINK, f, 2, 0.35, 8)
    rect(c, HX, DY, 110, 62, mix(INK, PINK, 0.7), f, 14)
    txt(c, "cancel", HX + 55, DY + 40, "s", 28, WHITE, f, 0.5)
    txt(
        c,
        "The arrows show the chances within a year. All of these rates are delib’s assumptions. Above 75, recovering becomes rarer still.",
        96,
        988,
        "r",
        22,
        MUTED,
        a * ap(t, come + 0.4),
    )


def _columns(shares):
    """a hundred people in five columns, from grade 1 to grade 5: [(column, place in it)], and how many are in each"""
    n = [round(100 * v) for v in shares]
    assert sum(n) == 100
    return [(g, i) for g, k in enumerate(n) for i in range(k)], n


NEW, NEW_N = _columns(D["enter"])
ALL, ALL_N = _columns(D["stock"])
AVG0, AVG1 = D["average"]


def s_mix(c, t, a, t0):
    T = lambda w, d=0: at("mix", w, d)
    head(c, t, a, t0, "The model", "Why keep the grades apart?")
    new, p38, worse, across, p54, used, miss = (
        T("People new", -0.1),
        T("thirty-eight", -0.1),
        T("But many", -0.05),
        T("Across all", -0.05),
        T("fifty-four", -0.1),
        T("A model that used", -0.05),
        T("thirty percent of", -0.1),
    )
    c.save()
    c.translate(330 * (1 - io(P(t, used - 0.9, used))) - 14, 0)  # in the middle, until the right half is needed
    Y0, STEP = 650, 196
    m = P(t, worse + 0.1, across + 0.7)
    f = a * ap(t, t0 + 0.3)
    txt(c, "100 people who are new to care", 110, 262, "s", 34, WHITE, a * ap(t, new) * (1 - P(t, worse, worse + 0.3)))
    txt(c, "100 people in care, across all the months", 110, 262, "s", 34, WHITE, a * ap(t, across))
    line(c, 104, Y0 + 2, 110 + 5 * STEP - 16, Y0 + 2, MUTED, f, 2)
    spot = lambda g, i: (126 + g * STEP + i % 6 * 29.6, Y0 - 22 - i // 6 * 39)
    for i in range(100):
        (g0, i0), (g1, i1) = NEW[i], ALL[i]
        e = ap(t, new + 0.1 + i * 0.008, 0.3)
        u = io(clamp(m * 2.2 - (i % 23) / 23 * 1.2))
        (xa, ya), (xb, yb) = spot(g0, i0), spot(g1, i1)
        hop = 40 * math.sin(math.pi * u) * (g0 != g1)
        person(c, lerp(xa, xb, u), lerp(ya, yb, u) - hop, 25, mix(GR[g0], GR[g1], u), a * e)
    for g in range(5):
        x = 110 + g * STEP + 90
        badge(c, x, Y0 + 44, 27, g + 1, f)
        txt(c, eur(1000 * PCT[g]), x, Y0 + 112, "b", 32, LIME if g else SOFT, f, 0.5)
        k = round(lerp(NEW_N[g], ALL_N[g], io(m)))
        rows = lerp((NEW_N[g] - 1) // 6, (ALL_N[g] - 1) // 6, io(m))
        txt(
            c,
            str(k),
            x,
            Y0 - 58 - rows * 39,
            "b",
            42,
            WHITE,
            a * ap(t, new + 0.5) * (1 - 0.9 * math.sin(math.pi * m) ** 0.5),
            0.5,
        )
    # what they get, on average
    q = a * ap(t, p38 - 0.5)
    v = AVG0 * io(P(t, p38 - 0.4, p38 + 0.5)) + (AVG1 - AVG0) * io(P(t, worse + 0.3, p54 + 0.3))
    X = lambda u: 110 + u * 964
    txt(c, "What they get on average, of the agreed amount", 110, 832, "s", 30, WHITE, q)
    rect(c, 110, 858, 964, 56, LINE, q, 10)
    rect(c, 110, 858, 964 * v, 56, LIME, q, 10)
    txt(c, f"{v:.0%}", X(v) - 16, 901, "b", 44, INK, q * P(v, 0.1, 0.2), 1)
    g = a * ap(t, p54)
    line(c, X(AVG0), 850, X(AVG0), 922, INK, g, 5)
    txt(c, f"{AVG0:.0%}", X(AVG0), 956, "s", 28, SOFT, g, 0.5)
    c.restore()
    # what the annuities of one policy cost, with the right average and with the wrong one
    f = a * ap(t, used)
    full, low = D["both"][0]["sum"]["ANNUITY"], D["both"][0]["sum"]["ANNUITY"] * AVG0 / AVG1
    K, YB = 470 / full, 858
    txt(c, "The annuities of one policy", 1220, 262, "s", 34, WHITE, f)
    line(c, 1214, YB + 2, 1824, YB + 2, MUTED, f, 2)
    for x, v, s, l in ((1260, low, used + 0.3, f"with {AVG0:.0%}"), (1560, full, used + 1.0, "grade by grade")):
        e = out(P(t, s, s + 0.7))
        rect(c, x, YB - v * K * e, 220, v * K * e, LIME, a * (1 if v == full else 0.72), 12)
        txt(c, eur(v), x + 110, YB - v * K * e + 56, "b", 46, INK, a * P(e, 0.6, 1), 0.5)
        txt(c, l, x + 110, YB + 44, "s", 30, WHITE, a * ap(t, s), 0.5)
    g = a * ap(t, miss)
    hatch(c, 1260, YB - full * K, 220, (full - low) * K - 5, RED, g)
    dashbox(c, 1261, YB - full * K, 218, (full - low) * K - 6, RED, g, 10, 3)
    txt(c, "30% missed", 1370, YB - full * K - 20, "b", 36, mix(RED, WHITE, 0.35), g, 0.5)
    txt(
        c,
        "In both pictures, the shares are the model’s. Its starting shares are delib’s assumption.",
        96,
        988,
        "r",
        22,
        MUTED,
        a * ap(t, new + 0.5),
    )


MARGINS = [  # what is assumed, and how far the price moves it away from the best estimate
    ("Coming to need care", D["margin"]["inc"] - 1),
    ("Getting worse", D["margin"]["det"] - 1),
    ("Getting better", D["margin"]["rec"] - 1),
    ("Deaths in care", D["margin"]["care_mort"] - 1),
    ("Deaths of the healthy", D["margin"]["act_mort"] - 1),
    ("Cancelling", -1),
]


def s_basis(c, t, a, t0):
    T = lambda w, d=0: at("basis", w, d)
    head(c, t, a, t0, "The model", "Where the price comes from")
    ann, cost, intr, cau, more, few, nob, best, dif = (
        T("the annuities", -0.05),
        T("and the costs", -0.05),
        T("at one percent", -0.05),
        T("on cautious", -0.05),
        T("more people come", -0.05),
        T("fewer recover", -0.05),
        T("and nobody", -0.05),
        T("The projection then", 0.2),
        T("The difference", -0.05),
    )
    # a seesaw: the premiums on one side, what they have to pay for on the other
    p = D["price"]
    K = 330 / p["premiums"]
    costs = p["admin"] + p["sale"] + p["share"]
    PX, PY = 500, 800
    hl = p["annuities"] * K * out(P(t, ann, ann + 0.6))
    hc = costs * K * out(P(t, cost, cost + 0.5))
    u = io(P(t, cost + 0.1, cau + 0.2))  # the premium rises until the two sides balance
    hp = p["premiums"] * K * u
    th = 10 * clamp((hl + hc - hp) / 330)
    f = a * ap(t, t0 + 0.3)
    c.save()
    c.rotate(th, PX, PY)
    rect(c, PX - 380, PY - 8, 760, 16, SOFT, f, 8)
    rect(c, PX - 330, PY - 12 - hp, 230, hp, AMBER, f, 10)
    txt(c, "premiums", PX - 215, PY - 12 - hp / 2 + 12, "b", 38, INK, a * P(u, 0.4, 0.7), 0.5)
    rect(c, PX + 100, PY - 12 - hl, 230, hl, LIME, f, 10)
    txt(c, "annuities", PX + 215, PY - 12 - hl / 2 - 4, "b", 38, INK, a * P(t, ann + 0.3, ann + 0.6), 0.5)
    txt(
        c,
        f"{p['annuities'] / p['premiums']:.0%}",
        PX + 215,
        PY - 12 - hl / 2 + 40,
        "s",
        32,
        INK,
        a * P(t, ann + 0.3, ann + 0.6),
        0.5,
    )
    rect(c, PX + 100, PY - 16 - hl - hc, 230, hc, MUTED, f, 8)
    txt(
        c,
        f"costs {costs / p['premiums']:.0%}",
        PX + 215,
        PY - 16 - hl - hc / 2 + 10,
        "b",
        28,
        INK,
        a * P(t, cost + 0.3, cost + 0.5),
        0.5,
    )
    c.restore()
    tri = skia.Path()
    tri.moveTo(PX, PY + 6)
    tri.lineTo(PX + 54, PY + 92)
    tri.lineTo(PX - 54, PY + 92)
    tri.close()
    c.drawPath(tri, pt(SOFT, f))
    g = a * ap(t, cost + 0.2)
    txt(c, f"€{D['premium'] * u:.2f}", PX - 215, 352, "b", 74, AMBER, g, 0.5)
    txt(c, "a month", PX - 215, 394, "r", 30, SOFT, g, 0.5)
    txt(c, "Both sides valued at the start, with 1% interest a year", PX, 948, "s", 29, WHITE, a * ap(t, intr), 0.5)
    # the two sets of assumptions
    X0, XC, KX, Y0, DY = 1010, 1570, 5.6, 408, 88
    sw = io(P(t, best, best + 0.8))
    f = a * ap(t, cau)
    card(c, X0, 222, 814, 108, mix(AMBER, TEAL, sw), f, 18, mix(INK, mix(AMBER, TEAL, sw), 0.12))
    txt(c, "Cautious, for the price", X0 + 32, 270, "b", 36, WHITE, f * (1 - P(sw, 0.2, 0.5)))
    txt(c, "Rechnungsgrundlagen erster Ordnung", X0 + 32, 310, "r", 26, SOFT, f * (1 - P(sw, 0.2, 0.5)))
    txt(c, "Best estimate, for the projection", X0 + 32, 270, "b", 36, WHITE, f * P(sw, 0.5, 0.8))
    txt(c, "Rechnungsgrundlagen zweiter Ordnung", X0 + 32, 310, "r", 26, SOFT, f * P(sw, 0.5, 0.8))
    yb = Y0 + 5 * DY + 62
    for i, (l, v) in enumerate(MARGINS):
        s = (more, more + 0.5, few, few + 0.35, few + 0.7, nob)[i]
        y = Y0 + i * DY
        txt(c, l, X0 + 32, y + 40, "s", 30, WHITE, f)
        w = clamp(abs(v), 0, 0.34) * 100 * KX
        e = out(P(t, s, s + 0.5))
        x = XC if v > 0 else XC - w * e
        rect(c, x, y + 8, w * e * (1 if v > 0 else 1), 46, AMBER, a * e * (1 - sw), 8)
        if sw > 0:
            x = XC if v > 0 else XC - w
            hatch(c, x, y + 8, w, 46, AMBER, a * sw * ap(t, dif))
            dashbox(c, x, y + 8, w, 46, AMBER, a * sw, 8, 2.5)
        l2 = "nobody" if v == -1 else f"{v:+.0%}".replace("-", "−")
        q = a * ap(t, s + 0.15)
        txt(
            c,
            l2,
            (XC + w + 14) if v > 0 else (XC - w - 14),
            y + 42,
            "b",
            32,
            mix(AMBER, WHITE, 0.3),
            q * (1 - 0.35 * sw),
            0 if v > 0 else 1,
        )
    line(c, XC, Y0 - 12, XC, yb, mix(SOFT, TEAL, sw), f, lerp(3, 7, sw))
    txt(c, "best estimate", XC, Y0 - 24, "s", 27, mix(SOFT, TEAL, sw), f, 0.5)
    g = a * ap(t, dif)
    hatch(c, X0 + 32, 922, 44, 36, AMBER, g)
    dashbox(c, X0 + 32, 922, 44, 36, AMBER, g, 6, 2.5)
    txt(c, "the insurer’s safety margin", X0 + 92, 952, "b", 34, AMBER, g)
    txt(
        c,
        "The sizes of the margins are delib’s assumptions. The price also assumes half women and half men. Living longer costs the insurer more: it leaves more time to need care.",
        96,
        990,
        "r",
        21,
        MUTED,
        a * ap(t, cau + 0.4),
    )


M, KP = D["month"], 1000  # the month that is taken apart: thirty-five years on, for a thousand policies
SIX = [KP * G["healthy"][M]] + [KP * v for v in G["pg"][M]]  # the healthy, and the five care grades
V = {k: KP * G[k][M] for k in ("prem", "ANNUITY", "LAPSE", "exp", "cexp", "net", "payers", "paid", "dead", "lapsed")}
V |= {k: KP * v for k, v in D["moves"].items()}
IF_ = [KP * v for v in G["pif"]] + [0.0]
COSTS = V["exp"] + V["cexp"]
SIDE = (198, 212, 232)  # a move to another group, neither money nor a loss
STEPS = [
    ("premiums(420)", f"{V['payers']:.2f} policies × €{D['premium']:.2f}", V["prem"], AMBER, "First, premiums", 0),
    (
        'claims(420, "ANNUITY")',
        f"{V['paid']:.2f} annuities, at grades 2 to 5",
        -V["ANNUITY"],
        LIME,
        "Then the annuities",
        0,
    ),
    ("expenses, claim_expenses", "running the policies, and paying the annuities", -COSTS, MUTED, "Then the costs", 0),
    ("pols_entry(420, g)", "new cases, from the healthy", V["new"], GR[2], "new cases", 2),
    (
        "p_pg_worse, p_pg_better",
        f"{V['worse']:.2f} go one grade up, {V['better']:.2f} one grade down",
        V["worse"] + V["better"],
        SIDE,
        "one grade up",
        2,
    ),
    (
        "pols_death(420)",
        f"{V['dead'] - V['die']:.2f} of the healthy, {V['die']:.2f} of those in care",
        V["dead"],
        RED,
        "Then come the deaths",
        2,
    ),
    (
        'claims(420, "LAPSE")',
        f"{V['lapsed']:.2f} cancel × {eur(D['rkw'])}",
        -V["LAPSE"],
        PINK,
        "And last",
        0,
    ),
    ("pols_if(421)", "left for the next month", IF_[M + 1], TEAL, "only among", 1),
]
SHOW = [round(SIX[0])] + [int(v) for v in SIX[1:]]  # dots: rounded so that those in care add up to 92
for _g in sorted(range(1, 6), key=lambda g: int(SIX[g]) - SIX[g])[: 92 - sum(SHOW[1:])]:
    SHOW[_g] += 1
LEFT = sorted(int(v) for v in np.random.default_rng(6).choice(1000, sum(SHOW), replace=False))
WHERE = {d: j for j, d in enumerate(LEFT)}
KIND = [k for k, n in enumerate(SHOW) for _ in range(n)]
FIRST = [sum(SHOW[:k]) for k in range(6)]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    S = lambda w, d=0: at("steps", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    tak, yrs, left, care = T("Take a"), T("thirty-five"), T("Two hundred"), T("and ninety-two", -0.05)
    txt(c, "Projection[1], t = 420, × 1,000 policies", 1824, 96, "m", 27, MUTED, a * ap(t, yrs), 1)
    on = [S(s[4], -0.1) for s in STEPS]
    on[7] += 0.9
    for i, (n, l, v, col, _, dp) in enumerate(STEPS):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 7 else 0))
        wave = 0.75 * math.sin(math.pi * P(t, t0 + 0.7 + i * 0.2, t0 + 1.3 + i * 0.2))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.36, 1, max(h, wave))
        y = 226 + i * 92
        card(c, 96, y, 950, 80, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 140, y + 40, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 140, y + 49, "s", 25, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 184, y + 35, "M", 26, WHITE, f)
        txt(c, l, 184, y + 65, "r", 23, SOFT, f)
        txt(c, num(v, dp) if dp else eur(v), 1020, y + 54, "b", 40, SOFT if col == MUTED else col, f * h, 1)
    # a thousand policies, and where the women are who are left
    X0, W_ = 1100, 724
    f = a * ap(t, tak)
    txt(c, "1,000 policies", X0, 262, "s", 30, SOFT, f * (1 - P(t, left - 0.3, left)))
    txt(c, f"After 35 years: {IF_[M]:.0f} left", X0, 262, "s", 30, WHITE, a * ap(t, left))
    txt(c, "1 dot = 1 policy", X0 + W_, 262, "r", 23, MUTED, f, 1)
    srt = io(P(t, left + 0.5, care + 0.5))
    BX = [(X0, 204)] + [(X0 + 212 + g * 103.2, 99) for g in range(5)]
    COL = [TEAL] + GR
    die, last, new, up, dn = on[5], on[6], on[3], on[4], S("one grade down", -0.05)
    g = a * ap(t, left + 0.9)
    for k, (x, w) in enumerate(BX):
        card(c, x, 284, w, 226, COL[k], g, 14, mix(INK, COL[k], 0.1))
        if k:
            badge(c, x + w / 2, 538, 18, k, g)
        else:
            txt(c, "Healthy", x + w / 2, 547, "s", 27, TEAL, g, 0.5)
        txt(c, f"{SIX[k]:.1f}", x + w / 2, 590, "b", 31, WHITE, g, 0.5)
        s = on[0] if k < 2 else on[1] + 0.15 + (k - 2) * 0.28
        v = SIX[k] * (D["premium"] if k < 2 else 1000 * PCT[k - 1])
        txt(
            c,
            f"{'+' if k < 2 else '−'}{v:,.0f}",
            x + w / 2,
            626,
            "s",
            26 if k == 0 else 23,
            AMBER if k < 2 else LIME,
            a * ap(t, s),
            0.5,
        )
    spots = lambda k, m: (
        (X0 + 15 + m % 12 * 15.8, 299 + m // 12 * 13) if k == 0 else (BX[k][0] + 18 + m % 4 * 21, 303 + m // 4 * 20)
    )
    moves = {  # one dot for each way: (from, place there, to, when)
        "new": (0, 9, 2, new),
        "up": (3, 5, 4, up),
        "down": (4, 2, 3, dn),
    }
    fly = {FIRST[k] + m: (to, s) for k, m, to, s in moves.values()}
    lost = {
        FIRST[0] + 75: (RED, die),
        FIRST[5] + 6: (RED, die + 0.15),
        FIRST[4] + 9: (RED, die + 0.3),
        FIRST[0] + 128: (PINK, last),
    }
    gone = P(t, yrs, left)
    for i in range(1000):
        x, y = X0 + 8 + i % 50 * 14.45, 296 + i // 50 * 10.8
        e = a * ap(t, tak + 0.05 + (i % 50 + i // 50) * 0.006, 0.3)
        if i not in WHERE:
            z = clamp((gone - (i * 0.618 % 1) * 0.8) / 0.2)
            circ(c, x, y, 4, mix(TEAL, DIM, z), e * lerp(1, 0.35, z) * (1 - srt))
            continue
        j = WHERE[i]
        k = KIND[j]
        sx, sy = spots(k, j - FIRST[k])
        col, r = mix(TEAL, COL[k], srt), lerp(4, 5.3 if k == 0 else 6.4, srt)
        x, y = lerp(x, sx, srt), lerp(y, sy, srt)
        if j in fly:
            to, s = fly[j]
            u = io(P(t, s, s + 0.9))
            tx, ty = spots(to, SHOW[to])
            x, y = lerp(x, tx, u), lerp(y, ty, u) - 46 * math.sin(math.pi * u)
            col, r = mix(col, COL[to], u), lerp(r, 6.4, u) + 5 * math.sin(math.pi * P(t, s, s + 1.1))
        if j in lost:
            cl, s = lost[j]
            u = P(t, s, s + 0.3)
            col, r = mix(col, cl, u), r + 4 * math.sin(math.pi * P(t, s, s + 0.9))
            e *= lerp(1, 0.25, P(t, s + 0.9, s + 1.5))
        circ(c, x, y, r, col, e)
    for x, y, s, l, col in (
        (X0, 660, new, f"{V['new']:.2f} new", GR[2]),
        (X0 + 176, 660, up, f"{V['worse']:.2f} grade up", SIDE),
        (X0 + 397, 660, dn, f"{V['better']:.2f} grade down", SIDE),
        (X0, 718, die, f"{V['dead']:.2f} die", RED),
        (X0 + 176, 718, last, f"{V['lapsed']:.2f} cancel", PINK),
    ):
        pill(c, x, y, l, col, a * ap(t, s + 0.1), 23)
    # the month's money, to scale
    parts = ((V["ANNUITY"], LIME, on[1]), (COSTS, MUTED, on[2]), (V["LAPSE"], PINK, on[6]))
    kx, x = (W_ - 62) / sum(v for v, _, _ in parts), X0 + 62
    txt(c, "Money this month", X0, 822, "s", 28, WHITE, a * ap(t, on[0]))
    txt(c, "In", X0, 872, "s", 28, SOFT, a * ap(t, on[0]))
    w = V["prem"] * kx
    rect(c, x, 842, w * out(P(t, on[0], on[0] + 0.6)), 42, AMBER, a, 7)
    txt(c, eur(V["prem"]), x + w + 14, 874, "b", 30, AMBER, a * ap(t, on[0] + 0.3))
    txt(c, "Out", X0, 926, "s", 28, SOFT, a * ap(t, on[1]))
    for v, col, s in parts:
        rect(c, x, 896, max(0, v * kx - 3) * out(P(t, s, s + 0.7)), 42, col, a, 7)
        x += v * kx
    four = S("four times", -0.05)
    q = a * ap(t, four) * (1 - ap(t, on[2] + 0.3))
    for i in range(4):
        dashbox(c, X0 + 62 + i * w + 2, 898, w - 5, 38, INK, q, 5, 3)
    txt(c, "4 times the premiums", X0 + 62, 972, "s", 27, LIME, q)
    txt(c, f"this month: {eur(V['net'])}", X0 + W_, 972, "b", 34, WHITE, a * ap(t, on[6] + 0.6), 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    txt(c, "Projection[1], × 1,000 policies", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1 = T("And so on", 0.1), T("one hundred and ten", 0.3)
    s = M + (N - 8 - M) * io(P(t, s0, s1)) ** 1.4
    last = min(N - 1, int(s) + 7) if t > s0 else M + int(P(t, T("opens the"), T("opens the") + 0.1))
    cols = [
        ("t", 158, WHITE),
        ("age", 232, SOFT),
        ("in force", 366, TEAL),
        ("in care", 484, GR[3]),
        ("annuities", 628, LIME),
        ("deaths", 742, RED),
        ("cancel", 854, PINK),
        ("next month", 1030, TEAL),
        ("cash flow, €", 1262, WHITE),
    ]
    card(c, 96, 226, 1194, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1274, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1194, 630))
    nx = T("opens the", -0.1)
    for i in range(max(M, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == M else ap(t, nx + 0.1 + min(i - M - 1, 6) * 0.2))
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1178, RH, (28, 44, 70), vis * 0.5, 8)
        row = (
            f"{i}",
            str(45 + i // 12),
            f"{IF_[i]:.2f}",
            f"{KP * G['care'][i]:.2f}",
            f"{KP * G['paid'][i]:.2f}",
            f"{KP * G['dead'][i]:.2f}",
            f"{KP * G['lapsed'][i]:.2f}",
            f"{IF_[i + 1]:.2f}",
            num(KP * G["net"][i] + 0.0 if abs(KP * G["net"][i]) >= 0.5 else 0, 0),
        )
        for (n, x, col), v in zip(cols, row):
            txt(c, v, x, y + 4, "M" if n == "next month" else "m", 24, col, vis, 1)
    for i in range(M, M + 4):  # what is left at the end of a month opens the next one
        e = P(t, nx + (i - M) * 0.3, nx + 0.4 + (i - M) * 0.3)
        y = Y + (i - s) * RH + 52
        if y > 200:
            pts = [(1038, y - 4), (1048, y - 4), (1048, y + 24), (384, y + 24), (384, y + RH - 4), (376, y + RH - 4)]
            poly(c, pts, TEAL, a * 0.9, 3, e)
    c.restore()
    X = lambda i: 1410 + i / (N - 1) * 414
    F_ = lambda v: 850 - v * 400
    e = a * ap(t, t0 + 0.4)
    txt(c, str(N if last >= N - 1 else last), 1824, 330, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e, 1)
    line(c, 1410, 850, 1824, 850, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1410, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"{v:.0%}", 1398, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in range(50, 111, 20):
        txt(c, str(g), X((g - 45) * 12), 884, "r", 23, MUTED, e, 0.5)
    idx = list(range(0, last, 6)) + [last]
    low = [(X(i), F_(G["healthy"][i])) for i in idx]
    area(c, low, [(x, 850) for x, _ in low], TEAL, e * 0.3)
    for g in range(5):
        top = [(X(i), F_(G["healthy"][i] + sum(G["pg"][i][: g + 1]))) for i in idx]
        area(c, top, low, GR[g], e)
        low = top
    poly(c, low, TEAL, e, 4)
    circ(c, *low[-1], 9, TEAL, e)
    txt(c, "age", 1824, 918, "r", 23, MUTED, e, 1)
    txt(c, "healthy", X(165), F_(0.2), "s", 27, TEAL, e, 0.5)
    txt(c, "in care", X(470), F_(0.4), "s", 27, GR[3], e * P(last, 430, 470), 0)


T0, T1 = [d["sum"] for d in D["both"]]  # one policy over the whole projection: hers, and the man's
PV0, PV1 = [d["present"] for d in D["both"]]  # the same, valued at the start with 1% interest a year
EVER = [d["ever"] for d in D["both"]]


def _fates():
    """What becomes of each of a thousand policies: [(kind, month of it, month of death)], in the order of their dots.

    The numbers are the model's expected counts, and each group changes as fast as the model says. Those who are paid an
    annuity die in the order in which they were first paid, which the model does not say: it only knows how many."""
    when = lambda v, n: [int(np.searchsorted(np.cumsum(v) / sum(v), (j + 0.5) / n)) for j in range(n)]
    k = [round(1000 * v) for v in (T0["lapsed"], D["both"][0]["never"], EVER[0])]
    assert k == [506, 181, 313]
    o = [(0, m, m) for m in when(G["lapsed"], k[0])] + [(1, m, m) for m in when(D["never"], k[1])]
    o += [(2, m, max(m, d)) for m, d in zip(when(D["first"], k[2]), when(D["after"], k[2]))]
    return [o[i] for i in np.random.default_rng(11).permutation(1000)]


FATE = _fates()
FCOL = (PINK, RED, LIME)
FY = (232, 486, 608)  # where each group stands once the dots are sorted
SPOT = {}
for _k in range(3):
    for _j, _i in enumerate(sorted((i for i, v in enumerate(FATE) if v[0] == _k), key=lambda i: FATE[i][1])):
        SPOT[_i] = (106 + _j % 50 * 19, FY[_k] + 9 + _j // 50 * 19)
STARTS = [1000 * sum(D["first"][i : i + 60]) for i in range(0, 660, 60)]  # by five years of age, from 45 on


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("fates", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    run, end = at("thousand", "from the first"), film.ST["fates"]
    cue = (T("About half", -0.1), T("A hundred and eighty", -0.1), T("Three hundred", -0.1))
    ten, s76, six, sum_ = T("most of them", -0.05), T("It starts", -0.05), T("runs for", -0.05), T("adds up to", -0.05)
    m = (N - 1) * P(t, run, end - 0.5) ** 1.3
    srt = io(P(t, end - 0.35, end + 0.75))
    txt(c, "Age", 1684, 142, "r", 34, MUTED, q, 1)
    txt(c, str(45 + (int(m) + 1) // 12 if m >= N - 1 else 45 + int(m) // 12), 1824, 146, "b", 72, WHITE, q, 1)
    hot = [ap(t, s, 0.4) for s in cue]
    act = [hot[i] * (1 - (ap(t, cue[i + 1], 0.4) if i < 2 else 0)) for i in range(3)]
    told = P(t, cue[0], cue[0] + 0.3)
    cnt = [0] * 3
    for i, (k, when, dies) in enumerate(FATE):
        x0, y0 = 106 + i % 50 * 19, 250 + i // 50 * 29
        x1, y1 = SPOT[i]
        gone = P(m, when, when + 8) if m < N - 1 else 1
        cnt[k] += gone > 0
        col = mix(TEAL, FCOL[k], min(1, gone * 3))
        al = lerp(1, 0.5, P(m, dies, dies + 8)) if k == 2 else lerp(1, 0.5, gone)
        al = lerp(al, lerp(0.42, 1, act[k]), max(told, srt * 0.999) if told else 0)
        r = 7.2 + (1.2 * gone * (1 - P(m, dies, dies + 8)) if k == 2 else 0)
        e = a * ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.008, 0.35)
        circ(c, lerp(x0, x1, srt), lerp(y0, y1, srt), r, col, al * e)
    f = a * ap(t, run - 0.2)
    text = (
        ("cancel", f"{1000 * sum(G['lapsed'][:120]):.0f} of them within ten years", 105, ten),
        ("die without an annuity", "nothing is paid", 38, cue[1] + 0.4),
        ("receive an annuity", "each of them, on average:", 48, s76),
    )
    for k, (l1, l2, h, s) in enumerate(text):
        y = FY[k] + h
        g = f * lerp(0.55, 1, act[k] if told else 0.6)
        txt(c, str(cnt[k]), 1226, y + 22, "b", 64, FCOL[k], g, 1)
        txt(c, l1, 1252, y - 2, "s", 34, WHITE, g)
        txt(c, l2, 1252, y + 36, "r", 27, SOFT, g * ap(t, s))
    # those who are paid: when it starts, for how long, and how much in all
    f = a * ap(t, s76)
    X0, BW, Y0, K = 112, 86, 950, 1.5
    txt(c, "Age at the first annuity", X0, 800, "s", 28, WHITE, f)
    line(c, X0 - 6, Y0 + 2, X0 + 11 * BW, Y0 + 2, MUTED, f, 2)
    for i, v in enumerate(STARTS):
        e = out(P(t, s76 + i * 0.05, s76 + 0.5 + i * 0.05))
        rect(c, X0 + i * BW, Y0 - v * K * e, BW - 8, v * K * e, LIME, a * 0.8, 5)
        txt(c, str(45 + 5 * i), X0 + i * BW - 2, Y0 + 32, "r", 23, MUTED, f, 0.5)
        if v > 3:
            txt(c, f"{v:.0f}", X0 + i * BW + (BW - 8) / 2, Y0 - v * K * e - 10, "s", 23, SOFT, f * P(e, 0.7, 1), 0.5)
    x = X0 + (D["both"][0]["start"] - 45) / 5 * BW
    line(c, x, 812, x, Y0, WHITE, f, 4)
    txt(c, "average", x - 12, 832, "s", 25, WHITE, f, 1)
    for i, (s, big, l) in enumerate(
        (
            (s76, f"{D['both'][0]['start']:.0f}", "years old at the start"),
            (six, f"{T0['paid'] / EVER[0] / 12:.1f}", "years of payments"),
            (sum_, eur(round(T0["ANNUITY"] / EVER[0], -2)), "in all"),
        )
    ):
        f = a * ap(t, s)
        y = 776 + i * 82
        txt(c, big, 1452, y, "b", 62, LIME, f, 1)
        txt(c, l, 1476, y - 4, "r", 31, SOFT, f)


OUTGO = (("ANNUITY", LIME), ("LAPSE", PINK), ("cost", MUTED))
G["cost"] = [x + y for x, y in zip(G["exp"], G["cexp"])]
YR = {k: [sum(G[k][i : i + 12]) for i in range(0, 600, 12)] for k in ("prem", "ANNUITY", "LAPSE", "cost", "net")}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    first, sale, more, on66, allin, tenth, rate, one = (
        T("The first month", -0.05),
        T("because the cost", -0.05),
        T("Then, for twenty", -0.05),
        T("From sixty-six", -0.05),
        T("In total", -0.05),
        T("about a tenth", -0.05),
        T("Interest closes", -0.05),
        T("one percent", -0.05),
    )
    X0, BW, Z, K = 228, 31.92, 486, 0.262
    X = lambda g: X0 + (g - 45) * BW
    for v in (500, 0, -500):
        line(c, X0, Z - v * K, X(95), Z - v * K, LINE if v else MUTED, q, 1.3 if v else 2)
        txt(c, eur(v), X0 - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    for i in range(50):
        s = first + i * 0.2 if i < 1 else (more + (i - 1) * 0.07 if i < 21 else on66 + (i - 21) * 0.05)
        x = X(45 + i) + 3
        g = out(P(t, s, s + 0.5))
        h = YR["prem"][i] * K * g
        rect(c, x, Z - h, BW - 6, h, AMBER, a, 4)
        y = Z + 2
        for k, col in OUTGO:
            h = YR[k][i] * K * g
            rect(c, x, y, BW - 6, max(0, h - (1.5 if h > 5 else 0)), col, a, 3 if h > 7 else 1)
            y += h
    u = P(t, more, more + 1.6) * 20 / 49 + P(t, on66, on66 + 1.6) * 29 / 49
    net = [(X(45.5 + i), Z - v * K) for i, v in enumerate(YR["net"])]
    poly(c, net, INK, q, 9, u)
    poly(c, net, WHITE, q, 4.5, u)
    x = 1824 + 29 - sum(58 + tw(l, "s", 24) for l in ("Premiums", "Annuities", "Cancelled", "Costs", "In minus out"))
    for l, col in (
        ("Premiums", AMBER),
        ("Annuities", LIME),
        ("Cancelled", PINK),
        ("Costs", MUTED),
        ("In minus out", WHITE),
    ):
        if col == WHITE:
            line(c, x, 232, x + 20, 232, col, q, 4)
        else:
            rect(c, x, 222, 20, 20, col, q, 5)
        txt(c, l, x + 29, 240, "s", 24, WHITE, q)
        x += 29 + tw(l, "s", 24) + 29
    for g in range(45, 96, 10):
        v = q * (1 - ap(t, on66)) if g == 65 else q
        txt(c, str(g), X(g) + (BW / 2 if g < 95 else 0), 744, "r", 24, MUTED, v, 0.5)
    txt(c, "age", X0 - 14, 744, "r", 24, MUTED, q, 1)
    f = a * ap(t, first) * (1 - ap(t, allin + 0.2))
    txt(c, f"First month: {eur(G['net'][0])}", X(46.6), 658, "b", 34, WHITE, f)
    txt(c, f"the sale costs {eur(D['price']['sale'])} at once", X(46.6), 696, "r", 28, SOFT, f * ap(t, sale))
    f = a * ap(t, on66)
    line(c, X(66), 276, X(66), 716, WHITE, f * 0.8, 3, [8, 9])
    txt(c, "66", X(66), 744, "b", 30, WHITE, f, 0.5)
    txt(c, "more comes in", X(66) - 18, 296, "s", 28, WHITE, a * ap(t, on66 + 0.1), 1)
    txt(c, "more goes out", X(66) + 18, 296, "s", 28, WHITE, a * ap(t, on66 + 0.1))
    # all the money in and out, before and after interest
    v_ = io(P(t, rate + 0.1, rate + 1.0))
    keys = ("ANNUITY", "LAPSE", "cost")
    tot = lambda d: [d["exp"] + d["cexp"] if k == "cost" else d[k] for k in keys]
    ins = lerp(T0["prem"], PV0["prem"], v_)
    outs = [lerp(x1, x2, v_) for x1, x2 in zip(tot(T0), tot(PV0))]
    kx = 620 / sum(tot(T0))
    f = a * ap(t, allin)
    txt(
        c,
        "One policy, from the first month to the last",
        228,
        812,
        "s",
        28,
        WHITE,
        f * (1 - P(t, rate - 0.1, rate + 0.2)),
    )
    txt(c, "The same, valued at the start with 1% interest a year", 228, 812, "s", 28, WHITE, a * ap(t, rate + 0.2))
    txt(c, "In", 214, 866, "s", 28, SOFT, f, 1)
    txt(c, "Out", 214, 930, "s", 28, SOFT, f, 1)
    rect(c, 228, 836, ins * kx * out(P(t, allin, allin + 0.6)), 42, AMBER, a, 7)
    x = 228
    e = out(P(t, allin + 0.3, allin + 1.0))
    for v, (_, col) in zip(outs, OUTGO):
        rect(c, x, 900, max(0, v * kx - 2) * e, 42, col, a, 5)
        x += v * kx * e
    txt(c, eur(round(ins)), 228 + ins * kx + 18, 868, "b", 34, AMBER, a * ap(t, allin + 0.4))
    txt(c, eur(round(sum(outs))), x + 18, 933, "b", 34, WHITE, a * ap(t, allin + 0.8))
    ratio = sum(tot(T0)) / T0["prem"] - 1
    txt(c, f"{ratio:.0%} more", x + 160, 933, "s", 30, SOFT, a * ap(t, tenth) * (1 - P(t, rate - 0.1, rate + 0.2)))
    f = a * ap(t, one)
    card(c, 1214, 790, 610, 162, TEAL, f, 18, mix(INK, TEAL, 0.1))
    txt(c, f"+{eur(PV0['net'])}", 1246, 896, "b", 76, TEAL, f)
    wrap(c, ("left over per policy,", "with 1% interest"), 1516, 862, "r", 29, SOFT, f, 0, 1.35)
    txt(
        c,
        "One policy, expected amounts, best estimate. Insurers share surplus with their customers (Überschussbeteiligung): the model leaves that out.",
        96,
        988,
        "r",
        21,
        MUTED,
        q,
    )


def s_unisex(c, t, a, t0):
    T = lambda w, d=0: at("unisex", w, d)
    head(c, t, a, t0, "The results", "One price for women and men")
    wom, lon, since, same, man, half, who = (
        T("Women live", -0.05),
        T("and need care", -0.05),
        T("But since", -0.05),
        T("must charge", -0.05),
        T("a man of", -0.05),
        T("only about half", -0.05),
        T("So the insurer", 0.1),
    )
    XC, WL, GAP_ = 960, 560, 250  # the middle, the longest bar, and half the width kept free for the labels
    f = a * ap(t, t0 + 0.3)
    for x, l in ((420, "Woman, 45"), (1500, "Man, 45")):
        person(c, x - 104, 262, 62, WHITE, f)
        txt(c, l, x - 52, 276, "b", 42, WHITE, f)
    d0, d1 = D["both"]
    yrs = [d["sum"]["paid"] / d["ever"] / 12 for d in (d0, d1)]
    rows = (
        (wom, "Dying within a year", "at 80, if healthy", (d0["die"], d1["die"]), lambda v: f"{v:.1%}", RED),
        (lon, "Years of annuity", "for those who receive one", yrs, lambda v: f"{v:.1f}", LIME),
        (same, "Premium", "a month", (D["premium"],) * 2, lambda v: f"€{v:.2f}", AMBER),
        (man, "Annuities", "expected, for one policy", (T0["ANNUITY"], T1["ANNUITY"]), eur, LIME),
        (who, "Left for the insurer", "with 1% interest", (PV0["net"], PV1["net"]), lambda v: f"+{eur(v)}", TEAL),
    )
    for i, (s, l1, l2, v, form, col) in enumerate(rows):
        y = 346 + i * 124
        q = a * ap(t, s)
        big = max(v)
        ww = WL * (0.62 if i == 2 else 1)
        e = out(P(t, s, s + 0.7))
        late = ap(t, half) if i == 3 else 1
        txt(c, l1, XC, y + 38, "b", 34, WHITE, q, 0.5)
        txt(c, l2, XC, y + 74, "r", 26, SOFT, q, 0.5)
        for k, side in ((0, -1), (1, 1)):
            w = v[k] / big * ww * (e if k == 0 or i != 3 else out(P(t, half - 0.3, half + 0.5)))
            x = XC + side * GAP_ + (-w if side < 0 else 0)
            rect(c, x, y, w, 88, col, a, 12)
            s_ = form(v[k])
            inside = v[k] / big * ww > tw(s_, "b", 44) + 50
            xt = XC + side * (GAP_ + (24 if inside else w + 18))
            vis = q * (1 if k == 0 or i != 3 else late)
            txt(c, s_, xt, y + 60, "b", 44, INK if inside else WHITE, vis, 1 if side < 0 else 0)
    q = a * ap(t, since + 0.2)
    txt(
        c,
        "New contracts in the EU: one price for both since 21 December 2012. The price assumes half women, half men. No surplus is shared out in this run.",
        96,
        988,
        "r",
        21,
        MUTED,
        q,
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
            ("Pflege_DE_S", "the model", "the model"),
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
    txt(c, "delib/products/pflegerentenversicherung", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "grades", "price"), ("The model", "model", "repeat"), ("The results", "thousand", "unisex")],
)
