"""Term Life in South Korea explainer: the product, and the Term_KR_S model of krlib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold={"renewal": 0.5, "lapse": 0.6, "boundary": 0.8})
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, blue the sum assured and the claims that pay it, red the chance
# of dying and a loss, teal policies in force and a gain, pink lapses, purple a renewal and those who decline it, grey
# commission and expenses, lime notes on what is not krlib's.
D = film.data
N, TM = D["n"], D["term"]  # 240 months, and 120 to a term of the renewable kind
AGE = D["age"][0]
PM = D["pm"][0]  # the level premium, 15,080 won a month
L = D["ladder"]  # the premium of the renewable kind in each of its four terms
Y3 = [L[i // 10] for i in range(40)]  # the same by policy year

won = lambda v, d=0: f"{'−' if v < 0 else ''}₩{abs(v):,.{d}f}"


def dashbox(c, x, y, w, h, col, a, r=14, sw=3, dash=(14, 11)):
    if a > 0.004 and w > 0 and h > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, list(dash)))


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
    if x1 - x0 > 1:
        line(c, x0, y, x1, y, col, a, w)
        line(c, x0, y - 10, x0, y + 10, col, a, w)
        line(c, x1, y - 10, x1, y + 10, col, a, w)


def toggle(c, x, y, w, p, a, col=AMBER):
    """a switch for the premium: on at p = 1, off at p = 0"""
    h = w * 0.54
    rect(c, x, y, w, h, mix(DIM, col, p), a, h / 2)
    circ(c, lerp(x + h / 2, x + w - h / 2, p), y + h / 2, h / 2 - w * 0.06, WHITE, a)


def person(c, x, y, s, col, a=1.0):
    """a head and shoulders, s high, standing on y"""
    if a < 0.004:
        return
    circ(c, x, y - 0.74 * s, 0.24 * s, col, a)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x - s, y - s, x + s, y), skia.ClipOp.kIntersect, True)
    rect(c, x - 0.4 * s, y - 0.44 * s, 0.8 * s, 0.9 * s, col, a, 0.36 * s)
    c.restore()


def label(c, s, x, y, z, col, a, al=0.0, fill=INK, ink=None):
    """a text on a small plate of its own, so that it can lie over a chart"""
    w = tw(s, "s", z) + z * 0.9
    rect(c, x - al * w, y - z * 1.08, w, z * 1.56, fill, a * 0.92, z * 0.3)
    txt(c, s, x - al * w + z * 0.45, y, "s", z, ink or col, a)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    x0, pw, k = 1052, 38.6, 0.0119
    X = lambda i: x0 + i * pw
    lev, whole, low, again_, ten = (
        T("a level", -0.1),
        T("for the whole"),
        T("or a lower", 0.1),
        T("set again"),
        T("every ten"),
    )
    w = X(20) - x0 - 5
    for name, text, y, s in (
        ("Level", "one price for the whole term", 196, lev),
        ("Renewable", "a lower one, set again and again", 596, low),
    ):
        f = a * ap(t, s)
        txt(c, name, x0, y, "b", 46, WHITE, f)
        txt(c, text, x0 + w, y, "r", 29, SOFT, f, 1)
    for i in range(20):
        s = lev + 0.15 + i * 0.05
        h = PM * k * out(P(t, s, s + 0.5))
        rect(c, X(i), 424 - h, pw - 5, h, AMBER, a, 5)
        s = low + 0.2 + i * 0.05 if i < 10 else again_ + 0.1 + (i - 10) * 0.05
        h = L[i // 10] * k * out(P(t, s, s + 0.5))
        rect(c, X(i), 894 - h, pw - 5, h, AMBER, a, 5)
    again(c, X(10) - 56, 894 - L[0] * k - 62, 34, a * ap(t, again_, 0.3), io(P(t, again_, again_ + 0.9)))
    e = io(P(t, whole, whole + 0.9))
    span(c, x0, x0 + w * e, 456, SOFT, a)
    txt(c, "20 years", x0 + w / 2, 506, "s", 34, WHITE, a * P(e, 0.6, 1), 0.5)
    for j in range(2):
        e = io(P(t, ten + j * 0.35, ten + 0.7 + j * 0.35))
        span(c, X(10 * j), X(10 * j) + (10 * pw - 5) * e, 926, SOFT, a)
        txt(c, "10 years", X(10 * j) + 5 * pw - 2, 976, "s", 34, WHITE, a * P(e, 0.6, 1), 0.5)
    v = ap(t, 0.3, 0.8)
    txt(c, "South Korea", 104, 208 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Term", "Life")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 92, 420 + i * 214 + 30 * (1 - v), "b", 226, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 742 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "krlib · Term_KR_S", 104, 820 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "It pays for one thing")
    die, pays, out_, back, sev, no, sw, off, on = (
        T("a death", -0.1),
        T("a hundred million", -0.1),
        T("Outlive", -0.1),
        T("nothing comes"),
        T("A severe", -0.1),
        T("doesn't pay"),
        T("switches the"),
        T("off,"),
        T("and the coverage", 0.1),
    )
    X, pw = lambda i: 690 + i * 36, 36
    rows = (
        ("Death during the term", "the policy pays, and ends", 8, t0 + 0.4, die + 0.5, pays, BLUE),
        ("Alive at the end", "the policy simply ends", 20, out_, back - 0.1, back, SOFT),
        ("Severe disability", "no payout, no more premiums", 20, sev, 0, off, AMBER),
    )
    for r, (name, sub, last, t1, t2, tp, col) in enumerate(rows):
        y = 226 + r * 240
        f = a * ap(t, t0 + 0.2) * lerp(0.35 if r else 1, 1, P(t, t1 - 0.2, t1 + 0.2))
        card(c, 96, y, 1728, 224, col if t > tp else LINE, f, 20)
        txt(c, name, 134, y + 98, "b", 40, WHITE, f)
        txt(c, sub, 134, y + 142, "r", 28, SOFT, f)
        txt(c, "coverage", X(0) - 18, y + 69, "r", 23, BLUE, f, 1)
        txt(c, "premium", X(0) - 18, y + 133, "r", 23, AMBER, f, 1)
        # the coverage is one long strip, and the premiums are paid year after year
        if r < 2:
            n = P(t, t1, t2) * last
        else:
            n = month_at(t, [(t1 + 0.1, 0), (t1 + 1.0, 6), (on, 6), (on + 1.0, 20)])
        rect(c, X(0), y + 46, 20 * pw - 6, 32, DIM, f * 0.28, 8)
        rect(c, X(0), y + 46, max(0, n * pw - 6), 32, BLUE, f, 8)
        for i in range(20):
            rect(c, X(i), y + 98, pw - 6, 48, DIM, f * 0.28, 6)
            e = out(clamp(n - i))
            if r == 2 and i >= 6:
                dashbox(
                    c, X(i) + 1, y + 99, pw - 8, 46, AMBER, f * 0.55 * ap(t, off + (i - 6) * 0.03, 0.3), 6, 2, (6, 5)
                )
            else:
                rect(c, X(i), y + 98 + 48 * (1 - e), pw - 6, 48 * e, AMBER, f, 6)
            if i in (0, 4, 14, 19) or i == 9 and r < 2:
                txt(c, str(i + 1), X(i) + pw / 2 - 3, y + 182, "r", 22, MUTED, f, 0.5)
        txt(c, "year", X(0) - 18, y + 182, "r", 22, MUTED, f, 1)
    # a death in year 8
    y, e = 226, a * ap(t, die + 0.45)
    x = X(8) - 3
    line(c, x, y + 30, x, y + 156, RED, e, 4)
    circ(c, x, y + 27, 9, RED, e)
    txt(c, "dies in year 8, and the policy ends", x + 22, y + 69, "s", 25, RED, e)
    e = ap(t, pays, 0.6)
    rect(c, 1452, y + 32 + 160 * (1 - e), 336, 160 * e, BLUE, a, 14)
    txt(c, "₩100,000,000", 1620, y + 110, "b", 41, INK, a * P(e, 0.6, 1), 0.5)
    txt(c, "to the beneficiary", 1620, y + 154, "s", 27, INK, a * P(e, 0.7, 1), 0.5)
    # nothing at the end
    y, e = 466, a * ap(t, back)
    dashbox(c, 1452, y + 32, 336, 160, SOFT, e)
    txt(c, "₩0", 1620, y + 112, "b", 56, WHITE, e, 0.5)
    txt(c, "nothing comes back", 1620, y + 154, "r", 27, SOFT, e, 0.5)
    # the waiver of premium
    y = 706
    x, e = X(6) - 3, a * ap(t, sev + 0.9)
    line(c, x, y + 92, x, y + 172, RED, e, 4)
    circ(c, x, y + 175, 9, RED, e)
    txt(c, "disabled in year 6", x + 22, y + 183, "s", 25, RED, e)
    f = a * ap(t, no)
    p = 1 - io(P(t, sw + 0.15, off + 0.15))
    rect(c, 1452, y + 32, 336, 160, INK, f, 14)
    rect(c, 1452, y + 32, 336, 160, mix(AMBER, DIM, 1 - p), f, 14, 3)
    toggle(c, 1478, y + 70, 92, p, f)
    txt(c, "Premium", 1594, y + 88, "s", 30, SOFT, f)
    txt(c, "on", 1594, y + 130, "b", 38, AMBER, f * P(p, 0.5, 1))
    txt(c, "off", 1594, y + 130, "b", 38, WHITE, f * P(1 - p, 0.5, 1))
    txt(c, "the coverage goes on", 1620, y + 174, "s", 25, BLUE, a * ap(t, on), 0.5)
    txt(
        c,
        "Severe: rated at 50% or more on the policy’s disability scale, from any one cause. This waiver is built in, at no separate premium.",
        96,
        978,
        "r",
        22,
        MUTED,
        a * ap(t, sev + 0.4),
    )


def s_surrender(c, t, a, t0):
    T = lambda w, d=0: at("surrender", w, d)
    head(c, t, a, t0, "What it is", "No surrender value")
    none, counts, low, comp, std, some, buy = (
        T("gets nothing", -0.1),
        T("The price", -0.1),
        T("so it is"),
        T("For comparison"),
        T("a standard form", -0.1),
        T("which would pay", -0.1),
        T("no one can", -0.1),
    )
    q = a * ap(t, t0 + 0.2)
    txt(
        c,
        "in Korean: mu-haeji hwangeuphyeong, the kind with no refund",
        1824,
        96,
        "r",
        25,
        MUTED,
        a * ap(t, t0 + 0.8),
        1,
    )
    # what an owner gets for leaving, by policy year
    X0, X1, y0, k = 236, 1090, 846, 0.00082
    X, Y = lambda y: X0 + y / 20 * (X1 - X0), lambda v: y0 - v * k
    txt(c, "What an owner gets for leaving", 96, 258, "s", 32, WHITE, q)
    for v in range(0, 600001, 200000):
        line(c, X0, Y(v), X1, Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, won(v), X0 - 18, Y(v) + 8, "r", 24, MUTED, q, 1)
    for y in range(0, 21, 5):
        txt(c, str(y), X(y), y0 + 42, "r", 24, MUTED, q, 0.5)
    txt(c, "years after the start", X1, y0 + 80, "r", 24, MUTED, q, 1)
    pts = sorted((int(y), v) for y, v in D["value"].items())
    dot = [(X(y), Y(v)) for y, v in pts]
    e = io(P(t, std, std + 1.3))
    f = a * ap(t, std)
    if e > 0:
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(X0, 0, lerp(X0, X1 + 10, e), 1000))
        area(c, dot, [(x, y0) for x, _ in dot], MUTED, f * 0.14)
        for v in zip(dot, dot[1:]):
            poly(c, v, SOFT, f, 4, 1, [3, 11])
        for x, y in dot[1:-1]:
            circ(c, x, y, 7, SOFT, f)
        c.restore()
    txt(c, "the standard form", X(10.4), Y(300000), "s", 32, SOFT, f * P(e, 0.5, 0.8), 0.5)
    f = a * ap(t, some + 0.2)
    circ(c, X(10), Y(594900), 15, WHITE, f, 4)
    txt(c, "₩594,900 after 10 years", X(10) + 30, Y(594900) - 20, "s", 30, WHITE, f)
    e = io(P(t, none, none + 1.0))
    line(c, X0, y0, lerp(X0, X1, e), y0, WHITE, a * (e > 0), 9)
    f = a * ap(t, none + 0.5)
    label(c, "this policy: ₩0, in every year", X(10), y0 - 26, 34, WHITE, f, 0.5, INK)
    # the two prices
    x, w = 1170, 654
    f = a * ap(t, counts) * lerp(1, 0.9, P(t, comp, comp + 0.4))
    card(c, x, 226, w, 226, AMBER, f, 20)
    txt(c, "The policy on sale", x + 36, 284, "s", 32, WHITE, f)
    txt(c, won(PM), x + 36, 384, "b", 84, AMBER, f)
    txt(c, "a month", x + 48 + tw(won(PM), "b", 84), 384, "s", 34, SOFT, f)
    g = a * ap(t, low + 0.3)
    txt(c, f"{1 - PM / D['standard']:.1%} lower, as it counts on some leaving", x + 36, 426, "r", 27, SOFT, g)
    f = a * ap(t, std)
    dashbox(c, x, 474, w, 226, SOFT, f, 20)
    txt(c, "The standard form", x + 36, 532, "s", 32, SOFT, f)
    u = won(D["standard"])
    h = P(t, buy, buy + 0.5)
    txt(c, u, x + 36, 632, "b", 84, mix(SOFT, MUTED, h), f)
    txt(c, "a month", x + 48 + tw(u, "b", 84), 632, "s", 34, mix(SOFT, MUTED, h), f)
    txt(c, "shown only to compare", x + 36, 674, "r", 27, SOFT, f)
    f = a * ap(t, buy, 0.3)
    if f > 0.004:
        c.save()
        c.translate(x + w - 126, 540)
        c.rotate(-8)
        z = lerp(1.25, 1, ap(t, buy, 0.3))
        c.scale(z, z)
        rect(c, -104, -36, 208, 72, INK, f, 10)
        rect(c, -104, -36, 208, 72, RED, f, 10, 4)
        txt(c, "not for sale", 0, 12, "b", 34, RED, f, 0.5)
        c.restore()
    f = a * ap(t, low + 0.9)
    card(c, x, 722, w, 222, LINE, f, 20)
    txt(c, "63.8%", x + 36, 850, "b", 84, WHITE, f)
    for i, s in enumerate(
        ("of new protection", "premium in Korea goes", "to forms that pay little", "or nothing for leaving")
    ):
        txt(c, s, x + 308, 780 + i * 38, "r", 28, SOFT, f)
    txt(c, "first half of 2024", x + 40, 894, "r", 24, MUTED, f)


PICK = [1, 12, 15, 23, 29, 34, 43]  # which of the 45 products on the list, drawn as small cards, turn into bars


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "What it costs", "A price anyone can look up")
    pub, man, yrs, sum_, sev, rng, lib, ours = (
        T("Insurers have"),
        T("a man aged", -0.1),
        T("twenty years", -0.1),
        T("a hundred million", -0.1),
        T("Seven sell", -0.1),
        T("for fourteen"),
        T("lifelib uses", -0.1),
        T("fifteen thousand", -0.1),
    )
    f = a * ap(t, pub)
    card(c, 96, 226, 600, 718, LINE, f, 20)
    txt(c, "The sample policy", 136, 300, "b", 44, WHITE, f)
    txt(c, "the same one for every insurer", 136, 344, "r", 28, SOFT, f)
    for i, (big, small, s) in enumerate(
        (
            ("A man aged 40", "women have a price of their own", man),
            ("20 years", "covered, and paying monthly", yrs),
            ("₩100,000,000", "if he dies in that time", sum_),
        )
    ):
        g = a * ap(t, s) + f * 0.22 * (1 - ap(t, s))
        y = 388 + i * 176
        card(c, 128, y, 536, 152, mix(LINE, TEAL, ap(t, s)), g, 16, INK)
        check(c, 184, y + 76, 20, TEAL, a * ap(t, s), P(t, s + 0.1, s + 0.5), 8)
        txt(c, big, 240, y + 72, "b", 42, WHITE, g)
        txt(c, small, 240, y + 114, "r", 26, SOFT, g)
    # the public list: 45 products, of which seven turn into bars
    X0, k, y1 = 770, 0.0462, 326
    g = a * (1 - P(t, sev, sev + 0.35))
    f = a * ap(t, pub + 0.2)
    txt(c, "The public price list", X0, 268, "s", 34, WHITE, f * g / max(a, 1e-6))
    txt(c, "45 term products, from 15 insurers", 1824, 268, "r", 28, SOFT, f * g / max(a, 1e-6), 1)
    for i in range(45):
        x, y = X0 + i % 9 * 118, 306 + i // 9 * 128
        f = a * ap(t, pub + 0.3 + (i % 9 + i // 9) * 0.05)
        f *= t < sev + 0.5 if i in PICK else g / max(a, 1e-6)
        card(c, x, y, 110, 114, LINE, f, 10)
        rect(c, x + 14, y + 18, 82, 9, MUTED, f * 0.5, 4)
        rect(c, x + 14, y + 36, 54 + i * 7 % 26, 9, MUTED, f * 0.3, 4)
        txt(c, "₩", x + 14, y + 92, "b", 34, AMBER, f * 0.8)
        rect(c, x + 48, y + 74, 30 + i * 11 % 20, 12, AMBER, f * 0.5, 5)
    f = a * ap(t, sev + 0.4)
    txt(c, "Seven insurers that sell it online", X0, 268, "s", 34, WHITE, f)
    txt(c, "won a month", 1824, 268, "r", 28, MUTED, f, 1)
    for i, v in enumerate(D["online"]):
        j, on = PICK[i], io(P(t, sev, sev + 0.45))
        e = io(P(t, sev + 0.4 + i * 0.06, sev + 1.1 + i * 0.06))
        x, y = lerp(X0 + j % 9 * 118, X0, e), lerp(306 + j // 9 * 128, y1 + i * 84, e)
        w, h = lerp(110, v * k, e), lerp(114, 62, e)
        me, dim = v == PM, P(t, lib, lib + 0.4)
        rect(c, x, y, w, h, AMBER, a * on * (1 if me else lerp(0.8, 0.3, dim)), lerp(10, 8, e))
        edge = P(t, rng, rng + 0.3) * (1 - dim) if i in (0, 6) else ap(t, ours) if me else 0
        rect(c, x - 6, y - 6, w + 12, h + 12, WHITE, a * edge, 12, 4.5)
        col = mix(WHITE, AMBER, dim) if me else WHITE
        txt(c, won(v), x + w + 20, y + 46, "b", 42, col, a * P(e, 0.7, 1) * (1 if me else lerp(0.85, 0.5, dim)))
        if me:
            txt(c, "lifelib’s sample policy", x + 28, y + 43, "s", 34, INK, a * ap(t, ours))
    txt(
        c,
        "From the public price list of the life insurers’ association, September 2026. Age is the insurance age, in which six months or more count as a year.",
        96,
        978,
        "r",
        22,
        MUTED,
        a * ap(t, sev),
    )


def s_renew(c, t, a, t0):
    T = lambda w, d=0: at("renew", w, d)
    head(c, t, a, t0, "The renewable kind", "It renews, at a new price")
    txt(c, "in Korean: gaengsinhyeong", 1824, 96, "r", 25, MUTED, a * ap(t, t0 + 0.8), 1)
    q = a * ap(t, t0 + 0.15)
    low, ren, no, new, fifty, sixty, seventy, end = (
        T("starts lower", -0.1),
        T("renews by", -0.1),
        T("with no"),
        T("is set again"),
        T("twenty-one", -0.1),
        T("fifty-six", -0.1),
        T("over two", -0.1),
        T("At eighty", -0.1),
    )
    X0, X1, y0, H_ = 216, 1824, 890, 560
    z = month_at(t, [(sixty - 0.5, 0), (sixty + 0.5, 1), (seventy - 0.5, 1), (seventy + 0.6, 2)])
    top = math.exp(month_at(z, [(i, math.log(v)) for i, v in enumerate((26000, 68000, 238000))]))
    bw = (X1 - X0) / (20 + 10 * z)
    X, Y = lambda i: X0 + i * bw, lambda v: y0 - v / top * H_
    n = month_at(
        t,
        [(low, 0), (low + 1.4, 10), (fifty, 10), (fifty + 1.0, 20), (sixty, 20), (sixty + 1.0, 30)]
        + [(seventy, 30), (seventy + 1.1, 40)],
    )
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 190, X1 + 5, 962))
    # the coverage, a box for each term, over the premiums of its years
    for j, s in enumerate((low - 0.2, ren, sixty, seventy)):
        e = io(P(t, s, s + 0.8))
        x, w = X(10 * j), 10 * bw - 6
        if x > X1 - 20:
            continue
        dashbox(c, x, 226, w, 62, BLUE, q * 0.3 * (1 - P(e, 0.8, 1)), 10)
        rect(c, x, 226, w * e, 62, BLUE, a * 0.95, 10)
        txt(c, "₩100,000,000", x + w / 2, 268, "b", 34, INK, a * P(e, 0.7, 1), 0.5)
    line(c, X0, y0 + 3, X1, y0 + 3, MUTED, q, 2)
    for i in range(40):
        e = out(clamp(n - i))
        h = (y0 - Y(Y3[i])) * e
        rect(c, X(i) + bw * 0.06, y0 - h, bw * 0.88, h, AMBER, a, min(6, bw * 0.12))
    for g in range(0, 41, 10):
        txt(
            c,
            str(AGE + g),
            X(g),
            934,
            "s",
            28,
            WHITE if n >= g else MUTED,
            q,
            0 if g == 0 else 1 if X(g) > X1 - 20 else 0.5,
        )
    # the level kind, for comparison
    f = a * ap(t, low + 0.5) * (1 - P(z, 0.05, 0.35))
    line(c, X0, Y(PM), X(20) - 4, Y(PM), WHITE, f, 4, [4, 12])
    label(c, f"the level kind: {won(PM)}", X0 + 20, Y(PM) - 18, 28, WHITE, f)
    tt = [low + 0.9, fifty + 0.5, sixty + 0.6, seventy + 0.7]
    for j, v in enumerate(L):
        f = a * P(t, tt[j], tt[j] + 0.35)
        txt(c, won(v), X(10 * j + 5), Y(v) - 20, "b", 52, AMBER, f, 0.5)
    for j, s in enumerate((ren, sixty - 0.1, seventy - 0.1), 1):
        x = X(10 * j) - 3
        y = 300 if j > 1 else lerp(300, 496, P(z, 0, 0.3))  # clear of the three lines of text
        line(c, x, y, x, y0, PURPLE, a * ap(t, s) * 0.8, 2.5, [7, 9])
        circ(c, x, 257, 29, INK, a * ap(t, s, 0.3))
        again(c, x, 257, 18, a * ap(t, s, 0.3), io(P(t, s, s + 0.8)))
    f = a * ap(t, end)
    rect(c, X1 - 6, 192, 9, y0 - 186, WHITE, f, 3)
    c.restore()
    txt(c, "ends at 80", X1 - 24, 212, "s", 30, WHITE, a * ap(t, T("it ends", -0.1)), 1)
    txt(c, "age", X0 - 20, 934, "r", 26, MUTED, q, 1)
    txt(c, "coverage", X0 - 20, 266, "r", 26, BLUE, q, 1)
    txt(c, "premium", X0 - 20, 868, "r", 26, AMBER, q, 1)
    for i, (s, tt_, col) in enumerate(
        (
            ("It renews by itself", ren, PURPLE),
            ("No questions about health", no, PURPLE),
            ("A new premium, for the new age", new, AMBER),
        )
    ):
        f = a * ap(t, tt_)
        y = 360 + i * 54
        check(c, X0 + 40, y - 10, 15, col, f, P(t, tt_ + 0.1, tt_ + 0.5), 6)
        txt(c, s, X0 + 76, y, "s", 34, WHITE, f)
    txt(
        c,
        "An insurer’s published example, at today’s rates. "
        "Only three of the 45 term products on the public list renew: two of them every ten years, and one every year.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, low + 1),
    )


def s_same(c, t, a, t0):
    T = lambda w, d=0: at("same", w, d)
    head(c, t, a, t0, "Level, or renewable?", "Over twenty years, about the same")
    q = a * ap(t, t0 + 0.15)
    save, first, pay, nxt, way, sum_ = (
        T("What you save", -0.1),
        T("in the first ten"),
        T("you pay back", -0.1),
        T("in the next"),
        T("Either way", -0.2),
        T("about three", -0.1),
    )
    X0, pw, y0, k = 150, 49, 890, 0.0262
    X, Y = lambda i: X0 + i * pw, lambda v: y0 - v * k
    line(c, X0 - 10, y0 + 3, X(20) + 6, y0 + 3, MUTED, q, 2)
    for g in (0, 10, 20):
        txt(c, str(AGE + g), X(g) - 2, 934, "s", 28, SOFT, q, 0.5)
    txt(c, "age", X0 - 40, 934, "r", 26, MUTED, q, 1)
    go = io(P(t, nxt + 0.5, way + 0.5))
    hot = P(t, pay, pay + 0.3)
    for i in range(20):
        e = out(P(t, t0 + 0.2 + i * 0.03, t0 + 0.7 + i * 0.03))
        v = L[i // 10]
        b = min(v, PM) * k * e
        rect(c, X(i), y0 - b, pw - 5, b, AMBER, a, 5 if v < PM else 2)
        if v > PM:  # the part above the level premium, which moves into the gap of ten years before
            h = (v - PM) * k * e
            x = lerp(X(i), X(i - 10), go)
            y = lerp(Y(PM) - h, Y(L[0]) - h - 1, go) - 70 * math.sin(math.pi * go)
            rect(c, x, y, pw - 5, h, mix(AMBER, WHITE, 0.45 * hot), a, 5)
    g = a * ap(t, save) * (1 - P(go, 0.7, 1))
    dashbox(c, X(0) + 2, Y(PM) + 4, 10 * pw - 9, (PM - L[0]) * k - 8, WHITE, g, 8, 3, (10, 9))
    txt(
        c,
        f"{won(PM - L[0])} less, each month",
        X(5) - 2,
        Y(12000) + 11,
        "s",
        32,
        WHITE,
        a * ap(t, first) * (1 - P(go, 0.35, 0.7)),
        0.5,
    )
    f = a * ap(t, pay) * (1 - P(go, 0, 0.15))
    label(
        c,
        f"{won(L[1] - PM)} more, each month",
        X(15) - 2,
        Y(18000) + 11,
        32,
        INK,
        f,
        0.5,
        mix(AMBER, WHITE, 0.45 * hot),
    )
    for j in range(2):  # on a plate that hides the gaps between the bars
        f, x = a * ap(t, t0 + 0.9 + 0.2 * j), X(5 + 10 * j) - 2
        w = tw(won(L[j]), "b", 52) + 16
        rect(c, x - w / 2, Y(L[0] / 2) - 30, w, 60, AMBER, f)
        txt(c, won(L[j]), x, Y(L[0] / 2) + 18, "b", 52, INK, f, 0.5)
    e = io(P(t, t0 + 0.5, t0 + 1.4))
    line(c, X0 - 10, Y(PM), lerp(X0 - 10, X(20) + 6, e), Y(PM), WHITE, a * (e > 0), 5, [4, 12])
    label(c, f"the level kind: {won(PM)}", X0 - 4, Y(PM) - 24, 30, WHITE, a * P(e, 0.5, 1) * (1 - P(go, 0.3, 0.5)))
    # what each comes to
    tot = [sum(D["pm"]), sum(D["pm3"][:N])]
    for j, (name, how, s) in enumerate(
        (
            ("Level", f"{won(PM)} × 240 months", t0 + 0.5),
            ("Renewable", f"{won(L[0])} × 120 + {won(L[1])} × 120 months", t0 + 0.7),
        )
    ):
        y = 226 + j * 262
        f = a * ap(t, s)
        card(c, 1222, y, 602, 242, mix(LINE, AMBER, P(t, way, way + 0.3)), f, 20)
        txt(c, name, 1258, y + 62, "b", 42, WHITE, f)
        txt(c, how, 1258, y + 106, "r", 27, SOFT, f)
        g = a * ap(t, way + 0.1 + j * 0.15)
        v = tot[j] * out(P(t, way + 0.1, way + 1.3))
        txt(c, won(v), 1256, y + 204, "b", 88, AMBER, g)
    f = a * ap(t, sum_ + 0.6)
    card(c, 1222, 750, 602, 194, LINE, f, 20)
    for i, s in enumerate(
        ("After that, the level kind is over.", "The renewable kind goes on,", f"at {won(L[2])} a month.")
    ):
        txt(c, s, 1258, 812 + i * 46, "s" if i == 0 else "r", 31, WHITE if i == 0 else SOFT, f)
    txt(
        c,
        "Published prices from two insurers. At one that sells both kinds, for ₩15,000 or ₩9,000 to start with, the two totals are equal.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, t0 + 1.2),
    )


CSVS = [
    ("model_point_table", "who is insured, and for what"),
    ("mort_table", "the chance of dying, by age"),
    ("rate_class_table", "what a health class changes"),
    ("prem_rate_table", "the published prices"),
    ("lapse_table", "how many owners leave"),
]
TAGS = [
    "one price, 20 years",
    "one price, 20 years",
    "renews up to 80",
    "the first term only",
    "20 years, paid in 10",
    "all premiums back",
    "one price, to age 80",
    "30 years, best health",
    "to 80, paid in 20",
    "double for accidents",
]  # what is special about each of the ten sample policies


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Term_KR_S")
    sp, da, pj, mo, ten = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("Projection takes", -0.1),
        T("and projects"),
        T("Ten sample", -0.1),
    )
    pill(c, 492, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.12, da + 0.55 + i * 0.12))
        y = 262 + i * 128
        card(c, 96, y, 440, 104, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 45, "m", 25, WHITE, f)
        txt(c, l, 120, y + 81, "r", 24, MUTED, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(538, y + 52), (584, y + 52), (636, 570)], t + i * 0.13, AMBER, g, 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 636, 470, 250, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 761, 554, "b", 48, WHITE, f, 0.5)
    txt(c, "reads them once", 761, 608, "r", 24, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(886, 570), (952, 570)], t, AMBER, f * h, 2, 0.9, 6)
    card(c, 952, 470, 250, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1077, 554, "b", 44, WHITE, f, 0.5)
    txt(c, "[point_id]", 1077, 608, "m", 27, TEAL, f * h, 0.5)
    f = a * ap(t, pj + 0.5)
    pipe(c, [(1202, 570), (1250, 570)], t, TEAL, f, 2, 0.9, 6)
    # the ten sample policies: a blue strip for the years of coverage, over the premiums to one scale of years
    for i, m in enumerate(D["mp"]):
        s = pj + 0.6 if i == 0 else ten + i * 0.08
        f = a * ap(t, s)
        x, y = 1250 + i % 2 * 292, 226 + i // 2 * 146
        me = i == 0
        hot = P(t, mo, mo + 0.3) * (1 - P(t, ten, ten + 0.4)) if me else 0
        col = mix(LINE, TEAL, 1 if me else 0.35)
        card(c, x, y, 282, 134, col, f, 12, mix(PANEL, TEAL, 0.12 * hot), 3 if me else 2)
        txt(c, f"[{m['id']}]", x + 14, y + 36, "M", 23, WHITE, f)
        txt(
            c,
            f"{'man' if m['sex'] == 'M' else 'woman'}, {m['age']}",
            x + (72 if m["id"] < 10 else 84),
            y + 36,
            "r",
            20,
            SOFT,
            f,
        )
        txt(c, f"₩{m['sa'] / 1e6:.0f}m", x + 272, y + 36, "b", 21, BLUE, f, 1)
        k = 254 / 40
        for r in range(0, m["years"], 10 if m["renews"] else m["years"]):
            n = 10 if m["renews"] else m["years"]
            e = P(t, mo + r * 0.03, mo + 0.7 + r * 0.03) if me else ap(t, ten + 0.3 + i * 0.08 + r * 0.01)
            rect(c, x + 14 + r * k, y + 54, n * k * e - 2, 8, BLUE, f, 3)
            v = (0.25, 0.4, 0.66, 1)[r // 10] * 27 if m["renews"] else 27
            rect(c, x + 14 + r * k, y + 93 - v, min(n, m["pays"]) * k * e - 2, v, AMBER, f, 3)
        txt(c, TAGS[i], x + 14, y + 121, "s", 22, PURPLE if m["renews"] else AMBER, f)


STEP = [
    ("premiums(0)", "one month’s premium", D["prem"][0], AMBER, "The premium comes", 2),
    ("expenses(0)", "120,000 to set up, and 2,000 a month to run", -D["exp"][0], MUTED, "Setting up", 2),
    ("commissions(0)", "60% of twelve premiums", -D["comm"][0], MUTED, "Commission", 2),
    ("claims(0)", "0.0046% that month × 100,000,000", -D["claim"][0], BLUE, "Then the claims", 2),
    ("pols_lapse(0)", "4.6% a year is 0.39% a month", D["lapsed"][0], PINK, "Last come", 6),
    ("pols_if(1)", "still in force, into the next month", D["pif"][1], TEAL, "And ninety", 6),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 0", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _, dp) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 5 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 121
        card(c, 96, y, 1020, 107, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 144, y + 53, 22, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 144, y + 63, "s", 27, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 190, y + 47, "M", 29, WHITE, f)
        txt(c, l, 190, y + 83, "r", 25, SOFT, f)
        s = f"{'−' if v < 0 else ''}{abs(v):,.{dp}f}"
        txt(c, s, 1086, y + 69, "b", 46, SOFT if col == MUTED else col, f * h, 1)
    # the money of the month as a waterfall, one bar for each of the first four steps, then the total
    X, w, z, k = lambda j: 1236 + j * 122, 100, 300, 0.00202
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
    s = T("is about", 0.5)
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
    txt(c, f"{v:.1%}", 1830, 884, "b", 34, TEAL, f, 1)
    txt(c, "In won, for one policy. The net includes 13.82 for handling claims.", 96, 984, "r", 22, MUTED, a * ap(t, s))


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    txt(c, "Projection[1]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    nx, s0, die, up, lap, down = (
        T("The next month"),
        T("And so it goes", 0.1),
        T("the chance of dying", -0.1),
        T("goes up", -0.1),
        T("the chance of a lapse", -0.1),
        T("goes down", -0.1),
    )
    s = (N - 6.6) * io(P(t, s0, down + 0.3))
    last = min(N - 1, int(s + 7.4)) if t > s0 else 0
    cols = [
        ("t", 166, WHITE),
        ("age", 262, SOFT),
        ("in force", 444, TEAL),
        ("claims", 628, BLUE),
        ("lapses", 812, PINK),
        ("next month", 1020, TEAL),
        ("cash flow", 1250, WHITE),
    ]
    card(c, 96, 226, 1182, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1262, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1182, 630))
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == 0 else ap(t, nx + 0.1 + min(i - 1, 5) * 0.22))
        nxt = D["pif"][i + 1] if i + 1 < N else 0
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1166, RH, (28, 44, 70), vis * 0.5, 8)
        for (n, x, col), v in zip(
            cols,
            (
                f"{i:,}",
                str(D["age"][i]),
                f"{D['pif'][i]:.6f}",
                f"{D['dead'][i]:.6f}",
                f"{D['lapsed'][i]:.6f}",
                f"{nxt:.6f}" if nxt else "0",
                f"{'−' if D['net'][i] < 0 else ''}{abs(D['net'][i]):,.2f}",
            ),
        ):
            txt(c, v, x, y + 4, "M" if n == "next month" else "m", 25, col, vis, 1)
    y = Y + (N - s) * RH + 2
    if y < 930:
        hatch(c, 104, y, 1166, 930 - y, MUTED, q)
        label(c, "the term ends, and so does the coverage", 687, y + 52, 29, WHITE, q * P(t, down, down + 0.5), 0.5)
    for i in range(3):  # what is left at the end of month i is in force at the start of month i + 1
        e = P(t, nx + 0.1 + i * 0.3, nx + 0.6 + i * 0.3)
        y = Y + (i - s) * RH + 52
        if y > 200:
            link = [(1028, y - 4), (1036, y - 4), (1036, y + 24), (460, y + 24), (460, y + RH - 4), (452, y + RH - 4)]
            poly(c, link, TEAL, a * 0.9, 3, e)
    c.restore()
    # the two rates that change along the way, by policy year
    for j, (name, key, col, tt, hi, top, dp) in enumerate(
        (
            ("Chance of dying", "q", RED, die, up, 0.0030, 3),
            ("Chance of a lapse", "w", PINK, lap, down, 0.0525, 1),
        )
    ):
        y = 226 + j * 362
        f = a * ap(t, s0 + 0.1)
        h = P(t, tt, tt + 0.3) * (1 - P(t, lap - 0.3, lap) if j == 0 else 1)
        card(c, 1318, y, 506, 348, mix(LINE, col, h), f, 18, mix(PANEL, col, 0.1 * h))
        txt(c, name, 1346, y + 50, "s", 30, WHITE, f)
        txt(c, "a year", 1796, y + 50, "r", 26, MUTED, f, 1)
        X = lambda m: 1352 + m / (N - 12) * 438
        V = lambda v: y + 306 - v / top * 196
        line(c, 1346, y + 306, 1796, y + 306, MUTED, f, 2)
        vals = D[key][::12]
        k = last / 12
        pts = [(X(12 * i), V(v)) for i, v in enumerate(vals) if i <= k]
        if len(pts) > 1:
            area(c, pts, [(x, y + 306) for x, _ in pts], col, f * 0.18)
            poly(c, pts, col, f, 5)
        circ(c, *pts[-1], 9, col, f)
        txt(c, f"{vals[0]:.{dp}%}", 1352, V(vals[0]) - (34 if j == 0 else 20), "b", 34, col, f)
        txt(c, f"{vals[-1]:.{dp}%}", 1796, V(vals[-1]) - 22, "b", 34, col, f * (k >= 19), 1)
    txt(c, f"{last + 1} months", 1274, 174, "b", 54, WHITE, a * ap(t, s0), 1)
    txt(
        c,
        "For one policy sold. The cash flow is the premium, less the claims, the commission and the expenses.",
        96,
        984,
        "r",
        22,
        MUTED,
        q,
    )


def s_renewal(c, t, a, t0):
    T = lambda w, d=0: at("renewal", w, d)
    head(c, t, a, t0, "The model", "When a term ends")
    on, each, three, say, take, pub, guess, new, dis, sw, back = (
        T("runs on", -0.2),
        T("Each time", -0.1),
        T("three things", -0.1),
        T("Some owners", -0.1),
        T("twenty percent", -0.1),
        T("No insurer"),
        T("an assumption", -0.1),
        T("The others", -0.1),
        T("And if a", -0.1),
        T("switched the", -0.1),
        T("it comes back", -0.1),
    )
    txt(c, "Projection[3], t = 119", 1824, 96, "m", 27, MUTED, a * ap(t, each), 1)
    # four terms in a row
    X = lambda y: 150 + y * 41.85
    f = a * ap(t, t0 + 0.2)
    for j in range(4):
        e = io(P(t, t0 + 0.2, t0 + 0.9)) if j == 0 else io(P(t, on + (j - 1) * 0.35, on + 0.55 + (j - 1) * 0.35))
        rect(c, X(10 * j) + 2, 240, 414.5, 42, DIM, f * 0.28, 9)
        rect(c, X(10 * j) + 2, 240, 414.5 * e, 42, TEAL, f, 9)
    for g in range(0, 41, 10):
        txt(c, str(AGE + g), X(g), 318, "s", 27, WHITE, f, 0 if g == 0 else 1 if g == 40 else 0.5)
    txt(c, "age", X(0) - 12, 318, "r", 24, MUTED, f, 1)
    for j in (1, 2, 3):
        g = a * ap(t, each + (j - 1) * 0.2, 0.3)
        h = P(t, three, three + 0.4) if j == 1 else 0
        circ(c, X(10 * j), 261, 29 + 5 * h, mix(INK, WHITE, h), g)
        circ(c, X(10 * j), 261, 29, INK, g)
        again(c, X(10 * j), 261, 18, g, io(P(t, each + (j - 1) * 0.2, each + 0.8 + (j - 1) * 0.2)))
    hs = [P(t, v, v + 0.3) for v in (say, new, dis)]
    for j, (name, col) in enumerate((("Some say no", PURPLE), ("A new premium", AMBER), ("The waiver ends", AMBER))):
        x = 96 + j * 584
        g = a * ap(t, each + 0.2 + j * 0.15) * lerp(0.4, 1, hs[j])
        card(c, x, 346, 560, 598, mix(LINE, col, hs[j]), g, 20)
        circ(c, x + 50, 398, 24, col, g)
        txt(c, str(j + 1), x + 50, 409, "b", 31, INK, g, 0.5)
        txt(c, name, x + 92, 412, "b", 40, WHITE, g)
    # 1 two in ten leave
    f = a * ap(t, each + 0.3) * lerp(0.4, 1, hs[0])
    e = io(P(t, take, take + 0.9))
    for i in range(10):
        x, y = 172 + i % 5 * 88, 574 + i // 5 * 134
        if i % 5 == 4:
            person(c, x, y, 104, TEAL, f * (1 - P(e, 0, 0.3)) if e else f)
            person(c, x + 40 * e, y + 10 * e, 104, PURPLE, f * P(e, 0, 0.3) * lerp(1, 0.5, P(e, 0.5, 1)))
        else:
            person(c, x, y, 104, TEAL, f)
    txt(c, "20% leave, all in one month", 376, 776, "s", 34, WHITE, a * ap(t, take + 0.3), 0.5)
    g = a * ap(t, pub)
    h = P(t, guess, guess + 0.3)
    card(c, 124, 812, 504, 104, mix(LINE, AMBER, h), g, 12, INK, 3)
    txt(c, "renewal_decline_base = 0.2", 376, 856, "M", 27, WHITE, g, 0.5)
    txt(c, "an assumption: nobody publishes it", 376, 896, "s" if h > 0.5 else "r", 25, mix(SOFT, AMBER, h), g, 0.5)
    # 2 the premium for the new age
    f = a * ap(t, new + 0.1)
    for j, (v, s1, s2) in enumerate(((L[0], "set at 40", "t = 119"), (L[1], "set at 50", "t = 120"))):
        x = 740 + j * 250
        g = f if j == 0 else a * ap(t, new + 0.5)
        h = v * 0.0155 * (1 if j == 0 else out(P(t, new + 0.5, new + 1.3)))
        rect(c, x, 846 - h, 190, h, AMBER, g, 10)
        txt(c, won(v), x + 95, 846 - h - 20, "b", 44, AMBER, g, 0.5)
        txt(c, s1, x + 95, 884, "s", 30, WHITE, g, 0.5)
        txt(c, s2, x + 95, 918, "m", 23, MUTED, g, 0.5)
    line(c, 720, 848, 1200, 848, MUTED, f, 2)
    again(c, 835, 590, 40, a * ap(t, new + 0.3, 0.3), io(P(t, new + 0.3, new + 1.1)))
    txt(c, f"×{L[1] / L[0]:.2f}", 835, 514, "b", 40, PURPLE, a * ap(t, new + 0.9), 0.5)
    # 3 a waiver does not go on into the new term
    f = a * ap(t, dis + 0.2)
    p = month_at(t, [(sw, 1), (sw + 0.6, 0), (back + 0.1, 0), (back + 0.7, 1)])
    toggle(c, 1444, 478, 200, p, f)
    u = clamp((t - back - 0.3) / 0.2)
    txt(c, "premium on", 1544, 644, "b", 42, AMBER, f * (1 - P(t, sw + 0.2, sw + 0.4) + u), 0.5)
    txt(c, "premium off", 1544, 644, "b", 42, SOFT, f * P(t, sw + 0.3, sw + 0.5) * (1 - u), 0.5)
    txt(c, "after a severe disability", 1544, 688, "r", 28, SOFT, f * P(t, sw + 0.3, sw + 0.5) * (1 - u), 0.5)
    txt(c, "in the new term, they pay again", 1544, 688, "r", 28, SOFT, f * u, 0.5)
    f = a * ap(t, dis + 0.5)
    card(c, 1292, 748, 504, 168, LINE, f, 12, INK)
    txt(c, "the share of premiums switched off", 1544, 790, "r", 25, SOFT, f, 0.5)
    for j, (m, v) in enumerate(((119, f"{D['off3'][TM - 1]:.4f}"), (120, "0"))):
        g = f if j == 0 else a * ap(t, back)
        txt(c, f"wop_waived_frac({m})", 1318, 838 + j * 46, "m", 26, WHITE, g)
        txt(c, v, 1770, 838 + j * 46, "M", 28, AMBER if j else SOFT, g, 1)


# A thousand policies: whole policies leave as the model's in-force count falls. Each goes to claims or to lapses,
# whichever count is then further behind the model's.
def _fates():
    fate, k, seen, due = {}, 0, {"dead": 0, "lapse": 0}, {"dead": 0.0, "lapse": 0.0}
    order = np.random.default_rng(8).permutation(1000)
    for m in range(N):
        due["dead"] += D["dead"][m] * 1000
        due["lapse"] += D["lapsed"][m] * 1000
        now, nxt = round(D["pif"][m] * 1000), round((D["pif"][m + 1] if m + 1 < N else D["over"]) * 1000)
        for _ in range(now - nxt):
            way = max(due, key=lambda w: due[w] - seen[w])
            seen[way] += 1
            fate[int(order[k])] = (m, way)
            k += 1
    for i in order[k:]:
        fate[int(i)] = (N, "end")
    return fate


FATE = _fates()
GONE = {w: [sum(1 for m, v in FATE.values() if v == w and m < k) for k in range(N + 1)] for w in ("lapse", "dead")}
assert (GONE["lapse"][N], GONE["dead"][N]) == (221, 21), "the dots do not show the figures that the narration gives"


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    go, lp_, early, dd_, end, stop = (
        T("Over twenty", -0.1),
        T("two hundred and twenty", -0.1),
        T("most of them", -0.1),
        T("Twenty-one pay", -0.1),
        T("And seven", -0.1),
        T("where the"),
    )
    mi = month_at(t, [(go, 0), (early + 0.4, 60), (dd_ + 0.2, 150), (end + 0.9, N)])
    k = min(N, int(mi))
    done = P(t, end + 0.9, end + 1.7)
    hot = dict(
        lapse=P(t, lp_, lp_ + 0.3) * (1 - P(t, dd_, dd_ + 0.3)), dead=P(t, dd_, dd_ + 0.3) * (1 - P(t, end, end + 0.3))
    )
    hot["end"] = P(t, end, end + 0.3)
    for i in range(1000):
        x, y = 107 + i % 50 * 22, 251 + i // 50 * 22
        e = ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        m, w = FATE[i]
        u = clamp((mi + 12 * max(0, t - end - 0.9) - m) / 9) if w != "end" else done
        if u <= 0:
            circ(c, x, y, 7.5, TEAL, a * e)
        elif w == "dead":
            circ(c, x, y, 7.5 + 4 * math.sin(math.pi * clamp(u * 0.5)) * (1 - hot["dead"]) + 3.5 * hot["dead"], BLUE, a)
        elif w == "end":
            circ(c, x, y, 7.5, TEAL, a * (1 - u))
            circ(c, x, y, 6.5, TEAL, a * u, 2.5)
        else:
            circ(c, x, y, 7.5, mix(PINK, DIM, P(u, 0.5, 1)), a * lerp(1, 0.34, P(u, 0.5, 1)))
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(AGE + k // 12), 1824, 146, "b", 72, WHITE, q, 1)
    lp, dd = GONE["lapse"][k], GONE["dead"][k]
    for j, (n, l, v, col, w) in enumerate(
        (
            ("Lapsed", "stopped paying, got nothing", lp, PINK, "lapse"),
            ("Claims", "₩100,000,000 each", dd, BLUE, "dead"),
            (
                "In force" if not done else "Reached 60",
                "still covered" if not done else "the coverage simply stops",
                1000 - lp - dd,
                TEAL,
                "end",
            ),
        )
    ):
        f = a * ap(t, t0 + 0.3 + j * 0.1)
        y = 238 + j * 152
        card(c, 1254, y, 570, 136, col, f, 16, mix(PANEL, col, 0.22 * hot[w]))
        txt(c, n, 1286, y + 62, "s", 38, WHITE, f)
        txt(c, l, 1286, y + 102, "r", 26, SOFT, f)
        txt(c, f"{v:,}", 1792, y + 92, "b", 74, col, f, 1)
    X = lambda m: 170 + m / N * 1654
    Y = lambda v: 930 - v * 185
    line(c, 170, 930, 1824, 930, MUTED, q, 2)
    txt(c, "100%", 156, Y(1) + 8, "r", 22, MUTED, q, 1)
    txt(c, "0%", 156, 938, "r", 22, MUTED, q, 1)
    line(c, 170, Y(1), 1824, Y(1), LINE, q, 1.5)
    val = D["pif"] + [D["over"]]
    idx = sorted(set(range(0, k + 1, 3)) | {k})
    pts = [(X(m), Y(val[m])) for m in idx]
    area(c, pts, [(x, 930) for x, _ in pts], TEAL, a * 0.22)
    poly(c, pts, TEAL, a, 5)
    f = a * ap(t, early)
    rect(c, X(0), 722, X(60) - X(0), 208, PINK, f * 0.14, 4)
    txt(c, "150 of the 221 lapses", X(30), 832, "s", 29, PINK, f, 0.5)
    txt(c, "in the first five years", X(30), 870, "r", 27, SOFT, f, 0.5)
    rect(c, X(N) - 5, Y(val[N]), 7, 930 - Y(val[N]), WHITE, a * P(t, stop, stop + 0.3), 2)
    circ(c, *pts[-1], 9, TEAL, q)
    for g in range(40, 61, 5):
        txt(c, str(g), X((g - 40) * 12), 966, "r", 23, MUTED, q, 0.5)
    txt(c, "Policies in force, by age", X(200), Y(0.34), "s", 28, TEAL, q, 0.5)


RUN = D["run"]
ZERO = next(t for t in range(1, N) if RUN[t] >= 0)  # the month that brings the running total back to zero
TOP = RUN.index(max(RUN))  # and the month after which it falls


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    txt(c, "the level kind, for each policy sold", 1824, 96, "r", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.2)
    one, out_, two, back, clm, top, ris, by3, left, sum_ = (
        T("The first month", -0.1),
        T("an outlay"),
        T("It takes two", -0.1),
        T("to earn", 0.3),
        T("For thirteen", -0.1),
        T("climbs", 0.3),
        T("Then rising", -0.1),
        T("by three", -0.1),
        T("What is left", -0.1),
        T("about a hundred", -0.1),
    )
    X0, X1 = 250, 1590
    X = lambda m: X0 + m / N * (X1 - X0)
    mi = month_at(
        t,
        [(one + 0.3, 0), (out_ + 0.6, 1), (two, 1), (back, ZERO + 1), (clm, ZERO + 1), (top, TOP + 1)]
        + [(ris, TOP + 1), (T("quarters", 0.4), N)],
    )
    k = int(mi)
    # the money of each month: in, and out
    y0, kk, Z0 = 478, 0.0108, 250
    Y = lambda v: y0 - v * kk
    txt(c, "Each month", 96, 232, "s", 30, WHITE, q)
    for v in (0, 10000, 20000):
        line(c, X0, Y(v), X1, Y(v), LINE if v else MUTED, q, 1.3 if v else 2)
        txt(c, won(v), X0 - 16, Y(v) + 8, "r", 23, MUTED, q, 1)
    cost = [D["exp"][m] + D["comm"][m] + D["cexp"][m] for m in range(N)]
    idx = range(1, k)
    if len(idx) > 1:
        lo = [(X(m + 0.5), Y(D["claim"][m])) for m in idx]
        hi = [(X(m + 0.5), Y(D["claim"][m] + cost[m])) for m in idx]
        area(c, lo, [(x, y0) for x, _ in lo], BLUE, a * 0.85)
        area(c, hi, lo, MUTED, a * 0.9)
        pts = [(X(m + 0.5), Y(D["prem"][m])) for m in idx]
        poly(c, pts, INK, a * 0.8, 11)
        poly(c, pts, AMBER, a, 6)
    f = a * ap(t, one + 0.3)
    e = io(P(t, one + 0.3, out_ + 0.6))
    rect(c, X(0), lerp(y0, Z0, e), 14, y0 - lerp(y0, Z0, e), MUTED, f, 3)
    for j in (0, 1):  # the first month does not fit: it is more than ten times the scale
        poly(c, [(X(0) - 5, 282 + 13 * j), (X(0) + 19, 270 + 13 * j)], INK, f * P(e, 0.9, 1), 5)
    first = D["exp"][0] + D["comm"][0] + D["claim"][0] + D["cexp"][0]
    label(c, f"{won(first)} out in the first month", X(0) + 26, 256, 27, WHITE, f * P(e, 0.7, 1))
    for y, ls, col in (
        (318, ("premiums",), AMBER),
        (366, ("commission,", "expenses"), MUTED),
        (444, ("claims",), BLUE),
    ):
        g = a * ap(t, two + 0.2)
        rect(c, 1640, y - 18, 20, 20, col, g, 5)
        wrap(c, ls, 1674, y, "r", 25, WHITE, g, 0, 1.2)
    # the running total
    z, r = 796, 0.000574
    R = lambda v: z - v * r
    txt(c, "Running total", 96, 536, "s", 30, WHITE, q)
    for v in (-200000, 0, 200000, 400000):
        line(c, X0, R(v), X1, R(v), LINE if v else MUTED, q, 1.3 if v else 2.5)
        txt(c, won(v), X0 - 16, R(v) + 8, "r", 23, MUTED, q, 1)
    pts = [(X(m + 1), R(RUN[m])) for m in range(min(k, N))]
    if pts:
        pts = [(X0, z), (X0 + 3, R(RUN[0]))] + pts
        for y1, y2, col in ((500, z, TEAL), (z, 960, RED)):
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(X0, y1, X1 + 4, y2))
            area(c, pts, [(x, z) for x, _ in pts], col, a * 0.28)
            c.restore()
        poly(c, pts, WHITE, a, 6)
        circ(c, *pts[-1], 10, WHITE, a)
    txt(c, won(RUN[0]), X(4), R(RUN[0]) + 12, "b", 40, RED, a * ap(t, T("more than", 0.2)))
    f = a * ap(t, back)
    circ(c, X(ZERO + 1), z, 15, WHITE, f, 4)
    label(c, "2½ years", X(ZERO + 1) + 26, z + 48, 32, WHITE, f)
    f = a * ap(t, top - 0.1)
    line(c, X(TOP + 1), Y(20000), X(TOP + 1), y0, WHITE, f * 0.6, 2.5, [6, 9])
    txt(c, won(RUN[TOP]), X(TOP + 1), R(RUN[TOP]) - 18, "b", 42, TEAL, f, 0.5)
    line(c, X(TOP + 1), R(RUN[TOP]) + 14, X(TOP + 1), 948, WHITE, f * 0.6, 2.5, [6, 9])
    f = a * ap(t, by3)
    brace(c, 1640, R(RUN[TOP]), R(RUN[-1]), RED, f, 4)
    txt(c, f"−{1 - RUN[-1] / RUN[TOP]:.0%}", 1664, (R(RUN[TOP]) + R(RUN[-1])) / 2 + 14, "b", 44, RED, f)
    circ(c, X(N), R(RUN[-1]), 16, TEAL, a * ap(t, left), 5)
    txt(c, won(RUN[-1]), 1616, R(RUN[-1]) + 64, "b", 44, TEAL, a * ap(t, sum_))
    for g in (1, 5, 10, 13, 15, 20):
        h = P(t, top - 0.1, top + 0.2) if g == 13 else 0
        txt(c, str(g), X(12 * g), 976, "s" if h else "r", 24, mix(MUTED, WHITE, h), q, 0.5)
    txt(c, "years", X0 - 16, 976, "r", 23, MUTED, q, 1)


def s_lapse(c, t, a, t0):
    T = lambda w, d=0: at("lapse", w, d)
    head(c, t, a, t0, "The results", "Why lapses matter")
    q = a * ap(t, t0 + 0.2)
    dear, quits, favor, one, pct, on, twice, right, setc, last, just = (
        T("the last years", -0.1),
        T("an owner who", -0.1),
        T("does the insurer", -0.1),
        T("In the first", -0.1),
        T("four point", -0.1),
        T("If that", -0.1),
        T("almost twice"),
        T("right to", -0.1),
        T("set the curve"),
        T("by the last", -0.1),
        T("just one", -0.1),
    )
    u = io(P(t, one - 0.5, one + 0.2))  # the running total makes room for the lapses
    drop = io(P(t, setc - 0.1, setc + 0.9))
    # the chance of a lapse in each policy year
    g = a * P(u, 0.5, 1)
    card(c, 96, 226, 760, 718, LINE, g, 20)
    txt(c, "Chance of a lapse, by policy year", 130, 282, "s", 31, WHITE, g)
    X, y0, k = lambda i: 132 + i * 34.6, 876, 11200
    w = D["w"][::12]
    rect(c, X(13) - 3, 318, X(19) + 31 - X(13), 562, RED, g * 0.17, 6)
    for i in range(20):
        rect(c, X(i), y0 - 4, 28, 4, DIM, g, 2)
        txt(c, str(i + 1), X(i) + 14, 912, "r", 22, MUTED, g * (i + 1 in (1, 5, 10, 15, 20)), 0.5)
        if i == 0:
            h, col = w[0] * out(P(t, pct, pct + 0.6)), PINK
        else:
            s = on + 0.2 + i * (twice - on - 0.4) / 20
            h, col = lerp(w[0], w[i], drop) * out(P(t, s, s + 0.4)), mix(LIME, PINK, P(drop, 0, 0.3))
        rect(c, X(i), y0 - h * k, 28, h * k, col, a * (1 if i == 0 else lerp(0.6, 1, drop)), min(5, h * k / 2))
    end, y1 = X(19) + 28, y0 - w[0] * k
    line(c, X(1), y1, end, y1, LIME, a * P(drop, 0.1, 0.6) * 0.8, 3, [10, 9])
    txt(c, "4.6%", X(0), y1 - 18, "b", 36, PINK, a * ap(t, pct + 0.3))
    txt(c, "every year", end, y1 - 18, "s", 30, LIME, a * ap(t, on + 0.8), 1)
    dashbox(c, X(13) - 7, y1 - 7, end - X(13) + 14, y0 - y1 + 14, WHITE, a * ap(t, right) * (1 - P(drop, 0, 0.3)), 8, 5)
    f = a * ap(t, setc + 0.5)
    txt(c, "the regulators’ curve", X(6) + 4, 612, "b", 34, PINK, f)
    txt(c, "since 2024", X(6) + 4, 654, "r", 28, SOFT, f)
    f = a * ap(t, just)
    txt(c, "1 in 1,000", end, 824, "b", 34, WHITE, f, 1)
    txt(c, "0.1%", end, 782, "s", 30, PINK, f, 1)
    circ(c, X(19) + 14, y0 - 6, 20, WHITE, a * ap(t, last), 4)
    # what the insurer is left with
    cx = lerp(96, 888, u)
    card(c, cx, 226, 1824 - cx, 718, LINE, q, 20)
    txt(c, "Running total", cx + 34, 282, "s", 31, WHITE, q)
    txt(c, "for each policy sold", cx + 34 + tw("Running total", "s", 31) + 14, 282, "r", 26, MUTED, q)
    X0, X1, xe, z, r = cx + 172, 1592, 1612, 716, 0.00076
    XX = lambda m: X0 + m / N * (X1 - X0)
    R = lambda v: z - v * r
    rect(c, XX(TOP + 1), 318, X1 - XX(TOP + 1), 570, RED, a * ap(t, dear) * 0.17, 6)
    f = a * ap(t, dear + 0.2)
    txt(c, "years 14 to 20", (XX(TOP + 1) + X1) / 2, 836, "s", 25, RED, f, 0.5)
    for v in (-200000, 0, 200000, 400000):
        line(c, X0, R(v), X1, R(v), LINE if v else MUTED, q, 1.3 if v else 2.5)
        txt(c, won(v), X0 - 14, R(v) + 8, "r", 22, MUTED, q, 1)
    for g in (1, 5, 10, 15, 20):
        txt(c, str(g), XX(12 * g), 918, "r", 22, MUTED, q, 0.5)
    txt(c, "years", X0 - 14, 918, "r", 22, MUTED, q, 1)
    line_ = lambda run: [(X0, z)] + [(XX(m + 1), R(v)) for m, v in enumerate(run)]
    dim = P(t, on, on + 0.4) * (1 - P(t, setc, setc + 0.5))
    poly(c, line_(RUN), WHITE, a * lerp(1, 0.45, dim), 6, io(P(t, t0 + 0.3, t0 + 1.3)))
    poly(c, line_(D["run_flat"]), LIME, a * lerp(1, 0.55, P(t, setc, setc + 0.5)), 6, P(t, on + 0.4, twice))
    # one who quits at the top: the insurer keeps what it has, and is spared the rest
    f = a * ap(t, quits) * (1 - P(t, on - 0.1, on + 0.3))
    x, y = XX(TOP + 1), R(RUN[TOP])
    person(c, x, y - 16, 66, PINK, f)
    txt(c, "quits here", x - 44, y - 34, "s", 30, PINK, f, 1)
    f *= ap(t, favor)
    arrow(c, x + 10, y, X1 - 4, y, TEAL, f, 5, io(P(t, favor, favor + 0.8)))
    wrap(c, ("the insurer", "keeps this"), xe, y + 2, "s", 30, TEAL, f * ap(t, favor + 0.5), 0, 1.24)
    y = R(RUN[-1])
    f = a * ap(t, t0 + 1.1)
    circ(c, X1, y, 11, WHITE, f)
    txt(c, won(RUN[-1]), xe, y + 12, "b", 38, WHITE, f)
    txt(c, "krlib’s lapses", xe, y + 46, "r", 24, SOFT, f)
    y = R(D["run_flat"][-1])
    f = a * ap(t, twice - 0.2)
    circ(c, X1, y, 11, LIME, f)
    txt(c, won(D["run_flat"][-1]), xe, y + 8, "b", 38, LIME, f)
    txt(c, "4.6% every year", xe, y - 34, "r", 24, SOFT, f)
    txt(c, f"×{D['run_flat'][-1] / RUN[-1]:.1f}", xe, y - 74, "b", 58, LIME, a * ap(t, twice))
    note = (
        "Not part of krlib: 4.6% in every year is a run made for this video, with one cell of lapse_table.csv changed."
    )
    txt(c, note, 96, 984, "s", 24, LIME, a * ap(t, on + 0.3))


def s_boundary(c, t, a, t0):
    T = lambda w, d=0: at("boundary", w, d)
    head(c, t, a, t0, "The results", "Where does the contract end?")
    q = a * ap(t, t0 + 0.2)
    ends, stop, lost, cnt, upto, earn, most, sett = (
        T("the contract ends", -0.1),
        T("Stop after", -0.1),
        T("it has lost"),
        T("Count every", -0.1),
        T("up to eighty", -0.1),
        T("and it has earned"),
        T("most of it", -0.1),
        T("it is a single", -0.1),
    )
    NT = D["net_term"]
    X = lambda j: 160 + j * 280
    y0, k = 818, 430 / NT[3]
    # the term at whose end the contract stops
    wall = month_at(t, [(stop - 0.1, 4), (stop + 0.7, 1), (cnt + 0.1, 1), (upto + 0.6, 4)])
    txt(c, "Cash flow of each ten-year term, for each policy sold", 96, 246, "s", 30, SOFT, q)
    for j in range(5):
        line(c, X(j), 290, X(j), y0 + 62, PURPLE if 0 < j < 4 else LINE, q * (0.45 if 0 < j < 4 else 1), 2, [7, 9])
        txt(c, str(AGE + 10 * j), X(j), 920, "s", 27, WHITE, q, 0.5)
    txt(c, "age", X(0) - 26, 920, "r", 24, MUTED, q, 1)
    vals = [D["first"] if t < cnt + 0.3 else NT[0]] + NT[1:]
    for j, v in enumerate(vals):
        s = stop + 0.6 if j == 0 else lerp(cnt + 0.1, upto + 0.6, (j - 0.6) / 3)
        e = out(P(t, s, s + 0.7))
        h, col = abs(v) * k * e, TEAL if v > 0 else RED
        rect(c, X(j) + 38, y0 - h if v > 0 else y0, 204, h, col, a, min(8, h / 2))
        f = a * ap(t, s + 0.4) * (1 - (P(t, cnt, cnt + 0.25) - P(t, cnt + 0.35, cnt + 0.7) if j == 0 else 0))
        txt(c, won(v), X(j) + 140, y0 - h - 20 if v > 0 else y0 + h + 42, "b", 38, col, f, 0.5)
    txt(c, f"{NT[3] / sum(NT):.0%}", X(3) + 140, 584, "b", 74, INK, a * ap(t, most), 0.5)
    txt(c, "of the total", X(3) + 140, 628, "s", 30, INK, a * ap(t, most), 0.5)
    line(c, X(0), y0, X(4), y0, MUTED, q, 2.5)
    for j in (1, 2, 3):  # a renewal counts only where the contract goes on
        f = a * ap(t, t0 + 0.5 + 0.2 * j) * P(wall, j + 0.02, j + 0.25)
        circ(c, X(j), y0, 25, INK, f)
        again(c, X(j), y0, 15, f)
    f = a * ap(t, ends)
    x = X(wall)
    if wall < 3.999:
        rect(c, x, 282, X(4) + 20 - x, 606, INK, f * 0.62)
        hatch(c, x, 282, X(4) + 20 - x, 606, MUTED, f * 0.6)
        g = f * P(t, stop + 0.6, stop + 0.9) * (1 - P(t, cnt, cnt + 0.3))
        label(c, "not counted", (X(1) + X(4)) / 2, 600, 36, SOFT, g, 0.5)
    rect(c, x - 4, 282, 8, 606, WHITE, f, 3)
    label(c, "the contract ends here", x, 300, 28, INK, f, clamp(wall - 1.5), WHITE)
    # the two answers, which are model points 4 and 3
    for y, n, s, l, v, col, t1, t2 in (
        (226, "The first term only", '"current_term"', "Projection[4]", D["first"], RED, stop, lost),
        (476, "Every renewal, to 80", '"ceiling"', "Projection[3]", sum(NT), TEAL, cnt, earn),
    ):
        f = a * ap(t, t1)
        h = P(t, sett, sett + 0.3)
        card(c, 1352, y, 472, 226, col, f, 20)
        txt(c, n, 1384, y + 54, "s", 32, WHITE, f)
        txt(c, won(v), 1384, y + 132, "b", 68, col, a * ap(t, t2))
        txt(c, l, 1384, y + 192, "m", 24, MUTED, f)
        txt(c, s, 1794, y + 192, "M", 24, mix(SOFT, AMBER, h), f * h, 1)
    txt(c, "contract boundary", 1352, 792, "b", 48, WHITE, a * ap(t, T("the contract boundary", -0.1)))
    f = a * ap(t, sett)
    txt(c, "a column of the model point table:", 1352, 842, "r", 27, SOFT, f)
    txt(c, "contract_boundary", 1352, 886, "M", 30, AMBER, f)
    txt(
        c,
        "Undiscounted. The first term differs a little between the two runs: "
        "lapses fall to 0.1% by the end of the contract, wherever that is.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, cnt + 0.5),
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
            ("Term_KR_S", "the model", "the model"),
            ("product-spec.md", "its specification", "its specification"),
            ("sources.md", "its sources", "and its sources"),
        )
    ):
        v = ap(t, at("end", w_, -0.1))
        x = 420 + i * 370
        card(c, x, 664 + 16 * (1 - v), 340, 120, TEAL, a * v, 14, INK)
        txt(c, n, x + 170, 714 + 16 * (1 - v), "M", 28, WHITE, a * v, 0.5)
        txt(c, l, x + 170, 754 + 16 * (1 - v), "r", 25, MUTED, a * v, 0.5)
    v = ap(t, at("end", "in krlib"))
    txt(c, "krlib/products/term_life", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "same"), ("The model", "model", "renewal"), ("The results", "thousand", "boundary")],
)
