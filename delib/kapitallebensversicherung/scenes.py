"""Endowment explainer, Germany: the product, and the KLV_DE_S model of delib."""

import math
import random

import skia

from videokit import *

film = Film(
    __file__, hold=dict(product=0.6, surplus=0.4, rate=0.6, leave=0.5, tax=0.6, credit=0.8, cash=0.5, whatif=1.0)
)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber what he pays in, teal the savings and what is guaranteed, lime the surplus,
# pink leaving early, blue a death, red costs and the deduction, purple tax.
D = film.data
S, Y, N, PREM, COST = D["sum"], D["years"], D["n"], D["prem"], D["cost"]
RES, LAW, LEAVE, CF, Q, STOP, RATES = D["res"], D["law"], D["leave"], D["cf"], D["year"], D["stop"], D["rates"]
EXTRA = [a + b for a, b in zip(D["second"], D["bonus"])]  # the surplus on top of the guarantee, after each year
BACK = [0] + [100 * LEAVE[k] / (PREM * k) for k in range(1, Y)]  # what leaving pays, in % of the premiums paid
# The highest guaranteed rate for new policies, and the years in which it applied: the actuaries' association, DAV
RULE = (
    (1994.5, 2000.5, 4.0, "1994–2000"),
    (2000.5, 2004, 3.25, "2000–03"),
    (2004, 2007, 2.75, "2004–06"),
    (2007, 2012, 2.25, "2007–11"),
    (2012, 2015, 1.75, "2012–14"),
    (2015, 2017, 1.25, "2015–16"),
    (2017, 2022, 0.9, "2017–21"),
    (2022, 2025, 0.25, "2022–24"),
    (2025, 2027, 1.0, "since 2025"),
)
DECL = 2.7


# ---------- helpers ----------
def eur(v, d=0):
    return f"{'−' if round(v, d) < 0 else ''}€{abs(v):,.{d}f}"


def key(c, x, y, l, col, a, z=26):
    """a legend entry; returns where the next one can start"""
    rect(c, x, y - 20, 22, 22, col, a, 5)
    txt(c, l, x + 33, y, "s", z, WHITE, a)
    return x + 33 + tw(l, "s", z) + 40


def dashbox(c, x, y, w, h, col, a, r=6, sw=2.5, dash=(8, 7)):
    if a > 0.004 and w > 0 and h > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, list(dash)))


def val(L, k):
    """a yearly list, read between two anniversaries"""
    i = min(int(k), len(L) - 2)
    return lerp(L[i], L[i + 1], k - i)


def example(c, t, a, t0):
    txt(c, "Example policy: male, 37", 1824, 96, "r", 28, SOFT, a * ap(t, t0 + 0.4), 1)


def emblem(c, x, b, w, k, a, grow, more, pay):
    """The endowment in one picture, for the title and the thumbnail. Year by year: the savings, the surplus on top of
    them, the guaranteed amount above them from the first day, and the premiums below. k is pixels per euro. grow, more
    and pay go from 0 to 1, and more can also bob up and down, because the surplus is not guaranteed."""
    q = w / Y
    bw = q * 0.74
    for j in range(Y):
        e = out(clamp(grow * (Y + 4) / 4 - j / 4)) if grow < 1 else 1
        h, u = max(RES[j + 1], 0) * k * e, EXTRA[j + 1] * k * more
        rect(c, x + j * q, b - h, bw, h, TEAL, a, min(4, h / 2))
        rect(c, x + j * q, b - h - u - 2, bw, u, LIME, a, min(4, u / 2))
        e = out(clamp(pay * (Y + 4) / 4 - j / 4)) if pay < 1 else 1
        rect(c, x + j * q, b + q * 0.5, bw, q * 1.5 * e, AMBER, a, 4)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "Germany", 104, 330 + 20 * (1 - v), "s", 50, AMBER, a * v)
    v = ap(t, 0.5, 0.8)
    txt(c, "Endowment", 94, 482 + 30 * (1 - v), "b", 150, WHITE, a * v)
    v = ap(t, 0.8, 0.8)
    txt(c, "kapitalbildende Lebensversicherung", 104, 560 + 20 * (1 - v), "r", 46, SOFT, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 680 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "delib · KLV_DE_S", 104, 756 + 20 * (1 - v), "m", 32, MUTED, a * v)
    x, b, w, k = 1100, 780, 724, 350 / S
    gu, su, no = T("an amount"), T("and a share"), T("which isn")
    q = a * ap(t, 0.4, 0.8)
    line(c, x, b, x + w - 8, b, MUTED, q, 2)
    bob = 1 + 0.55 * math.sin((t - no) * 5.2) * P(t, no, no + 0.2) * (1 - P(t, no + 1.0, no + 2.2)) if t > no else 1
    emblem(c, x, b, w, k, a, P(t, gu, gu + 1.5), io(P(t, su, su + 0.9)) * bob, P(t, 0.6, 2.2))
    e = io(P(t, gu, gu + 1.3))
    rect(c, x, b - 350, (w - 8) * e, 350, TEAL, a * 0.12)
    if e > 0:
        line(c, x, b - 350, x + (w - 8) * e, b - 350, TEAL, a, 7)
    f = a * ap(t, gu + 0.3)
    txt(c, "guaranteed", x, b - 374, "b", 40, TEAL, f)
    txt(c, "surplus", x + w - 92, b - 476, "b", 40, LIME, a * ap(t, su + 0.3), 1)


# the same chart in two scenes: ages 37 to 62 across, and euros up
AX = lambda g: 200 + (g - 37) * 56
VY = lambda v: 890 - v * 560 / 66000


def axes(c, a, t, t0):
    q = a * ap(t, t0 + 0.2)
    for v in (0, 25000, 50000):
        line(c, AX(37), VY(v), AX(62), VY(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, eur(v), 186, VY(v) + 8, "r", 23, MUTED, q, 1)
    for g in (37, 42, 47, 52, 57, 62):
        txt(c, str(g), AX(g), 930, "r", 25, MUTED, q, 0.5)
    txt(c, "age", AX(37) - 30, 930, "r", 23, MUTED, q, 1)


def paid(c, j, e, a):
    """the premiums paid by year j, one column a year"""
    h = PREM * (j + 1) * 560 / 66000 * e
    rect(c, AX(37 + j) + 5, 890 - h, 46, h, AMBER, a, 4)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "€50,000, either way")
    example(c, t, a, t0)
    axes(c, a, t, t0)
    gu, die, live, pay, all_, back, cov, more = (
        T("with fifty"),
        T("If he dies"),
        T("If not"),
        T("He pays"),
        T("In all"),
        T("So the guarantee"),
        T("and covers"),
        T("Anything more"),
    )
    # who he is, and for how long
    f, term = a * (1 - P(t, pay - 0.3, pay)), T("for twenty")
    z = ap(t, T("thirty-seven"), 0.4)
    circ(c, AX(37), 890, 10 * z, WHITE, f * z)
    txt(c, "he buys at 37", AX(37) + 18, 860, "s", 30, WHITE, f * z)
    e = io(P(t, term, term + 1.1))
    line(c, AX(37), 890, lerp(AX(37), AX(62), e), 890, WHITE, f * P(e, 0, 0.02), 5)
    txt(c, "25 years", AX(49.5), 860, "b", 38, WHITE, f * ap(t, term + 0.6), 0.5)
    # the guarantee
    e, f = io(P(t, gu, gu + 1.4)), a * ap(t, gu)
    top = VY(S)
    glow = math.sin(math.pi * P(t, cov, cov + 1.3))
    rect(c, AX(37), top, (AX(62) - AX(37)) * e, 890 - top, TEAL, f * (0.13 + 0.12 * glow))
    line(c, AX(37), top, lerp(AX(37), AX(62), e), top, TEAL, f, 7)
    txt(c, "Guaranteed: €50,000", AX(37) + 4, top - 24, "b", 44, TEAL, f)
    # the premiums: the first, and then all of them
    k = month_at(t, [(pay, 0), (pay + 0.5, 1), (all_ - 0.1, 1), (back - 0.1, Y)])
    for j in range(Y):
        paid(c, j, out(clamp(k - j)), a * 0.95)
    f = a * ap(t, pay + 0.2) * (1 - P(t, all_ - 0.1, all_ + 0.2))
    txt(c, "€2,004 a year", AX(38) + 18, 876, "b", 40, AMBER, f)
    # and the surplus above it
    e = P(t, more, more + 1.5) * Y
    if e > 0:
        ks = [j for j in range(Y + 1) if j < e] + [e]
        up = [(AX(37 + j), VY(S + val(EXTRA, j))) for j in ks]
        area(c, up, [(x, top - 3) for x, _ in up], LIME, a * 0.8)
        poly(c, up, LIME, a, 5)
    # a death on the way
    for g, s, al in ((45, die + 0.1, 0), (54, T("his family"), 1)):
        z = ap(t, s, 0.4)
        line(c, AX(g), top, AX(g), 890, BLUE, a * z * lerp(1, 0.45, P(t, pay, pay + 0.5)), 3, [8, 8])
        circ(c, AX(g), top, 15 * z * (1 + 0.5 * glow), BLUE, a * z)
        x = AX(g) + (20 if al == 0 else -20)
        txt(c, f"If he dies at {g}", x, top + 46, "r", 27, SOFT, a * z, al)
        txt(c, "€50,000", x, top + 84, "b", 34, BLUE, a * ap(t, max(s, T("his family"))), al)
    txt(
        c,
        "for his family",
        AX(45) + 20 + tw("€50,000 ", "b", 34),
        top + 84,
        "r",
        27,
        SOFT,
        a * ap(t, T("his family", 0.2)),
    )
    # alive at 62
    z = ap(t, live, 0.5)
    circ(c, AX(62), top, 19 * z, TEAL, a * z)
    txt(c, "at 62, he gets", AX(62) + 34, top - 30, "r", 27, SOFT, a * z)
    txt(c, "€50,000", AX(62) + 34, top + 14, "b", 46, TEAL, a * z)
    f = a * P(k, Y - 3, Y)
    txt(c, "He has paid", AX(62) + 34, top + 76, "r", 27, SOFT, f)
    txt(c, eur(PREM * Y), AX(62) + 34, top + 120, "b", 46, AMBER, f)
    f = a * ap(t, back + 0.4)
    txt(c, "his money back", AX(62) + 34, top + 170, "s", 25, WHITE, f)
    txt(c, "+ surplus", AX(62) - 120, VY(S + EXTRA[Y]) + 14, "b", 44, LIME, a * ap(t, T("from the surplus", -0.2)), 1)


def s_surplus(c, t, a, t0):
    T = lambda w, d=0: at("surplus", w, d)
    head(c, t, a, t0, "How it works", "The declared rate is the total")
    inv, pro, earn, decl, tot, one, rest, sec, intr = (
        T("The insurer invests"),
        T("It has promised"),
        T("but it usually"),
        T("it declares"),
        T("That's the total"),
        T("The first one"),
        T("The rest"),
        T("It goes into"),
        T("and earns interest"),
    )
    B, K = 850, 140
    # the savings
    q = a * ap(t, t0 + 0.3)
    txt(c, "His savings", 250, 268, "b", 40, WHITE, q, 0.5)
    tank(c, 110, 300, 280, 550, 330, t, q)
    txt(c, "€10,000", 250, 690, "b", 50, INK, q, 0.5)
    txt(c, "for example", 250, 730, "r", 26, INK, q, 0.5)
    f = a * ap(t, inv)
    pipe(c, [(394, 700), (640, 700)], t, TEAL, f, 4, 0.5, 8)
    txt(c, "invested", 516, 668, "s", 30, SOFT, f, 0.5)
    # the rates: what is promised, what is earned, what is declared
    x, w = 690, 190
    line(c, x - 40, B, 1290, B, MUTED, a * ap(t, pro - 0.2), 2)
    f = a * ap(t, earn)
    wob = 3.3 + 0.14 * math.sin((t - earn) * 1.9) + 0.06 * math.sin((t - earn) * 4.3)
    hw = wob * K * io(P(t, earn, earn + 0.8))
    dashbox(c, x, B - hw, w, hw, WHITE, f * 0.8 * (1 - 0.55 * P(t, decl, decl + 0.5)), 8)
    txt(c, "what the insurer earns", x + w / 2, B - 3.5 * K - 20, "r", 27, SOFT, f, 0.5)
    hg = K * io(P(t, pro, pro + 0.6))
    rect(c, x, B - hg, w, hg, TEAL, a, 6)
    txt(c, "1.0%", x + w / 2, B - K / 2 + 16, "b", 46, INK, a * P(hg, K * 0.8, K), 0.5)
    e = io(P(t, decl + 0.3, decl + 1.1))
    line(c, x - 40, B - DECL * K, lerp(x - 40, 1290, e), B - DECL * K, WHITE, a * P(e, 0, 0.1), 4)
    f = a * ap(t, T("here, two", -0.1))
    txt(c, "declared", 1290, B - DECL * K - 82, "s", 30, SOFT, f, 1)
    txt(c, "2.7%", 1290, B - DECL * K - 20, "b", 70, WHITE, f, 1)
    z = a * ap(t, tot) * (1 - P(t, one - 0.3, one))
    txt(c, "1% + 2.7%", 930, B - 1.25 * K, "b", 42, SOFT, z)
    line(
        c,
        922,
        B - 1.25 * K - 14,
        lerp(922, 930 + tw("1% + 2.7%", "b", 42) + 8, P(t, T("not an extra"), T("not an extra", 0.5))),
        B - 1.25 * K - 14,
        RED,
        z,
        6,
    )
    txt(c, "1% guaranteed", 916, B - K / 2 + 2, "b", 34, TEAL, a * ap(t, one))
    txt(c, "€100 a year", 916, B - K / 2 + 40, "r", 27, SOFT, a * ap(t, one + 0.2))
    hs = (DECL - 1) * K * io(P(t, rest, rest + 0.6))
    rect(c, x, B - K - hs, w, hs - 2, LIME, a, 6)
    txt(c, "1.7%", x + w / 2, B - K - (DECL - 1) * K / 2 + 16, "b", 46, INK, a * P(hs, 180, 230), 0.5)
    txt(c, "1.7% surplus", 916, B - 1.85 * K + 2, "b", 34, LIME, a * ap(t, rest))
    txt(c, "€170 a year", 916, B - 1.85 * K + 40, "r", 27, SOFT, a * ap(t, rest + 0.2))
    # the second account
    f = a * ap(t, sec)
    pipe(c, [(1160, B - 1.85 * K), (1520, B - 1.85 * K)], t, LIME, f, 4, 0.5, 8)
    txt(c, "Second account", 1674, 268, "b", 40, WHITE, a * lerp(0.35, 1, ap(t, sec)), 0.5)
    tank(
        c, 1534, 300, 280, 550, 40 + 190 * P(t, sec + 0.4, EN["surplus"] + 0.8), t, a * lerp(0.35, 1, ap(t, sec)), LIME
    )
    txt(c, "earns 2.7%, too", 1674, 560, "s", 30, LIME, a * ap(t, intr), 0.5)
    f = a * ap(t, intr + 0.5)
    txt(
        c,
        "The surplus can also buy more cover, or lower the premium. And at the end, there is a terminal bonus.",
        1824,
        926,
        "r",
        24,
        MUTED,
        f,
        1,
    )
    txt(
        c,
        "By law, at least 90% of the investment income goes to the policyholders, the guaranteed interest included.",
        1824,
        962,
        "r",
        24,
        MUTED,
        f,
        1,
    )


def s_rate(c, t, a, t0):
    T = lambda w, d=0: at("rate", w, d)
    head(c, t, a, t0, "How it works", "The guaranteed rate depends on the year of purchase")
    X, VR = lambda y: 190 + (y - 1994.5) * 50, lambda v: 880 - v * 133
    q = a * ap(t, t0 + 0.2)
    for v in range(5):
        line(c, X(1994.5), VR(v), X(2027), VR(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, f"{v}%", 176, VR(v) + 8, "r", 24, MUTED, q, 1)
    today, late, side, decl, this, old, keeps = (
        T("Today, the most"),
        T("In the late"),
        T("So an insurer"),
        T("If it declares"),
        T("this one gets"),
        T("One from the"),
        T("but it keeps"),
    )
    n = len(RULE)
    for i, (y0, y1, r, l) in enumerate(RULE):
        s = t0 + 0.5 if i == n - 1 else late if i == 0 else late + 1.0 + i * 0.28
        e = io(P(t, s, s + 0.7))
        x, w = X(y0) + 4, X(y1) - X(y0) - 8
        back = P(t, old, old + 0.4) * (0 < i)  # the others step back for the one from the nineties
        dim, ink = 1 - 0.55 * back, mix(INK, WHITE, 0.85 * back)
        h = (880 - VR(r)) * e
        rect(c, x, 880 - h, w, h, TEAL, a * dim, 5)
        big = i in (0, n - 1)
        z = 40 if big else 24 if r < 0.5 else 27 if w < 100 else 31
        txt(c, f"{r:g}%", x + w / 2, VR(r) + z * 1.05 + (3 if r > 0.5 else 0), "b", z, ink, a * P(e, 0.7, 1), 0.5)
        txt(c, l, x + w / 2, 914, "s" if big else "r", 23, WHITE if big else SOFT, a * ap(t, s), 0.5)
        # the surplus that fills the gap up to the declared rate
        s = this if i == n - 1 else this + 1.1 + (n - 2 - i) * 0.13
        u = max(0, VR(r) - VR(DECL)) * io(P(t, s, s + 0.7))
        rect(c, x, VR(r) - u, w, u - 2, LIME, a * dim, 5)
        if u > 0:
            f = a * P(t, s + 0.4, s + 0.8)
            gap = DECL - r
            if (VR(r) - VR(DECL)) > 40:
                txt(
                    c,
                    f"+{gap:.2f}".rstrip("0").rstrip("."),
                    x + w / 2,
                    (VR(r) + VR(DECL)) / 2 + 12,
                    "b",
                    38 if i == n - 1 else 30,
                    ink,
                    f,
                    0.5,
                )
    f = a * ap(t, t0 + 0.9)
    txt(c, "this policy", 1822, VR(3.2), "b", 32, WHITE, f, 1)
    arrow(c, X(2026), VR(3.1), X(2026), lerp(VR(1) - 16, VR(DECL) - 16, P(t, this - 0.2, this + 0.3)), WHITE, f, 4)
    # the declared rate
    e = io(P(t, decl, decl + 1.0))
    if e > 0:
        line(c, X(1994.5), VR(DECL), lerp(X(1994.5), X(2027), e), VR(DECL), WHITE, a, 4)
    txt(c, "declared: 2.7%", X(2007.3), VR(DECL) - 20, "b", 36, WHITE, a * ap(t, decl + 0.5))
    f = a * ap(t, old + 0.5)
    txt(c, "+0", X(1997.5), VR(DECL) + 92, "b", 54, INK, f, 0.5)
    f = a * ap(t, keeps)
    txt(c, "keeps its 4%", X(1997.5), VR(4) - 22, "b", 34, TEAL, f, 0.5)
    txt(
        c,
        "The highest rate that the rules allowed for new policies (Höchstrechnungszins). Source: DAV",
        190,
        960,
        "r",
        23,
        MUTED,
        a * ap(t, today),
    )
    txt(
        c,
        "16.7 million classic endowments in force at the end of 2023 (GDV)",
        1814,
        290,
        "s",
        27,
        SOFT,
        a * ap(t, side + 0.8),
        1,
    )


def s_costs(c, t, a, t0):
    T = lambda w, d=0: at("costs", w, d)
    head(c, t, a, t0, "Selling costs first", "The savings start below zero")
    num, first, below, fill, early, law, spread = (
        T("one thousand"),
        T("and it comes"),
        T("So they start"),
        T("and the first"),
        T("But if he"),
        T("the law takes"),
        T("as if these"),
    )
    X, B, K, w = lambda i: 230 + i * 172, 790, 0.0485, 106
    V = lambda v: B - v * K
    q = a * ap(t, t0 + 0.2)
    for v in (0, 2500, 5000, 7500, 10000):
        line(c, 210, V(v), 1200, V(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, eur(v), 194, V(v) + 8, "r", 23, MUTED, q, 1)
    for i in range(6):
        txt(c, f"year {i}" if i else "start", X(i) + w / 2, 926, "r", 26, MUTED, q, 0.5)
    txt(c, "his savings at the end of each year", 1200, 964, "r", 23, MUTED, q, 1)
    u = key(c, 210, 250, "his savings", TEAL, q, 25)
    key(c, u, 250, "what the law adds if he leaves early", WHITE, a * ap(t, spread), 25)
    # the hole, and the premium that fills it
    e = io(P(t, first, first + 0.7))
    rect(c, X(0), B, w, COST * K * e, RED, a, 5)
    txt(c, eur(-COST), X(0) + w / 2, V(-COST) + 38, "b", 34, RED, a * ap(t, below), 0.5)
    e = io(P(t, fill, fill + 1.2))
    f = a * ap(t, fill)
    line(c, X(0) + w + 4, V(-COST), X(0) + w + 64, V(-COST), RED, f, 3)
    rect(c, X(0) + w + 15, V(-COST) - Q["prem"] * K * e, 38, Q["prem"] * K * e, AMBER, a, 4)
    line(c, X(0) + w + 34, V(620) - 8, X(0) + w + 34, V(3150), AMBER, f, 2.5)
    txt(c, "the first premium,", X(0) + 6, V(4150), "s", 27, AMBER, f)
    txt(c, "less expenses", X(0) + 6, V(4150) + 34, "s", 27, AMBER, f)
    for i in range(1, 6):
        s = fill + 0.9 + i * 0.22
        e = io(P(t, s, s + 0.7))
        h = RES[i] * K * e
        rect(c, X(i), B - h, w, h, TEAL, a, 5)
        txt(
            c,
            eur(RES[i]),
            X(i) + w / 2,
            V(RES[i]) + (34 if i > 1 else 64),
            "b",
            26,
            INK if i > 1 else TEAL,
            a * P(e, 0.7, 1),
            0.5,
        )
        s = spread + 0.5 + i * 0.16
        e = io(P(t, s, s + 0.6))
        u = (LAW[i] - RES[i]) * K * e
        rect(c, X(i), V(RES[i]) - u, w, u - 2, WHITE, a, 4)
        txt(c, eur(LAW[i]), X(i) + w / 2, V(LAW[i]) - 14, "b", 27, WHITE, a * P(e, 0.7, 1), 0.5)
    # the same costs, twice
    f = a * ap(t, t0 + 0.5)
    card(c, 1270, 232, 554, 306, RED, f, 20)
    txt(c, "Selling costs", 1306, 288, "s", 32, WHITE, f)
    txt(
        c,
        "above all commission",
        1306 + tw("Selling costs ", "s", 32) + 6,
        288,
        "r",
        27,
        SOFT,
        a * ap(t, T("above all")),
    )
    f = a * ap(t, num)
    txt(c, eur(COST), 1306, 372, "b", 76, RED, f)
    wrap(
        c,
        ["2.5% of all the premiums he’ll pay,", "the most that may be taken up front", "(Zillmerung)"],
        1306,
        426,
        "r",
        27,
        SOFT,
        a * ap(t, num + 0.8),
    )
    f = a * ap(t, early)
    card(c, 1270, 570, 554, 372, WHITE, f, 20)
    txt(c, "If he leaves early", 1306, 626, "s", 32, WHITE, f)
    txt(c, "the law counts as if he had paid", 1306, 666, "r", 27, SOFT, a * ap(t, law))
    f = a * ap(t, spread)
    txt(c, eur(COST / 5), 1306, 738, "b", 62, WHITE, f)
    txt(c, "a year, for five years", 1306 + tw(eur(COST / 5), "b", 62) + 18, 738, "r", 27, SOFT, f)
    for i in range(5):
        z = ap(t, spread + 0.3 + i * 0.16, 0.4)
        rect(c, 1306 + i * 97, 774, 84, 52, RED, a * z, 7)
        txt(c, f"year {i + 1}", 1306 + i * 97 + 42, 858, "r", 23, SOFT, a * z, 0.5)
    txt(c, "§ 169 of the Insurance Contract Act (VVG)", 1306, 910, "r", 23, MUTED, f)


def s_leave(c, t, a, t0):
    T = lambda w, d=0: at("leave", w, d)
    head(c, t, a, t0, "Leaving early", "What he’d get back, for every €100 paid in")
    example(c, t, a, t0)
    ded, one, ten, more = T("There's also"), T("After one year"), T("After ten"), T("Only after")
    X, B, K, w = lambda k: 240 + (k - 1) * 66, 830, 3.85, 50
    q = a * ap(t, t0 + 0.2)
    line(c, 226, B, 1824, B, MUTED, q, 2)
    last = month_at(
        t,
        [
            (one - 0.2, 0),
            (one + 0.5, 1),
            (ten - 0.9, 1),
            (ten + 0.6, 10),
            (more - 0.1, 10),
            (T("thirteen", 0.3), 13),
            (EN["leave"] + 0.3, Y - 1),
        ],
    )
    for k in range(1, Y):
        e = out(clamp(last - k + 1))
        dashbox(c, X(k), B - 100 * K, w, 100 * K, AMBER, q * 0.35, 6, 2, (6, 7))
        hot = k in (1, 10, 13)
        h = BACK[k] * K * e
        rect(c, X(k), B - h, w, h, PINK, a * (1 if BACK[k] > 100 or hot else 0.62), 6)
        if k < 10 or k in (10, 12, 13, 15, 20, 24):
            txt(c, str(k), X(k) + w / 2, B + 34, "r", 23, WHITE if hot and e > 0 else MUTED, q, 0.5)
        if k in (1, 5, 10, 13, 20, 24):
            txt(c, f"{BACK[k]:.0f}", X(k) + w / 2, B - h + 34, "b", 28, INK, a * P(e, 0.6, 1), 0.5)
    txt(c, "after year", 212, B + 34, "r", 23, MUTED, q, 1)
    line(c, 226, B - 100 * K, 1824, B - 100 * K, AMBER, q, 4)
    txt(
        c,
        "what he has paid in",
        1824,
        B - 100 * K - 74,
        "b",
        32,
        AMBER,
        a * ap(t, t0 + 0.5) * (1 - P(t, more - 0.3, more)),
        1,
    )
    # three moments
    for k, s, x in ((1, one, 240), (10, ten, 690), (13, more, 1022)):
        z = a * ap(t, s)
        g, p_ = T("seven hundred") if k == 1 else s + 0.4, PREM * k
        txt(c, f"After {k} year{'s' if k > 1 else ''}", x, 262, "s", 30, WHITE, z)
        f = a * ap(t, g)
        txt(c, eur(LEAVE[k]), x, 328, "b", 56, PINK, f)
        txt(c, f"for {eur(p_)} paid in", x, 370, "r", 27, SOFT, f)
        cx = X(k) + w / 2
        line(c, cx, 392, cx, B - BACK[k] * K - 10, WHITE, z * 0.75, 2.5, [7, 8])
    # the deduction
    f = a * ap(t, ded)
    txt(c, "deduction", 212, 924, "s", 24, RED, f, 1)
    for k0, k1, r in ((1, 5, 10), (6, 10, 7.5), (11, 15, 5), (16, 24, 2.5)):
        z = ap(t, ded + 0.2 + k0 * 0.05)
        x0, x1 = X(k0), X(k1) + w
        rect(c, x0, 894, x1 - x0, 44, RED, a * z * (0.25 + 0.075 * r), 7)
        txt(c, f"−{r:g}%", (x0 + x1) / 2, 926, "b", 27, WHITE if r < 7 else INK, a * z, 0.5)
    txt(
        c,
        "The surrender value on each anniversary, at the declared 2.7%. The deduction is an example: each insurer sets its own.",
        1824,
        974,
        "r",
        23,
        MUTED,
        a * ap(t, ded + 1),
        1,
    )


def s_tax(c, t, a, t0):
    T = lambda w, d=0: at("tax", w, d)
    head(c, t, a, t0, "Staying to the end", "Only half of the gain is taxed")
    example(c, t, a, t0)
    half, run, age, why = T("Only half"), T("once the policy"), T("and he is"), T("That's why")
    X = lambda g: 160 + (g - 37) * 60
    # the two conditions
    q = a * ap(t, t0 + 0.2)
    y = 372
    line(c, X(37), y, X(62), y, LINE, q, 14)
    e = month_at(t, [(t0 + 0.2, 37), (run, 37), (run + 1.2, 49), (age - 0.1, 49), (age + 0.9, 62)])
    line(c, X(37), y, X(e), y, TEAL, q, 14)
    circ(c, X(37), y, 15, TEAL, q)
    txt(c, "He buys at 37", X(37) - 14, y - 44, "s", 30, WHITE, q)
    for g, l, l2, s in (
        (49, "12 years", "the policy has run long enough", run + 1.0),
        (62, "62 years old", "old enough, too", age + 0.7),
    ):
        z = ap(t, s, 0.5)
        circ(c, X(g), y, 34, LINE, q)
        circ(c, X(g), y, 34 * z, TEAL, a * z)
        check(c, X(g), y + 1, 15, INK, a, P(t, s + 0.15, s + 0.5), 6)
        al = 0.5 if g == 49 else 1
        x = X(g) + (34 if g == 62 else 0)
        txt(c, l, x, y - 62, "b", 36, WHITE, q * lerp(0.45, 1, z), al)
        txt(c, l2, x, y + 76, "r", 27, SOFT, a * z, al)
    f = a * ap(t, why)
    z = P(t, why, why + 1.1)
    circ(c, X(62), y, 40 + 34 * z, WHITE, f * (1 - z), 4)
    txt(c, "The policy ends on that day.", X(62) + 34, y + 112, "s", 27, WHITE, f, 1)
    # what he gets, and what is taxed of it
    k = 1500 / D["end"]
    x0, yb, h = X(37), 560, 96
    own, gain = PREM * Y, D["end"] - PREM * Y
    f = a * ap(t, half - 0.9)
    e = io(P(t, half - 0.9, half - 0.1))
    rect(c, x0, yb, own * k * e, h, AMBER, f, 8)
    txt(c, "his own premiums", x0 + 26, yb + 60, "s", 32, INK, f * P(e, 0.7, 1))
    txt(c, eur(own), x0 + own * k - 24, yb + 64, "b", 46, INK, f * P(e, 0.9, 1), 1)
    e = io(P(t, half - 0.2, half + 0.4))
    x1, xr = x0 + own * k + 4, x0 + D["end"] * k
    rect(c, x1, yb, (xr - x1) * e, h, LIME, a * P(e, 0, 0.1), 8)
    txt(c, "gain", x1 + 22, yb + 60, "s", 32, INK, a * P(e, 0.9, 1))
    txt(c, eur(gain), xr - 20, yb + 64, "b", 46, INK, a * P(e, 0.9, 1), 1)
    wrap(
        c,
        ["He gets €65,228 at 62,", "if 2.7% is declared every year."],
        x0,
        yb + h + 64,
        "r",
        28,
        SOFT,
        a * ap(t, half),
    )
    g = io(P(t, half + 0.4, half + 1.0))
    x2, y2, h2 = 860, 740, 136
    for u, v in ((x1, x2), (xr, xr)):
        line(c, u, yb + h + 6, lerp(u, v, g), lerp(yb + h + 6, y2 - 6, g), LIME, a * g * 0.7, 2.5, [7, 8])
    w = (xr - x2) / 2
    rect(c, x2, y2, w * 2, h2, LIME, a * g, 10)
    z = io(P(t, T("is taxed", -0.1), T("is taxed", 0.6)))
    rect(c, x2 + w, y2, w, h2, PURPLE, a * z, 10)
    for u, l, v in ((x2, "tax-free", gain / 2), (x2 + w, "taxed at his own rate", gain / 2)):
        f = a * P(z, 0.5, 1)
        txt(c, eur(v), u + w / 2, y2 + 68, "b", 52, INK, f, 0.5)
        txt(c, l, u + w / 2, y2 + 108, "s", 28, INK, f, 0.5)
    txt(
        c,
        "For policies bought since 2012. The death benefit must also be at least half of all the premiums, as it is here.",
        x0,
        944,
        "r",
        24,
        MUTED,
        a * ap(t, age + 0.6),
    )


def s_stop(c, t, a, t0):
    T = lambda w, d=0: at("stop", w, d)
    head(c, t, a, t0, "If he can’t go on paying", "Keep the policy, without premiums")
    example(c, t, a, t0)
    axes(c, a, t, t0)
    stop, buys, none, ten, num, end_, still = (
        T("He can stop"),
        T("Its value buys"),
        T("with no more"),
        T("After ten"),
        T("twenty-one"),
        T("at sixty-two"),
        T("And it still"),
    )
    n, new = STOP["after"], STOP["sum"]
    e = io(P(t, t0 + 0.3, stop))
    top, low = VY(S), VY(new)
    d = io(P(t, buys, buys + 0.9))
    # the guarantee, before and after
    rect(c, AX(37), top, (AX(37 + n) - AX(37)) * clamp(e * 2.5), 890 - top, TEAL, a * 0.13)
    line(c, AX(37), top, AX(37) + (AX(37 + n) - AX(37)) * clamp(e * 2.5) + 0.1, top, TEAL, a * P(e, 0, 0.05), 7)
    txt(c, "€50,000 guaranteed", AX(37) + 4, top - 24, "b", 40, TEAL, a * ap(t, t0 + 0.5))
    z = clamp((e - 0.4) / 0.6)
    x2 = lerp(AX(37 + n), AX(62), z)
    yl = lerp(top, low, d)
    if z > 0:
        rect(c, AX(37 + n), yl, x2 - AX(37 + n), 890 - yl, TEAL, a * lerp(0.13, 0.2, d))
        line(c, AX(37 + n), yl, x2, yl, TEAL, a, 7)
        line(c, AX(37 + n), top, AX(62), top, TEAL, a * d * 0.45, 3, [10, 10])
        line(c, AX(37 + n), top, AX(37 + n), yl, TEAL, a * d, 7)
    # the premiums
    k = e * n if t < stop else n
    for j in range(n):
        paid(c, j, out(clamp(k - j)), a * 0.95)
    for j in range(n, Y):
        h = PREM * (j + 1) * 560 / 66000
        dashbox(
            c,
            AX(37 + j) + 5,
            890 - h,
            46,
            h,
            AMBER,
            a * 0.4 * P(t, stop, stop + 0.4) * (1 - P(t, buys, buys + 0.6)),
            4,
            2,
        )
    f = a * ap(t, stop)
    line(c, AX(47), top - 90, AX(47), 890, WHITE, f, 2.5, [7, 8])
    txt(c, "He stops paying at 47", AX(47) + 20, top - 62, "b", 36, WHITE, f)
    txt(c, "after ten premiums", AX(47) + 20, top - 24, "r", 27, SOFT, a * ap(t, ten))
    f = a * ap(t, none)
    txt(c, "no more premiums", AX(54.5), 866, "s", 32, AMBER, f, 0.5)
    # what his savings buy
    f = a * ap(t, num)
    txt(c, eur(new) + " guaranteed", AX(47) + 24, low + 56, "b", 44, TEAL, f)
    txt(c, f"bought with his savings, {eur(LAW[n])}", AX(47) + 24, low + 94, "r", 27, SOFT, a * ap(t, num + 0.6))
    z = ap(t, end_, 0.5)
    circ(c, AX(62), low, 19 * z, TEAL, a * z)
    txt(c, "at 62, or", AX(62) + 34, low + 2, "r", 27, SOFT, a * z)
    txt(c, "when he dies", AX(62) + 34, low + 38, "r", 27, SOFT, a * z)
    e = P(t, still, still + 1.3) * (Y - n)
    if e > 0:
        ks = [n + j for j in range(Y - n + 1) if j < e] + [n + e]
        up = [(AX(37 + j), VY(new + val(STOP["extra"], j))) for j in ks]
        area(c, up, [(x, low - 3) for x, _ in up], LIME, a * 0.8)
        poly(c, up, LIME, a, 5)
    f = a * ap(t, T("surplus", -0.1))
    txt(c, "+ surplus", AX(62) - 110, VY(STOP["end"]) + 4, "b", 38, LIME, f, 1)
    txt(c, eur(STOP["end"]), AX(62) + 34, VY(STOP["end"]) + 8, "b", 44, LIME, f)
    txt(
        c,
        "A new amount under €2,500 isn’t allowed in this example: then he gets the surrender value instead.",
        1824,
        974,
        "r",
        23,
        MUTED,
        a * ap(t, end_ + 0.5),
        1,
    )


CSVS = [
    "model_point_table",
    "mort_table",
    "lapse_table",
    "surplus_rate_table",
    "cost_table",
    "freq_loading_table",
    "deckrv_table",
]


def clock(c, x, y, r, n, now, col, a, sw=5):
    """a clock with n ticks, its hand on tick `now`"""
    circ(c, x, y, r, INK, a)
    circ(c, x, y, r, col, a, sw)
    for j in range(n):
        an = math.tau * (j + 1) / n - math.pi / 2
        u = 0.86 if j + 1 < n else 0.74
        line(
            c,
            x + math.cos(an) * r * u,
            y + math.sin(an) * r * u,
            x + math.cos(an) * r * 0.94,
            y + math.sin(an) * r * 0.94,
            col,
            a * 0.9,
            sw * 0.7,
        )
    an = math.tau * now / n - math.pi / 2
    line(c, x, y, x + math.cos(an) * r * 0.62, y + math.sin(an) * r * 0.62, WHITE, a, sw)
    circ(c, x, y, sw * 1.1, WHITE, a)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "KLV_DE_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("on two clocks", -0.1)
    pill(c, 446, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    pp = []
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.6 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.2 + i * 0.12, da + 0.5 + i * 0.12))
        y = 232 + i * 102
        card(c, 96, y, 390, 66, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 42, "m", 24, SOFT, f)
        pts = [(488, y + 33), (566, y + 33), (638, 571)]
        pp.append((pts, t + i * 0.13, AMBER, f * 0.9 * P(t, da + 0.25, da + 0.6), 3, 0.6, 6))
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 640, 471, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 775, 555, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 775, 609, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(910, 571), (1030, 571)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1030, 471, 300, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1180, 555, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1180, 609, "m", 27, TEAL, f * h, 0.5)
    pp, cards = [], []
    for i, (n, l1, l2) in enumerate(
        (
            (1, "The policy in this video", "male 37, €50,000, 25 years"),
            (2, "One single premium", "male 37, €50,000, 25 years"),
            (9, "Surplus lowers the premiums", "male 37, €50,000, 25 years"),
            (10, "Bought in 2012", "1.75% guaranteed for 30 years"),
            (11, "No more premiums", "after ten years"),
        )
    ):
        f = a * ap(t, pj + 0.5 + i * 0.2)
        y = 232 + i * 142
        pp.append(([(1332, 571), (1390, 571), (1390, y + 60), (1448, y + 60)], t + i * 0.2, TEAL, f, 3, 0.6, 6))
        cards.append((n, l1, l2, f, y))
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    for n, l1, l2, f, y in cards:
        card(c, 1450, y, 374, 124, TEAL, f, 16)
        txt(c, f"Projection[{n}]", 1476, y + 40, "M", 26, WHITE, f)
        txt(c, l1, 1476, y + 73, "s", 23, TEAL, f)
        txt(c, l2, 1476, y + 103, "r", 23, SOFT, f)
    txt(c, "14 policies are ready to run", 1824, 966, "r", 25, SOFT, a * ap(t, pj + 1.6), 1)
    # the two clocks
    f = a * ap(t, mo)
    s = max(0, t - mo)
    clock(c, 1100, 790, 56, 1, 0, AMBER, f)
    txt(c, "years", 1100, 886, "b", 30, AMBER, f, 0.5)
    txt(c, "the contract", 1100, 920, "r", 25, SOFT, f, 0.5)
    f = a * ap(t, mo + 0.25)
    clock(c, 1262, 790, 56, 12, int(s * 5), TEAL, f)
    txt(c, "months", 1262, 886, "b", 30, TEAL, f, 0.5)
    txt(c, "the money", 1262, 920, "r", 25, SOFT, f, 0.5)


STEP = (  # the cells of one year, in order, and the words that bring them up
    ("res_pp(11)", "his savings as the year opens", Q["open"], "", TEAL, "year", "His savings opened"),
    ("prem_zill_pp()", "the premium, less expenses", Q["prem"], "+", AMBER, "year", "Add the premium"),
    ("rechnungszins()", "1% interest, as guaranteed", Q["interest"], "+", TEAL, "year", "and one percent"),
    ("mort_rate_at_age(48)", "0.26% × (€50,000 − his savings)", Q["risk"], "−", BLUE, "year", "Take off"),
    ("res_pp(12)", "his savings as it closes", Q["close"], "", TEAL, "year", "That makes"),
    ("surplus_credit_pp(11)", "1.7% of his savings", Q["surplus"], "+", LIME, "credit", "three hundred"),
    (
        "av_sur_pp(12)",
        "the second account, with its own interest",
        Q["second"][2],
        "",
        LIME,
        "credit",
        "for the second",
    ),
    ("surr_value_pp(143)", "what he’d get for leaving now", Q["leave"], "", PINK, "credit", "he'd get"),
)


def s_year(c, t, a, t0):
    """the lines `year` and `credit`"""
    head(c, t, a, t0, "The first clock: the contract", "The twelfth anniversary, step by step")
    txt(c, "Projection[1], k = 11", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    on = [at(n, w, -0.1) for *_, n, w in STEP]
    for i, (n, l, v, sg, col, *_) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < len(STEP) - 1 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.4, 1, h)
        y = 216 + i * 94
        card(c, 96, y, 900, 83, mix(LINE, col, h), f, 13, mix(PANEL, col, 0.2 * act))
        circ(c, 140, y + 42, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 140, y + 51, "s", 25, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 182, y + 36, "M", 24, WHITE, f)
        txt(c, l, 182, y + 67, "r", 23, SOFT, f)
        txt(c, f"{sg + ' ' if sg else ''}{eur(v)}", 972, y + 56, "b", 38, col, f * h, 1)
    # one turn of the clock is a year, and then on to the twelfth
    take, f = at("year", "Take the"), a * ap(t, t0 + 0.4) * (1 - P(t, on[0] - 0.4, on[0] - 0.1))
    clock(c, 1178, 332, 86, 1, io(P(t, t0 + 0.7, take - 0.1)), AMBER, f, 6)
    k = 1 + int(11 * P(t, take + 0.1, at("year", "anniversary", 0.2)))
    txt(c, "anniversary", 1306, 302, "r", 30, SOFT, f * ap(t, take - 0.2))
    txt(c, str(k), 1304, 384, "b", 88, AMBER, f * ap(t, take - 0.2))
    up = lambda i, d=0.7: io(P(t, on[i], on[i] + d))
    # close up: both accounts on one scale
    q = a * ap(t, t0 + 0.4)
    B, K, w, cut = 880, 0.125, 190, 170
    x = 1070
    line(c, x - 14, B, 1566, B, MUTED, q, 2)
    txt(c, "His savings", x + w / 2, 932, "b", 30, TEAL, q, 0.5)
    txt(c, "close up", x + w / 2, 964, "r", 23, MUTED, q, 0.5)
    f = a * up(0, 0.5)
    rect(c, x, B - cut, w, cut, TEAL, f, 4)
    for dy in (58, 70):  # cut short: most of the savings are not drawn
        poly(c, [(x - 10 + j * 17.5, B - dy + (6 if j % 2 else -6)) for j in range(13)], (11, 28, 46), f, 7)
    txt(c, eur(Q["open"]), x + w / 2, B - 104, "b", 32, INK, f, 0.5)
    hp, hi, hr = Q["prem"] * K, Q["interest"] * K, Q["risk"] * K
    y1 = B - cut - hp
    rect(c, x, B - cut - hp * up(1), w, hp * up(1) - 2, AMBER, a, 4)
    txt(c, "+ " + eur(Q["prem"]), x + w / 2, y1 + hp / 2 + 11, "b", 32, INK, a * P(up(1), 0.7, 1), 0.5)
    rect(c, x, y1 - hi * up(2), w, hi * up(2) - 2, TEAL, a, 3)
    txt(c, "+ " + eur(Q["interest"]), x + w + 14, y1 - hi / 2 + 20, "b", 27, TEAL, a * P(up(2), 0.7, 1))
    f = a * up(3, 0.5)
    rect(c, x, y1 - hi, w, hr, BLUE, f, 3)
    txt(c, "− " + eur(Q["risk"]), x + w + 14, y1 - hi - 12, "b", 27, BLUE, f)
    f = a * up(4, 0.5)
    txt(c, eur(Q["close"]), x + w / 2, y1 - hi - 44, "b", 40, WHITE, f, 0.5)
    # the second account
    x2 = 1362
    txt(c, "Second account", x2 + w / 2, 932, "b", 30, LIME, q, 0.5)
    txt(c, "same scale", x2 + w / 2, 964, "r", 23, MUTED, q, 0.5)
    was, own, _ = Q["second"]
    f = a * lerp(0.4, 1, P(t, on[5] - 0.3, on[5]))
    h0, h1, h2 = was * K, own * K, Q["surplus"] * K
    g = ap(t, t0 + 0.6)
    rect(c, x2, B - h0, w, h0, LIME, f * g, 4)
    txt(c, eur(was), x2 + w / 2, B - h0 / 2 + 11, "b", 32, INK, f * g, 0.5)
    e5, e6 = up(5), up(6)
    rect(c, x2, B - h0 - h2 * e5, w, h2 * e5 - 2, LIME, a, 4)
    txt(c, "+ " + eur(Q["surplus"]), x2 + w / 2, B - h0 - h2 / 2 + 10, "b", 28, INK, a * P(e5, 0.7, 1), 0.5)
    rect(c, x2, B - h0 - h2 - h1 * e6, w, h1 * e6, LIME, a * 0.75, 2)
    txt(c, f"+ {eur(own)} interest", x2 + w / 2, B - h0 - h2 - h1 - 14, "s", 25, LIME, a * P(e6, 0.5, 1), 0.5)
    txt(c, eur(Q["second"][2]), x2 + w / 2, B - h0 - h2 - h1 - 52, "b", 40, WHITE, a * P(e6, 0.5, 1), 0.5)
    # leaving now
    f = a * ap(t, at("credit", "If he left"))
    x3, w3 = 1624, 190
    K3 = 520 / Q["leave"]
    txt(c, "If he left now", x3 + w3 / 2, 932, "b", 30, PINK, f, 0.5)
    txt(c, "on the anniversary", x3 + w3 / 2, 964, "r", 23, MUTED, f, 0.5)
    line(c, x3 - 14, B, x3 + w3 + 14, B, MUTED, f, 2)
    e = io(P(t, at("credit", "If he left"), at("credit", "If he left", 0.8)))
    ded = io(P(t, at("credit", "less the deduction"), at("credit", "less the deduction", 0.7)))
    both = io(P(t, at("credit", "from both"), at("credit", "from both", 0.6)))
    h = Q["law"] * K3
    rect(c, x3, B - h * e, w3, h * e, TEAL, a, 5)
    rect(c, x3, B - h, w3, Q["deduct"] * K3, RED, a * ded, 4)
    hs = Q["second"][2] * K3
    rect(c, x3, B - h - hs * both - 2, w3, hs * both, LIME, a, 4)
    txt(c, eur(Q["second"][2]), x3 + w3 / 2, B - h - hs / 2 + 9, "b", 28, INK, a * P(both, 0.7, 1), 0.5)
    txt(c, "− " + eur(Q["deduct"]), x3 - 14, B - h + Q["deduct"] * K3 / 2 + 9, "b", 27, RED, a * P(ded, 0.5, 1), 1)
    txt(c, "deduction", x3 - 14, B - h + Q["deduct"] * K3 / 2 + 40, "r", 23, SOFT, a * P(ded, 0.5, 1), 1)
    txt(c, eur(Q["law"]), x3 + w3 / 2, B - h / 2 + 4, "b", 32, INK, a * P(e, 0.7, 1), 0.5)
    txt(c, "his savings, as", x3 + w3 / 2, B - h / 2 + 40, "r", 23, INK, a * P(e, 0.7, 1), 0.5)
    txt(c, "the law counts", x3 + w3 / 2, B - h / 2 + 68, "r", 23, INK, a * P(e, 0.7, 1), 0.5)
    txt(c, eur(Q["leave"]), x3 + w3 / 2, B - h - hs - 22, "b", 42, PINK, a * up(7), 0.5)


def s_months(c, t, a, t0):
    T = lambda w, d=0: at("months", w, d)
    head(c, t, a, t0, "The second clock: the money", "Three hundred months")
    die, go, end_ = T("A few owners"), T("And so it goes"), T("for three hundred")
    m = month_at(t, [(t0 + 0.4, 0), (die - 0.5, 143), (die, 143), (go, 156), (EN["months"] + 0.1, N)])
    now = min(N - 1, int(m))
    q = a * ap(t, t0 + 0.2)
    # a row for each year, a column for each month
    X, VR, w, h = lambda j: 226 + j * 60, lambda y: 262 + y * 27.4, 56, 23.4
    for j in range(12):
        txt(c, str(j + 1), X(j) + w / 2, 246, "r", 22, AMBER if j == 0 else LIME if j == 11 else MUTED, q, 0.5)
    txt(c, "month", 210, 246, "r", 22, MUTED, q, 1)
    top = max(CF["surr"][:-1])
    for i in range(N):
        y, j = divmod(i, 12)
        x, yy = X(j), VR(y)
        done = clamp(m - i)
        rect(c, x, yy, w, h, LINE, q * 0.35, 4)
        if done:
            v = CF["surr"][i] + CF["death"][i] + CF["mat"][i]
            rect(c, x, yy, w, h, mix(PANEL, PINK, 0.16 + 0.84 * min(1, v / top)) if i < N - 1 else TEAL, a * done, 4)
            if j == 0:
                rect(c, x, yy, 13, h, AMBER, a * done, 4)
            if j == 11:
                rect(c, x + w - 13, yy, 13, h, LIME, a * done, 4)
    rect(c, X(now % 12) - 3, VR(now // 12) - 3, w + 6, h + 6, WHITE, q, 6, 3.5)
    for y in (1, 5, 10, 15, 20, 25):
        txt(c, str(y), 210, VR(y - 1) + 20, "r", 22, MUTED, q, 1)
    txt(c, "year", 142, VR(0) + 20, "r", 22, MUTED, q, 1)
    u = key(c, 226, 974, "a premium comes in", AMBER, q, 23)
    u = key(c, u, 974, "paid out", PINK, q, 23)
    key(c, u, 974, "the values move", LIME, q, 23)
    # the clock and the counters
    clock(c, 1130, 330, 84, 12, now % 12 + 1, mix(TEAL, LIME, float(now % 12 == 11)), q, 6)
    txt(c, "month t", 1260, 292, "r", 27, SOFT, q)
    txt(c, str(now), 1260, 362, "b", 72, WHITE, q)
    for x, l, v, col in (
        (1410, "policies in force", f"{CF['pif'][now]:.4f}", WHITE),
        (1644, "paid out", eur(CF["surr"][now] + CF["death"][now] + CF["mat"][now]), PINK if now < N - 1 else TEAL),
    ):
        txt(c, l, x, 292, "r", 27, SOFT, q)
        txt(c, v, x, 356, "b", 46, col, q)
    # what leaving pays: three years close up, and then the whole term
    z = io(P(t, go, go + 1.3))
    x0, x1, y1, yb = 1150, 1824, 530, 890
    lo, hi = lerp(126, 0, z), lerp(162, N, z)
    v0, v1 = lerp(19000, 0, z), lerp(27500, 68000, z)
    XX, YV = lambda i: x0 + (i - lo) * (x1 - x0) / (hi - lo), lambda v: yb - (v - v0) / (v1 - v0) * (yb - y1)
    txt(c, "What leaving pays", 1046, 486, "s", 30, WHITE, q)
    line(c, x0, yb, x1, yb, MUTED, q, 2)
    near, far = 1 - P(z, 0, 0.2), P(z, 0.5, 1)  # the labels of the two views
    for v, f in ((20000, near), (22000, near), (24000, near), (26000, near), (0, far), (25000, far), (50000, far)):
        line(c, x0, YV(v), x1, YV(v), LINE, q * f, 1.5)
        txt(c, eur(v), x0 - 14, YV(v) + 8, "r", 22, MUTED, q * f, 1)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x0, 440, x1 + 14, yb + 40))
    for y in range(Y):
        v, i0, i1 = D["leave"][y], 12 * y - 1, 12 * y + 11  # from the anniversary to the month before the next
        line(c, XX(i0) + 1, YV(v), XX(i1) - 1, YV(v), PINK, a * 0.28, lerp(9, 6, z))
        if now >= i0:
            line(c, XX(i0) + 1, YV(v), min(XX(i1) - 1, XX(now + 1)), YV(v), PINK, a, lerp(9, 6, z))
        if y and near:
            line(c, XX(i0), y1 - 6, XX(i0), yb, LIME, q * near * 0.5, 2, [6, 8])
            txt(c, f"year {y}", XX(i0) + 8, yb + 30, "r", 22, MUTED, q * near)
    for y in (5, 10, 15, 20, 25):
        txt(c, f"year {y}", XX(12 * y), yb + 30, "r", 22, MUTED, q * far, 1 if y == 25 else 0.5)
    v = D["end"] if now == N - 1 else CF["value"][now]
    circ(c, XX(now + 0.5), YV(v), 13, TEAL if now == N - 1 else WHITE, q)
    c.restore()
    f = q * (1 - P(z, 0, 0.3)) * P(XX(now), x0 + 20, x0 + 60)
    txt(c, eur(v), XX(now + 0.5), YV(v) - 28, "b", 38, PINK, f, 0.5)
    f = a * ap(t, end_ + 0.4) * P(m, N - 8, N)
    txt(c, eur(D["end"]) + " at 62", x1 - 24, YV(D["end"]) + 14, "b", 36, TEAL, f, 1)


def _fates():
    """What becomes of each of a thousand policies: (the month it ends, how). The places are random. The numbers, and
    the months, follow the model's expected counts."""
    out_, cells = [None] * 1000, list(range(1000))
    random.Random(11).shuffle(cells)
    for k, most in (("left", 516), ("dead", 43)):
        total, n = 0.0, 0
        for m in range(N):
            total += 1000 * CF[k][m]
            while n + 0.5 < total and n < most:
                out_[cells.pop()] = (m, k, CF["value"][m] < PREM * (m // 12 + 1))
                n += 1
    return out_


FATE = _fates()


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    go, die, stay, half, four = (
        T("Now follow", 0.4),
        T("Forty-three"),
        T("and four hundred"),
        T("But more"),
        T("four out of"),
    )
    m = month_at(t, [(go, 0), (stay - 0.5, N)])
    q = a * ap(t, t0 + 0.2)
    less = P(t, four, four + 0.5)
    for i, v in enumerate(FATE):
        y, x = divmod(i, 40)
        px, py = 96 + x * 24.4, 232 + y * 28.6
        s = ap(t, t0 + 0.2 + (x + y) * 0.01, 0.3)
        gone = P(m, v[0], v[0] + 2.5) if v else 0
        rect(c, px, py, 18.5, 22, TEAL, a * s * (1 - gone), 4)
        if gone:
            left = v[1] == "left"
            dim = lerp(0.85, 1 if v[2] else 0.25, less) if left else lerp(1, 0.5, less)
            rect(c, px, py, 18.5, 22, PINK if left else BLUE, a * gone * dim, 4)
    n = {k: sum(1 for v in FATE if v and v[1] == k and v[0] < m) for k in ("left", "dead")}
    yr = min(Y, int(m / 12 - 1e-6) + 1)
    txt(c, "Year", 1824 - tw(str(yr), "b", 72) - 20, 142, "r", 34, MUTED, q, 1)
    txt(c, str(yr), 1824, 146, "b", 72, WHITE, q, 1)
    for k, (v, l, l2, col, s) in enumerate(
        (
            (n["dead"], "end in a death claim", "the family gets €50,000 + surplus", BLUE, die),
            (
                1000 - n["left"] - n["dead"],
                "are still there" if m < N else "are paid out at 62",
                "€50,000 + surplus" if m >= N else "",
                TEAL,
                stay,
            ),
            (n["left"], "are given up", "for the surrender value", PINK, half),
        )
    ):
        y = 290 + k * 122
        hot = P(t, s, s + 0.3)
        rect(c, 1130, y - 46, 14, 82, col, q, 6)
        txt(c, f"{v:,}", 1342, y + 16, "b", 68, mix(SOFT, WHITE, hot), q, 1)
        txt(c, l, 1368, y - 6 if l2 else y + 12, "b", 36, col, q)
        txt(c, l2, 1370, y + 30, "r", 25, SOFT, q)
    # most of those who leave lose money
    f = a * ap(t, half + 0.3)
    card(c, 1130, 618, 694, 322, PINK, f, 18)
    txt(c, "Of the 516 that are given up", 1164, 674, "s", 30, WHITE, f)
    e = io(P(t, four, four + 0.8))
    lost, w = 1000 * D["loss"], 626
    rect(c, 1164, 704, w, 74, PINK, f * 0.25, 9)
    rect(c, 1164, 704, w * lost / 516 * e, 74, PINK, f, 9)
    f = a * ap(t, four + 0.3)
    txt(c, f"{lost:.0f}", 1184, 758, "b", 50, INK, f)
    txt(c, f"{516 - round(lost)}", 1164 + w - 22, 756, "b", 40, WHITE, f, 1)
    txt(c, "get less than they paid in", 1164, 826, "b", 31, WHITE, f)
    txt(c, "more", 1164 + w - 22, 826, "r", 27, SOFT, f, 1)
    txt(c, "How many leave, and when, is delib’s own assumption:", 1164, 882, "r", 23, MUTED, f)
    txt(c, "no German figures by policy year were found.", 1164, 912, "r", 23, MUTED, f)


YEARLY = {
    k: [sum(CF[k][12 * y : 12 * y + 12]) for y in range(Y)]
    for k in ("prem", "surr", "death", "mat", "exp", "comm", "net")
}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    take, single, out_, all_, earn, rate = (
        T("the insurer takes"),
        T("Then, in a single"),
        T("it pays out almost"),
        T("In all"),
        T("So it has"),
        T("about two"),
    )
    zoom = io(P(t, single, out_ + 0.9))
    x0, pitch = 210, 41
    X = lambda y: x0 + y * pitch
    K = math.exp(lerp(math.log(270 / 2100), math.log(560 / 30500), zoom))  # pixels per euro: the scale opens up
    Z = lerp(560, 318, zoom)
    q = a * ap(t, t0 + 0.2)
    for v in (2000, 1000, 0, -1000, -2000) if zoom < 0.5 else (0, -10000, -20000, -30000):
        f = q * (1 if v == 0 else abs(2 * zoom - 1)) * (Z - v * K < 890)
        line(c, x0 - 8, Z - v * K, X(Y), Z - v * K, LINE if v else MUTED, f, 1.5 if v else 2)
        txt(c, eur(v), x0 - 20, Z - v * K + 8, "r", 23, MUTED, f, 1)
    for y in range(Y):
        s = take + y * 0.1
        e = out(P(t, s, s + 0.5))
        x, w = X(y) + 4, pitch - 8
        h = YEARLY["prem"][y] * K * e
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        d = Z
        for k, col in (("surr", PINK), ("death", BLUE), ("cost", RED)):
            v = YEARLY["exp"][y] + YEARLY["comm"][y] if k == "cost" else YEARLY[k][y]
            v *= K * e
            rect(c, x, d + 1, w, max(0, v - 1), col, a, 3)
            d += v
        if y == Y - 1:
            g = io(P(t, single + 0.2, out_ + 0.9))
            rect(c, x, d + 1, w, min(YEARLY["mat"][y] * K * g, 872 - d), TEAL, a, 3)  # the scale opens up until it fits
    for y in (1, 5, 10, 15, 20, 25):
        txt(c, str(y), X(y - 1) + pitch / 2, lerp(900, 950, zoom), "r", 23, MUTED, q, 0.5)
    txt(c, "year", x0 - 20, lerp(900, 950, zoom), "r", 23, MUTED, q, 1)
    f = a * ap(t, take + 1.4) * (1 - P(t, single - 0.1, single + 0.3))
    for p in ((X(11) + 20, 702, X(11) + 20, 738), (X(11) + 20, 738, X(11) + 38, 738)):
        line(c, *p, SOFT, f, 2)
    txt(c, "year 12: more owners leave, as one condition", X(11) + 48, 746, "r", 25, SOFT, f)
    txt(c, "of the tax break is met (delib’s assumption)", X(11) + 48, 778, "r", 25, SOFT, f)
    f = a * ap(t, out_ + 0.5)
    txt(c, eur(YEARLY["mat"][-1]), X(Y - 1) - 20, 800, "b", 46, TEAL, f, 1)
    txt(c, "paid to those who reach 62", X(Y - 1) - 20, 838, "r", 27, SOFT, f, 1)
    u = 210
    for l, col in (("premiums", AMBER), ("surrenders", PINK), ("death claims", BLUE), ("costs", RED)):
        u = key(c, u, 236, l, col, a * ap(t, take + 0.2), 25)
    # the sums
    tot = {k: sum(YEARLY[k]) for k in YEARLY}
    paid_ = tot["surr"] + tot["death"] + tot["mat"] + tot["exp"] + tot["comm"]
    x, w = 1310, 514
    f = a * ap(t, t0 + 0.4)
    card(c, x, 216, w, lerp(166, 724, io(P(t, all_ - 0.4, all_ + 0.3))), LINE, f, 20)
    txt(c, "For each policy sold", x + 34, 270, "s", 30, WHITE, f)
    f = a * ap(t, T("thirty-three"))
    txt(c, "it takes in", x + 34, 336, "r", 28, SOFT, f)
    txt(c, eur(tot["prem"]), x + w - 34, 342, "b", 50, AMBER, f, 1)
    f = a * ap(t, all_)
    for k, (l, v, col) in enumerate(
        (
            ("paid out at 62", tot["mat"], TEAL),
            ("surrenders", tot["surr"], PINK),
            ("death claims", tot["death"], BLUE),
            ("costs, commission", tot["exp"] + tot["comm"], RED),
        )
    ):
        z = a * ap(t, all_ + k * 0.12)
        txt(c, l, x + 34, 408 + k * 46, "r", 28, SOFT, z)
        txt(c, eur(v), x + w - 34, 408 + k * 46, "s", 32, col, z, 1)
    line(c, x + 34, 566, x + w - 34, 566, MUTED, f, 2)
    f = a * ap(t, all_ + 0.6)
    txt(c, "it pays out", x + 34, 616, "r", 28, SOFT, f)
    txt(c, eur(paid_), x + w - 34, 622, "b", 50, WHITE, f, 1)
    f = a * ap(t, earn)
    card(c, x + 24, 664, w - 48, 240, LIME, f, 16, mix(PANEL, LIME, 0.12))
    txt(c, f"{eur(paid_ - tot['prem'])} more", x + 54, 722, "b", 36, WHITE, f)
    txt(c, "It has to earn", x + 54, 776, "r", 28, SOFT, a * ap(t, earn + 0.3))
    f = a * ap(t, rate)
    txt(c, f"{100 * RATES[0]['insurer']:.1f}%", x + 54, 860, "b", 72, LIME, f)
    txt(c, "a year, on the", x + 232, 830, "r", 27, SOFT, f)
    txt(c, "money it holds", x + 232, 864, "r", 27, SOFT, f)


def s_whatif(c, t, a, t0):
    T = lambda w, d=0: at("whatif", w, d)
    head(c, t, a, t0, "The results", "What if the insurer declares less?")
    hi, low, nil = T("If it declares"), T("At one point"), T("At zero")
    two, half, bad, keep = T("two percent a year"), T("and then the"), T("So in bad"), T("The guarantee doesn't")
    B, K, w = 700, 405 / 66000, 300
    X = (470, 920, 1370)
    q = a * ap(t, t0 + 0.2)
    for v in (0, 25000, 50000):
        line(c, 400, B - v * K, 1740, B - v * K, LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, eur(v), 386, B - v * K + 8, "r", 23, MUTED, q, 1)
    glow = math.sin(math.pi * P(t, keep, keep + 1.2))
    wane = P(t, bad + 0.6, bad + 1.2) * (1 - P(t, keep + 1.6, keep + 2.2))
    for x, r, s in zip(X, RATES, (hi, low, nil)):
        e = io(P(t, s, s + 0.8))
        rect(c, x, B - S * K * e, w, S * K * e, mix(TEAL, WHITE, 0.45 * glow), a, 7)
        u = (r["end"] - S) * K * io(P(t, s + 0.5, s + 1.2))
        rect(c, x, B - S * K - u - 2, w, u, LIME, a * lerp(1, 0.55, wane), 7)
        txt(c, "€50,000", x + w / 2, B - S * K / 2 + 4, "b", 46, INK, a * P(e, 0.7, 1), 0.5)
        txt(c, "guaranteed", x + w / 2, B - S * K / 2 + 42, "s", 27, INK, a * P(e, 0.7, 1), 0.5)
        txt(c, eur(r["end"]), x + w / 2, B - r["end"] * K - 22, "b", 54, WHITE, a * ap(t, s + 0.9), 0.5)
        if u > 40:
            txt(c, "+ " + eur(r["end"] - S), x + w / 2, B - S * K - u / 2 + 10, "b", 32, INK, a * ap(t, s + 1), 0.5)
    rows = (
        (
            "declared every year",
            [f"{100 * r['declared']:.1f}%" if r["declared"] else "0%" for r in RATES],
            WHITE,
            (hi, low, nil),
        ),
        (
            "a year on his premiums",
            [f"{100 * r['owner']:.1f}%".replace("-0.0", "0.0") for r in RATES],
            AMBER,
            (two, low + 1.2, nil + 0.9),
        ),
        (
            "the insurer has to earn",
            [f"{100 * r['insurer']:.1f}%" for r in RATES],
            LIME,
            (t0 + 0.5, half + 0.3, half + 0.1),
        ),
    )
    for k, (l, vs, col, ss) in enumerate(rows):
        y = 760 + k * 66
        line(c, 96, y + 20, 1740, y + 20, LINE, q * (k < 2), 1.5)
        txt(c, l, 96, y, "s", 27, SOFT, a * ap(t, min(ss)))
        for x, v, s in zip(X, vs, ss):
            big = k == 2 and v == vs[2]
            txt(c, v, x + w / 2, y + 4, "b", 46 if big else 40, col, a * ap(t, s), 0.5)
    txt(
        c,
        "1.2% and 0% are runs added for this video: delib’s own low scenarios, used here for this policy. Returns worked out for this video.",
        96,
        968,
        "r",
        23,
        MUTED,
        a * ap(t, low),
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
            ("KLV_DE_S", "the model", "the model"),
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
    txt(c, "delib/products/kapitallebensversicherung", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "stop"), ("The model", "model", "months"), ("The results", "thousand", "whatif")],
)
