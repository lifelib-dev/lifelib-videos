"""Cancer Insurance explainer: the product, and the Cancer_JP_S model of jplib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__)
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal cover and the policies never diagnosed, pink a diagnosis and the
# policies that have had one, blue the lump sums, purple treatment months, lime the other care, grey lapses, expenses and
# commission, green survival. A small square is always worth ¥10,000, the base amount of the policy shown.
D = film.data  # model point 1: male 40, ¥3,000 a month; one value per policy month
N = D["n"]
CARE = ("TREAT", "HOSP", "SURGERY", "OUTPATIENT", "ADVANCED")
yen = lambda v, d=0: f"{'−' if v < 0 else ''}¥{abs(v):,.{d}f}"


def squares(c, x, y, n, rows, p, col, a=1.0, q=1.0, up=True, wave=False, sw=0):
    """n squares in columns of `rows`, p apart, from the corner (x, y); q from 0 to 1 fills them in"""
    if a < 0.004 or q <= 0:
        return
    s, cols = p * 0.86, -(-n // rows)
    for i in range(n):
        k, r = divmod(i, rows)
        d = (k + r) / max(1, cols + rows - 2) if wave else i / max(1, n - 1)
        e = out(clamp((q * 1.35 - d) / 0.35))
        if e > 0:
            m, v = x + k * p + s / 2, (y - r * p - s / 2) if up else (y + r * p + s / 2)
            rect(c, m - s * e / 2, v - s * e / 2, s * e, s * e, col, a, p * 0.14, sw)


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


def heads(c, t, a, t0, kick, titles):
    """one heading over several narration lines: titles are (start, text)"""
    txt(c, kick, 96, 96 + 22 * (1 - out(P(t, t0, t0 + 0.55))), "s", 28, AMBER, a)
    for i, (s, title) in enumerate(titles):
        e = titles[i + 1][0] if i + 1 < len(titles) else 1e9
        if s <= t < e:
            v = out(P(t, s, s + 0.55))
            txt(c, title, 93, 174 + 22 * (1 - v), "b", 66, WHITE, a * (v if i else 1) * (1 - P(t, e - 0.2, e)))


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def skyline(c, x0, y0, p, t, a, t1, t2, t3, months=9):
    """six premiums, a diagnosis, and the care after it, each square ¥10,000; the thumbnail draws it too"""
    for i in range(6):  # ¥3,000 is three tenths of a square
        e = out(P(t, t1 + i * 0.13, t1 + 0.5 + i * 0.13))
        rect(c, x0 + i * p, y0 - 0.3 * p * e, p * 0.86, 0.3 * p * e, AMBER, a, 3)
    x = x0 + 6.35 * p
    squares(c, x, y0, 100, 20, p, BLUE, a, P(t, t2, t2 + 1.5), wave=True)
    x += 5.35 * p
    squares(c, x, y0, 20, 20, p, LIME, a, P(t, t3, t3 + 0.6))
    squares(c, x + p, y0, 14, 20, p, LIME, a, P(t, t3 + 0.35, t3 + 0.9))
    for i in range(months):
        s = t3 + 0.7 + i * 0.24
        squares(c, x + (2 + i) * p, y0, 10, 10, p, PURPLE, a * min(1, (months - i) / 4), P(t, s, s + 0.5))
    return x0 + 3 * p, x0 + 8.85 * p, x + (2 + months) * p / 2  # the middle of each part


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    found, care = T("pays when", 0.1), T("goes on", 0.1)
    x0, y0, p = 1076, 850, 32
    m = skyline(c, x0, y0, p, t, a, 0.5, found, care)
    line(c, x0 - 10, y0 + 9, x0 + 22.7 * p, y0 + 9, SOFT, a * ap(t, 0.3, 0.8), 3)
    for x, s, col, s_ in ((m[0], "Premiums", AMBER, 0.9), (m[1], "Diagnosis", BLUE, found), (m[2], "Treatment", PURPLE, care)):
        txt(c, s, x, y0 + 60, "s", 34, col, a * ap(t, s_), 0.5)
    v = ap(t, 0.3, 0.8)
    txt(c, "Japan", 104, 282 + 24 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Cancer", "Insurance")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 462 + i * 182 + 30 * (1 - v), "b", 180, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 748 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "jplib · Cancer_JP_S", 104, 826 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Multiples of one amount")
    f = a * ap(t, T("In Japan", 0.1))
    txt(c, "25.2 million", 1824, 118, "b", 58, WHITE, f, 1)
    txt(c, "policies in force in Japan, March 2025", 1824, 160, "r", 27, SOFT, f, 1)
    for i, (s, w_) in enumerate((("No death benefit", "with no death"), ("No cash value", "and no cash"))):
        f = a * ap(t, T(w_, 0.1))
        x = 1036 + i * 404
        card(c, x, 222, 384, 92, LINE, f, 16)
        cross(c, x + 48, 268, 13, SOFT, f, P(t, T(w_, 0.3), T(w_, 0.8)))
        txt(c, s, x + 82, 281, "s", 34, WHITE, f)
    base, p, top = T("a base amount", -0.2), 36, 432
    e = ap(t, base, 0.5)
    z = 92 * (e + 0.25 * math.sin(math.pi * e))
    rect(c, 142 - z / 2, 268 - z / 2, z, z, WHITE, a * ap(t, base, 0.2), 13)
    f = a * ap(t, T("ten thousand", -0.1))
    txt(c, "¥10,000", 212, 272, "b", 56, WHITE, f)
    txt(c, "the base amount", 212, 308, "r", 28, SOFT, a * ap(t, base + 0.2))
    fix = T("It pays fixed", 0.1)
    for i, (x, w, n, cols, col, amount, per, note, cue, full) in enumerate(
        (
            (96, 440, "Diagnosis", 10, BLUE, "¥1,000,000", "", "100 times the base amount", "A diagnosis", "a hundred"),
            (560, 330, "Operation", 2, LIME, "¥200,000", "", "20 times, every time", "An operation", "twenty times"),
            (914, 443, "Treatment month", 9, PURPLE, "¥100,000", "a month", "10 times, up to 60 months", "A month", "ten times"),
            (1381, 443, "Hospital day", 7, LIME, "¥10,000", "a day", "once, with no limit on days", "And every day", "once,"),
        )
    ):
        on, go = T(cue, -0.1), T(full, -0.05)
        h = P(t, on, on + 0.4)
        f = a * ap(t, t0 + 0.4 + i * 0.1)
        card(c, x, 346, w, 604, mix(LINE, col, h), f, 20)
        txt(c, n, x + 40, 402, "b", 38, mix(SOFT, WHITE, max(h, P(t, fix + i * 0.35, fix + 0.3 + i * 0.35))), f)
        gx = x + 40
        for k in range(cols):  # the empty places
            for r in range(10):
                g = 1 if i < 2 else lerp(1, 0.35, k / 8) if i == 2 else lerp(1, 0.3, r / 9)
                rect(c, gx + k * p, top + r * p, 31, 31, DIM, f * 0.34 * g, 5)
        rect(c, gx, top, 31, 31, WHITE, f * ap(t, base + 0.5 + i * 0.12) * (1 - P(t, go, go + 0.3)), 5)
        if i < 2:
            squares(c, gx, top, cols * 10, 10, p, col, a, P(t, go, go + (1.3, 0.7)[i]), False, i == 0)
        elif i == 2:
            for k in range(cols):
                s = go + (0 if k == 0 else 0.9 + k * 0.16)
                squares(c, gx + k * p, top, 10, 10, p, col, a * (1 if k == 0 else 0.42 * (1 - k / 11)), P(t, s, s + 0.5), False)
                txt(c, str(k + 1), gx + k * p + 15.5, top + 388, "r", 21, MUTED, f * ap(t, go + 0.3 + k * 0.16), 0.5)
        else:
            for d in range(70):
                s = go + (0 if d == 0 else 0.5 + d * 0.045)
                v = ap(t, s, 0.3)
                u = gx + d % 7 * p, top + d // 7 * p
                rect(c, *u, 31, 31, col, a * v * (1 if d < 14 else 0.3 * (1 - d / 80)), 5)
                txt(c, str(d + 1), u[0] + 15.5, u[1] + 22, "s", 17, INK if d < 14 else SOFT, a * v * (1 if d < 14 else 0.5), 0.5)
        g = a * ap(t, fix + i * 0.35) * (1 - P(t, on - 0.2, on + 0.2))
        lock(c, gx + 15, 866, 27 * (1 + 0.5 * math.sin(math.pi * P(t, fix + i * 0.35, fix + 0.5 + i * 0.35))), SOFT, g)
        txt(c, "a fixed amount", gx + 44, 876, "s", 30, SOFT, g)
        f = a * ap(t, go + 0.25)
        txt(c, amount, gx, 874, "b", 54, col, f)
        txt(c, per, gx + tw(amount, "b", 54) + 14, 874, "s", 30, SOFT, f)
        txt(c, note, gx, 916, "r", 27, SOFT, f)
    f = a * ap(t, T("In Japan", 0.4))
    txt(c, "Policies in force: The Life Insurance Association of Japan", 96, 985, "r", 22, MUTED, f)


def s_wait(c, t, a, t0):
    """one policy over time, for three narration lines: the waiting period, a diagnosis, and the cancer coming back"""
    A, B, C = (lambda w, d=0, n=n: at(n, w, d) for n in ("wait", "claim", "again"))
    b0, c0 = film.ST["claim"] - 0.35, film.ST["again"] - 0.35
    heads(c, t, a, t0, "How it works", ((t0, "The first ninety days"), (b0, "The first diagnosis"), (c0, "When it comes back")))
    q = a * ap(t, t0 + 0.2)
    void, gone = A("void", -0.1), A("as if")
    z = io(P(t, b0, b0 + 1.4))  # from twelve months to seven years
    X0, X1 = 270, 1824
    u = (X1 - X0) / (12 * 7**z)
    X = lambda m: X0 + m * u
    one, two, three = 16, 44, 70  # the months of the three diagnoses
    dim = lerp(1, 0.3, P(t, void, void + 0.3) * (1 - P(t, b0 - 0.1, b0 + 0.4)))
    ends, goes = B("it ends"), B("The cover goes")
    for s, y in (("Cover", lerp(480, 694, z)), ("Premiums", 772)):
        txt(c, s, 96, y, "s", 28, SOFT, q)
    txt(c, "Benefits", 96, 470, "s", 28, SOFT, a * ap(t, B("It pays the lump")))
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(X0 - 30, 200, X1 - X0 + 32, 800))
    # the cover: none for three months
    top, bot = lerp(232, 664, z), 706
    f = a * ap(t, A("not from", 0.3)) * dim
    hatch(c, X(0), top, X(3) - X(0) - 4, bot - top, MUTED, f)
    txt(c, "90 days", X(1.5), 322, "b", 64, WHITE, f * ap(t, A("ninety days", -0.1)) * (1 - P(z, 0, 0.2)), 0.5)
    txt(c, "no cover for cancer", X(1.5), 366, "r", 29, SOFT, f * ap(t, A("and cancer")) * (1 - P(z, 0, 0.2)), 0.5)
    f = a * ap(t, t0 + 0.3) * dim
    beat = math.sin(math.pi * P(t, goes, goes + 0.9))
    x = X(3 * io(P(t, A("not from"), A("not from", 1.1))))
    rect(c, x, top, X1 - x, bot - top, mix(TEAL, WHITE, 0.55 * beat), f * lerp(0.16, 0.92, z), 8)
    rect(c, x + 1, top + 1, X1 - x - 2, bot - top - 2, TEAL, f * (1 - z), 8, 2)
    f *= 1 - P(t, void - 0.1, void + 0.1)
    txt(c, "Covered", (x + X1) / 2, 322, "b", 64, TEAL, f, 0.5)
    txt(c, "from the 91st day", (x + X1) / 2, 366, "r", 29, SOFT, f * ap(t, A("ninety days", 0.2)), 0.5)
    txt(c, "covered", X(3) + 20, 694, "s", 27, INK, a * P(z, 0.85, 1))
    txt(c, "still covered", X(one) + 20, 694, "s", 27, INK, a * ap(t, goes))
    # the premiums, a month at a time
    due = A("the premiums are", -0.1)
    for i in range(84):
        if X(i) > X1:
            break
        e = out(P(t, due + i * 0.1, due + 0.4 + i * 0.1)) if i < 12 else 1
        g = a * dim * P(t, due + i * 0.1, due + 0.1 + i * 0.1) if i < 12 else a * P(z, 0.1, 0.6)
        h, k = lerp(60, 40, z), lerp(5, 1.7, z)
        paid = 1 - (P(t, gone, gone + 0.7) * (1 - P(t, b0, b0 + 0.5)) if i < 12 else 0)
        off = P(t, ends + (i - one) * 0.02, ends + 0.35 + (i - one) * 0.02) if i >= one else 0
        rect(c, X(i) + k, 732 + (60 - h) / 2 + h * (1 - e), u - 2 * k, h * e, AMBER, g * paid * (1 - off), lerp(10, 3, z))
        rect(c, X(i) + k + 1, 733 + (60 - h) / 2, u - 2 * k - 2, h - 2, AMBER if i < 12 and off == 0 else DIM, g * max(1 - paid, off) * 0.8, lerp(10, 3, z), 1.6)
        txt(c, "¥3,000", X(i + 0.5), 772, "b", 28, INK if paid > 0.5 else AMBER, g * (1 - P(z, 0, 0.2)), 0.5)
        txt(c, str(i + 1), X(i + 0.5), 852, "r", 25, MUTED, g * (1 - P(z, 0, 0.2)), 0.5)
    w = tw("no more premiums", "s", 29)
    f = a * ap(t, ends + 0.5)
    rect(c, X(one) + 14, 738, w + 28, 48, INK, f, 10)
    txt(c, "no more premiums", X(one) + 28, 772, "s", 29, AMBER, f)
    c.restore()
    line(c, X0, 816, X1, 816, MUTED, q, 2)
    txt(c, "month", X0 - 14, 852, "r", 25, MUTED, q * (1 - P(z, 0, 0.2)), 1)
    for i in range(1, 8):
        line(c, X(12 * i) if X(12 * i) < X1 + 1 else X1, 816, min(X(12 * i), X1), 826, MUTED, a * P(z, 0.8, 1), 2)
        txt(c, f"{i} year{'s' * (i > 1)}", min(X(12 * i), X1), 854, "r", 25, MUTED, a * P(z, 0.95, 1), 0.5 if i < 7 else 1)
    # a diagnosis in the waiting period
    f = a * ap(t, A("A diagnosis in")) * (1 - P(t, b0 - 0.1, b0 + 0.3))
    x = X(1.75)
    line(c, x, 470, x, 816, PINK, f, 4)
    circ(c, x, 470, 13, PINK, f)
    txt(c, "diagnosed", x, 440, "s", 32, PINK, f, 0.5)
    e = P(t, void, void + 0.22)
    f = a * P(e, 0, 0.5) * (1 - P(t, b0 - 0.1, b0 + 0.3))
    if f > 0.004:
        c.save()
        c.translate(1241, 480)
        c.rotate(-9)
        k = lerp(1.7, 1, out(e))
        c.scale(k, k)
        rect(c, -250, -104, 500, 208, INK, f * 0.8, 22)
        rect(c, -250, -104, 500, 208, RED, f, 22, 9)
        txt(c, "VOID", 0, 58, "b", 164, RED, f, 0.5)
        c.restore()
    f = a * ap(t, gone + 0.1) * (1 - P(t, b0 - 0.1, b0 + 0.3))
    txt(c, "The premiums are refunded,", 1241, 922, "s", 32, AMBER, f, 0.5)
    txt(c, "unless the cancer was already known when applying.", 1241, 964, "r", 28, SOFT, f, 0.5)
    # the diagnoses after it: a square is ¥10,000
    p = 18.5
    lump, again = B("It pays the lump", 0.1), C("the lump sum")
    for m, mark, pay, col in ((one, B("a first diagnosis"), lump, 1), (two, C("comes back", -0.1), again, 1), (three, C("no limit"), C("no limit", 0.2), 0)):
        x = X0 + m * p
        f = a * ap(t, mark)
        e = out(P(t, mark, mark + 0.5))
        line(c, x, 232, x, 232 + 584 * e, PINK, f * (1 if col else 0.6), 4, None if col else [4, 12])
        squares(c, x + 11, 436, 100, 10, p, BLUE, a * (1 if col else 0.75), P(t, pay, pay + 1.1), wave=True, sw=0 if col else 1.6)
    f = a * ap(t, B("a first diagnosis"))
    txt(c, "first diagnosis", X0 + one * p - 16, 262, "s", 31, PINK, f, 1)
    f = a * ap(t, C("comes back", -0.1))
    txt(c, "it comes back,", X0 + two * p - 16, 262, "s", 31, PINK, f, 1)
    txt(c, "or a new one", X0 + two * p - 16, 300, "s", 31, PINK, a * ap(t, C("or a new")), 1)
    for m, s in ((one, lump), (two, again)):
        f = a * ap(t, s + 0.4)
        x = X0 + (m + 10) * p + 38
        txt(c, "¥1,000,000", x, 366, "b", 46, BLUE, f)
        txt(c, "lump sum" if m == one else "once again", x, 406, "r", 29, SOFT, f)
    ops, hos, trt = B("operations", -0.05), B("hospital days", -0.05), B("treatment months", -0.05)
    for m, k in ((one, 1), (two, 0.6)):
        o, h, r = (ops, hos, trt) if m == one else (C("is paid again") + 0.5 + j * 0.3 for j in range(3))
        x = X0 + m * p + 11
        squares(c, x, 648, 20, 10, p, LIME, a * k, P(t, o, o + 0.6))
        squares(c, x + 2 * p + 6, 648, 14, 10, p, LIME, a * k, P(t, h, h + 0.6))
        for i in range(6):
            squares(c, x + (4 + i) * p + 12, 648, 10, 10, p, PURPLE, a * k, P(t, r + i * 0.15, r + 0.4 + i * 0.15))
    x = X0 + (one + 10) * p + 38
    for s, y, col, w_ in (("operation", 520, LIME, ops), ("14 hospital days", 564, LIME, hos), ("6 treatment months", 608, PURPLE, trt)):
        txt(c, s, x, y, "s", 29, col, a * ap(t, w_))
    # two years between lump sums
    for m, s in ((one, C("as long as")), (two, C("no limit"))):
        f = a * ap(t, s)
        x0, x1 = X0 + m * p, X0 + (m + 24) * p
        x1 = lerp(x0, x1, io(P(t, s, s + 0.9)))
        line(c, x0, 890, x1, 890, BLUE, f, 4)
        line(c, x0, 878, x0, 902, BLUE, f, 4)
        line(c, x1, 878, x1, 902, BLUE, f, 4)
        txt(c, "at least two years", X0 + (m + 12) * p, 938, "s", 31, BLUE, f * P(t, s + 0.4, s + 0.8), 0.5)
    f = a * ap(t, C("no limit"))
    x = X0 + three * p + 11
    txt(c, "No limit", x, 540, "b", 44, WHITE, f)
    txt(c, "on how often", x, 580, "r", 29, SOFT, f)
    f = a * P(z, 0.9, 1)
    rect(c, 96, 965, 20, 20, SOFT, f, 4)
    txt(c, "= ¥10,000. The dates and the care are an illustration.", 126, 983, "r", 23, MUTED, f)


_r = np.random.default_rng(8)
JIT = _r.uniform(-1, 1, (3, 15, 3))


def tissue(c, x, y, t, a, sick, deep):
    """cells on a membrane, with the tissue under it: sick from 0 to 1 turns some into cancer, deep lets them through"""
    w, m = 772, y + 156
    rect(c, x, m, w, 112, mix(PANEL, TEAL, 0.13), a, 10)
    for i in range(26):  # fibres of the tissue
        u, v = x + 14 + (i * 61) % (w - 90), m + 24 + (i * 37) % 76
        line(c, u, v, u + 34 + i % 4 * 9, v + 4 * math.sin(i), mix(PANEL, SOFT, 0.3), a * 0.8, 2)
    for r in range(3):
        for k in range(15):
            ill = 5 <= k <= 9
            e = out(clamp(sick * 2.2 - abs(k - 7) * 0.2 - (2 - r) * 0.1)) if ill else 0
            g = JIT[r, k]
            s = 1 + 0.1 * e * g[2] + 0.02 * e * math.sin(t * 3 + k * 2 + r)
            u, v = x + 26 + k * 51.4 + 3 * e * g[0], y + 24 + r * 49 + 3 * e * g[1]
            rect(c, u - 23 * s, v - 22 * s, 46 * s, 44 * s, mix(mix(PANEL, SOFT, 0.26), PINK, e), a, 15)
            circ(c, u + 3 * g[0], v + 3 * g[1], lerp(7, 11, e), mix(DIM, (110, 30, 75), e), a)
    gap = 84 * clamp(deep * 3)
    u = x + 26 + 7 * 51.4
    line(c, x + 4, m - 2, u - gap, m - 2, SOFT, a, 6)
    line(c, u + gap, m - 2, x + w - 4, m - 2, SOFT, a, 6)
    for i, (k, r) in enumerate(((7, 0), (6.1, 0.15), (7.9, 0.1), (6.6, 1), (7.6, 1.05), (5.5, 1.1), (8.7, 0.95), (9.6, 1.25), (4.4, 0.95))):
        e = io(clamp(deep * 2.6 - 0.5 - i * 0.17))
        if e > 0:
            u, v = x + 26 + lerp(7, k, e) * 51.4, lerp(m - 30, m + 28 + r * 45, e)
            rect(c, u - 22, v - 20, 44, 40, PINK, a * clamp(e * 4), 15)
            circ(c, u, v, 11, (110, 30, 75), a * clamp(e * 4))


def s_insitu(c, t, a, t0):
    T = lambda w, d=0: at("insitu", w, d)
    head(c, t, a, t0, "How it works", "The exception")
    ill, not_, half, once, on = T("Carcinoma in situ"), T("has not"), T("It pays half", 0.1), T("and only once"), T("And the premiums")
    for i, (x, name, sub, col) in enumerate(((96, "Carcinoma in situ", "still above the membrane", WHITE), (972, "Invasive cancer", "in the tissue around it", SOFT))):
        q = a * ap(t, t0 + 0.2 + i * 0.12)
        card(c, x, 222, 852, 752, LINE if i else mix(LINE, PINK, P(t, ill, ill + 0.5)), q, 20)
        txt(c, name, x + 40, 282, "b", 42, col, q)
        txt(c, sub, x + 812, 282, "r", 28, PINK, a * ap(t, not_ + 0.2), 1)
        tissue(c, x + 40, 314, t, q, P(t, ill, ill + 1.1), P(t, not_, not_ + 1.9) if i else 0)
        txt(c, "tissue", x + 56, 564, "r", 23, SOFT, q)
        txt(c, "membrane", x + 800, 498, "r", 23, SOFT, q * ap(t, not_), 1)
        y = 800
        for k in range(100):  # the places of a whole lump sum
            rect(c, x + 40 + k // 10 * 17, y - k % 10 * 17 - 14.6, 14.6, 14.6, DIM, q * 0.4, 2.5)
        if i == 0:
            for k in range(10):
                squares(c, x + 40 + k * 17, y, 5, 10, 17, BLUE, a, P(t, half + k * 0.05, half + 0.4 + k * 0.05))
        else:
            squares(c, x + 40, y, 100, 10, 17, BLUE, a, P(t, half, half + 0.9), wave=True)
        f = a * ap(t, half)
        txt(c, ("¥500,000", "¥1,000,000")[i], x + 244, 690, "b", 54, BLUE, f)
        txt(c, ("half the lump sum", "the lump sum")[i], x + 244, 730, "r", 29, SOFT, f)
        f = a * ap(t, once)
        txt(c, ("once", "again, after two years")[i], x + 244, 792, "s", 34, WHITE if i == 0 else SOFT, f)
        f = a * ap(t, on)
        y = 846
        for k in range(21):
            u = x + 40 + k * 36.6 + (8 if k > 4 else 0)
            rect(c, u + 1, y + 1, 29, 38, DIM, q * 0.7, 5, 2)
            if i == 0 or k < 5:
                rect(c, u, y, 31, 40, AMBER, a * ap(t, on + 0.15 + k * 0.035, 0.3), 5)
        u = x + 40 + 5 * 36.6 + 1
        line(c, u, y - 10, u, y + 50, PINK, f, 4)
        txt(c, ("the premiums go on", "no more premiums")[i], x + 244, 932, "s", 30, AMBER, a * ap(t, on + 0.4))


def s_risk(c, t, a, t0):
    T = lambda w, d=0: at("risk", w, d)
    head(c, t, a, t0, "How it works", "How likely is a claim?")
    q = a * ap(t, t0 + 0.2)
    card(c, 96, 222, 520, 420, LINE, q, 20)
    txt(c, "Cancer at some point in life", 130, 276, "s", 32, WHITE, q)
    for i, (n, v, k, w_) in enumerate((("Men", "61%", 6, "about six"), ("Women", "50%", 5, "and half"))):
        s = T(w_)
        y = 346 + i * 146
        txt(c, n, 130, y, "s", 30, SOFT, q)
        txt(c, v, 582, y + 8, "b", 58, PINK, a * ap(t, s + 0.3), 1)
        for j in range(10):
            e = P(t, s + j * 0.07, s + 0.25 + j * 0.07) if j < k else 0
            person(c, 150 + j * 45.6, y + 58, 34, mix(DIM, PINK, e), q)
    txt(c, "lifetime risk, 2023", 130, 618, "r", 24, MUTED, q)
    card(c, 96, 664, 520, 288, LINE, q, 20)
    s = T("And almost two")
    txt(c, "Five-year relative survival", 130, 718, "s", 32, WHITE, q)
    for i, (n, v) in enumerate((("Men", D["survival"]["M"]), ("Women", D["survival"]["F"]))):
        y = 768 + i * 78
        e = io(P(t, s + i * 0.15, s + 1.0 + i * 0.15))
        txt(c, n, 130, y, "s", 30, SOFT, q)
        txt(c, f"{v:.0%}", 582, y + 2, "b", 46, GREEN, a * ap(t, s + 0.4 + i * 0.15), 1)
        rect(c, 130, y + 18, 452, 22, INK, q, 11)
        rect(c, 130, y + 18, 452 * v * e, 22, GREEN, a, 11)
    txt(c, "cancers diagnosed in 2018", 130, 930, "r", 24, MUTED, q)
    # new cases by age, and two ages by sex
    bands = list(D["bands"].items())
    X = lambda i: 650 + i * 65.4
    K = lerp(620, 330, io(P(t, T("In their late", -0.7), T("In their late", 0.2)))) / 2500
    wrap(c, ("New cancers in a year,", "per 100,000 people"), 966, 502, "s", 29, WHITE, q)
    txt(c, "by age, 2023", 966, 578, "r", 24, MUTED, q)
    line(c, 644, 906, 1824, 906, MUTED, q, 2)
    for i, (b, v) in enumerate(bands):
        hot = {"35": T("In their late"), "70": T("In their early")}.get(b)
        e = out(P(t, t0 + 0.4 + i * 0.05, t0 + 1.1 + i * 0.05))
        col = mix(mix(PANEL, PINK, 0.42), PINK, P(t, hot, hot + 0.4) if hot else 0)
        rect(c, X(i), 904 - v * K * e, 52, v * K * e, col, a, 5)
        txt(c, b + ("+" if b == "100" else ""), X(i) + 26, 938, "r", 23, MUTED, q, 0.5)
    for i, (x, b, title, m, f_, w_) in enumerate(
        (
            (640, 4, "Ages 35 to 39", 72.92, 193.89, "In their late"),
            (1244, 11, "Ages 70 to 74", 2684.60, 1291.07, "In their early"),
        )
    ):
        s = T(w_)
        f = a * ap(t, s)
        card(c, x, 222, 580, 232, PINK, f, 20)
        u = X(b) + 26
        line(c, u, 456, u, 900 - bands[b][1] * K, PINK, f, 3, [4, 10])
        txt(c, title, x + 34, 272, "s", 31, WHITE, f)
        for j, (n, v) in enumerate((("Men", m), ("Women", f_))):
            y = 334 + j * 72
            go = s + 0.5 + (0.25 * j)
            e = io(P(t, go, go + 0.9))
            txt(c, n, x + 34, y, "s", 29, SOFT, f)
            rect(c, x + 166, y - 29, 254 * v / max(m, f_) * e, 38, PINK, a, 7)
            txt(c, f"{v:,.0f}", x + 548, y + 4, "b", 42, PINK, a * ap(t, go + 0.3), 1)
    txt(
        c,
        "Source: Cancer Statistics. Cancer Information Service, National Cancer Center, Japan (National Cancer Registry, Ministry of Health, Labour and Welfare).",
        96,
        985,
        "r",
        22,
        MUTED,
        q,
    )


CSVS = [
    ("model_point_table", "the policies, and what they pay"),
    ("incidence_table", "new cancers, by age"),
    ("sex_factor_table", "men against women, at two ages"),
    ("survival_table", "five-year survival"),
    ("hosp_stay_table", "days in the hospital"),
    ("mort_table", "the chance of dying, by age"),
    ("lapse_table", "lapse rates, by policy year"),
]
assert sorted(n + ".csv" for n, _ in CSVS) == D["files"]
MP = {r[0]: r for r in D["mp"]}


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Cancer_JP_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 540, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.07) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.1, da + 0.55 + i * 0.1))
        y = 224 + i * 107
        card(c, 96, y, 440, 92, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 40, "m", 25, WHITE, f)
        txt(c, l, 120, y + 73, "r", 23, MUTED, f)
        pipe(
            c,
            [(538, y + 46), (604, y + 46), (680, 591)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 680, 491, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 815, 575, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 815, 629, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(950, 591), (1050, 591)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1050, 491, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1195, 575, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1195, 629, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l) in enumerate(
        (
            (1, "the policy of this video"),
            (2, "carcinoma in situ pays in full"),
            (3, "renews every ten years"),
            (7, "no premium waiver"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.22)
        y = 224 + i * 188
        pipe(c, [(1340, 591), (1388, 591), (1388, y + 85), (1436, y + 85)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1436, y, 388, 170, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1462, y + 44, "M", 27, WHITE, f)
        txt(c, f"{'Male' if MP[k][4] == 'M' else 'Female'} {MP[k][3]}, {yen(MP[k][16])} a month", 1462, y + 80, "s", 25, TEAL, f)
        txt(c, l, 1462, y + 112, "r", 23, SOFT, f)
        n = P(t, mo, mo + 2.2) * 24
        for j in range(24):
            rect(c, 1462 + j * 14, y + 130, 9.8, 20, mix(LINE, TEAL, clamp(n - j)), f, 3)


AGE60 = 240  # the month the video steps through: twenty years in, at age 60
IF = [x + y + z for x, y, z in zip(D["healthy"], D["locked"], D["open"])]
SICK = [y + z for y, z in zip(D["locked"], D["open"])]


def s_states(c, t, a, t0):
    T = lambda w, d=0: at("states", w, d)
    head(c, t, a, t0, "The model", "Three states")
    q = a * ap(t, t0 + 0.2)
    txt(c, "Dots: of a thousand policies sold, those still in force at age 60", 1824, 160, "r", 25, MUTED, q, 1)
    never, lock, open_, pay, draw, back, over = (
        T("Never diagnosed", -0.1),
        T("Diagnosed, with", -0.1),
        T("Or diagnosed", -0.1),
        T("The first group", 0.3),
        T("The other two", 0.3),
        T("And when cancer"),
        T("the two years start", -0.1),
    )
    w, h, y = 440, 440, 226
    for i, (x, cue, l1, l2, cell, col, v) in enumerate(
        (
            (96, never, "Never diagnosed", "in situ does not count", "pols_healthy(t)", TEAL, D["healthy"]),
            (740, lock, "Diagnosed", "lump sum in the last two years", "pols_locked(t)", PINK, D["locked"]),
            (1384, open_, "Diagnosed", "open to the next lump sum", "pols_open(t)", PINK, D["open"]),
        )
    ):
        g = max(P(t, cue, cue + 0.4), 0.8 * math.sin(math.pi * P(t, T("one of three", i * 0.3), T("one of three", 0.7 + i * 0.3))))
        f = q * lerp(0.45, 1, g)
        beat = math.sin(math.pi * P(t, over, over + 1.0)) if i == 1 else 0
        card(c, x, y, w, h, mix(LINE, col, g), f, 20, mix(PANEL, PINK, 0.25 * beat))
        txt(c, l1, x + 34, y + 56, "b", 38, WHITE, f)
        txt(c, l2, x + 34, y + 94, "r", 26, SOFT, f)
        txt(c, cell, x + 34, y + 136, "m", 26, col, f)
        n = round(1000 * v[AGE60])
        for j in range(n):
            e = out(P(t, cue + 0.2 + j * 0.7 / n, cue + 0.5 + j * 0.7 / n))
            circ(c, x + 41 + j % 24 * 15.6, y + 172 + j // 24 * 15.6, 5.6 * e, col, a)
        txt(c, f"{n}", x + w - 34, y + h - 26, "b", 46, col, a * ap(t, cue + 0.6), 1)
    # the two years, a month at a time, starting over when the cancer comes back
    f = a * ap(t, lock + 0.5)
    k = P(t, lock + 0.6, back + 0.3) * 24 if t < over else P(t, over + 0.3, over + 3.2) * 24
    for j in range(24):
        rect(c, 774 + j * 15.6, y + 286, 11.4, 26, mix(LINE, BLUE, clamp(k - j)), f, 3)
    txt(c, "two years", 774, y + 346, "r", 25, SOFT, f)
    # from one state to another
    for s, x0, x1, yy, l1, l2, col in (
        (lock, 546, 730, 340, "first diagnosis", "¥1,000,000", PINK),
        (open_, 1190, 1374, 340, "after two years", "", SOFT),
        (back, 1374, 1190, 520, "comes back", "¥1,000,000", PINK),
    ):
        f = a * ap(t, s)
        arrow(c, x0, yy, x1, yy, col, f, 5, io(P(t, s, s + 0.6)))
        txt(c, l1, (x0 + x1) / 2, yy - 24, "s", 25, col, f, 0.5)
        txt(c, l2, (x0 + x1) / 2, yy + 46, "b", 31, BLUE, a * ap(t, s + 0.4), 0.5)
    # the money
    card(c, 96, 858, 1728, 84, LINE, q, 16, INK)
    txt(c, "The insurer", 960, 912, "b", 36, WHITE, q, 0.5)
    f = a * ap(t, pay)
    pipe(c, [(316, 670), (316, 856)], t, AMBER, f, 4, 0.6, 9)
    txt(c, "premiums", 346, 776, "s", 34, AMBER, f)
    for x in (960, 1604):
        f = a * ap(t, draw)
        pipe(c, [(x - 12, 856), (x - 12, 670)], t, PURPLE, f, 4, 0.5, 8)
        pipe(c, [(x + 12, 856), (x + 12, 670)], t + 0.3, LIME, f, 4, 0.5, 8)
        txt(c, "benefits", x + 44, 776, "s", 34, WHITE, f)
    txt(c, "Deaths come out of every state, lapses only out of the first: after a diagnosis, there is no premium left to miss.", 96, 985, "r", 24, MUTED, a * ap(t, pay + 0.5))


CL = {k: v[AGE60] for k, v in D["claims"].items()}
REST = sum(v for k, v in CL.items() if k != "DIAG")
COSTS = D["exp"][AGE60] + D["cexp"][AGE60] + D["comm"][AGE60]
DRAW = round(D["draw"])  # the other benefits, for each policy already diagnosed
STEP = [
    ("pols_if(240)", "still in force, of one policy sold", IF[AGE60], TEAL, "A third of", 7),
    ("premiums(240)", f"{D['healthy'][AGE60]:.7f} never diagnosed × ¥3,000", D["prem"][AGE60], AMBER, "and the ones", 2),
    ("claims(240, 'DIAG')", f"{D['first'][AGE60]:.7f} first + {D['rep'][AGE60]:.7f} again, × ¥1,000,000", -CL["DIAG"], BLUE, "Then come", 2),
    ("claims(240), all other kinds", f"{SICK[AGE60]:.7f} diagnosed × {yen(DRAW)}, + {REST - DRAW * SICK[AGE60]:.2f} for in situ", -REST, PURPLE, "Everyone already", 2),
    ("expenses, claim_expenses, commissions", "looking after the policies, paying the claims, 3% to the agent", -COSTS, MUTED, "Expenses and", 2),
    ("pols_death(240), pols_lapse(240)", f"{D['dead'][AGE60]:.7f} die, {D['lapsed'][AGE60]:.7f} lapse", -D["dead"][AGE60] - D["lapsed"][AGE60], MUTED, "Last", 7),
    ("pols_if(241)", "still in force, into the next month", IF[AGE60 + 1], TEAL, "and the rest", 7),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 240", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take one")), 1)
    txt(c, "twenty years in, at age 60", 1824, 136, "r", 27, MUTED, a * ap(t, T("twenty years")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _, dp) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        run = math.sin(math.pi * P(t, T("runs in", i * 0.17), T("runs in", 0.5 + i * 0.17)))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, max(h, run))
        y = 226 + i * 104
        card(c, 96, y, 1020, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        txt(c, f"{'−' if v < 0 else ''}{abs(v):,.{dp}f}", 1090, y + 60, "b", 42, SOFT if col == MUTED else col, f * h, 1)
    # the money of the month as a waterfall, one bar for each of steps 2 to 5, then what is left
    X, w, z, k = lambda j: 1236 + j * 122, 100, 744, 0.46
    q = a * ap(t, t0 + 0.4)
    txt(c, "Cash flow of the month, in yen", 1236, 252, "s", 28, SOFT, q)
    line(c, 1226, z, 1834, z, MUTED, q, 2)
    lv = 0.0
    for j in range(4):
        _, _, v, col, _, _ = STEP[j + 1]
        s = on[j + 1]
        e = io(P(t, s, s + 0.9))
        y1, y2 = z - lv * k, z - (lv + v * e) * k
        f = a * P(t, s, s + 0.1)
        rect(c, X(j), min(y1, y2), w, max(2, abs(y2 - y1)), col, f, 6)
        if j == 2:
            v_ = (y2 - y1) * (1 - CL["TREAT"] / REST)
            rect(c, X(j), y2 - v_, w, v_, LIME, f, 6)
        if j:
            line(c, X(j - 1) + w, y1, X(j), y1, SOFT, f * 0.7, 2)
        circ(c, X(j) + w / 2, z + 34, 19, col, f)
        txt(c, str(j + 2), X(j) + w / 2, z + 43, "s", 24, INK, f, 0.5)
        lv += v
    s = on[4] + 1.0
    e = io(P(t, s, s + 0.8))
    f = a * P(t, s, s + 0.1)
    net = D["net"][AGE60]
    rect(c, X(4), z - net * k * e, w, net * k * e, WHITE, f * 0.12, 5)
    rect(c, X(4) + 1.5, z - net * k * e + 1.5, w - 3, max(0, net * k * e - 3), WHITE, f, 5, 3)
    txt(c, "Net", X(4) + w / 2, z + 43, "s", 27, WHITE, f, 0.5)
    txt(c, f"{net:,.2f}", X(4) + w, z - net * k - 18, "b", 36, WHITE, f * P(e, 0.8, 1), 1)
    f = a * ap(t, on[0])
    txt(c, "In force", 1236, 872, "s", 28, TEAL, f)
    e = io(P(t, on[6], on[6] + 1.0))
    v = lerp(IF[AGE60], IF[AGE60 + 1], e)
    bar = P(t, on[0], on[0] + 0.9)
    rect(c, 1236, 892, 588, 26, INK, f, 13)
    rect(c, 1236, 892, 588 * lerp(1, v, io(bar)), 26, TEAL, f, 13)
    txt(c, f"{lerp(1, v, io(bar)):.1%}", 1824, 872, "b", 34, TEAL, f, 1)
    txt(c, "Expected amounts for one policy sold.", 96, 985, "r", 23, MUTED, a * ap(t, on[1]))


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1 = T("And so it goes", 0.1), T("where the mortality", 0.6)
    s = AGE60 + (N - 8 - AGE60) * io(P(t, s0, s1)) ** 1.5
    last = min(N - 1, int(s) + 7) if t > s0 else AGE60
    cols = [
        ("t", 178, WHITE),
        ("age", 262, SOFT),
        ("in force", 444, TEAL),
        ("diagnosed", 636, PINK),
        ("die or lapse", 830, SOFT),
        ("next month", 1020, TEAL),
        ("net", 1204, WHITE),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(AGE60, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == AGE60 else ap(t, T("The next month") + 0.1 + min(i - AGE60 - 1, 6) * 0.2))
        nxt = IF[i + 1] if i + 1 < N else 0.0
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        row = (
            f"{i:,}",
            str(D["age"] + i // 12),
            *(f"{v:.7f}" if v else "0" for v in (IF[i], SICK[i], D["dead"][i] + D["lapsed"][i], nxt)),
            f"{'−' if D['net'][i] < 0 else ''}{abs(D['net'][i]):,.2f}",
        )
        for (n, x, col), v in zip(cols, row):
            txt(c, v, x, y + 4, "M" if n == "next month" else "m", 25, col, vis, 1)
    for i in range(3):  # what is left at the end of a month is in force at the start of the next
        e = P(t, T("The next month", 0.1 + i * 0.3), T("The next month", 0.6 + i * 0.3))
        y = Y + (AGE60 + i - s) * RH + 52
        if y > 200:
            poly(
                c,
                [(1028, y - 4), (1034, y - 4), (1034, y + 24), (458, y + 24), (458, y + RH - 4), (452, y + RH - 4)],
                TEAL,
                a * 0.9,
                3,
                e,
            )
    c.restore()
    X = lambda i: 1390 + i / (N - 1) * 434
    F_ = lambda v: 850 - v * 400
    txt(c, f"{last + 1:,}", 1824, 330, "b", 104, WHITE, q, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, q, 1)
    line(c, 1390, 850, 1824, 850, MUTED, q, 2)
    for v in (0.5, 1):
        line(c, 1390, F_(v), 1824, F_(v), LINE, q, 1.5)
        txt(c, f"{v:.0%}", 1376, F_(v) + 8, "r", 22, MUTED, q, 1)
    for g in (40, 60, 80, 100, 116):
        txt(c, str(g), X((g - 40) * 12), 884, "r", 23, MUTED, q, 0.5)
    txt(c, "age", 1390, 918, "r", 23, MUTED, q)
    idx = sorted(set(range(0, last, 6)) | {last})
    up, mid = [(X(i), F_(IF[i])) for i in idx], [(X(i), F_(SICK[i])) for i in idx]
    area(c, up, mid, TEAL, q * 0.25)
    area(c, mid, [(x, 850) for x, _ in mid], PINK, q * 0.6)
    poly(c, mid, PINK, q, 3)
    poly(c, up, TEAL, q, 5)
    circ(c, *up[-1], 9, TEAL, q)
    txt(c, "In force", X(150), F_(0.58), "s", 28, TEAL, q)
    txt(c, "of them, diagnosed", 1824, F_(0.25), "s", 26, PINK, q * ap(t, s0), 1)


# a thousand policies: each leaves when the model's running total of lapses, deaths and first diagnoses reaches one more
def _fates():
    fate = []
    for kind, flow in (("lapse", D["lapsed"]), ("never", D["dead_healthy"]), ("sick", D["first"])):
        cum, k = 0.0, 0
        for m, v in enumerate(flow):
            cum += 1000 * v
            while k < round(cum):
                fate.append((kind, m))
                k += 1
    order = np.random.default_rng(5).permutation(len(fate))
    return [fate[i] for i in order]


FATE = _fates()
COUNT = {k: sum(1 for f, _ in FATE if f == k) for k in ("lapse", "never", "sick")}
assert COUNT == dict(lapse=748, never=127, sick=125)
BY60 = {k: sum(1 for f, m in FATE if f == k and m < AGE60) for k in COUNT}
_seat = dict(lapse=0, never=0, sick=0)
SEAT = []  # where each policy goes when they are sorted: lapses on the left, the two halves of the rest on the right
for _k, _ in FATE:
    _j = _seat[_k]
    _seat[_k] += 1
    _w = _j // 20 if _k == "lapse" else 39.4 + _j % 13
    SEAT.append((_w * 21, (_j % 20 if _k == "lapse" else _j // 13 + (10.4 if _k == "sick" else 0)) * 21))
year = lambda v: [sum(v[12 * y : 12 * y + 12]) for y in range(N // 12)]
LAPSES, FIRSTS = [1000 * v for v in year(D["lapsed"])], [1000 * v for v in year(D["first"])]


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    gone, by60, low, rest, half, other = (
        T("About three"),
        T("before sixty", 0.4),
        T("when the risk", 0.2),
        T("The rest are"),
        T("Half of those"),
        T("The other half"),
    )
    mi = month_at(t, [(gone - 0.1, 0), (by60, AGE60), (low, AGE60), (rest, N)])
    mv = io(P(t, rest - 0.1, rest + 1.2))
    dn = P(t, half, half + 0.5)
    dy = P(t, other, other + 0.6)
    for i, (kind, m) in enumerate(FATE):
        x0, y0 = i % 52 * 21.06, i // 52 * 21
        e = ap(t, t0 + 0.15 + (i % 52 + i // 52) * 0.012, 0.35)
        x, y = 107 + lerp(x0, SEAT[i][0], mv), 244 + lerp(y0, SEAT[i][1], mv)
        if kind == "lapse":
            u = clamp((mi - m) / 5)
            circ(c, x, y, 7.3, mix(TEAL, MUTED, P(u, 0, 0.5)), a * e * lerp(1, 0.4, P(u, 0.3, 1)))
        else:
            hot = math.sin(math.pi * (dn if kind == "never" else dy))
            circ(c, x, y, 7.3 + 1.6 * hot, mix(TEAL, PINK, dy if kind == "sick" else 0), a * e)
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(min(116, 40 + int(mi) // 12)), 1824, 146, "b", 72, WHITE, q, 1)
    seen = sum(1 for k, m in FATE if k == "lapse" and m < mi)
    for j, (n, l, v, col, tt) in enumerate(
        (
            ("Lapse", f"{BY60['lapse']} of them before age 60", seen, MUTED, gone),
            ("Kept, never diagnosed", "paid premiums for life", COUNT["never"], TEAL, half),
            ("Kept, and diagnosed", "one in eight of those sold", COUNT["sick"], PINK, other),
        )
    ):
        f = a * ap(t, tt)
        y = 232 + j * 150
        card(c, 1254, y, 570, 132, col, f, 18)
        txt(c, n, 1288, y + 58, "s", 34, WHITE, f)
        txt(c, l, 1288, y + 98, "r", 25, SOFT, f * (ap(t, by60 - 0.4) if j == 0 else 1))
        txt(c, f"{v}", 1794, y + 88, "b", 66, SOFT if col == MUTED else col, f, 1)
    # when they lapse, and when they are diagnosed: each row on a scale of its own
    X = lambda y: 380 + y * 18.85
    f = a * ap(t, low - 0.2) * 0.5
    rect(c, X(0) - 3, 704, X(20) - X(0), 236, TEAL, f * 0.22, 8)
    for yb, n, l, rows, top, col, lab, early in (
        (806, "Lapses", "in each year of age", LAPSES, 90, MUTED, lambda v: f"{v:.0f}", BY60["lapse"]),
        (936, "First diagnoses", "in each year of age", FIRSTS, 4.7, PINK, lambda v: f"{v:.1f}", BY60["sick"]),
    ):
        txt(c, f"{early} before 60", X(20) - 12, yb - 68, "s", 26, SOFT if col == MUTED else col, f * 2, 1)
        txt(c, n, 96, yb - 40, "s", 29, WHITE, q)
        txt(c, l, 96, yb - 8, "r", 24, MUTED, q)
        line(c, X(0) - 6, yb + 1, 1824, yb + 1, MUTED, q, 2)
        for y, v in enumerate(rows):
            e = clamp((mi / 12 - y))
            h = v / top * 92 * e
            if h > 0.3:
                rect(c, X(y), yb - h, 14.5, h, col, a, 3)
        k = rows.index(max(rows))
        txt(c, lab(rows[k]), X(k) + (22 if k == 0 else 7), yb - (73 if k == 0 else 100), "s", 25, SOFT if col == MUTED else col, a * P(mi / 12, k, k + 2), 0 if k == 0 else 0.5)
    for g in range(40, 117, 10):
        txt(c, str(g), X(g - 40) + 7, 966, "r", 23, MUTED, q, 0.5)


# what a diagnosis costs, in squares of ¥10,000
KIND = (("Lump sums", BLUE), ("Treatment months", PURPLE), ("Other care", LIME))


def _cost(d):
    v = d["cost"]
    v = [v["DIAG"] / 1e4, v["TREAT"] / 1e4, sum(v[k] for k in CARE if k != "TREAT") / 1e4]
    n = [int(x) for x in v]
    for i in sorted(range(3), key=lambda i: n[i] - v[i])[: round(sum(v)) - sum(n)]:  # the largest remainders round up
        n[i] += 1
    return v, n


(V0, N0), (V1, N1) = _cost(D["base"]), _cost(D["longer"])
assert (N0, N1) == ([132, 92, 56], [139, 107, 65])


def blocks(c, x, y, p, n, a, q, pop=1.0):
    """the squares of a diagnosis, kind after kind in columns of ten; q is the progress of each kind"""
    i = 0
    for (_, col), k, u in zip(KIND, n, q):
        for j in range(k):
            e = out(clamp((u * 1.35 - j / k) / 0.35))
            z = p * 0.86 * e
            m, v = x + i // 10 * p + p * 0.43, y + i % 10 * p + p * 0.43
            rect(c, m - z / 2, v - z / 2, z, z, col, a, p * 0.14)
            i += 1


def s_cost(c, t, a, t0):
    T = lambda w, d=0: at("cost", w, d)
    head(c, t, a, t0, "The results", "The cost of a diagnosis")
    q = a * ap(t, t0 + 0.2)
    avg, cues = T("two point eight"), (T("almost half"), T("a third in"), T("and the rest"))
    lon, rose, more = T("And the longer", -0.3), T("If five-year"), T("three point one")
    mv = io(P(t, lon, lon + 1.0))
    p = lerp(41, 27, mv)
    x, y = 96, lerp(262, 246, mv)
    for i in range(280):  # the places of the squares
        rect(c, x + i // 10 * p, y + i % 10 * p, p * 0.86, p * 0.86, DIM, q * 0.3, p * 0.14)
    blocks(c, x, y, p, N0, a, [P(t, s, s + 0.9) for s in cues])
    f = a * ap(t, avg) * (1 - P(mv, 0, 0.3))
    txt(c, "¥2.8 million", 1824, 352, "b", 92, WHITE, f, 1)
    txt(c, "for each first diagnosis,", 1824, 404, "r", 30, SOFT, f, 1)
    txt(c, "over the rest of the patient’s life", 1824, 444, "r", 30, SOFT, f, 1)
    txt(c, "expected and undiscounted", 1824, 492, "r", 25, MUTED, f, 1)
    i = 0
    for (n, col), k, v, s, l in zip(
        KIND,
        N0,
        V0,
        cues,
        (("the first one, and repeats",), ("chemotherapy and", "radiotherapy"), ("hospital days, operations,", "outpatient days, advanced care")),
    ):
        f = a * ap(t, s + 0.2) * (1 - P(mv, 0, 0.1))
        x0, x1 = x + i / 10 * p, x + (i + k) / 10 * p - 8
        line(c, x0, 694, x1, 694, col, f, 4)
        txt(c, f"{v / sum(V0):.0%}", x0, 764, "b", 62, col, f)
        txt(c, n, x0, 812, "s", 32, WHITE, f)
        wrap(c, l, x0, 852, "r", 26, SOFT, f)
        i += k
    # the same, where patients live longer
    f = a * P(mv, 0.6, 1)
    g = a * ap(t, rose)
    k = 109  # pixels for a year
    yy, kk = lerp(908, 536, mv), lerp(149.5, k, mv)
    years = D["base"]["years"] * kk * io(P(t, t0 + 0.6, t0 + 2.4))
    rect(c, 96, yy, years, 18, GREEN, q, 9)
    txt(c, f"{D['base']['years']:.1f} years lived after a diagnosis, on average", 96, yy + 52, "s", 28, GREEN, a * ap(t, t0 + 1.2))
    for j, (y, s, d, n, v, amount, ff) in enumerate(
        ((246, D["base"]["survive"], D["base"], N0, V0, "¥2.8 million", f), (634, D["longer"]["survive"], D["longer"], N1, V1, "¥3.1 million", g))
    ):
        if j:
            blocks(c, 96, y, 27, n, a, [P(t, rose + 0.5 + i * 0.5, rose + 1.5 + i * 0.5) for i in range(3)])
            e = io(P(t, rose + 1.0, rose + 2.6))
            rect(c, 96, y + 290, d["years"] * k * e, 18, GREEN, ff, 9)
            txt(c, f"{d['years']:.1f} years", 96, y + 342, "s", 28, GREEN, ff * P(e, 0.3, 0.7))
        txt(c, "Five-year survival", 1110, y + 40, "s", 34, SOFT, ff)
        txt(c, f"{s:.0%}", 1824, y + 46, "b", 62, GREEN, ff, 1)
        h = ff * (1 if j == 0 else ap(t, more))
        txt(c, "Cost of a diagnosis", 1110, y + 128, "s", 34, SOFT, ff)
        txt(c, amount, 1824, y + 134, "b", 62, WHITE, h, 1)
        for i, (nm, col) in enumerate(KIND):
            u = y + 186 + i * 42
            rect(c, 1112, u - 19, 21, 21, col, h, 4)
            txt(c, nm.lower() if i else "lump sums", 1146, u, "r", 28, SOFT, h)
            txt(c, yen(round(v[i] * 1e4, -4)), 1824, u, "s", 28, col, h, 1)
    line(c, 1110, 596, 1824, 596, LINE, f, 2)


YR = {k: year(D[k]) for k in ("prem", "net")}
YR["lump"] = year([a + b for a, b in zip(D["claims"]["DIAG"], D["claims"]["INSITU"])])
YR["treat"] = year(D["claims"]["TREAT"])
YR["care"] = year([sum(D["claims"][k][i] for k in CARE if k != "TREAT") for i in range(N)])
YR["cost"] = year([a + b + e for a, b, e in zip(D["exp"], D["cexp"], D["comm"])])
BEN = [a + b + e for a, b, e in zip(YR["lump"], YR["treat"], YR["care"])]


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z, K = 204, 27, 684, 0.0124
    X = lambda i: X0 + i * BW
    ten, pr, be, fade, y24, out_, miss = (
        T("In the first ten"),
        T("almost half"),
        T("but only seven"),
        T("Then the premiums"),
        T("From year"),
        T("more goes out"),
        T("A ten-year"),
    )
    for v in (30000, 20000, 10000, -10000, -20000):
        line(c, X0, Z - v * K, X(60), Z - v * K, LINE, q, 1.2)
        txt(c, yen(v), X0 - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    txt(c, "¥0", X0 - 14, Z + 8, "r", 23, MUTED, q, 1)
    dim = lerp(1, 0.22, P(t, miss, miss + 0.6))
    show = lambda i: t0 + 0.5 + i * 0.14 if i < 10 else fade - 0.2 + (i - 10) * 0.045
    for i in range(60):
        e = out(P(t, show(i), show(i) + 0.6))
        x, w = X(i) + 3, BW - 6
        f = a * (1 if i < 10 else dim)
        rect(c, x, Z - YR["prem"][i] * K * e, w, YR["prem"][i] * K * e, AMBER, f, 3)
        y = Z + 1
        for k, col in (("lump", BLUE), ("treat", PURPLE), ("care", LIME), ("cost", MUTED)):
            h = YR[k][i] * K * e
            h = min(h, 938 - y)
            rect(c, x, y, w, h - 0.7, col, f, 2)
            y += h
    # the first year's outgo runs off the picture
    f = a * ap(t, show(0) + 0.5)
    for d in (0, 11):
        poly(c, [(X(0) - 3, 912 + d), (X(0) + 10, 902 + d), (X(0) + 17, 914 + d), (X(0) + BW + 3, 904 + d)], BG_, f, 5)
    v = yen(round(BEN[0] + YR["cost"][0], -3))
    f *= 1 - P(t, fade - 0.3, fade)
    txt(c, v, X(1) + 14, 924, "b", 32, WHITE, f)
    txt(c, "goes out in the first year, mostly for commission and setting up", X(1) + 14 + tw(v, "b", 32) + 12, 924, "r", 27, SOFT, f)
    line(c, X0, Z, X(60), Z, MUTED, q, 2)
    # what is left each year
    nt = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(1, 60)]
    grown = clamp(sum(clamp((t - show(i) - 0.35) / 0.1) for i in range(1, 60)) - 1, 0, 58)
    poly(c, nt, INK, a * dim, 9, grown / 58)
    poly(c, nt, WHITE, a * lerp(1, 0.4, P(t, miss, miss + 0.6)), 4, grown / 58)
    poly(c, nt[:9], WHITE, a * P(t, miss, miss + 0.6), 4)
    x = 1824
    for l, col in (("Net", WHITE), ("Costs", MUTED), ("Other care", LIME), ("Treatment", PURPLE), ("Lump sums", BLUE), ("Premiums", AMBER)):
        x -= tw(l, "s", 27)
        txt(c, l, x, 247, "s", 27, WHITE, q)
        rect(c, x - 34, 226, 22, 22, col, q, 5) if col != WHITE else line(c, x - 40, 237, x - 12, 237, WHITE, q, 5)
        x -= 66
    # the first ten years against all the years after them
    f = a * ap(t, ten)
    card(c, 1000, 286, 824, 232, LINE, f, 18, INK)
    txt(c, "Years 1 to 10", 1196, 330, "s", 27, SOFT, f)
    txt(c, "After that", 1790, 330, "s", 27, SOFT, f, 1)
    for j, (n, rows, s) in enumerate(
        (
            ("Premiums", ((YR["prem"], AMBER),), pr),
            ("Benefits", ((YR["lump"], BLUE), (YR["treat"], PURPLE), (YR["care"], LIME)), be),
        )
    ):
        y = 352 + j * 78
        g = a * ap(t, s)
        every = sum(sum(v) for v, _ in rows)
        k = sum(sum(v[:10]) for v, _ in rows) / every
        e = io(P(t, s, s + 0.9))
        txt(c, n, 1034, y + 40, "s", 29, WHITE, f)
        x = 1196
        for part in (0, 1):  # the first ten years in full colour, the years after them darker
            for v, col in rows:
                w = 594 * sum(v[10 * part : 10 if part == 0 else None]) / every * (e if part == 0 else 1)
                rect(c, x, y, w, 58, mix(INK, col, 0.42) if part else col, g, 3)
                x += w
            x = 1196 + 594 * k
        txt(c, f"{k:.0%}", x - 14 if k > 0.3 else x + 12, y + 41, "b", 38, INK if k > 0.3 else WHITE, g * P(e, 0.6, 1), 1 if k > 0.3 else 0)
        txt(c, f"{1 - k:.0%}", 1776, y + 41, "b", 38, WHITE, g * P(e, 0.6, 1), 1)
    # the year in which more starts to go out than comes in
    f = a * ap(t, y24) * dim
    x = X(23)
    line(c, x, 548, x, 922, WHITE, f, 3, [4, 10])
    txt(c, "From year 24 on,", x + 16, 882, "b", 34, WHITE, f)
    txt(c, "more goes out than comes in", x + 16, 922, "r", 29, SOFT, a * ap(t, out_) * dim)
    # what a ten-year forecast sees
    f = a * ap(t, miss)
    c.drawRoundRect(skia.Rect.MakeXYWH(X(0) - 5, 232, 10 * BW + 10, 714), 12, 12, pt(WHITE, f, 4, False, [14, 11]))
    txt(c, "a ten-year forecast", X(10) + 22, 300, "s", 31, WHITE, f)
    txt(c, "ends here", X(10) + 22, 340, "s", 31, WHITE, f)
    for y_ in (1, 10, 20, 30, 40, 50, 60):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 966, "r", 23, MUTED, q, 0.5)
    txt(c, "year", X0 - 14, 966, "r", 22, MUTED, q, 1)
    txt(c, "Projection[1], expected amounts per year for one policy sold, undiscounted", X0, 991, "r", 22, MUTED, q)


BG_ = (11, 27, 45)  # the background where the axis is broken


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
            ("Cancer_JP_S", "the model", "the model"),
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
    txt(c, "jplib/products/cancer", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "risk"), ("The model", "model", "repeat"), ("The results", "thousand", "cash")],
)
