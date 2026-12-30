"""Universal Life explainer: the product, and the UL_US_S model of uslib."""

import math

import skia

from videokit import *

film = Film(__file__)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal account, red charges, lime interest, blue death benefit, purple amount at risk.
D = film.data
A_, B_ = D["1"], D["2"]  # model points 1 (Option A) and 2 (Option B), one value per policy month


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    q = ap(t, 0.3, 0.8)
    x, y, w, h = 1240, 250, 440, 600
    c.drawPath(cup(x, y, w, h), pt(INK, a * q * 0.6))
    lev = 330 * io(P(t, 0.8, 4.2))
    hatch(c, x, y, w, h - lev, PURPLE, a * q * P(t, 1.0, 2.0))
    liquid(c, x, y, w, h, lev, t, a * q)
    c.drawPath(cup(x, y, w, h), pt(SOFT, a * q * 0.85, 5, True))
    line(c, x - 50, y, x + w + 50, y, BLUE, a * ap(t, 0.9), 5, [18, 14])
    for i in range(6):
        v = (t * 0.8 + i / 6) % 1
        circ(
            c,
            x + w / 2 + 12 * math.sin(i * 2.1),
            lerp(150, y + h - lev, v * v),
            9,
            AMBER,
            a * q * min(1, 6 * v) * (1 - P(t, 4.2, 4.6)) * P(t, 0.6, 0.9),
        )
    v = ap(t, 0.5, 0.8)
    txt(c, "Universal", 96, 440 + 30 * (1 - v), "b", 172, WHITE, a * v)
    txt(c, "Life", 96, 610 + 30 * (1 - v), "b", 172, WHITE, a * v)
    v = ap(t, at("title", "Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 710 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, at("title", "how lifelib"))
    txt(c, "uslib · UL_US_S", 104, 790 + 20 * (1 - v), "m", 32, MUTED, a * v)


PAY = [110, 110, 165, 60, 0, 110, 215, 0, 80, 130, 0, 110]


def s_product(c, t, a, t0):
    head(c, t, a, t0, "What it is", "Insurance with an account inside")
    q = a * ap(t, at("product", "In a"), 0.6)
    dim = 1 - 0.45 * P(t, at("product", "Universal"), at("product", "Universal", 0.6))
    card(c, 96, 240, 790, 700, LINE, q, 20)
    txt(c, "Traditional policy", 136, 304, "s", 36, WHITE, q * dim)
    rect(c, 136, 372, 710, 180, BLUE, q * dim * 0.85, 14)
    txt(c, "Coverage", 491, 474, "s", 34, INK, q * dim, 0.5)
    lk = ap(t, at("product", "are fixed"))
    line(c, 491, 560, 491, 672, MUTED, q * dim * lk, 4)
    circ(c, 491, 616, 40, PANEL, q * dim * lk)
    lock(c, 491, 622, 42, SOFT, q * dim * lk)
    for i in range(12):
        e = ap(t, at("product", "In a", 0.4 + i * 0.06))
        rect(c, 136 + i * 60, 850 - 160 * e, 46, 160 * e, AMBER, q * dim, 8)
    txt(c, "Premium: the same every time", 136, 902, "r", 28, SOFT, q * dim)
    q = a * ap(t, at("product", "Universal", -0.1), 0.6)
    x0 = 1034
    card(c, x0 - 40, 240, 830, 700, TEAL, q, 20)
    txt(c, "Universal life", x0, 304, "s", 36, WHITE, q)
    p0, p1 = at("product", "Universal", 0.4), at("product", "and when", 0.4)
    s = P(t, p0, p1) * 12
    m0 = at("product", "and the money", -0.1)
    sb = io(P(t, m0, m0 + 1.7)) * 12
    bal, pts = 110.0, [(x0, 640 - 110 * 0.5)]
    for i, v in enumerate(PAY):
        e = out(clamp(s - i))
        x = x0 + i * 62
        rect(c, x, 850 - v * e, 48, v * e, AMBER, q, 8)
        if v == 0 and e > 0:
            txt(c, "skip", x + 24, 842, "r", 20, MUTED, q * e, 0.5)
        bal += v - 60
        if sb > i:
            e = clamp(sb - i)
            pts.append((x0 + (i + e) * 62 - 14 * e * (i == 11), lerp(pts[-1][1], 640 - bal * 0.5, e)))
    f = q * P(t, m0, m0 + 0.3)
    area(c, pts, [(p[0], 640) for p in pts], TEAL, f * 0.28)
    poly(c, pts, TEAL, f, 6)
    line(c, x0, 640, x0 + 730, 640, LINE, q, 2)
    if sb > 0:
        circ(c, *pts[-1], 10, TEAL, f)
    txt(c, "Account", x0, 372, "s", 32, TEAL, q * ap(t, at("product", "and the money")))
    txt(c, "Premium: flexible, within limits", x0, 902, "r", 28, SOFT, q * ap(t, at("product", "The owner")))


def s_flows(c, t, a, t0):
    A = lambda w, d=0: at("flows", w, d)
    head(c, t, a, t0, "How it works", "Money in, money out")
    pr, ld, ch = A("Each premium"), A("less a small"), A("Every month")
    c1, c2, c3, it, gu = A("a policy fee"), A("a charge based"), A("and the cost"), A("What is left"), A("but never")
    x, y, w, h = 730, 380, 460, 540
    q = a * ap(t, t0 + 0.2)
    lev = (
        130
        + 210 * io(P(t, pr + 0.5, ch))
        - 45 * io(P(t, c1, c1 + 1.2))
        - 45 * io(P(t, c2, c2 + 1.4))
        - 80 * io(P(t, c3, c3 + 1.4))
        + 90 * io(P(t, it + 0.3, gu + 2.2))
    )
    f = a * ap(t, pr)
    fl = f * lerp(1, 0.45, P(t, ch, ch + 0.5))
    pipe(c, [(466, 297), (960, 297), (960, y + h - lev)], t, AMBER, fl, 9, 0.4)
    tank(c, x, y, w, h, lev, t, q)
    txt(c, "Account", x + w / 2, y + h - 40, "b", 44, WHITE, q, 0.5)
    card(c, 96, 242, 370, 112, AMBER, f)
    txt(c, "Premium", 124, 310, "s", 34, WHITE, f)
    txt(c, "$150", 438, 312, "b", 42, AMBER, f, 1)
    f = a * ap(t, ld)
    pipe(c, [(580, 297), (580, 430)], t, RED, f, 3, 0.6)
    card(c, 440, 430, 230, 96, RED, f)
    txt(c, "Load 6%", 555, 470, "s", 28, WHITE, f, 0.5)
    txt(c, "$9", 555, 508, "s", 30, RED, f, 0.5)
    txt(c, "$141 goes in", 990, 332, "s", 30, AMBER, a * ap(t, ld + 0.5))
    for i, (tt, n, l) in enumerate(
        (
            (c1, "Policy fee", "$7.50 a month"),
            (c2, "Per-unit charge", "$0.26 a month per $1,000 of face, years 1–10"),
            (c3, "Cost of insurance", "a rate × the amount at risk"),
        )
    ):
        f = a * ap(t, tt)
        yy = 480 + i * 150
        pipe(c, [(x + w + 3, yy + 55), (1290, yy + 55)], t + i * 0.3, RED, f, 3, 0.7)
        card(c, 1290, yy, 534, 116, RED, f)
        txt(c, n, 1318, yy + 50, "s", 32, WHITE, f)
        txt(c, l, 1318, yy + 88, "r", 23, SOFT, f)
    txt(c, "Monthly deduction", 1290, 452, "s", 28, RED, a * ap(t, ch))
    f = a * ap(t, it + 0.2)
    pipe(c, [(560, 745), (x - 3, 745)], t, LIME, f, 3, 0.7)
    card(c, 96, 600, 464, 270, LIME, f)
    txt(c, "Interest", 124, 656, "s", 34, WHITE, f)
    e = out(P(t, it + 0.8, it + 1.8))
    rect(c, 124, 690, 408 * e, 54, LIME, f, 8)
    txt(c, "4.00% declared", 142, 727, "s", 26, INK, f * e)
    e = out(P(t, gu, gu + 0.8))
    rect(c, 124, 764, 204 * e, 54, mix(LIME, PANEL, 0.45), f, 8)
    txt(c, "2.00%", 142, 801, "s", 26, INK, f * e)
    txt(c, "guaranteed", 346, 801, "r", 26, SOFT, f * e)
    txt(c, "annual rates of the example policy", 124, 850, "r", 21, MUTED, f)


RATE = [v * 0.6 for v in A_["coig"]]


def s_risk(c, t, a, t0):
    T = lambda w, d=0: at("risk", w, d)
    head(c, t, a, t0, "How it works", "The amount at risk")
    i = int(479 * io(P(t, T("The rate climbs", -0.1), EN["risk"] - 0.2)))
    av, nr = A_["av"][i], A_["naar"][i]
    x, y, w, h = 230, 300, 430, 600
    q = a * ap(t, t0 + 0.2)
    lev = av / 1e5 * h
    g = a * ap(t, T("the amount at risk", -0.1))
    s = y + h - lev
    c.drawPath(cup(x, y, w, h), pt(INK, q * 0.6))
    c.save()
    c.clipPath(cup(x, y, w, h), True)
    hatch(c, x, y, w, s - y, PURPLE, g)
    c.restore()
    liquid(c, x, y, w, h, lev, t, q)
    c.drawPath(cup(x, y, w, h), pt(SOFT, q * 0.85, 5, True))
    e = a * ap(t, T("the gap") - 2.4)
    line(c, x - 60, y, x + w + 60, y, BLUE, q, 5, [18, 14])
    txt(c, "Death benefit $100,000", x - 60, y - 22, "s", 30, BLUE, q)
    brace(c, x + w + 36, y + 8, s - 4, PURPLE, g, 4)
    m = (y + s) / 2
    txt(c, "Amount at risk", x + w + 60, m + 6, "s", 32, PURPLE, g)
    ya = min(s + 12, y + h - 4)
    txt(c, "Account", x + w + 60, ya, "s", 32, TEAL, q)
    txt(c, usd(av), x + w + 60, ya + 36, "r", 28, TEAL, q)
    X, wd = 1060, 764
    txt(c, "Age", X, 262, "r", 34, MUTED, q)
    txt(c, str(35 + i // 12), X + 74, 264, "b", 56, WHITE, q)
    rows = (
        ("Amount at risk", usd(nr), A_["naar"], PURPLE, T("the amount at risk", -0.1)),
        ("× monthly rate per $1,000", usd(RATE[i], 4), RATE, RED, T("is a rate")),
        ("= cost of insurance a month", usd(A_["coi"][i], 2), A_["coi"], WHITE, T("the gap")),
    )
    for k, (n, v, d, col, tt) in enumerate(rows):
        f = a * ap(t, tt)
        yy = 300 + k * 206
        card(c, X, yy, wd, 182, col, f, 16)
        txt(c, n, X + 30, yy + 54, "r", 28, SOFT, f)
        txt(c, v, X + 30, yy + 126, "b", 58, col, f)
        M = max(d[:480])
        L = [(X + 440 + j / 479 * 290, yy + 150 - d[j] / M * 112) for j in list(range(0, 480, 12)) + [479]]
        line(c, X + 440, yy + 150, X + 730, yy + 150, LINE, f, 2)
        poly(c, L, DIM, f, 3)
        poly(c, L, col, f, 5, i / 479)
        u = i / 479
        circ(c, X + 440 + u * 290, yy + 150 - d[i] / M * 112, 8, col, f)
    txt(
        c,
        "The death benefit is discounted one month at the guaranteed rate",
        X,
        944,
        "r",
        22,
        MUTED,
        a * ap(t, T("the gap", 0.5)),
    )


def s_options(c, t, a, t0):
    T = lambda w, d=0: at("options", w, d)
    head(c, t, a, t0, "How it works", "Two death benefits")
    K, Y, w = 5.7 / 1000 * 0.64, 930, 330
    tc = T("And if")
    ia = int(479 * io(P(t, T("so the account"), T("Option B", -0.3))) + 157 * io(P(t, tc, T("so the policy", 0.4))))
    ib = int(479 * io(P(t, T("Option B", 0.8), tc - 0.5)))
    for k, (d, i, x, n, l, tt) in enumerate(
        (
            (A_, ia, 150, "Option A", "level", T("Option A", -0.1)),
            (B_, ib, 1030, "Option B", "face amount plus account", T("Option B", -0.1)),
        )
    ):
        f = a * ap(t, tt) * (1 - 0.7 * k * P(t, tc, tc + 0.5))
        av, db = d["av"][i], d["db"][i] if k == 0 else 1e5 + d["av"][i]
        hd, ha = db * K, av * K
        cor = k == 0 and db > 100001
        rect(c, x, Y - hd, w, hd, INK, f * 0.6)
        hatch(c, x, Y - hd, w, hd - ha, PURPLE, f)
        liquid(c, x, Y - hd, w, hd, ha, t, f, r=2)
        rect(c, x, Y - hd, w, hd, BLUE, f, 0, 5)
        X = x + w + 44
        txt(c, n, X, 330, "b", 50, WHITE, f)
        txt(c, l, X, 374, "r", 29, SOFT, f)
        txt(c, f"Age {35 + i // 12}", X, 424, "r", 29, MUTED, f)
        txt(c, "Death benefit", X, 520, "s", 28, BLUE, f)
        txt(c, usd(db), X, 570, "b", 48, BLUE, f)
        txt(c, "Account", X, 640, "s", 28, TEAL, f)
        txt(c, usd(av), X, 690, "b", 48, TEAL, f)
        line(c, x - 26, Y - 1e5 * K, x + w + 20, Y - 1e5 * K, SOFT, f * 0.8, 2.5, [8, 9])
        txt(c, "Face amount $100,000", X, 780, "r", 26, SOFT, f) if not cor else None
        if k == 0:
            e = a * ap(t, T("a tax rule"))
            if cor or t > T("a tax rule"):
                txt(c, "Corridor rule", X, 780, "s", 28, AMBER, e)
                txt(c, "The benefit must be at least", X, 822, "r", 26, SOFT, e)
                txt(c, "105% of the account (age 75–90)", X, 856, "r", 26, SOFT, e)


SCY = lambda v: 860 - v / 1000 * 460


def s_surrender(c, t, a, t0):
    T = lambda w, d=0: at("surrender", w, d)
    head(c, t, a, t0, "How it works", "Leaving early")
    n = 121
    p = io(P(t, T("In this design", -0.2), EN["surrender"] + 0.1))
    q = a * ap(t, t0 + 0.3)

    def axes(x0, x1, tops, f, a):
        line(c, x0, 860, x1, 860, MUTED, a, 2)
        for v, l in tops:
            line(c, x0, f(v), x1, f(v), LINE, a, 1.5)
            txt(c, l, x0 - 14, f(v) + 8, "r", 23, MUTED, a, 1)
        for yr in range(0, 11, 2):
            txt(c, str(yr), lerp(x0, x1, yr / 10), 896, "r", 23, MUTED, a, 0.5)
        txt(c, "policy years", x1, 932, "r", 23, MUTED, a, 1)

    sc = lambda i: A_["sc"][min(i, 1031)]
    txt(c, "Surrender charge", 190, 300, "s", 34, RED, q)
    axes(190, 850, ((0, "$0"), (500, "$500"), (1000, "$1,000")), SCY, q)
    pts = [(190 + i / 120 * 660, SCY(sc(i))) for i in range(n)]
    k = max(1, int(p * 120))
    area(c, pts, [(x, 860) for x, _ in pts], RED, q * 0.16)
    area(c, pts[: k + 1], [(x, 860) for x, _ in pts[: k + 1]], RED, q * 0.5)
    poly(c, pts, RED, q, 5)
    circ(c, *pts[k], 10, WHITE, q)
    txt(c, usd(sc(k), 0), pts[k][0] + 16, pts[k][1] - 20, "b", 32, WHITE, q)
    f = lambda v: 860 - v / 14000 * 500
    X = lambda i: 1080 + i / 120 * 744
    txt(c, "What the owner would receive", 1080, 300, "s", 34, WHITE, q)
    axes(1080, 1824, ((0, "$0"), (5000, "$5,000"), (10000, "$10,000")), f, q)
    A = [(X(i), f(A_["av"][i])) for i in range(n)]
    C = [(X(i), f(A_["csv"][i])) for i in range(n)]
    area(c, A, C, RED, q * 0.55)
    poly(c, A, TEAL, q, 5)
    poly(c, C, WHITE, q, 5)
    circ(c, *A[k], 9, TEAL, q)
    circ(c, *C[k], 9, WHITE, q)
    txt(c, "Account", X(62), f(A_["av"][62]) - 46, "s", 28, TEAL, q, 1)
    txt(c, "Account less the charge", X(52), f(A_["csv"][52]) + 64, "s", 28, WHITE, q)
    txt(c, "$9 per $1,000 of face at issue, a little less each month", 190, 340, "r", 25, SOFT, q)


CSVS = [
    "model_point_table",
    "coi_rates",
    "corridor_factors",
    "mort_table",
    "class_factor_table",
    "lapse_table",
    "prem_persistency",
    "surr_charge_table",
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "UL_US_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 420, 128, "built with modelx", TEAL, f, 25)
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
        (("Option A", "new policy"), ("Option B", "new policy"), ("Option A", "10 years in force, with a loan"))
    ):
        s = ap(t, pj + 0.6 + i * 0.3)
        f = a * s
        y = 262 + i * 226
        pipe(c, [(1330, 578), (1390, 578), (1390, y + 98), (1450, y + 98)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1450, y, 374, 196, TEAL, f, 16)
        txt(c, f"Projection[{i + 1}]", 1476, y + 50, "M", 28, WHITE, f)
        txt(c, l1, 1476, y + 90, "s", 25, TEAL, f)
        txt(c, l2, 1476, y + 122, "r", 22, SOFT, f)
        N = 24
        k = P(t, mo, mo + 2.2) * N
        for j in range(N):
            rect(c, 1476 + j * 13.6, y + 148, 9.5, 24, mix(LINE, TEAL, clamp(k - j)), f, 3)


STEP = [
    ("premium_pp(0)", "the planned premium for the month", 150.00, AMBER, "A premium"),
    ("prem_to_av_pp(0)", "less the 6% load", 141.00, AMBER, "leaves a hundred"),
    ("db_pp(0)", "Option A: the face amount", 100000.00, BLUE, "The death benefit"),
    (
        "net_amt_at_risk(0)",
        "death benefit ÷ 1.00165, less the 141.00 in the account",
        None,
        PURPLE,
        "and the amount at risk",
    ),
    ("mth_deduction_pp(0)", "33.50 of charges + 6.04 cost of insurance", None, RED, "The monthly deduction"),
    ("inv_income_pp(0)", "one month at 4% a year on the 101.46 left", None, LIME, "Interest adds"),
    ("av_pp(0)", "the closing balance", None, TEAL, "And the account closes"),
]
VAL = [150.0, 141.0, A_["db"][0], A_["naar"][0], A_["md"][0], A_["int"][0], A_["av"][0]]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 0", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    cur = sum(t >= v for v in on) - 1
    for i, (n, l, _, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 1020, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        txt(c, f"{VAL[i]:,.2f}", 1090, y + 60, "b", 42, col, f * h, 1)
    x, y, w, hh = 1270, 300, 360, 610
    k = hh / 165
    b1, b2 = A_["trace"]["BEF_FEE"], A_["trace"]["BEF_INV"]
    v = (
        b1 * io(P(t, on[1], on[1] + 1.6))
        - (b1 - b2) * io(P(t, on[4] + 0.2, on[4] + 1.8))
        + (A_["av"][0] - b2) * io(P(t, on[5] + 0.2, on[5] + 1.2))
    )
    q = a * ap(t, t0 + 0.4)
    f = a * P(t, on[0], on[0] + 0.3) * (1 - P(t, on[1] + 1.5, on[1] + 1.9))
    pipe(c, [(x + w / 2, 236), (x + w / 2, y + hh - v * k)], t, AMBER, f, 5, 0.7, 9)
    tank(c, x, y, w, hh, v * k, t, q)
    f = a * P(t, on[4], on[4] + 0.3) * (1 - P(t, on[4] + 1.9, on[4] + 2.3))
    pipe(c, [(x + w + 3, y + hh - 60), (x + w + 170, y + hh - 60)], t, RED, f, 4, 0.8, 9)
    f = a * P(t, on[5], on[5] + 0.3) * (1 - P(t, on[5] + 1.4, on[5] + 1.8))
    for j in range(5):
        u = (t * 0.7 + j / 5) % 1
        circ(c, x + 60 + j * 60, y + hh - 20 - u * max(0, v * k - 40), 8, LIME, f * math.sin(math.pi * u))
    s = y + hh - v * k
    txt(c, "Account", x + w + 28, s - 8, "s", 28, TEAL, q * P(v, 5, 40))
    txt(c, usd(v, 2), x + w + 28, s + 36, "b", 42, WHITE, q * P(v, 5, 40))


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    s0, s1 = T("So each month", 0.2), T("one hundred and twenty", 0.4)
    s = 1024 * io(P(t, s0, s1)) ** 1.7 * 1.0
    RH, Y = 78, 308
    last = min(1031, int(s) + 7) if t > s0 else 0
    cols = [
        ("t", 192, WHITE),
        ("age", 290, SOFT),
        ("opening", 490, SOFT),
        ("net premium", 680, AMBER),
        ("deduction", 850, RED),
        ("interest", 1010, LIME),
        ("closing", 1210, TEAL),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(0, int(s) - 1), min(1032, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        op = A_["av"][i - 1] if i else 0.0
        vis = q * (ap(t, t0 + 0.4) if i == 0 else ap(t, T("opens the next") - 0.5 + min(i - 1, 5) * 0.4))
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        for (n, x, col), v in zip(
            cols,
            (
                f"{i:,}",
                str(35 + i // 12),
                f"{op:,.2f}",
                f"{A_['np'][i]:,.2f}",
                f"−{A_['md'][i]:,.2f}",
                f"{A_['int'][i]:,.2f}",
                f"{A_['av'][i]:,.2f}",
            ),
        ):
            txt(c, v, x, y + 4, "M" if n == "closing" else "m", 25, col, vis, 1)
    for i in range(3):  # the closing balance of row i becomes the opening balance of row i + 1
        e = P(t, T("opens the next", -0.3 + i * 0.4), T("opens the next", 0.3 + i * 0.4))
        y = Y + (i - s) * RH + 52
        if y > 200:
            poly(
                c,
                [(1222, y - 4), (1228, y - 4), (1228, y + 24), (505, y + 24), (505, y + RH - 4), (498, y + RH - 4)],
                TEAL,
                a * 0.9,
                3,
                e,
            )
    c.restore()
    X = lambda i: 1390 + i / 1031 * 434
    F_ = lambda v: 850 - v / 520000 * 420
    e = a * ap(t, s0 - 0.3)
    txt(c, f"{last + 1:,}", 1824, 330, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e, 1)
    line(c, 1390, 850, 1824, 850, MUTED, e, 2)
    for v in (250000, 500000):
        line(c, 1390, F_(v), 1824, F_(v), LINE, e, 1.5)
        txt(c, f"${v // 1000}k", 1376, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in (35, 60, 90, 120):
        txt(c, str(g), X((g - 35) * 12), 884, "r", 23, MUTED, e, 0.5)
    L = [(X(i), F_(A_["av"][i])) for i in list(range(0, last, 12)) + [last]]
    area(c, L, [(x, 850) for x, _ in L], TEAL, e * 0.22)
    poly(c, L, TEAL, e, 5)
    circ(c, *L[-1], 9, TEAL, e)
    txt(c, "age", 1824, 918, "r", 23, MUTED, e, 1)
    txt(c, "Account", 1390, 452, "s", 26, TEAL, e)


def s_pair(c, t, a, t0):
    head(c, t, a, t0, "The results", "Two policies, one difference")
    U = lambda w, d=0: at("pair", w, d)
    V = lambda w, d=0: at("dry", w, d)
    DRY, N = 676, 720
    ia = lerp(0, N - 1, io(P(t, U("Under", 0.2), EN["pair"] + 0.3)))
    ib = 0
    ib = (
        380 * io(P(t, V("Under", 0.3), V("the account peaks", -0.8)))
        if t < V("the account peaks", -0.8)
        else (
            lerp(380, 515, io(P(t, V("the account peaks", -0.8), V("seventy-seven", 0.2))))
            if t < V("seventy-seven", 0.2)
            else lerp(515, DRY, io(P(t, V("seventy-seven", 0.2), V("it runs", 0.2))))
        )
    )

    def chart(x0, x1, y0, y1, M, title, ticks, key, a, col=WHITE):
        X = lambda i: x0 + i / (N - 1) * (x1 - x0)
        Y = lambda v: y1 - v / M * (y1 - y0)
        txt(c, title, x0, y0 - 26, "s", 30, col, a)
        for v, l in ticks:
            line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, a, 1.5 if v else 2)
            txt(c, l, x0 - 12, Y(v) + 8, "r", 22, MUTED, a, 1)
        for g in range(35, 96, 10):
            txt(c, str(g), X(min(N - 1, (g - 35) * 12)), y1 + 32, "r", 22, MUTED, a, 0.5)
        for d, k, cl in ((A_, ia, TEAL), (B_, ib, PINK)):
            if k > 0:
                L = [(X(i), Y(max(0, d[key][i]))) for i in list(range(0, int(k), 12)) + [int(k)]]
                poly(c, L, cl, a, 6)
                circ(c, *L[-1], 9, cl, a)
        return X, Y

    q = a * ap(t, U("run two", -0.2))
    e = a * ap(t, U("different option", -0.2))
    w = pill(c, 1180, 60, "Option A", TEAL, e)
    pill(c, 1180 + w + 20, 60, "Option B", PINK, e)
    txt(c, "Male 35, $100,000 face, $1,800 a year planned", 1180, 154, "r", 26, SOFT, a * ap(t, U("Same person")))
    X, Y = chart(
        200,
        1040,
        320,
        870,
        200000,
        "Account",
        ((0, "$0"), (50000, "$50k"), (100000, "$100k"), (150000, "$150k"), (200000, "$200k")),
        "av",
        q,
    )
    chart(1180, 1824, 290, 510, 100000, "Amount at risk", ((0, "$0"), (50000, "$50k"), (100000, "$100k")), "naar", q)
    X3, Y3 = chart(
        1180, 1824, 650, 870, 1200, "Cost of insurance a month", ((0, "$0"), (600, "$600"), (1200, "$1,200")), "coi", q
    )
    txt(c, "attained age", 1040, 940, "r", 22, MUTED, q, 1)
    txt(c, "attained age", 1824, 940, "r", 22, MUTED, q, 1)
    e = a * ap(t, V("seventy-seven"))
    circ(c, X(515), Y(B_["av"][515]), 16, WHITE, e, 4)
    txt(c, f"peaks at 77: {usd(max(B_['av']))}", X(515), Y(20000), "s", 27, PINK, e, 1)
    line(c, X(515), Y(B_["av"][515]) + 20, X(515), Y(20000) - 32, PINK, e * 0.7, 2)
    e = a * ap(t, V("it runs"))
    circ(c, X(DRY), Y(0), 16, RED, e, 5)
    txt(c, "dry at 91", X(DRY) - 28, Y(0) - 16, "s", 27, RED, e, 1)
    e = a * ap(t, V("The model"))
    rect(c, 230, 350, 470, 118, INK, e, 14)
    rect(c, 230, 350, 470, 118, RED, e, 14, 2.5)
    txt(c, "is_shortfall(676) = True", 254, 396, "M", 25, WHITE, e)
    txt(c, "Flagged only: no grace period or lapse", 254, 440, "r", 23, SOFT, e)


YR = {
    k: [sum(A_[k][i * 12 : i * 12 + 12]) for i in range(60)]
    for k in ("prem", "death", "surr", "exp", "tax", "net", "gp")
}


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    X0, BW = 200, 27
    X = lambda i: X0 + i * BW
    q = a * ap(t, t0 + 0.2)
    e = io(P(t, T("the chance"), T("after deaths", 1.6)))
    I = lambda v: 372 - v * 130
    line(c, X0, 372, X(60), 372, MUTED, q, 2)
    txt(c, "100%", X0 - 14, 250, "r", 22, MUTED, q, 1)
    txt(c, "0%", X0 - 14, 380, "r", 22, MUTED, q, 1)
    L = [(X(i), I(A_["pif"][i * 12])) for i in range(61)]
    n = max(1, int(e * 60)) + 1
    if e > 0:
        area(c, L[:n], [(x, 372) for x, _ in L[:n]], WHITE, q * 0.14)
        poly(c, L, WHITE, q, 5, e)
    txt(c, "Chance the policy is still in force", X(13), 262, "s", 28, WHITE, a * ap(t, T("the chance")))
    K, Z = 0.155, 710
    f = a * ap(t, t0 + 0.3)
    line(c, X0, Z, X(60), Z, MUTED, f, 2)
    for v in (1500, 1000, 500, -500, -1000):
        line(c, X0, Z - v * K, X(60), Z - v * K, LINE, f, 1.2)
        txt(c, f"{'−' if v < 0 else ''}${abs(v):,}", X0 - 14, Z - v * K + 8, "r", 22, MUTED, f, 1)
    t1, t2, t3, t4 = T("premiums in"), T("claims,"), T("surrenders,"), T("and expenses")
    g = lambda s, i: out(P(t, s + i * 0.012, s + i * 0.012 + 0.5))
    for i in range(60):
        x = X(i) + 3
        w = BW - 6
        h = (
            lerp(YR["gp"][i], YR["prem"][i], io(P(e * 66, i, i + 6)))
            * K
            * out(P(t, t0 + 0.3 + i * 0.01, t0 + 0.8 + i * 0.01))
        )
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        y = Z
        for k, col, s in (("death", PURPLE, t2), ("surr", TEAL, t3), ("et", MUTED, t4)):
            v = (YR["exp"][i] + YR["tax"][i] if k == "et" else YR[k][i]) * K * g(s, i)
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - 1), col, a, 2)
            y += v
    for l, col, s, x in (
        ("Premiums", AMBER, t0 + 0.5, 700),
        ("Death claims", PURPLE, t2, 890),
        ("Surrenders", TEAL, t3, 1120),
        ("Expenses, premium tax", MUTED, t4, 1330),
    ):
        e = a * ap(t, s)
        rect(c, x, 446, 22, 22, col, e, 5)
        txt(c, l, x + 32, 466, "s", 26, WHITE, e)
    e = a * ap(t, t4, 0.3)
    poly(c, [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(60)], WHITE, e, 4, io(P(t, t4, t4 + 0.8)))
    line(c, 1700, 457, 1740, 457, WHITE, e, 4)
    txt(c, "Net", 1752, 466, "s", 26, WHITE, e)
    e = a * ap(t, t3 + 0.6)
    txt(c, "Year 10: lapses double once the surrender charge is gone", X(10) + 30, 502, "r", 23, SOFT, e)
    poly(c, [(X(10) + 20, 494), (X(9) + BW / 2, 494), (X(9) + BW / 2, Z - YR["prem"][9] * K - 10)], SOFT, e, 2)
    for y_ in (1, 10, 20, 30, 40, 50, 60):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 938, "r", 23, MUTED, f, 0.5)
    txt(c, "policy year", X(60), 968, "r", 22, MUTED, f, 1)
    txt(c, "Projection[1], expected amounts per year for one policy, undiscounted", X0, 968, "r", 22, MUTED, f)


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
            ("UL_US_S", "the model", "the model"),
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
    txt(c, "uslib/products/universal_life", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "surrender"), ("The model", "model", "repeat"), ("The results", "pair", "cash")],
)
