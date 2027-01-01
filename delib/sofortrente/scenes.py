"""Immediate Life Annuity (Germany) explainer: the product, and the Sofort_DE_S model of delib."""

import skia

from videokit import *

film = Film(__file__, hold=dict(shape=0.4, rate=0.4, table=0.8, share=0.5, death=0.5, model=0.3, cash=0.4, woman=0.6))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber his payment, teal the guaranteed income, lime the surplus, purple what the
# price assumes, blue money paid to his family after his death, pink his wife and, in the last scene, a woman who buys
# the same contract, red expenses, deaths, and income that is cut or given up.
D = film.data
C, HER, M, B, A, COVER, FORM = (D[k] for k in ("1", "her", "now", "basis", "reach", "covers", "forms"))
AGE, TERM, PRICE, N = int(B["age"]), int(B["guarantee"]), B["price"], C["n"]
GUAR, SURP, PAY = C["guar"], C["surp"][0], C["pay"][0]
PAID = C["promised"] + C["extra"]  # all that he and his family are expected to get
eur = lambda v, d=0: f"{'−' if v < 0 else ''}€{abs(v):,.{d}f}"
pct = lambda v, d=0: f"{100 * v:.{d}f}%".replace("-", "−")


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


def dashed(c, x, y, w, h, col, a, r=8, sw=2.5):
    """the outline of a box that is empty"""
    if a > 0.004:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, True, [9, 10]))


def shield(c, x, y, s, col, a):
    """a shield, (x, y) = its centre, s = half its width"""
    p = skia.Path()
    p.moveTo(x, y - s * 1.2)
    p.quadTo(x + s * 0.5, y - s * 0.85, x + s, y - s * 0.85)
    p.cubicTo(x + s, y + s * 0.35, x + s * 0.55, y + s * 0.95, x, y + s * 1.25)
    p.cubicTo(x - s * 0.55, y + s * 0.95, x - s, y + s * 0.35, x - s, y - s * 0.85)
    p.quadTo(x - s * 0.5, y - s * 0.85, x, y - s * 1.2)
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a * 0.22))
        c.drawPath(p, pt(col, a, 4))


def label(c, x, y, s, col, a, z=26, al=0.5):
    """a text on a dark rounded plate; (x, y) = its anchor and baseline"""
    w = tw(s, "s", z) + z * 1.1
    rect(c, x - al * w, y - z * 1.12, w, z * 1.62, INK, a, 10)
    rect(c, x - al * w, y - z * 1.12, w, z * 1.62, col, a, 10, 2.5)
    txt(c, s, x - al * w + z * 0.55, y, "s", z, WHITE, a)
    return w


def stack(c, x, Z, w, k, lo, hi, a, e=1.0, r=3, cols=(TEAL, LIME), gap=1.5):
    """a payment as a bar on the line Z: `lo` guaranteed, and `hi` of surplus on top"""
    h1, h2 = lo * k * e, hi * k * e
    rect(c, x, Z - h1, w, h1, cols[0], a, r)
    if h2 > 0.3:
        rect(c, x, Z - h1 - h2 - gap, w, h2, cols[1], a, min(r, h2 / 2))


def fading(c, x, y, w, h, col, a, a0=0.95, a1=0.25):
    """a box that fades out to the right"""
    if a > 0.004 and w > 0:
        q = skia.Paint(
            AntiAlias=True,
            Shader=skia.GradientShader.MakeLinear(
                [(x, 0), (x + w, 0)], [skia.Color(*col, int(255 * a * a0)), skia.Color(*col, int(255 * a * a1))]
            ),
        )
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), q)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "Germany", 104, 226 + 20 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Immediate", "Life Annuity")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 95, 390 + i * 164 + 30 * (1 - v), "b", 160, WHITE, a * v)
    v = ap(t, T("or Sofortrente"))
    txt(c, "Sofortrente", 102, 654 + 20 * (1 - v), "s", 66, SOFT, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 752 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "delib · Sofort_DE_S", 104, 826 + 20 * (1 - v), "m", 32, MUTED, a * v)
    # one payment, and an income for life: a part that is guaranteed, and some surplus on top
    Z, n, k = 790, 30, 0.47
    X = lambda i: 1262 + i * 20.2
    line(c, 1096, Z, 1864, Z, MUTED, a * ap(t, 0.5, 0.8), 3)
    pay, go, life = T("one payment", -0.1), T("into a", 0.1), T("for life", -0.1)
    e = out(P(t, 0.6, 1.5))
    rect(c, 1108, Z - 430 * e, 118, 430 * e, AMBER, a, 8)
    txt(c, "€", 1167, Z - 186, "b", 90, INK, a * ap(t, 1.3), 0.5)
    for i in range(n):
        s = go + i * 0.08
        e = out(P(t, s, s + 0.45))
        stack(c, X(i), Z, 14.5, k, GUAR, C["surp"][12 * i], a * min(1, (n - i) / 11), e)
    txt(c, "One payment", 1167, Z + 54, "s", 34, AMBER, a * ap(t, pay), 0.5)
    txt(c, "A monthly income", X(3.2), Z + 54, "s", 34, TEAL, a * ap(t, go + 0.3))
    f = a * ap(t, life)
    txt(c, "for life", X(3.2) + tw("A monthly income ", "s", 34), Z + 54, "s", 34, TEAL, f)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "One payment, an income for life")
    pays, gets, life, tax, days, no, can, ask = (
        T(w, -0.1)
        for w in (
            "who pays",
            "he gets",
            "for as long",
            "Only eighteen",
            "But after",
            "there is no",
            "He can't cancel",
            "and he can't ask",
        )
    )
    # he pays the insurer once, and gets a payment every month
    Z = 602
    f = a * ap(t, t0 + 0.25)
    line(c, 96, Z, 1824, Z, LINE, f, 3)
    person(c, 196, Z - 2, 292, TEAL, f)
    txt(c, str(AGE), 196, 290, "b", 50, WHITE, f, 0.5)
    card(c, 1524, 254, 300, 346, LINE, f, 18)
    shield(c, 1674, 388, 64, SOFT, f)
    txt(c, "The insurer", 1674, 548, "s", 40, WHITE, f, 0.5)
    go = io(P(t, pays + 0.5, pays + 1.7))
    w, h = 430, 132
    x = lerp(320, 1524 - w - 34, go)
    f = a * ap(t, pays)
    line(c, 320, 340, 1490, 340, LINE, f * (1 - 0.4 * go), 3, [6, 14])
    rect(c, x, 274, w, h, AMBER, f, 14)
    txt(c, eur(PRICE), x + w / 2, 352, "b", 64, INK, f, 0.5)
    txt(c, "paid once", x + w / 2, 388, "s", 25, INK, f, 0.5)
    f = a * ap(t, gets)
    lane = [(1506, 508), (290, 508)]
    pipe(c, lane, t, TEAL, f, 9, 0.16, 12)
    pipe(c, lane, t + 0.28, LIME, f, 3, 0.16, 12, "dots")
    s = eur(PAY)
    txt(c, s, 320, 474, "b", 78, TEAL, f)
    txt(c, "a month", 320 + tw(s, "b", 78) + 20, 474, "s", 36, WHITE, f)
    txt(c, "for as long as he lives", 320, 566, "r", 32, SOFT, a * ap(t, life))
    # what is taxed
    f = a * ap(t, tax)
    ghost = a * ap(t, t0 + 0.4) * 0.35
    card(c, 96, 644, 840, 322, LINE, max(f, ghost), 18)
    txt(c, "Counts as income for tax", 132, 704, "s", 34, WHITE, f)
    w = 768
    e = out(P(t, tax + 0.1, tax + 0.7))
    rect(c, 132, 736, w, 96, mix(PANEL, TEAL, 0.35), f, 10)
    rect(c, 132, 736, w * 0.18 * e, 96, RED, f, 10)
    txt(c, "18%", 132 + w * 0.09, 800, "b", 52, INK, f * P(e, 0.7, 1), 0.5)
    txt(c, "of each payment", 132 + w * 0.18 + 24, 796, "s", 34, WHITE, f)
    txt(c, "The share depends on his age at the start,", 132, 890, "r", 29, SOFT, f)
    txt(c, "and stays the same for life.", 132, 930, "r", 29, SOFT, f)
    # no way out after thirty days
    f = a * ap(t, days)
    card(c, 984, 644, 840, 322, LINE, max(f, ghost), 18)
    shut = ap(t, no, 0.3)
    for i in range(30):
        p = P(t, days + 0.1 + i * 0.035, days + 0.2 + i * 0.035)
        x, y = 1020 + i % 10 * 37, 680 + i // 10 * 37
        rect(c, x, y, 30, 30, mix(LINE, AMBER, p * (1 - 0.55 * shut)), f, 5)
    txt(c, "30 days", 1020, 838, "b", 46, WHITE, f)
    txt(c, "to change his mind", 1020, 884, "r", 29, SOFT, f)
    g = a * shut
    u = 24 * (1 - out(P(t, no, no + 0.35)))
    lock(c, 1470, 722 - u, 64, RED, g)
    txt(c, "then no way out", 1524, 738, "s", 32, WHITE, g)
    for s, y, l in ((can, 826, "cancel"), (ask, 894, "get the money back")):
        g = a * ap(t, s)
        cross(c, 1453, y - 11, 13, RED, g, 6, P(t, s, s + 0.35))
        txt(c, l, 1486, y, "s", 32, WHITE, g)
    txt(
        c,
        "Example amounts from the model, not a quote. Real offers can be lower.",
        1824,
        226,
        "r",
        24,
        MUTED,
        a * ap(t, gets),
        1,
    )


def s_parts(c, t, a, t0):
    T = lambda w, d=0: at("parts", w, d)
    head(c, t, a, t0, "His income", "Two parts, and only one is certain")
    g1, life, s1, yr, less, cut = (
        T(w, -0.1)
        for w in ("Three hundred", "for life", "The other", "for a year", "If the insurer", "they can be cut")
    )
    Z, k = 884, 1.44
    hg, hs = GUAR * k, SURP * k
    f = a * ap(t, t0 + 0.25)
    line(c, 96, Z, 1824, Z, MUTED, f, 3)
    # one payment
    x, w = 110, 220
    e = out(P(t, t0 + 0.3, t0 + 1.0))
    on1, on2 = ap(t, g1), ap(t, s1)
    rect(c, x, Z - hg * e, w, hg * e, TEAL, f * lerp(0.45, 1, on1), 8)
    rect(c, x, Z - (hg + hs) * e - 3, w, hs * e, LIME, f * lerp(0.45, 1, on2), 6)
    txt(c, eur(PAY), x + w / 2, Z - hg - hs - 26, "b", 50, WHITE, f, 0.5)
    txt(c, "a month", x + w / 2, Z + 42, "r", 28, MUTED, f, 0.5)
    g = a * on1
    txt(c, eur(GUAR), x + w / 2, Z - hg / 2, "b", 62, INK, g, 0.5)
    txt(c, "guaranteed", x + w / 2, Z - hg / 2 + 44, "s", 32, INK, g, 0.5)
    g = a * on2
    txt(c, eur(SURP), x + w / 2, Z - hg - hs / 2 + 11, "b", 40, INK, g, 0.5)
    txt(c, "from the insurer’s surplus", x + w + 24, Z - hg - hs / 2 + 11, "s", 32, LIME, g * (1 - ap(t, yr - 0.3)))
    # year after year: the guaranteed part goes on, and the surplus is declared one year at a time
    X, yw, n = 420, 156, 9
    q = io(P(t, life, life + 1.1))
    wide = (1824 - X) * q
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(X, Z - hg, max(0, wide), hg))
    fading(c, X, Z - hg, 1824 - X, hg, TEAL, a)
    for i in range(1, n):
        line(c, X + i * yw, Z - hg, X + i * yw, Z, INK, a * 0.22, 2)
    c.restore()
    g = a * ap(t, life + 0.5)
    lock(c, X + 52, Z - hg / 2 - 2, 50, INK, g)
    txt(c, "for life", X + 96, Z - hg / 2 + 12, "b", 48, INK, g)
    for i in range(n):
        s = yr + i * 0.27
        g = a * ap(t, s, 0.25) * min(1, (n + 1.2 - i) / 4)
        lower = io(P(t, cut + (i - 4) * 0.06, cut + 0.5 + (i - 4) * 0.06)) if i >= 4 else 0
        h = hs * lerp(1, 0.4, lower)
        u = 26 * (1 - out(P(t, s, s + 0.3)))
        rect(c, X + i * yw + 2, Z - hg - h - 3 - u, yw - 4, h, LIME, g, 5)
        if i >= 4:
            dashed(c, X + i * yw + 3, Z - hg - hs - 3, yw - 6, hs - h, RED, g * lower, 4, 2.5)
        txt(c, f"year {i + 1}", X + i * yw + yw / 2, Z + 42, "r", 27, MUTED, g, 0.5)
    g = a * ap(t, yr)
    txt(c, "promised one year at a time", X, Z - hg - hs - 30, "s", 34, LIME, g)
    g = a * ap(t, cut)
    txt(c, "and it can be cut", X + 4 * yw + 90, Z - hg - hs - 30, "s", 34, RED, g)
    note = "The cut is only drawn as an example. The model does not cut the surplus."
    txt(c, note, 96, 978, "r", 24, MUTED, a * ap(t, less))


def s_shape(c, t, a, t0):
    T = lambda w, d=0: at("shape", w, d)
    head(c, t, a, t0, "His income", "How is the surplus paid?")
    lev, const, only, less, rise, goes, once, mixd = (
        T(w, -0.1)
        for w in (
            "It can be",
            "That is called",
            "but it only",
            "if the insurer",
            "Or his income",
            "and rises",
            "Once it has",
            "Our contract",
        )
    )
    g = a * ap(t, T("once and for all", -0.1))
    lock(c, 1386, 156, 38, WHITE, g)
    txt(c, "He decides once, for good", 1824, 164, "s", 32, WHITE, g, 1)
    k0, k1, Z, yt, years = 300, 480, 842, 372, 30
    K = lambda v: (v - k0) / (k1 - k0) * (Z - yt)
    forms = (
        (lev, const, "Constant", "konstant", lambda i: FORM["level"]),
        (rise, rise, "Dynamic", "volldynamisch", lambda i: GUAR * (1 + FORM["growth"]) ** i),
        (mixd, mixd, "A mix: our contract", "teildynamisch", lambda i: GUAR + C["surp"][12 * i]),
    )
    w, pw = 552, 500
    for j, (s, s2, n, de, f_) in enumerate(forms):
        x = 96 + j * 588
        on = ap(t, s)
        f = a * ap(t, t0 + 0.3 + j * 0.12) * lerp(0.35, 1, on)
        card(c, x, 226, w, 700, mix(LINE, LIME, on * (0.9 if j == 2 else 0.5)), f, 18)
        g = f * ap(t, s2)
        txt(c, n, x + 28, 284, "b", 40, WHITE, g)
        txt(c, de, x + 28, 324, "r", 27, MUTED, g)
        X0, yw = x + 26, pw / years
        rect(c, X0, Z - K(GUAR), pw, K(GUAR), TEAL, f, 4)
        txt(c, "guaranteed", X0 + pw / 2, Z - K(GUAR) / 2 + 2, "s", 32, INK, f, 0.5)
        txt(c, eur(GUAR), X0 + pw / 2, Z - K(GUAR) / 2 + 42, "s", 30, INK, f, 0.5)
        # the surplus, year by year, for the years that are drawn by now
        q = {0: P(t, lev + 0.2, const + 0.2), 1: P(t, goes, goes + 2.0), 2: P(t, mixd + 0.1, mixd + 1.0)}[j] * years
        for i in range(years):
            e = out(clamp(q - i))
            if e <= 0:
                break
            h = K(f_(i)) - K(GUAR)
            if j == 0 and i >= 12:
                cut = io(P(t, less + 0.3 + (i - 12) * 0.03, less + 0.9 + (i - 12) * 0.03))
                dashed(c, X0 + i * yw, Z - K(GUAR) - h - 2, yw, 0.1, RED, f * cut, 0, 3)
                h *= 1 - 0.55 * cut
            rect(c, X0 + i * yw + 1, Z - K(GUAR) - 2 - h * e, yw - 2, h * e, LIME, f, min(3, h * e / 2))
        for i in range(0, years + 1, 10):
            txt(c, str(AGE + i), clamp(X0 + i * yw, X0 + 16, X0 + pw - 16), Z + 38, "r", 26, MUTED, f, 0.5)
    # constant, but only if the insurer earns enough
    x = 96 + 26
    g = a * ap(t, lev + 0.4)
    txt(c, "a level amount", x, Z - K(FORM["level"]) - 22, "s", 31, LIME, g * (1 - ap(t, only)))
    g = a * ap(t, less + 0.2)
    txt(c, "less, if the insurer", x + 212, Z - K(FORM["level"]) - 60, "s", 30, RED, g)
    txt(c, "earns less", x + 212, Z - K(FORM["level"]) - 22, "s", 30, RED, g)
    # a rise that stays
    x = 96 + 588 + 26
    g = a * ap(t, once)
    lock(c, x + 24, 446, 42, LIME, g)
    txt(c, "a rise, once given,", x + 62, 436, "s", 31, WHITE, g)
    txt(c, "can’t be taken back", x + 62, 476, "s", 31, WHITE, g)
    x = 96 + 2 * 588 + 26
    g = a * ap(t, mixd + 0.9)
    txt(c, "more at once,", x, 456, "s", 31, WHITE, g)
    txt(c, "and small rises", x, 496, "s", 31, WHITE, g)
    note = "His monthly income from age 65 to 95, drawn from €300 up. All three are worth the same on the day he buys. Only the mix comes from delib."
    txt(c, note, 96, 976, "r", 23, MUTED, a * ap(t, lev))


LIMIT = [  # the legal limit, and the year from which it applies; the steps of 1994 and 2000 came in July
    ({1995: 1994.5, 2001: 2000.5}.get(y, y), r) for y, r in D["limit"]
]


def s_rate(c, t, a, t0):
    T = lambda w, d=0: at("rate", w, d)
    head(c, t, a, t0, "The guaranteed amount", "First, an interest rate")
    lim, four, fell, rose, thirty, one, day, life, old, low = (
        T(w, -0.1)
        for w in (
            "with a legal",
            "the limit was",
            "It fell",
            "In 2025",
            "for the first time",
            "to one percent",
            "The rate on",
            "stays with",
            "At the old",
            "a tenth",
        )
    )
    x0, x1, yt, yb = 176, 1130, 350, 870
    X = lambda y: x0 + (y - 1987) / (2028 - 1987) * (x1 - x0)
    Y = lambda r: yb - r / 0.042 * (yb - yt)
    f = a * ap(t, t0 + 0.3)
    txt(c, "The legal limit on the interest in the price of a new contract", x0, 262, "s", 30, WHITE, a * ap(t, lim))
    for r in (0, 1, 2, 3, 4):
        line(c, x0, Y(r / 100), x1, Y(r / 100), LINE if r else MUTED, f, 1.5 if r else 2.5)
        txt(c, f"{r}%", x0 - 18, Y(r / 100) + 10, "r", 27, MUTED, f, 1)
    for y in (1990, 2000, 2010, 2020):
        txt(c, str(y), X(y), yb + 42, "r", 27, MUTED, f, 0.5)
    # the line, drawn as far as the narrator has come
    yr = month_at(
        t,
        [
            (lim, 1987),
            (four + 0.3, 1999),
            (fell, 2000.4),
            (rose - 0.5, 2024.9),
            (one - 0.2, 2024.99),
            (one + 0.5, 2028),
        ],
    )
    pts = []
    for (y, r), (z, _) in zip(LIMIT, LIMIT[1:] + [(2028, 0)]):
        if yr <= y:
            break
        pts += [(X(y), Y(r)), (X(min(z, yr)), Y(r))]
        rect(c, X(y), Y(r), X(min(z, yr)) - X(y), yb - Y(r), PURPLE, a * (0.5 if y == 2025 else 0.2))
    if len(pts) > 1:
        poly(c, pts, PURPLE, a, 7)
    g = a * ap(t, four + 0.2)
    txt(c, "4%", X(1997.5), Y(0.04) - 20, "b", 54, WHITE, g, 0.5)
    g = a * ap(t, T("to a quarter", -0.1))
    txt(c, "0.25%", X(2023.5), Y(0.0206), "b", 50, WHITE, g, 0.5)
    line(c, X(2023.5), Y(0.0195), X(2023.5), Y(0.0025) - 14, WHITE, g, 2.5)
    g = a * ap(t, one + 0.2)
    txt(c, "1%", X(2026.5), Y(0.01) - 22, "b", 54, WHITE, g, 0.5)
    # thirty years between two rises
    g = a * ap(t, thirty)
    yy = Y(0.0365)
    e = out(P(t, thirty, thirty + 0.8))
    for z in (1994.5, 2025):
        line(c, X(z), yy - 12, X(z), yy + 12, AMBER, g * (1 if z < 2000 else P(e, 0.95, 1)), 3)
    line(c, X(1994.5), yy, lerp(X(1994.5), X(2025), e), yy, AMBER, g, 3)
    label(c, (X(1994.5) + X(2025)) / 2 + 40, yy + 11, "30 years without a rise", AMBER, g, 28)
    # his guaranteed amount, and the rate of the day he buys
    line(c, 1196, 236, 1196, 930, LINE, a * ap(t, t0 + 0.3), 2)
    txt(c, "What sets this amount?", 1824, 478, "s", 36, WHITE, a * ap(t, t0 + 0.6) * (1 - ap(t, day - 0.4, 0.3)), 1)
    f = a * ap(t, day)
    txt(c, "He buys in 2025", 1256, 262, "s", 32, WHITE, f)
    person(c, 1298, 416, 124, TEAL, f)
    card(c, 1364, 292, 460, 124, mix(LINE, PURPLE, ap(t, day)), f, 16)
    txt(c, "1%", 1396, 376, "b", 64, PURPLE, f)
    g = a * ap(t, life)
    lock(c, 1540, 364, 42, WHITE, g)
    txt(c, "for life", 1580, 372, "s", 38, WHITE, g)
    Z, k, w = 840, 320 / GUAR, 210
    f = a * ap(t, t0 + 0.4)
    line(c, 1256, Z, 1824, Z, MUTED, f, 3)
    e = out(P(t, t0 + 0.4, t0 + 1.0))
    xa, xb = 1584, 1296
    rect(c, xa, Z - GUAR * k * e, w, GUAR * k * e, TEAL, f, 8)
    txt(c, eur(GUAR), xa + w / 2, Z - 150, "b", 54, INK, f, 0.5)
    txt(c, "guaranteed a month", 1824, Z + 90, "r", 26, SOFT, f, 1)
    txt(c, "at 1%", xa + w / 2, Z + 44, "s", 32, PURPLE, a * ap(t, day + 0.3), 0.5)
    f = a * ap(t, old)
    e = out(P(t, old, old + 0.6))
    v = D["old"]["guar"]
    rect(c, xb, Z - v * k * e, w, v * k * e, TEAL, f, 8)
    txt(c, eur(v), xb + w / 2, Z - 150, "b", 54, INK, f, 0.5)
    txt(c, "at 0.25%", xb + w / 2, Z + 44, "s", 32, PURPLE, f, 0.5)
    g = a * ap(t, low)
    dashed(c, xb, Z - GUAR * k, w, (GUAR - v) * k - 3, RED, g, 6, 3)
    label(c, xb + w / 2, Z - GUAR * k - 24, "−10%", RED, g, 38)
    txt(c, "The amount at 0.25% is an added run, not part of delib.", 1824, 976, "r", 24, MUTED, a * ap(t, old), 1)


def s_table(c, t, a, t0):
    T = lambda w, d=0: at("table", w, d)
    head(c, t, a, t0, "The guaranteed amount", "Second, how long he will live")
    pays, price, model, half, rule, since, same, women = (
        T(w, -0.1)
        for w in (
            "The insurer pays",
            "The price",
            "The model",
            "Half of that",
            "The other half",
            "since the end",
            "men and women",
            "And women",
        )
    )
    x0, x1, Z = 330, 1800, 868
    X = lambda g: x0 + (g - AGE) / 30 * (x1 - x0)
    f = a * ap(t, t0 + 0.3)
    line(c, x0, Z, x1, Z, MUTED, f, 3)
    for g in range(AGE, 96, 5):
        line(c, X(g), 262, X(g), Z, LINE, f * 0.6, 1.5)
        txt(c, str(g), X(g), Z + 44, "r", 30, MUTED, f, 0.5)
    txt(c, "age", x0 - 40, Z + 44, "r", 28, MUTED, f, 1)
    rows = (
        # what, who, the age, the colour, when, and where
        (("The price", "assumes"), A["price"], PURPLE, price, 286),
        (("The model", "expects"), A["him"], TEAL, model, 462),
        (("A woman,", "in the model"), A["her"], PINK, women, 704),
    )
    # he walks along, for as long as he lives
    u = io(P(t, pays, price + 0.2))
    gone = ap(t, price)
    person(c, lerp(X(AGE), X(AGE + 22), u), Z - 4, 150, TEAL, f * (1 - gone))
    txt(c, "?", lerp(X(AGE), X(AGE + 22), u) + 62, Z - 104, "b", 60, AMBER, a * ap(t, pays) * (1 - gone))
    for (l1, l2), g, col, s, y in rows:
        f = a * ap(t, s)
        e = io(P(t, s, s + (0.8 if col == PINK else 1.0)))
        txt(c, l1, 96, y + 38, "s", 32, WHITE, f)
        txt(c, l2, 96, y + 78, "s", 32, WHITE, f)
        w = (X(g) - x0) * e
        rect(c, x0, y, w, 110, col, f * 0.9, 12)
        k = clamp(e * 1.6 - 0.5)
        person(c, x0 + w - 46, y + 98, 88, INK, f)
        txt(c, f"{g:.0f}", x0 + w - 92, y + 74, "b", 58, INK, f * k, 1)
    txt(c, "on average", x0 + 26, 286 + 68, "r", 32, INK, a * ap(t, T("on average", -0.1)))
    # the gap, and its two halves
    y, h = 462, 110
    lo, mid, hi = X(A["him"]), X(A["mixed"]), X(A["price"])
    f = a * ap(t, model + 0.9)
    dashed(c, lo + 4, y, hi - lo - 4, h, WHITE, f, 8)
    line(c, hi, 286 + 110, hi, y, WHITE, f, 2.5, [6, 8])
    for s, xa, xb, col, n, l1, l2 in (
        (half, mid, hi, PURPLE, "+2", "caution", ""),
        (rule, lo, mid, PINK, "+2", "one price for", "men and women"),
    ):
        g = a * ap(t, s)
        e = out(P(t, s, s + 0.5))
        rect(c, xa + 3, y + h * (1 - e), xb - xa - 6, h * e, col, g, 6)
        txt(c, n, (xa + xb) / 2, y + 68, "b", 40, INK, g, 0.5)
        ly = y + h + 40
        if col == PURPLE:
            txt(c, l1, xa + 10, ly, "s", 30, mix(WHITE, PURPLE, 0.5), g)
        else:
            txt(c, l1, xb - 14, ly, "s", 30, mix(WHITE, PINK, 0.5), g, 1)
            txt(c, l2, xb - 14, ly + 38, "s", 30, mix(WHITE, PINK, 0.5), a * ap(t, same), 1)
    label(c, X(73.5), 462 + 156, "the law since 21 December 2012", PINK, a * ap(t, since), 28)
    note = "Average age at death, for people who are 65 when they buy. The death rates are an example made for delib, not the table that insurers use."
    txt(c, note, 96, 976, "r", 24, MUTED, a * ap(t, price))


def flag(c, x, y, s, col, a):
    """a question mark in a circle"""
    circ(c, x, y, s, INK, a)
    circ(c, x, y, s, col, a, 3)
    txt(c, "?", x, y + s * 0.42, "b", s * 1.2, col, a, 0.5)


def s_share(c, t, a, t0):
    T = lambda w, d=0: at("share", w, d)
    head(c, t, a, t0, "The surplus", "Where does it come from?")
    die, inv, law, nine, aside, come, nob, inp, tenth, ris = (
        T(w, -0.1)
        for w in (
            "People may die",
            "or investments",
            "By law",
            "at least ninety",
            "must be set",
            "That is where",
            "Nobody knows",
            "so the model",
            "here, a tenth",
            "rising by",
        )
    )
    # two sources
    for j, (s, l1, l2) in enumerate(
        (
            (die, "People die earlier", "than the price assumes"),
            (inv, "Investments earn more", "than the interest in the price"),
        )
    ):
        y = 236 + j * 176
        f = a * ap(t, t0 + 0.3 + j * 0.1) * lerp(0.35, 1, ap(t, s))
        card(c, 96, y, 560, 156, mix(LINE, PURPLE if j else TEAL, ap(t, s)), f, 18)
        if j == 0:
            g = P(t, s + 0.3, s + 0.9)
            person(c, 152, y + 128, 104, TEAL, f, g)
            cross(c, 152, y + 76, 24, RED, f * (t > s + 0.3), 7, g)
        else:
            for i, v in enumerate((0.34, 0.5, 0.72, 1.0)):
                e = out(P(t, s + 0.2 + i * 0.12, s + 0.6 + i * 0.12))
                rect(c, 118 + i * 19, y + 126 - 88 * v * e, 14, 88 * v * e, PURPLE, f, 3)
        txt(c, l1, 216, y + 68, "s", 33, WHITE, f)
        txt(c, l2, 216, y + 110, "r", 28, SOFT, f)
        pipe(
            c, [(656, y + 78), (716, y + 78), (716, 402), (772, 402)], t + j * 0.5, LIME, a * ap(t, s + 0.3), 4, 0.5, 8
        )
    # the gain, and how much of it is for the customers
    x, y, w, h = 776, 250, 190, 304
    f = a * ap(t, die + 0.4)
    full = 0.5 * out(P(t, die + 0.5, die + 1.3)) + 0.5 * out(P(t, inv + 0.4, inv + 1.2))
    cut = io(P(t, law + 0.1, law + 0.8))
    top = h * 0.1
    rect(c, x, y + h - h * full * 0.9, w, h * full * 0.9, LIME, f, 8)
    rect(c, x, y + h * (1 - full) - 8 * cut, w, top * full, mix(LIME, SOFT, cut), f, 6)
    txt(c, "the gain", x + w / 2, y + h / 2 + 24, "s", 36, INK, f * P(full, 0.6, 1) * (1 - P(t, law, law + 0.3)), 0.5)
    g = a * ap(t, nine)
    txt(c, "90%", x + w / 2, y + h / 2 + 30, "b", 72, INK, g, 0.5)
    txt(c, "at least", x + w / 2, y + h / 2 + 72, "s", 30, INK, g, 0.5)
    g = a * ap(t, law + 0.5)
    txt(c, "at most 10% for the insurer", x + w + 24, y + 22, "r", 28, SOFT, g)
    # set aside for the customers, and paid out year by year
    g = a * ap(t, aside)
    lev = 232 * io(P(t, aside, aside + 1.6))
    bx, by, bw, bh = 1160, 306, 312, 248
    pipe(c, [(x + w + 6, 440), (bx - 8, 440)], t, LIME, g, 5, 0.6, 9)
    tank(c, bx, by, bw, bh, lev, t, g, LIME)
    txt(c, "set aside", bx + bw / 2, by + 132, "s", 34, INK, g * P(lev, 130, 200), 0.5)
    txt(c, "for the customers", bx + bw / 2, by + 172, "s", 30, INK, g * P(lev, 130, 200), 0.5)
    g = a * ap(t, come)
    pipe(c, [(bx + bw + 8, 480), (1676, 480)], t, LIME, g, 5, 0.6, 9)
    person(c, 1730, 556, 190, TEAL, g)
    txt(c, "his surplus", 1730, 330, "s", 32, LIME, g, 0.5)
    # nobody knows, so it is an input
    line(c, 96, 604, 1824, 604, LINE, a * ap(t, nob), 2)
    X0, Z, yw, n = 980, 926, 41.5, 20
    ghost = a * ap(t, t0 + 0.5) * 0.35
    f = max(ghost, a * ap(t, nob))
    txt(c, "The surplus in his monthly income", X0, 652, "s", 30, WHITE, f)
    line(c, X0, Z, X0 + n * yw, Z, MUTED, f, 3)
    k = 200 / C["surp"][12 * n]
    for i in range(n):
        xx = X0 + i * yw
        s = tenth + 0.1 + i * 0.02
        v = lerp(SURP, C["surp"][12 * i], io(P(t, ris + i * 0.02, ris + 0.5 + i * 0.02)))
        q = ap(t, s)
        if i % 4 == 1:
            flag(c, xx + yw / 2 + 21, Z - 92, 30, SOFT, a * ap(t, nob + 0.2 + i * 0.05) * (1 - q))
        rect(c, xx + 2, Z - v * k * q, yw - 5, v * k * q, LIME, a * q, 4)
    for i, al in ((0, 0), (9, 0.5), (19, 1)):
        txt(c, f"year {i + 1}", X0 + (i + al) * yw, Z + 36, "r", 25, MUTED, f, al)
    txt(c, eur(SURP), X0, Z - SURP * k - 16, "b", 34, LIME, a * ap(t, tenth + 0.4))
    txt(
        c,
        eur(C["surp"][12 * (n - 1)]),
        X0 + n * yw - 3,
        Z - C["surp"][12 * (n - 1)] * k - 16,
        "b",
        34,
        LIME,
        a * ap(t, ris + 0.9),
        1,
    )
    f = a * ap(t, inp)
    card(c, 96, 640, 800, 290, mix(LINE, AMBER, 0.7 * ap(t, inp)), max(f, ghost), 16, INK)
    txt(c, "surplus_scale_table.csv", 128, 696, "M", 30, WHITE, f)
    txt(c, "what the model is given", 128, 736, "r", 27, SOFT, f)
    txt(c, "at the start", 560, 790, "r", 26, MUTED, f, 1)
    txt(c, "rise a year", 860, 790, "r", 26, MUTED, f, 1)
    line(c, 128, 808, 864, 808, LINE, f, 2)
    txt(c, "teildynamisch", 128, 862, "m", 30, WHITE, f)
    txt(c, pct(B["first"]), 560, 866, "b", 46, LIME, a * ap(t, tenth), 1)
    txt(c, pct(B["growth"]), 860, 866, "b", 46, LIME, a * ap(t, ris), 1)
    txt(c, "of the guaranteed amount", 560, 906, "r", 24, SOFT, a * ap(t, tenth), 1)


ROWS = (
    # the cover, in German, its model point, what its cost is, and when it is named
    ("No cover", "", "2", "", "On its own"),
    ("Guarantee period", "Rentengarantiezeit", "1", "two percent", "A guarantee"),
    ("Money back", "Kapitalrückgewähr", "3", "nineteen", "Or his family"),
    ("Income for his wife", "Hinterbliebenenrente", "4", "fourteen", "Or his wife"),
)


def s_death(c, t, a, t0):
    T = lambda w, d=0: at("death", w, d)
    head(c, t, a, t0, "An early death", "What if he dies early?")
    stop, trade, ours = (T(w, -0.1) for w in ("just stops", "So he can", "as in our"))
    top, dy, h = 240, 184, 170
    X0, yw = 1010, 26.0
    X = lambda g: X0 + (g - AGE) * yw
    base = COVER["2"]
    dead = T("What if", 0.5)
    f = a * ap(t, t0 + 0.3)
    txt(c, "his income each month", 560, 222, "r", 25, MUTED, a * ap(t, trade))
    txt(c, "if he dies after four years", X0, 222, "r", 25, MUTED, a * ap(t, dead))
    for j, (n, de, k, cost, s) in enumerate(ROWS):
        s, y = T(s, -0.1), top + j * dy
        on = ap(t, s)
        f = a * ap(t, t0 + 0.3 + j * 0.1) * lerp(0.3, 1, on)
        mine = j == 1 and t > ours
        card(c, 96, y, 1728, h, mix(LINE, TEAL, on * (1 if mine else 0.5)), f, 18, sw=4 if mine else 2)
        txt(c, n, 128, y + (74 if de else 96), "s", 37, WHITE, f)
        txt(c, de, 128, y + 114, "r", 26, MUTED, f)
        if j == 1:
            txt(c, "our contract", 144 + tw(de, "r", 26), y + 114, "s", 26, TEAL, a * ap(t, ours))
        # his income, and what the cover costs
        v = COVER[k]
        w = 330 * v / base
        g = f * ap(t, max(s, trade) if j else trade)
        rect(c, 560, y + 42, w, 86, TEAL, g, 8)
        txt(c, eur(v), 582, y + 102, "b", 46, INK, g)
        if cost:
            s2 = T(cost, -0.1)
            g = a * ap(t, s2)
            dashed(c, 560 + w + 2, y + 43, 330 - w - 2, 84, RED, g, 4)
            label(c, 900, y + 38, pct(v / base - 1), RED, g, 32, 0.5)
        # what is paid, before and after his death
        Z = y + 138
        line(c, X0, Z, X(95), Z, MUTED, f, 2)
        u = 74 * v / base
        for i in range(4):
            e = out(P(t, t0 + 0.5 + i * 0.08, t0 + 0.9 + i * 0.08))
            rect(c, X(AGE + i) + 2, Z - u * e, yw - 4, u * e, TEAL, f, 3)
        if j == 0:
            g = P(t, dead, dead + 0.5)
            cross(c, X(69) + 20, Z - 40, 14, RED, a * (t > dead), 6, g)
            txt(c, "nothing more", X(69) + 54, Z - 28, "s", 32, RED, a * ap(t, stop))
        elif j == 1:
            for i in range(4, TERM):
                q = s + 0.9 + (i - 4) * 0.14
                e = out(P(t, q, q + 0.4))
                rect(c, X(AGE + i) + 2, Z - u * e, yw - 4, u * e, BLUE, a, 3)
            g = a * ap(t, T("for ten years", -0.1))
            xe = X(AGE + TERM) - 2
            line(c, X0 + 2, Z - u - 16, xe, Z - u - 16, WHITE, g, 2.5)
            for xx in (X0 + 2, xe):
                line(c, xx, Z - u - 24, xx, Z - u - 8, WHITE, g, 2.5)
            txt(c, "ten years at least", xe + 20, Z - u - 4, "s", 29, WHITE, g)
            txt(c, "to his family", xe + 20, Z - 20, "r", 28, BLUE, a * ap(t, s + 1.2))
        elif j == 2:
            q = T("the rest of his", -0.1)
            e = out(P(t, q, q + 0.5))
            g = a * ap(t, q, 0.3)
            rect(c, X(69) + 4, Z - 92 * e, 236, 92 * e, BLUE, g, 8)
            txt(c, eur(D["refund"]), X(69) + 122, Z - 42, "b", 42, INK, g * P(e, 0.7, 1), 0.5)
            txt(c, "at once", X(69) + 122, Z - 13, "s", 24, INK, g * P(e, 0.7, 1), 0.5)
            txt(c, "€100,000, less the", X(69) + 264, Z - 58, "r", 27, BLUE, g)
            txt(c, "guaranteed payments so far", X(69) + 264, Z - 22, "r", 27, BLUE, g)
        else:
            q = T("sixty percent", -0.1)
            for i in range(4, 30):
                e = out(P(t, q + (i - 4) * 0.04, q + 0.4 + (i - 4) * 0.04))
                rect(
                    c,
                    X(AGE + i) + 2,
                    Z - u * D["wife"]["share"] * e,
                    yw - 4,
                    u * D["wife"]["share"] * e,
                    PINK,
                    a * min(1, (31 - i) / 12),
                    3,
                )
            txt(
                c,
                "60% of it, for the rest of her life",
                X(69) + 8,
                Z - u * D["wife"]["share"] - 16,
                "r",
                28,
                PINK,
                a * ap(t, q),
            )
    txt(c, "Model points 2, 1, 3 and 4. His wife is 62.", 96, 990, "r", 23, MUTED, a * ap(t, trade))


CSVS = (
    ("model_point_table.csv", "14 example contracts"),
    ("mort_table.csv", "death rates, by age and sex"),
    ("improvement_table.csv", "how fast they fall"),
    ("surplus_scale_table.csv", "the forms of surplus"),
    ("hoechstrechnungszins_table.csv", "the limit on the interest rate"),
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Sofort_DE_S")
    sp, da, pj, mo, two, care, real, nobody = (
        T(w, -0.1)
        for w in (
            "two spaces",
            "Data reads",
            "Projection takes",
            "month by",
            "It uses two",
            "careful ones",
            "and realistic",
            "And nobody",
        )
    )
    f = a * ap(t, T("is built"))
    pill(c, 93 + tw("Sofort_DE_S", "b", 66) + 36, 128, "built with modelx", TEAL, f, 25)
    for i, (n, l) in enumerate(CSVS):
        h = P(t, da + 0.25 + i * 0.12, da + 0.6 + i * 0.12)
        dim = 1 if i in (1, 2) else lerp(1, 0.45, ap(t, two) * (1 - ap(t, nobody)))
        f = a * ap(t, t0 + 0.6 + i * 0.1) * lerp(0.5, 1, h) * dim
        y = 226 + i * 122
        hot = ap(t, two) * (1 - ap(t, nobody)) if i in (1, 2) else 0
        card(c, 96, y, 500, 106, mix(mix(LINE, AMBER, h * 0.6), WHITE, hot * 0.7), f, 14, INK)
        txt(c, n, 120, y + 46, "M", 24, WHITE, f)
        txt(c, l, 120, y + 82, "r", 25, SOFT, f)
        g = f * P(t, da + 0.25, da + 0.6)
        pipe(c, [(596, y + 53), (644, y + 53), (644, 540), (690, 540)], t + i * 0.4, AMBER, g, 3, 0.55, 6)
    # no file for people who cancel
    y = 226 + 5 * 122
    g = a * ap(t, nobody)
    dashed(c, 96, y, 500, 106, RED, g, 14)
    txt(c, "No file for people who cancel", 120, y + 46, "s", 26, WHITE, g)
    txt(c, "nobody can", 120, y + 82, "r", 25, SOFT, a * ap(t, T("because nobody", -0.1)))
    cross(c, 556, y + 53, 15, RED, g, 6, P(t, nobody, nobody + 0.4))
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.5, 1, P(t, sp, sp + 0.4))
    card(c, 690, 440, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 825, 524, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 825, 578, "r", 24, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.5, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(960, 540), (1040, 540)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1040, 440, 300, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1190, 524, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1190, 578, "m", 27, TEAL, f * h, 0.5)
    # two sets of death rates
    for j, (s, n, l1, l2, col) in enumerate(
        (
            (care, "FIRST", "careful", "for the price", PURPLE),
            (real, "SECOND", "realistic", "for the payments", TEAL),
        )
    ):
        x, g = 690 + j * 335, a * ap(t, s)
        card(c, x, 712, 315, 190, col, g, 16, mix(PANEL, col, 0.14))
        txt(c, n, x + 26, 758, "M", 26, col, g)
        txt(c, l1, x + 26, 810, "b", 40, WHITE, g)
        txt(c, l2, x + 26, 854, "r", 27, SOFT, g)
    g = a * ap(t, two)
    txt(c, "Two sets of death rates", 690, 692, "s", 29, WHITE, g)
    for i, (k, l1, l2, col) in enumerate(
        (
            (1, "Our contract", "ten years guaranteed", TEAL),
            (2, "No cover", "stops when he dies", RED),
            (3, "Money back", "to his family", BLUE),
            (4, "Income for his wife", "60% of his, for life", PINK),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 226 + i * 172
        pipe(c, [(1340, 540), (1390, 540), (1390, y + 78), (1440, y + 78)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1440, y, 384, 156, mix(LINE, col, 0.8), f, 16)
        txt(c, f"Projection[{k}]", 1466, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1466, y + 76, "s", 26, WHITE, f)
        txt(c, l2, 1466, y + 106, "r", 24, SOFT, f)
        n = 24
        u = P(t, mo - 0.2, mo + 1.5) * n
        for m_ in range(n):
            rect(c, 1466 + m_ * 14, y + 120, 10, 20, mix(LINE, TEAL, clamp(u - m_)), f, 3)


Q = M["t"]  # the month shown step by step
GONE = 1 - M["alive"]
STEP = (
    # the cell, what it is, its value, its colour, and the words that switch it on
    (f"annuity_guar_pp({Q})", "the guaranteed amount: it never changes", f"{GUAR:,.2f}", TEAL, "The guaranteed"),
    (
        f"annuity_surp_pp({Q})",
        "the surplus: 36.27 at the start, and five rises of 1%",
        f"{M['surp']:,.2f}",
        LIME,
        "and the surplus",
    ),
    (f"annuity_pp({Q})", "both together", f"{M['pay']:,.2f}", WHITE, "make four"),
    (f"lives_if({Q})", "the chance that he is alive", pct(M["alive"], 2), WHITE, "With a chance"),
    (f"annuity_payments({Q})", f"{M['pay']:,.2f} × {pct(M['alive'], 2)}", f"{M['him']:,.2f}", TEAL, "and gets it"),
    (
        f"certain_floor({Q})",
        "1 while the ten years are running, and 0 after that",
        f"{M['floor']:.0f}",
        WHITE,
        "because the",
    ),
    (
        f'claims({Q}, "GUARANTEE")',
        f"{M['pay']:,.2f} × {pct(GONE, 2)} × {M['floor']:.0f}",
        f"{M['family']:,.2f}",
        BLUE,
        "are still",
    ),
    (f"expenses({Q})", "60 a year, and 1.50 for each payment, with inflation", f"{M['exp']:,.2f}", RED, "and adds"),
    (f"net_cf({Q})", "all of it leaves the insurer", f"−{-M['net']:,.2f}", WHITE, "the expenses"),
)


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    one = T("Take one")
    txt(c, f"Projection[1], t = {Q}", 1824, 96, "m", 27, MUTED, a * ap(t, one), 1)
    on = [T(s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _) in enumerate(STEP):
        s0 = T("the same", -0.1) + i * 0.1
        w = P(t, s0, s0 + 0.12) * (1 - P(t, s0 + 0.3, s0 + 0.8))  # a glance down the list first
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < len(STEP) - 1 else 0))
        f = a * ap(t, t0 + 0.3 + i * 0.05) * lerp(0.4, 1, max(h, w))
        y = 226 + i * 83
        card(c, 96, y, 1060, 73, mix(LINE, col, max(h, w)), f, 12, mix(PANEL, col, 0.2 * max(act, w)))
        circ(c, 138, y + 36.5, 19, col, f * lerp(0.25, 1, max(h, w)))
        txt(c, str(i + 1), 138, y + 45, "s", 24, INK if max(h, w) > 0.5 else WHITE, f, 0.5)
        txt(c, n, 176, y + 33, "M", 25, WHITE, f)
        txt(c, l, 176, y + 61, "r", 23, SOFT, f)
        txt(c, v, 1130, y + 49, "b", 37, col, f * h, 1)
    # what can happen, with its chance and its amount
    x, w = 1216, 608
    f = a * ap(t, one)
    txt(c, f"Year {Q // 12 + 1}", x, 276, "b", 46, WHITE, f)
    txt(c, "he is 70, if he is alive", x, 318, "r", 29, SOFT, f)
    g = a * ap(t, on[0])
    k = 92 / M["pay"]
    stack(c, x + 540, 322, 60, k, GUAR * ap(t, on[0]), M["surp"] * ap(t, on[1]), g)
    txt(c, eur(M["pay"], 2), x + 524, 306, "b", 36, WHITE, a * ap(t, on[2]), 1)
    mul = T("multiplies each", -0.1)
    rows = (
        ("He is alive", "to him", M["alive"], TEAL, on[3], on[4], M["him"]),
        ("He has died", "to his family, in the first ten years", GONE, BLUE, T("If he has", -0.1), on[6], M["family"]),
    )
    for j, (n, l, ch, col, s1, s2, v) in enumerate(rows):
        y = 350 + j * 196
        f = a * ap(t, t0 + 0.5 + j * 0.1) * lerp(0.35, 1, ap(t, s1))
        card(c, x, y, w, 180, mix(LINE, col, ap(t, s1)), f, 16)
        ix = x + 58
        if j == 0:
            person(c, ix, y + 158, 132, TEAL, f)
        else:
            person(c, ix, y + 158, 132, TEAL, f, P(t, s1, s1 + 0.5))
            cross(c, ix, y + 92, 26, RED, f * (t > s1), 7, P(t, s1 + 0.2, s1 + 0.7))
        txt(c, n, x + 128, y + 50, "s", 33, WHITE, f)
        txt(c, l, x + 128, y + 88, "r", 25, SOFT, a * ap(t, s2))
        p = P(t, mul + j * 0.28, mul + 0.35 + j * 0.28)
        cs = pct(ch, 2)
        txt(c, cs, x + 128, y + 148, "b", 28, WHITE, a * ap(t, s1 + 0.1))
        txt(c, "×", x + 138 + tw(cs, "b", 28), y + 148, "r", 28, SOFT, a * p)
        txt(c, eur(M["pay"], 2), x + 166 + tw(cs, "b", 28), y + 148, "b", 28, WHITE, a * p)
        txt(c, eur(v, 2), x + w - 24, y + 150, "b", 40, col, a * p, 1)
    f = a * ap(t, on[7])
    txt(c, "+ expenses", x + 24, 794, "r", 31, SOFT, f)
    txt(c, eur(M["exp"], 2), x + w - 24, 794, "b", 36, RED, f, 1)
    line(c, x, 824, x + w, 824, MUTED, f, 2)
    f = a * ap(t, on[8])
    txt(c, "Paid out,", x, 878, "s", 32, WHITE, f)
    txt(c, "on average", x, 920, "s", 32, WHITE, f)
    txt(c, eur(-M["net"], 2), x + w - 24, 908, "b", 62, WHITE, f, 1)


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    go, end, after, ends, living = (
        T("for six", 0.2),
        T("a hundred and twenty-one"),
        T("After ten years", -0.1),
        T("the guarantee"),
        T("only the living", -0.1),
    )
    G = 12 * TERM  # the first month after the guarantee period
    RH, Y = 78, 308
    s = month_at(t, [(go, 0), (end, N - 8), (after, N - 8), (after + 0.9, G - 3)])
    reached = min(N, int(s) + int(clamp((t - t0 - 0.3) / 0.2 + 1, 0, 8)))
    done = t >= end
    cols = (
        ("t", 166, "m", WHITE),
        ("age", 244, "m", SOFT),
        ("guaranteed", 404, "m", TEAL),
        ("surplus", 524, "m", LIME),
        ("alive", 664, "m", WHITE),
        ("to him", 804, "m", TEAL),
        ("family", 924, "m", BLUE),
        ("expenses", 1060, "m", RED),
        ("paid out", 1218, "M", WHITE),
    )
    card(c, 96, 226, 1146, 710, LINE, q, 18)
    for n, x, _, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1226, 296, LINE, q, 2)
    hot = ap(t, ends)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1146, 630))
    for i in range(int(s), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * ap(t, t0 + 0.3 + min(i, 7) * 0.2)
        rect(c, 104, y - 50, 1130, RH, (28, 44, 70), vis * (0.55 if i % 2 else 0.1), 8)
        if t > after:
            f = a * hot
            if i < G:
                rect(c, 814, y - 50, 120, RH, BLUE, f * 0.22)
            if i == G:
                line(c, 104, y - 50, 1234, y - 50, WHITE, f, 3, [10, 10])
        row = (
            f"{i}",
            f"{AGE + i // 12}",
            f"{GUAR:,.2f}",
            f"{C['surp'][i]:,.2f}",
            pct(C["alive"][i], 2),
            f"{C['him'][i]:,.2f}",
            f"{C['family'][i]:,.2f}",
            f"{C['exp'][i]:,.2f}",
            f"{C['him'][i] + C['family'][i] + C['exp'][i]:,.2f}",
        )
        for (n, x, k, col), v in zip(cols, row):
            txt(c, v, x, y + 4, k, 25, col, vis, 1)
    c.restore()
    e = a * ap(t, t0 + 0.3)
    txt(c, f"{N if done else reached}", 1824, 300, "b", 100, WHITE, e, 1)
    txt(c, "months calculated", 1824, 344, "r", 28, MUTED, e, 1)
    # the chance that a payment is made, and to whom
    x0, x1, yt, yb = 1330, 1824, 470, 850
    X = lambda m: x0 + m / N * (x1 - x0)
    V = lambda v: yb - v * (yb - yt)
    m = N if done else min(N, reached)
    txt(c, "The chance that a payment is made", x0, 434, "s", 28, WHITE, e)
    f = e
    pts = [(X(i), V(C["alive"][i])) for i in range(0, m + 1)]
    area(c, pts, [(px, yb) for px, _ in pts], TEAL, f * 0.9)
    g = min(m, G)
    if g > 1:
        up = [(X(i), V(C["alive"][i])) for i in range(0, g + 1)]
        area(c, [(X(0), V(1)), (X(g), V(1))], up, BLUE, f)
    line(c, x0, yb, x1, yb, MUTED, e, 2.5)
    for v in (0.5, 1):
        line(c, x0, V(v), x1, V(v), LINE, e * 0.8, 1.5)
        txt(c, pct(v), x0 - 12, V(v) + 9, "r", 24, MUTED, e, 1)
    for age in (65, 75, 85, 95, 121):
        xx = X(12 * (age - AGE))
        txt(c, str(age), xx, yb + 36, "r", 25, MUTED, e, 0.5 if age < 121 else 1)
    g = a * ap(t, ends)
    line(c, X(G), V(1) - 16, X(G), yb, WHITE, g, 3, [8, 8])
    txt(c, "the guarantee ends", X(G) + 14, V(1) + 24, "s", 27, WHITE, g)
    txt(c, "only the living", X(G) + 130, V(0.62), "s", 29, TEAL, a * ap(t, living))
    txt(c, "are paid", X(G) + 130, V(0.62) + 36, "s", 29, TEAL, a * ap(t, living))
    txt(c, "to his family", X(0) + 6, yb + 82, "s", 26, BLUE, a * ap(t, t0 + 1.2))
    txt(c, "to him", X(0) + 6 + tw("to his family   ", "s", 26), yb + 82, "s", 26, TEAL, a * ap(t, t0 + 1.2))
    txt(c, "Projection[1]: one row for every month, in euros", 96, 976, "r", 25, MUTED, q)


YEARS = [
    (
        sum(GUAR * C["factor"][t] for t in range(12 * y, 12 * y + 12)),
        sum(C["surp"][t] * C["factor"][t] for t in range(12 * y, 12 * y + 12)),
    )
    for y in range(N // 12)
]


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "What the insurer expects to pay")
    yr, inall, out_, give, prom, rest = (
        T(w, -0.1) for w in ("year by", "In all", "a hundred and five", "for the hundred", "Ninety-four", "The rest")
    )
    # year by year
    x0, yt, Z, n = 200, 290, 860, 42
    yw = 24.6
    k = (Z - yt) / 5500
    f = a * ap(t, t0 + 0.25)
    txt(c, "Paid in each year, on average", x0, 250, "s", 30, WHITE, f)
    for v in (0, 1000, 2000, 3000, 4000, 5000):
        line(c, x0, Z - v * k, x0 + n * yw + 6, Z - v * k, LINE if v else MUTED, f, 1.5 if v else 3)
        txt(c, eur(v), x0 - 16, Z - v * k + 9, "r", 25, MUTED, f, 1)
    for i in range(n):
        s = yr - 0.3 + i * 0.045
        e = out(P(t, s, s + 0.45))
        stack(c, x0 + 4 + i * yw, Z, yw - 4.5, k, *YEARS[i], a, e, 3)
    for g in range(65, 110, 10):
        txt(c, str(g), x0 + 4 + (g - AGE + 0.4) * yw, Z + 40, "r", 27, MUTED, f, 0.5)
    txt(c, "his age", x0 - 16, Z + 40, "r", 25, MUTED, f, 1)
    g = a * ap(t, yr + 1.0)
    xe = x0 + 4 + TERM * yw - 5
    yb = Z - 5330 * k
    line(c, x0 + 4, yb, xe, yb, WHITE, g, 2.5)
    for xx in (x0 + 4, xe):
        line(c, xx, yb - 8, xx, yb + 8, WHITE, g, 2.5)
    txt(c, "certain for ten years", xe + 18, yb + 10, "s", 28, WHITE, g)
    # in all
    X1, X2, w = 1352, 1604, 216
    k2 = 560 / 110000
    f = a * ap(t, inall)
    line(c, 1340, Z, 1824, Z, MUTED, f, 3)
    e = out(P(t, give, give + 0.6))
    rect(c, X1, Z - PRICE * k2 * e, w, PRICE * k2 * e, AMBER, a * ap(t, give, 0.3), 8)
    txt(c, "he paid", X1 + w / 2, Z + 42, "s", 30, AMBER, a * ap(t, give), 0.5)
    txt(c, eur(PRICE), X1 + w / 2, Z - 290, "b", 42, INK, a * ap(t, give + 0.3), 0.5)
    e = out(P(t, out_, out_ + 0.8))
    h1, h2 = C["promised"] * k2 * e, C["extra"] * k2 * e
    d1, d2 = lerp(0.55, 1, ap(t, prom)), lerp(0.55, 1, ap(t, rest))
    f = a * ap(t, out_, 0.3)
    rect(c, X2, Z - h1, w, h1, TEAL, f * d1, 8)
    rect(c, X2, Z - h1 - h2 - 3, w, h2, LIME, f * d2, 6)
    txt(c, "is paid out", X2 + w / 2, Z + 42, "s", 30, WHITE, f, 0.5)
    txt(c, eur(round(PAID, -3)), X2 + w / 2, Z - h1 - h2 - 26, "b", 48, WHITE, a * ap(t, out_ + 0.4), 0.5)
    g = a * ap(t, prom)
    txt(c, eur(round(C["promised"], -3)), X2 + w / 2, Z - 290, "b", 42, INK, g, 0.5)
    txt(c, "guaranteed", X2 + w / 2, Z - 250, "s", 29, INK, g, 0.5)
    g = a * ap(t, rest)
    txt(c, eur(round(C["extra"], -3)) + " surplus", X2 + w / 2, Z - h1 - h2 / 2 + 6, "s", 24, INK, g, 0.5)
    note = f"To him and his family, added up without discounting. The insurer’s expenses of {eur(sum(C['exp']))} come on top."
    txt(c, note, 96, 976, "r", 24, MUTED, a * ap(t, inall))


CUM = [0.0]
for v in C["pay"]:
    CUM.append(CUM[-1] + v)


def crowd(c, x, y, n, cols, h, dx, dy, col, a):
    """n small figures in rows of `cols`; col(i) gives the colour of figure i, and how far it is gone"""
    for i in range(n):
        k, gone = col(i)
        person(c, x + i % cols * dx, y + i // cols * dy, h, k, a, gone)


def s_even(c, t, a, t0):
    T = lambda w, d=0: at("even", w, d)
    head(c, t, a, t0, "The results", "What he gets out of it")
    five, back, half, nine, one, buys, runs = (
        T(w, -0.1)
        for w in (
            "At eighty-five",
            "his hundred",
            "More than half",
            "At ninety-five",
            "almost one",
            "That is what",
            "an income that",
        )
    )
    B_ = D["back"] + 1  # the number of payments that bring his money back
    m = month_at(
        t, [(t0 + 0.3, 0), (five + 0.8, B_), (nine - 0.3, B_), (nine + 0.7, 360), (buys, 360), (runs + 1.6, 420)]
    )
    # what he has been paid, as long as he lives
    x0, x1, yt, yb = 250, 1096, 270, 860
    X = lambda q: x0 + q / 420 * (x1 - x0)
    Y = lambda v: yb - v / 180000 * (yb - yt)
    f = a * ap(t, t0 + 0.25)
    txt(c, "Paid to him so far, if he stays alive", x0, 246, "s", 30, WHITE, f)
    for v in (0, 50000, 100000, 150000):
        on = v == 100000
        line(
            c,
            x0,
            Y(v),
            x1,
            Y(v),
            AMBER if on else LINE if v else MUTED,
            f,
            3.5 if on else 1.5 if v else 3,
            [12, 12] if on else None,
        )
        txt(c, eur(v), x0 - 18, Y(v) + 10, "s" if on else "r", 27, AMBER if on else MUTED, f, 1)
    txt(c, "what he paid", x0 + 14, Y(100000) - 16, "s", 28, AMBER, f)
    for g in range(65, 101, 5):
        txt(c, str(g), X(12 * (g - 65)), yb + 42, "r", 27, MUTED, f, 0.5)
    txt(c, "his age", x0 - 32, yb + 42, "r", 27, MUTED, f, 1)
    k = int(m)
    top = lerp(CUM[k], CUM[min(k + 1, N)], m - k)
    pts = [(X(i), Y(CUM[i])) for i in range(0, k + 1, 6)] + [(X(m), Y(top))]
    if len(pts) > 1:
        area(c, pts, [(px, yb) for px, _ in pts], TEAL, f * 0.18)
        poly(c, pts, TEAL, f, 7)
    px, py = pts[-1]
    circ(c, px, py, 11, TEAL, f)
    person(c, px, py - 20, 92, WHITE, f)
    g = a * ap(t, five + 0.5) * (1 - ap(t, nine - 0.4))
    label(c, px, py - 144, "85", WHITE, g, 40)
    g = a * ap(t, nine + 0.4) * (1 - ap(t, buys))
    label(c, px, py - 144, "95", WHITE, g, 40)
    f2 = a * ap(t, back + 0.2)
    line(c, X(B_), Y(100000) + 14, X(B_), yb, WHITE, f2 * 0.8, 2.5, [6, 9])
    arrow(c, px + 18, py - 16, px + 84, py - 66, TEAL, a * ap(t, runs + 1.4), 6)
    txt(c, "for life", px - 60, py - 140, "s", 36, TEAL, a * ap(t, runs + 1.2), 0.5)
    # a hundred men who start together
    x, y = 1270, 352
    alive = C["alive"][min(k, N)]
    left = 100 * alive
    f = a * ap(t, t0 + 0.4)
    txt(c, "100 men who start at 65", 1246, 246, "s", 30, WHITE, f)
    order = [(i * 37) % 100 for i in range(100)]  # they leave here and there
    rank = {p_: i for i, p_ in enumerate(order)}
    crowd(c, x, y, 100, 10, 50, 56, 56.5, lambda i: (TEAL, clamp(rank[i] + 1 - left)), f)
    g = a * ap(t, t0 + 0.8)
    txt(c, f"{left:.0f}", 1246, 966, "b", 64, TEAL, g)
    txt(c, "still alive, and still paid", 1246 + tw(f"{left:.0f}", "b", 64) + 18, 962, "s", 30, SOFT, g)


def s_woman(c, t, a, t0):
    T = lambda w, d=0: at("woman", w, d)
    head(c, t, a, t0, "The results", "The same contract, for a woman")
    fem, inc, same, longer, more, pay, who, men = (
        T(w, -0.1)
        for w in (
            "for a woman",
            "Her income",
            "to the cent",
            "she lives four",
            "and the insurer",
            "eighteen",
            "So it matters",
            "forty-five men",
        )
    )
    f = a * ap(t, t0 + 0.25)
    g = a * ap(t, fem)
    bx = (330, 700)  # his bars, and hers
    Z = 420
    person(c, bx[0] + 150, Z, 176, TEAL, f)
    person(c, bx[1] + 150, Z, 176, PINK, g)
    line(c, 96, Z + 2, 1290, Z + 2, LINE, f, 3)
    hers = HER["promised"] + HER["extra"]
    y1, y2 = C["reach"] - AGE, HER["reach"] - AGE
    rows = (
        # what, his and hers as numbers and as texts, when, and the difference
        ("Income", "each month", PAY, HER["pay"][0], eur(PAY, 2), eur(HER["pay"][0], 2), inc, same, "the same", WHITE),
        (
            "Lives to",
            "on average",
            y1,
            y2,
            f"{C['reach']:.0f}",
            f"{HER['reach']:.0f}",
            longer,
            longer + 0.4,
            "+4 years",
            PINK,
        ),
        ("Paid out", "on average", PAID, hers, eur(round(PAID, -3)), eur(round(hers, -3)), more, pay, "+18%", PINK),
    )
    for j, (l1, l2, v1, v2, s1, s2, s, sd, d, col) in enumerate(rows):
        y = 462 + j * 168
        f = a * ap(t, s)
        txt(c, l1, 96, y + 62, "s", 33, WHITE, f)
        txt(c, l2, 96, y + 100, "r", 27, SOFT, f)
        for x, v, n, cl in ((bx[0], v1, s1, TEAL), (bx[1], v2, s2, PINK)):
            w = 300 * v / v1
            e = out(P(t, s + 0.15 * (x > 400), s + 0.6 + 0.15 * (x > 400)))
            rect(c, x, y + 22, w * e, 96, cl, f, 10)
            txt(c, n, x + 22, y + 88, "b", 48, INK, f * P(e, 0.7, 0.95))
            if j == 1:
                txt(c, f"{v:.0f} more years", x + w - 18, y + 84, "s", 25, INK, f * P(e, 0.8, 1), 1)
        label(c, 1092, y + 84, d, col, a * ap(t, sd), 32, 0)
    # who buys
    line(c, 1338, 236, 1338, 940, LINE, a * ap(t, who), 2)
    f = a * ap(t, who)
    txt(c, "Who buys?", 1386, 262, "b", 44, WHITE, f)
    crowd(
        c,
        1410,
        352,
        100,
        10,
        46,
        45,
        51,
        lambda i: (TEAL if i < 45 else PINK, 0),
        f,
    )
    g = a * ap(t, men)
    txt(c, "45 men", 1386, 872, "b", 38, TEAL, g)
    txt(c, "55 women", 1386 + tw("45 men", "b", 38) + 30, 872, "b", 38, PINK, g)
    txt(c, "is what the price assumes.", 1386, 912, "r", 28, SOFT, g)
    txt(c, "The woman is an added run, not part of delib.", 96, 976, "r", 24, MUTED, a * ap(t, fem))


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
            ("Sofort_DE_S", "the model", "the model"),
            ("product-spec.md", "its specification", "its specification"),
            ("sources.md", "its sources", "and its sources"),
        )
    ):
        v = ap(t, at("end", w_, -0.1))
        x = 420 + i * 370
        card(c, x, 664 + 16 * (1 - v), 340, 120, TEAL, a * v, 14, INK)
        txt(c, n, x + 170, 714 + 16 * (1 - v), "M", 28, WHITE, a * v, 0.5)
        txt(c, l, x + 170, 754 + 16 * (1 - v), "r", 25, MUTED, a * v, 0.5)
    v = ap(t, at("end", "in delib"))
    txt(c, "delib/products/sofortrente", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "death"), ("The model", "model", "repeat"), ("The results", "cash", "woman")],
)
