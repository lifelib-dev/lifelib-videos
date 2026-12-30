"""Guaranteed Universal Life explainer: the product, and the ULSG_US_S model of uslib."""

import math

import skia

from videokit import *

film = Film(__file__)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal account, red charges, lime interest, blue death benefit, purple amount at risk,
# pink the shadow account (the lapse guarantee), hatched red a deduction that the insurer gives up.
D = film.data
G = D["2"]  # model point 2: male 60, $500,000, level premium, guarantee to age 121; one value per policy month
F0 = 5e5


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def ghost(c, x, y, w, h, lev, t, a):
    """the shadow account: a dashed container, so it reads as a record and not as money"""
    c.drawPath(cup(x, y, w, h), pt(INK, a * 0.6))
    liquid(c, x, y, w, h, lev, t, a * 0.8, PINK)
    c.drawPath(cup(x, y, w, h), pt(PINK, a * 0.95, 5, False, [16, 13]))


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    q = ap(t, 0.3, 0.8)
    x, y, w, h = 1270, 250, 430, 600
    dr = T("even if")
    e = P(t, dr, dr + 1.8)
    lev = 190 * io(P(t, 0.8, 3.4)) * (1 - io(e))
    c.drawPath(cup(x, y, w, h), pt(INK, a * q * 0.6))
    hatch(c, x, y, w, h - lev, PURPLE, a * q * P(t, 1.0, 2.0))
    liquid(c, x, y, w, h, lev, t, a * q)
    c.drawPath(cup(x, y, w, h), pt(SOFT, a * q * 0.85, 5, True))
    line(c, x - 60, y, x + w + 60, y, BLUE, a * ap(t, 0.9), 6, [18, 14] if t < T("a death") else None)
    txt(c, "Death benefit", x + w / 2, y - 28, "s", 34, BLUE, a * ap(t, T("a death")), 0.5)
    for i in range(6):
        v = (t * 0.8 + i / 6) % 1
        circ(
            c,
            x + w / 2 + 12 * math.sin(i * 2.1),
            lerp(275, y + h - lev, v * v),
            9,
            AMBER,
            a * q * min(1, 6 * v) * (1 - P(t, dr - 0.6, dr)) * P(t, 0.6, 0.9),
        )
    g = a * ap(t, dr + 1.3, 0.8)
    c.drawPath(cup(x - 26, y - 0, w + 52, h + 26, 44), pt(PINK, g, 6, False, [18, 14]))
    for i, s in enumerate(("Guaranteed", "Universal", "Life")):
        v = ap(t, 0.4 + i * 0.1, 0.8)
        txt(c, s, 96, 350 + i * 156 + 30 * (1 - v), "b", 160, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 760 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uslib · ULSG_US_S", 104, 836 + 20 * (1 - v), "m", 32, MUTED, a * v)


PEAK = max(G["av"])
DRY = next(i for i, v in enumerate(G["av"]) if v <= 0)
FAIL = next(i for i, v in enumerate(G["act"]) if not v)
LAPSE = G["status"].index("LAPSED")
AGE = lambda i: 60 + int(i) // 12


def curve(key, n, X, Y, s=0):
    return [(X(i), Y(G[key][i])) for i in range(s, int(n) + 1)]


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Universal life, kept thin")
    q = a * ap(t, t0 + 0.2)
    i = month_at(
        t, [(T("Premiums go"), 0), (T("But the account"), 60), (T("With age", -0.1), 150), (T("runs dry", 0.5), DRY)]
    )
    k = int(i)
    av = G["av"][k]
    x, y, w, h = 262, 330, 360, 560
    lev = av / F0 * h * P(t, T("Premiums go"), T("Premiums go", 0.8))
    s = y + h - lev
    th = ap(t, T("But the account"))
    c.drawPath(cup(x, y, w, h), pt(INK, q * 0.6))
    c.save()
    c.clipPath(cup(x, y, w, h), True)
    hatch(c, x, y, w, s - y, PURPLE, q * 0.7)
    c.restore()
    liquid(c, x, y, w, h, lev, t, q)
    c.drawPath(cup(x, y, w, h), pt(SOFT, q * 0.85, 5, True))
    line(c, x - 60, y, x + w + 60, y, BLUE, q, 5, [18, 14])
    txt(c, "Death benefit $500,000", x - 60, y - 24, "s", 30, BLUE, q)
    f = a * ap(t, T("Premiums go"))
    pipe(c, [(96, 400), (x + 34, 400), (x + 34, s - 6)], t, AMBER, f, 6, 0.45)
    txt(c, "Premium", 96, 444, "s", 28, AMBER, f)
    f = a * ap(t, T("and charges"))
    pipe(c, [(x + w + 3, y + h - 24), (x + w + 120, y + h - 24)], t, RED, f, 3, 0.7)
    txt(c, "Charges", x + w + 18, y + h - 48, "s", 28, RED, f)
    rect(c, x + 96, s - 62, 168, 48, INK, q * 0.9, 10)
    txt(c, "Account", x + w / 2, s - 27, "s", 32, TEAL, q, 0.5)
    txt(c, "Amount at risk", x + w / 2, 590, "s", 34, PURPLE, a * th, 0.5)
    X = lambda m: 940 + m / 312 * 884
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(AGE(k)), 1824, 146, "b", 72, WHITE, q, 1)

    def ch(y0, y1, M, tit, col, ticks, key, f):
        Y = lambda v: y1 - v / M * (y1 - y0)
        txt(c, tit, 940, y0 - 28, "s", 30, col, f)
        for v, l in ticks:
            line(c, 940, Y(v), 1824, Y(v), LINE if v else MUTED, f, 1.5 if v else 2)
            txt(c, l, 926, Y(v) + 8, "r", 23, MUTED, f, 1)
        for g in (60, 65, 70, 75, 80, 85):
            txt(c, str(g), X((g - 60) * 12), y1 + 34, "r", 23, MUTED, f, 0.5)
        if k > 0:
            L = curve(key, k, X, Y)
            area(c, L, [(p[0], y1) for p in L], col, f * 0.16)
            poly(c, L, col, f, 5)
            circ(c, *L[-1], 9, col, f)
        return Y

    ch(
        290,
        500,
        2000,
        "Cost of insurance a month",
        RED,
        ((0, "$0"), (1000, "$1,000"), (2000, "$2,000")),
        "coi",
        a * ap(t, T("But the account")),
    )
    Y = ch(
        620,
        890,
        50000,
        "Account",
        TEAL,
        ((0, "$0"), (25000, "$25k"), (50000, "$50k")),
        "av",
        a * ap(t, T("Premiums go")),
    )
    e = a * P(k, 144, 150)
    m = G["av"].index(PEAK)
    line(c, X(m), Y(PEAK), X(m), Y(PEAK) - 22, TEAL, e, 2)
    txt(c, f"never above {usd(PEAK)}", X(m), Y(PEAK) - 34, "s", 26, TEAL, e, 0.5)
    e = a * ap(t, T("runs dry", 0.3))
    circ(c, X(DRY), Y(0), 16, RED, e, 5)
    txt(c, "dry at 80", X(DRY) + 22, Y(0) - 18, "s", 28, RED, e)
    e = a * ap(t, T("In ordinary"))
    rect(c, 940, 938, 884, 52, INK, e, 12)
    rect(c, 940, 938, 884, 52, RED, e, 12, 2.5)
    txt(c, "Ordinary universal life: coverage ends, unless the owner pays more", 1382, 973, "s", 25, WHITE, e, 0.5)


def s_shadow(c, t, a, t0):
    T = lambda w, d=0: at("shadow", w, d)
    head(c, t, a, t0, "The guarantee", "The shadow account")
    q = a * ap(t, t0 + 0.2)
    g = a * ap(t, T("Beside"), 0.7)
    i = month_at(t, [(T("as long as", -0.6), DRY), (EN["shadow"] + 0.3, 470)])
    k = int(i)
    x, y, w, h = 150, 330, 330, 560
    x2 = 640
    K = h / F0
    lv = G["sg"][k] * K * io(P(t, T("a second"), T("a second", 1.6)))
    tank(c, x, y, w, h, G["av"][k] * K, t, q)
    txt(c, "Real account", x + w / 2, y - 26, "s", 34, TEAL, q, 0.5)
    txt(c, usd(G["av"][k]), x + w / 2, 942, "b", 40, TEAL, q, 0.5)
    if G["av"][k] <= 0:
        txt(c, "empty", x + w / 2, y + h - 30, "r", 30, MUTED, q, 0.5)
    ghost(c, x2, y, w, h, lv, t, g)
    txt(c, "Shadow account", x2 + w / 2, y - 26, "s", 34, PINK, g, 0.5)
    txt(c, usd(G["sg"][k]), x2 + w / 2, 942, "b", 40, PINK, g, 0.5)
    txt(c, "Age", 1700, 142, "r", 34, MUTED, q, 1)
    txt(c, str(AGE(k)), 1824, 146, "b", 72, WHITE, q, 1)
    for j, (s, l, p) in enumerate(
        (
            ("Only a measure", "a parallel record of the same policy", "It is only"),
            ("Never pays out", "no cash value, no withdrawals from it", "It never"),
        )
    ):
        f = a * ap(t, T(p))
        yy = 300 + j * 130
        card(c, 1090, yy, 734, 110, LINE, f, 16)
        circ(c, 1136, yy + 55, 9, PINK, f)
        txt(c, s, 1168, yy + 48, "s", 34, WHITE, f)
        txt(c, l, 1168, yy + 84, "r", 25, SOFT, f)
    f = a * ap(t, T("It has one"))
    card(c, 1090, 580, 734, 310, PINK, f, 20)
    txt(c, "The test, every month", 1126, 634, "s", 28, MUTED, f)
    f2 = a * ap(t, T("as long as"))
    txt(c, "Shadow account", 1126, 706, "b", 40, PINK, f2)
    z = 1126 + tw("Shadow account ", "b", 40)
    txt(c, "− loan  > 0", z, 706, "b", 40, WHITE, f2)
    f3 = a * ap(t, T("the policy cannot"))
    rect(c, 1126, 752, 662, 96, GREEN, f3 * 0.16, 14)
    rect(c, 1126, 752, 662, 96, GREEN, f3, 14, 2.5)
    check(c, 1174, 800, 20, GREEN, f3, P(t, T("the policy cannot", 0.1), T("the policy cannot", 0.5)), 7)
    txt(c, "The policy cannot lapse", 1218, 814, "b", 40, WHITE, f3)


def s_terms(c, t, a, t0):
    T = lambda w, d=0: at("terms", w, d)
    head(c, t, a, t0, "The guarantee", "Same steps, different terms")
    q = a * ap(t, t0 + 0.2)
    X1, X2 = 720, 1290
    BWD = 500
    rect(c, X1 - 28, 226, 542, 728, TEAL, q * 0.07, 20)
    rect(c, X2 - 28, 226, 562, 728, PINK, q * 0.08, 20)
    txt(c, "Real account", X1, 284, "b", 40, TEAL, q)
    txt(c, "Shadow account", X2, 284, "b", 40, PINK, q)
    rows = (
        ("Premium load", "taken from every premium", "25%", "8%", 0.25 / 0.3, 0.08 / 0.3, "The shadow account"),
        ("Cost of insurance", "share of the guaranteed maximum rate", "65%", "55%", 0.65, 0.55, "Its charges"),
        ("Expense charge", "a month, for $500,000 of face", "$105.50", "$25.00", 105.5 / 130, 25 / 130, "Its charges"),
        ("Interest rate", "a year", "3.5%", "5.5%", 3.5 / 6.5, 5.5 / 6.5, "and its interest"),
    )
    for i, (n, l, v1, v2, b1, b2, p) in enumerate(rows):
        d = 0.35 if i == 2 else 0
        f = a * ap(t, t0 + 0.5 + i * 0.12) * lerp(0.35, 1, P(t, T(p, d), T(p, d + 0.4)))
        e = out(P(t, T(p, d), T(p, d + 0.8)))
        yy = 330 + i * 122
        if i:
            line(c, 96, yy - 14, 1824, yy - 14, LINE, q, 1.5)
        txt(c, n, 96, yy + 40, "s", 36, WHITE, f)
        txt(c, l, 96, yy + 78, "r", 25, MUTED, f)
        col = LIME if i == 3 else AMBER if i == 0 else RED
        for x, v, b in ((X1, v1, b1), (X2, v2, b2)):
            txt(c, v, x, yy + 44, "b", 44, WHITE, f)
            rect(c, x, yy + 62, 480, 20, INK, f, 10)
            rect(c, x, yy + 62, 480 * b * e, 20, col, f, 10)
    f = a * ap(t, T("So it outlasts"))
    yy = 330 + 4 * 122
    line(c, 96, yy - 14, 1824, yy - 14, LINE, q, 1.5)
    txt(c, "Lasts until", 96, yy + 48, "s", 36, WHITE, f)
    txt(c, "the example policy", 96, yy + 86, "r", 25, MUTED, f)
    txt(c, "age 80", X1, yy + 72, "b", 64, TEAL, f)
    txt(c, "age 101", X2, yy + 72, "b", 64, PINK, f)


def s_forgone(c, t, a, t0):
    T = lambda w, d=0: at("forgone", w, d)
    head(c, t, a, t0, "The guarantee", "When the account is empty")
    q = a * ap(t, t0 + 0.2)
    M0, N = 300, 24
    s = month_at(
        t,
        [
            (T("Each monthly", -0.2), 0),
            (T("whatever is", 0.3), 2.6),
            (T("the rest", 0.3), 6),
            (T("When the next", 0.1), 12),
            (T("premium arrives", 0.5), 13.2),
            (EN["forgone"] - 0.3, 24),
        ],
    )
    X = lambda j: 210 + j * 46
    w = 34
    Y1 = lambda v: 520 - v / 8000 * 230
    Y2 = lambda v: 890 - v / 3300 * 250
    txt(c, "In the account when the deduction falls due", 210, 262, "s", 30, TEAL, q)
    txt(c, "Monthly deduction", 210, 612, "s", 30, RED, q)
    for v in (0, 4000, 8000):
        line(c, 204, Y1(v), X(N), Y1(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, usd(v), 190, Y1(v) + 8, "r", 23, MUTED, q, 1)
    for v in (0, 1500, 3000):
        line(c, 204, Y2(v), X(N), Y2(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, usd(v), 190, Y2(v) + 8, "r", 23, MUTED, q, 1)
    lost = 0.0
    for j in range(N):
        e = out(clamp(s - j))
        m = M0 + j
        have = G["av"][m - 1] + G["np"][m]
        x = X(j) + 6
        rect(c, x, Y1(have * e), w, 520 - Y1(have * e), TEAL, q, 4)
        dv = G["md"][m]
        tk = G["taken"][m]
        lost += G["forg"][m] * e
        rect(c, x, Y2(dv), w, 890 - Y2(dv), DIM, q * 0.22, 4)
        rect(c, x, Y2(tk * e), w, 890 - Y2(tk * e), RED, q, 2)
        if G["forg"][m] > 0:
            hatch(c, x, Y2(tk + (dv - tk) * e), w, (Y2(tk) - Y2(dv)) * e, RED, q)
            rect(c, x, Y2(tk + (dv - tk) * e), w, (Y2(tk) - Y2(dv)) * e, RED, q * 0.8 * e, 2, 2)
        if G["np"][m] > 0:
            f = q * e
            arrow(c, x + w + 78, Y1(7938) + 26, x + w + 12, Y1(7938) + 26, AMBER, f, 4)
            txt(c, "Premium in", x + w + 90, Y1(7938) + 34, "s", 26, AMBER, f)
            txt(c, "$7,938 after the load", x + w + 90, Y1(7938) + 66, "r", 23, SOFT, f)
    for j in range(0, N, 12):
        txt(c, f"age {85 + j // 12}", X(j) + 6, 926, "r", 24, MUTED, q)
    for j in (3, 15):
        f = q * clamp(s - j)
        txt(c, "empty", X(j) + 8, 508, "r", 25, MUTED, f)
    x = 1390
    f = a * ap(t, T("Each monthly"))
    rect(c, x, 292, 26, 26, RED, f, 5)
    txt(c, "Taken from the account", x + 42, 315, "r", 28, WHITE, f)
    f = a * ap(t, T("and the insurer"))
    hatch(c, x, 342, 26, 26, RED, f)
    rect(c, x, 342, 26, 26, RED, f, 4, 2)
    txt(c, "Given up by the insurer", x + 42, 365, "r", 28, WHITE, f)
    card(c, x, 420, 434, 210, RED, f, 18)
    txt(c, "Given up so far", x + 30, 476, "s", 28, SOFT, f)
    txt(c, usd(lost), x + 30, 560, "b", 68, WHITE, f)
    txt(c, "since age 85", x + 30, 602, "r", 24, MUTED, f)
    f = a * ap(t, T("It is not"))
    card(c, x, 660, 434, 210, GREEN, f, 18)
    txt(c, "Owed by the owner", x + 30, 716, "s", 28, SOFT, f)
    txt(c, "$0", x + 30, 800, "b", 68, WHITE, f)
    txt(c, "not a loan, never recovered", x + 30, 842, "r", 24, MUTED, f)


def s_exits(c, t, a, t0):
    T = lambda w, d=0: at("exits", w, d)
    head(c, t, a, t0, "Leaving", "Two ways out")
    q = a * ap(t, T("A surrender", -0.1))
    p = io(P(t, T("less a charge"), T("fifteen years", 0.4)))
    X = lambda m: 200 + m / 240 * 600
    Y = lambda v: 860 - v / 10000 * 440
    txt(c, "Surrender", 200, 290, "b", 42, WHITE, q)
    txt(c, "The account, less a surrender charge", 200, 332, "r", 27, SOFT, q)
    for v in (0, 5000, 10000):
        line(c, 200, Y(v), 800, Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, usd(v), 186, Y(v) + 8, "r", 23, MUTED, q, 1)
    for g in range(0, 21, 5):
        txt(c, str(g), X(g * 12), 896, "r", 23, MUTED, q, 0.5)
    txt(c, "policy year", 800, 932, "r", 23, MUTED, q, 1)
    L = [(X(m), Y(G["sc"][m])) for m in range(0, 240)]
    n = max(1, int(p * 239))
    area(c, L[: n + 1], [(x, 860) for x, _ in L[: n + 1]], RED, q * 0.3)
    poly(c, L[: n + 1], RED, q, 5)
    circ(c, *L[n], 10, WHITE, q)
    txt(c, usd(G["sc"][n]), L[n][0] + 18, L[n][1] - 20, "b", 32, WHITE, q)
    txt(c, "Surrender charge", X(76), Y(6100), "s", 28, RED, q * P(p, 0.4, 0.6))
    q = a * ap(t, T("And at two", -0.1))
    x0 = 1010
    Y = lambda v: 860 - v / 300000 * 440
    txt(c, "Return of premium", x0, 290, "b", 42, WHITE, q)
    txt(c, "A refund, in place of the account", x0, 332, "r", 27, SOFT, q)
    for v in (0, 1e5, 2e5, 3e5):
        line(c, x0, Y(v), 1824, Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, f"${v / 1000:.0f}k" if v else "$0", x0 - 14, Y(v) + 8, "r", 23, MUTED, q, 1)
    for j, (m, p1, p2, l) in enumerate(
        (
            ("240", "after twenty", "half,", "Half of the premiums"),
            ("300", "twenty-five", "then all", "All, up to the cap"),
        )
    ):
        paid, ref, csv, _ = G["refund"][m]
        x = x0 + 40 + j * 400
        f = a * ap(t, T(p1))
        e = out(P(t, T(p1), T(p1, 0.7)))
        r = out(P(t, T(p2), T(p2, 0.7)))
        for dx, v, e_, col, o in ((0, paid, e, AMBER, 1), (122, ref, r, AMBER, 0), (244, csv, e, TEAL, 0)):
            hh = v / 300000 * 440 * e_
            xx = x + dx
            if o:
                rect(c, xx, 860 - hh, 110, hh, col, f * 0.18, 6)
                rect(c, xx, 860 - hh, 110, hh, col, f, 6, 3)
            else:
                rect(c, xx, 860 - hh, 110, hh, col, f, 6)
        txt(c, "paid in", x + 55, Y(paid * e) - 14, "r", 24, SOFT, f, 0.5)
        g = a * P(r, 0.3, 0.9)
        txt(c, usd(ref), x + 177, Y(ref * r) + 38, "b", 23, INK, g, 0.5)
        txt(c, "refund", x + 177, Y(ref * r) + 66, "r", 22, INK, g, 0.5)
        txt(c, usd(csv), x + 299, Y(csv) - 42, "b", 26, TEAL, f, 0.5)
        txt(c, "account", x + 299, Y(csv) - 14, "r", 23, TEAL, f, 0.5)
        txt(c, f"After {20 + 5 * j} years", x + 177, 900, "s", 28, WHITE, f, 0.5)
        txt(c, l, x + 177, 936, "r", 25, SOFT, g, 0.5)
    f = a * ap(t, T("up to forty"))
    line(c, x0, Y(2e5), 1824, Y(2e5), BLUE, f, 4, [16, 12])
    txt(c, "Cap: 40% of the face amount", x0 + 6, 394, "s", 27, BLUE, f)
    arrow(c, x0 + 20, 406, x0 + 20, Y(2e5) - 10, BLUE, f, 3)


CSVS = [
    "model_point_table",
    "coi_rates",
    "corridor_factors",
    "mort_table",
    "class_factor_table",
    "lapse_table",
    "surr_charge_table",
    "rop_table",
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "ULSG_US_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 540, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.09, da + 0.55 + i * 0.09))
        y = 262 + i * 80
        card(c, 96, y, 380, 62, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 40, "m", 23, SOFT, f)
        pipe(
            c,
            [(478, y + 31), (560, y + 31), (640, 578)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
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
    for i, (l1, l2) in enumerate(
        (
            ("Level premium", "25 years in force"),
            ("Level premium", "new policy, guarantee to 121"),
            ("Single premium", "new policy, guarantee to 121"),
            ("Low level premium", "new policy, guarantee to 90"),
        )
    ):
        s = ap(t, pj + 0.6 + i * 0.25)
        f = a * s
        y = 240 + i * 176
        pipe(c, [(1330, 578), (1390, 578), (1390, y + 80), (1450, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1450, y, 374, 160, TEAL, f, 16)
        txt(c, f"Projection[{i + 1}]", 1476, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1476, y + 76, "s", 24, TEAL, f)
        txt(c, l2, 1476, y + 105, "r", 22, SOFT, f)
        N = 24
        k = P(t, mo, mo + 2.0) * N
        for j in range(N):
            rect(c, 1476 + j * 13.6, y + 122, 9.5, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)


STEP = [
    ("Net premium", "prem_to_av_pp · prem_to_sg_pp", "np", "nps", AMBER, "The premium goes"),
    ("Expense charges", "maint_fee_pp · sg_maint_fee_pp", 105.5, 25.0, RED, "Expense charges"),
    ("Amount at risk", "net_amt_at_risk · sg_net_amt_at_risk", "naar", "snaar", PURPLE, "Next comes"),
    ("Cost of insurance", "coi_pp · sg_coi_pp", "coi", "scoi", RED, "and the cost"),
    ("Shortfall given up", "mth_deduction_forgone_pp", "forg", None, RED, "Then a check"),
    ("Interest", "inv_income_pp · sg_inv_income_pp", "int", "sint", LIME, "Interest is"),
    ("Closing balance", "av_pp · sg_pp", "av", "sg", WHITE, "And the month"),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, two accounts")
    f = a * ap(t, T("Take the"))
    txt(c, "Projection[2], t = 0", 1824, 96, "m", 27, MUTED, f, 1)
    txt(c, "Age 60, $10,584.00 premium", 1824, 138, "r", 27, SOFT, f, 1)
    on = [T(s[5], -0.1) for s in STEP]
    cur = lambda i: P(t, on[i], on[i] + 0.3)
    val = lambda k: G[k][0] if isinstance(k, str) else k
    q = a * ap(t, t0 + 0.2)
    txt(c, "Real", 950, 246, "b", 32, TEAL, q, 1)
    txt(c, "Shadow", 1180, 246, "b", 32, PINK, q, 1)
    for i, (n, l, k1, k2, col, _) in enumerate(STEP):
        h = cur(i)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 264 + i * 100
        card(c, 96, y, 1110, 88, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 44, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 53, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 39, "s", 31, WHITE, f)
        txt(c, l, 186, y + 71, "m", 22, SOFT, f)
        txt(c, f"{val(k1):,.2f}", 950, y + 57, "b", 36, TEAL if i == 6 else col, f * h, 1)
        txt(c, f"{val(k2):,.2f}" if k2 is not None else "–", 1180, y + 57, "b", 36, PINK if i == 6 else col, f * h, 1)
    yb, hh = 330, 420
    K = hh / 10500
    for x, kn, md, end, col, fn in ((1290, "np", "md", "av", TEAL, tank), (1580, "nps", "smd", "sg", PINK, ghost)):
        fe = 105.5 if fn is tank else 25.0
        ci = G["coi" if fn is tank else "scoi"][0]
        v = (
            G[kn][0] * io(P(t, on[0], on[0] + 1.5))
            - fe * io(P(t, on[1], on[1] + 0.8))
            - ci * io(P(t, on[3], on[3] + 0.8))
            + G["int" if fn is tank else "sint"][0] * io(P(t, on[5], on[5] + 0.8))
        )
        fn(c, x, yb, 244, hh, v * K, t, q)
        txt(c, "Real" if fn is tank else "Shadow", x + 122, yb - 24, "s", 30, col, q, 0.5)
        txt(c, usd(v, 2), x + 122, yb + hh + 48, "b", 34, WHITE, q * P(t, on[0], on[0] + 0.4), 0.5)
        f = q * cur(0) * (1 - P(t, on[0] + 1.4, on[0] + 1.8))
        s = yb + hh - v * K
        pipe(c, [(x + 122, yb + 10), (x + 122, s)], t, AMBER, f, 4, 0.8, 8)
        f = q * max(cur(1) * (1 - P(t, on[1] + 1.1, on[1] + 1.5)), cur(3) * (1 - P(t, on[3] + 1.1, on[3] + 1.5)))
        for j in range(3):
            u = (t * 1.1 + j / 3) % 1
            circ(c, x + 62 + 60 * j, yb + hh - 34 + u * 60, 7, RED, f * math.sin(math.pi * u))
        f = q * cur(5) * (1 - P(t, on[5] + 1.2, on[5] + 1.6))
        for j in range(4):
            u = (t * 0.7 + j / 4) % 1
            circ(c, x + 50 + j * 48, yb + hh - 20 - u * max(0, v * K - 40), 7, LIME, f * math.sin(math.pi * u))
    f = a * ap(t, on[4]) * (1 - P(t, on[6] - 0.3, on[6]))
    rect(c, 1290, 844, 534, 104, INK, f * 0.9, 14)
    rect(c, 1290, 844, 534, 104, GREEN, f, 14, 2.5)
    check(c, 1330, 896, 15, GREEN, f, 1, 6)
    txt(c, "The real account can pay", 1364, 888, "s", 30, WHITE, f)
    txt(c, "no shortfall this month", 1364, 924, "r", 25, SOFT, f)
    f = a * ap(t, T("is the shadow", -0.1))
    rect(c, 1290, 844, 534, 104, PINK, f * 0.14, 14)
    rect(c, 1290, 844, 534, 104, PINK, f, 14, 2.5)
    check(c, 1330, 896, 15, GREEN, f, P(t, T("above zero"), T("above zero", 0.4)), 6)
    txt(c, "Shadow account above zero", 1364, 888, "s", 30, WHITE, f)
    txt(c, "is_guar_active(0) = True", 1364, 924, "m", 24, PINK, f)


def s_long(c, t, a, t0):
    T = lambda w, d=0: at("long", w, d)
    head(c, t, a, t0, "The results", "One policy, for life")
    q = a * ap(t, t0 + 0.2)
    i = month_at(
        t,
        [
            (T("This policy"), 0),
            (T("seventy-two", 0.2), 144),
            (T("and first"), 200),
            (T("eighty.", 0.2), DRY),
            (T("At a hundred", -0.2), 470),
            (T("the guarantee fails", 0.3), FAIL),
            (T("the policy lapses", 0.2), LAPSE),
            (EN["long"] + 0.4, 731),
        ],
    )
    k = min(int(i), LAPSE - 1)
    X = lambda m: 200 + m / 732 * 1624
    Y = lambda v: 770 - max(0, v) / 3e5 * 460
    for v in (0, 1e5, 2e5, 3e5):
        line(c, 200, Y(v), 1824, Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, f"${v / 1000:.0f}k" if v else "$0", 186, Y(v) + 8, "r", 23, MUTED, q, 1)
    for g in list(range(60, 121, 10)) + [121]:
        if g != 120:
            txt(c, str(g), X((g - 60) * 12), 900, "r", 24, MUTED, q, 0.5)
    txt(c, "attained age", 1824, 936, "r", 23, MUTED, q, 1)
    e = a * ap(t, T("seven hundred"))
    txt(c, f"{int(i) + 1 if t > T('This policy') else 732}", 1590, 150, "b", 84, WHITE, e, 1)
    txt(c, "of 732 months" if t > T("This policy") else "months", 1824, 148, "r", 30, MUTED, e, 1)
    e = a * ap(t, T("This policy"))
    txt(c, "Male 60, $500,000, $10,584 a year", 96, 226, "r", 28, SOFT, e)
    if k > 0:
        L = curve("sg", k, X, Y)
        area(c, L, [(p[0], Y(0)) for p in L], PINK, e * 0.1)
        poly(c, L, PINK, e, 6)
        L2 = curve("av", k, X, Y)
        area(c, L2, [(p[0], Y(0)) for p in L2], TEAL, e * 0.35)
        poly(c, L2, TEAL, e, 5)
        circ(c, *L[-1], 10, PINK, e)
        circ(c, *L2[-1], 9, TEAL, e)
    f = e * P(k, 40, 70)
    txt(c, "Shadow account", X(150) - 40, Y(1.75e5), "s", 32, PINK, f, 1)
    f = a * ap(t, T("seventy-two"))
    circ(c, X(149), Y(PEAK), 14, WHITE, f, 4)
    txt(c, f"Real account peaks at 72: {usd(PEAK)}", X(149) + 24, Y(PEAK) - 20, "s", 28, TEAL, f)
    f = a * ap(t, T("eighty."))
    circ(c, X(DRY), Y(0), 14, RED, f, 5)
    txt(c, "first dry at 80", X(DRY) + 22, Y(0) - 24, "s", 27, RED, f)
    f = a * ap(t, T("the guarantee fails"))
    circ(c, X(FAIL), Y(0), 16, RED, f, 5)
    txt(c, "Guarantee fails at 101", X(FAIL) + 28, Y(0) - 60, "s", 30, WHITE, f)
    txt(c, "two months of grace, then lapse", X(FAIL) + 28, Y(0) - 24, "r", 25, SOFT, f)
    # who carries the policy, month by month
    rect(c, 200, 810, 1624, 44, INK, q, 6)
    m = 0
    st = G["status"]
    n = int(i) if t > T("This policy") else 0
    while m < n:
        j = m
        while j < n and st[j] == st[m]:
            j += 1
        rect(
            c,
            X(m),
            810,
            X(j) - X(m),
            44,
            {"IN FORCE": TEAL, "IN FORCE - GUARANTEE": PINK, "GRACE": RED, "LAPSED": DIM}[st[m]],
            e * (0.45 if st[m] == "LAPSED" else 0.95),
        )
        m = j
    txt(c, "Lapsed", X(560) + 90, 841, "s", 26, WHITE, a * P(i, 590, 650))
    for x, l, col, tt in (
        (200, "The account pays", TEAL, T("This policy")),
        (490, "The guarantee carries", PINK, T("The shadow")),
    ):
        f = a * ap(t, tt)
        rect(c, x, 948, 22, 22, col, f, 5)
        txt(c, l, x + 34, 968, "r", 26, WHITE, f)


SOL = [(6000, "6000"), (8000, "8000"), (10000, "10000"), (10584, "10584"), (D["pstar"], str(D["pstar"]))]


def s_solve(c, t, a, t0):
    T = lambda w, d=0: at("solve", w, d)
    head(c, t, a, t0, "The results", "The premium that lasts for life")
    q = a * ap(t, t0 + 0.2)
    X = lambda m: 200 + m / 732 * 1060
    Y = lambda v: 870 - v / 4.5e5 * 560
    txt(c, "Shadow account, by level premium", 200, 262, "s", 30, PINK, q)
    for v in range(0, 5):
        v *= 1e5
        line(c, 200, Y(v), 1260, Y(v), LINE if v else MUTED, q, 1.5 if v else 2)
        txt(c, f"${v / 1000:.0f}k" if v else "$0", 186, Y(v) + 8, "r", 23, MUTED, q, 1)
    for g in (60, 70, 80, 90, 100, 110, 121):
        txt(c, str(g), X((g - 60) * 12), 906, "r", 24, MUTED, q, 0.5)
    txt(c, "attained age", 1260, 942, "r", 23, MUTED, q, 1)
    st = [T("Too little"), T("Too little", 0.8), T("Too little", 1.6), T("Pay just"), T("the answer")]
    x0 = 1340
    txt(c, "Premium a year", x0 + 24, 306, "s", 26, MUTED, a * ap(t, st[0]))
    txt(c, "Lasts to age", 1800, 306, "s", 26, MUTED, a * ap(t, st[0]), 1)
    for j, (pr, key) in enumerate(SOL):
        s = D["solve"][key]
        n = next((i for i, v in enumerate(s) if v <= 0), len(s))
        win = j == 4
        col = GREEN if win else PINK if j == 3 else MUTED
        f = a * ap(t, st[j], 0.3)
        d = 1.4 if j < 3 else 2.0
        dim = 0.75 if j < 3 else 1
        L = [(X(i), Y(max(0, s[i]))) for i in range(0, n, 6)] + [(X(n), Y(max(0, s[min(n, len(s) - 1)])))]
        e = io(P(t, st[j], st[j] + d))
        tip = poly(c, L, col, f * dim, 7 if win else 5, e)
        if tip and e > 0.02:
            circ(c, *tip, 9, col, f)
        y = 330 + j * 84 + (14 if win else 0)
        card(c, x0, y, 484, 72 if not win else 92, col, f, 12, mix(PANEL, col, 0.22 if win else 0.06))
        b = y + (47 if not win else 60)
        txt(c, usd(pr), x0 + 24, b, "b", 34 if not win else 46, WHITE, f)
        g = f * P(e, 0.8, 1)
        txt(c, "121" if win else str(AGE(n)), 1800, b, "b", 34 if not win else 46, col if j > 2 else WHITE, g, 1)
    f = a * ap(t, T("The model solves", -0.1))
    card(c, x0, 800, 484, 150, TEAL, f, 14, INK)
    txt(c, "no_lapse_premium()", x0 + 24, 848, "M", 28, WHITE, f)
    txt(c, "the smallest level premium that keeps", x0 + 24, 890, "r", 24, SOFT, f)
    txt(c, "the shadow account above zero to 121", x0 + 24, 922, "r", 24, SOFT, f)


NY = 42
YR = {
    k: [sum(G[k][i * 12 : i * 12 + 12]) for i in range(NY)]
    for k in ("prem", "death", "surr", "rop", "exp", "tax", "net", "gp")
}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    X0, BW = 200, 38
    X = lambda i: X0 + i * BW
    q = a * ap(t, t0 + 0.2)
    e = io(P(t, T("the chance"), T("in force", 0.8)))
    I = lambda v: 372 - v * 130
    line(c, X0, 372, X(NY), 372, MUTED, q, 2)
    txt(c, "100%", X0 - 14, 250, "r", 22, MUTED, q, 1)
    txt(c, "0%", X0 - 14, 380, "r", 22, MUTED, q, 1)
    L = [(X(i), I(G["pif"][i * 12])) for i in range(NY + 1)]
    n = max(1, int(e * NY)) + 1
    if e > 0:
        area(c, L[:n], [(x, 372) for x, _ in L[:n]], WHITE, q * 0.14)
        poly(c, L, WHITE, q, 5, e)
    txt(c, "Chance the policy is still in force", X(1), 346, "s", 28, WHITE, a * ap(t, T("the chance")))
    for j, (l, v, w_, d) in enumerate(
        (
            ("Lapses, year 1", "2.20%", "And few", 0),
            ("From year 21", f"{G['lapse'][240]:.2%}", "keeps lapses", 0),
            ("Account empty", f"{G['lapse'][DRY]:.2%}", "and lower still", 0),
        )
    ):
        f = a * ap(t, T(w_, d))
        x = X(24) + j * 232
        col = PINK if j == 2 else LINE
        card(c, x, 78, 216, 112, col, f, 12, INK)
        txt(c, l, x + 18, 114, "r", 23, SOFT, f)
        txt(c, v, x + 18, 168, "b", 42, PINK if j == 2 else WHITE, f)
    K, Z = 0.0138, 628
    f = a * ap(t, t0 + 0.3)
    line(c, X0, Z, X(NY), Z, MUTED, f, 2)
    for v in (10000, 5000, -5000, -10000, -15000, -20000):
        line(c, X0, Z - v * K, X(NY), Z - v * K, LINE, f, 1.2)
        txt(c, f"{'−' if v < 0 else ''}${abs(v) // 1000}k", X0 - 14, Z - v * K + 8, "r", 22, MUTED, f, 1)
    t1, t2 = T("Premiums come"), T("Most claims")
    g = lambda s, i, u=0.03: out(P(t, s + i * u, s + i * u + 0.5))
    for i in range(NY):
        x = X(i) + 4
        w = BW - 8
        h = YR["prem"][i] * K * g(t1, i)
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        y = Z
        for k, col in (("death", BLUE), ("rop", PURPLE), ("surr", TEAL), ("exp", MUTED)):
            v = YR[k][i] * K * g(t2, i)
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - 1), col, a, 2)
            y += v
    for l, col, s, x in (
        ("Premiums", AMBER, t1, 560),
        ("Death claims", BLUE, t2, 755),
        ("Refunds of premium", PURPLE, t2 + 0.3, 985),
        ("Surrenders", TEAL, t2 + 0.4, 1312),
        ("Expenses", MUTED, t2 + 0.5, 1525),
    ):
        e = a * ap(t, s)
        rect(c, x, 424, 22, 22, col, e, 5)
        txt(c, l, x + 32, 444, "s", 26, WHITE, e)
    e = a * ap(t, t2 + 1.4)
    poly(c, [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(NY)], WHITE, e, 4, io(P(t, t2 + 1.4, t2 + 2.6)))
    line(c, 1716, 435, 1750, 435, WHITE, e, 4)
    txt(c, "Net", 1762, 444, "s", 26, WHITE, e)
    for y_ in (1, 10, 20, 30, 40):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 954, "r", 23, MUTED, f, 0.5)
    txt(c, "policy year", X(NY), 984, "r", 22, MUTED, f, 1)
    txt(c, "Projection[2], expected amounts per year for one policy, undiscounted", X0, 984, "r", 22, MUTED, f)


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
            ("ULSG_US_S", "the model", "the model"),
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
    txt(c, "uslib/products/guaranteed_ul", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(), [("The product", "product", "exits"), ("The model", "model", "month"), ("The results", "long", "cash")]
)
