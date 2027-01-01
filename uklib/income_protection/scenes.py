"""Income Protection explainer: the product, and the IP_UK_S model of uklib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(
    __file__,
    hold=dict(often=0.5, length=0.6, steps=1.0, repeat=0.3, fates=0.7, money=0.9, cash=0.9, dial=1.3),
    gap=dict(thousand=2.3),
)
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: white his pay, amber premium, teal active policies, blue policies in claim and what
# they are paid, green recovery, red death, pink lapse, grey the insurer's costs. A plaster marks an illness or injury.
D = film.data
G = D["G"]  # model point 1: a man of 35, 2,000 pounds a month to 65; one value per policy month
N, START, END = D["n"], D["age"], D["end"]
PAY, BEN, MOST, PREM = D["earnings"] / 12, D["benefit"], D["limit"], D["premium"]  # pounds a month
YR = {k: [sum(G[k][i : i + 12]) for i in range(0, N, 12)] for k in ("prem", "ben", "exp", "net")}
SKIN = (246, 196, 164)
TINT = [mix(BLUE, WHITE, v) for v in (0.62, 0.42, 0.22, 0)]  # claims that last up to one, two, five years, and longer


def gbp(v, d=0):
    return f"{'−' if v < 0 else ''}£{abs(v):,.{d}f}"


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
def income(c, t, x0, y0, pw, high, a, grow, ill, fall, begin, months, every):
    """The picture of the product: a month's income, month by month. Pay, then an illness, a wait, and the benefit.

    The bars rise from `grow` on, the illness comes at `ill`, the pay falls away at `fall`, and the benefit starts at
    `begin`, one month after the other. months = (with pay, of the wait, with the benefit)."""
    n1, n2, n3 = months
    w = pw * 0.8
    low = high * BEN / PAY
    for i in range(n1 + n2 + n3):
        x = x0 + i * pw
        e = out(P(t, grow + i * 0.045, grow + i * 0.045 + 0.6))
        gone = io(P(t, fall + (i - n1) * 0.035, fall + (i - n1) * 0.035 + 0.5)) if i >= n1 else 0
        h = high * e * (1 - gone)
        rect(c, x, y0 - h, w, h, WHITE, a * lerp(1, 0.25, gone), 7)
        if n1 <= i < n1 + n2:
            dashbox(c, x + 1.5, y0 - low + 1.5, w - 3, low - 3, MUTED, a * 0.75 * P(gone, 0.5, 1), 7, 3, (9, 8))
        elif i >= n1 + n2:
            j = i - n1 - n2
            e = out(P(t, begin + j * every, begin + j * every + 0.5))
            last = (n3 - j) / 4 if n3 - j < 4 else 1  # the row fades out: it goes on
            rect(c, x, y0 - low * e, w, low * e, BLUE, a * last, 7)
    f = a * ap(t, ill, 0.35)
    x = x0 + n1 * pw - pw * 0.1
    line(c, x, y0 - high - 24, x, y0, SKIN, f, 3, [8, 9])
    plaster(c, x, y0 - high - 62 - 40 * (1 - ap(t, ill, 0.35)), pw * 2.5, f)


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    x0, pw, y0 = 1012, 42, 800
    wait, ben = T("stops someone", 0.5), T("pays them", -0.1)
    income(c, t, x0, y0, pw, 420, a, 0.2, T("illness", 0.1), T("stops someone"), ben, (5, 6, 9), 0.17)
    line(c, x0 - 14, y0 + 3, x0 + 20 * pw + 6, y0 + 3, MUTED, a * ap(t, 0.2) * 0.8, 3)
    txt(c, "Pay", x0 + 2.4 * pw, y0 + 54, "s", 36, WHITE, a * ap(t, 0.8), 0.5)
    txt(c, "Wait", x0 + 7.9 * pw, y0 + 54, "s", 36, MUTED, a * ap(t, wait), 0.5)
    txt(c, "Income protection", x0 + 15.4 * pw, y0 + 54, "s", 36, BLUE, a * ap(t, ben + 0.1), 0.5)
    v = ap(t, 0.35, 0.8)
    txt(c, "United Kingdom", 104, 316 + 26 * (1 - v), "s", 48, AMBER, a * v)
    for i, s in enumerate(("Income", "Protection")):
        v = ap(t, 0.45 + i * 0.1, 0.8)
        txt(c, s, 93, 468 + i * 156 + 30 * (1 - v), "b", 156, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 742 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uklib · IP_UK_S", 104, 820 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "A monthly income")
    q = a * ap(t, t0 + 0.2)
    man, earn, ill, pays, free, never, lim, less = (
        T("a man of", -0.1),
        T("forty thousand", -0.1),
        T("If he can't", 0.1),
        T("the policy pays", 0.1),
        T("tax-free", -0.1),
        T("It never"),
        T("the limit is", -0.1),
        T("and less"),
    )
    gone = io(P(t, ill + 0.2, ill + 0.9))
    c.save()
    c.translate(484 * (1 - io(P(t, ill - 0.5, ill + 0.4))), 0)  # in the middle until the right half is needed
    f = a * ap(t, man)
    person(c, 148, 282, 92, WHITE, f)
    plaster(c, 180, 312, 58, a * ap(t, ill, 0.35))
    txt(c, "Man, 35", 220, 272, "b", 44, WHITE, f)
    txt(c, "earns £40,000 a year", 220, 318, "r", 32, SOFT, a * ap(t, earn) * (1 - P(t, ill, ill + 0.25)))
    txt(c, "can’t do his own job", 220, 318, "s", 32, SKIN, a * ap(t, ill + 0.25))
    # a month's pay and a month's benefit, to scale
    Y = lambda v: 880 - v * 0.145
    for x, l, col, s in ((140, "His pay", WHITE, earn), (470, "Income protection", BLUE, pays)):
        txt(c, l, x + 120, 928, "s", 34, col, a * ap(t, s), 0.5)
    e = out(P(t, earn, earn + 0.7))
    rect(c, 140, Y(PAY * e), 240, Y(0) - Y(PAY * e), WHITE, a * lerp(1, 0.12, gone), 12)
    dashbox(c, 141, Y(PAY) + 1, 238, Y(0) - Y(PAY) - 2, WHITE, a * gone * 0.7, 12)
    col = mix(INK, WHITE, gone)
    f = a * ap(t, earn + 0.3)
    txt(c, gbp(PAY), 260, Y(PAY) + 66, "b", 54, col, f, 0.5)
    txt(c, "a month", 260, Y(PAY) + 106, "s", 30, col, f, 0.5)
    txt(c, "before tax", 260, Y(PAY) + 144, "r", 28, col, f, 0.5)
    e = out(P(t, pays, pays + 0.7))
    rect(c, 470, Y(BEN * e), 240, Y(0) - Y(BEN * e), BLUE, a, 12)
    f = a * ap(t, pays + 0.3)
    txt(c, gbp(BEN), 590, Y(BEN) + 66, "b", 54, INK, f, 0.5)
    txt(c, "a month", 590, Y(BEN) + 106, "s", 30, INK, f, 0.5)
    txt(c, "tax-free", 590, Y(BEN) + 144, "b", 30, INK, a * ap(t, free), 0.5)
    f = a * ap(t, never)
    hatch(c, 470, Y(PAY), 240, Y(BEN) - Y(PAY) - 5, WHITE, f * 0.8)
    line(c, 380, Y(PAY) + 1, 710, Y(PAY) + 1, WHITE, f * 0.8, 2.5, [8, 8])
    txt(c, "not covered", 590, Y((PAY + MOST) / 2) + 4, "s", 30, WHITE, f, 0.5)
    line(c, 120, Y(0) + 2, 740, Y(0) + 2, MUTED, q, 2.5)
    c.restore()
    # what counts as unable to work
    f = a * ap(t, ill + 0.3) * (1 - P(t, lim - 0.9, lim - 0.55))
    card(c, 930, 236, 894, 392, SKIN, f, 20)
    txt(c, "Own occupation", 974, 306, "b", 46, WHITE, f)
    txt(c, "The test is whether he can do the job he had", 974, 352, "r", 31, SOFT, f)
    for i, (l, r, s) in enumerate(
        (("Can’t do his own job", "pays", pays), ("Could do a different job", "still pays", pays + 0.5))
    ):
        y = 424 + i * 92
        line(c, 974, y - 32, 1780, y - 32, LINE, f, 2)
        txt(c, l, 974, y + 28, "s", 36, WHITE, f)
        g = f * ap(t, s)
        w = tw(r, "b", 32) + 52
        rect(c, 1780 - w, y - 12, w, 56, BLUE, g, 28)
        txt(c, r, 1780 - w / 2, y + 27, "b", 32, INK, g, 0.5)
    # the limit, by earnings
    X = lambda v: 1010 + v / 1000 * 7.55
    Z = lambda v: 860 - v * 0.0655
    b1, b2, br = D["bands"]
    cap = lambda v: (b1 * min(v, br) + b2 * max(0, v - br)) / 12
    f = a * ap(t, lim - 0.5)
    txt(c, "The most he can choose, by earnings", 930, 262, "s", 34, WHITE, f)
    for v in range(0, 8001, 2000):
        line(c, X(0), Z(v), X(100000), Z(v), LINE if v else MUTED, f, 1.5 if v else 2.5)
        txt(c, gbp(v), X(0) - 16, Z(v) + 9, "r", 25, MUTED, f, 1)
    for v in range(0, 100001, 20000):
        txt(c, f"£{v // 1000},000" if v else "£0", X(v), Z(0) + 36, "r", 25, MUTED, f, 0.5)
    txt(c, "earnings a year", X(100000), Z(0) + 70, "r", 25, MUTED, f, 1)
    poly(c, [(X(0), Z(0)), (X(100000), Z(100000 / 12))], WHITE, f * 0.85, 3, 1, [9, 9])
    txt(c, "full pay", X(77000), Z(77000 / 12) - 26, "s", 30, WHITE, f, 1)
    e1, e2 = io(P(t, lim, lim + 1.0)), io(P(t, less - 0.1, less + 0.8))
    for p0, p1, e, al in (((0, br), (0, cap(br)), e1, 0.3), ((br, 100000), (cap(br), cap(100000)), e2, 0.16)):
        if e > 0:
            xe, ye = X(lerp(*p0, e)), Z(lerp(*p1, e))
            area(c, [(X(p0[0]), Z(p1[0])), (xe, ye)], [(X(p0[0]), Z(0)), (xe, Z(0))], BLUE, a * al)
            line(c, X(p0[0]), Z(p1[0]), xe, ye, BLUE, a, 7)
    g = a * ap(t, lim + 0.7)
    txt(c, "65%", X(42000), Z(960), "b", 44, BLUE, g, 0.5)
    txt(c, "of earnings", X(42000), Z(960) + 36, "r", 27, SOFT, g, 0.5)
    g = a * ap(t, less + 0.5)
    line(c, X(br), Z(cap(br)), X(br), Z(0), BLUE, g * 0.7, 2.5, [7, 8])
    txt(c, "50%", X(80000), Z(cap(br) / 2), "b", 44, BLUE, g, 0.5)
    txt(c, "of anything", X(80000), Z(cap(br) / 2) + 36, "r", 27, SOFT, g, 0.5)
    txt(c, "above £60,000", X(80000), Z(cap(br) / 2) + 70, "r", 27, SOFT, g, 0.5)
    g = a * ap(t, lim + 0.5)
    xm, ym = X(12 * PAY), Z(MOST)
    line(c, xm, ym, xm - 84, ym - 118, WHITE, g, 2.5)
    circ(c, xm, ym, 12, INK, g)
    circ(c, xm, ym, 12, WHITE, g, 5)
    txt(c, "his limit", xm - 96, ym - 166, "r", 28, SOFT, g, 1)
    txt(c, gbp(MOST), xm - 96, ym - 128, "b", 38, WHITE, g, 1)
    txt(
        c,
        "Tax-free under current law. The terms are those of uklib’s composite product, and each insurer sets its own.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, free),
    )


MENU = [(int(w), r) for w, r in D["by_wait"].items()]  # the waits on offer, and the claims that start, against 26 weeks


def s_wait(c, t, a, t0):
    T = lambda w, d=0: at("wait", w, d)
    head(c, t, a, t0, "How it works", "The deferred period")
    q = a * ap(t, t0 + 0.2)
    first, name, here, sick, four, year, longer, fewer, lower = (
        T("First comes"),
        T("the deferred"),
        T("twenty-six", 0.4),
        T("Sick pay", -0.1),
        T("four weeks", -0.1),
        T("a full year", -0.1),
        T("The longer"),
        T("the fewer"),
        T("the lower"),
    )
    X = lambda w: 330 + w * 14.4
    bot = 884
    shown = {4: four, 8: four + 0.35, 13: four + 0.6, 26: t0 + 0.3, 52: year}
    c.save()
    c.translate(309 * (1 - io(P(t, longer - 0.8, longer))), 0)  # in the middle until the right column is needed
    for w in range(0, 61, 10):
        line(c, X(w), 300, X(w), bot, LINE, q * 0.9, 1.5)
        txt(c, str(w), X(w), bot + 36, "r", 25, MUTED, q, 0.5)
    txt(c, "weeks since he fell ill", X(60), bot + 70, "r", 25, MUTED, q, 1)
    plaster(c, X(0), 262, 74, a * ap(t, t0 + 0.3))
    for i, (w, r) in enumerate(MENU):
        y, h, his = 310 + i * 115, 84, w == D["wait"]
        f = a * ap(t, shown[w])
        if his:
            wide = lerp(X(60) - 84, 1728, io(P(t, longer, longer + 0.6)))
            rect(c, 96, y - 12, wide, h + 24, PANEL, f, 16)
            rect(c, 96, y - 12, wide, h + 24, BLUE, f * 0.7, 16, 2)
        txt(c, f"{w} weeks", 126, y + 55, "b" if his else "s", 36, WHITE if his else SOFT, f)
        e = io(P(t, first, here)) if his else io(P(t, shown[w], shown[w] + 0.6))
        hatch(c, X(0), y, (X(w) - X(0)) * e, h, SOFT, f)
        start = here + 0.1 if his else shown[w] + 0.5
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(X(0), y, X(60) - X(0) + 2, h))
        for k in range(14):
            x = X(w + k * 52 / 12)
            if x < X(60):
                g = ap(t, start + k * 0.1)
                rect(c, x + 2, y + h * (1 - g), X(52 / 12) - X(0) - 4, h * g, BLUE, f, 8)
        c.restore()
        if his:
            g = f * ap(t, name + 0.2) * (1 - P(t, sick - 0.2, sick))
            tx = X(w / 2)
            rect(c, tx - 104, y + 14, 208, 56, INK, g * 0.85, 12)
            txt(c, "no payments", tx, y + 52, "s", 32, WHITE, g, 0.5)
            g = P(t, sick, sick + 1.0)
            for k in range(26):  # it lasts for a while, and nobody can say here for how long
                rect(c, X(k) + 1, y + 42, 13.4, h - 42, WHITE, f * clamp(g * 27 - k) * (1 - k / 26) ** 0.8)
            txt(c, "sick pay", X(0.7), y + 74, "b", 29, INK, a * ap(t, sick + 0.2))
            txt(c, "no payments", tx, y + 31, "s", 27, WHITE, a * ap(t, sick), 0.5)
        # how many claims start
        g = a * ap(t, fewer - 0.5 + i * 0.16)
        rect(c, 1330, y + 16, 300 * r / 2.6 * ap(t, fewer - 0.4 + i * 0.16, 0.6), h - 32, BLUE, g, 8)
        txt(c, f"{r:.3g}×" if r != 1 else "1×", 1344 + 300 * r / 2.6, y + 54, "b", 36, WHITE, g)
    c.restore()
    f = a * ap(t, longer)
    txt(c, "Claims that start", 1330, 250, "s", 32, WHITE, f)
    txt(c, "against a 26-week wait", 1330, 284, "r", 26, SOFT, f)
    f = a * ap(t, lower - 0.1)
    arrow(c, 1774, 318, 1774, 838, AMBER, f, 7, io(P(t, lower - 0.1, lower + 0.7)))
    txt(c, "lower price", 1824, 884, "s", 30, AMBER, a * ap(t, lower + 0.3), 1)
    txt(c, "Claims by wait: uklib’s placeholder rates", 1824, 984, "r", 22, MUTED, a * ap(t, fewer), 1)


def s_until(c, t, a, t0):
    T = lambda w, d=0: at("until", w, d)
    head(c, t, a, t0, "How it works", "For as long as it takes")
    q = a * ap(t, t0 + 0.2)
    stop, go, rec, dies, turns, few, long, rise = (
        T("the premiums", 0.1),
        T("the payments start", 0.1),
        T("until he recovers", 0.3),
        T("dies", -0.1),
        T("or turns", 0.1),
        T("a few months", -0.1),
        T("almost thirty", -0.1),
        T("they rise", -0.1),
    )
    X = lambda g: 540 + (g - START) * 42.6
    K = 0.0285  # pixels for a pound a month
    hgt = 212
    # title, what follows, colour, when it is said, the age when he falls ill, and the age of the last payment
    rows = (
        ("He recovers", "and pays premiums again", GREEN, rec, 42.0, 42.5 + 8 / 12),
        ("He dies", "and the payments stop", RED, dies, 50.0, 53.5),
        ("He turns 65", "and the cover ends", BLUE, turns, 35.0, 65.0),
    )
    for i, (l1, l2, col, s, ill, end) in enumerate(rows):
        y = 226 + i * (hgt + 16)
        b = y + hgt - 30
        on = P(t, s - 0.1, s + 0.3)
        card(c, 96, y, 1728, hgt, mix(LINE, col, on), q, 18)
        f = q * lerp(0.35, 1, on)
        txt(c, l1, 132, y + 84, "b", 42, mix(WHITE, col, on), f)
        txt(c, l2, 132, y + 128, "r", 29, SOFT, a * ap(t, s + 0.2))
        # the premiums, until the payments start
        front = lerp(START, ill + 0.5, io(P(t, t0 + 0.3, stop + 0.4)))
        for g in np.arange(START, END, 0.5):
            paid = g < ill + 0.5 and g < front
            again = i == 0 and g >= end and t > s + 0.3 + (g - end) * 0.03
            if paid or again:
                rect(c, X(g) + 1.5, b - 8, 42.6 / 2 - 4, 8, AMBER, q, 2)
        g = a * ap(t, t0 + 0.5 + i * 0.1)
        plaster(c, X(ill), b - 42 if i < 2 else b - 42, 48, g)
        # the payments
        last = ill + 0.5 + (end - ill - 0.5) * io(P(t, go + i * 0.1, (s + 0.2) if i < 2 else turns + 1.0))
        g = ill + 0.5
        while g < last - 1e-6:
            nx = min(math.floor(g) + 1, last)
            h = BEN * D["ben_pp"][int(g) - START] / D["ben_pp"][0] * K
            rect(c, X(g) + 1, b - h, max(X(nx) - X(g) - 3, 2), h, BLUE, a, 4)
            g = nx
        if i == 0:
            check(c, X(end) + 26, b - 46, 15, GREEN, a * ap(t, s + 0.1), P(t, s + 0.1, s + 0.5), 7)
        if i == 1:
            circ(c, X(end) + 14, b - 9, 13, RED, a * ap(t, s + 0.1))
    b = 226 + hgt - 30
    f = a * ap(t, few)
    xa, xb = X(42.5), X(42.5 + 8 / 12)
    line(c, (xa + xb) / 2, b - 70, (xa + xb) / 2, b - 92, WHITE, f, 2.5)
    txt(c, "8 months", (xa + xb) / 2, b - 106, "b", 34, WHITE, f, 0.5)
    top = 226 + 2 * (hgt + 16)
    b = top + hgt - 30
    f = a * ap(t, long) * (1 - P(t, rise - 0.3, rise))
    rect(c, X(50) - 132, b - 68, 264, 68, BLUE, f)  # covers the gaps between the years
    txt(c, "29½ years", X(50), b - 21, "b", 50, INK, f, 0.5)
    f = a * ap(t, rise)
    step = []
    for g in range(START, END):
        h = b - BEN * D["ben_pp"][g - START] / D["ben_pp"][0] * K
        step += [(X(g + (0.5 if g == START else 0)), h), (X(g + 1), h)]
    poly(c, step, WHITE, f, 4, io(P(t, rise, rise + 1.2)))
    txt(c, gbp(BEN), X(36.2), b - 82, "s", 30, WHITE, f)
    f = a * ap(t, rise + 0.3)
    rect(c, X(50) - 306, b - 60, 612, 60, BLUE, f)
    txt(c, "with inflation, by up to 10% a year", X(50), b - 23, "b", 36, INK, f, 0.5)
    txt(c, gbp(D["ben_pp"][-1]), X(65), b - 150, "s", 30, WHITE, a * ap(t, rise + 0.9), 1)
    for g in range(START, END + 1, 5):
        txt(c, str(g), X(g), 940, "r", 25, MUTED, q, 0.5)
    txt(c, "age", 510, 940, "r", 25, MUTED, q, 1)
    txt(
        c,
        "Three possible courses: the ages are an illustration. Payments are to scale, at 3% inflation a year. Premiums are not.",
        96,
        984,
        "r",
        22,
        MUTED,
        q,
    )


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "How it works", "What it costs")
    q = a * ap(t, t0 + 0.2)
    pays, rises, fast, prices, novalue, never, back = (
        T("thirty-five", -0.1),
        T("That rises", 0.2),
        T("one and a half"),
        T("as fast as", 0.2),
        T("And there is no", 0.1),
        T("If he never"),
        T("nothing comes"),
    )
    X = lambda i: 130 + i * 37.4
    K = 142  # pixels for the first year's amount
    b = 896
    c.save()
    c.translate(274 * (1 - io(P(t, novalue - 0.8, novalue))), 0)  # in the middle until the card is needed
    line(c, 116, b + 2, X(30) + 4, b + 2, MUTED, q, 2.5)
    for g in range(START, END, 5):
        txt(c, str(g), X(g - START) + 15, b + 38, "r", 25, MUTED, q, 0.5)
    txt(c, "age", X(30), b + 38, "r", 25, MUTED, q, 1)
    f = a * ap(t, pays)
    txt(c, "£35 a month", 126, 306, "b", 66, AMBER, f)
    txt(c, "in the first year", 128, 350, "r", 32, SOFT, f)
    pr, be = ([v / u[0] for v in u] for u in (D["prem_pp"], D["ben_pp"]))
    for i in range(30):
        s = pays if i == 0 else rises + i * 0.045
        e = out(P(t, s, s + 0.5))
        rect(c, X(i), b - K * pr[i] * e, 30, K * pr[i] * e, AMBER, a, 5)
    L = [(X(i) + 15, b - K * be[i]) for i in range(30)]
    e = io(P(t, fast, prices + 0.9))
    poly(c, L, INK, a, 13, e)
    poly(c, L, BLUE, a, 7, e)
    f = a * ap(t, rises + 1.2)
    txt(c, gbp(D["prem_pp"][-1]), X(30) - 6, b - K * pr[-1] - 20, "b", 44, AMBER, f, 1)
    f = a * ap(t, fast)
    txt(c, "Premium: +4.5% a year", X(21.5), b - K * 3.05, "s", 32, AMBER, f, 1)
    f = a * ap(t, prices)
    x = X(19)
    y = b - K * 2.33
    txt(c, "Prices and payments: +3%", X(17.3), y, "s", 32, BLUE, f, 1)
    c.restore()
    # without a claim
    f = a * ap(t, novalue)
    card(c, 1330, 236, 494, 700, LINE, f, 20)
    txt(c, "No cash value", 1370, 304, "b", 44, WHITE, f)
    for y, s, l in ((366, novalue + 0.5, "If he stops paying"), (654, never, "If he never claims")):
        g = a * ap(t, s)
        txt(c, l, 1370, y + 20, "s", 33, SOFT, g)
        dashbox(c, 1370, y + 50, 414, 160, SOFT, g * 0.8)
        txt(c, "£0", 1577, y + 157, "b", 76, WHITE, a * ap(t, s + 0.2 if y < 500 else back), 0.5)
    txt(
        c,
        "The premium is uklib’s placeholder, as insurers quote each customer separately. Inflation of 3% is uklib’s assumption.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, pays),
    )


# ---------- the model ----------
CSVS = [
    ("model_point_table", "the policies, one on each row"),
    ("inception_table", "how often claims start"),
    ("termination_table", "how claims end: recovery or death"),
    ("mort_table", "deaths among active policies"),
    ("lapse_table", "how many stop paying"),
]
POINTS = [
    (1, "Man, 35", "the policy we just met"),
    (2, "Man, 35", "his claim is being paid already"),
    (4, "Woman, 42", "£1,500 a month after 13 weeks"),
    (6, "Man, 55", "£3,000 a month after 52 weeks"),
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "IP_UK_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 400, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.12, da + 0.55 + i * 0.12))
        y = 292 + i * 118
        card(c, 96, y, 440, 98, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 42, "m", 25, WHITE, f)
        txt(c, l, 120, y + 76, "r", 23, MUTED, f)
        k = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(538, y + 49), (604, y + 49), (680, 577)], t + i * 0.13, AMBER, k, 2, 0.6, 5)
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


def along(p, pts):
    """the point at fraction p of a polyline, each part taking the same time"""
    k = min(int(p * (len(pts) - 1)), len(pts) - 2)
    u = p * (len(pts) - 1) - k
    return lerp(pts[k][0], pts[k + 1][0], u), lerp(pts[k][1], pts[k + 1][1], u)


def s_states(c, t, a, t0):
    T = lambda w, d=0: at("states", w, d)
    head(c, t, a, t0, "The model", "There and back")
    q = a * ap(t, t0 + 0.2)
    leave, back, act, ill, moves, pays, rec, ret, both, die, lapse = (
        T("can only leave", -0.2),
        T("it can also", 0.1),
        T("Active policies pay", -0.1),
        T("When an illness", 0.2),
        T("the policy moves", -0.1),
        T("and the insurer pays", 0.1),
        T("After a recovery", 0.2),
        T("it moves back", -0.1),
        T("On both"),
        T("some people die"),
        T("And active policies"),
    )
    AX, CX, Y0, BW, BH = 380, 1100, 262, 440, 420  # the two states
    up, lo = 400, 566  # the heights of the way there and the way back
    # the boxes
    for x, n, code, col, s in (
        (AX, "Active", "pols_active(t)", TEAL, t0 + 0.2),
        (CX, "In claim", "pols_sick(t)", BLUE, back - 0.1),
    ):
        f = a * ap(t, s)
        card(c, x, Y0, BW, BH, col, f, 22, mix(INK, col, 0.1), 3)
        txt(c, n, x + 30, Y0 + 60, "b", 44, col, f)
        txt(c, code, x + BW - 28, Y0 + 56, "m", 22, MUTED, f, 1)
    txt(c, "healthy, or ill and still waiting", AX + 30, Y0 + BH - 19, "r", 26, SOFT, a * ap(t, ill))
    txt(c, "the wait is over, and still ill", CX + 30, Y0 + BH - 19, "r", 26, SOFT, a * ap(t, moves + 0.4))
    # the ways between them
    for s, x0, x1, y, col, n, code, dy, e in (
        (back, AX + BW + 12, CX - 12, up, BLUE, "outlasts the wait", "pols_inception(t)", -52, 0.5),
        (back + 0.45, CX - 12, AX + BW + 12, lo, GREEN, "recovers", "pols_recovery(t)", 42, 0.5),
    ):
        on = moves if col == BLUE else ret
        f = a * lerp(0.75, 1, ap(t, on - 0.4))
        arrow(c, x0, y, x1, y, col, f, 7, io(P(t, s, s + 0.6)))
        g = a * ap(t, on - 0.5)
        m = (x0 + x1) / 2
        txt(c, n, m, y + dy, "s", 31, col, g, 0.5)
        txt(c, code, m, y + dy + 30, "m", 21, MUTED, g, 0.5)
    # the ways out: for a start, out is the only way there is
    f = a * ap(t, leave, 0.3) * (1 - P(t, back - 0.3, back))
    arrow(c, AX - 12, 482, 150, 482, SOFT, f, 7, io(P(t, leave, leave + 0.6)))
    txt(c, "leaves", 240, 452, "s", 31, SOFT, f, 0.5)
    for s, x0, x1, y, col, n, code in (
        (die, AX - 12, 120, up - 20, RED, "dies", "pols_death_active(t)"),
        (die + 0.25, CX + BW + 12, 1800, 482, RED, "dies", "pols_death_sick(t)"),
        (lapse, AX - 12, 120, lo + 10, PINK, "stops paying", "pols_lapse(t)"),
    ):
        arrow(c, x0, y, x1, y, col, a * ap(t, s, 0.2), 7, io(P(t, s, s + 0.6)))
        m = (x0 + x1) / 2 - (4 if x0 < x1 else -4)
        txt(c, n, m, y - 24, "s", 31, col, a * ap(t, s + 0.6), 0.5)
        txt(c, code, m, y + 42, "m", 20, MUTED, a * ap(t, s + 0.6), 0.5)
    # the insurer, who is paid by the one state and pays the other
    f = a * ap(t, act - 0.3)
    rect(c, AX, 838, CX + BW - AX, 92, mix(INK, WHITE, 0.08), f, 18)
    rect(c, AX, 838, CX + BW - AX, 92, SOFT, f * 0.8, 18, 2.5)
    txt(c, "The insurer", (AX + CX + BW) / 2, 896, "b", 40, WHITE, f, 0.5)
    f = a * ap(t, act)
    pipe(c, [(AX + 130, Y0 + BH + 4), (AX + 130, 836)], t, AMBER, f, 4, 0.7, 10)
    txt(c, "premiums", AX + 160, 772, "s", 32, AMBER, f)
    f = a * ap(t, pays)
    pipe(c, [(CX + 130, 836), (CX + 130, Y0 + BH + 4)], t, BLUE, f, 4, 0.7, 10)
    txt(c, "monthly payments", CX + 160, 772, "s", 32, BLUE, f)
    # the people
    seat = lambda x, k: (x + 74 + k % 4 * 97, Y0 + 138 + k // 4 * 94)
    for k in range(12):
        x, y = seat(AX, k)
        col, e = TEAL, a * ap(t, t0 + 0.3 + k * 0.04)
        if k == 7:  # the one who falls ill, is paid, and recovers
            go, home = io(P(t, moves, moves + 1.1)), io(P(t, ret, ret + 1.1))
            way = [(x, y), (AX + BW, up + 38), (CX, up + 38), seat(CX, 4)]
            x, y = (
                along(go, way) if home <= 0 else along(home, [seat(CX, 4), (CX, lo - 42), (AX + BW, lo - 42), (x, y)])
            )
            col = mix(mix(TEAL, BLUE, P(go, 0.5, 0.9)), TEAL, P(home, 0.1, 0.6))
            person(c, x, y, 58, col, e)
            plaster(c, x + 20, y + 20, 40, a * ap(t, ill, 0.3) * (1 - P(t, rec, rec + 0.3)))
            check(c, x + 26, y + 24, 12, GREEN, a * ap(t, rec + 0.2) * (1 - P(t, both, both + 0.4)), 1, 6)
            continue
        for who, s, y1, tone in ((4, leave, 482, SOFT), (0, die, up - 20, RED), (8, lapse, lo + 10, PINK)):
            if k == who:
                u = io(P(t, s, s + 1.0))
                x, y = along(u, [(x, y), (AX, y1), (150, y1)])
                col = mix(TEAL, tone, P(t, s - 0.2, s + 0.1))
                e *= 1 - P(u, 0.55, 0.9)
                if k == 4:  # somebody else has taken the place
                    person(c, *seat(AX, 4), 58, TEAL, a * ap(t, back))
        person(c, x, y, 58, col, e)
    for k in (0, 1, 2, 3, 5):
        x, y = seat(CX, k)
        s = die + 0.25
        col, e = BLUE, a * ap(t, back + 0.1 + k * 0.05)
        if k == 3:
            u = io(P(t, s, s + 1.0))
            x, y = along(u, [(x, y), (CX + BW, 482), (1780, 482)])
            col = mix(BLUE, RED, P(t, s - 0.2, s + 0.1))
            e *= 1 - P(u, 0.55, 0.9)
        person(c, x, y, 58, col, e)


def s_often(c, t, a, t0):
    T = lambda w, d=0: at("often", w, d)
    head(c, t, a, t0, "The model", "How often does a claim start?")
    first, last, own, sub, std, repl = (
        T("one in a thousand", -0.1),
        T("and fourteen", -0.1),
        T("The industry's", 0.1),
        T("subscribers", -0.2),
        T("so uklib", 0.2),
        T("for you to", -0.1),
    )
    q = a * ap(t, t0 + 0.3)
    # what it depends on
    R = D["ratio"]
    txt(c, "From the lowest rate to the highest", 96, 262, "s", 30, WHITE, q)
    U, x0 = 41, 372
    for i, (n, l, r, s) in enumerate(
        (
            ("Sex", "man, woman", R["sex"], T("sex", -0.1)),
            ("Work", "office, heavy manual", R["work"], T("the kind of", -0.1)),
            ("Wait", "52 weeks, 4 weeks", R["wait"], T("the wait", -0.1)),
            ("Age", "35, 64", R["age"], T("and most of all", 0.5)),
        )
    ):
        y = 296 + i * 112
        f = q * lerp(0.4, 1, ap(t, s))
        txt(c, n, 96, y + 40, "b", 38, WHITE, f)
        txt(c, l, 96, y + 76, "r", 26, SOFT, f)
        f = a * ap(t, s)
        e = 1 + (r - 1) * io(P(t, s + 0.2, s + 0.9))
        rect(c, x0, y + 8, U * e, 64, BLUE, f, 9)
        rect(c, x0, y + 8, U, 64, mix(BLUE, INK, 0.55), f, 9)
        txt(c, f"{r:.3g}×" if r < 2 else f"{r:.1f}×", x0 + U * e + 16, y + 53, "b", 38, WHITE, f)
    # his own rate, by age
    X = lambda g: 1058 + (g - START) * 25.4
    Y = lambda v: 704 - v * 24.5
    q = a * ap(t, T("For him", -0.5))
    txt(c, "Claims that start in a year, out of 1,000 men like him", 1058, 262, "s", 30, WHITE, q)
    line(c, 1050, Y(0) + 2, X(END) + 4, Y(0) + 2, MUTED, q, 2.5)
    for g in range(START, END, 5):
        txt(c, str(g), X(g) + 10.5, 742, "r", 25, MUTED, q, 0.5)
    txt(c, "age", X(END), 742, "r", 25, MUTED, q, 1)
    for i, r in enumerate(D["start_rate"]):
        s = first if i == 0 else lerp(first + 0.5, last - 0.1, i / 29)
        e = out(P(t, s, s + 0.4))
        rect(c, X(START + i), Y(1000 * r * e), 21, Y(0) - Y(1000 * r * e), BLUE, a, 4)
    txt(c, "1.3", X(START) + 16, Y(1.3) - 16, "b", 40, WHITE, a * ap(t, first + 0.1), 0.5)
    txt(c, "14", X(END - 1) + 10.5, Y(14) - 16, "b", 40, WHITE, a * ap(t, last), 0.5)
    # whose rates they are
    y, h = 790, 158
    f = a * ap(t, own)
    card(c, 96, y, 500, h, LINE, f, 18)
    txt(c, "The industry’s rates", 190, y + 66, "b", 34, WHITE, f)
    txt(c, "CMI tables, for subscribers only", 190, y + 106, "r", 25, SOFT, a * ap(t, sub))
    lock(c, 144, y + 84, 42, AMBER, a * ap(t, sub))
    f = a * ap(t, std)
    card(c, 672, y, 530, h, BLUE, f, 18)
    txt(c, "uklib’s stand-ins", 704, y + 54, "b", 34, WHITE, f)
    txt(c, "inception_table.csv", 704, y + 96, "m", 24, SOFT, f)
    txt(c, "termination_table.csv", 704, y + 130, "m", 24, SOFT, f)
    f = a * ap(t, repl)
    dashbox(c, 1374, y, 450, h, TEAL, f, 18)
    txt(c, "Your own rates", 1599, y + 72, "b", 36, TEAL, f, 0.5)
    txt(c, "in the same layout", 1599, y + 112, "r", 26, SOFT, f, 0.5)
    arrow(c, 1360, y + h / 2, 1216, y + h / 2, TEAL, f, 6, io(P(t, repl, repl + 0.6)))
    txt(c, "replace", 1288, y + h / 2 - 20, "s", 26, TEAL, f, 0.5)


LEFT = [100 * v for v in D["left"]]  # of a hundred claims, those still paid after so many months
GETWELL = [  # and those that end in recovery, by year
    sum(LEFT[12 * y + k] * (1 - (1 - D["rec_rate"][y]) ** (1 / 12)) for k in range(12)) for y in range(10)
]


def s_length(c, t, a, t0):
    T = lambda w, d=0: at("length", w, d)
    head(c, t, a, t0, "The model", "How long does a claim last?")
    q = a * ap(t, t0 + 0.2)
    early, forty, fifth, five, longer, go = (
        T("Most recoveries", 0.2),
        T("forty percent", -0.1),
        T("From the fifth", 0.1),
        T("just five", -0.1),
        T("So the longer"),
        T("the longer it is", 0.2),
    )
    X = lambda y: 128 + y * 105
    Y = lambda v: 902 - v * 5.35
    c.save()
    c.translate(306 * (1 - io(P(t, longer - 0.9, longer - 0.1))), 0)  # in the middle until the card is needed
    txt(c, "Out of 100 claims", 128, 262, "s", 32, WHITE, q)
    for x, n, col in ((560, "recover", GREEN), (742, "die", RED), (852, "go on", BLUE)):
        rect(c, x, 238, 24, 24, col, q, 6)
        txt(c, n, x + 36, 261, "s", 29, WHITE, q)
    line(c, 112, 904, X(10) + 2, 904, MUTED, q, 2.5)
    for y in range(10):
        s = early + 0.15 * y if y < 1 else forty + 0.5 + (y - 1) * 0.3 if y < 4 else fifth + (y - 4) * 0.13
        e = ap(t, s - 0.2 if y else t0 + 0.3)
        v0, v1, g = LEFT[12 * y], LEFT[12 * y + 12], GETWELL[y]
        n = io(P(t, s + 0.1, s + 0.7))  # the year goes by
        rect(c, X(y), Y(v0), 88, Y(0) - Y(v0), BLUE, a * e, 8)
        rect(c, X(y), Y(v0), 88, Y(v0 - g * n) - Y(v0), GREEN, a * e, 8)
        rect(c, X(y), Y(v0 - g), 88, (Y(v1) - Y(v0 - g)) * n, RED, a * e, 2)
        txt(c, f"{v0:.0f}", X(y) + 44, 884, "b", 34, INK, a * e, 0.5)
        sz = 50 if y == 0 else 38
        txt(
            c, f"{D['rec_rate'][y]:.0%}", X(y) + 44, Y(v0) - 16, "b", sz, GREEN, a * ap(t, s + 0.3 if y else forty), 0.5
        )
        txt(c, str(y + 1), X(y) + 44, 940, "r", 26, MUTED, q, 0.5)
    txt(c, "year of the claim", X(10) - 17, 974, "r", 25, MUTED, q, 1)
    c.restore()
    # so an old claim has longer to go than a new one
    f = a * ap(t, longer - 0.1)
    card(c, 1240, 226, 584, 722, LINE, f, 20)
    txt(c, "Payments still to come", 1276, 288, "b", 38, WHITE, f)
    txt(c, "at age 40, on average, if covered to 65", 1276, 328, "r", 26, SOFT, f)
    for x, n, l1, l2, s in (
        (1276, D["togo"][0], "A claim that", "has just started", longer + 0.3),
        (1558, D["togo"][1], "A claim that", "started at 35", go - 0.2),
    ):
        f = a * ap(t, s)
        txt(c, l1, x, 388, "s", 28, WHITE, f)
        txt(c, l2, x, 422, "s", 28, WHITE, f)
        m = round(n)
        for k in range(m):
            e = ap(t, s + 0.2 + k * 0.011, 0.25)
            rect(c, x + k % 12 * 19.6, 868 - k // 12 * 29, 15.6, 24, BLUE, a * e, 4)
        txt(c, str(m), x, 868 - (m - 1) // 12 * 29 - 20, "b", 62, WHITE, a * ap(t, s + 0.6))
    txt(c, "one row is a year", 1276, 926, "r", 25, MUTED, a * ap(t, longer + 0.6))


QUE = [[1e5 * v for v in row] for row in D["queue"]]  # claims in payment, by month of the claim, for 100,000 policies
PW, BW, KQ, XQ, BQ = 59.5, 48, 23, 112, 800  # the columns: pitch, width, pixels for a claim, left edge, and foot
_r = np.random.default_rng(11)
HOME = [(z, XQ + z * PW + BW / 2, BQ - (j + 0.5) * KQ) for z in range(29) for j in range(round(QUE[0][z]))]
HOME += [
    (30 + k, 1990, 700) for k in range(round(1e5 * G["sick"][D["T0"]]) - len(HOME))
]  # those that have lasted longer
CLOUD = [(128 + k % 53 * 32, 306 + k // 53 * 31.5) for k in range(len(HOME))]
CLOUD = _r.permutation(np.array(CLOUD) + _r.uniform(-10, 10, (len(CLOUD), 2)))


def s_cohorts(c, t, a, t0):
    T = lambda w, d=0: at("cohorts", w, d)
    head(c, t, a, t0, "The model", "Sorted by how long they have lasted")
    q = a * ap(t, t0 + 0.2)
    sort, one, two, on, every, new = (
        T("sorts the", -0.1),
        T("one month", -0.2),
        T("two months", -0.2),
        T("and so on", -0.2),
        T("Every month"),
        T("and new claims", 0.2),
    )
    X = lambda z: XQ + z * PW
    line(c, XQ - 12, BQ + 2, 1824, BQ + 2, MUTED, a * ap(t, sort), 2.5)
    f = a * ap(t, t0 + 0.2)
    txt(
        c,
        "Claims in payment, for 100,000 policies sold at 35",
        1824,
        262,
        "r",
        26,
        SOFT,
        f * (1 - P(t, one - 0.4, one)),
        1,
    )
    shown = lambda z: {0: ap(t, one, 0.4), 1: ap(t, two, 0.4)}.get(z, ap(t, on + (z - 2) * 0.03, 0.4))
    # every claim is a dot: first in no order, then each in its column
    if t < on + 1.4:
        for k, (z, x, y) in enumerate(HOME):
            p = io(P(t, sort + k / len(HOME) * 0.7, sort + 0.9 + k / len(HOME) * 0.7))
            e = ap(t, t0 + 0.1 + k * 0.618 % 1 * 0.6, 0.3) * (1 - shown(z))
            circ(
                c,
                lerp(CLOUD[k][0], x, p),
                lerp(CLOUD[k][1], y, p),
                lerp(8, 10, p),
                TINT[(z > 11) + (z > 23) + (z > 59)],
                a * e,
            )
    # one step every month of the model
    tick = (new - every) / 1.9
    u = clamp((t - every) / tick, 0, 3)  # three months, and then it rests
    j, k = (int(u), io(P(u % 1, 0.05, 0.75))) if t > every else (0, 0)
    band = lambda v: mix(mix(TINT[0], TINT[1], clamp(v - 11)), TINT[2], clamp(v - 23))
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(XQ - 8, 200, W, 700))
    for z in range(-1, 29):
        h0, h1 = 0 if z < 0 else QUE[j][z], QUE[j + 1][z + 1]
        x, h = X(z + k), (lerp(h0, h1, k) if z >= 0 else h1) * KQ
        edge = clamp((1832 - x) / 90)  # the row goes on to the right
        e, col = (shown(z), band(z + k)) if z >= 0 else (k > 0, mix(WHITE, TINT[0], P(u % 1, 0.6, 1)))
        rect(c, x, BQ - h, BW, h, col, a * edge * e, 7)
        if z >= 0 and k > 0:  # those who recovered or died
            d = (h0 - h1) * KQ
            rect(c, x, BQ - h - d * k - 30 * k, BW, max(d, 5), GREEN, a * edge * (1 - k), 3)
    c.restore()
    for z in range(29):
        txt(
            c,
            str(z + 1),
            X(z) + BW / 2,
            BQ + 42,
            "s" if z < 2 else "r",
            26,
            mix(MUTED, WHITE, z < 2),
            a * shown(z),
            0.5,
        )
    txt(c, "months in claim", 1824, BQ + 82, "r", 26, MUTED, a * ap(t, on), 1)
    txt(c, f"sick_cohorts({D['T0'] + j + (k > 0.5)})", 1824, 262, "M", 34, BLUE, a * ap(t, one), 1)
    # the chance of a recovery goes with the place
    for y, (z0, z1) in enumerate(((0, 12), (12, 24), (24, 29))):
        f = a * ap(t, on + 0.2 + y * 0.2)
        x0, x1 = X(z0), X(z1) - (PW - BW)
        line(c, x0, 916, x1, 916, GREEN, f, 5)
        l = f"Year {y + 1}: {D['rec_rate'][y]:.0%} recover" if y < 2 else f"Year 3: {D['rec_rate'][y]:.0%}"
        txt(c, l, (x0 + x1) / 2, 958, "s", 30, GREEN, f, 0.5)
    txt(c, "new claims", XQ, BQ - QUE[4][0] * KQ - 26, "s", 30, WHITE, a * ap(t, new))


T0 = D["T0"]  # the month that is taken apart: twenty years on, for 100,000 policies
V = {k: 1e5 * v[T0] for k, v in G.items()}
STEPS = [  # cell, what it is, value, colour, when it is said
    (
        f"premiums({T0})",
        f"{V['act']:,.0f} active policies × £{D['prem_pp'][T0 // 12]:.2f}",
        gbp(V["prem"]),
        AMBER,
        ("month", "and pay their"),
    ),
    (f"pols_death_active({T0})", "deaths among the active", f"{V['dead']:.2f}", RED, ("steps", "A few of")),
    (f"pols_lapse({T0})", "4% a year, active policies only", f"{V['lapse']:.2f}", PINK, ("steps", "more of them")),
    (f"pols_inception({T0})", "claims that start", f"{V['start']:.2f}", BLUE, ("steps", "and nineteen")),
    (f"pols_recovery({T0})", "back to the active", f"{V['rec']:.2f}", GREEN, ("steps", "thirteen")),
    (f"pols_death_sick({T0})", "deaths among those in claim", f"{V['dead_sick']:.2f}", RED, ("steps", "and two die")),
    (
        f"claims({T0})",
        f"{V['paid']:,.0f} still in claim × £{D['ben_pp'][T0 // 12]:,.2f}",
        gbp(-V["ben"]),
        BLUE,
        ("steps", "Everyone still"),
    ),
    (
        f"expenses({T0})",
        "running the policies, and handling the claims",
        gbp(-V["exp"]),
        MUTED,
        ("steps", "Costs come"),
    ),
]
_r = np.random.default_rng(8)
SQ = np.array([(1169 + k % 100 * 6.55, 288 + k // 100 * 6.55) for k in range(10000)])  # one dot for ten policies
GO = _r.permutation(10000) / 10000  # when each dot leaves, in the order of their shares
NA, NS = round(V["act"] / 10), round(V["sick"] / 10)
STAY = np.argsort(-GO)[: NA + NS]  # the last ones are still there after twenty years
STAY = STAY[np.lexsort((STAY // 100, STAY // 100 >= 90))]
SEAT = np.array(
    [(1169 + k % 100 * 6.55, 356 + k // 100 * 6.55) for k in range(NA)]
    + [(1186 + k % 20 * 6.55, 756 + k // 20 * 6.55) for k in range(NS)]
)


def dots(c, xy, z, col, a):
    """many round dots at once, z = their diameter"""
    if a > 0.004 and len(xy):
        mode = skia.Canvas.PointMode.kPoints_PointMode
        c.drawPoints(mode, [skia.Point(float(x), float(y)) for x, y in xy], pt(col, a, z, True))


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    tak, yrs, act, sick = T("Take a"), T("twenty years", -0.1), T("About thirty-four", -0.1), T("Eight hundred", -0.1)
    txt(c, f"Projection[1], t = {T0}, × 100,000 policies", 1824, 96, "m", 27, MUTED, a * ap(t, yrs), 1)
    on = [at(*s[4], -0.1) for s in STEPS] + [at("steps", "and the month is", -0.1)]
    for i, (n, l, v, col, _) in enumerate(STEPS):
        h = P(t, on[i], on[i] + 0.3)
        now = h * (1 - P(t, on[i + 1], on[i + 1] + 0.4))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.36, 1, h)
        y = 226 + i * 91
        card(c, 96, y, 1020, 80, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * now))
        circ(c, 140, y + 40, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 140, y + 49, "s", 25, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 184, y + 35, "M", 26, WHITE, f)
        txt(c, l, 184, y + 65, "r", 23, SOFT, f)
        txt(c, v, 1090, y + 54, "b", 40, SOFT if col == MUTED else col, f * h, 1)
    # a hundred thousand policies, and who is left of them
    f = a * ap(t, tak)
    txt(c, "100,000 policies at 35", 1164, 262, "s", 30, SOFT, f * (1 - P(t, act - 0.7, act - 0.45)))
    txt(c, f"After 20 years: {V['act'] + V['sick']:,.0f} left", 1164, 262, "s", 30, WHITE, a * ap(t, act - 0.4))
    for y, h, col, l, n, s in (
        (284, 308, TEAL, "Active", V["act"], act),
        (694, 100, BLUE, "In claim", V["sick"], sick),
    ):
        f = a * ap(t, s - 0.3)
        card(c, 1158, y, 666, h, col, f, 16, mix(INK, col, 0.07))
        txt(c, l, 1182, y + 44, "s", 30, col, f)
        txt(c, f"{n:,.0f}", 1804, y + 50, "b", 44, WHITE, a * ap(t, s), 1)
    gone = P(t, yrs, yrs + 1.3) * (1 - (NA + NS) / 10000)
    move = io(P(t, act - 0.5, act + 0.4))
    there, off = ap(t, tak, 0.6), 1 - P(t, act - 0.6, act - 0.2)
    if move <= 0:
        dots(c, SQ[GO >= gone], 4.9, TEAL, a * there)
    dots(c, SQ[GO < gone], 3.2, DIM, a * off * 0.8)
    if move > 0:
        xy = lerp(SQ[STAY], SEAT, move)
        dots(c, xy[:NA], 4.9, TEAL, a)
        dots(c, xy[NA:], 4.9, mix(TEAL, BLUE, move), a)
    # those who move: dots that swell, and numbers
    d1, lp, st, rc, d2 = on[1:6]
    for x, y, l, col, s in (
        (1330, 306, f"{V['dead']:.0f} die", RED, d1),
        (1442, 306, f"{V['lapse']:.0f} lapse", PINK, lp),
        (1330, 716, f"{V['dead_sick']:.0f} die", RED, d2),
    ):
        f = a * ap(t, s)
        w = tw(l, "s", 25) + 30
        rect(c, x, y, w, 38, mix(INK, col, 0.22), f, 19)
        rect(c, x, y, w, 38, col, f, 19, 2)
        txt(c, l, x + w / 2, y + 28, "s", 25, WHITE, f, 0.5)
    for x, y0, y1, l, col, s in (
        (1240, 600, 686, f"{V['start']:.0f} start a claim", BLUE, st),
        (1590, 686, 600, f"{V['rec']:.0f} recover", GREEN, rc),
    ):
        f = a * ap(t, s, 0.3)
        arrow(c, x, y0, x, y1, col, f, 6, io(P(t, s, s + 0.5)))
        txt(c, l, x + 24, 654, "s", 30, col, f)
    _g = np.random.default_rng(3)
    for m, col, s in ((2, RED, d1), (12, PINK, lp), (2, BLUE, st)):
        for k in _g.choice(NA, m, replace=False):
            e = ap(t, s, 0.3) * (1 - P(t, s + 0.5, s + 1.1))
            circ(c, *SEAT[k], 3 + 5 * e, col, a * (t > s))
    circ(c, *SEAT[NA + 47], 3 + 5 * ap(t, rc, 0.3) * (1 - P(t, rc + 0.5, rc + 1.1)), GREEN, a * (t > rc))
    # the month's money, to scale
    x0, k = 1236, 588 / (V["ben"] + V["exp"])
    txt(c, "In", 1222, 877, "s", 27, SOFT, a * ap(t, on[0]), 1)
    rect(c, x0, 850, V["prem"] * k * out(P(t, on[0], on[0] + 0.7)), 36, AMBER, a, 7)
    txt(c, "Out", 1222, 923, "s", 27, SOFT, a * ap(t, on[6]), 1)
    rect(c, x0, 896, (V["ben"] * k - 3) * out(P(t, on[6], on[6] + 0.7)), 36, BLUE, a, 7)
    rect(c, x0 + V["ben"] * k, 896, V["exp"] * k * out(P(t, on[7], on[7] + 0.5)), 36, MUTED, a, 7)
    f = a * ap(t, on[8])
    line(c, x0 + V["prem"] * k, 842, x0 + V["prem"] * k, 938, WHITE, f, 2.5, [7, 7])
    txt(c, "the month’s net cash flow", 1164, 832, "s", 27, SOFT, f)
    txt(c, gbp(V["net"]), 1824, 834, "b", 38, WHITE, f, 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    txt(c, "Projection[1], × 100,000 policies", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    nx, s0, s1, stop, every = (
        T("The next month", 0.2),
        T("And so it goes", 0.1),
        T("sixty months", 0.3),
        T("all cover ends", -0.1),
        T("and every claim"),
    )
    s = T0 + (N - 7 - T0) * io(P(t, s0, s1)) ** 1.4
    last = min(N - 1, int(s) + 6) if t > s0 else T0 + int(P(t, nx, nx + 0.1))
    cols = [
        ("t", 158, WHITE),
        ("age", 232, SOFT),
        ("active", 370, TEAL),
        ("in claim", 500, BLUE),
        ("die", 606, RED),
        ("lapse", 726, PINK),
        ("start", 836, BLUE),
        ("recover", 964, GREEN),
        ("net cash flow", 1186, WHITE),
    ]
    card(c, 96, 226, 1130, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1210, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1130, 630))
    for i in range(max(T0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == T0 else ap(t, nx + 0.1 + min(i - T0 - 1, 6) * 0.2))
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1114, RH, (28, 44, 70), vis * 0.5, 8)
        g = {k: 1e5 * v[i] for k, v in G.items()}
        for (n, x, col), v in zip(
            cols,
            (
                f"{i}",
                str(START + i // 12),
                f"{g['act']:,.0f}",
                f"{g['sick']:,.0f}",
                f"{g['dead'] + g['dead_sick']:.2f}",
                f"{g['lapse']:.2f}",
                f"{g['start']:.2f}",
                f"{g['rec']:.2f}",
                gbp(g["net"]),
            ),
        ):
            txt(c, v, x, y + 4, "M" if n in ("active", "in claim") else "m", 24, col, vis, 1)
    for i in range(T0, T0 + 4):  # what is left at the end of a month opens the next one
        e = P(t, nx - 0.1 + (i - T0) * 0.35, nx + 0.35 + (i - T0) * 0.35)
        y = Y + (i - s) * RH + 52
        if y > 200:
            path = [(974, y - 4), (984, y - 4), (984, y + 24), (388, y + 24), (388, y + RH - 4), (378, y + RH - 4)]
            poly(c, path, TEAL, a * 0.9, 3, e)
    y = Y + (N - s) * RH + 10  # under the last month
    f = a * ap(t, stop)
    rect(c, 104, y + 2, 1114, 60, mix(INK, WHITE, 0.12), f, 10)
    txt(c, "Age 65: all cover ends", 661, y + 43, "s", 31, WHITE, f, 0.5)
    c.restore()
    X = lambda i: 1384 + i / N * 430
    e = a * ap(t, t0 + 0.4)
    txt(c, f"{last + 1}", 1824, 310, "b", 96, WHITE, e, 1)
    txt(c, "months calculated", 1824, 352, "r", 28, MUTED, e, 1)
    idx = list(range(0, last, 4)) + [last]
    for k, l, col, b, h, top, grid in (
        ("act", "Active", TEAL, 636, 212, 1e5, (50000, 100000)),
        ("sick", "In claim", BLUE, 900, 176, 1300, (500, 1000)),
    ):
        F_ = lambda v: b - v * h / top
        line(c, 1384, b, 1824, b, MUTED, e, 2)
        for v in grid:
            line(c, 1384, F_(v), 1824, F_(v), LINE, e, 1.5)
            txt(c, f"{v:,}", 1372, F_(v) + 8, "r", 22, MUTED, e, 1)
        L = [(X(i), F_(1e5 * G[k][i])) for i in idx]
        area(c, L, [(x, b) for x, _ in L], col, e * 0.28)
        poly(c, L, col, e, 5)
        circ(c, *L[-1], 9, col, e)
        cut = stop if k == "act" else every
        line(c, X(N), F_(1e5 * G[k][N - 1]), X(N), b, col, a * (t > cut), 5) if t > cut else None
        txt(
            c,
            l,
            1400 if k == "sick" else 1804,
            b - h + (26 if k == "sick" else 36),
            "s",
            30,
            col,
            e,
            0 if k == "sick" else 1,
        )
    for g in range(START, END + 1, 10):
        txt(c, str(g), X((g - START) * 12), 936, "r", 24, MUTED, e, 0.5)
    txt(c, "age", 1352, 936, "r", 24, MUTED, e, 1)
    f = a * ap(t, stop)
    line(c, X(N), 404, X(N), 904, WHITE, f * 0.8, 3, [9, 9])


# ---------- the results ----------
def _fates(seed=22041, K=1000):
    """What happens to each of a thousand policies, following the model's expected counts.

    A policy moves whenever an expected count, times a thousand, rounds up by one more. Who moves is drawn at random, and
    among the claims by their chance of a recovery. 22041 is a seed for which the claims also split as the model's do:
    25, 10, 9 and 12 of them last for less than one year, two years, five years, and longer.
    Returns {policy: (month, how it ends)} and the claims as [policy, month of the start, month of the end, how it ends].
    """
    rng = np.random.default_rng(seed)
    cum = {k: np.round(np.cumsum(G[k]) * K).astype(int) for k in ("start", "rec", "dead", "dead_sick", "lapse")}
    chance = [1 - (1 - r) ** (1 / 12) for r in D["rec_rate"]]
    act, sick, gone, claims = list(rng.permutation(K)), [], {}, []
    done = dict.fromkeys(cum, 0)
    for m in range(N):
        while done["rec"] < cum["rec"][m] and sick:
            w = np.array([chance[min((m - claims[j][1] - 1) // 12, 9)] for j in sick])
            j = sick.pop(rng.choice(len(sick), p=w / w.sum()))
            claims[j][2:] = [m, "rec"]
            act.insert(rng.integers(len(act) + 1), claims[j][0])
            done["rec"] += 1
        while done["dead_sick"] < cum["dead_sick"][m] and sick:
            j = sick.pop(rng.integers(len(sick)))
            claims[j][2:] = [m, "dead"]
            gone[claims[j][0]] = (m, "dead")
            done["dead_sick"] += 1
        for k in ("dead", "lapse"):
            while done[k] < cum[k][m]:
                gone[act.pop()] = (m, k)
                done[k] += 1
        while done["start"] < cum["start"][m]:
            claims.append([act.pop(), m, N, "end"])
            sick.append(len(claims) - 1)
            done["start"] += 1
    return gone, claims


GONE, CLAIM = _fates()
HOW = {k: sum(v[3] == k for v in CLAIM) for k in ("rec", "dead", "end")}
assert HOW == {"rec": 38, "dead": 6, "end": 12}
PAID_TO_65 = {v[0] for v in CLAIM if v[3] == "end"}
FATE = [
    sorted((i for i, v in GONE.items() if v[1] == "lapse"), key=lambda i: GONE[i][0]),
    sorted((i for i, v in GONE.items() if v[1] == "dead"), key=lambda i: GONE[i][0]),
    sorted((i for i in range(1000) if i not in GONE), key=lambda i: i not in PAID_TO_65),
]
assert [len(v) for v in FATE] == [725, 60, 215]
COLX = (106, 726, 826)  # where the three groups stand when the dots are sorted, 25 to a column
PLACE = {i: (COLX[k] + j // 25 * 20, 378 + j % 25 * 22) for k, v in enumerate(FATE) for j, i in enumerate(v)}
ILL = {}  # the claims of each policy
for _p, _s, _e, _h in CLAIM:
    ILL.setdefault(_p, []).append((_s, _e, _h))


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("fates", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    run, end, lap, died, way, claim, rec, last = (
        at("thousand", "follow a"),
        T("By sixty-five", -0.1),
        T("seven hundred", -0.1),
        T("and sixty people", -0.1),
        T("Along the way"),
        T("fifty-six", -0.1),
        T("Thirty-eight", -0.1),
        T("Twelve"),
    )
    mi = N * P(t, run, end - 0.1) ** 1.25  # the clock runs while the narrator waits
    srt = io(P(t, end + 0.1, end + 1.2))
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(START + int(mi) // 12), 1824, 146, "b", 72, WHITE, q, 1)
    told = P(t, way - 0.2, way + 0.3)  # then the claims are the subject
    for i in range(1000):
        x0, y0 = 106 + i % 40 * 22.5, 378 + i // 40 * 22
        x, y = lerp(x0, PLACE[i][0], srt), lerp(y0, PLACE[i][1], srt)
        col, z, al = TEAL, 7.2, 1
        for s, e, h in ILL.get(i, ()):
            col = mix(col, BLUE, P(mi, s, s + 2) * (1 - P(mi, e, e + 2) * (h == "rec")))
        if i in GONE:
            m, h = GONE[i]
            g = clamp((mi - m) / 14)
            col, al = mix(col, PINK if h == "lapse" else RED, P(g, 0, 0.15)), lerp(1, 0.6, g)
            al = lerp(al, 1, srt * ap(t, lap if h == "lapse" else died))
        e = a * ap(t, t0 + 0.15 + (i % 40 + i // 40) * 0.01, 0.35)
        circ(c, x, y, z, col, e * al * lerp(1, 0.45, told))
    for k, (x, col, l, s) in enumerate(
        ((100, PINK, "lapsed", lap), (720, RED, "died", died), (820, TEAL, "reach 65", died + 0.5))
    ):
        n = sum(GONE[i][0] < mi for i in FATE[k]) if k < 2 else 215
        f = q * lerp(1, 0.5, told) * (1 if k < 2 else ap(t, s))
        txt(c, str(n), x, 300, "b", 58, col, f)
        txt(c, l, x, 340, "r", 26, SOFT, f)
    # the claims, one line each, from the age when they start to the age when they end
    X = lambda m: 1100 + m / N * 700
    Y = lambda j: 382 + j * 9.6
    f = q * lerp(0.75, 1, told)
    for g in range(START, END + 1, 5):
        x = X((g - START) * 12)
        line(c, x, 370, x, 916, LINE, f, 1.5)
        txt(c, str(g), x, 950, "r", 25, MUTED, f, 0.5)
    txt(c, "age", 1060, 950, "r", 25, MUTED, f, 1)
    if mi < N:
        line(c, X(mi), 370, X(mi), 916, WHITE, q * 0.6, 2.5)
    for j, (_, s, e, h) in enumerate(CLAIM):
        if mi <= s:
            continue
        al = f
        al *= lerp(1, 0.25, P(t, rec, rec + 0.3) * (1 - P(t, last - 0.3, last))) if h != "rec" else 1
        al *= lerp(1, 0.25, P(t, last, last + 0.3)) if h != "end" else 1
        line(c, X(s), Y(j), X(min(e, mi)), Y(j), BLUE, al, 5.5)
        if mi >= e:
            col = {"rec": GREEN, "dead": RED, "end": WHITE}[h]
            circ(c, X(e), Y(j), 5.5 if h == "dead" else 5.5 + 1.5 * ap(t, rec if h == "rec" else last), col, al)
    begun = sum(v[1] < mi for v in CLAIM)
    txt(c, str(begun), 1094, 300, "b", 58, BLUE, f)
    txt(c, "claims", 1094, 340, "r", 26, SOFT, f)
    for x, n, l, col, s in (
        (1290, HOW["rec"], "recover", GREEN, rec),
        (1452, HOW["dead"], "die", RED, rec + 0.9),
        (1566, HOW["end"], "still paid at 65", WHITE, last),
    ):
        f = a * ap(t, s)
        txt(c, str(n), x, 300, "b", 58, col, f)
        txt(c, l, x, 340, "r", 26, SOFT, f)
    txt(
        c,
        "Whole policies that follow the model’s expected numbers. Who they are is drawn at random.",
        96,
        984,
        "r",
        22,
        MUTED,
        q,
    )


BAND = [  # the claims by how long they last, and what they receive
    (l, sum(D["claims"][i:j]), sum(D["money"][i:j]))
    for l, i, j in (
        ("over within a year", 0, 12),
        ("1 to 2 years", 12, 24),
        ("2 to 5 years", 24, 60),
        ("5 years or more", 60, N),
    )
]


def s_money(c, t, a, t0):
    T = lambda w, d=0: at("money", w, d)
    head(c, t, a, t0, "The results", "Which claims cost the most?")
    q = a * ap(t, t0 + 0.2)
    half, five, one, most = T("Almost half"), T("and take just"), T("One in five"), T("Those take")
    W_, y0, y1, h = 1728, 318, 716, 118
    txt(c, "The claims", 96, 290, "s", 32, WHITE, q)
    txt(c, "56 for every 1,000 policies", 1824, 290, "r", 28, SOFT, q, 1)
    nc, nm = sum(v[1] for v in BAND), sum(v[2] for v in BAND)
    grow = io(P(t, t0 + 0.3, t0 + 1.5)) * W_
    xc = xm = 96
    on = (five, most - 0.7, most - 0.45, most)  # when the money of each group runs down
    for k, (l, n, m) in enumerate(BAND):
        wc, wm = W_ * n / nc, W_ * m / nm
        # the group that is talked about stands out
        f = q * lerp(1, 0.4, max(P(t, half, half + 0.3) * (1 - P(t, one - 0.3, one)) * (k != 0), 0))
        f *= lerp(1, 0.4, P(t, one, one + 0.3) * (1 - P(t, most + 0.9, most + 1.3)) * (k != 3))
        vis = clamp(grow - (xc - 96), 0, wc)
        rect(c, xc, y0, vis - 4, h, TINT[k], f, 8)
        if vis > wc - 1:
            txt(c, f"{n / nc:.0%}", xc + 22, y0 + 60, "b", 54, INK, f * ap(t, t0 + 1.0 + k * 0.1))
            txt(c, l, xc + 22, y0 + 98, "s", 27, INK, f * ap(t, t0 + 1.0 + k * 0.1))
        e = io(P(t, on[k], on[k] + 0.9))
        if e > 0:
            c.save()
            c.clipRect(skia.Rect.MakeXYWH(0, y0 + h, W, (y1 - y0 - h) * e))
            p = skia.Path()
            ya, yb = y0 + h + 3, y1 - 3
            ym = (ya + yb) / 2
            p.moveTo(xc, ya)
            p.cubicTo(xc, ym, xm, ym, xm, yb)
            p.lineTo(xm + wm - 4, yb)
            p.cubicTo(xm + wm - 4, ym, xc + wc - 4, ym, xc + wc - 4, ya)
            p.close()
            c.drawPath(p, pt(TINT[k], f * 0.34))
            c.restore()
            g = f * P(t, on[k] + 0.6, on[k] + 0.9)
            rect(c, xm, y1, wm - 4, h, TINT[k], g, 8)
            z = 42 if wm < 200 else 54 if k < 3 else 84
            txt(c, f"{m / nm:.0%}", xm + wm / 2 - 2, y1 + 59 + z * 0.36, "b", z, INK, g, 0.5)
            txt(c, gbp(round(m / n, -3)), xm + wm / 2 - 2, y1 + h + 36, "s", 24, SOFT, g, 0.5)
        xc, xm = xc + wc, xm + wm
    f = a * ap(t, five + 0.3)
    txt(c, "The money they receive", 96, y1 + h + 90, "s", 32, WHITE, f)
    txt(c, "on average for each claim", 1824, y1 + h + 36, "r", 25, SOFT, f, 1)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    prem, few, more, climb, nine, turn, early = (
        T("Premium income"),
        T("fewer people", -0.1),
        T("but each", 0.1),
        T("The claims climb"),
        T("For nineteen", -0.1),
        T("Then it turns", 0.1),
        T("and the early"),
    )
    X0, BW, Z, K = 196, 40, 486, 0.52
    X = lambda i: X0 + i * BW
    line(c, X0, Z, X(30), Z, MUTED, q, 2)
    for v in (400, 200, -200, -400, -600):
        line(c, X(6) if v < -300 else X0, Z - v * K, X(30), Z - v * K, LINE, q, 1.2)  # leaves room for the key
        txt(c, gbp(v), X0 - 14, Z - v * K + 8, "r", 24, MUTED, q, 1)
    txt(c, "£0", X0 - 14, Z + 8, "r", 24, MUTED, q, 1)
    for i in range(30):
        g = lambda s: out(P(t, s + i * 0.05, s + i * 0.05 + 0.5))
        x, w = X(i) + 4, BW - 8
        v = YR["prem"][i] * K * g(prem)
        rect(c, x, Z - v, w, v, AMBER, a, 4)
        v = YR["ben"][i] * K * g(climb)
        rect(c, x, Z + 2, w, v, BLUE, a, 4)
        u = YR["exp"][i] * K * g(climb)
        rect(c, x, Z + 3 + v, w, u, MUTED, a, 4)
    for k, (l, col, s) in enumerate((("Premiums", AMBER, prem), ("Claims", BLUE, climb), ("Costs", MUTED, climb))):
        f = a * ap(t, s)
        rect(c, 212, 718 + k * 44, 24, 24, col, f, 6)
        txt(c, l, 252, 740 + k * 44, "s", 29, WHITE, f)
    f = a * ap(t, nine)
    line(c, 210, 862, 240, 862, WHITE, f, 5)
    txt(c, "Net", 252, 872, "s", 29, WHITE, f)
    nt = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(30)]
    e = 18 / 29 * io(P(t, nine, nine + 1.4)) + 11 / 29 * io(P(t, turn, turn + 1.0))
    poly(c, nt, INK, a, 11, e)
    poly(c, nt, WHITE, a, 5, e)
    f = a * ap(t, nine + 0.2)
    line(c, X(19), 262, X(19), 900, WHITE, f * 0.7, 2.5, [9, 9])
    txt(c, "19 years: more comes in", X(19) - 16, 890, "s", 28, WHITE, f, 1)
    txt(c, "11 years: more goes out", X(19) + 16, 890, "s", 28, WHITE, a * ap(t, turn))
    for g in range(START, END, 5):
        txt(c, str(g), X(g - START) + BW / 2, 940, "r", 25, MUTED, q, 0.5)
    txt(c, "age", X0 - 14, 940, "r", 25, MUTED, q, 1)
    # who pays the premiums
    f = a * ap(t, few - 0.2)
    card(c, 1440, 226, 384, 330, AMBER, f, 20)
    txt(c, "Of 1,000 policies", 1470, 276, "s", 30, WHITE, f)
    for k, (g, s1, s2) in enumerate(((START, few - 0.1, few - 0.1), (END - 1, few + 0.4, more))):
        i = g - START
        y = 300 + k * 124
        line(c, 1470, y, 1794, y, LINE, f, 2)
        txt(c, f"at {g}", 1470, y + 46, "r", 28, SOFT, a * ap(t, s1))
        n = f"{1000 * G['act'][12 * i]:,.0f}"
        txt(c, n, 1470, y + 98, "b", 48, TEAL, a * ap(t, s1))
        txt(c, "pay", 1470 + tw(n, "b", 48) + 14, y + 98, "r", 28, SOFT, a * ap(t, s1))
        txt(c, gbp(D["prem_pp"][i]), 1794, y + 98, "b", 48, AMBER, a * ap(t, s2), 1)
        txt(c, "a month", 1794, y + 46, "r", 28, SOFT, a * ap(t, s2), 1)
    # and what is left over
    f = a * ap(t, nine)
    card(c, 1440, 580, 384, 366, LINE, f, 20)
    txt(c, "Net, for one policy", 1470, 630, "s", 30, WHITE, f)
    for k, (l, v, s) in enumerate(
        (
            ("years 1 to 19", sum(YR["net"][:19]), nine + 0.4),
            ("years 20 to 30", sum(YR["net"][19:]), turn + 0.4),
            ("in all", sum(YR["net"]), early + 1.6),
        )
    ):
        f = a * ap(t, s)
        y = 654 + k * 94
        line(c, 1470, y, 1794, y, LINE if k < 2 else SOFT, f, 2)
        txt(c, l, 1470, y + 58, "r", 25, SOFT, f)
        txt(c, ("+" if v > 0 else "") + gbp(v), 1794, y + 61, "b", 38, WHITE, f, 1)
    bend(c, (X(7), Z - 236), (X(25), Z - 176), 62, WHITE, a * ap(t, early, 0.3), 5, io(P(t, early, early + 1.2)))
    txt(c, "Expected amounts for one policy in each year, undiscounted", 96, 984, "r", 22, MUTED, q)


def s_dial(c, t, a, t0):
    T = lambda w, d=0: at("dial", w, d)
    head(c, t, a, t0, "The results", "And in a recession?")
    q = a * ap(t, t0 + 0.2)
    more, slow, dial, turn, cost, loss = (
        T("more claims", -0.1),
        T("slower recoveries", -0.1),
        T("The model has"),
        T("Turn it up"),
        T("the claims cost", -0.1),
        T("turns into a loss", -0.3),
    )
    u = io(P(t, turn, turn + 0.9))
    v = lerp(*D["cycle"], u)
    # a slump, and what the insurer fears
    down, left = io(P(t, dial - 0.4, dial + 0.05)), io(P(t, dial - 0.2, dial + 0.5))
    f = a * (1 - P(t, dial - 0.4, dial - 0.1))
    slump = lambda w: 452 - 210 * w - 11 * math.sin(15 * w) + 285 * io((w - 0.5) / 0.27) - 80 * max(0, w - 0.8)
    L = [(400 + 1120 * i / 80, slump(i / 80)) for i in range(81)]
    e = io(P(t, t0 + 0.2, t0 + 2.0))
    line(c, 400, 612, 1520, 612, MUTED, q * f, 2.5)
    k = int(80 * e) + 1
    area(c, L[:k], [(x, 612) for x, _ in L[:k]], WHITE, f * 0.1)
    poly(c, L, WHITE, f, 7, e)
    txt(c, "the economy", 416, 392, "s", 32, SOFT, f * ap(t, t0 + 0.5))
    # the dial
    cx, cy, r = 388, 456, 122
    f = a * ap(t, dial)
    card(c, 96, 226, 584, 712, LINE, f, 20)
    ang = lambda w: math.radians(-90 + (w - 1) * 550)
    for k in range(-2, 3):
        w, on = 1 + k / 10, abs(v - 1 - k / 10) < 0.05
        x, y = math.cos(ang(w)), math.sin(ang(w))
        col = WHITE if on else MUTED
        line(c, cx + (r + 16) * x, cy + (r + 16) * y, cx + (r + 32) * x, cy + (r + 32) * y, col, f, 4)
        txt(c, f"{w:.1f}", cx + (r + 66) * x, cy + (r + 66) * y + 11, "b" if on else "r", 32, col, f, 0.5)
    circ(c, cx, cy, r, mix(PANEL, WHITE, 0.12), f)
    circ(c, cx, cy, r, AMBER, f, 5)
    x, y = math.cos(ang(v)), math.sin(ang(v))
    line(c, cx + 40 * x, cy + 40 * y, cx + (r - 18) * x, cy + (r - 18) * y, AMBER, f, 12)
    txt(c, "cycle_factor", cx, 636, "M", 32, AMBER, f, 0.5)
    for x0, y1, l, sign, col, s, d in (
        (420, 678, "claims that start", "×", BLUE, more, -1),
        (976, 808, "recoveries", "÷", GREEN, slow, 1),
    ):
        f = a * ap(t, s)
        x, y = lerp(x0, 126, left), lerp(672, y1, down)
        rect(c, x, y, 524, 108, mix(INK, col, 0.1), f, 14)
        rect(c, x, y, 524, 108, col, f, 14, 2.5)
        arrow(c, x + 46, y + 54 - 26 * d, x + 46, y + 54 + 26 * d, col, f, 8)
        txt(c, l, x + 86, y + 66, "s", 34, WHITE, f)
        n = f"{sign} {v:.2f}".rstrip("0") if v > 1.001 else f"{sign} 1.0"
        txt(c, n, x + 500, y + 68, "b", 42, col, a * ap(t, dial + 0.4), 1)
    # what it does to the policy's money
    base, K = 908, 0.0512
    line(c, 742, base + 2, 1824, base + 2, MUTED, a * ap(t, dial), 2.5)
    for p, (x, d, l, s) in enumerate(
        ((762, D["total"][0], "As shipped: 1.0", dial + 0.2), (1316, D["total"][1], "Recession: 1.1", turn + 0.5))
    ):
        f = a * ap(t, s)
        txt(c, l, x, 262, "b", 36, WHITE, f)
        h, h1, h2 = (d[k] * K for k in ("prem", "ben", "exp"))
        top, s3 = base - h, s + 0.9 if p == 0 else loss
        g = a * ap(t, s3)  # the difference, under the bars
        line(c, x, top, x + 428, top, WHITE, g, 2.5, [8, 8])
        e = out(P(t, s + 0.1, s + 0.8))
        rect(c, x, base - h * e, 196, h * e, AMBER, a, 8)
        f = a * ap(t, s + 0.5)  # the words come once the bar is there
        txt(c, "Premiums", x + 98, top + 44, "s", 29, INK, f, 0.5)
        txt(c, gbp(d["prem"]), x + 98, top + 88, "b", 40, INK, f, 0.5)
        s2 = s + 0.2 if p == 0 else cost
        e = out(P(t, s2, s2 + 0.8))
        f = a * ap(t, s2 + 0.45)
        rect(c, x + 208, base - h1 * e, 196, h1 * e, BLUE, a, 8)
        rect(c, x + 208, base - (h1 + h2) * e - 2, 196, h2 * e, MUTED, a, 8)
        txt(c, "Claims", x + 306, base - h1 + 44, "s", 29, INK, f, 0.5)
        txt(c, gbp(d["ben"]), x + 306, base - h1 + 88, "b", 40, INK, f, 0.5)
        txt(c, f"Costs {gbp(d['exp'])}", x + 306, base - h1 - h2 / 2 + 8, "s", 26, INK, f, 0.5)
        if p:
            k = d["ben"] / D["total"][0]["ben"] - 1
            txt(c, f"+{k:.0%}", x + 306, base - h1 + 170, "b", 62, INK, a * ap(t, cost + 0.5), 0.5)
        yb = base - h1 - h2
        line(c, x + 428, top, x + 428, yb, WHITE, g, 7)
        txt(c, "margin" if d["net"] > 0 else "loss", x + 404, min(top, yb) - 62, "r", 28, SOFT, g, 1)
        txt(c, gbp(d["net"]), x + 404, min(top, yb) - 20, "b", 44, WHITE, g, 1)
    txt(
        c,
        "Expected amounts for one policy until 65, undiscounted. uklib ships the model with 1.0, and 1.1 was set for this video.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, dial),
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
            ("IP_UK_S", "the model", "the model"),
            ("product-spec.md", "its specification", "its specification"),
            ("sources.md", "its sources", "and its sources"),
        )
    ):
        v = ap(t, at("end", w_, -0.1))
        x = 420 + i * 370
        card(c, x, 664 + 16 * (1 - v), 340, 120, TEAL, a * v, 14, INK)
        txt(c, n, x + 170, 714 + 16 * (1 - v), "M", 28, WHITE, a * v, 0.5)
        txt(c, l, x + 170, 754 + 16 * (1 - v), "r", 25, MUTED, a * v, 0.5)
    v = ap(t, at("end", "in uklib"))
    txt(c, "uklib/products/income_protection", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "price"), ("The model", "model", "repeat"), ("The results", "thousand", "dial")],
)
