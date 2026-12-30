"""Single Premium Immediate Annuity explainer: the product, and the SPIA_US_S model of uslib."""

import math
import random

import skia

from videokit import *

film = Film(__file__, gap=dict(month=0.35))
at = film.at


def cross(c, x, y, s, col, a=1.0, w=5, p=1.0):
    e, f = clamp(p * 2), clamp(p * 2 - 1)
    line(c, x - s, y - s, lerp(x - s, x + s, e), lerp(y - s, y + s, e), col, a * (e > 0), w)
    if f > 0:
        line(c, x + s, y - s, lerp(x + s, x - s, f), lerp(y - s, y + s, f), col, a, w)


def person(c, x, y, s, col, a=1.0, dead=0.0):
    """a head and shoulders, s = height, (x, y) = centre; `dead` fades the fill and leaves an outline"""
    b = skia.Path()
    l, r, bt = x - s * 0.4, x + s * 0.4, y + s * 0.5
    b.moveTo(l, bt)
    b.lineTo(l, y + s * 0.32)
    b.cubicTo(l, y - s * 0.04, r, y - s * 0.04, r, y + s * 0.32)
    b.lineTo(r, bt)
    b.close()
    for path in (b, skia.Path.Circle(x, y - s * 0.26, s * 0.22)):
        if a > 0.004:
            c.drawPath(path, pt(col, a * lerp(1, 0.12, dead)))
            c.drawPath(path, pt(col, a * lerp(1, 0.55, dead), max(1.5, s * 0.035)))


# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal payments, lime yearly increase, blue guarantee, red death,
# purple the primary annuitant, pink the joint annuitant.
D = film.data
G, GL = D["8"], D["8L"]  # model point 8 (the couple), one value per month; GL with death rates a fifth lower
pct = lambda v, d=1: f"{100 * v:.{d}f}%"


def keyed(t, keys):
    """a value that eases through (time, value) keys"""
    v = keys[0][1]
    for (t0, m0), (t1, m1) in zip(keys, keys[1:]):
        if t >= t0:
            v = lerp(m0, m1, io(P(t, t0, t1)))
    return v


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    Y = 860
    q = a * ap(t, 0.3, 0.8)
    line(c, 1130, Y, 1830, Y, MUTED, q * 0.8, 3)
    e = io(P(t, 0.7, 2.3))
    rect(c, 1146, Y - 590 * e, 130, 590 * e, AMBER, q, 10)
    txt(c, "Premium", 1211, Y + 52, "s", 32, AMBER, q * ap(t, 1.6), 0.5)
    for k in range(12):  # payments keep coming, and fade out where the lifetime is unknown
        s = T("turns one") - 0.1 + k * 0.19
        e = out(P(t, s, s + 0.55))
        h = 118 * 1.03 ** (2.2 * k) * e
        v = 0.5 + 0.5 * math.sin(t * 2.2 - k * 0.55)
        f = q * (1 if k < 8 else (12 - k) / 5)
        rect(c, 1310 + k * 43.5, Y - h, 30, h, mix(TEAL, WHITE, 0.22 * v * P(t, s + 0.6, s + 1.4)), f, 6)
    txt(c, "Income for life", 1570, Y + 52, "s", 32, TEAL, q * ap(t, T("an income", -0.1)), 0.5)
    v = ap(t, 0.4, 0.8)
    txt(c, "Single Premium", 98, 330 + 30 * (1 - v), "b", 100, AMBER, a * v)
    for i, s in enumerate(("Immediate", "Annuity")):
        v = ap(t, 0.5 + i * 0.1, 0.8)
        txt(c, s, 96, 496 + i * 168 + 30 * (1 - v), "b", 172, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 766 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uslib · SPIA_US_S", 104, 842 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "One premium in, income out")
    cut = T("The buyer hands", -0.25)
    # life insurance and an annuity as mirror images: money in below the line, money out above it
    q = a * (1 - P(t, cut - 0.35, cut))
    X0, N, ST_ = 700, 19, 48
    XD = X0 + N * ST_ + 14
    if q > 0:
        op = T("An annuity", -0.1)
        for k, (y, n, l1, l2, s0, b) in enumerate(
            (
                (228, "Life insurance", "many premiums in,", "one payment out", t0 + 0.15, 478),
                (590, "Annuity", "one premium in,", "many payments out", op, 712),
            )
        ):
            f = q * ap(t, s0)
            card(c, 96, y, 1728, 340, BLUE if k == 0 else TEAL, f, 20)
            txt(c, n, 140, y + 130, "b", 50, WHITE, f)
            txt(c, l1, 140, y + 184, "r", 30, SOFT, f)
            txt(c, l2, 140, y + 224, "r", 30, SOFT, f)
            line(c, X0 - 90, b, 1780, b, MUTED, f, 2.5)
        for i in range(N):
            e = out(P(t, t0 + 0.4 + i * 0.045, t0 + 0.8 + i * 0.045))
            rect(c, X0 + i * ST_, 481, 32, 50 * e, AMBER, q, 5)
        d = T("when someone")
        e = out(P(t, d, d + 0.6))
        f = q * ap(t, d)
        rect(c, XD + 22, 475 - 196 * e, 74, 196 * e, BLUE, q, 8)
        e = out(P(t, op + 0.3, op + 0.9))
        rect(c, X0 - 74, 715, 58, 176 * e, AMBER, q, 8)
        r = T("it pays")
        r2 = T("as they live", 0.3)
        for i in range(N):
            s = lerp(r, r2, i / (N - 1))
            e = out(P(t, s, s + 0.35))
            rect(c, X0 + i * ST_, 709 - 56 * e, 32, 56 * e, TEAL, q, 5)
        line(c, XD, 246, XD, 550, RED, f, 4, [12, 11])
        g = q * ap(t, T("as they live"))
        line(c, XD, 608, XD, 912, RED, g, 4, [12, 11])
        txt(c, "death", XD - 18, 282, "s", 28, RED, f, 1)
        txt(c, "death", XD - 18, 880, "s", 28, RED, g, 1)
    # the annuity on its own, with the figures of the example contract
    q = a * P(t, cut, cut + 0.35)
    Y, K, BX = 590, 0.232, 430
    if q > 0:
        line(c, 96, Y, 1824, Y, MUTED, q, 2.5)
        e = out(P(t, cut + 0.1, cut + 0.8))
        gone = T("In return")
        rect(c, 108, Y - 300 * e, 234, 300 * e, AMBER, q, 12)
        txt(c, "$100,000", 225, Y - 214, "b", 44, INK, q * P(e, 0.8, 1), 0.5)
        txt(c, "Premium", 225, Y + 44, "s", 30, AMBER, q, 0.5)
        txt(c, "paid once (not to scale)", 225, Y + 80, "r", 23, SOFT, q, 0.5)
        lk = ap(t, T("gives up"))
        lock(c, 225, Y - 96, 62, INK, q * lk)
        s0 = T("and a payment")
        up = io(P(t, T("or grow"), T("three percent", 0.3)))
        for i in range(31):
            e = out(P(t, s0 + i * 0.05, s0 + 0.4 + i * 0.05))
            x = BX + i * 45
            h0 = 500 * K * e
            h = 500 * 1.03**i * K * e
            f = q * (1 if i < 25 else (31 - i) / 7)
            rect(c, x, Y - h0, 33, h0, TEAL, f, 4)
            hh = (h - h0) * up
            rect(c, x, Y - h0 - hh, 33, max(0, hh - 1.5), LIME, f * 0.9, 3)
        txt(c, "$500 a month", BX, Y - 146, "s", 30, WHITE, q * ap(t, s0 + 0.2))
        f = q * ap(t, T("by three"))
        txt(c, "+3% every year", BX + 420, 330, "b", 40, LIME, f)
        txt(c, "$903 a month in year 21", BX + 420, 372, "r", 27, SOFT, f)
        for y_ in (1, 10, 20, 30):
            txt(c, str(y_), BX + (y_ - 1) * 45 + 16, Y + 40, "r", 24, MUTED, q * ap(t, s0 + 0.4), 0.5)
        txt(
            c, "contract year, for as long as the annuitant lives", 1824, Y + 80, "r", 24, MUTED, q * ap(t, s0 + 0.4), 1
        )
        for i, (w_, n, l1, l2) in enumerate(
            (
                ("no account", "No account", "The premium is not held in", "the buyer’s name"),
                ("no cash value", "No cash value", "Nothing to withdraw", "or borrow against"),
                ("and no way", "No surrender", "At most, part of a period certain", "can be cashed in, for a charge"),
            )
        ):
            f = q * ap(t, T(w_, -0.05))
            x = 96 + i * 586
            y = 736 + 14 * (1 - ap(t, T(w_, -0.05)))
            card(c, x, y, 556, 194, RED, f, 18)
            circ(c, x + 62, y + 62, 30, RED, f * 0.18)
            cross(c, x + 62, y + 62, 13, RED, f, 6, P(t, T(w_), T(w_, 0.4)))
            txt(c, n, x + 112, y + 76, "b", 40, WHITE, f)
            txt(c, l1, x + 112, y + 122, "r", 26, SOFT, f)
            txt(c, l2, x + 112, y + 156, "r", 26, SOFT, f)


def death_ages(l, n):
    """ages at death of n people aged 65 who die exactly as the survival chances l say, first to last"""
    l = [1.0] + l
    o = []
    for i in range(n):
        u = 1 - (i + 0.5) / n
        k = next(k for k, v in enumerate(l) if v < u)
        o.append(65 + (k - 1 + (l[k - 1] - u) / (l[k - 1] - l[k])) / 12)
    return o


NP = 30
DIE, DIEL = death_ages(G["l1"], NP), death_ages(GL["l1"], NP)
MIX = list(range(NP))
random.Random(11).shuffle(MIX)  # MIX: the row each person starts in
BACK = 65 + next(k for k, v in enumerate(D["paid"]) if v >= 1e5) / 12  # the age when the payments add up to the premium
MEAN = [65 + (sum(g["l1"]) + 0.5) / 12 for g in (G, GL)]


def s_life(c, t, a, t0):
    T = lambda w, d=0: at("life", w, d)
    head(c, t, a, t0, "The risk", "How long will it pay?")
    q = a * ap(t, t0 + 0.2)
    X = lambda g: 150 + (g - 65) / 45 * 1240
    Y0, RH = 236, 22.4
    srt = [io(P(t, T("a pattern", -0.5) + r * 0.012, T("a pattern", 0.7) + r * 0.012)) for r in range(NP)]
    more = io(P(t, T("everyone lives"), T("than expected", 0.5)))
    cur = keyed(
        t,
        [
            (T("Some die", -0.1), 65),
            (T("and their payments stop", 0.7), 81),
            (T("Others live"), 85),
            (T("a hundred", 0.4), 102),
            (T("they paid"), 110),
        ],
    )
    go = t > T("Some die", -0.1)
    for g in range(65, 111, 5):
        line(c, X(g), Y0 - 6, X(g), Y0 + NP * RH, LINE, q * 0.55, 1.5)
        txt(c, str(g), X(g), 940, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X(110), 974, "r", 23, MUTED, q, 1)
    for r in range(NP):
        yy = Y0 + lerp(MIX[r], r, srt[r]) * RH + 3
        f = q * ap(t, t0 + 0.3 + MIX[r] * 0.02)
        line(c, X(65), yy + 8, X(110), yy + 8, LINE, f * 0.5 * (1 - P(t, T("a pattern", -0.5), T("a pattern"))), 1.5)
        if go:
            e = min(cur, DIE[r])
            rect(c, X(65), yy, X(e) - X(65), 16, TEAL, f * (1 if cur < DIE[r] else 0.8), 4)
        d = clamp((cur - DIE[r]) * 1.5) if go else 0
        x2 = X(lerp(DIE[r], DIEL[r], more))
        if more > 0:
            rect(c, X(DIE[r]), yy, x2 - X(DIE[r]), 16, RED, f * 0.75, 3)
        circ(c, x2, yy + 8, 8 * d, RED, f)
    f = q * ap(t, t0 + 0.5) * (1 - P(t, T("Some die", -0.3), T("Some die")))
    r = 14 * RH + Y0 + 11  # one person, no answer
    if f > 0:
        g = 87 + 17 * math.sin((t - t0) * 1.15 - 0.6)
        rect(c, X(65), r - 11, X(g) - X(65), 22, TEAL, f * 0.85, 6)
        circ(c, X(g) + 26, r, 24, INK, f)
        circ(c, X(g) + 26, r, 24, WHITE, f, 3)
        txt(c, "?", X(g) + 26, r + 12, "b", 34, WHITE, f, 0.5)
    f = q * ap(t, T("and receive"))
    line(c, X(BACK), 204, X(BACK), Y0 + NP * RH, AMBER, f, 4, [14, 11])
    txt(c, "payments add up to the premium at 78", X(BACK) + 16, 222, "s", 25, AMBER, f)
    e = P(t, T("and the insurer", -0.5), T("plan for it", 0.3))
    S = lambda g: [(X(65 + k / 12), Y0 + (1 - ([1.0] + g["l1"])[k]) * NP * RH) for k in range(0, 541, 6)]
    poly(c, S(G), WHITE, q * (1 - 0.5 * more), 5, io(e))
    poly(c, S(GL), WHITE, q * more, 5, 1, [14, 11])
    x = 1440
    f = q * ap(t, T("Some die"))
    txt(c, "30 people, all 65", x, 262, "b", 38, WHITE, f)
    rect(c, x, 292, 44, 16, TEAL, f, 4)
    txt(c, "payments, while alive", x + 60, 309, "r", 26, SOFT, f)
    circ(c, x + 34, 338, 9, RED, f)
    txt(c, "death", x + 60, 347, "r", 26, SOFT, f)
    f = q * ap(t, T("a pattern", 0.3))
    card(c, x, 392, 384, 210, WHITE, f, 18)
    txt(c, "Average age at death", x + 28, 446, "s", 27, SOFT, f)
    txt(c, f"{MEAN[0]:.0f}", x + 28, 534, "b", 84, WHITE, f)
    txt(c, "white line: share still alive", x + 28, 576, "r", 24, MUTED, f)
    f = q * ap(t, T("everyone lives"))
    card(c, x, 628, 384, 210, RED, f, 18)
    txt(c, "If people live longer", x + 28, 682, "s", 27, SOFT, f)
    txt(c, f"{MEAN[1]:.0f}", x + 28, 770, "b", 84, WHITE, f)
    txt(c, "death rates a fifth lower", x + 28, 812, "r", 24, MUTED, f)
    txt(
        c,
        "Ages at death follow the model’s survival chances, man aged 65",
        150,
        974,
        "r",
        23,
        MUTED,
        q * ap(t, T("Some die")),
    )


FORM = [
    ("Life only", "stops at death", "In the basic"),
    ("With a period certain", "10 years at least", "With a period"),
    ("With a cash refund", "the rest, in one sum", "A cash refund"),
    ("With an installment refund", "until the premium is back", "An installment"),
    ("Period certain only", "10 years, alive or not", "Or the period"),
]
FT = [sum(d["ann"]) + sum(d["refund"]) for d in D["forms"].values()]


def s_forms(c, t, a, t0):
    T = lambda w, d=0: at("forms", w, d)
    head(c, t, a, t0, "Guarantees", "If death comes early")
    q = a * ap(t, t0 + 0.2)
    X = lambda y: 610 + y * 44
    dd = T("after four")
    al = P(t, T("Usually"), T("Usually", 0.5))
    die = P(t, dd + 0.3, dd + 0.7)
    for y in range(0, 21, 5):
        txt(c, str(y), X(y), 280, "r", 24, MUTED, q, 0.5)
    txt(c, "year", X(20) + 56, 280, "r", 24, MUTED, q, 0.5)
    txt(c, "Paid in total", 1824, 280, "s", 26, MUTED, q * ap(t, T("In the basic")), 1)
    for i, (n, l, w_) in enumerate(FORM):
        s = T(w_, -0.1)
        nx = T(FORM[i + 1][2], -0.1) if i < 4 else T("Usually")
        on = P(t, s, s + 0.35)
        lit = max(lerp(0.32, 1, on) - 0.3 * P(t, nx, nx + 0.4) * (1 - al), 0.32)
        f0 = q * ap(t, t0 + 0.25 + i * 0.07)
        f = f0 * lit
        y = 296 + i * 130
        b = y + 88
        if i:
            line(c, 96, y - 8, 1824, y - 8, LINE, q * 0.8, 1.5)
        txt(c, n, 96, y + 52, "s", 35, WHITE, f)
        txt(c, l, 96, y + 90, "r", 26, SOFT, f)
        last = 10 if i == 4 else 20
        for k in range(4, last):
            rect(c, X(k) + 5, b - 58, 34, 58, TEAL, f * on * 0.34 * (1 if k < 17 else (20 - k) / 4), 5, 2)
        for k in range(4):
            e = out(P(t, dd - 1.1 + k * 0.28, dd - 0.7 + k * 0.28))
            rect(c, X(k) + 5, b - 58 * e, 34, 58 * e, TEAL, f, 5)
        yrs = {1: 6, 3: 200 / 12 - 4, 4: 6}.get(i, 0)
        for k in range(math.ceil(yrs)):
            e = out(P(t, s + 0.5 + k * 0.09, s + 0.85 + k * 0.09))
            w = 34 * min(1, yrs - k)
            rect(c, X(4 + k) + 5, b - 58 * e, w, 58 * e, BLUE, f, 5)
        if i == 2:
            e = out(P(t, T("returns the rest"), T("returns the rest", 0.5)))
            rect(c, X(4) + 5, b - 92 * e, 166, 92 * e, BLUE, f, 8)
            txt(c, "$76,000", X(4) + 88, b - 34, "b", 35, INK, f0 * P(e, 0.7, 1), 0.5)
        if i == 3:
            g = f0 * ap(t, T("the same amount"))
            x = X(4) + 5 + yrs * 22
            w = tw("the same $76,000", "b", 28) + 36
            rect(c, x - w / 2, b - 52, w, 46, INK, g, 23)
            txt(c, "the same $76,000", x, b - 19, "b", 28, BLUE, g, 0.5)
        if i == 4:
            g = f * ap(t, T("nothing after"))
            line(c, X(10) + 6, b - 74, X(10) + 6, b + 8, WHITE, g, 4)
            txt(c, "nothing after, even if alive", X(10) + 24, b - 20, "r", 26, SOFT, g)
        if i in (0, 1, 2, 3):
            g = f * on
            txt(c, "if alive", X(20) + 52, b - 20, "r", 24, TEAL, g * 0.8, 0.5)
        e = f * ap(t, s + (0.3 if i in (0,) else 1.2))
        txt(c, usd(FT[i]), 1824, y + 74, "b", 42, WHITE if FT[i] < 1e5 else AMBER, e, 1)
    line(c, X(4), 244, X(4), 940, RED, q * die, 4, [12, 11])
    f = q * die
    w = tw("dies after 4 years", "s", 26)
    rect(c, X(4) - w / 2 - 16, 200, w + 32, 44, INK, f, 10)
    rect(c, X(4) - w / 2 - 16, 200, w + 32, 44, RED, f, 10, 2.5)
    txt(c, "dies after 4 years", X(4), 231, "s", 26, WHITE, f, 0.5)
    f = q * ap(t, t0 + 0.8)
    rect(c, 1170, 128, 26, 26, TEAL, f, 5)
    txt(c, "Paid while alive", 1208, 150, "r", 27, WHITE, f)
    rect(c, 1440, 128, 26, 26, BLUE, q * ap(t, T("So buyers")), 5)
    txt(c, "Paid under the guarantee", 1478, 150, "r", 27, WHITE, q * ap(t, T("So buyers")))
    f = a * al
    txt(c, "The stronger the guarantee, the smaller the payment, usually.", 96, 980, "s", 29, WHITE, f)
    txt(c, "Here all five pay the same $500 a month, so that they compare.", 1824, 980, "r", 25, MUTED, f, 1)


def s_joint(c, t, a, t0):
    T = lambda w, d=0: at("joint", w, d)
    head(c, t, a, t0, "Two lives", "One contract for two people")
    q = a * ap(t, t0 + 0.2)
    d1, sw, dj = T("After the first", 0.3), T("But whose", -0.2), T("dies first", -0.1)
    two = P(t, sw, sw + 0.4)
    gone = (P(t, d1, d1 + 0.5) * (1 - two), P(t, dj, dj + 0.5))
    rg = (
        P(t, T("either one", -0.1), T("either one", 0.3)),
        P(t, T("either one", 0.1), T("either one", 0.5)) * (1 - P(t, T("In others"), T("In others", 0.4))),
    )
    off = 1 - P(t, T("So if"), T("So if", 0.4))
    for k, (x, n, ag, col) in enumerate(((206, "Primary", "age 65", PURPLE), (466, "Joint", "age 62", PINK))):
        f = q * ap(t, T("cover two", -0.3 + k * 0.3))
        person(c, x, 420, 180, col, f, gone[k])
        txt(c, n, x, 588, "s", 34, col, f, 0.5)
        txt(c, ag, x, 628, "r", 27, SOFT, f, 0.5)
        circ(c, x, 424, 122, RED, f * rg[k] * off, 4)
        g = f * gone[k]
        cross(c, x, 396, 32, RED, g, 9, gone[k])
    f = q * ap(t, T("But whose")) * (1 - P(t, T("So if"), T("So if", 0.3)))
    txt(c, "Whose death counts?", 336, 730, "b", 42, WHITE, f, 0.5)
    txt(c, "circled in red", 336, 778, "r", 27, RED, f * rg[0], 0.5)
    f = q * ap(t, T("So if"))
    txt(c, "The joint annuitant", 336, 726, "b", 38, WHITE, f, 0.5)
    txt(c, "dies in month 14", 336, 774, "b", 38, RED, f, 0.5)
    # first, the general case: both alive, then one, then neither
    f = q * (1 - two)
    X, Z, B = 700, 850, 440
    N1, N2, N = 11, 21, 25
    rd = io(P(t, T("often reduced", -0.1), T("reduced: here", 0.5)))
    if f > 0:
        line(c, X - 14, Z, 1824, Z, MUTED, f, 2.5)
        s0 = T("cover two", 0.2)
        for i in range(N2):
            s = lerp(s0, d1, i / N1) if i < N1 else lerp(d1 + 0.5, T("payments, often", 0.3), (i - N1) / (N2 - N1))
            e = out(P(t, s, s + 0.35))
            h = B * (1 if i < N1 else 1 - rd / 3)
            x = X + i * 45
            rect(c, x, Z - h * e, 34, h * e, TEAL, f, 5)
            hatch(c, x, Z - B, 34, (B - h) * e, RED, f * (i >= N1))
        for j, (n, l, i0, i1, s) in enumerate(
            (
                ("Both alive", "the full payment", 0, N1, s0 + 0.3),
                ("One alive", "two thirds", N1, N2, d1 + 0.5),
                ("Neither", "it ends", N2, N, T("two thirds")),
            )
        ):
            g = f * ap(t, s)
            x = X + ((i0 + i1) * 45 - 11) / 2
            txt(c, n, x, 320, "b", 38, WHITE, g, 0.5)
            txt(
                c,
                l,
                x,
                362,
                "r",
                28,
                TEAL if j < 2 else MUTED,
                g * (1 if j != 1 else ap(t, T("two thirds", -0.2))),
                0.5,
            )
        for i, s, l in ((N1, d1, "first death"), (N2, T("two thirds"), "second death")):
            g = f * ap(t, s)
            line(c, X + i * 45 - 6, 280, X + i * 45 - 6, Z, RED, g, 4, [12, 11])
            txt(c, l, X + i * 45 - 6, Z + 40, "s", 26, RED, g, 0.5)
    # then the two contracts, month by month: model points 1 and 2
    f = q * two
    K, X1 = 0.40, 700
    BW = 24
    for j, (key, n, b, s, s2, lab) in enumerate(
        (
            ("1", "Either death counts", 512, T("In some"), T("one contract", 0.2), T("three hundred")),
            ("2", "Only the primary’s death counts", 890, T("In others"), T("The other", 0.1), T("five hundred")),
        )
    ):
        g = f * ap(t, s)
        ann = D[key]["ann"]
        for k, col in ((0, PURPLE), (1, PINK)):
            person(c, X1 + 24 + k * 72, b - 250, 48, col, g)
            if k == 0 or j == 0:
                circ(c, X1 + 24 + k * 72, b - 249, 32, RED, g, 3)
        txt(c, n, X1 + 156, b - 237, "b", 38, WHITE, g)
        line(c, X1 - 8, b, X1 + 36 * BW, b, MUTED, g, 2)
        for i in range(36):
            s3 = lerp(T("So if"), dj, i / 13) if i < 13 else lerp(s2, s2 + 1.2, (i - 13) / 23)
            e = out(P(t, s3, s3 + 0.3))
            h = ann[i] * K * e
            full = D["2"]["ann"][i] * K * e
            x = X1 + i * BW
            rect(c, x, b - h, BW - 6, h, TEAL, g, 3)
            hatch(c, x, b - full, BW - 6, full - h - 1, RED, g)
        for y in range(3):
            txt(c, f"year {y + 1}", X1 + (y * 12 + 6) * BW - 3, b + 34, "r", 24, MUTED, g, 0.5)
        x = X1 + 13 * BW - 3
        line(c, x, b - 218, x, b, RED, g * ap(t, dj), 4, [12, 11])
        e = g * ap(t, lab, 0.4)
        txt(c, usd(ann[13], 2), 1824, b - 92, "b", 56, WHITE, e, 1)
        txt(c, "a month", 1824, b - 50, "r", 27, SOFT, e, 1)
    txt(
        c,
        "If the primary annuitant dies first, both contracts drop to two thirds.",
        X1,
        980,
        "r",
        26,
        SOFT,
        f * ap(t, T("The other")),
    )


CSVS = (
    ("model_point_table", "15 contracts"),
    ("mort_table", "death rates, by age and sex"),
    ("improvement_scale", "how fast those rates improve"),
    ("surr_charge_table", "charge for cashing in early"),
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "SPIA_US_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 510, 128, "built with modelx", TEAL, f, 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.15, da + 0.55 + i * 0.15))
        y = 330 + i * 130
        card(c, 96, y, 400, 106, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 45, "m", 25, WHITE, f)
        txt(c, l, 120, y + 82, "r", 24, SOFT, f)
        pipe(
            c,
            [(498, y + 53), (570, y + 53), (640, 578)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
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
    for i, (k, l1, l2) in enumerate(
        (
            (1, "Couple, life only", "joint annuitant dies in month 14"),
            (6, "One life, cash refund", "dies in month 14"),
            (8, "Couple, life only", "chances from the death rates"),
            (9, "Couple, 10 years certain", "chances from the death rates"),
        )
    ):
        s = ap(t, pj + 0.6 + i * 0.25)
        f = a * s
        y = 240 + i * 176
        pipe(c, [(1330, 578), (1390, 578), (1390, y + 80), (1450, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1450, y, 374, 160, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1476, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1476, y + 76, "s", 24, TEAL, f)
        txt(c, l2, 1476, y + 105, "r", 22, SOFT, f)
        N = 24
        k = P(t, mo, mo + 2.0) * N
        for j in range(N):
            rect(c, 1476 + j * 13.6, y + 122, 9.5, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)


M0 = 240
IN, L1, L2, LF, AN, EX, NT = (G[k][M0] for k in ("inst", "l1", "l2", "life", "ann", "exp", "net"))
BOTH, ONE1, ONE2, NONE = L1 * L2, L1 * (1 - L2), L2 * (1 - L1), (1 - L1) * (1 - L2)
STEP = [
    (
        "annuity_pp(240)",
        "the scheduled payment, after 20 yearly increases",
        (f"{IN:,.2f}",),
        (LIME,),
        ("month", "The scheduled"),
    ),
    (
        "mort_rate(240, life)",
        "yearly death rates, at ages 85 and 82",
        (pct(G["q1"][M0], 2), pct(G["q2"][M0], 2)),
        (RED, RED),
        ("month", "Mortality rates"),
    ),
    (
        "lives_if(241, life)",
        "the chance that each is still alive",
        (pct(L1), pct(L2)),
        (PURPLE, PINK),
        ("month", "each person's"),
    ),
    (
        "payment_factor_life(240)",
        f"{pct(BOTH)} both × 1  +  {pct(ONE1 + ONE2)} just one × ⅔",
        (f"{LF:.5f}",),
        (WHITE,),
        ("share", "So on average"),
    ),
    (
        "payment_factor(240)",
        "the larger of that and certain_floor(240), here 0",
        (f"{G['share'][M0]:.5f}",),
        (BLUE,),
        ("share", "A period certain"),
    ),
    ("annuity_payments(240)", f"{IN:,.2f} × {LF:.5f}", (f"{AN:,.2f}",), (TEAL,), ("share", "Multiply")),
    (
        "net_cf(240)",
        f"with {EX:,.2f} of expenses, all of it money out",
        (f"−{-NT:,.2f}",),
        (WHITE,),
        ("share", "add the"),
    ),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    U = lambda w, d=0: at("share", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    f = a * ap(t, T("Take a"))
    txt(c, "Projection[8], t = 240", 1824, 96, "m", 27, MUTED, f, 1)
    on = [at(*s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.12) * lerp(0.42, 1, h)
        y = 226 + i * 104
        k = col[0]
        card(c, 96, y, 1040, 92, mix(LINE, k, h), f, 14, mix(PANEL, k, 0.2 * act))
        circ(c, 142, y + 46, 21, k, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        for j, (s, cl) in enumerate(zip(v, col)):
            txt(c, s, 1110 - (len(v) - 1 - j) * 172, y + 60, "b", 42 if len(v) == 1 else 38, cl, f * h, 1)
    # the couple, twenty years older, and the payment that has grown with them
    XL, XR = 1236, 1824
    sq = T("Mortality rates", -0.3)
    q = a * (1 - P(t, sq, sq + 0.35))
    g = io(P(t, T("twenty years"), T("nine hundred", 0.3)))
    yr = 20 * g
    if q > 0:
        who = P(t, T("But who"), T("But who", 0.4))
        for k, (x, n, ag, col) in enumerate(((1390, "Primary", 65, PURPLE), (1670, "Joint", 62, PINK))):
            f = q * ap(t, T("a couple", -0.1 + k * 0.15))
            person(c, x, 336, 176, col, f, 0.6 * who)
            txt(c, n, x, 474, "s", 30, col, f, 0.5)
            txt(c, f"age {ag + yr:.0f}", x, 520, "b", 38, WHITE, f, 0.5)
            txt(c, "?", x, 366, "b", 96, WHITE, f * who, 0.5)
        f = q * ap(t, T("The scheduled", -0.2))
        Z = 890
        line(c, XL, Z, XR, Z, MUTED, f, 2.5)
        for i in range(21):
            e = out(P(t, T("The scheduled") + i * 0.07, T("The scheduled", 0.4) + i * 0.07))
            x = XL + 2 + i * 28
            h0 = 500 * 0.24
            h = 500 * 1.03**i * 0.24
            rect(c, x, Z - h0 * e, 21, h0 * e, TEAL, f, 3)
            rect(c, x, Z - h * e, 21, max(0, (h - h0) * e - 1.5), LIME, f, 3)
        n = min(20, int(P(t, T("The scheduled"), T("nine hundred", 0.2)) * 20.99))
        txt(c, usd(500 * 1.03**n, 2), XR, 616, "b", 50, WHITE, f, 1)
        txt(c, "scheduled payment", XL, 612, "r", 27, SOFT, f)
        for i in (0, 10, 20):
            txt(c, f"year {i + 1}", XL + 12 + i * 28, Z + 38, "r", 24, MUTED, f, (0, 0.5, 1)[i // 10])
    # the unit square: across, the chance that the primary annuitant is alive; up, the chance that the joint one is
    q = a * P(t, sq + 0.1, sq + 0.5)
    X, Y, S = 1392, 236, 430
    B = Y + S
    e = io(P(t, T("each person's"), T("chance.", 0.4)))
    u, v = lerp(1, L1, e), lerp(1, L2, e)
    xs, ys = X + u * S, B - v * S
    if q > 0:
        rect(c, X, Y, S, S, INK, q, 0)
        full, part, s3 = (
            io(P(t, U("the full"), U("the full", 0.7))),
            io(P(t, U("two thirds"), U("two thirds", 0.7))),
            P(t, T("Put together"), T("Put together", 0.5)),
        )
        bo, on1, no = (ap(t, T(w, -0.1)) for w in ("both alive", "just one", "or neither"))
        rect(c, X, ys, u * S, v * S, WHITE, q * 0.10 * bo)
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(X, B - v * S * full, u * S, v * S * full))
        rect(c, X, ys, u * S, v * S, TEAL, q)
        c.restore()
        for x0, y0, w, h in ((X, Y, u * S, ys - Y), (xs, ys, X + S - xs, v * S)):
            rect(c, x0, y0, w, h, WHITE, q * 0.16 * on1 * (1 - part))
            rect(c, x0, y0, w, h, TEAL, q * 0.58 * part)
        rect(c, X, Y, S, S, MUTED, q, 0, 2)
        line(c, xs, Y, xs, B, WHITE, q * s3, 2.5)
        line(c, X, ys, X + S, ys, WHITE, q * s3, 2.5)
        ink = mix(WHITE, INK, full)
        mx, my = X + u * S / 2, B - v * S / 2
        f = q * bo
        txt(c, "Both alive", mx, my - 22, "b", 36, ink, f, 0.5)
        txt(c, pct(BOTH), mx, my + 34, "b", 54, ink, f, 0.5)
        txt(c, "pays in full", mx, my + 76, "r", 27, ink, q * full, 0.5)
        f = q * on1
        mx = xs + (X + S - xs) / 2
        txt(c, "Just one", mx, my - 22, "s", 26, WHITE, f, 0.5)
        txt(c, pct(ONE2), mx, my + 22, "b", 34, WHITE, f, 0.5)
        txt(c, "pays ⅔", mx, my + 60, "r", 26, WHITE, q * part, 0.5)
        mx = X + u * S / 2
        txt(c, f"Just one  {pct(ONE1)}", mx, lerp((Y + ys) / 2 + 9, Y + 31, part), "s", 25, WHITE, f, 0.5)
        txt(c, "pays ⅔", mx, Y + 59, "r", 24, WHITE, q * part, 0.5)
        mx = (xs + X + S) / 2
        f = q * no
        txt(c, "Neither", mx, Y + 30, "s", 23, SOFT, f, 0.5)
        txt(c, pct(NONE), mx, Y + 58, "s", 23, SOFT, f, 0.5)
        rect(c, X - 16, ys, 10, v * S, PINK, q, 4)
        rect(c, X, B + 6, u * S, 10, PURPLE, q, 4)
        f = q * ap(t, T("each person's"))
        person(c, 1300, B - v * S / 2 - 34, 84, PINK, q)
        txt(c, pct(v), 1300, B - v * S / 2 + 48, "b", 34, PINK, f, 0.5)
        txt(c, "alive", 1300, B - v * S / 2 + 80, "r", 25, SOFT, f, 0.5)
        person(c, X + 70, B + 64, 66, PURPLE, q)
        txt(c, pct(u), X + 116, B + 74, "b", 34, PURPLE, f)
        txt(c, "alive", X + 116 + tw("70.2%", "b", 34) + 14, B + 73, "r", 25, SOFT, f)
    # the share of the payment that is due on average, and what a period certain would make of it
    f = a * ap(t, U("Both alive"))
    e1, e2 = io(P(t, U("the full"), U("the full", 0.8))), io(P(t, U("two thirds"), U("two thirds", 0.8)))
    pc = io(P(t, U("would lift"), U("to a hundred", 0.3))) * (1 - P(t, U("Multiply", -0.1), U("Multiply", 0.3)))
    w = XR - XL
    mu = P(t, U("Multiply"), U("Multiply", 0.4))
    if f > 0:
        y = 832
        rect(c, XL, y, w, 46, INK, f, 6)
        rect(c, XL, y, w * BOTH * e1, 46, TEAL, f, 6)
        rect(c, XL + w * BOTH + 2, y, w * (ONE1 + ONE2) * 2 / 3 * e2, 46, mix(INK, TEAL, 0.66), f, 4)
        rect(c, XL + w * LF + 2, y, (w * (1 - LF) - 2) * pc, 46, BLUE, f, 4)
        rect(c, XL, y, w, 46, MUTED, f, 6, 2)
        g = ap(t, U("So on average"))
        k = P(pc, 0.3, 0.7)
        txt(c, "Share due, on average", XL, y - 18, "s", 30, WHITE, f * g * (1 - k))
        txt(c, pct(LF), XR, y - 16, "b", 50, WHITE, f * g * (1 - k), 1)
        txt(c, "With a period certain", XL, y - 18, "s", 30, BLUE, f * k)
        txt(c, "100%", XR, y - 16, "b", 50, BLUE, f * k, 1)
        g = f * (1 - mu)
        txt(c, pct(BOTH), XL + w * BOTH * 0.5, y + 80, "r", 25, SOFT, g * e1, 0.5)
        txt(c, f"{pct(ONE1 + ONE2)} × ⅔", XL + w * (BOTH + (LF - BOTH) / 2), y + 80, "r", 25, SOFT, g * e2, 0.5)
        g = f * mu
        txt(c, f"{usd(IN, 2)} × {LF:.5f} =", XL, y + 98, "r", 31, SOFT, g)
        txt(c, usd(AN, 2), XR, y + 98, "b", 40, TEAL, g, 1)
        g = f * ap(t, U("add the"))
        txt(c, f"+ {usd(EX, 2)} expenses", XL, y + 142, "r", 31, SOFT, g)
        txt(c, usd(-NT, 2) + " out", XR, y + 142, "b", 40, WHITE, f * ap(t, U("and the month")), 1)


NM = len(G["ann"])


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    s0, s1 = T("So the model", 0.2), T("hundred and twenty", 0.2)
    cv = T("carry over", -0.2)
    s = (NM - 8) * io(P(t, s0, s1)) ** 1.5
    RH, Y = 78, 308
    last = min(NM - 1, int(s) + int(clamp((t - cv) / 0.32 + 1, 0, 7)))
    cols = [
        ("t", 176, WHITE),
        ("ages", 330, SOFT),
        ("scheduled", 520, LIME),
        ("primary", 690, PURPLE),
        ("joint", 850, PINK),
        ("share due", 1022, WHITE),
        ("expected", 1210, TEAL),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(0, int(s) - 1), min(NM, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.4) if i == 0 else ap(t, cv + min(i - 1, 6) * 0.32))
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        for (n, x, col), v in zip(
            cols,
            (
                f"{i:,}",
                f"{65 + i // 12}, {62 + i // 12}",
                f"{G['inst'][i]:,.2f}",
                pct(G["l1"][i], 2),
                pct(G["l2"][i], 2),
                pct(G["share"][i], 2),
                f"{G['ann'][i]:,.2f}",
            ),
        ):
            txt(c, v, x, y + 4, "M" if n == "expected" else "m", 25, col, vis, 1)
    for i in range(6):  # the chance of being alive at the end of row i is where row i + 1 starts
        e = P(t, cv - 0.1 + i * 0.32, cv + 0.3 + i * 0.32)
        y = Y + (i - s) * RH + 52
        if y > 200:
            for x, col in ((690, PURPLE), (850, PINK)):
                f = a * 0.9 * (e > 0)
                tip = poly(
                    c, [(x + 6, y - 6), (x + 17, y - 6), (x + 17, y + RH - 6), (x + 8, y + RH - 6)], col, f, 3, e
                )
    c.restore()
    e = a * ap(t, t0 + 0.3)
    X, YS, S = 1412, 470, 412
    B = YS + S
    k = last
    u, v = G["l1"][k], G["l2"][k]
    txt(c, f"{last + 1:,}", 1824, 326, "b", 104, WHITE, e, 1)
    txt(c, "month calculated" if last == 0 else "months calculated", 1824, 372, "r", 28, MUTED, e, 1)
    txt(c, f"ages {65 + k // 12} and {62 + k // 12}", 1412, 442, "s", 28, SOFT, e)
    txt(c, f"{G['share'][k]:.0%} due", 1824, 442, "b", 34, TEAL, e, 1)
    rect(c, X, YS, S, S, INK, e)
    rect(c, X, B - v * S, u * S, v * S, TEAL, e)
    rect(c, X, YS, u * S, S - v * S, TEAL, e * 0.58)
    rect(c, X + u * S, B - v * S, S - u * S, v * S, TEAL, e * 0.58)
    rect(c, X, YS, S, S, MUTED, e, 0, 2)
    rect(c, X - 16, B - v * S, 10, v * S, PINK, e, 4)
    rect(c, X, B + 6, u * S, 10, PURPLE, e, 4)
    person(c, X - 62, B - 34, 62, PINK, e, 1 - v)
    person(c, X + 32, B + 56, 62, PURPLE, e, 1 - u)
    g = e * P(min(u, 1), 0.22, 0.32)
    txt(c, "Both alive", X + u * S / 2, B - v * S / 2 + 12, "b", 34, INK, g, 0.5)
    txt(c, "Neither", X + S * 0.5, YS + S * 0.5 + 12, "b", 34, SOFT, e * P(1 - u, 0.92, 0.99), 0.5)


NY = NM // 12
YR = [[sum(g["ann"][i * 12 : i * 12 + 12]) for i in range(NY)] for g in (G, GL)]
PK = YR[0].index(max(YR[0]))


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    X0, BW = 468, 23.3
    X = lambda i: X0 + i * BW
    X1 = X(NY)
    g1, g2 = io(P(t, T("The scheduled"), T("every year", 0.3))), io(P(t, T("The share"), T("people die", 0.4)))
    Z1, Z2, Z3 = 372, 556, 906
    H, K = 136, 0.0305
    gr = T("growth wins", -0.1)
    pk = T("peak in", -0.1)
    fa = T("Then they", -0.1)
    f = q * ap(t, T("Two forces"))
    line(c, X0, Z1, X1, Z1, MUTED, f, 2)
    line(c, X0, Z2, X1, Z2, MUTED, f, 2)
    f1 = q * ap(t, T("The scheduled"))
    both = q * ap(t, T("Two forces"))
    g = both * lerp(0.4, 1, ap(t, T("The scheduled")))
    txt(c, "Scheduled payment", 96, 300, "b", 33, LIME, g)
    txt(c, "+3% every year", 96, 340, "r", 26, SOFT, f1)
    f2 = q * ap(t, T("The share"))
    g = both * lerp(0.4, 1, ap(t, T("The share")))
    txt(c, "×", 96, 484, "b", 44, WHITE, g)
    txt(c, "Share due", 136, 482, "b", 33, WHITE, g)
    txt(c, "fewer are alive", 136, 522, "r", 26, SOFT, f2)
    f3 = q * ap(t, t0 + 0.4)
    txt(c, "=", 96, 730, "b", 44, WHITE, both * lerp(0.4, 1, ap(t, T("The share"))))
    txt(c, "Expected", 136, 728, "b", 33, TEAL, f3)
    txt(c, "payments", 136, 768, "b", 33, TEAL, f3)
    txt(c, "per year", 136, 806, "r", 26, SOFT, f3)
    for v in (5000, 10000):
        line(c, X0, Z3 - v * K, X1, Z3 - v * K, LINE, f3, 1.4)
        txt(c, f"${v:,}", X0 - 14, Z3 - v * K + 8, "r", 23, MUTED, f3, 1)
    for i in range(NY):
        x = X(i) + 2
        w = BW - 4
        e = out(P(g1 * (NY + 8), i, i + 8))
        h = G["inst"][i * 12] / 2700 * H * e
        rect(c, x, Z1 - h, w, h, LIME, q * (g1 > 0), 2)
        e = out(P(g2 * (NY + 8), i, i + 8))
        h = sum(G["share"][i * 12 : i * 12 + 12]) / 12 * H * e
        rect(c, x, Z2 - h, w, h, WHITE, q * 0.85 * (g2 > 0), 2)
        e = out(P(t, T("Out come") + i * 0.02, T("Out come", 0.5) + i * 0.02))
        h = YR[0][i] * K * e
        lit = ap(t, gr + i * 0.035) if i <= PK else ap(t, fa + (i - PK) * 0.025)
        rect(c, x, Z3 - h, w, h, TEAL, q * lerp(lerp(1, 0.34, P(t, T("Two forces"), T("Two forces", 0.5))), 1, lit), 2)
    line(c, X0, Z3, X1, Z3, MUTED, f3, 2)
    txt(c, "$500 a month", X0 + 4, Z1 - 44, "s", 25, WHITE, f1)
    txt(c, f"${G['inst'][-1]:,.0f} a month", X1, Z1 - H - 12, "s", 25, WHITE, q * P(g1, 0.9, 1), 1)
    txt(c, "100%", X0 - 14, Z2 - H + 12, "r", 23, MUTED, f2, 1)
    txt(c, "0%", X0 - 14, Z2 + 4, "r", 23, MUTED, f2, 1)
    for y in (1, 10, 20, 30, 40, 50, 58):
        txt(c, str(y), X(y - 1) + BW / 2, Z3 + 34, "r", 24, MUTED, f3, 0.5)
    x = X(PK) + BW / 2
    f = q * ap(t, pk)
    line(c, x, 216, x, Z3, INK, f, 9)
    line(c, x, 216, x, Z3, WHITE, f, 3.5, [12, 11])
    circ(c, x, Z3 - YR[0][PK] * K, 12, INK, f)
    circ(c, x, Z3 - YR[0][PK] * K, 9, WHITE, f)
    s = f"Peak in year {PK + 1}: {usd(YR[0][PK])}"
    txt(c, s, x + 24, 592, "b", 34, WHITE, f)
    txt(c, f"at ages {65 + PK} and {62 + PK}", x + 44 + tw(s, "b", 34), 591, "r", 26, SOFT, f)
    f = q * ap(t, gr)
    txt(c, "growth wins", X(8), Z3 - 260, "s", 30, LIME, f, 0.5)
    f = q * ap(t, fa)
    txt(c, "deaths win", X(43), Z3 - 174, "s", 30, RED, f, 0.5)
    txt(
        c,
        "Projection[8], expected amounts for one contract, undiscounted. Expenses, about 1% on top, are not drawn.",
        96,
        980,
        "r",
        23,
        MUTED,
        f3,
    )
    txt(c, "contract year", X1, 980, "r", 23, MUTED, f3, 1)


MEAN2 = [62 + (sum(g["l2"]) + 0.5) / 12 for g in (G, GL)]
SUM = [sum(y) for y in YR]


def s_longer(c, t, a, t0):
    T = lambda w, d=0: at("longer", w, d)
    head(c, t, a, t0, "The results", "If people live longer")
    q = a * ap(t, t0 + 0.2)
    X0, BW = 200, 18
    X = lambda i: X0 + i * BW
    Z, K = 880, 0.058
    X1 = X(NY)
    cut, two, tot, no, how = T("Cut the"), T("and each"), T("The total"), T("Nothing"), T("Here, how")
    for v in (0, 2500, 5000, 7500, 10000):
        line(c, X0, Z - v * K, X1, Z - v * K, LINE if v else MUTED, q, 1.4 if v else 2)
        txt(c, f"${v:,}", X0 - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    txt(c, "Expected payments per year", X0, 268, "s", 30, WHITE, q)
    g = io(P(t, tot, T("about a tenth", 0.5)))
    for i in range(NY):
        x = X(i) + 1.5
        w = BW - 3
        e = out(P(t, t0 + 0.3 + i * 0.015, t0 + 0.8 + i * 0.015))
        h = YR[0][i] * K * e
        m = out(P(g * (NY + 10), i, i + 10))
        d = (YR[1][i] - YR[0][i]) * K * m
        rect(c, x, Z - h, w, h, TEAL, q, 2)
        rect(c, x, Z - h - d, w, max(0, d - 0.5), RED, q, 2)
    for y in (1, 10, 20, 30, 40, 50, 58):
        txt(c, str(y), X(y - 1) + BW / 2, Z + 34, "r", 24, MUTED, q, 0.5)
    f = q * ap(t, tot + 0.5)
    txt(c, "extra payments if", X(39), 372, "s", 28, RED, f)
    txt(c, "people live longer", X(39), 408, "s", 28, RED, f)
    poly(c, [(X(39) + 6, 424), (X(36) + 2, Z - (YR[0][35] + YR[1][35]) / 2 * K)], RED, f, 2.5)
    x, w = 1316, 508
    y = 214
    f = q * ap(t, cut)
    card(c, x, y, w, 158, RED, f, 18)
    txt(c, "Death rates", x + 28, y + 56, "s", 31, WHITE, f)
    txt(c, "mort_ae_factor", x + 28, y + 96, "m", 24, MUTED, f)
    txt(c, f"{D['ae'][0]:.3f} to {D['ae'][1]:.3f}", x + 28, y + 130, "m", 24, MUTED, f)
    txt(c, "−20%", x + w - 28, y + 104, "b", 66, RED, f, 1)
    y = 392
    f = q * ap(t, two)
    card(c, x, y, w, 186, WHITE, f, 18)
    txt(c, "Average age at death", x + 28, y + 50, "s", 31, WHITE, f)
    e = io(P(t, T("about two"), T("years longer", 0.4)))
    for k, (n, m, col) in enumerate((("Primary", MEAN, PURPLE), ("Joint", MEAN2, PINK))):
        yy = y + 104 + k * 52
        person(c, x + 46, yy - 12, 38, col, f)
        txt(c, n, x + 80, yy, "r", 28, SOFT, f)
        txt(c, f"{m[0]:.0f}", x + 330, yy + 2, "b", 40, SOFT, f, 1)
        arrow(c, x + 350, yy - 12, x + 412, yy - 12, MUTED, f * (e > 0), 3, e)
        txt(c, f"{m[1]:.0f}", x + w - 28, yy + 2, "b", 40, WHITE, f * P(e, 0.7, 1), 1)
    y = 598
    f = q * ap(t, tot)
    card(c, x, y, w, 158, TEAL, f, 18)
    txt(c, "Total paid out", x + 28, y + 50, "s", 31, WHITE, f)
    txt(c, usd(lerp(SUM[0], SUM[1], g)), x + 28, y + 118, "b", 56, WHITE, f)
    txt(c, f"+{100 * (SUM[1] / SUM[0] - 1) * g:.0f}%", x + w - 28, y + 118, "b", 56, RED, f * P(g, 0.1, 0.2), 1)
    y = 776
    f = q * ap(t, no)
    card(c, x, y, w, 138, LINE, f, 18)
    txt(c, "Nothing softens it", x + 28, y + 50, "s", 31, WHITE, f)
    for l, xx, s in (("no lapses", x + 28, T("Nobody lapses")), ("no surrenders", x + 236, T("nobody can"))):
        e = f * ap(t, s)
        cross(c, xx + 12, y + 94, 11, RED, e, 5, P(t, s, s + 0.4))
        txt(c, l, xx + 38, y + 104, "r", 29, SOFT, e)
    txt(
        c,
        "Projection[8], expected amounts for one contract, undiscounted",
        X0,
        962,
        "r",
        23,
        MUTED,
        q * (1 - P(t, how - 0.3, how)),
    )
    txt(c, "contract year", X1, 962, "r", 23, MUTED, q, 1)
    v = ap(t, how, 0.7)
    txt(c, "How long people live is everything.", X0, 972 + 14 * (1 - v), "b", 40, WHITE, a * v)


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
            ("SPIA_US_S", "the model", "the model"),
            ("product-spec.md", "its specification", "its specification"),
            ("sources.md", "its sources", "and its sources"),
        )
    ):
        v = ap(t, at("end", w_, -0.1))
        x = 420 + i * 370
        card(c, x, 664 + 16 * (1 - v), 340, 120, TEAL, a * v, 14, INK)
        txt(c, n, x + 170, 714 + 16 * (1 - v), "M", 28, WHITE, a * v, 0.5)
        txt(c, l, x + 170, 754 + 16 * (1 - v), "r", 25, MUTED, a * v, 0.5)
    v = ap(t, at("end", "in uslib"))
    txt(c, "uslib/products/immediate_annuity", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "joint"), ("The model", "model", "repeat"), ("The results", "cash", "longer")],
)
