"""Indemnity Medical explainer: the product, and the Medical_KR_S model of krlib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold={"product": 0.9})
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, blue the main contract (treatment that national health insurance covers),
# violet the rider (treatment that it doesn't cover), white what stays with the patient, grey national health insurance and the
# insurer's costs, teal policies in force, pink deaths and lapses, green a discount or a gain, red a surcharge or a loss.
D = film.data  # Projection[1]: a man of 40 with the main contract and the rider
N = D["n"]
MAIN, RIDER, LILAC = BLUE, (168, 85, 247), (200, 150, 255)  # LILAC: the rider's colour where it is thin, or text
BG_ = (11, 27, 45)  # the background, about
KINDS = ("GE_IN", "GE_OUT", "NP_IN", "NP_OUT", "NP_THREE")
YR, SKIP = D["year"], D["skip"]
PRICE = YR["price"]  # the premium a month, by policy year
VISIT = D["visit"]
INSURED, PEOPLE = (
    40,
    51,
)  # millions, at the end of 2024: the Financial Services Commission, cited in krlib's sources.md [R4]
RATIO = (
    (2022, 91.5),
    (2023, 113.8),
    (2024, 111.9),
    (2025, 115.1),
)  # claims in % of premiums, 4th generation: Financial Supervisory Service [R7, R8]
won = lambda v, d=0: f"{'−' if v < 0 else ''}₩{abs(v):,.{d}f}"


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


def own(c, x, y, w, h, a):
    """what stays with the patient: white stripes in a thin white frame"""
    if a < 0.004 or w < 2 or h < 2:
        return
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    rect(c, x, y, w, h, WHITE, a * 0.10)
    k = 0
    while k < w + h:
        line(c, x + k, y, x + k - h, y + h, WHITE, a * 0.34, 2)
        k += 16
    c.restore()
    rect(c, x + 1, y + 1, w - 2, h - 2, WHITE, a * 0.85, 3, 2)


def own_txt(c, s, x, y, z, a):
    """a label on the white stripes, which stop short of it"""
    w = tw(s, "b", z)
    rect(c, x - w / 2 - 9, y - z * 0.92, w + 18, z * 1.22, mix(PANEL, WHITE, 0.09), a, 8)
    txt(c, s, x, y, "b", z, WHITE, a, 0.5)


def key(c, x, y, s, col, a, z=26):
    """a colour and its name; returns the width"""
    if col == "own":
        own(c, x, y - 20, 24, 24, a)
    else:
        rect(c, x, y - 20, 24, 24, col, a, 5)
    txt(c, s, x + 36, y, "r", z, SOFT, a)
    return 36 + tw(s, "r", z)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    four, have, reg, second, how = (
        T("Nearly four"),
        T("have indemnity"),
        T("The regulator", -0.15),
        T("a second"),
        T("Here is"),
    )
    share = INSURED / PEOPLE
    # of a hundred people, those with this insurance
    f = a * ap(t, 0.3, 0.8) * (1 - P(t, reg - 0.25, reg + 0.1))
    n = 100 * share * io(P(t, four + 0.1, have + 0.9))
    for i in range(100):
        x, y = 1124 + i % 10 * 73, 262 + i // 10 * 57
        e = ap(t, 0.3 + (i % 10 + i // 10) * 0.03, 0.5)
        person(c, x, y, 34, mix(DIM, TEAL, clamp(n - i)), f * e * lerp(0.75, 1, clamp(n - i)))
    txt(c, f"{n:.0f} of 100 people", 1096, 872, "b", 46, TEAL, f * P(n, 1, 6))
    txt(c, "About 40 million of 51 million, end of 2024", 1096, 918, "r", 27, SOFT, f * ap(t, have))
    txt(c, "Source: Financial Services Commission", 1096, 954, "r", 24, MUTED, f * ap(t, have))
    # two layers of health insurance
    for k, (yy, h, n_, l1, l2, col, tt) in enumerate(
        (
            (
                272,
                210,
                "National health insurance",
                "by law, for almost everyone",
                "covers most treatments; the patient pays a share",
                MUTED,
                reg + 0.15,
            ),
            (
                528,
                270,
                "Indemnity medical insurance",
                "from private insurers, for nearly four in five",
                "pays back a part of what the patient has paid",
                TEAL,
                second - 0.15,
            ),
        )
    ):
        v = ap(t, tt, 0.6)
        f = a * v
        yy += 24 * (1 - v)
        card(c, 1090, yy, 734, h, col, f, 22)
        circ(c, 1150, yy + 66, 31, col, f)
        txt(c, str(k + 1), 1150, yy + 80, "b", 40, INK, f, 0.5)
        txt(c, n_, 1202, yy + 80, "b", 40, WHITE, f)
        txt(c, l1, 1126, yy + 134, "s", 29, SOFT, f)
        txt(c, l2, 1126, yy + 174, "r", 27, SOFT, f)
        if k:
            txt(c, "silson uiryo boheom: “actual-loss medical insurance”", 1126, yy + 232, "r", 25, MUTED, f)
    txt(
        c,
        "“a second health insurance”: Financial Supervisory Service, 2026",
        1824,
        850,
        "r",
        24,
        MUTED,
        a * ap(t, second + 0.3),
        1,
    )
    v = ap(t, 0.3, 0.8)
    txt(c, "South Korea", 104, 246 + 20 * (1 - v), "s", 50, AMBER, a * v)
    for i, s in enumerate(("Indemnity", "Medical")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 92, 430 + i * 194 + 30 * (1 - v), "b", 200, WHITE, a * v)
    v = ap(t, how)
    txt(c, "How it works, and how lifelib models it", 104, 742 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "krlib · Medical_KR_S", 104, 820 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "It pays back real costs")
    fixed, take, nhi, share, mainc, eighty, some, full, ride, seventy = (
        T("not a fixed"),
        T("Take a stay", -0.1),
        T("National health"),
        T("and the patient pays a share"),
        T("The main contract", -0.1),
        T("eighty percent"),
        T("Some treatments", -0.1),
        T("and the patient pays the full"),
        T("There, a rider"),
        T("seventy percent"),
    )
    # a share of the cost, or a fixed sum
    b = 1 - P(t, take - 0.35, take)
    for k, (x, n, l, col, tt) in enumerate(
        (
            (96, "Indemnity", "a share of what each treatment really cost", MAIN, t0 + 0.3),
            (984, "A fixed sum", "the same, whatever the treatment cost", MUTED, fixed - 0.35),
        )
    ):
        f = a * b * ap(t, tt)
        card(c, x, 236, 840, 680, col, f, 22)
        txt(c, n, x + 40, 310, "b", 46, WHITE, f)
        txt(c, l, x + 40, 356, "r", 30, SOFT, f)
        for i, h in enumerate((96, 210, 400)):
            xx = x + 92 + i * 236
            e = out(P(t, tt + 0.1 + i * 0.08, tt + 0.55 + i * 0.08))
            own(c, xx, 826 - h * e, 92, h * e, f)
            e = out(P(t, tt + 0.3 + i * 0.08, tt + 0.8 + i * 0.08))
            v = h * 0.8 if k == 0 else 168
            rect(c, xx + 102, 826 - v * e, 92, v * e, col, f, 6)
        line(c, x + 60, 829, x + 780, 829, MUTED, f, 2)
        key(c, x + 92, 880, "what it cost", "own", f)
        key(c, x + 400, 880, "what is paid back" if k == 0 else "what is paid", col, f)
    # a stay in hospital: the bill, and who pays it
    X, WD = 132, 1656
    f = a * ap(t, take)
    on = P(t, nhi - 0.2, nhi + 0.2)
    card(c, 96, 226, 1728, 372, mix(LINE, MAIN, on * 0.8), f, 20)
    bed(c, 186, 284, 92, SOFT, f, MAIN)
    txt(c, "A stay in hospital, for example", 262, 276, "b", 36, WHITE, f)
    txt(c, "Treatment that national health insurance covers", 262, 314, "r", 27, SOFT, f)
    txt(c, won(5e6), 1788, 300, "b", 50, WHITE, f, 1)
    w1 = WD * 0.8
    e = io(P(t, nhi, nhi + 1.7))
    rect(c, X, 340, w1 * e - 3, 66, MUTED, a, 8)
    txt(c, f"National health insurance pays {won(4e6)}", X + 26, 383, "s", 30, INK, a * P(e, 0.6, 0.9))
    f = a * ap(t, share)
    own(c, X + w1, 340, WD * 0.2, 66, f)
    own_txt(c, f"patient: {won(1e6)}", X + w1 + WD * 0.1, 383, 28, f)
    z = io(P(t, mainc, mainc + 0.9))  # the share, drawn larger
    f = a * P(t, mainc, mainc + 0.2)
    xl, xr = lerp(X + w1, X, z), X + WD
    yl = lerp(410, 458, z)
    for u, v in ((X + w1, xl), (xr, xr)):
        line(c, u, 410, v, yl, SOFT, f * 0.7, 2, [7, 7])
    e = io(P(t, eighty - 0.5, eighty + 0.7))
    k = (xr - xl) * 0.8 * e
    own(c, xl + k, yl, xr - xl - k, 76, f)
    rect(c, xl, yl, k - 3, 76, MAIN, f, 8)
    txt(c, f"The main contract pays back 80%: {won(8e5)}", X + 26, 506, "b", 32, INK, a * P(e, 0.75, 1))
    own_txt(c, won(2e5), X + WD * 0.9, 507, 32, a * P(e, 0.9, 1))
    # treatment outside national health insurance
    f = a * ap(t, some)
    card(c, 96, 622, 1728, 220, mix(LINE, RIDER, P(t, ride - 0.1, ride + 0.3)), f, 20)
    txt(c, "Treatment that isn’t covered", 132, 682, "b", 36, WHITE, f)
    txt(
        c,
        "its price is set by the hospital",
        132 + tw("Treatment that isn’t covered", "b", 36) + 22,
        682,
        "r",
        27,
        SOFT,
        f,
    )
    txt(c, won(1e6), 1788, 686, "b", 50, WHITE, f, 1)
    e0 = io(P(t, full - 0.1, full + 0.9))
    e = io(P(t, ride, seventy + 0.5))
    own(c, X + WD * 0.7 * e, 716, WD * (e0 - 0.7 * e), 76, a * P(t, full - 0.1, full))
    own_txt(c, "The patient pays all of it", X + WD / 2, 764, 32, a * P(e0, 0.6, 0.9) * (1 - P(t, ride - 0.2, ride)))
    rect(c, X, 716, WD * 0.7 * e - 3, 76, RIDER, a * P(e, 0, 0.05), 8)
    txt(c, f"A rider pays back 70%: {won(7e5)}", X + 26, 765, "b", 32, WHITE, a * P(e, 0.7, 0.95))
    own_txt(c, won(3e5), X + WD * 0.85, 765, 32, a * P(e, 0.9, 1))
    txt(
        c,
        f"In all, {won(6e6)} of costs, and {won(5e5)} stays with the patient.",
        960,
        908,
        "b",
        38,
        WHITE,
        a * ap(t, seventy),
        0.5,
    )
    txt(
        c,
        "The bill is an example. The policy has no death benefit, and no cash value.",
        96,
        968,
        "r",
        24,
        MUTED,
        a * ap(t, take + 0.5),
    )


def s_visit(c, t, a, t0):
    T = lambda w, d=0: at("visit", w, d)
    head(c, t, a, t0, "What it is", "A visit to the doctor")
    always, rid, thirty, pct, more, so, back, no, cap = (
        T("the patient always"),
        T("On the rider", -0.1),
        T("thirty thousand"),
        T("or thirty percent"),
        T("whichever is"),
        T("So a visit", -0.1),
        T("pays back fifteen"),
        T("And no visit", -0.1),
        T("more than two"),
    )
    q = a * ap(t, t0 + 0.2)
    X0, Y0, WD, HT = 236, 862, 900, 606
    z = io(P(t, no - 0.2, no + 1.5))  # the chart zooms out to the limit
    xm, ym = lerp(165e3, 440e3, z), lerp(112e3, 262e3, z)
    X, Y = lambda v: X0 + v / xm * WD, lambda v: Y0 - v / ym * HT
    f_back = lambda v: min(max(0, v - max(30e3, 0.3 * v)), 200e3)
    old, new = 1 - P(z, 0, 0.35), P(z, 0.65, 1)  # the two scales
    for v, on in [(v, old) for v in range(0, 151, 30)] + [(v, new) for v in range(0, 401, 100)]:
        txt(
            c,
            f"{v},000" if v else "0",
            X(v * 1e3),
            Y0 + 36,
            "r",
            23,
            MUTED,
            q * (on if v else 1) * (v * 1e3 <= xm),
            0.5,
        )
    for v, on in [(v, old) for v in (30, 60, 90)] + [(v, new) for v in (100, 200)]:
        line(c, X0, Y(v * 1e3), X0 + WD, Y(v * 1e3), LINE, q * on, 1.2)
        txt(c, f"{v},000", X0 - 16, Y(v * 1e3) + 8, "r", 23, MUTED, q * on, 1)
    txt(c, "paid back (₩)", X0 - 16, 240, "r", 24, MUTED, q, 0.5)
    txt(c, "what the visit cost (₩)", X0 + WD, Y0 + 72, "r", 24, MUTED, q, 1)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(X0, Y0 - HT - 2, WD + 4, HT + 6))
    # between the two lines: what the patient pays
    grow = lerp(0, 165e3, io(P(t, always - 0.1, more + 0.3))) + (440e3 - 165e3) * z
    xs = sorted([*np.linspace(0, grow, 80), *(v for v in (30e3, 100e3, 200e3 / 0.7) if v < grow)])  # with the corners
    up, lo = [(X(v), Y(v)) for v in xs], [(X(v), Y(f_back(v))) for v in xs]
    area(c, up, lo, WHITE, a * 0.10)
    area(c, lo, [(x, Y0) for x, _ in lo], RIDER, a * 0.22)
    line(c, X(0), Y(0), X(440e3), Y(440e3), SOFT, q, 3, [12, 10])
    poly(c, lo, LILAC, a * P(grow, 0, 1e4), 6)
    c.restore()
    line(c, X0, Y0, X0 + WD, Y0, MUTED, q, 2)
    line(c, X0, Y0, X0, Y0 - HT, MUTED, q, 2)
    txt(c, "the cost", X(76e3) - 14, Y(76e3) - 8, "s", 27, SOFT, q * (1 - z), 1)
    for v, s, tt, g1 in ((66e3, "₩30,000", thirty, so), (136e3, "30%", pct, so)):
        g = a * ap(t, tt) * (1 - P(t, g1 - 0.2, g1 + 0.2))
        y0, y1 = Y(min(v, ym)), Y(f_back(v))
        arrow(c, X(v), (y0 + y1) / 2, X(v), y1 - 4, WHITE, g, 3)
        arrow(c, X(v), (y0 + y1) / 2, X(v), y0 + 4, WHITE, g, 3)
        ww = tw(s, "b", 30) + 24
        rect(c, X(v) - ww / 2, (y0 + y1) / 2 - 22, ww, 44, BG_, g, 8)
        txt(c, s, X(v), (y0 + y1) / 2 + 11, "b", 30, WHITE, g, 0.5)
    # a visit that costs 45,000
    g = a * P(t, so, so + 0.2) * (1 - P(t, no - 0.2, no + 0.2))
    if g > 0.004:
        e, e2 = io(P(t, T("forty-five") - 0.5, T("forty-five") + 0.7)), io(P(t, back - 0.1, back + 0.8))
        w, x = 74, X(45e3) - 37
        hh = Y0 - Y(45e3)
        rect(c, x - 3, Y0 - hh * e - 3, w + 6, hh * e + 3, BG_, g)
        own(c, x, Y0 - hh * e, w, hh * e, g)
        txt(c, won(45000), x + w / 2, Y0 - hh * e - 16, "b", 34, WHITE, g * P(e, 0.5, 1), 0.5)
        h2 = (Y0 - Y(15e3)) * e2
        rect(c, x, Y0 - h2, w, h2, BG_, g)
        rect(c, x, Y0 - h2, w, h2 - 1, RIDER, g, 4)
        u = g * P(e2, 0.5, 1)
        for v, s, col in ((30e3, "₩30,000 stays with the patient", WHITE), (7.5e3, "₩15,000 comes back", LILAC)):
            s0 = f"{s}"
            ww = tw(s0, "b", 30) + 28
            rect(c, x + w + 18, Y(v) - 25, ww, 50, BG_, u * 0.92, 8)
            txt(c, s0, x + w + 32, Y(v) + 11, "b", 30, col, u)
    # the limit for one visit
    g = a * ap(t, cap - 0.1)
    line(c, X(0), Y(200e3), X(440e3), Y(200e3), WHITE, g, 3, [10, 9])
    txt(c, "at most ₩200,000", X(8e3), Y(200e3) - 18, "b", 34, WHITE, g)
    txt(c, "from a cost of ₩285,714", X(436e3), Y(200e3) + 44, "r", 27, WHITE, a * ap(t, cap + 0.5), 1)
    # the rules
    x, w = 1212, 612
    for k, (y, h, n, l, col, tt) in enumerate(
        (
            (226, 202, "On the rider", ("The patient pays ₩30,000,", "or 30% where that is more."), RIDER, rid),
            (
                450,
                246,
                "On the main contract",
                ("The patient pays ₩10,000 at a", "clinic, ₩20,000 at a large hospital,", "or 20% where that is more."),
                MAIN,
                more + 0.8,
            ),
            (718, 202, "Limits", ("₩200,000 back for one visit, and", "100 visits a year on the rider"), SOFT, no),
        )
    ):
        f = a * ap(t, tt)
        card(c, x, y, w, h, col, f, 20)
        rect(c, x + 32, y + 36, 26, 26, col, f, 6)
        txt(c, n, x + 74, y + 62, "b", 36, WHITE, f)
        wrap(c, l, x + 32, y + 114, "r", 31, SOFT, f, 0, 1.42)


GENERATIONS = (  # when each version was on sale: krlib's product-spec.md, "The other generations"
    ("1st", "to Sep 2009"),
    ("2nd", "Oct 2009 to Mar 2017"),
    ("3rd", "Apr 2017 to Jun 2021"),
    ("4th", "Jul 2021 to May 2026"),
    ("5th", "since May 2026"),
)


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "What it is", "A new price every year")
    q = a * ap(t, t0 + 0.2)
    man, twelve, last, age, cost, apart, pct, ref, five, gen, four = (
        T("a man of forty"),
        T("twelve thousand"),
        T("lasts only"),
        T("his age", -0.1),
        T("and the cost", -0.1),
        T("Apart from", -0.1),
        T("twenty-five"),
        T("And the insurer", -0.1),
        T("Every five", -0.1),
        T("the generation then"),
        T("This one"),
    )
    z = io(P(t, ref - 0.1, ref + 1.2))  # from the first two years to the first six
    Y0, k = lerp(826, 716, z), lerp(0.0355, 0.0244, z)
    px, w, x0 = lerp(520, 288, z), lerp(300, 210, z), lerp(232, 150, z)
    X = lambda i: x0 + i * px
    line(c, 96, Y0, 1824, Y0, MUTED, q, 2)
    aged = PRICE[0] * 1.04
    for i in range(6):
        on = (man - 0.1, age, *(ref + 0.9 + j * 0.28 for j in range(3)), gen)[i]
        f = a * ap(t, on)
        h = PRICE[i] * k
        e = io(P(t, on, on + 0.7))
        if i == 1:  # the second price is made of the first, his age, and the cost of care
            e = P(t, on, on + 0.3)
            h1, h2 = PRICE[0] * k, aged * k
            u, v = io(P(t, age + 0.3, age + 0.9)), io(P(t, cost + 0.2, cost + 0.9))
            rect(c, X(1), Y0 - h1, w, h1, AMBER, f * lerp(0.42, 1, z), 4)
            rect(c, X(1), Y0 - h1 - (h2 - h1) * u - 2 * u, w, (h2 - h1) * u, WHITE, a * P(u, 0, 0.1) * (1 - z), 2)
            rect(c, X(1), Y0 - h2 - (h - h2) * v - 4 * v, w, (h - h2) * v, AMBER, a * P(v, 0, 0.1), 2)
            rect(c, X(1), Y0 - h, w, h, AMBER, a * z, 4)
        elif i < 5:
            rect(c, X(i), Y0 - h * e, w, h * e, AMBER, a * P(t, on, on + 0.1), 4)
        else:
            rect(c, X(i), Y0 - h * e, w, h * e, AMBER, a * 0.16 * P(t, on, on + 0.1), 4)
            dashbox(c, X(i) + 2, Y0 - h * e + 2, w - 4, h * e - 2, AMBER, a * P(t, on, on + 0.1), 6)
        txt(c, f"year {i + 1}", X(i) + w / 2, Y0 + 38, "s", 27, SOFT, f, 0.5)
        if i != 1:
            g = f * P(e, 0.7, 1) * (ap(t, twelve) if i == 0 else 1)
            txt(c, won(PRICE[i]), X(i) + w / 2, Y0 - h - 18, "b", lerp(46, 34, z), AMBER, g, 0.5)
        else:
            g = a * ap(t, cost + 0.9)
            y = lerp(Y0 - aged * 1.25 * k - 20, Y0 - h - 18, z)
            txt(
                c,
                won(PRICE[1]),
                X(1) + w / 2,
                y if z > 0.5 else Y0 - h / 2 + 16,
                "b",
                lerp(46, 34, z),
                AMBER if z > 0.5 else WHITE,
                g * abs(2 * z - 1),
                0.5,
            )
        if 0 < i < 5:  # the insurer has to renew
            p = P(t, on + 0.25, on + 0.6) if i > 1 else P(t, ref + 0.8, ref + 1.15)
            circ(c, X(i) - (px - w) / 2, Y0 - 56, 24, BG_, a * ap(t, on if i > 1 else ref + 0.7) * (z > 0.6))
            circ(c, X(i) - (px - w) / 2, Y0 - 56, 24, GREEN, a * ap(t, on if i > 1 else ref + 0.7) * (z > 0.6), 3)
            check(c, X(i) - (px - w) / 2, Y0 - 56, 11, GREEN, a * (z > 0.6), p, 5)
    b = a * (1 - P(z, 0, 0.35))
    wrap(c, ("a month,", "for a man of 40"), X(0) + w / 2, Y0 - PRICE[0] * k + 58, "s", 30, INK, b * ap(t, twelve), 0.5)
    e = io(P(t, last - 0.1, last + 0.7))
    g = b * P(t, last - 0.1, last)
    y = Y0 + 62
    line(c, X(0), y, X(0) + w * e, y, WHITE, g, 3)
    line(c, X(0), y - 9, X(0), y + 9, WHITE, g, 3)
    line(c, X(0) + w * e, y - 9, X(0) + w * e, y + 9, WHITE, g, 3)
    txt(c, "one year only", X(0) + w / 2, y + 36, "s", 27, WHITE, b * ap(t, last + 0.3), 0.5)
    x = X(1) + w + 30
    for v, dy, s, s2, tt in (
        (aged, 30, "+4%", "a year older", age + 0.4),
        (PRICE[1], -16, "+5%", "care costs more", cost + 0.3),
    ):
        g = b * ap(t, tt)
        y = Y0 - v * k + (10 if v == aged else 12)
        line(c, X(1) + w + 6, y, x + 20, y + dy, SOFT, g, 2.5)
        txt(c, s, x + 32, y + dy + 12, "b", 36, WHITE, g)
        txt(c, s2, x + 32 + tw(s, "b", 36) + 14, y + dy + 11, "r", 30, SOFT, g)
    # the corridor of 25% up or down
    g = b * ap(t, apart)
    e = io(P(t, pct - 0.5, pct + 0.7))
    y1, y2 = Y0 - aged * k * (1 + 0.25 * e), Y0 - aged * k * (1 - 0.25 * e)
    dashbox(c, X(1) - 16, y1, w + 32, y2 - y1, WHITE, g * P(e, 0, 0.05), 8, 3)
    txt(c, "+25%", X(1) - 30, y1 + 24, "b", 34, WHITE, g * P(e, 0.8, 1), 1)
    txt(c, "−25%", X(1) - 30, y2 + 2, "b", 34, WHITE, g * P(e, 0.8, 1), 1)
    txt(
        c,
        "the most that the price may move in a year, apart from age",
        X(1) + w / 2,
        y1 - 22,
        "r",
        29,
        SOFT,
        g * P(e, 0.8, 1),
        0.5,
    )
    # every renewal is for the customer to decide
    g = a * ap(t, ref + 0.5) * (1 - P(t, five - 0.3, five))
    circ(c, 120, 850, 24, GREEN, g, 3)
    check(c, 120, 850, 11, GREEN, g, 1, 5)
    txt(c, "The insurer has to renew the policy. Only the customer can say no.", 164, 861, "s", 32, WHITE, g)
    # the generations
    g = a * ap(t, five)
    xg = X(5) - (px - w) / 2
    line(c, xg, Y0 + 44, xg, Y0 - 470, WHITE, g, 3, [12, 10])
    txt(c, "after five years", xg - 16, Y0 - 474, "r", 27, SOFT, g, 1)
    for i, (n, s) in enumerate(GENERATIONS):
        f = a * ap(t, five + 0.3 + i * 0.1)
        hot = P(t, four - 0.1, four + 0.3) if i == 3 else 0
        h5 = P(t, gen, gen + 0.3) if i == 4 else 0
        x = 96 + i * 349
        rect(c, x, 800, 332, 112, mix(PANEL, AMBER, max(hot, 0)), f, 12)
        rect(c, x, 800, 332, 112, mix(LINE, AMBER, max(hot, h5)), f, 12, 2.5)
        txt(c, f"{n} generation", x + 166, 848, "b", 31, mix(WHITE, INK, hot), f, 0.5)
        txt(c, s, x + 166, 888, "r", 26, mix(SOFT, INK, hot), f, 0.5)
    txt(
        c,
        "Year 1: average of ten insurers, June 2021 (Financial Services Commission). Later years: krlib’s projection.",
        96,
        968,
        "r",
        24,
        MUTED,
        a * ap(t, twelve + 0.3),
    )


def s_bands(c, t, a, t0):
    T = lambda w, d=0: at("bands", w, d)
    head(c, t, a, t0, "What it is", "Claims move the rider’s price")
    q = a * ap(t, t0 + 0.2)
    dep, none, one, half, three, only, back = (
        T("what it paid"),
        T("Nothing at all", -0.1),
        T("From one million", -0.1),
        T("From one and a half", -0.1),
        T("From three", -0.1),
        T("But only"),
        T("and the discount is back"),
    )
    Y0, U, w, px, x0 = 690, 106, 250, 349, 137
    line(c, 96, Y0, 1824, Y0, MUTED, q, 2)
    txt(c, "The price a month", 96, 246, "s", 29, SOFT, q)
    txt(c, "What the rider paid out in the year before", 960, 790, "s", 29, SOFT, a * ap(t, dep), 0.5)
    for i, (n, l, tt) in enumerate(
        (
            (1, "nothing", none),
            (1, "less than ₩1 million", one - 0.9),
            (2, "from ₩1 million", one),
            (3, "from ₩1.5 million", half),
            (4, "from ₩3 million", three),
        )
    ):
        f = a * ap(t, tt)
        x = x0 + i * px
        txt(c, l, x + w / 2, Y0 + 42, "s", 28, WHITE, a * ap(t, dep + i * 0.1) * lerp(0.5, 1, P(t, tt, tt + 0.3)), 0.5)
        for j in range(n):  # one block is the normal price
            s = tt + 0.25 + j * 0.16 if j else t0 + 0.4 + i * 0.1
            e = out(P(t, s, s + 0.35))
            h = U - 5
            y = Y0 - (j + 1) * U
            hot = P(t, tt + 0.1, tt + 0.5) if i == 0 else 0
            col = RED if j else mix(MUTED, GREEN, hot)
            cut = 0.05 * h * hot  # about 5%
            f0 = a * P(t, s, s + 0.15) * (0.9 if j else lerp(0.45, 0.95, P(t, tt, tt + 0.3)))
            rect(c, x, y + 2 + cut - 30 * (1 - e), w, h - cut, col, f0, 7)
            if i == 0:
                dashbox(c, x + 1, y + 2, w - 2, h, GREEN, a * hot, 7, 2.5)
        s = ("about 5% off", "the normal price", "× 2", "× 3", "× 4")[i]  # the discount: published as about 5%
        col = (GREEN, SOFT, RED, RED, RED)[i]
        txt(c, s, x + w / 2, Y0 - n * U - 20, "b", 36 if i < 2 else 54, col, a * ap(t, tt + 0.3 + n * 0.12), 0.5)
    # only the last year counts
    f = a * ap(t, only)
    for i, (n, l, tt) in enumerate(
        (
            ("Year 1", "the rider pays out ₩3 million", only),
            ("Year 2", "four times the price, and no claims", only + 0.9),
            ("Year 3", "the discount is back", back - 0.1),
        )
    ):
        f = a * ap(t, tt)
        x = 96 + i * 592
        col = (RED, RED, GREEN)[i]
        card(c, x, 828, 544, 104, col, f, 16)
        txt(c, n, x + 28, 870, "b", 30, WHITE, f)
        txt(c, l, x + 28, 908, "r", 28, SOFT, f)
        if i:
            arrow(c, x - 42, 880, x - 8, 880, SOFT, f, 5)
    txt(
        c,
        "In force since 1 July 2024. Claims for severe illness don’t count. After two years without claims on the rider, the whole premium is also 10% lower.",
        96,
        972,
        "r",
        24,
        MUTED,
        a * ap(t, dep + 0.5),
    )


CSVS = (
    ("model_point_table", "who is insured, and with which cover"),
    ("mort_table", "the chance of dying, by age"),
    ("lapse_table", "how many stop paying, by policy year"),
    ("utilisation_table", "how often people are treated, by age"),
    ("severity_table", "what a stay, a visit or an injection costs"),
    ("claim_shape_table", "how claims differ between customers"),
    ("oop_ceiling_table", "yearly cap on a patient’s share, by income"),
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Medical_KR_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 590, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    pp = []
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.1, da + 0.55 + i * 0.1))
        y = 232 + i * 103
        card(c, 96, y, 520, 88, LINE, f, 12, INK)
        txt(c, n + ".csv", 120, y + 38, "m", 25, WHITE, f)
        txt(c, l, 120, y + 70, "r", 23, MUTED, f)
        g = f * 0.9 * P(t, da + 0.25, da + 0.6)
        pp.append(([(618, y + 44), (660, y + 44), (712, 585)], t + i * 0.13, AMBER, g, 2, 0.6, 5))
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 712, 485, 268, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 846, 569, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 846, 623, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(980, 585), (1056, 585)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1056, 485, 284, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1198, 569, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1198, 623, "m", 27, TEAL, f * h, 0.5)
    pp = []
    for i, (n, l1, l2) in enumerate(
        (
            (1, "₩11,982 a month", "man of 40, with the rider"),
            (3, "₩8,500 a month", "newborn boy, with the rider"),
            (4, "₩33,000 a month", "woman of 65, with the rider"),
            (5, "₩4,793 a month", "man of 40, without the rider"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 240 + i * 176
        pp.append(([(1342, 585), (1382, 585), (1382, y + 80), (1424, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6))
        card(c, 1426, y, 398, 160, TEAL, f, 16)
        txt(c, f"Projection[{n}]", 1450, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1450, y + 76, "s", 24, TEAL, f)
        txt(c, l2, 1450, y + 106, "r", 22, SOFT, f)
        k = P(t, mo, mo + 2.0) * 25
        for j in range(25):
            rect(c, 1450 + j * 14, y + 122, 9.8, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    txt(c, "four of the ten policies in the file", 1824, 976, "r", 24, MUTED, a * ap(t, pj + 1.8), 1)


def s_spread(c, t, a, t0):
    T = lambda w, d=0: at("spread", w, d)
    head(c, t, a, t0, "The model", "What a visit costs the insurer")
    avg, cost, put, paid, most, few, five, each, true, short, third = (
        T("the average visit"),
        T("a hundred and forty"),
        T("Put that", -0.1),
        T("and a hundred and five"),
        T("But most visits", -0.1),
        T("and a few cost"),
        T("five costs"),
        T("and puts each"),
        T("The true average"),
        T("The shortcut", -0.1),
        T("a third too"),
    )
    q = a * ap(t, t0 + 0.2)
    X0, Y0, WD = 212, 884, 920
    k = 590 / 450e3  # px per won; the last column is taller than the chart, and broken
    TOP = Y0 - 614
    for v in range(0, 401, 100):
        line(c, X0, Y0 - v * 1e3 * k, X0 + WD, Y0 - v * 1e3 * k, MUTED if v == 0 else LINE, q, 2 if v == 0 else 1.2)
        txt(c, f"{v},000" if v else "0", X0 - 16, Y0 - v * 1e3 * k + 8, "r", 23, MUTED, q, 1)
    txt(c, "cost of a visit (₩)", 96, 246, "r", 24, MUTED, q)
    z = io(P(t, most + 0.1, few + 0.9))  # the block of average cost turns into the five real costs: the same area
    e0 = io(P(t, avg - 0.2, avg + 0.8))
    s1 = io(P(t, put + 0.3, paid + 0.5)) * (1 - P(t, most - 0.2, most + 0.2))  # the average, through the rules
    late = P(t, true - 0.3, true + 0.1)  # the two averages take the place of the costs
    x = X0
    for i, (cst, pr, back) in enumerate(VISIT["points"]):
        w = pr * WD
        h = min(lerp(VISIT["mean"], cst, z) * k, Y0 - TOP)
        gap = 4 * z
        xx, ww, xm = x + gap / 2, w - gap, x + w / 2
        s2 = io(P(t, each + i * 0.22, each + 0.6 + i * 0.22))
        wd = ww + (1 - z) * 0.8
        rect(c, xx, Y0 - h * e0, wd, h * e0, mix(BG_, SOFT, 0.5), a * P(t, avg - 0.2, avg) * (1 - max(s1, s2)), 4 * z)
        if s1 > 0:
            b = VISIT["short"] * k
            own(c, X0, Y0 - h, WD, h, a * s1) if i == 0 else None
            rect(c, xx, Y0 - b, wd, b, mix(BG_, RIDER, s1), a)
        if s2 > 0:
            b = back * k * s2
            own(c, xx, Y0 - h, ww, h, a * s2)
            rect(c, xx, Y0 - b, ww, b, BG_, a)
            rect(c, xx, Y0 - b, ww, b, RIDER, a, 4)
        g = a * ap(t, lerp(most, few, i / 4) + 0.5)
        if i < 4:
            r = i == 3  # the fourth column is narrower than its label
            txt(
                c,
                won(cst),
                x + w - 14 if r else xm,
                Y0 - h - 16,
                "b",
                32,
                WHITE,
                g * (1 if r else 1 - late),
                1 if r else 0.5,
            )
        else:  # the last one is out of scale
            for dy in (0, 12):
                line(c, xm - 15, Y0 - 556 - dy + 5, xm + 15, Y0 - 556 - dy - 5, BG_, a * z, 6)
            txt(c, won(cst), x + w, TOP - 14, "b", 32, WHITE, g, 1)
        txt(c, f"{pr * 100:.0f}%", xm, Y0 + 36, "s", 27, SOFT, a * ap(t, five + i * 0.15), 0.5)
        if 1 <= i <= 2:
            txt(c, won(back), xm, Y0 - back * k / 2 + 11, "b", 32, WHITE, a * P(s2, 0.7, 1) * (1 - late), 0.5)
        x += w
    txt(c, "share", X0 - 16, Y0 + 36, "r", 25, SOFT, a * ap(t, five), 1)
    g = a * ap(t, each + 1.3)
    line(c, X0, Y0 - 200e3 * k, X0 + WD, Y0 - 200e3 * k, WHITE, g, 3, [10, 9])
    txt(c, "at most ₩200,000 comes back", X0 + 14, Y0 - 200e3 * k - 16, "s", 28, WHITE, g)
    # the average cost, and what the rules make of it
    g = a * ap(t, cost) * (1 - P(t, most - 0.1, most + 0.3))
    txt(c, f"the average cost: {won(VISIT['mean'])}", X0 + WD / 2, Y0 - VISIT["mean"] * k - 18, "b", 36, WHITE, g, 0.5)
    txt(
        c,
        f"paid back: {won(VISIT['short'])}",
        X0 + WD / 2,
        Y0 - VISIT["short"] * k / 2 + 12,
        "b",
        36,
        WHITE,
        a * P(s1, 0.5, 1),
        0.5,
    )
    # the two averages
    for v, n, col, tt, dy in (
        (VISIT["true"], "true average", LILAC, true - 0.1, 32),
        (VISIT["short"], "shortcut", RED, short, -13),
    ):
        g = a * ap(t, tt)
        y = Y0 - v * k
        line(c, X0, y, X0 + WD, y, BG_, g * 0.6, 9)
        line(c, X0, y, X0 + WD, y, col, g, 4, None if v == VISIT["true"] else [12, 10])
        txt(c, n, X0 + 14, y + dy, "b", 29, col, g)
    # what happens to an average, and to the average of what happens
    x = 1188
    f = a * ap(t, t0 + 0.5)
    card(c, x, 226, 636, 150, LINE, f, 20, INK)
    txt(c, "The rules for a visit, on the rider", x + 32, 274, "b", 28, WHITE, f)
    wrap(
        c,
        ("₩30,000 or 30% stays with the patient.", "At most ₩200,000 comes back."),
        x + 32,
        314,
        "r",
        27,
        SOFT,
        f,
        0,
        1.33,
    )
    for (y, n, l, v, r), col, tt, tv, tr in zip(
        (
            (394, "The average, through the rules", "149,350 less 30%", VISIT["short"], "a third too high"),
            (
                608,
                "Five costs, through the rules",
                "35% × 15,000 + 30% × 60,000 + …",
                VISIT["true"],
                "the true average",
            ),
        ),
        (RED, LILAC),
        (put, each),
        (paid, true - 0.1),
        (third - 0.2, true + 0.3),
    ):
        f = a * ap(t, tt)
        hot = P(t, short, short + 0.4) if col == RED else P(t, tv, tv + 0.4)
        cc = mix(SOFT, col, hot)
        card(c, x, y, 636, 196, cc, f, 20)
        if col == RED:
            cross(c, x + 52, y + 50, 13, RED, f, P(t, short + 0.1, short + 0.6), 6)
        else:
            check(c, x + 52, y + 50, 15, LILAC, f, P(t, tv + 0.1, tv + 0.6), 6)
        txt(c, n, x + lerp(32, 86, hot), y + 61, "b", 32, WHITE, f)
        txt(c, l, x + 32, y + 106, "r", 27, SOFT, f)
        txt(c, won(v), x + 32, y + 168, "b", 52, cc, a * ap(t, tv))
        txt(c, r, x + 604, y + 166, "b", 32, cc, a * ap(t, tr), 1)
    f = a * ap(t, each + 0.6)
    txt(c, "A cheap visit loses most to the fixed ₩30,000.", x + 32, 856, "r", 27, SOFT, f)
    txt(c, "An expensive one is cut off at ₩200,000.", x + 32, 894, "r", 27, SOFT, f)
    txt(
        c,
        "The five costs and their shares are krlib’s assumptions. Each column is as wide as its share of the visits.",
        96,
        972,
        "r",
        24,
        MUTED,
        a * ap(t, five),
    )


OFTEN = (  # as in data.json: how often a year, and what is paid each time
    ("Hospital stays", MAIN, RIDER),
    ("Visits, main contract", MAIN, MAIN),
    ("Visits, rider", RIDER, RIDER),
    ("Physiotherapy, rider", RIDER, RIDER),
    ("Injections, rider", RIDER, RIDER),
    ("MRI scans, rider", RIDER, RIDER),
)


def s_often(c, t, a, t0):
    T = lambda w, d=0: at("often", w, d)
    head(c, t, a, t0, "The model", "How often he claims")
    none, sets, match, fig, two, one, inall, sumup = (
        T("no rates"),
        T("So krlib", -0.1),
        T("to match"),
        T("claims of eighty"),
        T("That gives", -0.1),
        T("and one on the rider"),
        T("In all", -0.1),
        T("a hundred and nineteen"),
    )
    # no published rates, so a published result
    b = 1 - P(t, two - 0.35, two)
    f = a * ap(t, t0 + 0.4) * b
    if f > 0.004:
        card(c, 96, 290, 800, 500, LINE, f, 24)
        for i in range(5):
            for j in range(3):
                rect(c, 146 + j * 236, 340 + i * 54, 226, 44, DIM if i == 0 else INK, f * 0.9, 6)
                s = ("age", "visits a year", "cost")[j] if i == 0 else str(20 + i * 10) if j == 0 else "?"
                txt(c, s, 259 + j * 236, 370 + i * 54, "s", 25, SOFT if i == 0 or j == 0 else MUTED, f, 0.5)
        f = a * ap(t, none) * b
        cross(c, 164, 690, 18, RED, f, P(t, none + 0.2, none + 0.7), 7)
        txt(c, "No published claim rates", 206, 685, "b", 40, WHITE, f)
        txt(c, "for indemnity medical insurance", 206, 730, "r", 30, SOFT, f)
        arrow(c, 916, 540, 1004, 540, TEAL, a * ap(t, sets) * b, 6)
        f = a * ap(t, sets) * b
        card(c, 1024, 290, 800, 500, TEAL, f, 24)
        txt(c, "krlib’s own rates", 1074, 356, "b", 40, WHITE, f)
        txt(c, "set so that the claims match what was published", 1074, 402, "r", 30, SOFT, a * ap(t, match) * b)
        g = a * ap(t, match + 0.2) * b
        e = io(P(t, match + 0.2, match + 1.0))
        rect(c, 1074, 452, 700 * e, 84, AMBER, g, 10)
        txt(c, "premiums", 1098, 505, "s", 32, INK, g * P(e, 0.6, 1))
        g = a * ap(t, fig - 0.1) * b
        e = io(P(t, fig - 0.1, fig + 1.3))
        rect(c, 1074, 552, 700 * 0.828 * e, 84, SOFT, g, 10)
        txt(c, "claims", 1098, 605, "s", 32, INK, g * P(e, 0.4, 0.8))
        txt(c, "82.8%", 1074 + 700 * 0.828 - 24, 608, "b", 42, INK, g * P(e, 0.9, 1), 1)
        g = a * ap(t, fig + 0.4) * b
        txt(c, "4th generation, first half of 2022, non-life insurers", 1074, 690, "r", 28, SOFT, g)
        txt(c, "Source: Korea Insurance Research Institute, 2024", 1074, 730, "r", 26, MUTED, g)
    # ten years of a man of forty
    f = a * ap(t, two)
    x1, x2, xw, x3, x4 = 96, 476, 640, 1420, 1456
    for s, x, al in (("On average, in ten years", x2, 0), ("paid each time", x3, 1), ("a year", 1800, 1)):
        txt(c, s, x, 252, "s", 27, MUTED, f, al)
    SUM = sum(r * v for _, r, v in D["often"])
    k = 180 / (D["often"][1][1] * D["often"][1][2])
    for i, ((n, col, col2), (_, r, v)) in enumerate(zip(OFTEN, D["often"])):
        tt = two if i == 1 else one - 0.1 if i == 2 else inall - 0.9 + (0, 0, 0, 0.12, 0.24, 0.36)[i]
        on = P(t, tt, tt + 0.4)
        f = a * ap(t, two) * lerp(0.3, 1, on)
        y = 276 + i * 98
        rect(c, 96, y, 1728, 88, PANEL, f, 12)
        txt(c, n, x1 + 28, y + 55, "s", 31, WHITE, f)
        for j in range(10):
            line(c, x2 + j * 64 + 2, y + 68, x2 + j * 64 + 60, y + 68, DIM, f, 3)
        m = r * 10  # one square for each time in ten years, and a part of one for the rest
        q = math.ceil(m)
        e = m * io(P(t, tt + 0.1, tt + (1.3 if i == 1 else 0.7)))
        for j in range(q):
            u = clamp(m - j)
            xx = x2 + (j * 32 + 4 if q > 10 else (j + 0.5) * xw / q - 12 if q > 1 else 4)
            if u < 1:
                rect(c, xx + 1, y + 23, 22, 32, col, f * (e > j) * 0.6, 5, 2)
            rect(c, xx, y + 22, 24 * u * clamp(e - j), 34, col, f, 5 if u >= 1 else 2)
        txt(c, f"{m:.1f}" if m > 10 else f"{m:.2f}", x2 + xw + 74, y + 56, "b", 33, WHITE, f * on, 1)
        txt(c, "×", x2 + xw + 99, y + 55, "r", 29, MUTED, f * on, 0.5)
        txt(c, won(v), x3, y + 56, "r", 30, SOFT, f * on, 1)
        w = r * v * k
        e = io(P(t, tt + 0.3, tt + 1.0))
        if i == 0:
            w1 = D["ann"]["GE_IN"][0] * k
            rect(c, x4, y + 26, w1 * e - 1, 36, MAIN, f, 4)
            rect(c, x4 + w1 * e + 1, y + 26, (w - w1) * e - 1, 36, RIDER, f, 4)
        else:
            rect(c, x4, y + 26, w * e, 36, col, f, 4)
        txt(c, won(r * v), 1800, y + 56, "b", 32, WHITE, f * P(e, 0.6, 1), 1)
    f = a * ap(t, inall)
    txt(c, "A year of claims", 124, 922, "b", 40, WHITE, f)
    e = io(P(t, inall + 0.2, sumup + 0.3))
    k = 700 / (PRICE[0] * 12)  # the whole bar is a year of premiums
    w1 = (D["ann"]["GE_IN"][0] + D["ann"]["GE_OUT"][0]) * k
    w2 = SUM * k - w1
    rect(c, x2, 880, 700, 60, AMBER, f * 0.28, 8)
    rect(c, x2, 880, w1 * e - 2, 60, MAIN, f, 8)
    rect(c, x2 + w1 * e, 880, w2 * e, 60, RIDER, f, 8)
    txt(c, "main contract", x2 + w1 / 2, 919, "s", 27, INK, f * P(e, 0.6, 0.9), 0.5)
    txt(c, "rider", x2 + w1 + w2 / 2, 919, "s", 27, WHITE, f * P(e, 0.7, 1), 0.5)
    txt(c, f"{SUM / (PRICE[0] * 12):.1%} of the premiums", x2 + 716, 920, "b", 29, AMBER, f * P(e, 0.7, 1))
    txt(c, won(SUM), 1800, 926, "b", 56, WHITE, a * ap(t, sumup), 1)
    txt(
        c,
        "krlib’s assumptions for a man of 40. Both the main contract and the rider pay for hospital stays.",
        96,
        980,
        "r",
        24,
        MUTED,
        a * ap(t, two + 0.5),
    )


STEP = (
    ("premiums(0)", "at the start of the month", D["prem"][0], AMBER, "The premium comes", 0.0, 2),
    ('claims(0, "GE_IN")', "main contract, hospital stays", -D["claims"]["GE_IN"][0], MAIN, "A twelfth", 0.0, 2),
    ('claims(0, "GE_OUT")', "main contract, visits", -D["claims"]["GE_OUT"][0], MAIN, "A twelfth", 0.45, 2),
    ('claims(0, "NP_IN")', "rider, hospital stays", -D["claims"]["NP_IN"][0], RIDER, "A twelfth", 0.9, 2),
    ('claims(0, "NP_OUT")', "rider, visits", -D["claims"]["NP_OUT"][0], RIDER, "A twelfth", 1.35, 2),
    (
        'claims(0, "NP_THREE")',
        "rider, physiotherapy, injections and MRI scans",
        -D["claims"]["NP_THREE"][0],
        RIDER,
        "A twelfth",
        1.8,
        2,
    ),
    (
        "commissions(0) + expenses(0) + claim_expenses(0)",
        "6% and 7% of the premium, and 3% of the claims",
        -D["comm"][0] - D["exp"][0] - D["clexp"][0],
        MUTED,
        "Commission and",
        0.0,
        2,
    ),
    (
        "pols_death(0) + pols_lapse(0)",
        "0.011% die, and 0.87% lapse",
        D["dead"][0] + D["lapsed"][0],
        PINK,
        "Last come",
        0.0,
        6,
    ),
    ("pols_if(1)", "still in force, into the next month", D["pif"][1], TEAL, "And ninety-nine", 0.0, 6),
)


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 0", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[4], s[5] - 0.1) for s in STEP]
    for i, (n, l, v, col, _, _, dp) in enumerate(STEP):
        g = P(t, on[i], on[i] + 0.3)
        act = g * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 8 else 0))
        u = t0 + 0.85 + i * 0.2  # first the nine steps light up once, in their order
        h = max(g, P(t, u, u + 0.15) * (1 - P(t, u + 0.25, u + 0.6)))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.4, 1, h)
        y = 222 + i * 83
        card(c, 96, y, 1030, 74, mix(LINE, col, h), f, 13, mix(PANEL, col, 0.2 * act))
        circ(c, 138, y + 37, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 138, y + 46, "s", 25, (WHITE if col == RIDER else INK) if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 180, y + 32, "M", 24, WHITE, f)
        txt(c, l, 180, y + 61, "r", 22, SOFT, f)
        s = f"{'−' if v < 0 else ''}{abs(v):,.{dp}f}"
        txt(c, s, 1100, y + 51, "b", 38, {MUTED: SOFT, RIDER: LILAC}.get(col, col), f * g, 1)
    # the money of the month: what comes in, and what it is used for
    left, goes, comm = T("About two hundred"), on[1], on[6]
    prem = D["prem"][0]
    mainc = D["claims"]["GE_IN"][0] + D["claims"]["GE_OUT"][0]
    rider = sum(D["claims"][k_][0] for k_ in KINDS[2:])
    cost = D["comm"][0] + D["exp"][0] + D["clexp"][0]
    z, k, X, w = 786, 470 / prem, lambda j: 1206 + j * 126, 108
    q = a * ap(t, t0 + 0.4)
    txt(c, "Cash flow of the month, in won", 1206, 250, "s", 28, SOFT, q)
    line(c, 1196, z, 1824, z, MUTED, q, 2)
    lv = prem
    e = io(P(t, on[0], on[0] + 0.8))
    rect(c, X(0), z - prem * k * e, w, prem * k * e, AMBER, a * P(t, on[0], on[0] + 0.1), 4)
    txt(c, "premium", X(0) + w / 2, z + 34, "s", 24, SOFT, q, 0.5)
    txt(c, f"{prem:,.0f}", X(0) + w / 2, z - prem * k - 14, "b", 30, AMBER, a * P(e, 0.7, 1), 0.5)
    for j, (v, col, n, tt, d) in enumerate(
        (
            (mainc, MAIN, ("main", "contract"), goes, 0.9),
            (rider, RIDER, ("rider",), goes + 0.9, 1.2),
            (cost, MUTED, ("costs",), comm, 0.8),
        ),
        1,
    ):
        e = io(P(t, tt, tt + d))
        f = a * P(t, tt, tt + 0.1)
        line(c, X(j - 1) + w, z - lv * k, X(j) + w, z - lv * k, SOFT, f * 0.6, 2, [6, 7])
        rect(c, X(j), z - lv * k, w, v * k * e, col, f, 4)
        wrap(c, n, X(j) + w / 2, z + 34, "s", 24, SOFT, q, 0.5, 1.15)
        txt(
            c,
            f"−{v:,.0f}",
            X(j) + w / 2,
            z - lv * k - 14,
            "b",
            30,
            {MUTED: SOFT, RIDER: LILAC}.get(col, col),
            a * P(e, 0.7, 1),
            0.5,
        )
        lv -= v
    f = a * ap(t, left)
    line(c, X(3) + w, z - lv * k, X(4) + w, z - lv * k, SOFT, f * 0.6, 2, [6, 7])
    rect(c, X(4), z - lv * k, w, lv * k, GREEN, f, 2)
    txt(c, "left", X(4) + w / 2, z + 34, "s", 24, SOFT, q, 0.5)
    txt(c, f"{lv:,.0f}", X(4) + w / 2, z - lv * k - 18, "b", 46, GREEN, f, 0.5)
    # the policies
    f = a * ap(t, on[7])
    txt(c, "Still in force", 1206, 908, "s", 29, TEAL, f)
    e = io(P(t, on[7], on[7] + 1.2))
    v = lerp(1, D["pif"][1], e)
    rect(c, 1206, 926, 618, 28, INK, f, 14)
    rect(c, 1206, 926, 618 * v, 28, TEAL, f, 14)
    txt(c, f"{v:.2%}", 1824, 908, "b", 36, TEAL, f, 1)


def s_renew(c, t, a, t0):
    T = lambda w, d=0: at("renew", w, d)
    head(c, t, a, t0, "The model", "A new price after twelve months")
    works, age, cost, eight, fourth, sets, feed = (
        T("the model works"),
        T("Age adds", -0.1),
        T("Medical costs", -0.1),
        T("and eight"),
        T("From the fourth", -0.1),
        T("also set"),
        T("So the claims", -0.1),
    )
    # the price of the next year, factor by factor
    cols = (
        (500, 176, "a month, year 1"),
        (732, 136, "his age"),
        (924, 136, "medical costs"),
        (1188, 280, "last year’s claims"),
        (1480, 176, "a month, year 2"),
    )
    for (x, w, n), tt in zip(cols, (t0 + 0.4, age, cost, fourth, works)):
        txt(c, n, x, 250, "s", 26, MUTED, a * ap(t, tt), 0.5)
    base, grow = D["base"], (D["rules"]["trend"][0], D["rules"]["trend"][1])
    for i, (n, code, col, b, g_, tg) in enumerate(
        (
            ("Main contract", "prem_ge_base(y)", MAIN, base["main"], grow[0], cost + 0.5),
            ("Rider", "prem_np_base(y)", RIDER, base["rider"], grow[1], eight),
        )
    ):
        y = 268 + i * 98
        f = a * ap(t, t0 + 0.3 + i * 0.1)
        card(c, 96, y, 1728, 88, col, f, 14)
        txt(c, n, 126, y + 42, "b", 31, WHITE, f)
        txt(c, code, 126, y + 72, "m", 21, MUTED, f)
        done = ap(t, tg + 0.7)
        for (x, w, _), s, tt, cc in zip(
            cols,
            (won(b[0]), "1.04", f"{1 + g_:.3f}".rstrip("0"), "", won(b[1])),
            (t0 + 0.5, age + 0.1 + i * 0.15, tg, 0, tg + 0.7),
            (WHITE, WHITE, WHITE, WHITE, WHITE),
        ):
            g = a * ap(t, tt)
            if s:
                rect(c, x - w / 2, y + 14, w, 60, INK, g, 10)
                txt(c, s, x, y + 56, "b", 34, cc, g, 0.5)
        for x, s, tt in ((626, "×", age), (828, "×", cost), (1362, "=", tg + 0.5)):
            txt(c, s, x, y + 55, "b", 32, SOFT, a * ap(t, tt), 0.5)
        txt(c, f"+{b[1] / b[0] - 1:.1%}", 1800, y + 56, "b", 34, {RIDER: LILAC}.get(col, col), a * done, 1)
        if i:  # the rider also follows the customer's own claims, from the fourth year
            g = a * ap(t, fourth)
            h = P(t, fourth, fourth + 0.4)
            txt(c, "×", 1018, y + 55, "b", 32, SOFT, g, 0.5)
            rect(c, 1048, y + 10, 280, 68, RIDER, g * 0.9, 10)
            txt(c, "0.957, 1, 2, 3 or 4", 1188, y + 42, "b", 27, WHITE, g, 0.5)
            txt(c, "from the fourth year", 1188, y + 68, "r", 21, WHITE, g, 0.5)
    y = 464
    f = a * ap(t, eight + 1.0)
    txt(c, "Together", 126, y + 44, "b", 31, WHITE, f)
    txt(c, "prem_gross_mth(y)", 126, y + 74, "m", 21, MUTED, f)
    txt(c, won(PRICE[0]), cols[0][0], y + 47, "b", 36, AMBER, f, 0.5)
    arrow(c, 606, y + 35, 1376, y + 35, AMBER, f, 3, io(P(t, eight + 1.0, eight + 1.7)))
    txt(c, won(PRICE[1]), cols[4][0], y + 47, "b", 36, AMBER, f, 0.5)
    txt(c, f"+{PRICE[1] / PRICE[0] - 1:.1%}", 1800, y + 47, "b", 34, AMBER, f, 1)
    # ten years: the claims of one year go into the price of the next
    x0, px, w, Y1, Y2 = 336, 150, 98, 788, 832
    k1, k2 = 182 / max(PRICE), 104 / max(D["rated"])
    X = lambda i: x0 + i * px
    f = a * ap(t, t0 + 0.5)
    txt(c, "Price a month", 96, Y1 - 44, "s", 27, AMBER, f)
    txt(c, "Claims on the", 96, Y2 + 42, "s", 27, LILAC, a * ap(t, fourth))
    txt(c, "rider, a year", 96, Y2 + 78, "s", 27, LILAC, a * ap(t, fourth))
    line(c, x0 - 24, Y1, X(9) + w + 24, Y1, MUTED, f, 2)
    on = [t0 + 0.5, eight + 1.2, fourth - 0.6, sets + 0.5] + [feed + 0.8 + j * 0.32 for j in range(6)]
    # the main contract's part of each price; the 10% off after two years without claims is taken from both parts
    low = [base["main"][i] / (base["main"][i] + base["rider"][i] * D["avg"][i]) * PRICE[i] * k1 for i in range(10)]
    for i in range(10):
        g = a * P(t, on[i], on[i] + 0.1)
        e = io(P(t, on[i], on[i] + 0.7))
        h1, h2 = low[i], PRICE[i] * k1
        rect(c, X(i), Y1 - h1 * e, w, h1 * e, MAIN, g, 3)
        rect(c, X(i), Y1 - h2 * e - 2, w, (h2 - h1) * e, RIDER, g, 3)
        txt(c, f"year {i + 1}" if i else "year 1", X(i) + w / 2, Y1 + 32, "s", 23, SOFT, a * ap(t, on[i]), 0.5)
        if i in (0, 1, 9):
            txt(c, won(PRICE[i]), X(i) + w / 2, Y1 - h2 - 14, "b", 28, AMBER, g * P(e, 0.6, 1), 0.5)
        if 2 <= i < 9:
            s = on[i + 1] - 0.55
            e = io(P(t, s - 0.4, s + 0.1))
            h = D["rated"][i] * k2
            rect(c, X(i), Y2, w, h * e, LILAC, a * P(t, s - 0.4, s - 0.3), 3)
            xm = X(i) + w + (px - w) / 2
            yy = Y1 - low[i + 1] - 20  # the rider's part of the next price
            pts = [(X(i) + w + 3, Y2 + 26), (xm, Y2 + 26), (xm, yy), (X(i + 1) - 6, yy)]
            e = io(P(t, s, s + 0.55))
            poly(c, pts, WHITE, a * P(t, s, s + 0.05), 4, e)
            if e > 0.97:
                arrow(c, xm, yy, X(i + 1) - 5, yy, WHITE, a, 4)
    txt(
        c,
        "On average, for a policy in force. Claims for severe illness are left out.",
        96,
        976,
        "r",
        24,
        MUTED,
        a * ap(t, fourth + 0.4),
    )


# a thousand policies at the start of the fourth year: 729 had no claims on the rider, 253 claimed less than a million won, and 8, 7 and 3
# pay two, three and four times the normal price. 729 is 27 rows of 27, and 253 is 23 rows of 11.
GROUP = [round(1000 * b) for b in D["bands"][3]]
START = lambda i: (224 + i % 50 * 30, 320 + i // 50 * 30)  # where a policy stands at first
ORDER = np.random.default_rng(4).permutation(1000)  # none of the eighteen stands on the label of the 253
EXTRA = sum(k * j for j, k in enumerate(GROUP[1:]))  # in normal prices: 8 x 1 + 7 x 2 + 3 x 3
assert GROUP == [729, 253, 8, 7, 3] and 27 * 27 == 729 and 23 * 11 == 253 and EXTRA == 31


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    many, some, few, pay, keeps, shared, disc2, four = (
        T("Seven hundred"),
        T("Two hundred"),
        T("Only eighteen"),
        T("pay two"),
        T("And the insurer", -0.1),
        T("It's shared", -0.1),
        T("as a discount"),
        T("about four"),
    )
    Y0, P1, X1, X2, X3, PX = 812, 19, 128, 694, 1104, 40
    go = io(P(t, shared, shared + 1.6))  # the extra money on its way
    land = P(t, shared + 1.1, shared + 1.9)
    spot = {}
    for r, i in enumerate(ORDER):
        i = int(i)
        if r < 729:
            spot[i] = (many + 0.1 + r / 729 * 1.1, X1 + r % 27 * P1, Y0 - r // 27 * P1, GREEN)
        elif r < 982:
            u = r - 729
            spot[i] = (some + 0.1 + u / 253 * 0.8, X2 + u % 11 * P1, Y0 - u // 11 * P1, MUTED)
        else:
            spot[i] = (few + (r - 982) * 0.03, X3 + (r - 982) * PX + 17, Y0, RED)
    for i in range(1000):
        x, y = START(i)
        s, x1, y1, col = spot[i]
        e = io(P(t, s, s + 0.9))
        h = P(t, s - 0.1, s + 0.25)
        f = a * ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.01, 0.35)
        cc = mix(TEAL, col, h)
        if col == GREEN and land > 0:
            cc = mix(GREEN, WHITE, 0.7 * math.sin(math.pi * land))
        circ(c, lerp(x, x1, e), lerp(y, y1, e), lerp(9, 7.2, e), cc, f)
    # the eighteen: the price of each, in normal prices
    U, W_ = 88, 32
    k = 0
    for g_, (m, n) in enumerate(zip(GROUP[2:], (2, 3, 4))):
        for _ in range(m):
            x = X3 + k * PX + 1
            for j in range(n):
                s = pay - 0.1 + g_ * 0.45 + j * 0.14
                e = out(P(t, s, s + 0.35))
                y = Y0 - 22 - (j + 1) * U
                if j == 0:
                    rect(c, x, y, W_, U - 5, MUTED, a * e * 0.9, 5)
                else:
                    u = clamp(go * 1.5 - (k * 0.02 + j * 0.05))
                    u = io(u)
                    zz = 1 - 0.75 * u
                    tx, ty = X1 + (k * 7 + j * 11) % 27 * P1, Y0 - (k * 5 + j * 3) % 27 * P1
                    arc = 60 * math.sin(math.pi * u)
                    dashbox(c, x + 1, y + 1, W_ - 2, U - 7, RED, a * P(go, 0, 0.1) * 0.7, 5, 2)
                    rect(
                        c,
                        lerp(x, tx, u),
                        lerp(y, ty, u) + arc,
                        W_ * zz,
                        (U - 5) * lerp(1, 0.1, u),
                        RED,
                        a * e * (1 - P(u, 0.9, 1)),
                        5,
                    )
            k += 1
    for x, n, l1, l2, col, tt, al in (
        (X1 - 8, "729", "no claims on the rider", "the discount", GREEN, many + 0.3, 0),
        (X2 - 8, "253", "less than ₩1 million", "the normal price", SOFT, some + 0.9, 0),
        (X3, "18", "₩1 million or more", "two, three or four times the price", RED, few + 0.3, 0),
    ):
        f = a * ap(t, tt)
        y = {"729": Y0 - 26 * P1, "253": Y0 - 22 * P1, "18": Y0 - 12 - 3 * U}[n] - 30  # above the dots, or the prices
        txt(c, n, x, y, "b", 70, col, f)
        w = tw(n, "b", 70)
        txt(c, l1, x + w + 20, y - 32, "s", 27, WHITE, f)
        txt(c, l2, x + w + 20, y, "r", 27, SOFT, f)
    for m, n, x in ((8, "8 pay double", 0), (7, "7 pay × 3", 8), (3, "3 pay × 4", 15)):
        f = a * ap(t, pay + {8: 0, 7: 0.45, 3: 0.9}[m])
        line(c, X3 + x * PX + 2, Y0 + 24, X3 + (x + m) * PX - 8, Y0 + 24, SOFT, f, 2.5)
        txt(c, n, X3 + (x + m / 2) * PX - 3, Y0 + 56, "s", 25, WHITE, f, 0.5)
    # the extra money is the discount
    f = a * ap(t, keeps)
    txt(c, "The extra:  8 × 1  +  7 × 2  +  3 × 3  =  31 normal prices", 1824, 926, "s", 31, RED, f, 1)
    f = a * ap(t, disc2)
    txt(c, "31 ÷ 729  =", X1 - 8, 930, "b", 40, WHITE, f)
    txt(c, "4.25% off for each", X1 - 8 + tw("31 ÷ 729  = ", "b", 40) + 8, 930, "b", 40, GREEN, a * ap(t, four - 0.3))
    txt(
        c,
        "band_share(4, b) and reld_one(4) in the model. The shares were published in 2024, when the scheme began. The discount was then about 5%.",
        96,
        980,
        "r",
        24,
        MUTED,
        a * ap(t, many + 0.5),
    )


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    rise, foll, start, to, most, but, jump, ends = (
        T("Claims rise", -0.1),
        T("and the premium"),
        T("from twelve", -0.2),
        T("to almost"),
        T("Most years", -0.1),
        T("But at forty-five", -0.1),
        T("the claims jump"),
        T("and the year ends"),
    )
    X0, PX, W_, Y0, k = 196, 108, 84, 872, 574 / 27000
    X = lambda i: X0 + i * PX
    for v in range(0, 25001, 5000):
        line(c, X0 - 12, Y0 - v * k, X(10) - 12, Y0 - v * k, MUTED if v == 0 else LINE, q, 2 if v == 0 else 1.2)
        txt(c, f"{v:,}", X0 - 24, Y0 - v * k + 8, "r", 23, MUTED, q, 1)
    txt(c, "won a month, for a policy in force", 96, 232, "r", 25, MUTED, q)
    hot = P(t, but, but + 0.4)
    for i in range(10):
        m = (D["ann"]["GE_IN"][i] + D["ann"]["GE_OUT"][i]) / 12
        r = sum(D["ann"][k_][i] for k_ in KINDS[2:]) / 12
        co = (D["rules"]["rates"][0] + D["rules"]["rates"][1]) * PRICE[i] + D["rules"]["rates"][2] * (m + r)
        rest = PRICE[i] - m - r - co
        assert abs(rest * sum(D["pif"][12 * i : 12 * i + 12]) - YR["net"][i]) < 1e-6
        s = rise + 0.1 + i * 0.15
        e = io(P(t, s, s + 0.7))
        f = a * (1 if i in (4, 5) else lerp(1, 0.4, hot))
        x = X(i)
        y1, y2 = m * k * e, r * k * e
        rect(c, x, Y0 - y1, W_, y1, MAIN, f, 3)
        rect(c, x, Y0 - y1 - y2 - 2, W_, y2, RIDER, f, 3)
        s = foll + i * 0.1
        e = io(P(t, s, s + 0.7))
        y3 = co * k * e
        rect(c, x, Y0 - y1 - y2 - y3 - 4, W_, y3, MUTED, f, 3)
        e2 = io(P(t, most + i * 0.05, most + 0.6 + i * 0.05))
        if rest > 0:
            rect(c, x, Y0 - PRICE[i] * k, W_, max(3, rest * k - 4) * e2, GREEN, f * P(e2, 0, 0.1), 2)
        s = start + 0.1 + i * (to + 0.5 - start) / 10
        g = f * ap(t, s)
        rect(c, x - 7, Y0 - PRICE[i] * k - 7, W_ + 14, 6, AMBER, g, 3)
        if i in (0, 9) or i == 5:
            tt = start + 0.1 if i == 0 else to + 0.5 if i == 9 else but
            txt(
                c,
                won(PRICE[i]),
                x + W_ / 2,
                Y0 - PRICE[i] * k - 22,
                "b",
                34 if i == 9 else 28,
                AMBER,
                a * ap(t, tt),
                0.5,
            )
        txt(c, str(40 + i), x + W_ / 2, Y0 + 36, "s", 26, mix(SOFT, WHITE, hot if i == 5 else 0), f, 0.5)
    txt(c, "age", X0 - 24, Y0 + 36, "r", 24, MUTED, q, 1)
    # the jump at 45
    c4, c5 = (sum(D["ann"][k_][i] for k_ in KINDS) / 12 for i in (4, 5))
    g = a * ap(t, jump)
    x = X(5) - (PX - W_) / 2
    arrow(c, x, Y0 - c4 * k, x, Y0 - c5 * k, WHITE, g, 5, io(P(t, jump, jump + 0.6)))
    s = f"claims +{c5 / c4 - 1:.0%}"
    txt(c, s, x - 4, Y0 - PRICE[4] * k - 26, "b", 32, WHITE, g, 1)
    # the legend, and ten years together
    x = 1332
    f = a * ap(t, t0 + 0.5)
    card(c, x, 226, 492, 434, LINE, f, 20)
    txt(c, "Ten years, for one policy sold", x + 32, 278, "b", 30, WHITE, f)
    tot = {k_: sum(YR[k_]) for k_ in ("prem", "main", "rider", "cost", "net")}
    for j, (n, v, col, tt) in enumerate(
        (
            ("Premiums", tot["prem"], AMBER, start),
            ("Main contract", -tot["main"], MAIN, rise + 0.3),
            ("Rider", -tot["rider"], RIDER, rise + 0.6),
            ("Insurer’s costs", -tot["cost"], MUTED, foll + 0.3),
            ("Left for the insurer", tot["net"], GREEN, most + 0.3),
        )
    ):
        y = 332 + j * 62 + (14 if j == 4 else 0)
        g = f * lerp(0.35, 1, P(t, tt, tt + 0.4))
        if j == 4:
            line(c, x + 32, y - 46, x + 460, y - 46, LINE, f, 2)
        rect(c, x + 32, y - 21, 24, 24, col, g, 5)
        txt(c, n, x + 68, y, "b" if j == 4 else "s", 27, WHITE, g)
        txt(
            c,
            f"{'−' if v < 0 else ''}{abs(v):,.0f}",
            x + 460,
            y,
            "b",
            30,
            {RIDER: LILAC, MUTED: SOFT}.get(col, col),
            a * ap(t, tt + 0.1),
            1,
        )
    txt(c, f"{tot['net'] / tot['prem']:.1%} of the premiums", x + 460, 634, "r", 25, SOFT, a * ap(t, most + 0.6), 1)
    f = a * ap(t, ends)
    card(c, x, 684, 492, 204, RED, f, 20)
    txt(c, "At 45", x + 32, 734, "b", 32, WHITE, f)
    loss = YR["net"][5] / sum(D["pif"][60:72])
    txt(c, f"{won(loss)} a month", x + 32, 798, "b", 50, RED, f)
    txt(c, "a small loss, in the first year of the", x + 32, 838, "r", 25, SOFT, f)
    txt(c, "next age group, 45 to 49", x + 32, 868, "r", 25, SOFT, f)
    txt(
        c,
        "Projection[1], undiscounted. The totals count the policies that end along the way, four in ten of them within the ten years.",
        96,
        976,
        "r",
        24,
        MUTED,
        a * ap(t, rise),
    )


def s_freeze(c, t, a, t0):
    T = lambda w, d=0: at("freeze", w, d)
    head(c, t, a, t0, "The results", "What if the price falls behind?")
    rests, leave, three, loss, real, first, came, ten = (
        T("All of this"),
        T("Leave medical", -0.1),
        T("first three"),
        T("and the profit turns"),
        T("In real life", -0.1),
        T("the first price"),
        T("only in 2025"),
        T("a hundred and ten"),
    )
    Y0, KY = 742, 7.0
    Y = lambda v: Y0 - (v - 60) * KY  # from 60% to 120%
    lr = lambda r: [(m + d) / p * 100 for m, d, p in zip(r["main"], r["rider"], r["prem"])]
    rates = D["rules"]["rates"]
    even = (1 - rates[0] - rates[1]) / (1 + rates[2]) * 100  # where the model's claims and costs take the whole premium
    f = a * ap(t, t0 + 0.2)
    for x, w, n, l, tt in (
        (96, 940, "In the model", "claims, in % of premiums, by policy year", t0 + 0.2),
        (1076, 748, "In real life", "claims, in % of premiums, 4th generation", real),
    ):
        g = a * ap(t, tt)
        card(c, x, 222, w, 596, LINE, g, 20)
        txt(c, n, x + 32, 272, "b", 34, WHITE, g)
        txt(c, l, x + 32 + tw(n, "b", 34) + 18, 272, "r", 26, SOFT, g)
        for v in (60, 80, 100):
            line(c, x + 92, Y(v), x + w - 28, Y(v), MUTED if v == 60 else LINE, g, 2 if v == 60 else 1.2)
            txt(c, f"{v}%", x + 80, Y(v) + 8, "r", 23, MUTED, g, 1)
    # the model, with a new price every year, and without the first three reviews
    X = lambda i: 232 + i * 83
    for i in range(10):
        txt(c, str(i + 1), X(i), Y0 + 36, "s", 24, SOFT, f, 0.5)
    txt(c, "year", 176, Y0 + 36, "r", 23, MUTED, f, 1)
    line(c, 188, Y(even), 1008, Y(even), WHITE, f, 2.5, [10, 9])
    g = a * ap(t, leave)
    rect(c, X(1) - 40, Y(120), 83 * 3 - 2, Y(60) - Y(120), RED, g * 0.12, 6)
    txt(c, "no review", X(2), Y(120) + 32, "s", 26, RED, a * ap(t, three), 0.5)
    for r, col, tt, d in ((YR, TEAL, rests, 1.3), (SKIP, RED, three, 1.9)):
        pts = [(X(i), Y(v)) for i, v in enumerate(lr(r))]
        p = io(P(t, tt, tt + d))
        g = a * P(t, tt, tt + 0.1)
        poly(c, pts, BG_, g * 0.7, 11, p)
        poly(c, pts, col, g, 5, p)
        for i, (x, y) in enumerate(pts):
            circ(c, x, y, 7, col, g * (p * 9 >= i - 0.01))
    txt(c, "a new price every year", X(9) + 8, Y(63.6), "s", 26, TEAL, a * ap(t, rests + 1.2), 1)
    txt(c, "first three reviews skipped", X(5) + 24, Y(101.4), "s", 26, RED, a * ap(t, three + 1.6))
    txt(c, "break-even", X(7.25), Y(even) + 30, "r", 25, WHITE, f * P(t, rests + 1.2, rests + 1.6), 0.5)
    for k_, (r, n, col, tt, x) in enumerate(
        ((YR, "A new price every year", TEAL, rests + 0.6, 96), (SKIP, "First three reviews skipped", RED, loss, 576))
    ):
        v = sum(r["net"])
        g = a * ap(t, tt)
        card(c, x, 836, 460, 116, col, g, 16)
        txt(c, n, x + 26, 876, "s", 27, WHITE, g)
        txt(c, f"{'+' if v > 0 else ''}{won(v)}", x + 26, 930, "b", 46, GREEN if v > 0 else RED, g)
        txt(c, "in ten years", x + 434, 928, "r", 25, SOFT, g, 1)
    # what happened: the Financial Supervisory Service's figures, on the same scale
    g = a * ap(t, real + 0.2)
    line(c, 1168, Y(85), 1796, Y(85), WHITE, g, 2.5, [10, 9])
    txt(c, "break-even, about 85%", 1796, Y(85) + 32, "r", 25, WHITE, g, 1)
    pts = [(1250 + i * 156, Y(v)) for i, (_, v) in enumerate(RATIO)]
    p = io(P(t, real + 0.5, real + 2.2))
    poly(c, pts, RED, a * P(t, real + 0.5, real + 0.6), 5, p)
    hot = P(t, ten - 0.1, ten + 0.3)
    for i, ((x, y), (yr, v)) in enumerate(zip(pts, RATIO)):
        e = P(t, real + 0.5 + i * 0.55, real + 0.8 + i * 0.55)
        circ(c, x, y, 8 + (4 * hot if v > 110 else 0), RED, a * e)
        txt(
            c,
            f"{v}%",
            x - (34 if i == 0 else 0),
            y - 24,
            "b",
            34,
            mix(SOFT, WHITE, hot) if v > 110 else SOFT,
            a * e,
            0.5,
        )
        txt(
            c, str(yr), x, Y0 + 36, "s", 26, mix(SOFT, AMBER, P(t, came - 0.6, came)) if yr == 2025 else SOFT, g, 0.5
        )  # the year of the review
    f = a * ap(t, first)
    card(c, 1076, 836, 748, 116, AMBER, f, 16)
    txt(c, "First price review: 2025", 1102, 882, "b", 34, WHITE, a * ap(t, came - 0.6))
    txt(c, "A new product may wait up to five years for its first one.", 1102, 926, "r", 26, SOFT, f)
    txt(
        c,
        "The run with skipped reviews isn’t part of krlib. Real claims also grew faster than in the model. Source: Financial Supervisory Service.",
        96,
        984,
        "r",
        23,
        MUTED,
        a * ap(t, leave + 0.3),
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
            ("Medical_KR_S", "the model", "the model"),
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
    txt(c, "krlib/products/indemnity_medical", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "bands"), ("The model", "model", "renew"), ("The results", "thousand", "freeze")],
)
