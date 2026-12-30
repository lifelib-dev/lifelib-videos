"""Variable Universal Life explainer: the product, and the VUL_US_S model of uslib."""

import math

import skia

from videokit import *

film = Film(__file__)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal account (deeper for the bond fund), red charges, lime growth, blue death benefit, purple amount at risk.
D = film.data
A_, N_, M4, M2 = D["2"], D["3"], D["14"], D["12"]  # model points 2 and 3, and model point 2 on a 4% and a 2% market
BOND, PEACH, AGE0 = (38, 146, 178), (251, 146, 90), 47


def dash_box(c, x, y, w, h, col, a, l):
    if a < 0.004:
        return
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 22, 22, pt(col, a * 0.9, 3, False, [14, 11]))
    z = tw(l, "s", 28)
    rect(c, x + 28, y - 22, z + 32, 44, DARK, a, 8)
    txt(c, l, x + 44, y + 10, "s", 28, col, a)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    q = ap(t, 0.3, 0.8)
    x, y, w, h = 1240, 250, 440, 600
    lev = 300 * io(P(t, 0.8, 3.4)) + 58 * wig(t * 0.24) * P(t, 2.6, 4.0)
    lev = max(0, lev)
    c.drawPath(cup(x, y, w, h), pt(INK, a * q * 0.6))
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
    m = at("title", "invested")
    L = [(x + j / 90 * w, y + h - lev * 0.45 - 62 * wig(j / 90 * 1.7 + 2.0)) for j in range(91)]
    poly(c, L, WHITE, a * ap(t, m), 6, io(P(t, m, m + 1.6)))
    v = ap(t, 0.5, 0.8)
    for i, s in enumerate(("Variable", "Universal", "Life")):
        txt(c, s, 96, 350 + i * 162 + 30 * (1 - v), "b", 160, WHITE, a * v)
    v = ap(t, at("title", "Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 774 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, at("title", "how lifelib"))
    txt(c, "uslib · VUL_US_S", 104, 850 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "An account invested in the markets")
    k1, k2, k3, u0, h0 = T("flexible"), T("an account"), T("the coverage", -0.2), T("But in"), T("Here,")
    f1, f2, f3 = a * ap(t, k1), a * ap(t, k2 - 0.1), a * ap(t, k3)
    pipe(c, [(476, 316), (716, 316)], t, AMBER, f2, 4, 0.6)
    pipe(c, [(1204, 316), (1444, 316)], t, RED, f3, 4, 0.6)
    for x, n, l, col, f in (
        (96, "Premiums", "flexible, within limits", AMBER, f1),
        (716, "Account", "grows, and pays the charges", TEAL, f2),
        (1444, "Coverage", "the death benefit", BLUE, f3),
    ):
        w = 488 if x == 716 else 380
        card(c, x, 236, w, 160, col, f, 18)
        txt(c, n, x + w / 2, 308, "b", 44, WHITE, f, 0.5)
        txt(c, l, x + w / 2, 356, "r", 27, SOFT, f, 0.5)
    for x, tt, n, col, l1, l2 in (
        (96, u0, "Universal life", LIME, "The insurer declares the rate,", "never below a guaranteed floor"),
        (980, h0, "Variable universal life", TEAL, "The owner chooses the funds,", "and takes the investment risk"),
    ):
        f = a * ap(t, tt)
        w = 844
        card(c, x, 452, w, 500, col, f, 20)
        txt(c, n, x + 40, 514, "b", 38, WHITE, f)
        X0, Y0 = x + 40, 818
        line(c, X0, Y0, X0 + w - 80, Y0, MUTED, f, 2)
        e = io(P(t, tt + 0.3, tt + (3.0 if x == 96 else 5.0)))
        if x == 96:
            line(c, X0, Y0 - 76, X0 + w - 80, Y0 - 76, LIME, f * ap(t, tt + 1.5) * 0.7, 3, [10, 10])
            txt(c, "floor", X0 + w - 80, Y0 - 88, "r", 24, LIME, f * ap(t, tt + 1.5), 1)
            r = [170, 170, 170, 148, 148, 126, 126, 140, 140, 140, 160, 160]
            L = []
            for i, v in enumerate(r):
                L += [(X0 + i * 764 / 12, Y0 - v), (X0 + (i + 1) * 764 / 12, Y0 - v)]
            txt(c, "Interest rate", X0, 580, "r", 26, SOFT, f)
        else:
            L = [(X0 + j / 160 * 764, Y0 - 78 - j / 160 * 70 - 58 * wig(j / 160 * 1.25)) for j in range(161)]
            txt(c, "Fund value", X0, 580, "r", 26, SOFT, f)
            z = L[: max(2, int(e * 160) + 1)]
            area(c, z, [(p[0], Y0) for p in z], TEAL, f * 0.2)
        q = poly(c, L, col, f, 6, e)
        if q:
            circ(c, *q, 9, col, f)
        if x == 980:
            l2t = T("and takes")
        txt(c, l1, X0, 876, "s", 31, WHITE, f * ap(t, tt + 0.4))
        txt(c, l2, X0, 920, "s", 31, WHITE, f * ap(t, tt + 0.9 if x == 96 else l2t))


def s_accounts(c, t, a, t0):
    T = lambda w, d=0: at("accounts", w, d)
    head(c, t, a, t0, "How it works", "Where the money sits")
    sp, sep, fu, eq, bo, fx = (
        T("The money"),
        T("held apart"),
        T("and each"),
        T("equity", -0.1),
        T("bond", -0.1),
        T("There is"),
    )
    q = a * ap(t, t0 + 0.2)
    card(c, 96, 510, 250, 150, AMBER, q)
    txt(c, "Net premium", 221, 578, "s", 32, WHITE, q, 0.5)
    txt(c, "after the load", 221, 618, "r", 25, SOFT, q, 0.5)
    dash_box(c, 470, 280, 850, 660, TEAL, a * ap(t, sep), "Separate account")
    dash_box(c, 1390, 280, 434, 660, MUTED, a * ap(t, fx), "Insurer’s general account")
    y, h = 500, 340
    g = P(t, fu, fu + 1.2)
    for x, n, s, base, amp, seed, col, tt in (
        (540, "Equity", "60% of each premium", 190, 62, 0.0, TEAL, eq),
        (930, "Bond", "40% of each premium", 128, 17, 3.0, BOND, bo),
    ):
        lev = base * io(P(t, sp + 0.4, fu + 0.4)) + amp * wig(t * 0.2 + seed) * g
        w = 320
        pipe(
            c,
            [(348, 585), (408, 585), (408, 440), (x + w / 2, 440), (x + w / 2, y + h - lev)],
            t + seed,
            AMBER,
            q,
            8,
            0.3,
        )
        tank(c, x, y, w, h, lev, t, q, col)
        e = a * ap(t, tt)
        txt(c, n, x + w / 2, 890, "b", 40, WHITE, e, 0.5)
        txt(c, s, x + w / 2, 924, "r", 24, SOFT, e, 0.5)
        f = a * ap(t, fu + (0.3 if x > 600 else 0))
        m = [
            (
                x + 80 + j / 80 * (w - 104),
                380 - 44 * wig(t * 0.2 + seed - (1 - j / 80) * 1.1) * (1 if amp > 30 else 0.3),
            )
            for j in range(81)
        ]
        rect(c, x, 320, w, 104, INK, f, 12)
        poly(c, m, col, f, 4)
        circ(c, *m[-1], 7, col, f)
        txt(c, "fund", x + 18, 380, "r", 22, MUTED, f)
    e = a * ap(t, fx + 0.3)
    lev = 60 + 50 * io(P(t, fx + 0.5, EN["accounts"] + 1))
    tank(c, 1447, y, 320, h, lev, t, e, SOFT)
    txt(c, "Fixed option", 1607, 890, "b", 40, WHITE, e, 0.5)
    txt(c, "none in the example policy", 1607, 924, "r", 24, SOFT, e, 0.5)
    f = a * ap(t, T("which earns"))
    rect(c, 1447, 320, 320, 104, INK, f, 12)
    txt(c, "1.0% a year declared", 1607, 366, "s", 27, LIME, f, 0.5)
    txt(c, "guaranteed at least 1.0%", 1607, 402, "r", 23, SOFT, f, 0.5)


MO = D["month"]


def s_charges(c, t, a, t0):
    T = lambda w, d=0: at("charges", w, d)
    head(c, t, a, t0, "How it works", "Three kinds of charge")
    ld, md, fe, co, sl, ex, rk = (
        T("A load"),
        T("A monthly"),
        T("for the policy"),
        T("and the cost"),
        T("And a small"),
        T("for fund"),
        T("and the insurer's"),
    )
    x, y, w, h = 750, 350, 420, 580
    q = a * ap(t, t0 + 0.2)
    f = q
    lev = (
        380
        + 34 * io(P(t, t0 + 0.3, ld + 1))
        - 34 * io(P(t, fe, fe + 1.2))
        - 40 * io(P(t, co, co + 1.4))
        - 30 * io(P(t, sl, rk + 1))
        + 10 * wig(t * 0.2)
    )
    pipe(c, [(466, 297), (960, 297), (960, y + h - lev)], t, AMBER, f * lerp(1, 0.45, P(t, md, md + 0.5)), 9, 0.4)
    tank(c, x, y, w, h, lev, t, q)
    txt(c, "Account", x + w / 2, y + h - 40, "b", 44, WHITE, q, 0.5)
    card(c, 96, 242, 370, 112, AMBER, f)
    txt(c, "Premium", 124, 310, "s", 34, WHITE, f)
    txt(c, "$500", 438, 312, "b", 42, AMBER, f, 1)
    f = a * ap(t, ld)
    pipe(c, [(580, 297), (580, 420)], t, RED, f, 3, 0.6)
    card(c, 465, 420, 230, 100, RED, f)
    txt(c, "Load 4%", 580, 462, "s", 28, WHITE, f, 0.5)
    txt(c, "$20", 580, 502, "s", 30, RED, f, 0.5)
    num = lambda i, x, y, f: (circ(c, x, y, 20, RED, f), txt(c, str(i), x, y + 9, "b", 26, INK, f, 0.5))
    num(1, 465, 420, f)
    f = a * ap(t, md)
    txt(c, "Monthly deduction", 1334, 322, "s", 30, RED, f)
    num(2, 1306, 312, f)
    for i, (tt, n, l) in enumerate(
        (
            (fe, "Policy fee", "$10 a month"),
            (fe + 0.5, "Per-unit charge", "$0.20 a month per $1,000 of face"),
            (co, "Cost of insurance", "a rate × the amount at risk"),
        )
    ):
        f = a * ap(t, tt)
        yy = 350 + i * 146
        pipe(c, [(x + w + 3, yy + 58), (1290, yy + 58)], t + i * 0.3, RED, f, 3, 0.7)
        card(c, 1290, yy, 534, 118, RED, f)
        txt(c, n, 1318, yy + 52, "s", 32, WHITE, f)
        txt(c, l, 1318, yy + 92, "r", 25, SOFT, f)
    f = a * ap(t, sl)
    card(c, 96, 590, 540, 340, RED, f, 18)
    num(3, 96, 590, f)
    pipe(c, [(x - 3, 760), (636, 760)], t, RED, f, 3, 0.7)
    txt(c, "Inside the funds, each year", 130, 648, "s", 31, WHITE, f)
    e = a * ap(t, ex)
    txt(c, "Fund expenses", 130, 710, "s", 28, RED, e)
    txt(c, "0.75% equity, 0.55% bond", 130, 748, "r", 27, SOFT, e)
    e = a * ap(t, rk)
    txt(c, "Insurer’s risk charge", 130, 816, "s", 28, RED, e)
    txt(c, "0.45%, for mortality and expense risk", 130, 854, "r", 26, SOFT, e)
    txt(c, "Taken from fund values, not billed", 130, 902, "r", 23, MUTED, e)
    txt(c, "Charges of the example policy, $500,000 face", 1290, 850, "r", 23, MUTED, a * ap(t, co + 0.4))


KR = 216  # policy month shown in the risk scene: attained age 65


def s_risk(c, t, a, t0):
    T = lambda w, d=0: at("risk", w, d)
    head(c, t, a, t0, "How it works", "The amount at risk")
    h0, w0 = T("Here,"), T("When the funds")
    mf = (
        lambda s: 1
        + 0.13 * wig((s - h0) * 0.27 + 0.35) * P(s, h0, h0 + 0.7) * (1 - P(s, w0 - 0.2, w0 + 0.5))
        - 0.3 * io(P(s, w0, T("and the insurance", 0.2)))
    )
    db, r = A_["db"][KR], A_["coir"][KR]
    AV = lambda s: A_["open"][KR] * mf(s)
    av = AV(t)
    nr = db - av
    x, y, w, h = 230, 300, 430, 600
    q = a * ap(t, t0 + 0.2)
    lev = av / db * h
    g = a * ap(t, T("the amount at risk", -0.1))
    s = y + h - lev
    c.drawPath(cup(x, y, w, h), pt(INK, q * 0.6))
    c.save()
    c.clipPath(cup(x, y, w, h), True)
    hatch(c, x, y, w, s - y, PURPLE, g)
    c.restore()
    liquid(c, x, y, w, h, lev, t, q)
    c.drawPath(cup(x, y, w, h), pt(SOFT, q * 0.85, 5, True))
    line(c, x - 60, y, x + w + 60, y, BLUE, q, 5, [18, 14])
    txt(c, "Death benefit $500,000", x - 60, y - 22, "s", 30, BLUE, q)
    brace(c, x + w + 36, y + 8, s - 4, PURPLE, g, 4)
    txt(c, "Amount at risk", x + w + 60, (y + s) / 2 + 6, "s", 32, PURPLE, g)
    txt(c, "Account", x + w + 60, s + 30, "s", 32, TEAL, q)
    txt(c, usd(av), x + w + 60, s + 68, "r", 28, TEAL, q)
    f = a * ap(t, w0 + 0.3)
    txt(c, "funds down 30%", x + w / 2, s + 60, "s", 34, WHITE, f, 0.5)
    X, wd = 1060, 764
    txt(c, "Example policy at age 65", X, 262, "r", 32, MUTED, q)
    a0, a1 = h0 - 0.3, EN["risk"] + 0.55
    rows = (
        ("Amount at risk", usd(nr), lambda s: db - AV(s), PURPLE, T("the amount at risk", -0.1), 2e5, 4e5),
        ("× monthly rate per $1,000", usd(r, 4), lambda s: r, RED, T("is a rate"), 0, 2 * r),
        (
            "= cost of insurance a month",
            usd(nr * r / 1000, 2),
            lambda s: (db - AV(s)) * r / 1000,
            WHITE,
            T("the gap"),
            200 * r,
            400 * r,
        ),
    )
    for k, (n, v, fn, col, tt, lo, hi) in enumerate(rows):
        f = a * ap(t, tt)
        yy = 300 + k * 206
        card(c, X, yy, wd, 182, col, f, 16)
        txt(c, n, X + 30, yy + 54, "r", 28, SOFT, f)
        txt(c, v, X + 30, yy + 126, "b", 58, col, f)
        X2 = lambda s: X + 440 + P(s, a0, a1) * 290
        Y2 = lambda v: yy + 150 - (v - lo) / (hi - lo) * 112
        m = min(t, a1)
        L = (
            [(X2(lerp(a0, m, j / 60)), Y2(fn(lerp(a0, m, j / 60)))) for j in range(61)]
            if t > a0
            else [(X2(a0), Y2(fn(a0)))] * 2
        )
        poly(c, L, col, f, 5)
        circ(c, *L[-1], 8, col, f)
    txt(c, "The rate climbs with age; the swing in the funds is an example", X, 944, "r", 23, MUTED, a * ap(t, h0))


def s_options(c, t, a, t0):
    T = lambda w, d=0: at("options", w, d)
    head(c, t, a, t0, "How it works", "Two death benefits")
    ta, tb, tm, tc, tr = T("Option A", -0.1), T("Option B", -0.1), T("so it moves"), T("And if"), T("a tax rule")
    FA, KP = 0.5, 1.16
    path = lambda u: 0.07 + 0.5 * u**1.25 + 0.048 * wig(u * 1.5) * (0.35 + u)
    for k, (x0, n, l, tt) in enumerate(
        ((96, "Option A", "stays level", ta), (1000, "Option B", "face amount plus account", tb))
    ):
        f = a * ap(t, tt) * (1 - 0.6 * k * P(t, tc, tc + 0.5))
        w, Y0 = 824, 900
        S = 500
        Y = lambda v: Y0 - v * S
        X = lambda u: x0 + 40 + u * 560
        card(c, x0, 230, w, 716, LINE, f, 20)
        txt(c, n, x0 + 40, 296, "b", 46, WHITE, f)
        txt(c, l, x0 + 40 + tw(n, "b", 46) + 24, 296, "r", 30, SOFT, f)
        p = 0.72 * io(P(t, tt + 0.1, T("Option B", -0.2) if k == 0 else tm + 1.0)) + (
            0.28 * io(P(t, tc + 0.2, T("so the policy"))) if k == 0 else 0.28 * io(P(t, tm + 1.0, tc + 0.8))
        )
        n_ = max(2, int(p * 140) + 1)
        U = [j / 140 for j in range(n_)]
        V = [path(u) for u in U]
        DBf = lambda v: max(FA, KP * v) if k == 0 else FA + v
        B = [DBf(v) for v in V]
        av, db = V[-1], B[-1]
        Lp = [(X(u), Y(v)) for u, v in zip(U, V)]
        Bp = [(X(u), Y(v)) for u, v in zip(U, B)]
        area(c, Bp, Lp, PURPLE, f * 0.26)
        area(c, Lp, [(z, Y0) for z, _ in Lp], TEAL, f * 0.42)
        line(c, X(0), Y0, X(1), Y0, MUTED, f, 2)
        if k:
            line(c, X(0), Y(FA), X(1), Y(FA), SOFT, f * 0.7, 2.5, [8, 9])
            txt(c, "face", X(0) + 10, Y(FA) + 30, "r", 24, SOFT, f)
        poly(c, Lp, TEAL, f, 5)
        poly(c, Bp, BLUE, f, 6)
        circ(c, *Lp[-1], 9, TEAL, f)
        circ(c, *Bp[-1], 9, BLUE, f)
        gap = max(0, 34 - (Lp[-1][1] - Bp[-1][1])) / 2
        xe = Lp[-1][0] + 24
        txt(c, "Death benefit", xe, Bp[-1][1] + 9 - gap, "s", 27, BLUE, f)
        txt(c, "Account", xe, Lp[-1][1] + 9 + gap, "s", 27, TEAL, f)
        if k == 0:
            e = a * ap(t, tr)
            j = next((i for i, v in enumerate(V) if KP * v > FA), None)
            card(c, x0 + 40, 348, 470, 136, AMBER, e, 14, INK)
            txt(c, "Corridor rule", x0 + 64, 396, "s", 30, AMBER, e)
            txt(c, "The benefit stays above the account", x0 + 64, 430, "r", 25, SOFT, e)
            txt(c, "by a margin set by age", x0 + 64, 462, "r", 25, SOFT, e)
            if j:
                circ(c, *Bp[j], 15, AMBER, e, 4)
                (
                    line(c, Bp[j][0], Bp[j][1] - 18, Bp[j][0], 490, AMBER, e, 2.5)
                    if Bp[j][0] < x0 + 510
                    else line(c, Bp[j][0], Bp[j][1] - 18, x0 + 514, 470, AMBER, e, 2.5)
                )
    txt(c, "Illustration, not model output", 1824, 982, "r", 23, MUTED, a * ap(t, ta), 1)


def s_surrender(c, t, a, t0):
    T = lambda w, d=0: at("surrender", w, d)
    head(c, t, a, t0, "How it works", "Leaving early")
    n = 193
    p = io(P(t, T("In this design", -0.2), EN["surrender"] - 0.3))
    q = a * ap(t, t0 + 0.3)
    K = max(1, int(p * (n - 1)))

    def axes(x0, x1, tops, f, a):
        line(c, x0, 860, x1, 860, MUTED, a, 2)
        for v, l in tops:
            line(c, x0, f(v), x1, f(v), LINE, a, 1.5)
            txt(c, l, x0 - 14, f(v) + 8, "r", 23, MUTED, a, 1)
        for yr in range(0, 17, 2):
            txt(c, str(yr), lerp(x0, x1, yr / 16), 896, "r", 23, MUTED, a, 0.5)
        txt(c, "policy years", x1, 932, "r", 23, MUTED, a, 1)

    f1 = lambda v: 860 - v / 10000 * 460
    X1 = lambda i: 200 + i / 192 * 650
    sc = N_["sc"]
    txt(c, "Surrender charge", 200, 300, "s", 34, RED, q)
    txt(c, "$18 per $1,000 of face, a step less each year", 200, 340, "r", 25, SOFT, q)
    axes(200, 850, ((0, "$0"), (5000, "$5,000"), (10000, "$10,000")), f1, q)
    pts = [(X1(0), f1(sc[0]))]
    for i in range(1, n):
        pts += [(X1(i), f1(sc[i - 1])), (X1(i), f1(sc[i]))]
    k = 2 * K
    area(c, pts, [(x, 860) for x, _ in pts], RED, q * 0.16)
    area(c, pts[: k + 1], [(x, 860) for x, _ in pts[: k + 1]], RED, q * 0.5)
    poly(c, pts, RED, q, 5)
    circ(c, *pts[k], 10, WHITE, q)
    txt(c, usd(sc[K]), pts[k][0] + 16, pts[k][1] - 20, "b", 32, WHITE, q)
    f = lambda v: 860 - v / 80000 * 500
    X = lambda i: 1080 + i / 192 * 744
    av, pay = N_["av"], N_["surr_paid"]
    txt(c, "What the owner would receive", 1080, 300, "s", 34, WHITE, q)
    axes(1080, 1824, ((0, "$0"), (20000, "$20k"), (40000, "$40k"), (60000, "$60k"), (80000, "$80k")), f, q)
    A = [(X(i), f(av[i])) for i in range(n)]
    C = [(X(i), f(pay[i])) for i in range(n)]
    area(c, A, C, RED, q * 0.55)
    poly(c, A, TEAL, q, 5)
    poly(c, C, WHITE, q, 5)
    circ(c, *A[K], 9, TEAL, q)
    circ(c, *C[K], 9, WHITE, q)
    txt(c, "Account", X(98), f(av[98]) - 30, "s", 28, TEAL, q, 1)
    txt(c, "Account less the charge", X(92), f(pay[92]) + 48, "s", 28, WHITE, q)
    txt(c, "New Option B policy, $500 a month, funds at 6% before charges", 1080, 340, "r", 24, SOFT, q)


CSVS = [
    "model_point_table",
    "scenario_table",
    "subaccount_table",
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
    head(c, t, a, t0, "The model", "VUL_US_S")
    sp, da, one, pj, mo = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("and one of"),
        T("Projection takes", -0.1),
        T("and projects"),
    )
    f = a * ap(t, T("is built"))
    pill(c, 480, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.05) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.07, da + 0.5 + i * 0.07))
        y = 238 + i * 71
        h = P(t, one, one + 0.35) * (i == 1)
        card(c, 96, y, 380, 58, mix(LINE, LIME, h), f, 10, mix(INK, LIME, 0.16 * h))
        txt(c, n + ".csv", 118, y + 38, "m", 23, mix(SOFT, WHITE, h), f)
        pipe(
            c,
            [(478, y + 29), (560, y + 29), (640, 578)],
            t + i * 0.13,
            AMBER if h < 0.5 else LIME,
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
    txt(c, "market returns, by fund and month", 610, 317, "s", 25, LIME, a * ap(t, one))
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(910, 578), (1030, 578)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1030, 478, 300, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1180, 562, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1180, 616, "m", 27, TEAL, f * h, 0.5)
    for i, (l1, l2) in enumerate(
        (
            ("Option A", "2 years in force, first month pinned"),
            ("Option A", "2 years in force, all rates from tables"),
            ("Option B", "new policy"),
            ("Option A", "10 years in force, with a loan"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 238 + i * 179
        pipe(c, [(1330, 578), (1385, 578), (1385, y + 80), (1440, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1440, y, 384, 160, TEAL, f, 16)
        txt(c, f"Projection[{i + 1}]", 1464, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1800, y + 42, "s", 23, TEAL, f, 1)
        txt(c, l2, 1464, y + 78, "r", 19.5, SOFT, f)
        N = 24
        k = P(t, mo, mo + 2.0) * N
        for j in range(N):
            rect(c, 1464 + j * 14.1, y + 108, 10, 24, mix(LINE, TEAL, clamp(k - j)), f, 3)


E1, B1 = MO["1"], MO["2"]
STEP = [
    ("premium_pp(0)", "the planned premium for the month", A_["gp"][0], AMBER, "month", "A premium"),
    (
        "prem_to_av_pp(0)",
        "less the 4% load, split 60/40 between the funds",
        A_["np"][0],
        AMBER,
        "month",
        "adds four hundred",
    ),
    ("db_pp(0)", "Option A: the face amount", A_["db"][0], BLUE, "month", "The death benefit"),
    (
        "net_amt_at_risk(0)",
        "death benefit less the 50,480.00 in the account",
        A_["naar"][0],
        PURPLE,
        "month",
        "and the amount at risk",
    ),
    (
        "mth_deduction_pp(0)",
        f"{A_['fee'][0]:.2f} of fees + {A_['coi'][0]:.2f} cost of insurance",
        A_["md"][0],
        RED,
        "month",
        "The monthly deduction",
    ),
    ("inv_income_pp(0)", "the funds’ return, after fund charges", A_["inv"][0], LIME, "market", "Then the markets"),
    ("av_pp(0)", "the closing balance, both funds together", A_["av"][0], TEAL, "market", "and the account closes"),
]


def s_month(c, t, a, t0):
    T = lambda l, w, d=0: at(l, w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[2], t = 0", 1824, 96, "m", 27, MUTED, a * ap(t, T("month", "Take a")), 1)
    on = [T(s[4], s[5], -0.1) for s in STEP]
    cur = sum(t >= v for v in on) - 1
    for i, (n, l, val, col, _, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        if i == 5:
            h2 = P(t, T("market", "Fund charges"), T("market", "Fund charges", 0.3))
            hv = h2
        else:
            hv = h
        card(c, 96, y, 980, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        txt(c, f"{val:,.2f}", 1050, y + 60, "b", 42, col, f * hv, 1)
    te, tb, tf_ = T("market", "equities"), T("market", "and bonds"), T("market", "Fund charges")
    y, hh, w = 400, 420, 250
    k = hh / 42000
    q = a * ap(t, T("month", "in two funds", -1.4))
    q0 = a * ap(t, t0 + 0.4)
    for x, n, d, col, tm in ((1190, "Equity fund", E1, TEAL, te), (1550, "Bond fund", B1, BOND, tb)):
        g = d["BEF_INV"] * (1 + d["gross"])
        v = d["BEF_PREM"]
        ev = (
            (on[1], d["BEF_FEE"] - d["BEF_PREM"], AMBER),
            (on[4] + 0.2, -d["md"], RED),
            (tm, g - d["BEF_INV"], LIME),
            (tf_, d["close"] - g, RED),
        )
        for s, dv, _ in ev:
            v += dv * io(P(t, s, s + 1.0))
        tank(c, x, y, w, hh, v * k * io(P(t, T("month", "with fifty"), T("month", "in two funds", 0.3))), t, q0, col)
        txt(c, n, x + w / 2, 870, "s", 30, WHITE, q0, 0.5)
        txt(c, usd(v, 2), x + w / 2, 920, "b", 40, WHITE, q, 0.5)
        f = a * P(t, on[0], on[0] + 0.3) * (1 - P(t, on[1] + 1.3, on[1] + 1.7))
        pipe(c, [(1495, 262), (x + w / 2, 262), (x + w / 2, y + hh - v * k)], t, AMBER, f, 5, 0.6, 8)
        f = a * P(t, on[4], on[4] + 0.3) * (1 - P(t, on[4] + 2.2, on[4] + 2.6))
        pipe(c, [(x + w / 2, y + hh - v * k + 20), (x + w / 2, 300)], t, RED, f, 4, 0.7, 8)
        for s, dv, cl in ev:  # the change, as a chip over the liquid
            e = a * ap(t, s, 0.3) * (1 - P(t, s + 1.9 if s != tf_ else s + 2.6, s + 2.3 if s != tf_ else s + 3.0))
            l = f"{'+' if dv > 0 else '−'}{abs(dv):,.2f}"
            z = tw(l, "b", 34)
            cy = y + hh / 2 + 70
            rect(c, x + w / 2 - z / 2 - 20, cy - 42, z + 40, 60, INK, e * 0.92, 14)
            txt(c, l, x + w / 2, cy, "b", 34, RED if dv < 0 else cl, e, 0.5)
        e = a * ap(t, tm)
        up = d["gross"] > 0
        txt(
            c,
            f"market {'+' if up else '−'}{abs(d['gross']) * 100:.1f}%",
            x + w / 2,
            372,
            "s",
            32,
            LIME if up else RED,
            e,
            0.5,
        )


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    d, N = A_, A_["n"]
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    s0, s1 = T("So each month", 0.2), T("one hundred and twenty-one", 0.4)
    s = (N - 8) * io(P(t, s0, s1)) ** 1.7
    RH, Y = 78, 308
    last = min(N - 1, int(s) + 7) if t > s0 else 0
    cols = [
        ("t", 176, WHITE),
        ("age", 264, SOFT),
        ("opening", 480, SOFT),
        ("net premium", 670, AMBER),
        ("deduction", 830, RED),
        ("fund growth", 1010, LIME),
        ("closing", 1220, TEAL),
    ]
    card(c, 96, 226, 1150, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1230, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1150, 630))
    for i in range(max(0, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.4) if i == 0 else ap(t, T("opens the next") - 0.5 + min(i - 1, 5) * 0.4))
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1134, RH, (28, 44, 70), vis * 0.5, 8)
        for (n, x, col), v in zip(
            cols,
            (
                f"{i:,}",
                str(AGE0 + i // 12),
                f"{d['open'][i]:,.2f}",
                f"{d['np'][i]:,.2f}",
                f"−{d['md'][i]:,.2f}" if d["md"][i] else "0.00",
                f"{d['inv'][i]:,.2f}",
                f"{d['av'][i]:,.2f}",
            ),
        ):
            txt(c, v, x, y + 4, "M" if n == "closing" else "m", 24, col, vis, 1)
    for i in range(3):  # the closing balance of row i becomes the opening balance of row i + 1
        e = P(t, T("opens the next", -0.3 + i * 0.4), T("opens the next", 0.3 + i * 0.4))
        y = Y + (i - s) * RH + 52
        if y > 200:
            poly(
                c,
                [(1226, y - 4), (1234, y - 4), (1234, y + 24), (495, y + 24), (495, y + RH - 4), (488, y + RH - 4)],
                TEAL,
                a * 0.9,
                3,
                e,
            )
    c.restore()
    X = lambda i: 1390 + i / (N - 1) * 434
    mx = 4e6
    F_ = lambda v: 850 - v / mx * 400
    e = a * ap(t, s0 - 0.3)
    txt(c, f"{last + 1:,}", 1824, 330, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, e, 1)
    line(c, 1390, 850, 1824, 850, MUTED, e, 2)
    for v in (1, 2, 3, 4):
        line(c, 1390, F_(v * 1e6), 1824, F_(v * 1e6), LINE, e, 1.5)
        txt(c, f"${v}M", 1376, F_(v * 1e6) + 8, "r", 22, MUTED, e, 1)
    for g in (47, 70, 95, 121):
        txt(c, str(g), X((g - AGE0) * 12), 884, "r", 23, MUTED, e, 0.5)
    L = [(X(i), F_(d["av"][i])) for i in list(range(0, last, 12)) + [last]]
    area(c, L, [(x, 850) for x, _ in L], TEAL, e * 0.22)
    poly(c, L, TEAL, e, 5)
    circ(c, *L[-1], 9, TEAL, e)
    txt(c, "age", 1824, 918, "r", 23, MUTED, e, 1)
    txt(c, "Account", 1390, 434, "s", 26, TEAL, e)


def s_pair(c, t, a, t0):
    head(c, t, a, t0, "The results", "One policy, three markets")
    U = lambda w, d=0: at("pair", w, d)
    V = lambda w, d=0: at("dry", w, d)
    DRY, N = M2["short"], 577
    PK = max(range(N), key=lambda i: M2["av"][i])
    i6 = (N - 1) * io(P(t, U("At six", 0.2), U("and lifts", 1.4)))
    i4 = (N - 1) * io(P(t, U("At four", 0.1), EN["pair"] + 0.5))
    p1, p2, p3 = V("The account peaks", -0.2), V("seventy-four", 0.2), V("it runs", 0.2)
    i2 = (PK * 0.72) * io(P(t, V("At two", 0.3), p1)) + PK * 0.28 * io(P(t, p1, p2)) + (DRY - PK) * io(P(t, p2, p3))
    ser = ((A_, i6, TEAL), (M4, i4, WHITE), (M2, i2, PINK))

    def chart(x0, x1, y0, y1, M, title, ticks, key, a):
        X = lambda i: x0 + i / (N - 1) * (x1 - x0)
        Y = lambda v: y1 - v / M * (y1 - y0)
        txt(c, title, x0, y0 - 26, "s", 30, WHITE, a)
        for v, l in ticks:
            line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, a, 1.5 if v else 2)
            txt(c, l, x0 - 12, Y(v) + 8, "r", 22, MUTED, a, 1)
        for g in range(50, 96, 10):
            txt(c, str(g), X((g - AGE0) * 12), y1 + 32, "r", 22, MUTED, a, 0.5)
        for d, k, cl in ser:
            if k > 0:
                L = [(X(i), Y(max(0, d[key][i]))) for i in list(range(0, int(k), 6)) + [int(k)]]
                poly(c, L, cl, a, 6)
                circ(c, *L[-1], 9, cl, a)
        return X, Y

    q = a * ap(t, t0 + 0.4)
    w = 1020
    for s, col, tt in (
        ("6% a year", TEAL, U("At six", -0.1)),
        ("4%", WHITE, U("At four", -0.1)),
        ("2%", PINK, V("At two", -0.1)),
    ):
        w += pill(c, 1180 + w - 1020, 60, s, col, a * ap(t, tt)) + 16
    txt(c, "Male 47, $500,000 face, $500 a month, Option A", 1180, 154, "r", 26, SOFT, a * ap(t, U("Same person")))
    X, Y = chart(
        200,
        1040,
        300,
        870,
        1.1e6,
        "Account",
        ((0, "$0"), (250000, "$250k"), (500000, "$500k"), (750000, "$750k"), (1e6, "$1M")),
        "av",
        q,
    )
    k = int(i6)
    f = a * ap(t, U("the account outgrows", -0.4))
    L = [(X(i), Y(A_["db"][i])) for i in list(range(0, k, 6)) + [k]]
    line(c, X(0), Y(5e5), X(N - 1), Y(5e5), BLUE, f * 0.55, 3, [12, 10])
    if k > 0:
        poly(c, L, BLUE, f, 5, 1, [16, 9])
    e = a * ap(t, U("and lifts"))
    txt(c, "Death benefit at 6%", X(396), Y(620000), "s", 26, BLUE, e, 1)
    txt(c, "Face amount $500,000", X(6), Y(518000), "r", 24, BLUE, f)
    chart(1180, 1824, 260, 500, 500000, "Amount at risk", ((0, "$0"), (250000, "$250k"), (500000, "$500k")), "naar", q)
    chart(
        1180,
        1824,
        640,
        870,
        4000,
        "Cost of insurance a month",
        ((0, "$0"), (2000, "$2,000"), (4000, "$4,000")),
        "coi",
        q,
    )
    txt(c, "attained age", 1040, 940, "r", 22, MUTED, q, 1)
    txt(c, "attained age", 1824, 940, "r", 22, MUTED, q, 1)
    txt(
        c,
        "Returns are gross, before fund charges. 6% is the uslib scenario; 4% and 2% were added for this video.",
        200,
        976,
        "r",
        22,
        MUTED,
        q,
    )
    e = a * ap(t, V("seventy-four"))
    circ(c, X(PK), Y(M2["av"][PK]), 16, WHITE, e, 4)
    txt(c, f"peaks at {AGE0 + PK // 12}: {usd(M2['av'][PK])}", X(PK) - 60, Y(28000), "s", 26, PINK, e, 0.5)
    e = a * ap(t, V("it runs"))
    circ(c, X(DRY), Y(0), 16, RED, e, 5)
    txt(c, f"dry at {AGE0 + DRY // 12}", X(DRY) + 20, Y(0) - 26, "s", 27, RED, e, 0.5)
    e = a * ap(t, V("The model"))
    rect(c, 230, 330, 500, 118, INK, e, 14)
    rect(c, 230, 330, 500, 118, RED, e, 14, 2.5)
    txt(c, f"is_shortfall({DRY}) = True", 254, 376, "M", 25, WHITE, e)
    txt(c, "Flagged only: no grace period or lapse", 254, 420, "r", 23, SOFT, e)


NY = 62
yr = lambda s: [sum(s[i * 12 : i * 12 + 12]) for i in range(NY)]
GR = {k: yr(v) for k, v in A_["cf_"].items() if k != "pols_if"}
GP = [sum(A_["gp"][i * 12 : i * 12 + 12]) for i in range(NY)]
NT = {k: yr(v) for k, v in A_["net_"].items()}
BW, CX = 26, 212


def ybars(c, a, Z, K, ticks, note):
    line(c, CX, Z, CX + NY * BW, Z, MUTED, a, 2)
    for v in ticks:
        line(c, CX, Z - v * K, CX + NY * BW, Z - v * K, LINE, a, 1.2)
        txt(c, f"{'−' if v < 0 else ''}${abs(v):,}", CX - 14, Z - v * K + 8, "r", 22, MUTED, a, 1)
    for y_ in (1, 10, 20, 30, 40, 50, 60):
        txt(c, str(y_), CX + (y_ - 0.5) * BW, 938, "r", 23, MUTED, a, 0.5)
    txt(c, "projection year", CX + NY * BW, 970, "r", 22, MUTED, a, 1)
    txt(c, note, CX, 970, "r", 22, MUTED, a)


def key(c, x, y, l, col, e, bar=True):
    rect(c, x, y - 20, 22, 22, col, e, 5) if bar else line(c, x - 8, y - 9, x + 24, y - 9, col, e, 4)
    txt(c, l, x + 34, y, "s", 26, WHITE, e)
    return x + 34 + tw(l, "s", 26) + 32


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The cash flows")
    X = lambda i: CX + i * BW
    q = a * ap(t, t0 + 0.2)
    e = io(P(t, T("the chance"), T("after deaths", 1.6)))
    I = lambda v: 372 - v * 130
    line(c, CX, 372, X(NY), 372, MUTED, q, 2)
    txt(c, "100%", CX - 14, 250, "r", 22, MUTED, q, 1)
    txt(c, "0%", CX - 14, 380, "r", 22, MUTED, q, 1)
    L = [(X(i), I(A_["pif"][i * 12])) for i in range(NY + 1)]
    n = max(1, int(e * NY)) + 1
    if e > 0:
        area(c, L[:n], [(x, 372) for x, _ in L[:n]], WHITE, q * 0.14)
        poly(c, L, WHITE, q, 5, e)
    txt(c, "Chance the policy is still in force", X(13), 262, "s", 28, WHITE, a * ap(t, T("the chance")))
    K, Z = 0.0262, 640
    f = a * ap(t, t0 + 0.3)
    ybars(
        c,
        f,
        Z,
        K,
        (6000, 3000, -3000, -6000, -9000),
        "Projection[2], expected amounts per year for one policy, undiscounted",
    )
    t1, t2, t3, t4 = T("premiums in"), T("claims,"), T("surrenders,"), T("and expenses")
    g = lambda s, i: out(P(t, s + i * 0.012, s + i * 0.012 + 0.5))
    for i in range(NY):
        x = X(i) + 3
        w = BW - 6
        h = (
            lerp(GP[i], GR["premiums"][i], io(P(e * (NY + 6), i, i + 6)))
            * K
            * out(P(t, t0 + 0.3 + i * 0.01, t0 + 0.8 + i * 0.01))
        )
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        y = Z
        for v, col, s in (
            (GR["claims_death"][i], PURPLE, t2),
            (GR["claims_lapse"][i], TEAL, t3),
            (GR["expenses"][i] + GR["premium_taxes"][i], MUTED, t4),
        ):
            v = v * K * g(s, i)
            rect(c, x, y + (1 if y > Z else 0), w, max(0, v - 1), col, a, 2)
            y += v
    x = 720
    for l, col, s in (
        ("Premiums", AMBER, t0 + 0.5),
        ("Death claims", PURPLE, t2),
        ("Surrenders", TEAL, t3),
        ("Expenses, premium tax", MUTED, t4),
    ):
        x = key(c, x, 456, l, col, a * ap(t, s))


def s_net(c, t, a, t0):
    T = lambda w, d=0: at("net", w, d)
    head(c, t, a, t0, "The results", "The insurer’s own view")
    q = a * ap(t, t0 + 0.2)
    n = A_["net_"]
    G, IN = sum(n["claim_gross"]) + sum(n["surr_outgo"]), sum(n["claim_net"])
    AC = G - IN
    W_ = 1612
    e = io(P(t, T("comes out of"), T("the account itself", 0.5)))
    txt(c, "Death claims and surrenders, over the whole projection", CX, 254, "s", 28, WHITE, q)
    rect(c, CX, 276, W_, 66, SOFT, q * (1 - e), 10)
    rect(c, CX, 276, W_ * AC / G - 3, 66, TEAL, q * e, 10)
    rect(c, CX + W_ * AC / G + 3, 276, W_ * IN / G - 3, 66, PURPLE, q * e, 10)
    txt(c, f"{AC / G:.0%} paid from the account", CX + 24, 320, "s", 29, INK, q * e)
    txt(c, f"{IN / G:.0%} paid by the insurer", CX + W_, 384, "s", 27, PURPLE, q * e, 1)
    tc, tr, tx = T("the charges"), T("against"), T("and its expenses")
    K, Z = 0.08, 696
    f = a * ap(t, T("So the model"))
    ybars(
        c,
        f,
        Z,
        K,
        (2000, 1000, -1000, -2000),
        "Projection[2].result_net(), expected amounts per year for one policy, undiscounted",
    )
    g = lambda s, i: out(P(t, s + i * 0.012, s + i * 0.012 + 0.5))
    for i in range(NY):
        x = CX + i * BW + 3
        w = BW - 6
        y = Z
        for k_, col, s in (
            ("md_income", RED, tc),
            ("me_income", PEACH, tc + 0.3),
            ("load_income", AMBER, tc + 0.6),
            ("sc_income", SOFT, tc + 0.8),
        ):
            v = NT[k_][i] * K * g(s, i)
            rect(c, x, y - v, w, max(0, v - 1), col, a, 2)
            y -= v
        y = Z
        for k_, col, s in (("claim_net", PURPLE, tr), ("expense", MUTED, tx)):
            v = NT[k_][i] * K * g(s, i)
            rect(c, x, y + 1, w, max(0, v - 1), col, a, 2)
            y += v
    e = a * ap(t, tx + 0.6)
    poly(
        c,
        [(CX + (i + 0.5) * BW, Z - NT["net_cf_ga"][i] * K) for i in range(NY)],
        WHITE,
        e,
        4,
        io(P(t, tx + 0.6, tx + 1.4)),
    )
    x = CX
    for l, col, s in (
        ("Monthly deductions", RED, tc),
        ("Risk charge", PEACH, tc + 0.3),
        ("Loads", AMBER, tc + 0.6),
        ("Surrender charges", SOFT, tc + 0.8),
        ("Amount at risk", PURPLE, tr),
        ("Expenses", MUTED, tx),
    ):
        x = key(c, x, 452, l, col, a * ap(t, s))
    key(c, x + 8, 452, "Net", WHITE, e, False)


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
            ("VUL_US_S", "the model", "the model"),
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
    txt(c, "uslib/products/variable_ul", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "surrender"), ("The model", "model", "repeat"), ("The results", "pair", "net")],
)
