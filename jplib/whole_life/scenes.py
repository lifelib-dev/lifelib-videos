"""Whole Life explainer, Japan: the product, and the WholeLife_JP_S model of jplib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold=dict(value=0.7, step=0.5, loan=0.7, calc=0.5, months=0.9, pair=1.6, unpaid=1.6, cash=1.2))
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, blue death benefit, teal the surrender value and the policy value
# behind it, white the full surrender value, pink the automatic loan, lime interest, red the cost of the risk and what
# goes wrong, grey expenses.
D = film.data
LO, FU, CF = D["low"], D["full"], D["cf"]  # the policy on screen; the same one with the full surrender value; the cash
SA, NM = 5e6, 949  # flows of the first, one value per month. The values are one per anniversary.
PR, W_, V_, CV = LO["prem"], LO["polval"], LO["full"], LO["cv"]
PAID = LO["paid"][15]  # the premiums paid in all
PRE = 0.7 * V_[15]  # the surrender value just before the last of the fifteen years ends
YR = {k: [sum(CF[k][i * 12 : i * 12 + 12]) for i in range(80)] for k in ("prem", "death", "surr", "exp", "comm", "net")}
# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
yen = lambda v: f"{'−' if v < -0.5 else ''}¥{abs(v):,.0f}"


def val(L, d):
    """a yearly list read between two anniversaries, on a straight line, as the model does"""
    k = min(int(d), len(L) - 2)
    return lerp(L[k], L[k + 1], d - k)


def grid(c, x0, x1, Y, ticks, a, z=23):
    for v, l in ticks:
        line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, a, 1.5 if v else 2)
        txt(c, l, x0 - 14, Y(v) + 8, "r", z, MUTED, a, 1)


def marks(c, X, y, gs, a, lab=None, z=24):
    for g in gs:
        txt(c, str(g), X(g), y, "r", z, MUTED, a, 0.5)
    if lab:
        txt(c, lab, X(gs[-1]) + 14, y + 36, "r", 23, MUTED, a, 1)


def key(c, x, y, l, col, a, z=26):
    rect(c, x, y - 20, 22, 22, col, a, 5)
    txt(c, l, x + 33, y, "s", z, WHITE, a)


def pill_r(c, x1, y, s, col, a, z=25, fill=INK):
    """a pill that ends at x1"""
    pill(c, x1 - tw(s, "s", z) - 44, y, s, col, a, z, fill)


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    X = lambda y: 1020 + y / 60 * 804
    B, H_ = 760, 430
    Y = lambda v: B - v / SA * H_
    i = month_at(t, [(T("you can pay", -0.3), 0), (T("years", 0.1), 15), (T("and stay"), 15), (T("life.", 0.3), 60)])
    q = ap(t, 0.3, 0.8)
    line(c, 1020, B, 1824, B, MUTED, a * q, 2)
    for j in range(15):
        e = out(clamp(i - j))
        rect(c, X(j) + 2, B + 22 + 76 * (1 - e), 9.4, 76 * e, AMBER, a * q, 2)
    low = [(X(d), Y(0.7 * val(V_, d))) for d in [k for k in range(16) if k < i] + [min(i, 15)]]
    area(c, low, [(x, B) for x, _ in low], TEAL, a * q * 0.5)
    poly(c, low, TEAL, a * q, 7)
    if i > 15.001:
        up = io(P(t, T("and stay"), T("covered")))
        L = [(X(d), lerp(Y(0.7 * val(V_, d)), Y(val(V_, d)), up)) for d in [k for k in range(15, 61) if k < i] + [i]]
        area(c, L, [(x, B) for x, _ in L], TEAL, a * 0.5)
        poly(c, [low[-1]] + L, TEAL, a, 7)
        circ(c, *L[-1], 11, TEAL, a)
    x1 = lerp(X(0), 1824, io(P(t, 0.8, 2.2)) * 0.25 + 0.75 * P(i, 15, 60))
    line(c, X(0), Y(SA), x1, Y(SA), BLUE, a * q, 8)
    v = ap(t, 0.4, 0.8)
    txt(c, "Japan", 104, 280 + 20 * (1 - v), "s", 50, AMBER, a * v)
    v = ap(t, 0.5, 0.8)
    txt(c, "Whole", 96, 440 + 30 * (1 - v), "b", 172, WHITE, a * v)
    txt(c, "Life", 96, 610 + 30 * (1 - v), "b", 172, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 710 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "jplib · WholeLife_JP_S", 104, 790 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Paid in fifteen years, covered for life")
    txt(c, "Example policy: male, 30", 1824, 170, "r", 28, SOFT, a * ap(t, t0 + 0.4), 1)
    X = lambda g: 150 + (g - 30) / 79 * 1650
    q = a * ap(t, t0 + 0.2)
    line(c, 150, 890, 1800, 890, MUTED, q, 2)
    marks(c, X, 930, (30, 45, 60, 75, 90, 109), q, "age")
    # the cover
    f = a * ap(t, T("pays five", -0.2))
    e = io(P(t, T("pays five", -0.2), T("yen", 0.5)))
    txt(c, "Death benefit", 150, 304, "s", 34, SOFT, f)
    txt(c, "¥5,000,000", 150 + tw("Death benefit ", "s", 34) + 12, 304, "b", 54, BLUE, f)
    rect(c, 150, 336, 1650 * e, 240, BLUE, f * 0.22)
    line(c, 150, 336, 150 + 1650 * e, 336, BLUE, f, 7) if e > 0.003 else None
    g1 = T("The cover doesn't")
    s = io(P(t, g1, g1 + 1.0))
    if s > 0:
        rect(c, X(45), 336, (1800 - X(45)) * s, 240, BLUE, a * 0.25)
        arrow(c, 1700, 456, 1780, 456, WHITE, a * P(s, 0.9, 1), 5)
        txt(c, "for life", 1680, 468, "b", 38, WHITE, a * P(s, 0.85, 1), 1)
    for g, w, d in ((41, "dies", 0), (68, "whenever", 0.15), (93, "that is", 0.25)):
        z = ap(t, T(w, d), 0.4)
        f = a * z * lerp(1, 0.35, P(t, T("The premium"), T("The premium", 0.5)))
        x = X(g)
        line(c, x, 336, x, 576, WHITE, f, 2.5, [7, 8])
        circ(c, x, 336, 12 * z, WHITE, f)
        h = f * (1 - s) if g == 93 else f
        x, al = (x - 18, 1) if g == 41 else (x + 18, 0)
        txt(c, f"dies at {g}", x, 510, "r", 27, SOFT, h, al)
        txt(c, "¥5,000,000", x, 550, "b", 34, WHITE, h, al)
    pill_r(
        c, 1800, 262, "Severe disability pays the same, and ends the policy", BLUE, a * ap(t, T("A severe", 0.1)), 26
    )
    # the premiums
    p0, p1 = T("The premium", -0.1), T("it stops")
    f = a * ap(t, p0)
    txt(c, "Premium", 150, 676, "s", 34, SOFT, f)
    txt(c, yen(PR) + " a year", 150 + tw("Premium ", "s", 34) + 12, 676, "b", 54, AMBER, f)
    for j in range(15):
        z = 170 * out(P(t, p0 + 0.2 + j * 0.13, p0 + 0.7 + j * 0.13))
        rect(c, X(30 + j) + 2, 890 - z, 16.9, z, AMBER, a, 3)
    f = a * ap(t, T("after fifteen"))
    for y0, y1 in ((336, 576), (704, 890)):
        line(c, X(45), y0, X(45), y1, WHITE, f, 2.5, [7, 8])
    f = a * ap(t, p1)
    txt(c, "No more premiums", X(45) + 36, 800, "b", 46, WHITE, f)
    txt(c, yen(PAID) + " paid in all", X(45) + 36, 846, "r", 30, SOFT, f)


def s_value(c, t, a, t0):
    T = lambda w, d=0: at("value", w, d)
    head(c, t, a, t0, "How it works", "Where the premium goes")
    stop = T("stop")
    i = month_at(
        t, [(T("Most of the rest", -0.1), 0), (stop, 15), (T("so large"), 15), (EN["value"] + 1.0, 60)]
    )  # years since the start
    q = a * ap(t, t0 + 0.2)
    ag = str(30 + int(i + 1e-6))
    txt(c, "Age", 1824 - tw(ag, "b", 72) - 20, 142, "r", 34, MUTED, q, 1)
    txt(c, ag, 1824, 146, "b", 72, WHITE, q, 1)
    x, y, w, h = 660, 340, 380, 570
    V = val(W_, i)
    lev = V / SA * h
    on = ap(t, T("The premium is"))
    off = P(t, stop - 0.1, stop + 0.4)
    ri, it = ap(t, T("the risk of dying")), ap(t, T("and earns"))
    pipes = (
        ([(390, 470), (x - 3, 470)], AMBER, on * (1 - off), on),
        ([(390, 760), (x - 3, 760)], LIME, it, it),
        ([(x + w + 3, 860), (1210, 860)], RED, ri, ri),
    )
    for pts, col, dots, ln in pipes:
        pipe(c, pts, t, col, a * ln, part="line")
        pipe(
            c, pts, t, col, a * dots, 4 if col != RED else 2, 0.5 if col != RED else 0.3, 9 if col != RED else 6, "dots"
        )
    tank(c, x, y, w, h, lev, t, q)
    line(c, x - 50, y, x + w + 50, y, BLUE, q, 7)
    txt(c, "Death benefit ¥5,000,000", x - 50, y - 24, "s", 30, BLUE, q)
    f = a * ap(t, T("This is the policy"))
    txt(c, "Policy value", x + w / 2, 826, "b", 46, WHITE, f, 0.5)
    txt(c, yen(V), x + w / 2, 874, "s", 34, WHITE, f, 0.5)
    f = a * on * lerp(1, 0.45, off)
    txt(c, "Premium", 96, 462, "b", 42, AMBER, f)
    txt(c, yen(PR) + " a year", 96, 504, "r", 29, SOFT, f)
    pill(c, 96, 526, "stops at 45", AMBER, a * out(off), 23)
    txt(c, "Interest", 96, 752, "b", 42, LIME, a * it)
    txt(c, "1.468% a year", 96, 794, "r", 29, SOFT, a * it)
    txt(c, "Cost of risk", 1092, 914, "b", 36, RED, a * ri)
    k = 422 / PR
    for j, (ti, rows, s) in enumerate(
        (
            (
                "At age 30",
                (("Premium", PR, AMBER, "The premium is"), ("One year’s risk", D["risk"][0], RED, "the risk of dying")),
                t0 + 0.5,
            ),
            (
                "At age 45, fully paid",
                (
                    ("Interest", W_[15] * D["rates"]["int"], LIME, "the interest alone"),
                    ("One year’s risk", D["risk"][15], RED, "pays for"),
                ),
                T("it is so large", -0.2),
            ),
        )
    ):
        f = a * ap(t, s)
        yy = 226 + j * 340
        card(c, 1330, yy, 494, 312, LINE if j == 0 else LIME, f, 20)
        txt(c, ti, 1366, yy + 56, "b", 32, WHITE, f)
        for r, (n, v, col, s_) in enumerate(rows):
            g = a * ap(t, T(s_))
            e = io(P(t, T(s_), T(s_, 0.9)))
            txt(c, n, 1366, yy + 116 + r * 100, "r", 28, SOFT, g)
            txt(c, yen(v), 1788, yy + 116 + r * 100, "s", 32, col, g, 1)
            rect(c, 1366, yy + 132 + r * 100, 422, 24, INK, g, 5)
            rect(c, 1366, yy + 132 + r * 100, max(5, v * k * e), 24, col, g, 5)
    f = a * ap(t, T("the risk of dying", 0.6))
    wrap(c, ["One year’s risk: mortality rate × (death", "benefit − policy value)"], 1330, 934, "r", 22, MUTED, f)


def s_low(c, t, a, t0):
    """the lines `low` and `step`: one chart, and two sets of cards beside it"""
    T = lambda w, d=0: at("low", w, d)
    S = lambda w, d=0: at("step", w, d)
    two = P(t, S("When the premiums", -0.5), S("When the premiums", -0.1))  # the second half
    head(c, t, a * (1 - two), t0, "If the owner leaves", "The low surrender value type")
    head(c, t, a * two, S("When the premiums", -0.4), "If the owner leaves", "When the premiums end, so does the cut")
    X = lambda y: 200 + y / 25 * 900
    Y = lambda v: 880 - v / 3.5e6 * 580
    q = a * ap(t, t0 + 0.2)
    grid(c, 200, 1100, Y, ((0, "¥0"), (1e6, "¥1M"), (2e6, "¥2M"), (3e6, "¥3M")), q)
    marks(c, X, 918, (0, 5, 10, 15, 20, 25), q, "years since the start")
    e1 = io(P(t, T("gets the"), T("This policy", 0.3))) * 25
    e2 = io(P(t, T("While premiums"), T("leaving pays", 0.3))) * 15
    full = [(X(d), Y(val(V_, d))) for d in [k for k in range(26) if k < e1] + [e1]]
    low = [(X(d), Y(0.7 * val(V_, d))) for d in [k for k in range(16) if k < e2] + [e2]]
    jump, day = S("the surrender value jumps", 0.5), S("In a single day")
    u = io(P(t, jump, jump + 0.7))
    if e2 > 0.05:
        n = len(low)
        up = [(X(d), Y(val(V_, d))) for d in [k for k in range(16) if k < e2] + [e2]]
        c.save()
        path = skia.Path()
        path.moveTo(*up[0])
        for p_ in up[1:] + low[::-1]:
            path.lineTo(*p_)
        path.close()
        c.clipPath(path, True)
        hatch(c, 200, 300, 560, 580, WHITE, a * lerp(0.75, 0.3, two))
        c.restore()
        area(c, low, [(x, 880) for x, _ in low], TEAL, a * 0.28)
    if u > 0:  # from year 15 on, the whole value is paid
        r = [(X(d), Y(val(V_, d))) for d in range(15, 26)]
        g = io(P(t, jump + 0.5, jump + 1.9))
        k = max(2, int(g * 10) + 1)
        area(c, r[:k], [(x, 880) for x, _ in r[:k]], TEAL, a * 0.28 * P(g, 0, 0.1))
    poly(c, full, WHITE, q, 5, 1, [14, 11])
    poly(c, low, TEAL, a, 8)
    yb, yt = Y(PRE), Y(V_[15])
    if u > 0:
        line(c, X(15), yb, X(15), lerp(yb, yt, u), TEAL, a, 8)
        poly(c, r, TEAL, a, 8, g)
        circ(c, X(15), lerp(yb, yt, u), 11, TEAL, a)
        z = P(t, jump + 0.6, jump + 1.5)
        sparkle(c, X(15), yt, 54 * math.sin(math.pi * z), WHITE, a)
    txt(c, "Full value", X(18.2), Y(val(V_, 18.2)) - 26, "s", 30, WHITE, q * P(e1, 18, 22) * (1 - two), 0.5)
    # after ten years
    f = a * ap(t, T("only seventy")) * (1 - two)
    line(c, X(10), Y(V_[10]), X(10), Y(0.7 * V_[10]), WHITE, f, 3, [7, 8])
    circ(c, X(10), Y(V_[10]), 9, WHITE, f)
    circ(c, X(10), Y(0.7 * V_[10]), 9, TEAL, f)
    txt(c, "70%", X(10) + 18, Y(0.7 * V_[10]) + 40, "b", 40, TEAL, f)
    # the cards of the first half
    f = a * ap(t, T("leaving pays")) * (1 - two)
    card(c, 1190, 232, 634, 316, TEAL, f, 20)
    txt(c, "Leaving after 10 years", 1226, 290, "b", 36, WHITE, f)
    for j, (n, v, col, w_) in enumerate(
        (("The full value", V_[10], WHITE, "leaving pays"), ("70% of it", CV[10], TEAL, "only seventy"))
    ):
        g = a * ap(t, T(w_)) * (1 - two)
        e = io(P(t, T(w_), T(w_, 0.8)))
        txt(c, n, 1226, 346 + j * 96, "r", 28, SOFT, g)
        txt(c, yen(v), 1788, 346 + j * 96, "s", 34, col, g, 1)
        rect(c, 1226, 362 + j * 96, 562 * v / V_[10] * e, 26, col, g, 5)
    f = a * ap(t, T("In return")) * (1 - two)
    card(c, 1190, 580, 634, 316, AMBER, f, 20)
    txt(c, "The premium, a year", 1226, 638, "b", 36, WHITE, f)
    for j, (n, v, w_) in enumerate(
        (("With the full value", FU["prem"], "In return"), ("The low type", PR, "the premium is"))
    ):
        g = a * ap(t, T(w_)) * (1 - two)
        e = io(P(t, T(w_), T(w_, 0.8)))
        txt(c, n, 1226, 694 + j * 96, "r", 28, SOFT, g)
        txt(c, yen(v), 1788, 694 + j * 96, "s", 34, AMBER if j else SOFT, g, 1)
        rect(c, 1226, 710 + j * 96, 562 * v / FU["prem"] * e, 26, AMBER if j else DIM, g, 5)
    g = a * ap(t, T("sixteen percent")) * (1 - two)
    txt(c, f"−{100 * (1 - PR / FU['prem']):.0f}%", 1226 + 562 * PR / FU["prem"] + 14, 828, "b", 30, WHITE, g)
    txt(c, "The gap is that of the one insurer that publishes both prices.", 1190, 934, "r", 22, MUTED, g)
    # the second half: the step, and the premiums paid
    f = a * ap(t, S("When the premiums"))
    for y0, y1 in ((300, yt), (yb + 4, 880)):
        line(c, X(15), y0, X(15), y1, WHITE, f * 0.7, 2.5, [7, 8])
    txt(c, "premiums end", X(15) - 14, 322, "s", 27, WHITE, f, 1)
    f = a * ap(t, S("from two million", 0.1))
    txt(c, yen(PRE), X(15) + 20, yb + 12, "b", 32, TEAL, f)
    f = a * ap(t, S("two point nine"))
    txt(c, yen(V_[15]), X(15) + 24, yt - 58, "b", 36, TEAL, f)
    pd = S("That is from")
    e = io(P(t, pd - 0.1, pd + 0.9)) * 25
    L = [(X(d), Y(val(LO["paid"], d))) for d in [k for k in range(26) if k < e] + [e]]
    poly(c, L, AMBER, a * ap(t, pd - 0.1, 0.3), 5)
    f = a * ap(t, pd + 0.7)
    txt(c, "Premiums paid", X(8.6), Y(val(LO["paid"], 8.6)) - 62, "s", 28, AMBER, f, 1)
    line(c, X(8.6) - 60, Y(val(LO["paid"], 8.6)) - 50, X(8.6) - 8, Y(val(LO["paid"], 8.4)) - 8, AMBER, f, 2.5)
    f = a * ap(t, day)
    card(c, 1190, 232, 634, 664, TEAL, f, 20)
    txt(c, "The surrender value against", 1226, 292, "s", 31, SOFT, f)
    txt(c, "the premiums paid", 1226, 332, "s", 31, SOFT, f)
    x1, k = 1226, 480 / 1.2
    for j, (n, v, p0, p1) in enumerate(
        (
            ("The day before", PRE, S("from two million"), S("seventy-eight")),
            ("The day they end", V_[15], S("two point nine"), S("a hundred and twelve")),
        )
    ):
        yy = 408 + j * 220
        g = a * ap(t, p0)
        txt(c, n, x1, yy, "b", 34, WHITE, g)
        txt(c, yen(v), 1788, yy, "s", 34, TEAL, g, 1)
        sh = v / PAID
        rect(c, x1, yy + 26, 562, 76, INK, g, 8)
        rect(c, x1, yy + 26, sh * k * io(P(t, p0, p0 + 0.9)), 76, TEAL, g, 8)
        txt(c, f"{100 * sh:.0f}%", x1 + 24, yy + 82, "b", 50, INK, a * ap(t, p1, 0.3))
    f = a * ap(t, pd + 0.3)
    for y0, y1 in ((426, 518), (646, 796)):
        line(c, x1 + k, y0, x1 + k, y1, AMBER, f, 5)
    txt(c, "100%: the premiums paid, " + yen(PAID), 1788, 836, "s", 28, AMBER, f, 1)


def s_loan(c, t, a, t0):
    T = lambda w, d=0: at("loan", w, d)
    head(c, t, a, t0, "If a premium goes unpaid", "The insurer lends it")
    F_ = D["five"]
    un, lend, ag, go = T("goes unpaid"), T("The insurer lends"), T("against the"), T("and the cover")
    au, off, only, end = T("This automatic"), T("and comes off"), T("Only when"), T("does the policy")
    pill_r(c, 1824, 60, "Automatic premium loan", PINK, a * ap(t, lend), 26)
    txt(c, "on, unless the owner opts out", 1824, 152, "r", 26, SOFT, a * ap(t, lend + 0.3), 1)
    X = lambda y: 366 + (y - 1) * 97.5
    w = 88
    B, K = 896, 440 / 1.85e6
    q = a * ap(t, t0 + 0.2)
    # the year reached: one to four are paid, the fifth is the first to be lent
    n, cov = (4 * P(t, t0 + 0.3, un - 0.3) + P(t, s, s + 0.5) + 7 * P(t, au + 0.5, off + 0.9) for s in (ag, go))
    for y, l, s, col in (
        (274, "Cover", "", BLUE),
        (360, "Premium", "", AMBER),
        (640, "Surrender value", "at the end of the year", TEAL),
    ):
        txt(c, l, 96, y, "b", 32, col, q)
        txt(c, s, 96, y + 36, "r", 23, SOFT, q) if s else None
    f = a * ap(t, ag)
    txt(c, "Loan", 96, 738, "b", 32, PINK, f)
    txt(c, "inside that value", 96, 774, "r", 23, SOFT, f)
    line(c, 348, B, X(15) + w, B, MUTED, q, 2)
    for y in range(1, 16):
        x = X(y)
        rect(c, x, 238, w, 52, LINE, q * 0.35 * (1 - (P(t, end, end + 0.3) if y > 12 else 0)), 8)
        rect(c, x, 322, w, 56, LINE, q * 0.35, 8)
        txt(c, str(y), x + w / 2, 936, "r", 24, MUTED, q, 0.5)
        v = (F_["val"][y] if y < 14 else CV[14] if y == 14 else PRE) * K
        rect(c, x, B - v, w, v, TEAL, q * (0.16 if y > n + 0.01 else 0.16 + 0.62 * P(n, y - 1, y)), 6)
        g = P(n, y - 1, y)
        if y <= 4:
            rect(c, x, 322, w, 56, AMBER, a * g, 8)
            txt(c, "paid", x + w / 2, 359, "s", 25, INK, a * g, 0.5)
        elif y <= 12:
            s = ap(t, lend) if y == 5 else g
            d = 60 * (1 - s)
            rect(c, x, 322 - d, w, 56, PINK, a * s, 8)
            txt(c, "lent", x + w / 2, 359 - d, "s", 25, INK, a * s, 0.5)
            lo = F_["loan"][y] * K * (io(P(t, ag, ag + 0.8)) if y == 5 else g)
            rect(c, x + 12, B - lo, w - 24, lo, PINK, a * 0.95, 4)
    rect(c, X(1), 238, cov * 97.5 - 9.5 if cov >= 1 else cov * w, 52, BLUE, a, 8)
    txt(c, "¥5,000,000", X(1) + 24, 274, "b", 28, INK, a * P(cov, 2, 2.5))
    # the fifth premium is missed
    f = a * ap(t, un) * (1 - P(t, lend, lend + 0.3))
    rect(c, X(5), 322, w, 56, RED, f, 8, 4)
    txt(c, "unpaid", X(5) + w / 2, 358, "s", 22, RED, f, 0.5)
    # what the loan does
    f = a * ap(t, T("grows with"))
    txt(c, "The loan grows by 2.75% a year,", 372, 470, "s", 29, WHITE, f)
    f = a * ap(t, off)
    txt(c, "and is taken off the death benefit", 372, 510, "s", 29, WHITE, f)
    txt(c, "or the surrender value.", 372, 550, "s", 29, WHITE, f)
    # the thirteenth does not fit
    g = io(P(t, only + 0.3, only + 1.3))
    next_ = (F_["loan"][12] + PR) * (1 + D["rates"]["loan"]) * K
    x = X(13)
    v = F_["val"][13] * K
    rect(c, x, B - v, w, v, TEAL, a * 0.6 * P(t, only, only + 0.3), 6)
    rect(c, x + 12, B - next_ * g, w - 24, next_ * g, PINK, a * 0.95, 4)
    rect(c, x + 12, B - next_, w - 24, next_ - v, RED, a * P(g, 0.97, 1), 2)
    f = a * ap(t, T("can't carry"))
    txt(c, "The loan would be", x - 12, 440, "s", 27, RED, f, 1)
    txt(c, "more than the value", x - 12, 474, "s", 27, RED, f, 1)
    rect(c, x, 322, w, 56, RED, f, 8, 4)
    txt(c, "unpaid", x + w / 2, 358, "s", 22, RED, f, 0.5)
    f = a * ap(t, end)
    line(c, X(13) - 5, 222, X(13) - 5, 392, RED, f, 5)
    txt(c, "The policy ends", X(13) + 14, 274, "b", 29, RED, f)
    txt(c, "policy year", 1824, 972, "r", 23, MUTED, q, 1)


CSVS = ["model_point_table", "mort_table", "lapse_table"]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "WholeLife_JP_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 640, 128, "built with modelx", TEAL, f, 25)
    pp = []
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.2, da + 0.55 + i * 0.2))
        y = 394 + i * 150
        card(c, 96, y, 380, 68, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 43, "m", 24, SOFT, f)
        pp.append(
            (
                [(478, y + 34), (560, y + 34), (638, 578)],
                t + i * 0.13,
                AMBER,
                f * 0.9 * P(t, da + 0.25, da + 0.6),
                3,
                0.6,
                6,
            )
        )
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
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
    pp, cards = [], []
    for i, (n, l1, l2) in enumerate(
        (
            (1, "Low surrender value", "male 30, ¥5,000,000"),
            (2, "Full surrender value", "male 30, ¥5,000,000"),
            (4, "Paid-up after nine years", "female 45, ¥10,000,000"),
            (9, "A dividend every five years", "male 60, ¥3,000,000"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 240 + i * 176
        pp.append(([(1332, 578), (1390, 578), (1390, y + 80), (1448, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6))
        cards.append((n, l1, l2, f, y))
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    for n, l1, l2, f, y in cards:
        card(c, 1450, y, 374, 160, TEAL, f, 16)
        txt(c, f"Projection[{n}]", 1476, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1476, y + 76, "s", 23, TEAL, f)
        txt(c, l2, 1476, y + 106, "r", 23, SOFT, f)
        k = P(t, mo, mo + 2.0) * 24
        for j in range(24):
            rect(c, 1476 + j * 13.6, y + 122, 9.5, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)


Q = D["calc"]
STEP = [
    (
        "sum_assured() * epv_death(40)",
        "5,000,000 × 0.5474, the cover still to come",
        Q["cover"],
        BLUE,
        "The cover still",
        0,
    ),
    (
        "prem_net_level_pp() * annuity_due(40, 5)",
        "176,619 × 4.845, the five premiums still to come",
        Q["prems"],
        AMBER,
        "The premiums still",
        0,
    ),
    ("prosp_val_pp(10)", "the difference: the policy value", Q["polval"], TEAL, "The difference", 0),
    (
        "surr_charge_pp(10)",
        "0.9% of 5,000,000 at the start, a third of it left",
        Q["charge"],
        RED,
        "Take off a small",
        0,
    ),
    ("pol_val_pp(10)", "the full surrender value", Q["full"], WHITE, "for leaving", 0.35),
    ("cv_pp(10)", "× 0.70 while premiums are due", Q["cv"], TEAL, "thirty percent", 0),
]


def s_calc(c, t, a, t0):
    T = lambda w, d=0: at("calc", w, d)
    head(c, t, a, t0, "The model", "The tenth anniversary, step by step")
    txt(c, "Projection[1], d = 10", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the tenth")), 1)
    on = [T(s[4], s[5] - 0.1) for s in STEP]
    for i, (n, l, v, col, *_) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 5 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 117
        card(c, 96, y, 1020, 103, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 51, 22, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 61, "s", 27, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 188, y + 46, "M", 25, WHITE, f)
        txt(c, l, 188, y + 80, "r", 24, SOFT, f)
        txt(c, f"{v:,.0f}", 1090, y + 66, "b", 42, col, f * h, 1)
    # the values of every anniversary, and the tenth of them
    each, tenth, gone = T("one for each", -0.1), T("Take the tenth", -0.1), P(t, on[0] - 0.2, on[0] + 0.1)
    if gone < 1:
        f = a * (1 - gone)
        n = 79 * io(P(t, each, tenth - 0.2))
        pick = P(t, tenth, tenth + 0.3)
        wrap(c, ["Surrender value at each anniversary,", "ages 31 to 109"], 1190, 270, "s", 29, SOFT, f * ap(t, each))
        for d in range(1, 80):
            h = CV[d] / SA * 520 * out(clamp(n - d + 1))
            rect(
                c,
                1190 + (d - 1) * 8,
                930 - h,
                6,
                h,
                WHITE if d == 10 and pick else TEAL,
                f * (1 if d == 10 else 1 - 0.7 * pick),
                1.5,
            )
        x = 1190 + 9 * 8 + 3
        line(c, x, 930 - CV[10] / SA * 520 - 14, x, 690, WHITE, f * pick, 3)
        txt(c, "the tenth", x + 2, 672, "b", 34, WHITE, f * pick, 0.5)
    B, K, w = 930, 610 / Q["cover"], 160
    xa, xb, xc = 1190, 1420, 1650
    q = a * ap(t, t0 + 0.4)
    line(c, 1176, B, 1824, B, MUTED, q, 2)
    up = lambda i, d=0.9: io(P(t, on[i], on[i] + d))

    def cap(x, y, l, v, col, f):
        txt(c, l, x + w / 2, y - 50, "s", 25, SOFT, f, 0.5)
        txt(c, yen(v), x + w / 2, y - 14, "b", 31, col, f, 0.5)

    # 1 the cover to come, and the part of it that premiums still to come will pay
    h1 = Q["cover"] * K
    h2 = Q["prems"] * K
    rect(c, xa, B - h1 * up(0), w, h1 * up(0), BLUE, a)
    cap(xa, B - h1, "The cover to come", Q["cover"], BLUE, a * ap(t, on[0] + 0.4))
    f = a * ap(t, on[1])
    rect(c, xa, B - h1, w, h2 * up(1), INK, f * 0.92)
    hatch(c, xa, B - h1, w, h2 * up(1), AMBER, f * 1.6)
    wrap(c, ["premiums", "to come"], xa + w / 2, B - h1 + h2 / 2, "b", 28, WHITE, a * ap(t, on[1] + 0.5), 0.5)
    # 2 the rest must be there already: the policy value, with the charge as a thin slice on top
    hv, hc, hf = Q["polval"] * K, Q["charge"] * K, Q["full"] * K
    f = a * ap(t, on[2])
    line(c, xa + w, B - hv, lerp(xa + w, xb, up(2, 0.5)), B - hv, WHITE, f, 2.5, [7, 8])
    rect(c, xb, B - hv, w * up(2, 0.7), hv, mix(TEAL, INK, 0.35), a)
    cap(xb, B - hv, "Policy value", Q["polval"], TEAL, a * ap(t, on[2] + 0.4))
    f = a * ap(t, on[3])
    rect(c, xb, B - hv - 1, w, hc + 2, RED, f)
    txt(c, "the charge", xb + w / 2, B - hv + 40, "s", 25, WHITE, f, 0.5)
    # 3 what is paid
    f = a * ap(t, on[4])
    line(c, xb + w, B - hf, lerp(xb + w, xc, up(4, 0.5)), B - hf, WHITE, f, 2.5, [7, 8])
    cut = 0.3 * hf * up(5)
    rect(c, xc, B - hf + cut, w * up(4, 0.7), hf - cut, TEAL, a)
    hatch(c, xc, B - hf, w, cut, WHITE, a)
    txt(c, "− 30%", xc + w / 2, B - hf * 0.85 + 12, "b", 32, WHITE, a * ap(t, on[5] + 0.5), 0.5)
    f = a * ap(t, T("the owner gets"))
    txt(c, "Owner gets", xc + w / 2, B - hf * 0.7 + 50, "s", 25, INK, f, 0.5)
    txt(c, yen(Q["cv"]), xc + w / 2, B - hf * 0.7 + 86, "b", 27, INK, f, 0.5)
    txt(
        c,
        "The interest of 1.468% and the charge are set so that the values follow a table that one insurer publishes.",
        96,
        966,
        "r",
        22,
        MUTED,
        a * ap(t, on[2]),
    )


def s_months(c, t, a, t0):
    T = lambda w, d=0: at("months", w, d)
    head(c, t, a, t0, "The model", "The months around the step")
    txt(c, "Projection[1], t = 168 to 182", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    N0, N, w = 168, 15, 82
    X = lambda m: 455 + m * 91.5
    q = a * ap(t, t0 + 0.3)
    pm, ev, ov, st, su = (
        T("the last premium"),
        T("Every month"),
        T("Then the premiums"),
        T("steps up"),
        T("fifteen percent"),
    )
    gone = T("leave in")
    s = (
        0.9 * P(t, pm - 0.1, pm + 0.4)
        + 10 * P(t, ev, ov)
        + io(P(t, st - 0.3, st + 0.3))
        + io(P(t, su, su + 0.5))
        + 2 * P(t, gone + 0.8, gone + 1.6)
    )
    live = P(t, pm - 0.2, pm + 0.1)
    on = lambda m: out(clamp(s - m + 0.1)) * live
    hi = min(N - 1, max(0, math.ceil(s + 0.0999) - 1))  # the month being calculated
    f = a * ap(t, T("In year fifteen"))
    line(c, X(0), 214, X(11) + w, 214, AMBER, f, 5)
    txt(c, "policy year 15", X(11) + w, 198, "s", 26, AMBER, f, 1)
    f = a * ap(t, ov + 0.5)
    line(c, X(12), 214, X(14) + w, 214, MUTED, f, 5)
    txt(c, "year 16", X(14) + w, 198, "s", 26, SOFT, f, 1)
    for y, h, n, l, col, tt in (
        (232, 92, "Premium", "once a year", AMBER, pm),
        (336, 184, "Policies in force", "of 1,000 sold", WHITE, T("a few policies")),
        (532, 204, "Surrender value", "¥ million, end of the month", TEAL, T("the surrender value")),
        (748, 172, "Surrenders paid", "¥, for each policy sold", TEAL, T("or surrender")),
    ):
        rect(c, 96, y, 1728, h, PANEL, q * 0.75, 16)
        f = q * lerp(0.5, 1, P(t, tt - 0.2, tt + 0.2))
        txt(c, n, 126, y + h / 2 - 4, "b", 34, col, f)
        txt(c, l, 126, y + h / 2 + 32, "r", 24, SOFT, f)
    rect(c, X(hi) - 4, 228, w + 8, 696, WHITE, a * live * 0.07, 12)
    for m in range(N):
        i = N0 + m
        x = X(m)
        e = on(m)
        now = m == hi and live
        txt(c, str(i), x + w / 2, 956, "M" if now else "m", 24, WHITE if now else MUTED, q, 0.5)
        if m == 0:
            rect(c, x, 244, w, 68, AMBER, a * e, 10)
            txt(c, "¥175k", x + w / 2, 287, "b", 25, INK, a * e, 0.5)
        else:
            circ(c, x + w / 2, 278, 4, DIM, q)
        # policies: at the start of the month, and the ones that leave during month 180
        n_ = 1000 * CF["pif"][i]
        h = n_ / 760 * 112 * e
        rect(c, x + 8, 508 - h, w - 16, h, mix(PANEL, SOFT, 0.6), a, 5)
        txt(c, f"{n_:,.0f}", x + w / 2, 508 - h - 10, "s", 26, WHITE, a * e, 0.5)
        if m == 12:
            z = io(P(t, su, su + 0.8))
            k = 1000 * CF["surge"][i] / 760 * 112
            rect(c, x + 8, 508 - h, w - 16, k * z, TEAL, a * e, 5)
        # the surrender value
        v = CF["cvm"][i]
        h = v / 2.95e6 * 150 * e
        rect(c, x + 8, 726 - h, w - 16, h, TEAL, a * (1 if m >= 11 else 0.55), 6)
        txt(c, f"{v / 1e6:.2f}", x + w / 2, 726 - h - 10, "s", 25, WHITE, a * e, 0.5)
        # what is paid out
        h = max(2.5, CF["surr"][i] / CF["surr"][180] * 120) * (e if m != 12 else io(P(t, gone - 0.2, gone + 0.9)))
        rect(c, x + 8, 910 - h, w - 16, h, TEAL, a, 3)
    z = P(t, st, st + 0.9)
    sparkle(c, X(11) + w / 2, 726 - 149, 46 * math.sin(math.pi * z), WHITE, a)
    f = a * ap(t, su + 0.2)
    txt(c, "15% of the owners leave,", X(12) - 16, 818, "s", 29, WHITE, f, 1)
    txt(c, f"with {yen(CF['cvm'][180])} each", X(12) - 16, 856, "r", 27, SOFT, a * ap(t, gone), 1)
    f = a * ap(t, gone + 0.5)
    txt(c, yen(CF["surr"][180]), X(12) + w / 2, 780, "b", 32, TEAL, f, 0.5)
    txt(c, "t", 430, 956, "m", 24, MUTED, q, 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    m0 = 174
    nx = T("starts from there", -0.35)
    s0, s1 = T("And so it goes", -0.1), T("forty-nine", 0.5)
    L_ = 181 + (NM - 182) * io(P(t, s0, s1)) ** 1.7
    s = max(m0, L_ - 9)
    last = min(NM - 1, int(L_ + 1e-6)) if t > nx else 180
    RH, Y = 62, 306
    cols = [
        ("t", 170, WHITE),
        ("age", 248, SOFT),
        ("in force", 400, WHITE),
        ("surrender value", 626, TEAL),
        ("deaths", 764, BLUE),
        ("surrenders", 944, TEAL),
        ("net cash flow", 1144, WHITE),
    ]
    card(c, 96, 226, 1068, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1148, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1068, 630))
    y = Y + (180 - s) * RH + 42
    for i in range(max(0, int(s) - 1), last + 1):
        yy = Y + (i - s) * RH + 42
        big = i == 180
        vis = q * (ap(t, nx + 0.2, 0.3) if i == 181 else 1)
        if big:
            rect(c, 104, yy - 41, 1052, RH - 4, TEAL, q * 0.2, 8)
        row = (  # in the last month everyone who is left dies, so there is no surrender value
            f"{i:,}",
            str(30 + i // 12),
            f"{CF['pif'][i]:.4f}",
            f"{CF['cvm'][i]:,.0f}" if i < NM - 1 else "–",
            f"{CF['death'][i]:,.0f}",
            f"{CF['surr'][i]:,.0f}",
            f"{CF['net'][i]:,.0f}".replace("-0", "0").replace("-", "−"),
        )
        for (n, x, col), v in zip(cols, row):
            txt(c, v, x, yy, "M" if big and n in ("surrenders", "net cash flow") else "m", 25, col, vis, 1)
    f = a * (1 - P(t, s0 + 0.5, s0 + 0.9))
    ln = P(t, T("starts from there", -0.3), T("starts from there", 0.4))
    poly(c, [(408, y - 8), (428, y - 8), (428, y + RH - 8), (414, y + RH - 8)], WHITE, f, 3.5, ln)
    rect(c, 300, y + RH - 34, 110, 46, WHITE, f * P(ln, 0.7, 1), 8, 3)
    c.restore()  # those who stay are next month's policies in force
    X = lambda g: 1330 + (g - 30) / 79 * 494
    F_ = lambda v: 850 - v / 5.5e6 * 430
    e = a * ap(t, t0 + 0.4)
    txt(c, f"{last + 1:,}", 1824, 326, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 372, "r", 28, MUTED, e, 1)
    grid(c, 1330, 1824, F_, ((0, "¥0"), (2.5e6, "¥2.5M"), (5e6, "¥5M")), e, 22)
    marks(c, X, 884, (30, 45, 60, 75, 90, 109), e)
    k = (last + 1) / 12
    U = [(X(30), F_(SA)), (X(30 + k), F_(SA))]
    V = [(X(30 + d), F_(CV[d] if d != 15 else PRE)) for d in range(16)] + [
        (X(30 + d), F_(val(CV, d))) for d in [j for j in range(15, 79) if j < k] + [min(k, 79)]
    ]
    area(c, V, [(p[0], 850) for p in V], TEAL, e * 0.22)
    line(c, *U[0], *U[1], BLUE, e, 5)
    poly(c, V, TEAL, e, 5)
    circ(c, *U[1], 8, BLUE, e)
    circ(c, *V[-1], 8, TEAL, e)
    txt(c, "Death benefit", 1342, F_(SA) - 16, "s", 25, BLUE, e)
    txt(c, "Surrender value", 1812, 820, "s", 25, WHITE, e * P(last, 480, 620), 1)
    f = a * ap(t, T("where the mortality"))
    z = P(t, T("where the mortality"), T("where the mortality", 1.0))
    line(c, X(109), F_(SA) - 30, X(109), 850, WHITE, f, 2.5, [7, 8])
    circ(c, X(109), F_(SA), 12 + 34 * z, WHITE, f * (1 - z), 4)
    txt(c, "109, the last age in the mortality table", 1824, 934, "r", 25, SOFT, f, 1)


def s_pair(c, t, a, t0):
    T = lambda w, d=0: at("pair", w, d)
    head(c, t, a, t0, "The results", "One policy, two prices")
    q = a * ap(t, t0 + 0.2)
    one, oth, mo, ea, fr, le = (
        T("One is the low"),
        T("The other"),
        T("and costs"),
        T("For an owner"),
        T("But from year"),
        T("and the low type"),
    )
    txt(c, "Male, 30, ¥5,000,000, paid in 15 years", 1824, 170, "r", 28, SOFT, a * ap(t, T("Same person")), 1)
    X = lambda y: 200 + y / 30 * 740
    Y = lambda v: 870 - v / 150 * 530
    txt(c, "Surrender value, as a share of the premiums paid", 200, 272, "s", 30, WHITE, q)
    grid(c, 200, 940, Y, ((0, "0%"), (50, "50%"), (150, "150%")), q)
    marks(c, X, 908, (0, 5, 10, 15, 20, 25, 30), q, "years since the start")
    line(c, 200, Y(100), 940, Y(100), AMBER, q, 3, [10, 9])
    txt(c, "100%", 186, Y(100) + 8, "s", 23, AMBER, q, 1)
    txt(c, "all premiums back", 212, Y(100) - 14, "r", 25, AMBER, q)
    sh = lambda D_, d: 100 * D_["cv"][d] / D_["paid"][d]
    f = a * ap(t, ea) * (1 - 0.6 * P(t, fr, fr + 0.4))
    lo1 = [(X(d), Y(sh(LO, d))) for d in range(1, 15)] + [(X(15), Y(100 * PRE / PAID))]
    fu1 = [(X(d), Y(sh(FU, d))) for d in range(1, 31)]
    area(c, fu1[:15], lo1, WHITE, f * 0.16)
    txt(c, "better for those who leave early", X(7.9), Y(33), "s", 27, WHITE, f, 0.5)
    line(c, X(7.9), Y(33) - 34, X(8.6), Y(76), WHITE, f, 2.5)
    u = io(P(t, one, oth + 0.2))
    full_low = lo1 + [(X(d), Y(sh(LO, d))) for d in range(15, 31)]
    poly(c, full_low, TEAL, a, 8, u)
    poly(c, fu1, WHITE, a, 7, io(P(t, oth, mo + 0.2)))
    f = a * ap(t, fr + 0.3)
    circ(c, X(15), Y(sh(LO, 15)), 12, WHITE, f, 4)
    txt(c, "year 15", X(15) - 20, Y(sh(LO, 15)) - 12, "b", 28, TEAL, f, 1)
    circ(c, X(20.25), Y(100), 12, WHITE, f, 4)
    txt(c, "year 21", X(20.25) + 10, Y(100) + 46, "b", 28, WHITE, f)
    # the table
    x0, xl, xf = 1010, 1560, 1794
    card(c, x0, 232, 814, 700, LINE, q, 20)
    for x, s1, s2, col, s in (
        (xl, "Low type", "Projection[1]", TEAL, one),
        (xf, "Full value", "Projection[2]", WHITE, oth),
    ):
        txt(c, s1, x, 288, "b", 33, col, a * ap(t, s), 1)
        txt(c, s2, x, 322, "m", 21, MUTED, a * ap(t, T("two policies", 0.2 if x == xf else 0)), 1)
    rows = (
        ("Premium, a year", PR, FU["prem"], AMBER, one, mo, yen(FU["prem"] - PR) + " more", mo + 0.5),
        ("Leaving after 5 years", CV[5], FU["cv"][5], WHITE, ea, ea, "", 0),
        ("after 10 years", CV[10], FU["cv"][10], WHITE, ea + 0.3, ea + 0.3, "", 0),
        ("after 15 years", CV[15], FU["cv"][15], WHITE, fr, fr, "the same", T("worth the same")),
        (
            "Premiums paid in all",
            PAID,
            FU["paid"][15],
            AMBER,
            le,
            le,
            yen(FU["paid"][15] - PAID) + " less",
            T("half a million"),
        ),
    )
    for j, (n, v1, v2, col, s1, s2, nt, s3) in enumerate(rows):
        y = 346 + j * 117
        line(c, x0 + 24, y, x0 + 790, y, LINE, q, 1.5)
        act = P(t, s2, s2 + 0.3)
        txt(c, n, x0 + 30, y + 56, "s" if act else "r", 28, mix(DIM, SOFT, max(act, P(t, s1, s1 + 0.3))), q)
        better = (ea + 0.6, 2) if j in (1, 2) else (le + 0.4, 1) if j == 4 else None
        for k, (x, v, s) in enumerate(((xl, v1, s1), (xf, v2, s2))):
            f = a * ap(t, s)
            b = ap(t, better[0]) if better and better[1] == k + 1 else 0
            z = tw(yen(v), "b", 32)
            rect(c, x - z - 14, y + 20, z + 28, 52, TEAL if k == 0 else WHITE, a * b * 0.22, 10)
            txt(c, yen(v), x, y + 57, "b" if j in (0, 4) or b > 0.5 else "s", 32, col, f, 1)
        if nt:
            txt(c, nt, xl if j == 4 else xf, y + 98, "s", 25, TEAL if j == 4 else SOFT, a * ap(t, s3), 1)


def s_unpaid(c, t, a, t0):
    T = lambda w, d=0: at("unpaid", w, d)
    head(c, t, a, t0, "The results", "Pay once, then stop")
    once, stop, step, lean, fu, th, lo, ju = (
        T("pay once"),
        T("and stop"),
        T("The loan steps"),
        T("But it can"),
        T("At the full"),
        T("for thirteen"),
        T("At seventy"),
        T("for just"),
    )
    txt(c, "Same premium, same loan: only the surrender value differs", 1824, 170, "r", 28, SOFT, a * ap(t, lean), 1)
    up = 1 + D["rates"]["loan"]
    for k, (n, pt_, U, col, s0, s1, share) in enumerate(
        (
            ("Lending against the full value", "Projection[6]", D["one_full"], WHITE, fu, th, 1.0),
            ("Lending against 70% of it", "Projection[5]", D["one_low"], TEAL, lo, ju, 0.7),
        )
    ):
        x0 = 96 + k * 880
        q = a * ap(t, t0 + 0.2 + k * 0.1)
        lit = ap(t, s0)
        card(c, x0, 232, 848, 704, mix(LINE, col, lit), q, 20, sw=2 + lit)
        txt(c, n, x0 + 36, 290, "b", 36, WHITE, q)
        txt(c, pt_, x0 + 812, 288, "m", 23, MUTED, q, 1)
        B, K, w = 836, 380 / 3.05e6, 44
        X = lambda y: x0 + 38 + (y - 1) * 51.8
        end = U["ends"]
        # the year reached: one premium paid, one lent, and then as far as the surrender value carries the loan
        r = 1 + io(P(t, step, step + 0.7)) + (end - 2) * io(P(t, s0 + 0.3, s1 + 0.9))
        line(c, x0 + 30, B, x0 + 818, B, MUTED, q, 2)
        g0, hi = ap(t, t0 + 0.4, 0.9), ap(t, lean + 0.4)
        for y in range(1, 16):
            x = X(y)
            v = share * V_[y] * K * g0
            in_ = P(r, y - 1, y) if y > 1 else ap(t, once)
            rect(c, x, B - v, w, v, col, q * (lerp(0.14, 0.24, hi) + 0.3 * in_ * (y <= end)), 4)
            rect(c, x, B + 14, w, 20, LINE, q * 0.5, 4)
            if y == 1:
                rect(c, x, B + 14, w, 20, AMBER, a * ap(t, once), 4)
            elif y <= end:  # the loan so far, and this year's premium with its interest: what the value has to cover
                rect(c, x, B + 14, w, 20, PINK, a * in_, 4)
                h = (U["loan"][y - 1] + PR * up) * K * in_
                rect(c, x + 6, B - h, w - 12, h, PINK, a, 3)
            if y == 2:
                f = a * ap(t, stop) * (1 - P(t, step, step + 0.3))
                rect(c, x, B + 14, w, 20, RED, f, 4, 3)
            txt(c, str(y), x + w / 2, B + 66, "r", 22, MUTED, q, 0.5)
        g = a * ap(t, s1 if k else s1 + 0.7)
        xe = X(end + 1) - 4
        line(c, xe, B - (400 if k == 0 else 150), xe, B + 40, RED, g, 5)
        # the result, in words
        f = a * ap(t, s1)
        tx = x0 + 36 if k == 0 else x0 + 220
        big = str(U["lent"])
        txt(c, big, tx, 430, "b", 120, PINK, f)
        bx = tx + tw(big, "b", 120) + 22
        txt(c, "premiums lent" if U["lent"] > 1 else "premium lent", bx, 378, "s", 34, WHITE, f)
        txt(c, f"the policy ends after {end} years", bx, 424, "r", 28, SOFT, f)
        f = a * ap(t, s1 + (0.6 if k else 1.2))
        txt(c, f"The next one needs {yen(U['need'])}.", tx + 4, 502, "s", 27, WHITE, f)
        txt(c, f"There is {yen(share * V_[end + 1])}.", tx + 4, 540, "s", 27, TEAL if k else SOFT, f)
    for x, l, col, s in ((700, "paid by the owner", AMBER, once), (980, "lent by the insurer", PINK, step)):
        key(c, x, 976, l, col, a * ap(t, s), 25)
    txt(c, "Pink bars: the loan so far, and the year’s premium", 96, 966, "r", 21, MUTED, a * ap(t, step))
    txt(c, "with interest. Behind them: the surrender value.", 96, 992, "r", 21, MUTED, a * ap(t, step))
    txt(c, "policy year", 1824, 976, "r", 23, MUTED, a * ap(t, t0 + 0.4), 1)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    X0, BW = 200, 1624 / 80
    X = lambda i: X0 + i * BW
    q = a * ap(t, t0 + 0.2)
    # the chance that the policy is in force
    e = io(P(t, T("the chance"), T("Out come", 0.3)))
    I = lambda v: 372 - v * 130
    line(c, X0, 372, X(80), 372, MUTED, q, 2)
    txt(c, "100%", X0 - 14, 250, "r", 22, MUTED, q, 1)
    txt(c, "0%", X0 - 14, 380, "r", 22, MUTED, q, 1)
    L = [(X(m / 12), I(CF["pif"][m])) for m in list(range(0, 181, 12)) + [181] + list(range(192, NM, 12))]
    if e > 0:
        xe = lerp(X0, L[-1][0], e)
        L = [p for p in L if p[0] < xe] + [(xe, float(np.interp(xe, *zip(*L))))]
        area(c, L, [(x, 372) for x, _ in L], WHITE, q * 0.14)
        poly(c, L, WHITE, q, 5)
    txt(c, "Chance the policy is still in force", X(17.5), 262, "s", 28, WHITE, a * ap(t, T("the chance")))
    t1, t2, t3, t5 = T("fifteen years"), T("one wave"), T("then claims"), T("Three quarters")
    K, Z = 0.00083, 628
    f = a * ap(t, t0 + 0.3)
    line(c, X0, Z, X(80), Z, MUTED, f, 2)
    for v in (150000, -100000, -200000, -300000):
        line(c, X0, Z - v * K, X(80), Z - v * K, LINE, f, 1.2)
        txt(c, f"{'−' if v < 0 else ''}¥{abs(v) // 1000}k", X0 - 14, Z - v * K + 8, "r", 22, MUTED, f, 1)
    g = lambda s, i, d=0.02: out(P(t, s + i * d, s + i * d + 0.5))
    for i in range(80):
        x, w = X(i) + 2, BW - 4
        h = YR["prem"][i] * K * g(t1, i, 0.05)
        rect(c, x, Z - h, w, h, AMBER, a, 2)
        less = 1 - 0.55 * P(t, t5, t5 + 0.4)  # for everything but the death claims after year 40
        y = Z
        for k, col, s in (
            ("surr", TEAL, g(t2, abs(i - 15), 0.02)),
            ("death", BLUE, g(t3, i, 0.012)),
            ("ec", MUTED, g(T("and expenses"), i, 0.01)),
        ):
            v = (YR["exp"][i] + YR["comm"][i] if k == "ec" else YR[k][i]) * K * s
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - 1), col, a * (1 if k == "death" and i >= 40 else less), 2)
            y += v
    for l, col, s, x in (
        ("Premiums", AMBER, t1, 700),
        ("Surrenders", TEAL, t2, 890),
        ("Death claims", BLUE, t3, 1100),
        ("Expenses, commission", MUTED, T("and expenses"), 1330),
    ):
        key(c, x, 440, l, col, a * ap(t, s))
    f2 = a * ap(t, T("for decades"), 0.3)
    NL = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(80)]
    poly(c, NL, WHITE, f2, 4, io(P(t, T("for decades"), T("for decades", 1.1))))
    line(c, 1692, 432, 1732, 432, WHITE, f2, 4)
    txt(c, "Net", 1744, 440, "s", 26, WHITE, f2)
    f = a * ap(t, t2 + 0.5)
    txt(c, yen(YR["surr"][15]) + " in year 16,", X(16) + 20, 872, "b", 31, TEAL, f)
    txt(c, "most of it in a single month", X(16) + 20, 910, "r", 26, SOFT, f)
    f = a * ap(t, t5)
    e = io(P(t, t5, t5 + 0.9))
    yb = 726
    line(c, X(40), yb, lerp(X(40), X(80), e), yb, BLUE, f, 5)
    line(c, X(40), yb - 12, X(40), yb + 2, BLUE, f, 5)
    line(c, X(80), yb - 12, X(80), yb + 2, BLUE, f * P(e, 0.95, 1), 5)
    txt(c, f"{100 * sum(YR['death'][40:]) / sum(YR['death']):.0f}%", X(60), yb + 78, "b", 64, BLUE, f, 0.5)
    txt(c, "of the death claims come after year 40", X(60), yb + 120, "r", 29, SOFT, f, 0.5)
    f = a * ap(t, t0 + 0.3)
    for y_ in (1, 10, 20, 30, 40, 50, 60, 70, 80):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 958, "r", 23, MUTED, f, 0.5)
    txt(c, "policy year", X(80), 988, "r", 22, MUTED, f, 1)
    txt(c, "Projection[1], expected amounts per year for one policy, undiscounted", X0, 988, "r", 22, MUTED, f)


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
            ("WholeLife_JP_S", "the model", "the model"),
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
    txt(c, "jplib/products/whole_life", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "loan"), ("The model", "model", "repeat"), ("The results", "pair", "cash")],
)
