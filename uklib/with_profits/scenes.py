"""With-Profits explainer: the product, and the WP_UK_S model of uklib."""

import math

import skia

from videokit import *

film = Film(__file__, hold=dict(bonus=0.4, share=0.5, mvr=0.9, step=0.9, markets=1.2, window=0.8, endow=0.7, cash=1.2))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber the money paid in, teal the asset share, white the payout, blue the
# guaranteed amount, pink the bonuses, red the market value reduction, purple the estate, lime the fund's return, grey
# the charges and the shareholders.
D = film.data
GOOD, BAD, ENDOW = D["1"], D["2"], D["5"]  # the bond at +7% and at -15% a year, and the endowment
PAID = 25000.0
# the example market from the day the bond is bought: element k is k months later
SHARE, PAY, GUAR = ([PAID] + D["ex"][k] for k in ("share", "pay", "guar"))
NM = len(SHARE) - 1
HIGH = max(range(24, 48), key=lambda k: SHARE[k] - PAY[k])  # the months in which most is held back, and added
LOW = max(range(60, 96), key=lambda k: PAY[k] - SHARE[k])
gbp = lambda v, d=0: f"{'−' if v < 0 else ''}£{abs(v):,.{d}f}"
kgbp = lambda v: f"{'−' if v < 0 else ''}£{abs(v) // 1000}k" if v else "£0"


# ---------- helpers ----------
def grid(c, x0, x1, Y, ticks, a, z=23):
    for v, l in ticks:
        line(c, x0, Y(v), x1, Y(v), LINE, a, 1.5)
        txt(c, l, x0 - 14, Y(v) + 8, "r", z, MUTED, a, 1)


def path(S, k, X, Y, k0=0):
    """a series from element k0 up to element k, a fraction included, as points"""
    n = int(k)
    L = [(X(i), Y(S[i])) for i in range(k0, n + 1)]
    if k > n and n + 1 < len(S):
        L.append((X(k), Y(lerp(S[n], S[n + 1], k - n))))
    return L


def steps(S, k, X, Y, k0=0):
    """the same for a series that stays level and steps up at the end of a period"""
    L = [(X(k0), Y(S[k0]))]
    for i in range(k0 + 1, int(k) + 1):
        if S[i] != S[i - 1]:
            L += [(X(i), Y(S[i - 1])), (X(i), Y(S[i]))]
    return L + [(X(k), Y(S[int(k)]))]


def above(U, V, k0, k1):
    """the stretches between k0 and k1 where U is above V: lists of (element, U, V) that start and end at a crossing"""
    f = lambda S, k: S[int(k)] if k == int(k) else lerp(S[int(k)], S[int(k) + 1], k - int(k))
    ks = [k0] + [i for i in range(int(k0) + 1, math.ceil(k1))] + [k1]
    runs, cur = [], []
    for p, q in zip([None] + ks, ks):
        u, v = f(U, q), f(V, q)
        if p is not None:
            d0, d1 = f(U, p) - f(V, p), u - v
            if (d0 > 0) != (d1 > 0) and d0 != d1:
                x = lerp(p, q, d0 / (d0 - d1))
                cur.append((x, lerp(f(U, p), u, (x - p) / (q - p)), lerp(f(V, p), v, (x - p) / (q - p))))
                if d1 <= 0:
                    runs.append(cur)
                    cur = []
        if u > v:
            cur.append((q, u, v))
    return [r for r in runs + [cur] if len(r) > 1]


def gap(c, runs, X, Y, col, a, hatched=False):
    """fill the stretches that above() finds"""
    for r in runs:
        up, lo = [(X(k), Y(u)) for k, u, _ in r], [(X(k), Y(v)) for k, _, v in r]
        area(c, up, lo, col, a * (0.16 if hatched else 0.42))
        if hatched and a > 0.004:
            p = skia.Path()
            p.addPoly([skia.Point(*v) for v in up + lo[::-1]], True)
            x0, x1, y0, y1 = up[0][0], up[-1][0], min(y for _, y in up), max(y for _, y in lo)
            c.save()
            c.clipPath(p, True)
            for i in range(int((x1 - x0 + y1 - y0) / 16) + 1):
                line(c, x0 + i * 16, y0, x0 + i * 16 - (y1 - y0), y1, col, a * 0.75, 3)
            c.restore()


def torn(c, x, y, w, a=1.0, n=8):
    """the mark of a bar that is cut short: a dark zigzag across it"""
    d = w / n
    poly(c, [(x + i * d, y + 8 * (i % 2)) for i in range(n + 1)], DARK, a, 5)


def key(c, x, y, l, col, a, z=26):
    rect(c, x, y - 20, 22, 22, col, a, 5)
    txt(c, l, x + 33, y, "s", z, WHITE, a)
    return x + 33 + tw(l, "s", z) + 42


def open_lock(c, x, y, s, col, a):
    """a padlock that is not shut"""
    rect(c, x - s / 2, y - s * 0.35, s, s * 0.8, col, a, s * 0.15)
    c.drawArc(skia.Rect.MakeXYWH(x - s * 0.3, y - s * 1.12, s * 0.6, s * 0.9), 180, 180, False, pt(col, a, s * 0.16))
    line(c, x - s * 0.3, y - s * 0.67, x - s * 0.3, y - s * 0.3, col, a, s * 0.16)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    X = lambda m: 1020 + m / NM * 804
    Y = lambda v: 850 - (v - 23000) / 14000 * 560
    q = a * ap(t, 0.3, 0.8)
    sm, he = T("with the bumps"), T("Here is")
    k1, k2 = io(P(t, 0.5, sm + 0.4)) * NM, io(P(t, sm, he)) * NM
    [line(c, 1020, Y(v), 1824, Y(v), LINE, q * 0.7, 1.5) for v in range(24000, 37000, 4000)]
    if k1 > 0:
        L = path(SHARE, k1, X, Y)
        area(c, L, [(x, 870) for x, _ in L], TEAL, q * 0.16)
        poly(c, L, TEAL, q * lerp(1, 0.55, P(t, sm, he)), 5)
        circ(c, *L[-1], 9, TEAL, q)
    if k2 > 0:
        L = path(PAY, k2, X, Y)
        poly(c, L, DARK, q * 0.8, 15)
        poly(c, L, WHITE, q, 9)
        circ(c, *L[-1], 12, WHITE, q)
    v = ap(t, 0.4, 0.8)
    txt(c, "United Kingdom", 104, 280 + 20 * (1 - v), "s", 50, AMBER, a * v)
    v = ap(t, 0.5, 0.8)
    txt(c, "With-", 96, 440 + 30 * (1 - v), "b", 172, WHITE, a * v)
    txt(c, "Profits", 96, 610 + 30 * (1 - v), "b", 172, WHITE, a * v)
    v = ap(t, he)
    txt(c, "How it works, and how lifelib models it", 104, 710 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uklib · WP_UK_S", 104, 790 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "One fund, many policies")
    inv, pr, nine, one = T("and the insurer"), T("Nine tenths", -0.5), T("Nine tenths"), T("and one tenth")
    chq, back = T("don't get"), T("Their part")
    # the policies
    nx, ny, pw, ph = 4, 6, 118, 96
    px, py = lambda i: 96 + i * 134, lambda j: 262 + j * 112
    txt(c, "The policies", 96, 238, "s", 30, AMBER, a * ap(t, t0 + 0.3))
    for j in range(ny):
        for i in range(nx):
            f = a * ap(t, t0 + 0.3 + (i + j) * 0.05)
            x, y = px(i), py(j)
            card(c, x, y, pw, ph, AMBER, f, 10)
            line(c, x + 16, y + 22, x + 70, y + 22, SOFT, f * 0.9, 4)
            line(c, x + 16, y + 36, x + 54, y + 36, DIM, f, 4)
            rect(c, x + 14, y + 52, pw - 28, 30, INK, f, 5)
            rect(c, x + 14, y + 52, 48, 30, AMBER, f * 0.9, 5)
            z = ap(t, back + 0.9 + ((i * 7 + j * 3) % 11) * 0.09, 0.4)
            rect(c, x + 64, y + 52 - 30 * (1 - z), 26, 30, PINK, f * z, 5)
    # the fund
    x, y, w, h = 800, 320, 330, 560
    fill = io(P(t, t0 + 0.8, inv + 0.6))
    pro = io(P(t, inv + 0.5, nine - 0.1)) * (1 - io(P(t, nine - 0.1, nine + 0.9)))
    f = a * ap(t, t0 + 0.4)
    for part in ("line", "dots"):
        for j in range(3):
            y_ = py(1 + 2 * j) - 8
            pipe(
                c,
                [(px(3) + pw + 4, y_), (700, y_), (700, 598), (x - 4, 598)],
                t + j * 0.31,
                AMBER,
                f * (1 - P(t, pr, pr + 0.5) * 0.75),
                4,
                0.45,
                7,
                part,
            )
    lev = 330 * fill
    txt(c, "The with-profits fund", x + w / 2, y - 32, "s", 30, WHITE, f, 0.5)
    c.drawPath(cup(x, y, w, h), pt(INK, f * 0.6))
    if pro > 0.002:
        liquid(c, x, y, w, h, lev + 130 * pro, t, f, LIME)
    liquid(c, x, y, w, h, lev, t, f)
    c.drawPath(cup(x, y, w, h), pt(SOFT, f * 0.85, 5, True))
    for i, s in enumerate(("shares", "property", "fixed income")):
        g = a * ap(t, inv + 0.15 + i * 0.25)
        rect(c, x + 46, 602 + i * 84, w - 92, 64, INK, g * 0.55, 32)
        txt(c, s, x + w / 2, 644 + i * 84, "s", 29, WHITE, g, 0.5)
    txt(c, "profits", x + w / 2, y + h - lev - 50, "b", 32, INK, a * P(pro, 0.6, 1), 0.5)
    # the profits, in ten parts
    bx, bw, bh = 1340, 176, 52
    go = io(P(t, back + 0.1, back + 1.0))
    arrow(c, x + w + 30, 480, bx - 30, 480, LIME, a * ap(t, nine - 0.2), 5, P(t, nine - 0.2, nine + 0.4))
    txt(c, "The profits, in ten parts", 1824, 238, "s", 30, LIME, a * ap(t, nine - 0.2), 1)
    for i in range(10):
        e = ap(t, nine - 0.05 + i * 0.06, 0.45)
        y_ = 262 + i * 58
        hot = P(t, one, one + 0.3) if i == 0 else P(t, nine + 0.4, nine + 0.8)
        col = mix(LIME, MUTED if i == 0 else PINK, hot)
        rect(c, lerp(x + w - 60, bx, e), y_, bw, bh, col, a * e * (1 - (0.7 * go if i else 0)), 8)
    f = a * ap(t, nine + 0.4)
    brace(c, bx + bw + 24, 322, 834, PINK, f, 4)
    txt(c, "nine", bx + bw + 52, 540, "b", 62, PINK, f)
    wrap(c, ["to the", "policyholders"], bx + bw + 52, 582, "s", 29, WHITE, f)
    f = a * ap(t, one)
    txt(c, "one", bx + bw + 52, 296, "b", 44, SOFT, f)
    wrap(c, ["to the", "shareholders"], bx + bw + 146, 276, "s", 25, WHITE, f, 0, 1.2)
    # no cheque
    f = a * ap(t, chq - 0.3) * (1 - P(t, back + 0.3, back + 0.8) * 0.55)
    X, Y = bx + bw + 52, 660
    rect(c, X, Y, 232, 112, SOFT, f, 8)
    line(c, X + 18, Y + 40, X + 150, Y + 40, DARK, f * 0.8, 3)
    line(c, X + 18, Y + 66, X + 120, Y + 66, DARK, f * 0.8, 3)
    txt(c, "£", X + 206, Y + 56, "b", 38, DARK, f, 1)
    line(c, X + 140, Y + 94, X + 212, Y + 94, DARK, f * 0.8, 3)
    e = P(t, chq, chq + 0.35)
    line(c, X - 8, Y - 8, lerp(X - 8, X + 240, e), lerp(Y - 8, Y + 120, e), RED, f * P(e, 0, 0.1), 8)
    # and back to the policies
    L = [(bx - 24, 860), (bx - 24, 934), (364, 934), (364, 916)]
    f = a * ap(t, back)
    pipe(c, L, t, PINK, f, 12, 0.35, 9)
    txt(c, "bonuses", 760, 980, "s", 29, PINK, f, 0.5)
    txt(
        c,
        "Some insurers are mutuals: they have no shareholders.",
        1824,
        980,
        "r",
        23,
        MUTED,
        a * ap(t, one + 0.6),
        1,
    )


YEARS = [D["ex"]["guar"][11 + 12 * i] for i in range(5)]  # the guaranteed amount after one to five years


def s_bonus(c, t, a, t0):
    T = lambda w, d=0: at("bonus", w, d)
    head(c, t, a, t0, "How it works", "Two kinds of bonus")
    tk, ev, lk, fi, no = (
        T("one payment"),
        T("Every year"),
        T("Once it's"),
        T("And when the policy"),
        T("That one"),
    )
    B, K = 892, 0.0895
    Y = lambda v: B - (v - 23200) * K
    X = lambda i: 110 + i * 172
    w = 140
    q = a * ap(t, t0 + 0.3)
    line(c, 96, B, X(5) + w + 14, B, MUTED, q, 2)
    shut = io(P(t, lk, lk + 0.5))
    for i in range(6):
        v = YEARS[i - 1] if i else PAID
        t1 = tk if i == 0 else ev + 0.35 + (i - 1) * 0.52
        f = a * ap(t, t1)
        x = X(i)
        u = YEARS[i - 2] if i > 1 else PAID
        # what was guaranteed before, and this year's bonus on top of it
        rect(c, x, Y(u if i else v), w, B - Y(u if i else v), mix(AMBER, BLUE, 0 if i == 0 else 1), f, 4)
        if i:
            e = ap(t, t1 + 0.15, 0.5)
            rect(c, x, Y(v) - 46 * (1 - e), w, Y(u) - Y(v) - 2, mix(PINK, BLUE, shut * 0.55), a * e, 4)
            txt(c, f"+{gbp(v - u)}", x + w / 2, (Y(v) + Y(u)) / 2 + 8, "b", 24, INK, a * e, 0.5)
        torn(c, x, B - 52, w, f)
        txt(c, gbp(v), x + w / 2, Y(v) - 18, "b", 32, WHITE, f * (1 - (P(t, fi, fi + 0.3) if i == 5 else 0)), 0.5)
        txt(
            c,
            ("paid in", "year 1", "year 2", "year 3", "year 4", "year 5")[i],
            x + w / 2,
            B + 38,
            "r",
            26,
            SOFT,
            f,
            0.5,
        )
        if i:
            lock(c, x + w / 2, (Y(u) + B - 52) / 2 + 8, 34, WHITE, a * ap(t, lk + 0.1 + i * 0.07))
    # the final bonus
    f = a * ap(t, fi + 0.3)
    x, hi, lo = X(5), Y(29500), Y(YEARS[4])
    e = io(P(t, fi + 0.3, fi + 1.0))
    hatch(c, x, lerp(lo, hi, e), w, (lo - hi) * e - 2, PINK, f)
    rect(c, x + 1, lerp(lo, hi, e) + 1, w - 2, (lo - hi) * e - 4, PINK, f, 4, 3)
    txt(c, f"+{gbp(29500 - YEARS[4])}", x + w / 2, (lo + hi) / 2 + 9, "b", 27, WHITE, f * P(e, 0.7, 1), 0.5)
    txt(c, "£29,500", x + w / 2, hi - 18, "b", 36, WHITE, f * P(e, 0.7, 1), 0.5)
    txt(c, "paid out", x + w / 2, hi - 56, "r", 25, SOFT, f * P(e, 0.7, 1), 0.5)
    # the two kinds
    for i, (n, l, col, t1, t2, yes, l2) in enumerate(
        (
            (
                "Regular bonus",
                "declared every year",
                BLUE,
                T("a regular"),
                lk,
                "Guaranteed once added",
                "here 2% of the guaranteed amount",
            ),
            (
                "Final bonus",
                "added when the policy ends",
                PINK,
                T("a final"),
                no,
                "Not guaranteed",
                "here £1,898 after five years",
            ),
        )
    ):
        y = 236 + i * 344
        both = ap(t, t0 + 0.4 + i * 0.25) * (1 - P(t, T("Take a"), T("Take a", 0.5)))
        on = max(both, ap(t, t1))
        f = a * ap(t, t0 + 0.4 + i * 0.25) * lerp(0.4, 1, on)
        card(c, 1230, y, 594, 312, mix(LINE, PINK, on), f, 20)
        txt(c, n, 1270, y + 72, "b", 44, WHITE, f)
        txt(c, l, 1270, y + 116, "r", 29, SOFT, f)
        txt(c, l2, 1270, y + 156, "r", 29, SOFT, f)
        g = a * ap(t, t2)
        rect(c, 1262, y + 196, 530, 84, INK, g, 16)
        rect(c, 1262, y + 196, 530, 84, col if i == 0 else AMBER, g, 16, 3)
        (lock if i == 0 else open_lock)(c, 1312, y + 242, 38, col if i == 0 else AMBER, g)
        txt(c, yes, 1354, y + 250, "s", 34, WHITE, g)


F5 = D["five"]


def s_share(c, t, a, t0):
    T = lambda w, d=0: at("share", w, d)
    head(c, t, a, t0, "How it works", "The asset share")
    txt(c, "The same bond, after five years", 1824, 170, "r", 28, SOFT, a * ap(t, T("For each policy")), 1)
    B = 868
    K = 0.0178
    w = 190
    X = lambda i: 110 + i * 226
    rec, th, no, ya, av = T("the money paid"), T("This is the"), T("It isn't"), T("It's the yard"), T("on average")
    q = a * ap(t, t0 + 0.3)
    line(c, 96, B, 1824, B, MUTED, q, 2)
    X1, h1 = 1420, 29500 * K
    f = a * ap(t, t0 + 0.4) * (1 - P(t, av + 0.3, av + 0.8))
    dash = pt(WHITE, f * 0.9, 4)
    dash.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
    c.drawRect(skia.Rect.MakeXYWH(X1 + 1, B - h1, w - 2, h1), dash)
    txt(c, "£ ?", X1 + w / 2, B - h1 / 2 + 30, "b", 84, WHITE, f, 0.5)
    txt(c, "payout", X1 + w / 2, B + 38, "s", 28, WHITE, a * ap(t, t0 + 0.4), 0.5)
    v0 = 0.0
    for i, (v, col, tt, l) in enumerate(
        (
            (F5["paid"], AMBER, rec, ("money", "paid in")),
            (F5["returned"], LIME, T("plus the return"), ("the fund’s", "return")),
            (-F5["charges"], SOFT, T("less charges", -0.1), ("charges", "")),
            (-F5["shareholders"], MUTED, T("less charges", 0.5), ("the shareholders’", "tenth")),
        )
    ):
        f = a * ap(t, tt)
        e = io(P(t, tt, tt + 0.7))
        y0, y1 = B - v0 * K, B - (v0 + v * e) * K
        top = min(y0, y1)
        rect(c, X(i), top, w, max(abs(y1 - y0), 3), col, f, 4)
        line(c, X(i) + w, B - (v0 + v) * K, X(i + 1), B - (v0 + v) * K, MUTED, f * P(e, 0.8, 1), 2, [7, 8])
        txt(
            c, ("" if i == 0 else "+ " if v > 0 else "− ") + gbp(abs(v)), X(i) + w / 2, top - 20, "b", 36, WHITE, f, 0.5
        )
        g = ap(t, T("keeps a record") + i * 0.18)
        wrap(c, [s for s in l if s], X(i) + w / 2, B + 38, "r", 26, SOFT, a * g * lerp(0.6, 1, ap(t, tt)), 0.5, 1.2)
        rect(c, X(i), B - 6, w, 12, mix(LINE, SOFT, 0.3), a * g * (1 - P(t, tt, tt + 0.3)), 3)
        v0 += v
    # the asset share: a record, drawn with a dashed outline
    f = a * ap(t, th - 0.1)
    e = io(P(t, th - 0.1, th + 0.6))
    x, h = X(4), 30000 * K
    d = P(t, no, no + 0.5)
    rect(c, x, B - h * e, w, h * e, TEAL, f * lerp(1, 0.35, d), 4)
    p = skia.Paint(pt(TEAL, f * d, 4))
    p.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
    c.drawRect(skia.Rect.MakeXYWH(x + 1, B - h * e, w - 2, h * e), p)
    txt(c, "£30,000", x + w / 2, B - h - 20, "b", 42, TEAL, f * P(e, 0.7, 1), 0.5)
    txt(c, "asset share", x + w / 2, B + 38, "s", 28, TEAL, f, 0.5)
    wrap(c, ["a record,", "not an", "account"], x + w / 2 + 14, B - 330, "s", 30, WHITE, a * ap(t, no + 0.1), 0.5)
    for i in range(1, 31):  # the yardstick: a mark for every thousand pounds
        g = a * ap(t, ya + i * 0.018, 0.3)
        line(c, x, B - i * 1000 * K, x + (34 if i % 5 == 0 else 18), B - i * 1000 * K, WHITE, g, 3)
    # the payout beside it
    f = a * ap(t, av + 0.3)
    e = io(P(t, av + 0.3, av + 1.0))
    rect(c, X1, B - h1 * e, w, h1 * e, WHITE, f, 4)
    line(c, x + w, B - h, 1824, B - h, TEAL, a * ap(t, av), 4, [12, 10])
    txt(c, "£29,500", X1 + w / 2, B - h1 + 50, "b", 38, INK, f * P(e, 0.7, 1), 0.5)
    txt(c, "98%", 1640, B - h + 92, "b", 62, WHITE, f)
    wrap(c, ["of the asset", "share, here"], 1640, B - h + 132, "r", 28, SOFT, f)
    f = a * ap(t, T("payouts should"))
    txt(c, "100%", 1640, B - h + 292, "b", 62, TEAL, f)
    wrap(c, ["is the target,", "on average"], 1640, B - h + 332, "r", 28, SOFT, f)
    txt(
        c,
        "An example market made up for this video, run through WP_UK_S.",
        96,
        980,
        "r",
        23,
        MUTED,
        a * ap(t, T("plus the return")),
    )


def s_smooth(c, t, a, t0):
    """Two lines over one chart: smoothing, and then the guarantee above the payout"""
    T = lambda w, d=0: at("smooth", w, d)
    R = lambda w, d=0: at("mvr", w, d)
    sw = R("After a crash", -0.45)
    a1, a2 = a * (1 - P(t, sw - 0.3, sw)), a * P(t, sw, sw + 0.4)
    head(c, t, a1, t0, "How it works", "Smoothing")
    head(c, t, a2, sw, "How it works", "The market value reduction")
    X = lambda k: 190 + k / NM * 1170
    Y = lambda v: 912 - (v - 22000) / 16000 * 668
    q = a * ap(t, t0 + 0.2)
    jp, so, ten, tw_, up, dn, di, es = (
        T("But markets"),
        T("So the payout"),
        T("it moves by"),
        T("and is never"),
        T("When the fund"),
        T("When it does"),
        T("The difference"),
        T("the estate"),
    )
    grid(c, 190, 1360, Y, [(v, kgbp(v)) for v in range(22000, 39000, 4000)], q)
    for y in range(0, 15, 2):
        txt(c, str(y), X(12 * y), 946, "r", 23, MUTED, q, 0.5)
    txt(c, "years since the bond was bought", 1360, 980, "r", 23, MUTED, q, 1)
    k = month_at(
        t,
        [
            (jp - 0.1, 0),
            (T("and payouts"), 36),
            (so, 36),
            (tw_, 60),
            (dn, 60),
            (dn + 1.1, LOW),
            (di, LOW),
            (es + 0.8, NM),
        ],
    )
    ks = min(
        k, month_at(t, [(T("and payouts", 0.1), 0), (so + 0.3, 36), (so + 0.5, 36), (tw_, 60), (dn, 60), (di, NM)])
    )
    # the month that the panel on the right is about
    kp = month_at(t, [(tw_, 60), (up, 60), (up + 0.9, HIGH), (dn, HIGH), (dn + 1.1, LOW), (di, LOW), (es + 0.8, NM)])
    kp = k if t < tw_ else kp
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(190, 236, 1172, 690))
    # never more than twenty percent away
    f = a1 * ap(t, tw_) * (1 - P(t, up, up + 0.5))
    if f > 0.004:
        u, l = (
            [(X(i), Y(SHARE[i] * 1.2)) for i in range(int(k) + 1)],
            [(X(i), Y(SHARE[i] * 0.8)) for i in range(int(k) + 1)],
        )
        area(c, u, l, TEAL, f * 0.16)
        poly(c, u, TEAL, f * 0.8, 3, 1, [10, 9])
        poly(c, l, TEAL, f * 0.8, 3, 1, [10, 9])
    c.restore()
    # held back, and added
    g1, g2 = a1 * ap(t, T("a little is held")), a1 * ap(t, T("a little is added"))
    gap(c, above(SHARE, PAY, 0, ks) if ks > 0 else [], X, Y, PURPLE, g1)
    gap(c, above(PAY, SHARE, 0, ks) if ks > 0 else [], X, Y, PURPLE, g2, True)
    dim = lerp(1, 0.6, P(t, sw, sw + 0.5))
    # the guaranteed amount, and how far it is above the payout
    kg = io(P(t, R("the guaranteed amount", -0.4), R("can be higher"))) * (NM - 0.01)
    if kg > 0:
        cut = a2 * ap(t, R("can be higher"))
        gap(c, above(GUAR, PAY, 0, NM), X, Y, RED, cut)
        poly(c, steps(GUAR, kg, X, Y), BLUE, a2, 6)
    if k > 0:
        poly(c, path(SHARE, k, X, Y), TEAL, q * dim, 4)
    if ks > 0:
        L = path(PAY, ks, X, Y)
        poly(c, L, DARK, q * 0.7, 12)
        poly(c, L, WHITE, q, 7)
    f = a1 * ap(t, jp)
    kq = min(kp, ks) if t < tw_ else kp
    (xa, ya), (xb, yb) = path(SHARE, kp, X, Y)[-1], path(PAY, kq, X, Y)[-1]
    line(c, xa, ya, xa, yb, PURPLE, g1, 5)
    circ(c, xa, ya, 9, TEAL, f * P(kp, 0, 0.3))
    circ(c, xb, yb, 11, WHITE, f * P(kq, 0, 0.3))
    txt(c, "Asset share", X(30), Y(32300) - 14, "s", 30, TEAL, a * ap(t, jp + 0.9), 0.5)
    txt(c, "Payout", X(21), Y(25300), "s", 30, WHITE, a1 * ap(t, so), 0.5)
    f = a1 * ap(t, ten) * (1 - P(t, tw_ - 0.1, tw_ + 0.2))
    L = [(X(i), Y(PAY[i])) for i in range(22, 34)]
    poly(c, L, AMBER, f, 11)
    txt(c, "at most 10% a year", X(36), Y(26000), "s", 30, AMBER, f)
    line(c, X(35.4), Y(26000) - 20, X(29), Y(PAY[28]) + 6, AMBER, f, 3)
    f = a1 * ap(t, tw_) * (1 - P(t, up, up + 0.4))
    txt(c, "at most 20% away", X(66), Y(34600), "s", 30, TEAL, f)
    f = g1 * (1 - P(t, dn, dn + 0.4))
    txt(c, "held back", X(38.5), Y(31500), "b", 34, PURPLE, f)
    line(c, X(37.8), Y(31500) - 10, X(29), Y(30500), PURPLE, f, 3)
    f = g2 * (1 - P(t, di + 0.4, di + 0.8))
    txt(c, "added", X(86), Y(29000), "b", 34, PURPLE, f)
    line(c, X(85.4), Y(29000) - 6, X(72), Y(26400), PURPLE, f, 3)
    # the panel: how close the payout is, and the estate
    x = 1440
    i = min(int(kq), NM - 1)
    S_, P_ = (lerp(S[i], S[i + 1], kq - i) for S in (SHARE, PAY))
    r = P_ / S_
    f = a1 * ap(t, so)
    card(c, x, 236, 384, 226, LINE, f, 18)
    txt(c, "payout ÷ asset share", x + 30, 282, "r", 27, SOFT, f)
    txt(c, f"{100 * r:.0f}%", x + 30, 358, "b", 66, WHITE, f)
    gx = lambda v: x + 34 + (v - 0.8) / 0.4 * 316
    rect(c, gx(0.8), 394, 316, 10, INK, f, 5)
    rect(c, gx(0.8), 394, 316, 10, TEAL, f * 0.8 * ap(t, tw_), 5)
    for v, l in ((0.8, "80%"), (1.0, "100%"), (1.2, "120%")):
        line(c, gx(v), 388, gx(v), 410, MUTED, f, 3)
        txt(c, l, gx(v), 440, "r", 22, MUTED, f, (v - 0.8) / 0.4)
    circ(c, gx(r), 399, 13, WHITE, f)
    d = S_ - P_
    f = a1 * ap(t, up + 0.3)
    L = [(1374, 752), (x + 40, 752)]
    pipe(c, L if d >= 0 else L[::-1], t, PURPLE, f, 3, 0.9, 7)
    lev = 290 * (0.5 + 0.42 * clamp(d / 2800, -1, 1))
    tank(c, x + 42, 606, 300, 290, lev, t, f, PURPLE)
    txt(c, "The estate", x + 192, 524, "b", 38, WHITE, f * lerp(0.35, 1, ap(t, es)), 0.5)
    txt(c, "the fund’s own reserve", x + 192, 562, "r", 26, SOFT, f * lerp(0.35, 1, ap(t, T("the fund's own"))), 0.5)
    txt(c, f"{'+' if d >= 0 else '−'} {gbp(abs(d))}", x + 192, 790, "b", 46, WHITE, f, 0.5)
    txt(c, "if the bond ended now", x + 192, 826, "r", 23, SOFT, f, 0.5)
    txt(c, "An example market made up for this video, run through WP_UK_S.", 190, 980, "r", 23, MUTED, q)
    # ---------- the second line ----------
    le, ot, mv, de, gd, an = (
        R("people who leave"),
        R("because the others"),
        R("So the insurer"),
        R("Never at death"),
        R("And not on"),
        R("the tenth anniv"),
    )
    f = a2 * ap(t, R("the guaranteed amount"))
    txt(c, "Guaranteed amount", X(90), Y(30000) - 12, "s", 30, BLUE, f, 0.5)
    txt(c, "Payout", X(123), Y(25200), "s", 30, WHITE, a2 * ap(t, sw + 0.4))
    M1, M2 = 72, 120
    # month 72: what the others would pay, and then what is taken off
    f = a2 * ap(t, le - 0.1) * (1 - 0.8 * P(t, gd, gd + 0.4))
    u = io(P(t, mv, mv + 0.6))
    yb = Y(lerp(SHARE[M1], PAY[M1], u))
    line(c, X(M1), Y(GUAR[M1]), X(M1), yb, RED, f * ap(t, ot), 9)
    circ(c, X(M1), Y(GUAR[M1]), 11, BLUE, f)
    circ(c, X(M1), Y(PAY[M1]), 11, WHITE, f)
    circ(c, X(M1), Y(SHARE[M1]), 9, TEAL, f)
    for l, e in (
        ("the others would pay this", f * ap(t, ot) * (1 - P(t, mv, mv + 0.3))),
        ("taken off", f * ap(t, mv + 0.4) * (1 - P(t, gd, gd + 0.3))),
    ):
        txt(c, l, X(60), Y(23400), "s", 30, RED, e, 1)
        line(c, X(60.8), Y(23400) - 12, X(M1) - 9, lerp(yb, Y(GUAR[M1]), 0.35), RED, e, 3)
    f = a2 * ap(t, gd)
    line(c, X(M2), 250, X(M2), 912, BLUE, f, 3, [10, 9])
    circ(c, X(M2), Y(GUAR[M2]), 12, BLUE, f)
    z = P(t, an, an + 0.9)
    circ(c, X(M2), Y(GUAR[M2]), 14 + 30 * z, BLUE, f * (1 - z), 4)
    txt(c, "tenth anniversary", X(M2) - 16, 274, "s", 28, BLUE, f, 1)
    E = D["ex"]
    for i, (n, tt, col) in enumerate((("Leave early", le, RED), ("Die", de, BLUE), ("Tenth anniversary", gd, BLUE))):
        y, h = ((236, 336), (588, 156), (760, 156))[i]
        f = a2 * ap(t, sw + 0.3 + i * 0.1) * lerp(0.3, 1, ap(t, tt))
        g = a2 * ap(t, tt)
        card(c, x, y, 384, h, mix(LINE, col, ap(t, tt)), f, 18)
        txt(c, n, x + 30, y + 52, "b", 34, WHITE, f)
        if i == 2:
            txt(c, "in full", x + 30, y + 120, "r", 28, SOFT, g)
            txt(c, gbp(E["surrender"][M2 - 1]), x + 354, y + 124, "b", 50, WHITE, g, 1)
        elif i == 1:
            txt(c, "in month 72", x + 354, y + 50, "r", 24, MUTED, g, 1)
            txt(c, "in full", x + 30, y + 120, "r", 28, SOFT, g)
            txt(c, gbp(E["death"][M1 - 1]), x + 354, y + 124, "b", 50, WHITE, g, 1)
        else:
            e1, e2 = a2 * ap(t, mv), a2 * ap(t, R("a market value"))
            txt(c, "in month 72", x + 354, y + 50, "r", 24, MUTED, g, 1)
            txt(c, "guaranteed", x + 30, y + 112, "r", 28, SOFT, g)
            txt(c, gbp(GUAR[M1]), x + 354, y + 112, "s", 32, BLUE, g, 1)
            txt(c, "market value", x + 30, y + 164, "r", 28, SOFT, e1)
            txt(c, "reduction", x + 30, y + 198, "r", 28, SOFT, e1)
            txt(c, "− " + gbp(E["mvr"][M1 - 1]), x + 354, y + 182, "s", 32, RED, e2, 1)
            line(c, x + 30, y + 226, x + 354, y + 226, LINE, e1, 2)
            txt(c, "pays", x + 30, y + 292, "r", 28, SOFT, e1)
            txt(c, gbp(E["surrender"][M1 - 1]), x + 354, y + 298, "b", 50, WHITE, e2, 1)


CSVS = ["model_point_table", "mort_table", "lapse_table"]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "WP_UK_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    ki = (T("the bond"), T("and an older"))
    pill(c, 640, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    pp = []
    for i, n in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.08) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.2, da + 0.55 + i * 0.2))
        y = 394 + i * 150
        card(c, 96, y, 400, 68, LINE, f, 10, INK)
        txt(c, n + ".csv", 118, y + 43, "m", 24, SOFT, f)
        L = [(498, y + 34), (568, y + 34), (638, 578)]
        pp.append((L, t + i * 0.13, AMBER, f * 0.9 * P(t, da + 0.25, da + 0.6), 3, 0.6, 6))
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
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
    pp, cards = [], []
    for i, (n, l1, l2) in enumerate(
        (
            (1, "Bond, +7% a year", "male 55, £25,000"),
            (2, "Bond, −15% a year", "male 55, £25,000"),
            (4, "Bond with withdrawals", "male 55, £25,000"),
            (5, "Endowment, 25 years", "male 35, £60 a month"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 240 + i * 176
        pp.append(([(1332, 578), (1390, 578), (1390, y + 80), (1448, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6))
        cards.append((n, l1, l2, f, y))
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    for n, l1, l2, f, y in cards:
        hot = P(t, ki[n == 5], ki[n == 5] + 0.4) * (1 if n == 5 else 1 - 0.6 * P(t, ki[1], ki[1] + 0.4))
        card(c, 1450, y, 374, 160, mix(TEAL, WHITE, hot), f, 16, sw=2 + 2 * hot)
        txt(c, f"Projection[{n}]", 1476, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1476, y + 76, "s", 23, TEAL, f)
        txt(c, l2, 1476, y + 106, "r", 23, SOFT, f)
        k = P(t, mo, mo + 2.0) * 24
        for j in range(24):
            rect(c, 1476 + j * 13.6, y + 122, 9.5, 20, mix(LINE, TEAL, clamp(k - j)), f, 3)


Y6 = {k: [v] + BAD[k][:12] for k, v in zip(("share", "pay", "guar"), BAD["opening"])}  # the sixth year, month by month


def s_year(c, t, a, t0):
    T = lambda w, d=0: at("year", w, d)
    head(c, t, a, t0, "The model", "A bad year, month by month")
    txt(c, "Projection[2], t = 60 to 71", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    X = lambda k: 200 + k * 88
    Y = lambda v: 894 - (v - 24500) / 5500 * 630
    q = a * ap(t, t0 + 0.2)
    ev, po, gu, fb, ni, rd = (
        T("Every month"),
        T("The payout follows"),
        T("The guaranteed amount"),
        T("So the final"),
        T("by the ninth"),
        T("reduction instead"),
    )
    k = month_at(t, [(ev, 0), (po - 0.1, 2), (po, 2), (gu - 0.1, 4), (gu, 4), (fb - 0.1, 5), (fb, 5), (ni + 0.2, 8)])
    k = k if t < ni + 0.2 else month_at(t, [(ni + 0.2, 8), (ni + 0.7, 9), (T("there is"), 9), (rd + 0.9, 11)])
    grid(c, 200, 1256, Y, [(v, kgbp(v)) for v in range(25000, 31000, 1000)], q)
    n = int(k + 1e-6)
    for i in range(1, 13):
        now = i == n
        txt(c, str(i), X(i), 940, "s" if now else "r", 26, WHITE if now else MUTED, q, 0.5)
    txt(c, "month of the sixth year", X(12), 980, "r", 23, MUTED, q, 1)
    S, G, A = Y6["pay"], Y6["guar"], Y6["share"]
    # between the payout and the guaranteed amount: a final bonus above it, a reduction below it
    if k > 0:
        gap(c, above(S, G, 0, k), X, Y, PINK, a * ap(t, po))
        gap(c, above(G, S, 0, k), X, Y, RED, a * ap(t, ni))
    line(c, X(0), Y(G[0]), X(max(k, 0.001)), Y(G[0]), BLUE, a * lerp(0.6, 1, ap(t, gu)), 6)
    for s, col, w in ((A, TEAL, 6), (S, WHITE, 7)):
        if k > 0:
            poly(c, path(s, k, X, Y), col, a, w)
        for i in range(n + 1):
            circ(c, X(i), Y(s[i]), 7, col, a)
        xk, yk = path(s, k, X, Y)[-1]
        circ(c, xk, yk, 12, col, q)
    circ(c, X(k), Y(G[0]), 9, BLUE, q)
    f = a * ap(t, t0 + 0.5) * (1 - P(t, ev, ev + 0.4))
    for l, v, col, dy in (
        ("asset share £30,000", A[0], TEAL, 2),
        ("payout £29,500", S[0], WHITE, 14),
        ("guaranteed £27,602", G[0], BLUE, 10),
    ):
        txt(c, l, X(0) + 30, Y(v) + dy, "s", 30, col, f)
    pill(c, 1000, 128, "the fund: −15% a year", RED, a * ap(t, T("the fund loses")), 25)
    txt(c, "Asset share", X(5.7), Y(26620), "s", 30, TEAL, a * ap(t, T("bring the asset")), 1)
    txt(c, "Payout", X(4.3), Y(29250), "s", 30, WHITE, a * ap(t, po))
    txt(c, "Guaranteed amount", X(12), Y(28000) - 12, "s", 30, BLUE, a * ap(t, gu), 1)
    txt(c, "Final bonus", X(0.4), Y(28000) + 36, "s", 30, WHITE, a * ap(t, fb))
    txt(c, "Market value reduction", X(12), Y(26820), "s", 27, RED, a * ap(t, T("there is a")), 1)
    # the live values
    f = a * ap(t, t0 + 0.5)
    card(c, 1330, 236, 494, 684, LINE, f, 20)
    txt(c, "opening" if n == 0 else f"month {n}", 1366, 298, "b", 40, WHITE, f)
    txt(c, "t = " + str(59 + n) if n else "t = 60", 1788, 296, "m", 27, MUTED, f, 1)
    fb_ = round(S[n]) - round(G[n])  # from the rounded amounts beside it, so that the column adds up
    for i, (l, cell, v, col, tt) in enumerate(
        (
            ("Asset share", "asset_share", A[n], TEAL, ev),
            ("Payout", "smoothed_payout", S[n], WHITE, po),
            ("Guaranteed", "guar_benefit_pp", G[n], BLUE, gu),
            ("Final bonus", "final_bonus_pp", max(fb_, 0), PINK, fb),
            ("Market value reduction", "mvr_pp", max(-fb_, 0), RED, ni),
        )
    ):
        y = 388 + i * 116
        g = f * lerp(0.45, 1, ap(t, tt))
        line(c, 1366, y - 60, 1788, y - 60, LINE, f, 2)
        txt(c, l, 1366, y - 6, "s", 27, SOFT, g)
        txt(c, cell, 1366, y + 28, "m", 21, MUTED, g)
        txt(c, gbp(v) if v else "–", 1788, y + 14, "b", 44, col if v else DIM, g, 1)


M71 = D["month"]
LAST = {k: BAD[k][11] for k in ("share", "pay", "guar", "mvr")}
STEP = [
    ("bonus_rate(71)", "declared once a year, in its twelfth month", "1%", PINK, "The bonus is"),
    ("cost_of_bonus_pp(71)", "1% of £27,602, the amount guaranteed so far", M71["bonus"], PINK, "which adds"),
    ("shareholder_transfer_pp(71)", "one ninth of it, out of the asset share", M71["st"], SOFT, "A ninth"),
    ("asset_share(71)", "after the loss, the charges and the transfer", LAST["share"], TEAL, "The asset share"),
    ("smoothed_payout(71)", "down by no more than 10% a year", LAST["pay"], WHITE, "and the payout"),
    ("guar_benefit_pp(71)", "£27,602 plus the new bonus", LAST["guar"], BLUE, "The guarantee is"),
    ("mvr_pp(71)", "the guaranteed amount less the payout", LAST["mvr"], RED, "That's the"),
]


def s_step(c, t, a, t0):
    T = lambda w, d=0: at("step", w, d)
    head(c, t, a, t0, "The model", "The twelfth month, step by step")
    txt(c, "Projection[2], t = 71", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    on = [T(s_[4], -0.1) for s_ in STEP]
    for i, (n, l, v, col, _) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 6 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 226 + i * 104
        card(c, 96, y, 1020, 92, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 46, 21, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 55, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 41, "M", 27, WHITE, f)
        txt(c, l, 186, y + 73, "r", 23, SOFT, f)
        txt(c, v if isinstance(v, str) else gbp(v), 1090, y + 60, "b", 42, col, f * h, 1)
    B, K, w = 900, 0.138, 180
    Y = lambda v: B - (v - 24100) * K
    xa, xb, xc = 1196, 1414, 1632
    q = a * ap(t, t0 + 0.4)
    line(c, 1176, B, 1824, B, MUTED, q, 2)
    G0 = BAD["guar"][10]
    # the asset share
    e = io(P(t, on[3], on[3] + 0.8))
    f = q * lerp(0.35, 1, ap(t, on[2]))
    y1 = Y(lerp(M71["before"], LAST["share"], io(P(t, on[2], on[2] + 0.7))))
    rect(c, xa, y1, w, B - y1, TEAL, f, 4)
    torn(c, xa, B - 44, w, f)
    txt(c, gbp(LAST["share"]), xa + w / 2, y1 + 50, "b", 36, INK, a * ap(t, on[3]), 0.5)
    txt(c, "asset share", xa + w / 2, B + 38, "s", 27, TEAL, f, 0.5)
    g = a * ap(t, on[2]) * (1 - P(t, on[3], on[3] + 0.4))
    arrow(c, xa + w / 2, y1 - 24, xa + w / 2, y1 - 104, SOFT, g, 5, io(P(t, on[2], on[2] + 0.7)))
    wrap(c, ["£31 to the", "shareholders"], xa + w / 2, y1 - 158, "s", 27, SOFT, g, 0.5, 1.2)
    # the payout
    e = io(P(t, on[4], on[4] + 0.8))
    f = a * ap(t, on[4])
    y2 = Y(LAST["pay"])
    rect(c, xb, B - (B - y2) * e, w, (B - y2) * e, WHITE, f, 4)
    torn(c, xb, B - 44, w, f)
    txt(c, gbp(LAST["pay"]), xb + w / 2, y2 + 50, "b", 36, INK, f * P(e, 0.7, 1), 0.5)
    txt(c, "payout", xb + w / 2, B + 38, "s", 27, WHITE, f, 0.5)
    # the guaranteed amount, and the bonus on top of it
    f = q * lerp(0.35, 1, ap(t, on[1]))
    yg, yt = Y(G0), Y(LAST["guar"])
    rect(c, xc, yg, w, B - yg, BLUE, f, 4)
    torn(c, xc, B - 44, w, f)
    d = ap(t, on[1] + 0.1, 0.6)
    m = P(t, on[5], on[5] + 0.5)
    rect(c, xc, yt - 70 * (1 - d), w, yg - yt - 2, mix(PINK, BLUE, 0.6 * m), a * d, 4)
    txt(c, f"+{gbp(M71['bonus'])}", xc + w / 2, (yg + yt) / 2 + 9 - 70 * (1 - d), "b", 26, INK, a * d, 0.5)
    txt(c, gbp(LAST["guar"]), xc + w / 2, yt - 20, "b", 36, BLUE, a * ap(t, on[5]), 0.5)
    txt(c, "guaranteed", xc + w / 2, B + 38, "s", 27, BLUE, f, 0.5)
    # the reduction
    f = a * ap(t, on[6] - 0.5)
    line(c, xb, yt, xc, yt, BLUE, f, 3, [10, 8])
    hatch(c, xb, yt + 2, w, y2 - yt - 4, RED, f)
    rect(c, xb + 1, yt + 2, w - 2, y2 - yt - 4, RED, f, 4, 3)
    txt(c, "− " + gbp(LAST["mvr"]), xb + w / 2, (yt + y2) / 2 + 13, "b", 36, WHITE, a * ap(t, on[6]), 0.5)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    txt(c, "Projection[1]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.15)
    N = GOOD["n"]
    x0, y0, pw, ph = 190, 400, 27, 40
    go, on, ch = T("for seven"), T("But the bonus"), T("A built-in")
    k = month_at(t, [(t0 + 0.2, 0), (T("up to age"), 250), (T("one hundred", 0.5), N)])
    hot = ap(t, on)
    for i in range(N):
        x, y = x0 + i // 12 * pw, y0 + i % 12 * ph
        v = clamp(k - i)
        bonus = i % 12 == 11
        b = 0.35 + 0.6 * GOOD["pif"][i] ** 0.5  # fainter as fewer policies are left
        col = mix(TEAL, PINK, hot if bonus else 0)
        rect(
            c,
            x,
            y,
            pw - 4,
            ph - 5,
            mix(LINE, col, v),
            q * lerp(0.45, max(b, 0.8 * hot) if bonus else b * (1 - 0.35 * hot), v),
            4,
        )
    for g in range(60, 120, 10):
        txt(c, str(g), x0 + (g - 60) * pw + 11, 912, "r", 24, MUTED, q, 0.5)
    txt(c, "119", x0 + 59 * pw + 11, 912, "r", 24, MUTED, q, 0.5)
    txt(c, "age", x0 - 30, 912, "r", 24, MUTED, q, 1)
    for i in (0, 5, 11):
        txt(c, str(i + 1), x0 - 18, y0 + i * ph + 26, "r", 23, PINK if i == 11 and hot > 0.5 else MUTED, q, 1)
    txt(c, "month", x0 - 18, y0 - 18, "r", 23, MUTED, q, 1)
    f = a * ap(t, go - 0.3)
    txt(c, f"{int(min(k, N))}", 1806, 316, "b", 104, WHITE, f, 1)
    txt(c, "months calculated", 1806, 360, "r", 28, MUTED, f, 1)
    f = a * hot
    key(c, x0, 966, "the bonus is declared, once a year", PINK, f, 27)
    txt(c, "one column a year, one cell a month", 1806, 966, "r", 24, MUTED, q, 1)
    f = a * ap(t, ch)
    card(c, 190, 236, 830, 124, GREEN, f, 16)
    txt(c, "check_declaration_is_annual()", 226, 286, "M", 29, WHITE, f)
    txt(c, "2% every month would be 27% a year", 226, 332, "r", 27, SOFT, f)
    circ(c, 952, 298, 34, GREEN, f)
    check(c, 952, 298, 15, INK, f, io(P(t, ch + 0.2, ch + 0.7)), 6)


def s_markets(c, t, a, t0):
    T = lambda w, d=0: at("markets", w, d)
    head(c, t, a, t0, "The results", "One bond, two markets")
    txt(c, "to the tenth anniversary", 1824, 170, "r", 28, SOFT, a * ap(t, T("to its tenth")), 1)
    two, g1, e1, b1 = T("in two markets"), T("At seven"), T("it pays"), T("But if the fund")
    s1, p1, r1 = T("the asset share is"), T("The guarantee still"), T("The estate has")
    for j, (S, x, lab, col, n, ta, tb) in enumerate(
        (
            (GOOD, 96, "+7% a year", LIME, 1, g1, e1 - 0.1),
            (BAD, 984, "−15% a year", RED, 2, b1, s1 + 0.3),
        )
    ):
        q = a * ap(t, t0 + 0.3 + j * 0.2) * lerp(0.35, 1, max(ap(t, ta), ap(t, two + j * 0.25) * 0.5))
        card(c, x, 228, 840, 700, mix(LINE, col, 0.8 * ap(t, ta)), q, 20)
        w = tw(lab, "b", 42)
        txt(c, lab, x + 36, 292, "b", 42, col, q)
        txt(c, "every year", x + 36 + w + 18, 292, "r", 29, SOFT, q)
        txt(c, f"Projection[{n}]", x + 804, 290, "m", 25, MUTED, q, 1)
        X = lambda k: x + 104 + k / 60 * 470
        Y = lambda v: 866 - v / 42000 * 520
        grid(c, x + 104, x + 574, Y, [(v, kgbp(v)) for v in range(0, 41000, 10000)], q, 22)
        for y_ in range(5, 11):
            txt(c, str(y_), X((y_ - 5) * 12), 902, "r", 23, MUTED, q, 0.5)
        k = 60 * io(P(t, ta + 0.1, tb))
        L = {n_: [v] + S[n_][:60] for n_, v in zip(("share", "pay", "guar"), S["opening"])}
        if k > 0:
            poly(c, steps(L["guar"], k, X, Y), BLUE, a, 5)
            poly(c, path(L["share"], k, X, Y), TEAL, a, 7)
            poly(c, path(L["pay"], k, X, Y), WHITE, a, 4)
            circ(c, *path(L["share"], k, X, Y)[-1], 9, TEAL, a)
        # what the bond pays on the tenth anniversary
        xb, w = x + 616, 168
        sh, pays = S["share"][59], S["surrender"][59]
        e = io(P(t, tb, tb + 0.8))
        f = a * ap(t, tb)
        rect(c, xb, Y(sh * e), w, Y(0) - Y(sh * e), TEAL, f, 4)
        if j == 0:
            txt(c, gbp(pays), xb + w / 2, Y(sh) - 18, "b", 40, WHITE, f * P(e, 0.7, 1), 0.5)
            wrap(c, ["all of it", "earned"], xb + w / 2, Y(22000), "s", 30, INK, a * ap(t, T("all of it")), 0.5, 1.25)
            g = a * ap(t, T("The guarantee costs"))
            line(c, xb - 14, Y(S["guar"][59]), xb + w + 14, Y(S["guar"][59]), BLUE, g, 5)
            txt(c, "guaranteed", X(1), Y(25000) + 4, "s", 27, BLUE, a * ap(t, ta + 1.0))
            txt(c, "payout = asset share", X(3), Y(37000), "s", 27, WHITE, a * ap(t, ta + 1.2))
        else:
            txt(c, gbp(sh), xb + w / 2, Y(sh / 2) + 12, "b", 36, INK, f * P(e, 0.7, 1), 0.5)
            g = a * ap(t, r1 - 0.1)
            e = io(P(t, r1 - 0.1, r1 + 0.9))
            y1, y0 = Y(lerp(sh, pays, e)), Y(sh)
            hatch(c, xb, y1, w, y0 - y1 - 2, PURPLE, g)
            rect(c, xb + 1, y1 + 1, w - 2, y0 - y1 - 4, PURPLE, g, 4, 3)
            txt(c, gbp(pays - sh), xb + w / 2, (Y(pays) + y0) / 2 - 2, "b", 36, WHITE, g * P(e, 0.7, 1), 0.5)
            txt(c, "the estate", xb + w / 2, (Y(pays) + y0) / 2 + 34, "r", 26, SOFT, g * P(e, 0.7, 1), 0.5)
            g = a * ap(t, p1)
            line(c, xb - 14, Y(pays), xb + w + 14, Y(pays), BLUE, g, 5)
            txt(c, gbp(pays), xb + w / 2, Y(pays) - 18, "b", 40, WHITE, g, 0.5)
            txt(c, "guaranteed", X(60), Y(30000) - 12, "s", 27, BLUE, a * ap(t, ta + 1.0), 1)
            txt(c, "payout", X(35), Y(23200), "s", 27, WHITE, a * ap(t, ta + 1.4))
            txt(c, "asset share", X(21), Y(17000), "s", 27, TEAL, a * ap(t, ta + 1.4), 1)
    txt(c, "years since the bond was bought", 200, 980, "r", 23, MUTED, a * ap(t, t0 + 0.4))
    txt(c, "Every year at −15% is a stress test, not a forecast.", 1824, 980, "r", 23, MUTED, a * ap(t, b1), 1)


def s_window(c, t, a, t0):
    T = lambda w, d=0: at("window", w, d)
    head(c, t, a, t0, "The results", "The guarantee date")
    txt(c, "Projection[2], t = 107 to 131", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.2)
    ea, la, ru, on, le = T("A month earlier"), T("A month later"), T("So the model"), T("on that one"), T("one owner")
    M0, N, pw = 107, 25, 47
    X = lambda m: 200 + (m - M0) * pw
    Y1 = lambda v: 560 - v / 31000 * 300
    Y2 = lambda v: 920 - v / 85 * 232
    x1 = X(M0 + N)
    grid(c, 200, x1 + 10, Y1, [(v, kgbp(v)) for v in range(0, 31000, 10000)], q)
    grid(c, 200, x1 + 10, Y2, ((0, "0"), (40, "40"), (80, "80")), q)
    txt(c, "What leaving pays", 200, 236, "s", 29, WHITE, q)
    txt(c, "Owners who leave that month, of every 1,000", 200, 628, "s", 29, WHITE, q * lerp(0.5, 1, ap(t, ru)))
    for i in range(N):
        m = M0 + i
        g = m == 119
        f = a * ap(t, t0 + 0.25 + abs(m - 119) * 0.03)
        v = BAD["surrender"][m - 60]
        hot = {118: ap(t, ea), 120: ap(t, la)}.get(m, 0)
        rect(c, X(m) + 4, Y1(v), pw - 8, 560 - Y1(v), BLUE if g else mix(DIM, WHITE, max(hot, 0.35)), f, 4)
        n = 1000 * BAD["rate"][m - 60]
        e = ap(t, ru + 0.1 + i * 0.03) if not g else io(P(t, on - 0.1, on + 0.7))
        rect(c, X(m) + 4, Y2(n * e), pw - 8, 920 - Y2(n * e), BLUE if g else SOFT, a * P(e, 0, 0.1), 4)
    for m, tt, al in ((118, ea, 1), (120, la, 0)):
        f = a * ap(t, tt)
        v = BAD["surrender"][m - 60]
        txt(c, gbp(v), X(m) + pw / 2 + (-34 if al else 34), Y1(v) - 30, "b", 36, WHITE, f, al)
        txt(
            c,
            "a month earlier" if al else "a month later",
            X(m) + pw / 2 + (-34 if al else 34),
            Y1(v) - 74,
            "r",
            26,
            SOFT,
            f,
            al,
        )
    txt(c, gbp(BAD["surrender"][59]), X(119) + pw / 2, Y1(29010) - 18, "b", 36, BLUE, q, 0.5)
    txt(c, "tenth anniversary", X(119) + pw / 2, 964, "s", 27, BLUE, q, 0.5)
    txt(c, "79", X(119) + pw / 2, Y2(79) - 14, "b", 36, BLUE, a * ap(t, on + 0.5), 0.5)
    # one in thirteen
    f = a * ap(t, le)
    card(c, 1470, 640, 354, 290, BLUE, f, 18)
    for i in range(13):
        x, y = 1510 + i % 7 * 45 + (22 if i > 6 else 0), 690 + i // 7 * 96
        gone = i == 9
        col = BLUE if gone else DIM
        circ(c, x, y, 13, col, f)
        c.drawPath(_body(x, y), pt(col, f))
    txt(c, "1 in 13 leaves", 1647, 898, "b", 40, WHITE, f, 0.5)
    f = a * ap(t, t0 + 0.6)
    wrap(c, ["On one date, the", "guaranteed amount", "is paid in full."], 1480, 300, "r", 30, SOFT, f, 0, 1.36)


def _body(x, y):
    """shoulders under a head drawn at (x, y)"""
    p = skia.Path()
    p.moveTo(x - 19, y + 54)
    p.lineTo(x - 19, y + 36)
    p.quadTo(x - 19, y + 18, x, y + 18)
    p.quadTo(x + 19, y + 18, x + 19, y + 36)
    p.lineTo(x + 19, y + 54)
    p.close()
    return p


def s_endow(c, t, a, t0):
    T = lambda w, d=0: at("endow", w, d)
    head(c, t, a, t0, "The results", "The endowment")
    txt(c, "Projection[5]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    txt(c, "Example policy: male, 35", 1824, 170, "r", 28, SOFT, a * ap(t, t0 + 0.4), 1)
    q = a * ap(t, t0 + 0.2)
    X = lambda k: 200 + k / 300 * 1060
    Y = lambda v: 900 - v / 32000 * 640
    pr, gu, bo, fi, sh, so = (
        T("Sixty pounds"),
        T("Twenty thousand"),
        T("and bonuses lift"),
        T("At a steady"),
        T("just short"),
        T("So the guarantee"),
    )
    grid(c, 200, 1260, Y, [(v, kgbp(v)) for v in range(0, 31000, 10000)], q)
    for y in range(0, 26, 5):
        txt(c, str(y), X(12 * y), 938, "r", 24, MUTED, q, 0.5)
    txt(c, "years", 1260, 976, "r", 23, MUTED, q, 1)
    E = {k: [v] + ENDOW[k] for k, v in (("share", 0.0), ("guar", 20000.0))}
    e = io(P(t, pr, gu - 0.1))
    L = [(X(0), Y(0)), (X(300 * e), Y(18000 * e))]
    if e > 0:
        area(c, L, [(X(0), Y(0)), (X(300 * e), Y(0))], AMBER, a * 0.3)
        poly(c, L, AMBER, a, 5)
    txt(c, "paid in, £18,000", X(295), Y(11000), "s", 28, AMBER, a * ap(t, T("for twenty-five")), 1)
    k = 300 * io(P(t, bo, T("twenty-nine", 0.5)))
    f = a * ap(t, gu)
    line(c, X(0), Y(20000), lerp(X(0), X(300), io(P(t, gu, gu + 0.8))), Y(20000), BLUE, f, 5, [12, 10])
    txt(c, "£20,000 guaranteed from the start", X(6), Y(20000) + 40, "s", 28, BLUE, f)
    if k > 0:
        S = steps(E["guar"], k, X, Y)
        area(c, S, [(x, Y(20000)) for x, _ in S], PINK, a * 0.4)
        poly(c, S, BLUE, a, 6)
    txt(c, "bonuses", X(232), Y(22300), "s", 30, WHITE, a * ap(t, bo + 0.6), 0.5)
    k = 300 * io(P(t, fi, sh - 0.1))
    if k > 0:
        poly(c, path(E["share"], k, X, Y), TEAL, a, 7)
        circ(c, *path(E["share"], k, X, Y)[-1], 10, TEAL, a)
    txt(c, "asset share, at 5% a year", X(128), Y(5600), "s", 28, TEAL, a * ap(t, T("the asset share")))
    line(c, X(127), Y(5600) - 14, X(112), Y(E["share"][112]) + 10, TEAL, a * ap(t, T("the asset share")), 3)
    # what is paid at the end
    xb, w = 1360, 190
    sh_, pays = ENDOW["share"][-1], ENDOW["maturity"]
    line(c, xb - 20, 900, 1824, 900, MUTED, q, 2)
    e = io(P(t, sh - 0.2, sh + 0.6))
    f = a * ap(t, sh - 0.2)
    rect(c, xb, 900 - (900 - Y(sh_)) * e, w, (900 - Y(sh_)) * e, TEAL, f, 4)
    txt(c, gbp(sh_), xb + w / 2, Y(sh_) + 54, "b", 38, INK, f * P(e, 0.7, 1), 0.5)
    wrap(c, ["asset", "share"], xb + w / 2, Y(sh_) + 94, "r", 27, INK, f * P(e, 0.7, 1), 0.5, 1.2)
    f = a * ap(t, so)
    z = io(P(t, so, so + 0.5))
    rect(c, xb, Y(pays), w, (Y(sh_) - Y(pays) - 2) * z, PURPLE, f, 2)
    txt(c, gbp(pays), xb + w / 2, Y(pays) - 22, "b", 46, WHITE, f, 0.5)
    txt(c, "paid out after 25 years", xb + w / 2, 938, "r", 26, SOFT, f, 0.5)
    line(c, xb + w + 6, (Y(sh_) + Y(pays)) / 2, xb + w + 40, (Y(sh_) + Y(pays)) / 2, PURPLE, f, 3)
    txt(c, gbp(pays - sh_), xb + w + 52, Y(pays) + 16, "b", 44, PURPLE, f)
    wrap(c, ["from the", "estate"], xb + w + 52, Y(pays) + 56, "r", 28, SOFT, f)


CF = {
    k: [sum(ENDOW[k][12 * y : 12 * y + 12]) for y in range(25)]
    for k in ("prem", "exp", "st", "out_surrender", "out_death")
}
MAT = ENDOW["out_maturity"]


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The cash flows")
    txt(c, "Projection[5], for each policy sold", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    q = a * ap(t, t0 + 0.2)
    al, wg, pr, su, de, th, mo = (
        T("every amount"),
        T("is weighted"),
        T("twenty-five years"),
        T("some early"),
        T("a few deaths"),
        T("Then, in the"),
        T("more than half"),
    )
    z = io(P(t, th + 0.1, mo + 0.2))  # the scale opens up to show the last payment
    K = math.exp(lerp(math.log(0.46), math.log(0.0325), z))  # pixels for a pound
    Z = lerp(596, 360, z)  # where zero is
    X = lambda y: 200 + y * 50
    line(c, 190, Z, 1470, Z, MUTED, q, 2)
    for v in range(-16000, 1, 4000) if z > 0.5 else (-600, -400, -200, 200, 400, 600):
        y = Z - v * K
        if 226 < y < 930 and v:
            g = q * (P(z, 0.55, 0.9) if z > 0.5 else 1 - P(z, 0.05, 0.4))
            line(c, 190, y, 1470, y, LINE, g, 1.5)
            txt(c, gbp(v) if abs(v) < 1000 else kgbp(v), 176, y + 8, "r", 23, MUTED, g, 1)
    m = 299 * io(P(t, wg, T("in force", 0.5)))  # the months for which the share still in force is known
    f = a * (1 - P(z, 0, 0.3))
    txt(c, "£720 a year, if nobody left", X(25) - 5, Z - 720 * K - 16, "r", 26, AMBER, f * ap(t, al + 0.3), 1)
    for y in range(25):
        h = 720 * K
        rect(c, X(y) + 6, Z - h, 38, h, AMBER, f * ap(t, al + y * 0.03) * 0.75, 3, 2)
        h = CF["prem"][y] * K * out(clamp(m / 12 - y + 0.1) if m else 0)
        rect(c, X(y) + 5, Z - h, 40, h, AMBER, a * lerp(0.5, 1, ap(t, pr + y * 0.045, 0.4)), 3)
        d = Z + 2
        for n, col, tt in (
            ("out_surrender", TEAL, su),
            ("out_death", BLUE, de),
            ("exp", SOFT, de + 0.5),
            ("st", MUTED, de + 0.5),
        ):
            e = ap(t, tt + y * 0.02, 0.4)
            h = CF[n][y] * K * e
            rect(c, X(y) + 5, d, 40, h, col, a * P(e, 0, 0.1), 0)
            d += h
    f = a * ap(t, mo - 0.1)
    h = MAT * K * io(P(t, mo - 0.1, mo + 0.9))
    rect(c, X(24) + 5, d, 40, h, BLUE, f, 3)
    txt(c, "£15,700", X(24) - 16, d + h - 42, "b", 46, WHITE, f, 1)
    txt(c, "paid to the 54% who stayed", X(24) - 16, d + h - 2, "r", 28, SOFT, f, 1)
    for y in range(0, 25, 4):
        txt(c, str(y + 1), X(y) + 25, 966, "r", 24, MUTED, q, 0.5)
    txt(c, "year", 176, 966, "r", 24, MUTED, q, 1)
    # the panel: the share of policies in force, and the key
    x = 1520
    f = a * ap(t, t0 + 0.5)
    card(c, x, 236, 304, 330, LINE, f, 18)
    i = int(m)
    txt(c, "still in force", x + 28, 284, "r", 27, SOFT, f)
    pf = ENDOW["pif"][i] if t < mo + 0.2 else ENDOW["ends"]
    txt(c, f"{100 * pf:.0f}%", x + 28, 362, "b", 66, WHITE, f)
    for j in range(25):
        v = ENDOW["pif"][12 * j]
        rect(c, x + 28 + j * 10, 530 - 140 * v, 7, 140 * v, mix(LINE, WHITE, clamp(i / 12 - j + 1)), f, 1)
    y = 628
    for l, col, tt in (
        ("premiums", AMBER, pr),
        ("surrenders", TEAL, su),
        ("deaths, maturity", BLUE, de),
        ("expenses", SOFT, de + 0.5),
        ("shareholders", MUTED, de + 0.5),
    ):
        key(c, x + 4, y, l, col, a * ap(t, tt), 27)
        y += 50
    wrap(c, ["before the fund’s own", "investment return"], x + 4, 900, "r", 24, MUTED, a * ap(t, de + 0.8))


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
            ("WP_UK_S", "the model", "the model"),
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
    txt(c, "uklib/products/with_profits", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "smooth"), ("The model", "model", "repeat"), ("The results", "markets", "cash")],
)
