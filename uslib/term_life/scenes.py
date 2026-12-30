"""Term Life explainer: the product, and the Term_US_S model of uslib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__)
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, blue the death benefit and the claims that pay it, red the chance of dying,
# teal policies in force, pink lapses, purple conversion, grey commission, expenses and tax.
D = film.data
G = D["2"]  # model point 2: male 35, $100,000, 10-year level term; one value per policy month
N = G["n"]
SHOCK = 12 * int(G["term"]) - 1  # the last month of the level period, t = 119
AP = G["ap"][::12]
COST = [q * G["face"] for q in G["q"][::12]]  # by policy year: the yearly premium, and the chance of dying x $100,000
YR = {k: v for k, v in G["year"].items()}
YR["cost"] = [a + b + e for a, b, e in zip(YR["commissions"], YR["expenses"], YR["premium_taxes"])]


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


def dashbox(c, x, y, w, h, col, a, r=14, sw=3):
    if a > 0.004:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, [14, 11]))


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    x0, pw, y0, k = 1066, 47, 846, 60 / 140
    b0, yr, more = T("a fixed premium", -0.1), T("for a fixed"), T("Here is", 0.2)
    q = ap(t, 0.3, 0.8)
    w10 = 10 * pw - 9
    e = io(P(t, 0.5, 2.2))
    rect(c, x0, 232, w10 * e, 126, BLUE, a * q * 0.9, 14)
    txt(c, "Coverage", x0 + w10 / 2, 310, "b", 44, INK, a * q * P(e, 0.7, 1), 0.5)
    g = a * ap(t, more, 0.8)
    dashbox(c, x0 + 10 * pw, 232, 6 * pw - 9, 126, BLUE, g * 0.9)
    for i in range(16):
        s = b0 + i * 0.1 if i < 10 else more + 0.1 + (i - 10) * 0.13
        e = out(P(t, s, s + 0.55))
        h = AP[i] * k * e
        x = x0 + i * pw
        if i < 10:
            rect(c, x, y0 - h, pw - 9, h, AMBER, a, 5)
        else:
            rect(c, x, y0 - h, pw - 9, h, AMBER, a * 0.2, 5)
            rect(c, x, y0 - h, pw - 9, h, AMBER, a * 0.85 * P(e, 0, 0.2), 5, 3)
    f = a * ap(t, yr)
    line(c, x0, 878, x0 + w10, 878, SOFT, f, 3)
    line(c, x0, 868, x0, 888, SOFT, f, 3)
    line(c, x0 + w10, 868, x0 + w10, 888, SOFT, f, 3)
    txt(c, "Level premium", x0 + w10 / 2, 928, "s", 34, AMBER, f, 0.5)
    for i, s in enumerate(("Term", "Life")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 92, 420 + i * 214 + 30 * (1 - v), "b", 226, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 742 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uslib · Term_US_S", 104, 820 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Pure protection")
    q = a * ap(t, t0 + 0.2)
    die, pays, nots, back = T("dies during"), T("the policy pays"), T("If not"), T("nothing comes")
    for r, (y, name, last, t1, t2) in enumerate(
        (
            (236, "If the insured dies during the term", 6, t0 + 0.5, die + 0.5),
            (596, "If the insured outlives it", 10, nots - 0.1, nots + 0.9),
        )
    ):
        f = q * (1 if r == 0 else lerp(0.4, 1, P(t, nots - 0.2, nots + 0.2)))
        card(c, 96, y, 872, 334, (BLUE if t > pays else LINE) if r == 0 else (SOFT if t > back else LINE), f, 20)
        txt(c, name, 134, y + 60, "s", 34, WHITE, f)
        s = P(t, t1, t2) * last
        yb = y + 262
        for i in range(10):
            x = 134 + i * 50
            rect(c, x, yb - 84, 38, 84, DIM, f * 0.28, 6)
            e = out(clamp(s - i))
            rect(c, x, yb - 84 * e, 38, 84 * e, AMBER, f, 6)
            txt(c, str(i + 1), x + 19, yb + 32, "r", 22, MUTED, f, 0.5)
        if r == 0:
            e = a * ap(t, die + 0.35)
            x = 134 + 5 * 50 + 19
            line(c, x, yb - 140, x, yb - 92, RED, e, 4)
            circ(c, x, yb - 146, 11, RED, e)
            txt(c, "dies in year 6", x + 24, yb - 136, "s", 27, RED, e)
            e = ap(t, pays, 0.6)
            rect(c, 664, y + 88 + 214 * (1 - e), 270, 214 * e, BLUE, a, 14)
            txt(c, "$100,000", 799, y + 192, "b", 47, INK, a * P(e, 0.6, 1), 0.5)
            txt(c, "face amount", 799, y + 234, "s", 27, INK, a * P(e, 0.7, 1), 0.5)
        else:
            e = a * ap(t, back)
            dashbox(c, 664, y + 88, 270, 214, SOFT, e)
            txt(c, "$0", 799, y + 192, "b", 58, WHITE, e, 0.5)
            txt(c, "nothing comes back", 799, y + 236, "r", 24, SOFT, e, 0.5)
    for i, (s, w_) in enumerate((("No account", "There is no account"), ("No cash value", "and no cash"))):
        f = a * ap(t, T(w_))
        x = 1036 + i * 404
        card(c, x, 236, 384, 96, LINE, f, 16)
        cross(c, x + 50, 284, 13, SOFT, f, P(t, T(w_, 0.2), T(w_, 0.7)))
        txt(c, s, x + 88, 297, "s", 36, WHITE, f)
    # one year's premium against the coverage, to scale: $100,000 is 714 squares of $140
    cost, cov = T("So it costs"), T("for a hundred thousand", -0.2)
    f = a * ap(t, cost)
    gx, gy, cp, cs = 1036, 442, 23, 19
    mv = io(P(t, cov, cov + 0.7))
    cx, cy = gx, gy + 20 * cp
    for r in range(21):
        for k in range(34):
            if (r, k) == (20, 0):
                continue
            d = math.hypot(k, 20 - r) / 39
            rect(
                c,
                gx + k * cp,
                gy + r * cp,
                cs,
                cs,
                BLUE,
                a * 0.8 * out(P(t, cov + 0.3 + d * 0.9, cov + 0.6 + d * 0.9)),
                4,
            )
    z = lerp(250, cs, mv)
    x = lerp(1305, cx, mv)
    y = lerp(500, cy, mv)
    rect(c, x, y, z, z, AMBER, f, lerp(24, 4, mv))
    g = f * (1 - P(mv, 0, 0.25))
    txt(c, "$140", x + z / 2, y + z / 2 + 8, "b", 84, INK, g, 0.5)
    txt(c, "a year", x + z / 2, y + z / 2 + 58, "s", 34, INK, g, 0.5)
    txt(c, "$100,000 of coverage", gx, 408, "b", 42, BLUE, a * ap(t, cov + 0.3))
    g = a * ap(t, cov + 0.7)
    line(c, cx + 9, cy + 24, cx + 9, 944, AMBER, g, 3)
    line(c, cx + 9, 944, cx + 30, 944, AMBER, g, 3)
    txt(c, "$140: one year’s premium, to scale", cx + 42, 954, "s", 30, AMBER, g)


def s_level(c, t, a, t0):
    T = lambda w, d=0: at("level", w, d)
    head(c, t, a, t0, "How it works", "A level premium")
    q = a * ap(t, t0 + 0.2)
    y0, k = 888, 3.15
    rt, fe, gu, ri, ea, la = (
        T("a rate for each"),
        T("and a flat"),
        T("It is guaranteed"),
        T("But the chance"),
        T("In the early"),
        T("In the last two"),
    )
    x, w = 110, 190
    e1, e2 = out(P(t, rt, rt + 0.7)), out(P(t, fe, fe + 0.7))
    hf, hr = 65 * k, 75 * k
    top = y0 - hf - hr
    rect(c, x, y0 - hf, w, hf * e2, mix(AMBER, INK, 0.3), a, 8)
    rect(c, x, top - 4 + hr * (1 - e1), w, hr * e1, AMBER, a, 8)
    line(c, x - 14, y0 + 4, x + w + 14, y0 + 4, MUTED, q, 2)
    f = a * ap(t, rt + 0.2)
    yy = top + 46
    txt(c, "Rate", x + w + 40, yy, "s", 36, WHITE, f)
    txt(c, "$0.75 per $1,000", x + w + 40, yy + 42, "r", 29, SOFT, f)
    txt(c, "× 100", x + w + 40, yy + 78, "r", 29, SOFT, f)
    txt(c, "$75", x + w / 2, top + hr / 2 + 14, "b", 50, INK, f, 0.5)
    f = a * ap(t, fe + 0.2)
    yy = y0 - hf + 72
    txt(c, "Policy fee", x + w + 40, yy, "s", 36, WHITE, f)
    txt(c, "the same for", x + w + 40, yy + 42, "r", 29, SOFT, f)
    txt(c, "any face amount", x + w + 40, yy + 78, "r", 29, SOFT, f)
    txt(c, "$65", x + w / 2, y0 - hf / 2 + 18, "b", 50, INK, f, 0.5)
    f = a * ap(t, fe + 0.8)
    txt(c, "$140 a year", x, top - 34, "b", 56, AMBER, f)
    X = lambda i: 790 + i * 104
    cw = 86
    Y = lambda v: y0 - v * k
    line(c, 780, y0 + 4, X(10) - 8, y0 + 4, MUTED, q, 2)
    for i in range(10):
        e = out(P(t, gu + i * 0.12, gu + 0.5 + i * 0.12))
        rect(c, X(i), Y(140 * e), cw, 140 * k * e, AMBER, a * 0.2, 6)
        r = out(P(t, ri + 0.1 + i * 0.13, ri + 0.7 + i * 0.13))
        v = COST[i]
        if i < 8:
            hatch(c, X(i), Y(140), cw, (140 - v) * k, AMBER, a * ap(t, ea) * 0.9)
        rect(c, X(i), Y(v * r), cw, v * k * r, RED, a * 0.92, 6)
        txt(
            c,
            usd(v),
            X(i) + cw / 2,
            max(Y(v * r) + 38, Y(140) + 42 if i > 7 else 0),
            "b",
            29,
            INK,
            a * P(r, 0.5, 1),
            0.5,
        )
        txt(c, str(35 + i), X(i) + cw / 2, 930, "r", 26, MUTED, q, 0.5)
        g = a * ap(t, (ea if i < 8 else la) + (i % 8) * 0.06)
        d = 140 - v
        txt(
            c,
            f"+{d:.0f}" if d > 0 else f"−{-d:.0f}",
            X(i) + cw / 2,
            (Y(140) if d > 0 else Y(v)) - 18,
            "b",
            30,
            AMBER if d > 0 else RED,
            g,
            0.5,
        )
    txt(c, "age", 760, 930, "r", 26, MUTED, q, 1)
    e = io(P(t, gu, gu + 1.6))
    poly(c, [(X(0), Y(140)), (X(9) + cw, Y(140))], AMBER, a, 6, e)
    f = a * ap(t, gu + 0.3)
    circ(c, 800, 252, 9, AMBER, f)
    txt(c, "Premium: $140 every year, guaranteed", 824, 263, "s", 31, AMBER, f)
    f = a * ap(t, ri + 0.1)
    circ(c, 800, 302, 9, RED, f)
    txt(c, "Cost of the risk: chance of dying × $100,000", 824, 313, "s", 31, RED, f)


def s_choices(c, t, a, t0):
    T = lambda w, d=0: at("choices", w, d)
    head(c, t, a, t0, "How it works", "Three choices")
    q = a * ap(t, t0 + 0.2)
    one, two, three = T("One:", -0.1), T("Two:", -0.1), T("Three:", -0.1)
    x0, pw, yb = 110, 66, 640
    s = P(t, t0 + 0.3, T("the owner")) * 10
    txt(c, "Level period", x0, yb + 88, "s", 34, AMBER, q)
    txt(c, "ten years, $140 a year", x0, yb + 126, "r", 27, SOFT, q)
    line(c, x0, yb + 5, x0 + 10 * pw - 14, yb + 5, MUTED, q, 2)
    for i in range(10):
        e = out(clamp(s - i))
        rect(c, x0 + i * pw, yb - 96 * e, pw - 14, 96 * e, AMBER, a, 7)
        txt(c, str(i + 1), x0 + i * pw + 26, yb + 38, "r", 24, MUTED, q, 0.5)
    nx, ny = 850, yb - 48
    g = a * ap(t, T("the owner has"))
    pulse = 1 + 0.12 * math.sin(t * 4)
    circ(c, nx, ny, 34 * pulse, INK, g)
    circ(c, nx, ny, 34 * pulse, WHITE, g, 5)
    txt(c, "?", nx, ny + 15, "b", 42, WHITE, g * (1 - P(t, one, one + 0.3)), 0.5)
    cx, cw, ch = 1096, 728, 206
    for k, (tt, y, col, n, l1, l2) in enumerate(
        (
            (one, 236, PURPLE, "Convert", "Swap it for a permanent policy.", "No new health check."),
            (two, 488, PINK, "Let it go", "The coverage ends.", "Nothing owed, nothing paid back."),
            (three, 740, TEAL, "Keep it", "Renews every year, up to age 95.", "No new health check."),
        )
    ):
        f = a * ap(t, tt) * (1 - 0.5 * (P(t, (two, three, 1e9)[k], (two, three, 1e9)[k] + 0.4)) if k < 2 else 1)
        m = y + ch / 2
        if k:
            pipe(
                c,
                [(nx + 38, ny), (970, ny), (970, m), (cx, m)] if k == 1 else [(nx, ny + 38), (nx, m), (cx, m)],
                t,
                col,
                f,
                6,
                0.4,
                8,
            )
        else:  # converting is open during the level period, not only at its end
            e = P(t, one, one + 0.7)
            line(c, x0, yb - 128, x0 + (10 * pw - 14) * e, yb - 128, PURPLE, f, 5)
            line(c, x0, yb - 128, x0, yb - 112, PURPLE, f, 5)
            line(c, x0 + 10 * pw - 14, yb - 128, x0 + 10 * pw - 14, yb - 112, PURPLE, f * P(e, 0.9, 1), 5)
            pipe(c, [(x0 + 5 * pw - 7, yb - 130), (x0 + 5 * pw - 7, m), (cx, m)], t, PURPLE, f, 7, 0.35, 8)
            txt(c, "any time before the end,", x0 + 5 * pw + 22, m + 50, "s", 28, PURPLE, f)
            txt(c, "and before age 70", x0 + 5 * pw + 22, m + 86, "s", 28, PURPLE, f)
        card(c, cx, y, cw, ch, col, f, 20)
        circ(c, cx + 62, m, 32, col, f)
        txt(c, str(k + 1), cx + 62, m + 14, "b", 40, INK, f, 0.5)
        txt(c, n, cx + 122, y + 74, "b", 48, WHITE, f)
        txt(c, l1, cx + 122, y + 122, "r", 30, SOFT, f)
        txt(c, l2, cx + 122, y + 162, "r", 30, SOFT, f)
        if k == 2:
            for j in range(5):
                e = out(P(t, three + 0.5 + j * 0.12, three + 1.0 + j * 0.12))
                h = (17, 25, 35, 47, 62)[j] * e
                rect(c, cx + 566 + j * 26, y + 82 - h, 19, h, AMBER, f, 4)


def s_jump(c, t, a, t0):
    T = lambda w, d=0: at("jump", w, d)
    head(c, t, a, t0, "How it works", "The price of staying")
    q = a * ap(t, t0 + 0.2)
    X0, X1, y0, H = 230, 1824, 880, 590
    jp, th, up, last = T("jumps from"), T("to seven", 0.15), T("From then on"), T("In the very last", -0.1)
    z = io(P(t, last - 0.3, last + 2.2))
    yrs = 20 * 3**z
    top = 1750 * (86000 / 1750) ** z
    bw = (X1 - X0) / yrs
    Y = lambda v: y0 - v / top * H
    n = month_at(
        t, [(t0 + 0.2, 0), (T("In year eleven"), 10), (jp, 10), (th, 11), (up, 11), (last - 0.4, 20), (last + 2.0, 60)]
    )
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(0, 210, X1 + 2, 780))
    for st in (500, 1000, 2500, 5000, 10000, 20000):  # gridlines for whichever step suits the zoom
        sp = st / top * H
        al = clamp((sp - 90) / 40) * (1 - clamp((sp - 210) / 60))
        if al > 0:
            v = st
            while Y(v) > 250:
                line(c, X0, Y(v), X1, Y(v), LINE, q * al, 1.5)
                txt(c, usd(v), X0 - 14, Y(v) + 8, "r", 24, MUTED, q * al, 1)
                v += st
    line(c, X0, y0 + 3, X1, y0 + 3, MUTED, q, 2)
    txt(c, "$0", X0 - 14, y0 + 8, "r", 24, MUTED, q, 1)
    for i in range(60):
        e = out(clamp(n - i))
        x = X0 + i * bw
        h = max(1.5, y0 - Y(AP[i])) * e
        if x < X1 and e > 0:
            rect(c, x + bw * 0.08, y0 - h, bw * 0.84, h, AMBER if i > 9 else mix(AMBER, INK, 0.12), a, min(6, bw * 0.1))
        if i % 5 == 0 and x + bw / 2 < X1 - 16:
            txt(c, str(35 + i), x + bw / 2, 922, "r", 26, MUTED, q, 0.5)
    txt(c, "age", X0 - 14, 922, "r", 26, MUTED, q, 1)
    c.restore()
    k = max(0, int(math.ceil(n)) - 1)
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(35 + k), 1824, 146, "b", 72, WHITE, q, 1)
    f = a * ap(t, jp) * (1 - P(z, 0.02, 0.2))
    txt(c, "$140", X0 + 5 * bw, Y(140) - 24, "b", 46, AMBER, f, 0.5)
    g = a * ap(t, th + 0.1) * (1 - P(z, 0.02, 0.2))
    txt(c, "$764", X0 + 10.92 * bw, Y(764) - 22, "b", 56, WHITE, g, 1)
    arrow(c, X0 + 7.2 * bw, Y(290), X0 + 9.7 * bw, Y(640), PINK, g, 5, P(t, th, th + 0.4))
    txt(c, "5.5 times", X0 + 7.7 * bw, 660, "b", 44, WHITE, g, 1)
    txt(c, "the level premium", X0 + 7.7 * bw, 698, "r", 28, SOFT, g, 1)
    f = a * P(z, 0.985, 1)
    txt(c, usd(AP[59]), 1730, 406, "b", 76, WHITE, f, 1)
    txt(c, "in the last year, for $100,000 of coverage", 1730, 450, "r", 30, SOFT, f, 1)


_r = np.random.default_rng(11)
SICK = set(int(v) for v in _r.choice(100, 14, replace=False))
STAY = set(sorted(SICK)[:9]) | set(
    int(v) for v in _r.choice([i for i in range(100) if i not in SICK], 11, replace=False)
)
OUT = {i: float(v) for i, v in zip((i for i in range(100) if i not in STAY), _r.random(80))}
SEAT = {i: j for j, i in enumerate(sorted(STAY, key=lambda i: (i not in SICK, i)))}


def s_stay(c, t, a, t0):
    T = lambda w, d=0: at("stay", w, d)
    head(c, t, a, t0, "How it works", "Who stays?")
    q = a * ap(t, t0 + 0.2)
    lv, gd, pr, lf = T("most owners"), T("Those in good"), T("Those in poor"), T("What is left", 0.1)
    mv = io(P(t, lf, lf + 1.3))
    for i in range(100):
        x, y = 150 + i % 10 * 84, 286 + i // 10 * 68
        sick = i in SICK
        col = mix(TEAL, RED, (1 if sick else 0) * P(t, pr - 0.2, pr + 0.3))
        e = ap(t, t0 + 0.15 + (i % 10 + i // 10) * 0.025)
        if i in STAY:
            j = SEAT[i]
            tx, ty = 230 + j % 5 * 150, 344 + j // 5 * 162
            person(c, lerp(x, tx, mv), lerp(y, ty, mv), lerp(38, 82, mv), col, a * e)
        else:
            s = lv + 0.1 + OUT[i] * 1.9
            u = P(t, s, s + 0.9)
            person(c, x, y, 38, DIM, a * 0.3 * (1 - mv), 2) if u > 0.6 else None
            person(c, x - 60 * io(u), y, 38, mix(col, PINK, P(u, 0, 0.35)), a * e * (1 - P(u, 0.35, 1)))
    f = a * ap(t, gd)
    circ(c, 160, 954, 10, TEAL, f)
    txt(c, "in good health", 184, 964, "r", 28, SOFT, f)
    f = a * ap(t, pr)
    circ(c, 420, 954, 10, RED, f)
    txt(c, "in poor health", 444, 964, "r", 28, SOFT, f)
    txt(c, "an illustration", 912, 964, "r", 24, MUTED, q, 1)
    x0, w = 1090, 690

    def rng(y, tt, head_, sub, lo, hi, L0, L1, l0, l1, col, ticks):
        f = a * ap(t, tt)
        X = lambda v: x0 + (v - L0) / (L1 - L0) * w
        e = io(P(t, tt + 0.2, tt + 1.2))
        card(c, 1046, y, 778, 292, col, f, 20)
        txt(c, head_, x0, y + 58, "s", 34, WHITE, f)
        txt(c, sub, x0, y + 98, "r", 26, SOFT, f)
        rect(c, x0, y + 186, w, 24, INK, f, 12)
        rect(c, X(lo), y + 186, (X(hi) - X(lo)) * e, 24, col, f, 12)
        txt(c, l0, X(lo) - 4, y + 168, "b", 40, col, f)
        txt(c, l1, X(hi) + 4, y + 168, "b", 40, col, f * P(e, 0.8, 1), 1)
        for v, l in ticks:
            txt(c, l, X(v), y + 248, "r", 23, MUTED, f, 0 if v == L0 else 1 if v == L1 else 0.5)

    txt(c, "What the industry has seen", x0 - 44, 262, "s", 30, MUTED, a * ap(t, lv + 0.2))
    rng(
        286,
        lv + 0.3,
        "Policies that lapse at the jump",
        "rising with the size of the premium jump",
        27,
        96,
        0,
        100,
        "27%",
        "96%",
        PINK,
        ((0, "0%"), (50, "50%"), (100, "100%")),
    )
    rng(
        610,
        pr,
        "Deaths in the year after the jump",
        "as a multiple of the level-period rate",
        1.54,
        10.66,
        0,
        11,
        "1.5×",
        "10.7×",
        RED,
        ((1, "1×"), (5, "5×"), (10, "10×")),
    )
    txt(
        c,
        "Source: SOA, U.S. Post-Level Term Lapse & Mortality Experience, 2021",
        1046,
        940,
        "r",
        22,
        MUTED,
        a * ap(t, lv + 0.6),
    )


CSVS = [
    ("model_point_table", "who is insured, and for how much"),
    ("premium_rates", "the premium, year by year"),
    ("mort_table", "the chance of dying, by age"),
    ("class_factor_table", "a factor for each rate class"),
    ("shock_lapse_table", "lapses at the jump, by its size"),
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Term_US_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 500, 128, "built with modelx", TEAL, f, 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.12, da + 0.55 + i * 0.12))
        y = 292 + i * 118
        card(c, 96, y, 440, 98, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 42, "m", 25, WHITE, f)
        txt(c, l, 120, y + 76, "r", 23, MUTED, f)
        pipe(
            c,
            [(538, y + 49), (604, y + 49), (680, 577)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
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
    for i, (l1, l2, l3) in enumerate(
        (
            ("Male 35, 10-year term", "after the jump, mortality ×3.50,", "set by hand"),
            ("The same policy", "after the jump, mortality ×3.45,", "from the model’s rule"),
        )
    ):
        s = ap(t, pj + 0.6 + i * 0.3)
        f = a * s
        y = 322 + i * 266
        pipe(c, [(1340, 577), (1388, 577), (1388, y + 122), (1436, y + 122)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1436, y, 388, 244, TEAL, f, 16)
        txt(c, f"Projection[{i + 1}]", 1464, y + 54, "M", 30, WHITE, f)
        txt(c, l1, 1464, y + 98, "s", 27, TEAL, f)
        txt(c, l2, 1464, y + 136, "r", 22, SOFT, f)
        txt(c, l3, 1464, y + 166, "r", 22, SOFT, f)
        k = P(t, mo, mo + 2.2) * 24
        for j in range(24):
            rect(c, 1464 + j * 14, y + 194, 9.8, 24, mix(LINE, TEAL, clamp(k - j)), f, 3)


STEP = [
    ("premiums(0)", "the first yearly premium", G["prem"][0], AMBER, "The premium comes", 2),
    ("commissions(0)", "80% of the first year’s premium", -G["comm"][0], MUTED, "Commission takes", 2),
    ("premium_taxes(0)", "2% of the premium", -G["tax"][0], MUTED, "and premium tax", 2),
    ("expenses(0)", "300.00 to set up, 2.50 a month to run", -G["exp"][0], MUTED, "Setting up", 2),
    ("claims(0)", "0.08% a year is 0.0067% a month, × 100,000", -G["claim"][0], BLUE, "Then the claims", 2),
    ("pols_lapse(0)", "6% a year is 0.51% a month", G["lapsed"][0], PINK, "Last come", 6),
    ("pols_if(1)", "still in force, into the next month", G["pif"][1], TEAL, "And about ninety", 6),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[2], t = 0", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _, dp) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 1020, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        txt(
            c, f"{'−' if v < 0 else ''}{abs(v):,.{dp}f}", 1090, y + 60, "b", 42, SOFT if col == MUTED else col, f * h, 1
        )
    # the money of the month as a waterfall, one bar for each of the first five steps, then the total
    X, w, z, k = lambda j: 1236 + j * 99, 82, 446, 1.16
    q = a * ap(t, t0 + 0.4)
    txt(c, "Cash flow of the month", 1236, 252, "s", 28, SOFT, q)
    line(c, 1226, z, 1824, z, MUTED, q, 2)
    lv = 0.0
    for j in range(5):
        v = STEP[j][2]
        e = io(P(t, on[j], on[j] + 0.8))
        y1, y2 = z - lv * k, z - (lv + v * e) * k
        f = a * P(t, on[j], on[j] + 0.1)
        rect(c, X(j), min(y1, y2), w, max(3 * e, abs(y2 - y1)), STEP[j][3], f, 5)
        if j:
            line(c, X(j - 1) + w, y1, X(j), y1, SOFT, f * 0.7, 2)
        circ(c, X(j) + w / 2, 838, 19, STEP[j][3], f)
        txt(c, str(j + 1), X(j) + w / 2, 847, "s", 24, INK, f, 0.5)
        lv += v
    s = on[4] + 1.0
    e = io(P(t, s, s + 0.8))
    f = a * P(t, s, s + 0.1)
    net = G["net"][0]
    rect(c, X(5), z, w, -net * k * e, WHITE, f * 0.12, 5)
    rect(c, X(5) + 1.5, z + 1.5, w - 3, max(0, -net * k * e - 3), WHITE, f, 5, 3)
    txt(c, "Net", X(5) + w / 2, 847, "s", 27, WHITE, f, 0.5)
    txt(c, f"−{-net:,.2f}", X(5) + w, z - 18, "b", 36, WHITE, f * P(e, 0.8, 1), 1)
    f = a * ap(t, on[5])
    txt(c, "Still in force", 1236, 902, "s", 28, TEAL, f)
    e = io(P(t, on[5], on[5] + 1.2))
    v = lerp(1, G["pif"][1], e)
    rect(c, 1236, 920, 588, 26, INK, f, 13)
    rect(c, 1236, 920, 588 * v, 26, TEAL, f, 13)
    txt(c, f"{v:.2%}", 1824, 902, "b", 34, TEAL, f, 1)
    txt(
        c,
        "Conversions come between claims and lapses. uslib sets their rate to zero.",
        96,
        976,
        "r",
        22,
        MUTED,
        a * ap(t, on[5] + 0.3),
    )


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1, bk = T("And so it goes", 0.1), T("up to age", 1.2), T("But one month")
    s = 712.6 * io(P(t, s0, s1)) ** 1.7 if t < bk else lerp(712.6, SHOCK - 3, io(P(t, bk, bk + 1.5)))
    last = min(N - 1, int(s) + 7) if t > s0 else 0
    cols = [
        ("t", 176, WHITE),
        ("age", 262, SOFT),
        ("in force", 452, TEAL),
        ("deaths", 632, BLUE),
        ("lapses", 812, PINK),
        ("next month", 1000, TEAL),
        ("cash flow", 1200, WHITE),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    hi = ap(t, bk + 1.3)
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == 0 else ap(t, T("The next month") + 0.1 + min(i - 1, 5) * 0.22))
        nxt = G["pif"][i + 1] if i + 1 < N else 0.0
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        if i == SHOCK:
            rect(c, 104, y - 50, 1124, RH, PINK, a * hi * 0.2, 8)
            rect(c, 105, y - 49, 1122, RH - 2, PINK, a * hi, 8, 3)
        gone = G["dead"][i]
        lp = G["lapsed"][i]
        for (n, x, col), v in zip(
            cols,
            (
                f"{i:,}",
                str(35 + i // 12),
                f"{G['pif'][i]:.6f}",
                f"{gone:.6f}",
                f"{lp:.6f}" if lp else "0",
                f"{nxt:.6f}",
                f"{'−' if G['net'][i] < 0 else ''}{abs(G['net'][i]):,.2f}",
            ),
        ):
            big = i == SHOCK and n in ("lapses", "next month")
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
            poly(
                c,
                [(1008, y - 4), (1014, y - 4), (1014, y + 24), (466, y + 24), (466, y + RH - 4), (460, y + RH - 4)],
                TEAL,
                a * 0.9,
                3,
                e,
            )
    c.restore()
    X = lambda i: 1390 + i / (N - 1) * 434
    F_ = lambda v: 850 - v * 400
    e = a * ap(t, s0 - 0.3)
    txt(c, f"{last + 1:,}", 1824, 330, "b", 104, WHITE, e * (1 - P(t, bk, bk + 0.3)), 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e * (1 - P(t, bk, bk + 0.3)), 1)
    g = a * ap(t, bk + 0.3)
    txt(c, "t = 119", 1824, 330, "M", 76, PINK, g, 1)
    txt(c, "the end of the level period", 1824, 376, "r", 28, SOFT, g, 1)
    line(c, 1390, 850, 1824, 850, MUTED, e, 2)
    for v in (0.5, 1):
        line(c, 1390, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"{v:.0%}", 1376, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g_ in (35, 45, 65, 95):
        txt(c, str(g_), X((g_ - 35) * 12), 884, "r", 23, MUTED, e, 0.5)
    lm = max(last, int(712.6)) if t > bk else last
    idx = sorted(set(list(range(0, lm, 6)) + [v for v in (SHOCK, SHOCK + 1) if v <= lm] + [lm]))
    L = [(X(i), F_(G["pif"][i])) for i in idx]
    area(c, L, [(x, 850) for x, _ in L], TEAL, e * 0.22)
    poly(c, L, TEAL, e, 5)
    if t < bk:
        circ(c, *L[-1], 9, TEAL, e)
    else:
        poly(c, [(X(SHOCK), F_(G["pif"][SHOCK])), (X(SHOCK + 1), F_(G["pif"][SHOCK + 1]))], PINK, a * hi, 7)
        circ(c, X(SHOCK), (F_(G["pif"][SHOCK]) + F_(G["pif"][SHOCK + 1])) / 2, 26 + 40 * (1 - hi), PINK, a * hi, 4)
    txt(c, "age", 1824, 918, "r", 23, MUTED, e, 1)
    txt(c, "In force", X(200), F_(0.62), "s", 28, TEAL, e)


def s_shock(c, t, a, t0):
    T = lambda w, d=0: at("shock", w, d)
    head(c, t, a, t0, "The model", "The last month of the level period")
    txt(c, "Projection[2], t = 119", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.2)
    cmp_, half, tab, rate, jm, mm, ease = (
        T("compares"),
        T("about five and"),
        T("A table turns"),
        T("eighty percent"),
        T("And the jump"),
        T("to about three"),
        T("easing to"),
    )
    y0 = 232
    hh = 480
    # 1 the jump
    card(c, 96, y0, 470, hh, AMBER, q, 20)
    txt(c, "The jump", 130, y0 + 56, "b", 38, WHITE, q)
    txt(c, "jump_ratio()", 130, y0 + 94, "m", 25, AMBER, q)
    k = 0.30
    yb = y0 + hh - 64
    for x, v, s, l in ((130, 140, cmp_ + 0.3, "year 10"), (236, 764, cmp_, "year 11")):
        e = out(P(t, s, s + 0.7))
        f = a * ap(t, s)
        rect(c, x, yb - v * k * e, 84, v * k * e, AMBER, f, 8)
        txt(c, usd(v), x + 42, yb - v * k * e - 14, "b", 32, AMBER, f, 0.5)
        txt(c, l, x + 42, yb + 36, "r", 25, SOFT, f, 0.5)
    f = a * ap(t, half)
    txt(c, f"{G['jump']:.2f}×", 542, y0 + 250, "b", 62, WHITE, f, 1)
    # 2 the lapse
    x = 590
    w = 590
    card(c, x, y0, w, hh, PINK, a * lerp(0.35, 1, ap(t, tab)), 20)
    f = a * ap(t, tab - 0.1)
    g = q * lerp(0.3, 1, ap(t, tab - 0.1))
    txt(c, "The lapse", x + 34, y0 + 56, "b", 38, WHITE, g)
    txt(c, "shock_lapse_rate()", x + 34, y0 + 94, "m", 25, PINK, g)
    rows = D["shock_table"]
    ptr = io(P(t, tab + 0.3, tab + 1.7)) * 2
    pick = P(t, tab + 1.6, tab + 1.9)
    txt(c, "jump", x + 34, y0 + 142, "r", 23, MUTED, f)
    txt(c, "lapse", x + w - 34, y0 + 142, "r", 23, MUTED, f, 1)
    for i, (lo, hi, r) in enumerate(rows):
        y = y0 + 156 + i * 60
        win = i == 2
        rect(c, x + 22, y + 2, w - 44, 54, PINK, f * 0.85 * pick if win else 0, 10)
        col = mix(SOFT, INK, pick) if win else SOFT
        g = f * (1 if win else lerp(1, 0.55, pick))
        txt(
            c,
            f"up to {hi:.0f}×" if i == 0 else f"over {lo:.0f}×" if i == 4 else f"{lo:.0f}× to {hi:.0f}×",
            x + 40,
            y + 40,
            "s",
            29,
            col,
            g,
        )
        rect(c, x + 210, y + 20, 240, 18, INK if not win else mix(INK, (150, 60, 105), pick), g, 9)
        rect(c, x + 210, y + 20, 240 * r, 18, PINK if not win else mix(PINK, WHITE, pick), g, 9)
        txt(c, f"{r:.0%}", x + w - 40, y + 41, "b", 32, col, g, 1)
    rect(c, x + 22, y0 + 158 + ptr * 60, w - 44, 54, WHITE, f * (1 - pick) * P(t, tab + 0.2, tab + 0.4), 10, 3)
    # 3 the mortality of those who stay
    x = 1204
    w = 620
    card(c, x, y0, w, hh, RED, a * lerp(0.35, 1, ap(t, jm)), 20)
    g = q * lerp(0.3, 1, ap(t, jm - 0.1))
    txt(c, "Deaths among those who stay", x + 34, y0 + 56, "b", 38, WHITE, g)
    txt(c, "plt_mort_factor(d)", x + 34, y0 + 94, "m", 25, RED, g)
    k = 72
    yb = y0 + hh - 78
    for i in range(11):
        m = G["mult"][i]
        s = mm + (0 if i == 0 else ease - mm + (i - 1) * 0.13)
        e = out(P(t, s, s + 0.6))
        X = x + 44 + i * 49
        g = a * ap(t, s)
        rect(c, X, yb - m * k * e, 38, m * k * e, RED, g, 5)
        txt(c, str(11 + i), X + 19, yb + 34, "r", 23, SOFT, a * ap(t, jm + 0.2), 0.5)
        txt(
            c,
            f"{m:.2f}×" if i in (0, 10) else "",
            X + (0 if i == 0 else 38),
            yb - (m if i == 0 else 2.25) * k - 14,
            "b",
            36,
            WHITE,
            g * P(e, 0.6, 1),
            0 if i == 0 else 1,
        )
    g = a * ap(t, jm + 0.2)
    line(c, x + 34, yb - k, x + w - 34, yb - k, WHITE, g, 2.5, [10, 9])
    line(c, x + w - 300, y0 + 124, x + w - 246, y0 + 124, WHITE, g, 2.5, [10, 9])
    txt(c, "1× the base table", x + w - 34, y0 + 132, "s", 24, WHITE, g, 1)
    txt(c, "policy year", x + w - 34, yb + 58, "r", 21, MUTED, g, 1)
    # what is in force, before and after
    p0, p1 = G["pif"][SHOCK] * (1 - G["qm"][SHOCK]), G["pif"][SHOCK + 1]
    bx, bw, by = 96, 1728, 800
    e = io(P(t, rate + 0.1, rate + 1.3))
    txt(c, "Policies in force", bx, 770, "s", 32, TEAL, q)
    rect(c, bx, by, bw, 74, INK, q, 14)
    f = P(t, rate, rate + 0.15)
    rect(c, bx, by, bw * p0, 74, TEAL, q * (1 - f), 14)
    g = a * f * (1 - P(e, 0.55, 1))
    rect(c, bx + bw * p1 + 6, by + 46 * e, bw * (p0 - p1) - 6, 74, PINK, g, 14)
    rect(c, bx, by, bw * p1, 74, TEAL, a * f, 14)
    txt(c, "80% lapse", bx + bw * (p0 + p1) / 2, by + 50 + 46 * e, "b", 40, INK, g, 0.5)
    txt(c, f"{p0:.0%}", bx + 26, by + 50, "b", 40, INK, q * (1 - f))
    txt(c, f"{p1:.0%}", bx + 26, by + 50, "b", 40, INK, a * f)
    g = a * P(e, 0.7, 1)
    line(c, bx + bw * p0, by - 6, bx + bw * p0, by + 80, SOFT, g, 3, [8, 8])
    txt(c, "65% the month before", bx + bw * p0 - 16, by + 48, "r", 27, SOFT, g, 1)
    txt(c, "100% = every policy sold", bx + bw, 770, "r", 25, MUTED, q, 1)
    txt(
        c,
        "Other lapse rates are spread over the twelve months of the year. This one falls in a single month.",
        bx,
        926,
        "r",
        26,
        SOFT,
        a * ap(t, T("all in one")),
    )


# a thousand policies: whole policies leave as the model's in-force count falls, a death claim whenever the model's deaths add up to one more, or when nobody lapses that month
def _fates():
    fate, dead, k, cum = [], 0, 0, 0.0
    order = np.random.default_rng(5).permutation(1000)
    for m in range(N):
        cum += G["dead"][m] * 1000
        now, nxt = round(G["pif"][m] * 1000), round((G["pif"][m + 1] if m + 1 < N else 0.0) * 1000)
        for _ in range(now - nxt):
            d = dead < round(cum) or G["lapsed"][m] == 0 or k == 999 and dead < round(sum(G["dead"]) * 1000)
            dead += d
            fate.append((int(order[k]), m, bool(d)))
            k += 1
    return {i: (m, d) for i, m, d in fate}


FATE = _fates()
_x = sorted((m, d) for m, d in FATE.values())
GONE = [
    [sum(1 for m, d in _x if m < k and d == w) for k in range(N + 1)] for w in (False, True)
]  # lapsed and died by the start of month k


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    jm, rest, end = T("five hundred", -0.1), T("The rest thin"), T("In the end")
    mi = (
        month_at(t, [(T("Over ten"), 0), (T("Then the jump", -0.1), SHOCK)])
        if t < jm
        else month_at(t, [(jm, SHOCK + 1), (rest, SHOCK + 1), (end - 0.1, N)])
    )
    k = min(N, int(mi))
    rr = np.random.default_rng(3).random(1000)
    fin = P(t, end, end + 0.6)
    for i in range(1000):
        x, y = 107 + i % 50 * 22, 251 + i // 50 * 22
        e = ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        m, d = FATE[i]
        u = P(t, jm + rr[i] * 0.7, jm + rr[i] * 0.7 + 0.7) if m == SHOCK else clamp((mi - m) / (5 if m < SHOCK else 26))
        if u <= 0:
            circ(c, x, y, 7.5, TEAL, a * e)
        elif d:
            circ(c, x, y, 7.5 + 4 * math.sin(math.pi * clamp(u * 0.5)) * (1 - fin) + 3.5 * fin, BLUE, a)
        else:
            circ(c, x, y, 7.5, mix(PINK, DIM, P(u, 0.4, 1)), a * lerp(1, 0.32, P(u, 0.4, 1)))
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(min(95, 35 + k // 12)), 1824, 146, "b", 72, WHITE, q, 1)
    lp, dd = GONE[0][k], GONE[1][k]
    if t >= jm:
        lp = lp if k > SHOCK + 1 else int(lerp(GONE[0][SHOCK], GONE[0][SHOCK + 1], P(t, jm, jm + 0.9)))
    for j, (n, l, v, col, tt) in enumerate(
        (
            ("In force", "still covered", 1000 - lp - dd, TEAL, t0 + 0.4),
            ("Lapsed", "stopped paying", lp, PINK, T("Over ten")),
            ("Death claims", "paid $100,000 each", dd, BLUE, T("Over ten")),
        )
    ):
        f = a * ap(t, tt)
        y = 238 + j * 152
        hot = fin if j == 2 else 0
        card(c, 1254, y, 570, 134, col, f, 18, mix(PANEL, col, 0.22 * hot))
        txt(c, n, 1290, y + 60, "s", 36, WHITE, f)
        txt(c, l, 1290, y + 100, "r", 25, MUTED, f)
        txt(c, f"{v:,}", 1790, y + 90, "b", 70, col, f, 1)
    X = lambda m: 170 + m / N * 1654
    Y = lambda v: 930 - v * 185
    line(c, 170, 930, 1824, 930, MUTED, q, 2)
    txt(c, "100%", 156, Y(1) + 8, "r", 22, MUTED, q, 1)
    txt(c, "0%", 156, 938, "r", 22, MUTED, q, 1)
    line(c, 170, Y(1), 1824, Y(1), LINE, q, 1.5)
    pts = [
        (X(m), Y(G["pif"][m]))
        for m in sorted(set(range(0, min(k, N - 1) + 1, 4)) | {v for v in (SHOCK, SHOCK + 1, min(k, N - 1)) if v <= k})
    ]
    if len(pts) > 1:
        area(c, pts, [(x, 930) for x, _ in pts], TEAL, a * 0.22)
        poly(c, pts, TEAL, a, 5)
    if k > SHOCK:
        poly(c, [(X(SHOCK), Y(G["pif"][SHOCK])), (X(SHOCK + 1), Y(G["pif"][SHOCK + 1]))], PINK, a, 6)
    circ(c, *pts[-1], 9, TEAL, q)
    for g in range(35, 96, 10):
        txt(c, str(g), X((g - 35) * 12), 966, "r", 23, MUTED, q, 0.5)
    txt(c, "Policies in force, by age", X(150), Y(0.72), "s", 28, TEAL, q)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z, K = 200, 27, 402, 0.985
    X = lambda i: X0 + i * BW
    t1, climb, shr, cr, aft, more, clm = (
        T("The first year"),
        T("claims climb"),
        T("premiums shrink"),
        T("they cross"),
        T("After the jump"),
        T("they bring in"),
        T("and more claims"),
    )
    line(c, X0, Z, X(60), Z, MUTED, q, 2)
    for v in (100, -100, -200, -300, -400, -500):
        line(c, X0, Z - v * K, X(60), Z - v * K, LINE, q, 1.2)
        txt(c, usd(v), X0 - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    show = lambda i: t0 + 0.5 if i == 0 else climb - 0.5 + (i - 1) * 0.1 if i < 10 else aft - 0.1 + (i - 10) * 0.022
    for i in range(60):
        g = lambda d: out(P(t, show(i) + d, show(i) + d + 0.5))
        x, w = X(i) + 3, BW - 6
        rect(c, x, Z - YR["premiums"][i] * K * g(0), w, YR["premiums"][i] * K * g(0), AMBER, a, 3)
        d2 = t1 - show(0) if i == 0 else 0.1
        v = YR["claims"][i] * K * g(d2)
        rect(c, x, Z, w, v, BLUE, a, 3)
        rect(c, x, Z + v + 1, w, YR["cost"][i] * K * g(d2 + 0.15), MUTED, a, 3)
    for l, col, x in (
        ("Premiums", AMBER, 866),
        ("Death claims", BLUE, 1062),
        ("Commission, expenses, tax", MUTED, 1304),
        ("Net", WHITE, 1734),
    ):
        rect(c, x, 226, 22, 22, col, q, 5) if col != WHITE else line(c, x - 8, 237, x + 26, 237, WHITE, q, 5)
        txt(c, l, x + 34, 247, "s", 27, WHITE, q)
    nt = [(X(i) + BW / 2, Z - YR["net_cf"][i] * K) for i in range(60)]
    np_ = clamp(sum(clamp((t - show(i) - 0.3) / 0.1) for i in range(60)) - 1, 0, 59) / 59
    poly(c, nt, WHITE, a, 4, np_)
    f = a * ap(t, T("commission and")) * (1 - P(t, aft - 0.2, aft + 0.2))
    y = Z + 78 * K
    txt(c, "$112 commission", X(1) + 22, 640, "s", 30, WHITE, f)
    txt(c, "$300 to set up the policy", X(1) + 22, 684, "s", 30, WHITE, f)
    txt(c, "and the first year’s upkeep and tax,", X(1) + 22, 724, "r", 26, SOFT, f)
    txt(c, "against a premium of $140", X(1) + 22, 758, "r", 26, SOFT, f)
    f = a * ap(t, climb) * (1 - P(t, aft + 0.3, aft + 0.8))
    mir = [(X(i) + BW / 2, Z - YR["claims"][i] * K) for i in range(10)]
    poly(c, mir, INK, f, 10, io(P(t, climb, cr)))
    poly(c, mir, BLUE, f, 5, io(P(t, climb, cr)))
    g = f * ap(t, cr)
    circ(c, *mir[8], 17, WHITE, g, 4)
    line(c, mir[8][0] + 19, mir[8][1] - 6, 520, 286, WHITE, g, 2.5)
    txt(c, "Year 9: claims overtake premiums", 530, 296, "s", 29, WHITE, g)
    # the first ten years against all the years after them
    f = a * ap(t, aft + 0.2)
    card(c, 740, 556, 1084, 382, LINE, f, 20, INK)
    txt(c, "Years 1 to 10", 1086, 610, "s", 29, SOFT, f)
    txt(c, "Years 11 to 60", 1456, 610, "s", 29, SOFT, f)
    line(c, X(10), 270, X(10), 930, SOFT, f * 0.6, 2, [7, 9])
    p1, p2 = sum(YR["premiums"][:10]), sum(YR["premiums"][10:])
    c1, c2 = sum(YR["claims"][:10]), sum(YR["claims"][10:])
    for j, (n, v1, v2, s1, s2, col, tt) in enumerate(
        (
            ("In force, at the start", 1.0, G["pif"][120], "100%", f"{G['pif'][120]:.0%}", TEAL, T("only thirteen")),
            ("Premiums", p1 / p2, 1.0, usd(p1), usd(p2), AMBER, more),
            ("Death claims", c1 / p2, c2 / p2, usd(c1), usd(c2), BLUE, clm),
        )
    ):
        f = a * ap(t, tt)
        y = 640 + j * 98
        txt(c, n, 776, y + 46, "s", 28, WHITE, f)
        e = out(P(t, tt, tt + 0.8))
        for x, v, s in ((1086, v1, s1), (1456, v2, s2)):
            txt(c, s, x, y + 38, "b", 42, col, f)
            rect(c, x, y + 52, 334 * v * e, 14, col, f, 7)
    for y_ in (1, 10, 20, 30, 40, 50, 60):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 962, "r", 23, MUTED, q, 0.5)
    txt(c, "policy year", X(60), 990, "r", 22, MUTED, q, 1)
    txt(c, "Projection[2], expected amounts per year for one policy, undiscounted", X0, 990, "r", 22, MUTED, q)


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
            ("Term_US_S", "the model", "the model"),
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
    txt(c, "uslib/products/term_life", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "stay"), ("The model", "model", "shock"), ("The results", "thousand", "cash")],
)
