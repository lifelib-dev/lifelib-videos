"""Index-participation annuity (Indexpolice) explainer: the product as it is sold in Germany, and the Index_DE_S model of delib."""

import math

import numpy as np
import skia

from videokit import *

# a little longer on the pictures whose last figures come with the last words
film = Film(
    __file__,
    hold=dict(product=0.5, choice=0.4, cap=1.0, trap=1.0, price=0.9, leave=0.6, year=0.6, life=1.0, random=0.8, caps=1.2),
)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber what is paid in, teal his savings, pink the stock index, lime what the index
# credits, red falls and charges, purple his share of the insurer's profits (also when he takes it as interest), blue what is
# guaranteed, mint the pension, peach those who leave, sky those who die, grey the insurer's costs, white contracts in force.
D = film.data
NY, NM, AGE0, PREM, PAID = D["n"], D["months"], D["age0"], D["prem"], D["total"]
AV, SAFE, LOCKED, GUAR = D["av"], D["safe"], D["locked"], D["guar"]  # at the start of each year, and at 67
RET, CAP, BUDGET = D["ret"], D["cap"], D["budget"]
MINT, PEACH, SKY, GREY, DEEP = (176, 246, 226), (251, 146, 90), (125, 211, 252), (120, 133, 152), (24, 92, 104)
eur = lambda v, d=0: f"{'−' if v < 0 else ''}€{abs(v):,.{d}f}"
pct = lambda v, d=1: f"{'−' if v < 0 else '+'}{abs(v) * 100:.{d}f}%"  # a change, always with its sign
X_ = lambda x0, x1, u0, u1: lambda u: lerp(x0, x1, (u - u0) / (u1 - u0))  # a horizontal axis from u0 to u1


def bar(c, x, w, y0, y1, col, a, r=5):
    """a column from its base y0 to its data end y1, where the corners are round"""
    h = abs(y1 - y0)
    if h < 0.5 or a < 0.004:
        return
    r = min(r, h, w / 2)
    s = 1 if y1 > y0 else -1
    p = skia.Path()
    p.moveTo(x, y0)
    p.lineTo(x, y1 - s * r)
    p.quadTo(x, y1, x + r, y1)
    p.lineTo(x + w - r, y1)
    p.quadTo(x + w, y1, x + w, y1 - s * r)
    p.lineTo(x + w, y0)
    p.close()
    c.drawPath(p, pt(col, a))


def person(c, x, y, s, col, a):
    """a head and shoulders, s wide, standing on y"""
    circ(c, x, y - s * 0.87, s * 0.25, col, a)
    p = skia.Path()
    p.moveTo(x - s / 2, y)
    p.cubicTo(x - s / 2, y - s * 0.74, x + s / 2, y - s * 0.74, x + s / 2, y)
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a))


def padlock(c, x, y, s, col, a):
    """a closed padlock, s = body width, (x, y) = centre of the body"""
    if a < 0.004 or s <= 0:
        return
    w, h, r = s, s * 0.78, s * 0.3
    top_ = y - h / 2
    p = skia.Path()
    p.moveTo(x - r, top_ + 1)
    p.lineTo(x - r, top_ - s * 0.22)
    p.arcTo(skia.Rect.MakeXYWH(x - r, top_ - s * 0.22 - r, 2 * r, 2 * r), 180, 180, False)
    p.lineTo(x + r, top_ + 1)
    c.drawPath(p, pt(col, a, s * 0.15))
    rect(c, x - w / 2, top_, w, h, col, a, s * 0.16)


def cross(c, x, y, s, col, a, w=8):
    line(c, x - s, y - s, x + s, y + s, col, a, w)
    line(c, x - s, y + s, x + s, y - s, col, a, w)


def grid(c, x0, x1, Y, ticks, a, z=23):
    for v, l in ticks:
        line(c, x0, Y(v), x1, Y(v), LINE, a, 1.5)
        txt(c, l, x0 - 14, Y(v) + 8, "r", z, MUTED, a, 1)


def note(c, s, a):
    """the small print of a scene"""
    txt(c, s, 96, 984, "r", 22, MUTED, a)


def top(c, a, m, s=""):
    """what is shown, at the top right: a line of code, and a line of words"""
    txt(c, m, 1824, 96, "m", 27, MUTED, a, 1)
    txt(c, s, 1824, 138, "r", 27, SOFT, a, 1)


# ---------- the opening picture, which the cover image shows too: a made-up market, and savings that only climb ----------
def _opening(seed=729, years=9):
    r = np.random.default_rng(seed).normal(0.006, 0.05, size=(years, 12))
    index, savings = [1.0], [1.0]
    for y in r:
        for v in y:
            index.append(index[-1] * (1 + v))
        savings.append(savings[-1] * (1 + max(np.minimum(y, 0.03).sum(), 0)))
    return index, savings


INDEX0, SAVINGS0 = _opening()


def picture(c, x, y, w, h, a, p, lw=7, locks=1.0):
    """the index (pink) and the savings (teal stairs), drawn up to fraction p of nine years; returns the two ends"""
    lo, hi = min(INDEX0) - 0.16, max(INDEX0)
    Y = lambda v: y + h - (v - lo) / (hi - lo) * h
    n = len(INDEX0) - 1
    X = lambda m: x + m / n * w
    m = n * clamp(p)
    k = min(int(m // 12), len(SAVINGS0) - 2)
    S = [(X(0), Y(SAVINGS0[0]))]
    for i in range(k):
        S += [(X(12 * i + 12), Y(SAVINGS0[i])), (X(12 * i + 12), Y(SAVINGS0[i + 1]))]
    S.append((X(m), Y(SAVINGS0[k])))
    if p >= 1:
        S.append((X(n), Y(SAVINGS0[-1])))
    area(c, S, [(u, y + h) for u, _ in S], TEAL, a * 0.3)
    line(c, x, y + h, x + w, y + h, MUTED, a * 0.8, 3)
    poly(c, S, TEAL, a, lw)
    for i, at_ in ((1, 24), (3, 54), (6, 83)):  # a lock on the gains, where the index leaves room for it
        e = P(m, at_ + 3, at_ + 7) * locks
        padlock(c, X(at_), Y(SAVINGS0[i]) + 30 + 2.6 * lw, (18 + 1.9 * lw) * lerp(1.5, 1, out(e)), LIME, a * e)
    i = int(m)
    L = [(X(j), Y(v)) for j, v in enumerate(INDEX0[: i + 1])]
    if i < n:
        L.append((X(m), Y(lerp(INDEX0[i], INDEX0[i + 1], m - i))))
    poly(c, L, INK, a * 0.55, lw * 2.1)
    poly(c, L, PINK, a, lw)
    circ(c, *L[-1], lw * 1.75, WHITE, a)
    return L[-1], S[-1]


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "Germany", 104, 196 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Index-", "Participation", "Annuity")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 95, 340 + i * 142 + 30 * (1 - v), "b", 142, WHITE, a * v)
    v = ap(t, T("Indexpolice", -0.1))
    txt(c, "Indexpolice", 103, 722 + 20 * (1 - v), "s", 58, SOFT, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 826 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "delib · Index_DE_S", 104, 898 + 20 * (1 - v), "m", 32, MUTED, a * v)
    x, y, w, h = 1120, 250, 704, 600
    q = a * ap(t, 0.3)
    gain, loss = T("can share"), T("but never")
    p = month_at(t, [(0.5, 0), (gain + 0.2, 0.3), (loss, 0.4), (loss + 1.5, 0.62), (T("Here is", 1.6), 1)])
    picture(c, x, y, w, h, q, p)
    txt(c, "Stock index", x + 8, y + 24, "b", 40, PINK, a * ap(t, T("a stock index", -0.4)))
    txt(c, "Savings", x + 24, y + h - 32, "b", 40, TEAL, a * ap(t, T("builds")))
    txt(c, "a made-up market", x + w, y + h + 38, "r", 24, MUTED, a * ap(t, 1.2), 1)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Saving for a pension")
    pay, till, all_, nots, goes, pool, six, pen, lump, by, nin = (
        T(w, -0.1)
        for w in (
            "He pays in",
            "until he is",
            "almost sixty",
            "The money is",
            "It goes into",
            "own pool",
            "At sixty-seven",
            "it turns into",
            "or he takes",
            "And by then",
            "ninety percent",
        )
    )
    # the man, and what he pays in
    f = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 340, 718, mix(LINE, AMBER, P(t, pay, pay + 0.4)), f, 20)
    person(c, 266, 430, 150, SOFT, f)
    txt(c, "Man, 40", 266, 492, "s", 34, WHITE, f, 0.5)
    for l, y, k, z, col, s in (
        ("pays in", 578, "r", 28, SOFT, pay),
        (eur(PREM), 644, "b", 60, AMBER, pay + 0.2),
        ("a year", 688, "r", 28, SOFT, pay + 0.2),
        ("for 27 years:", 776, "r", 28, SOFT, till),
        (eur(PAID), 838, "b", 52, AMBER, all_),
        ("in all", 880, "r", 28, SOFT, all_),
    ):
        txt(c, l, 266, y, k, z, col, a * ap(t, s), 0.5)
    # the insurer's own pool, where the money goes
    x, y, w, h = 590, 340, 430, 556
    K = 430 / PAID
    m = month_at(t, [(pay, 0), (till + 0.2, 9), (all_ + 0.9, NY)])  # the years paid so far
    lev = m * PREM * K
    q = a * ap(t, t0 + 0.4)
    run = a * P(t, pay - 0.1, pay + 0.3) * (1 - P(t, all_ + 0.9, all_ + 1.5))
    pipe(c, [(438, 290), (x + w / 2, 290), (x + w / 2, y + h - max(lev, 10))], t, AMBER, run, 8, 0.45)
    tank(c, x, y, w, h, lev, t, q)
    e = a * (1 - P(t, nots - 0.3, nots + 0.1))  # all that he pays in, year by year
    line(c, 1130, y + h, 1824, y + h, MUTED, q * e / max(a, 1e-6), 2)
    for i in range(NY):
        v = clamp(m - i)
        bar(c, 1134 + i * 25.5, 20, y + h, y + h - (i + v) * PREM * K, AMBER, e * (v > 0))
    txt(c, "paid in so far", 1134, y + h + 40, "r", 27, MUTED, q * e / max(a, 1e-6))
    txt(c, eur(min(round(m), NY) * PREM), 1822, y + h - 470, "b", 46, AMBER, e * P(m, 0.5, 1), 1)
    e = a * ap(t, goes)
    c.drawPath(cup(x, y, w, h), pt(WHITE, e * (1 - P(t, pool + 0.5, pool + 1.3)), 9, True))
    txt(c, "The insurer’s own pool", x + w / 2, y + h - 74, "b", 36, WHITE, e, 0.5)
    txt(c, "Sicherungsvermögen", x + w / 2, y + h - 34, "r", 27, WHITE, a * ap(t, pool + 0.3), 0.5)
    # not in stocks
    g = a * ap(t, nots) * (1 - P(t, six - 0.3, six + 0.1))
    card(c, 1330, 340, 494, 360, PINK, g, 20)
    txt(c, "Stock index", 1362, 400, "b", 38, PINK, g)
    poly(c, [(1366 + i / 24 * 420, 662 - v * 330) for i, v in enumerate(JAG)], PINK, g, 6, io(P(t, nots, nots + 1.6)))
    line(c, x + w + 30, 520, 1304, 520, SOFT, g, 4, [16, 13])
    r = 27 * out(P(t, T("not invested"), T("not invested", 0.5)))
    rect(c, 1142, 482, 76, 76, (12, 27, 46), g, 12)
    cross(c, 1180, 520, r, RED, g, 10)
    e = a * ap(t, T("not invested")) * (1 - P(t, six - 0.3, six + 0.1))
    wrap(c, ("not invested", "in stocks"), 1180, 608, "s", 32, WHITE, e, 0.5)
    # what comes out at 67
    g = a * ap(t, six)
    pipe(c, [(x + w + 3, 560), (1180, 560), (1180, 342), (1312, 342)], t, MINT, a * ap(t, pen), 6, 0.45, part="line")
    pipe(c, [(x + w + 3, 560), (1180, 560), (1180, 606), (1312, 606)], t, MINT, a * ap(t, lump), 5, 0.5, part="line")
    pipe(c, [(x + w + 3, 560), (1180, 560), (1180, 342), (1312, 342)], t, MINT, a * ap(t, pen), 6, 0.45, part="dots")
    pipe(c, [(x + w + 3, 560), (1180, 560), (1180, 606), (1312, 606)], t, MINT, a * ap(t, lump), 5, 0.5, part="dots")
    txt(c, "at 67", 1168, 540, "b", 38, WHITE, g, 1)
    e = a * ap(t, pen)
    card(c, 1314, 228, 510, 236, MINT, e, 18)
    txt(c, "A pension for life", 1346, 288, "b", 38, MINT, e)
    n = 21
    for i in range(n):
        v = ap(t, pen + 0.5 + i * 0.05, 0.3)
        rect(c, 1346 + i * 21.6, 434 - 96 * v, 15, 96 * v, MINT, a * (v > 0) * (1 - 0.85 * P(i, 10, n)), 3)
    e = a * ap(t, lump)
    card(c, 1314, 488, 510, 236, MINT, e, 18)
    txt(c, "or a lump sum", 1346, 548, "b", 38, MINT, e)
    v = ap(t, lump + 0.3, 0.5)
    rect(c, 1700, 694 - 168 * v, 72, 168 * v, MINT, a * (v > 0), 6)
    # the guarantee
    e = a * ap(t, by)
    yg = y + h - 0.9 * PAID * K
    yt = y + h - PAID * K
    line(c, x - 22, yt, x + w, yt, AMBER, e, 4, [12, 10])
    txt(c, "100%", x - 32, yt + 2, "b", 28, AMBER, e, 1)
    e = a * ap(t, nin)
    line(c, x - 22, yg, x + w, yg, BLUE, e, 6)
    txt(c, "90%", x - 32, yg + 24, "b", 28, BLUE, e, 1)
    card(c, 1314, 748, 510, 198, BLUE, e, 18)
    padlock(c, 1372, 860, 54, BLUE, e)
    txt(c, f"At least {eur(0.9 * PAID)}", 1424, 826, "b", 38, BLUE, e)
    txt(c, "90% of what he has paid in,", 1424, 872, "r", 28, SOFT, e)
    txt(c, "guaranteed for age 67", 1424, 908, "r", 28, SOFT, e)


def s_choice(c, t, a, t0):
    T = lambda w, d=0: at("choice", w, d)
    head(c, t, a, t0, "How it works", "Once a year, a choice")
    one, prof, two, each, take, inte, give, part, inst = (
        T(w, -0.1)
        for w in (
            "One percent",
            "On top comes",
            "two and a half",
            "And each year",
            "He can take",
            "as interest",
            "Or he can",
            "and take part",
            "for a year instead",
        )
    )
    f = a * ap(t, t0 + 0.2)
    c.save()
    c.translate(584 * (1 - io(P(t, each - 0.7, each + 0.2))), 0)  # it starts in the middle, and makes room for the choice
    card(c, 96, 228, 560, 718, LINE, f, 20)
    txt(c, "What his savings earn in a year", 130, 290, "s", 31, WHITE, f)
    K, bx, bw, by = 148, 130, 150, 890  # pixels of one percent
    line(c, 116, by, 636, by, MUTED, f, 2)
    v = io(P(t, one, one + 0.7))
    rect(c, bx, by - K * v, bw, K * v, BLUE, a * (v > 0), 6)
    e = a * ap(t, one + 0.2)
    txt(c, "1%", 312, 808, "b", 62, BLUE, e)
    padlock(c, 438, 795, 34, BLUE, e)
    txt(c, "guaranteed", 312, 854, "r", 30, SOFT, e)
    # his share of the profits, which goes one way or the other
    v = io(P(t, prof, prof + 0.9))
    u = io(P(t, give, give + 0.9))  # 0: as interest, 1: to the index
    gone = io(P(t, take, take + 0.8))  # the block has left the column
    h = 2.5 * K
    rect(c, bx, by - K - 4 - h * v, bw, h * v, PURPLE, a * (v > 0) * lerp(1, 0.22, gone), 6)
    rect(c, bx, by - K - 4 - h, bw, h, PURPLE, a * gone * 0.8, 6, 3)
    e = a * ap(t, prof + 0.3)
    txt(c, "2.5%", 312, 540, "b", 62, PURPLE, a * ap(t, two))
    txt(c, "his share of the", 312, 590, "r", 30, SOFT, e)
    txt(c, "insurer’s profits", 312, 628, "r", 30, SOFT, e)
    c.restore()
    # the switch
    jx, jy = 800, 587
    q = a * ap(t, each)
    yu, yl = 400, 774
    for yy, on, col in ((yu, 1 - u, PURPLE), (yl, u, PURPLE)):
        pipe(c, [(jx, jy), (jx + 66, yy), (938, yy)], t, col, q, 3, 0.9, 8, "line")
    pipe(c, [(658, jy), (jx, jy)], t, PURPLE, q, 3, 0.8, 8)
    live = P(t, take, take + 0.3)
    pipe(c, [(jx, jy), (jx + 66, yu), (938, yu)], t, PURPLE, q * live * (1 - u), 4, 0.9, 8, "dots")
    pipe(c, [(jx, jy), (jx + 66, yl), (938, yl)], t, PURPLE, q * live * u, 4, 0.9, 8, "dots")
    wob = 0.5 + 0.5 * math.sin((t - each) * 3.4) if t < take else lerp(0, 1, u)
    tip = lerp(-62, 62, io(wob) if t < take else wob)
    line(c, jx, jy, jx + 62, jy + tip * 1.05, WHITE, q, 11)
    circ(c, jx, jy, 17, WHITE, q)
    circ(c, jx, jy, 8, INK, q)
    txt(c, "once a year", 731, jy + 44, "s", 24, WHITE, q, 0.5)
    # the two ways
    on = a * ap(t, each + 0.2) * lerp(0.4, 1, ap(t, take)) * lerp(1, 0.5, u)
    card(c, 940, 228, 884, 346, mix(LINE, PURPLE, ap(t, take) * (1 - 0.6 * u)), on, 20)
    txt(c, "Take it as interest", 980, 294, "b", 42, PURPLE, on)
    txt(c, "+2.5%", 980, 426, "b", 104, WHITE, on * ap(t, inte))
    txt(c, "for sure", 980, 484, "r", 34, SOFT, on * ap(t, inte))
    K = 8.6  # pixels of one percent, in both charts
    for i in range(6):
        v = io(P(t, inte + 0.1 + i * 0.12, inte + 0.6 + i * 0.12))
        rect(c, 1420 + i * 62, 524 - 2.5 * K * v, 46, 2.5 * K * v, PURPLE, on * (v > 0), 4)
    line(c, 1404, 524, 1790, 524, MUTED, on, 2)
    txt(c, "one bar a year", 1790, 556, "r", 22, MUTED, on * ap(t, inte), 1)
    on = a * ap(t, each + 0.35) * lerp(0.4, 1, ap(t, give))
    card(c, 940, 600, 884, 346, mix(LINE, PINK, ap(t, give)), on, 20)
    txt(c, "Give it up for a year in a stock index", 980, 666, "b", 42, PINK, on)
    txt(c, "0% or more", 980, 798, "b", 76, WHITE, on * ap(t, part))
    txt(c, "known at the end of the year", 980, 856, "r", 29, SOFT, on * ap(t, part))
    for i, r in enumerate(D["rate"][3:9]):
        v = io(P(t, part + 0.2 + i * 0.16, part + 0.8 + i * 0.16))
        bar(c, 1420 + i * 62, 46, 896, 896 - max(r * 100 * K, 3) * v, LIME, on * (v > 0), 4)
    line(c, 1404, 896, 1790, 896, MUTED, on, 2)
    txt(c, "years 4 to 9 of the example that follows", 1790, 928, "r", 22, MUTED, on * ap(t, part), 1)
    note(c, "He can also split his share between the two.", a * ap(t, inst))


def months(c, y, a, raw, drawn, cut, fall, add, index=0.0):
    """Policy year y + 1 of the example market: twelve monthly moves, and what they add up to.

    raw: how many months are shown, drawn: how much of the cap's line, cut: 1 once the rises are cut at the cap, fall: how much
    the falls stand out, add: how many months are added up (the thirteenth step is the total), index: how much of the index's
    own line is drawn.
    """
    x0, st, w = 190, 81.5, 54
    X = lambda i: x0 + i * st
    R = [r * 100 for r in RET[y]]
    N = [min(r, CAP * 100) for r in R]
    Z, K = 500, 25
    card(c, 96, 228, 1180, 412, LINE, a, 20)
    txt(c, "The index, month by month", 130, 274, "s", 30, PINK, a)
    line(c, X(0) - 16, Z, X(12) - 10, Z, MUTED, a, 2)
    for i, r in enumerate(R):
        e = io(clamp(raw - i))
        f = a * (e > 0)
        if r > 0:
            bar(c, X(i), w, Z, Z - min(r, N[i]) * K * e, PINK, f, 5 if r == N[i] else 0)
            if r > N[i]:
                y1, h = Z - r * K * e - 12 * cut, (r - N[i]) * K * e
                rect(c, X(i), y1, w, h, PINK, f * (1 - cut), 0)
                hatch(c, X(i), y1, w, h, PINK, f * cut * 0.9)
                txt(c, "3.0", X(i) + w / 2, Z - 46, "b", 25, INK, a * P(cut, 0.6, 1), 0.5)
        else:
            bar(c, X(i), w, Z, Z - r * K * e, RED, f)
            rect(c, X(i) - 4, Z + 2, w + 8, -r * K * e + 2, WHITE, f * fall, 7, 4)
        g = a * P(raw - i, 0.5, 1)
        if 1.5 < r <= N[i]:  # inside the bar, so that the cap's line does not cross it
            txt(c, f"{r:.1f}", X(i) + w / 2, Z - r * K + 29, "b", 25, INK, g, 0.5)
            continue
        ly = Z - r * K - 12 * cut * (r > N[i]) - 11 if r > 0 else Z - r * K + 30
        txt(c, f"{r:+.1f}%".replace("-", "−"), X(i) + w / 2, ly, "s", 23, mix(SOFT, MUTED, cut if r > N[i] else 0), g, 0.5)
    yc = Z - CAP * 100 * K
    line(c, X(0) - 16, yc, lerp(X(0) - 16, X(12) - 10, drawn), yc, WHITE, a * (drawn > 0), 3.5, [13, 10])
    txt(c, "cap, 3%", X(12) - 4, yc + 9, "b", 27, WHITE, a * P(drawn, 0.7, 1))
    # the running total
    Z, K = 868, 15
    card(c, 96, 656, 1180, 290, LINE, a, 20)
    txt(c, "Added up", 130, 704, "s", 30, WHITE, a * max(P(add, 0, 0.5), P(index, 0, 0.1)))
    line(c, X(0) - 16, Z, X(12) + w + 16, Z, MUTED, a, 2)
    for i in range(12):
        txt(c, str(i + 1), X(i) + w / 2, 934, "r", 22, MUTED, a, 0.5)
    txt(c, "month", X(0) - 74, 934, "r", 22, MUTED, a)
    s = 0.0
    for i, v in enumerate(N):
        e = io(clamp(add - i))
        y0, y1 = Z - s * K, Z - (s + v * e) * K
        rect(c, X(i), min(y0, y1), w, max(abs(y1 - y0), 3), PINK if v > 0 else RED, a * (e > 0), 4)
        s += v
        line(c, X(i) + w, Z - s * K, X(i + 1), Z - s * K, SOFT, a * (e >= 1) * 0.8, 2, [5, 6])
    e = io(clamp(add - 12))
    bar(c, X(12), w, Z, Z - s * K * e, LIME if s > 0 else RED, a * (e > 0))
    txt(c, pct(s / 100), X(12) + w / 2, Z - max(s, 0) * K - 14, "b", 40, LIME if s > 0 else RED, a * P(e, 0.5, 1), 0.5)
    return X, w


def s_cap(c, t, a, t0):
    T = lambda w, d=0: at("cap", w, d)
    head(c, t, a, t0, "How it works", "A cap on every month")
    rise, cap, three, fall, add, ninth, makes, over, inte, less = (
        T(w, -0.1)
        for w in (
            "A rise counts",
            "a cap, here",
            "here three",
            "A fall counts",
            "Then the twelve",
            "In the ninth",
            "that makes",
            "over seventeen",
            "Taken as",
            "less than five",
        )
    )
    txt(c, "year 9 of the example market that comes with the model", 1824, 138, "r", 27, SOFT, a * ap(t, t0 + 0.4), 1)
    pulse = P(t, fall + 0.3, fall + 0.6) * (1 - P(t, fall + 1.3, fall + 1.8))
    f = a * ap(t, t0 + 0.15)
    raw = 12 * P(t, t0 + 0.3, rise + 0.3)
    months(c, 8, f, raw, io(P(t, cap, cap + 0.9)), io(P(t, three + 0.1, three + 0.9)), pulse, 13 * P(t, add + 0.1, ninth))
    # what it is worth
    f = a * ap(t, t0 + 0.3) * lerp(0.4, 1, ap(t, ninth))
    card(c, 1300, 228, 524, 718, mix(LINE, LIME, ap(t, ninth)), f, 20)
    txt(c, "In the ninth year", 1336, 288, "b", 38, WHITE, f)
    txt(c, "His savings when it starts", 1336, 340, "r", 28, SOFT, f)
    txt(c, eur(D["base"][8]), 1336, 394, "b", 50, TEAL, f * ap(t, ninth + 0.3))
    Z, K = 872, 330 / D["credit"][8]
    line(c, 1336, Z, 1788, Z, MUTED, f, 2)
    for x, v, col, s, l in (
        (1352, D["credit"][8], LIME, makes, "8.9% from the index"),
        (1592, BUDGET * D["base"][8], PURPLE, inte, "2.5% as interest"),
    ):
        e = io(P(t, s + 0.3, s + 1.2))
        bar(c, x, 180, Z, Z - v * K * e, col, f * (e > 0), 8)
        txt(c, eur(v), x + 90, Z - v * K - 18, "b", 54, col, f * ap(t, (over if x < 1500 else less) - 0.1), 0.5)
        txt(c, l, x + 90, Z + 40, "r", 24, SOFT, f * ap(t, s + 0.2), 0.5)


def s_trap(c, t, a, t0):
    T = lambda w, d=0: at("trap", w, d)
    head(c, t, a, t0, "How it works", "The index rises, and he gets nothing")
    ends, six, best, bad, add, zero, went, gets, but, early, lock_, all_, about = (
        T(w, -0.1)
        for w in (
            "The index ends",
            "more than six",
            "Yet its best",
            "and its bad",
            "Added up",
            "less than zero",
            "The index went",
            "and he gets",
            "But he loses",
            "Earlier gains",
            "locked in",
            "All he has",
            "about six",
        )
    )
    txt(c, "year 10 of the example", 1824, 138, "r", 27, SOFT, a * ap(t, t0 + 0.4), 1)
    pulse = P(t, bad + 0.2, bad + 0.5) * (1 - P(t, bad + 1.2, bad + 1.7))
    f = a * ap(t, t0 + 0.15)
    ix = io(P(t, ends, six + 0.9))
    X, w = months(
        c, 9, f, 12 * P(t, t0 + 0.2, t0 + 1.3), io(P(t, best, best + 0.8)), io(P(t, best + 0.5, best + 1.3)), pulse, 13 * P(t, add, zero + 0.5), ix
    )
    Z, K = 868, 15
    v, L = 1.0, [(X(0), Z)]
    for i, r in enumerate(RET[9]):
        v *= 1 + r
        L.append((X(i) + w / 2, Z - (v - 1) * 100 * K))
    g = f * (ix > 0) * lerp(1, 0.6, P(t, add, add + 0.5))
    e = poly(c, L, PINK, g, 6, ix)
    if e and ix > 0:
        circ(c, *e, 10, PINK, g)
    txt(c, "the index itself", X(6), Z - 11.5 * K, "s", 27, PINK, f * P(ix, 0.5, 1))
    txt(c, pct(v - 1), X(12) + w / 2 - 6, L[-1][1] - 6, "b", 40, PINK, f * P(ix, 0.9, 1), 0.5)
    # the outcome
    f = a * ap(t, t0 + 0.3) * lerp(0.4, 1, ap(t, ends))
    card(c, 1300, 228, 524, 718, LINE, f, 20)
    for y, l, s, col, z, ti in (
        (292, "The index", pct(D["year"][9]), PINK, 50, six + 0.6),
        (360, "What counts", pct(D["sum"][9]), RED, 50, zero + 0.3),
        (436, "He gets", "€0", WHITE, 62, gets + 0.1),
    ):
        txt(c, l, 1336, y, "r", 32, SOFT, f)
        txt(c, s, 1788, y + 2, "b", z, col, a * ap(t, ti), 1)
    line(c, 1336, 474, 1788, 474, LINE, f, 2)
    g = a * ap(t, but)
    txt(c, "Gains locked in so far", 1336, 524, "s", 30, LIME, g)
    Z, K, st = 792, 190 / LOCKED[10], 45.2
    line(c, 1336, Z, 1788, Z, MUTED, g, 2)
    p = 10 * io(P(t, but + 0.2, early + 0.2))
    for i in range(10):
        e = clamp(p - i)
        bar(c, 1338 + i * st, st - 6, Z, Z - max(LOCKED[i + 1] * K, 3) * io(e), LIME, g * (e > 0) * (1 if i > 7 else 0.5), 4)
    txt(c, eur(LOCKED[10]), 1788, Z - 190 - 14, "b", 34, LIME, a * ap(t, early + 0.2), 1)
    e = ap(t, lock_, 0.5)
    for i in (8, 9):
        padlock(c, 1338 + i * st + (st - 6) / 2, Z - 26, 25 * lerp(1.6, 1, e), INK, a * e)
    txt(c, "year 1", 1338, Z + 32, "r", 23, MUTED, g)
    txt(c, "9", 1338 + 8.44 * st, Z + 32, "r", 23, MUTED, g, 0.5)
    txt(c, "10", 1338 + 9.44 * st, Z + 32, "r", 23, MUTED, g, 0.5)
    g = a * ap(t, all_)
    line(c, 1336, 846, 1788, 846, LINE, g, 2)
    txt(c, "Interest he gave up", 1336, 908, "r", 32, SOFT, g)
    txt(c, eur(BUDGET * D["base"][9]), 1788, 912, "b", 50, PURPLE, a * ap(t, about), 1)


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "How it works", "Who sets the cap?")
    spend, opt, high, more, wild, chg, sees, some, part = (
        T(w, -0.1)
        for w in (
            "The insurer spends",
            "on options",
            "and the cap is",
            "More profit",
            "Wilder markets",
            "So it changes",
            "and he sees",
            "Some insurers",
            "a part of",
        )
    )
    q = a * ap(t, t0 + 0.2)
    c.save()
    c.translate(359 * (1 - io(P(t, some - 0.8, some + 0.1))), 0)  # in the middle, until the other design needs the room
    card(c, 96, 228, 1010, 718, LINE, q, 20)
    # the money, the options that it buys, and the cap that these can pay for
    g = a * ap(t, spend)
    rect(c, 134, 290, 250, 92, PURPLE, g, 14)
    txt(c, eur(BUDGET * D["base"][8]), 259, 353, "b", 52, INK, g, 0.5)
    txt(c, "his share of the profits", 259, 418, "r", 26, SOFT, g, 0.5)
    txt(c, "for year 9", 259, 452, "r", 26, SOFT, g, 0.5)
    g = a * ap(t, opt - 0.3)
    arrow(c, 402, 336, 470, 336, PURPLE, g, 5, out(P(t, opt - 0.3, opt + 0.2)))
    card(c, 488, 290, 190, 92, PINK, g, 14, INK)
    txt(c, "options", 583, 349, "b", 42, PINK, g, 0.5)
    txt(c, "on the index, for a year", 583, 418, "r", 26, SOFT, g, 0.5)
    g = a * ap(t, high - 0.2)
    arrow(c, 696, 336, 752, 336, PINK, g, 5, out(P(t, high - 0.2, high + 0.3)))
    up = io(P(t, more + 0.2, more + 1.3)) * (1 - io(P(t, wild - 0.5, wild + 0.1)))
    dn = io(P(t, wild + 0.2, wild + 1.5)) * (1 - io(P(t, chg, chg + 0.8)))
    wave = 0.35 * math.sin((t - chg) * 2.1) * P(t, chg + 0.5, chg + 1.2) * (1 - P(t, some - 0.6, some))
    cap = 3 * out(P(t, high, high + 0.9)) + 1.2 * up - 1.2 * dn + wave
    Z, K = 690, 62
    line(c, 762, Z, 1068, Z, MUTED, q, 2)
    for i, r in enumerate((4.6, 2.2, 5.2, 3.4)):
        x = 774 + i * 62
        n = min(r, cap)
        hatch(c, x, Z - r * K, 46, (r - n) * K, PINK, g * 0.9)
        rect(c, x, Z - n * K, 46, n * K, PINK, g)
    line(c, 762, Z - cap * K, 1020, Z - cap * K, WHITE, g, 5, [14, 11])
    txt(c, "cap", 1032, Z - cap * K + 10, "b", 32, WHITE, g)
    txt(c, "monthly rises", 764, Z + 36, "r", 24, MUTED, q)
    # what moves it
    for i, (l, lo, hi, v, s, col) in enumerate(
        (
            ("The insurer’s profits", "less", "more", up, more, PURPLE),
            ("Swings in the market", "calm", "wild", dn, wild, PINK),
        )
    ):
        y = 540 + i * 118
        g = q * lerp(0.4, 1, ap(t, s))
        txt(c, l, 134, y, "s", 31, WHITE, g)
        line(c, 210, y + 38, 590, y + 38, LINE, g, 8)
        line(c, 210, y + 38, lerp(400, 560, v), y + 38, col, g, 8)
        circ(c, lerp(400, 560, v), y + 38, 17, WHITE, g)
        txt(c, lo, 196, y + 46, "r", 25, MUTED, g, 1)
        txt(c, hi, 604, y + 46, "r", 25, MUTED, g)
    # every year, in this order
    line(c, 134, 766, 1068, 766, LINE, q, 2)
    for i, (l1, l2, s) in enumerate(
        (("The cap is set,", "anew every year", chg), ("he sees it,", "and chooses", sees), ("then the index", "year begins", sees + 0.9))
    ):
        g = a * ap(t, s)
        x = (134, 490, 800)[i]
        circ(c, x + 24, 846, 24, TEAL, g)
        txt(c, str(i + 1), x + 24, 856, "b", 28, INK, g, 0.5)
        wrap(c, (l1, l2), x + 62, 838, "s", 28, WHITE, g, 0, 1.34)
        if i:
            arrow(c, x - 56, 846, x - 16, 846, SOFT, g, 4)
    c.restore()
    # the other design
    g = a * ap(t, t0 + 0.3) * lerp(0, 1, ap(t, some))
    card(c, 1130, 228, 694, 718, LINE, g, 20)
    txt(c, "Without a cap", 1168, 292, "b", 42, WHITE, g)
    txt(c, "a part of the index’s whole year, here 60%", 1168, 340, "r", 28, SOFT, a * ap(t, part))
    Z, K = 850, 29
    line(c, 1160, Z, 1794, Z, MUTED, g, 2)
    for j, k in enumerate((8, 9)):
        x = 1172 + j * 338
        for i, (v, col, l) in enumerate(
            ((D["year"][k], PINK, "index"), (D["rate"][k], LIME, "3% cap"), (D["share"][k], TEAL, "60%"))
        ):
            s = some + 0.3 + 0.15 * j if i < 2 else part + 0.3 + 0.3 * j
            e = io(P(t, s, s + 0.8))
            bar(c, x + i * 94, 80, Z, Z - max(v * 100 * K, 3) * e, col, g * (e > 0), 7)
            txt(c, f"{v * 100:.1f}%" if v else "0%", x + i * 94 + 40, Z - v * 100 * K - 14, "b", 30, col, g * P(e, 0.5, 1), 0.5)
            txt(c, l, x + i * 94 + 40, Z + 34, "r", 24, SOFT, g * (e > 0), 0.5)
        txt(c, f"year {k + 1}", x + 134, Z + 76, "s", 28, WHITE, g, 0.5)


def s_leave(c, t, a, t0):
    T = lambda w, d=0: at("leave", w, d)
    head(c, t, a, t0, "How it works", "If he leaves, or dies, before 67")
    gets, less, dies, fam, nev, half, eith, pays = (
        T(w, -0.1)
        for w in (
            "he gets his",
            "less two",
            "If he dies",
            "his family gets",
            "but never",
            "half of all",
            "Either way",
            "pays nothing",
        )
    )
    X = D["exit"]
    Z, K = 742, 334 / X["dies"]
    q = a * ap(t, t0 + 0.15)
    for x, l, col, s in ((96, "He leaves in year 9", PEACH, t0 + 0.2), (974, "He dies in year 9", SKY, dies)):
        g = q * lerp(0.4, 1, ap(t, s))
        card(c, x, 228, 850, 580, mix(LINE, col, ap(t, s)), g, 20)
        txt(c, l, x + 38, 290, "b", 38, col, g)
        line(c, x + 60, Z, x + 790, Z, MUTED, g, 2)
    # leaving
    for x, s in ((170, t0 + 0.3), (1048, fam - 0.3)):
        e = io(P(t, s, s + 0.9))
        bar(c, x, 220, Z, Z - X["savings"] * K * e, TEAL, a * (e > 0), 8)
        txt(c, eur(X["savings"]), x + 110, Z - X["savings"] * K - 18, "b", 44, TEAL, a * P(e, 0.5, 1), 0.5)
        txt(c, "his savings", x + 110, Z + 40, "r", 28, SOFT, a * P(e, 0.2, 1), 0.5)
    e = io(P(t, gets, gets + 0.9))
    k = io(P(t, less, less + 0.7))
    bar(c, 520, 220, Z, Z - X["leaves"] * K * e, PEACH, a * (e > 0), 8 * k)
    rect(c, 520, Z - X["savings"] * K - 14 * k, 220, X["less"] * K + 1, RED, a * P(e, 0.9, 1), 2)
    txt(c, eur(X["leaves"]), 630, Z - X["savings"] * K - 34, "b", 54, PEACH, a * ap(t, less + 0.2), 0.5)
    txt(c, "he gets", 630, Z + 40, "r", 28, SOFT, a * P(e, 0.2, 1), 0.5)
    txt(c, "−2%", 758, Z - X["savings"] * K + 4, "b", 34, RED, a * ap(t, less))
    # dying
    e = io(P(t, fam, fam + 0.9))
    k = io(P(t, nev, half + 0.5))
    hs, hd = X["savings"] * K, X["dies"] * K
    bar(c, 1398, 220, Z, Z - hs * e, SKY, a * (e > 0), 8 * (1 - (k > 0)))
    hatch(c, 1398, Z - lerp(hs, hd, k), 220, lerp(hs, hd, k) - hs, SKY, a * (k > 0) * 2)
    rect(c, 1398, Z - lerp(hs, hd, k), 220, lerp(hs, hd, k) - hs, SKY, a * (k > 0), 2, 3)
    txt(c, eur(X["dies"]), 1508, Z - hd - 22, "b", 54, SKY, a * ap(t, half + 0.3), 0.5)
    txt(c, "his family gets", 1508, Z + 40, "r", 28, SOFT, a * P(e, 0.2, 1), 0.5)
    g = a * ap(t, half)
    line(c, 1020, Z - hd, 1390, Z - hd, AMBER, g, 4, [13, 10])
    txt(c, f"half of the {eur(PAID)} he", 1020, Z - hd - 54, "r", 27, AMBER, g)
    txt(c, "had planned to pay in", 1020, Z - hd - 18, "r", 27, AMBER, g)
    # the index year that is still running
    g = a * ap(t, eith)
    card(c, 96, 832, 1728, 114, mix(LINE, PINK, ap(t, eith)), g, 20)
    txt(c, "The index year still running", 134, 902, "s", 34, PINK, g)
    n = 7 * P(t, eith + 0.5, pays)
    for i in range(12):
        v = clamp(n - i)
        rect(c, 660 + i * 52, 866, 44, 46, LINE, g, 7)
        rect(c, 660 + i * 52, 866, 44 * v, 46, PINK, g * (v > 0) * lerp(1, 0.35, ap(t, pays)), 7)
    e = a * ap(t, pays)
    line(c, 660 + 7 * 52 - 4, 852, 660 + 7 * 52 - 4, 926, WHITE, g * P(n, 6.5, 7), 5)
    txt(c, "pays nothing", 1786, 902, "b", 38, WHITE, e, 1)


CSVS = (
    "model_point_table",
    "index_return_table",
    "index_param_table",
    "surplus_rate_table",
    "election_table",
    "mort_table",
    "lapse_table",
    "freq_load_table",
)
CONTRACTS = (
    "man 40, the contract in this video",
    "as 1, with 60% of the index’s year",
    "woman 40, a calmer index",
    "man 35, who pays every month",
    "woman 45, who pays every quarter",
    "man 50, 80% guaranteed, pension at 65",
    "woman 55, one payment of €50,000",
    "man 48, eight years after the start",
    "man 55, 100% guaranteed, a flat index",
    "woman 40, interest from year 16",
    "as 1, interest in every year",
    "woman 30, half interest, half index",
    "man 49, 0.25% guaranteed instead of 1%",
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Index_DE_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 93 + tw("Index_DE_S", "b", 66) + 36, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.6 + i * 0.07) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.07, da + 0.55 + i * 0.07))
        y = 236 + i * 88.5
        card(c, 96, y, 390, 64, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 41, "m", 25, SOFT, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(488, y + 32), (556, y + 32), (640, 570)], t + i * 0.13, AMBER, g, 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 640, 470, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 775, 554, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 775, 608, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(910, 570), (1010, 570)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1010, 470, 270, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1145, 554, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1145, 608, "m", 27, TEAL, f * h, 0.5)
    for i, l in enumerate(CONTRACTS):
        f = a * ap(t, pj + 0.4 + i * 0.08)
        y = 228 + i * 55.6
        pipe(c, [(1280, 570), (1316, 570), (1316, y + 25), (1350, y + 25)], t + i * 0.17, TEAL, f, 2, 0.6, 5)
        card(c, 1350, y, 474, 51, TEAL, f, 10)
        txt(c, f"Projection[{i + 1}]", 1366, y + 21, "M", 18, WHITE, f)
        txt(c, l, 1366, y + 43, "r", 20, SOFT, f)
        k = P(t, mo, mo + 2.0) * 24
        for j in range(24):
            rect(c, 1556 + j * 10.6, y + 10, 7.4, 10, mix(LINE, TEAL, clamp(k - j)), f, 2)


B8, IN8, CH8, GI8, CR8 = (D[k][8] for k in ("base", "into", "charge", "interest", "credit"))  # the ninth year
AV9 = AV[9]
STEP = [  # name, cell, note, value, colour, and the words that bring it up
    ("Savings at the start", "index_base_pp(8)", "what the index counts on", eur(B8), TEAL, "It opens"),
    ("Premium", "prem_to_av_pp(8)", "€2,400 less 3%", f"+{eur(IN8)}", AMBER, "The premium"),
    ("Yearly charge", "av_charge_pp(8)", "0.25% of the savings", eur(-CH8), RED, "The yearly"),
    ("Guaranteed interest", "guar_int_pp(8)", "1% a year", f"+{eur(GI8)}", BLUE, "and the guaranteed"),
    ("Twelve capped months", "index_sum(8)", "min(index_return, 3%), added up", "+8.9%", PINK, "Then the model"),
    ("Index credit", "index_credit_pp(8)", "8.9% of the opening amount", f"+{eur(CR8)}", LIME, "and credits"),
    ("Savings at the end", "av_pp(9)", "opens the next year", eur(AV9), TEAL, "The year closes"),
    ("Guaranteed for 67", "guar_cap_pp(9)", "grows by the same credit", eur(GUAR[9]), BLUE, "And the credit"),
]


def s_year(c, t, a, t0):
    T = lambda w, d=0: at("year", w, d)
    head(c, t, a, t0, "The model", "One year, step by step")
    top(c, a * ap(t, t0 + 0.4), "Projection[1], k = 8", "the ninth year, counted from zero")
    on = [T(s[5], -0.1) for s in STEP]
    for i, (n, fn, l, v, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 7 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.05) * lerp(0.4, 1, h)
        y = 228 + i * 90.5
        card(c, 96, y, 950, 82, mix(LINE, col, h), f, 13, mix(PANEL, col, 0.2 * act))
        circ(c, 140, y + 41, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 140, y + 50, "s", 25, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 184, y + 36, "s", 30, WHITE, f)
        txt(c, fn, 184, y + 67, "m", 22, mix(SOFT, col, 0.5), f)
        txt(c, l, 184 + tw(fn, "m", 22) + 20, y + 67, "r", 22, SOFT, f)
        txt(c, v, 1022, y + 56, "b", 41, col, f * h, 1)
    # the same year as a chart that starts at €18,000, so that the steps can be seen
    F0, Z = 18000, 742
    K = 400 / (AV9 - F0)
    Y = lambda v: Z - (v - F0) * K
    w, X = 104, lambda i: 1114 + i * 116
    q = a * ap(t, t0 + 0.3)
    card(c, 1080, 228, 744, 718, LINE, q, 18)
    txt(c, "His savings", 1114, 286, "b", 36, TEAL, q)
    txt(c, "bars start at €18,000", 1790, 286, "r", 23, MUTED, q, 1)
    line(c, X(0), Z, X(5) + w, Z, MUTED, q, 2)
    v1, v2, v3 = B8 + IN8, B8 + IN8 - CH8, B8 + IN8 - CH8 + GI8
    bars = (  # name, from, to, colour, label, and its step
        ("start", F0, B8, TEAL, eur(B8), 0),
        ("premium", B8, v1, AMBER, f"+{eur(IN8)}", 1),
        ("charge", v1, v2, RED, eur(-CH8), 2),
        ("interest", v2, v3, BLUE, f"+{eur(GI8)}", 3),
        ("index", v3, AV9, LIME, f"+{eur(CR8)}", 5),
        ("end", F0, AV9, TEAL, eur(AV9), 6),
    )
    for i, (n, a0, a1, col, s, k) in enumerate(bars):
        e = io(P(t, on[k], on[k] + 0.7))
        v = lerp(a0, a1, e)
        rect(c, X(i) + 4, min(Y(a0), Y(v)), w - 8, max(4, abs(Y(v) - Y(a0))), col, a * (e > 0), 5)
        txt(c, n, X(i) + w / 2, Z + 38, "s", 24, mix(MUTED, col, 0.8), q * lerp(0.5, 1, P(e, 0, 0.3)), 0.5)
        txt(c, s, X(i) + w / 2, Y(max(a0, a1)) - 14, "b", 27, WHITE, a * P(e, 0.5, 1), 0.5)
        if i:
            yy = Y(a0 if i != 5 else a1)
            line(c, X(i - 1) + w - 4, yy, X(i) + 4, yy, SOFT, a * P(e, 0, 0.3) * 0.7, 2, [5, 6])
    # and the guarantee, which grows by the same credit
    g = a * lerp(0.0, 1, ap(t, on[7]))
    line(c, 1114, 806, 1790, 806, LINE, g, 2)
    padlock(c, 1140, 890, 42, BLUE, g)
    txt(c, "Guaranteed for 67, before and after", 1184, 850, "r", 26, SOFT, g)
    txt(c, eur(GUAR[8] + 0.9 * PREM), 1184, 908, "b", 42, BLUE, g)
    arrow(c, 1364, 894, 1420, 894, LIME, g, 5, out(P(t, on[7] + 0.5, on[7] + 1.0)))
    txt(c, eur(GUAR[9]), 1440, 908, "b", 42, BLUE, a * ap(t, on[7] + 0.9))
    txt(c, f"+{eur(CR8)}", 1630, 906, "b", 34, LIME, a * ap(t, on[7] + 0.9))


def clock(c, x, y, r, col, a, ticks, turn):
    """a clock face with a hand, turned by a share of a full circle"""
    circ(c, x, y, r, INK, a)
    circ(c, x, y, r, col, a, 5)
    for i in range(ticks):
        an = 2 * math.pi * i / ticks
        line(c, x + (r - 15) * math.sin(an), y - (r - 15) * math.cos(an), x + (r - 9) * math.sin(an), y - (r - 9) * math.cos(an), SOFT, a * 0.7, 3)
    an = 2 * math.pi * turn
    line(c, x, y, x + (r - 24) * math.sin(an), y - (r - 24) * math.cos(an), WHITE, a, 7)
    circ(c, x, y, 8, WHITE, a)


def s_clocks(c, t, a, t0):
    T = lambda w, d=0: at("clocks", w, d)
    head(c, t, a, t0, "The model", "Two clocks")
    top(c, a * ap(t, t0 + 0.4), "Projection[1]", "from age 40 to 67")
    once, but, anym, two, yrs, mth = (
        T(w, -0.1) for w in ("move once", "But people", "in any month", "on two clocks", "twenty-seven", "three hundred")
    )
    m = month_at(t, [(t0 + 0.5, 0), (once + 1.2, 24), (anym + 0.3, 84), (mth + 0.9, NM)])
    k = int(m // 12 + 1e-9)
    X, pw = lambda i: 336 + i * 45.2, 45.2
    q = a * ap(t, t0 + 0.15)
    # the savings, year by year
    card(c, 96, 228, 1728, 318, mix(LINE, TEAL, ap(t, yrs) * 0.9), q, 20)
    clock(c, 208, 366, 74, TEAL, q, 27, (k + 0.25 * P(m % 12, 11, 12)) / 27 if k < 27 else 1)
    txt(c, "by the year", 208, 492, "s", 29, TEAL, q, 0.5)
    txt(c, "His savings", 336, 282, "b", 34, TEAL, q)
    txt(c, "av_pp(k)", 336 + tw("His savings", "b", 34) + 22, 282, "m", 25, MUTED, q)
    line(c, X(0) - 6, 506, X(27), 506, MUTED, q, 2)
    for i in range(NY):
        h = AV[i + 1] / AV[-1] * 196
        rect(c, X(i), 506 - 3, pw - 8, 3, LINE, q)
        bar(c, X(i), pw - 8, 506, 506 - h * out(P(m, 12 * i + 9, 12 * i + 12)), TEAL, a * (m >= 12 * i + 9), 4)
    txt(c, str(k), 1786, 394, "b", 112, WHITE, q, 1)
    txt(c, "year" if k == 1 else "years", 1786, 440, "r", 31, SOFT, q, 1)
    # the contracts, month by month
    card(c, 96, 566, 1728, 380, mix(LINE, WHITE, ap(t, mth) * 0.9), q, 20)
    clock(c, 208, 722, 74, WHITE, q, 12, (m % 12) / 12)
    txt(c, "by the month", 208, 848, "s", 29, WHITE, q, 0.5)
    txt(c, "Contracts still open", 336, 620, "b", 34, WHITE, q)
    txt(c, "pols_if(t)", 336 + tw("Contracts still open", "b", 34) + 22, 620, "m", 25, MUTED, q)
    for i in range(NM):
        on = clamp(m - i)
        rect(c, X(i // 12), 640 + i % 12 * 21.6, pw - 8, 17.6, mix(LINE, mix(PANEL, WHITE, D["open"][i] ** 1.2), on), q * lerp(0.45, 1, on), 3)
    txt(c, str(int(m)), 1786, 750, "b", 112, WHITE, q, 1)
    txt(c, "month" if int(m) == 1 else "months", 1786, 796, "r", 31, SOFT, q, 1)
    txt(c, "year 1", X(0), 930, "r", 23, MUTED, q)
    txt(c, "27", X(26) + 18, 930, "r", 23, MUTED, q, 0.5)
    txt(c, f"{D['open'][int(m)]:.1%} open", 1786, 866, "s", 28, WHITE, q, 1)


LEVEL = [1.0]  # the example market's index, at the end of each year
for _r in D["year"]:
    LEVEL.append(LEVEL[-1] * (1 + _r))
PAYS = [v > 0 for v in D["credit"]]
LAST = max(i for i, v in enumerate(PAYS) if v) + 1  # the last year with a credit
VAIN = [i for i in range(LAST, NY) if D["year"][i] > 0]  # later years in which the index rises for nothing


def s_life(c, t, a, t0):
    T = lambda w, d=0: at("life", w, d)
    head(c, t, a, t0, "The results", "From forty to sixty-seven")
    top(c, a * ap(t, t0 + 0.4), "Projection[1]", "in the example market that comes with the model")
    pays, then, noth, alth, rises, six, has, inte, had = (
        T(w, -0.1)
        for w in (
            "The index pays",
            "Then come",
            "with nothing",
            "although",
            "rises in six",
            "At sixty-seven",
            "seventy-three",
            "With interest",
            "ninety-five",
        )
    )
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1290, 718, LINE, q, 20)
    X = X_(206, 1352, 0, NY)
    pw = X(1) - X(0)
    m = month_at(t, [(t0 + 0.6, 0), (pays, 3.5), (then, LAST), (alth, NY)])
    lit = ap(t, rises, 0.5)
    # the index
    Y = lambda v: 446 - (v - 0.9) * 82
    for i in VAIN:
        rect(c, X(i) + 2, 262, pw - 4, 280, PINK, a * lit * 0.2, 6)
    n = clamp(m / NY) * NY
    L = [(X(i), Y(v)) for i, v in enumerate(LEVEL[: int(n) + 1])]
    if n > int(n):
        L.append((X(n), Y(lerp(LEVEL[int(n)], LEVEL[int(n) + 1], n - int(n)))))
    poly(c, L, PINK, a * (m > 0), 6)
    circ(c, *L[-1], 9, PINK, q)
    txt(c, "the index", X(0.3), 296, "s", 30, PINK, q)
    # what it credits
    txt(c, "credit", X(0) - 16, 508, "r", 24, MUTED, q, 1)
    txt(c, "in %", X(0) - 16, 534, "r", 24, MUTED, q, 1)
    for i in range(NY):
        e = clamp(m - i)
        col = LIME if PAYS[i] else LINE
        rect(c, X(i) + 2, 486, pw - 4, 54, col if PAYS[i] else INK, a * e, 7)
        rect(c, X(i) + 2, 486, pw - 4, 54, mix(LINE, PINK, lit if i in VAIN else 0), q, 7, 2.5)
        if i:
            s = f"{D['rate'][i] * 100:.1f}" if PAYS[i] else "0"
            txt(c, s, X(i + 0.5), 520, "b", 17 if len(s) > 3 else 20, INK if PAYS[i] else MUTED, a * P(e, 0.5, 1), 0.5)
    # the savings
    V = lambda v: 900 - v / 100e3 * 322
    for v in (25e3, 50e3, 75e3, 100e3):
        line(c, X(0), V(v), X(NY), V(v), LINE, q, 1.5)
        txt(c, f"€{v / 1e3:.0f}k", X(0) - 16, V(v) + 8, "r", 23, MUTED, q, 1)
    line(c, X(0), V(0), X(NY), V(0), MUTED, q, 2)
    U = [(X(0), V(0))]
    for i in range(int(n)):
        U += [(X(i), V(AV[i])), (X(i + 1), V(AV[i + 1]))]
    if n > int(n):
        U.append((X(n), V(lerp(AV[int(n)], AV[int(n) + 1], n - int(n)))))
    area(c, U, [(x, V(0)) for x, _ in U], TEAL, a * 0.34)
    poly(c, U, TEAL, a * (m > 0), 6)
    poly(c, [(X(0), V(0)), (X(n), V(n * PREM))], AMBER, a * (m > 0), 3.5, 1, [12, 10])
    k = io(P(t, inte, had + 0.2))
    poly(c, [(X(i), V(v)) for i, v in enumerate(SAFE)], PURPLE, a * (k > 0), 6, max(k, 1e-4))
    circ(c, X(NY), V(AV[-1]), 11, TEAL, a * ap(t, six))
    circ(c, X(NY), V(SAFE[-1]), 11, PURPLE, a * P(k, 0.95, 1))
    txt(c, "his savings", X(20.4), V(32e3), "s", 30, TEAL, a * P(m, 21, 23), 0.5)
    txt(c, "paid in", X(26.6), V(40e3), "s", 27, AMBER, a * P(m, 25, 26.5), 1)
    txt(c, "with interest", X(19.2), V(83e3), "s", 30, PURPLE, a * P(k, 0.5, 0.9), 0.5)
    for g in (1, 13, 27):
        txt(c, f"year {g}" if g == 1 else str(g), X(g - 0.5), 932, "r", 23, MUTED, q, 0.5)
    # the facts
    for i, (s, col, ti, v, l) in enumerate(
        (
            (T("six of the first"), LIME, "The index pays in", f"{sum(PAYS)} of {NY} years", "all of them in the first 13"),
            (noth, PINK, "Then nothing for", f"{NY - LAST} years", f"though the index rises in {len(VAIN)}"),
            (has, TEAL, "Savings at 67", eur(AV[-1]), f"a pension of {eur(D['pension'])} a month"),
            (had, PURPLE, "With interest every year", eur(SAFE[-1]), f"a pension of {eur(D['safe_pension'])} a month"),
        )
    ):
        h = ap(t, s)
        y = 228 + i * 182.7
        card(c, 1410, y, 414, 170, col, a * h, 16)
        txt(c, ti, 1438, y + 48, "s", 27, SOFT, a * h)
        txt(c, v, 1438, y + 104, "b", 50, col, a * h)
        txt(c, l, 1438, y + 144, "r", 25, SOFT, a * h)
    note(c, "In year 1, there are no savings yet for the index to count on.", a * ap(t, pays))


PATHS, ENDS = D["paths"], D["ends"]
RTOP = 150e3
RX, RV = X_(206, 1066, 0, NY), lambda v: 880 - v / RTOP * 600
AHEAD = [v > SAFE[-1] for v in ENDS[0]]
_fan = {}


def fan(ahead, col):
    """the savings in the markets where the index ends ahead of the interest, or behind it, drawn once in each colour"""
    if (ahead, col) not in _fan:
        s = skia.Surface.MakeRasterN32Premul(W, H)
        c = s.getCanvas()
        c.clear(0)
        c.clipRect(skia.Rect.MakeLTRB(RX(0), RV(RTOP), RX(NY) + 2, RV(0) + 2))
        for v, h in zip(PATHS, AHEAD):
            if h == ahead:
                poly(c, [(RX(i), RV(x)) for i, x in enumerate(v)], col, 0.22, 1.6)
        _fan[ahead, col] = s.makeImageSnapshot()
    return _fan[ahead, col]


BIN = 5e3
count = lambda ends, lo=0, hi=RTOP: [sum(b <= v < b + BIN for v in ends) for b in np.arange(lo, hi, BIN)]
HIST = count(ENDS[0])
OVER = sum(v >= RTOP for v in ENDS[0])
GONE = (100, 116, 142)  # markets in which the index ends behind


def halves(c, x, S, n, y0, y1, ys, e, a):
    """one bar of a histogram that lies on its side, in teal where it is above ys, the height of the interest"""
    for lo, hi, col in ((y0, min(y1, ys), TEAL), (max(y0, ys), y1, GONE)):
        if hi - lo > 1:
            rect(c, x, lo + 1, n * S * e, hi - lo - 2, col, a * (e > 0), 2)


def s_random(c, t, a, t0):
    T = lambda w, d=0: at("random", w, d)
    head(c, t, a, t0, "The results", "A thousand random markets")
    one, here, own, exa, eight, two, noth, good, avg, agn, six, fifty = (
        T(w, -0.1)
        for w in (
            "One market",
            "Here are",
            "with the model",
            "The example",
            "only eight",
            "In almost two",
            "the index pays",
            "But its good",
            "it averages",
            "against two",
            "At sixty-seven",
            "ahead in fifty",
        )
    )
    txt(c, "a thousand extra runs of Projection[1], made for this video", 1824, 138, "r", 27, SOFT, a * ap(t, here), 1)
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1248, 718, LINE, q, 20)
    grid(c, RX(0), RX(NY), RV, [(v, f"€{v / 1e3:.0f}k") for v in (30e3, 60e3, 90e3, 120e3, 150e3)], q)
    line(c, RX(0), RV(0), 1312, RV(0), MUTED, q, 2)
    for g in (40, 45, 50, 55, 60, 67):
        txt(c, str(g), RX(g - 40), 922, "r", 24, MUTED, q, 0.5)
    txt(c, "age", RX(0) - 50, 922, "r", 24, MUTED, q, 0.5)
    k = io(P(t, here, own + 1.1))
    p = P(t, six, six + 0.7)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, lerp(RX(0), RX(NY) + 2, k), H))
    for ahead, col, al in ((False, TEAL, 1 - p), (False, GONE, p), (True, TEAL, 1)):
        if k > 0 and al > 0:
            c.drawImage(fan(ahead, col), 0, 0, skia.SamplingOptions(), pt(WHITE, a * al))
    c.restore()
    # the interest, and the example
    e = io(P(t, t0 + 0.3, t0 + 1.5))
    poly(c, [(RX(i), RV(v)) for i, v in enumerate(SAFE)], INK, a * 0.5, 11, e)
    poly(c, [(RX(i), RV(v)) for i, v in enumerate(SAFE)], PURPLE, a, 6, e)
    line(c, RX(NY), RV(SAFE[-1]), 1312, RV(SAFE[-1]), PURPLE, a * ap(t, six), 3, [10, 8])
    poly(c, [(RX(i), RV(v)) for i, v in enumerate(AV)], INK, a * 0.5, 11, e)
    poly(c, [(RX(i), RV(v)) for i, v in enumerate(AV)], WHITE, a, 6, e)
    circ(c, RX(NY), RV(AV[-1]), 10, WHITE, a * P(e, 0.95, 1))
    flash = P(t, exa, exa + 0.3) * (1 - P(t, two, two + 0.5))
    circ(c, RX(NY), RV(AV[-1]), 19, WHITE, a * flash, 4)
    g = a * ap(t, t0 + 1.2) * (1 - P(t, here - 0.2, here + 0.2))
    txt(c, "with interest every year", RX(17.6), RV(76e3), "s", 30, PURPLE, g, 1)
    txt(c, "the example", RX(23.4), RV(40e3), "s", 30, WHITE, a * max(g / max(a, 1e-6), flash), 0.5)
    # where they end
    x0, S = RX(NY) + 16, 224 / max(HIST)
    ys = RV(SAFE[-1])
    for i, n in enumerate(HIST):
        e = io(P(t, six + 0.1 + abs(i - 19) * 0.03, six + 0.8 + abs(i - 19) * 0.03))
        halves(c, x0, S, n, RV((i + 1) * BIN), RV(i * BIN), ys, e, a)
    # the facts
    x = 1368
    e = a * ap(t, eight)
    card(c, x, 228, 456, 150, WHITE, e, 16)
    txt(c, f"{D['worse']} of 1,000", x + 28, 294, "b", 50, WHITE, e)
    txt(c, "end below the example", x + 28, 344, "r", 28, SOFT, e)
    e = a * ap(t, two)
    card(c, x, 392, 456, 212, LIME, e, 16)
    txt(c, f"Nothing in {D['none'][0]:.0%} of years", x + 28, 446, "b", 36, WHITE, e)
    z = round(50 * D["none"][0])
    for i in range(50):
        v = ap(t, two + 0.2 + i * 0.03, 0.3)
        bx, by = x + 28 + i % 25 * 16.2, 468 + i // 25 * 24
        rect(c, bx, by, 12, 18, LIME, a * v * (i >= z), 3)
        rect(c, bx, by, 12, 18, MUTED, a * v * (i < z), 3, 2)
    e = a * ap(t, noth + 0.5)
    txt(c, "In Germany so far: about half", x + 28, 554, "r", 25, SOFT, e)
    txt(c, "(IVFP, February 2026)", x + 28, 584, "r", 22, MUTED, e)
    e = a * ap(t, avg)
    card(c, x, 618, 456, 164, LIME, e, 16)
    txt(c, "Average a year", x + 28, 662, "s", 28, SOFT, e)
    for y, v, col, l, s in ((680, D["mean"][0], LIME, "index", avg + 0.5), (730, BUDGET, PURPLE, "interest", agn)):
        h = io(P(t, s, s + 0.7))
        rect(c, x + 28, y, 250 * v / D["mean"][0] * h, 36, col, a * (h > 0), 6)
        txt(c, f"{v:.1%}", x + 44 + 250 * v / D["mean"][0], y + 30, "b", 32, col, a * P(h, 0.5, 1))
        txt(c, l, x + 42, y + 27, "s", 23, INK, a * P(h, 0.3, 0.6))
    e = a * ap(t, fifty)
    card(c, x, 796, 456, 150, TEAL, e, 16)
    txt(c, f"Ahead in {D['ahead'][0]}", x + 28, 862, "b", 50, TEAL, e)
    txt(c, "of 1,000, when he is 67", x + 28, 912, "r", 28, SOFT, e)
    note(
        c,
        f"Monthly moves with the mean (0.6%) and the swings (5%) behind delib’s example. {OVER} markets end above €150,000, off this chart.",
        a * ap(t, own),
    )


def s_caps(c, t, a, t0):
    T = lambda w, d=0: at("caps", w, d)
    head(c, t, a, t0, "The results", "It hangs on the cap")
    txt(c, "the same thousand markets, at three caps", 1824, 138, "r", 27, SOFT, a * ap(t, t0 + 0.4), 1)
    lower, quart, higher, four = (T(w, -0.1) for w in ("Half a point lower", "about a quarter", "Half a point higher", "about four"))
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1728, 718, LINE, q, 20)
    LO, HI = 60e3, 165e3
    V = lambda v: 862 - (v - LO) / (HI - LO) * 560
    for v in (75e3, 100e3, 125e3, 150e3):
        line(c, 216, V(v), 1790, V(v), LINE, q, 1.5)
        txt(c, f"€{v / 1e3:.0f}k", 200, V(v) + 8, "r", 24, MUTED, q, 1)
    txt(c, "savings at 67", 130, 276, "r", 26, MUTED, q)
    bins, over = [count(e, LO, HI) for e in ENDS], [sum(v >= HI for v in e) for e in ENDS]
    S = 330 / max(max(b) for b in bins)
    ys = V(SAFE[-1])
    for j, k, s, s2 in ((1, 0, t0 + 0.2, t0 + 0.9), (0, 1, lower, quart), (2, 2, higher, four)):  # column, and which cap
        x = 236 + j * 524
        f = a * ap(t, s)
        line(c, x, V(LO), x, V(HI), MUTED, f, 2)
        for i, n in enumerate(bins[k]):
            e = io(P(t, s + 0.1 + i * 0.03, s + 0.8 + i * 0.03))
            halves(c, x + 4, S, n, V(LO + (i + 1) * BIN), V(LO + i * BIN), ys, e, a)
        g = a * ap(t, s2)
        share = D["ahead"][k] / 1000
        txt(c, f"{share:.0%}", x + 488, 356, "b", 92, TEAL, g, 1)
        txt(c, "end ahead", x + 488, 420, "r", 29, SOFT, g, 1)
        txt(c, f"cap {(3, 2.5, 3.5)[k]:g}% a month", x + 4, 916, "b", 36, WHITE, f)
    line(c, 216, ys, 1790, ys, PURPLE, q, 5, [16, 12])
    l = "interest every year"
    rect(c, 1790 - tw(l, "s", 27) - 20, ys + 10, tw(l, "s", 27) + 20, 38, PANEL, q)
    txt(c, l, 1780, ys + 39, "s", 27, PURPLE, q, 1)
    note(
        c,
        "delib ships only the cap of 3%, and notes that at these swings 2.5% would buy a cap somewhat above it. "
        f"Off the chart, above €165,000: {over[0]} markets at 3%, {over[2]} at 3.5%.",
        a * ap(t, higher),
    )


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    top(c, a * ap(t, t0 + 0.4), "Projection[1], result_cf()", "expected amounts for one contract sold, undiscounted")
    prem, fewer, leave, only, there, they, two, allin = (
        T(w, -0.1)
        for w in (
            "Premiums come",
            "fewer each",
            "as people leave",
            "Only about",
            "still there",
            "But they take",
            "two thirds",
            "all in the",
        )
    )
    CF, SUM = D["cf"], D["total_cf"]
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1130, 718, LINE, q, 20)
    X = X_(212, 1190, 0, NY)
    bw = X(1) - X(0)
    Z, K = 340, 0.0176
    for v in (-10e3, -20e3, -30e3):
        line(c, X(0), Z - v * K, X(NY), Z - v * K, LINE, q, 1.5)
        txt(c, f"−€{-v / 1e3:.0f}k", X(0) - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    txt(c, "0", X(0) - 14, Z + 8, "r", 23, MUTED, q, 1)
    line(c, X(0), Z, X(NY), Z, MUTED, q, 2)
    for i in range(NY):
        e = io(P(t, prem + i * 0.05, prem + 0.5 + i * 0.05))
        bar(c, X(i) + 3, bw - 6, Z, Z - CF["premiums"][i] * K * e, AMBER, a * (e > 0), 4)
        e = io(P(t, leave + i * 0.03, leave + 0.5 + i * 0.03))
        y = Z + 2
        for v, col in ((CF["claims_lapse"][i], PEACH), (CF["claims_death"][i], SKY), (CF["expenses"][i], GREY)):
            rect(c, X(i) + 3, y, bw - 6, v * K * e, col, a * (e > 0))
            y += v * K * e
        if CF["claims_maturity"][i]:
            e = io(P(t, they, two + 0.5))
            bar(c, X(i) + 3, bw - 6, y, y + CF["claims_maturity"][i] * K * e, TEAL, a * (e > 0), 6)
    txt(c, "premiums", X(0) + 4, Z - 62, "b", 34, AMBER, a * ap(t, prem + 0.5))
    x = X(0) + 4
    for l, col in (("to those who leave", PEACH), ("at death", SKY), ("costs", GREY)):
        g = a * ap(t, leave + 0.5)
        rect(c, x, Z + 62, 22, 22, col, g, 5)
        txt(c, l, x + 32, Z + 82, "s", 27, WHITE, g)
        x += tw(l, "s", 27) + 66
    g = a * ap(t, two)
    txt(c, eur(SUM["claims_maturity"]), X(25) + 14, 672, "b", 62, TEAL, g, 1)
    txt(c, "to those who are still there at 67", X(25) + 14, 738, "s", 30, WHITE, g, 1)
    txt(c, "all in the last month", X(25) + 14, 780, "r", 29, SOFT, a * ap(t, allin), 1)
    for g_ in (1, 10, 20, 27):
        txt(c, f"year {g_}" if g_ == 1 else str(g_), X(g_ - 0.5), 930, "r", 23, MUTED, q, 0.5)
    # who is left, and who gets the money
    f = a * ap(t, t0 + 0.3) * lerp(0.4, 1, ap(t, only))
    card(c, 1250, 228, 574, 718, mix(LINE, TEAL, ap(t, only)), f, 20)
    paid = SUM["claims_maturity"] + SUM["claims_lapse"] + SUM["claims_death"]
    who = (D["open"][-1], D["left"][-1], D["died"][-1])
    got = tuple(SUM[k] / paid for k in ("claims_maturity", "claims_lapse", "claims_death"))
    H0, yb, xa, xb, w = 560, 908, 1290, 1630, 154
    txt(c, "Contracts", xa + w / 2, 290, "b", 34, WHITE, f, 0.5)
    txt(c, "Money paid", xb + w / 2, 290, "b", 34, WHITE, f * lerp(0.4, 1, ap(t, they)), 0.5)
    txt(c, "to customers", xb + w / 2, 326, "r", 26, SOFT, f * lerp(0.4, 1, ap(t, they)), 0.5)
    ea, eb = io(P(t, only, there + 0.3)), io(P(t, they, two + 0.5))
    ya = yc = yb
    for u, v, col, l in zip(who, got, (TEAL, PEACH, SKY), ("still there", "leave early", "die")):
        ha, hb = u * H0, v * H0
        rect(c, xa, ya - ha, w, ha - 3, col, f * ea, 5)
        rect(c, xb, yc - hb, w, hb - 3, col, f * eb, 5)
        if eb > 0:
            p = skia.Path()
            p.moveTo(xa + w + 4, ya - ha)
            p.lineTo(lerp(xa + w + 4, xb - 4, eb), lerp(ya - ha, yc - hb, eb))
            p.lineTo(lerp(xa + w + 4, xb - 4, eb), lerp(ya - 3, yc - 3, eb))
            p.lineTo(xa + w + 4, ya - 3)
            p.close()
            c.drawPath(p, pt(col, f * 0.24))
        z = 38 if u > 0.1 else 27
        txt(c, f"{u:.1%}", xa + w / 2, ya - ha / 2 + z * 0.34, "b", z, INK, f * ea, 0.5)
        txt(c, f"{v:.1%}", xb + w / 2, yc - hb / 2 + z * 0.34, "b", z, INK, f * eb, 0.5)
        txt(c, l, (xa + w + xb) / 2, (ya - ha / 2 + yc - hb / 2) / 2 + 9, "s", 25, mix(col, WHITE, 0.35), f * P(eb, 0.5, 1), 0.5)
        ya, yc = ya - ha, yc - hb
    note(
        c,
        "The model ends at 67 and pays the savings out in one sum. What the insurer earns on them is not a cash flow of the contract, so it is not shown.",
        a * ap(t, two),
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
            ("Index_DE_S", "the model", "the model"),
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
    txt(c, "delib/products/indexpolice", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "leave"), ("The model", "model", "clocks"), ("The results", "life", "cash")],
)
