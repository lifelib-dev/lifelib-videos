"""Pension Annuity explainer: the product, and the PA_UK_S model of uklib."""

import math

import skia

from videokit import *

film = Film(__file__, hold=dict(grow=0.7, half=0.4, early=0.4, match=0.4))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber the pension pot and the price, teal him and his income, pink her and her
# half, blue money paid because he died early, lime growth (yearly rises, and what investments earn), red deaths,
# purple the income with a cap, grey expenses.
D = film.data
C, LONG, B, M = D["2"], D["long"], D["basis"], D["now"]  # the contract of the video, one value per month
AGE1, AGE2 = (int(v) for v in B["ages"])
N = C["n"]
NY = N // 12
POT = B["price"] / 0.75
gbp = lambda v, d=0: f"{'−' if v < 0 else ''}£{abs(v):,.{d}f}"
pct = lambda v, d=1: f"{100 * v:.{d}f}%".replace("-", "−")
yearly = lambda s: [sum(s[12 * i : 12 * i + 12]) for i in range(len(s) // 12)]


# ---------- shapes ----------
def cross(c, x, y, s, col, a=1.0, w=5, p=1.0):
    e, f = clamp(p * 2), clamp(p * 2 - 1)
    if e > 0:
        line(c, x - s, y - s, lerp(x - s, x + s, e), lerp(y - s, y + s, e), col, a, w)
    if f > 0:
        line(c, x + s, y - s, lerp(x + s, x - s, f), lerp(y - s, y + s, f), col, a, w)


def person(c, x, y, h, col, a, gone=0.0):
    """a small standing figure, (x, y) = between the feet, h = height; `gone` leaves only an outline"""
    if a < 0.004:
        return
    r = h * 0.2
    b = skia.RRect()
    b.setRectRadii(
        skia.Rect.MakeLTRB(x - r, y - h * 0.64, x + r, y), [(r, r), (r, r), (h * 0.05, h * 0.05), (h * 0.05, h * 0.05)]
    )
    for p in (pt(col, a * lerp(1, 0.1, gone)), pt(col, a * 0.6 * gone, 2.5)):
        c.drawCircle(x, y - h * 0.84, h * 0.16, p)
        c.drawRRect(b, p)


def jar(x, y, w, h):
    """the outline of a pension pot: a jar with shoulders and a neck, (x, y) = top left"""
    n, r = w * 0.16, w * 0.2
    p = skia.Path()
    p.moveTo(x + n, y)
    p.lineTo(x + n, y + h * 0.05)
    p.cubicTo(x + n, y + h * 0.15, x, y + h * 0.12, x, y + h * 0.3)
    p.lineTo(x, y + h - r)
    p.quadTo(x, y + h, x + r, y + h)
    p.lineTo(x + w - r, y + h)
    p.quadTo(x + w, y + h, x + w, y + h - r)
    p.lineTo(x + w, y + h * 0.3)
    p.cubicTo(x + w, y + h * 0.12, x + w - n, y + h * 0.15, x + w - n, y + h * 0.05)
    p.lineTo(x + w - n, y)
    p.close()
    return p


FULL = 0.72  # how high a full pot stands, as a share of its height


def pot(c, x, y, w, h, fills, t, a, mark=True):
    """a pension pot with layers of money in it: fills = (share of the full pot, colour) from the bottom up"""
    if a < 0.004:
        return
    body = jar(x, y, w, h)
    c.drawPath(body, pt(INK, a * 0.75))
    top, layers = y + h, []
    for v, col in fills:
        if v * h * FULL > 0.5:
            top -= v * h * FULL
            layers.append((top, col, min(5, v * h * 0.18)))
    c.save()
    c.clipPath(body, True)
    for s, col, am in reversed(layers):
        p = skia.Path()
        p.moveTo(x, y + h)
        for i in range(41):
            u = i / 40
            p.lineTo(x + w * u, s + am * math.sin(u * 9 + t * 2.4) * 0.7 + am * math.sin(u * 5 - t * 1.7) * 0.5)
        p.lineTo(x + w, y + h)
        p.close()
        dark = [int(v * 0.55) for v in col]
        g = skia.GradientShader.MakeLinear(
            [(0, s), (0, y + h)], [skia.Color(*[int(v) for v in col], int(240 * a)), skia.Color(*dark, int(240 * a))]
        )
        c.drawPath(p, skia.Paint(AntiAlias=True, Shader=g))
    c.restore()
    c.drawPath(body, pt(SOFT, a * 0.85, 5, True))
    rect(c, x + w * 0.1, y - h * 0.05, w * 0.8, h * 0.065, SOFT, a, h * 0.03)
    if mark:  # a pound sign, dark where the money is and amber where it is not
        z, my = w * 0.56, y + h * 0.78
        for k, col in ((0, AMBER), (1, INK)):
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(x, top if k else y, x + w, y + h if k else top))
            txt(c, "£", x + w / 2, my, "b", z, col, a * (0.9 if k else 0.5), 0.5)
            c.restore()


def label(c, x, y, s, col, a, z=26, al=0.5):
    """a text on a dark rounded plate; (x, y) = its anchor and baseline"""
    w = tw(s, "s", z) + z * 1.1
    rect(c, x - al * w, y - z * 1.12, w, z * 1.62, INK, a, 10)
    rect(c, x - al * w, y - z * 1.12, w, z * 1.62, col, a, 10, 2.5)
    txt(c, s, x - al * w + z * 0.55, y, "s", z, WHITE, a)


CHOICE = (("+3% a year", LIME), ("half to his wife", PINK), ("value protection", BLUE))


def choices(c, t, a, on):
    """top right: the options of the contract in this video, ticked when the narration reaches them"""
    x = 1824
    for (s, col), t1 in reversed(list(zip(CHOICE, on))):
        w = tw(s, "s", 25) + 74
        x -= w
        h = ap(t, t1)
        rect(c, x, 118, w, 50, mix(PANEL, mix(PANEL, col, 0.24), h), a, 25)
        rect(c, x, 118, w, 50, mix(LINE, col, h), a, 25, 2.5)
        circ(c, x + 28, 143, 12, DIM, a * (1 - h), 2.5)
        check(c, x + 28, 143, 10, col, a * (h > 0), P(t, t1, t1 + 0.35), 4)
        txt(c, s, x + 52, 152, "s", 25, mix(MUTED, WHITE, h), a)
        x -= 14
    txt(c, "The contract in this video", 1824, 98, "r", 25, MUTED, a, 1)


NEVER, DONE = 1e9, -1e9


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "United Kingdom", 104, 236 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Pension", "Annuity")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 412 + i * 180 + 30 * (1 - v), "b", 176, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 728 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uklib · PA_UK_S", 104, 806 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # the pot is handed over, and an income comes out of it that has no end in sight
    Z, X, n = 790, lambda i: 1326 + i * 20.2, 26
    f = a * ap(t, 0.5, 0.8)
    line(c, 1040, Z, 1850, Z, MUTED, f, 3)
    go = T("turns", 0.1)
    pot(c, 1060, 486, 206, 300, [(1 - io(P(t, go, go + 1.9)), AMBER)], t, f)
    for i in range(n):
        s = go + 0.05 + i * 0.07
        h = 128 * 1.03**i
        fade = min(1, (n - i) / 9)
        e = out(P(t, s + 0.9, s + 1.4))
        rect(c, X(i), Z - h * e, 14.5, h * e, TEAL, a * fade, 3)
        v = P(t, s, s + 0.95)
        if 0 < v < 1 and i % 2 == 0:
            q = io(v)
            x0, y0, x1, y1 = 1163, 478, X(i) + 7, Z - h
            xm, ym = (x0 + x1) / 2, 300
            px = (1 - q) ** 2 * x0 + 2 * q * (1 - q) * xm + q * q * x1
            py = (1 - q) ** 2 * y0 + 2 * q * (1 - q) * ym + q * q * y1
            circ(c, px, py, 8, mix(AMBER, TEAL, q), a * fade * min(1, 8 * v, 8 * (1 - v)))
    txt(c, "Pension pot", 1163, Z + 54, "s", 34, AMBER, a * ap(t, T("pension pot")), 0.5)
    txt(c, "Income for life", X(0), Z + 54, "s", 34, TEAL, a * ap(t, T("income for")))


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "From a pension pot to an income")
    qu, rest, buys, inc, st = (T(w, -0.1) for w in ("a quarter", "The rest", "buys", "In return", "It starts"))
    Z = 650
    f = a * ap(t, T("a man"))
    line(c, 96, Z, 470, Z, MUTED, f, 2)
    person(c, 150, Z - 3, 190, TEAL, f)
    txt(c, str(AGE1), 150, Z - 214, "b", 46, WHITE, f, 0.5)
    # the pot: a quarter goes to cash, and the rest buys the annuity
    f = a * ap(t, T("with a hundred"))
    cash = io(P(t, T("in cash", -0.1), T("tax-free", 0.5)))
    spent = io(P(t, buys, buys + 1.1))
    x, y, w, h = 236, 334, 214, 313
    mark = ap(t, qu)
    fills = [(0.75 * (1 - spent), AMBER), (0.25 * (1 - cash), mix(AMBER, GREEN, mark))] if mark else [(1, AMBER)]
    lvl = lambda v: y + h - v * h * FULL
    for part in ("line", "dots"):
        g = a * ap(t, qu) * (1 if part == "line" else P(t, T("in cash", -0.3), T("in cash")) * (cash < 1))
        pipe(c, [(x + w, lvl(0.875)), (520, lvl(0.875)), (520, 365), (580, 365)], t, GREEN, g, 4, 0.9, 8, part)
        g = a * ap(t, rest) * (1 if part == "line" else P(t, buys - 0.2, buys + 0.1) * (spent < 1))
        pipe(c, [(x + w, 560), (580, 560)], t, AMBER, g, 4, 1.1, 8, part)
    pot(c, x, y, w, h, fills, t, f)
    line(c, x + 4, lvl(0.75), x + w - 4, lvl(0.75), INK, a * mark * (1 - cash), 3, [8, 8])
    txt(c, gbp(POT), x + w / 2, 298, "b", 48, AMBER, f, 0.5)
    txt(c, "in his pension pot", x + w / 2, 690, "r", 28, SOFT, f, 0.5)
    g = a * ap(t, T("in cash", -0.1))
    txt(c, "a quarter", 580, 286, "s", 28, GREEN, a * mark)
    card(c, 580, 302, 330, 126, GREEN, g, 16, INK)
    txt(c, gbp(POT - B["price"]), 606, 364, "b", 50, GREEN, g)
    txt(c, "in cash, tax-free", 606, 404, "r", 28, SOFT, g)
    txt(c, "at most £268,275 in all", 580, 462, "r", 24, MUTED, g)
    g = a * ap(t, rest)
    card(c, 580, 494, 330, 132, AMBER, g, 16, INK)
    txt(c, gbp(B["price"]), 606, 559, "b", 54, AMBER, g)
    txt(c, "buys the annuity", 606, 601, "r", 28, SOFT, a * ap(t, buys))
    arrow(c, 922, 560, 990, 560, TEAL, a * (t > inc), 5, io(P(t, inc, inc + 0.5)))
    # the income, for as long as he lives
    X, k, n = lambda i: 1022 + i * 26.8, 0.0236, 30
    line(c, 1010, Z, 1824, Z, MUTED, a * ap(t, inc), 2)
    walk = month_at(t, [(inc + 0.6, 0), (T("he lives", 0.7), n - 2)])
    for i in range(n):
        e = out(P(t, inc + 0.25 + i * 0.045, inc + 0.75 + i * 0.045))
        v = B["yearly"][i] * k * e
        rect(c, X(i), Z - v, 20.5, v, TEAL, a * min(1, (n - i) / 11), 3)
        if i % 5 == 0:
            txt(c, str(AGE1 + i), X(i) + 10, Z + 38, "r", 25, MUTED, a * ap(t, inc + 0.3), 0.5)
    i = int(walk)
    top = lerp(B["yearly"][i], B["yearly"][i + 1], walk - i) * k
    f = a * ap(t, inc + 0.5) * (1 - P(walk, n - 7, n - 2) * 0.55)
    person(c, X(walk) + 10, Z - top - 3, 82, WHITE, f)
    txt(c, str(AGE1 + int(walk + 0.02)), X(walk) + 10, Z - top - 97, "b", 31, WHITE, f, 0.5)
    txt(c, "An income for life", 1022, 290, "s", 38, WHITE, a * ap(t, inc + 0.2))
    f = a * ap(t, st)
    txt(c, gbp(B["income"]), 1022, 376, "b", 76, TEAL, f)
    txt(c, "a year at the start", 1022, 420, "r", 30, SOFT, f)
    txt(c, "An example contract in uklib, not a quote", 1824, 986, "r", 24, MUTED, f, 1)
    line(c, X(0) + 10, 440, X(0) + 10, Z - B["yearly"][0] * k - 8, TEAL, f, 2.5, [6, 8])
    # after thirty days there is no way back
    days, back, good, none = (T(w, -0.1) for w in ("But after", "there is no way", "The terms", "nothing to cash"))
    for j, (l1, l2, s, col) in enumerate(
        (
            ("30 days", "to change his mind", days, WHITE),
            ("Fixed for good", "no term can be changed", good, WHITE),
            ("Nothing to cash in", "no surrender value, ever", none, WHITE),
        )
    ):
        f = a * ap(t, s)
        cx = 96 + j * 584
        card(c, cx, 742, 560, 206, LINE, f, 18)
        tx = cx + (30 if j == 0 else 150)
        txt(c, l1, tx, 822 if j == 0 else 838, "b", 54 if j == 0 else 42, col, f)
        txt(c, l2, tx, 866 if j == 0 else 884, "r", 29, SOFT, f)
        if j == 0:
            gone = P(t, days + 0.4, back) * 30
            for d in range(30):
                rect(c, cx + 312 + d % 10 * 23.4, 782 + d // 10 * 23.4, 18, 18, mix(AMBER, LINE, clamp(gone - d)), f, 4)
            txt(c, "then no way back", tx, 918, "s", 30, RED, a * ap(t, back))
        elif j == 1:
            lock(c, cx + 84, 858, 62, TEAL, f)
        else:
            circ(c, cx + 84, 845, 42, RED, f * 0.22)
            cross(c, cx + 84, 845, 17, RED, f, 7, P(t, none + 0.1, none + 0.5))


G = D["rpi"]
KINDS = (
    # name, what it does, data, colour, when it is named, how far its start moves in the last picture, and the label for that
    ("Level", "the same every year", "level", WHITE, "stay level", 1.34, "starts highest"),
    ("Fixed rises", "here, 3% every year", "fixed", TEAL, "rise by", 0.98, "starts lower"),
    ("RPI", "rises with prices", "rpi", LIME, "follow RPI", 0.8, "starts lowest"),
    ("RPI, capped", "at most 5% a year", "lpi", PURPLE, "Another version", 0.87, "starts lower"),
)


def stairs(v, u, X, Y):
    """a yearly amount drawn as steps, up to the time u in years"""
    p = [(X(0), Y(v[0]))]
    for i in range(1, int(u) + 1):
        p += [(X(i), Y(v[i - 1])), (X(i), Y(v[i]))]
    return p + [(X(u), Y(v[int(u)]))]


def s_grow(c, t, a, t0):
    T = lambda w, d=0: at("grow", w, d)
    head(c, t, a, t0, "His choices", "Should the income grow?")
    choices(c, t, a * ap(t, t0 + 0.3), (T("here, three", 0.3), NEVER, NEVER))
    q = a * ap(t, t0 + 0.3)
    fall, peak, ver, y22, more = (
        T(w, -0.1) for w in ("If prices", "until the index", "Another", "In 2022", "And the more")
    )
    z = io(P(t, fall - 0.1, fall + 1.1)) * (1 - io(P(t, ver - 0.5, ver + 0.5)))  # into the years around 2009, and back
    shift = io(P(t, more + 0.1, more + 1.2))
    x0, x1, yt, yb = 190, 1180, 262, 672
    ua, ub = lerp(0, 1.35, z), lerp(20.45, 5.45, z)
    va, vb = lerp(lerp(4800, 5560, z), 3700, shift), lerp(lerp(11900, 6430, z), 10400, shift)
    X = lambda i: x0 + (i - ua) / (ub - ua) * (x1 - x0)
    Y = lambda v: yb - (v - va) / (vb - va) * (yb - yt)
    txt(c, "Income a year, if it had started in September 2006", x0, 238, "s", 28, WHITE, q * (1 - P(shift, 0, 0.4)))
    txt(c, "The same price, and a different start (not to scale)", x0, 238, "s", 28, WHITE, q * P(shift, 0.6, 1))
    num = q * (1 - shift)
    for v, g in [(v, 1 - z) for v in (6000, 8000, 10000)] + [(v, z) for v in (5600, 5800, 6000, 6200)]:
        line(c, x0, Y(v), x1, Y(v), LINE, q * g * P(Y(v), yt - 1, yt + 10), 1.3)
        txt(c, gbp(v), x0 - 14, Y(v) + 8, "r", 24, MUTED, num * g, 1)
    line(c, x0, yb, x1, yb, MUTED, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(x0 - 2, yt - 34, x1 + 14, yb + 2))
    f = a * z * ap(t, T("as they did", 0.2))
    real = [B["income"] * v / G["index"][0] for v in G["index"]]  # what the index alone would pay
    area(c, [(X(3), Y(G["rpi"][3])), (X(4), Y(G["rpi"][3]))], [(X(3), Y(real[3])), (X(4), Y(real[3]))], RED, f * 0.3)
    poly(c, stairs(real, 5.45, X, Y), LIME, f * 0.8, 3, 1, [4, 9])
    for j, (_, _, key, col, w_, k, _) in enumerate(KINDS):
        s = T(w_, 0.0)
        u = 20 * io(P(t, s, s + (0.9, 1.5, 1.9, 1.6)[j]))
        if u <= 0:
            continue
        lit = 1 - 0.72 * z * (j != 2)
        p = stairs([v * lerp(1, k, shift) for v in G[key]], u, X, Y)
        poly(c, p, INK, a * 0.5 * lit, 10)
        poly(c, p, col, a * lit, 6)
        circ(c, *p[-1], 8, col, a * lit)
    c.restore()
    g = a * z * ap(t, T("it is frozen", 0.1))
    txt(c, "frozen", X(3.5), Y(G["rpi"][3]) - 18, "s", 32, WHITE, g, 0.5)
    txt(c, "the index fell", X(3.5), Y(real[3]) + 38, "r", 27, LIME, f, 0.5)
    g = a * z * ap(t, peak)
    line(c, X(4) - 8, Y(G["rpi"][3]), x1, Y(G["rpi"][3]), WHITE, g, 2.5, [5, 8])
    txt(c, "its old peak", x1, Y(G["rpi"][3]) + 34, "r", 27, SOFT, g, 1)
    # what happened to prices, year by year
    Z, k = 868, 1040
    f = a * ap(t, T("RPI", 0.1)) * (1 - shift * 0.75)
    txt(c, "RPI, change over the year to September", x0, 726, "s", 28, LIME, f)
    line(c, x0, Z, x1, Z, MUTED, f, 2)
    hw = (X(1) - X(0)) * 0.34
    cap = ap(t, T("caps"))
    for i in range(1, 21):
        if not ua - 0.4 < i < ub + 0.4:
            continue
        r = G["rate"][i]
        e = out(P(t, T("RPI", 0.2) + i * 0.06, T("RPI", 0.6) + i * 0.06))
        hh = abs(r) * k * e
        bad, top22 = r < 0, i == 16
        col = mix(LIME, RED, bad)
        g = f * lerp(lerp(0.75, 1, z), 1, top22 * ap(t, y22))
        cx0, cx1 = max(x0, X(i) - hw), min(x1, X(i) + hw)
        rect(c, cx0, Z if bad else Z - hh, cx1 - cx0, hh, col, g, 3)
        over = max(0, r - G["cap"]) * k * e
        if over > 1:  # what the cap cuts off
            rect(c, cx0, Z - hh, cx1 - cx0, over, INK, a * cap * 0.72 * (1 - shift * 0.75), 3)
            rect(c, cx0, Z - hh, cx1 - cx0, over, PURPLE, a * cap * (1 - shift * 0.75), 3, 2)
        txt(
            c,
            pct(r),
            X(i),
            Z - (0 if bad else hh) - 13,
            "s",
            27,
            RED if bad else WHITE,
            f * P(z, 0.75, 1) * (1 < i < 6),
            0.5,
        )
        if top22:
            txt(c, pct(r), X(i), Z - hh - 12, "b", 34, WHITE, f * ap(t, y22) * (1 - z), 0.5)
    line(c, x0, Z - G["cap"] * k, x1, Z - G["cap"] * k, PURPLE, a * cap * (1 - shift * 0.75), 3, [9, 9])
    txt(c, "5%", x0 - 14, Z - G["cap"] * k + 9, "b", 29, PURPLE, a * cap * (1 - shift * 0.75), 1)
    for i in range(21):
        if ua - 0.05 <= i <= ub:
            g = P(z, 0.75, 1) if i % 4 else 1
            txt(c, str(G["year0"] + i), X(i), Z + 62, "r", 24, MUTED, q * g * (1 - shift * 0.75), 0.5)
    # the four kinds
    for j, (n, l, key, col, w_, k, st) in enumerate(KINDS):
        s = T(w_, -0.1)
        f = a * lerp(0.3, 1, ap(t, s)) * ap(t, t0 + 0.35 + j * 0.08)
        y = 226 + j * 164
        card(c, 1250, y, 574, 148, mix(LINE, col, ap(t, s)), f, 16)
        line(c, 1284, y + 48, 1322, y + 48, col, f, 8)
        txt(c, n, 1344, y + 60, "s", 37, WHITE, f)
        txt(c, l, 1278, y + 108, "r", 28, SOFT, f)
        g = a * ap(t, s + (0.9, 1.5, 1.9, 1.6)[j] - 0.2) * (1 - P(t, more, more + 0.3))
        txt(c, gbp(G[key][20]), 1798, y + 68, "b", 46, col, g, 1)
        txt(c, "after 20 years", 1798, y + 108, "r", 25, MUTED, g, 1)
        g = a * ap(t, more + 0.5)
        txt(c, st, 1798, y + 68, "s", 34, col, g, 1)
    f = q * ap(t, T("RPI", 0.2))
    txt(
        c, "To compare them, all four start at £5,400 here.", 1250, 908, "r", 24, SOFT, f * (1 - P(t, more, more + 0.3))
    )
    txt(c, "Past RPI: Office for National Statistics, Open", 1250, 944, "r", 24, MUTED, f)
    txt(c, "Government Licence v3.0. uklib assumes 3%.", 1250, 974, "r", 24, MUTED, f)


DIES1, DIES2 = C["died"]  # the average ages at death in the model: 88 and 92


def s_half(c, t, a, t0):
    T = lambda w, d=0: at("half", w, d)
    head(c, t, a, t0, "His choices", "When he dies")
    choices(c, t, a * ap(t, t0 + 0.2), (DONE, T("here, half", 0.4), NEVER))
    q = a * ap(t, t0 + 0.2)
    Z, k, X = 868, 0.0345, lambda i: 204 + i * 51.4
    n1, n2 = int(DIES1) - AGE1, int(DIES2 + 0.1) - AGE2
    dead, add, half, end = T("On its", -0.1), T("So he can", -0.1), T("here, half", -0.1), T("her life", 0.2)
    v = B["yearly"]
    line(c, 190, Z, 1824, Z, MUTED, q, 2)
    for i in range(0, 31, 5):
        txt(c, str(AGE1 + i), X(i) + 22, Z + 38, "r", 26, TEAL, q, 0.5)
        txt(c, str(AGE2 + i), X(i) + 22, Z + 76, "r", 26, PINK, q, 0.5)
    txt(c, "his age", 184, Z + 38, "r", 25, TEAL, q, 1)
    txt(c, "her age", 184, Z + 76, "r", 25, PINK, q, 1)
    g1 = month_at(t, [(t0 + 0.35, 0), (dead + 0.1, n1 - 1)])
    for i in range(n1):
        e = out(clamp((g1 - i) * 1.3 + 1)) * ap(t, t0 + 0.2, 0.3)
        rect(c, X(i), Z - v[i] * k * e, 44.5, v[i] * k * e, TEAL, a, 4)
    g2 = month_at(t, [(add + 0.5, n1 - 1), (add + 1.1, n1), (half, n1), (end, n2 - 1)])
    for i in range(n1, n2):
        g = a * ap(t, half + (i - n1) * 0.04)
        rect(c, X(i), Z - v[i] * k, 44.5, v[i] * k, TEAL, g * 0.1, 4)
        rect(c, X(i), Z - v[i] * k, 44.5, v[i] * k, TEAL, g * 0.55, 4, 2)
        e = out(clamp((g2 - i) * 1.3 + 1)) * (t > add)
        rect(c, X(i), Z - v[i] * k / 2 * e, 44.5, v[i] * k / 2 * e, PINK, a, 4)
    # the two of them walk on the income, she a step behind him
    die = P(t, dead + 0.15, dead + 0.6)
    step = lambda g: lerp(v[int(g)], v[min(int(g) + 1, len(v) - 1)], g - int(g)) * k
    y1 = Z - step(g1) - 3
    f = a * ap(t, t0 + 0.3)
    person(c, X(g1) + 23, y1, 96, TEAL, f * (1 - 0.35 * die), die)
    cross(c, X(g1) + 23, y1 - 50, 25, RED, f, 7, die)
    txt(c, str(AGE1 + int(g1 + 0.02) + (1 if die > 0.5 else 0)), X(g1) + 23, y1 - 110, "b", 33, TEAL, f, 0.5)
    h2 = g1 - 1 if t < add else g2
    if h2 < n1 - 0.999:
        y2 = Z - step(max(0, h2)) - 3 if h2 >= 0 else Z - v[0] * k - 3
    else:  # down from his last bar to her half
        y2 = Z - lerp(v[n1 - 1], v[n1] / 2, io(h2 - (n1 - 1))) * k - 3 if h2 < n1 else Z - step(h2) / 2 - 3
    f2 = f * lerp(1, 0.25, P(t, end + 0.1, end + 0.5))
    hx = X(h2) + 23 if t >= add else X(g1) - 23 - 7
    if t >= add:
        hx = lerp(X(n1 - 1) - 30, X(h2) + 23, io(P(t, add + 0.5, add + 1.1)))
    person(c, hx, y2, 90, PINK, f2)
    her = max(n1, int(h2 + 0.02)) + (t > end + 0.1) if t >= add else int(g1 + 0.02) + (die > 0.5)
    away = P(t, add + 0.45, add + 0.6) - P(t, add + 0.95, add + 1.1)  # no age while she crosses his last bar
    txt(c, str(AGE2 + her), hx, y2 - 104, "b", 33, PINK, f * (1 - away), 0.5)
    txt(c, f"{gbp(v[0])} a year", X(0), Z - v[0] * k - 148, "s", 34, TEAL, q * P(g1, 8, 11))
    f = a * ap(t, T("just stops", -0.1)) * (1 - P(t, add, add + 0.3))
    txt(c, "nothing more", X(n1) + 30, 720, "s", 40, RED, f)
    f = a * ap(t, half)
    txt(c, "50%", X(26) + 22, 342, "b", 84, PINK, f, 0.5)
    txt(c, "of his income", X(26) + 22, 388, "r", 30, SOFT, f, 0.5)
    for j, (l1, l2, s, col) in enumerate(
        (
            ("Single life", "the income stops when he dies", dead, TEAL),
            ("Joint life", "half of it goes on to his wife", add, PINK),
        )
    ):
        f = a * ap(t, s) * (1 - 0.55 * ap(t, add) * (j == 0))
        y = 266 + j * 130
        rect(c, 204, y - 38, 8, 92, col, f, 4)
        txt(c, l1, 236, y, "s", 42, WHITE, f)
        txt(c, l2, 236, y + 46, "r", 30, SOFT, f)
    txt(c, "Ages at death here: 88 and 92, the averages in the model", 1824, 982, "r", 24, MUTED, q, 1)


def s_early(c, t, a, t0):
    T = lambda w, d=0: at("early", w, d)
    head(c, t, a, t0, "His choices", "If he dies early")
    vp, hlf, less, tot, gu, ten, fol, run = (
        T(w, -0.1)
        for w in ("Value", "here, half", "less the", "That is", "Or a", "here, for ten", "Her half", "or runs")
    )
    choices(c, t, a * ap(t, t0 + 0.2), (DONE, DONE, vp))
    q = a * ap(t, t0 + 0.2)
    K, X = 0.0515, lambda m: 520 + m * 7.76
    Zs = (470, 712, 930)
    dd = D["1"]["dies"]
    die = T("dies early", 0.3)
    starts = (vp, gu, run)
    for j, (pid, s) in enumerate(zip("134", starts)):
        r, Z = D[pid], Zs[j]
        on = lerp(0.3, 1, ap(t, s))
        f = q * on
        line(c, X(0) - 10, Z, 1824, Z, MUTED, q * 0.8, 2)
        for m in range(2, 168, 3):
            x, w = X(m - 2) + 2, 19.2
            e = out(P(t, t0 + 0.3 + m * 0.02, t0 + 0.6 + m * 0.02)) if m < dd else 1
            h = r["his"][m] * K * e
            rect(c, x, Z - h, w, h, TEAL, q * lerp(0.45, 1, ap(t, s)), 3)
            s1 = (vp, ten, run + 0.1)[j] + (m - dd) * (0.011, 0.011, 0.007)[j]  # the guarantee, quarter by quarter
            h = r["cert"][m] * K
            g = a * ap(t, s1)
            rect(c, x, Z - h, w, h, BLUE, g, 3)
            s2 = (tot + 0.5, fol, run + 0.3)[j] + (m - (dd if j != 1 else 120)) * 0.007
            hh = r["hers"][m] * K * out(P(t, s2, s2 + 0.4))
            rect(c, x, Z - h - hh - (1.5 if h else 0), w, hh, PINK, a, 3)
    for j, (l, z_, s, n1, n2) in enumerate(
        (
            ("Value protection", 38, vp, "a lump sum, on top of", "the half for his wife"),
            ("Guarantee period", 38, gu, "his full income for ten", "years, and then her half"),
            ("or both at once", 32, run, "her half runs alongside", ""),
        )
    ):
        f = a * ap(t, t0 + 0.3 + j * 0.1) * lerp(0.3, 1, ap(t, s))
        y = (316, 596, 866)[j]
        txt(c, l, 96, y, "s", z_, WHITE, f)
        txt(c, n1, 96, y + 42, "r", 28, SOFT, f)
        txt(c, n2, 96, y + 80, "r", 28, SOFT, f)
    f = a * ap(t, gu)
    line(c, 96, 520, 1824, 520, LINE, f, 2)
    circ(c, 124, 520, 27, INK, f)
    circ(c, 124, 520, 27, AMBER, f, 2.5)
    txt(c, "or", 124, 529, "s", 26, AMBER, f, 0.5)
    # he dies in the second year
    f = a * ap(t, die)
    xd = X(dd) - 1
    line(c, xd, 262, xd, lerp(262, Zs[2], io(P(t, die, die + 0.6))), RED, f, 4, [11, 11])
    label(c, xd, 244, "he dies in year 2", RED, f, 26, 0.5)
    # the lump sum, and how it comes about
    paid = D["basis"]["vp"] * B["price"] - sum(D["1"]["vp"])
    lump = sum(D["1"]["vp"])
    e = out(P(t, vp + 0.5, vp + 1.0))
    rect(c, xd + 14, 404 - 108 * e, 292, 108 * e, BLUE, a * (e > 0), 10)
    txt(c, "lump sum", xd + 40, 330, "r", 27, INK, a * ap(t, vp + 0.8) * (1 - ap(t, tot)))
    f = a * ap(t, tot)
    txt(c, gbp(lump), xd + 160, 368, "b", 56, INK, f, 0.5)
    for i, (l, v, s, col) in enumerate(
        (
            ("half of the price", gbp(B["vp"] * B["price"]), hlf, WHITE),
            ("less five payments so far", gbp(-paid), less, TEAL),
            ("lump sum", gbp(lump), tot, BLUE),
        )
    ):
        f = a * ap(t, s)
        y = 300 + i * 46
        txt(c, l, 1010, y, "r", 30, SOFT, f)
        txt(c, v, 1560, y, "s", 33, col, f, 1)
    line(c, 1010, 358, 1560, 358, LINE, a * ap(t, tot), 2)
    txt(c, "(not drawn to scale)", 1586, 392, "r", 24, MUTED, a * ap(t, tot))
    # the end of the ten years
    f = a * ap(t, ten + 0.3)
    xg = X(120) + 1
    line(c, xg, 566, xg, Zs[2], BLUE, f, 3, [6, 8])
    label(c, xg, 568, "ten years", BLUE, f, 25, 0.5)
    for i in (1, 5, 10, 14):
        txt(c, f"year {i}" if i == 1 else str(i), X(12 * i - 6), 970, "r", 24, MUTED, q, 0.5)
    x = 1824
    for l, col, s in (
        ("his wife’s half", PINK, tot + 0.5),
        ("early-death cover", BLUE, vp + 0.5),
        ("his income", TEAL, t0),
    ):
        f = q * ap(t, s)
        x -= tw(l, "r", 27)
        txt(c, l, x, 238, "r", 27, WHITE, f)
        rect(c, x - 34, 216, 24, 24, col, f, 5)
        x -= 66


def s_health(c, t, a, t0):
    T = lambda w, d=0: at("health", w, d)
    head(c, t, a, t0, "The price", "Poor health pays more")
    here, smoke, ill, short, same, more, std, name = (
        T(w, -0.1)
        for w in (
            "Here, it pays",
            "Smokers",
            "and people",
            "shorter",
            "So the same",
            "here, seven",
            "instead of",
            "an enhanced",
        )
    )
    # life insurance charges more, an annuity pays more
    for j, (l1, l2, col, s, w0, w1, s1) in enumerate(
        (
            ("Life insurance", "what it costs", AMBER, t0 + 0.3, 330, 640, T("poor health")),
            ("Pension annuity", "what it pays", TEAL, here, 540, 640, here + 0.2),
        )
    ):
        f = a * ap(t, t0 + 0.25) * lerp(0.35, 1, ap(t, s))
        x = 96 + j * 876
        card(c, x, 222, 852, 232, mix(LINE, col, ap(t, s)), f, 18)
        txt(c, l1, x + 34, 276, "s", 38, WHITE, f)
        txt(c, l2, x + 50 + tw(l1, "s", 38), 276, "r", 29, SOFT, f)
        for i, (n, w, s2) in enumerate((("good health", w0, s + 0.1), ("poor health", w1, s1))):
            y = 304 + i * 66
            txt(c, n, x + 34, y + 35, "r", 28, SOFT, f)
            e = out(P(t, s2, s2 + 0.6))
            rect(c, x + 212, y, w * 0.94 * e, 50, col, a * (0.55 if i == 0 else 1), 6)
        txt(c, "more", x + 212 + w1 * 0.94 - 22, 304 + 66 + 36, "s", 30, INK, a * ap(t, s1 + 0.4), 1)
    # the same price buys a higher income for a shorter life
    g5, g8 = D["5"], D["8"]
    X, k = lambda g: 640 + (g - 65) * 45.4, 0.0222
    q = a * ap(t, smoke)
    rows = ((g5, 718, "Standard terms", WHITE), (g8, 924, "Poor health", MUTED))
    wn = P(t, short, short + 0.7)
    up = io(P(t, same + 0.6, more + 0.5))
    for j, (d, Z, l, col) in enumerate(rows):
        line(c, X(65) - 12, Z, 1824, Z, MUTED, q, 2)
        n = d["died"] - 65
        v = lerp(g5["income"], d["income"], up)
        person(c, 126, Z, 150, col, q)
        txt(c, l, 190, Z - 112, "s", 36, WHITE, q)
        last = lerp(g5["died"] - 65, n, io(wn)) if j else n
        for i in range(math.ceil(g5["died"] - 65 - 0.2)):
            e = out(P(t, smoke + 0.2 + i * 0.03, smoke + 0.6 + i * 0.03))
            here_ = clamp(last - i) if i >= 20 else 1
            h = v * k * e
            x = X(65 + i)
            rect(c, x, Z - h, 38.5, h, TEAL, q * (here_ > 0.5), 4)
            if j and here_ <= 0.5:
                rect(c, x, Z - h, 38.5, h, RED, q * 0.75, 4, 2)
        f = a * ap(t, short + 0.3)
        txt(c, f"{d['died']:.0f}", X(88) + 72, Z - 66, "b", 58, WHITE, f, 0.5)
        wrap(c, ("average age", "at death"), X(88) + 72, Z - 36, "r", 24, MUTED, f, 0.5, 1.16)
    for j, (d, Z, _, _) in enumerate(rows):
        f = a * ap(t, std if j == 0 else more)
        txt(c, gbp(d["income"]), 190, Z - 50, "b", 54, TEAL, f)
        txt(c, "a year", 190 + tw(gbp(d["income"]), "b", 54) + 14, Z - 50, "r", 28, SOFT, f)
    f = a * ap(t, same)
    txt(c, "for the same £100,000", 190, 718 - 10, "r", 27, AMBER, f)
    txt(c, "for the same £100,000", 190, 924 - 10, "r", 27, AMBER, f)
    f = a * ap(t, smoke + 0.2) * (1 - P(t, same, same + 0.3))
    txt(c, "a smoker, or someone with", 190, 924 - 66, "r", 28, SOFT, f)
    txt(c, "a serious illness", 190, 924 - 28, "r", 28, SOFT, f * ap(t, ill))
    label(c, X(76) - 3, 924 - 76, "an enhanced annuity", TEAL, a * ap(t, name), 40)
    for g in range(65, 90, 5):
        txt(c, str(g), X(g) + 20, 956, "r", 25, MUTED, q, 0.5)
    txt(
        c,
        "Example incomes in uklib, both level. Standard terms pay at the start of each month, and the other at the end.",
        1824,
        986,
        "r",
        23,
        MUTED,
        a * ap(t, more),
        1,
    )


CSVS = (("model_point_table.csv", "10 example contracts"), ("mort_table.csv", "death rates, by age and sex"))


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "PA_UK_S")
    sp, da, pj, mo, no, can = (
        T(w, -0.1) for w in ("two spaces", "Data reads", "Projection takes", "month by", "There is no", "nobody can")
    )
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("PA_UK_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, (n, l) in enumerate(CSVS):
        h = P(t, da + 0.25 + i * 0.12, da + 0.6 + i * 0.12)
        f = a * ap(t, t0 + 0.6 + i * 0.1) * lerp(0.5, 1, h)
        y = 338 + i * 164
        card(c, 96, y, 440, 118, mix(LINE, AMBER, h * 0.6), f, 14, INK)
        txt(c, n, 124, y + 52, "M", 26, WHITE, f)
        txt(c, l, 124, y + 92, "r", 26, SOFT, f)
        g = f * P(t, da + 0.25, da + 0.6)
        pipe(c, [(536, y + 59), (600, y + 59), (600, 516), (672, 516)], t + i * 0.4, AMBER, g, 3, 0.55, 6)
    # what other insurance models have, and this one does not
    f = a * ap(t, no)
    y = 720
    rect(c, 96, y, 440, 118, INK, f * 0.7, 14)
    c.drawRoundRect(skia.Rect.MakeXYWH(96, y, 440, 118), 14, 14, pt(RED, f * 0.9, 2.5, True, [10, 10]))
    txt(c, "lapse_table.csv", 124, y + 52, "M", 26, MUTED, f)
    txt(c, "how many people cancel", 124, y + 92, "r", 26, MUTED, f)
    cross(c, 478, y + 59, 24, RED, a * (t > no + 0.3), 8, P(t, no + 0.3, no + 0.8))
    f = a * ap(t, can)
    txt(c, "No such file:", 96, 896, "s", 30, WHITE, f)
    txt(c, "nobody can cancel after the first 30 days", 96, 936, "r", 28, SOFT, f)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.5, 1, P(t, sp, sp + 0.4))
    card(c, 672, 416, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 807, 500, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 807, 554, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.5, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(942, 516), (1040, 516)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1040, 416, 300, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1190, 500, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1190, 554, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l1, l2) in enumerate(
        (
            (1, "He dies in year two", "to see value protection pay"),
            (2, "The contract in this video", "every outcome, by its chance"),
            (6, "An income that follows RPI", "with prices rising 3% a year"),
            (8, "An enhanced annuity", "£7,900 a year in poor health"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 232 + i * 178
        col = AMBER if k == 2 else TEAL
        pipe(c, [(1340, 516), (1388, 516), (1388, y + 80), (1436, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1436, y, 388, 160, col, f, 16)
        txt(c, f"Projection[{k}]", 1462, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1462, y + 76, "s", 26, col, f)
        txt(c, l2, 1462, y + 106, "r", 24, SOFT, f)
        n = 24
        u = P(t, mo - 0.2, mo + 1.7) * n
        for j in range(n):
            rect(c, 1462 + j * 14.2, y + 122, 10, 20, mix(LINE, col, clamp(u - j)), f, 3)


Q = M["t"]  # the month shown step by step
DEADQ = 1 - M["l"][0]
ONLY = DEADQ * M["l"][1]
INST = M["inst"]
STEP = [
    (
        f"annuity_pp({Q})",
        "a quarter of £6,260, after five yearly rises of 3%",
        [f"{INST:,.2f}"],
        [TEAL],
        "A quarterly",
        0,
    ),
    (
        f"mort_rate({Q}, life)",
        "yearly death rates, for him at 70 and her at 67",
        [pct(v, 2) for v in M["q"]],
        [RED, RED],
        "With a",
        0,
    ),
    (
        f"lives_if({Q + 1}, life)",
        "the chance that each is still alive",
        [pct(v, 3) for v in M["l"]],
        [TEAL, PINK],
        "ninety-four",
        0,
    ),
    (f"payment_factor({Q})", "his share: paid in full if he is alive", [f"{M['pf']:.5f}"], [TEAL], "he is alive", 0),
    (
        f"dependant_factor({Q})",
        f"her share: {pct(DEADQ, 3)} × {pct(M['l'][1], 3)} × 50%",
        [f"{M['df']:.5f}"],
        [PINK],
        "she draws",
        0,
    ),
    (
        f"annuity_payments({Q})",
        f"{INST:,.2f} × ({M['pf']:.5f} + {M['df']:.5f})",
        [f"{M['ann']:,.2f}"],
        [WHITE],
        "half.",
        0.35,
    ),
    (f'claims({Q}, "VP")', f"{pct(M['die'], 4)} × {M['bal']:,.2f}", [f"{M['vp']:,.2f}"], [BLUE], "value protection", 0),
    (f"expenses({Q})", "£30 a year at the start, rising by 3% a year", [f"{M['exp']:,.2f}"], [MUTED], "adds the", 0),
    (f"liability_cf({Q})", "what the insurer pays out, on average", [f"{M['out']:,.2f}"], [WHITE], "expenses.", 0.35),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, f"Projection[2], t = {Q}", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take one")), 1)
    on = [T(s[4], s[5] - 0.1) for s in STEP]
    for i, (n, l, v, col, _, _) in enumerate(STEP):
        s0 = T("the same", -0.1) + i * 0.1
        w = P(t, s0, s0 + 0.12) * (1 - P(t, s0 + 0.3, s0 + 0.8))  # a glance down the list first
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < len(STEP) - 1 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.05) * lerp(0.4, 1, max(h, w))
        y = 226 + i * 83
        k = col[0]
        card(c, 96, y, 1060, 73, mix(LINE, k, max(h, w)), f, 12, mix(PANEL, k, 0.2 * max(act, w)))
        circ(c, 138, y + 36.5, 19, k, f * lerp(0.25, 1, max(h, w)))
        txt(c, str(i + 1), 138, y + 45, "s", 24, INK if max(h, w) > 0.5 else WHITE, f, 0.5)
        txt(c, n, 176, y + 33, "M", 25, WHITE, f)
        txt(c, l, 176, y + 61, "r", 23, SOFT, f)
        for j, (s, cl) in enumerate(zip(v, col)):
            txt(c, s, 1130 - (len(v) - 1 - j) * 186, y + 49, "b", 37 if len(v) == 1 else 33, cl, f * h, 1)
    # the three ways the month can go, each with its chance and its amount
    x, w = 1216, 608
    f = a * ap(t, T("Take one"))
    txt(c, "Year 6", x, 268, "b", 46, WHITE, f)
    txt(c, "a payment month", x, 308, "r", 27, SOFT, a * ap(t, on[0]))
    for k_, (px, col, ag, tt) in enumerate(
        ((1598, TEAL, M["ages"][0], T("when he")), (1736, PINK, M["ages"][1], T("when he", 0.3)))
    ):
        g = a * ap(t, tt)
        person(c, px, 318, 92, col, g)
        txt(c, str(ag), px + 34, 300, "b", 40, WHITE, g)
    mul = T("multiplies each", -0.1)
    lv = (
        ("He is alive", "his full payment", M["l"][0], INST, TEAL, on[2], on[3]),
        ("Only she is alive", "half of it", ONLY, INST / 2, PINK, T("If he has", -0.1), on[4]),
        (
            "He dies this very month",
            "value protection",
            M["die"],
            M["bal"],
            BLUE,
            T("And if he", -0.1),
            T("twenty-one", -0.1),
        ),
    )
    for j, (n, l, ch, v, col, s1, s2) in enumerate(lv):
        y = 342 + j * 148
        f = a * ap(t, t0 + 0.5 + j * 0.1) * lerp(0.35, 1, ap(t, s1))
        card(c, x, y, w, 134, mix(LINE, col, ap(t, s1)), f, 16)
        ix = x + 52
        if j == 0:
            person(c, ix, y + 116, 98, TEAL, f)
        elif j == 1:
            person(c, ix - 20, y + 116, 92, TEAL, f, 1)
            person(c, ix + 20, y + 116, 92, PINK, f)
        else:
            person(c, ix, y + 116, 98, TEAL, f, 1)
            cross(c, ix, y + 66, 24, RED, f, 6, P(t, s1 + 0.3, s1 + 0.8))
        txt(c, n, x + 112, y + 38, "s", 30, WHITE, f)
        p = P(t, mul + j * 0.28, mul + 0.35 + j * 0.28)
        g = a * ap(t, s1 + 0.1)
        cs = pct(ch, 4 if j == 2 else 3)
        txt(c, cs, x + 112, y + 78, "b", 30, WHITE, g)
        txt(c, "×", x + 125 + tw(cs, "b", 30), y + 78, "r", 30, SOFT, a * p)
        txt(c, gbp(v, 2), x + 156 + tw(cs, "b", 30), y + 78, "b", 30, col, a * ap(t, s2))
        txt(c, l, x + 112, y + 114, "r", 25, SOFT, a * ap(t, s2))
        txt(c, gbp(ch * v, 2), x + w - 24, y + 117, "b", 38, col, a * p, 1)
    f = a * ap(t, on[7])
    txt(c, "+ expenses", x + 112, 826, "r", 29, SOFT, f)
    txt(c, gbp(M["exp"], 2), x + w - 24, 826, "b", 34, MUTED, f, 1)
    f = a * ap(t, on[8])
    line(c, x, 852, x + w, 852, MUTED, f, 2)
    txt(c, "Paid out this month,", x, 896, "s", 30, WHITE, f)
    txt(c, "on average", x, 934, "s", 30, WHITE, f)
    txt(c, gbp(M["out"], 2), x + w - 24, 924, "b", 62, WHITE, f, 1)


ALIVE = [C["l1"][i + 1] for i in range(N)]  # the chance that he draws the payment of month i, and that only she does
SHE = [(1 - C["l1"][i + 1]) * C["l2"][i + 1] for i in range(N)]


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    nx, go, end, bit = T("The next", 0.2), T("for six", -0.6), T("fifteen", 0.5), T("Bit by", -0.1)
    RH, Y, first = 78, 308, Q
    s = month_at(t, [(go, first), (end, N - 8), (bit + 0.1, N - 8)])
    last = min(N - 1, int(s) + int(clamp((t - nx) / 0.28 + 1, 0, 7)))
    cols = [
        ("t", 176, WHITE),
        ("ages", 330, SOFT),
        ("payment", 524, TEAL),
        ("he is alive", 704, TEAL),
        ("only she is", 884, PINK),
        ("protection", 1054, BLUE),
        ("paid out", 1216, WHITE),
    ]
    card(c, 96, 226, 1146, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1226, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1146, 630))
    for i in range(max(first, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.35) if i == first else ap(t, nx + min(i - first - 1, 6) * 0.28))
        due = C["inst"][i] > 0
        if vis > 0:
            rect(
                c,
                104,
                y - 50,
                1130,
                RH,
                mix(PANEL, TEAL, 0.26) if due else (28, 44, 70),
                vis * (0.8 if due else 0.35),
                8,
            )
        bal = C["bal"][i]
        for (n, x, col), v in zip(
            cols,
            (
                f"{i}",
                f"{AGE1 + i // 12}, {AGE2 + i // 12}",
                f"{C['inst'][i]:,.2f}",
                pct(ALIVE[i], 2),
                pct(SHE[i], 2),
                f"{bal:,.0f}",
                f"{C['out'][i]:,.2f}",
            ),
        ):
            zero = v in ("0.00", "0")
            txt(
                c,
                "–" if zero and n != "paid out" else v,
                x,
                y + 4,
                "M" if n == "paid out" else "m",
                25,
                DIM if zero else col,
                vis,
                1,
            )
    c.restore()
    e = a * ap(t, t0 + 0.3)
    txt(c, f"{last + 1}", 1824, 318, "b", 100, WHITE, e, 1)
    txt(c, "months calculated", 1824, 362, "r", 28, MUTED, e, 1)
    # what is paid in each month: full income, half, or nothing
    X0, X1, YT, YB = 1330, 1824, 470, 880
    X = lambda i: X0 + i / N * (X1 - X0)
    F_ = lambda v: YB - v * (YB - YT)
    rect(c, X0, YT, X1 - X0, YB - YT, INK, e)
    idx = sorted(set(range(0, last + 1, 6)) | {last})
    up = [(X(i), F_(ALIVE[i])) for i in idx]
    up2 = [(X(i), F_(ALIVE[i] + SHE[i])) for i in idx]
    area(c, up, [(x, YB) for x, _ in up], TEAL, e * 0.95)
    area(c, up2, up, PINK, e * 0.95)
    c.drawRect(skia.Rect.MakeLTRB(X0, YT, X1, YB), pt(MUTED, e, 2))
    if last < N - 1:
        line(c, X(last), YT, X(last), YB, WHITE, e, 2.5)
    f1, f2, f3 = (ap(t, w) for w in (bit + 0.6, T("her half,", -0.1), T("nothing", -0.1)))
    txt(c, "full income", X(132), F_(0.4), "b", 33, INK, a * f1, 0.5)
    txt(c, "half", X(330), F_(0.5), "b", 33, INK, a * f2, 0.5)
    txt(c, "nothing", X(494), F_(0.62), "b", 33, SOFT, a * f3, 0.5)
    txt(c, "Chance of full income, half, or nothing", X1, YT - 22, "s", 26, WHITE, e, 1)
    for v in (0, 1):
        txt(c, f"{v:.0%}", X0 - 10, F_(v) + 8, "r", 22, MUTED, e, 1)
    for g in range(65, 116, 10):
        txt(c, str(g), X((g - 65) * 12), YB + 36, "r", 25, TEAL, e, 0.5)
    txt(c, "his age", X1, YB + 72, "r", 25, TEAL, e, 1)


HIS, HERS, VP, EXP, OUT = (yearly(C[k]) for k in ("his", "hers", "vp", "exp", "out"))
SUM = [sum(C[k]) for k in ("his", "hers", "vp", "exp", "out")]
PEAK = OUT.index(max(OUT))


def s_cash(c, t, a, t0):
    """the insurer's cash flows, and then the bonds that match them (the lines cash and match)"""
    T, U = lambda w, d=0: at("cash", w, d), lambda w, d=0: at("match", w, d)
    m0 = film.ST["match"] - 0.35
    z = P(t, m0 - 0.1, m0 + 0.3)
    head(c, t, a * (1 - z), t0, "The results", "The insurer’s cash flows")
    if z > 0:
        head(c, t, a * z, m0, "The results", "Matched with bonds")
    out_, up, few, grow, fade = (T(w, -0.1) for w in ("Out come", "The income", "but fewer", "For twenty", "Then they"))
    tot, gave, inv = T("In all", -0.1), T("for the hundred", -0.1), T("Investments", -0.1)
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z, k, top = 214, 30.35, 640, 0.0496, 232
    X = lambda i: X0 + i * BW
    line(c, X0 - 8, Z, 1824, Z, MUTED, q, 2)
    for v in (2000, 4000, 6000):
        line(c, X0 - 8, Z - v * k, 1824, Z - v * k, LINE, q, 1.3)
        txt(c, gbp(v), X0 - 22, Z - v * k + 8, "r", 24, MUTED, q, 1)
    for y in (1, 10, 20, 30, 40, 50):
        txt(c, str(y), X(y - 1) + 13, Z + 36, "r", 24, MUTED, q, 0.5)
    txt(c, "year", X0 - 22, Z + 36, "r", 24, MUTED, q, 1)
    # first the income as if nobody died, and then what is left of it
    drop = [io(P(t, few + 0.1 + i * 0.012, few + 0.9 + i * 0.012)) for i in range(NY)]
    low = min(drop)
    if low < 1:
        c.saveLayer(skia.Rect.MakeLTRB(0, top - 20, W, Z), None)
    for i in range(NY):
        x, w = X(i) + 2, BW - 4
        full = B["yearly"][i] * k * out(P(t, out_ + 0.6 + i * 0.045, out_ + 1.1 + i * 0.045))
        h, y = lerp(full, OUT[i] * k, drop[i]), Z
        rect(c, x, Z - h, w, h, TEAL, q * 0.4 * (1 - P(drop[i], 0, 0.6)), 3)
        lit = P(drop[i], 0, 0.6) * (1 - 0.62 * ap(t, grow) * (i > PEAK) * (1 - ap(t, fade)))
        for v, col in ((HIS[i], TEAL), (HERS[i], PINK), (VP[i], BLUE), (EXP[i], MUTED)):
            hh = h * v / OUT[i]
            rect(c, x, y - hh + (hh > 4), w, hh - (hh > 4), col, a * lit, 2 if hh > 5 else 0)
            y -= hh
    if low < 1:  # the bars that are too tall for the picture fade out at its top
        veil = [skia.Color(0, 0, 0, int(255 * low)), skia.Color(0, 0, 0, 255)]
        fade_ = skia.GradientShader.MakeLinear([(0, top - 20), (0, top + 110)], veil)
        c.drawRect(skia.Rect.MakeLTRB(0, top - 20, W, Z), skia.Paint(Shader=fade_, BlendMode=skia.BlendMode.kDstIn))
        c.restore()
        txt(
            c, "if nobody died", X(34), 440, "b", 46, WHITE, a * ap(t, up + 0.5) * (1 - P(t, few + 0.1, few + 0.5)), 0.5
        )
    for i in range(NY):
        x, w = X(i) + 2, BW - 4
        # a bond for each year: it pays what the payments of that year need
        s = U("The insurer", 0.2) + i * 0.045
        b = P(t, s, s + 0.6)
        if b > 0:
            hh = OUT[i] * k
            yb = lerp(top + 20, Z - hh, io(b))
            rect(c, x - 1, yb, w + 2, max(hh, 3), LIME, a * b * (0.4 - 0.32 * P(b, 0.8, 1)), 3)
            rect(c, x - 1, yb, w + 2, max(hh, 3), LIME, a * b, 3, 2.5)
    x = 1824
    for l, col, s in (
        ("expenses", MUTED, 0.9),
        ("value protection", BLUE, 0.6),
        ("to her", PINK, 0.3),
        ("to him", TEAL, 0),
    ):
        g = a * ap(t, few + s) * (1 - z)
        x -= tw(l, "r", 27)
        txt(c, l, x, 176, "r", 27, WHITE, g)
        rect(c, x - 34, 154, 24, 24, col, g, 5)
        x -= 66
    f = a * ap(t, grow + 0.2) * (1 - z)
    xp, yp = X(PEAK) + BW / 2, Z - OUT[PEAK] * k
    line(c, X(0) + 4, yp - 22, xp, yp - 22, WHITE, f * P(t, grow, grow + 1.0), 3)
    circ(c, xp, yp - 22, 7, WHITE, f)
    label(c, X(10) + 15, yp - 12, f"{PEAK + 1} years of growth", WHITE, f, 27, 0.5)
    txt(c, f"{gbp(OUT[PEAK])} in year {PEAK + 1}", xp + 20, yp - 12, "s", 28, WHITE, f)
    # in all
    f = a * (1 - z)
    bx, bw = 446, 1378
    kk = bw / SUM[4]
    y1, y2, h = 744, 832, 62
    g = f * ap(t, tot)
    txt(c, "Paid out", 96, y1 + 42, "s", 32, WHITE, g)
    txt(c, gbp(SUM[4]), bx - 20, y1 + 44, "b", 38, WHITE, f * ap(t, T("two hundred", -0.1)), 1)
    e = out(P(t, tot + 0.1, tot + 1.4))
    x = bx
    for v, col, l in zip(SUM, (TEAL, PINK, BLUE, MUTED), ("to him", "to her", "", "")):
        rect(c, x, y1, max(1, v * kk * e - 2), h, col, f * (e > 0), 5 if v > 1e4 else 1)
        if l:
            txt(c, f"{l}  {gbp(v)}", x + 20, y1 + 42, "s", 30, INK, f * ap(t, tot + 1.0))
        x += v * kk * e
    rest = f"value protection {gbp(SUM[2])}, expenses {gbp(SUM[3])}"
    txt(c, rest, 1824, y1 - 14, "r", 24, MUTED, f * ap(t, tot + 1.4), 1)
    g = f * ap(t, gave)
    txt(c, "Paid in", 96, y2 + 42, "s", 32, WHITE, g)
    txt(c, gbp(B["price"]), bx - 20, y2 + 44, "b", 38, AMBER, g, 1)
    rect(c, bx, y2, B["price"] * kk * out(P(t, gave, gave + 0.6)), h, AMBER, f, 5)
    g = f * ap(t, inv)
    xi = bx + B["price"] * kk + 4
    wi = (bx + bw - xi) * out(P(t, inv, inv + 0.8))
    hatch(c, xi, y2, wi, h, LIME, g)
    rect(c, xi, y2, wi, h, LIME, g, 5, 2.5)
    txt(
        c,
        f"earned by investments  {gbp(SUM[4] - B['price'])}",
        xi + (bx + bw - xi) / 2,
        y2 + 41,
        "s",
        30,
        LIME,
        f * ap(t, inv + 0.4),
        0.5,
    )
    note = "Projection[2]: expected amounts for one contract, by contract year, undiscounted, on uklib’s example assumptions"
    txt(c, note, 96, 950, "r", 25, MUTED, q * (1 - z))
    # what makes the matching possible, and what it earns
    e0, hold_, rule, name = U("That is", -0.1), U("and hold", -0.1), U("UK rules", -0.1), U("matching adj", -0.1)
    f = a * ap(t, U("The insurer")) * z
    txt(c, "Each year’s bonds pay what that year’s payments need", 1824, 176, "s", 28, LIME, f, 1)
    f = a * ap(t, e0 + 0.1) * z
    card(c, 96, 712, 840, 236, LINE, f, 18)
    txt(c, "Why this works for annuities", 128, 764, "s", 32, WHITE, f)
    for i, (l, s) in enumerate(
        (
            ("nobody can cash in early", U("when nobody")),
            ("the bonds can be kept to the end", hold_),
            ("there are no more premiums to come", rule),
        )
    ):
        g = a * z * ap(t, s)
        y = 814 + i * 48
        check(c, 146, y - 10, 11, LIME, g, P(t, s, s + 0.35), 5)
        txt(c, l, 178, y, "r", 30, SOFT, g)
    f = a * ap(t, rule) * z
    card(c, 984, 712, 840, 236, LIME, f, 18)
    g = a * ap(t, name) * z
    txt(c, "Matching adjustment", 1016, 764, "s", 34, LIME, g)
    txt(c, "Solvency UK", 1792, 764, "r", 28, MUTED, g, 1)
    for i, (l, w, v, s) in enumerate(
        (("the rate for discounting", 430, 120, rule + 0.3), ("the reserve it has to hold", 560, 84, rule + 0.9))
    ):
        y = 796 + i * 72
        g = a * ap(t, s) * z
        txt(c, l, 1016, y + 34, "r", 28, SOFT, g)
        rect(c, 1376, y, w - 250 + (0 if i == 0 else 110) - v * (i == 1), 48, DIM if i == 0 else AMBER, g, 5)
        x = 1376 + w - 250 + (0 if i == 0 else 110) - v * (i == 1)
        e = out(P(t, s + 0.3, s + 0.8))
        if i == 0:
            rect(c, x + 3, y, v * e, 48, LIME, g, 5)
            txt(c, "higher", x + v + 20, y + 34, "s", 29, LIME, a * z * ap(t, s + 0.5))
        else:
            c.drawRoundRect(skia.Rect.MakeXYWH(x + 3, y, v, 48), 5, 5, pt(AMBER, g * 0.7, 2, True, [7, 8]))
            txt(c, "smaller", x - 18, y + 34, "s", 29, INK, a * z * ap(t, s + 0.5), 1)
    txt(
        c,
        "PA_UK_S projects the cash flows. Discounting them is a separate step.",
        1824,
        984,
        "r",
        25,
        MUTED,
        a * ap(t, rule) * z,
        1,
    )


LOUT = yearly(LONG["out"])


def s_longer(c, t, a, t0):
    T = lambda w, d=0: at("longer", w, d)
    head(c, t, a, t0, "The results", "If people live longer")
    fall, twice, two, pay = (T(w, -0.1) for w in ("The model", "If they fell", "each of the", "And the insurer"))
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z, k = 214, 18.6, 886, 0.0735
    X = lambda i: X0 + i * BW
    line(c, X0 - 8, Z, X(NY) + 4, Z, MUTED, q, 2)
    for v in (2000, 4000, 6000, 8000):
        line(c, X0 - 8, Z - v * k, X(NY) + 4, Z - v * k, LINE, q, 1.3)
        txt(c, gbp(v), X0 - 22, Z - v * k + 8, "r", 24, MUTED, q, 1)
    for y in (1, 10, 20, 30, 40, 50):
        txt(c, str(y), X(y - 1) + 8, Z + 36, "r", 24, MUTED, q, 0.5)
    txt(c, "year", X0 - 22, Z + 36, "r", 24, MUTED, q, 1)
    txt(c, "Expected payments in each year of the contract", X0 - 8, 244, "s", 28, WHITE, q)
    more = io(P(t, twice + 0.8, two + 1.6))
    for i in range(NY):
        e = out(P(t, t0 + 0.3 + i * 0.012, t0 + 0.8 + i * 0.012))
        h = OUT[i] * k * e
        d = max(0, LOUT[i] - OUT[i]) * k * more
        rect(c, X(i) + 1.5, Z - h, BW - 3, h, TEAL, a, 2)
        rect(c, X(i) + 1.5, Z - h - d - 1, BW - 3, d, RED, a * (d > 0.5), 2)
    f = a * ap(t, pay)
    wrap(c, ("paid on top, if", "both live longer"), X(37), 386, "s", 29, RED, f)
    line(c, X(37) + 40, 440, X(34), 520, RED, f, 2.5)
    # the change, and what it does
    x, w = 1262, 562
    f = a * ap(t, fall)
    g = ap(t, twice)
    card(c, x, 226, w, 296, mix(LINE, RED, g), f, 18)
    txt(c, "Death rates fall each year by", x + 30, 276, "s", 30, WHITE, f)
    txt(c, "1.25%", x + 30, 342, "b", 52, WHITE, f)
    arrow(c, x + 196, 324, x + 256, 324, SOFT, a * g, 3.5, io(P(t, twice, twice + 0.4)))
    txt(c, "2.5%", x + 278, 342, "b", 52, RED, a * g)
    txt(c, "Death rate of a man of 85", x + 30, 390, "r", 26, SOFT, f)
    for i, (l, v, col, s) in enumerate(
        (
            ("in 2023", B["q85"][0], DIM, fall + 0.3),
            (f"in {B['year85']}", B["q85"][1], TEAL, fall + 0.9),
            ("if twice as fast", LONG["q85"], RED, twice + 0.5),
        )
    ):
        y = 406 + i * 34
        g1 = a * ap(t, s)
        txt(c, l, x + 30, y + 22, "r", 25, MUTED, g1)
        rect(c, x + 226, y, v * 3800 * out(P(t, s, s + 0.6)), 27, col, a, 3)
        txt(c, pct(v), x + 238 + v * 3800, y + 23, "s", 26, WHITE, g1)
    f = a * ap(t, two)
    card(c, x, 536, w, 212, WHITE, f, 18)
    txt(c, "Average age at death", x + 30, 584, "s", 30, WHITE, f)
    for j, (n, col) in enumerate((("he", TEAL), ("she", PINK))):
        y = 652 + j * 68
        person(c, x + 56, y + 8, 60, col, f)
        txt(c, f"{C['died'][j]:.0f}", x + 190, y, "b", 46, WHITE, f, 0.5)
        s = T("two years", -0.1) + j * 0.3
        arrow(c, x + 240, y - 15, x + 312, y - 15, SOFT, a * (t > s), 3.5, io(P(t, s, s + 0.4)))
        g1 = a * ap(t, s + 0.3)
        txt(c, f"{LONG['died'][j]:.0f}", x + 362, y, "b", 46, RED, g1, 0.5)
        txt(c, "+2 years", x + w - 30, y - 2, "s", 27, SOFT, g1, 1)
    f = a * ap(t, pay)
    card(c, x, 762, w, 172, RED, f, 18, mix(PANEL, RED, 0.16))
    txt(c, "Paid out in all", x + 30, 810, "s", 30, WHITE, f)
    v = lerp(SUM[4], sum(LONG["out"]), io(P(t, pay + 0.2, pay + 1.3)))
    txt(c, gbp(v), x + 30, 880, "b", 56, WHITE, f)
    txt(c, f"instead of {gbp(SUM[4])}", x + 30, 916, "r", 25, SOFT, f)
    txt(c, f"+{100 * (v / SUM[4] - 1):.1f}%", x + w - 30, 880, "b", 60, RED, a * ap(t, pay + 0.3), 1)
    f = a * ap(t, twice)
    txt(
        c,
        "An added run, not part of uklib: Projection[2] with improve_rate_base at 0.025 instead of 0.0125. Past age 90 the rates fall more slowly.",
        96,
        972,
        "r",
        25,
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
            ("PA_UK_S", "the model", "the model"),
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
    txt(c, "uklib/products/pension_annuity", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "health"), ("The model", "model", "repeat"), ("The results", "cash", "longer")],
)
