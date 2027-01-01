"""Occupational Disability explainer: the product, and the BU_DE_S model of delib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold=dict(states=0.9, fates=0.3, money=0.5, cash=0.7, whatif=1.5))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premiums, teal active policies and work that can be done, blue claims and what
# they are paid, green recovery, lime the help with a new start, red death, pink a policy that is cancelled, grey costs.
# A plaster marks an illness or injury.
D = film.data
G = D["G"]  # model point 1: a woman of 30 with an office job, 1,500 euros a month to 67; one value per policy month
N, START, END = D["n"], D["age"], D["end"]
BEN, TOP, PAYS = D["benefit"], D["top"], D["pays"]  # euros a month: the benefit, the highest premium, and what she pays
YEARS = N // 12
SKIN = (246, 196, 164)
SKY = mix(BLUE, WHITE, 0.4)


def eur(v, d=0):
    return f"{'−' if round(v, d) < 0 else ''}€{abs(v):,.{d}f}"


def note(c, s, a):
    """a small remark at the foot of the picture"""
    txt(c, s, 96, 984, "r", 22, MUTED, a)


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def dashbox(c, x, y, w, h, col, a, r=14, sw=3, dash=(14, 11)):
    if a > 0.004 and w > 0 and h > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, dash))


def stripes(c, x, y, w, h, col, a, r=10, fill=0.28):
    """a box with diagonal lines: what is lost, or not charged"""
    if a < 0.004 or w < 1 or h < 1:
        return
    rect(c, x, y, w, h, mix(INK, col, fill), a, r)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), True)
    k = 0
    while k < w + h:
        line(c, x + k, y, x + k - h, y + h, col, a * 0.42, 2)
        k += 24
    c.restore()


def person(c, x, y, s, col, a=1.0):
    """a head and shoulders, s = shoulder width, (x, y) = middle of the figure"""
    if a < 0.004:
        return
    circ(c, x, y - 0.42 * s, 0.27 * s, col, a)
    p = skia.Path()
    p.moveTo(x - 0.5 * s, y + 0.62 * s)
    p.lineTo(x - 0.5 * s, y + 0.4 * s)
    p.cubicTo(x - 0.5 * s, y - 0.2 * s, x + 0.5 * s, y - 0.2 * s, x + 0.5 * s, y + 0.4 * s)
    p.lineTo(x + 0.5 * s, y + 0.62 * s)
    p.close()
    c.drawPath(p, pt(col, a))


def half(c, x, y, r, col, a):
    """the upper half of a disc"""
    c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), 180, 180, True, pt(col, a))


def worker(c, x, y, s, job, col, a=1.0, tone=WHITE):
    """a person with a sign of what they do for a living"""
    if a < 0.004:
        return
    if a < 0.996:  # the parts overlap, so they fade as one
        c.saveLayerAlpha(skia.Rect.MakeXYWH(x - s, y - 1.2 * s, 2 * s, 2 * s), int(255 * a))
        worker(c, x, y, s, job, col, 1.0, tone)
        c.restore()
        return
    person(c, x, y, s, col, a)
    h = y - 0.42 * s  # the middle of the head
    if job == "office":  # a laptop
        rect(c, x - 0.37 * s, y + 0.15 * s, 0.74 * s, 0.47 * s, INK, a, 0.07 * s)
        rect(c, x - 0.32 * s, y + 0.2 * s, 0.64 * s, 0.42 * s, tone, a, 0.04 * s)
        circ(c, x, y + 0.4 * s, 0.05 * s, INK, a)
    elif job == "phone":  # a headset
        c.drawArc(skia.Rect.MakeXYWH(x - 0.33 * s, h - 0.33 * s, 0.66 * s, 0.66 * s), 180, 180, False, pt(tone, a, 0.06 * s))
        for i in (-1, 1):
            rect(c, x + 0.3 * s * i - 0.06 * s, h - 0.1 * s, 0.12 * s, 0.24 * s, tone, a, 0.05 * s)
        poly(c, [(x + 0.3 * s, h + 0.12 * s), (x + 0.24 * s, h + 0.24 * s), (x + 0.06 * s, h + 0.25 * s)], tone, a, 0.05 * s)
    elif job == "cap":
        rect(c, x - 0.33 * s, h - 0.13 * s, 0.84 * s, 0.12 * s, INK, a, 0.05 * s)
        half(c, x, h - 0.06 * s, 0.29 * s, tone, a)
        rect(c, x - 0.05 * s, h - 0.12 * s, 0.52 * s, 0.07 * s, tone, a, 0.035 * s)
    elif job in ("helmet", "vest"):
        rect(c, x - 0.43 * s, h - 0.14 * s, 0.86 * s, 0.14 * s, INK, a, 0.05 * s)
        half(c, x, h - 0.09 * s, 0.31 * s, tone, a)
        rect(c, x - 0.06 * s, h - 0.45 * s, 0.12 * s, 0.3 * s, tone, a, 0.05 * s)
        rect(c, x - 0.4 * s, h - 0.13 * s, 0.8 * s, 0.08 * s, tone, a, 0.04 * s)
        if job == "vest":  # with a safety vest
            for i in (-1, 1):
                rect(c, x + 0.24 * s * i - 0.05 * s, y + 0.06 * s, 0.1 * s, 0.56 * s, tone, a)
            rect(c, x - 0.5 * s, y + 0.36 * s, s, 0.09 * s, tone, a)
    elif job == "doctor":  # a cap and a mask
        half(c, x, h - 0.03 * s, 0.3 * s, tone, a)
        rect(c, x - 0.3 * s, h - 0.07 * s, 0.6 * s, 0.07 * s, tone, a, 0.03 * s)
        rect(c, x - 0.2 * s, h + 0.05 * s, 0.4 * s, 0.2 * s, tone, a, 0.07 * s)
    elif job == "cook":
        rect(c, x - 0.24 * s, h - 0.3 * s, 0.48 * s, 0.2 * s, tone, a)
        for i, r in ((-1, 0.16), (1, 0.16), (0, 0.19)):
            circ(c, x + 0.17 * s * i, h - 0.36 * s, r * s, tone, a)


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


def month_page(c, x, y, w, col, a):
    """a page of a calendar with a payment on it"""
    if a < 0.004:
        return
    h = w * 1.16
    rect(c, x, y, w, h, WHITE, a, w * 0.1)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, y, w, h * 0.24))
    rect(c, x, y, w, h, col, a, w * 0.1)
    c.restore()
    for i in (0.28, 0.72):
        rect(c, x + w * i - w * 0.035, y - h * 0.07, w * 0.07, h * 0.16, SOFT, a, w * 0.035)
    txt(c, "€", x + w / 2, y + h * 0.82, "b", w * 0.6, mix(col, INK, 0.25), a, 0.5)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
FOUR = ("helmet", "doctor", "office", "cook")


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    four, ill, pays = T("one in four", -0.2), T("too ill", 0.1), T("can pay them", 0.1)
    for i, job in enumerate(FOUR):
        f = a * ap(t, 0.5 + i * 0.13, 0.6)
        hit = ap(t, ill, 0.5) if i == 2 else 0
        x, y, s = 1130 + i * 196, 372, 150
        worker(c, x, y, s, job, mix(mix(MUTED, WHITE, 0.25), BLUE, hit), f * (1 if i == 2 else lerp(1, 0.55, ap(t, ill))))
        if i == 2:
            plaster(c, x + 50, y - 84, 84, a * ap(t, ill, 0.35))
            f = a * ap(t, four)
            txt(c, "1 in 4", x, y + 156, "b", 54, mix(WHITE, BLUE, hit), f, 0.5)
            line(c, x, y + 190, x, 656, BLUE, a * ap(t, pays) * 0.8, 4, [2, 12])
    for i in range(7):
        s = pays + i * 0.24
        v = ap(t, s, 0.4)
        month_page(c, 1052 + i * 111, 680 + 26 * (1 - v), 94, BLUE, a * v)
    txt(c, "a monthly income", 1434, 850, "s", 36, BLUE, a * ap(t, pays + 0.5), 0.5)
    v = ap(t, 0.35, 0.8)
    txt(c, "Germany", 104, 306 + 26 * (1 - v), "s", 48, AMBER, a * v)
    for i, s in enumerate(("Occupational", "Disability")):
        v = ap(t, 0.45 + i * 0.1, 0.8)
        txt(c, s, 95, 448 + i * 142 + 30 * (1 - v), "b", 140, WHITE, a * v)
    v = ap(t, 0.7, 0.8)
    txt(c, "Selbständige Berufsunfähigkeitsversicherung", 104, 660 + 20 * (1 - v), "r", 39, SOFT, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 766 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "delib · BU_DE_S", 104, 842 + 20 * (1 - v), "m", 32, MUTED, a * v)
    note(c, "1 in 4, at least once in a working life: German Association of Actuaries (DAV), 2021", a * ap(t, four + 0.3))


DAY = [("Computer work", 4, True), ("Meetings", 1.5, False), ("Phone calls", 1.5, False), ("Travel", 1, True)]


def s_job(c, t, a, t0):
    T = lambda w, d=0: at("job", w, d)
    head(c, t, a, t0, "What it is", "Insurance for her own job")
    she, desk, ill, gone, six, pays, other = (
        T("a woman", -0.1),
        T("who works", 0.1),
        T("illness", -0.1),
        T("takes away", -0.1),
        T("for six months", -0.1),
        T("the policy pays"),
        T("It doesn't matter", 0.1),
    )
    hit = ap(t, ill, 0.4)
    c.save()
    c.translate(408 * (1 - io(P(t, pays - 0.7, pays + 0.1))), 0)  # in the middle until the right half is needed
    f = a * ap(t, she)
    worker(c, 158, 302, 108, "office", mix(TEAL, BLUE, hit), f)
    plaster(c, 198, 246, 62, a * hit)
    txt(c, "Woman, 30", 248, 296, "b", 46, WHITE, f)
    txt(c, "works in an office", 248, 344, "r", 33, SOFT, a * ap(t, desk))
    # a working day, and the part of it that she can no longer do
    x0, w, y, h = 96, 912, 452, 118
    f = a * ap(t, desk + 0.3)
    txt(c, "What she did in an 8-hour day", x0, y - 24, "s", 30, WHITE, f)
    p = io(P(t, gone + 0.35, gone + 1.25))
    xa = x0
    order = [v for v in DAY if v[2]] + [v for v in DAY if not v[2]]  # the lost parts come together at the left
    for i, (l, n, lost) in enumerate(DAY):
        xb = x0 + sum(v[1] for v in order[: order.index((l, n, lost))]) / 8 * w
        x, ww = lerp(xa, xb, p), n / 8 * w - 5
        yy = y + (h + 14) * math.sin(math.pi * p) ** 0.6 * (lost and xa != xb)  # it passes below the others
        xa += n / 8 * w
        g = f * ap(t, desk + 0.35 + i * 0.12)
        k = ap(t, gone + 0.05) if lost else 0
        rect(c, x, yy, ww, h, mix(TEAL, INK, 0.25), g * (1 - k), 10)
        if k:
            stripes(c, x, yy, ww, h, SKIN, g * k)
        txt(c, l, x + ww / 2, yy + 54, "s", 27, WHITE, g, 0.5)
        txt(c, f"{n:g} h", x + ww / 2, yy + 90, "r", 26, SOFT, g, 0.5)
    lost = sum(n for _, n, v in DAY if v)
    f = a * ap(t, gone + 1.1)
    line(c, x0 + w / 2, y - 12, x0 + w / 2, y + h + 92, WHITE, f, 3, [8, 8])
    txt(c, "half", x0 + w / 2 + 14, y + h + 88, "s", 32, WHITE, f)
    xe = x0 + lost / 8 * w - 5
    line(c, x0, y + h + 22, xe, y + h + 22, SKIN, f, 4)
    line(c, x0, y + h + 12, x0, y + h + 22, SKIN, f, 4)
    line(c, xe, y + h + 12, xe, y + h + 22, SKIN, f, 4)
    txt(c, f"{lost:g} of 8 hours lost", x0, y + h + 66, "b", 36, SKIN, f)
    f = a * ap(t, six)
    txt(c, "For six months or more", x0, 774, "s", 30, WHITE, f)
    for i in range(6):
        g = a * ap(t, six + 0.15 + i * 0.13)
        stripes(c, x0 + i * 130, 798, 118, 92, SKIN, g)
        txt(c, str(i + 1), x0 + i * 130 + 59, 858, "b", 38, WHITE, g, 0.5)
    arrow(c, x0 + 6 * 130 + 8, 844, x0 + 6 * 130 + 96, 844, SKIN, a * ap(t, six + 1.0), 6, io(P(t, six + 1.0, six + 1.5)))
    c.restore()
    # what the policy does
    v = ap(t, pays)
    card(c, 1096, 236 + 20 * (1 - v), 728, 372, BLUE, a * v, 22, mix(INK, BLUE, 0.12), 3)
    txt(c, "The policy pays", 1146, 306, "r", 36, SOFT, a * v)
    v = ap(t, pays + 0.5)
    txt(c, eur(BEN), 1140, 446, "b", 146, BLUE, a * v)
    txt(c, "a month", 1146, 508, "b", 44, WHITE, a * v)
    txt(c, "all or nothing: below half, it pays nothing", 1146, 566, "r", 29, SOFT, a * ap(t, pays + 1.3))
    v = ap(t, other)
    card(c, 1096, 644 + 20 * (1 - v), 728, 266, LINE, a * v, 22)
    worker(c, 1196, 782, 112, "phone", MUTED, a * v)
    txt(c, "Could she do another job?", 1290, 750, "b", 38, WHITE, a * v)
    v = ap(t, other + 0.55)
    txt(c, "It doesn’t matter.", 1290, 804, "s", 34, BLUE, a * v)
    txt(c, "The test is the job that she had.", 1290, 850, "r", 29, SOFT, a * v)
    note(c, "The day is an example. Half and six months are what insurers usually write into the contract.", a * ap(t, gone + 1.1))


def s_state(c, t, a, t0):
    T = lambda w, d=0: at("state", w, d)
    head(c, t, a, t0, "Why people buy it", "The state looks at any job")
    asks, anyj, doc, hand, hours, zero, hers, full = (
        T("For its pension", -0.1),
        T("any job counts", -0.2),
        T("A surgeon", 0.1),
        T("who loses", 0.1),
        T("could still do", -0.1),
        T("the state pays nothing", 0.2),
        T("A policy like hers", 0.1),
        T("pays in full", 0.1),
    )
    f = a * ap(t, doc)
    worker(c, 160, 300, 112, "doctor", mix(MUTED, WHITE, 0.3), f)
    txt(c, "A surgeon", 254, 294, "b", 46, WHITE, f)
    txt(c, "can no longer use one hand", 254, 342, "r", 33, SOFT, a * ap(t, hand))
    plaster(c, 206, 338, 62, a * ap(t, hand, 0.35))
    y = 400
    for x, l, q, s, col in (
        (96, "The state’s pension", "Can you still work, in any job at all?", asks, SOFT),
        (984, "A policy like hers", "Can you still do your own job?", anyj, BLUE),
    ):
        f = a * ap(t, t0 + 0.3)
        if col == BLUE:
            f *= lerp(0.45, 1, ap(t, hers))  # until it is its turn
        card(c, x, y, 840, 530, col if col == BLUE else DIM, f, 22, mix(INK, col, 0.08), 3)
        txt(c, l, x + 44, y + 66, "b", 40, col, f)
        txt(c, q, x + 44, y + 118, "s", 33, WHITE, f * ap(t, s))
    # the state counts hours
    x0, k = 140, 94
    f = a * ap(t, anyj + 0.5)
    txt(c, "Hours a day", x0, y + 184, "r", 27, SOFT, f)
    for h0, h1, l, col in ((0, 3, "full pension", mix(BLUE, INK, 0.3)), (3, 6, "half", mix(BLUE, INK, 0.6)), (6, 8, "nothing", LINE)):
        rect(c, x0 + h0 * k, y + 250, (h1 - h0) * k - 5, 78, col, f, 8)
        txt(c, l, x0 + (h0 + h1) / 2 * k - 2, y + 299, "s", 28, WHITE, f, 0.5)
        txt(c, str(h0), x0 + h0 * k, y + 360, "r", 26, MUTED, f, 0.5 if h0 else 0)
    f = a * ap(t, hours)
    x = x0 + lerp(0.6, 6.9, io(P(t, hours, T("six hours", 0.5)))) * k
    p = skia.Path()
    p.moveTo(x, y + 242)
    p.lineTo(x - 17, y + 214)
    p.lineTo(x + 17, y + 214)
    p.close()
    if f > 0.004:
        c.drawPath(p, pt(SKIN, f))
    txt(c, "other work, 6 hours a day", x, y + 202, "s", 28, SKIN, f, 0.8)
    f = a * ap(t, zero)
    txt(c, "€0", x0, y + 480, "b", 104, WHITE, f)
    # the policy looks at what the job was made of
    x0 = 1028
    f = a * ap(t, hers + 0.5)
    txt(c, "What a surgeon did", x0, y + 184, "r", 27, SOFT, f)
    w = 752
    stripes(c, x0, y + 250, w * 0.66 - 5, 78, SKIN, f, 8)
    txt(c, "operations", x0 + w * 0.25, y + 299, "s", 28, WHITE, f, 0.5)
    rect(c, x0 + w * 0.66, y + 250, w * 0.34, 78, mix(TEAL, INK, 0.25), f, 8)
    txt(c, "the rest", x0 + w * 0.83, y + 299, "s", 28, WHITE, f, 0.5)
    line(c, x0 + w / 2, y + 222, x0 + w / 2, y + 340, WHITE, f, 3, [8, 8])
    txt(c, "half", x0 + w / 2, y + 368, "s", 27, WHITE, f, 0.5)
    txt(c, "Paid in full", x0, y + 472, "b", 82, BLUE, a * ap(t, full))
    note(c, "The state’s pension for reduced earning capacity (§ 43 SGB VI), for everyone born after 1 January 1961", a * ap(t, anyj))


def s_until(c, t, a, t0):
    T = lambda w, d=0: at("until", w, d)
    head(c, t, a, t0, "What it pays", "Until she can work again")
    q = a * ap(t, t0 + 0.2)
    noprem, rise, well, dies, old = (
        T("she pays no", 0.1),
        T("the benefit rises", -0.1),
        T("until she can", 0.3),
        T("dies", -0.1),
        T("or turns", 0.1),
    )
    X = lambda g: 132 + (g - START) * 45.4
    base, K, go = 800, 0.166, 35  # the year in which this claim begins
    line(c, X(START), base + 2, X(END), base + 2, MUTED, q, 2.5)
    for g in (30, 35, 40, 45, 50, 55, 60, 67):
        txt(c, str(g), X(g), 918, "r", 27, MUTED, q, 0.5)
    txt(c, "her age", X(63.5), 918, "r", 27, MUTED, q, 0.5)
    # premiums until the claim begins
    for g in range(START, END):
        f = q * ap(t, t0 + 0.3 + (g - START) * 0.05) if g < go else a * ap(t, noprem + (g - go) * 0.02)
        if g < go:
            rect(c, X(g) + 2, base + 18, 41, 30, AMBER, f, 5)
        else:
            dashbox(c, X(g) + 3, base + 19, 39, 28, AMBER, f * 0.45, 5, 2, (5, 5))
    txt(c, "premiums", X(32.5), base + 82, "s", 28, AMBER, q, 0.5)
    txt(c, "no premiums", X(45), base + 82, "s", 28, AMBER, a * ap(t, noprem), 0.5)
    plaster(c, X(go), 452, 84, a * ap(t, t0 + 0.5, 0.35))
    line(c, X(go), 496, X(go), base + 50, SKIN, a * ap(t, t0 + 0.5), 3, [8, 9])
    # the benefit, year by year, and where it may end
    ends = ((well, 37, "can work again", GREEN), (dies, 52, "dies", RED), (old, END, "turns 67", WHITE))
    last = [e for e in ends if t >= e[0]]
    now = month_at(t, [(well - 0.01, END)] + [(s + 0.5, g) for s, g, _, _ in ends]) if last else END
    for g in range(go, END):
        i = g - go
        s = noprem - 0.3 + 0.03 * i if i == 0 else rise + 0.045 * i
        e = out(P(t, s, s + 0.5))
        v = BEN * (1 + D["rise"]) ** i * K
        on = clamp(now - g)
        rect(c, X(g) + 2, base - v * e, 41, v * e, BLUE, a * lerp(0.22, 1, on), 6)
    f = a * ap(t, noprem)
    txt(c, eur(BEN), X(go) - 20, base - BEN * K + 34, "b", 44, WHITE, f, 1)
    txt(c, "a month", X(go) - 20, base - BEN * K + 72, "r", 30, SOFT, f, 1)
    f = a * ap(t, rise + 0.6) * (1 - P(t, well - 0.3, well))
    y = lambda g: base - BEN * (1 + D["rise"]) ** (g - go) * K
    arrow(c, X(43), y(43) - 26, X(58), y(58) - 26, WHITE, f, 4, io(P(t, rise + 0.6, rise + 1.4)))
    txt(c, "+2% a year", X(50), y(50) - 62, "b", 42, WHITE, f, 0.5)
    f = a * ap(t, rise + 1.5)
    txt(c, eur(BEN * (1 + D["rise"]) ** (END - 1 - go)), X(END) - 16, y(END - 1) - 18, "b", 38, WHITE, f, 1)
    for s, g, l, col in ends:
        f = a * ap(t, s)
        top = {37: 396, 52: 320, END: 222}[g]
        line(c, X(g) + 1, top + 6, X(g) + 1, base + 12, col, f, 5)
        al = 1 if g == END else 0
        txt(c, l, X(g) + (-18 if al else 18), top + 30, "b", 38, col, f, al)
    note(c, "An example: a claim that begins at 35. The policy has no waiting period. The benefit rises by 2% on each anniversary of the claim.", a * ap(t, rise))


def s_back(c, t, a, t0):
    T = lambda w, d=0: at("back", w, d)
    head(c, t, a, t0, "How it ends", "Back to work")
    rec, law, three, helps, sum1, old, cov = (
        T("if she recovers", 0.1),
        T("By law"),
        T("three more", -0.1),
        T("Her policy adds", 0.1),
        T("in one sum", -0.1),
        T("Then she pays", 0.1),
        T("and is covered", 0.1),
    )
    base, w, h = 800, 92, 88
    line(c, 96, base + 2, 1824, base + 2, MUTED, a * ap(t, t0 + 0.2), 2.5)
    # the last months of the claim, and three more
    for i in range(7):
        x = 112 + i * 104 + (36 if i > 3 else 0)
        s = t0 + 0.3 + i * 0.1 if i < 4 else three + (i - 4) * 0.35
        e = out(P(t, s, s + 0.45))
        rect(c, x, base - h * e, w, h * e, BLUE, a, 10)
        if i > 3:
            rect(c, x + 2, base - h * e + 2, w - 4, h * e - 4, GREEN, a * e, 9, 5)
        txt(c, eur(BEN), x + w / 2, base - h / 2 + 9, "b", 24, INK, a * ap(t, s + 0.2), 0.5)
    txt(c, "in claim", 112 + 202, base + 46, "s", 30, BLUE, a * ap(t, t0 + 0.5), 0.5)
    f = a * ap(t, three)
    xm = 112 + 4 * 104 + 36
    txt(c, "three more months", xm + 150, base + 46, "s", 30, GREEN, f, 0.5)
    txt(c, "by law: § 174 VVG", xm + 150, base + 84, "r", 26, SOFT, a * ap(t, law), 0.5)
    f = a * ap(t, rec)
    line(c, xm - 24, 412, xm - 24, base + 10, GREEN, f, 5)
    txt(c, "able to work again", xm - 6, 440, "b", 36, GREEN, f)
    txt(c, "The insurer tells her so.", xm - 6, 482, "r", 28, SOFT, a * ap(t, law))
    # the help with a new start
    xh = 952
    for i in range(D["help"]):
        s = helps + i * 0.16
        v = ap(t, s, 0.4)
        y = base - (i + 1) * (h - 2)
        rect(c, xh, y - 40 * (1 - v), 150, h - 8, LIME, a * v, 10)
        txt(c, eur(BEN), xh + 75, y - 40 * (1 - v) + 50, "b", 32, INK, a * v, 0.5)
    f = a * ap(t, sum1)
    top = base - D["help"] * (h - 2)
    txt(c, eur(D["help"] * BEN), xh + 178, top + 52, "b", 62, LIME, f)
    txt(c, "in one sum", xh + 178, top + 96, "s", 32, WHITE, f)
    txt(c, "six months’ benefit", xh + 75, base + 46, "s", 30, LIME, a * ap(t, helps + 0.6), 0.5)
    # premiums again
    for i in range(5):
        s = old + 0.2 + i * 0.13
        rect(c, 1352 + i * 96, base - 30 * out(P(t, s, s + 0.4)), 84, 30 * out(P(t, s, s + 0.4)), AMBER, a, 6)
    txt(c, f"her old premium: {eur(PAYS)}", 1352 + 234, base + 46, "s", 30, AMBER, a * ap(t, old + 0.3), 0.5)
    v = ap(t, cov)
    x, y = 1586, 436
    p = skia.Path()  # a shield
    p.moveTo(x, y - 62)
    p.cubicTo(x + 24, y - 44, x + 42, y - 38, x + 58, y - 38)
    p.cubicTo(x + 58, y + 20, x + 38, y + 50, x, y + 68)
    p.cubicTo(x - 38, y + 50, x - 58, y + 20, x - 58, y - 38)
    p.cubicTo(x - 42, y - 38, x - 24, y - 44, x, y - 62)
    p.close()
    if v > 0.01:
        c.drawPath(p, pt(mix(INK, TEAL, 0.25), a * v))
        c.drawPath(p, pt(TEAL, a * v, 5))
    check(c, x, y, 24, TEAL, a * v, 1, 8)
    txt(c, "covered as before", x, y - 88, "s", 34, TEAL, a * v, 0.5)
    # her way back
    go, sit = io(P(t, rec - 0.2, rec + 0.9)), io(P(t, old - 0.5, old + 0.7))
    x = lerp(lerp(314, 714, go), 1586, sit)
    yy = 612
    col = mix(mix(BLUE, GREEN, go), TEAL, P(sit, 0.5, 1))
    well = P(sit, 0.6, 1)
    person(c, x, yy, 116, col, a * ap(t, t0 + 0.2) * (1 - well))
    worker(c, x, yy, 116, "office", col, a * well)
    plaster(c, x + 42, yy - 52, 66, a * ap(t, t0 + 0.3) * (1 - P(go, 0.3, 0.7)))


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "What it costs", "The job drives the price")
    off, trade, never = T("In an office", -0.1), T("In a skilled", 0.1), T("if she never", 0.1)
    base, K = 796, 1.38
    looks = (("office", "Office work", "and academic jobs"), ("phone", "Commercial", "and technical"), ("cap", "Skilled trades,", "light work"),
             ("helmet", "Skilled", "manual trades"), ("vest", "Heavy", "or risky work"))  # fmt: skip
    line(c, 96, base + 2, 1824, base + 2, MUTED, a * ap(t, t0 + 0.2), 2.5)
    for i, (v, (job, l1, l2)) in enumerate(zip(D["by_job"], looks)):
        x = 96 + 345.6 * (i + 0.5)
        s = {0: off, 3: trade}.get(i, trade + 2.0 + 0.2 * i)
        main = i in (0, 3)
        f = a * ap(t, t0 + 0.3 + i * 0.12)
        e = out(P(t, s, s + 0.7))
        y = base - v * K * e
        rect(c, x - 86, y, 172, base - y, AMBER if main else mix(AMBER, INK, 0.45), a, 10)
        worker(c, x, y - 66 - 72 * e, 104, job, TEAL if main else mix(TEAL, MUTED, 0.6), f * (1 if main else 0.8))
        g = a * ap(t, s + 0.3)
        txt(c, eur(v), x, y - 20, "b", 54 if main else 42, WHITE if main else SOFT, g, 0.5)
        txt(c, l1, x, base + 42, "s", 28, WHITE if main else SOFT, f, 0.5)
        txt(c, l2, x, base + 78, "r", 26, SOFT, f, 0.5)
    txt(c, "a month, for €1,500 a month to 67, bought at 30", 96, 236, "r", 31, SOFT, a * ap(t, off + 0.5))
    v = ap(t, never)
    card(c, 96, 286 + 16 * (1 - v), 660, 128, LINE, a * v, 18)
    txt(c, "No claim?", 130, 344 + 16 * (1 - v), "b", 38, WHITE, a * v)
    txt(c, "No money back.", 130, 388 + 16 * (1 - v), "r", 31, SOFT, a * v)
    txt(c, "€0", 724, 372 + 16 * (1 - v), "b", 64, WHITE, a * v, 1)
    note(c, "Worked out with BU_DE_S for the same woman in each class, not insurers’ quotes. delib ships classes 1 and 4. Men pay the same as women.", a * ap(t, off + 0.5))


def s_prices(c, t, a, t0):
    T = lambda w, d=0: at("prices", w, d)
    head(c, t, a, t0, "What it costs", "Two prices in one contract")
    top, low, sur, back, shrink, up = (
        T("Eighty-nine", -0.1),
        T("Sixty-two", -0.1),
        T("expects a surplus", 0.1),
        T("hands it back", 0.1),
        T("That discount"),
        T("her premium goes up", 0.1),
    )
    # the contract
    v = ap(t, t0 + 0.25, 0.6)
    x, y, w, h = 130, 250 + 30 * (1 - v), 660, 660
    rect(c, x, y, w, h, WHITE, a * v, 14)
    txt(c, "Occupational disability", x + 48, y + 84, "b", 38, INK, a * v)
    txt(c, "Her contract", x + 48, y + 126, "r", 28, DIM, a * v)
    for i, k in enumerate((0.92, 0.8, 0.86)):
        rect(c, x + 48, y + 164 + i * 30, (w - 96) * k, 10, mix(WHITE, MUTED, 0.55), a * v, 5)
    for i, (l1, l2, n, s, col) in enumerate(
        (("Guaranteed maximum", "Bruttobeitrag", TOP, top, WHITE), ("She pays", "Zahlbeitrag", PAYS, low, AMBER))
    ):
        yy = y + 282 + i * 152
        g = ap(t, s)
        rect(c, x + 30, yy, w - 60, 128, mix(AMBER, WHITE, 0.78) if i else mix(MUTED, WHITE, 0.72), a * v * g, 12)
        txt(c, l1, x + 54, yy + 58, "b", 33, INK, a * v)
        txt(c, l2, x + 54, yy + 98, "r", 28, DIM, a * v)
        txt(c, eur(n, 2), x + w - 54, yy + 74, "b", 44, INK, a * v, 1)
    for i, k in enumerate((0.9, 0.7)):
        rect(c, x + 48, y + 604 + i * 26, (w - 96) * k, 10, mix(WHITE, MUTED, 0.55), a * v, 5)
    # the same as a column
    base, K, x, w = 896, 6.8, 1010, 250
    more = D["more"]["pays"]  # the price that the video comes back to at the end
    lift = month_at(t, [(shrink + 0.2, PAYS), (up + 0.4, more)])
    f = a * ap(t, top)
    y0 = base - TOP * K
    line(c, x - 40, base + 2, x + w + 40, base + 2, MUTED, f, 2.5)
    e = io(P(t, low, low + 0.6))
    rect(c, x, y0, w, TOP * K, mix(INK, AMBER, 0.22), f * (1 - ap(t, sur)), 10)
    stripes(c, x, y0, w, base - lift * K - y0 - 5, AMBER, a * ap(t, sur), 8, 0.2)
    rect(c, x, base - lift * K * e, w, lift * K * e, AMBER, a, 10)
    line(c, x - 26, y0, x + w + 26, y0, WHITE, f, 6)
    txt(c, eur(TOP, 2), x + w + 56, y0 + 6, "b", 52, WHITE, f)
    txt(c, "guaranteed maximum", x + w + 56, y0 + 48, "r", 32, SOFT, f)
    g = a * ap(t, low + 0.3)
    yl = base - lift * K
    txt(c, eur(lift, 2), x + w / 2, max(yl + 74, 0), "b", 54, INK, g, 0.5)
    txt(c, "what she pays", x + w / 2, yl + 114, "s", 30, INK, g, 0.5)
    g = a * ap(t, sur)
    ym = (y0 + base - PAYS * K) / 2
    k = P(t, shrink - 0.35, shrink)
    txt(c, f"{eur(TOP - PAYS, 2)} discount", x + w + 56, ym + 42, "b", 42, AMBER, g * (1 - k))
    txt(c, "the surplus that the insurer", x + w + 56, ym + 88, "r", 32, SOFT, g * (1 - k))
    txt(c, "expects, handed back in advance", x + w + 56, ym + 130, "r", 32, SOFT, a * ap(t, back) * (1 - k))
    g = a * ap(t, shrink)
    txt(c, "The discount can shrink.", x + w + 56, ym + 42, "b", 42, AMBER, g)
    txt(c, "Then she pays more,", x + w + 56, ym + 88, "r", 32, SOFT, a * ap(t, up))
    txt(c, "up to the maximum.", x + w + 56, ym + 130, "r", 32, SOFT, a * ap(t, up))
    arrow(c, x - 62, base - PAYS * K, x - 62, base - more * K - 4, AMBER, a * ap(t, shrink + 0.3), 7, io(P(t, shrink + 0.3, up + 0.4)))
    note(c, "The maximum itself can rise only in rare cases: a lasting change in claims that nobody could foresee, checked by a trustee (§ 163 VVG)", a * ap(t, up))


CSVS = [
    ("model_point_table", "the policies, one on each row"),
    ("inception_table", "how often claims begin, by age"),
    ("occupation_table", "the five classes of jobs"),
    ("claim_duration_table", "how claims end, by year of the claim"),
    ("mortality_table", "deaths, outside and inside a claim"),
    ("lapse_table", "how many cancel"),
    ("freq_loading_table", "the extra for paying monthly"),
]
POINTS = [
    (1, "Woman, 30, office", "the policy we just met"),
    (3, "Woman, 30, manual trade", "the same cover, three times the risk"),
    (5, "Man, 40", "€2,000 a month, 6-month wait"),
    (7, "Man, in claim already", "his policy was sold at 35"),
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "BU_DE_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 420, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.07) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.1, da + 0.55 + i * 0.1))
        y = 232 + i * 102
        card(c, 96, y, 440, 86, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 38, "m", 25, WHITE, f)
        txt(c, l, 120, y + 69, "r", 23, MUTED, f)
        k = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(538, y + 43), (604, y + 43), (680, 581)], t + i * 0.13, AMBER, k, 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 680, 481, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 815, 565, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 815, 619, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(950, 581), (1050, 581)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1050, 481, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1195, 565, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1195, 619, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(POINTS):
        f = a * ap(t, pj + 0.5 + i * 0.22)
        y = 232 + i * 180
        pipe(c, [(1340, 581), (1382, 581), (1382, y + 81), (1424, y + 81)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1424, y, 400, 162, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1450, y + 40, "M", 24, TEAL, f)
        txt(c, l1, 1450, y + 76, "s", 26, WHITE, f)
        txt(c, l2, 1450, y + 106, "r", 21, SOFT, f)
        m = P(t, mo, mo + 2.0) * 24
        for j in range(24):
            rect(c, 1450 + j * 14.6, y + 124, 10.4, 20, mix(LINE, TEAL, clamp(m - j)), f, 3)



# ---------- the map of the model: where a policy can be, and the ways between ----------
AX, CX, BY, BW, BH = 290, 1190, 262, 440, 420  # active at the left, in claim at the right
SX, SY, SW = (1026, 910, 794), 548, 100  # the three months after a recovery, from the first to the last
UP, LOW = 372, SY + SW / 2  # the heights of the way into a claim and of the way back


def along(p, pts):
    """the point at fraction p of a polyline, each part taking the same time"""
    p = clamp(p)
    k = min(int(p * (len(pts) - 1)), len(pts) - 2)
    u = p * (len(pts) - 1) - k
    return lerp(pts[k][0], pts[k + 1][0], u), lerp(pts[k][1], pts[k + 1][1], u)


def board(c, a, f, code=1.0):
    """The boxes and the arrows. f says how much of each shows, from 0 to 1."""
    for k, x, n, name, col in (("act", AX, "Active", "pols_actv", TEAL), ("sick", CX, "In claim", "pols_dis", BLUE)):
        card(c, x, BY, BW, BH, col, a * f[k], 22, mix(INK, col, 0.1), 3)
        txt(c, n, x + 30, BY + 60, "b", 44, col, a * f[k])
        txt(c, name, x + BW - 28, BY + 56, "m", 22, MUTED, a * f[k] * code, 1)
    for i, x in enumerate(SX):
        g = a * clamp(f["three"] * 3 - i)
        card(c, x, SY, SW, SW, GREEN, g, 14, mix(INK, GREEN, 0.12), 3)
    arrow(c, AX + BW + 12, UP, CX - 12, UP, BLUE, a, 7, f["start"])
    arrow(c, CX - 10, LOW, SX[0] + SW + 10, LOW, GREEN, a, 7, f["rec"])
    arrow(c, SX[2] - 10, LOW, AX + BW + 12, LOW, GREEN, a, 7, f["home"])
    for k, x0, x1, y, col in (
        ("dead", AX - 12, 108, UP, RED),
        ("dead_sick", CX + BW + 12, 1812, UP, RED),
        ("lapse", AX - 12, 108, LOW, PINK),
    ):
        arrow(c, x0, y, x1, y, col, a, 7, f[k])


def insurer(c, a):
    rect(c, AX, 838, CX + BW - AX, 92, mix(INK, WHITE, 0.08), a, 18)
    rect(c, AX, 838, CX + BW - AX, 92, SOFT, a * 0.8, 18, 2.5)
    txt(c, "The insurer", (AX + CX + BW) / 2, 896, "b", 40, WHITE, a, 0.5)


def s_states(c, t, a, t0):
    T = lambda w, d=0: at("states", w, d)
    head(c, t, a, t0, "The model", "Active, in claim, and back")
    pay, ill, moves, pays, rec, no, three, law, die, lapse = (
        T("and pays", -0.1),
        T("When a claim", 0.1),
        T("it moves over", -0.1),
        T("and the insurer pays", 0.1),
        T("After a recovery", 0.2),
        T("it doesn't go", 0.1),
        T("First come", 0.2),
        T("that the law", 0.1),
        T("some people die"),
        T("and some cancel"),
    )
    go = lambda s, d=0.6: io(P(t, s, s + d))
    board(
        c,
        a,
        dict(
            act=ap(t, t0 + 0.2),
            sick=ap(t, ill),
            start=go(ill + 0.2),
            rec=go(three - 0.2, 0.4),
            three=P(t, three, three + 0.9),
            home=go(three + 1.5, 0.4),
            dead=go(die),
            dead_sick=go(die + 0.25),
            lapse=go(lapse),
        ),
    )
    m = (AX + BW + CX) / 2
    txt(c, "a claim begins", m, UP - 28, "s", 31, BLUE, a * ap(t, ill + 0.2), 0.5)
    txt(c, "pols_inception", m, UP + 42, "m", 21, MUTED, a * ap(t, ill + 0.4), 0.5)
    f = a * ap(t, no) * (1 - P(t, three - 0.3, three))  # not straight back
    line(c, CX - 12, LOW, AX + BW + 12, LOW, GREEN, f * 0.7, 6, [16, 14])
    cross(c, m, LOW, 30, RED, f, io(P(t, no + 0.2, no + 0.6)), 10)
    for i, x in enumerate(SX):
        txt(c, str(i + 1), x + 14, SY + 30, "b", 24, GREEN, a * P(t, three + i * 0.3, three + 0.3 + i * 0.3))
    txt(c, "three months, still paid", m, SY + SW + 42, "s", 31, GREEN, a * ap(t, three + 0.3), 0.5)
    txt(c, "by law: § 174 VVG", m, SY + SW + 78, "r", 26, SOFT, a * ap(t, law), 0.5)
    txt(c, "pols_runoff", m, SY - 22, "m", 21, MUTED, a * ap(t, three + 0.5), 0.5)
    for s, x, y, col, n, name in (
        (die, 190, UP, RED, "dies", "pols_death_actv"),
        (die + 0.25, 1730, UP, RED, "dies", "pols_death_dis"),
        (lapse, 190, LOW, PINK, "cancels", "pols_lapse"),
    ):
        txt(c, n, x, y - 24, "s", 31, col, a * ap(t, s + 0.4), 0.5)
        txt(c, name, x, y + 40, "m", 20, MUTED, a * ap(t, s + 0.4), 0.5)
    insurer(c, a * ap(t, pay - 0.3))
    f = a * ap(t, pay)
    pipe(c, [(AX + 130, BY + BH + 4), (AX + 130, 836)], t, AMBER, f, 4, 0.7, 10)
    txt(c, "premiums", AX + 160, 772, "s", 32, AMBER, f)
    f = a * ap(t, pays)
    pipe(c, [(CX + 130, 836), (CX + 130, BY + BH + 4)], t, BLUE, f, 4, 0.7, 10)
    txt(c, "benefits", CX + 160, 772, "s", 32, BLUE, f)
    f = a * ap(t, three + 0.9)
    pipe(c, [(m, 836), (m, SY + SW + 100)], t, BLUE, f, 2, 0.7, 10)
    # the people
    seat = lambda x, k: (x + 70 + k % 4 * 100, BY + 138 + k // 4 * 94)
    slot = [(x + SW / 2, LOW) for x in SX]
    for k in range(12):
        x, y = seat(AX, k)
        col, e = TEAL, a * ap(t, t0 + 0.3 + k * 0.04)
        if k == 7:  # the one who falls ill, is paid, recovers, and waits for three months
            u = io(P(t, moves, moves + 1.1))
            v = P(t, three + 0.5, three + 2.9)
            if v <= 0:
                x, y = along(u, [(x, y), (AX + BW, UP + 40), (CX, UP + 40), seat(CX, 4)])
            else:  # from one place to the next, with a stop at each
                stops = [seat(CX, 4), *slot, (x, y)]
                j = min(int(v * 4), 3)
                x, y = (lerp(p, q, io(P(v * 4 - j, 0, 0.75))) for p, q in zip(stops[j], stops[j + 1]))
            col = mix(mix(TEAL, BLUE, P(u, 0.5, 0.9)), GREEN, ap(t, rec, 0.4))
            col = mix(col, TEAL, P(v, 0.85, 1))
            person(c, x, y, 58, col, e)
            plaster(c, x + 20, y + 20, 40, a * ap(t, ill, 0.3) * (1 - P(t, rec, rec + 0.3)))
            continue
        for who, s, y1, tone in ((0, die, UP, RED), (8, lapse, LOW, PINK)):
            if k == who:
                u = io(P(t, s, s + 1.0))
                x, y = along(u, [(x, y), (AX, y1), (130, y1)])
                col = mix(TEAL, tone, P(t, s - 0.2, s + 0.1))
                e *= 1 - P(u, 0.55, 0.9)
        person(c, x, y, 58, col, e)
    for k in (0, 1, 2, 3, 5):
        x, y = seat(CX, k)
        s = die + 0.25
        col, e = BLUE, a * ap(t, ill + 0.3 + k * 0.05)
        if k == 3:
            u = io(P(t, s, s + 1.0))
            x, y = along(u, [(x, y), (CX + BW, UP), (1790, UP)])
            col = mix(BLUE, RED, P(t, s - 0.2, s + 0.1))
            e *= 1 - P(u, 0.55, 0.9)
        person(c, x, y, 58, col, e)


def s_often(c, t, a, t0):
    T = lambda w, d=0: at("often", w, d)
    head(c, t, a, t0, "The model", "How often does a claim begin?")
    climb, lo, hi, heavy, no, std, repl = (
        T("That climbs", -0.1),
        T("about one", -0.1),
        T("to twenty-seven", 0.1),
        T("A heavier job", 0.1),
        T("And one claim", 0.1),
        T("All of these", 0.1),
        T("for you to", -0.1),
    )
    q = a * ap(t, t0 + 0.2)
    wide = io(P(t, heavy - 0.2, heavy + 0.9))  # the scale gives way to the heavier jobs
    x0, x1, base, high = 176, 1104, 858, 590
    X = lambda g: x0 + (g - START) / (END - 1 - START) * (x1 - x0)
    Y = lambda v: base - v / lerp(30, 130, wide) * high
    txt(c, "Claims that begin in a year, for every 1,000 active policies", 96, 236, "r", 29, SOFT, q)
    for v, f in [(v, 1 - wide) for v in (0, 10, 20, 30)] + [(v, wide) for v in (0, 40, 80, 120)]:
        f *= P(Y(v), 220, 262)  # nothing above the chart while the scale changes
        line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, q * f if v else q, 1.5 if v else 2.5)
        txt(c, str(v), x0 - 18, Y(v) + 9, "r", 26, MUTED, q * f, 1)
    for g in (30, 40, 50, 60, 66):
        txt(c, str(g), X(g), base + 40, "r", 26, MUTED, q, 0.5)
    txt(c, "her age", X(55), base + 40, "r", 26, MUTED, q, 0.5)
    short = ("office", "technical", "light trades", "manual trades", "heavy work")
    for i, (_, k, _) in reversed(list(enumerate(D["jobs"]))):
        pts = [(X(START + g), Y(1000 * r * k)) for g, r in enumerate(D["rate"])]
        f = a if i == 0 else a * ap(t, heavy + 0.5 + i * 0.16)
        col = TEAL if i == 0 else mix(TEAL, WHITE, 0.25 + 0.1 * i)
        poly(c, pts, col, f * (1 if i == 0 else 0.75), 7 if i == 0 else 4, io(P(t, climb, hi + 0.3)) if i == 0 else 1)
        g = f * (ap(t, hi + 0.3) if i == 0 else 1)
        if i or wide > 0:
            txt(c, f"×{k:g}", x1 + 22, pts[-1][1] + 10, "b", 32 if i in (0, 4) else 28, WHITE if i in (0, 4) else SOFT, g * wide)
            txt(c, short[i], x1 + 106, pts[-1][1] + 9, "r", 25, SOFT, g * wide)
    for g, s, l in ((START, lo, "about 1"), (END - 1, hi + 0.2, "27")):
        f = a * ap(t, s)
        x, y = X(g), Y(1000 * D["rate"][g - START])
        circ(c, x, y, 13, INK, f)
        circ(c, x, y, 13, TEAL, f, 5)
        txt(c, l, x + (8 if g == START else -24), y - 26, "b", 44, WHITE, f * (1 - wide), 0 if g == START else 1)
    # one claim in five, and how the rate is made
    f = a * ap(t, no - 0.2)
    txt(c, "1 claim in 5 is turned down", 1400, 272, "b", 31, WHITE, f)
    for i in range(5):
        x, y = 1400 + i * 86, 300
        g = a * ap(t, no + i * 0.07)
        bad = i == 4
        e = ap(t, no + 0.7) if bad else 0
        rect(c, x, y, 72, 94, mix(WHITE, mix(RED, INK, 0.55), e), g, 8)
        for j, k in enumerate((0.6, 0.8, 0.7)):
            rect(c, x + 12, y + 20 + j * 20, 60 * k, 7, mix(MUTED, INK, 0.3 * e), g, 3)
        if bad:
            cross(c, x + 36, y + 47, 24, RED, g, io(P(t, no + 0.7, no + 1.1)), 8)
    f = a * ap(t, no + 1.0)
    card(c, 1400, 440, 424, 404, LINE, f, 20)
    txt(c, "Her rate at 66", 1432, 496, "b", 32, WHITE, f)
    b = 1000 * D["base_rate"][-1]
    for i, (sign, n, l) in enumerate((("", f"{b:.2f}", "table, by age"), ("×", "1.0", "her job"), ("×", f"{D['accept']}", "accepted"))):
        y = 560 + i * 62
        g = f * ap(t, no + 1.1 + i * 0.15)
        txt(c, sign, 1432, y, "b", 34, MUTED, g)
        txt(c, n, 1584, y, "b", 38, WHITE, g, 1)
        txt(c, l, 1604, y, "r", 27, SOFT, g * (1 - P(t, std - 0.3, std)))
        v = ap(t, std + i * 0.15)
        rect(c, 1604, y - 31, 150, 42, mix(AMBER, INK, 0.75), f * v, 21)
        txt(c, "stand-in", 1679, y - 1, "s", 26, AMBER, f * v, 0.5)
    g = f * ap(t, no + 1.6)
    line(c, 1432, 716, 1792, 716, LINE, g, 2.5)
    txt(c, "=", 1432, 772, "b", 34, MUTED, g)
    txt(c, f"{1000 * D['rate'][-1]:.2f}", 1584, 772, "b", 42, TEAL, g, 1)
    txt(c, "per 1,000", 1604, 772, "r", 27, SOFT, g)
    txt(c, "Put your own rates in their place.", 1432, 822, "s", 23, AMBER, a * ap(t, repl))
    note(c, "inception_table.csv, occupation_table.csv and accept_factor hold delib’s stand-ins, not German statistics.", a * ap(t, std))


PEOPLE = 20  # claims in each group of the picture
_r = np.random.default_rng(7)
ORDER = [_r.permutation(PEOPLE) for _ in range(9)]  # who recovers first


def clock(c, x, y, r, turn, col, a):
    circ(c, x, y, r, INK, a)
    circ(c, x, y, r, col, a, 4)
    an = turn * 2 * math.pi - math.pi / 2
    line(c, x, y, x + 0.66 * r * math.cos(an), y + 0.66 * r * math.sin(an), WHITE, a, 4)
    circ(c, x, y, 3.5, WHITE, a)


def s_length(c, t, a, t0):
    T = lambda w, d=0: at("length", w, d)
    head(c, t, a, t0, "The model", "How long does it last?")
    table, quart, few, keep, own, rise = (
        T("In delib's"),
        T("a quarter", -0.1),
        T("and then fewer", 0.1),
        T("So the model", 0.1),
        T("Every group", 0.1),
        T("and for the next", 0.1),
    )
    # how many recover, by year of the claim
    c.save()
    c.translate(520 * (1 - io(P(t, keep - 0.5, keep + 0.3))), 0)
    f = a * ap(t, table - 0.4)
    txt(c, "Claims that end in recovery,", 96, 252, "s", 32, WHITE, f)
    txt(c, "by year of the claim", 96, 292, "r", 30, SOFT, f)
    base, K = 838, 17.6
    line(c, 96, base + 2, 736, base + 2, MUTED, f, 2.5)
    for i, v in enumerate(D["rec"][:5]):
        x = 104 + i * 128
        s = quart if i == 0 else few + (i - 1) * 0.28
        e = out(P(t, s, s + 0.6))
        rect(c, x, base - 100 * v * K * e, 108, 100 * v * K * e, GREEN, a * (1 if i == 0 else 0.85), 8)
        txt(c, f"{100 * v:g}%", x + 54, base - 100 * v * K - 18, "b", 44 if i == 0 else 36, WHITE, a * ap(t, s + 0.3), 0.5)
        txt(c, ("1st", "2nd", "3rd", "4th", "5th")[i], x + 54, base + 42, "r", 28, MUTED, f, 0.5)
    c.restore()
    note(c, "These rates are delib’s stand-ins. They go on falling, to 0.6% a year after ten years. Deaths also end claims, and are left out here.", a * ap(t, quart))
    # the groups: each month's new claims, and a clock for each
    f = a * ap(t, keep)
    xg = 850
    txt(c, "New claims, kept together by month", xg, 252, "s", 32, WHITE, f)
    circ(c, xg + 92, 284, 11, BLUE, f)
    txt(c, "in claim", xg + 112, 293, "r", 26, SOFT, f)
    circ(c, xg + 252, 284, 10, GREEN, f, 3)
    txt(c, "recovered", xg + 272, 293, "r", 26, SOFT, f)
    txt(c, "a month’s benefit", 1824, 293, "r", 26, SOFT, a * ap(t, rise - 0.3), 1)
    now = lerp(0, 33.5, P(t, keep + 0.3, rise + 2.0))  # months since the first group began
    for i in range(9):
        y = 336 + i * 64
        z = now - i  # the age of this group, in months
        on = clamp(z * 2 + 1)
        g = f * ap(t, keep + i * 0.05)
        rect(c, xg, y - 27, 974, 54, PANEL, g * 0.7, 12)
        zz = clamp(z, 0, 119)
        left = lerp(D["left"][int(zz)], D["left"][int(zz) + 1], zz % 1)
        gone = PEOPLE * (1 - left)
        for j in range(PEOPLE):
            k = int(ORDER[i][j])
            p = clamp(gone - j + 0.5)  # this one has recovered
            x = xg + 92 + k * 32
            circ(c, x, y, 11, BLUE, g * on * (1 - p))
            circ(c, x, y, 10, GREEN, g * on * p * (1 - 0.55 * P(p, 0.9, 1)), 3)
        year = int(zz // 12)
        flash = (1 - P(z % 12, 0, 2.2)) if z >= 12 else 0
        clock(c, xg + 38, y, 19, zz % 12 / 12, mix(BLUE, WHITE, 0.25 + 0.75 * flash), g * on * ap(t, own - 0.5))
        h = g * on * ap(t, rise - 0.3)
        txt(c, eur(BEN * (1 + D["rise"]) ** year), 1800, y + 11, "b", 30, mix(SKY, WHITE, flash), h, 1)
        txt(c, "+2%", 1690, y + 10, "b", 26, AMBER, h * flash, 1)


FIRST = D["first"]  # the cautious run that finds the premium: present values for one policy
COST = lambda year: FIRST["claim_cost"] + FIRST["admin"] + year * (FIRST["sale"] + FIRST["keep"] * FIRST["unit"])


def s_premium(c, t, a, t0):
    T = lambda w, d=0: at("premium", w, d)
    head(c, t, a, t0, "The model", "The price comes from a second run")
    again, more, less, nobody, find, covers, top = (
        T("It runs", 0.1),
        T("more claims", -0.1),
        T("fewer recoveries", -0.1),
        T("and nobody", 0.1),
        T("Then it finds", 0.1),
        T("just covers", -0.1),
        T("That is the guaranteed", 0.1),
    )
    # the two runs
    c.save()
    c.translate(544 * (1 - io(P(t, find - 0.7, find))), 0)  # in the middle until the right half is needed
    f = a * ap(t, t0 + 0.3)
    card(c, 96, 232, 640, 96, TEAL, f, 18, mix(INK, TEAL, 0.08), 3)
    txt(c, "The projection", 128, 274, "b", 34, TEAL, f)
    txt(c, "what the model expects", 128, 310, "r", 27, SOFT, f)
    v = ap(t, again)
    card(c, 96, 352 + 18 * (1 - v), 640, 560, PURPLE, a * v, 18, mix(INK, PURPLE, 0.1), 3)
    txt(c, "The second run", 128, 400, "b", 34, PURPLE, a * v)
    txt(c, "cautious on purpose", 128, 436, "r", 27, SOFT, a * v)
    for i, (l, n, col, s) in enumerate(
        (
            ("claims that begin", f"× {FIRST['start']:g}", BLUE, more),
            ("recoveries", f"× {FIRST['rec']:g}", GREEN, less),
            ("policies cancelled", "none", PINK, nobody),
        )
    ):
        y = 466 + i * 116
        v = ap(t, s)
        card(c, 128, y + 14 * (1 - v), 576, 100, col, a * v, 14, mix(INK, col, 0.12), 2.5)
        txt(c, l, 160, y + 62 + 14 * (1 - v), "s", 33, WHITE, a * v)
        txt(c, n, 676, y + 66 + 14 * (1 - v), "b", 46, col, a * v, 1)
    f = a * ap(t, nobody + 0.6)
    txt(c, f"also: deaths × {FIRST['dead']:g}, and {FIRST['interest']:.0%} interest a year", 160, 862, "r", 27, SOFT, f)
    c.restore()
    # the balance: premiums against benefits and costs, in today's money
    f = a * ap(t, find - 0.3)
    pays = month_at(t, [(find, 34), (covers - 0.2, 70), (covers + 0.9, TOP)])
    if t < find:
        pays = 34
    year = pays * 12 / FIRST["load"]
    left, K = year * FIRST["unit"], 300 / (FIRST["year"] * FIRST["unit"])
    ben, hlp, cost = FIRST["ben"], FIRST["help"], COST(year)
    lean = clamp((ben + hlp + cost - left) / (ben + hlp + cost), -1, 1) * 17
    px, py, arm = 1290, 356, 330
    an = math.radians(lean)
    poly(c, [(px - 74, 924), (px + 74, 924)], SOFT, f, 9)
    line(c, px, 924, px, py, SOFT, f, 9)
    ends = [(px - arm * math.cos(an), py - arm * math.sin(an)), (px + arm * math.cos(an), py + arm * math.sin(an))]
    line(c, *ends[0], *ends[1], SOFT, f, 11)
    circ(c, px, py, 17, INK, f)
    circ(c, px, py, 17, SOFT, f, 6)
    for i, (x, y) in enumerate(ends):
        pan = y + 372
        for k in (-1, 1):
            line(c, x, y, x + k * 138, pan, MUTED, f, 2.5)
        rect(c, x - 150, pan, 300, 12, SOFT, f, 6)
        circ(c, x, y, 9, SOFT, f)
        if i == 0:
            rect(c, x - 88, pan - left * K, 176, left * K - 2, AMBER, f, 8)
            txt(c, "Premiums", x, pan + 54, "b", 34, AMBER, f, 0.5)
            txt(c, f"{eur(pays, 2)} a month", x, pan + 96, "s", 31, WHITE, f, 0.5)
        else:
            h1, h2, h3 = ben * K, hlp * K, cost * K
            rect(c, x - 88, pan - h1, 176, h1 - 2, BLUE, f, 8)
            rect(c, x - 88, pan - h1 - h2, 176, h2 - 1, LIME, f, 2)
            rect(c, x - 88, pan - h1 - h2 - h3, 176, h3 - 2, MUTED, f, 8)
            txt(c, "benefits", x, pan - h1 / 2 + 10, "b", 31, INK, f, 0.5)
            txt(c, "costs", x, pan - h1 - h2 - h3 / 2 + 9, "b", 28, INK, f, 0.5)
            txt(c, "Benefits and costs", x, pan + 54, "b", 34, BLUE, f, 0.5)
            txt(c, "over the 37 years", x, pan + 96, "r", 29, SOFT, f, 0.5)
    v = ap(t, top)
    card(c, px - 262, 226, 524, 84, WHITE, a * v, 16, mix(INK, AMBER, 0.3), 3)
    txt(c, f"{eur(TOP, 2)}: guaranteed maximum", px, 280, "b", 32, WHITE, a * v, 0.5)
    note(c, "Present values for one policy on the cautious run. delib sets these margins itself, as insurers don’t publish theirs.", a * ap(t, more))


# ---------- one month on the map, for 100,000 policies ----------
T0 = D["T0"]
MANY = 100_000
V = lambda key, m: MANY * G[key][int(m)] if m < N else 0.0
MIO = lambda v: f"€{v / 1e6:.1f}m"


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    S = lambda w, d=0: at("steps", w, d)
    R = lambda w, d=0: at("repeat", w, d)
    take, years, act, sick, prem, ben, costs = (
        T("Take a hundred", 0.1),
        T("thirty years on", -0.1),
        T("Forty-five", 0.1),
        T("and three thousand", 0.2),
        T("premiums in", -0.1),
        T("benefits and", -0.1),
        T("costs out", -0.1),
    )
    dead, lapse, start, dead2, rec = (
        S("Twenty of", 0.1),
        S("seventy-six", -0.1),
        S("and fifty", 0.1),
        S("nine die", -0.1),
        S("and eighteen", 0.1),
    )
    nxt, after, old, ends = R("The next month"), R("After four"), R("she is sixty-seven", 0.1), R("and everything ends", 0.2)
    head(c, t, a, t0, "The model", "One month, step by step" if t < nxt - 0.2 else "And on to the next")
    # the month that is shown
    roll = after + 0.1
    m = T0 if t < nxt + 0.3 else month_at(t, [(nxt + 0.3, T0 + 1), (roll, T0 + 1), (old + 0.2, N)])
    over = io(P(t, ends, ends + 0.9))
    still = (1 - over) * (1 - P(t, old + 0.2, old + 0.6))  # nobody moves after the last month
    i = min(int(m), N - 1)
    f = a * ap(t, take)
    txt(c, "100,000 policies at the start", 1824, 118, "r", 28, SOFT, f, 1)
    f = a * ap(t, years)
    txt(c, f"month {min(int(m) + 1, N)} of {N}", 1824, 160, "b", 38, WHITE, f, 1)
    txt(c, f"she is {START + min(int(m), N) // 12}", 1824, 200, "s", 31, AMBER, f, 1)
    board(c, a * lerp(1, 0.35, over), dict.fromkeys(("act", "sick", "three", "start", "rec", "home", "dead", "dead_sick", "lapse"), 1))
    insurer(c, a * lerp(1, 0.35, over))
    mid = (AX + BW + CX) / 2
    # where the policies are
    for x, key, s, w, col in ((AX, "act", act, "pay premiums", TEAL), (CX, "sick", sick, "are paid", BLUE)):
        n = V(key, m) * (1 - over)
        f = a * ap(t, s)
        txt(c, f"{n:,.0f}", x + BW / 2, BY + 208, "b", 92, mix(WHITE, MUTED, over), f, 0.5)
        txt(c, w, x + BW / 2, BY + 264, "r", 30, SOFT, f * (1 - over), 0.5)
    for k, x in enumerate(SX):
        n = MANY * G["rec"][max(i - 1 - k, 0)]
        txt(c, f"{n:.0f}", x + SW / 2, LOW + 14, "b", 38, WHITE, a * still * ap(t, sick + 0.4), 0.5)
    txt(c, "three months, still paid", mid, SY + SW + 42, "s", 29, GREEN, a * (1 - over), 0.5)
    # the money, at the start of the month
    k1, k2, k3 = ap(t, prem), ap(t, ben), ap(t, costs)
    pipe(c, [(AX + 110, BY + BH + 4), (AX + 110, 836)], t, AMBER, a * k1 * still, 4, 0.7, 10)
    txt(c, MIO(V("gross", i) - V("credit", i)), AX + 138, 752, "b", 42, AMBER, a * k1 * still)
    txt(c, "premiums", AX + 138, 792, "r", 29, SOFT, a * k1 * still)
    pipe(c, [(CX + 110, 836), (CX + 110, BY + BH + 4)], t, BLUE, a * k2 * still, 4, 0.7, 10)
    pipe(c, [(mid, 836), (mid, SY + SW + 62)], t, BLUE, a * k2 * still, 3, 0.7, 10)
    txt(c, MIO(V("ben", i) + V("help", i)), CX + 138, 752, "b", 42, BLUE, a * k2 * still)
    txt(c, "benefits", CX + 138, 792, "r", 29, SOFT, a * k2 * still)
    txt(c, f"costs {MIO(V('exp', i) + V('claim_exp', i))}", CX + BW - 28, 896, "s", 32, MUTED, a * k3 * still, 1)
    # the people, at its end
    for s, key, col, pts, (nx, ny), al in (
        (dead, "dead", RED, [(AX - 14, UP), (108, UP)], (190, UP - 28), 0.5),
        (lapse, "lapse", PINK, [(AX - 14, LOW), (108, LOW)], (190, LOW - 28), 0.5),
        (start, "start", BLUE, [(AX + BW + 14, UP), (CX - 14, UP)], (mid, UP - 28), 0.5),
        (dead2, "dead_sick", RED, [(CX + BW + 14, UP), (1812, UP)], (1730, UP - 28), 0.5),
        (rec, "rec", GREEN, [(CX - 12, LOW), (SX[0] + SW + 12, LOW)], (CX - 32, LOW - 64), 0.5),
        (rec + 0.5, "home", GREEN, [(SX[2] - 12, LOW), (AX + BW + 14, LOW)], (AX + BW + 32, LOW - 64), 0.5),
    ):
        n = V(key, i)
        f = a * ap(t, s) * still
        word = dict(dead="die", lapse="cancel", start="claims begin", dead_sick="die", rec="", home="")[key]
        txt(c, f"{n:.0f} {word}".strip(), nx, ny, "b", 38 if word else 34, col, f, al)
        if t >= s and still > 0:  # dots on the way, as long as people move
            long = abs(pts[1][0] - pts[0][0])
            k = 3 if long > 200 else 2 if long > 100 else 1
            pipe(c, pts, t - s, mix(col, WHITE, 0.35), a * still * ap(t, s), k, 0.8, 10, "dots")
    v = ap(t, ends + 0.4)
    card(c, mid - 330, 404, 660, 150, WHITE, a * v, 20, INK, 3)
    txt(c, "67: all cover ends", mid, 468, "b", 46, WHITE, a * v, 0.5)
    txt(c, "and so does every benefit", mid, 518, "r", 32, SOFT, a * v, 0.5)


# ---------- a thousand policies, each of them a line ----------
LINES = D["lines"]  # [how it ends, when], and for a claim also [when it begins, when it ends, how]
ILL = sorted((v for v in LINES if len(v) > 2), key=lambda v: (v[2], v[3]))  # those with a claim, the earliest first
FIT = sorted((v for v in LINES if len(v) == 2), key=lambda v: (v[1], v[0]))  # the others, the shortest first
NI, NF = len(ILL), len(FIT)
COUNT = D["sample"]["many"]
EARLY = sum(START + v[2] / 12 < 50 for v in ILL)  # claims that begin before 50
ENDS = dict(lapse=PINK, dead=RED)
AFTER = dict(rec=GREEN, dead=RED, end=WHITE)


def s_fates(c, t, a, t0):
    T = lambda w, d=0: at("fates", w, d)
    S = lambda w, d=0: at("money", w, d)
    follow, half_, die, claims, rec, last = (
        T("Now follow"),
        T("More than half", 0.1),
        T("and seventy", 0.1),
        T("A hundred and"),
        T("Forty-five", 0.1),
        T("and fifty run", 0.1),
    )
    alone, late, short, early, decades, money = (
        S("Look at"),
        S("Almost four", 0.1),
        S("and most of them", 0.1),
        S("One in five", 0.1),
        S("Those can run", 0.1),
        S("and they take", 0.1),
    )
    only = io(P(t, alone - 0.3, alone + 0.9))  # from the thousand to the claims alone
    f = a * (1 - P(t, alone - 0.6, alone - 0.2))
    head(c, t, f, t0, "The results", "A thousand policies")
    head(c, t, a * P(t, alone - 0.1, alone + 0.3), alone - 0.1, "The results", "Which claims cost the most?")
    X = lambda m: 176 + m * 2.92
    top, bot = 262, 900
    q = a * ap(t, t0 + 0.2)
    for g in (30, 40, 50, 60, 67):
        x = X(12 * (g - START))
        line(c, x, top - 8, x, bot + 8, LINE, q * 0.8, 1.5)
        txt(c, str(g), x, bot + 42, "r", 26, MUTED, q, 0.5)
    txt(c, "age", X(12 * 25), bot + 42, "r", 26, MUTED, q, 0.5)
    txt(c, "Each line is one policy, sold at 30.", 176, 236, "r", 28, SOFT, q * ap(t, follow + 0.5) * (1 - P(t, alone - 0.6, alone - 0.2)))
    # the lines: those without a claim above, the claims below, which get more room when they are the subject
    now = month_at(t, [(follow + 0.5, 0), (die + 0.3, N)])
    room = io(P(t, claims - 0.2, claims + 0.9))
    hi = lerp(lerp(0.638, 3.9, room), (bot - top) / NI, only)  # the height of a line with a claim
    hf = max((bot - top - NI * hi - 8 * room) / NF, 0)  # and of one without
    dim = lerp(1, 0.4, room) * (1 - only)
    if dim > 0.01:
        edge = [(X(min(m, now)), top + (i + k) * hf) for i, (_, m) in enumerate(FIT) for k in (0, 1)]
        area(c, edge, [(X(0), y) for _, y in edge], mix(TEAL, INK, 0.2), a * dim * 0.9)
        red = ap(t, die)
        for kind, size, g in (("lapse", 2.6, 1 - 0.6 * red), ("dead", 2.6 + 2.4 * red, 1)):  # how they end
            for i, (how, m) in enumerate(FIT):
                if how == kind and m <= now:
                    circ(c, X(m), top + (i + 0.5) * hf, size, ENDS[how], a * g * (dim if how == "lapse" else max(dim, 0.7 * (1 - only))))
    y0 = bot - NI * hi
    w = hi * lerp(1, 0.74, room)
    edge = [(X(min(v[2], now)), y0 + (i + k) * hi) for i, v in enumerate(ILL) for k in (0, 1)]
    area(c, edge, [(X(0), y) for _, y in edge], mix(TEAL, INK, 0.2), a * 0.9 * lerp(1, 0.45, room) * (1 - only))
    for i, v in enumerate(ILL):
        y = y0 + (i + 0.5) * hi
        how, m, b, e, out_ = v
        g = a
        if only:  # those that are being talked about
            is_early = i < EARLY
            g *= lerp(1, 0.18, ap(t, late) * (1 - ap(t, early - 0.1)) if is_early else ap(t, early) * (1 - ap(t, money)))
        if now > b:
            col = BLUE if only < 0.5 or i >= EARLY else SKY
            line(c, X(b), y, X(min(e, now)), y, col, g, w)
        if out_ == "rec" and now > e:
            line(c, X(e), y, X(min(e + 3, now)), y, GREEN, g * (1 - only), w)
            line(c, X(min(e + 3, now)), y, X(min(m, now)), y, mix(TEAL, INK, 0.2), a * 0.9 * lerp(1, 0.45, room) * (1 - only), w)
        show = {"rec": ap(t, rec), "dead": ap(t, die), "end": ap(t, last)}[out_]
        circ(c, X(e), y, lerp(3.2, 4, only), AFTER[out_], g * show)
    # the counts
    r = 1536
    f = a * (1 - P(t, alone - 0.5, alone - 0.1))
    for s, n, l, col, y in (
        (half_, COUNT["lapse"], "cancelled", PINK, 312),
        (die, COUNT["dead"] + COUNT["dead_sick"], "die", RED, 402),
        (claims + 0.1, COUNT["claims"], "claims", BLUE, 560),
        (rec, COUNT["rec"], "end in recovery", GREEN, 650),
        (rec + 0.4, COUNT["dead_sick"], "end in death", RED, 730),
        (last, COUNT["end_sick"], "are paid to 67", WHITE, 810),
    ):
        small = y > 600
        g = f * ap(t, s)
        k = n if s > claims else round(n * clamp(ap(t, s, 1.6)))
        txt(c, f"{k}", r, y, "b", 50 if small else 72, col, g)
        txt(c, l, r + tw(f"{n}", "b", 50 if small else 72) + 16, y, "r", 28, SOFT, g)
    # the claims and the money, as two columns
    xa = X(240)
    line(c, xa, top - 14, xa, bot + 8, WHITE, a * ap(t, late) * 0.9, 3, [9, 9])
    f = a * ap(t, late - 0.2)
    share = sum(G["start"][: 240]) / sum(G["start"]), sum(D["money"][: 240]) / sum(D["money"])
    hh, yb = 560, 862
    for i, (l, k, s) in enumerate((("claims", share[0], late), ("money", share[1], money))):
        x = 1548 + i * 144
        g = a * ap(t, s)
        e = out(P(t, s, s + 0.7))
        rect(c, x, yb - hh * (1 - k) * e, 132, hh * (1 - k) * e, BLUE, a, 8)
        v = ap(t, early) if i == 0 else 1
        rect(c, x, yb - hh, 132, hh * k - 5, SKY, g * v, 8)
        txt(c, f"{1 - k:.0%}", x + 66, yb - hh * (1 - k) / 2 + 12, "b", 40, INK, g, 0.5)
        txt(c, f"{k:.0%}", x + 66, yb - hh + hh * k / 2 + 10, "b", 40, INK, g * v, 0.5)
        txt(c, l, x + 66, yb + 42, "s", 30, WHITE, g, 0.5)
    each = [sum(D["money"][i:j]) / sum(G["start"][i:j]) for i, j in ((240, N), (0, 240))]
    for s, y, l, v, col, s2 in ((late, 640, "begin after 50", each[0], BLUE, short), (early, 796, "begin before 50", each[1], SKY, decades)):
        g = a * ap(t, s)
        card(c, 200, y - 54, 440, 128, col, g, 16, INK)
        txt(c, l, 228, y, "b", 40, col, g)
        txt(c, f"about {eur(round(v, -3))} a claim", 228, y + 48, "r", 32, SOFT, a * ap(t, s2))
    note(
        c,
        "An illustration: the policies are drawn so that their numbers follow the model’s expected counts.",
        a * ap(t, follow + 0.5),
    )


YR = {k: [sum(G[k][i : i + 12]) for i in range(0, N, 12)] for k in G}
SPENT = [sum(v) for v in zip(G["ben"], G["help"], G["exp"], G["claim_exp"])]


def running(share, gross, spent):
    """the insurer's money on one policy, added up month by month, when she pays this share of the maximum"""
    return np.concatenate([[0], np.cumsum(share * np.array(gross) - np.array(spent))])


SUM = running(D["share"], G["gross"], SPENT)
PEAK = int(SUM.argmax())


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "What is left for the insurer?")
    first, then, turn, even = (
        T("The first year", 0.1),
        T("Then, for", 0.1),
        T("From fifty-two", 0.1),
        T("it comes out", 0.1),
    )
    now = month_at(t, [(first - 0.1, 0), (first + 0.5, 12), (then, 12), (turn - 0.2, PEAK), (turn, PEAK), (even + 0.2, N)])
    X = lambda m: 210 + m * 3.5
    q = a * ap(t, t0 + 0.2)
    # every year's money in and out
    y0, K = 436, 0.155
    txt(c, "Every year: premiums in, benefits and costs out", 96, 236, "s", 30, WHITE, q)
    for y in range(YEARS):
        e = clamp(now / 12 - y)
        x = X(12 * y) + 3
        up = YR["gross"][y] - YR["credit"][y]
        dn, co = YR["ben"][y] + YR["help"][y], YR["exp"][y] + YR["claim_exp"][y]
        rect(c, x, y0 - up * K * e, 36, up * K * e, AMBER, a, 4)
        rect(c, x, y0 + 2, 36, co * K * e, MUTED, a, 4)
        rect(c, x, y0 + 2 + co * K * e, 36, dn * K * e, BLUE, a, 4)
    line(c, X(0), y0 + 1, X(N), y0 + 1, MUTED, q, 2)
    for i, (l, col) in enumerate((("premiums", AMBER), ("benefits", BLUE), ("costs", MUTED))):
        x = 1290 + i * 186
        rect(c, x, 214, 24, 24, col, q, 5)
        txt(c, l, x + 34, 236, "r", 27, SOFT, q)
    # the running total
    b, K = 858, 0.0335
    Y = lambda v: b - v * K
    txt(c, "Added up, for one policy sold", 96, 664, "s", 30, WHITE, q)
    line(c, X(0), b, X(N), b, MUTED, q, 2)
    txt(c, "€0", X(0) - 14, b + 9, "r", 26, MUTED, q, 1)
    for g in (30, 40, 52, 60, 67):
        txt(c, str(g), X(12 * (g - START)), 932, "r", 26, MUTED, q, 0.5)
    txt(c, "age", X(12 * 26), 932, "r", 26, MUTED, q, 0.5)
    k = int(now)
    pts = [(X(m), Y(SUM[m])) for m in range(k + 1)]
    if k < N and now > 0:
        pts.append((X(now), Y(lerp(SUM[k], SUM[k + 1], now - k))))
    if len(pts) > 1:
        up = [(x, min(y, b)) for x, y in pts]
        dn = [(x, max(y, b)) for x, y in pts]
        area(c, up, [(x, b) for x, _ in up], GREEN, a * 0.25)
        area(c, dn, [(x, b) for x, _ in dn], RED, a * 0.5)
        poly(c, pts, WHITE, a, 5)
        circ(c, *pts[-1], 10, INK, a)
        circ(c, *pts[-1], 10, WHITE, a, 4)
    f = a * ap(t, first + 0.4) * (1 - P(t, turn - 0.4, turn))
    txt(c, f"first year: {eur(YR['net'][0])}", X(14), b + 44, "b", 34, RED, f)
    f = a * ap(t, turn - 0.2)
    line(c, X(PEAK), Y(SUM[PEAK]) + 14, X(PEAK), y0 - 130, WHITE, f * 0.7, 2.5, [8, 9])
    txt(c, eur(SUM[PEAK]), X(PEAK) + 16, Y(SUM[PEAK]) - 24, "b", 42, WHITE, f)
    txt(c, eur(SUM[-1]), X(N) - 30, b + 46, "b", 42, WHITE, a * ap(t, even), 1)
    note(c, "Expected amounts for one policy, without interest", a * ap(t, first))


MORE = D["more"]  # the same policy when 30% more claims begin


def s_whatif(c, t, a, t0):
    T = lambda w, d=0: at("whatif", w, d)
    head(c, t, a, t0, "What if?", "30% more claims begin")
    at62, short, cut, even, why = (
        T("At sixty-two", 0.1),
        T("four thousand", -0.2),
        T("So it would", 0.1),
        T("At seventy-seven", 0.1),
        T("That is why", 0.1),
    )
    pill(c, 1824 - tw("our own run, not one of delib’s", "s", 25) - 44, 128, "our own run, not one of delib’s", AMBER, a * ap(t, t0 + 0.5), 25)
    share = month_at(t, [(cut + 0.5, D["share"]), (even + 0.2, MORE["share"])])
    # the running total
    X = lambda m: 210 + m * 2.3
    b, K = 604, 0.0385
    Y = lambda v: b - v * K
    q = a * ap(t, t0 + 0.3)
    txt(c, "The insurer’s money on one policy, added up", 96, 236, "s", 30, WHITE, q)
    line(c, X(0), b, X(N), b, MUTED, q, 2.5)
    txt(c, "€0", X(0) - 14, b + 9, "r", 26, MUTED, q, 1)
    for g in (30, 40, 50, 60, 67):
        txt(c, str(g), X(12 * (g - START)), 906, "r", 26, MUTED, q, 0.5)
    txt(c, "age", X(12 * 25), 906, "r", 26, MUTED, q, 0.5)
    base = [(X(m), Y(SUM[m])) for m in range(0, N + 1, 3)]
    poly(c, base, MUTED, q, 4, 1, [10, 10])
    e = io(P(t, cut + 0.3, even))  # under the line when the new hill rises above it
    txt(c, "as before", X(276), Y(SUM[276]) + lerp(-24, 44, e), "r", 28, mix(MUTED, WHITE, 0.3 * e), q * (1 - math.sin(math.pi * e)), 0.5)
    R = running(share, MORE["gross"], MORE["out"])
    p = io(P(t, at62 - 0.4, short + 0.4))
    if p > 0:
        k = max(int(p * N), 1)
        pts = [(X(m), Y(R[m])) for m in range(k + 1)]
        area(c, [(x, min(y, b)) for x, y in pts], [(x, b) for x, _ in pts], GREEN, a * 0.22)
        area(c, [(x, max(y, b)) for x, y in pts], [(x, b) for x, _ in pts], RED, a * 0.45)
        poly(c, pts, WHITE, a, 6)
        circ(c, *pts[-1], 11, INK, a)
        circ(c, *pts[-1], 11, WHITE, a, 4)
    f = a * ap(t, short + 0.3)
    v = R[-1]
    txt(c, eur(v), X(N) - 26, Y(v) + (18 if v < -400 else 64), "b", 46, RED if v < -400 else WHITE, f, 1)
    # the two prices
    bot, K, x, w = 884, 6.5, 1420, 190
    y0, y1 = bot - TOP * K, bot - share * TOP * K
    f = a * ap(t, at62 - 0.3)
    line(c, x - 30, bot + 2, x + w + 30, bot + 2, MUTED, f, 2.5)
    stripes(c, x, y0, w, y1 - y0 - 5, AMBER, f, 8, 0.2)
    rect(c, x, y1, w, bot - y1, AMBER, f, 10)
    line(c, x - 22, y0, x + w + 22, y0, WHITE, f, 6)
    txt(c, eur(share * TOP), x + w / 2, y1 + 70, "b", 60, INK, f, 0.5)
    txt(c, "she pays", x + w / 2, y1 + 110, "s", 29, INK, f, 0.5)
    txt(c, eur(TOP), x + w + 38, y0 + 4, "b", 40, WHITE, f)
    txt(c, "maximum", x + w + 38, y0 + 40, "r", 27, SOFT, f)
    g = a * ap(t, cut)
    ym = max((y0 + y1) / 2, y0 + 70)
    txt(c, "discount", x + w + 38, ym + 30, "b", 32, AMBER, f)
    txt(c, eur(TOP - share * TOP), x + w + 38, ym + 68, "s", 30, SOFT, f)
    arrow(c, x - 52, bot - PAYS * K, x - 52, bot - MORE["pays"] * K, AMBER, g, 7, io(P(t, cut + 0.4, even + 0.2)))
    v = ap(t, why)
    card(c, 250, 690 + 14 * (1 - v), 640, 128, AMBER, a * v, 18, mix(INK, AMBER, 0.16), 2.5)
    txt(c, "Two prices: room for bad years", 570, 768 + 14 * (1 - v), "b", 38, WHITE, a * v, 0.5)
    note(c, "delib’s rates for the start of a claim × 1.3, set for this video. She would pay the higher price from the first month on. Without interest.", a * ap(t, t0 + 0.5))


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
            ("BU_DE_S", "the model", "the model"),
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
    txt(c, "delib/products/berufsunfaehigkeit", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "job", "prices"), ("The model", "model", "month"), ("The results", "fates", "whatif")],
)
