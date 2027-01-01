"""Rürup Pension explainer: the Basisrente, and the Basis_DE_S model of delib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(
    __file__,
    hold=dict(tax=1.4, stop=0.3, death=0.3, account=0.7, factor=1.4, model=0.4, ledgers=0.5, sure=0.4, cash=1.6),
)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber what he pays in, lime the account and its interest, teal the pension, pink
# contracts that have stopped paying, blue life and death: who has died, and what a family gets. Purple is tax, red
# charges and costs, white the contracts in force.
D = film.data
S = D["1"]  # the contract of the video: lists by year up to 67, and by month for its thousand copies
RUN = D["runs"]  # his pension, and the same with something changed
N, T0, RY, AGE0, INC = S["n"], S["T"], S["ry"], S["age0"], S["inc"]  # the pension starts in month 264, at 67
PAY = [a + b for a, b in zip(S["prem"], S["zuz"])]  # what he pays in, by year
AV, FUND = S["av"], D["made"]["fund"]  # his account at the start of each year, and at 67 with the final bonus
OUT = [12 * INC * (1 + S["rise"]) ** j for j in range(60)]  # the pension of each year, from 67 on
AMBER2 = mix(AMBER, WHITE, 0.45)  # the top-ups
eur = lambda v, d=0: f"{'−' if v < 0 else ''}€{abs(v):,.{d}f}"


# ---------- shapes ----------
def cross(c, x, y, s, col, a=1.0, w=4):
    line(c, x - s, y - s, x + s, y + s, col, a, w)
    line(c, x - s, y + s, x + s, y - s, col, a, w)


def curve(p0, p1, p2, v):
    """the point at v, from 0 to 1, on a curve from p0 to p2 pulled towards p1"""
    return [(1 - v) ** 2 * i + 2 * v * (1 - v) * j + v * v * k for i, j, k in zip(p0, p1, p2)]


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


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "Germany", 104, 222 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Rürup", "Pension")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 396 + i * 176 + 30 * (1 - v), "b", 176, WHITE, a * v)
    v = ap(t, 0.8, 0.8)
    txt(c, "Basisrente", 104, 660 + 20 * (1 - v), "s", 62, SOFT, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 762 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "delib · Basis_DE_S", 104, 834 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # twenty-two years of payments and the tax that they save, the account under lock, and a pension for life
    Y, k, pw = 790, 168 / OUT[0], 14.7
    X = lambda i: 1040 + i * pw
    s0, s1, s2 = T("tax relief now", -0.1), T("for money that"), T("as an income")
    top = lambda y: Y - AV[int(y)] / AV[-1] * 520
    grow = io(P(t, s0, s1 + 0.6)) * RY
    hill = [(X(i), top(i)) for i in range(int(grow) + 1)]
    if grow < RY:
        hill.append((X(grow), lerp(top(int(grow)), top(int(grow) + 1), grow - int(grow))))
    area(c, hill, [(x, Y) for x, _ in hill], LIME, a * 0.2)
    for i, v in enumerate(PAY):
        h = v * k * out(clamp(grow - i))
        cut = out(P(t, s0 + 0.5 + i * 0.05, s0 + 1.0 + i * 0.05)) * 0.42 * h
        rect(c, X(i) + 1.5, Y - h, pw - 3, h, AMBER, a, 3)
        rect(c, X(i) + 1.5, Y - h, pw - 3, cut, PURPLE, a, 3)
    poly(c, hill, INK, a, 12)
    poly(c, hill, LIME, a, 5)
    line(c, 1020, Y, 1850, Y, MUTED, a * ap(t, 0.5), 3)
    shut = ap(t, T("can only"), 0.35)
    lock(c, X(18.1), 540 - 26 * (1 - shut), 54, WHITE, a * shut)
    for j in range(33):
        x = X(RY + j) + 1.5
        s = s2 + 0.1 + j * 0.05
        h = OUT[j] * k * out(P(t, s, s + 0.5))
        rect(c, x, Y - h, pw - 3, h, TEAL, a * (1 - 0.95 * io(P(j, 14, 33))), 3)
    txt(c, "Tax relief now", X(0), Y + 54, "s", 34, PURPLE, a * ap(t, s0 + 0.4))
    txt(c, "Income for life", X(54), Y + 54, "s", 34, TEAL, a * ap(t, s2 + 0.2), 1)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Pay in for decades, get an income for life")
    man = T("Take a man")
    go = io(P(t, man - 0.15, man + 1.0))
    # who it is for: two groups of people, two pensions
    g0 = a * (1 - P(t, man - 0.1, man + 0.5))
    made, mil = T("It was made"), T("almost three")
    for j, (x, who, col, box, l, s) in enumerate(
        (
            (96, "Employees", SOFT, "State pension", "they have to pay in", t0 + 0.5),
            (980, "The self-employed", AMBER, "Basisrente", "most of them are not in the state pension", made),
        )
    ):
        g = g0 * ap(t, s)
        q = g0 * ap(t, t0 + 0.3) if j else g
        txt(c, who, x, 300, "s", 40, col, g)
        for i in range(7):
            person(c, x + 38 + i * 76, 470 + (i % 2) * 14, 118, col, g * ap(t, s + i * 0.05))
        pipe(c, [(x + 266, 500), (x + 266, 612)], t, col, g, 3, 0.7, 8)
        card(c, x, 618, 844, 190, TEAL if j else LINE, q, 20)
        txt(c, box, x + 40, 704, "b", 62, TEAL if j else WHITE, q)
        txt(c, l, x + 40, 766, "r", 33, SOFT, g)
    txt(c, "nicknamed after Bert Rürup, whose commission prepared it", 980, 868, "r", 27, MUTED, g0 * ap(t, made))
    g = g0 * ap(t, mil)
    txt(c, "2.9 million contracts", 980, 934, "b", 46, WHITE, g)
    txt(c, "in 2025 (GDV)", 980 + tw("2.9 million contracts", "b", 46) + 20, 934, "r", 27, MUTED, g)
    # his own contract: one bar a year, what he pays in and what he gets
    if t < man - 0.2:
        return
    b = a * P(t, man + 0.2, man + 0.8)
    Y, k, pw = 866, 262 / OUT[0], 27.6
    X = lambda i: 150 + i * pw
    pays, ris, tops, gets, each = (
        T("He pays in"),
        T("rising by"),
        T("In good years"),
        T("From sixty-seven"),
        T("here, about"),
    )
    u = month_at(
        t, [(pays - 0.1, 0), (tops - 0.3, RY - 1), (gets, RY - 1), (gets + 0.9, RY), (each, RY), (each + 2.6, 52)]
    )
    line(c, 130, Y, 1824, Y, MUTED, b, 2)
    for i in [0, 5, 10, 15, 22, 30, 40, 50, 60]:
        txt(c, str(AGE0 + i), X(i) + 11, Y + 38, "r", 25, TEAL if i == RY and t > gets else MUTED, b, 0.5)
    txt(c, "age", 130, Y + 38, "r", 25, MUTED, b, 1)
    txt(
        c,
        "one bar = one year, and its height = what goes in or comes out",
        X(0),
        Y + 84,
        "r",
        25,
        MUTED,
        b * ap(t, pays + 0.6),
    )
    lift = io(P(t, gets - 0.1, gets + 0.8))
    order = [(i * 7) % RY for i in range(RY)]  # good years come in no order
    for i in range(61):
        if i < RY:
            h = S["prem"][i] * k * out(clamp((u - i) * 1.5 + 1) if t > pays - 0.1 else 0)
            rect(c, X(i), Y - h, 22, h, AMBER, a, 4)
            s = tops + 0.3 + order[i] * 0.09
            h2 = S["zuz"][i] * k * out(P(t, s, s + 0.45))
            rect(c, X(i), Y - h - h2 - 3, 22, h2, AMBER2, a, 4)
        else:
            j = i - RY
            s = each + 0.1 + j * 0.05
            e = lift if j == 0 else out(P(t, s, s + 0.5))
            h = OUT[j] * k * e
            rect(c, X(i), Y - h, 22, h, TEAL, a * (1 - 0.92 * io(P(i, 46, 62))), 4)
    # he walks along the payments, and the pension carries him
    i = int(u)
    tall = lambda i: (
        (S["prem"][i] * k + S["zuz"][i] * k * P(t, tops + 0.3, tops + 2.2))
        if i < RY
        else OUT[i - RY] * k * (lift if i == RY else 1)
    )
    h = lerp(tall(i), tall(i + 1), u - i) if t > pays else S["prem"][0] * k * P(t, pays - 0.1, pays + 0.3)
    p = curve((980 + 38, 470, 118), (600, 700, 110), (X(u) + 11, Y - h - 5, 92), go)
    col = mix(AMBER, WHITE, go)
    person(c, p[0], p[1], p[2], col, a)
    if go > 0.99:
        txt(c, str(AGE0 + int(u + 0.02)), p[0], p[1] - 104, "b", 34, WHITE, a * ap(t, man + 1.0), 0.5)
    f = a * ap(t, T("six thousand", -0.1))
    txt(c, "€6,000 a year", X(0), 292, "b", 58, AMBER, f)
    txt(c, "rising by 2% a year", X(0), 342, "r", 33, SOFT, a * ap(t, ris))
    f = a * ap(t, T("top-up", -0.2))
    rect(c, X(0), 380, 26, 26, AMBER2, f, 5)
    txt(c, "a top-up in good years,", X(0) + 42, 404, "s", 33, WHITE, f)
    f = a * ap(t, T("up to four", -0.1))
    txt(c, "up to €4,000", X(0) + 42, 446, "s", 33, WHITE, f)
    txt(c, "here €2,800 to €3,600 on average", X(0) + 42, 486, "r", 27, SOFT, f)
    f = a * ap(t, T("eight hundred", -0.1))
    txt(c, f"{eur(INC)} a month", X(RY), 292, "b", 58, TEAL, f)
    txt(c, "for life, if he pays in to the end", X(RY), 342, "r", 33, SOFT, f)
    txt(c, "It rises by 1% a year here, which is not guaranteed.", X(RY), 386, "r", 27, MUTED, f)


def taxed(year):
    """the taxable part of a pension, in percent, by the year in which it starts (income tax act, section 22)"""
    if year <= 2020:
        return 50 + 2 * (year - 2005)
    return min(100, 81 + (year - 2021) if year <= 2022 else 82.5 + 0.5 * (year - 2023))


def s_tax(c, t, a, t0):
    T = lambda w, d=0: at("tax", w, d)
    head(c, t, a, t0, "Why people buy it", "Tax relief now, tax later")
    pays, limit, rate, cost, ret, share, bet, low = (
        T(w, -0.1)
        for w in ("What he", "up to a limit", "At a tax", "cost him", "In return", "ninety-five", "The bet", "lower by")
    )
    # ten thousand euros, and the year's limit to the same scale; they move up when the pension comes in
    x0, y, h, k = 560, 262 + 150 * (1 - io(P(t, ret - 0.5, ret + 0.4))), 104, 380 / 10_000
    lim = 32_308
    f = a * ap(t, pays)
    txt(c, "He pays in", 96, y + 46, "s", 38, WHITE, f)
    txt(c, "€10,000, for example", 96, y + 88, "r", 30, SOFT, f)
    g = a * ap(t, limit)
    e = out(P(t, limit, limit + 0.9))
    rect(c, x0, y, lim * k * e, h, LINE, g * 0.35, 8)
    rect(c, x0, y, lim * k * e, h, SOFT, g, 8, 2.5)
    for v in (10, 20, 30):
        line(c, x0 + v * 1000 * k, y + h + 8, x0 + v * 1000 * k, y + h + 20, MUTED, g * P(e, v / 33, v / 32), 2)
    txt(c, "the limit in 2027: €32,308", x0 + lim * k, y + h + 50, "s", 32, WHITE, g, 1)
    txt(c, "for one person, and twice that for a couple", x0 + lim * k, y + h + 90, "r", 26, MUTED, g, 1)
    part = 0.42 * 10_000 * k
    drop = io(P(t, rate + 1.5, rate + 2.6))
    grow = out(P(t, pays, pays + 0.7))
    keep = 10_000 * k - part
    rect(c, x0, y, (keep if t > rate + 0.6 else 10_000 * k) * grow, h, AMBER, a, 8)
    if t > rate + 0.6:
        col = mix(AMBER, PURPLE, P(t, rate + 0.7, rate + 1.3))
        rect(c, x0 + keep + 5, y + 150 * drop, part - 5, h * lerp(1, 0.75, drop), col, a, 8)
    txt(
        c,
        "€10,000",
        x0 + 5000 * k,
        y + 67,
        "b",
        46,
        INK,
        a * ap(t, pays + 0.4) * (1 - P(t, rate + 0.3, rate + 0.6)),
        0.5,
    )
    txt(c, "€5,800", x0 + keep / 2, y + 67, "b", 46, INK, a * ap(t, T("five thousand", -0.1)), 0.5)
    txt(c, "what it costs him", x0, y - 18, "s", 28, AMBER, a * ap(t, cost))
    g = a * ap(t, rate + 2.3)
    txt(c, "€4,200", x0 + keep + 5 + part / 2, y + 150 + 52, "b", 38, INK, g, 0.5)
    txt(c, "less tax, at a rate of 42%", x0 + keep - 14, y + 150 + 51, "s", 31, PURPLE, g, 1)
    # the taxable part of the pension
    X = lambda v: 176 + (v - 2005) / 55 * 800
    Y = lambda v: 916 - v / 100 * 250
    g = a * ap(t, ret)
    txt(c, "The taxable part of a pension,", 96, 588, "s", 32, PURPLE, g)
    txt(c, "by the year in which it starts", 96 + tw("The taxable part of a pension, ", "s", 32), 588, "r", 32, SOFT, g)
    line(c, X(2005), 916, X(2060), 916, MUTED, g, 2)
    for v in (50, 100):
        line(c, X(2005), Y(v), X(2060), Y(v), LINE, g, 1.5)
        txt(c, f"{v}%", X(2005) - 14, Y(v) + 8, "r", 24, MUTED, g, 1)
    for v in (2005, 2027, 2058):
        txt(c, str(v), X(v), 950, "r", 24, MUTED, g, 0.5)
    e = P(t, ret + 0.1, ret + 1.7) * 55
    pts = [(X(2005 + i), Y(taxed(2005 + i))) for i in range(int(e) + 1)]
    area(c, pts, [(x, 916) for x, _ in pts], PURPLE, a * 0.3)
    poly(c, pts, PURPLE, a, 5)
    g = a * ap(t, ret + 1.0)
    circ(c, X(2027), Y(taxed(2027)), 9, WHITE, g)
    txt(c, "84.5%", X(2027), Y(taxed(2027)) + 44, "s", 28, WHITE, g, 0.5)
    g = a * ap(t, share)
    txt(c, "2048", X(2048), 950, "b", 26, WHITE, g, 0.5)
    line(c, X(2048), Y(95), X(2048), 916, WHITE, g, 2.5, [6, 8])
    circ(c, X(2048), Y(95), 12, WHITE, g)
    txt(c, "95%", X(2048), Y(95) - 26, "b", 48, WHITE, g, 0.5)
    # the bet: two tax rates
    x1, yb, kk = 1150, 916, 250 / 42
    g = a * ap(t, bet)
    card(c, 1060, 536, 764, 424, LINE, g, 20)
    txt(c, "The bet", 1096, 592, "s", 34, WHITE, g)
    e = out(P(t, bet + 0.1, bet + 0.8))
    rect(c, x1, yb - 42 * kk * e, 130, 42 * kk * e, PURPLE, a, 8)
    txt(c, "42%", x1 + 65, yb - 42 * kk + 52, "b", 44, INK, g, 0.5)
    txt(c, "now", x1 + 65, 946, "r", 26, SOFT, g, 0.5)
    v = lerp(42, 25, io(P(t, low - 0.2, low + 0.8)))
    f = a * ap(t, T("his tax rate", -0.1))
    rect(c, x1 + 180, yb - v * kk, 130, v * kk, PURPLE, f * 0.4, 8)
    rect(c, x1 + 180, yb - v * kk, 130, v * kk, PURPLE, f, 8, 2.5)
    txt(c, "25%" if v < 25.5 else "?", x1 + 245, yb - v * kk + 52, "b", 44, WHITE, f, 0.5)
    txt(c, "later", x1 + 245, 946, "r", 26, SOFT, f, 0.5)
    # what it means for every hundred euros: the relief now, and the tax later
    xx = 1500
    for l1, l2, y, s in (("€100 paid in", "saves €42", 690, bet + 0.3), ("€100 of pension", "costs €24", 840, low)):
        f = a * ap(t, s)
        txt(c, l1, xx, y, "r", 29, SOFT, f)
        txt(c, l2, xx, y + 46, "b", 40, PURPLE, f)
    txt(c, "if it is 25% by then", xx, 924, "r", 27, SOFT, a * ap(t, low + 0.2))


BANS = (
    ("cash the", "Cash it in", "nicht kapitalisierbar"),
    ("sell it", "Sell it", "nicht veräußerbar"),
    ("borrow", "Borrow against it", "nicht beleihbar"),
    ("or sign", "Sign it over", "nicht übertragbar"),
    ("leave it", "Leave it to his heirs", "nicht vererblich"),
)


def s_rules(c, t, a, t0):
    T = lambda w, d=0: at("rules", w, d)
    head(c, t, a, t0, "The rules", "Five bans, and one way out")
    f = a * ap(t, t0 + 0.2)
    x, y, w, h = 770, 248, 380, 430
    out_, sixty, cred = T("The money only", 0.1), T("and not before", -0.1), T("In return", -0.1)
    bans = T("five bans", -0.1)
    # every way out of the savings, and a cross on it
    for j, (word, l, de) in enumerate(BANS):
        left = j < 3
        yy = 236 + (j % 3) * 156
        xc = 96 if left else 1360
        s = T(word, -0.05)
        g = a * ap(t, bans + j * 0.1)
        no = P(t, s, s + 0.25)
        ends = (xc + 464, x) if left else (x + w, xc)
        xm = sum(ends) / 2
        line(c, ends[0], yy + 65, ends[1], yy + 65, LINE, g, 4)
        card(c, xc, yy, 464, 130, mix(LINE, RED, no), g, 18, mix(PANEL, RED, 0.16 * no))
        txt(c, l, xc + 32, yy + 58, "s", 37, mix(WHITE, SOFT, no), g)
        txt(c, de, xc + 32, yy + 100, "r", 26, MUTED, g)
        v = out(no)
        circ(c, xm, yy + 65, 30 * v, INK, a)
        circ(c, xm, yy + 65, 30 * v, RED, a * no, 3)
        cross(c, xm, yy + 65, 12 * v, RED, a * no, 6)
    # the savings under lock
    rect(c, x, y, w, h, INK, f, 30)
    liquid(c, x + 6, y + 6, w - 12, h - 12, 262, t, f, LIME, 24)
    rect(c, x, y, w, h, SOFT, f * 0.9, 30, 6)
    txt(c, "His savings", x + w / 2, y + 68, "s", 36, WHITE, f, 0.5)
    lock(c, x + w / 2, y + 268, 96, WHITE, f)
    # the only way out
    g = a * ap(t, out_)
    pipe(c, [(960, y + h + 4), (960, 772)], t, TEAL, g, 2, 0.9, 9)
    card(c, 560, 774, 800, 168, TEAL, g, 20, mix(PANEL, TEAL, 0.16))
    person(c, 628, 914, 104, WHITE, g)
    txt(c, "A monthly income, for life", 700, 846, "b", 46, TEAL, g)
    txt(c, "from 62 at the earliest, and here from 67", 700, 900, "r", 32, SOFT, a * ap(t, sixty))
    g = a * ap(t, cred)
    yy = 236 + 2 * 156
    line(c, x + w, yy + 65, 1360, yy + 65, LINE, g, 4)
    card(c, 1360, yy, 464, 130, TEAL, g, 18)
    txt(c, "Creditors can’t take it", 1392, yy + 58, "s", 37, WHITE, g)
    txt(c, "up to a limit set by law", 1392, yy + 100, "r", 26, SOFT, a * ap(t, T("up to a", -0.1)))
    circ(c, 1255, yy + 65, 30 * ap(t, cred), INK, a)
    circ(c, 1255, yy + 65, 30 * ap(t, cred), TEAL, g, 3)
    lock(c, 1255, yy + 69, 24, TEAL, g)
    note = "Two exceptions: a very small pension may be paid off in one sum, and a divorce can split the savings."
    txt(c, note, 96, 976, "r", 24, MUTED, a * ap(t, out_ + 0.6))


def s_stop(c, t, a, t0):
    T = lambda w, d=0: at("stop", w, d)
    head(c, t, a, t0, "If money gets tight", "He can stop paying, but not leave")
    no, can, stay, small, ten, get, full = (
        T(w, -0.1) for w in ("He can't", "he can stop", "What he", "becomes", "If he stops", "three hundred", "instead")
    )
    f = a * ap(t, t0 + 0.2)
    X = lambda k: 190 + k * 40.5
    Y = lambda v: 800 - v / AV[-1] * 470
    txt(c, "The account", 96, 262, "s", 32, LIME, f)
    line(c, X(0), 800, X(22), 800, MUTED, f, 2)
    for v in (100, 200):
        line(c, X(0), Y(v * 1000), X(22), Y(v * 1000), LINE, f, 1.5)
        txt(c, f"€{v},000", X(0) - 14, Y(v * 1000) + 8, "r", 24, MUTED, f, 1)
    for k in (0, 5, 10, 15, 22):
        txt(c, str(AGE0 + k), X(k), 950, "r", 25, MUTED, f, 0.5)
    txt(c, "age", X(0) - 34, 950, "r", 25, MUTED, f, 1)
    # the plan, and what becomes of it
    poly(c, [(X(k), Y(v)) for k, v in enumerate(AV)], LIME, f * 0.5, 4, P(t, t0 + 0.2, t0 + 1.3), [3, 10])
    txt(c, "if he pays to the end", X(17.2), Y(AV[17]) - 34, "r", 27, MUTED, f * ap(t, t0 + 1.0), 1)
    e = 10 * io(P(t, t0 + 0.3, can)) + 12 * io(P(t, stay + 0.3, small + 0.5))
    pts = [(X(k), Y(v)) for k, v in enumerate(D["ten"][: int(e) + 1])]
    if e < RY:
        k = int(e)
        pts.append((X(e), lerp(Y(D["ten"][k]), Y(D["ten"][k + 1]), e - k)))
    area(c, pts, [(x, 800) for x, _ in pts], LIME, a * 0.24)
    poly(c, pts, INK, a, 13)
    poly(c, pts, LIME, a, 6)
    # the payments, year by year
    stopped = P(t, can, can + 0.4)
    txt(c, "pays in", X(0) - 14, 858, "r", 25, AMBER, f, 1)
    for k in range(RY):
        on = clamp(e - k) if k < 10 else 0
        rect(c, X(k) + 3, 834, 34, 34, AMBER, f * 0.35, 5, 2)
        rect(c, X(k) + 3, 834, 34, 34, AMBER, a * on, 5)
        if k >= 10:
            rect(c, X(k) + 2, 833, 36, 36, INK, a * stopped, 5)
            rect(c, X(k) + 3, 834, 34, 34, PINK, a * stopped * 0.6, 5, 2)
    g = a * ap(t, can)
    line(c, X(10), Y(D["ten"][10]) + 10, X(10), 826, PINK, g, 3, [6, 8])
    person(c, X(10), Y(D["ten"][10]) - 12, 80, mix(WHITE, PINK, stopped), a * ap(t, t0 + 0.4))
    txt(c, "stops paying", X(10) + 14, 776, "s", 29, PINK, g)
    txt(c, "Beitragsfreistellung: no more payments, and the contract goes on", X(0), 908, "r", 25, MUTED, g)
    g = a * ap(t, no) * (1 - 0.6 * P(t, can, can + 0.5))
    rect(c, X(0) + 24, 312, 264, 64, INK, g, 32)
    rect(c, X(0) + 24, 312, 264, 64, RED, g, 32, 2.5)
    cross(c, X(0) + 60, 344, 11, RED, g, 5)
    txt(c, "No cancelling", X(0) + 88, 354, "s", 27, WHITE, g)
    # what it means at 67
    x1, kk = 1236, 470 / INC
    g = a * ap(t, small)
    txt(c, "His pension from 67, a month", 1196, 262, "s", 32, TEAL, g)
    line(c, 1196, 800, 1824, 800, MUTED, g, 2)
    for j, (v, l1, l2, s, col) in enumerate(
        ((RUN["ten"], "if he stops", "after ten years", get, TEAL), (INC, "if he pays", "to the end", full, TEAL))
    ):
        g = a * ap(t, s if j else small + 0.1)
        h = v * kk * out(P(t, (s if j else small) + 0.1, (s if j else small) + 0.9))
        xx = x1 + j * 300
        rect(c, xx, 800 - h, 250, h, col, a * (0.55 if j else 1), 8)
        g = a * ap(t, s + 0.5 * j)  # the second amount once its bar is high enough
        txt(c, eur(v), xx + 125, 800 - v * kk + 66, "b", 56, INK, g, 0.5)
        g = a * ap(t, full + 0.1 if j else ten)
        txt(c, l1, xx + 125, 846, "s", 30, PINK if j == 0 else WHITE, g, 0.5)
        txt(c, l2, xx + 125, 884, "s", 30, PINK if j == 0 else WHITE, g, 0.5)
    txt(c, "Stopping after ten years is an added run, not part of delib.", 1824, 950, "r", 24, MUTED, a * ap(t, ten), 1)


def s_death(c, t, a, t0):
    T = lambda w, d=0: at("death", w, d)
    head(c, t, a, t0, "If he dies before 67", "Nothing in cash, for anyone")
    none, sav, cov, too, own, here = (
        T(w, -0.1) for w in ("Then nothing", "His savings", "He can add", "But that", "and it makes", "here, by")
    )
    f = a * ap(t, t0 + 0.2)
    # on his own
    card(c, 96, 236, 836, 704, LINE, f, 20)
    txt(c, "Without cover", 136, 300, "s", 38, WHITE, f)
    dead = P(t, T("dies"), T("dies", 0.4))
    person(c, 226, 520, 128, mix(WHITE, BLUE, dead), f)
    cross(c, 226, 456, 44 * out(dead), RED, a * dead, 7)
    lev = lerp(120, 6, io(P(t, sav + 0.4, sav + 2.2)))
    tank(c, 408, 372, 190, 148, lev, t, f, LIME)
    txt(c, "his savings", 503, 564, "s", 28, LIME, f, 0.5)
    g = a * ap(t, none)
    pipe(c, [(604, 446), (720, 446)], t, LIME, g, 2, 0.6, 7, "line")
    family(c, 808, 520, 112, MUTED, g)
    txt(c, "€0", 808, 384, "b", 50, WHITE, a * ap(t, T("nothing", -0.1)), 0.5)
    txt(c, "his family", 808, 564, "s", 28, WHITE, g, 0.5)
    v = ap(t, T("nothing", 0.1), 0.3)
    circ(c, 662, 446, 26 * v, INK, a)
    circ(c, 662, 446, 26 * v, RED, a * v, 3)
    cross(c, 662, 446, 10 * v, RED, a * v, 5)
    g = a * ap(t, sav)
    pipe(c, [(503, 590), (503, 694)], t, LIME, g, 3, 0.8, 8)
    for i in range(9):
        person(c, 184 + i * 82, 832 + (i % 2) * 16, 104, WHITE, g * ap(t, sav + i * 0.06))
        glow = a * P(t, sav + 1.2 + i * 0.08, sav + 1.7 + i * 0.08)
        circ(c, 184 + i * 82, 714 + (i % 2) * 16, 7, LIME, glow)
    txt(c, "help to pay for those who live on", 514, 904, "s", 32, WHITE, g, 0.5)
    # with a cover
    g = a * ap(t, cov)
    card(c, 988, 236, 836, 704, mix(LINE, BLUE, ap(t, cov)), g, 20)
    txt(c, "With cover for his family", 1028, 300, "s", 38, WHITE, g)
    family(c, 1118, 520, 128, BLUE, g)
    txt(c, "only a spouse or registered partner,", 1222, 410, "r", 30, SOFT, g)
    txt(c, "and children while child benefit is paid", 1222, 452, "r", 30, SOFT, g)
    h = a * ap(t, too)
    txt(c, "a pension, never one sum", 1222, 514, "s", 34, BLUE, h)
    for i in range(18):
        s = too + 0.5 + i * 0.07
        rect(c, 1222 + i * 30, 538, 22, 30 * out(P(t, s, s + 0.4)), BLUE, a * (1 - 0.8 * io(P(i, 9, 18))), 3)
    h = a * ap(t, own)
    txt(c, "His own pension, a month", 1028, 652, "s", 30, WHITE, h)
    kk = 516 / INC
    for j, (v, l, s, col) in enumerate(((INC, "without", own, SOFT), (RUN["wife"], "with", own + 0.5, TEAL))):
        h = a * ap(t, s)
        yy = 676 + j * 92
        txt(c, l, 1146, yy + 48, "r", 28, SOFT, h, 1)
        rect(c, 1164, yy, v * kk * out(P(t, s, s + 0.7)), 72, col, a * (0.5 if j == 0 else 1), 8)
        txt(c, eur(v), 1188, yy + 51, "b", 42, INK if j else WHITE, h)
    h = a * ap(t, here)
    hatch(c, 1164 + RUN["wife"] * kk + 3, 768, (INC - RUN["wife"]) * kk - 3, 72, RED, h)
    txt(c, "−7%", 1164 + INC * kk + 18, 768 + 51, "b", 42, RED, h)
    txt(
        c,
        "Cover of 60% of his pension, at the price that delib assumes.",
        1028,
        884,
        "r",
        25,
        MUTED,
        a * ap(t, own + 0.6),
    )
    txt(
        c,
        "For this contract it is an added run; Projection[3] has the cover.",
        1028,
        916,
        "r",
        25,
        MUTED,
        a * ap(t, own + 0.6),
    )


def s_account(c, t, a, t0):
    T = lambda w, d=0: at("account", w, d)
    head(c, t, a, t0, "How it works", "Where the money goes")
    adm, sale, rest, rate, less, low, all_, by, grown = (
        T(w, -0.1)
        for w in (
            "Seven and a half",
            "and the cost",
            "The rest",
            "two point six",
            "then a little",
            "with one percent",
            "In all",
            "and by sixty",
            "two hundred and sixty",
        )
    )
    f = a * ap(t, t0 + 0.2)
    u = month_at(t, [(rest, 0), (less, 8), (all_, 15), (by + 0.2, 20), (grown, RY)])
    i = min(int(u), RY - 1)
    # the money: what he pays in, its charges, and the account that fills up
    x, y, w, h = 320, 446, 320, 404
    cx = x + w / 2
    for part in ("line", "dots"):
        g = f if part == "line" else a * P(t, rest, rest + 0.3) * (t < grown)
        pipe(c, [(396, 296), (cx, 296), (cx, 456)], t, AMBER, g, 4, 0.7, 8, part)
        g = a * ap(t, adm) * (1 if part == "line" else (t < grown))
        pipe(c, [(cx, 296), (640, 296)], t, RED, g, 3, 0.7, 7, part)
    card(c, 96, 236, 300, 120, AMBER, f, 14, INK)
    txt(c, "He pays in", 120, 280, "r", 27, SOFT, f)
    txt(c, f"{eur(PAY[i])} a year", 120, 326, "s", 30, AMBER, f)
    g = a * ap(t, adm - 0.2)
    card(c, 640, 236, 392, 176, RED, g, 14, INK)
    txt(c, "Charges", 664, 278, "s", 30, WHITE, g)
    txt(c, "administration: 7.5%", 664, 322, "r", 27, RED, a * ap(t, adm))
    g = a * ap(t, sale)
    txt(c, f"the sale: {eur(D['sale'][0])} a year", 664, 360, "r", 27, RED, g)
    for j in range(5):
        s = sale + 0.5 + j * 0.25
        rect(c, 664 + j * 36, 378, 30, 16, RED, a * ap(t, s), 4)
    txt(c, "for five years", 664 + 5 * 36 + 8, 394, "r", 24, SOFT, a * ap(t, T("spread", -0.1)))
    k = 356 / AV[-1]
    v = lerp(AV[i], AV[i + 1], u - i)
    net = lerp(sum(S["into"][:i]), sum(S["into"][: i + 1]), u - i)
    c.drawPath(cup(x, y, w, h), pt(INK, f * 0.6))
    liquid(c, x, y, w, h, v * k, t, f, LIME)
    liquid(c, x, y, w, h, net * k, t, f, AMBER)
    c.drawPath(cup(x, y, w, h), pt(SOFT, f * 0.85, 5, True))
    g = a * ap(t, rest)
    txt(c, "Age", 96, 574, "r", 30, MUTED, g)
    txt(c, str(AGE0 + int(u + 1e-6)), 92, 672, "b", 104, WHITE, g)
    txt(c, "The account", 96, 768, "s", 28, LIME, g)
    txt(c, eur(v), 96, 810, "s", 32, WHITE, g)
    g = a * ap(t, T("interest", -0.1))
    pipe(c, [(1060, 500), (820, 500), (820, 610), (x + w + 4, 610)], t, LIME, g, 5, 0.5, 7)
    txt(c, "interest,", 700, 662, "s", 30, LIME, g)
    txt(c, "once a year", 700, 700, "r", 28, SOFT, g)
    # the rate of each year, and the minimum under it
    x0, x1, y0, yk = 1126, 1824, 560, 88
    X, Y = lambda m: x0 + m / RY * (x1 - x0), lambda r: y0 - r * 100 * yk
    txt(c, "The rate, % a year", 1060, 256, "s", 30, WHITE, g)
    for r in (0, 1, 2, 3):
        line(c, x0, Y(r / 100), x1, Y(r / 100), MUTED if r == 0 else LINE, g, 2 if r == 0 else 1.5)
        txt(c, str(r), x0 - 16, Y(r / 100) + 8, "r", 24, MUTED, g, 1)
    for q in (0, 5, 10, 15, 20):
        txt(c, str(AGE0 + q), X(q + 0.5), y0 + 34, "r", 24, MUTED, g, 0.5)
    for m, r in enumerate(S["rate"]):
        s = rate + 0.1 + m * 0.03 if m < 10 else less + (m - 10) * 0.06
        h_ = (Y(0) - Y(r)) * out(P(t, s, s + 0.4))
        rect(c, X(m) + 3, y0 - h_, X(1) - X(0) - 6, h_, LIME, a * 0.8, 4)
    for m, r, s, l in (
        (5, 0.026, rate + 0.3, "2.6%"),
        (15, 0.024, less + 0.3, "2.4%"),
        (21, 0.024, less + 0.9, "2.2%"),
    ):
        txt(c, l, X(m), Y(r) - 14, "b", 34, LIME, a * ap(t, s), 0.5)
    g = a * ap(t, low)
    line(c, x0, Y(0.01), lerp(x0, x1, out(P(t, low, low + 0.8))), Y(0.01), INK, a * P(t, low, low + 0.1), 9)
    line(c, x0, Y(0.01), lerp(x0, x1, out(P(t, low, low + 0.8))), Y(0.01), WHITE, a * P(t, low, low + 0.1), 4, [4, 9])
    rect(c, X(6.2), Y(0.01) + 16, 250, 44, INK, g * 0.85, 22)
    txt(c, "1% guaranteed", X(6.2) + 24, Y(0.01) + 47, "s", 27, WHITE, g)
    # from what he pays in to what he has at 67
    xb, wb = 1060, 480
    M = D["made"]
    kb = wb / max(M["paid"] - M["charges"] + M["interest"], M["av"])
    rows = (
        ("He pays in", M["paid"], 0, AMBER, all_ + 0.2, ""),
        ("Charges", -M["charges"], M["paid"], RED, T("thousand euros", 0.2), ""),
        ("Interest", M["interest"], M["paid"] - M["charges"], LIME, by + 0.1, "+"),
        ("The account at 67", M["av"], 0, LIME, T("has grown", -0.1), ""),
    )
    for j, (l, v, base, col, s, sign) in enumerate(rows):
        g = a * ap(t, s)
        yy = 634 + j * 84
        txt(c, l, xb, yy + 24, "s", 28, WHITE, g)
        rect(c, xb, yy + 36, wb, 32, LINE, g * 0.35, 5)
        e = out(P(t, s + 0.1, s + 0.7))
        rect(c, xb + (base if v > 0 else base + v * e) * kb, yy + 36, max(4, abs(v) * kb) * e, 32, col, a, 4)
        txt(c, f"{sign}{eur(v)}", 1824, yy + 64, "b", 36, col, g, 1)
    notes = (
        "The sale also costs 2.5% of each top-up. Further charges:",
        "€36 a year, and 0.35% a year of the account.",
    )
    wrap(c, notes, 96, 918, "r", 24, MUTED, a * ap(t, sale + 1.0))


def s_factor(c, t, a, t0):
    T = lambda w, d=0: at("factor", w, d)
    head(c, t, a, t0, "At sixty-seven", "One number turns it into a pension")
    bon, one, fac, ten, gua, may, here, high = (
        T(w, -0.1)
        for w in (
            "a final bonus",
            "and one number",
            "The pension factor",
            "for every ten",
            "Twenty-eight",
            "By then",
            "thirty-one",
            "He gets the",
        )
    )
    f = a * ap(t, t0 + 0.2)
    # the account in blocks of ten thousand euros
    bw, bh, gx, gy = 110, 96, 122, 108
    base, n = AV[-1] / 10_000, FUND / 10_000
    XY = lambda i: (96 + i % 7 * gx, 306 + i // 7 * gy)
    txt(c, "The account, in blocks of €10,000", 96, 270, "s", 32, LIME, f)
    won = P(t, high + 0.2, high + 1.4)
    for i in range(28):
        x, y = XY(i)
        e = ap(t, t0 + 0.25 + i * 0.03)
        own = clamp(base - i)  # the part of this block that his account fills, and then the part that the bonus does
        add = clamp(n - i) - own
        rect(c, x, y, bw, bh, LINE, f * 0.35, 12)
        on = out(clamp(won * 34 - i) if won else 0)
        col, col2 = mix(LIME, TEAL, on), mix(mix(LIME, WHITE, 0.5), TEAL, on)
        rect(c, x, y, bw * own * e, bh, col, a, 12 if own * bw > 24 else 4)
        s = bon + 0.2 + (i - 26) * 0.35
        gap = 2 * (1 - on) if own else 0
        rect(c, x + bw * own + gap, y, (bw * add - gap) * out(P(t, s, s + 0.5)), bh, col2, a, 12 if not own else 4)
        every = a * ap(t, ten + i * 0.02)
        if i < 27:
            z = every * (1 - on)
            txt(c, "€10,000", x + bw / 2, y + 42, "s", 22, INK, z, 0.5)
            txt(c, "= €?", x + bw / 2, y + 76, "b", 27, INK, z, 0.5)
            txt(c, "€31.50", x + bw / 2, y + 48, "b", 28, INK, a * on, 0.5)
            txt(c, "a month", x + bw / 2, y + 76, "r", 21, INK, a * on, 0.5)
    g = a * ap(t, bon + 0.2)
    txt(c, eur(AV[-1]), 96, 796, "b", 40, LIME, f)
    w0 = tw(eur(AV[-1]), "b", 40)
    txt(c, f"+ {eur(FUND - AV[-1])}", 96 + w0 + 62, 796, "b", 40, mix(LIME, WHITE, 0.5), g)
    txt(c, "the account at 67", 96, 836, "r", 27, SOFT, f)
    txt(c, "a final bonus of 4%, not guaranteed", 96 + w0 + 62, 836, "r", 27, SOFT, g)
    # the two factors
    xr, w = 1040, 784
    g = a * ap(t, one)
    card(c, xr, 236, w, 470, TEAL, g, 20)
    txt(c, "The pension factor", xr + 36, 300, "b", 44, TEAL, g)
    txt(c, "Rentenfaktor", xr + w - 36, 298, "r", 28, MUTED, g, 1)
    txt(c, "euros a month for every €10,000", xr + 36, 348, "r", 31, SOFT, a * ap(t, fac + 0.4))
    kk = 520 / S["factor"][1]
    for j, (v, l1, l2, s, col) in enumerate(
        (
            (S["factor"][0], "guaranteed", "from the day he signs", gua, WHITE),
            (S["factor"][1], "the insurer’s offer at 67", "may be higher or lower", may, TEAL),
        )
    ):
        y = 388 + j * 156
        g = a * ap(t, s)
        win = P(t, high, high + 0.4)
        dim = 1 - 0.55 * win if j == 0 else 1
        txt(c, l1, xr + 36, y + 26, "s", 29, WHITE, g * dim)
        txt(c, l2, xr + w - 36, y + 26, "r", 26, MUTED, g * dim, 1)
        s2 = s if j == 0 else here
        rect(c, xr + 36, y + 42, 520, 72, LINE, g * 0.35, 8)
        rect(c, xr + 36, y + 42, v * kk * out(P(t, s2, s2 + 0.7)), 72, col, a * dim, 8)
        txt(c, f"€{v:.2f}", xr + w - 36, y + 96, "b", 52, col, a * ap(t, s2 + 0.1) * dim, 1)
        if j:
            rect(c, xr + 18, y - 12, w - 36, 142, TEAL, a * win, 14, 4)
    g = a * ap(t, high + 0.8)
    card(c, xr, 736, w, 204, TEAL, g, 20, mix(PANEL, TEAL, 0.18))
    txt(c, f"{n:.2f} blocks × €31.50", xr + 36, 806, "s", 36, WHITE, g)
    txt(c, f"= {eur(INC)} a month", xr + 36, 888, "b", 64, TEAL, g)
    note = "Projection[13] has a guarantee that beats the offer: €34.00 against €27.72."
    txt(c, note, 96, 940, "r", 24, MUTED, a * ap(t, high))


CSVS = ("model_point_table", "mort_table", "surplus_table", "rentenfaktor_table", "charge_table", "behaviour_table")
CSVS += ("option_table",)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Basis_DE_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    miss = T("What stands", -0.1)
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("Basis_DE_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.05) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.07, da + 0.55 + i * 0.07))
        y = 236 + i * 102
        card(c, 96, y, 400, 66, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 42, "m", 24, SOFT, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(498, y + 33), (570, y + 33), (640, 400)], t + i * 0.13, AMBER, g, 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 640, 300, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 775, 384, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 775, 438, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(910, 400), (1030, 400)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1030, 300, 300, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1180, 384, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1180, 438, "m", 27, TEAL, f * h, 0.5)
    txt(c, f"{D['points']} example contracts", 1180, 538, "r", 25, SOFT, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(
        (
            (1, "Payments and top-ups", "the contract in this video"),
            (3, "Cover for his wife", "60% of his pension"),
            (5, "One payment at 58", "€60,000, and nothing after"),
            (12, "Pension from 70", "twenty years guaranteed"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 240 + i * 176
        pipe(c, [(1330, 400), (1390, 400), (1390, y + 80), (1450, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1450, y, 374, 160, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1476, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1476, y + 76, "s", 25, TEAL, f)
        txt(c, l2, 1476, y + 106, "r", 24, SOFT, f)
        k = P(t, mo, mo + 1.9) * 24
        for j in range(24):
            rect(c, 1476 + j * 13.6, y + 122, 9.5, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)
    # what other savings models have, and this one has not
    g = a * ap(t, miss)
    txt(c, "Missing, because the product has none:", 640, 640, "s", 30, WHITE, g)
    for j, (w, l) in enumerate(
        (("no surrender", "surrender value"), ("no loan", "policy loan"), ("no lump", "lump sum"))
    ):
        s = T(w, -0.05)
        y = 672 + j * 92
        g = a * ap(t, miss + 0.2 + j * 0.15)
        c.drawRoundRect(
            skia.Rect.MakeXYWH(640, y, 690, 72), 14, 14, pt(mix(DIM, RED, P(t, s, s + 0.3)), g, 2.5, True, [10, 10])
        )
        txt(c, l, 724, y + 47, "s", 31, mix(MUTED, SOFT, P(t, s, s + 0.3)), g)
        v = out(P(t, s, s + 0.25))
        cross(c, 682, y + 36, 13 * v, RED, a * (v > 0), 6)
    g = a * ap(t, miss + 0.8)
    txt(c, "check_no_capital() tests it in every month", 640, 974, "r", 25, MUTED, g)


def s_year(c, t, a, t0):
    T = lambda w, d=0: at("year", w, d)
    head(c, t, a, t0, "The model", "One year, two clocks")
    M = D["year"]
    ye, mo, six, fi, ev, end, stop = (
        T(w, -0.1)
        for w in ("in years", "the pension is", "Take the", "In its first", "Every month", "At the end", "and some")
    )
    two = T("two clocks", -0.1)
    # a dial: the year in the middle, and its twelve months around it
    cx, cy, r = 400, 612, 258
    u = month_at(t, [(fi, 0.5), (ev, 0.5), (end, 11.5)])  # the hand, from the middle of one month to the next
    turn = lambda m: -math.pi / 2 + m / 12 * 2 * math.pi
    for m in range(12):
        x, y = cx + r * math.cos(turn(m + 0.5)), cy + r * math.sin(turn(m + 0.5))
        now = P(t, fi, fi + 0.3) * (int(u) == m)
        seen = P(t, fi, fi + 0.3) * (int(u) >= m)
        edge = AMBER if m == 0 else LIME if m == 11 else SOFT
        g = a * ap(t, mo + m * 0.04)
        circ(c, x, y, 46, mix(PANEL, edge, 0.75 if now else 0.28 * seen), g)
        circ(c, x, y, 46, mix(LINE, edge, max(seen, 0.2)), g, 3)
        txt(c, str(M["t"][0] + m), x, y + 12, "M", 31, INK if now > 0.5 else WHITE, g, 0.5)
    g = a * ap(t, ye)
    circ(c, cx, cy, 158, PANEL, g)
    circ(c, cx, cy, 158, mix(LINE, WHITE, 0.5), g, 3)
    txt(c, "k = 5", cx, cy + 4, "M", 62, WHITE, g, 0.5)
    txt(c, "his sixth year", cx, cy + 52, "r", 29, SOFT, a * ap(t, six), 0.5)
    txt(c, "k counts the years", 96, 262, "r", 30, SOFT, a * ap(t, two))
    txt(c, "t counts the months", 96, 302, "r", 30, SOFT, a * ap(t, two + 0.3))
    if t > fi:
        an = turn(u)
        line(
            c,
            cx + 158 * math.cos(an),
            cy + 158 * math.sin(an),
            cx + 204 * math.cos(an),
            cy + 204 * math.sin(an),
            WHITE,
            a * P(t, fi, fi + 0.3),
            6,
        )
    # what happens when
    X0, w = 800, 1024
    die = f"−{S['die'][M['t'][0]]:.6f}"
    groups = (
        (
            "In the first month, t = 60",
            AMBER,
            fi,
            (
                (
                    "prem_pp(k) + zuz_pp(k)",
                    "his premium and his top-up",
                    eur(M["into"] + M["charges"]),
                    T("the payments"),
                ),
                ("prem_to_av_pp(k)", "into the account, less the charges", eur(M["into"]), T("less the")),
            ),
        ),
        (
            "In every month",
            BLUE,
            ev,
            (
                ("pols_death(t)", "contracts that end with a death, out of 1 sold", die, T("a few")),
                ("expenses(t)", "the insurer’s costs", f"−{eur(S['exp'][M['t'][0]], 2)}", T("and expenses")),
            ),
        ),
        (
            "At the end of the year, t = 71",
            LIME,
            end,
            (
                (
                    'av_pp_at(k, "AFT_INT")',
                    "interest of 2.6%, less the charge of 0.35%",
                    f"+{eur(M['interest'])}",
                    T("interest"),
                ),
                ("pols_freeze(t)", "3% of those who still pay stop", f"{M['stop']:.6f}", stop),
            ),
        ),
    )
    for j, (l, col, s, rows) in enumerate(groups):
        y = 236 + j * 240
        g = a * ap(t, two + 0.2 + j * 0.15) * lerp(0.45, 1, P(t, s, s + 0.3))
        on = P(t, s, s + 0.3)
        card(c, X0, y, w, 220, mix(LINE, col, on), g, 18, mix(PANEL, col, 0.1 * on))
        txt(c, l, X0 + 32, y + 46, "s", 31, mix(WHITE, col, on), g)
        for i, (n, d, v, s_) in enumerate(rows):
            col2 = (AMBER, AMBER, BLUE, RED, LIME, PINK)[j * 2 + i]
            yy = y + 70 + i * 72
            txt(c, n, X0 + 32, yy + 26, "M", 25, WHITE, g)
            txt(c, d, X0 + 32, yy + 56, "r", 24, SOFT, g)
            txt(c, v, X0 + w - 32, yy + 46, "b", 40, col2, a * ap(t, s_ - 0.1), 1)
    g = a * ap(t, end + 0.6)
    txt(
        c,
        f"His account: {eur(M['start'])} when the year starts, {eur(M['end'])} when it ends.",
        96,
        968,
        "r",
        26,
        LIME,
        g,
    )


def s_ledgers(c, t, a, t0):
    T = lambda w, d=0: at("ledgers", w, d)
    head(c, t, a, t0, "The model", "Two ledgers, one pension")
    still, stopped, month, add, turn, paid = (
        T(w, -0.1)
        for w in (
            "one for contracts",
            "and one for",
            "In month",
            "the two are",
            "and turned",
            "It is paid",
        )
    )
    u = month_at(t, [(t0 + 0.9, 0), (month + 0.1, 16), (add - 0.2, RY)])
    i = min(int(u), RY - 1)
    at_ = lambda L: lerp(L[i], L[i + 1], u - i)
    run = month_at(t, [(paid + 0.1, T0), (EN["ledgers"] - 0.3, N)])
    last = min(N - 1, int(run))
    now = last if t > paid else min(T0, int(12 * u))
    back = 1 - 0.6 * P(t, paid, paid + 0.6)  # the two ledgers step back when the pension is paid
    n1, n2 = (lerp(S[k][12 * i], S[k][12 * i + 12], u - i) for k in ("pay", "pu"))
    pour = io(P(t, add + 0.3, add + 1.5))
    y, w, h, k = 372, 320, 268, 236 / S["led"][0][-1]
    # two tanks: the accounts of those who still pay, and of those who have stopped
    for j, (x, l, n, L, col, s) in enumerate(
        ((96, "Still paying", n1, S["led"][0], WHITE, still), (592, "Stopped paying", n2, S["led"][1], PINK, stopped))
    ):
        g = a * ap(t, t0 + 0.3 + j * 0.15) * lerp(0.55, 1, ap(t, s)) * back
        txt(c, l, x, 270, "s", 36, col, g)
        txt(c, f"{1000 * n:,.0f} of 1,000 contracts", x, 312, "r", 26, SOFT, g)
        tank(c, x, y, w, h, at_(L) * k * (1 - pour), t, g, LIME)
        g2 = g * (1 - pour)
        rect(c, x + 74, y + h - 74, w - 148, 50, INK, g2 * 0.75, 25)
        txt(c, eur(at_(L)), x + w / 2, y + h - 38, "b", 33, LIME, g2, 0.5)
    g = a * ap(t, t0 + 0.9) * (1 - P(t, add - 0.3, add))
    pipe(c, [(422, 470), (586, 470)], t, PINK, g, 2, 0.7, 8)
    txt(c, "each year,", 504, 408, "r", 25, PINK, g, 0.5)
    txt(c, "some move", 504, 440, "r", 25, PINK, g, 0.5)
    g = a * ap(t, t0 + 0.4)
    txt(c, "Age", 504, 560, "r", 27, MUTED, g, 0.5)
    txt(c, str(AGE0 + now // 12), 504, 630, "b", 68, WHITE, g, 0.5)
    # poured together, and turned into one pension
    g = a * ap(t, add)
    for j, x in enumerate((256, 752)):
        way = [(x, 644), (x, 690), (504, 690), (504, 724)]
        pipe(c, way, t + j * 0.3, LIME, g * back, 3, 0.8, 8, "line")
        pipe(c, way, t + j * 0.3, LIME, g * (1 - P(t, add + 1.5, add + 2.0)), 3, 0.8, 8, "dots")
    card(c, 96, 726, 816, 110, LIME, g, 18)
    txt(c, "fund_at_conv()", 128, 770, "M", 26, WHITE, g)
    txt(c, "both ledgers, and the final bonus of 4%", 128, 808, "r", 25, SOFT, g)
    txt(c, eur(S["fund"]), 880, 796, "b", 48, LIME, a * ap(t, add + 1.0), 1)
    g = a * ap(t, turn)
    card(c, 96, 852, 816, 110, TEAL, g, 18, mix(PANEL, TEAL, 0.16))
    txt(c, "ann_mth_pp(264)", 128, 896, "M", 26, WHITE, g)
    txt(c, "a month, on average, for each who is alive", 128, 934, "r", 25, SOFT, g)
    txt(c, eur(S["mean"]), 880, 922, "b", 48, TEAL, a * ap(t, T("into a", 0.1)), 1)
    # what the model keeps in each of them
    for j, (n, l1, l2, col, s) in enumerate(
        (
            ("av_pp(k)", "one account, times the contracts", "that still pay", WHITE, still),
            (
                "av_pu_at(k, …)",
                "one total for all who have stopped,",
                "each at a different time, with different savings",
                PINK,
                stopped,
            ),
        )
    ):
        g = a * ap(t, s) * (1 - P(t, paid - 0.5, paid - 0.1))
        yy = 400 + j * 190
        card(c, 1060, yy, 764, 160, mix(LINE, col, 0.7), g, 18)
        txt(c, n, 1092, yy + 48, "M", 28, col, g)
        txt(c, l1, 1092, yy + 92, "r", 28, SOFT, g)
        txt(c, l2, 1092, yy + 128, "r", 28, SOFT, g)
    # the pensions, month after month
    X0, X1, Y = 1060, 1824, 742
    cx = lambda m: X0 + (m - T0) / (N - T0) * (X1 - X0)
    g = a * ap(t, t0 + 0.5)
    txt(c, "t =", 1060, 300, "M", 40, MUTED, g)
    txt(c, str(now), 1150, 300, "b", 92, WHITE, g)
    txt(
        c,
        "the first month of the pensions" if now == T0 else "the last of 924 months" if now == N - 1 else "",
        1060,
        346,
        "r",
        27,
        TEAL,
        g,
    )
    g = a * ap(t, paid)
    txt(c, "Pensions paid in a month, for each contract sold", 1060, 426, "s", 28, TEAL, g)
    line(c, X0, Y, X1, Y, MUTED, g, 2)
    top = max(S["incs"])
    y_ = lambda m: Y - S["incs"][m] / top * 250
    for v in (200, 400, 600):
        line(c, X0, Y - v / top * 250, X1, Y - v / top * 250, LINE, g, 1.5)
        txt(c, f"€{v}", X0 - 12, Y - v / top * 250 + 8, "r", 23, MUTED, g, 1)
    ms = [m for m in range(T0, last + 1, 4)]
    if t > paid and len(ms) > 1:
        pts = [(cx(m), y_(m)) for m in ms]
        area(c, pts, [(x, Y) for x, _ in pts], TEAL, a * 0.45)
        poly(c, pts, TEAL, a, 5)
        circ(c, *pts[-1], 8, TEAL, a)
    for q in (67, 80, 90, 100, 110, 121):
        txt(c, str(q), cx(T0 + (q - 67) * 12) if q < 121 else X1, Y + 34, "r", 24, MUTED, g, 0.5 if q < 121 else 1)
    txt(c, "age", X0 - 30, Y + 34, "r", 24, MUTED, g, 1)
    g = a * ap(t, paid + 0.5)
    words = (
        "How long people live is an assumption: the German life table",
        "for annuities, DAV 2004 R, belongs to the DAV, so delib has a",
        "stand-in of the same shape, to be replaced by the user.",
    )
    wrap(c, words, 1060, 846, "r", 25, SOFT, g)


def _fates():
    """when each of 1,000 contracts stops paying, and when it ends with a death, in months before 67; None if it
    doesn't. Whole numbers that follow the model: 513 pay to the end, 420 stop and are alive at 67, and 67 die"""
    rng = np.random.default_rng(67)
    paying, paid_up, fate = list(range(1000)), [], [[None, None] for _ in range(1000)]
    take = lambda group: group.pop(int(rng.integers(len(group))))
    dead = [0, 0]  # of all, and of those who had stopped
    for m in range(T0):
        after = [
            round(1000 * (1 - S["l"][m + 1])),
            round(1000 * sum(S["pu"][i] * S["die"][i] / S["l"][i] for i in range(m + 1))),
        ]
        for j in range(after[0] - dead[0]):
            group = paid_up if j < after[1] - dead[1] else paying
            fate[take(group)][1] = m
        dead = after
        for _ in range(round(1000 * S["pu"][m + 1]) - len(paid_up)):
            i = take(paying)
            fate[i][0] = m
            paid_up.append(i)
    return fate


FATE = _fates()
COUNT = [  # those who still pay, those who have stopped and those who have died, at the start of each month
    (
        sum(1 for s, d in FATE if (s is None or s >= m) and (d is None or d >= m)),
        sum(1 for s, d in FATE if s is not None and s < m and (d is None or d >= m)),
        sum(1 for s, d in FATE if d is not None and d < m),
    )
    for m in range(T0 + 1)
]
assert COUNT[T0] == (513, 420, 67), COUNT[T0]


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand contracts")
    q = a * ap(t, t0 + 0.2)
    nob, mod, five, few, when, died, four, last = (
        T(w, -0.1)
        for w in (
            "Nobody can",
            "four percent",
            "first five",
            "and fewer",
            "When the",
            "sixty-seven have",
            "Four hundred",
            "Five hundred",
        )
    )
    mi = month_at(t, [(mod, 0), (five, 12), (few - 0.1, 60), (when, 130), (died + 0.3, T0)])
    k = int(mi)
    lit = [io(P(t, s, s + 0.6)) for s in (last, four, died)]
    for i in range(1000):
        x, y = 107 + i % 50 * 22, 246 + i // 50 * 22
        e = a * ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        s, d = FATE[i]
        if d is not None and mi > d:
            v = clamp((mi - d) / 8)
            col = mix(WHITE if s is None else PINK, BLUE, v)
            circ(
                c,
                x,
                y,
                lerp(7.5, 5, v) + 2.5 * lit[2] * (1 - lit[1]),
                col,
                e * lerp(1, 0.55, v) + 0.4 * e * lit[2] * (1 - lit[1]),
            )
        elif s is not None and mi > s:
            circ(c, x, y, 7.5 + 1.5 * lit[1] * (1 - lit[0]), mix(WHITE, PINK, clamp((mi - s) / 5)), e)
        else:
            circ(c, x, y, 7.5 + 1.5 * lit[0], WHITE, e)
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(AGE0 + k // 12), 1824, 146, "b", 72, WHITE, q, 1)
    fin = P(t, died, died + 0.4)
    pay, pu, dd = COUNT[k]
    for j, (n, l, v, col, tt) in enumerate(
        (
            ("Paid to the end" if fin > 0.5 else "Still paying", "the full pension", pay, WHITE, t0 + 0.4),
            ("Stopped paying", "a smaller pension", pu, PINK, mod),
            ("Died", "nothing is paid", dd, BLUE, T("only death", -0.1)),
        )
    ):
        f = a * ap(t, tt)
        y = 232 + j * 152
        card(c, 1254, y, 570, 134, col, f, 18, mix(PANEL, col, 0.22 * lit[j]))
        txt(c, n, 1288, y + 60, "s", 38, WHITE, f)
        txt(c, l, 1288, y + 102, "r", 28, SOFT, f)
        txt(c, f"{v:,}", 1792, y + 91, "b", 70, col, f, 1)
    g = a * ap(t, nob)
    w = pill(c, 1254, 700, "Cancelled: 0", RED, g, 26)
    txt(c, "the model has no cell for it", 1254 + w + 20, 735, "r", 26, SOFT, g)
    # how many stop, year by year
    X, kh, Z = (lambda i: 190 + i * 47), 34, 926
    f = a * ap(t, T("In the model"))
    line(c, 180, Z, 1236, Z, MUTED, f, 2)
    txt(c, "Stop paying each year, % of those who still pay", 180, 744, "s", 28, WHITE, f)
    for i, r in enumerate(S["bf"]):
        s = mod + 0.05 + i * 0.35 if i < 5 else few + (i - 5) * 0.05
        h = r * 100 * kh * out(P(t, s, s + 0.5))
        rect(c, X(i), Z - h, 38, h, PINK, a * (1 if i == k // 12 else 0.65), 4)
        if i in (0, 5, 10):
            txt(c, f"{r:.0%}", X(i) + 19, Z - r * 100 * kh - 10, "b", 27, WHITE, a * ap(t, s + 0.3), 0.5)
        if i % 5 == 0:
            txt(c, str(AGE0 + i), X(i) + 19, Z + 35, "r", 24, MUTED, f, 0.5)
    txt(c, "age", 166, Z + 35, "r", 24, MUTED, f, 1)
    g = a * ap(t, few)
    wrap(c, ("delib’s own assumption: no German", "insurer publishes such figures"), 1236, 788, "r", 24, MUTED, g, 1)
    g = a * ap(t, four)
    card(c, 1254, 776, 570, 186, PINK, g, 18, INK)
    txt(c, "On average, a pension of", 1288, 826, "r", 29, SOFT, g)
    txt(c, f"{eur(S['mean'])} a month", 1288, 880, "b", 46, TEAL, g)
    txt(c, f"instead of the {eur(INC)} of those who pay to the end", 1288, 926, "r", 23, SOFT, g)


def s_sure(c, t, a, t0):
    T = lambda w, d=0: at("sure", w, d)
    head(c, t, a, t0, "The results", "How much of it is certain?")
    one, tw8, make, ext, bon, fac, none = (
        T(w, -0.1)
        for w in ("one percent", "and twenty", "That makes", "The extra", "the final", "and the higher", "and none")
    )
    f = a * ap(t, t0 + 0.2)
    Y, k, x0, pw, bw = 820, 500 / INC, 150, 262, 214
    steps = (
        (0, RUN["sure"], TEAL, make, "Guaranteed", "1% interest,", "€28 for every €10,000"),
        (RUN["sure"], RUN["interest"], LIME, ext, "Extra interest", "2.6%, 2.4% and 2.2%", "instead of 1%"),
        (RUN["interest"], RUN["bonus"], mix(LIME, WHITE, 0.5), bon, "Final bonus", "4% of the account", "at 67"),
        (RUN["bonus"], INC, mix(TEAL, WHITE, 0.5), fac, "Higher factor", "€31.50", "instead of €28"),
    )
    line(c, 130, Y, 1230, Y, MUTED, f, 2)
    txt(c, "His pension, a month", 150, 262, "s", 32, TEAL, f)
    g = a * ap(t, T("Only what", -0.1)) * (1 - P(t, make, make + 0.3))
    txt(c, "Guaranteed when he signs:", 150, 372, "s", 32, WHITE, g)
    for j, (s, l) in enumerate(((one, "1% interest a year"), (tw8, "€28 for every €10,000"))):
        g = a * ap(t, s) * (1 - P(t, make, make + 0.5))
        y = 400 + j * 100 + 40 * io(P(t, make, make + 0.5))
        card(c, x0, y, 480, 84, TEAL, g, 16, INK)
        lock(c, x0 + 46, y + 47, 30, TEAL, g)
        txt(c, l, x0 + 86, y + 54, "s", 33, WHITE, g)
    for j, (v0, v1, col, s, l1, l2, l3) in enumerate(steps):
        x = x0 + j * pw
        g = a * ap(t, s)
        e = out(P(t, s, s + 0.8))
        rect(c, x, Y - lerp(v0, v1, e) * k, bw, (v1 - v0) * k * e, col, a, 8)
        if j:
            line(c, x - pw + bw, Y - v0 * k, x, Y - v0 * k, MUTED, g, 2, [5, 8])
        h = a * ap(t, s + 0.35)
        if j == 0:
            txt(c, eur(v1), x + bw / 2, Y - v1 * k + 72, "b", 58, INK, h, 0.5)
            lock(c, x + bw / 2, Y - v1 * k / 2 + 20, 58, INK, h)
        else:
            txt(c, f"+{eur(v1 - v0)}", x + bw / 2, Y - v1 * k - 20, "b", 44, col, h, 0.5)
        txt(c, l1, x + bw / 2, Y + 46, "s", 30, WHITE, g, 0.5)
        txt(c, l2, x + bw / 2, Y + 86, "r", 24, SOFT, g, 0.5)
        txt(c, l3, x + bw / 2, Y + 118, "r", 24, SOFT, g, 0.5)
    # the whole pension in one bar
    x, w = 1380, 200
    line(c, x - 20, Y, x + w + 244, Y, MUTED, f, 2)
    g = a * ap(t, t0 + 0.5)
    full = INC * k * out(P(t, t0 + 0.4, t0 + 1.2))
    rect(c, x, Y - full, w, full, TEAL, a * 0.16, 8)
    rect(c, x, Y - full, w, full, TEAL, a * 0.7, 8, 2.5)
    txt(c, eur(INC), x + w / 2, Y - INC * k - 20, "b", 52, TEAL, g, 0.5)
    txt(c, "if he pays to the end", x + w / 2, Y + 46, "s", 30, WHITE, g, 0.5)
    txt(c, "?", x + w / 2, Y - INC * k / 2 + 50, "b", 150, TEAL, g * (1 - P(t, make, make + 0.4)), 0.5)
    sure = RUN["sure"] * k * out(P(t, make + 0.3, make + 1.1))
    rect(c, x, Y - sure, w, sure, TEAL, a, 8)
    for v0, v1, col, s, *_ in steps[1:]:
        e = out(P(t, s + 0.3, s + 1.0))
        hatch(c, x, Y - v1 * k, w, (v1 - v0) * k, col, a * e)
        rect(c, x, Y - v1 * k, w, (v1 - v0) * k, col, a * e, 4, 2.5)
    share = RUN["sure"] / INC
    g = a * ap(t, make + 0.5)
    txt(c, f"{share:.0%}", x + w + 30, Y - RUN["sure"] * k / 2, "b", 64, TEAL, g)
    txt(c, "certain", x + w + 30, Y - RUN["sure"] * k / 2 + 40, "s", 30, WHITE, g)
    g = a * ap(t, none)
    mid = Y - (RUN["sure"] + INC) / 2 * k
    txt(c, f"{1 - share:.0%}", x + w + 30, mid + 6, "b", 64, WHITE, g)
    txt(c, "not promised", x + w + 30, mid + 44, "s", 30, WHITE, g)
    txt(c, "The first three steps are added runs, not part of delib.", 1824, 966, "r", 24, MUTED, a * ap(t, make), 1)


YR = {
    k: [sum(S[k][12 * i : 12 * i + 12]) for i in range(N // 12)]
    for k in ("prems", "zuzs", "incs", "exp", "comm", "net")
}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    n = len(YR["net"])
    X0, BW, Z, kk = 210, 1614 / n, 452, 172 / 8800
    X = lambda i: X0 + i * BW
    t1, t2, t3, t4 = T("money comes", -0.1), T("and only costs"), T("Then come", -0.1), T("for more", -0.1)
    nos, nod = T("no surrenders", -0.1), T("no death", -0.1)
    tot, o, intr = T("In total", 0.4), T("and two hundred", -0.1), T("Interest", -0.1)
    line(c, X0, Z, X(n), Z, MUTED, q, 2)
    for v in (8, 4, 0, -4, -8):
        y = Z - v * 1000 * kk
        line(c, X0, y, X(n), y, LINE, q * (v != 0), 1.2)
        txt(c, f"{'−' if v < 0 else ''}€{abs(v)},000" if v else "0", X0 - 14, y + 8, "r", 24, MUTED, q, 1)
    for i in range(n):
        x, w = X(i) + 2, BW - 4
        g = lambda s, d, j=i: out(P(t, s + j * d, s + j * d + 0.5))
        y = Z
        for v, col, e in ((YR["prems"][i], AMBER, g(t1, 0.05)), (YR["zuzs"][i], AMBER2, g(t1 + 0.2, 0.05))):
            v *= kk * e
            y -= v
            rect(c, x, y, w, max(0, v - 1), col, a, 3)
        y = Z
        late = g(t3 + 0.2, 0.06, i - RY) if i < RY + 12 else g(t4, 0.03, i - RY - 12)
        for v, col, e in (
            (YR["incs"][i], TEAL, late),
            (YR["exp"][i] + YR["comm"][i], RED, g(t2, 0.03) if i < RY else late),
        ):
            v *= kk * e
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - (1 if v > 3 else 0)), col, a, 2 if v > 4 else 0)
            y += v
    nt = [(X(i) + BW / 2, Z - YR["net"][i] * kk) for i in range(n)]
    p = (P(t, t2 + 0.3, t2 + 1.8) * (RY - 1) + P(t, t3 + 0.2, t3 + 1.0) * 12 + P(t, t4, t4 + 1.6) * (n - RY - 12)) / (
        n - 1
    )
    poly(c, nt, INK, a * 0.7, 9, p)
    poly(c, nt, WHITE, a, 4.5, p)
    x = X0
    for l, col, s in (
        ("Premiums", AMBER, t1),
        ("Top-ups", AMBER2, t1 + 0.3),
        ("Costs", RED, t2),
        ("Net", WHITE, t2 + 0.4),
        ("Pensions", TEAL, t3 + 0.2),
    ):
        e = a * ap(t, s)
        rect(c, x, 225, 24, 24, col, e, 5) if l != "Net" else line(c, x, 237, x + 26, 237, col, e, 6)
        txt(c, l, x + 38, 247, "s", 29, WHITE, e)
        x += tw(l, "s", 29) + 84
    for g in (45, 55, 67, 80, 90, 100, 110, 121):
        txt(c, str(g), X(g - AGE0) + BW / 2, 660, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 14, 660, "r", 24, MUTED, q, 1)
    for l, s, y in (("No surrenders", nos, 492), ("No death benefits", nod, 554)):
        g = a * ap(t, s)
        w = tw(l, "s", 25) + 70
        rect(c, 262, y, w, 50, INK, g, 25)
        rect(c, 262, y, w, 50, RED, g, 25, 2.5)
        cross(c, 290, y + 25, 9, RED, g, 4)
        txt(c, l, 310, y + 34, "s", 25, WHITE, g)
    # the whole contract in two bars
    f = a * ap(t, tot - 0.3)
    M = D["total"]
    gin, gout = M["gin"], M["out"]
    x0, k = 460, 1364 / gout
    y1, y2, h = 706, 792, 64
    for l, v, y, s in (("In", gin, y1, tot), ("Out", gout, y2, o)):
        g = a * ap(t, s)
        txt(c, l, 96, y + 45, "s", 34, WHITE, f)
        txt(c, eur(v), x0 - 24, y + 46, "b", 37, WHITE, g, 1)
    x1, x2 = x0 + gin * k, x0 + gout * k
    for s, parts, y in (
        (tot, ((M["prems"], AMBER, "premiums"), (M["zuzs"], AMBER2, "top-ups")), y1),
        (o, ((M["incs"], TEAL, "pensions"), (M["exp"] + M["comm"], RED, "costs")), y2),
    ):
        e, x = out(P(t, s, s + 0.8)), x0
        for v, col, l in parts:
            rect(c, x, y, max(0, v * k * e - 2), h, col, a, 5)
            if v > 2e4:
                txt(c, f"{eur(v)} {l}", x + 16, y + 42, "s", 27, INK, a * ap(t, s + 0.5))
            x += v * k * e
    g = a * ap(t, intr)
    hatch(c, x1 + 3, y1, x2 - x1 - 3, h, LIME, g)
    rect(c, x1 + 3, y1, x2 - x1 - 3, h, LIME, g, 5, 2.5)
    txt(c, f"{eur(gout - gin)} from interest", (x1 + x2) / 2, y1 + 43, "b", 31, LIME, g, 0.5)
    g = a * ap(t, intr + 0.5)
    s_ = f"At the rates of 2.6% to 2.2% it does, and {eur(D['left'])} is left for the insurer, in the money of the first day."
    txt(c, s_, 96, 912, "s", 28, LIME, g)
    txt(c, "Projection[1]: expected amounts for one contract sold, by year", 96, 964, "r", 25, MUTED, q)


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
            ("Basis_DE_S", "the model", "the model"),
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
    txt(c, "delib/products/basisrente", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "factor"), ("The model", "model", "ledgers"), ("The results", "thousand", "cash")],
)
