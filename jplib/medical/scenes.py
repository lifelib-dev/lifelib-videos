"""Medical Insurance explainer: the product, and the Medical_JP_S model of jplib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold={"more": 0.7})
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, blue a day in hospital and the benefit it pays, purple surgery, lime the rider
# for advanced treatment, teal policies in force, pink lapses, red deaths, grey commission and expenses. A small square is one day.
D = film.data  # Projection[1]: a man of 40, 5,000 yen a day; one value per policy month
N = D["n"]
BG_ = (11, 27, 45)  # the background, about
DAY, CAP, LIFE = int(D["daily"]), D["limit"], int(D["life"])
NEED = D["need"]  # by age from 40: the average benefits of a year, for a policy still in force
PREM = D["prem"][0] * 12
YR = D["year"]
MARKET = (  # policies in force on 31 March 2025, in millions: the five largest kinds of individual life insurance policy
    ("Medical", 45.45),
    ("Whole life", 38.48),
    ("Term life", 27.21),
    ("Cancer", 25.22),
    ("Endowment", 7.34),
)
yen = lambda v, d=0: f"{'−' if v < 0 else ''}¥{abs(v):,.{d}f}"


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


def bed(c, x, y, s, col, a=1.0, who=None):
    """a hospital bed seen from the side, s = its length, (x, y) = the middle of the mattress; `who` lies in it"""
    if a < 0.004:
        return
    w = s * 0.055
    line(c, x - s / 2, y - s * 0.34, x - s / 2, y + s * 0.27, col, a, w)
    line(c, x + s / 2, y - s * 0.12, x + s / 2, y + s * 0.27, col, a, w)
    line(c, x - s / 2, y + s * 0.1, x + s / 2, y + s * 0.1, col, a, w)
    if who:
        circ(c, x - s * 0.33, y - s * 0.07, s * 0.095, who, a)
        rect(c, x - s * 0.2, y - s * 0.09, s * 0.64, s * 0.145, who, a, s * 0.07)


def hatched(c, boxes, col, a, k=1.0):
    """one hatching over several boxes (x, y, w, h)"""
    p = skia.Path()
    for x, y, w, h in boxes:
        p.addRect(skia.Rect.MakeXYWH(x, y, w, h))
    b = p.getBounds()
    if boxes and a > 0.004:
        c.save()
        c.clipPath(p, True)
        hatch(c, b.x(), b.y(), b.width(), b.height(), col, a * k)
        c.restore()


def days(c, x, y, n, px, w, h, col, a, upto=1e9, hollow=False):
    """n days in hospital as a row of small squares, px apart, the first `upto` of them drawn"""
    for i in range(n):
        e = out(clamp(upto - i))
        if e <= 0:
            break
        if hollow:
            rect(c, x + i * px + 0.75, y + 0.75, w - 1.5, h - 1.5, col, a * e, 2, 1.5)
        else:
            rect(c, x + i * px, y + h * (1 - e) / 2, w, h * e, col, a, 2)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    pays, each, how = T("It pays cash", -0.25), T("for each day"), T("Here is")
    # the five largest kinds of policy in Japan
    f = a * ap(t, 0.3, 0.8) * (1 - P(t, pays - 0.25, pays + 0.1))
    x0, x1, k = 1090, 1300, 440 / MARKET[0][1]
    txt(c, "Policies in force at Japan’s life insurers, in millions", x0, 246, "s", 29, SOFT, f)
    for i, (n, v) in enumerate(MARKET):
        y = 286 + i * 106
        e = io(P(t, 0.5 + i * 0.12, 1.9 + i * 0.12))
        txt(c, n, x0, y + 49, "s", 34, WHITE if i == 0 else SOFT, f * ap(t, 0.4 + i * 0.12))
        rect(c, x1, y, max(8, v * k * e), 76, BLUE if i == 0 else DIM, f, 10)
        txt(c, f"{v * e:.0f}", x1 + max(8, v * k * e) + 18, y + 53, "b", 44, BLUE if i == 0 else SOFT, f * P(e, 0.1, 0.4))
    txt(c, "31 March 2025. Source: Life Insurance Association of Japan", x0, 850, "r", 25, MUTED, f * P(t, 1.0, 1.5))
    # a month with eight days in hospital
    g = a * ap(t, pays + 0.1, 0.7)
    card(c, 1090, 214, 734, 606, LINE, g, 22)
    for k, s in enumerate("SMTWTFS"):
        txt(c, s, 1118 + k * 97 + 48, 262, "s", 26, MUTED, g, 0.5)
    for d in range(31):
        k = d + 3
        x, y = 1118 + k % 7 * 97, 284 + k // 7 * 105
        u = d - 9  # the stay: eight days, from the tenth to the seventeenth
        e = ap(t, each - 0.35 + u * 0.17, 0.35) if 0 <= u < 8 else 0
        rect(c, x + 3, y + 3, 91, 97, INK, g * 0.75, 12)
        z = 4 * math.sin(math.pi * e)
        rect(c, x + 3 - z, y + 3 - z, 91 + 2 * z, 97 + 2 * z, BLUE, g * e, 12)
        txt(c, str(d + 1), x + 16, y + 38, "s", 27, mix(MUTED, INK, e), g)
        txt(c, yen(DAY), x + 48.5, y + 82, "b", 23, INK, g * e, 0.5)
    f = a * ap(t, T("in hospital", 0.35))
    txt(c, f"8 days × {yen(DAY)} =", 1118, 888, "s", 42, SOFT, f)
    txt(c, yen(8 * DAY), 1824, 894, "b", 66, BLUE, f, 1)
    v = ap(t, 0.3, 0.8)
    txt(c, "Japan", 104, 246 + 20 * (1 - v), "s", 50, AMBER, a * v)
    for i, s in enumerate(("Medical", "Insurance")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 92, 430 + i * 194 + 30 * (1 - v), "b", 200, WHITE, a * v)
    v = ap(t, how)
    txt(c, "How it works, and how lifelib models it", 104, 742 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "jplib · Medical_JP_S", 104, 820 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Cash for each day in hospital")
    here, what, surg, five, ride, out_, nod, noc = (
        T("here, five"),
        T("whatever"),
        T("Surgery", -0.1),
        T("or five times"),
        T("And a rider", -0.1),
        T("that public"),
        T("There is no"),
        T("and no cash"),
    )
    y0, h, w = 232, 592, 560
    X = (96, 680, 1264)
    on = (t0 + 0.2, surg, ride)
    for x, n, l, col, s in zip(
        X,
        ("Hospital stay", "Surgery", "Advanced treatment"),
        ("a fixed amount for each day", "a multiple of the daily amount", "an optional rider"),
        (BLUE, PURPLE, LIME),
        on,
    ):
        f = a * ap(t, t0 + 0.2) * lerp(0.35, 1, P(t, s, s + 0.4))
        card(c, x, y0, w, h, mix(LINE, col, P(t, s, s + 0.4)), f, 20)
        txt(c, n, x + 36, y0 + 64, "b", 42, WHITE, f)
        txt(c, l, x + 36, y0 + 106, "r", 28, SOFT, f)
    # 1 the daily amount, next to treatments that cost little and much
    x = X[0]
    f = a * ap(t, here, 0.6)
    z = lerp(0.6, 1, ap(t, here, 0.6))
    cx, cy = x + w / 2, y0 + 218
    rect(c, cx - 106 * z, cy - 76 * z, 212 * z, 152 * z, BLUE, f, 20)
    txt(c, yen(DAY), cx, cy + 10, "b", 48, INK, f, 0.5)
    txt(c, "a day", cx, cy + 48, "s", 30, INK, f, 0.5)
    yb = y0 + 530
    f = a * ap(t, what)
    for i, hh in enumerate((54, 112, 176)):
        e = out(P(t, what + i * 0.16, what + 0.6 + i * 0.16))
        xx = x + 40 + i * 168
        rect(c, xx, yb - hh * e, 62, hh * e, MUTED, a * 0.75, 7)
        rect(c, xx + 72, yb - 62 * e, 62, 62 * e, BLUE, a, 9)
    line(c, x + 30, yb + 4, x + w - 30, yb + 4, MUTED, f, 2)
    rect(c, x + 40, yb + 24, 20, 20, MUTED, f * 0.75, 4)
    txt(c, "treatment cost", x + 70, yb + 43, "r", 25, SOFT, f)
    rect(c, x + 300, yb + 24, 20, 20, BLUE, f, 4)
    txt(c, "benefit", x + 330, yb + 43, "r", 25, SOFT, f)
    # 2 surgery, in daily amounts
    x = X[1]
    for n, y, s, l, per in (
        (20, y0 + 190, surg, "during a paid hospital stay", 10),
        (5, y0 + 412, five, "without a hospital stay", 10),
    ):
        f = a * ap(t, s + 0.2)
        for i in range(n):
            e = out(P(t, s + 0.25 + i * 0.045, s + 0.55 + i * 0.045))
            rect(
                c,
                x + 36 + i % per * 49 + 20 * (1 - e),
                y + i // per * 49 + 20 * (1 - e),
                41 * e,
                41 * e,
                PURPLE,
                a * e,
                7,
            )
        txt(c, l, x + 36, y - 20, "r", 28, SOFT, f)
        yy = y + (n - 1) // per * 49 + 96
        txt(c, f"{n} ×", x + 36, yy, "s", 36, WHITE, f)
        txt(c, yen(n * DAY), x + w - 36, yy + 2, "b", 52, PURPLE, f, 1)
    # 3 the bill for an advanced treatment: public insurance shares the ordinary care, and the rider repays the technique fee
    x = X[2]
    f = a * ap(t, ride + 0.3)
    yb = y0 + 540
    e1, e2 = out(P(t, ride + 0.3, ride + 0.9)), out(P(t, ride + 0.6, ride + 1.3))
    rect(c, x + 36, yb - 130 * e1, 126, 130 * e1, MUTED, a * 0.75, 10)
    hh = 232
    rect(c, x + 36, yb - 140 - hh * e2, 126, hh * e2, LIME, a * lerp(0.35, 1, P(t, out_, out_ + 0.5)), 10)
    txt(c, "Ordinary care", x + 188, yb - 84, "s", 29, WHITE, f)
    wrap(c, ("shared by public", "health insurance"), x + 188, yb - 46, "r", 26, SOFT, f)
    g = a * ap(t, ride + 0.7)
    txt(c, "Technique fee", x + 188, yb - 330, "s", 29, LIME, g)
    wrap(c, ("outside public insurance,", "so the patient pays it all"), x + 188, yb - 292, "r", 26, SOFT, g)
    g = a * ap(t, out_ + 0.4)
    check(c, x + 200, yb - 216, 12, LIME, g, P(t, out_ + 0.4, out_ + 0.9), 5)
    wrap(c, ("The rider repays it, up to", "¥20 million over a lifetime"), x + 224, yb - 206, "s", 25, WHITE, g)
    # what it does not have
    for i, (s, tt) in enumerate((("No death benefit", nod), ("No cash value", noc))):
        f = a * ap(t, tt)
        x = 546 + i * 450
        card(c, x, 856, (426, 378)[i], 96, LINE, f, 16)
        cross(c, x + 54, 904, 13, SOFT, f, P(t, tt + 0.2, tt + 0.7))
        txt(c, s, x + 92, 917, "s", 36, WHITE, f)


def _lifetime(c, x, y, a, n, px=10.4, sz=8.4, gap=12, col=BLUE):
    """1,095 days as three years of five rows each, n of them used"""
    k = int(n)
    used, free = skia.Path(), skia.Path()
    for i in range(LIFE):
        r = skia.Rect.MakeXYWH(x + i % 365 % 73 * px, y + i % 365 // 73 * px + i // 365 * (5 * px + gap), sz, sz)
        (used if i < k else free).addRoundRect(r, 1.5, 1.5)
    c.drawPath(free, pt(DIM, a * 0.42))
    c.drawPath(used, pt(col, a))


def s_limits(c, t, a, t0):
    T = lambda w, d=0: at("limits", w, d)
    head(c, t, a, t0, "How it works", "Two limits")
    q = a * ap(t, t0 + 0.2)
    one, sixty, same, within, two, life, lim, full, acc = (
        T("A single stay", -0.1),
        T("for up to sixty"),
        T("And if the same", -0.1),
        T("within a hundred"),
        T("the two count"),
        T("Over a lifetime", -0.1),
        T("for up to one thousand"),
        T("three full"),
        T("And as many", -0.1),
    )
    px, w, h, x0 = 9.4, 7.6, 46, 130
    X = lambda d: x0 + d * px
    # one stay of ninety days
    card(c, 96, 222, 1728, 352, mix(LINE, BLUE, P(t, one, one + 0.3) * (1 - P(t, life, life + 0.3))), q, 20)
    f = a * ap(t, one)
    y = 292
    txt(c, "One long stay: 90 days", x0, y - 20, "s", 29, WHITE, f)
    s = P(t, one + 0.1, sixty + 0.5) * 90
    cut = P(t, sixty + 0.3, sixty + 0.8)
    days(c, x0, y, 60, px, w, h, BLUE, f, s)
    days(c, X(60), y, 30, px, w, h, BLUE, f * (1 - cut), s - 60)
    days(c, X(60), y, 30, px, w, h, DIM, f * cut, 1e9, True)
    g = a * ap(t, sixty + 0.3)
    line(c, X(60) - 1, y - 14, X(60) - 1, y + h + 14, WHITE, g, 3, [9, 8])
    txt(c, "60 days paid", X(60) - 16, y - 20, "s", 29, BLUE, g, 1)
    txt(c, "30 days not paid", X(90) + 24, y + 34, "r", 29, SOFT, g)
    # two stays for the same illness, ninety days apart
    f = a * ap(t, same)
    y = 430
    txt(c, "Two stays for the same illness", x0, y - 20, "s", 29, WHITE, f)
    s = P(t, same + 0.2, same + 1.4) * 40
    days(c, x0, y, 40, px, w, h, BLUE, f, s)
    e = io(P(t, same + 1.3, within + 0.3))
    line(c, X(40) + 10, y + h / 2, X(40) + 10 + (90 * px - 22) * e, y + h / 2, SOFT, f * P(e, 0, 0.1), 3, [10, 9])
    g = a * ap(t, within)
    txt(c, "90 days later: within 180 days of leaving hospital", X(85), y + h / 2 - 16, "r", 28, SOFT, g, 0.5)
    b = within + 0.5
    s = P(t, b, b + 0.8) * 40
    cut = P(t, two + 0.4, two + 0.9)
    g = a * ap(t, b - 0.2)
    days(c, X(130), y, 20, px, w, h, BLUE, g, s)
    days(c, X(150), y, 20, px, w, h, BLUE, g * (1 - cut), s - 20)
    days(c, X(150), y, 20, px, w, h, DIM, g * cut, 1e9, True)
    g = a * ap(t, two)
    e = io(P(t, two, two + 0.8))
    yb = y + h + 22
    for u, v in ((X(0), X(0)), (X(170) - 2, X(170) - 2)):
        line(c, u, y + h + 8, v, yb, BLUE, g, 3)
    line(c, lerp(X(85), X(0), e), yb, lerp(X(85), X(170) - 2, e), yb, BLUE, g, 3)
    s = "counted as one stay: 40 + 20 = 60 days paid"
    ww = tw(s, "s", 30) + 48
    rect(c, X(85) - ww / 2, yb - 26, ww, 52, PANEL, g)
    txt(c, s, X(85), yb + 11, "s", 30, BLUE, g, 0.5)
    # the lifetime limits
    for k, (n, tt, s) in enumerate((("illness", life, P(t, lim, full + 0.9)), ("accidents", acc, P(t, acc + 0.1, acc + 1.3)))):
        f = a * ap(t, t0 + 0.3) * lerp(0.35, 1, P(t, tt, tt + 0.4))
        x = 96 + k * 876
        card(c, x, 598, 852, 302, mix(LINE, BLUE, P(t, tt, tt + 0.4)), f, 20)
        txt(c, f"Over a lifetime, for {n}", x + 32, 654, "s", 32, WHITE, f)
        txt(c, f"{int(LIFE * s):,} days" if s > 0 else "", x + 820, 656, "b", 42, BLUE, f, 1)
        _lifetime(c, x + 32, 690, f, LIFE * s, 9.7, 7.9, 15)
        for j in range(3):
            g = f * ap(t, (full if k == 0 else acc + 0.5) + j * 0.15)
            txt(c, f"year {j + 1}", x + 828, 690 + j * 63.5 + 32, "s", 24, SOFT, g, 1)
    txt(c, "When both are used up, the policy ends.", 1824, 952, "r", 29, SOFT, a * ap(t, acc + 0.9), 1)


def s_level(c, t, a, t0):
    T = lambda w, d=0: at("level", w, d)
    head(c, t, a, t0, "How it works", "A level premium")
    q = a * ap(t, t0 + 0.2)
    man, two, life, more, last, a40, a90, early, later, stop, back = (
        T("for a man", -0.1),
        T("two thousand", -0.1),
        T("for life", -0.1),
        T("come more often"),
        T("and last longer"),
        T("At forty", -0.1),
        T("At ninety", -0.1),
        T("So the early"),
        T("for the later"),
        T("And if he", -0.1),
        T("and nothing comes"),
    )
    X0, BW, y0, K = 232, 26.5, 892, 560 / max(NEED)
    X = lambda i: X0 + i * BW
    Y = lambda v: y0 - v * K
    cut = P(t, stop + 0.4, stop + 1.0)  # he stops paying at 60: nothing after that
    dim = lambda i: 1 - 0.86 * cut * (i >= 20)
    for v in (25000, 50000, 75000, 100000):
        f = a * ap(t, more - 0.1)
        line(c, X0, Y(v), X(60), Y(v), LINE, f, 1.3)
        txt(c, yen(v), X0 - 16, Y(v) + 8, "r", 23, MUTED, f, 1)
    for i in range(60):
        e = out(P(t, more - 0.1 + i * 0.035, more + 0.5 + i * 0.035))
        v = NEED[i] * e
        hot = a40 <= t < a90 + 0.1 and i == 0 or a90 <= t < early and i == 50
        rect(c, X(i) + 2, Y(v), BW - 4, v * K, WHITE if hot else BLUE, a * dim(i) * 0.95, 3)
        if e == 1 and v > PREM:  # what the premium of the year does not cover
            g = a * ap(t, later + (i - 35) * 0.02) * dim(i)
            rect(c, X(i) + 2, Y(v), BW - 4, (v - PREM) * K, mix(INK, BG_, 0.5), g, 3)
            rect(c, X(i) + 3, Y(v) + 1, BW - 6, (v - PREM) * K, AMBER, g * 0.8, 3, 2)
    over = [(X(i) + 2, Y(NEED[i]), BW - 4, (NEED[i] - PREM) * K) for i in range(35, 60) if t > later + (i - 35) * 0.02]
    hatched(c, over, AMBER, a * dim(59) * ap(t, later, 0.8), 1.3)
    for u, v in ((0, 20), (20, 35)):  # what it has to spare in the early years
        sp = [(X(i), Y(PREM), BW, (PREM - NEED[i]) * K) for i in range(u, v) if t > early + i * 0.016]
        hatched(c, sp, AMBER, a * dim(u) * ap(t, early, 0.5), 1.1)
    line(c, X0, y0 + 2, X(60), y0 + 2, MUTED, q, 2)
    for g in range(40, 100, 10):
        txt(c, str(g), X(g - 40) + BW / 2, 930, "r", 25, MUTED, q, 0.5)
    txt(c, "age", X0 - 16, 930, "r", 25, MUTED, q, 1)
    e = io(P(t, t0 + 0.9, life + 0.6))
    poly(c, [(X(20) - 4, Y(PREM)), (X(60), Y(PREM))], AMBER, a * (1 - 0.86 * cut), 7, clamp((e * 3 - 1) / 2))
    poly(c, [(X(0), Y(PREM)), (X(20) + 4, Y(PREM))], AMBER, a, 7, clamp(e * 3))
    f = a * (1 - P(t, more - 0.45, more - 0.1))  # first the premium alone: it follows him through life
    if f > 0.004:
        g = f * P(t, t0 + 0.9, t0 + 1.1)
        xx = X(60 * e)
        circ(c, xx, Y(PREM), 13, AMBER, g)
        circ(c, xx, Y(PREM), 6, BG_, g)
        s = f"at {40 + 60 * e:.0f}"
        txt(c, s, min(xx, 1824 - tw(s, "b", 34) / 2), Y(PREM) - 30, "b", 34, AMBER, g, 0.5)
        person(c, 604, 482, 124, AMBER, f * ap(t, man))
        txt(c, f"{yen(D['prem'][0])} a month", 704, 500, "b", 92, WHITE, f * ap(t, two))
        txt(c, "for a man of 40", 708, 566, "s", 40, SOFT, f * ap(t, man))
        txt(c, ", for life", 708 + tw("for a man of 40", "s", 40), 566, "s", 40, SOFT, f * ap(t, life))
    f = a * ap(t, more - 0.1)
    circ(c, 252, 245, 10, AMBER, f)
    txt(c, f"Premium: {yen(D['prem'][0])} a month, {yen(PREM)} a year, at every age", 276, 256, "s", 32, AMBER, f)
    f = a * ap(t, more)
    circ(c, 252, 295, 10, BLUE, f)
    txt(c, "Average benefits in a year, by age", 276, 306, "s", 32, BLUE, f)
    # at 40 and at 90
    b = 1 - P(t, stop - 0.3, stop + 0.05)
    f = a * ap(t, more + 0.3) * b
    x, y = 252, 348
    card(c, x, y, 888, 232, LINE, f, 18, INK)
    for j, s in enumerate(("at 40", "at 90")):
        txt(c, s, x + 660 + j * 198, y + 46, "s", 28, SOFT, f, 1)
    for k, (n, v1, v2, tt) in enumerate(
        (
            ("Hospital stays in a year, per 100 people", f"{D['inc'][0] * 100:.1f}", f"{D['inc'][600] * 100:.0f}", more + 0.3),
            ("Average length of a stay", f"{D['raw'][0]:.0f} days", f"{D['raw'][600]:.0f} days", last),
            ("Average benefits in a year", yen(NEED[0]), yen(NEED[50]), a40),
        )
    ):
        g = a * ap(t, tt) * b
        yy = y + 98 + k * 54
        txt(c, n, x + 28, yy, "r", 28, WHITE, g)
        txt(c, v1, x + 660, yy, "b", 33, BLUE, g, 1)
        txt(c, v2, x + 858, yy, "b", 33, BLUE, g * (ap(t, a90) if k == 2 else 1), 1)
    # he stops paying
    f = a * ap(t, stop + 0.1)
    line(c, X(20), 360, X(20), y0, PINK, f, 4, [12, 10])
    txt(c, "Stops paying, for example at 60", X(20) + 24, 394, "b", 38, PINK, f)
    txt(c, "The policy ends,", X(20) + 24, 446, "s", 32, WHITE, a * ap(t, T("the policy ends")))
    txt(c, "and nothing comes back", X(20) + 24 + tw("The policy ends, ", "s", 32), 446, "s", 32, WHITE, a * ap(t, back))
    txt(c, "Before the insurer’s costs", X(60), 976, "r", 24, MUTED, a * ap(t, early), 1)


CSVS = (
    ("model_point_table", "who is insured, and for how much"),
    ("incidence_table", "how many are in hospital, by age"),
    ("los_table", "how long a hospital stay lasts"),
    ("mort_table", "the chance of dying, by age"),
    ("lapse_table", "how many stop paying, by policy year"),
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Medical_JP_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 590, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    pp = []
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.12, da + 0.55 + i * 0.12))
        y = 292 + i * 118
        card(c, 96, y, 470, 98, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 42, "m", 25, WHITE, f)
        txt(c, l, 120, y + 76, "r", 23, MUTED, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pp.append(([(568, y + 49), (620, y + 49), (680, 577)], t + i * 0.13, AMBER, g, 2, 0.6, 5))
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 680, 477, 282, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 821, 561, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 821, 615, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(962, 577), (1046, 577)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1046, 477, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1191, 561, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1191, 615, "m", 27, TEAL, f * h, 0.5)
    pp = []
    for i, (n, l1, l2) in enumerate(
        (
            (1, f"{yen(DAY)} a day", "male 40, pays for life"),
            (3, "¥10,000 a day, up to 120 days", "male 55, lump sum for each stay"),
            (4, "No day limit for three diseases", "male 45, pays to age 65"),
            (6, "Ten years at a time", "male 35, renews up to age 75"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 240 + i * 176
        pp.append(([(1338, 577), (1380, 577), (1380, y + 80), (1424, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6))
        card(c, 1426, y, 398, 160, TEAL, f, 16)
        txt(c, f"Projection[{n}]", 1450, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1450, y + 76, "s", 23, TEAL, f)
        txt(c, l2, 1450, y + 106, "r", 23, SOFT, f)
        k = P(t, mo, mo + 2.0) * 25
        for j in range(25):
            rect(c, 1450 + j * 14, y + 122, 9.8, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    txt(c, "four of the nine policies in the file", 1824, 976, "r", 24, MUTED, a * ap(t, pj + 1.8), 1)


def s_chance(c, t, a, t0):
    T = lambda w, d=0: at("chance", w, d)
    head(c, t, a, t0, "The model", "The chance of a hospital stay")
    tab, sur, day, ppl, beds, avg, yr, pat, mk, hun = (
        T("Japan has no"),
        T("so the model"),
        T("On any one day", -0.1),
        T("of every hundred"),
        T("two hundred and"),
        T("A stay lasts", -0.1),
        T("so in a year"),
        T("serves about"),
        T("That makes", -0.1),
        T("for every hundred people"),
    )
    # no published table, so a survey
    b = 1 - P(t, day - 0.4, day - 0.05)
    f = a * ap(t, t0 + 0.5) * b
    if f > 0.004:
        card(c, 250, 290, 660, 470, LINE, f, 24)
        for i in range(5):
            for j in range(3):
                rect(c, 300 + j * 190, 340 + i * 54, 180, 44, DIM if i == 0 else INK, f * 0.9, 6)
                txt(c, ("age", "male", "female")[j] if i == 0 else "?", 390 + j * 190, 370 + i * 54, "s", 25, SOFT if i == 0 else MUTED, f, 0.5)
        f = a * ap(t, tab) * b
        cross(c, 318, 680, 18, RED, f, P(t, tab + 0.5, tab + 1.0), 7)
        txt(c, "No published table", 360, 675, "b", 40, WHITE, f)
        txt(c, "of hospital stays by age", 360, 718, "r", 30, SOFT, f)
        arrow(c, 934, 525, 986, 525, BLUE, a * ap(t, sur) * b, 6)
        f = a * ap(t, sur) * b
        card(c, 1010, 290, 660, 470, BLUE, f, 24)
        bed(c, 1340, 432, 250, SOFT, f, BLUE)
        check(c, 1078, 620, 18, BLUE, f, P(t, sur + 0.5, sur + 1.0), 7)
        txt(c, "Patient Survey 2023", 1120, 635, "b", 40, WHITE, f)
        txt(c, "Ministry of Health, Labour and Welfare", 1060, 690, "r", 28, SOFT, f)
        txt(c, "who is in hospital on one day in October", 1060, 728, "r", 28, SOFT, f)
    txt(c, "Source: Patient Survey 2023, Ministry of Health, Labour and Welfare", 96, 980, "r", 24, MUTED, a * ap(t, day + 0.2))
    X, w, y0, h = (96, 680, 1264), 560, 226, 560
    for x, n, l, s in zip(
        X,
        ("On any one day", "Over a year", "For every 100 people"),
        ("people aged 40 to 44", "one hospital bed", "in a year, at age 40"),
        (day, avg, mk),
    ):
        on = P(t, s, s + 0.4)
        f = a * ap(t, day) * lerp(0.35, 1, on)
        card(c, x, y0, w, h, mix(LINE, BLUE, on), f, 20)
        txt(c, n, x + 32, y0 + 58, "b", 38, WHITE, f)
        txt(c, l, x + 32, y0 + 98, "r", 27, SOFT, f)
    # 1 the survey: 258 of 100,000, as a thousand squares of a hundred people each
    x = X[0] + 32
    f = a * ap(t, ppl)
    e = io(P(t, beds - 0.1, beds + 1.2))
    for i in range(1000):
        xx, yy = x + i % 40 * 12.4, y0 + 128 + i // 40 * 12.4
        rect(c, xx, yy, 10.2, 10.2, DIM, f * 0.5 * P(t, ppl + i * 0.0006, ppl + 0.3 + i * 0.0006), 2)
        v = clamp(D["survey"]["beds"] / 100 * e - i)
        if v > 0:
            rect(c, xx, yy, 10.2 * v, 10.2, BLUE, a, 2)
    txt(c, "= 100 people", X[0] + w - 32, y0 + 98, "r", 23, MUTED, f, 1)
    rect(c, X[0] + w - 40 - tw("= 100 people", "r", 23) - 12, y0 + 85, 13, 13, DIM, f, 2)
    f = a * ap(t, beds)
    txt(c, f"{D['survey']['beds'] * e:.0f}", x, y0 + 516, "b", 64, BLUE, f)
    txt(c, "in hospital,", x + 134, y0 + 486, "r", 27, SOFT, f)
    txt(c, "of 100,000 people", x + 134, y0 + 518, "r", 27, SOFT, a * ap(t, ppl))
    # 2 a bed over a year: eighteen patients, 20.2 days each
    x = X[1] + 32
    f = a * ap(t, avg)
    n = 365 / D["survey"]["days"]
    bed(c, x + 248, y0 + 196, 190, SOFT, f, BLUE)
    k = lerp(1, n, io(P(t, yr, pat + 1.0))) * P(t, avg + 0.2, avg + 0.5)
    sw = 496 / n
    for i in range(19):
        e = clamp(k - i)
        if e > 0:
            person(c, x + (i + min(1, n - i) / 2) * sw, y0 + 326, 21, BLUE, a * e * (1 if i < 18 else 0.0))
            rect(c, x + i * sw + 1, y0 + 352, sw * min(1, n - i) * e - 2, 24, BLUE, a * (0.95 if i % 2 == 0 else 0.6), 4)
    rect(c, x, y0 + 352, 496, 24, LINE, f, 4, 2)
    line(c, x, y0 + 352, x, y0 + 392, MUTED, f, 2)
    line(c, x + 496, y0 + 352, x + 496, y0 + 392, MUTED, f, 2)
    txt(c, "365 days", x + 248, y0 + 408, "r", 25, MUTED, a * ap(t, yr), 0.5)
    txt(c, "20.2 days a stay", x, y0 + 408, "r", 25, SOFT, f * (1 - P(t, yr, yr + 0.3)))
    f = a * ap(t, pat)
    txt(c, "18", x, y0 + 516, "b", 64, BLUE, f)
    txt(c, "patients a year", x + 92, y0 + 486, "r", 27, SOFT, f)
    txt(c, "365 ÷ 20.2 = 18.1", x + 92, y0 + 518, "r", 27, SOFT, f)
    # 3 stays a year for a hundred people
    x = X[2] + 32
    v = D["inc"][0] * 100
    for i in range(100):
        xx, yy = x + 26 + i % 20 * 23.4, y0 + 160 + i // 20 * 56
        f = a * ap(t, mk + 0.1 + (i % 20 + i // 20) * 0.015)
        e = clamp(v - i) * P(t, mk + 0.9 + i * 0.16, mk + 1.15 + i * 0.16)
        person(c, xx, yy, 20, DIM, f * 0.75)
        if e > 0:
            c.save()
            c.clipRect(skia.Rect.MakeXYWH(xx - 11, yy - 16, 22 * clamp(v - i), 34))
            person(c, xx, yy, 20, BLUE, a * min(1, e * 2))
            c.restore()
    f = a * ap(t, T("four point seven"))
    txt(c, f"{v:.1f}", x, y0 + 516, "b", 64, BLUE, f)
    txt(c, "hospital stays a year,", x + 122, y0 + 486, "r", 27, SOFT, f)
    txt(c, "for every 100 people", x + 122, y0 + 518, "r", 27, SOFT, a * ap(t, hun))
    # the formula
    f = a * ap(t, beds + 0.4)
    card(c, 96, 812, 1728, 132, LINE, f, 18, INK)
    xs = 132
    for s, col, tt in (
        ("inc_rate(0) = ", WHITE, beds + 0.4),
        ("258 / 100,000", BLUE, beds + 0.4),
        (" × ", SOFT, yr),
        ("365 / 20.2", BLUE, yr),
        (" = ", SOFT, mk),
        ("4.66% a year", BLUE, mk),
    ):
        txt(c, s, xs, 890, "M", 38, col, a * ap(t, tt))
        xs += tw(s, "M", 38)
    f = a * ap(t, hun + 0.2)
    txt(c, f"{D['incm'][0]:.3%} a month", 1788, 890, "M", 34, TEAL, f, 1)


def s_stay(c, t, a, t0):
    T = lambda w, d=0: at("stay", w, d)
    head(c, t, a, t0, "The model", "The length of a stay")
    q = a * ap(t, t0 + 0.2)
    short, few, five, lim, avg, order, cap_, then, alone = (
        T("Most are short"),
        T("but a few"),
        T("The model uses"),
        T("The sixty day"),
        T("On average"),
        T("The order matters"),
        T("cap every"),
        T("then take"),
        T("The average alone", -0.1),
    )
    L = D["los"]["35"]
    X0, KX, Y0, KY = 300, 5, 268, 556
    X = lambda d: X0 + d * KX
    txt(c, "of 100 stays", 264, 246, "r", 25, MUTED, q, 1)
    cut = P(t, lim + 0.4, lim + 1.0)
    y = Y0
    for i, (d, p) in enumerate(L):
        s = short + i * 0.28 if i < 3 else few + (i - 3) * 0.45
        e = io(P(t, s, s + 0.9))
        h = p * KY - 5
        hot = P(t, five + 0.5 + i * 0.25, five + 0.7 + i * 0.25) * (1 - P(t, five + 0.9 + i * 0.25, five + 1.4 + i * 0.25))
        f = a * P(t, s, s + 0.2)
        keep = min(d, CAP)
        rect(c, X0, y, d * KX * e, h, mix(BLUE, WHITE, hot * 0.7), f * (1 if d <= CAP else 1 - cut), 5)
        if d > CAP:
            rect(c, X0, y, keep * KX, h, BLUE, f * cut, 5)
            rect(c, X(keep) + 2, y + 1, (d - keep) * KX - 2, h - 2, SOFT, f * cut * 0.8, 4, 2)
            txt(c, f"{d - CAP} days not paid", X(d), y - 12, "s", 27, SOFT, f * cut, 1)
        g = a * ap(t, s + (0.55 if d == 45 else 0.2))
        ym = y + h / 2
        txt(c, f"{p * 100:g}", 264, ym + 13, "b", 36, WHITE, g, 1)
        if d == 45:  # inside its bar, clear of the line at 60 days
            txt(c, f"{d} days", X(d) - 16, ym + 11, "s", 32, INK, g, 1)
        else:
            txt(c, f"{d} days", X(d) + 16, ym + 12, "s", 32, mix(SOFT, WHITE, hot), g)
        y += p * KY
    line(c, X0, Y0 - 8, X0, y + 4, MUTED, q, 2)
    line(c, X0, y + 4, X(160), y + 4, MUTED, q, 2)
    for d in (0, 30, 60, 90, 120, 150):
        txt(c, str(d), X(d), y + 36, "r", 23, MUTED, q, 0.5)
    txt(c, "days", X(160) + 14, y + 36, "r", 23, MUTED, q)
    f = a * ap(t, lim)
    line(c, X(CAP), 232, X(CAP), y + 4, WHITE, f, 3.5, [12, 10])
    txt(c, "60-day limit", X(CAP) + 16, 254, "s", 30, WHITE, f)
    # the average, before and after the limit
    x0 = 1284
    f = a * ap(t, t0 + 0.6)
    card(c, x0, 226, 540, 226, mix(LINE, BLUE, P(t, avg - 0.1, avg + 0.3)), f, 20)
    txt(c, "The average stay", x0 + 32, 280, "s", 31, WHITE, f)
    for k, (n, v, col, tt) in enumerate((("in hospital", D["raw"][0], SOFT, t0 + 0.8), ("paid", D["paid"][0], BLUE, avg + 0.35))):
        yy = 306 + k * 66
        e = out(P(t, tt, tt + 0.7))
        rect(c, x0 + 32, yy, 296 * v / D["raw"][0] * e, 48, col, f, 7)
        txt(c, n, x0 + 48, yy + 33, "s", 26, INK, f * P(e, 0.5, 1))
        txt(c, f"{v:.1f} days", x0 + 508, yy + 37, "b", 35, col, f * P(e, 0.5, 1), 1)
    for k, (y1, n, l1, l2, col, tt, ok) in enumerate(
        (
            (474, "Cap every stay, then average", "(2, 8, 20, 45, 60) days by their shares", "= 15.2 days", TEAL, cap_ - 0.1, True),
            (686, "Average first, then cap", "20.2 days is under the 60-day limit", "= 20.2 days, a third too many", PINK, alone, False),
        )
    ):
        f = a * ap(t, tt)
        card(c, x0, y1, 540, 190, col, f, 20)
        if ok:
            check(c, x0 + 52, y1 + 46, 15, col, f, P(t, then, then + 0.5), 6)
        else:
            cross(c, x0 + 52, y1 + 46, 13, col, f, P(t, tt + 0.6, tt + 1.1), 6)
        txt(c, n, x0 + 86, y1 + 58, "b", 31, WHITE, f)
        txt(c, l1, x0 + 32, y1 + 108, "r", 25, SOFT, f)
        txt(c, l2, x0 + 32, y1 + 154, "s", 30, col, a * ap(t, then if ok else tt + 0.6))
    txt(
        c,
        "Ages 35 to 64. The five lengths are a simplification in jplib, and their average is the survey’s, 20.2 days. From 65, 23.5 of 35.5 days are paid.",
        96,
        968,
        "r",
        24,
        MUTED,
        a * ap(t, five + 0.3),
    )


STEP = (
    ("premiums(0)", "at the start of the month", D["prem"][0], AMBER, "The premium comes", 2),
    ("commissions(0)", "one and a half times the yearly premium", -D["comm"][0], MUTED, "Commission takes", 2),
    ("expenses(0)", "20,000 to set up, 250 a month to run", -D["exp"][0], MUTED, "and setting up", 2),
    ('claims(0, "HOSP")', "0.388% × 15.2 days × ¥5,000", -D["hosp"][0], BLUE, "The chance of a stay", 2),
    ('claims(0, "SURGERY")', "0.388% × ¥38,750, the average for a stay", -D["surg"][0], PURPLE, "Surgery adds", 2),
    ('claims(0, "ADVANCED")', "the rider for advanced treatment", -D["adv"][0], LIME, "Surgery adds", 2),
    ("claim_expenses(0)", "0.388% × ¥3,000 to handle a claim", -D["clexp"][0], MUTED, "Surgery adds", 2),
    ("pols_death(0) + pols_lapse(0)", "0.0079% die, and 0.78% lapse", D["dead"][0] + D["lapsed"][0], PINK, "Last come", 6),
    ("pols_if(1)", "still in force, into the next month", D["pif"][1], TEAL, "And ninety-nine", 6),
)


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 0", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    on[5] += 1.1
    on[6] += 1.7
    for i, (n, l, v, col, _, dp) in enumerate(STEP):
        g = P(t, on[i], on[i] + 0.3)
        act = g * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 8 else 0))
        u = t0 + 0.85 + i * 0.2  # first the nine steps light up once, in their order
        h = max(g, P(t, u, u + 0.15) * (1 - P(t, u + 0.25, u + 0.6)))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.4, 1, h)
        y = 222 + i * 83
        card(c, 96, y, 1030, 74, mix(LINE, col, h), f, 13, mix(PANEL, col, 0.2 * act))
        circ(c, 138, y + 37, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 138, y + 46, "s", 25, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 180, y + 32, "M", 25, WHITE, f)
        txt(c, l, 180, y + 61, "r", 22, SOFT, f)
        s = f"{'−' if v < 0 else ''}{abs(v):,.{dp}f}"
        txt(c, s, 1100, y + 51, "b", 38, SOFT if col == MUTED else col, f * g, 1)
    # the money of the month, one bar for each of the first three steps, one for the benefits and their handling, then the total
    X, w, z, k = lambda j: 1206 + j * 128, 106, 296, 262 / 58600
    q = a * ap(t, t0 + 0.4)
    txt(c, "Cash flow of the month", 1206, 250, "s", 28, SOFT, q)
    line(c, 1196, z, 1824, z, MUTED, q, 2)
    lv = 0.0
    small = D["ben"][0] + D["clexp"][0]
    for j, (v, col, s, l) in enumerate(
        (
            (D["prem"][0], AMBER, on[0], "1"),
            (-D["comm"][0], MUTED, on[1], "2"),
            (-D["exp"][0], MUTED, on[2], "3"),
            (-small, BLUE, on[3], "4–7"),
        )
    ):
        e = io(P(t, s, s + 0.8))
        y1, y2 = z - lv * k, z - (lv + v * e) * k
        f = a * P(t, s, s + 0.1)
        rect(c, X(j), min(y1, y2), w, max(3 * e, abs(y2 - y1)), col, f, 4)
        if j:
            line(c, X(j - 1) + w, y1, X(j), y1, SOFT, f * 0.7, 2)
        txt(c, l, X(j) + w / 2, 590, "s", 25, col if col != MUTED else SOFT, f, 0.5)
        lv += v
    s = on[6] + 0.5
    e = io(P(t, s, s + 0.8))
    f = a * P(t, s, s + 0.1)
    net = D["net"][0]
    rect(c, X(4), z, w, -net * k * e, WHITE, f * 0.12, 4)
    rect(c, X(4) + 1.5, z + 1.5, w - 3, max(0, -net * k * e - 3), WHITE, f, 4, 3)
    txt(c, "net", X(4) + w / 2, 590, "s", 25, WHITE, f, 0.5)
    txt(c, f"{'−' if net < 0 else ''}{abs(net):,.0f}", X(4) + w, z - 16, "b", 32, WHITE, f * P(e, 0.8, 1), 1)
    # the benefit for hospital stays
    b0, b1, b2, b3 = on[3], T("times the days"), T("times five thousand"), T("comes to")
    f = a * ap(t, b0)
    card(c, 1196, 622, 628, 196, BLUE, f, 18)
    txt(c, "Hospital benefit", 1224, 666, "s", 28, WHITE, f)
    for (n, l, x, ww), s in zip(
        (("0.388%", "chance", 1220, 128), ("15.2", "days paid", 1380, 112), (yen(DAY), "a day", 1524, 124)), (b0, b1, b2)
    ):
        g = a * ap(t, s)
        rect(c, x, 690, ww, 98, INK, g, 12)
        txt(c, n, x + ww / 2, 736, "b", 31, BLUE, g, 0.5)
        txt(c, l, x + ww / 2, 770, "r", 22, SOFT, g, 0.5)
        if x > 1220:
            txt(c, "×", x - 16, 748, "b", 30, SOFT, g, 0.5)
    g = a * ap(t, b3)
    txt(c, "=", 1670, 748, "b", 30, SOFT, g, 0.5)
    txt(c, f"¥{D['hosp'][0]:.0f}", 1804, 751, "b", 46, BLUE, g, 1)
    f = a * ap(t, on[7])
    txt(c, "Still in force", 1206, 874, "s", 29, TEAL, f)
    e = io(P(t, on[7], on[7] + 1.2))
    v = lerp(1, D["pif"][1], e)
    rect(c, 1206, 894, 618, 28, INK, f, 14)
    rect(c, 1206, 894, 618 * v, 28, TEAL, f, 14)
    txt(c, f"{v:.2%}", 1824, 874, "b", 36, TEAL, f, 1)
    txt(c, "Amounts in yen", 1824, 958, "r", 23, MUTED, q, 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1, led, half = T("And so it goes", 0.1), T("up to age", 1.2), T("Alongside", -0.1), T("even at the very")
    s = (N - 8) * io(P(t, s0, s1)) ** 1.7
    last = min(N - 1, int(s) + 7) if t > s0 else 0
    hl = P(t, led, led + 0.4)
    cols = (
        ("t", 166, WHITE),
        ("age", 242, SOFT),
        ("in force", 406, TEAL),
        ("deaths", 564, RED),
        ("lapses", 722, PINK),
        ("next month", 892, TEAL),
        ("days paid", 1034, BLUE),
        ("cash flow", 1214, WHITE),
    )
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    rect(c, 908, 234, 138, 694, BLUE, a * hl * 0.16, 10)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 24, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == 0 else ap(t, T("The next month") + 0.1 + min(i - 1, 5) * 0.22))
        nxt = D["pif"][i + 1] if i + 1 < N else 0.0
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        for (n, x, col), v in zip(
            cols,
            (
                f"{i:,}",
                str(40 + i // 12),
                f"{D['pif'][i]:.6f}",
                f"{D['dead'][i]:.6f}",
                f"{D['lapsed'][i]:.6f}",
                f"{nxt:.6f}",
                f"{D['sick'][i + 1]:.2f}",
                f"{'−' if D['net'][i] < 0 else ''}{abs(D['net'][i]):,.2f}",
            ),
        ):
            txt(c, v, x, y + 4, "M" if n in ("next month", "days paid") else "m", 23.5, col, vis, 1)
    for i in range(3):  # what is left at the end of month i is in force at the start of month i + 1
        e = P(t, T("The next month", 0.1 + i * 0.3), T("The next month", 0.6 + i * 0.3))
        y = Y + (i - s) * RH + 52
        if y > 200:
            poly(
                c,
                [(898, y - 4), (904, y - 4), (904, y + 24), (420, y + 24), (420, y + RH - 4), (414, y + RH - 4)],
                TEAL,
                a * 0.9,
                3,
                e,
            )
    c.restore()
    x0, w = 1284, 540  # the chart; the ledger's card is as wide, and its grid narrower
    X = lambda i: x0 + i / (N - 1) * w
    e = a * ap(t, s0 - 0.3)
    txt(c, f"{last + 1:,}", 1824, 296, "b", 92, WHITE, e, 1)
    txt(c, "months calculated", 1824, 338, "r", 27, MUTED, e, 1)
    z, H_ = 610, 220
    F_ = lambda v: z - v * H_
    line(c, x0, z, x0 + w, z, MUTED, e, 2)
    line(c, x0, F_(1), x0 + w, F_(1), LINE, e, 1.5)
    txt(c, "100%", x0 + w, F_(1) - 10, "r", 22, MUTED, e, 1)
    for g_ in (40, 65, 90, 116):
        txt(c, str(g_), X((g_ - 40) * 12 if g_ < 116 else N - 1), z + 32, "r", 23, MUTED, e, 0 if g_ == 40 else 1 if g_ == 116 else 0.5)
    L = [(X(i), F_(D["pif"][i])) for i in sorted(set(range(0, last, 6)) | {0, last})]
    area(c, L, [(x, z) for x, _ in L], TEAL, e * 0.22)
    poly(c, L, TEAL, e, 5)
    circ(c, *L[-1], 9, TEAL, e)
    txt(c, "Policies in force, by age", X(170), F_(0.62), "s", 27, TEAL, e)
    # the ledger of days paid, against the lifetime limit
    f = a * ap(t, led)
    m = N * io(P(t, led + 0.6, half + 1.0))
    n = D["sick"][min(N, int(m))]
    card(c, 1268, 672, 556, 264, BLUE, f, 18, INK)
    txt(c, "Days paid for illness", 1292, 716, "s", 28, WHITE, f)
    txt(c, f"{n:,.0f} of {LIFE:,}", 1800, 717, "b", 34, BLUE, f, 1)
    _lifetime(c, 1292, 740, f, n, 508 / 73, 508 / 73 - 1.4, 8)
    txt(c, f"on average, to age {min(116, 40 + int(m) // 12)}", 1292, 912, "r", 25, SOFT, f)
    txt(c, f"{n / LIFE:.0%} of the limit", 1800, 912, "s", 27, BLUE, a * ap(t, half), 1)


# a thousand policies: whole policies leave as the model's in-force count falls, a death whenever the model's deaths add up to one
# more; and a stay in hospital, of one of the policies then in force, whenever the model's stays add up to one more
def _fates():
    fate, dead, k, cum = {}, 0, 0, 0.0
    rng = np.random.default_rng(5)
    order = rng.permutation(1000)
    stays, cs = [], 0.0
    for m in range(N):
        cs += D["stays"][m] * 1000
        while len(stays) < round(cs):
            stays.append((m, int(order[rng.integers(min(k, 999), 1000)])))
        cum += D["dead"][m] * 1000
        now, nxt = round(D["pif"][m] * 1000), round((D["pif"][m + 1] if m + 1 < N else 0.0) * 1000)
        for _ in range(now - nxt):
            d = dead < round(cum)
            dead += d
            fate[int(order[k])] = (m, bool(d))
            k += 1
    return fate, stays


FATE, STAYS = _fates()
_x = sorted(FATE.values())
GONE = [[sum(1 for m, d in _x if m < k and d == w) for k in range(N + 1)] for w in (False, True)]  # lapsed and died by month k
NSTAY = [sum(1 for m, _ in STAYS if m < k) for k in range(N + 1)]
_d = [a * b * 1000 for a, b in zip(D["stays"], D["paid"])]
PAID = [sum(_d[i : i + 12]) for i in range(0, N, 12)]  # the paid days of a thousand policies, by age
LATE = sum(PAID[25:]) / sum(PAID)
assert len(STAYS) == round(sum(D["stays"]) * 1000) and GONE[0][N] + GONE[1][N] == 1000


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    go, zero, cost, many, over, left = (
        T("Over the years", -0.2),
        T("Nothing is paid", -0.1),
        T("The cost lies", -0.1),
        T("more than eighteen"),
        T("And over half", -0.1),
        T("when only"),
    )
    mi = N * P(t, go, zero + 0.2) ** 1.1
    k = min(N, int(mi))
    speed = N / (zero + 0.2 - go)
    swap = io(P(t, cost, cost + 0.8))  # the policies make room for the stays
    if swap < 1:
        lit = {i: clamp(1.4 - (mi - m) / speed / 0.22) for m, i in STAYS if m <= mi and (mi - m) / speed < 0.31}
        for i in range(1000):
            x, y = 107 + i % 50 * 22, 251 + i // 50 * 22
            e = a * ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35) * (1 - swap)
            m, d = FATE[i]
            u = clamp((mi - m) / 26) if mi > m else 0
            if u <= 0:
                h = lit.get(i, 0) if t > go else 0
                circ(c, x, y, 7.5 + 2.5 * h, mix(TEAL, BLUE, clamp(h * 1.5)), e)
            elif d:
                circ(c, x, y, 7.5, RED, e)
            else:
                circ(c, x, y, 7.5, mix(PINK, DIM, P(u, 0.4, 1)), e * lerp(1, 0.4, P(u, 0.4, 1)))
    if swap > 0:  # one square for each stay, in order of age
        n = len(STAYS) * io(P(t, cost + 0.3, many + 1.1))
        for i in range(int(n)):
            rect(c, 99 + i % 70 * 15.55, 243 + i // 70 * 16.3, 12, 12.6, BLUE, a * swap * min(1, n - i), 3)
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(min(116, 40 + k // 12)), 1824, 146, "b", 72, WHITE, q, 1)
    lp, dd = GONE[0][k], GONE[1][k]
    nothing = ap(t, zero)
    for j, (n, l, l2, v, col, tt) in enumerate(
        (
            ("In force", "premiums of ¥2,100 a month", None, 1000 - lp - dd, TEAL, t0 + 0.4),
            ("Lapsed", "stopped paying", "nothing is paid", lp, PINK, go),
            ("Ended in death", "no death benefit", "nothing is paid", dd, RED, go),
            ("Hospital stays", f"{yen(DAY)} a day, and surgery", None, NSTAY[k], BLUE, go),
        )
    ):
        f = a * ap(t, tt)
        y = 232 + j * 112
        hot = P(t, cost, cost + 0.4) if j == 3 else 0
        f *= 1 if j == 3 else lerp(1, 0.55, P(t, cost, cost + 0.4))
        card(c, 1254, y, 570, 100, col, f, 16, mix(PANEL, col, 0.24 * hot))
        txt(c, n, 1284, y + 45, "s", 32, WHITE, f)
        if l2:
            txt(c, l, 1284, y + 78, "r", 24, MUTED, f * (1 - P(t, zero - 0.25, zero)))
            txt(c, l2, 1284, y + 78, "s", 24, WHITE, f * nothing)
        else:
            txt(c, l, 1284, y + 78, "r", 24, MUTED if j == 0 else SOFT, f)
        txt(c, f"{v:,}", 1796, y + 71, "b", 60, col, f, 1)
    # by age: the policies left, and the days paid
    X0, BW = 260, 1564 / 77
    X = lambda age: X0 + (age - 40) * BW
    z1, z2, h1, h2 = 826, 948, 104, 100
    split = P(t, over, over + 0.5)
    txt(c, "In force", 96, z1 - 40, "s", 28, TEAL, q)
    txt(c, "Paid days", 96, z2 - 40, "s", 28, BLUE, q)
    line(c, X0, z1, X(117), z1, MUTED, q, 2)
    line(c, X0, z2, X(117), z2, MUTED, q, 2)
    pts = [(X(40 + m / 12), z1 - h1 * D["pif"][m]) for m in sorted(set(range(0, min(k, N - 1) + 1, 4)) | {min(k, N - 1)})]
    if len(pts) > 1:
        area(c, pts, [(x, z1) for x, _ in pts], TEAL, a * 0.25)
        poly(c, pts, TEAL, a, 4)
    for i, v in enumerate(PAID):
        e = clamp((mi - i * 12) / 12)
        h = h2 * v / max(PAID) * e
        rect(c, X(40 + i) + 2, z2 - h, BW - 4, h, BLUE, a * (1 if i >= 25 else lerp(1, 0.4, split)), 3)
    for g in range(40, 117, 10):
        txt(c, str(g), X(g), 980, "r", 23, MUTED, q, 0.5)
    f = a * split
    line(c, X(65), 716, X(65), z2, WHITE, f, 3, [9, 8])
    txt(c, f"{LATE:.0%} of the paid days", X(65) + 560, z2 - 62, "b", 34, WHITE, f)
    f = a * ap(t, left)
    circ(c, X(65), z1 - h1 * D["pif"][300], 10, TEAL, f)
    txt(c, f"at 65, {D['pif'][300]:.0%} of the policies are left", X(65) + 24, z1 - h1 * D["pif"][300] - 18, "b", 34, WHITE, f)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    first, next_, t70, t75, early = (
        T("The first year", -0.1),
        T("For the next", -0.1),
        T("From seventy", -0.1),
        T("And from seventy-five", -0.1),
        T("That is what", -0.1),
    )
    z = io(P(t, next_ - 0.3, next_ + 1.0))  # the first year needs a scale that hides the others, so the chart zooms in after it
    X0, BW, Z, K = 212, 20.9, lerp(424, 552, z), lerp(0.0069, 0.0131, z)
    low = lerp(900, 690, z)
    X = lambda i: X0 + i * BW
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(0, 214, W, low - 214))
    for v in range(-60000, 20001, 10000):
        line(c, X0, Z - v * K, X(77), Z - v * K, MUTED if v == 0 else LINE, q, 2 if v == 0 else 1.2)
        al = 1 - z if v % 20000 else 1
        txt(c, yen(v), X0 - 14, Z - v * K + 8, "r", 23, MUTED, q * al, 1)
    show = lambda i: t0 + 0.5 if i == 0 else next_ + 0.3 + (i - 1) * 0.07 if i < 30 else t70 + (i - 30) * 0.035
    for i in range(77):
        g = lambda d: out(P(t, show(i) + d, show(i) + d + 0.5))
        x, w = X(i) + 2, BW - 4
        h = YR["prem"][i] * K * g(0)
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        d2 = first - show(0) if i == 0 else 0.1
        v = YR["ben"][i] * K * g(d2)
        rect(c, x, Z, w, v, BLUE, a, 3)
        rect(c, x, Z + v + 1, w, YR["cost"][i] * K * g(d2 + 0.15), MUTED, a, 3)
    pts = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(77)]
    n = sum(clamp((t - show(i) - 0.3) / 0.1) for i in range(77))
    poly(c, pts, INK, a * 0.6, 9, clamp(n - 1, 0, 76) / 76)
    poly(c, pts, WHITE, a, 4, clamp(n - 1, 0, 76) / 76)
    c.restore()
    for l, col, x in (("Premiums", AMBER, 940), ("Benefits", BLUE, 1130), ("Commission and expenses", MUTED, 1304), ("Net", WHITE, 1744)):
        rect(c, x, 192, 22, 22, col, q, 5) if col != WHITE else line(c, x - 8, 203, x + 20, 203, WHITE, q, 5)
        txt(c, l, x + 32, 212, "s", 26, WHITE, q)
    # the first year
    f = a * ap(t, first + 0.3) * (1 - P(t, next_ - 0.4, next_))
    for j, (s, col) in enumerate(
        (
            (f"{yen(YR['prem'][0])} of premiums", AMBER),
            (f"{yen(YR['ben'][0])} of benefits", BLUE),
            (f"{yen(D['comm'][0])} of commission", SOFT),
            (f"{yen(YR['cost'][0] - D['comm'][0])} to set up and run the policy", SOFT),
        )
    ):
        g = f * ap(t, first + 0.3 + j * 0.45)
        txt(c, s, X(1) + 26, (Z - 70 if j == 0 else Z + 40 + j * 62), "s", 34, col, g)
    txt(c, f"net {yen(YR['net'][0])}", X(1) + 26, Z + 310, "b", 46, WHITE, f * ap(t, first + 2.2))
    g = a * ap(t, t70 + 0.4) * (1 - 0.6 * ap(t, t75))
    circ(c, X(30), Z - (YR["net"][29] + YR["net"][30]) / 2 * K, 15, WHITE, g, 4)
    # benefits against premiums
    f = a * ap(t, t75)
    mir = [(X(i) + BW / 2, Z - YR["ben"][i] * K) for i in range(77)]
    e = io(P(t, t75 - 0.2, t75 + 1.4))
    poly(c, mir, INK, f, 9, e)
    poly(c, mir, BLUE, f, 5, e)
    g = a * ap(t, t75 + 0.9)
    x, y = X(35), Z - YR["prem"][35] * K
    circ(c, x, y - 4, 18, WHITE, g, 4)
    line(c, x + 12, y - 20, x + 76, y - 116, WHITE, g, 2.5)
    txt(c, "From 75, benefits exceed premiums", x + 86, y - 122, "s", 30, WHITE, g)
    for g_ in range(40, 117, 10):
        txt(c, str(g_), X(g_ - 40) + BW / 2, low + 30, "r", 23, MUTED, q, 0.5)
    txt(c, "age", X0 - 14, low + 30, "r", 23, MUTED, q, 1)
    # three phases
    net = YR["net"]
    for x, x1, n, v, l, tt, col in (
        (96, 400, "First year", net[0], "an outlay", next_ + 0.4, SOFT),
        (424, 1104, "Ages 41 to 69", sum(net[1:30]), "more comes in than goes out", next_ + 1.0, AMBER),
        (1128, 1824, "From age 70", sum(net[30:]), "more goes out than comes in", t70 + 0.3, BLUE),
    ):
        f = a * ap(t, tt)
        hot = P(t, early, early + 0.4) if x > 96 else 0
        card(c, x, 752, x1 - x, 190, col, f, 18, mix(PANEL, col, 0.16 * hot))
        txt(c, n, x + 30, 800, "s", 30, WHITE, f)
        txt(c, f"{'+' if v > 0 else ''}{yen(v)}", x + 30, 868, "b", 50 if x > 96 else 46, col, f)
        txt(c, l, x + 30, 914, "r", 26, SOFT, f)
    f = a * ap(t, early)
    txt(c, "pays for", 1012, 836, "s", 28, WHITE, f, 0.5)
    arrow(c, 944, 858, 1080, 858, WHITE, f, 5, P(t, early, early + 0.5))
    txt(c, "Projection[1], expected amounts per year for one policy, undiscounted", 96, 980, "r", 23, MUTED, q)


def s_more(c, t, a, t0):
    T = lambda w, d=0: at("more", w, d)
    head(c, t, a, t0, "The results", "What if more people go into hospital?")
    q = a * ap(t, t0 + 0.2)
    ten, half, fifth = T("Raise the chance", -0.1), T("and half of"), T("Raise it by", -0.1)
    x0, wd = 96, 1728
    k = (wd - 12) / D["more"][0]["prem"]
    xp = x0 + D["more"][0]["prem"] * k
    txt(c, f"Premiums over the whole policy: {yen(D['more'][0]['prem'])}", x0, 250, "s", 32, AMBER, q)
    line(c, x0, 274, xp, 274, AMBER, q, 5)
    line(c, x0, 264, x0, 284, AMBER, q, 5)
    line(c, xp, 264, xp, 284, AMBER, q, 5)
    line(c, xp, 284, xp, 930, AMBER, q, 3, [9, 9])
    for j, (r, n, s, s2) in enumerate(
        zip(D["more"], ("As expected", "A tenth more hospital stays", "A fifth more hospital stays"), (t0 + 0.5, ten, fifth), (t0 + 1.6, half, fifth + 1.2))
    ):
        y = 318 + j * 214
        f = a * ap(t, s)
        e = io(P(t, s, s + 1.1))
        u = lambda key: lerp(D["more"][0][key], r[key], e)  # grows out of the expected case
        txt(c, n, x0, y + 34, "b", 36, WHITE, f)
        b, co = u("ben") * k, u("cost") * k
        rect(c, x0, y + 56, b - 3, 92, BLUE, f, 8)
        rect(c, x0 + b, y + 56, co - 3, 92, MUTED, f, 8)
        m = xp - x0 - b - co
        if m > 0:
            rect(c, x0 + b + co, y + 56, m, 92, GREEN, f, 8)
        else:
            rect(c, xp, y + 56, -m + 1, 92, RED, f, 2)
        txt(c, f"Benefits {yen(u('ben'))}", x0 + 28, y + 114, "b", 34, INK, f)
        txt(c, f"Costs {yen(u('cost'))}", x0 + b + 28, y + 114, "b", 34, INK, f)
        g = a * ap(t, s2)
        col = GREEN if r["net"] > 0 else RED
        txt(c, yen(r["net"]), xp - 16, y + 38, "b", 50, col, g, 1)
        txt(c, "left for the insurer", xp - 16 - tw(yen(r["net"]), "b", 50) - 18, y + 36, "r", 28, SOFT, g, 1)
    txt(c, "Amounts for one policy, undiscounted. The chance is raised at every age.", 96, 980, "r", 23, MUTED, q)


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
            ("Medical_JP_S", "the model", "the model"),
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
    txt(c, "jplib/products/medical", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "level"), ("The model", "model", "repeat"), ("The results", "thousand", "more")],
)
