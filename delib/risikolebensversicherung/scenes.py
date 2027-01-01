"""Term Life in Germany explainer: the Risikolebensversicherung, and the RLV_DE_S model of delib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold={"two": 1.6, "why": 0.5, "rise": 0.5, "rates": 0.4, "cash": 0.5, "pair": 0.7, "double": 1.2})
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber the premium, solid what he pays and dashed the most he can be charged,
# purple the margin in the price and the discount it turns into, blue the sum insured and the claims that pay it, red
# the chance of dying and a loss, teal policies in force and a gain, pink those who stop paying, grey commission and
# expenses, lime notes on what is not delib's.
D = film.data
N, SA = D["n"], D["sa"]  # 300 months, €300,000
G, Z, R = D["gross"], D["bill"], D["rebate"]  # the maximum, the bill and the discount between them, in euros a year
AGE = D["age"][0]
S = D["split"]  # what the maximum is made of
YR = dict(D["year"])
YR["cost"] = [a + b for a, b in zip(YR["comm"], YR["exp"])]

eur = lambda v, d=0: f"{'−' if v < 0 else ''}€{abs(v):,.{d}f}"
SUM, MAX, BILL = eur(SA), eur(G, 2), eur(Z, 2)


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def dashbox(c, x, y, w, h, col, a, r=14, sw=3, dash=(14, 11)):
    if a > 0.004 and w > 0 and h > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, list(dash)))


def person(c, x, base, h, col, a=1.0, dead=0.0):
    """a head and shoulders of height h, standing on `base`; `dead` fades the fill and leaves an outline"""
    if a < 0.004:
        return
    y = base - h * 0.5
    b = skia.Path()
    l, r = x - h * 0.4, x + h * 0.4
    b.moveTo(l, base)
    b.lineTo(l, y + h * 0.32)
    b.cubicTo(l, y - h * 0.04, r, y - h * 0.04, r, y + h * 0.32)
    b.lineTo(r, base)
    b.close()
    for path in (b, skia.Path.Circle(x, y - h * 0.26, h * 0.22)):
        c.drawPath(path, pt(col, a * lerp(1, 0.1, dead)))
        if dead:
            c.drawPath(path, pt(col, a * dead, max(2, h * 0.04)))


def premiums(c, x, base, w, k, a, bill=lambda i: Z, shown=lambda i: 1, disc=lambda i: 1, top=1.0, ghost=None, sw=5):
    """The yearly premiums of the 25 years, k pixels to the euro: the bill in solid amber, the discount above it in
    purple, and the maximum as a dashed line, drawn up to fraction `top`. bill(i) is what he pays in year i, shown(i)
    how far its bar has grown, and disc(i) the opacity of its discount. ghost(i) is the opacity of a pale bar up to
    the maximum, which stands there until the others come."""
    b = w / 25
    for i in range(25):
        h, e = bill(i) * k, shown(i)
        if ghost:
            rect(
                c,
                x + i * b + 2,
                base - G * k + 4,
                b - 4,
                G * k - 4,
                AMBER,
                a * ghost(i) * (1 - disc(i)),
                min(5, b * 0.18),
            )
        rect(c, x + i * b + 2, base - h * e, b - 4, h * e, AMBER, a * P(e, 0, 0.05), min(5, b * 0.18))
        gap = (G - bill(i)) * k
        if gap > 5:
            rect(c, x + i * b + 2, base - G * k + 4, b - 4, gap - 6, PURPLE, a * disc(i) * 0.5, min(5, b * 0.18))
    line(c, x, base - G * k, x + w * top, base - G * k, AMBER, a * P(top, 0, 0.02), sw, [3 * sw, 2.6 * sw])


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    x0, w, base, k = 1052, 772, 888, 0.5
    most, pay = T("the most", -0.1), T("what you actually", -0.1)
    line(c, x0, base + 2, x0 + w, base + 2, MUTED, a * ap(t, T("term life", -0.1)), 2)
    grow = lambda i: out(P(t, pay + i * 0.045, pay + 0.55 + i * 0.045))
    come = T("term life", -0.1)
    premiums(
        c,
        x0,
        base,
        w,
        k,
        a,
        shown=grow,
        disc=lambda i: ap(t, pay + 0.5 + i * 0.045),
        top=io(P(t, most, most + 1.1)),
        ghost=lambda i: 0.13 * ap(t, come + i * 0.06, 0.8),
    )
    f = a * ap(t, most + 0.2)
    lock(c, x0 + 15, base - G * k - 37, 28, AMBER, f)
    txt(c, "the most you can be charged", x0 + 44, base - G * k - 26, "s", 38, WHITE, f)
    f = a * ap(t, pay + 1.1)
    rect(c, x0 + w / 2 - 262, base - Z * k / 2 - 42, 524, 82, AMBER, f)
    txt(c, "what you actually pay", x0 + w / 2, base - Z * k / 2 + 14, "b", 46, INK, f, 0.5)
    txt(c, "25 years", x0 + w / 2, base + 52, "r", 30, SOFT, a * ap(t, T("insurance", -0.1)), 0.5)
    v = ap(t, 0.3, 0.8)
    txt(c, "Germany", 104, 190 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Term", "Life")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 92, 396 + i * 208 + 30 * (1 - v), "b", 220, WHITE, a * v)
    v = ap(t, T("insurance", -0.2), 0.8)
    txt(c, "Risikolebensversicherung", 102, 694 + 20 * (1 - v), "s", 54, SOFT, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 800 + 20 * (1 - v), "r", 44, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "delib · RLV_DE_S", 104, 874 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Three ways it can end")
    man, cov, die, pay, once, ends, live, back, stop, little = (
        T("Take a man", 0.1),
        T("covered for", -0.1),
        T("If he dies", -0.1),
        T("the policy pays", 0.3),
        T("It pays once", -0.1),
        T("and ends", -0.1),
        T("If he lives", -0.1),
        T("nothing comes", -0.1),
        T("And if he stops", -0.1),
        T("he gets little", -0.1),
    )
    X = lambda g: 590 + (g - 35) * 32.4  # the age runs along every row
    e = io(P(t, cov, T("twenty-five years", 0.9)))
    rows = (
        ("If he dies", "before he is 60", die, pay, 52, RED),
        ("If he lives to 60", "", live, back, 60, TEAL),
        ("If he stops paying", "at any time", stop, little, 44, PINK),
    )
    for j, (n, l, s, r, g1, col) in enumerate(rows):
        y = 226 + j * 234
        lit = P(t, s, s + 0.3) if j else P(t, man, man + 0.3)
        f = a * ap(t, t0 + 0.3 + j * 0.08) * lerp(0.42, 1, lit)
        over = P(t, r, r + 0.3)
        card(c, 96, y, 1728, 216, mix(LINE, (BLUE, SOFT, PINK)[j], over), f, 20)
        g = f if j else a * ap(t, die)
        txt(c, n, 132, y + (100 if l else 122), "s", 42, WHITE, g)
        txt(c, l, 132, y + 142, "r", 29, SOFT, g)
        # the cover, which ends where he does
        top, h = y + 78, 62
        w = X(60) - X(35)
        rect(c, X(35), top, w * (e if j == 0 else 1), h, BLUE, f * 0.34)
        line(c, X(35), top, X(35) + w * (e if j == 0 else 1), top, BLUE, f * (P(e, 0, 0.05) if j == 0 else 1), 5)
        gone = P(t, ends, ends + 0.4) if j == 0 else P(t, r + 0.1, r + 0.5) if j == 2 else 0
        rect(c, X(g1), top - 3, X(60) - X(g1), h + 3, (11, 24, 44), a * 0.82 * gone)
        txt(c, f"{SUM} of cover", X(35) + 24, top + 43, "s", 31, WHITE, f * (e if j == 0 else 1) * (1 if j < 2 else 0))
        # one premium a year, until then
        walk = month_at(t, [(s, 35), ((r - 0.25) if j != 1 else r + 0.5, g1)])
        for i in range(25):
            x = X(35 + i)
            rect(c, x + 2, top + 74, 28.4, 24, DIM, f * 0.4, 5)
            rect(c, x + 2, top + 74, 28.4 * clamp(walk - 35 - i), 24, AMBER, a * P(t, s, s + 0.1), 5)
        hit = P(t, r - 0.25, r + 0.05) if j != 1 else P(t, r + 0.4, r + 0.7)
        q = a * ap(t, man) if j == 0 else a * ap(t, s)
        person(c, X(walk), top - 4, 62, mix(WHITE, col, hit), q, hit if j == 0 else 0)
        line(c, X(g1), top, X(g1), top + 98, col, a * hit, 5)
        # what comes back
        f = a * P(t, r, r + 0.1)
        v = out(P(t, r, r + 0.5))
        if j == 0:
            rect(c, 1472, y + 46 + 84 * (1 - v), 316, 84 * v, BLUE, f, 14)
            txt(c, SUM, 1630, y + 106, "b", 54, INK, a * P(v, 0.6, 1), 0.5)
        else:
            dashbox(c, 1472, y + 46, 316, 84, SOFT, a * v)
            txt(
                c,
                "€0" if j == 1 else "little or nothing",
                1630,
                y + (107 if j == 1 else 100),
                "b" if j == 1 else "s",
                54 if j == 1 else 35,
                WHITE,
                a * v,
                0.5,
            )
        s_ = ("once, and the policy ends", "nothing comes back", "by law, no value is due")[j]
        txt(c, s_, 1630, y + 174, "r", 26, SOFT, a * ap(t, once if j == 0 else r + 0.4), 0.5)
    q = a * ap(t, t0 + 0.4)
    for g in range(35, 61, 5):
        txt(c, str(g), X(g), 966, "r", 28, MUTED, q, 0.5)
    txt(c, "age", X(35) - 40, 966, "r", 28, MUTED, q, 1)
    txt(c, "one premium a year", 132, 966, "s", 28, AMBER, a * ap(t, die + 0.3))


SHAPES = (
    ("Level", "konstant", "stays the same", "for 25 years"),
    ("Equal steps", "linear fallend", "every year", "for 20 years"),
    ("Like a mortgage", "annuitätisch fallend", "for a loan at 3%", "for 30 years"),
)


def s_shapes(c, t, a, t0):
    T = lambda w, d=0: at("shapes", w, d)
    head(c, t, a, t0, "What it covers", "Three shapes of cover")
    lev, same, mort, slow, fast, none = (
        T("the sum insured", -0.1),
        T("the same amount", -0.5),
        T("Or it can", -0.1),
        T("slowly", -0.1),
        T("then faster", -0.1),
        T("down to nothing", 0.3),
    )
    for j, ((n, de, l, l2), v, s) in enumerate(zip(SHAPES, D["shape"], (lev, same, mort))):
        x = 96 + j * 588
        lit = P(t, s, s + 0.3)
        f = a * ap(t, t0 + 0.2 + j * 0.1) * lerp(0.5, 1, lit)
        card(c, x, 226, 552, 718, mix(LINE, BLUE, lit), f, 20)
        txt(c, n, x + 32, 290, "b", 42, WHITE, f)
        txt(c, de, x + 34, 332, "r", 28, MUTED, f)
        gx, gw, gb, gh = x + 32, 488, 760, 370
        b = gw / len(v)
        end = (lev + 1.2, same + 1.5, none + 0.4)[j]
        for i, u in enumerate(v):
            if j < 2:
                e = out(P(t, s + i * 0.05, s + 0.5 + i * 0.05))
            else:  # the first half comes slowly, and the second faster
                w = lerp(slow, fast + 0.1, i / 14) if i < 15 else lerp(fast + 0.15, none + 0.2, (i - 15) / 14)
                e = out(P(t, w, w + 0.4))
            h = gh * u / 400_000
            rect(c, gx + i * b + 1.5, gb - h, b - 3, h, DIM, f * 0.5 * (1 - e), 3)
            rect(c, gx + i * b + 1.5, gb - h * (0.75 + 0.25 * e), b - 3, h * (0.75 + 0.25 * e), BLUE, a * e, 3)
        line(c, gx, gb + 2, gx + gw, gb + 2, MUTED, f, 2)
        txt(c, "year 1", gx, gb + 40, "r", 25, MUTED, f)
        txt(c, f"year {len(v)}", gx + gw, gb + 40, "r", 25, MUTED, f, 1)
        g = a * ap(t, s + 0.2)
        txt(c, eur(v[0]), gx, 872, "b", 56, BLUE, g)
        u = a * ap(t, s + 0.5)
        if j == 1:
            txt(c, f"−{eur(v[0] - v[1])}", gx, 918, "s", 29, WHITE, u)
            txt(c, l, gx + tw(f"−{eur(v[0] - v[1])} ", "s", 29) + 4, 918, "r", 29, SOFT, u)
        else:
            txt(c, l, gx, 918, "r", 29, SOFT, u)
        txt(c, l2, gx + gw, 918, "r", 29, SOFT, u, 1)
        if j:  # half of the term, and the end
            m = len(v) // 2
            q = a * ap(t, (s + 0.9, fast)[j - 1])
            xm, ym = gx + m * b, gb - gh * v[m] / 400_000
            line(c, xm, ym - 12, xm, ym - 46, WHITE, q * 0.8, 2)
            circ(c, xm, ym - 6, 6, WHITE, q)
            txt(c, eur(v[m]), xm + 10, ym - 52, "b", 34, WHITE, q)
            txt(c, f"after {m} years", xm + 12, ym - 18 if j == 1 else ym - 18, "r", 25, SOFT, q)
            q = a * ap(t, end)
            circ(c, gx + gw, gb, 8, WHITE, q)


def s_two(c, t, a, t0):
    T = lambda w, d=0: at("two", w, d)
    head(c, t, a, t0, "The price", "Two premiums")
    most, num, de, gua, bill, zahl, num2, disc = (
        T("The most", -0.1),
        T("twelve hundred", -0.1),
        T("the Bruttobeitrag", -0.1),
        T("and it is guar", -0.1),
        T("But his bill", -0.1),
        T("the Zahlbeitrag", -0.1),
        T("seven hundred", -0.1),
        T("That is a discount", -0.1),
    )
    x0, w, base, k = 110, 960, 838, 0.44
    yc = base - G * k
    q = a * ap(t, t0 + 0.3)
    line(c, x0 - 8, base + 2, x0 + w + 8, base + 2, MUTED, q, 2)
    for i in (1, 5, 10, 15, 20, 25):
        txt(c, str(i), x0 + (i - 0.5) * w / 25, base + 42, "r", 27, MUTED, q, 0.5)
    txt(c, "policy year", x0 + w / 2, base + 88, "r", 27, MUTED, q, 0.5)
    sheen = lambda i: 0.5 + 0.5 * math.sin(math.pi * P(t, disc + i * 0.03, disc + 0.6 + i * 0.03))
    premiums(
        c,
        x0,
        base,
        w,
        k,
        a,
        shown=lambda i: out(P(t, bill + 0.3 + i * 0.05, bill + 0.9 + i * 0.05)),
        disc=lambda i: ap(t, bill + 0.8 + i * 0.05)
        * lerp(0.55, 1, max(sheen(i) * (t < disc + 1.5), P(t, disc, disc + 0.5))),
        top=io(P(t, most, most + 1.2)),
        ghost=lambda i: ap(t, num + i * 0.05, 0.6)
        * (0.13 + 0.3 * math.sin(math.pi * P(t, gua + 0.2 + i * 0.07, gua + 1.0 + i * 0.07))),
        sw=6,
    )
    # the two premiums, each by its name and its price
    for j, (n, g_, v, l, s, s1, s2) in enumerate(
        (
            ("The maximum", "Bruttobeitrag", MAX, "a year, guaranteed for 25 years", most, de, num),
            ("The bill", "Zahlbeitrag", BILL, "a year, for now", bill, zahl, num2),
        )
    ):
        y = 226 + j * 222
        f = a * ap(t, s)
        card(c, 1150, y, 674, 204, None, f, 20)
        if j:
            rect(c, 1152, y + 2, 670, 200, AMBER, f, 20, 4)
        else:
            dashbox(c, 1152, y + 2, 670, 200, AMBER, f, 20, 4)
        txt(c, n, 1188, y + 56, "s", 36, WHITE, f)
        txt(c, g_, 1788, y + 56, "s", 32, SOFT, a * ap(t, s1), 1)
        txt(c, v, 1184, y + 134, "b", 76, AMBER, a * ap(t, s2))
        g = a * ap(t, gua if j == 0 else num2 + 0.6)
        if j == 0:
            lock(c, 1200, y + 171, 22, AMBER, g)
        txt(c, l, 1224 if j == 0 else 1188, y + 178, "r", 29, SOFT, g)
    f = a * ap(t, disc)
    txt(c, "The discount", 1188, 720, "s", 36, WHITE, f)
    txt(c, f"−{eur(R)}, or {R / G:.0%}", 1788, 722, "b", 44, PURPLE, f, 1)
    # one published pair of prices, as a check on the size of the gap
    f = a * ap(t, disc + 1.0)
    card(c, 1150, 764, 674, 180, LINE, f, 20)
    txt(c, "One insurer’s published example, 2020", 1188, 812, "s", 27, WHITE, f)
    x = 1188
    for z, col, u in (
        (34, AMBER, "€18.21"),
        (27, SOFT, " a month at most,  "),
        (34, AMBER, "€8.20"),
        (27, SOFT, " to pay"),
    ):
        txt(c, u, x, 862, "b" if col == AMBER else "r", z, col, f)
        x += tw(u, "b" if col == AMBER else "r", z) + (3 if col == AMBER else 0)
    txt(c, "in the first year; €100,000 for 19 years, from age 41", 1188, 908, "r", 23, MUTED, f)


def s_why(c, t, a, t0):
    T = lambda w, d=0: at("why", w, d)
    head(c, t, a, t0, "The price", "Where the discount comes from")
    gap, hold, caut, four, nine, few, over, law, pct, term, right, as_ = (
        T("Why such", 0.2),
        T("A price that", -0.1),
        T("with caution", -0.1),
        T("For every four", -0.1),
        T("this one allows", -0.1),
        T("If fewer", -0.1),
        T("money is left", -0.1),
        T("By law", -0.1),
        T("ninety percent", -0.1),
        T("In term life", -0.1),
        T("right away", -0.1),
        T("as that", -0.1),
    )
    # the gap of the last scene, as one bar
    bx, bw, base, k = 1500, 250, 908, 0.5
    yz, yg = base - Z * k, base - G * k
    q = a * ap(t, t0 + 0.2)
    rect(c, bx, yz + 3, bw, Z * k - 3, AMBER, q, 10)
    txt(c, "the bill", bx + bw / 2, yz + 76, "s", 32, INK, q, 0.5)
    txt(c, eur(Z), bx + bw / 2, yz + 140, "b", 56, INK, q, 0.5)
    got = P(t, as_ + 0.1, as_ + 0.6)
    beat = 0.5 + 0.5 * math.sin(math.pi * P(t, gap, gap + 0.8))
    rect(c, bx, yg + 4, bw, yz - yg - 5, PURPLE, q * lerp(0.3 * beat + 0.1, 0.9, got), 10)
    txt(c, "?", bx + bw / 2, (yz + yg) / 2 + 42, "b", 118, WHITE, q * ap(t, gap) * (1 - got), 0.5)
    txt(c, "the discount", bx + bw / 2, (yz + yg) / 2 - 8, "s", 32, INK, a * got, 0.5)
    txt(c, eur(R), bx + bw / 2, (yz + yg) / 2 + 54, "b", 56, INK, a * got, 0.5)
    line(c, bx - 24, yg, bx + bw + 24, yg, AMBER, q, 5, [15, 13])
    lit = math.sin(math.pi * P(t, hold, hold + 1.6))
    lock(c, bx - 12, yg - 30, 26 * (1 + 0.25 * lit), AMBER, q)
    txt(c, f"{eur(G)} at most", bx + 14, yg - 20, "s", 34, WHITE, q)
    # over 25 years, more people may die than expected: a sketch, which makes room for the count that follows
    f = a * ap(t, hold - 0.2) * (1 - P(t, four - 0.45, four - 0.1))
    if f > 0.004:
        far = io(P(t, hold, T("years is set", 0.1)))
        sx = lambda u: 300 + 900 * u
        low = lambda u: 700 - 150 * u**1.7
        high = lambda u: low(u) - 205 * u**1.25
        us = [far * i / 30 for i in range(31)]
        area(c, [(sx(u), high(u)) for u in us], [(sx(u), low(u)) for u in us], RED, f * 0.22)
        poly(c, [(sx(u), low(u)) for u in us], RED, f, 6)
        line(c, 290, 760, 1210, 760, MUTED, f, 2)
        txt(c, "today", 300, 804, "r", 28, MUTED, f)
        txt(c, "in 25 years", 1200, 804, "r", 28, MUTED, f, 1)
        txt(c, "a sketch, not to scale", 750, 804, "r", 26, MUTED, f, 0.5)
        txt(c, "the deaths expected", 318, 742, "s", 31, RED, f * P(far, 0.3, 0.5))
        txt(c, "could be more", 1176, 478, "s", 31, RED, f * P(far, 0.9, 1), 1)
        e = io(P(t, caut - 0.6, caut + 0.3))
        poly(c, [(sx(i / 30), high(i / 30) - 62) for i in range(31)], PURPLE, f, 6, e)
        txt(c, "the deaths in the price", 318, 524, "s", 31, PURPLE, f * P(e, 0.3, 0.6))
    # the deaths expected, and the deaths that the price allows for
    PX, IX = 92, 478
    for j, (n, l, s) in enumerate(
        (("Expected", "deaths, in a large group", four), ("In the price", "for the same group", nine))
    ):
        y = 244 + j * 172
        f = a * ap(t, s)
        txt(c, n, 96, y + 62, "s", 40, WHITE, f)
        txt(c, l, 96, y + 102, "r", 27, SOFT, f)
        for i in range(4 if j == 0 else 9):
            s1 = s + (0.35 if j == 0 else 0.15) + i * (0.14 if j == 0 else 0.1)
            e = ap(t, s1, 0.35)
            extra = i > 3
            away = extra * io(P(t, over + (i - 4) * 0.09, over + 0.75 + (i - 4) * 0.09))
            col = PURPLE if extra else RED
            x = IX + i * PX
            person(
                c,
                x,
                y + 116 + 14 * (1 - e),
                92,
                col,
                a * e * (1 - 0.75 * away),
                1.0 if extra and t > few + 0.5 else 0.0,
            )
    f = a * ap(t, nine + 1.3) * (1 - P(t, over, over + 0.3))
    x1, x2 = IX + 4 * PX - 46, IX + 9 * PX - 46
    ym = 244 + 172 + 138
    poly(c, [(x1 + 4, ym - 9), (x1 + 4, ym), (x2 - 4, ym), (x2 - 4, ym - 9)], PURPLE, f, 3)
    txt(c, "the margin for caution", (x1 + x2) / 2, ym + 42, "s", 31, PURPLE, f, 0.5)
    # what is not needed for deaths is shared out
    y, h = 622, 92
    cut = x1 + 0.9 * (x2 - x1)
    for i in range(5):
        s1 = over + 0.35 + i * 0.09
        e = io(P(t, s1, s1 + 0.6))
        x = IX + (i + 4) * PX
        rect(c, x - 46 + 2, lerp(y - 130, y, e), PX - 4, h, PURPLE, a * P(e, 0, 0.3) * (1 - P(t, law, law + 0.5)), 8)
    f = a * P(t, law, law + 0.5)
    sp = 10 * io(P(t, pct, pct + 0.5))
    rect(c, x1 + 2, y, cut - x1 - 2, h, PURPLE, f, 8)
    rect(c, cut + sp, y, x2 - cut - 2, h, mix(PURPLE, MUTED, P(t, pct, pct + 0.5)), f, 8)
    txt(c, "money left over", x1 + 2, y + h + 42, "s", 31, PURPLE, a * ap(t, over + 0.7) * (1 - P(t, pct - 0.3, pct)))
    f = a * ap(t, pct)
    txt(c, "at least 90%", (x1 + cut) / 2, y + 60, "b", 44, INK, f, 0.5)
    txt(c, "goes back to the policyholders", x1 + 2, y + h + 42, "s", 31, WHITE, f)
    txt(c, "by law (MindZV, section 7)", x1 + 2, y + h + 80, "r", 26, SOFT, f)
    txt(c, "10% at most", x2 + 26, y + 30, "s", 27, SOFT, f)
    wrap(c, ("stays with", "the insurer"), x2 + 26, y + 62, "r", 25, MUTED, f, lh=1.2)
    # right away, as the discount
    f = a * ap(t, right)
    path = [(cut - 60, y - 2), (cut - 60, 588), (1392, 588), (1392, (yz + yg) / 2), (bx - 4, (yz + yg) / 2)]
    pipe(c, path, t, PURPLE, f, 7, 0.55, 8)
    f = a * ap(t, nine + 0.6)
    card(c, 96, 622, 590, 204, LINE, f, 18)
    txt(c, "Nine for four is delib’s assumption.", 126, 674, "s", 28, WHITE, f)
    wrap(
        c,
        (
            "Insurers don’t publish their margins.",
            "This one is set so that the bill comes",
            "to a bit more than half of the maximum.",
        ),
        126,
        720,
        "r",
        27,
        SOFT,
        f,
        lh=1.45,
    )


def s_rise(c, t, a, t0):
    T = lambda w, d=0: at("rise", w, d)
    head(c, t, a, t0, "The price", "What is guaranteed, and what isn’t")
    only, sets, shr, up, cov, gone, pays = (
        T("only the maximum", -0.1),
        T("The insurer sets", -0.1),
        T("If it shrinks", -0.1),
        T("the bill goes", -0.1),
        T("for the same", -0.1),
        T("And if it", -0.1),
        T("seventy-four", -0.1),
    )
    x0, w, base, k = 110, 960, 838, 0.44
    yc = base - G * k
    q = a * ap(t, t0 + 0.1)
    line(c, x0 - 8, base + 2, x0 + w + 8, base + 2, MUTED, q, 2)
    for i in (1, 5, 10, 15, 20, 25):
        txt(c, str(i), x0 + (i - 0.5) * w / 25, base + 42, "r", 27, MUTED, q, 0.5)
    txt(c, "policy year", x0 + w / 2, base + 88, "r", 27, MUTED, q, 0.5)

    # an example: the discount is cut from year 9 on, and gone from year 18
    def share(i):
        if i < 8:
            return 1.0
        if i < 17:
            s = shr + 0.2 + (i - 8) * 0.12
            return lerp(1, 1 - (1 + (i - 8) // 3) * 0.25, io(P(t, s, s + 0.7)))
        e = io(P(t, shr + 0.2 + 9 * 0.12, shr + 1.9))
        s = gone + 0.2 + (i - 17) * 0.07
        return lerp(lerp(1, 0.25, e), 0, io(P(t, s, s + 0.6)))

    wave = lambda i: math.sin(math.pi * P(t, sets + 0.3 + i * 0.07, sets + 0.9 + i * 0.07))
    hot = math.sin(math.pi * P(t, only, only + 1.4))
    premiums(c, x0, base, w, k, q, bill=lambda i: G - R * share(i), disc=lambda i: 1 + 0.9 * wave(i), sw=6 + 3 * hot)
    b = w / 25
    for i in range(25):  # every year, the insurer sets it again
        f = wave(i)
        rect(c, x0 + i * b + 2, yc + 4, b - 4, max(0, R * k * share(i) - 6), WHITE, a * 0.55 * f, 5, 3)
    f = a * ap(t, shr + 0.6)
    txt(c, "an example, not a forecast", x0 + w, yc - 24, "r", 26, LIME, f, 1)
    # what holds, and what doesn't
    f = a * ap(t, t0 + 0.3)
    card(c, 1150, 226, 674, 200, mix(LINE, AMBER, P(t, only, only + 0.3)), f, 20)
    lock(c, 1206, 322, 50, AMBER, f)
    txt(c, "The maximum", 1264, 296, "s", 36, WHITE, f)
    txt(c, f"{MAX} a year", 1264, 340, "r", 31, SOFT, f)
    txt(c, "guaranteed for 25 years", 1264, 384, "s", 30, AMBER, a * ap(t, only))
    lit = P(t, sets, sets + 0.3)
    f = a * ap(t, t0 + 0.4) * lerp(0.45, 1, lit)
    card(c, 1150, 446, 674, 244, mix(LINE, PURPLE, lit), f, 20)
    txt(c, "The discount", 1188, 508, "s", 36, WHITE, f)
    txt(c, "set again every year", 1188, 552, "s", 30, PURPLE, a * ap(t, sets + 0.4))
    f = a * ap(t, sets + 1.2)
    wrap(
        c,
        ("The insurer decides alone: no trustee has", "to agree, and the owner can’t object."),
        1188,
        606,
        "r",
        28,
        SOFT,
        f,
        lh=1.5,
    )
    f = a * ap(t, shr)
    card(c, 1150, 710, 674, 234, mix(LINE, AMBER, P(t, up, up + 0.3)), f, 20)
    txt(c, "The bill", 1188, 772, "s", 36, WHITE, f)
    txt(c, "can go up, for the same cover", 1188 + tw("The bill ", "s", 36) + 4, 772, "r", 30, SOFT, a * ap(t, up))
    f = a * ap(t, pays)
    txt(c, f"+{G / Z - 1:.0%}", 1184, 890, "b", 104, AMBER, f)
    x = 1184 + tw(f"+{G / Z - 1:.0%}", "b", 104) + 34
    txt(c, "if the discount goes:", x, 846, "r", 28, SOFT, f)
    txt(c, f"{eur(Z)} → {eur(G)}", x, 890, "s", 34, WHITE, f)


CSVS = [
    ("model_point_table", "who is insured, and for what"),
    ("mort_table", "chance of dying, by age"),
    ("benefit_schedule", "how the sum falls, by year"),
    ("nvg_schedule", "raising the cover later on"),
    ("lapse_table", "how many lapse, by policy year"),
    ("freq_loading_table", "the extra for paying by month"),
]
POLICY = (
    "man, 35, for 25 years",
    "the same, for a woman",
    "the same, for a smoker",
    "falls in equal steps",
    "falls like a mortgage",
    "paid up after 12 years",
    "one single premium",
    "12 years in force",
    "cover raised twice",
    "two lives, paid monthly",
    "a health surcharge",
    "without a discount",
    "from 60, for 5 years",
    "from 18, for 40 years",
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "RLV_DE_S")
    sp, da, pj, mo, four, three, life, monthly = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("Projection takes", -0.1),
        T("and projects"),
        T("Fourteen sample", -0.1),
        T("all three", -0.1),
        T("a second life", -0.1),
        T("monthly payments", -0.1),
    )
    pill(c, 470, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.72, 1, P(t, da + 0.25 + i * 0.1, da + 0.55 + i * 0.1))
        y = 226 + i * 122.8
        card(c, 96, y, 404, 104, LINE, f, 12, INK)
        txt(c, n + ".csv", 118, y + 45, "m", 25, WHITE, f)
        txt(c, l, 118, y + 81, "r", 24, MUTED, f)
        path = [(502, y + 52), (540, y + 52), (590, 585)]
        pipe(c, path, t + i * 0.13, AMBER, f * 0.9 * P(t, da + 0.25, da + 0.6), 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.72, 1, P(t, sp, sp + 0.4))
    card(c, 590, 485, 226, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 703, 569, "b", 48, WHITE, f, 0.5)
    txt(c, "reads them once", 703, 623, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.72, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(816, 585), (872, 585)], t, AMBER, f * h, 2, 0.9, 6)
    card(c, 872, 485, 248, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 996, 569, "b", 44, WHITE, f, 0.5)
    txt(c, "[point_id]", 996, 623, "m", 27, TEAL, f * h, 0.5)
    # the fourteen sample policies
    f = a * ap(t, pj + 0.5)
    pipe(c, [(1120, 585), (1166, 585)], t, TEAL, f, 2, 0.9, 6)
    for i, mp in enumerate(D["mp"]):
        s = pj + 0.6 if i == 0 else four + i * 0.06
        f = a * ap(t, s)
        x, y = 1170 + i % 2 * 334, 226 + i // 2 * 103
        rect(c, x + 1, y + 1, 318, 94, LINE, a * ap(t, t0 + 0.9 + i * 0.04) * 0.55 * (1 - P(t, s, s + 0.4)), 12, 2)
        me = i == 0
        hot = P(t, mo, mo + 0.3) * (1 - P(t, four, four + 0.4)) if me else 0
        for who, s1, s2 in (((0, 3, 4), three, life - 0.3), ((9,), life, 1e9), ((3, 9), monthly, 1e9)):
            if i in who:
                hot = max(hot, P(t, s1, s1 + 0.25) * (1 - P(t, s2, s2 + 0.3)))
        col = mix(LINE, TEAL, max(hot, 1 if me and t < four else 0.35))
        card(c, x, y, 320, 96, col, f, 12, mix(PANEL, TEAL, 0.16 * hot), 2 + hot)
        txt(c, f"[{i + 1}]", x + 18, y + 40, "M", 25, WHITE, f)
        txt(c, eur(mp["sum_assured"]), x + 302, y + 40, "b", 27, BLUE, f, 1)
        txt(c, POLICY[i], x + 18, y + 77, "r", 24, mix(SOFT, WHITE, hot), f)


def s_tariff(c, t, a, t0):
    T = lambda w, d=0: at("tariff", w, d)
    U = lambda w, d=0: at("rates", w, d)
    itself, mxm, caut, one, cost, half, ninety, left, bill = (
        T("so the model", -0.1),
        T("the maximum", -0.1),
        T("cautious death", -0.1),
        T("one percent", -0.1),
        T("and the insurer's", -0.1),
        T("Almost half", -0.1),
        T("Take ninety", -0.1),
        T("what is left", -0.1),
        T("the bill", -0.1),
    )
    proj, gone, uses, man = U("Then the", -0.1), U("is gone", -0.1), U("It uses", -0.1), U("for a man", -0.1)
    txt(c, "The model", 96, 96, "s", 28, AMBER, a)
    head(c, t, a * (1 - P(t, proj, proj + 0.25)), t0, "", "It works out both premiums")
    head(c, t, a * P(t, proj + 0.2, proj + 0.5), proj + 0.2, "", "Two sets of death rates")
    # the chance of dying, by age
    q = a * ap(t, t0 + 0.2)
    card(c, 96, 226, 800, 718, LINE, q, 20)
    txt(c, "Chance of dying in a year", 132, 282, "s", 32, WHITE, q)
    txt(c, "out of 1,000", 132, 320, "r", 26, MUTED, q)
    gx, gw, gb, K = 186, 664, 866, 52.0
    X = lambda i: gx + gw * i / 24
    Y = lambda v: gb - 1000 * v * K
    for v in range(0, 10, 2):
        line(c, gx, Y(v / 1000), gx + gw, Y(v / 1000), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, str(v), gx - 18, Y(v / 1000) + 9, "r", 25, MUTED, q, 1)
    for g in (35, 40, 45, 50, 55, 59):
        txt(c, f"age {g}" if g == 35 else str(g), X(g - 35), gb + 42, "r", 25, MUTED, q, 0.5)
    curve = {n: [(X(i), Y(v)) for i, v in enumerate(vs)] for n, vs in D["q"].items()}
    dim = lerp(1, 0.28, P(t, gone, gone + 0.5))
    e = io(P(t, caut, caut + 1.3))
    f = a * P(t, half, half + 0.5) * dim
    area(c, curve["price"], curve["mix"], PURPLE, f * 0.3)
    poly(c, curve["mix"], RED, a * P(t, half, half + 0.3) * lerp(1, 0.3, P(t, uses, uses + 0.4)), 4, 1, [10, 9])
    poly(c, curve["price"], PURPLE, a * dim, 6, e)
    poly(c, curve["man"], RED, a * P(t, uses, uses + 0.1), 7, io(P(t, uses, uses + 1.4)))
    ly = lambda j: 388 + j * 46
    f = a * P(e, 0.3, 0.6) * lerp(1, 0.5, P(t, gone, gone + 0.5))
    line(c, 214, ly(0) - 10, 256, ly(0) - 10, PURPLE, f, 6)
    txt(c, "in the price: cautious, for men and women", 272, ly(0), "s", 26, WHITE, f)
    f = a * ap(t, half + 0.2) * lerp(1, 0.5, P(t, uses, uses + 0.4))
    line(c, 214, ly(1) - 10, 256, ly(1) - 10, RED, f, 4, [10, 9])
    txt(c, "expected, for men and women", 272, ly(1), "s", 26, WHITE, f)
    f = a * ap(t, uses + 0.3)
    line(c, 214, ly(2) - 10, 256, ly(2) - 10, RED, f, 7)
    txt(c, "expected, for a man", 272, ly(2), "s", 26, WHITE, f)
    # the maximum, and the bill that is left of it
    off = 1 - P(t, proj, proj + 0.4)
    base, k, bw = 820, 0.4, 320
    x1, x2 = 960, 1504
    q = a * ap(t, mxm) * off
    line(c, 940, base + 2, 1844, base + 2, MUTED, q, 2)
    up = io(P(t, caut, caut + 1.0))
    cst = io(P(t, cost, cost + 0.9)) * S["cost"] * k
    dth, mar = S["expected"] * k * up, S["margin"] * k * up
    split = P(t, half, half + 0.5)
    f = a * off
    # two prices that no list gives, until the model fills them in
    g = a * ap(t, t0 + 0.3) * (1 - P(t, mxm, mxm + 0.4))
    for x, n in ((x1, "The maximum"), (x2, "The bill")):
        dashbox(c, x, 294, bw, base - 294, AMBER, g * 0.7, 14, 3)
        txt(c, "€ ?", x + bw / 2, 594, "b", 104, AMBER, g, 0.5)
        txt(c, n, x, base + 46, "s", 32, WHITE, g)
    txt(c, "no price list", x1, base + 92, "r", 30, SOFT, g)
    txt(c, "no price list", x2, base + 92, "r", 30, SOFT, g)
    rect(c, x1, base - cst, bw, cst, MUTED, f, 8)
    y = base - cst - dth - mar
    hot = math.sin(math.pi * P(t, half, half + 1.2))
    rect(c, x1, y, bw, dth + mar - 3, BLUE, f, 8)  # the deaths are one block until the margin is told apart
    if split:
        rect(c, x1, y, bw, mar, mix(PURPLE, WHITE, 0.25 * hot), f * split, 8)
        rect(c, x1, y + mar - 3, bw, 3, DARK, f * split)
    txt(
        c,
        "for deaths",
        x1 + bw / 2,
        base - cst - (dth + mar) / 2 + 12,
        "s",
        32,
        INK,
        f * P(up, 0.9, 1) * (1 - split),
        0.5,
    )
    g = f * split
    txt(c, "deaths expected", x1 + bw / 2, base - cst - dth / 2 - 6, "s", 29, INK, g, 0.5)
    txt(c, eur(S["expected"]), x1 + bw / 2, base - cst - dth / 2 + 38, "b", 40, INK, g, 0.5)
    txt(c, "deaths no one expects", x1 + bw / 2, y + mar / 2 - 6, "s", 27, INK, g, 0.5)
    txt(c, eur(S["margin"]), x1 + bw / 2, y + mar / 2 + 38, "b", 40, INK, g, 0.5)
    g = f * ap(t, cost + 0.6)
    txt(c, f"costs  {eur(S['cost'])}", x1 + bw / 2, base - 27, "s", 30, INK, g, 0.5)
    txt(c, "The maximum", x1, base + 46, "s", 32, WHITE, q)
    txt(c, MAX, x1, base + 106, "b", 58, AMBER, f * ap(t, cost + 0.7))
    ceil = base - G * k
    dash = a * off * ap(t, cost + 0.7)
    line(c, x1 - 14, ceil - 3, x1 + bw + 14, ceil - 3, AMBER, dash, 5, [15, 13])
    g = f * ap(t, one) * (1 - P(t, half - 0.3, half))
    pill(c, x1 + bw + 40, 500, "1% interest a year", AMBER, g, 27)
    # the right-hand bar: 90% of the margin comes off
    s0 = ninety + 0.1
    g = f * ap(t, s0)
    move = io(P(t, s0, s0 + 1.0))
    xx = lerp(x1, x2, move)
    ch, dh = S["cost"] * k, S["expected"] * k
    rest = S["margin"] * 0.1 * k
    rect(c, xx, base - ch, bw, ch, MUTED, g, 8)
    rect(c, xx, base - ch - dh, bw, dh - 3, BLUE, g, 8)
    rect(c, xx, base - ch - dh - rest, bw, rest - 3, PURPLE, g, 6)
    lift = io(P(t, T("off again", -0.3), T("off again", 0.6)))
    dy = base - ch - dh - S["margin"] * k
    rect(c, xx, dy, bw, R * k - 3, PURPLE, g * lerp(1, 0.16, lift), 8)
    dashbox(c, xx + 2, dy + 2, bw - 4, R * k - 7, PURPLE, g * lift, 8, 3)
    txt(
        c,
        "90% of the margin",
        xx + bw / 2,
        dy + R * k / 2 - 8,
        "s",
        29,
        mix(INK, WHITE, lift),
        g * P(move, 0.8, 1),
        0.5,
    )
    txt(c, f"−{eur(R)}", xx + bw / 2, dy + R * k / 2 + 38, "b", 42, mix(INK, PURPLE, lift), g * P(move, 0.8, 1), 0.5)
    g = f * ap(t, left)
    txt(c, f"{eur(S['margin'] * 0.1)} stays", x2 - 18, base - ch - dh - rest / 2 + 9, "s", 27, PURPLE, g, 1)
    txt(c, "The bill", x2, base + 46, "s", 32, WHITE, g)
    txt(c, BILL, x2, base + 106, "b", 58, AMBER, f * ap(t, bill - 0.3))
    # two sets of rates, by their names in the model
    for j, (n, l, cell, v, col, s) in enumerate(
        (
            (
                "In the price",
                ("a mix of men and women,", "with the margin for caution"),
                "mort_rate_tar(t)",
                D["q"]["price"][0],
                PURPLE,
                proj + 0.3,
            ),
            (
                "In the projection",
                ("what the insurer expects,", "for this man"),
                "mort_rate(t)",
                D["q"]["man"][0],
                RED,
                uses,
            ),
        )
    ):
        y = 226 + j * 367
        f = a * ap(t, s) * (lerp(1, 0.6, P(t, gone, gone + 0.5)) if j == 0 else 1)
        card(c, 960, y, 864, 351, col, f, 20)
        txt(c, n, 1000, y + 72, "b", 46, WHITE, f)
        txt(c, cell, 1784, y + 70, "M", 30, col, f, 1)
        wrap(c, l, 1000, y + 128, "r", 32, SOFT, f, lh=1.35)
        txt(c, f"{1000 * v:.2f}", 996, y + 302, "b", 104, col, f)
        txt(c, "of 1,000, at 35", 1000 + tw(f"{1000 * v:.2f}", "b", 104) + 22, y + 300, "r", 36, WHITE, f)


STEP = [
    ("premiums(0)", "for the whole year, in one payment", D["prem"][0], AMBER, "The premium for", 2),
    ("expenses(0)", "159.43 to set up, and 29.50 to run", -D["exp"][0], MUTED, "Setting up", 2),
    ("commissions(0)", f"2% of 25 × {G:,.2f}", -D["comm"][0], MUTED, "Commission", 2),
    ("claims(0)", "0.005249% that month × 291,000", -D["claim"][0], BLUE, "Then the claims", 2),
    ("pols_lapse(0)", "6% a year is 0.51% a month", D["lapsed"][0], PINK, "Last come", 6),
    ("pols_if(1)", "still in force, into the next month", D["pif"][1], TEAL, "And ninety-nine", 6),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 0", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    on[0] += 0.15
    won = on[:3] + [T("is about", 0.2)]  # when a step's money is added up
    for i, (n, l, v, col, _, dp) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 5 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 121
        card(c, 96, y, 1020, 106, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 146, y + 53, 23, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 146, y + 63, "s", 28, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 194, y + 47, "M", 29, WHITE, f)
        txt(c, l, 194, y + 83, "r", 25, SOFT, f)
        s = f"{'−' if v < 0 else ''}{abs(v):,.{dp}f}"
        txt(c, s, 1086, y + 69, "b", 46, SOFT if col == MUTED else col, f * (ap(t, won[i]) if i == 3 else h), 1)
    # the money of the month as a waterfall, one bar for each of the first four steps, then the total
    X, w, z, k = lambda j: 1236 + j * 122, 100, 694, 0.55
    q = a * ap(t, t0 + 0.4)
    txt(c, "Cash flow of the month", 1236, 252, "s", 28, SOFT, q)
    line(c, 1226, z, 1830, z, MUTED, q, 2)
    lv = 0.0
    for j in range(4):
        v = STEP[j][2]
        e = io(P(t, won[j], won[j] + 0.8))
        y1, y2 = z - lv * k, z - (lv + v * e) * k
        f = a * P(t, won[j], won[j] + 0.1)
        rect(c, X(j), min(y1, y2), w, max(3 * e, abs(y2 - y1)), STEP[j][3], f, 5)
        if j:
            line(c, X(j - 1) + w, y1, X(j), y1, SOFT, f * 0.7, 2)
        circ(c, X(j) + w / 2, 804, 19, STEP[j][3], f)
        txt(c, str(j + 1), X(j) + w / 2, 813, "s", 24, INK, f, 0.5)
        lv += v
    s = T("fifteen euros", 0.5)
    e = io(P(t, s, s + 0.8))
    f = a * P(t, s, s + 0.1)
    net = D["net"][0]
    rect(c, X(4), z, w, -net * k * e, WHITE, f * 0.12, 5)
    rect(c, X(4) + 1.5, z + 1.5, w - 3, max(0, -net * k * e - 3), WHITE, f, 5, 3)
    txt(c, "Net", X(4) + w / 2, 813, "s", 27, WHITE, f, 0.5)
    txt(c, f"−{-net:,.2f}", X(4) + w, z - 18, "b", 36, WHITE, f * P(e, 0.8, 1), 1)
    f = a * ap(t, on[4])
    txt(c, "Still in force", 1236, 884, "s", 28, TEAL, f)
    v = lerp(1, D["pif"][1], io(P(t, on[4], on[4] + 1.2)))
    rect(c, 1236, 902, 594, 26, INK, f, 13)
    rect(c, 1236, 902, 594 * v, 26, TEAL, f, 13)
    txt(c, f"{v:.2%}", 1830, 884, "b", 34, TEAL, f, 1)
    txt(
        c,
        "In euros, for one policy. 291,000 is the sum insured less 3%, for the exclusion in the first three years.",
        96,
        978,
        "r",
        22,
        MUTED,
        a * ap(t, on[3]),
    )


def glide(t, keys):
    """a value that passes through (time, value, speed) keys without a jolt, and holds outside them"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0, s0), (t1, v1, s1) in zip(keys, keys[1:]):
        if t < t1:
            d, u = t1 - t0, (t - t0) / (t1 - t0)
            a, b = u * u * (3 - 2 * u), u * (1 - u) ** 2
            return lerp(v0, v1, a) + d * (s0 * b - s1 * u * u * (1 - u))
    return keys[-1][1]


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Three hundred months, then nothing")
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1, s2, prem, claims = (
        T("And so it goes", 0.1),
        T("The premium comes", -0.2),
        T("Then the cover", -0.2),
        T("once a year", -0.1),
        T("and the claims", -0.1),
    )
    fin = s2 + 1.1
    s = glide(t, [(s0, 0, 0), (s1, 20, 11), (s2, 68, 15), (fin, N - 6, 0)])
    last = min(N - 1, int(s) + 7) if t > s0 else 0
    cols = [
        ("t", 166, WHITE),
        ("age", 262, SOFT),
        ("in force", 446, TEAL),
        ("premium", 620, AMBER),
        ("claims", 768, BLUE),
        ("lapses", 942, PINK),
        ("next month", 1114, TEAL),
        ("cash flow", 1258, WHITE),
    ]
    card(c, 96, 226, 1182, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1262, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1182, 630))
    hi = ap(t, fin + 0.1)
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == 0 else ap(t, T("The next month") + 0.1 + min(i - 1, 5) * 0.2))
        nxt = D["pif"][i + 1] if i + 1 < N else 0
        end, due = i == N - 1, i % 12 == 0
        if due:
            rect(c, 104, y - 50, 1166, RH, AMBER, vis * 0.2, 8)
        elif i % 2:
            rect(c, 104, y - 50, 1166, RH, (28, 44, 70), vis * 0.5, 8)
        if end:
            rect(c, 104, y - 50, 1166, RH, WHITE, a * hi * 0.12, 8)
            rect(c, 105, y - 49, 1164, RH - 2, WHITE, a * hi, 8, 3)
        row = (
            str(i),
            str(D["age"][i]),
            f"{D['pif'][i]:.6f}",
            f"{D['prem'][i]:,.2f}" if due else "0",
            f"{D['claim'][i]:,.2f}",
            f"{D['lapsed'][i]:.6f}" if D["lapsed"][i] else "0",
            f"{nxt:.6f}" if nxt else "0",
            f"{D['net'][i]:,.2f}".replace("-", "−"),
        )
        for (n, x, col), v in zip(cols, row):
            b = (end and n == "next month") or (due and n == "premium")
            txt(c, v, x, y, "M" if b or n == "next month" else "m", 25, WHITE if end and b else col, vis, 1)
    y = Y + (N - s) * RH + 52
    if y < 1000:
        hatch(c, 104, y - 46, 1166, 220, MUTED, q * 0.8)
        txt(c, "nothing after this", 687, y + 20, "s", 30, WHITE, a * hi, 0.5)
    c.restore()
    # what comes in and what goes out, month by month, up to the last month in the table
    X0, X1, Z0, K = 1384, 1812, 700, 0.34
    X = lambda m: X0 + m / N * (X1 - X0)
    f = a * ap(t, T("three hundred"))
    txt(c, "300 months", 1824, 288, "b", 66, TEAL, f, 1)
    for v in (200, 400, 600):
        line(c, X0, Z0 - v * K, X1, Z0 - v * K, LINE, q, 1.5)
        txt(c, eur(v), X0 - 12, Z0 - v * K + 8, "r", 23, MUTED, q, 1)
    line(c, X0, Z0, X1 + 8, Z0, MUTED, q, 2)
    for m in range(last + 1):
        e = ap(t, s0 - 0.5 + min(m, 7) * 0.1) if m < 8 else 1
        if m % 12 == 0:
            h = D["prem"][m] * K * (ap(t, t0 + 0.5) if m == 0 else e)
            rect(c, X(m), Z0 - h, 7, h, AMBER, q, 2)
        # the claims are drawn at the same scale
        rect(c, X(m), Z0 + 3, (X1 - X0) / N + 0.3, D["claim"][m] * K * e, BLUE, q)
    f = a * ap(t, prem)
    txt(c, "one premium a year", X1, Z0 - 3.0 * 200 * K - 46, "s", 29, AMBER, f, 1)
    f = a * ap(t, claims)
    txt(c, "claims, every month", X1, Z0 + 76, "s", 29, BLUE, f, 1)
    for g in (35, 45, 55):
        txt(c, str(g), X((g - 35) * 12), Z0 + 128, "r", 24, MUTED, q, 0.5)
    txt(c, "60", X(N), Z0 + 128, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 34, Z0 + 128, "r", 24, MUTED, q, 1)
    e = io(P(t, fin, fin + 0.5))
    if e:
        line(c, X(N) + 5, Z0 + 46, X(N) + 5, lerp(Z0 + 46, Z0 - 130, e), WHITE, a * e, 5)
        txt(c, "43% are left,", X1 - 4, Z0 + 186, "s", 29, WHITE, a * e, 1)
        txt(c, "and their cover stops", X1 - 4, Z0 + 224, "s", 29, WHITE, a * e, 1)


# A thousand policies: whole policies leave as the model's in-force count falls. Each is a claim whenever the model's
# claims add up to one more, and otherwise a lapse. Who is still there at the end runs out with the cover.
def _fates():
    fate, k, dead, cum = {}, 0, 0, 0.0
    order = np.random.default_rng(11).permutation(1000)
    for m in range(N):
        cum += D["dead"][m] * 1000
        now, nxt = round(D["pif"][m] * 1000), round((D["pif"][m + 1] if m + 1 < N else D["over"]) * 1000)
        for _ in range(now - nxt):
            d = dead < round(cum)
            dead += d
            fate[int(order[k])] = (m, "dead" if d else "lapse")
            k += 1
    for i in order[k:]:
        fate[int(i)] = (N, "end")
    return fate


FATE = _fates()
GONE = {w: [0] * (N + 2) for w in ("lapse", "dead")}  # how many have left in each way by the start of month k
for m_, w_ in FATE.values():
    if w_ in GONE:
        GONE[w_][m_ + 1] += 1
for g_ in GONE.values():
    for i_ in range(1, N + 2):
        g_[i_] += g_[i_ - 1]


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    go, lap, end, stop, fin_ = (
        T("all sold"),
        T("More than half", -0.1),
        T("Four hundred", -0.1),
        T("and simply", 0.1),
        T("Only thirty", -0.1),
    )
    mi = month_at(t, [(go, 0), (stop, N)])
    k = min(N, int(mi))
    done = P(t, stop, stop + 0.8)
    fin = P(t, fin_, fin_ + 0.6)
    for i in range(1000):
        x, y = 107 + i % 50 * 22, 251 + i // 50 * 22
        e = ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        m, w = FATE[i]
        u = clamp((mi + 8 * max(0, t - stop) - m) / (5 + 10 * mi / N)) if w != "end" else done
        if u <= 0:
            circ(c, x, y, 7.5, TEAL, a * e)
        elif w == "dead":
            circ(c, x, y, 7.5 + 4 * math.sin(math.pi * clamp(u * 0.5)) * (1 - fin) + 3.5 * fin, BLUE, a)
        elif w == "end":
            circ(c, x, y, 7.5, TEAL, a * (1 - u))
            circ(c, x, y, 6.5, TEAL, a * u * lerp(1, 0.6, fin), 2.5)
        else:
            circ(c, x, y, 7.5, mix(PINK, DIM, P(u, 0.4, 1)), a * lerp(1, 0.32, P(u, 0.4, 1)))
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(min(60, AGE + k // 12)), 1824, 146, "b", 72, WHITE, q, 1)
    lp, dd = GONE["lapse"][k], GONE["dead"][k]
    for j, (n, l, v, col, tt) in enumerate(
        (
            ("Lapsed", "stopped paying", lp, PINK, lap),
            ("In force", "still covered", 1000 - lp - dd, TEAL, end),
            ("Claims", "the policy pays", dd, BLUE, fin_),
        )
    ):
        f = a * ap(t, t0 + 0.3 + j * 0.1)
        y = 238 + j * 150
        hot = P(t, tt, tt + 0.3) * (1 - P(t, tt + 2.6, tt + 3.2) if j < 2 else 1)
        card(c, 1254, y, 570, 136, col, f, 16, mix(PANEL, col, 0.22 * hot))
        ended = j == 1 and done
        txt(c, "Reached 60" if ended else n, 1284, y + 62, "s", 38, WHITE, f)
        txt(c, "the cover simply stops" if ended else l, 1284, y + 102, "r", 27, SOFT if ended else MUTED, f)
        txt(c, f"{v:,}", 1794, y + 94, "b", 76, col, f, 1)
    X = lambda m: 170 + m / N * 1654
    Y = lambda v: 930 - v * 185
    line(c, 170, 930, 1824, 930, MUTED, q, 2)
    txt(c, "100%", 156, Y(1) + 8, "r", 22, MUTED, q, 1)
    txt(c, "0%", 156, 938, "r", 22, MUTED, q, 1)
    line(c, 170, Y(1), 1824, Y(1), LINE, q, 1.5)
    val = D["pif"] + [D["over"]]
    idx = sorted(set(range(0, k + 1, 4)) | {k})
    pts = [(X(m), Y(val[m])) for m in idx]
    area(c, pts, [(x, 930) for x, _ in pts], TEAL, a * 0.22)
    poly(c, pts, TEAL, a, 5)
    if done:
        poly(c, [(X(N), Y(val[N])), (X(N), 930)], TEAL, a, 5, done)
    else:
        circ(c, *pts[-1], 9, TEAL, q)
    for g in range(35, 61, 5):
        txt(c, str(g), X((g - 35) * 12), 966, "r", 23, MUTED, q, 0.5)
    txt(c, "Policies in force, by age", X(130), Y(0.84), "s", 28, TEAL, q)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z0, K = 210, 64.5, 424, 0.262
    X = lambda i: X0 + i * BW
    one, outw, two, over, prof, grow, four, all_ = (
        T("The first year", -0.1),
        T("outweigh", -0.1),
        T("Then, for twelve", -0.1),
        T("money is left", -0.1),
        T("But it isn't", -0.1),
        T("Claims grow", -0.1),
        T("From year", -0.1),
        T("In all", -0.1),
    )
    f = a * ap(t, two) * (1 - P(t, four, four + 0.4) * 0.5)
    rect(c, X(1), 226, 12 * BW, 486, TEAL, f * 0.13, 6)
    rect(c, X(13), 226, 12 * BW, 486, RED, a * ap(t, four) * 0.12, 6)
    for v in (500, -500, -1000):
        line(c, X0, Z0 - v * K, X(25), Z0 - v * K, LINE, q, 1.2)
        txt(c, eur(v), X0 - 14, Z0 - v * K + 8, "r", 23, MUTED, q, 1)
    line(c, X0, Z0, X(25), Z0, MUTED, q, 2)
    show = lambda i: one + 0.1 if i == 0 else two + 0.2 + (i - 1) * 0.14 if i < 13 else four + 0.1 + (i - 13) * 0.14
    glow = lambda i: math.sin(math.pi * P(t, grow + i * 0.05, grow + 0.7 + i * 0.05)) if i < 13 else 0
    for i in range(25):
        g = lambda d: out(P(t, show(i) + d, show(i) + d + 0.5))
        x, w = X(i) + 5, BW - 10
        h = YR["prem"][i] * K * out(P(t, t0 + 0.7 + i * 0.04, t0 + 1.2 + i * 0.04))
        rect(c, x, Z0 - h, w, h, AMBER, a * lerp(0.5, 1, g(0)), 5)
        v = YR["claim"][i] * K * g(0.1)
        rect(c, x, Z0, w, v, mix(BLUE, WHITE, 0.5 * glow(i)), a, 5)
        rect(c, x, Z0 + v + 2, w, YR["cost"][i] * K * g(0.25), MUTED, a, 5)
    for i in (1, 5, 10, 15, 20, 25):
        txt(c, str(i), X(i - 1) + BW / 2, 740, "r", 23, MUTED, q, 0.5)
    txt(c, "year", X0 - 14, 740, "r", 23, MUTED, q, 1)
    for l, col, x in (
        ("Premiums", AMBER, 946),
        ("Claims", BLUE, 1152),
        ("Commission and expenses", MUTED, 1318),
        ("Net", WHITE, 1738),
    ):
        rect(c, x, 146, 22, 22, col, q, 5) if col != WHITE else line(c, x - 8, 157, x + 26, 157, WHITE, q, 5)
        txt(c, l, x + 34, 167, "s", 27, WHITE, q)
    txt(c, "for each policy sold, on delib’s illustrative rates", 1824, 96, "r", 27, MUTED, q, 1)
    nt = [(X(i) + BW / 2, Z0 - YR["net"][i] * K) for i in range(25)]
    np_ = clamp(sum(clamp((t - show(i) - 0.35) / 0.1) for i in range(25)) - 1, 0, 24) / 24
    poly(c, nt, INK, a * (np_ > 0), 10, np_)
    poly(c, nt, WHITE, a, 5, np_)
    for i, (x, y) in enumerate(nt):
        if np_ * 24 >= i and t > show(i) + 0.35:
            h = P(t, four, four + 0.4) if i > 12 else P(t, two, two + 0.3) if i else 0
            circ(c, x, y, lerp(6, 8, h), mix(WHITE, RED if i > 12 else TEAL, h), a)
    # what each stretch comes to
    nets = (YR["net"][0], sum(YR["net"][1:13]), sum(YR["net"][13:]), sum(YR["net"]))
    boxes = (
        ("Year 1", "", 96, 330, outw, WHITE),
        ("Years 2 to 13", "left over, but it isn’t profit yet", 476, 440, over + 0.3, TEAL),
        ("Years 14 to 25", "claims have outgrown the premium", 966, 440, four + 1.2, RED),
        ("In all", "before interest", 1456, 368, all_, RED),
    )
    for j, ((n, l, x, w, s, col), v) in enumerate(zip(boxes, nets)):
        f = a * ap(t, s)
        card(c, x, 766, w, 178, col if j else LINE, f, 18, PANEL, 2 if j < 3 else 4)
        txt(c, n, x + 26, 812, "s", 28, SOFT, f)
        txt(c, f"{'+' if v > 0 else ''}{eur(v)}", x + 24, 878, "b", 58, col, f)
        s1 = prof if j == 1 else s + 0.3
        txt(c, l or "commission and set-up", x + 26, 920, "r", 24, SOFT, a * ap(t, s1))
        if j:
            txt(c, "=" if j == 3 else "+", x - 25, 868, "b", 40, MUTED, f, 0.5)


def s_pair(c, t, a, t0):
    T = lambda w, d=0: at("pair", w, d)
    head(c, t, a, t0, "The results", "One price for both")
    wom, law, equal, cent, half, left, price, both = (
        T("for a woman", -0.1),
        T("Since the end", -0.1),
        T("is equal", -0.1),
        T("to the cent", -0.1),
        T("But at every", -0.1),
        T("and the insurer", -0.1),
        T("The price is", -0.1),
        T("for a mix", -0.1),
    )
    txt(c, "the rule for new policies since 21 December 2012", 1824, 168, "r", 31, SOFT, a * ap(t, law), 1)
    K, Z0, BW = 0.0232, 690, 128
    for j, (n, d, q_) in enumerate(
        (("A man of 35", D["man"], D["claims_of"][0]), ("A woman of 35", D["woman"], D["claims_of"][1]))
    ):
        x = 96 + j * 876
        s = t0 + 0.3 if j == 0 else wom
        f = a * ap(t, s)
        card(c, x, 226, 852, 540, LINE, f, 20)
        person(c, x + 62, 298, 50, WHITE, f)
        txt(c, n, x + 104, 290, "s", 38, WHITE, f)
        # the same premium, to the cent
        g = f * (1 if j == 0 else ap(t, equal))
        u = math.sin(math.pi * P(t, cent, cent + 0.9))
        z = 42 + 5 * u
        txt(c, " a year", x + 820, 290, "r", 28, SOFT, g, 1)
        txt(c, BILL, x + 820 - tw(" a year", "r", 28), 290, "b", z, mix(AMBER, WHITE, 0.4 * u), g, 1)
        X = lambda i: x + 48 + i * 198
        line(c, x + 32, Z0, x + 820, Z0, MUTED, f, 2)
        if j:
            txt(c, "€ ?", x + 820, 290, "b", 42, AMBER, f * (1 - P(t, equal - 0.2, equal)), 1)
        # his bars stand from the start; hers follow the words
        st = [t0 + 0.5, t0 + 0.7, t0 + 0.9, t0 + 1.1] if j == 0 else [equal + 0.2, half + 1.2, left - 0.2, left + 0.5]
        if j:  # his bars, pale, until hers take their place
            lv = 0.0
            for i, v in enumerate((D["man"]["prem"], -D["man"]["claim"], -D["man"]["cost"])):
                g = f * 0.11 * (1 - P(t, st[i] + 0.5, st[i] + 1.2))
                rect(c, X(i), Z0 - max(lv, lv + v) * K, BW, abs(v) * K, WHITE, g, 6)
                lv += v
        lv = 0.0
        vals = (d["prem"], -d["claim"], -d["cost"])
        for i, (l, v, col) in enumerate(zip(("Premiums", "Claims", "Costs"), vals, (AMBER, BLUE, MUTED))):
            e = io(P(t, st[i], st[i] + 0.7))
            y1, y2 = Z0 - lv * K, Z0 - (lv + v * e) * K
            p = a * P(t, st[i], st[i] + 0.1)
            rect(c, X(i), min(y1, y2), BW, max(3 * e, abs(y2 - y1)), col, p, 6)
            if i:
                line(c, X(i - 1) + BW, y1, X(i), y1, SOFT, p * 0.7, 2)
            top = Z0 - max(lv, lv + v) * K - 14
            txt(c, eur(v), X(i) + BW / 2, top, "b", 30, SOFT if col == MUTED else col, p * P(e, 0.8, 1), 0.5)
            txt(c, l, X(i) + BW / 2, Z0 + 54, "r", 27, SOFT, f, 0.5)
            lv += v
        e = io(P(t, st[3], st[3] + 0.7))
        p = a * P(t, st[3], st[3] + 0.1)
        net = d["net"]
        col = RED if net < 0 else TEAL
        h = max(4, abs(net) * K) * e
        rect(c, X(3), Z0 - h if net > 0 else Z0, BW, h, col, p, 5)
        txt(
            c,
            f"{'+' if net > 0 else ''}{eur(net)}",
            X(3) + BW / 2,
            Z0 - (h if net > 0 else 0) - 18,
            "b",
            40,
            col,
            p * P(e, 0.8, 1),
            0.5,
        )
        txt(c, "Left over", X(3) + BW / 2, Z0 + 54, "s", 27, WHITE, f, 0.5)
    # half as likely to die
    for j, v in enumerate(D["claims_of"]):
        f = a * ap(t, half + 0.9 + j * 0.2)
        txt(c, f"{1000 * v:.0f} claims in 1,000 policies", 200 + j * 876, 330, "s", 27, BLUE, f)
    note = "Over 25 years, for each policy sold. Her premiums add up to a little more, because fewer women die."
    txt(c, note, 96, 978, "r", 22, MUTED, a * ap(t, left + 0.5))
    f = a * ap(t, price)
    card(c, 96, 788, 1728, 156, TEAL, f, 20)
    person(c, 164, 902, 64, WHITE, f)
    person(c, 226, 902, 64, WHITE, f)
    txt(c, "The price is made for half men and half women.", 290, 856, "s", 36, WHITE, f)
    txt(
        c,
        "For such a mix, this much is left over per policy, before interest, on delib’s rates:",
        290,
        904,
        "r",
        27,
        SOFT,
        a * ap(t, both),
    )
    txt(c, f"+{eur(D['mix']['net'])}", 1788, 888, "b", 64, TEAL, a * ap(t, both), 1)


def s_double(c, t, a, t0):
    T = lambda w, d=0: at("double", w, d)
    head(c, t, a, t0, "The results", "What the gap is for")
    dbl, run, loss, num, ins, disc, mxm, three, gap = (
        T("Double every", -0.1),
        T("and run", -0.1),
        T("Now that", -0.1),
        T("more than five", -0.1),
        T("But the insurer", -0.1),
        T("take the discount", -0.1),
        T("At the maximum", -0.1),
        T("over three", -0.1),
        T("That is what", -0.1),
    )
    K, Z0, BW = 0.0192, 792, 150
    cols = (
        ("As expected", "", D["mix"], t0 + 0.3),
        ("Twice the deaths", "", D["double"], dbl),
        ("Twice the deaths,", "and no discount", D["rescue"], ins),
    )
    for j, (n, l, d, s) in enumerate(cols):
        x = 96 + j * 436
        f = a * ap(t, s)
        card(
            c,
            x,
            226,
            416,
            718,
            LINE if j == 0 else RED if j == 1 and t > loss else TEAL if j == 2 and t > three else LINE,
            f,
            20,
        )
        txt(c, n, x + 30, 282, "s", 33, WHITE, f)
        txt(c, l, x + 30, 322, "s", 33, WHITE, f)
        line(c, x + 30, Z0, x + 386, Z0, MUTED, f, 2)
        xi, xo = x + 42, x + 224
        # what comes in: the bill, and the discount that the insurer could take away
        e = out(P(t, s + 0.1, s + 0.7))
        prem, gross = (D["double"]["prem"], d["gross"]) if j == 2 else (d["prem"], d["gross"])
        turn = io(P(t, disc + 0.3, disc + 1.2)) if j == 2 else 0
        h, hg = prem * K * e, gross * K * e
        rect(c, xi, Z0 - h, BW, h, AMBER, f, 7)
        beat = 0.5 + 0.5 * math.sin(math.pi * (P(t, gap, gap + 1.2))) if j == 1 else 0.5
        rect(
            c,
            xi,
            Z0 - hg,
            BW,
            hg - h - 3,
            mix(PURPLE, AMBER, turn),
            f * lerp(0.35 + 0.5 * (beat - 0.5) * 2, 1, turn),
            7,
        )
        line(c, xi - 10, Z0 - hg, xi + BW + 10, Z0 - hg, AMBER, f * P(e, 0.8, 1), 4, [12, 10])
        rect(c, xi, Z0 - hg, BW, hg, AMBER, f * P(turn, 0.5, 1), 7)  # without the discount, one bar
        g = f * P(e, 0.8, 1)
        txt(c, "the bill", xi + BW / 2, Z0 - h / 2 + 9, "s", 27, INK, g * (1 - P(turn, 0, 0.4)), 0.5)
        txt(c, "the", xi + BW / 2, Z0 - hg / 2 - 8, "s", 27, INK, g * P(turn, 0.6, 1), 0.5)
        txt(c, "maximum", xi + BW / 2, Z0 - hg / 2 + 26, "s", 27, INK, g * P(turn, 0.6, 1), 0.5)
        if j < 2:
            txt(c, "discount", xi + BW / 2, Z0 - (h + hg) / 2 + 9, "s", 25, WHITE, f * P(e, 0.8, 1), 0.5)
        # what goes out: the claims, which double, and the costs
        grow = io(P(t, run - 0.3, run + 0.9)) if j == 1 else 1
        cl = (lerp(D["mix"]["claim"], d["claim"], grow) if j == 1 else d["claim"]) * K * e
        co = d["cost"] * K * e
        rect(c, xo, Z0 - cl, BW, cl, BLUE, f, 7)
        rect(c, xo, Z0 - cl - co, BW, co - 3, MUTED, f, 7)
        txt(c, "claims", xo + BW / 2, Z0 - cl / 2 + 9, "s", 27, INK, f * P(e, 0.8, 1), 0.5)
        txt(c, "costs", xo + BW / 2, Z0 - cl - co / 2 + 7, "s", 25, INK, f * P(e, 0.8, 1), 0.5)
        txt(c, "in", xi + BW / 2, Z0 + 36, "r", 26, SOFT, f, 0.5)
        txt(c, "out", xo + BW / 2, Z0 + 36, "r", 26, SOFT, f, 0.5)
        v = d["net"]
        g = a * ap(t, (t0 + 0.9, num, three)[j])
        txt(c, f"{'+' if v > 0 else ''}{eur(v)}", x + 208, 912, "b", 66, TEAL if v > 0 else RED, g, 0.5)
    # the two settings of the model, and what is not part of delib
    x, w = 1416, 408
    f = a * ap(t, dbl)
    card(c, x, 226, w, 312, LINE, f, 20)
    txt(c, "In the model", x + 30, 282, "s", 33, WHITE, f)
    txt(c, "mort_be_factor = 2", x + 30, 346, "M", 29, RED, f)
    txt(c, "twice the expected deaths", x + 30, 386, "r", 27, SOFT, f)
    g = a * ap(t, disc)
    txt(c, "decl_scale = 0", x + 30, 460, "M", 29, PURPLE, g)
    txt(c, "no discount is declared", x + 30, 500, "r", 27, SOFT, g)
    wrap(
        c,
        (
            "Each total is what is left",
            "per policy, for half men and",
            "half women, over 25 years,",
            "before interest.",
        ),
        x + 30,
        614,
        "r",
        27,
        SOFT,
        a * ap(t, t0 + 0.5),
        lh=1.4,
    )
    wrap(
        c,
        ("Not part of delib: runs made", "for this video, with as many", "lapses as before."),
        x + 30,
        808,
        "r",
        26,
        LIME,
        a * ap(t, dbl + 0.4),
        lh=1.4,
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
            ("RLV_DE_S", "the model", "the model"),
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
    txt(c, "delib/products/risikolebensversicherung", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "rise"), ("The model", "model", "repeat"), ("The results", "thousand", "double")],
)
