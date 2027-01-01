"""Unit-Linked Bond explainer: the product, and the ULB_UK_S model of uklib."""

import math

import skia

from videokit import *

# a little longer on the pictures whose last figures come with the last words
film = Film(
    __file__,
    hold=dict(cover=0.6, tax=1.0, charges=1.4, segments=1.6, month=0.6, split=0.5, life=0.7, insurer=1.6, what=0.4),
)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber what is paid in, teal the units and the fund they stand for, lime what the fund
# earns, red tax, peach the fund's costs, purple the insurer's charge, pink what the investor takes out, blue the death
# benefit, grey the insurer's expenses.
D = film.data
B_, KEPT = D["bond"], D["kept"]  # model point 1, the bond of the video, and model point 2, with nothing taken out
Y_, M_, TOT = D["year"], D["month"], D["total"]
PAID, N, AGE0 = D["premium"], D["n"], D["age0"]
PEACH, GREY = (251, 146, 90), (120, 133, 152)
gbp = lambda v, d=0: f"{'−' if v < 0 else ''}£{abs(v):,.{d}f}"
pct = lambda v, d=0: f"{v:+.{d}%}".replace("-", "−")


def person(c, x, y, s, col, a):
    """a head and shoulders, s wide, standing on y"""
    circ(c, x, y - s * 0.87, s * 0.25, col, a)
    p = skia.Path()
    p.moveTo(x - s / 2, y)
    p.cubicTo(x - s / 2, y - s * 0.74, x + s / 2, y - s * 0.74, x + s / 2, y)
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a))


def frame_line(c, x, y, w, h, r, col, a, sw, p):
    """the outline of a rounded box, drawn up to fraction p"""
    if a > 0.004 and p > 0:
        q = skia.Path()
        q.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r)
        n = 2 * (w + h) - (8 - 2 * math.pi) * r
        c.drawPath(q, pt(col, a, sw, True, [max(0.1, p * n), 2 * n]))


def grid(c, x0, x1, Y, ticks, a, z=23):
    for v, l in ticks:
        line(c, x0, Y(v), x1, Y(v), LINE, a, 1.5)
        txt(c, l, x0 - 14, Y(v) + 8, "r", z, MUTED, a, 1)


def cross(c, x, y, s, col, a, w=5):
    line(c, x - s, y - s, x + s, y + s, col, a, w)
    line(c, x - s, y + s, x + s, y - s, col, a, w)


def upto(v, m):
    """the points (month, value) of a monthly series up to month m, which may fall between two months"""
    k = min(int(m), len(v) - 1)
    L = [(i, v[i]) for i in range(k + 1)]
    if m > k and k + 1 < len(v):
        L.append((m, lerp(v[k], v[k + 1], m - k)))
    return L


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "United Kingdom", 104, 236 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Unit-Linked", "Bond")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 412 + i * 180 + 30 * (1 - v), "b", 176, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 728 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uklib · ULB_UK_S", 104, 806 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # an investment, and the policy drawn around it
    x, y, w, h = 1184, 262, 620, 560
    inv, pol, lump = T("an investment", -0.2), T("inside a life", -0.2), T("to invest", -0.2)
    box = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 34, 34)
    c.drawRRect(box, pt(INK, a * ap(t, pol) * 0.7))
    up = 46 * io(P(t, lump + 0.5, lump + 1.5))  # the lump sum goes in
    L = [(x + i / 24 * w, y + h - 150 - 300 * v_ - up - 5 * wig(t * 0.1 + i * 0.13)) for i, v_ in enumerate(JAG)]
    n = io(P(t, inv, inv + 1.7)) * 24
    k = int(n)
    Q = L[: k + 1] + ([(lerp(L[k][0], L[k + 1][0], n - k), lerp(L[k][1], L[k + 1][1], n - k))] if k < 24 else [])
    c.save()
    c.clipRRect(box, True)
    area(c, Q, [(u, y + h) for u, _ in Q], TEAL, a * 0.5)
    c.restore()
    if n > 0:
        poly(c, Q, TEAL, a, 9)
        circ(c, *Q[-1], 13, WHITE, a * (1 - P(t, pol, pol + 0.5)))
    txt(c, "Investment", x + w / 2, y + h - 52, "b", 64, WHITE, a * ap(t, inv + 0.7), 0.5)
    frame_line(c, x, y, w, h, 34, BLUE, a, 9, io(P(t, pol, pol + 1.3)))
    txt(c, "Life insurance policy", x + 38, y + 72, "b", 42, BLUE, a * ap(t, pol + 0.6))
    f = a * ap(t, lump)
    xx = x + w - 62
    txt(c, "Lump sum", xx - 26, y - 62, "b", 42, AMBER, f, 1)
    arrow(c, xx, y - 104, xx, y + 170, AMBER, f, 9, io(P(t, lump + 0.1, lump + 0.9)))


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "A lump sum, invested")
    no, man, pay, buy, wo, up, dn, loss, end, cash, dies = (
        T(w, -0.1)
        for w in (
            "nothing is lent",
            "The investor",
            "pays in",
            "It buys units",
            "and the bond is worth",
            "If the fund",
            "If it goes down",
            "the loss is",
            "And there is",
            "until he cashes",
            "or dies",
        )
    )
    f = a * ap(t, no)
    w_ = tw("Not a loan", "s", 32)
    cross(c, 1824 - w_ - 34, 158, 11, RED, f)
    txt(c, "Not a loan", 1824, 170, "s", 32, WHITE, f, 1)
    # the investor
    f = a * ap(t, t0 + 0.3) * lerp(0.45, 1, P(t, man, man + 0.4))
    card(c, 96, 232, 360, 556, mix(LINE, AMBER, P(t, pay, pay + 0.4)), f, 20)
    f = a * ap(t, man)
    person(c, 276, 480, 160, SOFT, f)
    txt(c, "Man, 65", 276, 536, "s", 32, WHITE, f, 0.5)
    f = a * ap(t, pay)
    txt(c, "pays in, once", 276, 624, "r", 30, SOFT, f, 0.5)
    txt(c, gbp(PAID), 276, 700, "b", 66, AMBER, f, 0.5)
    # his units
    pr = lambda s: (
        month_at(s, [(up, 1.0), (up + 1.9, 1.24), (dn, 1.2), (loss + 1.0, 0.8), (EN["product"], 0.84)])
        + 0.014 * wig(s * 0.35) * P(s, wo, wo + 1)
    )
    s1 = end + 1.2  # when the chart ends
    p = pr(min(t, s1))
    f = a * ap(t, t0 + 0.4) * lerp(0.45, 1, P(t, buy, buy + 0.4))
    line(c, 456, 510, 536, 510, LINE, a * ap(t, pay), 5)
    card(c, 536, 232, 560, 556, mix(LINE, TEAL, P(t, buy, buy + 0.4)), f, 20)
    txt(c, "Units in a fund", 816, 290, "b", 38, TEAL, f, 0.5)
    for i in range(3):
        v = (t * 0.7 + i / 3) % 1
        circ(c, lerp(456, 536, v), 510, 9, AMBER, a * ap(t, pay + 0.2) * (1 - P(t, wo, wo + 0.5)))
    for i in range(100):
        e = ap(t, buy + 0.1 + (i // 10 + i % 10) * 0.05, 0.35)
        circ(c, 634 + i % 10 * 40.5, 344 + i // 10 * 37, 15.4 * math.sqrt(p) * e, TEAL, a)
    f = a * ap(t, wo)
    txt(c, "100,000 units", 566, 758, "s", 29, WHITE, f)
    txt(c, f"× £{p:.2f} each", 1066, 758, "s", 29, WHITE, f, 1)
    # and what they are worth
    X0, X1 = 1306, 1790
    f = a * ap(t, t0 + 0.5) * lerp(0.45, 1, P(t, wo, wo + 0.4))
    card(c, 1176, 232, 648, 556, mix(LINE, TEAL, P(t, wo, wo + 0.4)), f, 20)
    txt(c, "What the bond is worth", 1210, 290, "s", 32, SOFT, f)
    f = a * ap(t, wo)
    low = p < 1 and t > dn
    txt(c, gbp(round(p * PAID, -2)), 1210, 358, "b", 56, mix(WHITE, RED, P(1 - p, 0, 0.06)) if low else WHITE, f)
    V = lambda v: 560 - (v - 1) * 620
    grid(c, X0, X1, V, [(v, f"£{v * 100:.0f}k") for v in (0.8, 1.0, 1.2)], f)
    line(c, X0, V(1), X1, V(1), AMBER, f, 3, [12, 10])
    txt(c, "paid in", X1, V(1) - 14, "s", 25, AMBER, f, 1)
    Xs = lambda s: lerp(X0, X1, (s - wo) / (s1 - wo))
    if t > wo:
        u = min(t, s1)
        k = max(2, int((u - wo) * 14))
        Q = [(Xs(lerp(wo, u, i / k)), V(pr(lerp(wo, u, i / k)))) for i in range(k + 1)]
        lo = [(x, max(y, V(1))) for x, y in Q]
        area(c, lo, [(x, V(1)) for x, _ in Q], RED, a * 0.35 * ap(t, loss))
        poly(c, Q, TEAL, a, 6)
        circ(c, *Q[-1], 10, TEAL, a)
    txt(c, "his loss", X1 - 58, V(0.9), "s", 29, WHITE, a * ap(t, loss + 0.5), 0.5)
    txt(c, "a made-up example", 1210, 766, "r", 23, MUTED, f)
    # how long it runs
    f = a * ap(t, end)
    e = io(P(t, end, end + 1.3))
    txt(c, "No end date", 96, 888, "b", 38, WHITE, f)
    circ(c, 372, 876, 11, WHITE, f)
    txt(c, "65", 372, 924, "s", 26, SOFT, f, 0.5)
    arrow(c, 372, 876, 1824, 876, WHITE, f, 5, e)
    for x, s, l, col in ((1130, cash, "until he cashes it in", PINK), (1560, dies, "or dies", BLUE)):
        g = a * ap(t, s)
        circ(c, x, 876, 15, col, g)
        txt(c, l, x, 932, "s", 31, col, g, 0.5)


def s_cover(c, t, a, t0):
    T = lambda w, d=0: at("cover", w, d)
    head(c, t, a, t0, "The insurance", "A very thin layer")
    dth, pl, hun, hp = (
        T("At death", -0.1),
        T("plus a tenth", -0.1),
        T("On a hundred", -0.1),
        T("that is a hundred", -0.1),
    )
    x, y, w, h = 150, 300, 330, 600
    q = a * ap(t, t0 + 0.2)
    g = skia.Paint(
        AntiAlias=True,
        Shader=skia.GradientShader.MakeLinear(
            [(0, y), (0, y + h)], [skia.Color(*TEAL, int(235 * q)), skia.Color(22, 100, 95, int(235 * q))]
        ),
    )
    e = io(P(t, t0 + 0.2, t0 + 1.1))
    c.drawRect(skia.Rect.MakeXYWH(x, y + h * (1 - e), w, h * e), g)
    wrap(c, ("The value", "of the units"), x + w / 2, y + 290, "b", 44, WHITE, a * ap(t, t0 + 0.8), 0.5)
    txt(c, gbp(PAID), x + w / 2, y + 430, "b", 50, WHITE, a * ap(t, t0 + 0.9), 0.5)
    thin = a * ap(t, T("is thin", -0.3))
    rect(c, x, y - 0.6, w, 0.6, BLUE, thin)  # to scale: a tenth of a per cent of 600 pixels
    # the same edge, a hundred times larger
    cx, cy, r = 830, 470, 210 * out(P(t, pl - 0.5, pl + 0.3))
    f = a * P(t, pl - 0.5, pl - 0.1)
    circ(c, x + w, y, 15, WHITE, thin, 4)
    if r > 4:
        for s in (-1, 1):
            line(c, x + w + 6, y + 14 * s, cx - r * 0.55, cy + s * r * 0.83, WHITE, f * 0.5, 2.5)
        c.save()
        p = skia.Path()
        p.addCircle(cx, cy, r)
        c.clipPath(p, True)
        circ(c, cx, cy, r, INK, f)
        rect(c, cx - r, cy + 30, r, 2 * r, TEAL, f)
        rect(c, cx - r, cy - 30, r, 60, BLUE, f)
        c.restore()
        circ(c, cx, cy, r, WHITE, f, 6)
        txt(c, "+ 0.1%", cx + 22, cy + 16, "b", 46, BLUE, a * ap(t, pl + 0.1))
    txt(c, "a hundred times larger", cx, cy + 266, "r", 27, SOFT, a * ap(t, pl + 0.1), 0.5)
    # what is paid
    X0, X1 = 1180, 1824
    f = a * ap(t, t0 + 0.4) * lerp(0.45, 1, P(t, dth, dth + 0.4))
    card(c, X0, 262, X1 - X0, 600, mix(LINE, BLUE, P(t, dth, dth + 0.4)), f, 20)
    txt(c, "At death, the bond pays", X0 + 40, 334, "b", 40, WHITE, f)
    f = a * ap(t, T("the value of", -0.1))
    txt(c, "the value of the units", X0 + 40, 436, "r", 30, SOFT, f)
    txt(c, gbp(PAID), X1 - 40, 440, "b", 48, TEAL, f, 1)
    f = a * ap(t, pl)
    txt(c, "plus a tenth of a per cent", X0 + 40, 526, "r", 30, SOFT, f)
    s = 1 + 0.25 * math.sin(math.pi * P(t, hp, hp + 0.7))
    txt(c, gbp(PAID / 1000), X1 - 40, 530, "b", round(48 * s), BLUE, a * ap(t, hun + 0.3), 1)
    f = a * ap(t, hp)
    line(c, X0 + 40, 582, X1 - 40, 582, LINE, f, 2)
    txt(c, gbp(PAID * 1.001), X1 - 40, 672, "b", 78, WHITE, f, 1)
    txt(c, "On some bonds the extra is 1%.", X0 + 40, 806, "r", 27, MUTED, f)


def policy(c, x, y, w, h, a):
    """the picture of the title scene: an investment inside a life insurance policy"""
    box = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), w * 0.055, w * 0.055)
    c.drawRRect(box, pt(INK, a * 0.7))
    L = [(x + i / 24 * w, y + h * (0.75 - 0.53 * v)) for i, v in enumerate(JAG)]
    c.save()
    c.clipRRect(box, True)
    area(c, L, [(u, y + h) for u, _ in L], TEAL, a * 0.5)
    c.restore()
    poly(c, L, TEAL, a, 7)
    frame_line(c, x, y, w, h, w * 0.055, BLUE, a, 8, 1)


def s_tax(c, t, a, t0):
    T = lambda w, d=0: at("tax", w, d)
    head(c, t, a, t0, "Why a bond?", "The tax can wait")
    yr, no, last, car, but, end, gain, inc = (
        T(w, -0.1)
        for w in (
            "Each year",
            "with no tax",
            "That lasts",
            "and whatever",
            "But the tax",
            "When the bond",
            "the whole gain",
            "counts as income",
        )
    )
    # the question
    q = a * (1 - P(t, yr - 0.5, yr - 0.15))
    if q > 0:
        v = ap(t, t0 + 0.2)
        policy(c, 450, 300 + 20 * (1 - v), 560, 480, q * v)
        txt(c, "Investment", 730, 730, "b", 60, WHITE, q * ap(t, T("an investment", -0.1)), 0.5)
        txt(c, "Life insurance", 494, 374, "b", 40, BLUE, q * ap(t, T("inside insurance", -0.1)))
        txt(
            c,
            "?",
            1120,
            676,
            "b",
            380,
            AMBER,
            q * ap(t, T("why", 0)) * (1 - P(t, T("Above all"), T("Above all") + 0.3)),
        )
        v = ap(t, T("Above all", 0.1))
        txt(c, "Tax", 1090, 630 + 20 * (1 - v), "b", 250, RED, q * v)
    k = P(t, yr - 0.2, yr + 0.3)
    if k == 0:
        return
    # five per cent a year
    f = a * k
    card(c, 96, 228, 1104, 342, PINK, f, 20)
    txt(c, "Each year, 5% of what he paid in", 130, 290, "b", 38, WHITE, f)
    txt(c, gbp(PAID * 0.05), 1166, 294, "b", 50, PINK, f, 1)
    X = lambda i: 130 + i * 52.2
    n = 1 + 19 * P(t, no, last + 1.5)  # the years so far
    for i in range(20):
        rect(c, X(i), 322, 44, 62, DIM, f * 0.6, 6, 2)
        rect(c, X(i), 322, 44, 62, PINK, f * P(t, yr + 0.3, yr + 0.7) * clamp(n - i), 6)
        if i in (0, 4, 9, 14, 19):
            txt(
                c,
                f"year {i + 1}" if i == 0 else str(i + 1),
                X(i) + (0 if i == 0 else 22),
                414,
                "r",
                24,
                MUTED,
                f,
                0 if i == 0 else 0.5,
            )
    g = a * ap(t, no)
    check(c, 148, 478, 15, GREEN, g, P(t, no, no + 0.4), 6)
    wrap(c, ("no tax to pay", "at the time"), 182, 474, "s", 30, WHITE, g, 0, 1.25)
    g = a * ap(t, last)
    txt(c, "20 years × £5,000", 838, 496, "s", 34, SOFT, g, 1)
    txt(c, f"= {gbp(PAID)}", 1166, 500, "b", 50, PINK, g, 1)
    txt(c, "all of what he paid in", 1166, 542, "r", 25, SOFT, g, 1)
    # what he leaves for later
    h = P(t, car, car + 0.4)
    f = a * k * lerp(0.4, 1, h)
    card(c, 96, 594, 1104, 352, mix(LINE, PINK, h), f, 20)
    txt(c, "What he doesn’t use carries forward", 130, 654, "b", 38, WHITE, f)
    B0, U, BW = 898, 46, 120
    for i in range(4):
        x = 130 + i * 170
        txt(c, f"year {i + 1}", x + BW / 2, 930, "r", 24, MUTED, a * k * h, 0.5)
        e = ap(t, car + 0.3 + i * 0.25)
        if i < 3:
            m = io(P(t, car + 1.5 + i * 0.2, car + 2.3 + i * 0.2))  # the unused allowance moves to year 4
            c.drawRoundRect(
                skia.Rect.MakeXYWH(x, B0 - U, BW, U - 6), 6, 6, pt(PINK, a * k * e * 0.55, 2.5, False, [9, 7])
            )
            if m > 0:
                xx = lerp(x, 130 + 3 * 170, m)
                yy = lerp(B0 - U, B0 - U * (i + 2), m)
                rect(c, xx, yy, BW, U - 6, PINK, a * k * P(m, 0, 0.15), 6)
        else:
            rect(c, x, B0 - U, BW, U - 6, PINK, a * k * e, 6)
    txt(
        c,
        "nothing taken out",
        130 + 230,
        808,
        "r",
        26,
        SOFT,
        a * k * ap(t, car + 0.5) * (1 - 0.4 * P(t, car + 1.5, car + 2)),
        0.5,
    )
    g = a * ap(t, car + 2.1)
    txt(c, gbp(PAID * 0.2), 800, 790, "b", 54, PINK, g)
    wrap(c, ("in year 4, and still no tax", "to pay at the time"), 800, 834, "r", 26, SOFT, g)
    # the bill at the end
    h = P(t, but, but + 0.4)
    f = a * k * lerp(0.4, 1, h)
    card(c, 1236, 228, 588, 718, mix(LINE, RED, h), f, 20)
    txt(c, "The tax is only put off", 1270, 290, "b", 38, WHITE, f)
    f = a * ap(t, end)
    txt(c, "He cashes in the bond after 10 years", 1270, 350, "r", 28, SOFT, f)
    took, cash = B_["out"][119], B_["av"][120]
    for i, (l, v, col) in enumerate(
        (("Taken out so far", took, PINK), ("Cashed in", cash, PINK), ("Paid in", -PAID, AMBER))
    ):
        g = a * ap(t, end + 0.2 + i * 0.22)
        txt(c, l, 1270, 436 + i * 74, "s", 31, SOFT, g)
        txt(c, gbp(v), 1790, 438 + i * 74, "b", 42, col, g, 1)
    g = a * ap(t, gain)
    line(c, 1270, 620, 1790, 620, LINE, g, 2)
    txt(c, "Gain", 1270, 694, "b", 42, WHITE, g)
    txt(c, gbp(took + cash - PAID), 1790, 698, "b", 60, WHITE, g, 1)
    g = a * ap(t, inc)
    rect(c, 1270, 742, 520, 84, RED, g, 14)
    txt(c, "counts as income", 1530, 797, "b", 38, INK, g, 0.5)
    wrap(
        c,
        ("He gets a credit for basic-rate tax, because", "the fund has already been taxed."),
        1270,
        874,
        "r",
        24,
        MUTED,
        g,
    )


def s_charges(c, t, a, t0):
    T = lambda w, d=0: at("charges", w, d)
    head(c, t, a, t0, "What it costs", "Where the return goes")
    r0, r1, r2, r3 = D["rates"]
    tx, ch, ru, so, be = (T(w, -0.1) for w in ("First, the", "Then comes", "Running the", "So a return", "becomes"))
    q = a * ap(t, t0 + 0.2)
    card(c, 96, 228, 1010, 718, LINE, q, 20)
    pill(c, 130, 256, "all of it comes out of the unit price", TEAL, a * ap(t, T("come out")), 25)
    Z, K = 836, 85  # the base line, and pixels for one per cent
    X = lambda i: 128 + i * 192
    w = 150
    line(c, 124, Z, 1078, Z, MUTED, q, 2)
    on = (t0 + 0.5, tx, ch, ru, so + 0.3)
    bars = (
        ("The fund earns", "in a year", 0, r0, LIME, f"{r0:.0%}"),
        ("Tax", "a fifth of it", r0, r1, RED, f"−{r0 - r1:.2%}"),
        ("Insurer’s charge", "1% of the fund", r1, r2, PURPLE, f"−{r1 - r2:.2%}"),
        ("Fund costs", "0.1% of the fund", r2, r3, PEACH, f"−{r2 - r3:.2%}"),
        ("The units gain", "", 0, r3, TEAL, f"{r3:.1%}"),
    )
    Y = lambda v: Z - v * 100 * K
    for i, (n, l, v0, v1, col, s) in enumerate(bars):
        e = io(P(t, on[i], on[i] + 0.7))
        v = lerp(v0, v1, e)
        f = a * P(e, 0, 0.2)
        if i:
            yy = Y(v0 if i < 4 else v1)
            line(c, X(i - 1) + w, yy, X(i), yy, SOFT, f * 0.7, 2, [5, 6])
        rect(c, X(i), min(Y(v0), Y(v)), w, abs(Y(v) - Y(v0)), col, f, 5)
        big = i in (0, 4)
        txt(
            c,
            s,
            X(i) + w / 2,
            Y(max(v0, v1)) - 18,
            "b",
            46 if big else 36,
            col if not big else WHITE,
            a * P(e, 0.4, 1),
            0.5,
        )
        txt(c, n, X(i) + w / 2, Z + 42, "s", 25, mix(MUTED, col, 0.85), q * lerp(0.45, 1, P(e, 0, 0.3)), 0.5)
        txt(c, l, X(i) + w / 2, Z + 76, "r", 22, SOFT, f, 0.5)
    # what that makes of the money, left alone for twenty years
    f = a * ap(t, t0 + 0.3) * lerp(0.35, 1, P(t, be - 0.6, be - 0.2))
    card(c, 1142, 228, 682, 718, mix(LINE, TEAL, P(t, be - 0.6, be - 0.2)), f, 20)
    txt(c, f"{gbp(PAID)}, left alone", 1176, 290, "b", 38, WHITE, f)
    txt(c, "for twenty years", 1176, 334, "r", 28, SOFT, f)
    X1 = lambda y: 1262 + y / 20 * 330
    V = lambda v: 860 - v / 270e3 * 450
    g = a * P(t, be - 0.6, be - 0.2)
    grid(c, X1(0), X1(20), V, [(v, f"£{v // 1000:.0f}k") for v in (100000, 200000)], g, 22)
    line(c, X1(0), V(0), X1(20), V(0), MUTED, g, 2)
    for y in (0, 10, 20):
        txt(c, f"{y} years" if y else "0", X1(y), V(0) + 34, "r", 22, MUTED, g, 0.5)
    e = io(P(t, be - 0.5, be + 1.1))
    gross = [(X1(y / 4), V(PAID * (1 + r0) ** (y / 4))) for y in range(81)]
    net = [(X1(y / 4), V(KEPT[y * 3])) for y in range(81)]
    k = max(1, int(e * 80))
    area(c, gross[: k + 1], net[: k + 1], RED, g * 0.28 * (e > 0))
    poly(c, gross, LIME, g, 5, e)
    poly(c, net, TEAL, g, 7, e)
    for (x, y), v, l, col in (
        (gross[-1], PAID * (1 + r0) ** 20, "at 5%", LIME),
        (net[-1], KEPT[240], "after tax and costs", TEAL),
    ):
        g2 = a * P(e, 0.85, 1)
        txt(c, gbp(round(v, -3)), x + 18, y + 10, "b", 38, col, g2)
    txt(c, "at 5%", X1(20) + 18, gross[-1][1] + 44, "r", 23, SOFT, a * P(e, 0.85, 1))
    txt(c, f"at {r3:.1%}", X1(20) + 18, net[-1][1] + 44, "r", 23, SOFT, a * P(e, 0.85, 1))
    txt(c, "The 5% return, the tax and the costs are assumptions of uklib.", 96, 984, "r", 22, MUTED, q)


def s_segments(c, t, a, t0):
    T = lambda w, d=0: at("segments", w, d)
    head(c, t, a, t0, "Taking money out", "One bond, a hundred small ones")
    hun, lar, who, sli, same, tax = (
        T(w, -0.1)
        for w in ("And the bond", "So to take", "he can cash in", "or take a slice", "The money is", "The tax can")
    )
    f = a * ap(t, t0 + 0.35)
    w_ = tw("No charge for leaving", "s", 32)
    check(c, 1824 - w_ - 36, 158, 14, GREEN, f, P(t, t0 + 0.5, t0 + 0.9), 6)
    txt(c, "No charge for leaving", 1824, 170, "s", 32, WHITE, f, 1)
    z, s = D["segment"], 50
    apart = io(P(t, hun + 0.3, hun + 1.5))  # the one bond comes apart into a hundred
    k = io(P(t, lar - 0.1, lar + 0.8))  # from one grid in the middle to a pair
    for side, (title, l) in enumerate(
        (("Cash in 20 whole ones", "the other 80 stay as they are"), ("Take a fifth of each", "all 100 stay open"))
    ):
        x0 = 96 + side * 882
        on = who if side == 0 else sli
        h = P(t, on, on + 0.4)
        f = a * k * lerp(0.45, 1, h)
        card(c, x0, 228, 846, 718, mix(LINE, PINK, h), f, 20)
        txt(c, title, x0 + 36, 290, "b", 38, WHITE, f)
        gx, gy = lerp(963.5 - 5 * s, x0 + 36, k) if side == 0 else x0 + 36, lerp(310, 326, k)
        out_ = io(P(t, on + 0.2, on + 1.1))
        if apart == 0:
            if side == 0:
                f = a * ap(t, t0 + 0.25)
                rect(c, gx, gy, 10 * s, 10 * s, TEAL, f, 6)
                txt(c, "One bond", gx + 5 * s, gy + 5 * s, "b", 72, INK, f, 0.5)
                txt(c, f"{gbp(PAID)} paid in", gx + 5 * s, gy + 5 * s + 58, "s", 36, INK, f, 0.5)
            continue
        for i in range(100):
            r, j = divmod(i, 10)
            x, y = gx + j * s, gy + r * s
            if k == 0:
                if side == 0:
                    rect(c, x, y, s - 7 * apart, s - 7 * apart, TEAL, a, 6 * apart)
                continue
            e = 1 if side == 0 else P(k, 0.5, 0.95)  # the second grid comes up when the first is out of its way
            if side == 0 and i < 20:  # cashed in whole
                rect(c, x, y, s - 7, s - 7, TEAL, a * e * (1 - out_), 6)
                rect(c, x, y, s - 7, s - 7, PINK, a * e * out_, 6)
            else:
                rect(c, x, y, s - 7, s - 7, TEAL, a * e, 6)
                if side == 1:
                    hh = (s - 7) * 0.2 * out_
                    rect(c, x, y, s - 7, hh, INK, a * e * P(out_, 0, 0.1))
                    rect(c, x, y, s - 7, hh, PINK, a * e * P(out_, 0, 0.1))
        # the two results
        tx = x0 + 566
        f = a * ap(t, same)
        txt(c, "Money out", tx, 380, "s", 29, SOFT, f)
        txt(c, gbp(20 * z), tx, 446, "b", 56, PINK, f)
        f = a * ap(t, tax + 0.1)
        txt(c, "Counts as income", tx, 560, "s", 29, SOFT, f)
        v = 20 * z - 20 * PAID / 100 if side == 0 else 20 * z - 0.1 * PAID
        txt(c, gbp(v), tx, 634, "b", 64, RED if side else GREEN, f)
        g = a * ap(t, tax + 0.6)
        txt(c, l, x0 + 36, 882, "r", 27, SOFT, a * h * k)
        wrap(
            c,
            ("the money out,", "less the £20,000", "paid in for these")
            if side == 0
            else ("the money out,", "less two years’", "allowance, £10,000"),
            tx,
            684,
            "r",
            25,
            SOFT,
            g,
        )
    txt(c, "100 small policies", 960, 886, "b", 40, TEAL, a * ap(t, T("a hundred small", 0)) * (1 - P(k, 0, 0.3)), 0.5)
    txt(
        c,
        f"{gbp(PAID / 100)} paid in for each",
        960,
        930,
        "r",
        29,
        SOFT,
        a * ap(t, T("all the same", 0)) * (1 - P(k, 0, 0.3)),
        0.5,
    )
    txt(
        c,
        f"Example: a bond with nothing taken out in its first year. Each of the 100 is then worth {gbp(z)}.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * k,
    )


CSVS = ("model_point_table", "mort_table", "surr_table")
POLICIES = (
    "man 65, £100,000, taking 5% a year",
    "as 1, with nothing taken out",
    "as 1, with a fee for an adviser",
    "as 1, with a guaranteed death benefit",
    "as 1, with 101% paid at death",
    "woman 55, £250,000, taking 3% a year",
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "ULB_UK_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("ULB_UK_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.1) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.12, da + 0.55 + i * 0.12))
        y = 415 + i * 120
        card(c, 96, y, 390, 70, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 44, "m", 26, SOFT, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pipe(c, [(488, y + 35), (566, y + 35), (640, 570)], t + i * 0.13, AMBER, g, 2, 0.6, 5)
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
    for i, l in enumerate(POLICIES):
        v = ap(t, pj + 0.5 + i * 0.15)
        f = a * v
        y = 228 + i * 121
        pipe(c, [(1280, 570), (1320, 570), (1320, y + 54), (1360, y + 54)], t + i * 0.2, TEAL, f, 2, 0.6, 5)
        card(c, 1360, y, 464, 108, TEAL, f, 12)
        txt(c, f"Projection[{i + 1}]", 1382, y + 36, "M", 25, WHITE, f)
        txt(c, l, 1382, y + 68, "r", 22.5, SOFT, f)
        k = P(t, mo, mo + 2.2) * 40
        for j in range(40):
            rect(c, 1382 + j * 10.5, y + 86, 7.2, 7, mix(LINE, TEAL, clamp(k - j)), f, 2)


OPEN = B_["av"][0]
AFTER = [OPEN + B_["growth"][0]]  # the fund after each of the steps of the first month
for k in ("tax", "charge", "costs", "wd"):
    AFTER.append(AFTER[-1] - B_[k][0])
STEP = [  # name, cell, note, value, colour, and the words that bring it up
    ("The fund earns", "fund_growth_pp(0)", "a month at 5% a year", B_["growth"][0], LIME, "The fund earns"),
    ("Tax", "tax_provision_pp(0)", "a fifth of that", -B_["tax"][0], RED, "and a fifth"),
    ("Insurer’s charge", "amc_pp(0)", "a month at 1% a year", -B_["charge"][0], PURPLE, "The insurer's charge"),
    ("Fund costs", "further_costs_pp(0)", "a month at 0.1% a year", -B_["costs"][0], PEACH, "and the fund's"),
    ("To the investor", "wd_pp(0)", "a twelfth of £5,000", -B_["wd"][0], PINK, "Then four hundred"),
    ("Left in the fund", "av_pp(1)", "opens the next month", B_["av"][1], TEAL, "What is left"),
    (
        "Bonds still open",
        "pols_if(1)",
        f"after deaths {M_['q']:.3%}, cash-ins {M_['w']:.2%}",
        f"{M_['pif']:.2%}",
        WHITE,
        "the next month",
    ),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    f = a * ap(t, T("Take the"))
    txt(c, "Projection[1], t = 0", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "The first month", 1824, 138, "r", 27, SOFT, f, 1)
    on = [T(s[5], -0.1) for s in STEP]
    for i, (n, fn, l, v, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.4, 1, h)
        y = 228 + i * 104
        card(c, 96, y, 940, 92, mix(LINE, col, h), f, 13, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 188, y + 41, "s", 31, WHITE, f)
        txt(c, fn, 188, y + 74, "m", 22, mix(SOFT, col, 0.5), f)
        txt(c, l, 188 + tw(fn, "m", 22) + 20, y + 74, "r", 22, SOFT, f)
        s = v if isinstance(v, str) else ("+" if i == 0 else "−" if v < 0 else "") + f"£{abs(v):,.2f}"
        txt(c, s, 1012, y + 61, "b", 42, col, f * h, 1)
    # the same month as a chart that starts at £99,600, so that the steps can be seen
    F0, Z, K = 99600, 862, 0.6
    Y = lambda v: Z - (v - F0) * K
    w = 90
    X = lambda i: 1098 + i * 101
    q = a * ap(t, t0 + 0.3)
    card(c, 1072, 228, 752, 716, LINE, q, 18)
    txt(c, "The fund", 1106, 286, "b", 36, TEAL, q)
    txt(c, "bars start at £99,600", 1790, 286, "r", 23, MUTED, q, 1)
    line(c, X(0), Z, X(6) + w + 12, Z, MUTED, q, 2)
    e = [ap(t, T("Take the"))] + [io(P(t, s, s + 0.7)) for s in on[:6]]
    bars = [("opening", F0, OPEN, TEAL, gbp(OPEN)), ("earned", OPEN, AFTER[0], LIME, f"+{B_['growth'][0]:,.0f}")]
    for j, (n, k, col) in enumerate(
        (("tax", "tax", RED), ("charge", "charge", PURPLE), ("costs", "costs", PEACH), ("investor", "wd", PINK))
    ):
        bars.append((n, AFTER[j], AFTER[j + 1], col, f"−{B_[k][0]:,.0f}"))
    bars.append(("left", F0, B_["av"][1], TEAL, gbp(B_["av"][1])))
    for i, (n, v0, v1, col, s) in enumerate(bars):
        v = lerp(v0, v1, e[i])
        rect(c, X(i) + 6, min(Y(v0), Y(v)), w - 4, abs(Y(v) - Y(v0)), col, a * (e[i] > 0), 4)
        g = a * P(e[i], 0.5, 1)
        txt(c, n, X(i) + w / 2 + 4, Z + 38, "s", 23, mix(MUTED, col, 0.8), q * lerp(0.5, 1, P(e[i], 0, 0.3)), 0.5)
        txt(c, s, X(i) + w / 2 + 4, Y(max(v0, v1)) - 14, "b", 22 if i in (0, 6) else 30, WHITE, g, 0.5)
        if 0 < i:
            yy = Y(v0 if i < 6 else v1)
            line(c, X(i - 1) + w + 2, yy, X(i) + 6, yy, SOFT, g * 0.7, 2, [5, 6])


def s_split(c, t, a, t0):
    T = lambda w, d=0: at("split", w, d)
    head(c, t, a, t0, "The model", "Whose money is it?")
    wd, ci, db, own, tx, fc, cnt, twi, rl, chg, ex, xt = (
        T(w, -0.1)
        for w in (
            "Withdrawals",
            "cash-ins",
            "and death",
            "the investor's own",
            "The tax",
            "and the fund's costs",
            "Count them",
            "twice as big",
            "What it really",
            "is its charge",
            "Out of that",
            "and the extra",
        )
    )
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[1], the first year", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "for a bond that stays open", 1824, 138, "r", 27, SOFT, f, 1)
    # the investor's side
    q = a * ap(t, t0 + 0.25)
    card(c, 96, 228, 1010, 718, TEAL, q, 20)
    txt(c, "The investor’s money", 130, 288, "b", 38, TEAL, q)
    wrong = P(t, cnt + 0.1, cnt + 0.6) * (
        1 - P(t, rl, rl + 0.4)
    )  # the money that only passes through, counted as income
    rows = (
        ("Withdrawals", gbp(Y_["wd"]), "", PINK, wd, 326),
        ("Cash-ins", "value of the units", "", PINK, ci, 418),
        ("Death benefits", "value of the units", "", BLUE, db, 510),
        ("Tax on the fund", gbp(Y_["tax"]), "on to the tax authority", RED, tx, 640),
        ("Fund costs", gbp(Y_["costs"]), "on to those who run the fund", PEACH, fc, 742),
    )
    chy = 890
    for part in ("line", "dots"):  # all the lines first, and then the money on them
        for n, v, l, col, s, y in rows:
            yy = y + (38 if y < 600 else 44)
            pipe(c, [(430, yy), (556, yy)], t + y * 0.01, col, a * ap(t, s), 3, 0.55, 7, part)
        g = a * ap(t, chg)
        pipe(c, [(430, chy), (1214, chy)], t, PURPLE, g, 9, 0.35, 9, part)
        for n, v, l, col, s, y in rows[3:]:
            pipe(c, [(1072, y + 44), (1214, y + 44)], t, col, a * wrong, 3, 0.55, 7, part)
    tank(c, 130, 338, 300, 574, 500, t, q)
    wrap(c, ("The investor’s", "units"), 280, 560, "b", 38, WHITE, q, 0.5, 1.25)
    txt(c, gbp(OPEN), 280, 668, "b", 42, WHITE, q, 0.5)
    for n, v, l, col, s, y in rows:
        h = P(t, s, s + 0.4)
        f = a * ap(t, t0 + 0.5) * lerp(0.35, 1, h)
        hh = 76 if y < 600 else 88
        card(c, 556, y, 516, hh, mix(LINE, col, h), f, 12)
        txt(c, n, 580, y + (49 if not l else 38), "s", 30, WHITE, f)
        txt(c, l, 580, y + 70, "r", 23, SOFT, f * h)
        money = v.startswith("£")
        txt(
            c,
            v,
            1048,
            y + (51 if not l else 56),
            "b" if money else "r",
            38 if money else 26,
            col if money else SOFT,
            f * h,
            1,
        )
    txt(c, "These only pass through", 556, 626, "s", 26, MUTED, a * ap(t, tx))
    txt(c, "Insurer’s charge", 556, 870, "s", 30, PURPLE, a * ap(t, chg))
    # the insurer's side
    f = a * ap(t, t0 + 0.4) * lerp(0.5, 1, P(t, cnt, cnt + 0.4))
    card(c, 1214, 228, 610, 718, mix(LINE, PURPLE, P(t, cnt, cnt + 0.4)), f, 20)
    txt(c, "The insurer’s money", 1248, 288, "b", 38, PURPLE, f)
    Z, K = 908, 0.262  # pixels for a pound
    bx, bw = 1262, 190
    ch, tr, co = Y_["charge"], Y_["tax"], Y_["costs"]
    line(c, 1248, Z, 1790, Z, MUTED, a * ap(t, cnt), 2)
    up = io(P(t, cnt + 0.1, cnt + 0.9))
    solid = ap(t, chg)
    gone = P(t, rl, rl + 0.5)
    rect(c, bx, Z - ch * K * up, bw, ch * K * up, mix(DIM, PURPLE, solid), a, 4)
    top = Z - ch * K
    u2 = io(P(t, cnt + 0.8, cnt + 1.7))
    for v0, v1, col in ((ch, ch + tr, RED), (ch + tr, ch + tr + co, PEACH)):
        hatch(
            c,
            bx,
            Z - lerp(ch, v1, u2) * K,
            bw,
            (lerp(ch, v1, u2) - lerp(ch, v0, u2)) * K,
            col,
            a * (1 - 0.75 * gone) * (u2 > 0),
        )
    g = a * ap(t, twi) * (1 - 0.6 * gone)
    ty = Z - (ch + tr + co) * K
    txt(c, gbp(ch + tr + co), bx + bw + 28, ty + 40, "b", 48, SOFT, g)
    txt(c, "with the tax and the costs", bx + bw + 28, ty + 80, "r", 25, SOFT, g)
    txt(c, "counted as income", bx + bw + 28, ty + 112, "r", 25, SOFT, g)
    w_ = tw(gbp(ch + tr + co), "b", 48)
    line(c, bx + bw + 20, ty + 24, lerp(bx + bw + 20, bx + bw + 36 + w_, io(gone)), ty + 24, RED, a * gone, 6)
    g = a * ap(t, chg)
    txt(c, "its charge", bx + bw + 28, top + 20, "s", 30, WHITE, g)
    txt(c, gbp(ch), 1790, top + 24, "b", 46, PURPLE, g, 1)
    # what the charge has to pay for
    exp = Y_["expenses"]
    e = io(P(t, ex + 0.2, ex + 1.0))
    rect(c, bx, top, bw, exp * K * e, GREY, a * (e > 0), 4)
    g = a * ap(t, ex + 0.3)
    txt(c, "expenses", bx + bw + 28, top + 76, "s", 30, WHITE, g)
    txt(c, gbp(-exp), 1790, top + 80, "b", 40, SOFT, g, 1)
    g = a * ap(t, xt)
    rect(c, bx, top + exp * K, bw, 4, BLUE, g)
    txt(c, "extra at death", bx + bw + 28, top + 132, "s", 30, WHITE, g)
    txt(c, gbp(-Y_["strain"]), 1790, top + 136, "b", 40, BLUE, g, 1)
    txt(
        c,
        "The expenses include £300 to set up the bond. The extra at death is the chance of dying, times a tenth of a per cent of the fund.",
        96,
        984,
        "r",
        22,
        MUTED,
        a * ap(t, ex + 0.5),
    )


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    txt(c, "Projection[1]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.4), 1)
    q = a * ap(t, t0 + 0.15)
    s0, s1 = T("repeats this", 0.1), T("three hundred", 0.6)
    s = (N - 7) * io(P(t, s0, s1)) ** 1.6
    RH, Y = 78, 308
    last = N - 1 if t >= s1 else min(N - 1, int(s) + 7)
    cols = [
        ("t", 160, WHITE),
        ("age", 232, SOFT),
        ("opening", 404, SOFT),
        ("earned", 528, LIME),
        ("tax", 634, RED),
        ("charge", 752, PURPLE),
        ("costs", 848, PEACH),
        ("taken out", 1002, PINK),
        ("left", 1212, TEAL),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.15 + min(i, 7) * 0.07))
        if i % 2:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        R = (B_["av"][i], B_["growth"][i], B_["tax"][i], B_["charge"][i], B_["costs"][i], B_["wd"][i], B_["av"][i + 1])
        for (n, x, col), v in zip(cols, (f"{i}", str(AGE0 + i // 12), *(f"{v:,.2f}" for v in R))):
            txt(c, v, x, y + 4, "M" if n == "left" else "m", 24, col, vis, 1)
    c.restore()
    X = lambda i: 1400 + i / 360 * 424
    V = lambda v: 850 - v / 1e5 * 380
    e = a * ap(t, t0 + 0.5)
    txt(c, f"{last + 1}", 1824, 330, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e, 1)
    txt(c, "The fund", 1400, 440, "s", 26, TEAL, e)
    line(c, 1400, 850, 1824, 850, MUTED, e, 2)
    grid(c, 1400, 1824, V, [(v, f"£{v // 1000}k") for v in (50000, 100000)], e, 22)
    for g in (70, 80, 90):
        txt(c, str(g), X((g - AGE0) * 12), 884, "r", 23, MUTED, e, 0.5)
    txt(c, "age", 1400, 884, "r", 23, MUTED, e, 0.5)
    L = [(X(i), V(B_["av"][i])) for i in list(range(0, last + 1, 6)) + [last + 1]]
    area(c, L, [(x, 850) for x, _ in L], TEAL, e * 0.22)
    poly(c, L, TEAL, e, 5)


YEARS = lambda age: (age - AGE0) * 12  # the month in which the investor reaches an age


def s_life(c, t, a, t0):
    T = lambda w, d=0: at("life", w, d)
    head(c, t, a, t0, "The results", "One bond, for life")
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[1]", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "if he lives, and never cashes it in", 1824, 138, "r", 27, SOFT, f, 1)
    tk, af, stl, used, tax, emp, had, dbl = (
        T(w, -0.1)
        for w in (
            "He takes out",
            "After twenty",
            "and forty-one",
            "But now",
            "and every further",
            "At age ninety-four",
            "Had he left",
            "it would have",
        )
    )
    m = month_at(
        t,
        [
            (t0 + 1.0, 0),
            (tk + 4.2, 150),
            (af - 0.2, 190),
            (af + 1.4, 240),
            (used, 240),
            (emp - 0.4, 318),
            (emp + 0.9, N),
        ],
    )
    X0, X1 = 200, 1330
    X = lambda i: lerp(X0, X1, i / 360)
    V = lambda v: 880 - v / 225e3 * 620
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1268, 718, LINE, q, 20)
    grid(c, X0, X1, V, [(v, f"£{v // 1000}k") for v in (50000, 150000, 200000)], q)
    line(c, X0, V(0), X1, V(0), MUTED, q, 2)
    for g in range(65, 96, 5):
        txt(c, str(g), X(YEARS(g)), 922, "r", 24, MUTED, q, 0.5)
    txt(c, "age", X0 - 56, 922, "r", 24, MUTED, q, 0.5)
    # the years in which a withdrawal counts as income
    z = P(t, tax, tax + 0.5)
    hatch(c, X(240), V(222e3), X(min(m, N)) - X(240), V(0) - V(222e3), RED, a * z * 0.8 * (m > 240))
    txt(c, "counts as income", X(296), V(70e3), "s", 30, WHITE, a * ap(t, tax + 0.6), 0.5)
    line(c, X0, V(PAID), X1, V(PAID), AMBER, q, 3, [12, 10])
    txt(c, "£100k", X0 - 14, V(PAID) + 8, "s", 23, AMBER, q, 1)
    txt(c, "paid in", X0 - 14, V(PAID) - 20, "s", 23, AMBER, q, 1)
    # what it would be worth with nothing taken out
    k = io(P(t, had, dbl + 1.1)) * 300
    L = [(X(i), V(v)) for i, v in upto(KEPT, k)]
    g = a * (t > had)
    poly(c, L, TEAL, g, 5, 1, [14, 10])
    circ(c, *L[-1], 9, TEAL, g)
    h = a * ap(t, dbl + 0.8)
    txt(c, "left alone", X(150), V(KEPT[150]) - 26, "s", 30, TEAL, a * ap(t, had + 0.9), 1)
    txt(c, gbp(round(KEPT[300], -3)), X(300) - 14, V(KEPT[300]) - 20, "b", 34, WHITE, h, 1)
    # the fund, and what he has taken out of it
    L = upto(B_["av"], m)
    U = [(X(i), V(v)) for i, v in L]
    g = a * (t > t0 + 1.0)
    area(c, U, [(x, V(0)) for x, _ in U], TEAL, g * 0.45)
    poly(c, U, TEAL, g, 6)
    O = [(X(i), V(v)) for i, v in upto([0, *B_["out"]], m)]
    poly(c, O, PINK, g, 6)
    circ(c, *O[-1], 10, PINK, g)
    circ(c, *U[-1], 10, TEAL, g)
    txt(c, "still invested", X(10), V(60000), "s", 30, WHITE, a * ap(t, tk + 1.8))
    txt(c, "taken out", X(96), V(22000), "s", 30, mix(PINK, WHITE, 0.35), a * ap(t, tk + 3.4))
    if m > 0:
        line(c, X(240), V(0), X(240), V(B_["out"][239]), WHITE, a * ap(t, af + 1.1), 2, [6, 8])
    # the facts
    for i, (s, col, n, v, l) in enumerate(
        (
            (af + 0.6, PINK, "Taken out in 20 years", gbp(round(B_["out"][239], -2)), "all of what he paid in"),
            (
                stl,
                TEAL,
                "Still invested",
                gbp(round(B_["av"][240], -3)),
                f"{B_['av'][240] / PAID:.0%} of what he paid in",
            ),
            (used, RED, "Allowance used up", "at 85", "then withdrawals count as income"),
            (emp, WHITE, "Fund empty", "at 94", f"after {gbp(round(B_['out'][-1], -3))} in all"),
            (dbl, TEAL, "Left alone: doubled", "by 90", "no withdrawals at all"),
        )
    ):
        h = P(t, s, s + 0.4)
        f = a * ap(t, t0 + 0.4 + i * 0.07) * lerp(0.0, 1, h)
        y = 228 + i * 145.5
        card(c, 1400, y, 424, 136, col, f, 16)
        txt(c, n, 1426, y + 40, "s", 26, SOFT, f)
        txt(c, v, 1426, y + 88, "b", 46, col, f)
        txt(c, l, 1426, y + 118, "r", 22, SOFT, f)


def s_leave(c, t, a, t0):
    T = lambda w, d=0: at("leave", w, d)
    head(c, t, a, t0, "The results", "Few bonds last that long")
    txt(c, "Projection[1]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.4), 1)
    die, cash, ten, twe = (T(w, -0.1) for w in ("Some investors", "and many more", "After ten", "After twenty"))
    X0, X1, n = 200, 1160, 360
    X = lambda i: lerp(X0, X1, i / n)
    V = lambda v: 880 - v * 600
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1104, 718, LINE, q, 20)
    grid(c, X0, X1, V, [(v, f"{v:.0%}") for v in (0.25, 0.5, 0.75, 1)], q)
    line(c, X0, V(0), X1, V(0), MUTED, q, 2)
    for g in range(0, 31, 5):
        txt(c, str(g), X(g * 12), 922, "r", 24, MUTED, q, 0.5)
    txt(c, "years", X0 - 62, 922, "r", 24, MUTED, q, 0.5)
    op, dd, cc = (D[k] for k in ("open", "died", "cashed"))
    R = range(0, N, 4)
    e = io(P(t, t0 + 0.4, t0 + 2.3))
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(X0, 200, lerp(X0, X1, e), 900))
    b0 = [(X(i), V(0)) for i in R]
    b1 = [(X(i), V(op[i])) for i in R]
    b2 = [(X(i), V(op[i] + dd[i])) for i in R]
    b3 = [(X(i), V(op[i] + dd[i] + cc[i])) for i in R]
    area(c, b1, b0, TEAL, a * 0.85)
    area(c, b2, b1, BLUE, a * lerp(0.12, 0.85, ap(t, die)))
    area(c, b3, b2, PINK, a * lerp(0.12, 0.75, ap(t, cash)))
    c.restore()
    for l, x, y, col, s in (
        ("still open", 40, 0.36, INK, t0 + 1.2),
        ("died", 306, 0.12, INK, die + 0.1),
        ("cashed in", 214, 0.63, INK, cash + 0.1),
    ):
        txt(c, l, X(x), V(y), "b", 38, col, a * ap(t, s), 0 if x == 40 else 0.5)
    for y, s in ((120, ten), (240, twe)):
        g = a * ap(t, s)
        line(c, X(y), V(0), X(y), V(op[y]), WHITE, g, 4)
        circ(c, X(y), V(op[y]), 13, WHITE, g)
        txt(c, f"{op[y]:.0%}", X(y) + 22, V(op[y]) - 18, "b", 52, WHITE, g)
    # what the model assumes
    f = a * ap(t, t0 + 0.4) * lerp(0.45, 1, P(t, cash, cash + 0.4))
    card(c, 1236, 228, 588, 718, mix(LINE, PINK, P(t, cash, cash + 0.4)), f, 20)
    txt(c, "Bonds cashed in each year", 1270, 288, "b", 36, WHITE, f)
    txt(c, "of those still open", 1270, 330, "r", 27, SOFT, f)
    r = D["cash_rate"]
    Y = lambda v: 812 - v / 0.15 * 400
    grid(c, 1338, 1790, Y, [(v, f"{v:.0%}") for v in (0.05, 0.1, 0.15)], f, 22)
    line(c, 1338, Y(0), 1790, Y(0), MUTED, f, 2)
    for i, v in enumerate(r):
        e = ap(t, cash + 0.2 + i * 0.03)
        rect(c, 1341 + i * 15, lerp(Y(0), Y(v), e), 12, (Y(0) - Y(v)) * e, PINK, a, 2)
    for i in (0, 9, 19, 29):
        txt(
            c, f"year {i + 1}" if i == 0 else str(i + 1), 1347 + i * 15, Y(0) + 34, "r", 22, MUTED, f, 0.5 if i else 0.3
        )
    wrap(
        c,
        ("These rates are an assumption of uklib,", "which cites no public UK study of them."),
        1270,
        892,
        "r",
        24,
        MUTED,
        f,
    )


def s_insurer(c, t, a, t0):
    T = lambda w, d=0: at("insurer", w, d)
    head(c, t, a, t0, "The results", "What the insurer earns")
    f = a * ap(t, t0 + 0.4)
    txt(c, "Projection[1], result_cf()", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "expected amounts for one bond sold, undiscounted", 1824, 138, "r", 27, SOFT, f, 1)
    yr, ch, ex, li, co = (
        T("what one bond", -0.1),
        T("eight and", -0.1),
        T("against one", -0.1),
        T("The life", -0.1),
        T("sixteen", -0.1),
    )
    F_ = D["cf"]
    X0, X1 = 220, 1160
    st = (X1 - X0) / 30
    X = lambda i: X0 + i * st
    V = lambda v: 700 - v * 0.38
    q = a * ap(t, t0 + 0.15)
    card(c, 96, 228, 1104, 718, LINE, q, 20)
    txt(c, "Each year", 130, 288, "b", 38, WHITE, q)
    grid(c, X0, X1, V, [(v, gbp(v)) for v in (-400, 500, 1000)], q)
    line(c, X0, V(0), X1, V(0), MUTED, q, 2)
    for g in (1, 5, 10, 15, 20, 25, 30):
        txt(c, f"year {g}" if g == 1 else str(g), X(g - 0.5), 922, "r", 24, MUTED, q, 0.5)
    for i in range(30):
        e = ap(t, yr + i * 0.045)
        rect(
            c,
            X(i) + 3,
            lerp(V(0), V(F_["amc_charges"][i]), e),
            st - 6,
            (V(0) - V(F_["amc_charges"][i])) * e,
            PURPLE,
            a,
            3,
        )
        e = ap(t, ex + i * 0.03)
        rect(c, X(i) + 3, V(0) + 2, st - 6, (V(0) - V(F_["expenses"][i])) * e, GREY, a, 3)
    txt(c, "charges", X(9.6), V(700) - 10, "b", 38, PURPLE, a * ap(t, yr + 0.7))
    txt(c, "expenses", X(2.6), V(-240), "b", 38, SOFT, a * ap(t, ex + 0.3))
    # all the years together
    f = a * ap(t, t0 + 0.4) * lerp(0.5, 1, P(t, ch, ch + 0.4))
    card(c, 1236, 228, 588, 718, mix(LINE, PURPLE, P(t, ch, ch + 0.4)), f, 20)
    txt(c, "All years together", 1270, 288, "b", 38, WHITE, f)
    for i, (n, v, col, s) in enumerate(
        (
            ("Charges", TOT["amc_charges"], PURPLE, ch),
            ("Expenses", -TOT["expenses"], SOFT, ex),
            ("Life insurance", -TOT["death_strain"], BLUE, li),
        )
    ):
        g = a * ap(t, s)
        y = 384 + i * 92
        txt(c, n, 1270, y, "s", 32, col, g)
        txt(c, gbp(v, 2), 1790, y + 2, "b", 46, WHITE, g, 1)
    g = a * ap(t, co + 0.5)
    line(c, 1270, 612, 1790, 612, LINE, g, 2)
    txt(c, "Left", 1270, 686, "b", 42, WHITE, g)
    txt(c, gbp(TOT["net_cf"], 2), 1790, 690, "b", 58, GREEN, g, 1)
    # the death benefits, and who pays for them
    dth, sh = TOT["claims_death"], TOT["death_strain"]
    g = a * ap(t, li + 0.3)
    txt(c, f"Of {gbp(dth)} paid at death", 1270, 770, "s", 28, SOFT, g)
    rect(c, 1270, 792, 520, 40, TEAL, g, 4)
    e = a * ap(t, co)
    rect(c, 1790 - max(2, 520 * sh / dth), 788, max(2, 520 * sh / dth), 48, BLUE, e)
    txt(c, f"{gbp(dth - sh)} from his own units", 1270, 872, "r", 26, TEAL, g)
    txt(c, f"{gbp(sh)} from the insurer", 1790, 910, "s", 28, BLUE, e, 1)


MOVES = (  # assumption, its two values, name in data.json, colour, and the words that bring it up
    ("Deaths", "half as many, or half as many again", "deaths", BLUE, "Deaths hardly"),
    ("Expenses", "half as high, or half as high again", "expenses", SOFT, "way"),
    ("Cash-ins", "half as many, or half as many again", "cashing", PINK, "Cashing in"),
    ("The fund’s return", "2.5% or 7.5% a year, not 5%", "fund", LIME, "and so does"),
    ("Taken out each year", "2.5% or 7.5%, not 5%", "taking", PINK, "And what matters"),
)


def s_what(c, t, a, t0):
    T = lambda w, d=0: at("what", w, d)
    head(c, t, a, t0, "The results", "What could change that?")
    f = a * ap(t, t0 + 0.4)
    txt(c, "ten extra runs of Projection[1], made for this video", 1824, 138, "r", 27, SOFT, f, 1)
    mv, cnt = T("Move each", -0.1), T("but what counts", -0.1)
    q = a * ap(t, t0 + 0.2)
    card(c, 96, 228, 1728, 718, LINE, q, 20)
    C0, S = 1190, 1500  # where no change lies, and pixels for the whole of the result
    f = a * ap(t, mv)
    txt(c, f"What the insurer earns: {gbp(TOT['net_cf'])}", C0, 282, "s", 30, WHITE, q, 0.5)
    for v in (-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3):
        x = C0 + v * S
        line(c, x, 336, x, 836, LINE if v else WHITE, f if v else q, 1.5 if v else 3)
        txt(c, pct(v) if v else "0", x, 322, "r", 24, MUTED, f, 0.5)
    for i, (n, l, key, col, w) in enumerate(MOVES):
        s = T(w, 0.3 if w == "way" else -0.1)  # the expenses, which are not spoken of, come after the deaths
        h = P(t, s, s + 0.4)
        f = a * ap(t, mv + 0.1 + i * 0.07) * lerp(0.3, 1, h)
        y = 350 + i * 98
        txt(c, n, 130, y + 36, "b", 34, mix(WHITE, col, 0.6), f)
        txt(c, l, 130, y + 70, "r", 24, SOFT, f)
        e = io(P(t, s + 0.1, s + 0.9))
        for j, v in enumerate(D["moves"][key]):  # halved, and half as high again
            x0, x1 = sorted((C0, C0 + v * S * e))
            if j:
                rect(c, x0, y + 8, x1 - x0, 66, col, a * (e > 0) * 0.95, 4)
            else:
                hatch(c, x0, y + 8, x1 - x0, 66, col, a * (e > 0))
                rect(c, x0, y + 8, x1 - x0, 66, col, a * (e > 0), 4, 2.5)
            g = a * P(e, 0.6, 1)
            z = tw(pct(v), "b", 34) + 12
            x = C0 + v * S + (10 if v > 0 else -10 - z)
            rect(c, x, y + 20, z, 42, PANEL, g)  # the grid line stops behind the figure
            txt(c, pct(v), x + 6, y + 52, "b", 34, WHITE, g)
    f = a * ap(t, mv + 0.3)
    hatch(c, 130, 874, 52, 34, SOFT, f)
    rect(c, 130, 874, 52, 34, SOFT, f, 4, 2.5)
    txt(c, "cut by half", 198, 901, "r", 26, SOFT, f)
    rect(c, 380, 874, 52, 34, SOFT, f, 4)
    txt(c, "half as much again", 448, 901, "r", 26, SOFT, f)
    v = ap(t, cnt)
    txt(c, "What counts: how long the money stays", 1790, 905 + 14 * (1 - v), "b", 42, TEAL, a * v, 1)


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
            ("ULB_UK_S", "the model", "the model"),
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
    txt(c, "uklib/products/unit_linked_bond", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "segments"), ("The model", "model", "repeat"), ("The results", "life", "what")],
)
