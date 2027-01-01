"""Riester Pension explainer: the product, and the Riester_DE_S model of delib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber what she pays in, purple what the state adds, lime the account and its
# interest, teal what she gets from sixty-seven on, pink cancellations, light grey a move to another provider, blue
# deaths and what a family gets, red charges and expenses, white the contracts in force.
D = film.data
S, C, X60 = D["1"], D["conv"], D["exit"]  # the contract of the video, its pension, and a way out at sixty
K, T0, N, AGE0 = S["K"], S["T"], S["n"], S["age0"]  # the pension starts in year 17, month 204, at 67
OWN, DUE, AV, GUAR, STATE = (S[k] for k in ("own", "due", "av", "guar", "state"))
IN = GUAR[:K] + [C["guar"]]  # everything paid in by 50, 51 ... 67, with what still comes on the last day
HERS = [v - s for v, s in zip(IN, STATE[:K] + [STATE[K + 1]])]  # and her part of it
ACC = AV[:K] + [C["account"]]  # the account at the same ages, with what is added on the last day
YEAR = 12 * C["month"]  # the pension of a year
eur = lambda v, d=0: f"{'−' if v < 0 else ''}€{abs(v):,.{d}f}"


# ---------- shapes ----------
def cross(c, x, y, s, col, a=1.0, w=4):
    line(c, x - s, y - s, x + s, y + s, col, a, w)
    line(c, x - s, y + s, x + s, y - s, col, a, w)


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


def state(c, x, y, h, col, a):
    """the state, as a building with columns, (x, y) = the middle of its foot, h = height"""
    if a < 0.004:
        return
    w = h * 1.1
    rect(c, x - w / 2, y - h * 0.1, w, h * 0.1, col, a, 2)
    rect(c, x - w * 0.44, y - h * 0.19, w * 0.88, h * 0.06, col, a, 2)
    for i in range(4):
        rect(c, x - w * 0.38 + i * w * 0.22, y - h * 0.6, w * 0.1, h * 0.39, col, a, 2)
    rect(c, x - w * 0.44, y - h * 0.69, w * 0.88, h * 0.07, col, a, 2)
    p = skia.Path()
    p.moveTo(x - w * 0.5, y - h * 0.72)
    p.lineTo(x, y - h)
    p.lineTo(x + w * 0.5, y - h * 0.72)
    p.close()
    c.drawPath(p, pt(col, a))


def both(c, x, y, h, own, due, k, a, r=5):
    """a bar of what comes in: her part in amber, then the state's in purple"""
    rect(c, x, y, max(0, own * k - 2), h, AMBER, a, r)
    rect(c, x + own * k + 2, y, max(0, due * k - 2), h, PURPLE, a, r)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "Germany", 104, 232 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Riester", "Pension")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 402 + i * 172 + 30 * (1 - v), "b", 176, WHITE, a * v)
    v = ap(t, 0.8, 0.8)
    txt(c, "Riester-Rente", 104, 660 + 20 * (1 - v), "s", 58, SOFT, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 752 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "delib · Riester_DE_S", 104, 826 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # two of them pay into one account, and a pension comes out
    sv, st = T("is a savings", -0.2), T("that the state", -0.1)
    x, y, w, h = 1246, 470, 290, 330
    f, g = a * ap(t, sv), a * ap(t, st)
    left, right = [(1165, 372), (1346, 372), (1346, 520)], [(1602, 372), (1436, 372), (1436, 520)]
    grow = P(t, sv + 0.4, film.ST["title"] + 7.4)
    pipe(c, left, t, AMBER, f, 4, 0.55, 9, "line")
    pipe(c, right, t, PURPLE, g, 4, 0.55, 9, "line")
    c.drawPath(cup(x, y, w, h), pt(INK, f * 0.6))
    two = P(t, st + 0.5, film.ST["title"] + 7.4)
    liquid(c, x, y, w, h, 150 * grow + 120 * two, t, f, LIME)
    liquid(c, x, y, w, h, 150 * grow + 50 * two, t, f, PURPLE)
    liquid(c, x, y, w, h, 150 * grow, t, f, AMBER)
    c.drawPath(cup(x, y, w, h), pt(SOFT, f * 0.85, 5, True))
    pipe(c, left, t, AMBER, f, 4, 0.55, 9, "dots")
    pipe(c, right, t, PURPLE, g, 4, 0.55, 9, "dots")
    person(c, 1102, 448, 150, AMBER, f)
    state(c, 1682, 448, 150, PURPLE, g)
    txt(c, "She pays in", 1102, 268, "s", 34, AMBER, f, 0.5)
    txt(c, "So does the state", 1682, 268, "s", 34, PURPLE, g, 0.5)
    u = T("Here is", 0.2)
    g = a * ap(t, u)
    pipe(c, [(x + w, 768), (1614, 768)], t, TEAL, g, 2, 0.8, 8)
    line(c, 1610, 800, 1824, 800, MUTED, g, 3)
    for j in range(13):
        e = out(P(t, u + 0.2 + j * 0.06, u + 0.7 + j * 0.06))
        rect(c, 1618 + j * 16, 800 - 84 * e, 11.5, 84 * e, TEAL, a * (1 - 0.95 * io(P(j, 3, 13))), 3)
    txt(c, "A pension for life", 1824, 856, "s", 34, TEAL, g, 1)
    txt(c, "Her account", x + w / 2, 856, "s", 34, LIME, f, 0.5)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "A savings plan that the state pays into")
    q = a * ap(t, t0 + 0.2)
    txt(
        c,
        "Riester-Rente: a private pension plan, with an allowance (Zulage) from the state",
        96,
        240,
        "r",
        29,
        MUTED,
        q,
    )
    earn, kid, year, adds, for_her, for_kid, go, cash, rest = (
        T(w, -0.1)
        for w in (
            "She earns",
            "and has one",
            "This year",
            "The state adds",
            "a hundred and seventy-five for",
            "and three hundred",
            "At sixty-seven",
            "she gets some",
            "and the rest",
        )
    )
    # this year, in one long bar
    x0, y0, h, k = 420, 356, 92, 0.83
    own, due, child = OWN[0], DUE[0], DUE[0] - 175
    f = a * ap(t, year)
    rect(c, x0, y0, (own + due) * k, h, LINE, f * 0.55, 8)
    txt(c, "This year", 96, y0 + 44, "s", 38, WHITE, f)
    txt(c, "€1,680 from both", 96, y0 + 84, "r", 28, SOFT, a * ap(t, adds + 0.9))
    e1, e2 = out(P(t, T("she pays in"), T("she pays in") + 0.8)), out(P(t, adds + 0.1, adds + 0.8))
    rect(c, x0, y0, own * k * e1 - 2, h, AMBER, a * (e1 > 0), 8)
    f = a * ap(t, T("she pays in"))
    txt(c, eur(own), x0, y0 - 20, "b", 50, AMBER, f)
    txt(c, "from her", x0 + tw(eur(own), "b", 50) + 16, y0 - 20, "r", 30, SOFT, f)
    xs = x0 + own * k + 2
    f = a * ap(t, adds)
    split = 6 * out(P(t, for_her, for_her + 0.4))
    rect(c, xs, y0, (175 * k - split) * clamp(e2 * due / 175), h, PURPLE, a * (e2 > 0), 8 if split else 0)
    rect(c, xs + 175 * k, y0, child * k * clamp((e2 * due - 175) / child), h, PURPLE, a * (e2 * due > 175), 8)
    txt(c, eur(due), xs, y0 - 20, "b", 50, PURPLE, f)
    txt(c, "from the state", xs + tw(eur(due), "b", 50) + 16, y0 - 20, "r", 30, SOFT, f)
    for v, l, s, xx in (
        (175, "for her", for_her, xs + 175 * k / 2),
        (child, "for the child", for_kid, xs + 175 * k + child * k / 2),
    ):
        g = a * ap(t, s)
        txt(c, eur(v), xx, y0 + 58, "b", 36, INK, g, 0.5)
        txt(c, l, xx, y0 + h + 36, "r", 28, SOFT, g, 0.5)
    # her whole life with the plan: one bar a year
    Y, pw, kk = 884, 26.6, 312 / C["cash"]
    X = lambda i: 150 + (i + (i > K)) * pw  # the cash has a bar of its own, before the pension starts
    line(c, 130, Y, 1824, Y, MUTED, q, 2)
    for i in range(0, 61, 5):
        txt(c, str(AGE0 + i), X(i) + 11, Y + 36, "r", 25, MUTED, q, 0.5)
    txt(c, "age", 136, Y + 36, "r", 24, MUTED, q, 1)
    txt(c, "one bar = one year", X(0), Y + 78, "r", 25, MUTED, a * ap(t, go))
    g = month_at(t, [(go, 0), (cash - 0.1, K + 1)])
    for i in range(K):
        e = ap(t, T("she pays in", 0.2)) if i == 0 else out(clamp((g - i) * 1.6 + 1))
        e3 = ap(t, adds + 0.2) if i == 0 else e
        rect(c, X(i), Y - OWN[i] * kk * e, 22, OWN[i] * kk * e, AMBER, a, 3)
        rect(c, X(i), Y - OWN[i] * kk * e - 2 - DUE[i] * kk * e3, 22, DUE[i] * kk * e3, PURPLE, a * (e3 > 0), 2)
    e = out(P(t, cash, cash + 0.8))
    xc = X(K)
    rect(c, xc, Y - C["cash"] * kk * e, 22, C["cash"] * kk * e, TEAL, a, 4)
    f = a * ap(t, cash + 0.3)
    txt(c, eur(C["cash"]), xc + 42, Y - 312 + 42, "b", 50, TEAL, f)
    txt(c, "in cash", xc + 42 + tw(eur(C["cash"]), "b", 50) + 16, Y - 312 + 42, "r", 33, SOFT, f)
    for i in range(K + 1, 61):
        s = rest + 0.2 + (i - K - 1) * 0.03
        e = out(P(t, s, s + 0.4))
        rect(c, X(i), Y - YEAR * kk * e, 22, YEAR * kk * e, TEAL, a * (1 - 0.94 * io(P(i, 34, 61))), 3)
    f = a * ap(t, rest + 0.3)
    txt(c, f"{eur(C['month'])} a month", xc + 130, Y - 96, "b", 50, TEAL, f)
    txt(c, "for life", xc + 130 + tw(f"{eur(C['month'])} a month", "b", 50) + 16, Y - 96, "r", 33, SOFT, f)
    # she walks along, and her child stays behind when it is grown up
    px = X(g) + 11 if g < K else lerp(X(K - 1), X(K + 1), g - K) + 11
    i = min(K - 1, int(g))
    top = (OWN[i] + DUE[i]) * kk if g < K else 0
    top *= ap(t, T("she pays in", 0.2)) if g == 0 else 1
    f = a * ap(t, T("a woman"))
    person(c, px, Y - top - 6, 92, WHITE, f)
    txt(c, str(AGE0 + min(K, int(g + 0.02))), px, Y - top - 110, "b", 34, WHITE, f, 0.5)
    kf = a * ap(t, kid) * (1 - P(g, 1.6, 2.2))
    person(c, px + 36, Y - top - 6, 58, WHITE, kf)
    off = 1 - P(t, go - 0.2, go + 0.2)
    txt(c, "earns €42,000 a year", 250, Y - 128, "s", 32, WHITE, a * ap(t, earn) * off)
    txt(c, "one child", 250, Y - 84, "s", 32, WHITE, a * ap(t, kid) * off)


def s_rule(c, t, a, t0):
    T = lambda w, d=0: at("rule", w, d)
    head(c, t, a, t0, "How it works", "Why €1,205?")
    tgt, counts, pays, grown, stop, up, low, moth, sixty, adds = (
        T(w, -0.1)
        for w in (
            "The target is",
            "The state's money",
            "and she pays the",
            "Once her",
            "the three hundred",
            "and her own",
            "With low",
            "A mother",
            "pays just",
            "and the state adds",
        )
    )
    x0, h, k, kid = 640, 96, 0.66, DUE[0] - DUE[2]
    # last year's pay, and four percent of it, enlarged
    f = a * ap(t, t0 + 0.3)
    w = 0.04 * S["pay"][0] * k
    txt(c, "Her pay last year", 96, 262, "s", 32, WHITE, f)
    txt(c, eur(S["pay"][0]), 96 + tw("Her pay last year", "s", 32) + 18, 262, "r", 32, SOFT, f)
    rect(c, x0, 238, w, 26, MUTED, f * 0.55, 4)
    g = a * ap(t, tgt)
    rect(c, x0, 238, w * 0.04, 26, WHITE, g, 3)
    z = io(P(t, tgt + 0.2, tgt + 1.0))
    area(
        c,
        [(x0, 268), (x0 + w * 0.04, 268)],
        [(x0, 268 + 50 * z), (x0 + lerp(w * 0.04, w, z), 268 + 50 * z)],
        WHITE,
        g * 0.2,
    )

    def row(y, s, l1, l2, target, l3=None):
        """the labels of a row, and the frame that is to be filled"""
        f = a * ap(t, s)
        txt(c, l1, 96, y + 32, "s", 36, WHITE, f)
        txt(c, l2, 96, y + 72, "r", 29, SOFT, f)
        if l3:
            txt(c, l3, 96, y + 110, "m", 25, MUTED, f)
        rect(c, x0 - 5, y - 5, target * k + 10, h + 10, INK, f, 11)
        rect(c, x0 - 5, y - 5, target * k + 10, h + 10, WHITE, f * 0.8, 11, 2.5)

    # this year
    y = 322
    row(y, tgt + 0.7, "This year", f"4% of it: {eur(0.04 * S['pay'][0])}", OWN[0] + DUE[0])
    e1, e2 = out(P(t, pays, pays + 0.7)), out(P(t, counts, counts + 0.7))
    xr = x0 + OWN[0] * k
    rect(c, xr + 2 + DUE[0] * k * (1 - e2), y, DUE[0] * k * e2 - 2, h, PURPLE, a, 6)
    rect(c, x0, y, OWN[0] * k * e1 - 2, h, AMBER, a, 6)
    txt(c, f"{eur(DUE[0])} from the state", xr + DUE[0] * k / 2, y + 60, "b", 30, INK, a * ap(t, counts + 0.3), 0.5)
    txt(c, f"{eur(OWN[0])} from her", x0 + 28, y + 62, "b", 40, INK, a * ap(t, pays + 0.3))
    # two years on: the child's part goes, and hers fills the gap
    y = 524
    row(y, grown, "In two years", f"4% of her pay: {eur(0.04 * S['pay'][2])}", OWN[2] + DUE[2])
    f = a * ap(t, grown)
    person(c, 424, y + 34, 68 * (0.62 + 0.38 * io(P(t, grown + 0.2, grown + 1.2))), WHITE, f)
    m, e, lift = P(t, grown + 0.1, grown + 0.6), io(P(t, up, up + 0.9)), io(P(t, stop + 0.1, stop + 1.0))
    xr = x0 + (OWN[2] + DUE[2]) * k
    both_ = OWN[2] - kid
    rect(c, x0, y, (both_ + kid * e) * k * m - 2, h, AMBER, a, 6)
    rect(c, xr - DUE[2] * k + 2, y, DUE[2] * k * m - 2, h, PURPLE, a, 6)
    rect(c, xr - (DUE[2] + kid) * k + 2, y - 70 * lift, kid * k * m - 2, h, PURPLE, a * (1 - lift), 6)
    txt(c, eur(kid), xr - (DUE[2] + kid / 2) * k, y + 60 - 70 * lift, "b", 30, INK, f * (1 - lift) * m, 0.5)
    txt(c, eur(DUE[2]), xr - DUE[2] * k / 2, y + 60, "b", 30, INK, f, 0.5)
    txt(c, f"{eur(lerp(both_, OWN[2], e))} from her", x0 + 28, y + 62, "b", 40, INK, f * ap(t, up))
    # low pay: almost all of it comes from the state
    y = 726
    M = D["4"]
    row(y, moth, "A mother of two", f"4% of {eur(M['pay'])}: {eur(0.04 * M['pay'])}", 0.04 * M["pay"], "Projection[4]")
    e1, e2 = out(P(t, sixty, sixty + 0.5)), out(P(t, adds, adds + 0.8))
    rect(c, x0, y, M["own"] * k * e1 - 2, h, AMBER, a, 5)
    rect(c, x0 + M["own"] * k + 2, y, M["due"] * k * e2 - 2, h, PURPLE, a, 6)
    txt(c, f"{eur(M['due'])} from the state", x0 + M["own"] * k + 28, y + 62, "b", 40, INK, a * ap(t, adds + 0.3))
    xr = x0 + (M["own"] + M["due"]) * k + 30
    f = a * ap(t, sixty)
    txt(c, f"{eur(M['own'])} from her", xr, y + 42, "b", 40, AMBER, f)
    txt(c, "the least that she has to pay", xr, y + 84, "r", 29, SOFT, f)
    f = a * ap(t, low)
    h2 = D["7"]
    s_ = f"Who pays less gets less: {eur(h2['own'], 2)} from her would bring {eur(h2['due'], 2)}, as in Projection[7]."
    txt(c, s_, 96, 920, "r", 26, MUTED, f)
    txt(c, "No more than €2,100 a year counts, with the state’s money in it.", 96, 958, "r", 26, MUTED, f)


def s_account(c, t, a, t0):
    T = lambda w, d=0: at("account", w, d)
    head(c, t, a, t0, "How it works", "Where the money goes")
    ch, rest, intr, first, less, law, day, every, hers, its = (
        T(w, -0.1)
        for w in (
            "Charges come",
            "and the rest",
            "here, two",
            "In the first",
            "so the account",
            "But the law",
            "On the day",
            "every euro",
            "hers, and",
            "and the state's",
        )
    )
    f = a * ap(t, t0 + 0.2)
    # the year that the picture has reached
    u = month_at(t, [(rest + 0.2, 0), (first - 0.2, 1.2), (less + 1.8, 7), (day - 0.3, 7), (every, K)])
    i = min(K - 1, int(u))
    now = lerp(ACC[i], ACC[i + 1], u - i)
    # what comes in, what goes out, and the account
    x, y, w, h = 150, 468, 300, 400
    cx = x + w / 2
    for part in ("line", "dots"):
        pipe(c, [(cx, 364), (cx, 480)], t, AMBER, f if part == "line" else a * ap(t, rest), 2, 0.8, 8, part)
        pipe(c, [(426, 300), (486, 300)], t, RED, a * ap(t, ch), 2, 0.9, 7, part)
    card(c, 96, 236, 330, 128, LINE, f, 14, INK)
    txt(c, "Paid in this year", 120, 276, "r", 27, SOFT, f)
    txt(c, eur(OWN[0]), 120, 332, "b", 42, AMBER, f)
    txt(c, f"+ {eur(DUE[0])}", 120 + tw(eur(OWN[0]), "b", 42) + 14, 332, "b", 42, PURPLE, f)
    g = a * ap(t, ch)
    card(c, 486, 236, 306, 182, RED, g, 14, INK)
    txt(c, "Charges", 510, 278, "s", 31, WHITE, g)
    txt(c, "4% of each payment,", 510, 316, "r", 25, RED, g)
    txt(c, "€12 a year, and for five", 510, 348, "r", 25, RED, g)
    txt(c, f"years {eur(0.025 * 33600 / 5)} more", 510, 380, "r", 25, RED, g)
    kv = (h - 46) / C["account"]
    c.drawPath(cup(x, y, w, h), pt(INK, f * 0.6))
    liquid(c, x, y, w, h, now * kv * ap(t, rest, 1.0), t, f, LIME)
    c.drawPath(cup(x, y, w, h), pt(SOFT, f * 0.85, 5, True))
    txt(c, "The account", cx, 914, "s", 30, LIME, f, 0.5)
    txt(c, eur(now), cx, 956, "s", 30, WHITE, a * ap(t, rest), 0.5)
    g = a * ap(t, rest + 0.5)
    pipe(c, [(690, 640), (454, 640)], t, LIME, g, 4, 0.6, 7)
    txt(c, "interest", 500, 618, "s", 30, LIME, g)
    txt(c, "2.3% a year", 500, 692, "b", 40, LIME, a * ap(t, intr))
    wrap(
        c,
        ["The insurer sets it", "every year. Here, it is", "the model’s assumption."],
        500,
        732,
        "r",
        24,
        MUTED,
        a * ap(t, intr + 0.6),
        lh=1.28,
    )
    # everything paid in, and the account: the first seven years, and then all seventeen
    z = io(P(t, day - 0.2, every))
    x0, x1, yb = 950, 1610, 896
    U, V = math.exp(lerp(math.log(7.15), math.log(K), z)), math.exp(lerp(math.log(21500), math.log(51000), z))
    Xc, Yc = lambda q: x0 + q / U * (x1 - x0), lambda v: yb - v / V * 560
    line(c, x0, 253, x0 + 30, 253, WHITE, f, 4)
    txt(c, "Everything paid in", x0 + 44, 262, "s", 29, WHITE, f)
    line(c, x0, 301, x0 + 30, 301, LIME, a * ap(t, rest), 7)
    txt(c, "The account", x0 + 44, 310, "s", 29, LIME, a * ap(t, rest))
    line(c, x0, yb, x1, yb, MUTED, f, 2)
    for v in (5, 10, 15, 20, 30, 40, 50):
        g = f * P(Yc(v * 1000), 318, 338) * (1 if v in (10, 20, 30, 40, 50) else 1 - P(z, 0.1, 0.5))
        line(c, x0, Yc(v * 1000), x1, Yc(v * 1000), LINE, g, 1.5)
        txt(c, f"€{v},000", x0 - 14, Yc(v * 1000) + 8, "r", 24, MUTED, g, 1)
    for q in range(K + 1):
        d = 1 if q % 5 == 0 or q == K else 1 - P(z, 0.05, 0.4)
        txt(c, str(AGE0 + q), Xc(q), yb + 36, "r", 24, MUTED, f * d * (1 - P(Xc(q), x1 + 2, x1 + 30)), 0.5)
    txt(c, "age", x0 - 36, yb + 36, "r", 24, MUTED, f, 1)
    us = [q for q in range(K + 1) if q < u] + [u]
    at_ = lambda s, q: lerp(s[int(q)], s[min(K, int(q) + 1)], q - int(q))
    up, mid, lo = ([(Xc(q), Yc(at_(s, q))) for q in us] for s in (IN, HERS, ACC))
    short = [j for j, q in enumerate(us) if at_(ACC, q) < at_(IN, q)]  # while the account is worth less

    def chart(e, thin=1.0):
        """the two amounts as they grow; e is the opacity of the gap between them"""
        area(c, mid, [(px, yb) for px, _ in mid], AMBER, f * 0.42)
        area(c, up, mid, PURPLE, f * 0.6)
        area(c, [up[j] for j in short], [lo[j] for j in short], RED, a * e)
        poly(c, up, WHITE, f, (3 + 5 * ap(t, law) * (1 - ap(t, day))) * thin)
        poly(c, lo, LIME, a * ap(t, rest), 6 * thin)

    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x0 - 2, 318, x1 + 14, yb + 1))
    chart(ap(t, less) * (1 - z))
    c.restore()
    circ(c, *lo[-1], 9, LIME, a * ap(t, rest))
    # a lens on the gap
    g = a * ap(t, less + 0.5) * (1 - P(t, day - 0.5, day - 0.1))
    if g > 0.01:
        px, py, lx, ly, r = Xc(2), (Yc(IN[2]) + Yc(ACC[2])) / 2, 1120, 444, 112
        for dx in (-1, 1):
            line(c, px + dx * 18, py, lx + dx * r * 0.97, ly + 26, WHITE, g * 0.5, 2)
        circ(c, px, py, 18, WHITE, g, 2.5)
        circ(c, lx, ly, r, INK, g)
        c.save()
        c.clipPath(skia.Path.Circle(lx, ly, r), True)
        c.translate(lx, ly)
        c.scale(r / 18, r / 18)
        c.translate(-px, -py)
        chart(g, 18 / r * 1.4)
        c.restore()
        circ(c, lx, ly, r, WHITE, g, 4)
        txt(c, f"{eur(IN[2] - ACC[2])} less", lx + r + 26, ly + 2, "b", 40, RED, g)
        txt(c, "than was paid in", lx + r + 26, ly + 42, "r", 29, SOFT, g)
    # the day that counts
    pill(c, x0 + 322, 230, "guaranteed by law", WHITE, a * ap(t, law), 22)
    g = a * ap(t, day + 0.9)
    line(c, x1, 322, x1, yb, WHITE, g, 3, [6, 8])
    txt(c, "her pension", x1, 268, "s", 27, WHITE, g, 0.5)
    txt(c, "starts", x1, 302, "s", 27, WHITE, g, 0.5)
    g = a * ap(t, every)
    yt = Yc(IN[K])
    brace(c, x1 + 30, yt, yb, WHITE, g, 3)
    txt(c, eur(IN[K]), x1 + 48, yt + 6, "b", 38, WHITE, g)
    txt(c, "must be there", x1 + 48, yt + 40, "r", 25, SOFT, g)
    for s, v, yy, col, l in (
        (hers, HERS[K], yb - 62, AMBER, "hers"),
        (its, IN[K] - HERS[K], yb - 158, PURPLE, "the state’s"),
    ):
        g = a * ap(t, s)
        txt(c, l, x1 + 48, yy, "r", 26, SOFT, g)
        txt(c, eur(v), x1 + 48, yy + 38, "b", 34, col, g)


def s_leave(c, t, a, t0):
    T = lambda w, d=0: at("leave", w, d)
    head(c, t, a, t0, "How it works", "If she wants out")
    can, back, tax, mov, along, stop, stays, guar, five = (
        T(w, -0.1)
        for w in (
            "If she cancels",
            "the state takes",
            "and the tax",
            "If she moves",
            "the state's money moves",
            "And if she",
            "the contract stays",
            "and so does",
            "More than one",
        )
    )
    f = a * ap(t, t0 + 0.2)
    txt(c, f"At sixty, say, with {eur(X60['av'])} in the account", 96, 240, "r", 31, SOFT, f)
    w, bw = 560, 480
    k = bw / X60["av"]
    ours, theirs = (X60["av"] - X60["state"]) * k, X60["state"] * k
    for j, (s, col, l) in enumerate(
        ((can, PINK, "She cancels"), (mov, SOFT, "She moves to another provider"), (stop, LIME, "She stops paying"))
    ):
        x, xb = 96 + j * 584, 96 + j * 584 + 40
        g = a * ap(t, s)
        card(c, x, 274, w, 520, col, g, 20, INK)
        txt(c, l, xb, 332, "s", 33, WHITE, g)
        # the account: what grew out of her money, and the state's part in it
        txt(c, "her account", xb, 384, "r", 26, MUTED, g)
        rect(c, xb, 400, ours - 2, 62, LIME, g, 6)
        rect(c, xb + ours + 1, 400, theirs - 1, 62, PURPLE, g, 6)
        if j < 2:
            arrow(c, xb + 400, 480, xb + 400, 552, MUTED, a * ap(t, s + 0.4), 4, out(P(t, s + 0.4, s + 0.9)))
    # she cancels: she is paid what is left when the state has had its money back
    xb = 136
    g = a * ap(t, can + 0.7)
    txt(c, "what she gets", xb, 560, "r", 26, MUTED, g)
    v = io(P(t, back + 0.2, back + 1.1))
    get = (X60["cancel"] - X60["state"]) * k
    rect(c, xb, 576, get - 2, 62, PINK, g, 6)
    z = 1 - 0.75 * P(v, 0.6, 1)
    rect(
        c, lerp(xb + get, xb + 436, v), lerp(576, 712, v), (theirs - 2) * z, 62 * z, PURPLE, g * (1 - P(v, 0.85, 1)), 6
    )
    state(c, xb + 440, 762, 84, PURPLE, a * ap(t, back))
    g = a * ap(t, back + 0.5)
    txt(c, f"Back to the state: {eur(X60['state'])},", xb, 712, "s", 27, PURPLE, g)
    txt(c, "and the tax she has saved", xb, 750, "s", 27, PURPLE, a * ap(t, tax))
    # she moves: the whole account goes along
    xb += 584
    g = a * ap(t, mov + 0.7)
    txt(c, "at the other provider", xb, 560, "r", 26, MUTED, g)
    v = io(P(t, mov + 0.7, mov + 1.5))
    yy = lerp(400, 576, v)
    rect(c, xb, yy, ours - 3, 62, SOFT, g, 6)
    rect(c, xb + ours, yy, theirs - 1, 62, PURPLE, g, 6)
    g = a * ap(t, along + 0.2)
    txt(c, "The state’s money goes with it,", xb, 712, "s", 27, PURPLE, g)
    txt(c, "and the move costs €50", xb, 750, "r", 27, SOFT, g)
    # she stops: nothing goes in any more, and nothing goes out
    xb += 584
    g = a * ap(t, stop + 0.6)
    for i, (l, col, yy) in enumerate(
        (("no more money from her", AMBER, 530), ("no more money from the state", PURPLE, 580))
    ):
        cross(c, xb + 14, yy - 9, 11, col, g, 5)
        txt(c, l, xb + 44, yy, "r", 29, SOFT, g)
    g = a * ap(t, stays)
    check(c, xb + 14, 655, 13, LIME, g, 1, 5)
    txt(c, "the account stays, and grows", xb + 44, 665, "r", 27, WHITE, g)
    g = a * ap(t, guar)
    check(c, xb + 14, 705, 13, LIME, g, 1, 5)
    txt(c, "the guarantee stays:", xb + 44, 715, "r", 27, WHITE, g)
    txt(c, "every euro paid in, at sixty-seven", xb + 44, 750, "r", 27, SOFT, g)
    # the part of all contracts that nobody pays into
    g = a * ap(t, five)
    for i in range(20):
        on = ap(t, five + 0.2 + i * 0.05)
        col = LIME if i < 4 else LINE
        x, y = 96 + i * 44, 836
        rect(c, x, y, 34, 46, col, g * on * (1 if i < 4 else 0.7), 6)
        if i == 4:
            hatch(c, x, y, 34, 46, LIME, g * on * 1.6)
    txt(c, "Nobody pays into a good fifth to almost a quarter", 1010, 856, "s", 30, WHITE, g)
    txt(c, "of all Riester contracts.", 1010, 894, "s", 30, WHITE, g)
    txt(c, "An estimate of the Federal Ministry of Labour (BMAS)", 1010, 934, "r", 24, MUTED, g)


def s_payout(c, t, a, t0):
    T = lambda w, d=0: at("payout", w, d)
    head(c, t, a, t0, "At sixty-seven", "Some of it in cash, the rest for life")
    take, here, rest, month, fall, dies, go = (
        T(w, -0.1)
        for w in (
            "She can take",
            "here, thirteen",
            "The rest",
            "ninety-three",
            "and it can",
            "If she dies",
            "the payments go",
        )
    )
    f = a * ap(t, t0 + 0.2)
    x0, k, h = 420, 1390 / C["account"], 92
    e = out(P(t, t0 + 0.3, t0 + 1.1))
    txt(c, "The account", 96, 288, "s", 36, LIME, f)
    txt(c, eur(C["account"]), 96, 336, "b", 42, WHITE, f)
    v = io(P(t, here, here + 0.8))  # the cash is taken out of it
    cw, rw = C["cash"] * k, C["rest"] * k
    rect(c, x0, 250, rw * min(1, e * C["account"] / C["rest"]) - 2, h, LIME, a, 8)
    rect(
        c,
        x0 + rw + 2 + 10 * v,
        250,
        cw * clamp((e * C["account"] - C["rest"]) / C["cash"]) - 12 * v,
        h,
        mix(LIME, TEAL, v),
        a,
        8,
    )
    g = a * ap(t, take + 0.3)
    brace_y = 364
    line(c, x0 + rw + 12, brace_y, x0 + rw + cw, brace_y, TEAL, g, 3)
    txt(c, "30% at most", x0 + rw + cw, brace_y + 38, "s", 29, TEAL, g, 1)
    txt(c, f"{eur(C['cash'])} in cash", x0 + rw + 34, 309, "b", 38, INK, a * ap(t, here + 0.3))
    txt(c, f"{eur(C['rest'])} for the pension", x0 + 30, 309, "b", 38, INK, a * ap(t, rest))
    # one bar a year, for as long as she lives
    Y, pw, hh, n = 850, 39.6, 210, 35
    X = lambda i: x0 + i * pw
    g = a * ap(t, rest)
    line(c, x0 - 6, Y, 1824, Y, MUTED, g, 2)
    for i in range(0, n, 5):
        txt(c, str(67 + i), X(i) + 17, Y + 38, "r", 25, MUTED, g, 0.5)
    txt(c, "age", x0 - 20, Y + 38, "r", 25, MUTED, g, 1)
    poly(c, [(x0 + rw / 2, 352), (x0 + rw / 2, Y - hh - 64)], LIME, g * 0.7, 4, out(P(t, rest, rest + 0.5)), [6, 10])
    died = ap(t, dies + 0.3, 0.4)
    for i in range(n):
        s = rest + 0.35 + i * 0.03
        hb = hh * out(P(t, s, s + 0.5))
        col, b = TEAL, 1 - 0.92 * io(P(i, 22, n))
        if 5 <= i < 10:
            col = mix(TEAL, BLUE, ap(t, go + (i - 5) * 0.08))
        elif i >= 10:
            b *= 1 - 0.86 * died
        rect(c, X(i) + 2, Y - hb, pw - 5, hb, col, a * b, 4)
    g = a * ap(t, month)
    txt(c, "€93", 96, 706, "b", 88, TEAL, g)
    txt(c, "a month,", 96, 758, "s", 36, WHITE, g)
    txt(c, "for life", 96, 804, "s", 36, WHITE, g)
    g = a * ap(t, fall) * (1 - died)
    line(c, x0, Y - hh - 16, lerp(x0, 1810, out(P(t, fall, fall + 0.9))), Y - hh - 16, WHITE, g, 3, [6, 8])
    txt(
        c, "by law, it stays level or goes up", 1810, Y - hh - 36, "s", 30, WHITE, a * ap(t, fall + 0.4) * (1 - died), 1
    )
    # a death at 72: the ten years go on for her family
    g = a * ap(t, dies + 0.2)
    xd = X(5)
    line(c, xd - 1, Y - hh - 70, xd - 1, Y, WHITE, g, 3, [6, 8])
    person(c, xd, Y - hh - 76, 62, WHITE, g)
    cross(c, xd, Y - hh - 104, 17, RED, g, 5)
    txt(c, "If she dies at 72", xd - 32, Y - hh - 92, "s", 29, WHITE, g, 1)
    g = a * ap(t, go)
    family(c, X(10) + 42, Y - 40, 88, BLUE, g)
    txt(c, "to her family,", X(10) + 92, Y - 84, "s", 32, BLUE, g)
    txt(c, "until the ten years are over", X(10) + 92, Y - 44, "r", 29, SOFT, g)
    txt(
        c,
        "The interest rate, and how much pension the money buys, are assumptions of the model.",
        96,
        958,
        "r",
        25,
        MUTED,
        a * ap(t, month + 0.5),
    )


# contracts at the end of each year from 2001 to 2025, in millions: with insurers, and with banks, funds and home
# savings plans. Federal Ministry of Labour, read on 1 January 2027; the address is in video.toml
INSURED = [1.400, 2.998, 3.451, 3.557, 4.524, 6.388, 8.194, 9.285, 9.995, 10.484, 10.998, 11.023, 11.013]
INSURED += [11.030, 10.996, 10.931, 10.881, 10.827, 10.773, 10.687, 10.694, 10.493, 10.249, 9.905, 9.745]
BANK = [0, 0.150, 0.197, 0.213, 0.260, 0.351, 0.480, 0.554, 0.634, 0.703, 0.750, 0.781, 0.805]
BANK += [0.814, 0.804, 0.774, 0.726, 0.676, 0.627, 0.592, 0.554, 0.529, 0.511, 0.499, 0.486]
FUND = [0, 0.174, 0.241, 0.316, 0.574, 1.231, 1.922, 2.386, 2.629, 2.815, 2.959, 2.989, 3.027]
FUND += [3.071, 3.125, 3.174, 3.233, 3.288, 3.313, 3.297, 3.263, 3.200, 3.153, 3.062, 2.996]
HOME = [0, 0, 0, 0, 0, 0, 0, 0.022, 0.197, 0.460, 0.724, 0.953, 1.154]
HOME += [1.377, 1.564, 1.691, 1.767, 1.810, 1.818, 1.793, 1.730, 1.651, 1.590, 1.515, 1.437]
OTHER = [b + f + h for b, f, h in zip(BANK, FUND, HOME)]
ALL = [i + o for i, o in zip(INSURED, OTHER)]
assert len(ALL) == 25 and round(ALL[-1], 1) == 14.7 and round(max(ALL), 1) == 16.6 == round(ALL[16], 1)
assert 0.66 < INSURED[-1] / ALL[-1] < 0.67, "two in three are with insurers"


def s_closed(c, t, a, t0):
    T = lambda w, d=0: at("closed", w, d)
    head(c, t, a, t0, "Where it stands", "Closed to new contracts, but far from over")
    new, plan, more, old, for_ = (
        T(w, -0.1) for w in ("closed to", "A new plan", "But more than", "under the old", "This model")
    )
    f = a * ap(t, t0 + 0.2)
    x0, pw, Y, k = 176, 42, 896, 560 / 17
    X = lambda i: x0 + i * pw
    txt(c, "Riester contracts at the end of each year, in millions", 96, 252, "s", 30, WHITE, f)
    for v in (5, 10, 15):
        line(c, x0 - 10, Y - v * k, X(28), Y - v * k, LINE, f, 1.5)
        txt(c, str(v), x0 - 24, Y - v * k + 9, "r", 25, MUTED, f, 1)
    line(c, x0 - 10, Y, X(28), Y, MUTED, f, 2)
    for i, (v, o) in enumerate(zip(INSURED, OTHER)):
        e = out(P(t, t0 + 0.3 + i * 0.04, t0 + 0.9 + i * 0.04))
        rect(c, X(i) + 3, Y - v * k * e, pw - 6, v * k * e, WHITE, a * 0.92, 3)
        rect(c, X(i) + 3, Y - (v + o) * k * e, pw - 6, max(0, o * k * e - 2), MUTED, a * 0.75, 3)
        if i % 4 == 0 or i == 24:
            txt(c, str(2001 + i), X(i) + pw / 2, Y + 38, "r", 25, MUTED, f, 0.5)
    for l, col, xx in (("with insurers", WHITE, 196), ("with banks, funds and home savings plans", MUTED, 420)):
        rect(c, xx, 280, 24, 24, col, f * 0.9, 5)
        txt(c, l, xx + 36, 301, "r", 27, SOFT, f)
    # the end of 2026
    g = a * ap(t, new)
    xx = X(26)
    line(c, xx, 352, xx, Y, AMBER, g, 4, [8, 9])
    lock(c, xx, 340, 34, AMBER, g)
    txt(c, "2027", xx + pw / 2 + 2, Y + 38, "s", 27, AMBER, g, 0.5)
    # what goes on
    x = 1366
    txt(c, "No new contracts", x, 336, "s", 40, AMBER, g)
    txt(c, "since 1 January 2027", x, 380, "r", 30, SOFT, g)
    txt(c, "A new plan with other rules", x, 424, "r", 30, SOFT, a * ap(t, plan))
    txt(c, "has replaced Riester.", x, 462, "r", 30, SOFT, a * ap(t, plan))
    g = a * ap(t, more)
    line(c, X(25) - 2, Y - ALL[-1] * k, x - 20, 590, WHITE, g, 2.5, [6, 8])
    txt(c, "14.7 million", x, 604, "b", 64, WHITE, g)
    txt(c, "at the end of 2025, two in", x, 650, "r", 30, SOFT, g)
    txt(c, "three of them with insurers", x, 688, "r", 30, SOFT, g)
    g = a * ap(t, old)
    for i, s_ in enumerate(("the same money from the state", "the same guarantee", "until the pension starts")):
        h = a * ap(t, old + i * 0.3)
        if i < 2:
            check(c, x + 12, 756 + i * 48, 12, LIME, h, 1, 5)
        txt(c, s_, x + 40, 766 + i * 48, "r", 28, WHITE, h)
    txt(c, "Federal Ministry of Labour (BMAS)", 96, 976, "r", 24, MUTED, f)
    g = a * ap(t, for_)
    arrow(c, xx, Y + 92, xx, Y + 54, TEAL, g, 4)
    txt(c, "The model starts here", xx + 18, Y + 88, "s", 29, TEAL, g)


CSVS = (
    "model_point_table",
    "income_schedule",
    "zulage_schedule",
    "surplus_scenario",
    "lapse_table",
    "mort_table_accum",
    "annuity_mort_table",
    "freq_loading",
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Riester_DE_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("Riester_DE_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.05) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.07, da + 0.55 + i * 0.07))
        y = 240 + i * 88
        card(c, 96, y, 400, 64, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 41, "m", 24, SOFT, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(498, y + 32), (570, y + 32), (640, 578)], t + i * 0.13, AMBER, g, 2, 0.6, 5)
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
            (1, "€475 from the state", "the contract in this video"),
            (4, "€775 from the state", "a mother of two with low pay"),
            (10, "Stops paying", "after three more years"),
            (11, "The guarantee at work", "with interest at 0.5%"),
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


def dial(c, x, y, r, turn, col, a):
    """a clock with one hand; turn counts its rounds"""
    circ(c, x, y, r, INK, a)
    circ(c, x, y, r, col, a, 4)
    for i in range(12):
        an = i * math.pi / 6
        line(
            c,
            x + r * 0.78 * math.sin(an),
            y - r * 0.78 * math.cos(an),
            x + r * 0.88 * math.sin(an),
            y - r * 0.88 * math.cos(an),
            col,
            a * 0.6,
            2.5,
        )
    an = turn * 2 * math.pi
    line(c, x, y, x + r * 0.66 * math.sin(an), y - r * 0.66 * math.cos(an), col, a, 5)
    circ(c, x, y, 5, col, a)


def s_clocks(c, t, a, t0):
    T = lambda w, d=0: at("clocks", w, d)
    head(c, t, a, t0, "The model", "Two clocks: the year and the month")
    l = S["l"]
    num = lambda v, sign="": f"{sign}{abs(v):,.2f}"
    left = [
        ("av_total_pp(k)", "the account when the year starts", num(AV[0]), LIME, "The account"),
        ("eigenbeitrag_pp(k)", "what she pays in", num(OWN[0], "+"), AMBER, "Her payment"),
        ("zulage_pp(k)", "the state’s money for 2026, paid in 2027", num(S["zul"][0], "+"), PURPLE, "and so does"),
        ("acq_charge_pp(k) + admin_charge_pp(k)", "charges", num(S["charge"][0], "−"), RED, "Charges come"),
        ("int_credited_pp(k)", "a year of interest, at 2.3%", num(S["interest"][0], "+"), LIME, "and interest"),
        ("av_total_pp(k + 1)", "the account when the year ends", num(AV[1]), LIME, "is added"),
    ]
    right = [
        ("pols_if(t)", "contracts when the month starts", f"{l[0]:.6f}", WHITE, "The number of"),
        ("pols_death(t)", "end with her death", f"−{S['die'][0]:.6f}", BLUE, "Some end"),
        ("pols_lapse(t)", "are cancelled", f"−{S['leave'][0]:.6f}", PINK, "some are cancelled"),
        ("pols_transfer(t)", "move to another provider", f"−{S['move'][0]:.6f}", SOFT, "some move"),
        ("pols_if(t + 1)", "contracts when the month ends", f"{l[1]:.6f}", WHITE, "and the rest"),
    ]
    two, second = T("two clocks", -0.1), T("The number of", -0.2)
    for side, rows, x, w, y0 in ((0, left, 96, 880, 342), (1, right, 1016, 808, 342)):
        start = T(rows[0][4], -0.1)
        busy = P(t, start, start + 0.4) * (1 - (P(t, second - 0.2, second + 0.2) if side == 0 else 0))
        f = a * ap(t, two + side * 0.4) * lerp(0.55, 1, max(busy, 1 - P(t, T("The account", -0.3), T("The account"))))
        col = LIME if side == 0 else WHITE
        turn = (t - t0) * (0.12 if side == 0 else 1.44)  # twelve rounds of the month's hand make one of the year's
        dial(c, x + 42, 272, 40, turn, col, f)
        txt(c, "Once a year" if side == 0 else "Every month", x + 104, 266, "b", 38, WHITE, f)
        txt(
            c,
            "the account, in euros" if side == 0 else "the contracts, out of 1 at the start",
            x + 104,
            302,
            "r",
            27,
            SOFT,
            f,
        )
        txt(c, "k = 0" if side == 0 else "t = 0", x + w, 282, "M", 32, col, f, 1)
        on = [T(r[4], -0.1) for r in rows]
        for i, (n, d, v, col, _) in enumerate(rows):
            h = P(t, on[i], on[i] + 0.3)
            act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i + 1 < len(rows) else 0))
            g = a * ap(t, two + 0.3 + side * 0.4 + i * 0.06) * lerp(0.5, 1, h)
            y = y0 + i * 88
            card(c, x, y, w, 76, mix(LINE, col, h), g, 13, mix(PANEL, col, 0.2 * act))
            circ(c, x + 42, y + 38, 20, col, g * lerp(0.25, 1, h))
            txt(c, str(i + 1), x + 42, y + 46.5, "s", 25, INK if h > 0.5 else WHITE, g, 0.5)
            txt(c, n, x + 82, y + 33, "M", 24, WHITE, g)
            txt(c, d, x + 82, y + 62, "r", 25, SOFT, g)
            txt(c, v, x + w - 24, y + 51, "b", 38, col, g * h, 1)
    # two years of months: the account moves at the turn of the year, the contracts every month
    x0, pw, y = 96, 72, 898
    f = a * ap(t, two + 0.6)
    m = P(t, second, EN["clocks"]) * 24
    for i in range(24):
        col = WHITE if m > i else LINE
        rect(c, x0 + i * pw + 2, y, pw - 5, 34, mix(LINE, WHITE, 0.75 * clamp(m - i)), f, 5)
        txt(c, str(i), x0 + i * pw + pw / 2, y + 25, "m", 22, INK if m > i + 0.5 else MUTED, f, 0.5)
    for i in range(3):
        g = f * (1 if i < 2 else 0.6)
        line(c, x0 + i * 12 * pw, y - 18, x0 + i * 12 * pw, y + 44, LIME, g, 4)
    for i in range(2):
        txt(c, f"{2027 + i}", x0 + (i * 12 + 6) * pw, y + 68, "s", 26, LIME, f, 0.5)


def s_convert(c, t, a, t0):
    T = lambda w, d=0: at("convert", w, d)
    head(c, t, a, t0, "The model", "The day she turns sixty-seven")
    now, acc, allin, more, cash, every, buys, prom, day, better = (
        T(w, -0.1)
        for w in (
            "Now, and",
            "It takes",
            "or everything",
            "whichever",
            "First, the cash",
            "Then, every",
            "twenty-nine euros",
            "That rate",
            "If the rate",
            "she gets that",
        )
    )
    f = a * ap(t, t0 + 0.3)
    # she gets there, month by month
    u = month_at(t, [(t0 + 0.5, 0), (T("sixty-seven"), T0)])
    txt(c, f"t = {int(u)}", 1824, 174, "M", 40, WHITE, f, 1)
    g = f * (1 - P(t, cash - 0.9, cash - 0.4))
    Xa = lambda m: 700 + m / N * 1110
    for m0, m1, col, l in ((0, T0, AMBER, "she pays in"), (T0, N, TEAL, "she gets a pension")):
        rect(c, Xa(m0) + 2, 620, Xa(m1) - Xa(m0) - 4, 14, col, g, 7)
        txt(c, l, (Xa(m0) + Xa(m1)) / 2, 720, "s", 30, col, g, 0.5)
    for age in (50, 67, 110):
        txt(c, str(age), Xa((age - AGE0) * 12), 674, "r", 27, SOFT, g, 0.5)
    person(c, Xa(u), 608, 150, WHITE, g)
    Y, k, w = 842, 0.0104, 170
    # the test: the account, or everything paid in
    g = a * ap(t, now)
    txt(c, "The guarantee is tested", 96, 252, "s", 32, WHITE, g)
    txt(c, "on this day, and on no other", 96, 292, "r", 29, SOFT, g)
    won = P(t, more, more + 0.5)
    for x, v, l, cell, col, s in (
        (124, C["account"], "the account", "account_conv_pp()", LIME, acc),
        (370, C["guar"], "paid in", f"guar_pp({K + 1})", WHITE, allin),
    ):
        g = a * ap(t, s) * (lerp(1, 0.4, won) if col == WHITE else 1)
        e = out(P(t, s, s + 0.8))
        line(c, 110, Y, 554, Y, MUTED, a * ap(t, acc), 2)
        if col == LIME:
            rect(c, x, Y - v * k * e, w, v * k * e, LIME, g * lerp(1, 0.45, P(t, cash, cash + 0.6)), 6)
        else:
            rect(c, x, Y - HERS[K] * k * e, w, HERS[K] * k * e, AMBER, g, 6)
            rect(c, x, Y - v * k * e, w, (v - HERS[K]) * k * e - 3, PURPLE, g, 6)
        txt(c, eur(v), x + w / 2, Y - v * k - 18, "b", 36, col, g, 0.5)
        txt(c, l, x + w / 2, Y + 38, "s", 28, col, g, 0.5)
        txt(c, cell, x + w / 2, Y + 70, "m", 21, MUTED, g, 0.5)
    g = a * ap(t, more)
    line(c, 124, Y - C["guar"] * k, 370 + w, Y - C["guar"] * k, WHITE, g, 3, [6, 8])
    circ(c, 124 + w / 2, Y - 220, 40, INK, g)
    check(c, 124 + w / 2, Y - 220, 19, LIME, g, out(P(t, more + 0.1, more + 0.5)), 7)
    txt(c, "whichever is more:", 96, 966, "r", 26, SOFT, g)
    txt(c, "capital_conv_pp()", 96 + tw("whichever is more:", "r", 26) + 14, 966, "m", 24, WHITE, g)
    # the cash comes off the top, and the rest is cut into slices of 10,000
    v, x = io(P(t, cash - 0.2, cash + 0.6)), 690
    off = io(P(t, cash + 0.8, cash + 1.5))
    xx, yr = lerp(124, x, v), Y - C["rest"] * k
    gaps = 7 * P(t, every, every + 0.5)
    show = a * (v > 0)
    for j in range(4):
        part = min(1e4, C["rest"] - j * 1e4)
        rect(c, xx, Y - (j * 1e4 + part) * k, w, part * k - gaps, LIME, show, 6 if gaps else 0)
    rect(c, xx, yr - C["cash"] * k - 44 * off, w, C["cash"] * k - 3 * off, mix(LIME, TEAL, off), show, 6)
    line(c, x - 14, Y, x + w + 14, Y, MUTED, show * v, 2)
    g = a * ap(t, cash + 1.1)
    yc = yr - C["cash"] * k / 2 - 44
    txt(c, f"{eur(C['cash'])} in cash", x + w + 28, yc, "b", 36, TEAL, g)
    txt(c, "30%, the most that is allowed", x + w + 28, yc + 38, "r", 25, SOFT, g)
    txt(c, "teilkapital_pp()", x + w + 28, yc + 72, "m", 22, MUTED, g)
    txt(c, f"{eur(C['rest'])} for the pension", x + w / 2, Y + 38, "s", 28, LIME, a * ap(t, cash + 1.3), 0.5)
    txt(c, "annuity_capital_pp()", x + w / 2, Y + 70, "m", 21, MUTED, a * ap(t, cash + 1.3), 0.5)
    for j in range(4):
        part = min(1e4, C["rest"] - j * 1e4)
        ym = Y - (j * 1e4 + part / 2) * k - gaps / 2
        g = a * ap(t, every + 0.3 + j * 0.1)
        if part == 1e4:
            txt(c, "€10,000", x + w / 2, ym + 12, "b", 32, INK, g, 0.5)
        g = a * ap(t, buys + j * 0.12)
        arrow(c, x + w + 22, ym, x + w + 78, ym, TEAL, g, 4)
        txt(c, eur(part / 1e4 * C["applied"], 2), x + w + 98, ym + 13, "b", 36, TEAL, g)
    g = a * ap(t, buys + 0.9)
    brace(c, x + w + 268, yr + 2, Y - 2, TEAL, g, 4)
    xs, ym = x + w + 300, (yr + Y) / 2
    txt(c, eur(C["month"], 2), xs, ym + 6, "b", 64, TEAL, g)
    txt(c, "a month, for life", xs, ym + 52, "s", 30, WHITE, g)
    txt(c, "annuity_month_pp()", xs, ym + 90, "m", 23, MUTED, g)
    # two rates, and she gets the better one
    x, w = 1346, 478
    for j, (s, l, cell, v, col) in enumerate(
        (
            (prom, "Promised when she signed", "rentenfaktor_guar()", C["promised"], TEAL),
            (day, "The rate of the day, at 67", "rentenfaktor_curr()", C["current"], SOFT),
        )
    ):
        y = 236 + j * 140
        g = a * ap(t, s)
        win = P(t, better, better + 0.4)
        h = win if j == 0 else 0
        card(c, x, y, w, 122, mix(LINE, TEAL, h) if j == 0 else LINE, g, 16, mix(PANEL, TEAL, 0.2 * h))
        txt(c, l, x + 26, y + 46, "s", 28, WHITE, g)
        txt(c, cell, x + 26, y + 92, "m", 22, MUTED, g)
        txt(c, f"€{v:.2f}", x + w - 26, y + 94, "b", 42, col, g * (lerp(1, 0.55, win) if j else 1), 1)
    txt(c, "a month for every €10,000", x + w - 6, 536, "r", 25, SOFT, a * ap(t, prom), 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    s0, up, nob, ten, due, aft = (
        T("runs for", 0.3),
        T("one hundred and ten", 0.7),
        T("After sixty", -0.1),
        T("For the first", -0.1),
        T("the payments go", -0.1),
        T("After that", -0.1),
    )
    RH, Y, T1 = 78, 308, T0 + 12 * C["certain"]
    # down to the last month, back to the one where the pension starts, and on to the one where the ten years are over
    s = month_at(t, [(s0, 0), (up, N - 8), (nob - 0.2, N - 8), (nob + 0.9, T0 - 3), (aft, T0 - 3), (aft + 0.9, T1 - 4)])
    seen = month_at(t, [(s0, 0), (up, N)])
    last = min(N - 1, int(seen))
    cols = [
        ("t", 166, WHITE),
        ("age", 240, SOFT),
        ("contracts", 404, WHITE),
        ("she pays", 548, AMBER),
        ("the state", 684, PURPLE),
        ("leaving", 818, PINK),
        ("she gets", 1020, TEAL),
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
        if key or i % 2:
            tint = 0.3 if T0 <= i < T1 else 0.16  # the ten years that are paid for certain stand out
            rect(c, 104, y - 50, 1144, RH, mix(PANEL, key or MUTED, tint), vis * 0.7, 8)
        row = (
            f"{i}",
            str(AGE0 + i // 12),
            f"{S['l'][i]:.6f}",
            f"{S['prems'][i]:,.2f}",
            f"{S['zuls'][i]:,.2f}",
            f"{S['db'][i] + S['sv'][i] + S['tv'][i]:,.2f}",
            f"{S['lump'][i] + S['ann'][i]:,.2f}",
            f"{'−' if S['net'][i] < 0 else ''}{abs(S['net'][i]):,.2f}",
        )
        for (n, x, col), v in zip(cols, row):
            zero = v == "0.00"
            txt(c, "–" if zero else v, x, y + 4, "M" if n == "net" else "m", 24, DIM if zero else col, vis, 1)
    c.restore()
    X = lambda i: 1400 + i / N * 406
    F_ = lambda v: 740 - v * 290
    e = a * ap(t, s0 - 0.3)
    txt(c, f"{last + 1:,}", 1824, 310, "b", 92, WHITE, e, 1)
    txt(c, "months calculated", 1824, 352, "r", 27, MUTED, e, 1)
    f = a * ap(t, ten)
    rect(c, X(T0), F_(1), X(T1) - X(T0), 290, TEAL, f * 0.18)
    f = a * ap(t, nob)
    line(c, X(T0), F_(1) - 14, X(T0), 740, TEAL, f, 3, [6, 8])
    line(c, 1400, 740, 1806, 740, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1400, F_(v), 1806, F_(v), LINE, e, 1.5)
        txt(c, f"{v:.0%}", 1386, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in (50, 67, 90, 110):
        txt(c, str(g), X((g - 50) * 12), 774, "r", 24, mix(MUTED, TEAL, ap(t, nob)) if g == 67 else MUTED, e, 0.5)
    idx = list(range(0, last, 4)) + [last]
    L = [(X(i), F_(S["l"][i])) for i in idx]
    area(c, L, [(x, 740) for x, _ in L], WHITE, e * 0.1)
    poly(c, L, WHITE, e, 5)
    pay = [(X(i), F_(S["paid"][i])) for i in idx if i >= T0]
    poly(c, pay, TEAL, e, 5)
    hot = ap(t, due) * (1 - ap(t, aft))
    poly(c, pay, TEAL, a * hot, 10)
    circ(c, *L[-1], 8, WHITE, e)
    txt(c, "contracts in force", X(0), F_(1) - 26, "s", 24, WHITE, e)
    txt(c, "pensions paid", 1824, F_(0.72), "s", 24, TEAL, e * P(seen, T0, T0 + 60), 1)
    for i, (l, s_, col) in enumerate(
        (
            ("No more cancelling", nob, PINK),
            ("Ten years, even if she dies", due, TEAL),
            ("Then only while she lives", aft, WHITE),
        )
    ):
        f = a * ap(t, s_)
        y = 796 + i * 58
        rect(c, 1330, y, 494, 48, INK, f, 24)
        rect(c, 1330, y, 494, 48, col, f, 24, 2.5)
        cross(c, 1362, y + 24, 9, col, f, 4) if i == 0 else check(c, 1362, y + 24, 10, col, f)
        txt(c, l, 1388, y + 33, "s", 26, WHITE, f)


def _fates():
    """when each of 1,000 contracts ends before 67, and how: 41 deaths, 76 cancelled, 115 moved. None for the 768 that
    reach the pension"""
    ends, total = [], dict(die=0.0, leave=0.0, move=0.0)
    for m in range(T0):
        for k in total:
            n0 = round(total[k])
            total[k] += 1000 * S[k][m]
            ends += [(m, k)] * (round(total[k]) - n0)
    f = [None] * 1000
    for i, e in zip(np.random.default_rng(67).permutation(1000), ends):
        f[i] = e
    return f


FATE = _fates()
GONE = {
    k: [sum(1 for e in FATE if e and e[1] == k and e[0] < m) for m in range(T0 + 1)] for k in ("die", "leave", "move")
}
assert [GONE[k][T0] for k in ("die", "leave", "move")] == [41, 76, 115], "as the narrator says"


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand contracts like hers")
    q = a * ap(t, t0 + 0.2)
    by, dead, canc, mov, pens = (
        T(w, -0.1) for w in ("By sixty-seven", "forty-one have", "seventy-six", "and a hundred", "Seven hundred")
    )
    mi = month_at(t, [(by, 0), (dead + 0.6, T0)])
    k = int(mi)
    fin = io(P(t, pens, pens + 0.8))
    hot = {n: ap(t, s, 0.3) * (1 - ap(t, s + 1.3, 0.5)) for n, s in (("die", dead), ("leave", canc), ("move", mov))}
    for i in range(1000):
        x, y = 107 + i % 50 * 22, 246 + i // 50 * 22
        e = ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        m, how = FATE[i] or (T0 + 1, None)
        u = clamp((mi - m) / 8)
        if u <= 0:
            circ(c, x, y, 7.5 + 1.5 * fin, mix(WHITE, TEAL, fin), a * e)
        elif how == "move":  # a ring: this contract goes on, but with someone else
            circ(c, x, y, 6.5 + 2 * hot[how], SOFT, a * lerp(0.75, 1, hot[how]), 2.5)
        else:
            circ(c, x, y, 7.5 + 2 * hot[how], PINK if how == "leave" else BLUE, a * lerp(0.85, 1, hot[how]))
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(AGE0 + k // 12), 1824, 146, "b", 72, WHITE, q, 1)
    gone = {n: GONE[n][k] for n in GONE}
    for j, (n, l, v, col, s) in enumerate(
        (
            (
                "In force",
                "make it to the pension" if fin > 0.5 else "on the way to 67",
                1000 - sum(gone.values()),
                mix(WHITE, TEAL, fin),
                t0 + 0.4,
            ),
            ("Ended with a death", "the family gets the account", gone["die"], BLUE, by),
            ("Cancelled", "the state’s money goes back", gone["leave"], PINK, by + 0.15),
            ("Moved", "on to another provider", gone["move"], SOFT, by + 0.3),
        )
    ):
        f = a * ap(t, s)
        y = 232 + j * 152
        h = fin if j == 0 else hot[("die", "leave", "move")[j - 1]]
        card(c, 1254, y, 570, 134, col, f, 18, mix(PANEL, col, 0.22 * h))
        txt(c, n, 1288, y + 60, "s", 36, WHITE, f)
        txt(c, l, 1288, y + 102, "r", 27, SOFT, f)
        txt(c, f"{v:,}", 1792, y + 91, "b", 70, col, f, 1)
    # the model's rates
    X, kh, Z = (lambda i: 180 + i * 60), 54, 926
    f = a * ap(t, t0 + 0.6)
    line(c, 170, Z, 1194, Z, MUTED, f, 2)
    txt(c, "Contracts that end in a year, %", 96, 728, "s", 28, WHITE, f)
    txt(c, "the model’s assumptions", 1194, 728, "r", 25, MUTED, f, 1)
    for i, rates in enumerate(zip(*S["rates"])):
        y = Z
        for r, col in zip(rates, (PINK, SOFT, BLUE)):
            h = r * 100 * kh * out(P(t, t0 + 0.7 + i * 0.03, t0 + 1.2 + i * 0.03))
            rect(c, X(i), y - h, 52, h - 2, col, a * (1 if i == min(K - 1, k // 12) else 0.6), 4)
            y -= h
        txt(c, f"{100 * sum(rates):.1f}", X(i) + 26, y - 10, "b", 24, WHITE, a * ap(t, t0 + 1.1 + i * 0.03), 0.5)
        txt(c, str(AGE0 + i), X(i) + 26, Z + 35, "r", 24, MUTED, f, 0.5)
    txt(c, "age", 96, Z + 35, "r", 24, MUTED, f)
    txt(c, "Expected numbers, in whole contracts", 1254, 880, "r", 25, MUTED, a * ap(t, by + 0.4))


CASES = D["cases"]
LINES = D["lines"]


def s_guarantee(c, t, a, t0):
    T = lambda w, d=0: at("guarantee", w, d)
    head(c, t, a, t0, "The results", "What does the guarantee cost?")
    chg, intr, her, time, take, half, miss, add = (
        T(w, -0.1)
        for w in (
            "Charges take",
            "and interest",
            "In her case",
            "because there",
            "But take",
            "with interest at",
            "five hundred",
            "and the insurer",
        )
    )
    q = a * ap(t, t0 + 0.2)
    # the account on the last day, in percent of everything paid in, at every interest rate
    x0, x1, yb, y100, kh = 190, 1120, 880, 716, 11.7
    X, Y = lambda r: x0 + r / 0.035 * (x1 - x0), lambda v: y100 - (100 * v - 100) * kh
    txt(c, "The account when the pension starts, for every €100 paid in", 96, 252, "s", 30, WHITE, q)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x0 - 90, 270, x1 + 10, yb + 40))
    rect(c, x0, y100, x1 - x0, yb - 40 - y100, RED, a * 0.13 * ap(t, chg))
    for v in (95, 105, 110, 115, 120, 125, 130, 135):
        line(c, x0, Y(v / 100), x1, Y(v / 100), LINE, q, 1.5)
        txt(c, f"€{v}", x0 - 16, Y(v / 100) + 9, "r", 25, MUTED, q, 1)
    txt(c, "€100", x0 - 16, y100 + 9, "s", 26, WHITE, q, 1)
    c.restore()
    line(c, x0, y100, x1, y100, WHITE, q, 4)
    txt(c, "the guarantee", x1 - 8, y100 + 32, "s", 27, WHITE, q, 1)
    for r in range(8):
        txt(c, f"{r / 2:g}%", X(r / 200), yb + 2, "r", 25, MUTED, q, 0.5)
    txt(c, "interest in a year", (x0 + x1) / 2, yb + 42, "r", 27, MUTED, q, 0.5)
    pts = {i: [(X(r), Y(v)) for r, v in zip(LINES["x"], LINES["y"][i])] for i in LINES["y"]}
    for i, s, col, w in (("1", her, LIME, 7), ("11", take, AMBER, 7), ("13", add + 0.5, MUTED, 4)):
        poly(c, pts[i], INK, a * ap(t, s), w + 6, out(P(t, s, s + 0.9)))
        poly(c, pts[i], col, a * ap(t, s), w, out(P(t, s, s + 0.9)))
    # what moves the account up and down
    g = a * ap(t, chg) * (1 - ap(t, her + 0.6))
    arrow(c, 480, y100 - 20, 480, y100 + 86, RED, g, 7, out(P(t, chg, chg + 0.6)))
    txt(c, "charges", 506, y100 + 80, "s", 34, RED, g)
    g = a * ap(t, intr) * (1 - ap(t, her + 0.6))
    arrow(c, 760, y100 + 86, 760, y100 - 190, LIME, g, 7, out(P(t, intr, intr + 0.8)))
    txt(c, "interest", 786, y100 - 150, "s", 34, LIME, g)

    def dot(i, col, s, up):
        """the contract as it is shipped: a dot on its line"""
        m = CASES[i]
        v = m["account"] / m["guar"]
        g = a * ap(t, s)
        circ(c, X(m["rate"]), Y(v), 15, INK, g)
        circ(c, X(m["rate"]), Y(v), 11, col, g)
        line(c, X(m["rate"]), Y(v) + 16 * up, X(m["rate"]), yb - 24, col, g * 0.7, 2.5, [5, 8])

    dot("1", LIME, her + 0.8, 1)
    dot("11", AMBER, half + 0.2, 1)
    dot("13", SOFT, add + 1.0, 1)
    # the three contracts in euros
    for j, (i, s, col, l1, l2) in enumerate(
        (
            ("1", her, LIME, "The woman in this video", "signed at 47, interest at 2.3%"),
            ("11", take, AMBER, "A woman who signed at 57", "interest at 0.5%"),
            ("13", add + 0.5, SOFT, "A man who signed at 60", "for a pension at 62, interest at 2.3%"),
        )
    ):
        m = CASES[i]
        x, y, w = 1180, 226 + j * 250, 644
        g = a * ap(t, s)
        card(c, x, y, w, 234, col, g, 18)
        txt(c, l1, x + 28, y + 46, "s", 32, WHITE, g)
        txt(c, l2, x + 28, y + 82, "r", 26, SOFT, g)
        txt(c, f"Projection[{i}]", x + w - 28, y + 218, "m", 22, MUTED, g, 1)
        gap = m["account"] - m["guar"]
        k = 310 / max(m["account"], m["guar"])
        s2 = {"1": time, "11": miss, "13": add + 0.9}[i]
        for n, (l, v, cc) in enumerate((("paid in", m["guar"], WHITE), ("the account", m["account"], LIME))):
            yy = y + 104 + n * 42
            txt(c, l, x + 28, yy + 25, "r", 25, SOFT, g)
            rect(c, x + 176, yy, v * k * out(P(t, s + 0.2 + n * 0.3, s + 0.9 + n * 0.3)), 32, cc, a * ap(t, s), 4)
            txt(c, eur(v), x + w - 28, yy + 26, "s", 27, cc, g, 1)
        g = a * ap(t, s2)
        if gap > 0:
            txt(c, f"{eur(gap)} to spare", x + 176, y + 218, "b", 30, LIME, g)
        else:
            rect(c, x + 176 + m["account"] * k + 2, y + 146, max(5, -gap * k - 2), 32, RED, g, 3)
            txt(c, f"{eur(-gap)} are missing", x + 176, y + 218, "b", 30, RED, g)
    txt(c, "The three lines are added runs, not part of delib.", 96, 962, "r", 24, MUTED, a * ap(t, her + 0.3))


YR = {
    k: [sum(S[k][12 * i : 12 * i + 12]) for i in range(N // 12)]
    for k in ("prems", "zuls", "db", "sv", "tv", "lump", "ann", "exp", "net")
}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    n = N // 12
    X0, BW, Z, kk = 218, 1604 / n, 378, 0.0468
    X = lambda i: X0 + i * BW
    t1, t2, tc, tp = (
        T("For seventeen", 0.2),
        T("and a little", -0.1),
        T("Then comes", -0.1),
        T("and then decades", -0.1),
    )
    tot, o, dif, four, intr = (
        T("In total", -0.1),
        T("and almost", -0.1),
        T("The difference", -0.1),
        T("the four thousand", -0.1),
        T("and from interest", -0.1),
    )
    for v in (2, 0, -2, -4, -6, -8, -10):
        y = Z - v * 1000 * kk
        end = X(n) if v > -2 else X(17) - 6 if v < -2 else X(n)
        line(c, X0, y, end, y, MUTED if v == 0 else LINE, q, 2 if v == 0 else 1.2)
        txt(c, f"{'−' if v < 0 else ''}€{abs(v)},000" if v else "0", X0 - 14, y + 8, "r", 24, MUTED, q, 1)
    for i in range(n):
        x, w = X(i) + 2, BW - 4
        g = lambda s, d, j=i: out(P(t, s + j * d, s + j * d + 0.5))
        e = g(t1, 0.06)
        y = Z
        for v, col in ((YR["prems"][i], AMBER), (YR["zuls"][i], PURPLE)):
            h = v * kk * (e if i < K else ap(t, tc))
            rect(c, x, y - h, w, max(0, h - 1), col, a, 2)
            y -= h
        y = Z
        late = ap(t, tc) if i == K else g(tp, 0.03, i - K)
        for v, col, e in (
            (YR["lump"][i], TEAL, out(P(t, tc, tc + 0.8))),
            (YR["ann"][i], TEAL, late),
            (YR["sv"][i], PINK, g(t2, 0.05)),
            (YR["tv"][i], SOFT, g(t2 + 0.1, 0.05)),
            (YR["db"][i], BLUE, g(t2 + 0.2, 0.05)),
            (YR["exp"][i], RED, g(t2 + 0.3, 0.05) if i < K else late),
        ):
            h = v * kk * e
            rect(c, x, y + (1 if y > Z else 0), w, max(0, h - (1 if h > 3 else 0)), col, a, 2 if h > 4 else 0)
            y += h
    x = X0
    for l, col, s in (
        ("From her", AMBER, t1),
        ("From the state", PURPLE, t1 + 0.3),
        ("Cancelled", PINK, t2),
        ("Moved", SOFT, t2 + 0.15),
        ("On death", BLUE, t2 + 0.3),
        ("Expenses", RED, t2 + 0.45),
        ("Cash and pensions", TEAL, tc),
    ):
        e = a * ap(t, s)
        rect(c, x, 222, 24, 24, col, e, 5)
        txt(c, l, x + 36, 244, "s", 28, WHITE, e)
        x += tw(l, "s", 28) + 76
    for g in range(50, 111, 10):
        txt(c, str(g), X(g - 50) + BW / 2, 966, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 14, 966, "r", 24, MUTED, q, 1)
    line(c, X0, 936, X(n), 936, LINE, q, 1.5)
    g = a * ap(t, tc + 0.5)
    txt(c, eur(YR["lump"][K]), X(K) - 18, 866, "b", 38, TEAL, g, 1)
    txt(c, "in cash, in one month", X(K) - 18, 904, "r", 27, SOFT, g, 1)
    # the whole contract in two bars
    f = a * ap(t, tot)
    M = D["total"]
    x0, k, h = 880, 944 / M["out"], 66
    y1, y2 = 590, 690
    txt(c, "From fifty to the end", x0 - 130, 560, "s", 28, WHITE, f)
    for l, v, y, s in (("In", M["in"], y1, tot), ("Out", M["out"], y2, o)):
        g = a * ap(t, s)
        txt(c, l, x0 - 130, y + 44, "s", 36, WHITE, g)
    e = out(P(t, tot, tot + 0.8))
    both(c, x0, y1, h, M["prems"] * e, M["zuls"] * e, k, a * (e > 0))
    g = a * ap(t, tot + 0.5)
    txt(c, eur(M["in"]), x0 + 20, y1 + 47, "b", 40, INK, g)
    e = out(P(t, o, o + 0.9))
    x = x0
    for v, col in (
        (M["lump"], TEAL),
        (M["ann"], TEAL),
        (M["sv"], PINK),
        (M["tv"], SOFT),
        (M["db"], BLUE),
        (M["exp"], RED),
    ):
        rect(c, x, y2, max(0, v * k * e - 2), h, col, a * (e > 0), 5)
        x += v * k * e
    g = a * ap(t, o + 0.6)
    txt(c, eur(M["out"]), x0 + 20, y2 + 47, "b", 40, INK, g)
    txt(c, "in cash", x0 + M["lump"] * k - 14, y2 + h + 32, "r", 25, TEAL, g, 1)
    txt(c, "in pensions", x0 + (M["lump"] + M["ann"]) * k - 14, y2 + h + 32, "r", 25, TEAL, g, 1)
    # what fills the gap
    xa, xb, xc = x0 + M["in"] * k, x0 + (M["in"] + AV[0]) * k, x0 + M["out"] * k
    g = a * ap(t, dif)
    rect(c, xa + 2, y1, xc - xa - 2, h, WHITE, g * (1 - 0.6 * ap(t, intr)), 5, 2.5)
    g = a * ap(t, four)
    rect(c, xa + 3, y1, xb - xa - 4, h, LIME, g, 5)
    hatch(c, xb + 1, y1, xc - xb - 1, h, LIME, a * ap(t, intr))
    txt(c, f"{eur(AV[0])} already there", xb - 34, y1 - 16, "s", 25, LIME, g, 1)
    txt(c, "+ interest", 1824, y1 - 16, "s", 25, LIME, a * ap(t, intr), 1)
    txt(
        c, "Projection[1]: expected amounts, allowing for the contracts that end early", 1824, 900, "r", 24, MUTED, q, 1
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
            ("Riester_DE_S", "the model", "the model"),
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
    txt(c, "delib/products/riester_rente", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "closed"), ("The model", "model", "repeat"), ("The results", "thousand", "cash")],
)
