"""Indexed Universal Life explainer: the product, and the IUL_US_S model of uslib."""

import math

import skia

from videokit import *

film = Film(__file__)
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal account, red charges, lime interest credited, blue death benefit, purple amount at risk, pink the stock index.
D = film.data
A_, FX, M4, BP = (
    D["1"],
    D["3"],
    D["4"],
    D["b"],
)  # model point 1; 3, all in the fixed account; 4, monthly premiums; and 1 again on a bumpy index
# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
RET, CRD = [
    [p[k][12 * y] for y in range(1, 41)] for k in ("ret", "rate") for p in (BP,)
]  # the bumpy index: change and credit of each year


def s_title(c, t, a, t0):
    q = ap(t, 0.3, 0.8)
    x, y, w, h = 1240, 330, 440, 560
    c.drawPath(cup(x, y, w, h), pt(INK, a * q * 0.6))
    lev = 300 * io(P(t, 0.8, 5.2))
    hatch(c, x, y, w, h - lev, PURPLE, a * q * P(t, 1.0, 2.0))
    liquid(c, x, y, w, h, lev, t, a * q)
    c.drawPath(cup(x, y, w, h), pt(SOFT, a * q * 0.85, 5, True))
    line(c, x - 50, y, x + w + 50, y, BLUE, a * ap(t, 0.9), 5, [18, 14])
    e = poly(c, [(1040 + i / 24 * 800, 290 - v * 300) for i, v in enumerate(JAG)], PINK, a * q, 7, io(P(t, 0.9, 5.4)))
    if e:
        circ(c, *e, 13, PINK, a * q)
    for i, l in enumerate(("Indexed", "Universal", "Life")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, l, 96, 360 + i * 158 + 30 * (1 - v), "b", 160, WHITE, a * v)
    v = ap(t, at("title", "Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 780 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, at("title", "how lifelib"))
    txt(c, "uslib · IUL_US_S", 104, 860 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_base(c, t, a, t0):
    T = lambda w, d=0: at("base", w, d)
    head(c, t, a, t0, "What it is", "Universal life, with one change")
    pr, ch, db, wc, de, fo = (
        T("Flexible"),
        T("charges come"),
        T("and the account"),
        T("What changes"),
        T("Instead"),
        T("it follows"),
    )
    x, y, w, h = 400, 400, 330, 510
    q = a * ap(t, t0 + 0.2)
    lev = 115 + 150 * io(P(t, pr, ch + 0.5)) - 40 * io(P(t, ch + 0.5, ch + 2)) + 45 * io(P(t, wc, fo + 3))
    f = a * ap(t, pr)
    pipe(c, [(300, 306), (x + w / 2, 306), (x + w / 2, y + h - lev)], t, AMBER, f, 8, 0.4)
    card(c, 96, 256, 206, 100, AMBER, f)
    txt(c, "Premiums", 199, 317, "s", 32, WHITE, f, 0.5)
    e = a * ap(t, db)
    tank(c, x, y, w, h, 0, t, q)
    hatch(c, x + 3, y, w - 6, h - lev, PURPLE, e * 0.6)
    liquid(c, x, y, w, h, lev, t, q)
    txt(c, "Account", x + w / 2, y + h - 34, "b", 40, WHITE, q, 0.5)
    f = a * ap(t, ch)
    pipe(c, [(x - 3, y + h - 60), (304, y + h - 60)], t, RED, f, 3, 0.7)
    card(c, 96, y + h - 110, 206, 100, RED, f)
    txt(c, "Charges", 199, y + h - 49, "s", 32, WHITE, f, 0.5)
    line(c, x - 40, y, x + w + 40, y, BLUE, e, 5, [18, 14])
    txt(c, "Death benefit", x + w / 2 + 26, y - 22, "s", 30, BLUE, e)
    X, W_ = 960, 864
    f = a * ap(t, wc)
    txt(c, "How the interest is set", X, 306, "s", 36, LIME, f)
    dim = 1 - 0.5 * P(t, fo, fo + 0.5)
    f = a * ap(t, de)
    card(c, X, 340, W_, 250, LINE, f * dim, 18)
    txt(c, "Universal life", X + 34, 400, "s", 34, WHITE, f * dim)
    txt(c, "a rate the insurer declares", X + 34, 442, "r", 27, SOFT, f * dim)
    line(c, X + 440, 540, X + 830, 540, LINE, f * dim, 2)
    poly(c, [(X + 440, 440), (X + 830, 440)], LIME, f * dim, 6, io(P(t, de, de + 1.2)))
    f = a * ap(t, fo)
    card(c, X, 620, W_, 290, PINK, f, 18)
    txt(c, "Indexed universal life", X + 34, 684, "s", 34, WHITE, f)
    txt(c, "follows a stock index", X + 34, 726, "r", 27, SOFT, f)
    line(c, X + 440, 870, X + 830, 870, LINE, f, 2)
    e = poly(
        c, [(X + 440 + i / 24 * 390, 850 - v * 280) for i, v in enumerate(JAG)], PINK, f, 6, io(P(t, fo, fo + 1.9))
    )
    if e:
        circ(c, *e, 10, PINK, f)


WIG = [0, 0.9, -0.4, 1.3, 0.3, 1.8, 0.7, -0.6, 0.8, 1.9, 0.6, -0.5, 0]


def s_credit(c, t, a, t0):
    T = lambda w, d=0: at("credit", w, d)
    head(c, t, a, t0, "How it works", "Following the index")
    txt(c, "S&P 500 price index, dividends not included", 1824, 170, "r", 28, PINK, a * ap(t, T("The index", 0.4)), 1)
    K, Z = 15.0, 630
    for i, (r, cr, tt, tc, l1, l2) in enumerate(
        (
            (0.06, D["credit"]["0.06"], T("measured from"), T("the account is"), "Index up 6%", "credited in full"),
            (0.12, D["credit"]["0.12"], T("If it rises twelve"), T("a cap"), "Index up 12%", "stopped by the cap"),
            (-0.15, D["credit"]["-0.15"], T("And if it falls"), T("a floor"), "Index down 15%", "held by the floor"),
        )
    ):
        x = 96 + i * 588
        f = a * lerp(0.35, 1, ap(t, tt)) * ap(t, t0 + 0.3 + i * 0.1)
        card(c, x, 232, 552, 710, mix(LINE, LIME, 0.8 * P(t, tc, tc + 0.4)), f, 20)
        txt(c, l1, x + 36, 296, "b", 40, WHITE, f * (ap(t, T("If it rises six")) if i == 0 else 1))
        line(c, x + 36, Z, x + 516, Z, MUTED, f, 2)
        txt(c, "0%", x + 516, Z + 34, "r", 24, MUTED, f, 1)
        g = f * (ap(t, T("a cap")) if i == 1 else 0.5 * ap(t, T("a cap")))
        line(c, x + 36, Z - 10 * K, x + 516, Z - 10 * K, SOFT, g, 3, [12, 10])
        txt(c, "cap 10%", x + 516, Z - 10 * K - 14, "s", 26, SOFT, g, 1)
        if i == 2:
            g = f * ap(t, tc)
            line(c, x + 36, Z, x + 516, Z, SOFT, g, 4)
            txt(c, "floor 0%", x + 516, Z - 16, "s", 26, SOFT, g, 1)
        p = io(P(t, tt + 0.2, tt + (2.6 if i == 0 else 1.4)))
        L = [(x + 56 + j / 12 * 260, Z - (r * 100 * j / 12 + WIG[j] * 1.3) * K) for j in range(13)]
        circ(c, *L[0], 9, PINK, f)
        e = poly(c, L, PINK, f, 6, p)
        if e:
            circ(c, *e, 11, PINK, f * P(p, 0.98, 1))
            txt(
                c,
                f"{'+' if r > 0 else '−'}{abs(r) * 100:.0f}%",
                L[-1][0] + (10 if r > 0 else 76),
                L[-1][1] + (-24 if r > 0 else 6),
                "b",
                36,
                PINK,
                a * (ap(t, T("rises six")) if i == 0 else P(p, 0.9, 1)),
                0.5,
            )
        e = out(P(t, tc, tc + 0.7))
        rect(c, x + 384, Z - cr * 100 * K * e, 100, cr * 100 * K * e, LIME, a, 4)
        txt(c, "start", x + 36, 912, "r", 25, SOFT, f)
        txt(c, "one year later", x + 316, 912, "r", 25, SOFT, f, 0.5)
        e = a * ap(t, tc + 0.2)
        txt(c, f"{cr * 100:.0f}%", x + 516, 306, "b", 60, LIME, e, 1)
        txt(c, l2, x + 36, 340, "r", 28, SOFT, e)


def s_cap(c, t, a, t0):
    T = lambda w, d=0: at("cap", w, d)
    head(c, t, a, t0, "How it works", "The trade, and the moving cap")
    q = a * ap(t, t0 + 0.2)
    X = lambda v: 560 + v * 20
    Y = lambda v: 590 - v * 14
    mv = T("And the cap", 0.3)
    lo = T("though never")
    cp = lerp(10, 12, io(P(t, mv, mv + 0.8)))
    cp = lerp(cp, 8, io(P(t, mv + 1.4, mv + 2.4)))
    cp = lerp(cp, 2, io(P(t, lo, lo + 1.2)))
    for v in (-20, -10, 10, 20):
        line(c, X(-22), Y(v), X(22), Y(v), LINE, q, 1.4)
        txt(c, f"{'+' if v > 0 else '−'}{abs(v)}%", X(-22) - 14, Y(v) + 8, "r", 24, MUTED, q, 1)
        txt(c, f"{'+' if v > 0 else '−'}{abs(v)}%", X(v), Y(-22) + 36, "r", 24, MUTED, q, 0.5)
    line(c, X(-22), Y(0), X(22), Y(0), MUTED, q, 2)
    txt(c, "0%", X(-22) - 14, Y(0) + 8, "r", 24, MUTED, q, 1)
    txt(c, "0%", X(0), Y(-22) + 36, "r", 24, MUTED, q, 0.5)
    txt(c, "index change over the year", X(22), Y(-22) + 72, "r", 24, MUTED, q, 1)
    g = a * ap(t, T("gives up"))
    area(c, [(X(cp), Y(cp)), (X(22), Y(22))], [(X(cp), Y(cp)), (X(22), Y(cp))], RED, g * 0.3)
    txt(c, "given up", X(21), Y(12.4), "s", 30, RED, g * (1 - P(t, mv, mv + 0.3)), 1)
    g = a * ap(t, T("to be spared"))
    area(c, [(X(-22), Y(0)), (X(0), Y(0))], [(X(-22), Y(-22)), (X(0), Y(0))], TEAL, g * 0.3)
    txt(c, "spared", X(-21), Y(-4.6), "s", 30, TEAL, g)
    poly(c, [(X(-22), Y(-22)), (X(22), Y(22))], PINK, q, 4, 1, [14, 11])
    poly(c, [(X(-22), Y(0)), (X(0), Y(0)), (X(cp), Y(cp)), (X(22), Y(cp))], LIME, q, 8)
    txt(c, "Index", X(-16.5), Y(-19), "s", 30, PINK, q)
    txt(c, "Credit", X(-21), Y(0) - 20, "s", 30, LIME, q)
    X0 = 1190
    rows = (
        ("Cap now", "10.00%", "the insurer can reset it", mv),
        ("Lowest cap", "2.00%", "guaranteed", lo),
        ("Floor", "0%", "guaranteed", T("to be spared")),
    )
    for i, (n, v, l, tt) in enumerate(rows):
        f = a * ap(t, tt if i else t0 + 0.4)
        h = P(t, tt, tt + 0.4) if i != 0 else P(t, mv, mv + 0.4)
        yy = 262 + i * 212
        card(c, X0, yy, 634, 186, mix(LINE, LIME, h), f, 16)
        txt(c, n, X0 + 32, yy + 70, "s", 36, WHITE, f)
        txt(c, l, X0 + 32, yy + 122, "r", 28, SOFT, f)
        txt(c, v, X0 + 602, yy + 116, "b", 64, LIME, f, 1)
    txt(c, "Example policy: each segment keeps its cap for its full year", X0, 924, "r", 21, MUTED, a * ap(t, mv + 0.5))


SEG1 = A_["segtot"][:12]  # model point 1: the first segment, month by month


def s_floor(c, t, a, t0):
    T = lambda w, d=0: at("floor", w, d)
    head(c, t, a, t0, "How it works", "What the floor does not cover")
    q = a * ap(t, t0 + 0.2)
    Y = lambda v: 870 - v / 10000 * 540
    X = lambda i: 210 + i * 82
    tc, ti = T("Charges"), T("So in a year")
    for v in (0, 5000, 10000):
        line(c, 196, Y(v), 1190, Y(v), LINE if v else MUTED, q, 1.5)
        txt(c, usd(v), 180, Y(v) + 8, "r", 24, MUTED, q, 1)
    txt(c, "The first year of the example policy", 196, 282, "s", 32, WHITE, q)
    p = P(t, tc, ti + 0.3) * 11.01
    for i, v in enumerate(SEG1):
        e = out(clamp(p - i + 1))
        rect(c, X(i), Y(v), 62, Y(0) - Y(v), TEAL, q * e * 0.9, 5)
        rect(c, X(i), Y(SEG1[0]), 62, Y(v) - Y(SEG1[0]), RED, q * e * 0.75, 3)
        if i in (0, 3, 6, 9, 11):
            txt(c, str(i + 1), X(i) + 31, 906, "r", 24, MUTED, q, 0.5)
    txt(c, "month", 1190, 940, "r", 23, MUTED, q, 1)
    txt(c, usd(SEG1[0]), X(0), Y(SEG1[0]) - 18, "b", 30, TEAL, q)
    txt(c, "Charges taken so far", X(6), Y(SEG1[0]) - 18, "s", 28, RED, a * ap(t, tc + 1))
    X0 = 1290
    f = a * ap(t, ti)
    card(c, X0, 262, 534, 648, LINE, f, 18)
    txt(c, "If the index falls 15%", X0 + 34, 324, "s", 34, PINK, f)
    for i, (n, v, col, tt) in enumerate(
        (
            ("Put into the index", usd(SEG1[0]), WHITE, ti + 0.3),
            ("Charges in the year", "−" + usd(SEG1[0] - SEG1[-1]), RED, ti + 0.7),
            ("Index credit", "+$0", LIME, ti + 1.1),
            ("Left at the end", usd(SEG1[-1]), TEAL, T("the account can")),
        )
    ):
        g = a * ap(t, tt)
        yy = 410 + i * 126
        txt(c, n, X0 + 34, yy, "r", 28, SOFT, g)
        txt(c, v, X0 + 34, yy + 54, "b", 50, col, g)
        if i == 2:
            line(c, X0 + 34, yy + 78, X0 + 500, yy + 78, MUTED, g, 2)


def s_segments(c, t, a, t0):
    T = lambda w, d=0: at("segments", w, d)
    head(c, t, a, t0, "How it works", "Money joins in segments")
    t1, t2, t3 = T("is swept"), T("with its own"), T("When a segment")
    q = a * ap(t, t0 + 0.2)
    X = lambda m: 560 + m * 52.0
    m = (
        0.02
        + 2.2 * io(P(t, T("Once a month"), t2))
        + 9.7 * io(P(t, t2, t3 - 0.1))
        + 4.2 * io(P(t, t3, EN["segments"] + 0.4))
    )
    IX = BP["ix"][288:313]
    lo, hi = min(IX), max(IX)
    YI = lambda v: 372 - (v - lo) / (hi - lo) * 116
    ix = lambda u: lerp(IX[int(u)], IX[min(24, int(u) + 1)], u - int(u))
    txt(c, "Index", 540, 330, "s", 30, PINK, q, 1)
    L = [(X(i), YI(v)) for i, v in enumerate(IX)]
    poly(c, L, LINE, q, 3)
    L = L[: int(m) + 1] + [(X(m), YI(ix(m)))]
    poly(c, L, PINK, q, 6)
    yy = 412 + (int(m) % 12) * 41 + 15
    pipe(c, [(384, 800), (470, 800), (470, yy), (X(int(m)) - 4, yy)], t, TEAL, a * ap(t, t1), 6, 0.5)
    for k in range(17):
        if m < k:
            continue
        g = k // 12
        r = k % 12
        yy = 412 + r * 41
        e = min(m, k + 12)
        col = TEAL if g == 0 else mix(TEAL, WHITE, 0.25)
        line(c, X(k), YI(IX[k]), X(k), yy, PINK, q * 0.22 * (1 - P(m, k + 12, k + 12.5)), 2)
        circ(c, X(k), YI(IX[k]), 7, PINK, q)
        rect(c, X(k) + 2, yy, min(12, 24.3 - k) * 52 - 5, 31, LINE, q * 0.55, 6)
        rect(c, X(k) + 2, yy, max(0, (e - k) * 52 - 5), 31, col, q * 0.85, 6)
        if m >= k + 12:
            z = P(m, k + 12, k + 12.6)
            rect(c, X(k + 12) - 26, yy - 2, 24, 35, LIME, q * z, 5)
            sparkle(c, X(k + 12) - 14, yy + 15, 34 * math.sin(math.pi * clamp(z)), LIME, q * (1 - z))
            circ(c, X(k + 12), YI(IX[k + 12]), 7, LIME, q)
    line(c, X(m), 250, X(m), 906, WHITE, q * 0.5, 2)
    for k in (0, 6, 12, 18, 24):
        txt(c, str(k), X(k), 936, "r", 24, MUTED, q, 0.5)
    txt(c, "month", X(24) + 16, 966, "r", 23, MUTED, q, 1)
    f = q
    c.drawPath(cup(130, 520, 250, 330), pt(INK, f * 0.6))
    liquid(c, 130, 520, 250, 330, 40 + 190 * (1 - m % 1), t, f)
    c.drawPath(cup(130, 520, 250, 330), pt(SOFT, f * 0.85, 5, True))
    txt(c, "Fixed account", 255, 896, "s", 30, TEAL, f, 0.5)
    pipe(c, [(255, 400), (255, 520)], t, AMBER, f, 3, 0.7, 8)
    txt(c, "Premiums", 255, 384, "s", 30, AMBER, f, 0.5)
    f = a * ap(t, t2, 0.4) * (1 - P(t, t3 - 0.4, t3))
    w = pill(c, 1240, 440, "own starting level", PINK, f, 24)
    f = a * ap(t, T("and its own"), 0.4) * (1 - P(t, t3 - 0.4, t3))
    pill(c, 1240, 504, "own twelve months", TEAL, f, 24)
    pill(c, 700, 836, "credit at maturity", LIME, a * ap(t, T("it earns")), 24) if t > T("it earns") else None


def s_rest(c, t, a, t0):
    T = lambda w, d=0: at("rest", w, d)
    head(c, t, a, t0, "How it works", "The rest is universal life")
    ts = (T("a cost of"), T("a death benefit"), T("and a surrender"))
    for i, (n, col) in enumerate((("Cost of insurance", RED), ("Death benefit", BLUE), ("Surrender charge", RED))):
        x = 96 + i * 588
        f = a * ap(t, t0 + 0.3 + i * 0.1) * lerp(0.35, 1, ap(t, ts[i]))
        card(c, x, 232, 552, 700, mix(LINE, col, P(t, ts[i], ts[i] + 0.4)), f, 20)
        txt(c, n, x + 36, 300, "b", 40, WHITE, f)
    f = a * ap(t, ts[0])
    x, y, w, h = 146, 400, 210, 400
    tank(c, x, y, w, h, 0, t, f)
    hatch(c, x + 3, y, w - 6, 285, PURPLE, f)
    liquid(c, x, y, w, h, 115, t, f)
    line(c, x - 14, y, x + w + 14, y, BLUE, f, 5, [16, 12])
    txt(c, "a rate × the amount at risk", 132, 346, "r", 28, SOFT, f)
    brace(c, x + w + 28, y + 6, y + 282, PURPLE, f, 4)
    wrap(c, ("Amount", "at risk"), x + w + 48, y + 136, "s", 32, PURPLE, f)
    txt(c, "Account", x + w + 48, y + 350, "s", 32, TEAL, f)
    wrap(c, ("The rate climbs with age.",), 132, 880, "r", 28, SOFT, f)
    f = a * ap(t, ts[1])
    txt(c, "two forms to choose from", 720, 346, "r", 28, SOFT, f)
    g = 0.5 + 0.5 * io(P(t, ts[1], ts[2]))
    for j, (n, k) in enumerate((("Option A: level", 0), ("Option B: rising", 1))):
        e = a * ap(t, T("level or") if j == 0 else T("increasing"))
        xx = 726 + j * 252
        ac = 170 * g
        tp = 200 + k * ac
        rect(c, xx, 800 - tp, 196, tp, INK, e * 0.6)
        hatch(c, xx, 800 - tp, 196, tp - ac, PURPLE, e)
        liquid(c, xx, 800 - tp, 196, tp, ac, t, e, r=2)
        rect(c, xx, 800 - tp, 196, tp, BLUE, e, 0, 5)
        txt(c, n, xx + 98, 842, "s", 24, WHITE, e, 0.5)
    txt(c, "A tax rule can push it higher.", 720, 890, "r", 28, SOFT, f)
    f = a * ap(t, ts[2])
    txt(c, "taken if the owner leaves early", 1308, 346, "r", 28, SOFT, f)
    X = lambda i: 1330 + i / 132 * 440
    Y = lambda v: 800 - v / 6250 * 330
    L = [(X(i), Y(v)) for i, v in enumerate(A_["sc"][:133])]
    p = io(P(t, ts[2] + 0.4, EN["rest"] + 0.2))
    k = max(1, int(p * 132))
    area(c, L[: k + 1], [(v, 800) for v, _ in L[: k + 1]], RED, f * 0.4)
    poly(c, L, RED, f, 5, p)
    line(c, 1330, 800, 1770, 800, MUTED, f, 2)
    circ(c, *L[k], 9, WHITE, f)
    txt(c, usd(A_["sc"][k]), L[k][0] + 18, L[k][1] - 16, "b", 34, WHITE, f, 0 if k < 80 else 0.5)
    for yr in (0, 5, 10):
        txt(c, str(yr), X(yr * 12), 838, "r", 25, MUTED, f, 0.5)
    txt(c, "Zero after ten policy years.", 1308, 890, "r", 28, SOFT, f)


CSVS = [
    "model_point_table",
    "coi_rates",
    "corridor_factors",
    "mort_table",
    "class_factor_table",
    "lapse_table",
    "surr_charge_table",
]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "IUL_US_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    f = a * ap(t, T("is built"))
    pill(c, 440, 128, "built with modelx", TEAL, f, 25)
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.09, da + 0.55 + i * 0.09))
        y = 282 + i * 87
        card(c, 96, y, 380, 66, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 42, "m", 23, SOFT, f)
        pipe(
            c,
            [(478, y + 33), (560, y + 33), (640, 578)],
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
    for i, (n, l1, l2) in enumerate(
        (
            (1, "Follows the index", "one premium a year"),
            (3, "Fixed account only", "one premium a year"),
            (4, "Follows the index", "monthly premiums"),
        )
    ):
        s = ap(t, pj + 0.6 + i * 0.3)
        f = a * s
        y = 262 + i * 226
        pipe(c, [(1330, 578), (1390, 578), (1390, y + 98), (1450, y + 98)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1450, y, 374, 196, TEAL, f, 16)
        txt(c, f"Projection[{n}]", 1476, y + 50, "M", 28, WHITE, f)
        txt(c, l1, 1476, y + 90, "s", 25, TEAL, f)
        txt(c, l2, 1476, y + 122, "r", 22, SOFT, f)
        N = 24
        k = P(t, mo, mo + 2.2) * N
        for j in range(N):
            rect(c, 1476 + j * 13.6, y + 148, 9.5, 24, mix(LINE, TEAL, clamp(k - j)), f, 3)


TR = D["1"]["trace"]
STEP = [
    ("prem_to_av_pp(12)", "the yearly premium, less the 5% load", A_["np"][12], AMBER, "The second premium"),
    (
        "index_credit_pp(12)",
        f"6.40% on the {A_['seg11']:,.2f} left in the first segment",
        A_["cr"][12],
        LIME,
        "The first segment",
    ),
    ("db_pp(12)", "Option A: the face amount", A_["db"][12], BLUE, "The death benefit"),
    (
        "net_amt_at_risk(12)",
        f"death benefit ÷ 1.00083, less the {TR['BEF_FEE']:,.2f} in the account",
        A_["naar"][12],
        PURPLE,
        "the amount at risk",
    ),
    (
        "mth_deduction_pp(12)",
        f"85.00 of charges + {A_['coi'][12]:.2f} cost of insurance",
        A_["md"][12],
        RED,
        "The monthly deduction",
    ),
    ("sweep_pp(12)", "all that is left in the fixed account", A_["sw"][12], TEAL, "And what is left"),
    ("av_pp(12)", "the closing balance", A_["av"][12], TEAL, "into a new segment"),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 12", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 940, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 22, SOFT, f)
        txt(c, f"{v:,.2f}", 1012, y + 60, "b", 42, col, f * h, 1)
    q = a * ap(t, t0 + 0.4)
    y, w, hh = 330, 270, 540
    k = hh / 21500
    x1, x2 = 1130, 1530
    r0 = on[1] + 1.7
    cr = A_["cr"][12] * io(P(t, on[1] + 0.5, r0 - 0.2))
    rl = io(P(t, r0, r0 + 1.3))
    sw = io(P(t, on[5] + 0.7, on[5] + 2.5))
    fa = (
        A_["np"][12] * io(P(t, on[0], on[0] + 1.7))
        + (A_["seg11"] + A_["cr"][12]) * rl
        - A_["md"][12] * io(P(t, on[4] + 0.2, on[4] + 1.4))
    )
    fa *= 1 - sw
    sg = (A_["seg11"] + cr) * (1 - rl) + A_["sw"][12] * sw
    f = a * P(t, on[0], on[0] + 0.3) * (1 - P(t, on[0] + 1.7, on[0] + 2.1))
    pipe(c, [(x1 + w / 2, 236), (x1 + w / 2, y + hh - fa * k)], t, AMBER, f, 5, 0.7, 9)
    for x, v, n in ((x1, fa, "Fixed account"), (x2, sg, "Segment")):
        tank(c, x, y, w, hh, v * k, t, q)
        txt(c, n, x + w / 2, y + hh + 44, "s", 30, TEAL, q, 0.5)
        txt(c, usd(v), x + w / 2, y + hh - max(v * k, 0) - 22, "b", 40, WHITE, q * P(v, 100, 900), 0.5)
    rect(c, x2 + 3, y + hh - sg * k, w - 6, cr * k * (1 - rl), LIME, q * (rl < 0.02), 3)
    f = a * P(t, r0, r0 + 0.2) * (1 - P(t, r0 + 1.4, r0 + 1.8))
    pipe(c, [(x2 - 3, y + 440), (x1 + w + 3, y + 440)], t, TEAL, f, 4, 0.9, 9)
    f = a * P(t, on[4], on[4] + 0.3) * (1 - P(t, on[4] + 1.9, on[4] + 2.3))
    pipe(c, [(x1 - 3, y + 480), (x1 - 74, y + 480)], t, RED, f, 3, 0.8, 9)
    f = a * P(t, on[5] + 0.5, on[5] + 0.8) * (1 - P(t, on[5] + 2.6, on[5] + 3))
    pipe(c, [(x1 + w + 3, y + 440), (x2 - 3, y + 440)], t, TEAL, f, 4, 0.9, 9)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    s0, s1 = T("nine hundred", -0.2), T("one hundred and twenty", 0.6)
    s = 10 + 893 * io(P(t, s0, s1)) ** 1.6
    RH, Y = 78, 308
    last = min(911, int(s) + 8)
    cols = [
        ("t", 176, WHITE),
        ("age", 262, SOFT),
        ("opening", 474, SOFT),
        ("net premium", 652, AMBER),
        ("credit", 838, LIME),
        ("deduction", 996, RED),
        ("closing", 1212, TEAL),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(0, int(s) - 1), min(912, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        op = A_["av"][i - 1] if i else 0.0
        if i % 12 == 0:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), q * 0.7, 8)
        for (n, x, col), v in zip(
            cols,
            (
                f"{i:,}",
                str(45 + i // 12),
                f"{op:,.2f}",
                f"{A_['np'][i]:,.2f}",
                f"{A_['cr'][i]:,.2f}",
                f"−{A_['md'][i]:,.2f}",
                f"{A_['av'][i]:,.2f}",
            ),
        ):
            txt(c, v, x, y + 4, "M" if n == "closing" else "m", 24, col, q * (0.35 if v == "0.00" else 1), 1)
    c.restore()
    e = q
    txt(c, f"{last + 1:,}", 1824, 326, "b", 104, WHITE, e, 1)
    txt(c, "months calculated", 1824, 372, "r", 28, MUTED, e, 1)
    X = lambda i: 1400 + i / 911 * 424
    F_ = lambda v: 640 - v / 10.6e6 * 200
    line(c, 1400, 640, 1824, 640, MUTED, e, 2)
    txt(c, "Account", 1400, 420, "s", 26, TEAL, e)
    for v in (5, 10):
        line(c, 1400, F_(v * 1e6), 1824, F_(v * 1e6), LINE, e, 1.5)
        txt(c, f"${v}M", 1388, F_(v * 1e6) + 8, "r", 22, MUTED, e, 1)
    for g in (45, 70, 95, 121):
        txt(c, str(g), X((g - 45) * 12), 672, "r", 23, MUTED, e, 0.5)
    L = [(X(i), F_(A_["av"][i])) for i in list(range(0, last, 12)) + [last]]
    area(c, L, [(x, 640) for x, _ in L], TEAL, e * 0.22)
    poly(c, L, TEAL, e, 5)
    circ(c, *L[-1], 9, TEAL, e)
    for i, (n, l, tt, N) in enumerate(
        (
            ("Projection[1]", "yearly premium", T("With a yearly"), 1),
            ("Projection[4]", "monthly premiums", T("With monthly"), 12),
        )
    ):
        f = a * ap(t, tt)
        y = 706 + i * 118
        card(c, 1300, y, 524, 104, TEAL, f, 14)
        txt(c, n, 1322, y + 40, "M", 23, WHITE, f)
        txt(c, l, 1802, y + 40, "r", 23, SOFT, f, 1)
        for j in range(12):
            rect(
                c,
                1322 + j * 40.3,
                y + 60,
                33,
                24,
                TEAL if j < N * io(P(t, tt + 0.4, tt + 1.8)) or (i == 0 and j == 0) else LINE,
                f,
                5,
            )
    txt(c, "segments running at once", 1300, 964, "r", 22, MUTED, a * ap(t, T("With a yearly")))


def s_pair(c, t, a, t0):
    U = lambda w, d=0: at("pair", w, d)
    V = lambda w, d=0: at("path", w, d)
    v0 = V("But a", -0.3)
    sw = V("so swap", -0.1)
    N = 480
    b = P(t, v0, v0 + 0.5)
    head(c, t, a * (1 - b), t0, "The results", "Fixed account or index")
    head(c, t, a * b, v0 + 0.2, "The results", "A bumpy index")
    k1 = lerp(0, N, io(P(t, U("One stays"), U("By age", -0.1))))
    kb = lerp(0, N, io(P(t, sw + 0.7, V("By eighty-five", -0.1))))
    q = a * ap(t, U("run two", -0.2))
    X = lambda i: 210 + i / N * 760
    Y = lambda v: 870 - v / 1.2e6 * 540
    txt(c, "Account", 210, 300, "s", 30, WHITE, q)
    for v, l in ((0, "$0"), (3e5, "$300k"), (6e5, "$600k"), (9e5, "$900k"), (12e5, "$1.2M")):
        line(c, 210, Y(v), 970, Y(v), LINE if v else MUTED, q, 1.5)
        txt(c, l, 196, Y(v) + 8, "r", 23, MUTED, q, 1)
    for g in range(45, 86, 10):
        txt(c, str(g), X((g - 45) * 12), 904, "r", 23, MUTED, q, 0.5)
    txt(c, "attained age", 970, 940, "r", 22, MUTED, q, 1)
    txt(c, "Male 45, $250,000 face, $10,000 a year planned", 1824, 96, "r", 26, SOFT, a * ap(t, U("Same person")), 1)
    pl = (
        ("Fixed account: 4.50%", SOFT, U("One stays")),
        ("Index: +6.40% every year", TEAL, U("The other")),
        ("Bumpy index (made up)", PINK, sw),
    )
    wx = 1824 - sum(tw(n, "s", 23) + 60 for n, _, _ in pl) + 16
    for n, col, tt in pl:
        wx += pill(c, wx, 126, n, col, a * ap(t, tt), 23) + 16
    for d, k, col, tt, fd in (
        (FX, k1, SOFT, U("One stays"), 1),
        (A_, k1, TEAL, U("The other"), 1 - 0.5 * P(t, sw, sw + 0.5)),
        (BP, kb, PINK, sw, 1),
    ):
        f = q * ap(t, tt) * fd if d is not FX else q * ap(t, tt)
        if k > 0:
            L = [(X(i), Y(d["av"][i])) for i in list(range(0, int(k), 12)) + [int(k)]]
            poly(c, L, col, f, 6)
            circ(c, *L[-1], 9, col, f)
    e = a * ap(t, U("By age"))
    for d, col, l, f in (
        (FX, SOFT, "fixed", e),
        (A_, TEAL, "steady", e),
        (BP, PINK, "bumpy", a * ap(t, V("By eighty-five"))),
    ):
        v = d["av"][N]
        dy = 40 if d is FX else -28 if d is BP else 0
        txt(c, f"${v / 1e6:.2f}M" if v >= 1e6 else f"${v / 1000:.0f}k", 990, Y(v) + 6 + dy, "b", 32, col, f)
        txt(c, l, 990, Y(v) + 34 + dy, "r", 23, col, f)
    f = a * ap(t, V("the index is a")) * (1 - P(t, V("The cap trims", 1.2), V("The cap trims", 1.7)))
    card(c, 240, 340, 500, 116, PINK, f, 14, INK)
    txt(c, "index_level(t)", 266, 388, "M", 30, WHITE, f)
    txt(c, "one formula, replaced for this run", 266, 430, "r", 25, SOFT, f)
    # right: the index, then the change and the credit of each year
    x0, x1 = 1210, 1824
    XR = lambda i: x0 + i / N * (x1 - x0)
    YI = lambda v: 520 - v / 65000 * 220
    g = q * ap(t, U("The other"))
    txt(c, "Index", x0, 252, "s", 30, PINK, g)
    line(c, x0, 520, x1, 520, MUTED, g, 2)
    txt(c, "4,500 at the start", x0 + 90, 252, "r", 24, MUTED, g)
    for d, k, al in ((A_, k1, 1 - 0.6 * P(t, sw, sw + 0.5)), (BP, kb, 1)):
        if k > 0:
            L = [(XR(i), YI(d["ix"][i])) for i in range(0, int(k) + 1, 2)]
            poly(c, L, PINK, g * al, 4, 1, None if d is BP else [10, 9]) if len(L) > 1 else None
    ZB, KB = 780, 3.1
    bp = P(t, sw + 0.1, sw + 0.6)
    txt(c, "Each year:", x0, 596, "s", 28, WHITE, g)
    txt(c, "index change", x0 + 158, 596, "s", 28, PINK, g)
    txt(c, "and credit", x0 + 352, 596, "s", 28, LIME, g)
    line(c, x0, ZB, x1, ZB, MUTED, g, 2)
    n = (kb if t > sw + 0.3 else k1) / 12
    for v, l in ((10, "10%"),):
        line(c, x0, ZB - v * KB, x1, ZB - v * KB, SOFT, g * 0.7, 2, [8, 8])
        txt(c, "cap", x0 - 12, ZB - v * KB + 8, "r", 22, MUTED, g, 1)
        txt(c, "floor", x0 - 12, ZB + 8, "r", 22, MUTED, g, 1)
    w = (x1 - x0) / 40
    seen = max(1, min(40, int(n)))
    for y in range(40):
        z = clamp(n - y)
        r_, cr_ = (RET[y], CRD[y]) if t > sw + 0.3 else (A_["ret"][12], A_["rate"][12])
        hr = abs(r_) * 100 * KB * z
        xx = x0 + y * w
        rect(c, xx + 1.5, ZB - hr if r_ > 0 else ZB, w - 3, hr, PINK, g * 0.45 * (bp if t > sw + 0.3 else 1), 2)
        rect(c, xx + 1.5, ZB - cr_ * 100 * KB * z, w - 3, cr_ * 100 * KB * z, LIME, g, 2)
    av = sum(CRD[:seen]) / seen if t > sw + 0.3 else A_["rate"][12]
    f = g * (ap(t, V("and the average", -0.1)) if t > sw + 0.3 else 1)
    txt(c, "Average credit", x0, 934, "s", 30, LIME, f)
    txt(c, f"{av * 100:.2f}%", x1, 940, "b", 56, LIME, f, 1)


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
    K, Z = 0.0205, 706
    f = a * ap(t, t0 + 0.3)
    line(c, X0, Z, X(60), Z, MUTED, f, 2)
    for v in (10000, 5000, -5000, -10000):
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
    txt(c, "Year 11: lapses double once the surrender charge is gone", X(11) + 30, 530, "r", 23, SOFT, e)
    poly(c, [(X(11) + 20, 522), (X(10) + BW / 2, 522), (X(10) + BW / 2, Z - YR["prem"][10] * K - 10)], SOFT, e, 2)
    for y_ in (1, 10, 20, 30, 40, 50, 60):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 954, "r", 23, MUTED, f, 0.5)
    txt(c, "policy year", X(60), 982, "r", 22, MUTED, f, 1)
    txt(
        c,
        "Projection[1], steady index, expected amounts per year for one policy, undiscounted",
        X0,
        982,
        "r",
        22,
        MUTED,
        f,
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
            ("IUL_US_S", "the model", "the model"),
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
    txt(c, "uslib/products/indexed_ul", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(), [("The product", "base", "rest"), ("The model", "model", "repeat"), ("The results", "pair", "cash")]
)
