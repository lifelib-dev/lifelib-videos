"""Term Assurance explainer: the three shapes of the UK product, and the Term_UK_S model of uklib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold={"decreasing": 1.0, "income": 1.4, "claims": 0.3, "bills": 0.5, "cash": 0.6, "enough": 1.2})
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, blue what the policy pays, in all three shapes, red a death or an
# illness and what goes wrong, teal policies in force, pink lapses, purple an option, grey commission and expenses. The
# shapes are told apart by their outlines, never by colour.
D = film.data
N, SA, INC, PREM = D["n"], D["sa"], D["income"], D["premium"]  # 300 months, £150,000, £1,000 a month, £12 a month
AGE = D["age"][0]
BAL = D["balance"]  # what decreasing cover pays after k months
YR = dict(D["year"])
YR["cost"] = [a + b + e for a, b, e in zip(YR["comm"], YR["exp"], YR["cexp"])]
SHAPES = ("level", "decreasing", "income")
NAMES = ("Level", "Decreasing", "Family income")

gbp = lambda v, d=0: f"{'−' if v < 0 else ''}£{abs(v):,.{d}f}"
COVER, INCOME, PRICE = gbp(SA), gbp(INC), gbp(PREM)


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def dashbox(c, x, y, w, h, col, a, r=14, sw=3):
    if a > 0.004:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, [14, 11]))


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


def balance(m):
    """what decreasing cover pays after m months, between whole months too"""
    k = int(clamp(m, 0, N - 1e-6))
    return lerp(BAL[k], BAL[k + 1], clamp(m, 0, N) - k)


def outline(c, kind, x, y, w, h, a, p=1.0, col=BLUE, rows=5, blocks=0):
    """The sign of a shape, drawn from the left up to fraction p of the term: a block, a falling curve, or rows of
    monthly payments that start at a claim and all run to the end. `blocks` splits a row into that many payments."""
    if a < 0.004 or p <= 0:
        return
    if kind == "level":
        rect(c, x, y, w * p, h, col, a, h * 0.07)
    elif kind == "decreasing":
        k = max(2, int(48 * p))
        up = [(x + w * p * i / k, y + h * (1 - balance(N * p * i / k) / SA)) for i in range(k + 1)]
        area(c, up, [(x, y + h), (x + w * p, y + h)], col, a)
    else:
        g = h / (rows - 0.28)
        for j in range(rows):
            x0, e = x + w * j / rows, out(clamp(p * rows - j * 0.8))
            if not blocks:
                rect(c, x0, y + j * g, (x + w - x0) * e, g * 0.72, col, a, g * 0.2)
                continue
            b = w / blocks
            n = round((x + w - x0) / b)
            for i in range(n):
                if i < n * e:
                    rect(c, x + w - (n - i) * b + 2, y + j * g, b - 4, g * 0.72, col, a, 3)


def signs(c, i, a, t, t0):
    """the three shapes in the corner, with the one on screen lit"""
    for j, k in enumerate(SHAPES):
        f = a * ap(t, t0 + 0.2 + j * 0.06)
        x = 1514 + j * 110
        outline(c, k, x, 104, 90, 50, f * (1 if j == i else 0.55), 1, BLUE if j == i else DIM, 4)
        if j == i:
            rect(c, x, 166, 90, 5, AMBER, f, 2.5)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "United Kingdom", 104, 232 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Term", "Assurance")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 95, 424 + i * 194 + 30 * (1 - v), "b", 196, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 736 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uklib · Term_UK_S", 104, 814 + 20 * (1 - v), "m", 32, MUTED, a * v)
    x0, w, go = 1172, 652, T("it comes in", 0.35)
    for j, (k, n) in enumerate(zip(SHAPES, NAMES)):
        y = 166 + j * 268
        for i in range(25):  # the level premium under each shape, a cell for every year
            f = ap(t, T("term life", -0.1) + i * 0.05 + j * 0.15, 0.3)
            rect(c, x0 + i * w / 25 + 1.5, y + 170, w / 25 - 3, 13, AMBER, a * f, 3)
        s = go + j * 0.42
        outline(c, k, x0, y, w, 158, a * P(t, s, s + 0.15), io(P(t, s, s + 0.9)), BLUE, 6, 25)
        txt(c, n, x0, y - 18, "s", 34, WHITE, a * ap(t, s + 0.1))
        txt(
            c,
            ("one fixed sum", "falls with a mortgage", "paid every month")[j],
            x0 + w,
            y - 18,
            "r",
            28,
            SOFT,
            a * ap(t, s + 0.3),
            1,
        )
    txt(c, "one level premium", x0, 926, "s", 30, AMBER, a * ap(t, T("term life", 0.8)))


# the chart that the three shapes share: the age runs along the bottom, and what a claim pays goes up
GX, GW, GB, GH = 170, 950, 748, 430
AX = lambda m: GX + GW * m / N
AY = lambda v: GB - GH * v / SA


def ages(c, a, y):
    for g in range(35, 61, 5):
        txt(c, str(g), AX((g - 35) * 12), y, "r", 28, MUTED, a, 0.5)
    txt(c, "age", GX - 34, y, "r", 28, MUTED, a, 1)


def s_level(c, t, a, t0):
    T = lambda w, d=0: at("level", w, d)
    head(c, t, a, t0, "The first shape", "Level cover")
    signs(c, 0, a, t, t0)
    man, cov, die, pay, ill, year, same, either, ends, live, back, cash, ren = (
        T("Take a man"),
        T("covered for"),
        T("If he dies", -0.1),
        T("the policy pays", 0.25),
        T("If he falls", -0.1),
        T("with less", -0.1),
        T("it pays the same", 0.1),
        T("Either way", -0.1),
        T("and ends", -0.1),
        T("If he lives", -0.15),
        T("nothing comes", -0.1),
        T("There is no cash", -0.1),
        T("and usually", -0.1),
    )
    q = a * ap(t, t0 + 0.4)
    # the man walks along the cover three times: to a death at 50, to a diagnosis at 49, and to the end
    DIE, ILL = 180, 169
    first, second = [(die, 0), (pay - 0.1, DIE)], [(ill - 0.35, DIE), (ill, 0), (year - 0.05, ILL)]
    walk = month_at(t, first + second + [(live - 0.35, ILL), (live, 0), (back, N)])
    # he is out of sight while he goes back to the start
    away = sum(P(t, s - 0.4, s - 0.2) * (1 - P(t, s, s + 0.15)) for s in (ill, live))
    # once the policy has paid it is over, and the cover after that goes dark, up to the start of the next walk
    gone, again, stop = (pay, ill, AX(DIE)) if t < ill else (same, live, AX(ILL))
    over = P(t, gone + 0.1, gone + 0.5) * (1 - P(t, again - 0.4, again - 0.1))
    e = io(P(t, cov, T("twenty-five years", 0.9)))
    rect(c, AX(0), AY(SA), GW * e, GH, BLUE, a * 0.3)
    line(c, AX(0), AY(SA), AX(N * e), AY(SA), BLUE, a * P(e, 0, 0.05), 6)
    rect(c, stop, AY(SA) - 4, AX(N) - stop, GH + 4, (11, 24, 44), a * 0.8 * over)
    line(c, AX(0) - 8, GB + 2, AX(N) + 8, GB + 2, MUTED, q, 2)
    txt(c, COVER, AX(0) + 40, AY(SA) + 112, "b", 92, WHITE, a * ap(t, T("twenty-five years", 0.3)))
    txt(c, "whenever a claim comes", AX(0) + 44, AY(SA) + 162, "r", 32, SOFT, a * ap(t, T("twenty-five years", 0.5)))
    for i in range(25):
        x, w = AX(12 * i), GW / 25
        rect(c, x + 2, GB + 14, w - 4, 26, DIM, q * 0.35, 5)
        f = clamp((walk - 12 * i) / 12) if t > die else 0
        rect(c, x + 2, GB + 14, (w - 4) * f, 26, AMBER, a, 5)
    ages(c, q, GB + 82)
    txt(c, "premiums, every month", AX(0), GB + 132, "s", 29, AMBER, a * ap(t, die + 0.3))
    txt(c, "until a claim, or the end", AX(N), GB + 132, "r", 27, SOFT, a * ap(t, die + 0.3), 1)
    hit = P(t, pay, pay + 0.3) if t < ill - 0.2 else 0.5 * P(t, year, year + 0.3) if t < live - 0.2 else 0
    col = mix(WHITE, RED, hit) if t < live else mix(WHITE, TEAL, P(t, back, back + 0.3))
    dead = 1.0 if pay + 0.1 < t < ill - 0.2 else 0
    person(c, AX(walk), AY(SA) - 5, 66, col, a * ap(t, man - 0.1) * (1 - away), dead)
    f = a * ap(t, pay - 0.1) * (1 - P(t, ill - 0.4, ill - 0.1))
    line(c, AX(DIE), AY(SA), AX(DIE), GB, RED, f, 4)
    txt(c, "dies at 50", AX(DIE) + 42, AY(SA) - 26, "s", 30, RED, f)
    f = a * ap(t, year) * (1 - P(t, live - 0.4, live - 0.1))
    line(c, AX(ILL), AY(SA), AX(ILL), GB, RED, f, 4)
    txt(c, "falls ill at 49", AX(ILL) - 42, AY(SA) - 26, "s", 30, RED, f, 1)
    line(c, AX(DIE), AY(SA) - 50, AX(DIE), GB, WHITE, f * 0.8, 3, [4, 9])
    txt(c, "less than a year", AX(DIE) + 16, AY(SA) - 26, "r", 28, SOFT, f)
    f = a * ap(t, ends) * over
    txt(c, "the policy is over", (stop + AX(N)) / 2, (AY(SA) + GB) / 2 + 10, "s", 34, WHITE, f, 0.5)
    f = a * ap(t, back)
    rect(c, AX(N) - 3, AY(SA) - 3, 7, GH + 5, WHITE, f, 3)
    # the three endings
    for j, (n, l, tt, t1) in enumerate(
        (
            ("If he dies", ("at any time before 60",), die, pay),
            ("If he falls terminally ill", ("no cure, and less than", "12 months to live"), ill, same),
            ("If he lives to 60", (), live, back),
        )
    ):
        y = 226 + j * 244
        f = a * ap(t, t0 + 0.3 + j * 0.08) * lerp(0.42, 1, P(t, tt, tt + 0.3))
        card(c, 1190, y, 634, 224, (BLUE if j < 2 else SOFT) if t > t1 else LINE, f, 20)
        txt(c, n, 1224, y + 62, "s", 36, WHITE, f)
        wrap(c, l, 1224, y + 104, "r", 27, SOFT, f)
        e = ap(t, t1, 0.5)
        if j < 2:
            hot = 0.45 * math.sin(math.pi * P(t, either, either + 0.9))
            rect(c, 1562, y + 92 + 104 * (1 - e), 232, 104 * e, mix(BLUE, WHITE, hot), a, 14)
            txt(c, COVER, 1678, y + 160, "b", 45, INK, a * P(e, 0.6, 1), 0.5)
            if j:
                txt(c, "early, at no extra cost", 1224, y + 190, "s", 27, BLUE, a * ap(t, same + 0.3))
        else:
            dashbox(c, 1614, y + 92, 180, 104, SOFT, a * e)
            txt(c, "£0", 1704, y + 162, "b", 50, WHITE, a * e, 0.5)
            for i, (s, tc) in enumerate((("no cash value", cash), ("as a rule, no renewal", ren))):
                g = a * ap(t, tc)
                cross(c, 1238, y + 116 + i * 48, 9, MUTED, g, 1, 4)
                txt(c, s, 1266, y + 126 + i * 48, "r", 29, SOFT, g)


def house(c, x, base, s, owed, a):
    """a house of width s on `base`, filled up to the part that is still owed"""
    hb, hr = s * 0.58, s * 0.4  # the walls and the roof
    p = skia.Path()
    p.moveTo(x - s * 0.5, base)
    p.lineTo(x - s * 0.5, base - hb)
    p.lineTo(x - s * 0.62, base - hb)
    p.lineTo(x, base - hb - hr)
    p.lineTo(x + s * 0.62, base - hb)
    p.lineTo(x + s * 0.5, base - hb)
    p.lineTo(x + s * 0.5, base)
    p.close()
    c.drawPath(p, pt(INK, a * 0.8))
    c.save()
    c.clipPath(p, True)
    h = (hb + hr) * owed
    rect(c, x - s, base - h, 2 * s, h + 4, BLUE, a * 0.92)
    c.restore()
    c.drawPath(p, pt(SOFT, a, 6, True))
    for dx in (-0.27, 0.27):
        rect(c, x + dx * s - s * 0.1, base - hb * 0.82, s * 0.2, s * 0.19, INK, a * 0.85, 4)
    rect(c, x - s * 0.1, base - hb * 0.6, s * 0.2, hb * 0.6, INK, a * 0.85, 4)


def s_decreasing(c, t, a, t0):
    T = lambda w, d=0: at("decreasing", w, d)
    head(c, t, a, t0, "The second shape", "Decreasing cover")
    signs(c, 1, a, t, t0)
    mort, shr, six, five, fift, paid, none, more, short = (
        T("for a mortgage", -0.1),
        T("The cover shrinks"),
        T("here, one", -0.1),
        T("After five", -0.1),
        T("After fifteen", -0.1),
        T("And once", -0.1),
        T("there is nothing"),
        T("But if", -0.1),
        T("the cover can", -0.1),
    )
    q = a * ap(t, t0 + 0.1)
    bend = io(P(t, shr, shr + 1.6))
    top = lambda m: lerp(SA, balance(m), bend)
    pts = [(AX(m), AY(top(m))) for m in range(0, N + 1, 3)]
    area(c, pts, [(AX(0), GB), (AX(N), GB)], BLUE, q * 0.3)
    poly(c, pts, BLUE, q, 6)
    line(c, AX(0) - 8, GB + 2, AX(N) + 8, GB + 2, MUTED, q, 2)
    for i in range(25):
        rect(c, AX(12 * i) + 2, GB + 14, GW / 25 - 4, 26, AMBER, q, 5)
    ages(c, q, GB + 82)
    txt(c, "the premium stays level", AX(0), GB + 132, "s", 29, AMBER, a * ap(t, shr + 0.6))
    # he walks down the curve: 5 years, 15 years, the end
    m = month_at(
        t, [(five - 0.3, 0), (five + 1.0, 60), (fift - 0.2, 60), (fift + 1.0, 180), (paid + 0.1, 180), (none + 0.2, N)]
    )
    v = top(m)
    person(c, AX(m), AY(v) - 6, 66, mix(WHITE, TEAL, P(t, none, none + 0.3)), q)
    # the values he has passed stay on the curve
    for k, tt, s in ((60, five + 0.9, "after 5 years"), (180, fift + 0.9, "after 15 years")):
        f = a * ap(t, tt)
        line(c, AX(k), AY(BAL[k]), AX(k), GB, WHITE, f * 0.55, 3, [4, 9])
        circ(c, AX(k), AY(BAL[k]), 9, WHITE, f)
        txt(c, gbp(BAL[k]), AX(k) + 16, GB - 72, "b", 44, WHITE, f)
        txt(c, s, AX(k) + 18, GB - 34, "r", 27, SOFT, f)
    f = a * ap(t, none + 0.1)
    circ(c, AX(N), GB, 9, WHITE, f)
    # the house, and what is still owed on it
    hx = 1507
    f = a * ap(t, mort)
    card(c, 1190, 226, 634, 468, LINE, f, 20)
    txt(c, "The mortgage", 1224, 284, "s", 34, WHITE, f)
    txt(c, f"a repayment loan of {COVER}", 1224, 324, "r", 28, SOFT, f)
    house(c, hx, 586, 236, v / SA if bend else 1, f)
    txt(c, f"{gbp(round(v))} still owed", hx, 656, "b", 44, WHITE, f * (1 - P(t, none + 0.1, none + 0.25)), 0.5)
    txt(c, "paid off", hx, 656, "b", 44, TEAL, a * P(t, none + 0.25, none + 0.5), 0.5)
    # the rate is fixed when the policy is sold
    f = a * ap(t, six)
    hot = P(t, more, more + 0.4)
    card(c, 1190, 714, 634, 230, mix(LINE, RED, hot), f, 20)
    txt(c, f"{D['sched']:.0%}", 1224, 816, "b", 88, WHITE, f)
    txt(c, "the interest rate of the cover,", 1376, 778, "r", 29, SOFT, f)
    txt(c, "fixed when the policy is sold", 1376, 816, "r", 29, SOFT, f)
    f = a * ap(t, more)
    loan = [(AX(m), AY(D["loan8"][m])) for m in range(0, N + 1, 3)]
    e = io(P(t, more, more + 1.3))
    k = max(2, int(len(loan) * e))
    area(c, loan[:k], pts[:k], RED, f * 0.55)
    poly(c, loan, RED, f, 4, e, [12, 9])
    txt(c, "a loan at 8%", AX(212), AY(D["loan8"][200]) - 16, "s", 32, RED, a * ap(t, more + 0.9))
    txt(c, "the 8% loan is this video’s example, not uklib’s", AX(N), GB + 132, "r", 25, LIME, a * ap(t, more + 0.9), 1)
    f = a * ap(t, short)
    txt(c, f"At 8%, {gbp(D['loan8'][180])} is owed after 15 years:", 1224, 872, "r", 28, WHITE, f)
    txt(c, f"{gbp(D['loan8'][180] - BAL[180])} more than the cover pays", 1224, 912, "s", 28, RED, f)


def s_income(c, t, a, t0):
    T = lambda w, d=0: at("income", w, d)
    head(c, t, a, t0, "The third shape", "Family income benefit")
    signs(c, 2, a, t, t0)
    q = a * ap(t, t0 + 0.15)
    thou, claim, first, fifty, last = (
        T("It pays", -0.1),
        T("from the claim", -0.1),
        T("If he dies", -0.1),
        T("At fifty", -0.1),
        T("In the last", -0.1),
    )
    Y0, G, BH = 250, 23.2, 15
    deaths = [12 * j for j in range(25)] + [N - 1]
    picks = {0: first, 15: fifty, 25: last}
    line(c, AX(N) + 4, Y0 - 12, AX(N) + 4, Y0 + 26 * G + 4, SOFT, q, 3)
    for j, k in enumerate(deaths):
        y = Y0 + j * G
        on = P(t, picks[j], picks[j] + 0.3) if j in picks else 0
        s = t0 + 0.4 + j * 0.05
        e = io(P(t, s, s + 0.9))
        line(c, AX(0), y + BH / 2, AX(k * e), y + BH / 2, AMBER, a * P(e, 0, 0.05) * lerp(0.4, 1, on), 3)
        f = a * P(e, 0.9, 1)
        s = thou + 0.1 + j * 0.05
        e = io(P(t, s, s + 0.8))
        rect(c, AX(k), y, max(3, (AX(N) - AX(k)) * e), BH, BLUE, a * P(e, 0, 0.05) * lerp(0.36, 1, on), 2)
        if on and k < N - 1:  # one block for each payment
            for i in range(k + 1, N):
                rect(c, AX(i) - 0.6, y, 1.2, BH, INK, a * on * 0.75)
        circ(c, AX(k), y + BH / 2, lerp(4, 10, on), RED, f * lerp(0.7, 1, on))
    ages(c, q, Y0 + 26 * G + 44)
    txt(c, "premiums until he dies,", AX(0), Y0 + 26 * G + 94, "s", 29, AMBER, a * ap(t, t0 + 0.8))
    txt(c, "then an income to the end of the term", AX(N), Y0 + 26 * G + 94, "s", 29, BLUE, a * ap(t, claim), 1)
    f = a * ap(t, thou)
    txt(c, INCOME, 1190, 312, "b", 108, BLUE, f)
    txt(c, "a month", 1190 + tw(INCOME, "b", 108) + 24, 312, "s", 46, WHITE, f)
    txt(c, "from the claim to the end of the term", 1194, 362, "r", 32, SOFT, a * ap(t, claim))
    for j, (k, l) in enumerate(((0, "Dies in the first month"), (15, "Dies at 50"), (25, "Dies in the last month"))):
        y, tt, n = 404 + j * 158, picks[k], N - deaths[k]
        f = a * ap(t, tt)
        yr = Y0 + k * G + BH / 2
        poly(c, [(AX(N) + 10, yr), (1156, yr), (1168, y + 70), (1190, y + 70)], SOFT, f * 0.8, 2)
        card(c, 1190, y, 634, 140, BLUE, f, 18)
        txt(c, l, 1222, y + 52, "s", 30, RED, f)
        txt(c, f"{n} payment{'s' if n > 1 else ''}", 1222, y + 106, "b", 46, WHITE, f)
        txt(c, gbp(n * INC), 1794, y + 106, "b", 46, BLUE, f, 1)
    f = a * ap(t, last + 0.4)
    wrap(
        c,
        ("The family can also take it as one sum,", "which is smaller because it is paid early."),
        1192,
        906,
        "r",
        27,
        SOFT,
        f,
    )


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "The price", "What does it cost?")
    gua, ask, pub, quo, round_, twelve, each, enough = (
        T("guaranteed"),
        T("But what", -0.1),
        T("UK insurers", -0.1),
        T("every price", -0.1),
        T("So lifelib's", -0.1),
        T("twelve pounds", -0.1),
        T("for each", -0.1),
        T("Is that", -0.1),
    )
    for j, (k, n) in enumerate(zip(SHAPES, NAMES)):
        x, f = 96 + j * 588, a * ap(t, t0 + 0.2 + j * 0.12)
        card(c, x, 226, 552, 286, mix(LINE, AMBER, P(t, each + j * 0.15, each + 0.3 + j * 0.15)), f, 20)
        txt(c, n, x + 32, 280, "s", 34, WHITE, f)
        outline(c, k, x + 32, 306, 488, 104, f * 0.9, io(P(t, t0 + 0.3 + j * 0.12, t0 + 1.2 + j * 0.12)), BLUE, 5, 25)
        for i in range(25):
            g = ap(t, t0 + 0.6 + i * 0.05, 0.25)
            rect(c, x + 32 + i * 488 / 25 + 1.5, 422, 488 / 25 - 3, 14, AMBER, a * g, 3)
        g = ap(t, gua) * (1 - P(t, twelve - 0.1, twelve + 0.1))
        lock(c, x + 43, 479, 20, AMBER, a * g)
        txt(c, "level, and guaranteed to the end", x + 66, 486, "s", 28, AMBER, a * g)
        g = a * ap(t, twelve + j * 0.15)
        txt(c, gbp(PREM, 2), x + 32, 492, "b", 44, AMBER, g)
        txt(c, "a month", x + 32 + tw(gbp(PREM, 2), "b", 44) + 14, 491, "s", 29, WHITE, g)
    # a quote, and not a price list
    f = a * ap(t, ask)
    card(c, 96, 540, 1140, 406, LINE, f, 20)
    no = P(t, pub + 0.3, pub + 0.9)
    txt(c, "A list of rates", 136, 604, "s", 36, mix(WHITE, MUTED, no), f)
    for i in range(5):
        for j in range(3):
            g = f * ap(t, ask + 0.1 + (i + j) * 0.06) * lerp(1, 0.45, no)
            rect(c, 136 + j * 104, 634 + i * 50, 92, 36, DIM if j else MUTED, g, 6)
            txt(c, "£" if j else str(30 + 5 * i), 182 + j * 104, 661 + i * 50, "s", 24, AMBER if j else INK, g, 0.5)
    cross(c, 288, 748, 74, RED, f, P(t, pub + 0.3, pub + 1.0), 13)
    txt(c, "not published", 288, 918, "s", 30, RED, a * ap(t, pub + 0.9), 0.5)
    f = a * ap(t, quo)
    line(c, 490, 580, 490, 906, LINE, f, 2)
    txt(c, "A quote", 530, 604, "s", 36, WHITE, f)
    for i, s in enumerate(("Age", "Smoking", "Health", "Occupation", "Cover", "Term")):
        g = a * ap(t, quo + 0.15 + i * 0.1)
        x, y = 530 + i % 2 * 230, 634 + i // 2 * 76
        card(c, x, y, 218, 60, LINE, g, 12, INK)
        check(c, x + 32, y + 31, 9, TEAL, g, P(t, quo + 0.3 + i * 0.1, quo + 0.6 + i * 0.1), 4)
        txt(c, s, x + 58, y + 40, "r", 27, WHITE, g)
    g = a * ap(t, quo + 0.8)
    arrow(c, 998, 740, 1042, 740, SOFT, g, 4)
    txt(c, "£ ?", 1062, 764, "b", 78, AMBER, g)
    txt(c, "one price, for one person", 532, 900, "r", 28, SOFT, g)
    # the round figure
    f = a * ap(t, round_)
    card(c, 1272, 540, 552, 406, AMBER, f, 20)
    txt(c, "lifelib’s sample policies", 1308, 604, "s", 34, WHITE, f)
    g = a * ap(t, twelve)
    txt(c, PRICE, 1304, 744, "b", 132, AMBER, g)
    txt(c, "a month", 1304 + tw(PRICE, "b", 132) + 20, 742, "s", 42, WHITE, g)
    txt(c, "a round figure, not a market price", 1308, 794, "r", 29, SOFT, a * ap(t, T("a round figure", -0.1)))
    u = ap(t, enough, 0.4)
    txt(c, "Is that enough?", 1306, 896 + 14 * (1 - u), "b", 60, WHITE, a * u)


CSVS = [
    ("model_point_table", "who is insured, and for what"),
    ("mort_table", "chance of dying, by age"),
    ("lapse_table", "how many lapse, by policy year"),
    ("select_factor_table", "lower rates after a health check"),
]
OPTION = (
    "one fixed sum",
    "falls with a loan",
    "paid every month",
    "or as one lump sum",
    "rises with inflation",
    "a second life",
    "waiver of premium",
    "five years in force",
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Term_UK_S")
    sp, da, pj, mo, eight, opt = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("Projection takes", -0.1),
        T("and projects"),
        T("Eight sample", -0.1),
        T("and options", -0.1),
    )
    pill(c, 484, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.72, 1, P(t, da + 0.25 + i * 0.12, da + 0.55 + i * 0.12))
        y = 312 + i * 136
        card(c, 96, y, 404, 106, LINE, f, 12, INK)
        txt(c, n + ".csv", 118, y + 46, "m", 25, WHITE, f)
        txt(c, l, 118, y + 82, "r", 24, MUTED, f)
        path = [(502, y + 53), (540, y + 53), (590, 569)]
        pipe(c, path, t + i * 0.13, AMBER, f * 0.9 * P(t, da + 0.25, da + 0.6), 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.72, 1, P(t, sp, sp + 0.4))
    card(c, 590, 469, 226, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 703, 553, "b", 48, WHITE, f, 0.5)
    txt(c, "reads them once", 703, 607, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.72, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(816, 569), (872, 569)], t, AMBER, f * h, 2, 0.9, 6)
    card(c, 872, 469, 248, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 996, 553, "b", 44, WHITE, f, 0.5)
    txt(c, "[point_id]", 996, 607, "m", 27, TEAL, f * h, 0.5)
    # the eight sample policies
    f = a * ap(t, pj + 0.5)
    pipe(c, [(1120, 569), (1166, 569)], t, TEAL, f, 2, 0.9, 6)
    for i, mp in enumerate(D["mp"]):
        s = pj + 0.6 if i == 0 else eight + i * 0.09
        f = a * ap(t, s)
        x, y = 1170 + i % 2 * 334, 226 + i // 2 * 182
        rect(c, x + 1, y + 1, 318, 168, LINE, a * ap(t, t0 + 0.9 + i * 0.05) * 0.55 * (1 - P(t, s, s + 0.4)), 12, 2)
        me = i == 0
        hot = P(t, mo, mo + 0.3) * (1 - P(t, eight, eight + 0.4)) if me else 0
        card(c, x, y, 320, 170, mix(LINE, TEAL, 1 if me else 0.35), f, 12, mix(PANEL, TEAL, 0.14 * hot), 3 if me else 2)
        txt(c, f"[{i + 1}]", x + 18, y + 40, "M", 26, WHITE, f)
        fib = mp["shape"] == "fib"
        txt(c, f"{INCOME} a month" if fib else gbp(mp["sum_assured"]), x + 302, y + 40, "b", 27, BLUE, f, 1)
        outline(c, "income" if fib else mp["shape"], x + 20, y + 60, 76, 54, f, 1, BLUE, 4)
        who = {"M": "man", "F": "woman"}[mp["sex"]]
        txt(c, f"{who}, {mp['age_at_entry']}", x + 114, y + 84, "r", 23, SOFT, f)
        txt(
            c,
            f"{'smoker, ' if mp['smoker'] == 'S' else ''}{mp['policy_term']} years",
            x + 114,
            y + 114,
            "r",
            23,
            SOFT,
            f,
        )
        u = P(t, opt, opt + 0.3) if i > 3 else 0
        txt(c, OPTION[i], x + 20, y + 151, "s", 24, mix(SOFT, PURPLE, u), f)


STEP = [
    ("premiums(0)", "one month’s premium", D["prem"][0], AMBER, "The premium comes", 2),
    ("expenses(0)", "150 to set up, and 2.50 a month to run", -D["exp"][0], MUTED, "Setting up", 2),
    ("commissions(0)", "150% of twelve premiums", -D["comm"][0], MUTED, "Commission", 2),
    ("claims(0)", "0.004584% that month × 150,000", -D["claim"][0], BLUE, "Then the claims", 2),
    ("pols_lapse(0)", "10% a year is 0.87% a month", D["lapsed"][0], PINK, "Last come", 6),
    ("pols_if(1)", "still in force, into the next month", D["pif"][1], TEAL, "And about ninety", 6),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 0", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    won = on[:3] + [T("it comes to", 0.2)]  # when a step's money is added up
    for i, (n, l, v, col, _, dp) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 5 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 121
        card(c, 96, y, 1020, 106, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 146, y + 53, 23, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 146, y + 63, "s", 28, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 194, y + 47, "M", 29, WHITE, f)
        u = (
            P(t, T("One rate", -0.1), T("One rate", 0.2)) * (1 - P(t, T("Times a", -0.1), T("Times a", 0.2)))
            if i == 3
            else 0
        )
        txt(c, l, 194, y + 83, "r", 25, SOFT, f * (1 - u))
        if u:
            txt(c, "one rate for death and terminal illness", 194, y + 83, "s", 25, WHITE, f * u)
        s = f"{'−' if v < 0 else ''}{abs(v):,.{dp}f}"
        txt(c, s, 1086, y + 69, "b", 46, SOFT if col == MUTED else col, f * (ap(t, won[i]) if i == 3 else h), 1)
    # the money of the month as a waterfall, one bar for each of the first four steps, then the total
    X, w, z, k = lambda j: 1236 + j * 122, 100, 322, 1.19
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
    s = T("that month. Last", 0.3)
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
        "In pounds, for one policy. The net includes 0.01 for handling claims.",
        96,
        978,
        "r",
        22,
        MUTED,
        a * ap(t, s),
    )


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
CLAIMS = sorted(m for m, w in FATE.values() if w == "dead")  # the months of the twenty claims
GONE = {w: [0] * (N + 2) for w in ("lapse", "dead")}  # how many have left in each way by the start of month k
for m_, w_ in FATE.values():
    if w_ in GONE:
        GONE[w_][m_ + 1] += 1
for g_ in GONE.values():
    for i_ in range(1, N + 2):
        g_[i_] += g_[i_ - 1]


def s_claims(c, t, a, t0):
    T = lambda w, d=0: at("claims", w, d)
    head(c, t, a, t0, "The model", "Only the claims differ")
    dec, inc, cnt, adds = (
        T("Decreasing cover", -0.1),
        T("For the income", -0.1),
        T("a second count", -0.1),
        T("Every death", -0.1),
    )
    only = T("only the claims", -0.1)
    m = month_at(t, [(only, 0), (only + 0.1, 0), (dec + 1.9, 180), (adds - 0.1, 180), (T("the term ends", 0.5), N - 1)])
    k = int(m)
    txt(c, f"t = {k}", 1824, 146, "M", 46, WHITE, a * ap(t, only), 1)
    txt(c, "month by month, side by side", 1824, 96, "r", 27, MUTED, a * ap(t, only), 1)
    CW, CH = 488, 250
    for j, (n, pid) in enumerate(zip(NAMES, (1, 2, 3))):
        x = 96 + j * 588
        f = a * ap(t, t0 + 0.25 + j * 0.1)
        hot = [
            P(t, only, only + 0.3) * (1 - P(t, dec, dec + 0.3)),
            P(t, dec, dec + 0.3) * (1 - P(t, inc, inc + 0.3)),
            P(t, inc, inc + 0.3),
        ][j]
        card(c, x, 226, 552, 718, mix(LINE, BLUE, hot), f, 20)
        txt(c, n, x + 32, 284, "b", 42, WHITE, f)
        txt(c, f"Projection[{pid}]", x + 520, 282, "m", 24, MUTED, f, 1)
        gx, gb = x + 32, 592
        X = lambda v: gx + CW * v / N
        line(c, gx, gb + 2, gx + CW, gb + 2, MUTED, f, 2)
        for g in (35, 60):
            txt(c, str(g), X((g - 35) * 12), gb + 36, "r", 24, MUTED, f, 0 if g == 35 else 1)
        if j < 2:
            top = [(X(v), gb - CH * (1 if j == 0 else BAL[v] / SA)) for v in range(0, N + 1, 4)]
            area(c, top, [(X(0), gb), (X(N), gb)], BLUE, f * 0.16)
            done = top[: int(m / 4) + 1] + [(X(m), gb - CH * (1 if j == 0 else balance(m) / SA))]
            area(c, done, [(X(0), gb), (X(m), gb)], BLUE, f * 0.34)
            poly(c, top, BLUE, f, 4)
            yy = gb - CH * (1 if j == 0 else balance(m) / SA)
            line(c, X(m), yy, X(m), gb, WHITE, f, 3)
            circ(c, X(m), yy, 10, WHITE, f)
        else:
            row = CH / 20
            for i, d in enumerate(CLAIMS):  # every claim adds an income, and it runs to the end of the term
                on = clamp((m - d) * 0.5)
                y = gb - (i + 1) * row
                rect(c, X(d), y + 1.5, X(N) - X(d), row - 3, BLUE, f * 0.12 * (1 - on), 2)
                if on:
                    rect(c, X(d), y + 1.5, max(3, X(max(m, d)) - X(d)), row - 3, BLUE, f * 0.95, 2)
                    rect(c, X(m), y + 1.5, X(N) - X(m), row - 3, BLUE, f * 0.3, 2)
                    circ(c, X(d), y + row / 2, 5.5, RED, f)
            line(c, X(m), gb - CH, X(m), gb, WHITE, f, 3)
        # what a claim in this month pays, and how the model adds the claims up
        v = (
            (gbp(SA), "for every claim"),
            (gbp(round(BAL[k])), "for a claim this month"),
            (str(sum(d <= k for d in CLAIMS)), "incomes in payment, of 1,000 policies"),
        )[j]
        g = f * (1 if j < 2 else ap(t, cnt - 0.2))
        txt(c, v[0], gx, 714, "b", 72, BLUE if j < 2 else WHITE, g)
        txt(c, v[1], gx, 756, "r", 27, SOFT, g)
        rect(c, gx, 788, CW, 130, INK, f, 12)
        lit = lambda w: P(t, w, w + 0.3)
        dead = [("= pols_death(t)", 0, BLUE)]
        code = (
            (dead, [("* ", 0, BLUE), ("sum_assured()", lit(only), BLUE)]),
            (dead, [("* ", 0, BLUE), ("benefit_sched(t)", lit(dec), BLUE)]),
            (
                [("= (", 0, BLUE), ("fib_cum(t)", lit(cnt), BLUE), (" + ", 0, BLUE), ("pols_death(t)", lit(adds), RED)]
                + [(")", 0, BLUE)],
                [("* fib_income()", 0, BLUE)],
            ),
        )[j]
        for i, row in enumerate(([("claims(t)", 0, BLUE)], *code)):
            xx = gx + 20
            for w, h, col in row:
                txt(c, w, xx, 826 + i * 35, "M" if h > 0.5 else "m", 24, mix(SOFT, col, h), f)
                xx += tw(w, "m", 24)
    txt(
        c,
        "Each row is one income, from its claim to the end of the term.",
        1824,
        978,
        "r",
        22,
        MUTED,
        a * ap(t, cnt),
        1,
    )


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Three hundred months, then nothing")
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1, no = T("And so it goes", 0.1), T("Then the cover", -0.1), T("No renewal", -0.1)
    run = N - 6
    s = run * io(P(t, s0, s1)) ** 1.5
    last = min(N - 1, int(s) + 7) if t > s0 else 0
    cols = [
        ("t", 166, WHITE),
        ("age", 248, SOFT),
        ("in force", 412, TEAL),
        ("claims", 576, BLUE),
        ("lapses", 740, PINK),
        ("run out", 904, SOFT),
        ("next month", 1076, TEAL),
        ("cash flow", 1252, WHITE),
    ]
    card(c, 96, 226, 1182, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1262, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1182, 630))
    hi = ap(t, s1 + 0.3)
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == 0 else ap(t, T("The next month") + 0.1 + min(i - 1, 5) * 0.22))
        nxt = D["pif"][i + 1] if i + 1 < N else 0
        end = i == N - 1
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1166, RH, (28, 44, 70), vis * 0.5, 8)
        if end:
            rect(c, 104, y - 50, 1166, RH, WHITE, a * hi * 0.12, 8)
            rect(c, 105, y - 49, 1164, RH - 2, WHITE, a * hi, 8, 3)
        row = (
            str(i),
            str(D["age"][i]),
            f"{D['pif'][i]:.6f}",
            f"{D['dead'][i]:.6f}",
            f"{D['lapsed'][i]:.6f}",
            f"{D['over']:.6f}" if end else "0",
            f"{nxt:.6f}" if nxt else "0",
            f"{D['net'][i]:,.2f}".replace("-", "−"),
        )
        for (n, x, col), v in zip(cols, row):
            b = end and n in ("run out", "next month")
            txt(c, v, x, y, "M" if b or n == "next month" else "m", 25, WHITE if b else col, vis, 1)
    y = Y + (N - s) * RH + 52
    if y < 1000:
        hatch(c, 104, y - 46, 1166, 220, MUTED, q * 0.8)
        txt(c, "nothing after this", 687, y + 20, "s", 30, WHITE, a * hi, 0.5)
    c.restore()
    # the in-force count, up to the last month in the table
    X0, X1, Y0, Y1 = 1384, 1804, 876, 470
    X = lambda m: X0 + m / N * (X1 - X0)
    yy = lambda v: Y0 - v * (Y0 - Y1)
    line(c, X0, Y0, X1 + 10, Y0, MUTED, q, 2)
    line(c, X0, Y1 - 10, X0, Y0, MUTED, q, 2)
    for v in (0.5, 1):
        line(c, X0, yy(v), X1, yy(v), LINE, q, 1.5)
        txt(c, f"{v:.0%}", X0 - 14, yy(v) + 8, "r", 24, MUTED, q, 1)
    k = N if t > s1 + 0.2 else last
    idx = sorted(set(range(0, min(k, N - 1) + 1, 4)) | {min(k, N - 1)})
    pts = [(X(m), yy(D["pif"][m])) for m in idx]
    area(c, pts, [(x, Y0) for x, _ in pts], TEAL, q * 0.22)
    poly(c, pts, TEAL, q, 5)
    e = io(P(t, s1 + 0.2, s1 + 0.7))
    if e:
        poly(c, [(X(N), yy(D["over"])), (X(N), Y0)], WHITE, a, 7, e)
        txt(c, "29%", X(N) + 4, yy(D["over"]) - 52, "b", 38, WHITE, a * e, 1)
    else:
        circ(c, *pts[-1], 9, TEAL, q)
    for g in (35, 45, 55):
        txt(c, str(g), X((g - 35) * 12), Y0 + 38, "r", 24, MUTED, q, 0.5)
    txt(c, "60", X(N), Y0 + 38, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 34, Y0 + 38, "r", 24, MUTED, q, 1)
    txt(c, "In force", X(60), yy(0.84), "s", 28, TEAL, q)
    f = a * ap(t, T("three hundred"))
    txt(c, "300 months", 1824, 318, "b", 72, TEAL, f, 1)
    f = a * ap(t, no)
    txt(c, "no renewal, and no final payment", 1824, 372, "r", 32, SOFT, f, 1)


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    go, lap, end, stop, fin_ = (
        T("all sold"),
        T("Almost seven", -0.1),
        T("Two hundred", -0.1),
        T("and simply", 0.1),
        T("Only about", -0.1),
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
    txt(c, "Policies in force, by age", X(60), Y(0.84), "s", 28, TEAL, q)


def s_bills(c, t, a, t0):
    T = lambda w, d=0: at("bills", w, d)
    head(c, t, a, t0, "The results", "Same claims, three bills")
    same, lev, dec, tot, inc, stop = (
        T("are the same", -0.3),
        T("With level", -0.1),
        T("With decreasing", -0.1),
        T("in total", -0.1),
        T("And the incomes", -0.1),
        T("until they all", 0.2),
    )
    txt(c, "a thousand policies, all sold on the same day", 1824, 146, "r", 30, SOFT, a * ap(t, t0 + 0.4), 1)
    per = [sum(D[k]) / sum(D["dead"]) for k in ("claim", "claim2", "claim3")]
    GB_, GH_, TOP = 700, 356, 250  # thousand pounds a year
    for j, (n, key, tt, t2) in enumerate(
        zip(NAMES, ("claim", "claim2", "claim3"), (lev, dec, inc), (T("over the years", 0.3), tot, stop))
    ):
        x = 96 + j * 588
        f = a * ap(t, t0 + 0.25 + j * 0.1) * lerp(0.75, 1, P(t, tt, tt + 0.3))
        card(c, x, 226, 552, 718, mix(LINE, BLUE, P(t, tt, tt + 0.3)), f, 20)
        txt(c, n, x + 32, 284, "b", 42, WHITE, f)
        outline(c, SHAPES[j], x + 424, 246, 96, 50, f, 1, BLUE, 4)
        gx, gw = x + 86, 434
        bw = gw / 25
        yy = lambda v: GB_ - v / TOP * GH_
        for v in (100, 200):
            line(c, gx, yy(v), gx + gw, yy(v), LINE, f, 1.5)
            txt(c, f"£{v}k", gx - 12, yy(v) + 8, "r", 22, MUTED, f, 1)
        line(c, gx, GB_ + 1, gx + gw, GB_ + 1, MUTED, f, 2)
        for d in CLAIMS:  # the same claims, at the same ages, under all three
            w = same + d * 0.003  # a wave along all three rows at once
            z = 5.5 + 5 * math.sin(math.pi * P(t, w, w + 0.6))
            circ(c, gx + gw * (d + 0.5) / N, GB_ + 20, z, RED, a * ap(t, t0 + 0.7 + d * 0.002))
        for i in range(25):
            e = out(P(t, tt + 0.25 + i * 0.07, tt + 0.75 + i * 0.07))
            v = YR[key][i]  # pounds a year for one policy sold, which is thousands for a thousand of them
            h = (GB_ - yy(v)) * e
            rect(c, gx + i * bw + 1.2, GB_ - h, bw - 2.4, h, BLUE, a, 3)
        for g in (35, 60):
            txt(c, str(g), gx + gw * (g - 35) / 25, GB_ + 62, "r", 24, MUTED, f, 0 if g == 35 else 1)
        txt(c, "the twenty claims, by age", gx + gw / 2, GB_ + 62, "s", 24, RED, a * ap(t, t0 + 0.9), 0.5)
        if j == 2:
            e = ap(t, stop + 0.3)
            line(c, gx + gw + 3, GB_, gx + gw + 3, GB_ - (GB_ - yy(TOP)) * e, WHITE, a * e, 5)
        e = a * ap(t, t2)
        txt(c, f"£{sum(D[key]) / 1000:.2f} million", x + 32, 858, "b", 58, BLUE, e)
        s = f"{COVER} a claim" if j == 0 else f"{gbp(round(per[j], -2))} a claim, on average"
        txt(c, s, x + 34, 906, "r", 29, SOFT, e)
    txt(c, "Each bar is what the insurer pays in a year.", 96, 978, "r", 22, MUTED, a * ap(t, lev))


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z, K = 200, 64.9, 442, 1.02
    X = lambda i: X0 + i * BW
    one, setup, three, five, no = (
        T("The first year", -0.1),
        T("set-up costs", -0.1),
        T("For the next", -0.1),
        T("But from year", -0.1),
        T("So no", -0.1),
    )
    f = a * ap(t, three) * (1 - P(t, five, five + 0.4) * 0.6)
    rect(c, X(1), 244, 3 * BW, 486, TEAL, f * 0.13, 6)
    f = a * ap(t, five)
    rect(c, X(4), 244, 21 * BW, 486, RED, f * 0.1, 6)
    for v in (100, -100, -200, -300, -400):
        # the gridlines stop where the notes and the total stand, below the bars of the later years
        x1 = X(1) + 8 if v < -260 else X(25)
        line(c, X0, Z - v * K, x1, Z - v * K, LINE, q, 1.2)
        txt(c, gbp(v), X0 - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    line(c, X0, Z, X(25), Z, MUTED, q, 2)
    show = lambda i: one + 0.1 if i == 0 else three + 0.1 + (i - 1) * 0.35 if i < 4 else five + 0.1 + (i - 4) * 0.09
    for i in range(25):
        g = lambda d: out(P(t, show(i) + d, show(i) + d + 0.5))
        x, w = X(i) + 5, BW - 10
        h = YR["prem"][i] * K * out(P(t, t0 + 0.7 + i * 0.05, t0 + 1.2 + i * 0.05))
        rect(c, x, Z - h, w, h, AMBER, a * lerp(0.5, 1, g(0)), 5)
        v = YR["claim"][i] * K * g(0.1)
        rect(c, x, Z, w, v, BLUE, a, 5)
        rect(c, x, Z + v + 2, w, YR["cost"][i] * K * g(0.25), MUTED, a, 5)
    txt(c, "level cover, for each policy sold", 1824, 96, "r", 27, MUTED, a * ap(t, T("for level")), 1)
    for l, col, x in (
        ("Premiums", AMBER, 946),
        ("Claims", BLUE, 1152),
        ("Commission and expenses", MUTED, 1318),
        ("Net", WHITE, 1738),
    ):
        rect(c, x, 146, 22, 22, col, q, 5) if col != WHITE else line(c, x - 8, 157, x + 26, 157, WHITE, q, 5)
        txt(c, l, x + 34, 167, "s", 27, WHITE, q)
    nt = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(25)]
    np_ = clamp(sum(clamp((t - show(i) - 0.35) / 0.1) for i in range(25)) - 1, 0, 24) / 24
    poly(c, nt, INK, a * (np_ > 0), 10, np_)
    poly(c, nt, WHITE, a, 5, np_)
    for i, (x, y) in enumerate(nt):
        if np_ * 24 >= i and t > show(i) + 0.35:
            h = P(t, five, five + 0.4) if i > 3 else P(t, three, three + 0.3) if i else 0
            circ(c, x, y, lerp(6, 8, h), mix(WHITE, RED if i > 3 else TEAL, h), a)
    # what each stretch comes to
    f = a * ap(t, setup)
    txt(c, f"{gbp(D['assume']['expense_acq'])} to set up the policy", X(1) + 18, 800, "s", 30, WHITE, f)
    txt(c, f"{gbp(D['comm'][0])} of commission", X(1) + 18, 842, "s", 30, WHITE, f)
    txt(c, f"{gbp(round(YR['net'][0]))} in the first year", X(1) + 18, 896, "b", 38, WHITE, a * ap(t, T("outweigh")))
    f = a * ap(t, three + 0.9)
    txt(c, f"+£{sum(YR['net'][1:4]):.0f}", X(2.5), 292, "b", 42, TEAL, f, 0.5)
    f = a * ap(t, five + 0.6)
    txt(c, "every year, more goes out than comes in", (X(4) + X(25)) / 2, 300, "s", 36, RED, f, 0.5)
    f = a * ap(t, no)
    card(c, 1142, 738, 682, 206, RED, f, 20)
    txt(c, f"{PRICE} a month is not enough", 1178, 788, "s", 36, WHITE, f)
    lost = gbp(round(sum(D["net"])))
    txt(c, lost, 1176, 870, "b", 78, RED, f)
    wrap(c, ("in all, for each", "policy sold"), 1176 + tw(lost, "b", 78) + 26, 836, "r", 28, SOFT, f, lh=1.25)
    txt(c, "before interest, on uklib’s illustrative rates", 1178, 920, "r", 26, LIME, f)
    for y_ in (1, 5, 10, 15, 20, 25):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 978, "r", 23, MUTED, q, 0.5)
    txt(c, "policy year", X0 - 14, 978, "r", 23, MUTED, q, 1)


def s_enough(c, t, a, t0):
    T = lambda w, d=0: at("enough", w, d)
    head(c, t, a, t0, "The results", "How much is enough?")
    q = a * ap(t, t0 + 0.15)
    chg, run, just, lev, dec, inc = (
        T("Change the premium", -0.1),
        T("and run"),
        T("until it just"),
        T("about twenty-seven", -0.1),
        T("seventeen", -0.15),
        T("twenty-three", -0.1),
    )
    Z, K, W_ = 872, 19.4, 236
    line(c, 96, Z + 2, 1296, Z + 2, MUTED, q, 2)
    tt = (lev, dec, inc)
    # the first premium goes up in three tries before the one that fits
    tries = [(chg, 0), (chg + 0.7, 0.45), (run, 0.45), (run + 0.7, 0.75), (just, 0.75), (just + 0.7, 0.92)]
    for j, (n, e) in enumerate(zip(NAMES, D["enough"])):
        x = 122 + j * 402
        f = a * ap(t, t0 + 0.2 + j * 0.1)
        g = io(P(t, tt[j] - 0.9, tt[j] + 0.3)) if j else month_at(t, tries + [(lev - 0.3, 0.92), (lev + 0.3, 1)])
        v = lerp(PREM, e["premium"], g)
        h, hot = v * K, P(t, tt[j], tt[j] + 0.3)
        # what the premium pays for, once it is enough
        parts = ((e["claim"], BLUE), (e["comm"], MUTED), (e["exp"] + e["cexp"], DIM))
        y = Z
        for p, col in parts if hot else ():
            hh = h * p / e["prem"]
            rect(c, x, y - hh + 1.5, W_, hh - 3, mix(AMBER, col, hot), f, 5)
            y -= hh
        rect(c, x, Z - h, W_, h, AMBER, f * (1 - hot), 8)
        txt(c, gbp(v, 2), x + W_ / 2, Z - h - 54, "b", 58, AMBER, f, 0.5)
        txt(c, "a month", x + W_ / 2, Z - h - 20, "r", 28, SOFT, f, 0.5)
        outline(c, SHAPES[j], x + W_ + 22, Z - 62, 92, 50, f, 1, BLUE, 4)
        txt(c, "cash flow", x + W_ + 22, Z - 126, "r", 24, MUTED, f)
        txt(c, gbp(round(D["lost"][j] * (1 - g))), x + W_ + 20, Z - 90, "b", 33, mix(RED, TEAL, P(g, 0.97, 1)), f)
        txt(c, n, x + W_ / 2, Z + 46, "s", 34, WHITE, f, 0.5)
        txt(c, (COVER, f"{COVER} at the start", f"{INCOME} a month")[j], x + W_ / 2, Z + 84, "r", 26, MUTED, f, 0.5)
    y12 = Z - PREM * K
    f = a * ap(t, chg)
    line(c, 96, y12, 1296, y12, WHITE, f, 3, [6, 10])
    txt(c, PRICE, 1308, y12 + 11, "b", 32, WHITE, f)
    # how it was found
    x = 1424
    f = a * ap(t, chg)
    card(c, x, 226, 400, 284, LINE, f, 20)
    for i, (s, l, tc, col) in enumerate(
        (
            ("Change premium_mth", "in the policy’s input", chg, AMBER),
            ("Run Term_UK_S", "once more, all 300 months", run, TEAL),
            ("Until the cash flow", "adds up to zero", just - 0.1, WHITE),
        )
    ):
        g = a * ap(t, tc)
        y = 280 + i * 82
        circ(c, x + 42, y - 9, 20, col, g)
        txt(c, str(i + 1), x + 42, y, "s", 25, INK, g, 0.5)
        txt(c, s, x + 78, y, "s", 26, WHITE, g)
        txt(c, l, x + 78, y + 32, "r", 23, SOFT, g)
    f = a * ap(t, lev + 0.3)
    txt(c, "What it pays for", x, 596, "s", 29, WHITE, f)
    for i, (s, col) in enumerate((("Expenses", DIM), ("Commission", MUTED), ("Claims", BLUE))):
        rect(c, x, 622 + i * 44, 24, 24, col, f, 5)
        txt(c, s, x + 38, 643 + i * 44, "r", 27, SOFT, f)
    note = (
        "Not part of uklib: a run",
        "made for this video, on",
        "uklib’s illustrative rates,",
        "before interest and profit.",
    )
    wrap(c, note, x, 826, "r", 24, LIME, a * ap(t, chg + 0.3))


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
            ("Term_UK_S", "the model", "the model"),
            ("product-spec.md", "its specification", "its specification"),
            ("sources.md", "its sources", "and its sources"),
        )
    ):
        v = ap(t, at("end", w_, -0.1))
        x = 420 + i * 370
        card(c, x, 664 + 16 * (1 - v), 340, 120, TEAL, a * v, 14, INK)
        txt(c, n, x + 170, 714 + 16 * (1 - v), "M", 28, WHITE, a * v, 0.5)
        txt(c, l, x + 170, 754 + 16 * (1 - v), "r", 25, MUTED, a * v, 0.5)
    v = ap(t, at("end", "in uklib"))
    txt(c, "uklib/products/term_assurance", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "level", "price"), ("The model", "model", "repeat"), ("The results", "thousand", "enough")],
)
