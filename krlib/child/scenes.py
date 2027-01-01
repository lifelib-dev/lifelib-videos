"""Children's Insurance explainer: the product, and the Child_KR_S model of krlib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(
    __file__,
    hold=dict(product=0.7, birth=0.5, hundred=0.6, waiver=0.4, savings=0.7, clocks=0.5, rates=0.6, month=1.0, thousand=0.6)
    | dict(cash=0.9, interest=1.2),
)
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal the child and the cover, pink the parent, peach the cover for
# newborns, blue hospital days, purple illness, lime injuries, disability and damage to others, green the savings, red
# death, grey the insurer's costs, and light grey the policies that are given up.
D = film.data
N, BIRTH, PAYS = D["n"], D["birth"], D["pays"]  # months of cover, before the birth, and with a premium
SUM, M = D["sums"], D["month"]
SKIN, HAIR = (246, 196, 164), (110, 78, 66)
GONE = (176, 188, 204)  # a policy that was given up


def won(v, d=0):
    return f"{'−' if v < 0 else ''}₩{abs(v):,.{d}f}"


def million(v, d=1):
    return f"₩{v / 1e6:.{d}f} million"


# ---------- figures ----------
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


def arc(c, x, y, rx, ry, a0, sweep, col, a, w):
    if a > 0.004:
        c.drawArc(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), a0, sweep, False, pt(col, a, w, True))


def baby(c, x, y, r, a=1.0, wake=0.0, col=TEAL):
    """a baby in a blanket: (x, y) and r are the centre and the radius of the face; wake 0 asleep, 1 awake"""
    if a < 0.004:
        return
    c.saveLayerAlpha(None, int(255 * clamp(a)))
    p = skia.Path()  # the blanket
    p.moveTo(x - 1.3 * r, y)
    p.cubicTo(x - 1.5 * r, y + 1.7 * r, x - 0.8 * r, y + 3.0 * r, x, y + 3.0 * r)
    p.cubicTo(x + 0.8 * r, y + 3.0 * r, x + 1.5 * r, y + 1.7 * r, x + 1.3 * r, y)
    p.close()
    c.drawPath(p, pt(col))
    circ(c, x, y, 1.3 * r, col)
    dark = mix(col, INK, 0.35)
    c.save()
    c.clipPath(p, True)
    p = skia.Path()  # its folds
    p.moveTo(x - 1.33 * r, y + 0.75 * r)
    p.cubicTo(x - 0.5 * r, y + 1.5 * r, x + 0.35 * r, y + 1.75 * r, x + 1.12 * r, y + 1.78 * r)
    c.drawPath(p, pt(dark, 1, 0.09 * r, True))
    p = skia.Path()
    p.moveTo(x + 1.33 * r, y + 0.75 * r)
    p.cubicTo(x + 1.0 * r, y + 1.15 * r, x + 0.7 * r, y + 1.35 * r, x + 0.3 * r, y + 1.5 * r)
    c.drawPath(p, pt(dark, 1, 0.09 * r, True))
    c.restore()
    circ(c, x, y, r, SKIN)
    p = skia.Path()  # a curl
    p.moveTo(x - 0.1 * r, y - 0.97 * r)
    p.cubicTo(x - 0.05 * r, y - 0.55 * r, x + 0.42 * r, y - 0.6 * r, x + 0.24 * r, y - 0.83 * r)
    c.drawPath(p, pt(HAIR, 1, 0.1 * r, True))
    for s in (-1, 1):
        circ(c, x + 0.6 * s * r, y + 0.32 * r, 0.17 * r, PINK, 0.5)
        arc(c, x + 0.4 * s * r, y + 0.02 * r, 0.17 * r, 0.12 * r, 10, 160, HAIR, 1 - wake, 0.08 * r)
        circ(c, x + 0.4 * s * r, y + 0.04 * r, 0.11 * r, HAIR, wake)
        circ(c, x + 0.4 * s * r + 0.035 * r, y + 0.0 * r, 0.035 * r, WHITE, wake)
    arc(c, x, y + 0.34 * r, lerp(0.1, 0.24, wake) * r, lerp(0.06, 0.18, wake) * r, 15, 150, HAIR, 1, 0.08 * r)
    c.restore()


TALL = ((0, 0.4), (1, 0.44), (5, 0.62), (10, 0.79), (16, 0.97), (20, 1.0), (68, 1.0), (85, 0.94), (100, 0.9))


def walker(c, x, y, h, age, phase, col, a=1.0):
    """a person who walks and grows old: (x, y) = the ground below, h = the height of a grown-up"""
    if a < 0.004:
        return
    k = h * month_at(age, TALL)
    old = P(age, 66, 92)
    lean = 0.27 * old
    r = k * month_at(age, ((1, 0.155), (20, 0.1)))
    hip = (x - 0.03 * k * old, y - 0.45 * k)
    sh = (hip[0] + 0.33 * k * math.sin(lean), hip[1] - 0.33 * k * math.cos(lean))
    step = (0.15 - 0.06 * old) * k
    c.saveLayerAlpha(None, int(255 * clamp(a)))
    for s, shade in ((-1, 0.28), (1, 0)):
        foot = (hip[0] + s * step * math.sin(phase), y - 0.05 * k * max(0, s * math.cos(phase)) - 0.045 * k)
        knee = ((hip[0] + foot[0]) / 2 + 0.035 * k, (hip[1] + foot[1]) / 2)
        poly(c, [hip, knee, foot], mix(col, INK, shade), 1, 0.095 * k)
    hand = (sh[0] - 0.55 * step * math.sin(phase) + 0.02 * k, sh[1] + 0.3 * k)
    poly(c, [sh, hand], mix(col, INK, 0.28), 1, 0.07 * k)
    line(c, *hip, *sh, col, 1, 0.17 * k)
    circ(c, sh[0] + (0.07 * k + r) * math.sin(lean * 1.5), sh[1] - (0.055 * k + r) * math.cos(lean * 1.5), r, col)
    f = P(age, 70, 76)
    front = lerp(sh[0] + 0.55 * step * math.sin(phase), sh[0] + 0.17 * k, f)
    hand = (front, sh[1] + lerp(0.3, 0.24, f) * k)
    poly(c, [sh, hand], col, 1, 0.07 * k)
    line(c, hand[0], hand[1], hand[0] + 0.05 * k, y - 0.01 * k, WHITE, f, 0.03 * k)
    c.restore()


def umbrella(c, x, y, s, col, a=1.0):
    """an umbrella, s = its width, (x, y) = the middle of its lower edge"""
    if a < 0.004:
        return
    line(c, x, y - 0.45 * s, x, y + 0.42 * s, SOFT, a, 0.028 * s)
    arc(c, x + 0.05 * s, y + 0.42 * s, 0.05 * s, 0.06 * s, 0, 180, SOFT, a, 0.028 * s)
    p = skia.Path()
    p.moveTo(x - s / 2, y)
    p.cubicTo(x - 0.46 * s, y - 0.56 * s, x + 0.46 * s, y - 0.56 * s, x + s / 2, y)
    for i in range(4):
        x1 = x + s / 2 - i * s / 4
        p.quadTo(x1 - s / 8, y - 0.1 * s, x1 - s / 4, y)
    p.close()
    c.drawPath(p, pt(col, a))


def plaster(c, x, y, s, a=1.0, turn=-38):
    """a sticking plaster, s = its length: an illness or an injury"""
    if a < 0.004:
        return
    c.save()
    c.translate(x, y)
    c.rotate(turn)
    rect(c, -s / 2 - 4, -0.2 * s - 4, s + 8, 0.4 * s + 8, INK, a, 0.2 * s + 4)
    rect(c, -s / 2, -0.2 * s, s, 0.4 * s, SKIN, a, 0.2 * s)
    rect(c, -0.19 * s, -0.2 * s, 0.38 * s, 0.4 * s, mix(SKIN, WHITE, 0.55), a)
    for i in (-1, 1):
        for j in (-1, 1):
            circ(c, 0.08 * s * i, 0.08 * s * j, 0.025 * s, mix(SKIN, INK, 0.45), a)
    c.restore()


def dashbox(c, x, y, w, h, col, a, r=14, sw=3, dash=(14, 11)):
    if a > 0.004 and w > 0 and h > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, dash))


def dashring(c, x, y, r, col, a, sw=4, dash=(15, 13)):
    if a > 0.004:
        c.drawCircle(x, y, r, pt(col, a, sw, True, dash))


# the covers, each drawn in a box of 120 x 120 whose middle is (x, y)
def i_bed(c, x, y, a):
    line(c, x - 56, y - 30, x - 56, y + 46, BLUE, a, 9)
    line(c, x + 56, y + 2, x + 56, y + 46, BLUE, a, 9)
    line(c, x - 56, y + 24, x + 56, y + 24, BLUE, a, 9)
    circ(c, x - 32, y - 4, 13, WHITE, a)
    rect(c, x - 14, y - 10, 66, 24, mix(BLUE, WHITE, 0.55), a, 10)


def i_bone(c, x, y, a):
    c.save()
    c.translate(x, y)
    c.rotate(-38)
    for s in (-1, 1):
        for j in (-1, 1):
            circ(c, s * 50, j * 12, 14, LIME, a)
        p = skia.Path()
        for i, (u, v) in enumerate(((50, -9), (9, -9), (3, -3), (11, 3), (5, 9), (50, 9))):
            (p.lineTo if i else p.moveTo)(s * u + (0 if s > 0 else -3), v)
        p.close()
        c.drawPath(p, pt(LIME, a))
    c.restore()


def i_ribbon(c, x, y, a):
    p = skia.Path()
    p.moveTo(x - 30, y + 54)
    p.cubicTo(x + 18, y - 4, x + 34, y - 52, x, y - 52)
    p.cubicTo(x - 34, y - 52, x - 18, y - 4, x + 30, y + 54)
    c.drawPath(p, pt(PURPLE, a, 20, False))


def i_chair(c, x, y, a):
    circ(c, x - 8, y + 20, 32, LIME, a, 8)
    circ(c, x + 42, y + 42, 10, LIME, a, 7)
    poly(c, [(x - 44, y - 50), (x - 24, y - 50), (x - 18, y - 4), (x + 28, y - 4), (x + 38, y + 26)], LIME, a, 9)
    line(c, x - 21, y - 26, x + 20, y - 26, LIME, a, 8)


def i_window(c, x, y, a):
    rect(c, x - 50, y - 50, 84, 100, LIME, a, 8, 8)
    line(c, x - 8, y - 50, x - 8, y + 50, LIME, a, 6)
    line(c, x - 50, y, x + 34, y, LIME, a, 6)
    for k in range(7):
        an = k * 2 * math.pi / 7 + 0.35
        line(c, x + 12, y + 6, x + 12 + 31 * math.cos(an), y + 6 + 31 * math.sin(an), WHITE, a, 3)
    circ(c, x + 36, y + 18, 23, INK, a)
    circ(c, x + 36, y + 18, 18, RED, a)
    arc(c, x + 36, y + 2, 18, 20, 35, 110, WHITE, a, 3)


# ---------- a hundred years ----------
def ring(c, x, y, r, a, p, big=1.0):
    """a clock of a hundred years, one tick a year: amber with a premium, teal without; p = how far it has run"""
    for i in range(100):
        an = math.radians(i * 3.6 + 1.8 - 90)
        f = clamp(p * 100 - i)
        col = mix(LINE, AMBER if i < PAYS / 12 else TEAL, f)
        r0 = r * lerp(0.9, 0.865, f)
        line(c, x + r0 * math.cos(an), y + r0 * math.sin(an), x + r * math.cos(an), y + r * math.sin(an), col, a, r * 0.029)
    for v in (20, 40, 60, 80, 100):
        an = math.radians(v * 3.6 - 90)
        f = P(p, v / 100 - 0.03, v / 100)
        col = mix(MUTED, AMBER if v == 20 else WHITE, f)
        z = round((46 if v in (20, 100) else 34) * big)
        txt(c, str(v), x + (r + 46 * big) * math.cos(an), y + (r + 46 * big) * math.sin(an) + z * 0.36, "b", z, col, a, 0.5)


PITCH = 17.28  # the strip of months: a column for each of the 100 years, and a row for each month of the year


def strip(c, x0, y0, a, upto, now=None):
    """the months of the contract up to month `upto`; the ones before the birth are open squares"""
    z = PITCH - 2.9
    for m in range(N):
        x, y = x0 + m // 12 * PITCH, y0 + m % 12 * PITCH
        col = AMBER if m < PAYS else TEAL
        if m >= upto:
            rect(c, x, y, z, z, LINE, a * 0.55, 3)
        elif m < BIRTH:
            rect(c, x + 1, y + 1, z - 2, z - 2, col, a, 3, 2)
        else:
            rect(c, x, y, z, z, WHITE if m == now else col, a, 3)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    x, y, r = 1404, 528, 322
    born, run = T("before it is", 0.1), T("the cover can")
    ring(c, x, y, r, a * ap(t, 0.25, 0.8), io(P(t, run, run + 2.3)))
    v = ap(t, 0.5, 0.8)
    dashring(c, x, y, 212, TEAL, a * ap(t, born, 0.6) * 0.8, 4)
    baby(c, x, y - 58 + 24 * (1 - v), 68, a * v, 0)
    v = ap(t, 0.35, 0.8)
    txt(c, "South Korea", 104, 316 + 26 * (1 - v), "s", 48, AMBER, a * v)
    for i, s in enumerate(("Children’s", "Insurance")):
        v = ap(t, 0.45 + i * 0.1, 0.8)
        txt(c, s, 93, 468 + i * 156 + 30 * (1 - v), "b", 156, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 742 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "krlib · Child_KR_S", 104, 820 + 20 * (1 - v), "m", 32, MUTED, a * v)


def korean(c, s, a, t, t1):
    txt(c, "in Korean, " + s, 1824, 168, "r", 29, SOFT, a * ap(t, t1), 1)


COVERS = (  # the covers that the narrator names, with the words that bring each one in
    (i_bed, BLUE, "", won(D["daily"]), ("for each day in hospital",), "Forty thousand"),
    (i_bone, LIME, "", won(SUM["fracture"]), ("for a broken bone",), "Four hundred"),
    (i_ribbon, PURPLE, "", won(SUM["cancer"]), ("for cancer",), "Ten million"),
    (i_chair, LIME, "up to", won(SUM["disability"]), ("for a lasting disability", "after an accident"), "Up to a hundred"),
    (i_window, LIME, "up to", won(SUM["liability"]), ("for damage the child", "does to others"), "Even the damage"),
)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "A bundle of covers")
    korean(c, "eorini boheom", a, t, t0 + 0.6)
    due, price, bundle = T("due in", -0.1), T("about thirty", -0.1), T("the parents buy", 0.2)
    f = a * ap(t, t0 + 0.2)
    card(c, 96, 232, 440, 708, TEAL, f, 22)
    dashring(c, 316, 408, 138, TEAL, f * 0.8)
    baby(c, 316, 364, 52, f, 0)
    txt(c, "Due in five months", 316, 612, "b", 40, WHITE, a * ap(t, due), 0.5)
    f = a * ap(t, price)
    line(c, 136, 664, 496, 664, LINE, f, 2)
    txt(c, won(D["prem"][0]), 316, 762, "b", 80, AMBER, f, 0.5)
    txt(c, "a month, at first", 316, 808, "r", 31, SOFT, f, 0.5)
    f = a * ap(t, price + 0.9)
    txt(c, f"{won(D['prem'][1])} a month once the", 316, 870, "r", 27, MUTED, f, 0.5)
    txt(c, "extra cover for newborns ends", 316, 906, "r", 27, MUTED, f, 0.5)
    w, h = 404, 342
    for i in range(6):
        x, y = 564 + i % 3 * (w + 24), 232 + i // 3 * (h + 24)
        s = T(COVERS[i][5], -0.1) if i < 5 else T("is covered")
        e = ap(t, bundle + i * 0.07)
        dashbox(c, x + 2, y + 2, w - 4, h - 4, DIM, a * e * (1 - ap(t, s)), 18)
        f = a * ap(t, s)
        up = 14 * (1 - ap(t, s))
        if i < 5:
            icon, col, pre, amount, label, _ = COVERS[i]
            card(c, x, y + up, w, h, col, f, 20)
            c.save()
            c.translate(x + 98, y + 92 + up)
            c.scale(1.12, 1.12)
            icon(c, 0, 0, f)
            c.restore()
            txt(c, pre, x + 32, y + 196 + up, "r", 28, SOFT, f)
            txt(c, amount, x + 32, y + (243 if pre else 246) + up, "b", 47, WHITE, f)
            wrap(c, label, x + 32, y + (281 if pre else 290) + up, "r", 29, SOFT, f, 0, 1.14)
        else:
            card(c, x, y + up, w, h, LINE, f, 20)
            txt(c, "and more", x + 32, y + 70 + up, "b", 40, WHITE, f)
            for k, l in enumerate(("burns", "operations", "heart attacks", "brain haemorrhages", "disability from illness")):
                circ(c, x + 41, y + 117 + k * 43 + up, 5, MUTED, f)
                txt(c, l, x + 62, y + 127 + k * 43 + up, "r", 29, SOFT, f)
    txt(
        c,
        "A composite policy, made for krlib. Real ones can bundle more than a hundred covers.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, bundle),
    )


def s_birth(c, t, a, t0):
    T = lambda w, d=0: at("birth", w, d)
    head(c, t, a, t0, "How it works", "Signed first, born later")
    korean(c, "taea gaip", a, t, t0 + 0.6)
    X = lambda m: 360 + 77 * m
    start, born, lost, void, back, year, early, days = (
        T("The premiums", 0.3),
        T("the cover starts at birth", 0.9),
        T("If the pregnancy"),
        T("the contract is void", -0.1),
        T("and every premium", 0.1),
        T("For the first"),
        T("for being born", 0.1),
        T("for days in", 0.1),
    )
    q = a * ap(t, t0 + 0.2)
    other = io(P(t, lost - 0.3, lost + 0.4)) * (1 - io(P(t, year - 0.5, year + 0.1)))  # the other way it can go
    go = lerp(1, 0.13, other)
    for y, l1, l2, col, s in (
        (420, "Premiums", "", AMBER, t0 + 0.3),
        (554, "Cover", "", TEAL, T("but the cover")),
        (690, "Extra cover", "for a newborn", SKIN, year),
    ):
        txt(c, l1, 96, y + 44, "b", 38, col, a * ap(t, s) * (go if y > 500 else 1))
        txt(c, l2, 96, y + 84, "r", 29, SOFT, a * ap(t, s))
    # the moments
    for m, l, s, k in ((0, "signing", start, 1), (BIRTH, "birth", born - 0.5, go), (BIRTH + 12, "first birthday", year + 0.5, 1)):
        f = a * ap(t, s) * k
        line(c, X(m), 396, X(m), 900 if m else 484, SOFT, f * 0.8, 2.5, [7, 9])
        txt(c, l, X(m), 380, "s", 31, WHITE, f, 0.5 if m else 0)
    f = a * ap(t, born - 0.55) * go
    baby(c, X(BIRTH), 257 - 14 * math.sin(math.pi * P(t, born, born + 0.45)), 30, f, P(t, born, born + 0.12))
    # the pregnancy is lost
    f = a * ap(t, lost) * other
    card(c, X(0) + 4, 690, 760, 210, LINE, f, 18)
    txt(c, "If the pregnancy is lost", X(0) + 36, 826, "b", 35, WHITE, f)
    txt(c, "the contract is void, and", X(0) + 36, 868, "r", 29, SOFT, a * ap(t, void) * other)
    x = X(0) + 36 + tw("the contract is void, and ", "r", 29)
    txt(c, "every premium is paid back", x, 868, "r", 29, AMBER, a * ap(t, back) * other)
    # premiums from the signing on, and the cover from the birth on
    for m in range(19):
        s = start + 0.22 * m if m < BIRTH else born + 0.1 + 0.1 * (m - BIRTH)
        f = ap(t, s, 0.3)
        fade = 0.45 if m == 18 else 1
        if m < BIRTH:
            e = io(P(t, back + m * 0.1, back + m * 0.1 + 0.8)) * other  # paid back, if the pregnancy is lost
            x, y = lerp(X(m) + 4, 396 + m * 77, e), lerp(420, 712, e)
            rect(c, x, y + 20 * (1 - f), 69, 62, AMBER, a * f, 10)
            dashbox(c, X(m) + 6, 422, 65, 58, AMBER, a * 0.6 * P(e, 0.1, 0.5), 9, 2.5, (8, 8))
        else:
            rect(c, X(m) + 4, 420 + 20 * (1 - f), 69, 62, AMBER, a * f * go * fade, 10)
    dashbox(c, X(0) + 4, 542, X(BIRTH) - X(0) - 12, 86, TEAL, a * ap(t, T("but the cover", 0.3)) * 0.6, 12, 3)
    txt(c, "no cover yet", X(BIRTH / 2), 595, "s", 31, SOFT, a * ap(t, T("but the cover", 0.4)), 0.5)
    e = io(P(t, born + 0.1, born + 1.4))
    rect(c, X(BIRTH) + 4, 540, (X(18.7) - X(BIRTH)) * e, 90, TEAL, a * go, 12)
    txt(c, "the whole bundle", X(BIRTH) + 34, 597, "b", 36, INK, a * ap(t, born + 0.7) * go)
    # the cover for newborns
    e = io(P(t, year + 0.1, year + 1.2))
    x = X(BIRTH) + 4
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x - 4, 686, (X(BIRTH + 12) - x + 8) * e, 220))
    rect(c, x, 690, X(BIRTH + 12) - x, 210, mix(INK, SKIN, 0.13), a, 16)
    rect(c, x, 690, X(BIRTH + 12) - x, 210, SKIN, a, 16, 3)
    c.restore()
    for k, (l, v, s) in enumerate(
        (
            ("born within 27 weeks", "₩10,000,000", early),
            ("in an incubator", "₩50,000 a day", days),
            ("in hospital with an illness around birth", "₩10,000 a day", days + 0.9),
            ("a condition present from birth", "₩1,000,000", days + 1.1),
        )
    ):
        f = a * ap(t, s)
        txt(c, l, x + 32, 738 + k * 45, "r", 29, SOFT, f)
        txt(c, v, X(BIRTH + 12) - 32, 738 + k * 45, "b", 31, WHITE, f, 1)
    txt(
        c,
        "In 2016, the regulator ordered sixteen Korean insurers to stop advertising cover from before the birth.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, born + 0.6),
    )


def s_hundred(c, t, a, t0):
    T = lambda w, d=0: at("hundred", w, d)
    head(c, t, a, t0, "How it works", "Twenty years to pay, a hundred to be covered")
    pay, on, free, grown = T("pay for", -0.2), T("the cover goes on", -0.1), T("with nothing"), T("this child's policy", -0.1)
    x0, y0 = 96, 560
    m = month_at(t, ((t0 + 0.5, 0), (pay, 30), (on - 0.25, PAYS), (on, PAYS), (T("covers a"), N)))
    q = a * ap(t, t0 + 0.2)
    strip(c, x0, y0, q, m)
    for g in range(0, 101, 20):
        txt(c, str(g), x0 + g * PITCH - 1, y0 + 244, "r", 27, MUTED, q, 0 if g == 0 else 1 if g == 100 else 0.5)
    # the child, who walks along
    g, x = max(0, m - BIRTH) / 12, min(x0 + m / 12 * PITCH, 1768)
    k = P(g, 0.55, 1.3)
    baby(c, x + 22, y0 - 112, 34, q * (1 - k), P(m, BIRTH, BIRTH + 1))
    walker(c, x, y0 - 6, 232, g, m / 12 * 1.15, TEAL, q * k)
    f = q * (1 - P(t, grown - 0.3, grown))
    txt(
        c,
        f"{g:.0f}" if m >= BIRTH else "",
        x + (22 if g < 1 else 4),
        y0 - 30 - lerp(150, 232 * month_at(g, TALL), k),
        "b",
        40,
        WHITE,
        f,
        0.5,
    )
    # the two parts
    for g0, g1, l, col, s in (
        (0, PAYS / 12, ("20 years", "with a premium"), AMBER, pay + 0.3),
        (PAYS / 12, 100, ("80 years more,", "with nothing left to pay"), TEAL, free),
    ):
        f = a * ap(t, s)
        xa, xb = x0 + g0 * PITCH, x0 + g1 * PITCH - 3
        y = y0 + 276
        line(c, xa, y, xb, y, col, f, 5)
        for v in (xa, xb):
            line(c, v, y - 12, v, y, col, f, 5)
        txt(c, l[0], (xa + xb) / 2, y + 54, "b", 44, col, f, 0.5)
        txt(c, l[1], (xa + xb) / 2, y + 96, "r", 31, SOFT, f, 0.5)
    # and who is covered for most of them
    f = a * ap(t, grown)
    xa, xb = x0 + 20 * PITCH, x0 + 100 * PITCH - 3
    for i, v in enumerate((20, 31, 42, 53, 64, 75, 86)):
        walker(c, x0 + v * PITCH + 40, y0 - 6, 232, v, 0.9 + i * 1.3, TEAL, a * ap(t, grown + i * 0.09) * 0.5)
    txt(c, "a grown-up, for 80 of the 100 years", (xa + xb) / 2, y0 - 284, "b", 44, WHITE, f, 0.5)
    txt(
        c,
        "Each square is a month, each column a year. The open squares are the months before the birth.",
        96,
        984,
        "r",
        22,
        MUTED,
        q,
    )


def s_waiver(c, t, a, t0):
    T = lambda w, d=0: at("waiver", w, d)
    head(c, t, a, t0, "How it works", "One policy, two lives")
    korean(c, "napip myeonje", a, t, t0 + 0.6)
    dies, dis, stop, on, same, ill, two = (
        T("dies", 0.1),
        T("severely disabled", -0.1),
        T("The premiums stop", 0.2),
        T("the child's cover", 0.2),
        T("The same", -0.2),
        T("seriously ill", -0.1),
        T("two lives", -0.2),
    )
    q = a * ap(t, t0 + 0.2)
    one = io(P(t, dies, dies + 0.5)) * (1 - io(P(t, same, same + 0.5)))  # something has happened to the parent
    sec = io(P(t, ill, ill + 0.5))  # or to the child
    off = io(P(t, stop, stop + 0.4)) * (1 - io(P(t, same, same + 0.5))) + io(P(t, ill + 0.3, ill + 0.7))
    px, cx, y = 372, 1548, 474
    # the policy between them, and what runs to and from it
    pipe(c, [(494, 452), (782, 452)], t, AMBER, q * (1 - off), 4, 0.5, 9)
    line(c, 494, 452, 782, 452, LINE, q * off, 4)
    cross(c, 638, 452, 20, PINK, a * off, P(off, 0.2, 1), 8)
    pipe(c, [(1138, 452), (1366, 452)], t + 0.1, TEAL, q, 3, 0.5, 9)
    card(c, 782, 352, 356, 200, LINE, q, 20)
    txt(c, "The policy", 960, 426, "b", 46, WHITE, q, 0.5)
    txt(c, f"{won(D['prem'][1])} a month", 960, 484, "s", 32, AMBER, q * (1 - P(off, 0, 0.5)), 0.5)
    txt(c, "premiums waived", 960, 484, "s", 32, PINK, a * P(off, 0.5, 1), 0.5)
    txt(c, "premium", 638, 418, "r", 28, SOFT, q * (1 - off), 0.5)
    txt(c, "cover", 1252, 418, "r", 28, SOFT, q, 0.5)
    # the parent
    hl = a * ap(t, two)
    for x, yy, r, col, d in ((px, y - 6, 138, PINK, 0), (cx, y - 32, 176, TEAL, 0.25)):
        circ(c, x, yy, r, col, hl * 0.14 * ap(t, two + d))
        circ(c, x, yy, r, col, a * ap(t, two + d), 4)
    person(c, px, y, 150, PINK, q * lerp(1, 0.22, one))
    person(c, px, y, 150, PINK, a * one * 0.8, 3)
    txt(c, "The parent who pays", px, 660, "b", 38, WHITE, q, 0.5)
    txt(c, "dies, or is at least 50% disabled", px, 704, "r", 29, PINK, a * max(ap(t, dies) * one, ap(t, two)), 0.5)
    # the child under the cover
    k = 1 + 0.05 * math.sin(math.pi * P(t, on, on + 0.5)) + 0.05 * math.sin(math.pi * P(t, ill + 0.9, ill + 1.4))
    umbrella(c, cx, y - 20, 320 * k, TEAL, q)
    person(c, cx - 44, y + 78, 96, mix(TEAL, WHITE, 0.62), q)
    plaster(c, cx + 2, y + 40, 62, a * sec)
    check(
        c,
        cx + 118,
        y + 76,
        24,
        GREEN,
        a * ap(t, on) * (one + sec),
        ap(t, on + 0.1, 0.4) if one > 0.5 else ap(t, ill + 0.9, 0.4),
        9,
    )
    txt(c, "The child", cx, 660, "b", 38, WHITE, q, 0.5)
    txt(c, "has cancer or another serious illness,", cx, 704, "r", 29, TEAL, a * sec, 0.5)
    txt(c, "or is at least 50% disabled", cx, 740, "r", 29, TEAL, a * sec, 0.5)
    # the twenty years of premiums, in both cases
    X = lambda v: 330 + 74.7 * v
    for yy, l, col in ((798, "Premiums", AMBER), (872, "Cover", TEAL)):
        txt(c, l, 96, yy + 40, "b", 34, col, q)
    last = lerp(8, 14, P(t, same, same + 0.3))  # the year in which it happens
    for i in range(20):
        f = q * ap(t, t0 + 0.3 + i * 0.03)
        w = (1 if i >= last else 0) * clamp(off)
        rect(c, X(i) + 3, 798, 68.7, 56, AMBER, f * (1 - w), 9)
        dashbox(c, X(i) + 5, 800, 64.7, 52, PINK, f * w, 8, 3, (9, 8))
    rect(c, X(0) + 3, 872, X(20) - X(0) - 6, 56, TEAL, q, 9)
    txt(c, "20 years", X(20), 966, "r", 26, MUTED, q, 1)
    txt(c, "signing", X(0), 966, "r", 26, MUTED, q)
    f = a * clamp(off) * P(t, t0 + 1, t0 + 2)
    line(c, X(round(last)), 784, X(round(last)), 942, PINK, f, 4)


def s_savings(c, t, a, t0):
    T = lambda w, d=0: at("savings", w, d)
    head(c, t, a, t0, "How it works", "Savings, not a death benefit")
    korean(c, "gyeyakja jeongnipaek", a, t, T("its savings"))
    law, pays, gives, less, even, none = (
        T("By law", -0.1),
        T("So on a death", -0.1),
        T("A family that", -0.1),
        T("less a charge", -0.1),
        T("After about"),
        T("nothing is left", -0.2),
    )
    V = D["value"]
    X = lambda g: 290 + 9.5 * g
    Z = lambda v: 872 - v / 1e6 * 50
    q = a * ap(t, t0 + 0.2)
    for v in (0, 2.5e6, 5e6, 7.5e6, 10e6):
        line(c, X(0), Z(v), X(100), Z(v), MUTED if v == 0 else LINE, q, 2.5 if v == 0 else 1.5)
        txt(c, million(v, 1 if v % 1e6 else 0) if v else "₩0", X(0) - 18, Z(v) + 9, "r", 25, MUTED, q, 1)
    for g in range(0, 101, 20):
        txt(c, str(g), X(g), 912, "r", 25, MUTED, q, 0.5)
    txt(c, "years since signing", X(100), 946, "r", 25, MUTED, q, 1)
    e = io(P(t, t0 + 0.4, law + 0.3))
    paid = [(X(g), Z(v)) for g, v in enumerate(V["paid"])]
    poly(c, paid, AMBER, a, 7, e)
    f = a * ap(t, t0 + 1.2)
    txt(c, "paid in", X(45), Z(V["paid"][60]) + 46, "b", 34, AMBER, f)
    txt(c, million(V["paid"][20], 2), X(45) + tw("paid in ", "b", 34) + 4, Z(V["paid"][60]) + 46, "r", 30, SOFT, f)
    e = io(P(t, pays + 0.2, gives - 0.2))
    k = e * 100
    pts = [(X(g), Z(V["av"][g])) for g in range(int(k) + 1)]
    if k > int(k):
        g = int(k)
        pts.append((X(k), Z(lerp(V["av"][g], V["av"][g + 1], k - g))))
    area(c, pts, [(x, Z(0)) for x, _ in pts], GREEN, a * 0.24)
    poly(c, pts, GREEN, a, 7)
    txt(c, "the savings", X(57), Z(V["av"][60]) - 24, "b", 34, GREEN, a * ap(t, gives - 0.9), 0.5)
    # more than was paid in, and then nothing
    f = a * ap(t, even)
    x, y = X(V["even"]), Z(V["paid"][30])
    line(c, x, y, x, Z(0), WHITE, f, 2.5, [7, 9])
    circ(c, x, y, 15, INK, f)
    circ(c, x, y, 15, WHITE, f, 5)
    txt(c, f"{V['even']:.1f} years", x + 16, 842, "b", 34, WHITE, f)
    f = a * ap(t, none)
    circ(c, X(100), Z(0), 15, INK, f)
    circ(c, X(100), Z(0), 15, WHITE, f, 5)
    txt(c, "₩0", X(100) + 26, Z(0) + 13, "b", 40, WHITE, f)
    # what is paid, and when
    for i, (h, l, col, s) in enumerate(
        (
            (
                "Death benefit: none",
                ("A policy on the death of a", "child under 15 is void:", "Commercial Act, Article 732"),
                RED,
                t0 + 0.9,
            ),
            ("If the child dies", ("the savings are paid out,", "and the policy ends"), GREEN, pays + 0.3),
            ("If it is given up", ("the savings are paid out, less", "a charge in the first 7 years"), GREEN, gives + 0.3),
        )
    ):
        f = a * ap(t, s)
        y, hh = (226, 250) if i == 0 else (500 + (i - 1) * 218, 194)
        card(c, 1356, y, 468, hh, col, f, 20)
        txt(c, h, 1388, y + 62, "b", 37, WHITE, f)
        for j, w in enumerate(l):
            s2 = (law + 0.2 + j * 0.25) if i == 0 else (less if j and i == 2 else s + 0.2)
            txt(c, w, 1388, y + 112 + j * 41, "r", 29, SOFT, f * ap(t, s2))
    txt(
        c,
        "The savings follow a Korean insurer’s published table, run off by krlib after 60 years.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, pays + 0.3),
    )


# ---------- the model ----------
CSVS = (
    ("model_point_table", "the policies, one on each row"),
    ("mort_table", "the chance of dying, by age"),
    ("incidence_table", "illness, injury and hospital days"),
    ("neonatal_table", "the extra cover for newborns"),
    ("basis_table", "how severe, and other factors"),
    ("lapse_table", "how many give up the policy"),
    ("av_table", "how the savings build up"),
)
POINTS = (
    (1, "Before birth", "the policy we just met"),
    (3, "Girl, 5", "signed after the birth"),
    (6, "Before birth", "covered to 110, not to 100"),
    (9, "Girl, newborn", "covered to 30, ₩3,026 a month"),
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Child_KR_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 96 + tw("Child_KR_S", "b", 66) + 34, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.07) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.1, da + 0.55 + i * 0.1))
        y = 230 + i * 102
        card(c, 96, y, 440, 88, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 38, "m", 25, WHITE, f)
        txt(c, l, 120, y + 70, "r", 23, MUTED, f)
        k = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(538, y + 44), (604, y + 44), (680, 580)], t + i * 0.13, AMBER, k, 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 680, 480, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 815, 564, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 815, 618, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(950, 580), (1050, 580)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1050, 480, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1195, 564, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1195, 618, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(POINTS):
        f = a * ap(t, pj + 0.5 + i * 0.22)
        y = 230 + i * 180
        pipe(c, [(1340, 580), (1382, 580), (1382, y + 80), (1424, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1424, y, 400, 160, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1450, y + 43, "M", 25, WHITE, f)
        txt(c, l1, 1450, y + 78, "s", 25, TEAL, f)
        txt(c, l2, 1450, y + 107, "r", 22, SOFT, f)
        m = P(t, mo, mo + 2.0) * 24
        for j in range(24):
            rect(c, 1450 + j * 14.6, y + 124, 10.4, 20, mix(LINE, TEAL, clamp(m - j)), f, 3)


def s_clocks(c, t, a, t0):
    T = lambda w, d=0: at("clocks", w, d)
    head(c, t, a, t0, "The model", "Two clocks")
    one, sign, prem, other, birth, risk, then, apart, run, turns, still = (
        T("One is", -0.1),
        T("It starts at signing", 0.1),
        T("and it counts", 0.3),
        T("The other", -0.1),
        T("It starts at birth", 0.3),
        T("and it sets", 0.3),
        T("From then", -0.1),
        T("five months apart", -0.3),
        T("When the contract"),
        T("a hundred", 0.2),
        T("the child is still", -0.1),
    )
    q = a * ap(t, t0 + 0.2)
    m = lerp(0, BIRTH, P(t, sign, birth)) + lerp(0, 12 - BIRTH, P(t, birth, apart - 0.2))
    if t > run:  # from anniversary to anniversary
        m = 12 * round(lerp(1, 100, io(P(t, run, turns))))
    txt(c, f"t = {int(m):,}", 1824, 168, "m", 30, MUTED, q, 1)
    x, y, r = 960, 560, 268
    ang = lambda v: math.radians(v * 30 - 90)
    circ(c, x, y, r + 26, INK, q)
    circ(c, x, y, r + 26, LINE, q, 4)
    f = a * ap(t, apart)  # the five months between the hands
    c.drawArc(
        skia.Rect.MakeLTRB(x - 226, y - 226, x + 226, y + 226), (m - BIRTH) * 30 - 90, BIRTH * 30, True, pt(WHITE, f * 0.13)
    )
    for i in range(12):
        big = i % 3 == 0
        line(
            c,
            x + (r - (20 if big else 8)) * math.cos(ang(i)),
            y + (r - (20 if big else 8)) * math.sin(ang(i)),
            x + (r + 6) * math.cos(ang(i)),
            y + (r + 6) * math.sin(ang(i)),
            SOFT if big else MUTED,
            q,
            7 if big else 4,
        )
    for v, col, z, s in ((m - BIRTH, TEAL, 196, birth - 0.1), (m, AMBER, 232, one + 0.2)):
        f = a * ap(t, s)
        line(c, x, y, x + z * math.cos(ang(v)), y + z * math.sin(ang(v)), INK, f, 24)
        line(c, x, y, x + z * math.cos(ang(v)), y + z * math.sin(ang(v)), col, f, 14)
    circ(c, x, y, 17, WHITE, q)
    mid = ang(m - BIRTH / 2)
    f = a * ap(t, apart)
    txt(c, "5", x + 128 * math.cos(mid), y + 128 * math.sin(mid) + 6, "b", 62, WHITE, f, 0.5)
    txt(c, "months", x + 128 * math.cos(mid), y + 128 * math.sin(mid) + 38, "s", 25, WHITE, f, 0.5)
    txt(c, "one turn of the dial is a year", x, y + r + 76, "r", 27, MUTED, q, 0.5)
    for px, n, code, col, v, s, lines, s2, hot in (
        (96, "The contract", "age(t)", AMBER, m, one, ("counts the premiums,", "the savings, and the end"), prem, turns),
        (1344, "The child", "age_man(t)", TEAL, m - BIRTH, other, ("sets every risk: illness,", "injury and death"), risk, still),
    ):
        f = a * ap(t, s)
        card(c, px, 240, 480, 640, col, f, 22, mix(PANEL, col, 0.16 * ap(t, hot) if t > hot else 0), 3)
        txt(c, n, px + 36, 308, "b", 46, col, f)
        txt(c, code, px + 444, 304, "m", 27, MUTED, f, 1)
        out_ = v < 0 or (px > 1000 and t < birth - 0.1)
        g = f * (1 if not out_ else 0)
        v = max(0, v)
        txt(c, str(int(v + 1e-6) // 12), px + 240, 528, "b", 190, WHITE, g, 0.5)
        yr, mo = int(v + 1e-6) // 12, int(v + 1e-6) % 12
        txt(c, f"year{'s' * (yr != 1)} and {mo} month{'s' * (mo != 1)}", px + 240, 596, "s", 36, SOFT, g, 0.5)
        txt(c, "not born yet", px + 240, 500, "b", 54, MUTED, f * (1 - g / max(f, 1e-9)) if f > 0 else 0, 0.5)
        line(c, px + 36, 668, px + 444, 668, LINE, f, 2)
        wrap(c, lines, px + 36, 734, "r", 34, WHITE, a * ap(t, s2), 0, 1.4)


def s_rates(c, t, a, t0):
    T = lambda w, d=0: at("rates", w, d)
    head(c, t, a, t0, "The model", "Every risk has its own curve")
    txt(c, "by the child’s age", 1824, 168, "r", 29, SOFT, a * ap(t, t0 + 0.6), 1)
    R = D["rates"]
    bone, again, new, ten, eighty, cancer, hot, mine = (
        T("Broken bones", -0.1),
        T("and again", 0.1),
        T("A newborn"),
        T("a ten-year-old"),
        T("and an eighty"),
        T("And cancer", 0.1),
        T("at eighty as", 0.1),
        T("Almost all", -0.1),
    )
    for i, (n, unit, key, col, top, s, marks) in enumerate(
        (
            (
                "Broken bones",
                "a year, for every 100 people",
                "fracture",
                LIME,
                0.075,
                bone,
                ((10, "3", 0, -28, bone + 1.1), (90, "6", -14, -22, again)),
            ),
            (
                "Days in hospital",
                "a year, on average",
                "hospital",
                BLUE,
                24,
                new,
                ((0, "2.5", 26, -32, new + 1.0), (10, "0.5", 34, -22, ten + 0.3), (80, "11", -44, -12, eighty + 0.8)),
            ),
            (
                "Cancer",
                "a year, for every 10,000 people",
                "cancer",
                PURPLE,
                0.0262,
                cancer,
                ((10, "1", 0, -24, hot + 1.1), (80, "240", 0, -26, hot)),
            ),
        )
    ):
        x0 = 96 + i * 584
        card(c, x0, 226, 560, 640, LINE, a * ap(t, t0 + 0.2 + i * 0.1), 20)
        f = a * ap(t, max(t0 + 0.3, s - 0.4))
        txt(c, n, x0 + 36, 288, "b", 40, col, f)
        txt(c, unit, x0 + 36, 328, "r", 27, SOFT, f)
        X = lambda g: x0 + 44 + g * 4.72
        Z = lambda v: 794 - v / top * 400
        q = a * ap(t, t0 + 0.4 + i * 0.1)
        line(c, X(0), Z(0), X(100), Z(0), MUTED, q, 2.5)
        for g in range(0, 101, 20):
            txt(c, str(g), X(g), 832, "r", 25, MUTED, q, 0.5)
        e = io(P(t, s, s + 1.6)) * 100
        pts = [(X(g), Z(R[key][g])) for g in range(int(e) + 1)]
        if e > int(e):
            pts.append((X(e), Z(lerp(R[key][int(e)], R[key][int(e) + 1], e - int(e)))))
        if e > 0:
            area(c, pts, [(x, Z(0)) for x, _ in pts], col, a * 0.22)
            poly(c, pts, col, a, 6)
        for g, l, dx, dy, s2 in marks:
            f = a * ap(t, s2)
            x, y = X(g), Z(R[key][g])
            circ(c, x, y, 12, INK, f)
            circ(c, x, y, 12, WHITE, f, 5)
            txt(c, l, x + dx, y + dy, "b", 42, WHITE, f, 0.5)
    f = a * ap(t, hot + 0.4)
    txt(c, "240 times", 1264 + 44, 560, "b", 50, WHITE, f)
    txt(c, "as many as at ten", 1264 + 46, 598, "r", 27, SOFT, f)
    # whose rates they are
    f = a * ap(t, mine)
    txt(c, "krlib’s stand-ins", 96, 942, "b", 34, WHITE, f)
    x = 96 + tw("krlib’s stand-ins", "b", 34) + 22
    txt(c, "incidence_table.csv", x, 940, "m", 27, MUTED, f)
    x += tw("incidence_table.csv", "m", 27) + 40
    f = a * ap(t, T("for you to replace", -0.1))
    w = tw("your own rates, in the same layout", "s", 32) + 60
    dashbox(c, 1824 - w, 900, w, 64, TEAL, f, 16, 3)
    txt(c, "your own rates, in the same layout", 1824 - w / 2, 943, "s", 32, TEAL, f, 0.5)
    arrow(c, 1824 - w - 24, 932, x, 932, TEAL, f, 5, io(P(t, T("for you to replace"), T("for you to replace", 0.7))))


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, f"Projection[1], t = {BIRTH}", 1824, 96, "m", 30, MUTED, a * ap(t, t0 + 0.4), 1)
    txt(c, "the month of the birth", 1824, 168, "r", 29, SOFT, a * ap(t, T("Take the month", 0.2)), 1)
    prem, on, mult, new, hosp, rest, cost, end, twice = (
        T("The premium comes", -0.1),
        T("and the cover switches", -0.1),
        T("Then each chance", -0.1),
        T("The extra cover", -0.1),
        T("hospital days to", -0.1),
        T("and the rest", -0.1),
        T("Costs come off", -0.1),
        T("and a few", -0.1),
        T("twice as much", -0.2),
    )
    rows = (
        (f"premiums({BIRTH})", f"{M['pay']:.1%} of the policies pay {won(D['prem'][0])}", M["premiums"], AMBER, prem),
        (f"born({BIRTH})", "the child is here, and every cover is open", "True", TEAL, on),
        (f'claims({BIRTH}, "NEONATAL")', "extra cover for newborns", -M["claims_neonatal"], SKIN, new),
        (f'claims({BIRTH}, "HOSPITAL")', "days in hospital", -M["claims_hospital"], BLUE, hosp),
        (f"claims({BIRTH}, …)", "disability, illness, operations, injuries, damage", -M["rest"], LIME, rest),
        (
            f"expenses({BIRTH}) + claim_expenses({BIRTH})",
            "running the policies, and handling the claims",
            -M["cost"],
            MUTED,
            cost,
        ),
        (
            f'claims({BIRTH}, "DEATH") + claims({BIRTH}, "LAPSE")',
            f"{1000 * (M['dead'] + M['lapse']):.0f} in 1,000 policies end, and their savings are paid out",
            -M["left"],
            GREEN,
            end,
        ),
    )
    for i, (code, l, v, col, s) in enumerate(rows):
        y = 226 + i * 92
        h = a * lerp(0.42, 1, ap(t, s)) * ap(t, t0 + 0.3 + i * 0.05)
        hit = P(t, s, s + 0.25) * (1 - P(t, s + 1.6, s + 2.2))
        card(c, 96, y, 1030, 80, mix(LINE, col, ap(t, s)), h, 14, mix(PANEL, col, 0.2 * hit))
        circ(c, 138, y + 40, 20, col, h)
        txt(c, str(i + 1), 138, y + 49, "b", 25, INK, h, 0.5)
        txt(c, code, 178, y + 35, "M", 25, WHITE, h)
        txt(c, l, 178, y + 65, "r", 24, SOFT, h)
        v = v if isinstance(v, str) else won(v)
        txt(c, v, 1100, y + 53, "b", 39, col if col is not MUTED else SOFT, a * ap(t, s + 0.15), 1)
    y = 226 + 7 * 92
    f = a * ap(t, end + 0.7)
    line(c, 96, y + 4, 1126, y + 4, SOFT, f, 2.5)
    txt(c, f"net_cf({BIRTH})", 178, y + 58, "M", 28, WHITE, f)
    txt(c, won(M["net_cf"]), 1100, y + 62, "b", 50, WHITE, f, 1)
    # a chance times its amount
    f = a * ap(t, mult)
    card(c, 1180, 226, 644, 196, SKIN, f, 20)
    txt(c, "A chance, times its amount", 1216, 282, "b", 36, WHITE, f)
    txt(c, "for a baby born within 27 weeks", 1216, 322, "r", 28, SOFT, f)
    l = "0.25% × ₩10,000,000"
    txt(c, l, 1216, 388, "b", 35, SKIN, f * ap(t, mult + 0.5))
    txt(c, "= ₩25,000", 1216 + tw(l + " ", "b", 35), 388, "b", 35, WHITE, f * ap(t, mult + 1.1))
    # in and out
    base, K = 912, 0.0067
    q = a * ap(t, prem)
    line(c, 1180, base + 2, 1824, base + 2, MUTED, q, 2.5)
    h = M["premiums"] * K
    e = out(P(t, prem + 0.1, prem + 0.8))
    rect(c, 1214, base - h * e, 262, h * e, AMBER, a, 10)
    txt(c, "In", 1345, base + 44, "b", 32, AMBER, q, 0.5)
    txt(c, won(M["premiums"]), 1345, base - h - 22, "b", 40, WHITE, a * ap(t, prem + 0.5), 0.5)
    txt(c, "Out", 1659, base + 44, "b", 32, WHITE, a * ap(t, new), 0.5)
    b = base
    for v, col, s, l in (
        (M["claims_neonatal"], SKIN, new, ("extra cover", "for newborns")),
        (M["claims_hospital"], BLUE, hosp, ("hospital days",)),
        (M["rest"], LIME, rest, ()),
        (M["cost"], MUTED, cost, ()),
        (M["left"], GREEN, end, ()),
    ):
        e = out(P(t, s + 0.1, s + 0.8))
        h = v * K * e
        rect(c, 1528, b - h, 262, max(0, h - 2.5), col, a, 8 if h > 30 else 2)
        wrap(c, l, 1659, b - h / 2 + 10 - (len(l) - 1) * 18, "s", 29, INK, a * ap(t, s + 0.5), 0.5, 1.25)
        b -= h
    f = a * ap(t, twice)
    txt(c, won(M["out"]), 1659, base - M["out"] * K - 22, "b", 40, WHITE, f, 0.5)
    txt(c, "2×", 1345, base - M["out"] * K + 70, "b", 110, WHITE, f, 0.5)
    txt(c, "as much out as in", 1345, base - M["out"] * K + 114, "r", 30, SOFT, f, 0.5)
    txt(c, "Expected amounts for each policy sold.", 96, 984, "r", 22, MUTED, a * ap(t, prem))


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    go, full, w1, w2 = T("The next"), T("twelve hundred", 0.9), T("two hundred and forty", -0.1), T("and nine hundred", 0.1)
    q = a * ap(t, t0 + 0.2)
    m = int(month_at(t, ((go, BIRTH), (go + 0.9, BIRTH + 2), (full, N - 1))) + 1e-6)
    # the last rows of the table
    card(c, 96, 226, 1120, 400, LINE, q, 18)
    cols = ((200, "month"), (430, "in force"), (680, "comes in"), (930, "goes out"), (1180, "net"))
    for x, l in cols:
        txt(c, l, x, 272, "s", 26, MUTED, q, 1)
    line(c, 124, 290, 1188, 290, LINE, q, 2)
    for k in range(6):
        i = m - 5 + k
        if i < BIRTH - 5:
            continue
        y = 336 + k * 52
        pr, pd_, net, alive = D["table"][i]
        if k == 5:
            rect(c, 112, y - 37, 1088, 52, mix(PANEL, TEAL, 0.25), q, 10)
        f = q * (1 if k == 5 else 0.72)
        for (x, _), v, col in zip(
            cols,
            (f"{i:,}", f"{alive:.2%}", won(pr) if pr else "₩0", won(pd_), won(net)),
            (WHITE, TEAL, AMBER if pr else MUTED, SOFT, WHITE),
        ):
            txt(c, v, x, y, "s", 30, col, f, 1)
    txt(c, f"{m + 1:,}", 1824, 400, "b", 190, WHITE, q, 1)
    txt(c, "months calculated", 1824, 460, "r", 36, SOFT, q, 1)
    txt(c, "up to the day the contract turns 100", 1824, 506, "r", 27, MUTED, a * ap(t, full), 1)
    # the same months, as in the scene on the hundred years
    y0 = 680
    strip(c, 96, y0, q, m + 1, m if m < N - 1 else None)
    txt(c, f"{PAYS} months with a premium", 96, y0 + 262, "b", 38, AMBER, a * ap(t, w1))
    txt(c, f"{N - PAYS} months without", 1824, y0 + 262, "b", 38, TEAL, a * ap(t, w2), 1)


# ---------- the results ----------
def policies():
    """(how it ends, the year, the place in that year's pile) for each of the thousand, in no particular order"""
    K, lot = D["whole"], []
    for y in range(101):
        kinds = ["reach"] * D["whole_reach"] if y == 100 else [k for k in ("void", "lapse", "death") for _ in range(K[k][y])]
        lot += [(k, y, i) for i, k in enumerate(kinds)]
    return [lot[i] for i in np.random.default_rng(3).permutation(len(lot))]


POLICIES = policies()


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    five, gone, early, dead, late, reach = (
        T("Five are", 0.1),
        T("Five hundred and ten", -0.1),
        T("a hundred and fifty", -0.1),
        T("Four hundred", -0.1),
        T("most of them", -0.1),
        T("And sixteen", 0.1),
    )
    K, base, z = D["whole"], 900, 12.2
    X = lambda y: 96 + 17.0 * y
    q = a * ap(t, t0 + 0.2)
    line(c, X(0), base + 2, X(101), base + 2, MUTED, q, 2.5)
    for g in range(0, 101, 20):
        txt(c, str(g), X(g) + (0 if g < 100 else 8.5), base + 38, "r", 25, MUTED, q, 0 if g == 0 else 0.5)
    txt(c, "years since signing", X(101), base + 70, "r", 25, MUTED, q, 1)
    for i, (kind, y, k) in enumerate(POLICIES):
        col, s, span = dict(void=(WHITE, five, 0), lapse=(GONE, gone, 2.0), death=(RED, dead, 1.9), reach=(TEAL, reach, 0))[kind]
        s += span * y / 100 + k * 0.01
        e = io(P(t, s, s + 0.6))
        x = lerp(454 + i % 50 * 17, X(y) + 8.5, e)
        yy = lerp(452 + i // 50 * 16.4, base - 8 - z * k, e) - 50 * math.sin(math.pi * e)
        if kind == "reach":  # over the top of the others
            u = P(t, s, s + 1)
            x = lerp(454 + i % 50 * 17, X(y) + 8.5, io(P(u, 0, 0.7)))
            yy = lerp(lerp(452 + i // 50 * 16.4, 470, out(P(u, 0, 0.35))), base - 8 - z * k, io(P(u, 0.6, 1)))
        f = a * ap(t, t0 + 0.2 + i % 50 * 0.008 + i // 50 * 0.012)
        if kind == "void" and e > 0.5:
            circ(c, x, yy, 4.6, WHITE, f, 2.2)
        else:
            col = mix(TEAL, col, e)
            circ(c, x, yy, 5.7, mix(col, WHITE, 0.75 * ap(t, early)) if kind == "lapse" and y < 5 else col, f)
    txt(c, "1,000 policies, sold on the same day", 870, 412, "s", 34, TEAL, a * ap(t, t0 + 1) * (1 - ap(t, five - 0.3)), 0.5)
    # how many of each
    for i, (n, l, col, s) in enumerate(
        (
            (sum(K["void"]), "void before the birth", WHITE, five),
            (sum(K["lapse"]), "given up", GONE, gone),
            (sum(K["death"]), "end with a death", RED, dead),
            (D["whole_reach"], "reach the last day", TEAL, reach),
        )
    ):
        f = a * ap(t, s)
        x = 400 + i * 361
        card(c, x, 236, 341, 168, col, f, 18)
        txt(c, str(n), x + 30, 328, "b", 86, col, f)
        txt(c, l, x + 32, 374, "r", 29, SOFT, f)
    f = a * ap(t, early)
    txt(c, str(round(sum(D["ends"]["lapse"][:5]))), X(7), 560, "b", 50, WHITE, f)
    wrap(c, ("in the first", "five years"), X(7) + 2, 598, "r", 29, SOFT, f, 0, 1.2)
    f = a * ap(t, late)
    y = base - 8 - z * 20 - 14
    line(c, X(80), y, X(100) - 4, y, RED, f, 4)
    for x in (X(80), X(100) - 4):
        line(c, x, y, x, y + 12, RED, f, 4)
    txt(c, f"{round(sum(D['ends']['death'][80:]))} after eighty", X(90), y - 22, "b", 40, WHITE, f, 0.5)
    txt(
        c,
        "Whole policies that follow the model’s expected numbers. Each dot is one, in the year in which it ends.",
        96,
        984,
        "r",
        22,
        MUTED,
        q,
    )


FLOW, TOTAL = D["flow"], D["total"]
OUT = (("newborn", SKIN), ("hospital", BLUE), ("hurt", LIME), ("ill", PURPLE), ("saved", GREEN), ("cost", MUTED))


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    come, total, twenty, goes, save, hosp, late = (
        T("the insurer", 0.1),
        T("five and a half", -0.1),
        T("all of it", -0.1),
        T("Over the hundred", 0.1),
        T("About a third", -0.1),
        T("Hospital days", -0.1),
        T("And two thirds", -0.1),
    )
    X = lambda y: 250 + 15.74 * y
    Y0, K = 560, 0.00071
    q = a * ap(t, t0 + 0.2)
    for v in (300000, 0, -300000):
        line(c, X(0), Y0 - v * K, X(20 if v > 0 else 100) - 3, Y0 - v * K, LINE if v else MUTED, q, 1.5 if v else 2.5)
        txt(c, won(v), X(0) - 18, Y0 - v * K + 9, "r", 25, MUTED, q, 1)
    for g in range(0, 101, 20):
        txt(c, str(g), X(g), 944, "r", 25, MUTED, q, 0.5 if g < 100 else 1)
    txt(c, "years since signing", X(100), 984, "r", 25, MUTED, q, 1)
    for y in range(100):
        e = ap(t, come + y * 0.06, 0.5) if y < 20 else 0
        h = FLOW["prem"][y] * K * e
        dim = a * (1 - 0.62 * ap(t, late)) if y < 60 else a
        rect(c, X(y), Y0 - h, 13, h, AMBER, dim, 3)
        e = ap(t, goes + y * 0.018, 0.5)
        b = Y0 + 3
        for k, col in OUT:
            h = FLOW[k][y] * K * e
            rect(c, X(y), b, 13, h - 1 if h > 3 else h, col, dim)
            b += h
    # all of it, to one scale
    x0, L = X(22), 62.5e-6
    txt(c, f"{million(TOTAL['prem'])} in", x0, 262, "b", 42, AMBER, a * ap(t, total))
    l = f"{million(TOTAL['prem'])} in "
    txt(c, "over 20 years", x0 + tw(l, "b", 42) + 8, 262, "r", 30, SOFT, a * ap(t, twenty))
    rect(c, x0, 280, TOTAL["prem"] * L * io(P(t, total, total + 1)), 46, AMBER, a, 8)
    f = a * ap(t, goes)
    txt(c, f"{million(TOTAL['out'])} out", x0, 388, "b", 42, WHITE, f)
    txt(c, "over 100 years", x0 + tw(f"{million(TOTAL['out'])} out ", "b", 42) + 8, 388, "r", 30, SOFT, f)
    e = io(P(t, goes, goes + 1.8))
    x = x0
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x0 - 2, 400, TOTAL["out"] * L * e + 2, 140))
    for k, col, l, s in (
        ("saved", GREEN, ("savings",), save),
        ("hospital", BLUE, ("hospital days",), hosp),
        ("hurt", LIME, ("injury,", "disability"), late),
        ("ill", PURPLE, ("illness",), late),
        ("newborn", SKIN, (), late),
        ("cost", MUTED, ("costs",), late),
    ):
        w = TOTAL[k] * L
        rect(c, x, 406, w - 3, 56, col, a, 5)
        f = a * ap(t, s)
        if l:
            txt(c, f"{TOTAL[k] / TOTAL['out']:.0%}", x + w / 2, 445, "b", 32, INK, f, 0.5)
            wrap(c, l, x + w / 2, 494, "s", 27, SOFT, f, 0.5, 1.15)
        x += w
    c.restore()
    f = a * ap(t, late + 0.2)
    txt(c, f"{D['late']:.0%}", x0, 754, "b", 92, WHITE, f)
    x = x0 + tw(f"{D['late']:.0%}", "b", 92) + 22
    txt(c, "of the benefits", x, 714, "r", 32, SOFT, f)
    txt(c, "come after sixty", x, 752, "r", 32, SOFT, f)
    txt(c, "Expected amounts for each policy sold, by year.", 96, 984, "r", 22, MUTED, q)


def s_interest(c, t, a, t0):
    T = lambda w, d=0: at("interest", w, d)
    head(c, t, a, t0, "The results", "Interest makes it last")
    early, add, none, two, three = (
        T("The early money", -0.1),
        T("so here", -0.1),
        T("With no interest", -0.1),
        T("At two percent", -0.1),
        T("And at just", -0.1),
    )
    # what one premium grows to
    f = a * ap(t, early - 0.3) * (1 - io(P(t, add - 0.9, add - 0.4)))
    one = D["prem"][1]
    txt(c, f"One month’s premium of {won(one)}, if it earns 3% a year", 960, 300, "b", 42, WHITE, f, 0.5)
    for i, y in enumerate((0, 20, 40, 60, 80)):
        x, s = 420 + i * 230, early + 0.1 + i * 0.35
        e = out(P(t, s, s + 0.6))
        h0, h1 = one * 0.00145, one * (1.03**y - 1) * 0.00145
        rect(c, x, 860 - h0 * e, 160, h0 * e, AMBER, f, 6)
        rect(c, x, 860 - h0 - 3 - h1 * e, 160, h1 * e, GREEN, f, 6)
        g = f * ap(t, s + 0.3)
        txt(c, won(round(one * 1.03**y, -3)), x + 80, 860 - h0 - h1 * e - 24, "b", 36, WHITE, g, 0.5)
        txt(c, f"after {y} years" if y else "paid", x + 80, 906, "r", 28, SOFT, g, 0.5)
    line(c, 390, 863, 1530, 863, MUTED, f, 2.5)
    # the model's cash flows, with interest
    X = lambda y: 262 + 14.9 * y
    Z = lambda v: 868 - v / 1e6 * 80
    q = a * ap(t, add - 0.4)
    for v in (0, 2e6, 4e6, 6e6):
        line(c, X(0), Z(v), X(100), Z(v), MUTED if v == 0 else LINE, q, 2.5 if v == 0 else 1.5)
        txt(c, million(v, 0) if v else "₩0", X(0) - 18, Z(v) + 9, "r", 25, MUTED, q, 1)
    l = "Money set aside for each policy sold: what came in, less what went out"
    txt(c, l, X(0), 250, "s", 30, WHITE, q)
    txt(c, ", plus interest", X(0) + tw(l, "s", 30), 250, "s", 30, GREEN, a * ap(t, add + 0.3))
    for g in range(0, 101, 20):
        if g != 100:
            txt(c, str(g), X(g), Z(0) + 36, "r", 25, MUTED, q * (1 - ap(t, none) * (g == 60)), 0.5)
    txt(c, "years since signing", X(0), 950, "r", 25, MUTED, q)
    F = D["fund"]
    for key, k, s, w in (
        ("0.01", 0.25, two - 0.7, 3.5),
        ("0.03", 0.8, three + 0.9, 3.5),
        ("0", 0.0, none, 8),
        ("0.02", 0.5, two, 8),
        ("even", 1.0, three, 9),
    ):
        col = mix((132, 150, 172), GREEN, k)
        path, gone = F[key]["path"], F[key]["gone"]
        pts = [(X(0), Z(0))] + [(X(y + 1), Z(v)) for y, v in enumerate(path) if y + 1 < gone] + [(X(gone), Z(0))]
        poly(c, pts, col, a, w, io(P(t, s, s + 1.5)))
        f = a * ap(t, s + 1.3)
        if w > 4:
            circ(c, X(gone), Z(0), 13, INK, f)
            circ(c, X(gone), Z(0), 13, WHITE, f, 5)
            l = f"{gone:.0f} years"
            txt(c, l, min(X(gone), 1824 - tw(l, "b", 38) / 2), Z(0) + 52, "b", 38, WHITE, f, 0.5)
        else:
            circ(c, X(gone), Z(0), 8, INK, f)
            circ(c, X(gone), Z(0), 8, col, f, 4)
    txt(c, "no interest", X(23), Z(1.3e6), "s", 32, SOFT, a * ap(t, none + 0.5))
    txt(c, "2% a year", X(40), Z(4.25e6), "s", 32, mix(WHITE, GREEN, 0.5), a * ap(t, two + 0.6))
    txt(c, f"1%: {F['0.01']['gone']:.0f} years", X(35.5), Z(3.27e6), "s", 26, SOFT, a * ap(t, two + 0.6))
    txt(c, f"{D['even_rate']:.2%} a year", X(73.5), Z(6.25e6), "b", 42, GREEN, a * ap(t, three + 0.9))
    txt(c, f"3%: {F['0.03']['gone']:.0f} years", X(50), Z(5.6e6), "s", 28, mix(WHITE, GREEN, 0.5), a * ap(t, three + 2.0))
    txt(
        c,
        "Interest was added for this video: the model projects the cash flows and leaves it out. The premium is krlib’s example, not a market price.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, add),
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
            ("Child_KR_S", "the model", "the model"),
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
    txt(c, "krlib/products/child", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "savings"), ("The model", "model", "repeat"), ("The results", "thousand", "interest")],
)
