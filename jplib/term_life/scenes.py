"""Term Life in Japan explainer: the product, and the Term_JP_S model of jplib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold={"renewal": 0.6, "boundary": 0.8})
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, blue the sum assured and the claims that pay it, red the cost of
# the risk, teal policies in force, pink lapses, purple a renewal and those who decline it, grey commission and
# expenses.
D = film.data
N, TM, SA, FEE = D["n"], D["term"], D["sa"], D["fee"]  # 600 months, 120 to a term, 10,000,000 yen, 248 yen
AGE = D["age"][0]
L = D["ladder"]  # the monthly premium of each of the five terms
ENDS = [TM * k - 1 for k in range(1, 5)]  # the last month of each term that renews: 119, 239, 359, 479
# by policy year, a month: the premium, and the cost of the risk, which is the claim rate x the sum assured
PM, RISK = D["pm"][::12], [q * SA for q in D["qm"][::12]]
YR = dict(D["year"])
YR["cost"] = [a + b + e for a, b, e in zip(YR["comm"], YR["exp"], YR["claimexp"])]

yen = lambda v, d=0: f"{'−' if v < 0 else ''}¥{abs(v):,.{d}f}"


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def dashbox(c, x, y, w, h, col, a, r=14, sw=3):
    if a > 0.004:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, [14, 11]))


def again(c, x, y, r, a, p=1.0, col=PURPLE, w=None):
    """a circular arrow, the sign of a renewal, which winds itself up as p goes from 0 to 1"""
    if a < 0.004 or p <= 0:
        return
    w = w or r * 0.24
    a0, sweep = -50 - 200 * (1 - p), 285 * p
    c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), a0, sweep, False, pt(col, a, w, True))
    an = math.radians(a0 + sweep)
    hx, hy, d, s = x + r * math.cos(an), y + r * math.sin(an), an + math.pi / 2, r * 0.62
    q = skia.Path()
    q.moveTo(hx + s * math.cos(d), hy + s * math.sin(d))
    q.lineTo(hx + s * 0.72 * math.cos(an), hy + s * 0.72 * math.sin(an))
    q.lineTo(hx - s * 0.72 * math.cos(an), hy - s * 0.72 * math.sin(an))
    q.close()
    c.drawPath(q, pt(col, a))


def span(c, x0, x1, y, col, a, w=3):
    """a dimension line, with a tick at each end"""
    line(c, x0, y, x1, y, col, a, w)
    line(c, x0, y - 10, x0, y + 10, col, a, w)
    line(c, x1, y - 10, x1, y + 10, col, a, w)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    x0, y0, k, pw, gap = 1052, 846, 436 / L[4], 14.6, 11
    X = lambda i: x0 + i * pw + i // 10 * gap
    first, more, fifty = T("a ten-year", 0.05), T("can last", -0.15), T("fifty years")
    ends = X(9) + pw - 3, X(49) + pw - 3
    for j in range(5):
        s = first if j == 0 else more + (j - 1) * 0.36
        e = io(P(t, s, s + 0.7))
        w = 10 * pw - 3
        rect(c, X(10 * j), 226, w * e, 104, BLUE, a * 0.9, 12)
        txt(c, "¥10m", X(10 * j) + w / 2, 293, "b", 42, INK, a * P(e, 0.7, 1), 0.5)
        for i in range(10 * j, 10 * j + 10):
            b = s + i % 10 * 0.05
            h = PM[i] * k * out(P(t, b, b + 0.5))
            rect(c, X(i), y0 - h, pw - 3, h, AMBER, a, min(4, h / 2))
        if j:
            again(c, X(10 * j) + w / 2, y0 - L[j] * k - 36, 18, a * ap(t, s + 0.3, 0.3), io(P(t, s + 0.3, s + 1.0)))
    f = a * ap(t, first + 0.3)
    txt(c, "Coverage", x0, 200, "s", 34, BLUE, f)
    txt(c, "Premium", x0, 798, "s", 34, AMBER, f)
    e = io(P(t, more, more + 1.5))
    span(c, x0, lerp(*ends, e), 882, SOFT, f)
    m = lerp((x0 + ends[0]) / 2, (x0 + ends[1]) / 2, e)
    g = P(t, fifty - 0.3, fifty)
    txt(c, "10 years", m, 934, "s", 36, WHITE, f * (1 - g), 0.5)
    txt(c, "50 years", m, 934, "s", 36, WHITE, f * g, 0.5)
    v = ap(t, 0.3, 0.8)
    txt(c, "Japan", 104, 208 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Term", "Life")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 92, 420 + i * 214 + 30 * (1 - v), "b", 226, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 742 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "jplib · Term_JP_S", 104, 820 + 20 * (1 - v), "m", 32, MUTED, a * v)


STATES = [  # the closed list of severe disabilities in the policy conditions, see [S1] in jplib's sources.md
    ("1", "Sight, in both eyes"),
    ("2", "Speech, or the ability to chew"),
    ("3", "Brain or mind: constant care for life"),
    ("4", "Inner organs: constant care for life"),
    ("5", "Both arms, or both hands"),
    ("6", "Both legs, or both feet"),
    ("7, 8", "One arm and one leg"),
]


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Death, or severe disability")
    die, pays, sev, both, same, once, ends, nei, back, cash = (
        T("dies"),
        T("the policy pays", 0.3),
        T("A severe", -0.1),
        T("the sight", -0.1),
        T("pays the same", -0.1),
        T("it pays once"),
        T("the policy ends", -0.1),
        T("If neither", -0.1),
        T("nothing comes"),
        T("There is no"),
    )
    for r, (name, last, t1, t2, tp, who, why) in enumerate(
        (
            ("If the insured person dies", 6, t0 + 0.4, die + 0.4, pays, "to the beneficiary", "dies in year 6"),
            (
                "If they become severely disabled",
                4,
                sev,
                sev + 0.9,
                same,
                "to the insured person",
                "disabled in year 4",
            ),
            ("If neither happens", 10, nei, back - 0.1, back, "", ""),
        )
    ):
        y = 226 + r * 246
        f = a * ap(t, t0 + 0.2) * lerp(0.38 if r else 1, 1, P(t, t1 - 0.2, t1 + 0.2))
        card(c, 96, y, 944, 226, (BLUE if r < 2 else SOFT) if t > tp else LINE, f, 20)
        txt(c, name, 130, y + 54, "s", 32, WHITE, f)
        s, yb = P(t, t1, t2) * last, y + 176
        for i in range(10):
            x = 130 + i * 50
            rect(c, x, yb - 62, 39, 62, DIM, f * 0.28 * (1 - 0.7 * P(t, ends, ends + 0.3) if r < 2 else 1), 6)
            e = out(clamp(s - i))
            rect(c, x, yb - 62 * e, 39, 62 * e, AMBER, f, 6)
            txt(c, str(i + 1), x + 19, yb + 31, "r", 22, MUTED, f, 0.5)
        if r < 2:
            x = 130 + (last - 1) * 50 + 19
            e = a * ap(t, t2 - 0.1)
            line(c, x, yb - 84, x, yb - 68, RED, e, 4)
            circ(c, x, yb - 92, 9, RED, e)
            txt(c, why, x + 20, yb - 83, "s", 25, RED, e)
            g = a * ap(t, ends)
            txt(c, "policy ends", 130 + last * 50 + (10 - last) * 25 - 6, yb - 22, "s", 26, WHITE, g, 0.5)
            e = ap(t, tp, 0.6)
            hot = 0.5 * math.sin(math.pi * P(t, once, once + 0.8))
            rect(c, 676, y + 34 + 158 * (1 - e), 330, 158 * e, mix(BLUE, WHITE, hot), a, 14)
            txt(c, "¥10,000,000", 841, y + 112, "b", 48, INK, a * P(e, 0.6, 1), 0.5)
            txt(c, who, 841, y + 154, "s", 27, INK, a * P(e, 0.7, 1), 0.5)
        else:
            e = a * ap(t, back)
            dashbox(c, 676, y + 34, 330, 158, SOFT, e)
            txt(c, "¥0", 841, y + 112, "b", 56, WHITE, e, 0.5)
            txt(c, "nothing comes back", 841, y + 154, "r", 27, SOFT, e, 0.5)
    f = a * ap(t, sev + 0.3)
    x = 1080
    card(c, x, 226, 744, 472, LINE, f, 20)
    txt(c, "What counts as a severe disability", x + 36, 280, "s", 32, WHITE, f)
    txt(c, "a closed list of eight permanent losses", x + 36, 318, "r", 26, SOFT, f)
    for i, (n, s) in enumerate(STATES):
        g = a * ap(t, sev + 0.5 + i * 0.09)
        h = P(t, both, both + 0.3) * (1 - P(t, same + 0.2, same + 0.7)) if i == 0 else 0
        y = 346 + i * 47
        rect(c, x + 22, y, 700, 42, RED, g * 0.28 * h, 8)
        txt(c, n, x + 76, y + 31, "s", 27, mix(RED, WHITE, h), g, 0.5)
        txt(c, s, x + 124, y + 31, "r", 27, WHITE, g)
    f = a * ap(t, cash)
    card(c, x, 718, 744, 226, LINE, f, 20)
    cross(c, x + 74, 831, 21, SOFT, f, P(t, cash + 0.2, cash + 0.7), 7)
    txt(c, "No cash value", x + 130, 826, "b", 46, WHITE, f)
    txt(c, "It pays for the risk, and nothing is saved up.", x + 130, 872, "r", 28, SOFT, f)


def s_level(c, t, a, t0):
    T = lambda w, d=0: at("level", w, d)
    head(c, t, a, t0, "What it costs", "A small, level premium")
    q = a * ap(t, t0 + 0.2)
    amt, card_, flat, rate, stay, climb = (
        T("nine hundred", -0.1),
        T("a price from"),
        T("That is"),
        T("plus a rate"),
        T("It stays"),
        T("while the"),
    )
    y0, k = 888, 0.55
    # the coverage and one month's premium, as two squares to scale
    S, go, g = 590, io(P(t, flat - 0.1, flat + 0.9)), 1 - P(t, flat - 0.1, flat + 0.5)
    rect(c, 96, 262, S, S, BLUE, q * 0.92 * g, 10)
    txt(c, "¥10,000,000", 96 + S / 2, 560, "b", 84, INK, q * g, 0.5)
    txt(c, "of coverage", 96 + S / 2, 612, "s", 38, INK, q * g, 0.5)
    s = S * math.sqrt(L[0] / SA)
    f = a * ap(t, amt)
    sx, sy = 96 + S + 46, 262 + S - s
    circ(c, sx + s / 2, sy + s / 2, 24 + 5 * math.sin(t * 5), AMBER, f * g, 3)
    line(c, sx + s / 2, sy - 30, sx + s / 2, 770, AMBER, f * g, 3)
    line(c, sx + s / 2, 770, 800, 770, AMBER, f * g, 3)
    txt(c, "¥974, to the same scale", 816, 781, "s", 34, AMBER, f * g)
    g = 1 - P(t, stay - 0.3, stay)
    txt(c, "¥974", 804, 500, "b", 230, AMBER, f * g)
    txt(c, "a month", 818, 576, "s", 60, WHITE, f * g)
    txt(c, "Man, aged 30", 1400, 424, "s", 36, WHITE, f * g)
    txt(c, "10-year term", 1400, 474, "r", 34, SOFT, f * g)
    txt(c, "¥10,000,000 of coverage", 1400, 522, "r", 34, SOFT, f * g)
    pill(c, 816, 622, "from a published rate card", TEAL, a * ap(t, card_) * g, 30)
    # the small square grows into the premium's two parts
    x, w, hf, hr = 110, 190, FEE * k, (L[0] - FEE) * k
    if go > 0:
        xx, ww = lerp(sx, x, go), lerp(s, w, go)
        yy, hh = lerp(sy, y0 - hf - hr, go), lerp(s, hf + hr, go)
        rect(c, xx, yy, ww, hh, AMBER, a, lerp(1, 8, go))
        e = P(t, flat + 0.6, flat + 1.0)
        rect(c, x, y0 - hf + 2, w, hf - 2, mix(AMBER, INK, 0.3), a * e, 8)
        rect(c, x, y0 - hf - 2, w, 4, INK, a * e)
        line(c, x - 14, y0 + 4, x + w + 14, y0 + 4, MUTED, a * go, 2)
    else:
        rect(c, sx, sy, s, s, AMBER, f, 1)
    f = a * ap(t, T("flat fee"))
    txt(c, "¥248", x + w / 2, y0 - hf / 2 + 16, "b", 46, INK, f, 0.5)
    txt(c, "Flat fee", x + w + 34, y0 - hf / 2 - 12, "s", 36, WHITE, f)
    txt(c, "the same at every age", x + w + 34, y0 - hf / 2 + 30, "r", 28, SOFT, f)
    f = a * ap(t, rate)
    yy = y0 - hf - hr / 2
    txt(c, "¥726", x + w / 2, yy + 16, "b", 46, INK, f, 0.5)
    txt(c, "Coverage", x + w + 34, yy - 32, "s", 36, WHITE, f)
    txt(c, "¥363 for each", x + w + 34, yy + 10, "r", 28, SOFT, f)
    txt(c, "¥5,000,000", x + w + 34, yy + 46, "r", 28, SOFT, f)
    txt(c, "¥974 a month", x, y0 - hf - hr - 28, "b", 50, AMBER, a * ap(t, flat + 0.9))
    # ten years of it, against the cost of the risk
    X = lambda i: 790 + i * 104
    cw, Y = 86, lambda v: y0 - v * k
    f = a * ap(t, stay)
    line(c, 780, y0 + 4, X(10) - 8, y0 + 4, MUTED, f, 2)
    e = io(P(t, stay, stay + 1.3))
    rect(c, X(0), Y(L[0]), (X(9) + cw - X(0)) * e, L[0] * k, AMBER, a * 0.2, 6)
    for i in range(10):
        r = out(P(t, climb + i * 0.13, climb + 0.6 + i * 0.13))
        v = RISK[i]
        rect(c, X(i), Y(v * r), cw, v * k * r, RED, a * 0.92, 6)
        txt(c, yen(v), X(i) + cw / 2, Y(v * r) + 38, "b", 29, INK, a * P(r, 0.5, 1), 0.5)
        txt(c, str(AGE + i), X(i) + cw / 2, 930, "r", 26, MUTED, f, 0.5)
    txt(c, "age", 760, 930, "r", 26, MUTED, f, 1)
    poly(c, [(X(0), Y(L[0])), (X(9) + cw, Y(L[0]))], AMBER, a, 6, e)
    circ(c, 800, 252, 9, AMBER, f)
    txt(c, "Premium: ¥974 a month for ten years, guaranteed", 824, 263, "s", 31, AMBER, f)
    f = a * ap(t, climb)
    circ(c, 800, 302, 9, RED, f)
    txt(c, "Cost of the risk: the month’s claim rate × ¥10,000,000", 824, 313, "s", 31, RED, f)
    txt(
        c,
        "The rest goes towards expenses and commission",
        X(0) + 24,
        Y(L[0]) + 46,
        "r",
        28,
        SOFT,
        a * ap(t, climb + 1.2),
    )


def s_renew(c, t, a, t0):
    T = lambda w, d=0: at("renew", w, d)
    head(c, t, a, t0, "How it works", "It renews by itself")
    q = a * ap(t, t0 + 0.15)
    up, ren, no, same, ten, chk = (
        T("are up", -0.3),
        T("renews by", -0.1),
        T("unless"),
        T("The coverage"),
        T("for ten more", -0.1),
        T("with no new"),
    )
    on = [t0 + 0.3, ren, T("at fifty", -0.1), T("at sixty", -0.1), T("at seventy", -0.1)]
    end = T("it ends for", -0.1)
    X = lambda j: 150 + j * 320
    y, h, w = 372, 150, 308
    line(c, X(0) - 6, y + h + 34, X(5) + 2, y + h + 34, LINE, q, 4)
    e = clamp((t - t0 - 0.3) / (up - t0 - 0.3))
    for j, s in enumerate(on):
        e = io(P(t, s, s + 0.7)) if j else io(P(t, s, up))
        dashbox(c, X(j), y, w, h, BLUE, q * 0.35 * (1 - P(e, 0.6, 1)), 16)
        rect(c, X(j), y, w * e, h, BLUE, a * 0.92, 16)
        hot = P(t, same, same + 0.3) * (1 - P(t, chk + 0.6, chk + 1.2)) if j < 2 else 0
        rect(c, X(j) + 3, y + 3, w - 6, h - 6, WHITE, a * hot, 14, 6)
        txt(c, "¥10,000,000", X(j) + w / 2, y + 78, "b", 44, INK, a * P(e, 0.7, 1), 0.5)
        txt(c, f"term {j + 1}", X(j) + w / 2, y + 116, "s", 26, INK, a * P(e, 0.7, 1), 0.5)
        line(
            c, X(0) - 6 if j == 0 else X(j) - 6, y + h + 34, X(j) - 6 + 320 * e, y + h + 34, SOFT, a * ap(t, s, 0.1), 4
        )
        if j:
            again(c, X(j) - 6, 300, 34, a * ap(t, s, 0.3), io(P(t, s, s + 0.8)))
    for j in range(6):
        circ(c, X(j) - 6, y + h + 34, 9, WHITE if 0 < j < 5 and t > on[j] else SOFT, q)
        txt(c, f"{30 + 10 * j}", X(j) - 6, y + h + 82, "s", 34, SOFT, q, 0.5)
    txt(c, "age", X(0) - 42, y + h + 82, "r", 28, MUTED, q, 1)
    f = a * ap(t, end)
    rect(c, X(5) - 12, y - 12, 12, h + 52, WHITE, f, 3)
    txt(c, "ends", X(5) - 6, y - 30, "s", 34, WHITE, f, 0.5)
    # the way out
    f = a * ap(t, no)
    u = lerp(1, 0.45, P(t, same, same + 0.4))
    nx = X(1) - 6
    e = io(P(t, no, no + 0.6))
    arrow(c, nx, y + h + 98, nx, 698, PURPLE, f * u, 4, e)
    rect(c, nx - 22, 706, 44, 7, WHITE, f * u * P(e, 0.9, 1), 3)
    txt(c, "If the owner says no, it ends here", nx + 32, 668, "s", 30, WHITE, f * u)
    txt(c, "with at least two weeks’ notice", nx + 32, 706, "r", 26, SOFT, f * u)
    for i, (s, l, tt) in enumerate(
        (
            ("Same coverage", "still ten million yen", same),
            ("Ten more years", "the same term again", ten),
            ("No health check", "and no questions about health", chk),
        )
    ):
        f = a * ap(t, tt)
        x = 96 + i * 588
        card(c, x, 756, 552, 168, TEAL, f, 20)
        check(c, x + 66, 840, 22, TEAL, f, P(t, tt + 0.1, tt + 0.5), 8)
        txt(c, s, x + 122, 830, "b", 42, WHITE, f)
        txt(c, l, x + 122, 876, "r", 28, SOFT, f)


def s_ladder(c, t, a, t0):
    T = lambda w, d=0: at("ladder", w, d)
    head(c, t, a, t0, "How it works", "Each renewal resets the premium")
    q = a * ap(t, t0 + 0.2)
    X0, X1, y0, H = 216, 1824, 890, 600
    forty, fifty, sixty, seventy, times = (
        T("At forty"),
        T("At fifty"),
        T("at sixty", -0.1),
        T("at seventy", -0.1),
        T("more than twenty-four times", -0.1),
    )
    zoom = [
        (fifty - 0.4, 0),
        (fifty + 0.7, 1),
        (sixty - 0.3, 1),
        (sixty + 0.8, 2),
        (seventy - 0.5, 2),
        (seventy + 1.0, 3),
    ]
    z = month_at(t, zoom)
    top = math.exp(month_at(z, [(i, math.log(v)) for i, v in enumerate((2350, 4900, 9900, 31500))]))
    bw = (X1 - X0) / (20 + 10 * z)
    Y = lambda v: y0 - v / top * H
    X = lambda i: X0 + i * bw
    n = month_at(
        t,
        [(t0 + 0.2, 0), (T("for the age"), 10), (forty, 10), (forty + 1.2, 20), (fifty, 20), (fifty + 1.1, 30)]
        + [(sixty, 30), (sixty + 1.1, 40), (seventy, 40), (seventy + 1.5, 50)],
    )
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(0, 210, X1 + 4, 780))
    tt = [t0 + 0.9, forty + 0.5, fifty + 0.6, sixty + 0.6, seventy + 0.8]
    labels = [
        (X(10 * j + (5 if j < 4 else 4.3)), Y(L[j]) - (34 if j == 3 else 24), P(t, tt[j], tt[j] + 0.35))
        for j in range(5)
    ]
    for st in (500, 1000, 2000, 5000, 10000):  # gridlines for the step that suits the zoom, broken behind the labels
        sp = st / top * H
        al = clamp((sp - 96) / 24) * (1 - clamp((sp - 230) / 60))
        v = st
        while al > 0 and Y(v) > 300:
            x = X0
            for lx, ly, f in labels:
                if f > 0 and ly - 46 < Y(v) < ly + 12:
                    line(c, x, Y(v), lx - 108, Y(v), LINE, q * al, 1.5)
                    line(c, lx - 108, Y(v), lx + 108, Y(v), LINE, q * al * (1 - f), 1.5)
                    x = lx + 108
            line(c, x, Y(v), X1, Y(v), LINE, q * al, 1.5)
            txt(c, yen(v), X0 - 14, Y(v) + 8, "r", 24, MUTED, q * al, 1)
            v += st
    line(c, X0, y0 + 3, X1, y0 + 3, MUTED, q, 2)
    for i in range(50):
        e = out(clamp(n - i))
        h = max(1.5, y0 - Y(PM[i])) * e
        rect(c, X(i) + bw * 0.06, y0 - h, bw * 0.88, h, AMBER, a * (0.88 if i // 10 % 2 else 1), min(6, bw * 0.1))
        if i % 10 == 0 and X(i) < X1:
            txt(c, str(AGE + i), X(i), 930, "s" if i else "r", 28, WHITE if e else MUTED, q, 0 if i == 0 else 0.5)
    txt(c, "80", X(50), 930, "r", 28, MUTED, q, 1)
    txt(c, "age", X0 - 14, 930, "r", 26, MUTED, q, 1)
    pts = [(X(i + 0.5), Y(RISK[i])) for i in range(50) if i + 0.5 <= n]
    poly(c, pts, INK, a * 0.9, 11)
    poly(c, pts, RED, a, 5)
    for j, (lx, ly, f) in enumerate(labels):
        f *= a
        txt(c, yen(L[j]), lx, ly, "b", 50, AMBER, f, 0.5)
        if j:
            up = y0 - Y(L[j]) - (y0 - Y(L[j - 1]))
            g = f * clamp((up - 60) / 40) * (1 - P(t, tt[j + 1] - 0.9, tt[j + 1] - 0.5) if j < 4 else 1)
            arrow(
                c,
                X(10 * j) - 20,
                Y(L[j - 1]) - 14,
                X(10 * j) - 20,
                Y(L[j]) + 4,
                PURPLE,
                g,
                5,
                P(t, tt[j] - 0.2, tt[j] + 0.2),
            )
            txt(c, f"×{L[j] / L[j - 1]:.2f}", X(10 * j) - 40, (Y(L[j]) + Y(L[j - 1])) / 2 + 4, "b", 38, PURPLE, g, 1)
    c.restore()
    f = a * ap(t, t0 + 1.1)
    circ(c, 226, 242, 9, AMBER, f)
    txt(c, "Monthly premium", 248, 253, "s", 30, AMBER, f)
    circ(c, 226, 288, 9, RED, f)
    txt(c, "Cost of the risk, rising every year", 248, 299, "s", 30, RED, f)
    f = a * ap(t, times)
    txt(c, "24.5 times", 248, 426, "b", 92, WHITE, f)
    txt(c, "the premium at thirty", 252, 476, "r", 34, SOFT, f)
    txt(
        c,
        "At today’s rates. Ages 30 to 50 are from a published rate card, "
        "and ages 60 and 70 are the model’s extension of it.",
        X0,
        978,
        "r",
        22,
        MUTED,
        q,
    )


def s_kinds(c, t, a, t0):
    T = lambda w, d=0: at("kinds", w, d)
    head(c, t, a, t0, "How it works", "The other kind")
    q = a * ap(t, t0 + 0.1)
    one, age, never = T("one price"), T("to a stated"), T("It never", -0.1)
    X = lambda v: 760 + (v - 30) * 20.6
    for r, (y, n, l1, l2) in enumerate(
        (
            (236, "For a number of years", "renews by itself,", "at a new premium each time"),
            (576, "To a stated age", "one level premium,", "and no renewals"),
        )
    ):
        f = q if r == 0 else a * ap(t, one - 0.2)
        f *= lerp(1, 0.55, P(t, one, one + 0.4)) if r == 0 else 1
        card(c, 96, y, 1728, 310, LINE if r == 0 else AMBER, f, 20)
        txt(c, n, 140, y + 126, "b", 46, WHITE, f)
        txt(c, l1, 140, y + 180, "r", 32, SOFT, f)
        txt(c, l2, 140, y + 222, "r", 32, SOFT, f)
        yb = y + 250
        line(c, X(30) - 6, yb + 3, X(80) + 6, yb + 3, MUTED, f, 2)
        for v in range(30, 81, 10):
            txt(c, str(v), X(v), yb + 38, "r", 26, MUTED, f, 0.5)
        if r == 0:
            for j in range(5):
                h = (16, 30, 58, 104, 178)[j]
                rect(c, X(30 + 10 * j) + 3, yb - h, 200, h, AMBER, f, 7)
                if j:
                    again(c, X(30 + 10 * j), yb - h - 34, 19, f)
        else:
            e = io(P(t, one + 0.1, age + 0.9))
            rect(c, X(30) + 3, yb - 72, (X(65) - X(30) - 6) * e, 72, AMBER, f, 7)
            g = a * ap(t, T("sixty-five", -0.1))
            rect(c, X(65) - 3, yb - 104, 7, 110, WHITE, g, 3)
            txt(c, "65", X(65), yb + 38, "s", 30, WHITE, g, 0.5)
            g = a * ap(t, never)
            txt(c, "ends here", X(65) + 22, yb - 74, "s", 32, WHITE, g)
    txt(c, "The heights of the premiums are an illustration.", 96, 938, "r", 24, MUTED, q)


CSVS = [
    ("model_point_table", "who is insured, and for how much"),
    ("mort_table", "the claim rate, by age and sex"),
    ("lapse_table", "how many lapse, by policy year"),
    ("prem_rate_table", "the published rate card"),
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Term_JP_S")
    sp, da, pj, mo, nine = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("Projection takes", -0.1),
        T("and projects"),
        T("Nine sample", -0.1),
    )
    pill(c, 484, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.12, da + 0.55 + i * 0.12))
        y = 312 + i * 136
        card(c, 96, y, 440, 106, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 46, "m", 25, WHITE, f)
        txt(c, l, 120, y + 82, "r", 24, MUTED, f)
        pipe(
            c,
            [(538, y + 53), (584, y + 53), (636, 569)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 636, 469, 250, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 761, 553, "b", 48, WHITE, f, 0.5)
    txt(c, "reads them once", 761, 607, "r", 24, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(886, 569), (952, 569)], t, AMBER, f * h, 2, 0.9, 6)
    card(c, 952, 469, 260, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1082, 553, "b", 44, WHITE, f, 0.5)
    txt(c, "[point_id]", 1082, 607, "m", 27, TEAL, f * h, 0.5)
    # the nine sample policies, each with the premiums of its terms on one scale of ages
    f = a * ap(t, pj + 0.5)
    pipe(c, [(1212, 569), (1258, 569)], t, TEAL, f, 2, 0.9, 6)
    for i, m in enumerate(D["mp"]):
        s = pj + 0.6 if i == 0 else nine + i * 0.09
        f = a * ap(t, s)
        x, y = 1258 + i % 3 * 192, 272 + i // 3 * 202
        me = i == 0
        hot = P(t, mo, mo + 0.3) * (1 - P(t, nine, nine + 0.4)) if me else 0
        card(c, x, y, 182, 190, mix(LINE, TEAL, 1 if me else 0.35), f, 12, mix(PANEL, TEAL, 0.12 * hot), 3 if me else 2)
        txt(c, f"[{m['id']}]", x + 14, y + 38, "M", 25, WHITE, f)
        txt(c, f"¥{m['sa'] / 1e6:.0f}m", x + 168, y + 38, "b", 25, BLUE, f, 1)
        txt(c, f"{'man' if m['sex'] == 'M' else 'woman'}, {m['age']}", x + 16, y + 70, "r", 22, SOFT, f)
        gx = lambda v: x + 14 + (v - 20) / 60 * 154
        line(c, x + 14, y + 150, x + 168, y + 150, MUTED, f, 1.5)
        hi = max(p for _, _, p in m["terms"])
        for k, (s0, ln, p) in enumerate(m["terms"]):
            hh = 62 * (p / hi) ** 0.5 if m["renews"] else 34
            e = P(t, mo + k * 0.35, mo + 0.5 + k * 0.35) if me else ap(t, nine + 0.3 + i * 0.09)
            rect(c, gx(s0) + 1, y + 149 - hh * e, gx(s0 + ln) - gx(s0) - 2, hh * e, AMBER, f, 2.5)
        txt(
            c,
            (
                f"to age {m['terms'][-1][0] + m['terms'][-1][1]}"
                if not m["renews"]
                else "renews" if m["boundary"] == "ceiling" else "first term only"
            ),
            x + 16,
            y + 177,
            "s",
            20,
            AMBER if not m["renews"] else PURPLE,
            f,
        )


STEP = [
    ("premiums(0)", "one month’s premium", D["prem"][0], AMBER, "The premium comes", 2),
    ("expenses(0)", "15,000 to set up, and 333.33 a month to run", -D["exp"][0], MUTED, "Setting up", 2),
    ("commissions(0)", "half of twelve premiums", -D["comm"][0], MUTED, "Commission", 2),
    ("claims(0)", "0.0045% that month × 10,000,000", -D["claim"][0], BLUE, "Then the claims", 2),
    ("pols_lapse(0)", "9% a year is 0.78% a month", D["lapsed"][0], PINK, "Last come", 6),
    ("pols_decline(0)", "those who say no: only when a term ends", D["declined"][0], PURPLE, "Last come", 0),
    ("pols_if(1)", "still in force, into the next month", D["pif"][1], TEAL, "And about ninety", 6),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 0", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    on[5] += 0.9
    for i, (n, l, v, col, _, dp) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 1020, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        u = (
            P(t, T("One rate", -0.1), T("One rate", 0.2)) * (1 - P(t, T("Times ten", -0.1), T("Times ten", 0.2)))
            if i == 3
            else 0
        )
        txt(c, l, 186, y + 73, "r", 23, SOFT, f * (1 - u))
        if u:
            txt(c, "one rate for death and severe disability", 186, y + 73, "s", 23, WHITE, f * u)
        s = f"{'−' if v < 0 else ''}{abs(v):,.{dp}f}"
        txt(c, s, 1090, y + 60, "b", 42, SOFT if col == MUTED else col, f * h, 1)
    # the money of the month as a waterfall, one bar for each of the first four steps, then the total
    X, w, z, k = lambda j: 1236 + j * 122, 100, 300, 0.0212
    q = a * ap(t, t0 + 0.4)
    txt(c, "Cash flow of the month", 1236, 252, "s", 28, SOFT, q)
    line(c, 1226, z, 1830, z, MUTED, q, 2)
    lv = 0.0
    for j in range(4):
        v = STEP[j][2]
        e = io(P(t, on[j], on[j] + 0.8))
        y1, y2 = z - lv * k, z - (lv + v * e) * k
        f = a * P(t, on[j], on[j] + 0.1)
        rect(c, X(j), min(y1, y2), w, max(3 * e, abs(y2 - y1)), STEP[j][3], f, 5)
        if j:
            line(c, X(j - 1) + w, y1, X(j), y1, SOFT, f * 0.7, 2)
        circ(c, X(j) + w / 2, 804, 19, STEP[j][3], f)
        txt(c, str(j + 1), X(j) + w / 2, 813, "s", 24, INK, f, 0.5)
        lv += v
    s = T("it comes to", 0.6)
    e = io(P(t, s, s + 0.8))
    f = a * P(t, s, s + 0.1)
    net = D["net"][0]
    rect(c, X(4), z, w, -net * k * e, WHITE, f * 0.12, 5)
    rect(c, X(4) + 1.5, z + 1.5, w - 3, max(0, -net * k * e - 3), WHITE, f, 5, 3)
    txt(c, "Net", X(4) + w / 2, 813, "s", 27, WHITE, f, 0.5)
    txt(c, f"−{-net:,.0f}", X(4) + w, z - 18, "b", 36, WHITE, f * P(e, 0.8, 1), 1)
    f = a * ap(t, on[4])
    txt(c, "Still in force", 1236, 884, "s", 28, TEAL, f)
    v = lerp(1, D["pif"][1], io(P(t, on[4], on[4] + 1.2)))
    rect(c, 1236, 902, 594, 26, INK, f, 13)
    rect(c, 1236, 902, 594 * v, 26, TEAL, f, 13)
    txt(c, f"{v:.2%}", 1830, 884, "b", 34, TEAL, f, 1)
    txt(c, "In yen, for one policy. The net includes 1.36 for handling claims.", 96, 978, "r", 22, MUTED, a * ap(t, s))


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1, bk = T("And so it goes", 0.1), T("up to age", 1.2), T("But four", 0.1)
    run = N - 7.4
    s = run * io(P(t, s0, s1)) ** 1.7 if t < bk else lerp(run, ENDS[0] - 3, io(P(t, bk, bk + 1.5)))
    last = min(N - 1, int(s) + 7) if t > s0 else 0
    cols = [
        ("t", 166, WHITE),
        ("age", 248, SOFT),
        ("in force", 412, TEAL),
        ("claims", 576, BLUE),
        ("lapses", 740, PINK),
        ("say no", 904, PURPLE),
        ("next month", 1076, TEAL),
        ("cash flow", 1252, WHITE),
    ]
    card(c, 96, 226, 1182, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1262, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1182, 630))
    hi = ap(t, bk + 1.3)
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == 0 else ap(t, T("The next month") + 0.1 + min(i - 1, 5) * 0.22))
        nxt = D["pif"][i + 1] if i + 1 < N else D["left"]
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1166, RH, (28, 44, 70), vis * 0.5, 8)
        if i == ENDS[0]:
            rect(c, 104, y - 50, 1166, RH, PURPLE, a * hi * 0.22, 8)
            rect(c, 105, y - 49, 1164, RH - 2, PURPLE, a * hi, 8, 3)
        no = D["declined"][i]
        for (n, x, col), v in zip(
            cols,
            (
                f"{i:,}",
                str(D["age"][i]),
                f"{D['pif'][i]:.6f}",
                f"{D['dead'][i]:.6f}",
                f"{D['lapsed'][i]:.6f}",
                f"{no:.6f}" if no else "0",
                f"{nxt:.6f}",
                f"{'−' if D['net'][i] < 0 else ''}{abs(D['net'][i]):,.2f}",
            ),
        ):
            big = i == ENDS[0] and n in ("say no", "next month")
            txt(
                c,
                v,
                x,
                y + 4,
                "M" if n == "next month" or big else "m",
                25,
                mix(col, WHITE, hi) if big else col,
                vis,
                1,
            )
    for i in range(3):  # what is left at the end of month i is in force at the start of month i + 1
        e = P(t, T("The next month", 0.1 + i * 0.3), T("The next month", 0.6 + i * 0.3))
        y = Y + (i - s) * RH + 52
        if y > 200:
            link = [(1084, y - 4), (1090, y - 4), (1090, y + 24), (426, y + 24), (426, y + RH - 4), (420, y + RH - 4)]
            poly(c, link, TEAL, a * 0.9, 3, e)
    c.restore()
    X = lambda i: 1404 + i / (N - 1) * 420
    F_ = lambda v: 850 - v * 400
    e = a * ap(t, s0 - 0.3)
    g = 1 - P(t, bk, bk + 0.3)
    txt(c, f"{last + 1:,}", 1824, 330, "b", 104, WHITE, e * g, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e * g, 1)
    g = a * ap(t, bk + 0.3)
    txt(c, "4 of the 600", 1824, 322, "b", 66, PURPLE, g, 1)
    txt(c, "a term ends, and the policy renews", 1824, 370, "r", 26, SOFT, g, 1)
    line(c, 1404, 850, 1824, 850, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1404, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"{v:.0%}", 1392, F_(v) + 8, "r", 22, MUTED, e, 1)
    for v in range(30, 81, 10):
        txt(c, str(v), X((v - 30) * 12), 884, "r", 23, MUTED, e, 0.5)
    lm = N - 1 if t > bk else last
    idx = sorted(set(range(0, lm, 6)) | {v for b in ENDS for v in (b, b + 1) if v <= lm} | {lm})
    pts = [(X(i), F_(D["pif"][i])) for i in idx]
    area(c, pts, [(x, 850) for x, _ in pts], TEAL, e * 0.22)
    poly(c, pts, TEAL, e, 5)
    if t < bk:
        circ(c, *pts[-1], 9, TEAL, e)
    for j, b in enumerate(ENDS):
        h = ap(t, bk + 0.5 + j * 0.2)
        y1, y2 = F_(D["pif"][b]), F_(D["pif"][b + 1])
        poly(c, [(X(b), y1), (X(b + 1), y2)], PURPLE, a * h, 7)
        again(c, X(b), y1 - 46, 17, a * h, h)
    txt(c, "age", 1824, 918, "r", 23, MUTED, e, 1)
    txt(c, "In force", X(185), F_(0.8), "s", 28, TEAL, e)


def s_renewal(c, t, a, t0):
    T = lambda w, d=0: at("renewal", w, d)
    head(c, t, a, t0, "The model", "When a term ends")
    txt(c, "Projection[1], t = 119", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    say, take, guess, new, flat, rate, dbl = (
        T("First,"),
        T("fifteen percent", -0.1),
        T("an assumption", -0.1),
        T("Then comes", -0.1),
        T("The flat fee", -0.1),
        T("The rate for"),
        T("more than doubles", -0.1),
    )
    b = ENDS[0]
    # 1 those who say no
    f = a * ap(t, t0 + 0.3)
    card(c, 96, 226, 1728, 326, mix(LINE, PURPLE, P(t, say, say + 0.3)), f, 20)
    circ(c, 150, 278, 23, PURPLE, f)
    txt(c, "1", 150, 288, "b", 30, INK, f, 0.5)
    txt(c, "Some owners say no", 192, 291, "b", 40, WHITE, f)
    txt(c, "pols_decline(119)", 1790, 288, "m", 25, PURPLE, f, 1)
    p0, p1 = D["pif"][b] - D["dead"][b] - D["lapsed"][b], D["pif"][b + 1]
    bx, bw, by = 130, 1660, 340
    rect(c, bx, by, bw, 76, INK, f, 14)
    e = io(P(t, take + 0.2, take + 1.2))
    g = P(t, take, take + 0.15)
    rect(c, bx, by, bw * p0, 76, TEAL, f * (1 - g), 14)
    rect(c, bx, by, bw * p1, 76, TEAL, a * g, 14)
    rect(c, bx + bw * p1 + 5, by + 46 * e, bw * (p0 - p1) - 5, 76, PURPLE, a * g, 14)
    txt(c, "15%", bx + bw * (p0 + p1) / 2, by + 52 + 46 * e, "b", 42, INK, a * g, 0.5)
    txt(c, f"{p0:.0%} of the policies sold", bx + 26, by + 51, "b", 36, INK, f * (1 - g))
    txt(c, f"{p1:.0%} go on to the next term", bx + 26, by + 51, "b", 36, INK, a * g)
    txt(c, "97% of the policies that leave in this month", bx, by + 126, "r", 28, SOFT, a * P(e, 0.7, 1))
    txt(c, "are those who say no", bx, by + 164, "r", 28, SOFT, a * P(e, 0.7, 1))
    f = a * ap(t, T("Insurers do"))
    h = P(t, guess, guess + 0.3)
    x = 1190
    card(c, x, by + 106, 600, 78, mix(LINE, AMBER, h), f, 12, INK, 3)
    txt(c, "decline_base = 0.15", x + 26, by + 155, "M", 29, mix(SOFT, WHITE, h), f)
    txt(c, "an assumption", x + 574, by + 154, "s", 25, mix(MUTED, AMBER, h), f, 1)
    # 2 the new premium
    f = a * ap(t, t0 + 0.45) * lerp(0.35, 1, P(t, new, new + 0.3))
    card(c, 96, 576, 1728, 368, mix(LINE, AMBER, P(t, new, new + 0.3)), f, 20)
    circ(c, 150, 628, 23, AMBER, f)
    txt(c, "2", 150, 638, "b", 30, INK, f, 0.5)
    txt(c, "The premium is set again", 192, 641, "b", 40, WHITE, f)
    txt(c, "premium_mth_pp(t)", 1790, 638, "m", 25, AMBER, f, 1)
    X, k, hh = 400, 0.62, 84
    for j, (y, s, l) in enumerate(((680, "at thirty", "t = 119"), (796, "at forty", "t = 120"))):
        f = a * ap(t, new + 0.2 if j == 0 else flat)
        txt(c, s, X - 26, y + 42, "s", 34, WHITE, f, 1)
        txt(c, l, X - 26, y + 76, "m", 23, MUTED, f, 1)
        rect(c, X, y, FEE * k, hh, mix(AMBER, INK, 0.3), f, 8)
        txt(c, "¥248", X + FEE * k / 2, y + 54, "b", 34, INK, f, 0.5)
        w = (L[j] - FEE) * k
        r = 1.0 if j == 0 else out(P(t, rate + 0.2, dbl + 0.3))
        w = w if j == 0 else lerp((L[0] - FEE) * k, w, r)
        g = f if j == 0 else a * ap(t, rate)
        rect(c, X + FEE * k + 4, y, w, hh, AMBER, g, 8)
        txt(c, f"2 × {('¥363', '¥787.50')[j]}", X + FEE * k + 4 + w / 2, y + 54, "b", 34, INK, g * P(r, 0.5, 1), 0.5)
        txt(c, yen(L[j]), X + FEE * k + w + 32, y + 60, "b", 52, AMBER, g * P(r, 0.8, 1))
    line(c, X + FEE * k + 2, 668, X + FEE * k + 2, 892, WHITE, a * ap(t, flat + 0.3), 3, [7, 8])
    f = a * ap(t, flat + 0.1)
    txt(c, "flat fee", X + FEE * k / 2, 922, "r", 26, SOFT, f, 0.5)
    txt(c, "the rate for each ¥5,000,000 of coverage", X + FEE * k + 18, 922, "r", 26, SOFT, a * ap(t, rate))
    f, x = a * ap(t, dbl), X + L[1] * k - 146
    rect(c, x, 812, 134, 52, INK, f, 26)
    txt(c, "×2.17", x + 67, 851, "b", 36, WHITE, f, 0.5)


# A thousand policies: whole policies leave as the model's in-force count falls. Each is a claim whenever the model's
# claims add up to one more, someone who says no where the month ends a term, and otherwise a lapse.
def _fates():
    fate, k, dead, cum = {}, 0, 0, 0.0
    order = np.random.default_rng(5).permutation(1000)
    for m in range(N):
        cum += D["dead"][m] * 1000
        now, nxt = round(D["pif"][m] * 1000), round((D["pif"][m + 1] if m + 1 < N else D["left"]) * 1000)
        no = round(sum(D["declined"][: m + 1]) * 1000) - round(sum(D["declined"][:m]) * 1000)
        for i in range(now - nxt):
            d = dead < round(cum)
            dead += d
            fate[int(order[k])] = (m, "dead" if d else "no" if no and i >= now - nxt - no else "lapse")
            k += 1
    for i in order[k:]:
        fate[int(i)] = (N, "end")
    return fate


FATE = _fates()
GONE = {w: [0] * (N + 2) for w in ("lapse", "no", "dead")}  # how many have left in each way by the start of month k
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
    go, aft, last, end, fin_ = (
        T("all sold"),
        T("After the first", 0.9),
        T("After the last", 0.6),
        T("At age eighty", 0.1),
        T("only about", -0.1),
    )
    mi = month_at(
        t,
        [(go, 0), (aft, TM + 1), (T("are left"), TM + 1), (last, 4 * TM + 1), (T("just fifty"), 4 * TM + 1), (end, N)],
    )
    k = min(N, int(mi))
    done = P(t, end, end + 0.8)
    fin = P(t, fin_, fin_ + 0.6)
    col_ = dict(lapse=PINK, no=PURPLE, dead=BLUE)
    for i in range(1000):
        x, y = 107 + i % 50 * 22, 251 + i // 50 * 22
        e = ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        m, w = FATE[i]
        u = clamp((mi + 8 * max(0, t - end) - m) / (5 + 10 * mi / N)) if w != "end" else done
        if u <= 0:
            circ(c, x, y, 7.5, TEAL, a * e)
        elif w == "dead":
            circ(c, x, y, 7.5 + 4 * math.sin(math.pi * clamp(u * 0.5)) * (1 - fin) + 3.5 * fin, BLUE, a)
        elif w == "end":
            circ(c, x, y, 7.5, TEAL, a * (1 - u))
            circ(c, x, y, 6.5, TEAL, a * u * lerp(1, 0.6, fin), 2.5)
        else:
            circ(c, x, y, 7.5, mix(col_[w], DIM, P(u, 0.4, 1)), a * lerp(1, 0.32, P(u, 0.4, 1)))
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(min(80, AGE + k // 12)), 1824, 146, "b", 72, WHITE, q, 1)
    lp, no, dd = (GONE[w][k] for w in ("lapse", "no", "dead"))
    left = 1000 - lp - no - dd
    for j, (n, l, v, col) in enumerate(
        (
            ("In force", "still covered", left, TEAL),
            ("Lapsed", "stopped paying", lp, PINK),
            ("Said no", "at a renewal", no, PURPLE),
            ("Claims", "paid ¥10,000,000 each", dd, BLUE),
        )
    ):
        f = a * ap(t, t0 + 0.3 + j * 0.1)
        y = 238 + j * 113
        hot = fin if j == 3 else 0
        card(c, 1254, y, 570, 101, col, f, 16, mix(PANEL, col, 0.22 * hot))
        txt(c, n, 1284, y + 46, "s", 34, WHITE, f)
        txt(
            c,
            l if j or not done else "reached 80, where it ends",
            1284,
            y + 80,
            "r",
            24,
            MUTED if j or not done else SOFT,
            f,
        )
        txt(c, f"{v:,}", 1796, y + 73, "b", 62, col, f, 1)
    X = lambda m: 170 + m / N * 1654
    Y = lambda v: 930 - v * 185
    line(c, 170, 930, 1824, 930, MUTED, q, 2)
    txt(c, "100%", 156, Y(1) + 8, "r", 22, MUTED, q, 1)
    txt(c, "0%", 156, 938, "r", 22, MUTED, q, 1)
    line(c, 170, Y(1), 1824, Y(1), LINE, q, 1.5)
    val = D["pif"] + [D["left"]]
    idx = sorted(set(range(0, k + 1, 4)) | {v for b in ENDS for v in (b, b + 1) if v <= k} | {k})
    pts = [(X(m), Y(val[m])) for m in idx]
    area(c, pts, [(x, 930) for x, _ in pts], TEAL, a * 0.22)
    poly(c, pts, TEAL, a, 5)
    for b in ENDS:
        if k > b:
            poly(c, [(X(b), Y(val[b])), (X(b + 1), Y(val[b + 1]))], PURPLE, a, 7)
            again(c, X(b), Y(val[b]) - 34, 14, a)
    circ(c, *pts[-1], 9, TEAL, q)
    for g in range(30, 81, 10):
        txt(c, str(g), X((g - 30) * 12), 966, "r", 23, MUTED, q, 0.5)
    txt(c, "Policies in force, by age", X(150), Y(0.76), "s", 28, TEAL, q)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z, K = 216, 32, 512, 0.0146
    X = lambda i: X0 + i * BW
    one, aft, sur, shr, hold, old, loss = (
        T("The first year", -0.1),
        T("After that"),
        T("It starts"),
        T("Then premiums", -0.1),
        T("while claims", -0.1),
        T("as the rest"),
        T("And the last", -0.1),
    )
    f = a * ap(t, loss)
    for j in range(5):
        g = f * ap(t, loss + j * 0.12)
        rect(c, X(10 * j + 7), 262, 3 * BW, 440, RED, g * 0.13, 6)
    line(c, X0, Z, X(50), Z, MUTED, q, 2)
    # what the first year pays for, in place of the gridlines behind it
    note = a * ap(t, one + 0.4) * (1 - P(t, sur - 0.2, sur + 0.3))
    for v in (15000, 10000, 5000, -5000, -10000, -15000, -20000, -25000, -30000):
        for x1, x2, g in ((X0, X(1) + 10, 1), (X(1) + 10, X(18), 1 - note if v < -15000 else 1), (X(18), X(50), 1)):
            line(c, x1, Z - v * K, x2, Z - v * K, LINE, q * g, 1.2)
        if v % 10000 == 0:
            txt(c, yen(v), X0 - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    show = lambda i: t0 + 0.5 if i == 0 else aft + 0.1 + (i - 1) * 0.055
    for i in range(50):
        g = lambda d: out(P(t, show(i) + d, show(i) + d + 0.5))
        x, w = X(i) + 3, BW - 6
        d2 = one - show(0) if i == 0 else 0.1
        h = YR["prem"][i] * K * g(0)
        hp = lerp(1, 0.4, P(t, hold, hold + 0.3) * (1 - P(t, loss - 0.3, loss)))
        hc = lerp(1, 0.4, P(t, shr, shr + 0.3) * (1 - P(t, hold - 0.1, hold + 0.1)))
        rect(c, x, Z - h, w, h, AMBER, a * hp, 3)
        v = YR["claim"][i] * K * g(d2)
        rect(c, x, Z, w, v, BLUE, a * hc, 3)
        rect(c, x, Z + v + 1, w, YR["cost"][i] * K * g(d2 + 0.15), MUTED, a * min(hp, hc), 3)
    for l, col, x in (
        ("Premiums", AMBER, 946),
        ("Claims", BLUE, 1152),
        ("Commission and expenses", MUTED, 1318),
        ("Net", WHITE, 1738),
    ):
        rect(c, x, 146, 22, 22, col, q, 5) if col != WHITE else line(c, x - 8, 157, x + 26, 157, WHITE, q, 5)
        txt(c, l, x + 34, 167, "s", 27, WHITE, q)
    nt = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(50)]
    np_ = clamp(sum(clamp((t - show(i) - 0.3) / 0.1) for i in range(50)) - 1, 0, 49) / 49
    for j in range(5):  # the line of each term on its own, as a renewal breaks it
        r = nt[10 * j : 10 * j + 10]
        pj = clamp((np_ * 49 - 10 * j) / 9)
        poly(c, r, INK, a * (pj > 0), 9, pj)
        poly(c, r, WHITE, a, 4, pj)
    for i, (x, y) in enumerate(nt):
        if np_ * 49 >= i:
            bad = i % 10 > 6
            h = P(t, loss, loss + 0.4) if bad else 0
            circ(c, x, y, lerp(5, 8, h), mix(WHITE, RED, h), a if i else a * ap(t, one + 1.0))
    txt(c, "¥15,000 to set up the policy", X(1) + 22, 808, "s", 30, WHITE, note)
    txt(c, "¥5,844 of commission", X(1) + 22, 850, "s", 30, WHITE, note)
    txt(c, "and the first year’s claims and upkeep,", X(1) + 22, 890, "r", 26, SOFT, note)
    txt(c, "against about ¥11,200 of premiums", X(1) + 22, 924, "r", 26, SOFT, note)
    for j in range(1, 5):
        f = a * ap(t, aft + 0.2 + j * 0.5)
        line(c, X(10 * j), 262, X(10 * j), 702, PURPLE, f * 0.8, 2.5, [7, 9])
        again(c, X(10 * j), 262, 15, f)
    f = a * ap(t, loss + 0.3)
    txt(
        c,
        "In the last three years of every term, more goes out than comes in",
        (X(1) + X(50)) / 2,
        782,
        "s",
        36,
        RED,
        f,
        0.5,
    )
    for y_ in (1, 10, 20, 30, 40, 50):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 984, "r", 23, MUTED, q, 0.5)
    txt(c, "policy year", X0 - 14, 984, "r", 23, MUTED, q, 1)
    txt(
        c,
        "Expected amounts a year for each policy sold, undiscounted",
        X(50),
        936,
        "r",
        24,
        MUTED,
        a * ap(t, aft + 1.5),
        1,
    )


def s_boundary(c, t, a, t0):
    T = lambda w, d=0: at("boundary", w, d)
    head(c, t, a, t0, "The results", "Where does the contract end?")
    q = a * ap(t, t0 + 0.2)
    X0, X1, Z, K = 236, 1290, 662, 7.4e-3
    stop, lost, cnt, earn, sett = (
        T("Stop at ten", -0.1),
        T("lost sixteen", -0.1),
        T("Count every", -0.1),
        T("it earns"),
        T("it is a single", -0.1),
    )
    X = lambda m: X0 + m / N * (X1 - X0)
    Y = lambda v: Z - v * K
    run = np.cumsum(D["net"])
    for v in range(-20000, 50001, 10000):
        line(c, X0, Y(v), X1, Y(v), LINE if v else MUTED, q, 1.2 if v else 2)
        txt(c, yen(v), X0 - 14, Y(v) + 8, "r", 23, MUTED, q, 1)
    for j in range(5):
        line(c, X(TM * j), Y(50000), X(TM * j), Y(-20000) + 10, PURPLE if j else LINE, q * (0.5 if j else 1), 2, [7, 9])
        txt(c, str(30 + 10 * j), X(TM * j), 856, "r", 24, MUTED, q, 0.5)
    txt(c, "80", X1, 856, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 34, 856, "r", 24, MUTED, q, 1)
    txt(c, "Running total of the cash flows, for each policy sold", X0, 252, "s", 30, SOFT, q)
    m = month_at(t, [(t0 + 0.4, 0), (stop + 0.8, TM), (cnt + 0.1, TM), (earn + 0.1, N)])
    idx = sorted(set(range(0, int(m), 4)) | ({int(m) - 1} if m >= 1 else set()))
    pts = [(X0, Z)] + [(X(i + 1), Y(run[i])) for i in idx]
    w10 = 1 - P(t, cnt, cnt + 0.4)
    rect(c, X(TM), 268, X1 - X(TM), 560, INK, a * 0.72 * ap(t, stop) * w10)
    txt(c, "not counted", X(TM) + 30, 320, "s", 32, MUTED, a * ap(t, stop + 0.2) * w10)
    for j in range(5):
        seg = [(x, y) for x, y in pts if X(TM * j) - 0.01 <= x <= X(TM * (j + 1)) + 0.01]
        poly(c, seg, WHITE, a, 6)
    if len(pts) > 1:
        circ(c, *pts[-1], 10, WHITE, a)
    for v, mm, tt, col in ((run[TM - 1], TM, lost, RED), (run[-1], N, earn, TEAL)):
        f = a * ap(t, tt)
        circ(c, X(mm), Y(v), 16, col, f, 5)
    # the two answers, which are model points 5 and 1
    for j, (y, n, s, l, v, col, tt) in enumerate(
        (
            (280, "The first term only", '"current_term"', "Projection[5]", run[TM - 1], RED, lost),
            (530, "Every renewal, to 80", '"ceiling"', "Projection[1]", run[-1], TEAL, earn),
        )
    ):
        f = a * ap(t, stop if j == 0 else cnt)
        h = P(t, sett, sett + 0.3)
        card(c, 1352, y, 472, 226, col, f, 20)
        txt(c, n, 1384, y + 52, "s", 32, WHITE, f)
        txt(c, yen(round(v)), 1384, y + 130, "b", 74, col, a * ap(t, tt))
        txt(c, l, 1384, y + 192, "m", 24, MUTED, f)
        txt(c, s, 1794, y + 192, "M", 24, mix(SOFT, AMBER, h), f * h, 1)
    txt(c, "contract boundary", 1352, 832, "b", 46, WHITE, a * ap(t, T("the contract boundary", -0.1)))
    f = a * ap(t, sett)
    txt(c, "the column contract_boundary", 1352, 878, "r", 27, SOFT, f)
    txt(c, "of model_point_table.csv", 1352, 914, "r", 27, SOFT, f)
    txt(c, "Undiscounted, on the model’s own assumptions.", X0, 944, "r", 24, MUTED, q)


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
            ("Term_JP_S", "the model", "the model"),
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
    txt(c, "jplib/products/term_life", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "kinds"), ("The model", "model", "renewal"), ("The results", "thousand", "boundary")],
)
