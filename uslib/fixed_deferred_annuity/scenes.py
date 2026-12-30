"""Fixed Deferred Annuity explainer: the product, and the MYGA_US_S model of uslib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber the payment, teal the account, lime interest, red the surrender charge, pink the
# market value adjustment, purple the guaranteed minimum, blue death, white what goes to the owner.
D = film.data
A_, B_, C_ = D["1"], D["2"], D["3"]  # model points as shipped, one value per contract month:
# 1 the worked example (yields at 6.5%, one withdrawal of $4,000), 2 yields at 10%, 3 renews every year
Y5, Y35, Y2 = D["25"], D["23"], D["22"]  # model point 2 with yields held at 5%, at 3.5% and at 2%, added by data.py


def padlock(c, x, y, s, col, a=1.0, o=0.0):
    """lock(), with the shackle swung open by o (0 to 1)"""
    d = s * 0.6 * o
    u = s * 0.12 * o
    rect(c, x - s / 2, y - s * 0.35, s, s * 0.8, col, a, s * 0.15)
    c.drawArc(
        skia.Rect.MakeXYWH(x - s * 0.3 + d, y - s * 0.85 - u, s * 0.6, s * 0.9), 180, 180, False, pt(col, a, s * 0.16)
    )
    line(c, x - s * 0.3 + d, y - s * 0.4 - u, x - s * 0.3 + d, y - s * 0.3, col, a, s * 0.16)
    line(c, x + s * 0.3 + d, y - s * 0.4 - u, x + s * 0.3 + d, y - s * (0.3 + 0.1 * o) - u, col, a, s * 0.16)


def lbrace(c, x, y0, y1, col, a, w=3):
    """brace() facing right: it stands on the left of what it spans"""
    line(c, x, y0, x, y1, col, a, w)
    line(c, x, y0, x + 9, y0, col, a, w)
    line(c, x, y1, x + 9, y1, col, a, w)


def bubbles(c, x, y, w, h, lev, t, col, a, n=14, b=18):
    """interest: dots rising through the account"""
    for i in range(n):
        v = (t * 0.35 + i * 0.5698) % 1
        circ(
            c,
            x + 34 + (i * 0.75488 + 0.3) % 1 * (w - 68) + 5 * math.sin(t * 2 + i),
            lerp(y + h - b, y + h - lev + 14, v),
            5 + i % 3 * 2,
            col,
            a * math.sin(math.pi * v),
        )


def pour(c, x, y0, y1, t, t0, col, a, w=52, d=1.25):
    """a single payment falling from y0 to y1; it starts at t0 and has landed at t0 + d + .35"""
    f, b = P(t, t0, t0 + 0.35), P(t, t0 + d, t0 + d + 0.35)
    if 0 < f and b < 1:
        rect(c, x - w / 2, lerp(y0, y1, b), w, lerp(y0, y1, f) - lerp(y0, y1, b), col, a, w / 2)


def tri(c, x, y, s, up, col, a):
    """an arrow head, up or down"""
    p = skia.Path()
    d = -1 if up else 1
    p.moveTo(x - s, y - d * s * 0.6)
    p.lineTo(x + s, y - d * s * 0.6)
    p.lineTo(x, y + d * s * 0.8)
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a))


RATE, CHG = 0.0445, (
    9,
    8,
    7,
    6,
    5,
)  # the example: the guaranteed rate, and the surrender charge in years 1 to 5, in percent
assert abs(A_["cr"][0] - RATE) < 1e-12 and all(
    abs(100 * A_["scr"][12 * i] - v) < 1e-9
    and abs(100 * A_["scr"][61 + 11 * (i > 0) + 12 * max(0, i - 1)] - (5 - i)) < 1e-9
    for i, v in enumerate(CHG)
)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    q = ap(t, 0.3, 0.8)
    x, y, w, h = 1270, 280, 430, 590
    p0, g0 = T("grows", 0.1), T("at a guar", 0.2)
    lev = 330 * io(P(t, p0 + 0.3, p0 + 1.7)) + 130 * io(P(t, g0, EN["title"] + 0.2))
    s = y + h - lev
    c.drawPath(cup(x, y, w, h), pt(INK, a * q * 0.6))
    pour(c, x + w / 2, -60, s + 20, t, p0, AMBER, a * q, 60)
    liquid(c, x, y, w, h, lev, t, a * q)
    bubbles(c, x, y, w, h, lev, t, LIME, a * P(t, g0, g0 + 0.8))
    c.drawPath(cup(x, y, w, h), pt(SOFT, a * q * 0.85, 5, True))
    v = ap(t, T("guaranteed"))
    k = tw("Guaranteed rate", "s", 38) + 60
    padlock(
        c, x + w / 2 - k / 2 + 18, y - 46, 38, LIME, a * v, 1 - io(P(t, T("guaranteed", 0.3), T("guaranteed", 0.8)))
    )
    txt(c, "Guaranteed rate", x + w / 2 + k / 2, y - 36, "s", 38, LIME, a * v, 1)
    for i, l in enumerate(("Fixed", "Deferred", "Annuity")):
        v = ap(t, 0.4 + i * 0.1, 0.8)
        txt(c, l, 96, 350 + i * 156 + 30 * (1 - v), "b", 160, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 760 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uslib · MYGA_US_S", 104, 836 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "One payment, a guaranteed rate")
    q = a * ap(t, t0 + 0.2)
    bal = lambda v: 1e5 * (1 + RATE) ** v
    x, y, w, h = 96, 446, 404, 480
    K = h / 138000
    yr = 5 * io(P(t, T("grows", 0.1), T("in five years", 1.0)))
    p0 = T("goes into", -0.1)
    lev = bal(yr) * K * io(P(t, p0 + 0.3, p0 + 1.7))
    s = y + h - lev
    f = a * ap(t, T("pays once", -0.2))
    card(c, x, 236, w, 118, AMBER, f, 16, INK)
    txt(c, "Paid once", x + w / 2, 278, "r", 28, SOFT, f, 0.5)
    txt(c, "$100,000", x + w / 2, 334, "b", 56, AMBER, f, 0.5)
    c.drawPath(cup(x, y, w, h), pt(INK, q * 0.6))
    pour(c, x + w / 2, 356, s + 16, t, p0, AMBER, a, 44)
    liquid(c, x, y, w, h, lev, t, a)
    bubbles(c, x, y, w, h, lev, t, LIME, a * P(t, T("grows"), T("grows", 0.5)) * 0.9, 14, 150)
    c.drawPath(cup(x, y, w, h), pt(SOFT, q * 0.85, 5, True))
    f = a * ap(t, p0 + 0.5)
    wrap(c, ["all of it goes in,", "no upfront fee"], x + w / 2 + 40, 392, "r", 23, SOFT, f, 0, 1.25)
    f = a * ap(t, p0 + 1.2)
    txt(c, "Account", x + w / 2, y + h - 104, "s", 34, WHITE, f, 0.5)
    txt(c, usd(bal(yr)), x + w / 2, y + h - 44, "b", 52, WHITE, f, 0.5)
    f = a * ap(t, T("The insurer", -0.1))
    X = 580
    card(c, X, 236, 1244, 168, LIME, f, 20, INK)
    lk = P(t, T("guarantees it", -0.1), T("guarantees it", 0.4))
    padlock(c, X + 74, 334, 56, LIME, f, 1 - io(lk))
    txt(c, "Interest rate, set by the insurer", X + 140, 288, "r", 27, SOFT, f)
    f2 = a * ap(t, T("the interest", -0.1))
    txt(c, "4.45%", X + 138, 368, "b", 78, LIME, f2)
    txt(c, "a year", X + 152 + tw("4.45%", "b", 78), 368, "r", 34, SOFT, f2)
    f = a * ap(t, T("guarantees it", 0.1))
    txt(c, "Guaranteed for five years", 1190, 288, "r", 27, SOFT, f)
    for i in range(5):
        e = ap(t, T("guarantees it", 0.3) + i * 0.16)
        rect(c, 1190 + i * 122, 316, 112, 52, LINE, f, 8)
        rect(c, 1190 + i * 122, 316, 112 * e, 52, LIME, f, 8)
        txt(c, str(i + 1), 1190 + i * 122 + 56, 352, "s", 28, INK, f * e, 0.5)
    # the name, and its initials moving into MYGA
    cx = X
    g = io(P(t, T("or MYGA", -0.1), T("or MYGA", 0.7)))
    gx = 1500
    for w_, p in (
        ("Multi-", "multi-year"),
        ("Year ", "year guaranteed"),
        ("Guaranteed ", "guaranteed annuity"),
        ("Annuity", "annuity, or"),
    ):
        f = a * ap(t, T("multi-year") + {"M": 0, "Y": 0.35, "G": 0.75, "A": 1.35}[w_[0]])
        txt(c, w_, cx, 500, "b", 48, WHITE, f)
        txt(c, w_[0], cx, 500, "b", 48, TEAL, f)
        if g > 0:
            txt(c, w_[0], lerp(cx, gx, g), 500 + 2 * g - 40 * math.sin(math.pi * g), "b", lerp(48, 72, g), TEAL, a)
        cx += tw(w_, "b", 48)
        gx += tw(w_[0], "b", 72)
    line(c, cx + 24, 484, 1470, 484, LINE, a * g, 3)
    K2, Z = 0.0025, 900
    for i in range(6):
        b0 = T("a hundred thousand", -0.1) if i == 0 else T("grows", 0.1)
        e = ap(t, b0) if i == 0 else out(clamp(yr - i + 1.0)) if yr > 0 else 0
        bx = X + i * 212
        v = bal(i)
        hb = 1e5 * K2
        f = a * ap(t, T("Here, at") + i * 0.05)
        rect(c, bx, Z - 4, 172, 4, LINE, f, 2)
        txt(c, "start" if i == 0 else f"{i} year{'s' * (i > 1)}", bx + 86, Z + 40, "r", 26, MUTED, f, 0.5)
        ht = v * K2 * e
        rect(c, bx, Z - min(ht, hb), 172, min(ht, hb), TEAL, a, 5)
        rect(c, bx, Z - ht, 172, max(0, ht - hb), LIME, a, 5)
        txt(c, usd(v), bx + 86, Z - v * K2 - 16, "b", 32, WHITE, a * P(e, 0.5, 1), 0.5)
    f = a * ap(t, T("in five years", 0.6))
    txt(c, "interest", X + 5 * 212 + 86, Z - 1e5 * K2 - 21, "s", 27, INK, f, 0.5)
    txt(c, "payment", X + 5 * 212 + 86, Z - 112, "s", 27, INK, f, 0.5)


def s_access(c, t, a, t0):
    T = lambda w, d=0: at("access", w, d)
    head(c, t, a, t0, "Getting money out", "Meant to stay")
    q = a * ap(t, t0 + 0.2)
    x, y, w, h = 400, 316, 360, 610
    lev = 540
    s = y + h - lev
    sl = lev * 0.1
    dth, fr, mr = ap(t, T("At death", -0.1)), ap(t, T("up to ten")), ap(t, T("anything more"))
    tank(c, x, y, w, h, lev, t, q)
    hatch(c, x + 3, s + sl, w - 6, lev - sl - 3, RED, a * mr)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, s - 20, w, sl + 20))
    liquid(c, x, y, w, h, lev, t, a * fr * (0.38 + 0.12 * math.sin(t * 3)), WHITE)
    c.restore()
    line(c, x + 3, s + sl, x + w - 3, s + sl, WHITE, a * fr, 3)
    v = ap(t, T("to stay", -0.1), 0.45)
    rect(c, x - 18, y - 24 - 60 * (1 - v), w + 36, 22, SOFT, a * v, 9)
    padlock(c, x + w / 2, y - 48 - 60 * (1 - v), 46, WHITE, a * v, 1 - io(P(t, T("to stay", 0.3), T("to stay", 0.7))))
    txt(c, "Account", x + w / 2, y + h - 40, "s", 36, WHITE, q, 0.5)
    f = a * dth
    lbrace(c, x - 32, s, y + h, BLUE, f, 4)
    txt(c, "At death", x - 52, 640, "s", 38, BLUE, f, 1)
    wrap(c, ["the full", "account", "is paid"], x - 52, 682, "r", 28, SOFT, f, 1, 1.3)
    f = a * fr
    pipe(c, [(x + w + 3, s + sl / 2), (x + w + 70, s + sl / 2)], t, WHITE, f, 3, 0.8, 7)
    txt(c, "10% free, each year", x + w + 90, s + sl / 2 - 2, "s", 36, WHITE, f)
    wrap(
        c,
        ["of the payment in year 1,", "of the account after that"],
        x + w + 90,
        s + sl / 2 + 34,
        "r",
        25,
        SOFT,
        f,
        0,
        1.3,
    )
    f = a * mr
    brace(c, x + w + 32, s + sl + 10, y + h, RED, f, 4)
    txt(c, "Anything more", x + w + 52, 690, "s", 36, RED, f)
    wrap(c, ["carries a", "surrender charge"], x + w + 52, 730, "r", 28, SOFT, f, 0, 1.3)
    X0, Z, K = 1260, 880, 50
    f = a * ap(t, T("a surrender", -0.1))
    txt(c, "Surrender charge", X0, 290, "s", 38, RED, f)
    txt(c, "by contract year", X0, 328, "r", 27, MUTED, f)
    line(c, X0 - 6, Z, 1824, Z, MUTED, f, 2)
    for i, v in enumerate(CHG):
        e = out(
            P(
                t,
                T("nine percent", -0.1) if i == 0 else T("steps down", i * 0.22 - 0.2),
                (T("nine percent", -0.1) if i == 0 else T("steps down", i * 0.22 - 0.2)) + 0.5,
            )
        )
        bx = X0 + i * 116
        rect(c, bx, Z - v * K * e, 100, v * K * e, RED, a, 5)
        txt(c, f"{v}%", bx + 50, Z - v * K - 18, "b", 46, WHITE, a * P(e, 0.5, 1), 0.5)
        txt(c, str(i + 1), bx + 50, Z + 40, "r", 28, MUTED, f, 0.5)


def held(s_, r, m):
    """the adjustment on yields moved by r, as a share of the amount, m months into the term: held within the surrender charge"""
    return s_ * min(CHG[min(4, int(m // 12))] / 100, r * (60 - m) / 12)


for d_, s_, r_ in (
    (A_, -1, 0.015),
    (B_, -1, 0.05),
    (Y2, 1, 0.03),
    (Y35, 1, 0.015),
):  # the lines drawn below are the model's own values
    assert all(abs(d_["mva"][m] / d_["exc"][m] - s_ * min(d_["scr"][m], r_ * (59 - m) / 12)) < 1e-9 for m in range(60))


def s_mva(c, t, a, t0):
    T = lambda w, d=0: at("mva", w, d)
    head(c, t, a, t0, "Leaving early", "The market value adjustment")
    # left: a seesaw, market yields against the value of the bonds
    r1, r2, r3 = T("rise,", -0.3), T("fall,", -0.3), T("But in")
    m1, m2, m3 = io(P(t, r1, r1 + 1.2)), io(P(t, r2, r2 + 1.3)), io(P(t, r3, r3 + 1.0))
    an = math.radians(13 * m1 - 26 * m2 + 13 * m3)
    px, py, L = 484, 606, 246
    dx, dy = L * math.cos(an), L * math.sin(an)
    cw, ch_ = 268, 176
    f = a * ap(t, T("Behind"))
    p = skia.Path()
    p.moveTo(px, py + 6)
    p.lineTo(px - 58, py + 108)
    p.lineTo(px + 58, py + 108)
    p.close()
    if f > 0.004:
        c.drawPath(p, pt(LINE, f))
    g1, g2 = a * ap(t, T("When market")), a * ap(t, T("the insurer"))
    line(c, px - dx, py - dy, px + dx, py + dy, SOFT, f, 12)
    circ(c, px, py, 13, SOFT, f)
    for x, y, g, col, s_ in (
        (px - dx, py - dy, g1, WHITE, "Market yields"),
        (px + dx, py + dy, g2, TEAL, "Insurer’s bonds"),
    ):
        line(c, x, y - 8, x, y - 38, SOFT, g, 9)
        card(c, x - cw / 2, y - 38 - ch_, cw, ch_, col, g, 16, INK)
        txt(c, s_, x, y - 38 - ch_ + 50, "s", 31, WHITE, g, 0.5)
    txt(c, f"{5 + 1.5 * m1 - 3 * m2 + 1.5 * m3:.1f}%", px - dx, py - dy - 66, "b", 64, WHITE, g1, 0.5)
    e1, e2 = P(t, r1 + 0.3, r1 + 0.8) * (1 - P(t, r2 - 0.3, r2)), P(t, r2 + 0.4, r2 + 0.9) * (1 - P(t, r3, r3 + 0.5))
    x, y = px + dx, py + dy - 74
    g = g2 * (1 - max(e1, e2)) * 0.9
    txt(c, "value", x - 28, y, "r", 36, SOFT, g2 * max(e1, e2), 0.5)
    tri(c, x + 52, y - 12, 23, False, RED, g2 * e1)
    tri(c, x + 52, y - 12, 23, True, GREEN, g2 * e2)
    for j in range(3):
        xx = x - 76 + j * 54
        rect(c, xx, y - 42, 44, 60, TEAL, g, 5, 3)
        line(c, xx + 9, y - 24, xx + 35, y - 24, TEAL, g, 3)
        line(c, xx + 9, y - 8, xx + 35, y - 8, TEAL, g, 3)
    for s_, col, on, off in (
        ("Leaving early pays less", PINK, T("leaving early pays"), T("When yields fall")),
        ("Leaving early pays more", PINK, T("it pays more"), T("it can never")),
        ("Never more than the charge", RED, T("it can never"), 1e9),
    ):
        f = a * ap(t, on) * (1 - P(t, off - 0.25, off))
        rect(c, 194, 786, 580, 80, col, f * 0.16, 40)
        rect(c, 194, 786, 580, 80, col, f, 40, 3)
        txt(c, s_, 484, 839, "s", 37, WHITE, f, 0.5)
    # right: the adjustment against the years left
    X = lambda m: 1050 + m / 60 * 774
    Z, K = 596, 26
    Y = lambda v: Z - v * 100 * K
    q = a * ap(t, t0 + 0.3)
    txt(c, "Adjustment, as a share of the amount", 1050, 250, "s", 30, PINK, q)
    f = a * ap(t, T("When market"))
    txt(c, "= (yield at the start − yield now) × years left", 1050, 290, "r", 26, SOFT, f)
    lim = ap(t, T("it can never", -0.1), 0.7)
    big = T("exceed", -0.2)
    for i, v in enumerate(CHG):  # beyond the surrender charge: no-go
        for s_ in (1, -1):
            y0, y1 = Y(s_ * 0.1), Y(s_ * v / 100)
            hatch(c, X(i * 12), min(y0, y1), X(12) - X(0), abs(y1 - y0), RED, a * lim)
    for v in (0.1, 0.05, 0, -0.05, -0.1):
        line(c, X(0), Y(v), X(60), Y(v), LINE if v else MUTED, q, 1.5 if v else 2.5)
        txt(c, f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(v):.0%}", X(0) - 16, Y(v) + 9, "r", 25, MUTED, q, 1)
    for y_ in range(6):
        txt(c, str(5 - y_), X(y_ * 12), 898, "r", 26, MUTED, q, 0.5)
    txt(c, "years left in the term", 1824, 934, "r", 25, MUTED, q, 1)
    k = month_at(t, [(T("The more years"), 60), (T("the bigger", 0.9), 0)])
    for w0, s_, l1, l2 in (
        ("leaving early pays", -1, "yields up 1.5 points", "pays less"),
        ("it pays more", 1, "yields down 1.5 points", "pays more"),
    ):
        e = io(P(t, T(w0, 0.1), T(w0, 1.1)))
        poly(c, [(X(0), Y(s_ * 0.075)), (X(60), Y(0))], PINK, a * (1 - lim), 7, e)
        txt(c, l1, X(1.4), Z - s_ * 108 + (10 if s_ < 0 else 14), "r", 26, SOFT, a * P(e, 0.4, 0.8) * (1 - lim))
        txt(c, l2, 1824, Z - s_ * 88 + 9, "s", 29, PINK, a * P(e, 0.5, 1) * (1 - lim), 1)
        g = a * ap(t, T("The more years", -0.2)) * (1 - lim)
        v = s_ * 0.015 * (60 - k) / 12
        line(c, X(k), Z, X(k), Y(v), WHITE, g, 5)
        circ(c, X(k), Y(v), 11, WHITE, g)
    f = a * P(60 - k, 6, 14) * (1 - lim)
    txt(
        c, f"±{.015 * (60 - k) / 12:.1%}", X(k) + (18 if k < 45 else -18), Z - 16, "b", 34, WHITE, f, 0 if k < 45 else 1
    )
    for s_, r, l_ in (
        (-1, 0.05, "yields up 5 points: held at the limit"),
        (1, 0.03, "yields down 3 points: held at the limit"),
    ):
        L_ = []
        for i, v in enumerate(CHG):
            L_ += [(X(i * 12), Y(s_ * v / 100)), (X(i * 12 + 12), Y(s_ * v / 100))]
        poly(c, L_, RED, a, 4, io(P(t, T("it can never", -0.1), T("it can never", 1.0))))
        e = io(P(t, big, big + 1.2))
        m0 = 60 - 12 * 0.1 / r
        poly(c, [(X(m0), Y(s_ * 0.1)), (X(60), Y(0))], PINK, a * ap(t, big) * 0.7, 3, 1, [10, 10])
        poly(
            c,
            [
                (X(m), Y(held(s_, r, m if u else m - 1e-9)))
                for m in range(61)
                for u in ((0, 1) if m % 12 == 0 and 0 < m < 60 else (1,))
            ],
            PINK,
            a,
            8,
            e,
        )
        txt(c, l_, X(1.4), Y(s_ * 0.05) + (42 if s_ > 0 else -20), "r", 26, WHITE, a * ap(t, big + 0.5))
    f = a * ap(t, T("surrender charge", -0.2))
    k = tw("surrender charge", "s", 28)
    rect(c, 1812 - k - 28, 362, k + 28, 46, INK, f * 0.92, 10)
    txt(c, "surrender charge", 1798, 394, "s", 28, RED, f, 1)


CASE = [
    (A_, 29, "After 2½ years, with market yields up from 5% to 6.5%"),
    (B_, 5, "After 6 months, with market yields up from 5% to 10%"),
]  # month t: the values at its end


def s_surrender(c, t, a, t0):
    T = lambda w, d=0: at("surrender", w, d)
    head(c, t, a, t0, "Leaving early", "What a surrender pays")
    q = a * ap(t, t0 + 0.2)
    m = io(P(t, T("By law", -0.2), T("By law", 0.8)))
    v = {k: lerp(CASE[0][0][k][29], CASE[1][0][k][5], m) for k in ("av", "mva", "sc", "sv", "min")}
    X = lambda i: 116 + i * 286
    w, Z, K = 200, 884, 0.0052
    Y = lambda u: Z - u * K
    for (_, _, s_), g in zip(CASE, (1 - P(m, 0, 0.45), P(m, 0.55, 1))):
        txt(c, s_, 96, 238, "r", 31, SOFT, q * g)
    e = [
        out(P(t, T(p, d), T(p, d + 0.7)))
        for p, d in (("Start with", 0), ("Apply the", 0), ("then take", 0), ("off the charge", 0.45))
    ]
    line(c, 96, Z, X(3) + w + 20, Z, MUTED, q, 2)
    y1, y2 = v["av"] + v["mva"], v["av"] + v["mva"] - v["sc"]
    rect(c, X(0), Y(v["av"] * e[0]), w, v["av"] * e[0] * K, TEAL, a, 5)
    rect(c, X(1), Y(v["av"]), w, -v["mva"] * e[1] * K, PINK, a, 3)
    rect(c, X(2), Y(y1), w, v["sc"] * e[2] * K, RED, a, 3)
    rect(c, X(3), Y(y2 * e[3]), w, y2 * e[3] * K, WHITE, a, 5)
    for i, (u, col) in enumerate(((v["av"], TEAL), (y1, PINK), (y2, RED))):
        line(c, X(i) + w + 4, Y(u), X(i + 1) - 4, Y(u), col, a * P(e[i + 1], 0, 0.3) * 0.9, 2.5, [8, 8])
    for i, (n, u, col) in enumerate(
        (
            ("Account", v["av"], TEAL),
            ("Adjustment", v["mva"], PINK),
            ("Surrender charge", -v["sc"], RED),
            ("The owner receives", None, WHITE),
        )
    ):
        f = a * P(e[i], 0.2, 0.7)
        txt(c, n, X(i) + w / 2, Z + 42, "s", 28, col, a * ap(t, t0 + 0.3 + i * 0.1), 0.5)
        if u is not None:
            txt(
                c,
                ("−" if u < 0 else "") + usd(abs(u)),
                X(i) + w / 2,
                Y(u) - 18 if i == 0 else Y(y1 if i == 1 else y2) + 44,
                "b",
                38,
                WHITE,
                f,
                0.5,
            )
    # the floor: in the second case it lifts the payment
    g = ap(t, T("But there", -0.1))
    up = io(P(t, T("is guaranteed"), T("is guaranteed", 0.8)))
    lift = max(0, v["min"] - y2) * up
    rect(c, X(3), Y(y2 + lift), w, lift * K, PURPLE, a, 3)
    txt(
        c,
        usd(y2 + lift),
        X(3) + w / 2,
        Y(max(y2 + lift, v["min"] if m > 0.5 else 0)) - 18,
        "b",
        42,
        WHITE,
        a * P(e[3], 0.2, 0.7),
        0.5,
    )
    line(c, X(3) - 26, Y(v["min"]), X(3) + w + 26, Y(v["min"]), PURPLE, a * g, 6, [16, 12] if up < 0.97 else None)
    VIO = (104, 62, 196)
    wrap(c, ["guaranteed", "minimum"], X(3) + w / 2, Y(v["min"]) + 48, "s", 29, VIO, a * g, 0.5, 1.2)
    txt(c, usd(v["min"]), X(3) + w / 2, Y(v["min"]) + 122, "b", 34, VIO, a * g, 0.5)
    x = 1330
    f = a * ap(t, T("By law", -0.1))
    card(c, x, 250, 494, 676, PURPLE, f, 20, INK)
    txt(c, "Guaranteed minimum", x + 36, 312, "s", 35, PURPLE, f)
    txt(c, "under state law (NAIC Model #805)", x + 36, 352, "r", 25, MUTED, f)
    f = a * ap(t, T("eighty-seven", -0.1))
    txt(c, "87.5%", x + 34, 486, "b", 108, WHITE, f)
    txt(c, "of the payment", x + 38, 532, "r", 32, SOFT, f)
    f = a * ap(t, T("growing at", -0.1))
    line(c, x + 36, 578, x + 458, 578, LINE, f, 2)
    txt(c, "+ 2.80%", x + 34, 668, "b", 74, WHITE, f)
    txt(c, "a year", x + 38, 712, "r", 32, SOFT, f)
    f = a * ap(t, T("percent a year", 0.3))
    line(c, x + 36, 758, x + 458, 758, LINE, f, 2)
    wrap(c, ["less any money", "taken out before"], x + 38, 814, "r", 32, SOFT, f, 0, 1.35)


def s_window(c, t, a, t0):
    T = lambda w, d=0: at("window", w, d)
    head(c, t, a, t0, "At the end of the term", "The window")
    Z, K, YW, GW = 456, 14, 97, 92
    X = lambda i: 96 + i * (5 * YW + GW)
    new, ch_ = T("the contract renews", -0.1), T("with a new", -0.1)
    f = a * ap(t, t0 + 0.5)
    txt(c, "Surrender charge in each year", 1819, 206, "r", 27, SOFT, f, 1)
    rect(c, 1819 - tw("Surrender charge in each year", "r", 27) - 38, 183, 26, 26, RED, f, 5)
    for i in range(3):
        g = ap(t, t0 + 0.3) if i == 0 else ap(t, new + (i - 1) * 0.7)
        f = a * g
        x = X(i)
        rect(c, x, 236, 5 * YW, 236, PANEL, f, 14)
        txt(
            c,
            ("Five years at 4.45%", "Five more, at a new rate", "and so on")[i],
            x + 18,
            278,
            "s",
            28,
            LIME if i < 2 else MUTED,
            f * (1 if i != 1 else lerp(0.35, 1, P(t, T("at a new rate", -0.1), T("at a new rate", 0.3)))),
        )
        for y_ in range(5):
            v = (CHG if i == 0 else (5, 4, 3, 2, 1))[y_]
            e = ap(t, t0 + 0.4 + y_ * 0.08) if i == 0 else ap(t, ch_ + y_ * 0.1 + (i - 1) * 0.3)
            rect(c, x + y_ * YW + 9, Z - v * K * e, YW - 18, v * K * e, RED, a * (e > 0), 4)
            txt(c, f"{v}%", x + y_ * YW + YW / 2, Z - v * K - 9, "s", 24, WHITE, a * P(e, 0.5, 1), 0.5)
        o = P(t, T("a window opens", 0.3), T("a window opens", 0.9)) if i == 0 else 1
        f = a * (ap(t, T("a window", -0.1)) if i == 0 else ap(t, new + (i - 1) * 0.7 + 0.4))
        xx = x + 5 * YW + 8
        rect(c, xx, 236, GW - 16, 236, GREEN, f * 0.22, 12)
        rect(c, xx, 236, GW - 16, 236, GREEN, f, 12, 3)
        padlock(c, xx + (GW - 16) / 2 - 6 * o, 354, 34, GREEN, f, o)
        f2 = f if i else a * ap(t, T("For thirty"))
        txt(c, "30 days", xx + (GW - 16) / 2, 506, "s", 25, GREEN, f2, 0.5)
    CX = lambda i: 96 + i * 588
    cw, cy, chh = 552, 548, 396
    f = a * ap(t, T("can take the full", -0.1))
    x = CX(0)
    card(c, x, cy, cw, chh, GREEN, f, 20, INK)
    txt(c, "Take the full account", x + 34, cy + 62, "b", 40, WHITE, f)
    txt(c, usd(B_["av"][59]), x + 34, cy + 168, "b", 84, TEAL, f)
    txt(c, "$100,000 after five years", x + 36, cy + 214, "r", 28, SOFT, f)
    for j, (s_, p) in enumerate(
        (("no surrender charge", "no charge"), ("no market value adjustment", "no adjustment"))
    ):
        g = ap(t, T(p, -0.1))
        check(c, x + 52, cy + 282 + j * 54, 14, GREEN, a * g, g, 6)
        txt(c, s_, x + 84, cy + 293 + j * 54, "r", 31, WHITE, a * g)
    f = a * ap(t, T("or turn it", -0.1))
    x = CX(1)
    card(c, x, cy, cw, chh, TEAL, f, 20, INK)
    txt(c, "Turn it into income", x + 34, cy + 62, "b", 40, WHITE, f)
    line(c, x + 36, cy + 270, x + cw - 36, cy + 270, MUTED, f, 2)
    for j in range(12):
        e = ap(t, T("into income", -0.2) + j * 0.07)
        rect(c, x + 42 + j * 40, cy + 270 - 130 * e, 28, 130 * e, TEAL, a * (e > 0) * lerp(1, 0.25, P(j, 8, 12)), 4)
    f = a * ap(t, T("into income", 0.1))
    wrap(c, ["regular payments,", "for life or for a fixed period"], x + 36, cy + 322, "r", 31, SOFT, f, 0, 1.35)
    f = a * ap(t, T("Otherwise", -0.1))
    x = CX(2)
    card(c, x, cy, cw, chh, LIME, f, 20, INK)
    txt(c, "Do nothing, and it renews", x + 34, cy + 62, "b", 40, WHITE, f)
    for j, (n, l, col, p, d) in enumerate(
        (
            ("5 more years", "a new term starts", WHITE, "for five more", -0.1),
            ("A new rate", "never below 0.25%", LIME, "at a new rate", -0.1),
            ("A new charge", "from 5% down to 1%", RED, "with a new", -0.1),
        )
    ):
        g = a * ap(t, T(p, d))
        yy = cy + 142 + j * 88
        txt(c, n, x + 36, yy, "s", 37, col, g)
        txt(c, l, x + 36, yy + 36, "r", 28, SOFT, g)


CSVS = (
    "model_point_table",
    "mort_table",
    "surr_charge_table",
    "surr_charge_age_cap",
    "rate_scenario",
    "withdrawal_table",
    "mva_factor_table",
)
CONTRACTS = (
    "one withdrawal, yields up to 6.5%",
    "yields jump to 10%",
    "a new rate every year, after five",
    "no limit on the adjustment",
    "only interest is free to take",
    "only gains are limited",
    "adjusted by the insurer’s own rate",
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "MYGA_US_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("MYGA_US_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.09, da + 0.55 + i * 0.09))
        y = 282 + i * 87
        card(c, 96, y, 390, 66, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 42, "m", 23, SOFT, f)
        pipe(
            c,
            [(488, y + 33), (566, y + 33), (640, 576)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 640, 476, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 775, 560, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 775, 614, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(910, 576), (1010, 576)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1010, 476, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1155, 560, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1155, 614, "m", 27, TEAL, f * h, 0.5)
    for i, l in enumerate(CONTRACTS):
        s = ap(t, pj + 0.5 + i * 0.14)
        f = a * s
        y = 232 + i * 102
        pipe(c, [(1300, 576), (1346, 576), (1346, y + 43), (1392, y + 43)], t + i * 0.2, TEAL, f, 2, 0.6, 5)
        card(c, 1392, y, 432, 88, TEAL, f, 13)
        txt(c, f"Projection[{i + 1}]", 1414, y + 33, "M", 24, WHITE, f)
        txt(c, l, 1414, y + 61, "r", 22, SOFT, f)
        N = 40
        k = P(t, mo, mo + 2.2) * N
        for j in range(N):
            rect(c, 1414 + j * 9.75, y + 72, 6.6, 7, mix(LINE, TEAL, clamp(k - j)), f, 2)


S12 = {k: v[12] for k, v in A_.items() if isinstance(v, list) and len(v) == A_["n"]}  # contract 1, month t = 12
STEP = [
    (
        "Free amount reset",
        "free_wd_avail(12)",
        f"10% of the {S12['open']:,.2f} in the account",
        S12["free"],
        WHITE,
        "The free amount",
    ),
    ("Withdrawal", "wd_pp(12)", "within the free amount: no charge", S12["wd"], WHITE, "The owner takes"),
    (
        "Interest",
        "inv_income_pp(12)",
        f"a month at 4.45% a year, on {S12['left']:,.2f}",
        S12["int"],
        LIME,
        "Interest adds",
    ),
    ("Closing balance", "av_pp(12)", "opens the next month", S12["av"], TEAL, "and gives the"),
    (
        "Guaranteed minimum",
        "mgsv_pp(12)",
        "less the withdrawal, plus a month at 2.80%",
        S12["min"],
        PURPLE,
        "The guaranteed minimum",
    ),
    (
        "What a surrender pays",
        "surr_benefit_pp(12)",
        f"after {-S12['mva']:,.2f} adjustment, {S12['sc']:,.2f} charge",
        S12["pay"],
        PINK,
        "and so is",
    ),
    (
        "Contracts still in force",
        "pols_if(13)",
        f"after deaths {S12['dead']:.2%} and surrenders {S12['gone']:.2%}",
        f"{A_['pif'][13]:.2%}",
        BLUE,
        "Last come",
    ),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    f = a * ap(t, T("Take the"))
    txt(c, "Projection[1], t = 12", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "First month of year 2", 1824, 138, "r", 27, SOFT, f, 1)
    on = [T(s[5], -0.1) for s in STEP]
    cur = lambda i: P(t, on[i], on[i] + 0.3)
    q = a * ap(t, t0 + 0.2)
    for i, (n, fn, l, v, col, _) in enumerate(STEP):
        h = cur(i)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 230 + i * 104
        card(c, 96, y, 1040, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 40, "s", 31, WHITE, f)
        txt(c, fn, 186, y + 73, "m", 21, mix(SOFT, col, 0.5), f)
        txt(c, l, 186 + tw(fn, "m", 21) + 20, y + 73, "r", 21, SOFT, f)
        txt(c, v if isinstance(v, str) else f"{v:,.2f}", 1108, y + 58, "b", 42, col, f * h, 1)
    # the account: level, slices and lines
    x, y, w, hh = 1220, 300, 320, 600
    K = hh / 122000
    wd = io(P(t, on[1] + 0.3, on[1] + 1.3))
    it = io(P(t, on[2] + 0.2, on[2] + 1.0))
    bal = S12["open"] - S12["wd"] * wd + S12["int"] * it
    lev = bal * K
    s = y + hh - lev
    Y = lambda v: y + hh - v * K
    tank(c, x, y, w, hh, lev, t, q)
    f = q * ap(t, T("Take the"))
    txt(c, usd(bal, 2), x + w / 2, y + hh + 46, "b", 38, TEAL, f, 0.5)
    txt(c, "Account", x + w / 2, y + hh - 32, "s", 32, WHITE, q, 0.5)
    f = q * cur(0) * (1 - P(t, on[2], on[2] + 0.4))
    fr = S12["free"] * K
    fs = Y(S12["open"])
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, fs - 20, w, fr + 20))
    liquid(c, x, y, w, hh, lev, t, f * 0.45, WHITE)
    c.restore()
    line(c, x + 3, fs + fr, x + w - 3, fs + fr, WHITE, f, 3)
    brace(c, x + w + 24, fs, fs + fr, WHITE, f)
    txt(c, "10% free", x + w + 40, fs + fr / 2 + 11, "s", 31, WHITE, f)
    f = q * P(t, on[1], on[1] + 0.3) * (1 - P(t, on[2] - 0.2, on[2] + 0.2))
    pipe(c, [(x + w / 2, s + 6), (x + w / 2, y - 26), (x + w + 60, y - 26)], t, WHITE, f, 5, 0.7, 8)
    txt(c, "−$4,000", x + w + 76, y - 14, "b", 36, WHITE, f)
    f = q * P(t, on[2], on[2] + 0.3) * (1 - P(t, on[3] + 0.9, on[3] + 1.3))
    bubbles(c, x, y, w, hh, lev, t, LIME, f, 18, 76)
    txt(c, "+$365.11", x + w + 24, s + 12, "b", 36, LIME, f)
    f = q * cur(4)
    line(c, x - 22, Y(S12["min"]), x + w + 22, Y(S12["min"]), PURPLE, f, 5, [15, 11])
    wrap(c, ["guaranteed", "minimum"], x + w / 2, Y(S12["min"]) + 44, "s", 29, WHITE, f, 0.5, 1.2)
    # what a surrender would take off: the adjustment, then the charge
    e1, e2 = io(P(t, on[5] + 0.1, on[5] + 0.8)), io(P(t, on[5] + 0.7, on[5] + 1.4))
    u1 = S12["av"] + S12["mva"]
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x + 2, y, w - 4, Y(S12["av"] + S12["mva"] * e1) - y))
    liquid(c, x, y, w, hh, lev, t, q * (e1 > 0), PINK)
    c.restore()
    rect(c, x + 3, Y(u1), w - 6, S12["sc"] * K * e2, RED, q * (e2 > 0) * 0.95)
    f = q * e1
    txt(c, "adjustment", x + w + 24, Y(S12["av"]) + 16, "s", 28, PINK, f)
    f = q * e2
    txt(c, "surrender charge", x + w + 24, Y(u1) + 32, "s", 28, RED, f)
    f = q * ap(t, on[5] + 1.3)
    arrow(c, x + w + 24, Y(S12["pay"]) + 62, x + w + 24, Y(S12["pay"]) + 10, WHITE, f, 4)
    txt(c, "a surrender pays", x + w + 44, Y(S12["pay"]) + 54, "r", 26, SOFT, f)
    txt(c, usd(S12["pay"], 0), x + w + 44, Y(S12["pay"]) + 94, "b", 36, WHITE, f)
    # the exits, in contracts per 10,000 at the start
    for (p, s_, v, col), yy in zip(
        (("first deaths", "Deaths", S12["dead"], BLUE), ("then surrenders", "Surrenders", S12["gone"], TEAL)),
        (720, 812),
    ):
        f = q * ap(t, T(p, -0.1))
        rect(c, x + w + 40, yy - 34, 6, 64, col, f, 3)
        txt(c, s_, x + w + 62, yy - 8, "s", 29, col, f)
        txt(c, f"{v:.2%} this month", x + w + 62, yy + 26, "r", 25, SOFT, f)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    M0, N = 12, A_["n"]
    s0, s1 = T("and so on", 0.1), T("one hundred", 0.5)
    s = M0 + (N - 8 - M0) * io(P(t, s0, s1)) ** 1.7
    RH, Y = 78, 308
    last = min(N - 1, int(s) + 7) if t > s0 else M0 + int(P(t, T("opens the next", -0.3), s0) * 7)
    cols = [
        ("t", 180, WHITE),
        ("age", 268, SOFT),
        ("opening", 460, SOFT),
        ("withdrawal", 640, WHITE),
        ("interest", 794, LIME),
        ("closing", 990, TEAL),
        ("surrender pays", 1210, PINK),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(M0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.4) if i == M0 else ap(t, T("opens the next", -0.3) + min(i - M0 - 1, 6) * 0.28))
        win = A_["window"][i]
        if win:
            rect(c, 104, y - 50, 1124, RH, GREEN, vis * 0.3, 8)
        elif i % 2:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        wd = A_["wd"][i]
        for (n, x, col), v in zip(
            cols,
            (
                f"{i}",
                str(A_["age0"] + i // 12),
                f"{A_['open'][i]:,.2f}",
                f"{wd:,.2f}",
                f"{A_['int'][i]:,.2f}",
                f"{A_['av'][i]:,.2f}",
                f"{A_['pay'][i]:,.2f}",
            ),
        ):
            txt(
                c,
                v,
                x,
                y + 4,
                "M" if n == "closing" else "m",
                25,
                col,
                vis * (0.4 if n == "withdrawal" and not wd else 1),
                1,
            )
    for i in range(M0, M0 + 2):  # the closing balance of a month opens the next
        e = P(t, T("opens the next", -0.2 + (i - M0) * 0.5), T("opens the next", 0.4 + (i - M0) * 0.5)) * (
            1 - P(t, s0, s0 + 0.3)
        )
        y = Y + (i - s) * RH + 52
        poly(
            c,
            [(998, y - 4), (1008, y - 4), (1008, y + 25), (474, y + 25), (474, y + RH - 4), (466, y + RH - 4)],
            TEAL,
            a * 0.9,
            3,
            e,
        )
    c.restore()
    X = lambda i: 1400 + i / (N - 1) * 424
    F_ = lambda v: 850 - v / 600000 * 400
    e = a * ap(t, s0 - 0.6)
    txt(c, f"{last + 1}", 1824, 330, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e, 1)
    line(c, 1400, 850, 1824, 850, MUTED, e, 2)
    for v in (200000, 400000, 600000):
        line(c, 1400, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"${v // 1000}k", 1386, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in range(60, 101, 10):
        txt(c, str(g), X((g - 60) * 12 * (N - 1) / N), 884, "r", 23, MUTED, e, 0.5)
    g = T("Every five")
    for j in range(1, 8):
        f = a * ap(t, g + (j - 1) * 0.12, 0.3)
        m = j * 60
        line(c, X(m), 850, X(m), F_(A_["av"][m]) - 12, GREEN, f, 3, [4, 8])
        circ(c, X(m), F_(A_["av"][m]) - 12, 6, GREEN, f)
    L = [(X(i), F_(A_["av"][i])) for i in list(range(0, last, 12)) + [last]]
    area(c, L, [(x, 850) for x, _ in L], TEAL, e * 0.22)
    poly(c, L, TEAL, e, 5)
    circ(c, *L[-1], 9, TEAL, e)
    txt(c, "Account", 1400, 422, "s", 27, TEAL, e)
    txt(c, "age", 1824, 918, "r", 23, MUTED, e, 1)
    f = a * ap(t, g)
    txt(c, "a new five-year term", 1400, 918, "s", 25, GREEN, f)


def s_market(c, t, a, t0):
    T = lambda w, d=0: at("market", w, d)
    head(c, t, a, t0, "The results", "One contract, three markets")
    q = a * ap(t, t0 + 0.2)
    X = lambda m: 200 + m / 72 * 1010
    Z = 900
    Y = lambda v: Z - (v - 80000) / 50000 * 600
    N = 72
    txt(c, "Paid on a surrender at the end of each month", 200, 252, "s", 29, WHITE, q)
    for v in range(80000, 130001, 10000):
        line(c, X(0), Y(v), X(N), Y(v), LINE, q, 1.5)
        txt(c, usd(v), X(0) - 14, Y(v) + 8, "r", 23, MUTED, q, 1)
    for y_ in range(7):
        txt(c, str(y_), X(y_ * 12), 936, "r", 24, MUTED, q, 0.5)
    txt(c, "years since the start", X(N), 968, "r", 23, MUTED, q, 1)
    pts = lambda d, k: [(X(m + 1), Y(d[k][m])) for m in range(N)]
    av, mn = pts(B_, "av"), pts(B_, "min")
    p5, p2, p10 = (pts(d, "pay") for d in (Y5, Y2, B_))
    L5 = 59
    e0 = io(P(t, T("What would", -0.2), T("would leaving pay", 1.0)))
    e5 = io(P(t, T("If yields hold"), T("only the", 1.2)))
    e2 = io(P(t, T("If they fall"), T("the adjustment can", 0.8)))
    e10 = io(P(t, T("If they jump"), T("it can double", 0.8)))
    em = io(P(t, T("until the", -0.1), T("until the", 1.3)))
    eA = P(t, T("After five"), T("After five", 0.5))
    k = lambda e: max(2, int(e * L5) + 1)
    if e5 > 0:
        n = k(e5)
        area(c, av[:n], p5[:n], RED, a * 0.22 * (1 - 0.5 * eA))
    if e2 > 0:
        n = k(e2)
        area(c, p2[:n], p5[:n], PINK, a * 0.16 * (1 - 0.5 * eA))
    if e10 > 0:
        n = k(e10)
        area(c, p5[:n], p10[:n], PINK, a * 0.30 * (1 - 0.5 * eA))
    fl = L5 + 1 if eA <= 0 else N
    poly(c, mn, PURPLE, a * ap(t, T("until the", -0.1)), 5, em, [14, 11])
    for L, col, w_, e in ((av, TEAL, 11, e0), (p2, PINK, 5, e2), (p10, PINK, 6, e10), (p5, WHITE, 6, e5)):
        poly(c, L[:60], col, a, w_, e)
    x = io(P(t, T("After five", 0.2), T("all three meet", 0.5)))
    for L, col, w_ in ((av, TEAL, 11), (p2, PINK, 5), (p10, PINK, 6), (p5, WHITE, 6)):
        poly(c, L[59:], col, a, w_, x)
    f = a * ap(t, T("all three meet", -0.1))
    circ(c, *av[60], 20, GREEN, f, 5)
    line(c, X(61), Y(80000), X(61), av[60][1] + 22, GREEN, f * 0.8, 3, [4, 9])
    txt(c, "the window", X(61) + 16, Y(80000) - 22, "s", 28, GREEN, f)
    # the first months at 10%: the minimum pays
    g = a * ap(t, T("stops the fall", -0.2))
    nb = [m for m in range(60) if B_["pay"][m] > B_["sv"][m] + 0.005]
    poly(c, p10[: len(nb)], PURPLE, g, 10)
    txt(c, "guaranteed minimum", X(33), Y(91600), "s", 28, PURPLE, a * ap(t, T("guaranteed minimum")))
    txt(c, "Account", X(26), Y(111200) - 26, "s", 31, TEAL, a * P(e0, 0.5, 0.8), 1)
    for s_, d, m, dy, col, e in (
        ("2%", Y2, 55, -14, PINK, e2),
        ("5%", Y5, 18, 42, WHITE, e5),
        ("10%", B_, 41, 44, PINK, e10),
    ):
        txt(c, s_, X(m), Y(d["pay"][m - 1]) + dy, "s", 30, col, a * P(e, 0.85, 1), 0.5)
    # what leaving after 2½ years would pay
    m = 29
    x0 = 1290
    f = a * ap(t, T("What would"))
    txt(c, "After 2½ years", x0, 252, "s", 29, WHITE, f)
    line(c, X(m + 1), Y(80000), X(m + 1), Y(130000), WHITE, f * 0.5, 2, [6, 8])
    rows = (
        ("Account", None, B_["av"][m], TEAL, "What would"),
        ("Yields hold at 5%", "charge only", Y5["pay"][m], WHITE, "only the surrender"),
        ("Yields fall to 2%", "charge cancelled", Y2["pay"][m], PINK, "the adjustment can"),
        ("Yields jump to 10%", "charge doubled", B_["pay"][m], PINK, "it can double"),
    )
    for i, (n, l, v, col, w0) in enumerate(rows):
        h = ap(t, T(w0, -0.1))
        f = a * h
        y = 280 + (0 if i == 0 else 124 + (i - 1) * 172)
        hh = 104 if i == 0 else 152
        card(c, x0, y, 534, hh, col, f, 16, INK)
        txt(c, n, x0 + 28, y + (64 if i == 0 else 52), "s", 32, col if i == 0 else WHITE, f)
        if l:
            txt(c, l, x0 + 506, y + 120, "r", 28, SOFT, f, 1)
        txt(c, usd(v), x0 + (506 if i == 0 else 26), y + (70 if i == 0 else 122), "b", 52, col, f, i == 0)
        circ(c, X(m + 1), Y(v), 10, col, f)
    f = a * ap(t, T("If they jump"))
    wrap(
        c,
        ["10% is a uslib scenario; 5% and 2% were", "added for this video."],
        x0,
        958 - 16,
        "r",
        22,
        MUTED,
        f,
        0,
        1.25,
    )


ORDER = [int(v) for v in np.random.default_rng(5).permutation(100)]  # which dot leaves when; for the look only


def left_at(d):
    """for each of 100 contracts, the year in which it is gone, from the in-force share of the model"""
    p = d["pif"] + [0.0]
    return [
        next(
            m - (0.01 * (k + 0.5) - p[m]) / max(1e-12, p[m - 1] - p[m])
            for m in range(1, len(p))
            if p[m] < 0.01 * (k + 0.5)
        )
        / 12
        for k in range(100)
    ]


GONE = {id(d): left_at(d) for d in (B_, C_)}


def s_shock(c, t, a, t0):
    T = lambda w, d=0: at("shock", w, d)
    head(c, t, a, t0, "The results", "When owners leave")
    X0, BW, K = 560, 79, 236
    NY = 16
    X = lambda i: X0 + i * BW
    y1 = month_at(
        t,
        [
            (T("In the model", -0.1), 0),
            (T("Then the window", 0.2), 5),
            (T("a wave goes", 0.2), 5.02),
            (T("within a year", 0.5), 6),
            (T("Those who", 0.6), 6.02),
            (T("the wave comes", 0.1), 10),
            (T("comes again", 0.8), 11),
            (T("comes again", 1.0), 11.02),
            (T("renew one", 0.6), 16),
        ],
    )
    y2 = month_at(
        t,
        [
            (T("Other contracts", 0.1), 0),
            (T("with no new", 0.2), 5),
            (T("There, it", -0.2), 5.02),
            (T("comes only", 0.1), 6),
            (T("only once", 0.1), 6.02),
            (EN["shock"] + 0.1, 16),
        ],
    )
    for r, (d, yy, n, l, on) in enumerate(
        (
            (B_, y1, "Renews for five years", "a new surrender charge each time", t0 + 0.3),
            (C_, y2, "Renews every year", "no new surrender charge", T("Other contracts", -0.2)),
        )
    ):
        y0 = 214 + r * 376 + (0 if r else 150 * (1 - io(P(t, T("Other contracts", -0.8), T("Other contracts", 0.1)))))
        q = a * ap(t, on)
        Z = y0 + 316
        if r:
            line(c, 96, y0 - 8, 1824, y0 - 8, LINE, q, 1.5)
        txt(c, n, 96, y0 + 36, "s", 34, WHITE, q)
        txt(c, l, 96, y0 + 72, "r", 25, SOFT, q)
        G = GONE[id(d)]
        cnt = sum(g > yy for g in G)
        for k in range(100):
            j = ORDER[k]
            x, y = 106 + j % 10 * 23.5, y0 + 104 + j // 10 * 23.5
            u = clamp((yy - G[k]) / 0.32)
            circ(c, x, y, 8, DIM, q * 0.5, 2)
            if u < 1:
                circ(c, x + 70 * u * u, y - 50 * u, 8.5, TEAL, q * (1 - u))
        txt(c, str(cnt), 366, y0 + 214, "b", 92, WHITE, q)
        txt(c, "of 100 remain", 370, y0 + 254, "r", 27, SOFT, q)
        txt(c, "Share of owners surrendering in each year", X0, y0 + 36, "s", 28, TEAL, q)
        line(c, X0 - 6, Z, X(NY), Z, MUTED, q, 2)
        for i in range(NY):
            v = d["lapse"][i * 12]
            e = clamp(yy - i)
            win = d["window"][i * 12]
            x = X(i) + 9
            w = BW - 18
            now = i <= yy < i + 1 and 0 < yy < NY
            if win:
                line(c, X(i) - 1, y0 + 62, X(i) - 1, Z, GREEN, q * P(yy, i - 0.4, i), 3, [4, 9])
                txt(c, "window", X(i) - 12, y0 + 82, "s", 24, GREEN, q * P(yy, i - 0.4, i), 1)
            rect(c, x, Z - v * K * e, w, v * K * e, TEAL, q, 4)
            txt(c, str(i + 1), x + w / 2, Z + 30, "s" if now else "r", 24, WHITE if now else MUTED, q, 0.5)
            big = v > 0.5
            txt(
                c,
                f"{v:.0%}" if big else f"{v:.1%}" if v > 0.05 else f"{v:.2%}",
                x + w / 2,
                Z - v * K - (12 if big else 10),
                "b" if big else "r",
                31 if big else 22,
                WHITE if big else SOFT,
                q * P(e, 0.6, 1) * (1 if big or i == 0 or (r and i in (6, 7, 8)) else 0),
                0.5,
            )
    f = a * ap(t, t0 + 0.6)
    txt(c, "contract year", 1824, 988, "r", 22, MUTED, f, 1)
    txt(
        c,
        "Surrender rates follow the NAIC’s VM-22 tables, adapted to a five-year term. Projection[2] and Projection[3].",
        96,
        988,
        "r",
        22,
        MUTED,
        f,
    )


CF, NC = A_["cf"], 16
YR = {k: [sum(CF[k][i * 12 : i * 12 + 12]) for i in range(NC)] for k in CF if k != "pols_if"}
YR["cost"] = [p + q for p, q in zip(YR["commissions"], YR["expenses"])]
OUTS = (
    ("withdrawals", WHITE, "Withdrawals"),
    ("claims_death", BLUE, "Death benefits"),
    ("claims_annuitization", GREEN, "Turned into income"),
    ("claims_lapse", TEAL, "Surrenders"),
    ("cost", MUTED, "Commission, expenses"),
)
assert all(
    abs(
        YR["premiums"][i]
        - sum(YR[k][i] for k, _, _ in OUTS)
        - YR["claims_maturity"][i]
        - YR["premium_taxes"][i]
        - YR["net_cf"][i]
    )
    < 1e-6
    for i in range(NC)
)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    X0, BW = 200, 101.5
    X = lambda i: X0 + i * BW
    q = a * ap(t, t0 + 0.2)
    e = io(P(t, T("That wave", -0.1), T("cash flows", 1.2)))
    I = lambda v: 372 - v * 130
    line(c, X0, 372, X(NC), 372, MUTED, q, 2)
    txt(c, "100%", X0 - 14, 250, "r", 22, MUTED, q, 1)
    txt(c, "0%", X0 - 14, 380, "r", 22, MUTED, q, 1)
    L = [(X(m / 12), I(A_["pif"][m])) for m in range(NC * 12 + 1)]
    n = max(1, int(e * NC * 12)) + 1
    if e > 0:
        area(c, L[:n], [(x, 372) for x, _ in L[:n]], WHITE, q * 0.14)
        poly(c, L, WHITE, q, 5, e)
    txt(c, "Contracts still in force", X(6) + 24, 262, "s", 28, WHITE, a * ap(t, t0 + 0.5))
    K, Z = 0.00236, 688
    f = a * ap(t, t0 + 0.3)
    line(c, X0, Z, X(NC), Z, MUTED, f, 2)
    for v in (100000, 50000, -50000, -100000):
        line(c, X0, Z - v * K, X(NC), Z - v * K, LINE, f, 1.2)
        txt(c, f"{'−' if v < 0 else ''}${abs(v) // 1000}k", X0 - 14, Z - v * K + 8, "r", 22, MUTED, f, 1)
    t1, t2, t3 = T("One large"), T("For five"), T("Then, in", 0.1)
    g = lambda s, i, u=0.03: out(P(t, s + i * u, s + i * u + 0.6))
    st = lambda i: t2 + i * 0.22 if i < 5 else t3 + 0.4 if i == 5 else t3 + 0.9 + i * 0.05
    for i in range(NC):
        x = X(i) + 12
        w = BW - 24
        h = YR["premiums"][i] * K * g(t1, 0)
        rect(c, x, Z - h, w, h, AMBER, a, 5)
        y = Z
        for k, col, _ in OUTS:
            v = YR[k][i] * K * g(st(i), 0)
            rect(c, x, y, w, v, col, a, 1.5)
            y += v
        txt(c, str(i + 1), X(i) + BW / 2, 958, "r", 23, MUTED, f, 0.5)
    f2 = a * ap(t, t1 + 0.3)
    txt(c, "$100,000 in", X(1) + 2, Z - 100000 * K + 30, "s", 32, AMBER, f2)
    f2 = a * ap(t, T("little goes", -0.1))
    y = Z + 58
    line(c, X(0) + 12, y, X(5) - 12, y, SOFT, f2, 3)
    line(c, X(0) + 12, y, X(0) + 12, y - 10, SOFT, f2, 3)
    line(c, X(5) - 12, y, X(5) - 12, y - 10, SOFT, f2, 3)
    txt(
        c,
        f"about ${sum(sum(YR[k][:5]) for k, _, _ in OUTS) / 5000:.0f},000 a year out",
        X(2.5),
        y + 44,
        "s",
        30,
        WHITE,
        f2,
        0.5,
    )
    f2 = a * ap(t, T("in a single", 0.5))
    txt(c, f"{usd(-YR['net_cf'][5])} out", X(6) + 6, Z + 95890 * K - 34, "s", 34, WHITE, f2)
    txt(c, "in the year the window opens", X(6) + 6, Z + 95890 * K + 2, "r", 27, SOFT, f2)
    f2 = a * ap(t, T("leaves", 0.1))
    for i in (10, 15):
        txt(
            c,
            "the next window" if i == 10 else "and the next",
            X(i) + BW / 2 if i == 10 else 1824,
            Z + sum(YR[k][i] for k, _, _ in OUTS) * K + 36,
            "r",
            24,
            MUTED,
            f2,
            0.5 if i == 10 else 1,
        )
    leg = [("Payment", AMBER, t1), *((n, col, t2 + 0.15 * j) for j, (_, col, n) in enumerate(OUTS))]
    x = 1824 - sum(tw(l, "s", 26) + 70 for l, _, _ in leg) + 38
    for l, col, s in leg:
        e = a * ap(t, s)
        rect(c, x, 408, 22, 22, col, e, 5)
        txt(c, l, x + 32, 428, "s", 26, WHITE, e)
        x += tw(l, "s", 26) + 70
    txt(c, "contract year", X(NC), 988, "r", 22, MUTED, f, 1)
    txt(c, "Projection[1], expected amounts per year for one contract, undiscounted", X0, 988, "r", 22, MUTED, f)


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
            ("MYGA_US_S", "the model", "the model"),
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
    txt(c, "uslib/products/fixed_deferred_annuity", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "window"), ("The model", "model", "repeat"), ("The results", "market", "cash")],
)
