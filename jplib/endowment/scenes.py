"""Endowment explainer: the product and its education form, and the Endowment_JP_S model of jplib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold=dict(split=0.6, land=0.5, cash=0.8, steps=0.6))
EN, at = film.EN, film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal the policy value and what is paid to those who surrender,
# blue the death benefit, lime what is paid to the living (at school age, and at the end), purple the amount at risk and
# the child's death, pink the parent and the waiver, grey the insurer's costs.
D = film.data
A_ = D["1"]  # the endowment: male 30, ¥5,000,000, 30 years
C_ = D["2"]  # the education endowment: child 0, parent 30
S, N = A_["S"], 12 * A_["n"]
yen = lambda v, d=0: f"{'−' if round(v, d) < 0 else ''}¥{abs(v):,.{d}f}"
YEARLY = lambda p, ks: [sum(p[k][t] for k in ks for t in range(12 * y, 12 * y + 12)) for y in range(p["n"])]
COSTS = ("exp", "cexp", "comm")
PAID = {k: C_["S"] * v for k, v in enumerate(C_["pct"]) if v} | {C_["n"]: C_["S"]}  # to the child, by age


# ---------- shapes ----------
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


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def dashbox(c, x, y, w, h, col, a, r=6, sw=2.5, dash=(8, 7)):
    if a > 0.004:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, list(dash)))


def key(c, x, y, l, col, a, z=26):
    """a legend entry; returns where the next one can start"""
    rect(c, x, y - 20, 22, 22, col, a, 5)
    txt(c, l, x + 33, y, "s", z, WHITE, a)
    return x + 33 + tw(l, "s", z) + 44


def grid(c, x0, x1, Y, ticks, a, z=23):
    for v, l in ticks:
        line(c, x0, Y(v), x1, Y(v), LINE if v else MUTED, a, 1.5 if v else 2)
        txt(c, l, x0 - 14, Y(v) + 8, "r", z, MUTED, a, 1)


def up(c, x, y, w, h, col, a, r=4):
    """a bar that stands on y"""
    rect(c, x, y - h, w, h, col, a, min(r, h / 2))


def emblem(c, x, y, w, h, bw, p, hit, end, a, n=10, lw=6):
    """An endowment in one picture, for the title and the thumbnail: premiums under the line, the policy value growing
    inside the death benefit as the term goes by (p from 0 to 1), a death paid on the way (hit = (where, how much of
    it)), and the same sum at the end (end = how much of it)."""
    b = y + h
    rect(c, x, y, w * p, h, BLUE, a * 0.2)
    k = p * 30
    L = [(x + w * j / 30, b - h * A_["W"][j] / S) for j in range(int(k) + 1)]
    if k > int(k):
        j = int(k)
        L.append((x + w * p, b - h * lerp(A_["W"][j], A_["W"][j + 1], k - j) / S))
    area(c, L, [(u, b) for u, _ in L], TEAL, a * 0.85)
    line(c, x, y, x + max(1, w * p), y, BLUE, a * P(p, 0, 0.02), lw)
    u, g = hit
    rect(c, x + w * u - bw, y + h * (1 - g), bw, h * g, BLUE, a, 8)
    rect(c, x + w + lw * 2, y + h * (1 - end), bw, h * end, LIME, a, 8)
    line(c, x - lw, b, x + w + lw * 2 + bw, b, SOFT, a, lw * 0.7)
    q = w / n
    for j in range(n):
        rect(c, x + q * j + q * 0.1, b + lw * 2, q * 0.8, h * 0.085, AMBER, a * out(P(p * n, j, j + 0.5)), 5)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    v = ap(t, 0.3, 0.8)
    txt(c, "Japan", 104, 410 + 20 * (1 - v), "s", 40, AMBER, a * v)
    v = ap(t, 0.5, 0.8)
    txt(c, "Endowment", 94, 556 + 30 * (1 - v), "b", 150, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 656 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "jplib · Endowment_JP_S", 104, 736 + 20 * (1 - v), "m", 32, MUTED, a * v)
    die, live = T("if you die"), T("or if you live")
    p = month_at(t, [(0.7, 0), (die + 0.1, 0.5), (live - 0.1, 0.5), (T("to the end", 0.2), 1)])
    g, e = io(P(t, die, die + 0.6)), io(P(t, T("to the end", 0.2), T("to the end", 0.9)))
    x, y, w, h, bw = 1130, 330, 560, 400, 64
    emblem(c, x, y, w, h, bw, p, (0.5, g), e, a * ap(t, 0.5, 0.8))
    txt(c, "¥", x + w / 2 - bw / 2, y - 24 + 16 * (1 - g), "b", 54, BLUE, a * P(g, 0.6, 1), 0.5)
    txt(c, "¥", x + w + 12 + bw / 2, y - 24 + 16 * (1 - e), "b", 54, LIME, a * P(e, 0.6, 1), 0.5)


# the endowment's chart, in two scenes: ages 30 to 60 across, and nothing to five million yen up
AX = lambda g: 200 + (g - 30) / 30 * 1000
VY = lambda v: 780 - v / S * 450


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Paid either way")
    txt(c, "in Japanese, yōrō hoken", 1824, 170, "r", 28, SOFT, a * ap(t, t0 + 0.5), 1)
    q = a * ap(t, t0 + 0.2)
    pol, age, term, pr, die, no, same, ends = (
        T("for five million"),
        T("bought at"),
        T("for thirty"),
        T("The premium"),
        T("If the insured"),
        T("If not"),
        T("the same amount"),
        T("and ends"),
    )
    e = io(P(t, pol, pol + 1.3))
    line(c, 200, VY(0), 1306, VY(0), MUTED, q, 2)
    for g in (30, 40, 50, 60):
        txt(c, str(g), AX(g), VY(0) + 68, "r", 26, MUTED, q, 0.5)
    txt(c, "age", AX(30) - 34, VY(0) + 68, "r", 24, MUTED, q, 1)
    rect(c, 200, VY(S), 1000 * e, 450, BLUE, a * 0.2)
    if e > 0.003:
        line(c, 200, VY(S), 200 + 1000 * e, VY(S), BLUE, a, 7)
    f = a * ap(t, pol + 0.6)
    txt(c, "Death benefit", 236, VY(S) + 72, "b", 42, BLUE, f)
    txt(c, "¥5,000,000, on any day of the term", 236, VY(S) + 116, "r", 28, SOFT, f)
    for j in range(30):
        z = out(P(t, pr + j * 0.035, pr + j * 0.035 + 0.4))
        rect(c, AX(30 + j) + 2, VY(0) + 7, 1000 / 30 - 4, A_["P"] / S * 450 * z, AMBER, a, 2)
    f = a * ap(t, pr)
    txt(c, "Premium", 200, VY(0) + 126, "s", 32, AMBER, f)
    txt(c, "¥181,140 a year, the same every year", 200 + tw("Premium", "s", 32) + 18, VY(0) + 126, "r", 28, SOFT, f)
    # a death on the way, and the same sum at the end
    g = io(P(t, die, T("dies before", 0.3)))
    dim = 1 - 0.45 * P(t, no, no + 0.4)
    x = AX(47)
    rect(c, x, VY(S) + 450 * (1 - g), 1000 / 30, 450 * g, BLUE, a * dim, 4)
    f = a * ap(t, T("dies before"))
    txt(c, "Dies at 47", x + 17, 252, "b", 34, BLUE, f, 0.5)
    txt(c, "the family receives ¥5,000,000", x + 17, 294, "r", 26, SOFT, a * ap(t, T("the family")), 0.5)
    g = io(P(t, T("the policy pays"), T("at sixty", 0.2)))
    rect(c, 1212, VY(S) + 450 * (1 - g), 94, 450 * g, LIME, a, 6)
    f = a * ap(t, no + 0.1)
    txt(c, "Alive at 60", 1259, 252, "b", 34, LIME, f, 0.5)
    txt(c, "¥5,000,000", 1259, 294, "r", 26, SOFT, a * ap(t, same), 0.5)
    f = a * ap(t, same)
    circ(c, AX(56), VY(S) + 225, 46, INK, f)
    circ(c, AX(56), VY(S) + 225, 46, WHITE, f, 4)
    for d in (-10, 10):
        line(c, AX(56) - 20, VY(S) + 225 + d, AX(56) + 20, VY(S) + 225 + d, WHITE, f, 6)
    f = a * ap(t, ends)
    line(c, 1318, VY(S) - 20, 1318, VY(0) + 24, SOFT, f, 3, [4, 9])
    # the example policy
    rows = (
        ("Insured", "male, 30", age, WHITE),
        ("Term", "30 years", term, WHITE),
        ("Premium", "¥181,140 a year", pr, AMBER),
        ("If death comes first", "¥5,000,000", T("the family"), BLUE),
        ("If not, at 60", "¥5,000,000", same, LIME),
    )
    card(c, 1380, 232, 444, 548, LINE, q, 20)
    txt(c, "Example policy", 1414, 292, "b", 34, WHITE, q)
    for i, (n, v, tt, col) in enumerate(rows):
        y = 356 + i * 88
        f = a * ap(t, tt)
        txt(c, n, 1414, y, "r", 26, SOFT, f)
        txt(c, v, 1414, y + 38, "s", 33, col, f)


def s_value(c, t, a, t0):
    T = lambda w, d=0: at("value", w, d)
    head(c, t, a, t0, "How it works", "Saving for a certain payout")
    q = a * ap(t, t0 + 0.15)
    sv, cl, full, lv = T("the insurer saves"), T("climb year"), T("and at sixty"), T("An owner")
    i = month_at(t, [(sv, 0), (cl, 60), (full, 318), (T("the full five", 0.3), N)])
    k = int(i)
    v = A_["Vm"][k]
    X = lambda m: 200 + m / N * 1000
    line(c, 200, VY(0), 1306, VY(0), MUTED, q, 2)
    for g in (30, 40, 50, 60):
        txt(c, str(g), AX(g), VY(0) + 68, "r", 26, MUTED, q, 0.5)
    txt(c, "age", AX(30) - 34, VY(0) + 68, "r", 24, MUTED, q, 1)
    L = [(X(m), VY(A_["Vm"][m])) for m in list(range(0, k, 6)) + [k]]
    c.save()  # the amount at risk: between the policy value and the death benefit
    path = skia.Path()
    path.moveTo(200, VY(S))
    for p in L:
        path.lineTo(*p)
    path.lineTo(X(k), VY(S))
    path.close()
    c.clipPath(path, True)
    hatch(c, 200, VY(S), 1000, 450, PURPLE, q * P(i, 0, 6))
    c.restore()
    area(c, L, [(x, VY(0)) for x, _ in L], TEAL, q * 0.8)
    line(c, 200, VY(S), 1200, VY(S), BLUE, q, 7)
    txt(c, "Death benefit ¥5,000,000", 200, VY(S) - 24, "s", 30, BLUE, q)
    for j in range(30):
        rect(c, AX(30 + j) + 2, VY(0) + 7, 1000 / 30 - 4, A_["P"] / S * 450, AMBER, q * (1 if 12 * j <= i else 0.3), 2)
    txt(c, "Premiums", 200, VY(0) + 126, "s", 32, AMBER, q)
    # the payment is certain, its date is not
    dt = T("Only the date")
    f = a * ap(t, T("the payout")) * (1 - P(t, T("To be ready", 0.2), T("To be ready", 0.6)))
    u = sum(io(P(t, dt + j * 0.55, dt + j * 0.55 + 0.35)) for j in range(3))
    when = (
        (AX(47), 1000 / 30, 47, BLUE),
        (AX(53), 1000 / 30, 53, BLUE),
        (AX(44), 1000 / 30, 44, BLUE),
        (1212, 94, 60, LIME),
    )
    (x0, w0, _, c0), (x1, w1, _, c1) = when[min(2, int(u))], when[min(2, int(u)) + 1]
    z = u - min(2, int(u))
    x, w, col = lerp(x0, x1, z), lerp(w0, w1, z), mix(c0, c1, z)
    rect(c, x, VY(S), w, 450, col, f, 5)
    txt(c, f"at {when[round(u)][2]}?", x + w / 2, VY(S) - 24, "b", 32, col, f, 0.5)
    f = a * P(i, 1, 20)
    line(c, X(i), VY(S), X(i), VY(0), WHITE, f, 3)
    circ(c, X(i), VY(v), 10, WHITE, f)
    txt(c, "Policy value", X(142), VY(0) - 46, "b", 40, INK, a * P(i, 225, 255))
    txt(c, "Amount at risk", X(36), VY(S) + 92, "b", 36, PURPLE, a * P(i, 130, 170))
    # what is kept aside until the end is what is paid out
    g = io(P(t, T("they reach"), T("the full five", 0.5)))
    rect(c, 1212, VY(S) + 450 * (1 - g), 94, 450 * g, LIME, a, 6)
    f = a * ap(t, T("they reach", 0.2))
    txt(c, "Paid at 60", 1259, VY(S) - 24, "s", 30, LIME, f, 0.5)
    for j in range(5):
        z = P(t, T("the full five", 0.1 + j * 0.08), T("the full five", 1.0 + j * 0.08))
        sparkle(c, 1216 + j * 22, VY(S), 28 * math.sin(math.pi * z), WHITE, a)
    ag = str(30 + k // 12)
    txt(c, "Age", 1824 - tw(ag, "b", 72) - 20, 142, "r", 34, MUTED, q, 1)
    txt(c, ag, 1824, 146, "b", 72, WHITE, q, 1)
    f = a * ap(t, t0 + 0.4)
    card(c, 1380, 232, 444, 306, LINE, f, 20)
    txt(c, "Policy value", 1414, 292, "s", 30, TEAL, f)
    txt(c, yen(v), 1790, 348, "b", 52, TEAL, f, 1)
    line(c, 1414, 384, 1790, 384, LINE, f, 2)
    txt(c, "What a death would", 1414, 434, "s", 30, PURPLE, f)
    txt(c, "still cost the insurer", 1414, 468, "s", 30, PURPLE, f)
    txt(c, yen(S - v), 1790, 516, "b", 46, PURPLE, f, 1)
    f = a * ap(t, lv)
    card(c, 1380, 562, 444, 376, TEAL, f, 20)
    txt(c, "Leave early", 1414, 624, "b", 40, WHITE, f)
    txt(c, "and take the policy value,", 1414, 666, "r", 26, SOFT, f)
    txt(c, "less a shrinking charge", 1414, 700, "r", 26, SOFT, a * ap(t, T("less a")))
    for j, y in enumerate((1, 10, 20)):
        g = a * ap(t, T("gets the", j * 0.2))
        txt(c, f"after {y} year" + "s" * (y > 1), 1414, 768 + j * 62, "r", 26, SOFT, g)
        txt(c, yen(A_["cv"][y]), 1790, 768 + j * 62, "b", 32, TEAL, g, 1)


def s_split(c, t, a, t0):
    T = lambda w, d=0: at("split", w, d)
    head(c, t, a, t0, "How it works", "Where a premium goes")
    q = a * ap(t, t0 + 0.2)
    ts = (T("Most of it"), T("A small part"), T("And about"))
    k = 1728 / A_["P"]
    x = 96
    txt(c, "One year’s premium", 96, 268, "s", 32, AMBER, q)
    txt(c, yen(A_["P"]), 1824, 268, "b", 38, AMBER, q, 1)
    cut = io(P(t, ts[0], ts[0] + 0.5))
    for i, (v, col, l, al) in enumerate(
        zip(
            D["split"],
            (TEAL, BLUE, MUTED),
            ("builds up the payment at 60", "covers deaths before 60", "for the insurer’s costs"),
            (0, 1, 1),
        )
    ):
        w = v * k
        x0, x1 = x + (4 * cut if i else -1), x + w - (4 * cut if i < 2 else -1)
        rect(c, x0, 292, x1 - x0, 112, mix(AMBER, col, io(P(t, ts[i], ts[i] + 0.6))), q, 10 * cut)
        f = a * ap(t, ts[i] + 0.1)
        u = lerp(x0, x1, al)
        txt(c, yen(v), u, 462, "b", 44, col if i < 2 else SOFT, f, al)
        txt(c, l, u, 502, "r", 28, SOFT, f, al)
        x += w
    txt(c, "19%", 1824 - D["split"][2] * k / 2, 364, "b", 44, INK, a * ap(t, ts[2] + 0.3), 0.5)
    txt(c, "75%", 96 + D["split"][0] * k / 2, 364, "b", 44, INK, a * ap(t, ts[0] + 0.3), 0.5)
    txt(c, "6%", 96 + (D["split"][0] + D["split"][1] / 2) * k, 360, "b", 34, INK, a * ap(t, ts[1] + 0.3), 0.5)
    # thirty premiums against the one payment
    so, pb, rest = T("So a policy"), T("pays back"), T("The rest")
    K = 1230 / A_["cum"][30]
    f = a * ap(t, so - 0.2)
    line(c, 96, 560, 1824, 560, LINE, f, 2)
    txt(c, "Paid in, over 30 years", 96, 622, "s", 32, AMBER, f)
    txt(c, yen(A_["cum"][30]), 96 + 1230, 622, "b", 38, AMBER, a * ap(t, so + 1.0), 1)
    txt(c, "Paid back at 60", 96, 794, "s", 32, LIME, a * ap(t, pb - 0.2))
    w = A_["P"] * K
    for j in range(30):
        rect(c, 96 + j * w + 1, 644, w - 2, 92, AMBER, a * out(P(t, so + j * 0.035, so + j * 0.035 + 0.3)), 4)
    e = io(P(t, pb, pb + 1.0))
    rect(c, 96, 816, S * K * e, 92, LIME, a, 6)
    txt(c, yen(S), 96 + S * K, 794, "b", 38, LIME, a * P(e, 0.7, 1), 1)
    f = a * ap(t, T("ninety-two", -0.1))
    z = 1 + 0.12 * (1 - ap(t, T("ninety-two", -0.1), 0.4))
    c.save()
    c.translate(1610, 772)
    c.scale(z, z)
    txt(c, "92%", 0, 0, "b", 150, WHITE, f, 0.5)
    c.restore()
    txt(c, "of what was paid in", 1610, 826, "r", 30, SOFT, f, 0.5)
    f = a * ap(t, rest)
    x0, x1 = 96 + S * K, 96 + 1230
    hatch(c, x0 + 3, 816, x1 - x0 - 3, 92, AMBER, f)
    dashbox(c, x0 + 3, 816, x1 - x0 - 3, 92, AMBER, f, 6)
    txt(c, yen(A_["cum"][30] - S) + ", the price of 30 years of cover", x1, 950, "s", 30, AMBER, f, 1)
    txt(c, "at 1% interest, on the model’s mortality table", 1824, 170, "r", 28, SOFT, a * ap(t, ts[0]), 1)


# the education endowment's chart, in two scenes: the child's age across, payments up and premiums down, on one scale
CX = lambda k: 250 + 66 * k
CB, CK = 772, 400 / 1e6
STAGE = {3: "kindergarten", 6: "elementary school", 12: "junior high", 15: "high school", 18: "university"}


def plan(c, a, paid, got, label, stage, dead=0.0, since=99, glow=None):
    """The child's chart. paid(j) and got(k) say how far the premium of age j and the payment at age k have come in,
    from 0 to 1; label(k) and stage(k) the same for a payment's amount and for the school that it pays for. The
    premiums from the age `since` turn into waived ones as dead goes from 0 to 1, and glow(k) runs from 0 to 1 while a
    payment flashes."""
    line(c, CX(0) - 34, CB, CX(22) + 34, CB, MUTED, a, 2)
    for k in range(23):
        if k % 3 == 0 and k < 20 or k in (20, 22):
            txt(c, str(k), CX(k), CB + 92, "r", 26, MUTED, a, 0.5)
    txt(c, "child’s age", CX(0) - 44, CB + 92, "r", 24, MUTED, a, 1)
    h = C_["P"] * CK
    for j in range(C_["m"]):
        w = dead if j >= since else 0
        rect(c, CX(j) - 22, CB + 4, 44, h * paid(j), AMBER, a * (1 - w), 4)
        dashbox(c, CX(j) - 21, CB + 5, 42, h - 2, PINK, a * w)
    for k, v in PAID.items():
        g = got(k)
        z = v * CK * g
        up(c, CX(k) - 22, CB - 2, 44, z, LIME, a)
        if glow:
            s = glow(k)
            rect(
                c,
                CX(k) - 22 - 9 * s,
                CB - 2 - z - 9 * s,
                44 + 18 * s,
                z + 18 * s,
                LIME,
                a * math.sin(math.pi * s) * 0.9,
                8,
                4,
            )
        txt(c, yen(v), CX(k), CB - v * CK - 20, "s", 27, LIME, a * label(k), 0.5)
        if k in STAGE:
            txt(c, STAGE[k], CX(k), CB - z - lerp(20, 56, g), "r", 24, SOFT, a * stage(k), 0.5)


def s_school(c, t, a, t0):
    T = lambda w, d=0: at("school", w, d)
    head(c, t, a, t0, "How it works", "An endowment for a child")
    txt(c, "in Japanese, gakushi hoken", 1824, 170, "r", 28, SOFT, a * ap(t, t0 + 0.5), 1)
    q = a * ap(t, t0 + 0.2)
    pr, sm, big, last, al = (
        T("pays the premiums"),
        T("small ones"),
        T("then seven"),
        T("and a million"),
        T("In all"),
    )
    when = {3: sm, 6: sm + 0.25, 12: sm + 0.5, 15: sm + 0.75, 18: big + 0.2, 20: last - 0.5, 22: last + 0.1}
    plan(
        c,
        q,
        lambda j: out(P(t, pr + j * 0.08, pr + j * 0.08 + 0.4)),
        lambda k: io(P(t, when[k], when[k] + 0.7)),
        lambda k: ap(t, when[k] + 0.55),
        lambda k: ap(t, T("follow the child", list(STAGE).index(k) * 0.32)),
    )
    f = a * ap(t, T("A parent"))
    person(c, 128, CB + 22, 46, PINK, f)
    txt(c, "The parent pays ¥108,564 a year, 17 times", CX(0) - 22, CB + 146, "s", 30, AMBER, a * ap(t, pr))
    f = a * ap(t, T("for children"))
    person(c, 128, CB - 50, 36, LIME, f)
    for i, (l, v, col, tt) in enumerate(
        (("Paid in", C_["cum"][22], AMBER, al), ("Paid back", sum(PAID.values()), LIME, T("it pays back")))
    ):
        f = a * ap(t, tt)
        x = 228 + i * 360
        card(c, x, 246, 330, 156, col, f, 18)
        txt(c, l, x + 30, 302, "r", 29, SOFT, f)
        txt(c, yen(v), x + 30, 362, "b", 46, col, f)
    f = a * ap(t, T("more than"))
    txt(c, "113.8%", 958, 344, "b", 88, WHITE, f)
    txt(c, "of what was paid in", 962, 390, "r", 28, SOFT, f)


def s_waiver(c, t, a, t0):
    T = lambda w, d=0: at("waiver", w, d)
    head(c, t, a, t0, "How it works", "If the parent dies")
    q = a * ap(t, t0 + 0.1)
    die, stop, every, call = T("If the parent"), T("the premiums stop"), T("But every"), T("This is called")
    SINCE = 9  # the parent dies in the ninth year, aged 38
    later = [k for k in PAID if k >= SINCE]
    e = io(P(t, stop, stop + 0.9))
    plan(
        c,
        q,
        lambda j: 1,
        lambda k: 1,
        lambda k: 1,
        lambda k: 1,
        e,
        SINCE,
        lambda k: P(t, every + 0.2 + 0.32 * later.index(k), every + 1.1 + 0.32 * later.index(k)) if k in later else 0,
    )
    d = P(t, die, die + 0.6)
    x = lerp(CX(0) - 60, CX(SINCE) - 33, io(P(t, t0 + 0.4, die + 0.5)))
    person(c, 128, CB - 50, 36, LIME, q)
    f = a * ap(t, T("about the parent", -0.2))
    person(c, x, CB + 132, 46, mix(PINK, DIM, d), f, 0)
    txt(c, "the parent", x + 42, CB + 148, "s", 28, PINK, f * (1 - d))
    f = a * ap(t, die + 0.3)
    line(c, CX(SINCE) - 33, CB - 120, CX(SINCE) - 33, CB + 104, PINK, f, 4, [6, 10])
    txt(c, "dies at 38", x + 42, CB + 148, "s", 28, PINK, f)
    f = a * ap(t, stop)
    txt(c, "and the last 8 premiums are waived", x + 42 + tw("dies at 38 ", "s", 28), CB + 148, "s", 28, PINK, f)
    f = a * ap(t, stop + 0.2)
    left = (C_["m"] - SINCE) * C_["P"]
    card(c, 228, 246, 400, 170, PINK, f, 18)
    txt(c, "Premiums still due", 258, 302, "r", 29, SOFT, f)
    z = P(t, stop + 0.5, stop + 1.0)
    txt(c, yen(left), 258, 366, "b", 48, mix(AMBER, DIM, z), f)
    line(c, 252, 350, 252 + (tw(yen(left), "b", 48) + 12) * z, 350, PINK, f, 6) if z > 0.01 else None
    txt(c, "¥0", 268 + tw(yen(left), "b", 48) + 16, 366, "b", 48, PINK, a * ap(t, stop + 1.0))
    f = a * ap(t, every)
    card(c, 658, 246, 400, 170, LIME, f, 18)
    txt(c, "Payments still to come", 688, 302, "r", 29, SOFT, f)
    txt(c, yen(sum(PAID[k] for k in later)), 688, 366, "b", 48, LIME, f)
    check(c, 1016, 350, 17, LIME, a, ap(t, T("in full")), 6)
    f = a * ap(t, call)
    w = tw("Waiver of premium", "b", 44)
    txt(c, "Waiver of premium", 228, 500, "b", 44, PINK, f)
    txt(c, "on the parent’s death, or a severe disability", 228 + w + 24, 500, "r", 28, SOFT, f)


CSVS = (
    ("model_point_table", "who is insured, and for how much"),
    ("mort_table", "the chance of dying, by age"),
    ("lapse_table", "surrenders, by policy year"),
    ("benefit_schedule_table", "what the child is paid, and when"),
)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Endowment_JP_S")
    sp, da, pj, mo, bo, ro = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("Projection takes", -0.1),
        T("and projects"),
        T("It runs both"),
        T("and the payments"),
    )
    pill(c, 690, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    pp = []
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.1, da + 0.55 + i * 0.1))
        y = 262 + i * 128
        hot = P(t, ro, ro + 0.3) if i == 3 else 0
        card(c, 96, y, 440, 98, mix(LINE, LIME, hot), f, 12, INK, 2 + hot)
        txt(c, n + ".csv", 120, y + 42, "m", 24, WHITE, f)
        txt(c, l, 120, y + 76, "r", 23, MUTED, f)
        pp.append(
            (
                [(538, y + 49), (600, y + 49), (658, 454)],
                t + i * 0.13,
                AMBER,
                f * 0.9 * P(t, da + 0.25, da + 0.6),
                2,
                0.6,
                5,
            )
        )
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 660, 354, 270, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 795, 438, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 795, 492, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(930, 454), (1030, 454)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1030, 354, 300, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1180, 438, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1180, 492, "m", 27, TEAL, f * h, 0.5)
    pp = []
    for i, (n, l1, l2) in enumerate(
        (
            (1, "Endowment", "male 30, ¥5,000,000, 30 years"),
            (7, "Endowment, 15 premiums", "male 35, ¥5,000,000, 25 years"),
            (2, "Education endowment", "child 0, parent 30, ¥1,000,000"),
            (3, "One payment, at 18", "child 0, parent 30, ¥1,000,000"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.25)
        y = 232 + i * 178
        col = TEAL if i < 2 else LIME
        b = P(t, bo + 0.5 * (i // 2), bo + 0.4 + 0.5 * (i // 2)) * (1 - P(t, ro, ro + 0.4))
        pp.append(([(1332, 454), (1384, 454), (1384, y + 80), (1432, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6))
        card(c, 1434, y, 390, 162, col, f, 16, mix(PANEL, col, 0.2 * b), 2 + b)
        txt(c, f"Projection[{n}]", 1460, y + 42, "M", 27, WHITE, f)
        txt(c, l1, 1460, y + 78, "s", 25, col, f)
        txt(c, l2, 1460, y + 108, "r", 23, SOFT, f)
        k = P(t, mo, mo + 2.0) * 25
        for j in range(25):
            rect(c, 1460 + j * 13.6, y + 125, 9.5, 20, mix(LINE, col, clamp(k - j)), f, 3)
    for part in ("line", "dots"):
        [pipe(c, *v, part) for v in pp]
    # the payments to the child, as the file holds them
    f = a * ap(t, ro)
    x, y = 660, 640
    card(c, x, y, 670, 222, LIME, f, 16, INK)
    poly(c, [(538, 695), (600, 695), (600, y + 111), (656, y + 111)], LIME, f, 3)
    txt(c, "end of year", x + 30, y + 52, "r", 25, MUTED, f)
    line(c, x + 30, y + 74, x + 640, y + 74, LINE, f, 2)
    for i, n in enumerate(("staged_0_1", "single_18")):
        txt(c, n, x + 30, y + 122 + i * 62, "M", 27, WHITE, f)
    for j, k in enumerate(k for k in PAID if k < 22):
        g = a * ap(t, ro + 0.15 + j * 0.12)
        u = x + 262 + j * 72
        txt(c, str(k), u, y + 52, "s", 26, MUTED, g, 0.5)
        txt(c, f"{100 * C_['pct'][k]:.0f}%", u, y + 122, "s", 28, LIME, g, 0.5)
        txt(c, "100%" if k == 18 else "–", u, y + 184, "s", 28, LIME if k == 18 else DIM, g, 0.5)


def s_year(c, t, a, t0):
    T = lambda w, d=0: at("year", w, d)
    head(c, t, a, t0, "The model", "Yearly contract, monthly steps")
    txt(c, "Projection[2], policy year 3", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the")), 1)
    X = lambda m: 470 + m * 113.0
    q = a * ap(t, t0 + 0.3)
    yr, mn, pm, ev, turn, pay = (
        T("The contract runs"),
        T("but the model runs"),
        T("The premium arrives"),
        T("Every month"),
        T("Then the child"),
        T("Fifty thousand"),
    )
    s = lerp(0, 0.9, io(P(t, pm - 0.1, ev - 0.2))) + 11.1 * P(t, ev, turn - 0.2) ** 1.05
    live = P(t, pm - 0.3, pm)
    on = lambda m: out(clamp((s - m) * 2.2)) * live
    b = 1 - P(t, pm - 0.6, pm - 0.2)
    f = a * ap(t, yr) * b
    e = io(P(t, yr, yr + 0.9))
    x1 = lerp(X(0), X(11) + 101, e)
    line(c, X(0), 216, x1, 216, AMBER, f, 5)
    line(c, X(0), 206, X(0), 226, AMBER, f, 5)
    line(c, x1, 206, x1, 226, AMBER, f, 5)
    txt(c, "one year of the contract", X(11) + 101, 194, "s", 27, AMBER, f, 1)
    V0, V1, V2 = C_["W"][2], C_["Wb"][3], C_["W"][3]
    B, K = 744, 300 / V1
    rows = (
        (232, 126, "Premium", "once a year", AMBER, pm),
        (370, 392, "Policy value", f"+{yen((V1 - V0) / 12)} every month", TEAL, ev),
        (774, 142, "Paid to the child", "as the child turns 3", LIME, turn),
    )
    for y, h, n, l, col, tt in rows:
        g = q * lerp(0.5, 1, P(t, tt - 0.2, tt + 0.2))
        rect(c, 96, y, 1728, h, PANEL, g * 0.75, 16)
        txt(c, n, 128, y + h / 2 - 4, "b", 35, col, g)
        txt(c, l, 128, y + h / 2 + 32, "r", 25, SOFT, g)
    hi = min(11, int(s))
    rect(c, X(hi) - 4, 228, 109, 692, WHITE, a * live * 0.07, 12)
    # from one yearly amount to the next
    g = a * ap(t, T("to its next", -0.2)) * (1 - 0.6 * P(t, pay, pay + 0.4))
    line(c, X(0), B - V1 * K, X(11) + 101, B - V1 * K, WHITE, g, 2.5, [9, 9])
    txt(c, "the next yearly amount, " + yen(V1), X(0), B - V1 * K - 16, "s", 25, WHITE, g)
    u = io(P(t, pay, pay + 0.9))  # the payment leaves the policy value
    z5 = C_["S"] * C_["pct"][3]
    for m in range(12):
        x, w = X(m), 101
        z = P(t, mn + m * 0.1, mn + 0.25 + m * 0.1) * b
        now = m == hi and live
        rect(c, x - 4, 228, 109, 692, TEAL, a * z * 0.1, 12)
        txt(
            c,
            str(m + 1),
            x + w / 2,
            956,
            "s" if now or z > 0.5 else "r",
            26,
            WHITE if now else mix(MUTED, WHITE, z),
            q,
            0.5,
        )
        if m == 0:
            rect(c, x - 3, 252, w + 6, 86, AMBER, a * on(0), 10)
            txt(c, "¥108,564", x + w / 2, 302, "b", 20.5, INK, a * on(0), 0.5)
        else:
            circ(c, x + w / 2, 295, 4, DIM, q)
        v = C_["Vm"][25 + m]
        h = v * K * on(m)
        keep = V2 * K if m == 11 and t >= pay else h
        up(c, x - 2, B, w + 4, keep, TEAL, a * (0.55 + 0.45 * (m == hi)), 6)
        lab = v if m < 11 else lerp(V1, V2, io(P(t, pay, pay + 0.5)))
        ly = B - lab * K + 30  # inside the bar, so that the line of the next yearly amount stays clear
        txt(
            c,
            yen(lab),
            x + 50.5,
            ly,
            "s",
            19.5,
            INK if m == hi else WHITE,
            a * out(clamp((s - m) * 2.2 - 1)) * live,
            0.5,
        )
        if m == 11 and t >= pay:
            hz = lerp(z5 * K, 86, u)
            rect(c, lerp(x - 2, x - 3, u), lerp(B - V1 * K, 802, u), lerp(w + 4, w + 6, u), hz, LIME, a, lerp(6, 10, u))
            txt(c, "¥50,000", x + w / 2, 853, "b", 23, INK, a * P(u, 0.8, 1), 0.5)
        elif m < 11:
            circ(c, x + w / 2, 845, 4, DIM, q)
    f = a * ap(t, turn)
    person(c, 430, 838, 38, LIME, f)
    txt(c, "month", 440, 956, "r", 26, MUTED, q, 1)


def s_states(c, t, a, t0):
    T = lambda w, d=0: at("states", w, d)
    head(c, t, a, t0, "The model", "Two lives, two states")
    txt(c, "Projection[2]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    ch, pa, no, ev, by = T("If the child"), T("If the parent"), T("where no"), T("but every benefit"), T("By the time")
    Z = 12 * C_["m"]  # the month after the last one with a premium due
    i = month_at(t, [(t0 + 0.6, 0), (by, 96), (T("nearly two", 0.2), Z)])
    k = int(i)
    pay, wv = C_["pay"][k], C_["wv"][k]
    # the two states, and how a policy moves
    f = a * ap(t, ch)
    for x0, x1 in ((386, 738), (1534, 1182)):
        g = f if x0 < 900 else a * ap(t, pa + 0.6)
        pipe(c, [(x0, 560), (x0, 710), (x1, 710)], t, PURPLE, g, 4, 0.4, 7)
        arrow(c, lerp(x1, x0, 0.05), 710, x1, 710, PURPLE, g, 4)
    card(c, 740, 640, 440, 140, mix(LINE, PURPLE, ap(t, ch)), f, 18, INK)
    person(c, 960, 596, 46, LIME, f)
    txt(c, "The policy ends", 960, 698, "b", 36, WHITE, f, 0.5)
    txt(c, "the child dies, or it is surrendered", 960, 740, "r", 25, SOFT, f, 0.5)
    f = a * ap(t, pa)
    pipe(c, [(678, 405), (1242, 405)], t, PINK, f, 5, 0.4, 8)
    arrow(c, 1200, 405, 1240, 405, PINK, f, 4)
    person(c, 960, 318, 54, PINK, f)
    txt(c, "the parent dies", 960, 388, "s", 30, PINK, f, 0.5)
    for x, n, v, col, tt, ins in (
        (96, "Paying", pay, AMBER, t0 + 0.2, True),
        (1244, "Waived", wv, PINK, T("it moves"), False),
    ):
        f = a * ap(t, tt)
        card(c, x, 250, 580, 310, col, f, 22, sw=3)
        txt(c, n, x + 36, 318, "b", 46, WHITE, f)
        txt(c, f"{10000 * v:,.0f}", x + 544, 330, "b", 64, col, f, 1)
        txt(c, "of 10,000 policies sold", x + 544, 366, "r", 24, MUTED, f, 1)
        line(c, x + 36, 396, x + 544, 396, LINE, f, 2)
        for j, (s, good, cl, tw_) in enumerate(
            (
                ("Premium in", ins, AMBER, no if not ins else t0 + 0.7),
                ("Benefits out", True, LIME, ev if not ins else t0 + 0.9),
            )
        ):
            g = a * ap(t, tw_)
            y = 456 + j * 60
            circ(c, x + 56, y - 10, 21, mix(PANEL, cl if good else RED, 0.3), g)
            (check if good else cross)(c, x + 56, y - 10, 9, cl if good else RED, g, ap(t, tw_ + 0.1))
            txt(c, s, x + 94, y, "s", 32, WHITE if good else MUTED, g)
    # the share of the policies in force that are waived
    f = a * ap(t, t0 + 0.6)
    X0, W_ = 96, 1728
    share = wv / (pay + wv)
    txt(c, "Policies in force", X0, 862, "s", 30, WHITE, f)
    txt(c, f"child’s age {k // 12}", X0 + tw("Policies in force", "s", 30) + 24, 862, "r", 28, SOFT, f)
    rect(c, X0, 884, W_ * (1 - share) - 2, 54, AMBER, f * 0.85, 8)
    rect(c, X0 + W_ * (1 - share) + 1, 884, max(2, W_ * share - 1), 54, PINK, f, 3)
    txt(c, "paying", X0 + 24, 922, "s", 30, INK, f)
    txt(c, f"{100 * share:.1f}% waived", X0 + W_, 862, "b", 40, PINK, a * ap(t, T("it moves", 0.4)), 1)


def s_land(c, t, a, t0):
    T = lambda w, d=0: at("land", w, d)
    head(c, t, a, t0, "The model", "The last year, to the yen")
    txt(c, "Projection[1], policy year 30", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    w29, np_ = A_["W"][29], A_["net_prem"]
    it = (w29 + np_) * D["rate"]
    st = (
        ("pol_val_pp(29)", "the policy value, one year before the end", w29, TEAL, T("The policy value")),
        ("prem_net_level_pp()", "the premium, less the insurer’s costs", np_, AMBER, T("Add the")),
        ("i_cv", "1% interest on both, for the year", it, SOFT, T("Then add")),
        ("pol_val_pp(30)", "the policy value at the end of the term", w29 + np_ + it, BLUE, T("That makes")),
    )
    on = [s[4] - 0.1 for s in st]
    ck = T("A built-in") - 0.1
    for i, (n, l, v, col, _) in enumerate(st):
        h = P(t, on[i], on[i] + 0.3)
        nxt = on[i + 1] if i < 3 else ck
        act = h * (1 - P(t, nxt, nxt + 0.4))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, h)
        y = 232 + i * 124
        card(c, 96, y, 1020, 108, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        txt(c, "+" if i in (1, 2) else "=" if i == 3 else "", 140, y + 68, "b", 42, col, f, 0.5)
        txt(c, n, 186, y + 48, "M", 29, WHITE, f)
        txt(c, l, 186, y + 84, "r", 25, SOFT, f)
        txt(c, f"{v:,.2f}", 1086, y + 70, "b", 46, col, f * h, 1)
    f = a * ap(t, ck)
    card(c, 96, 746, 1020, 190, GREEN, f, 14, INK)
    txt(c, "check_pol_val_terminal()", 140, 802, "M", 29, WHITE, f)
    txt(c, "True", 1086, 802, "M", 34, GREEN, f, 1)
    txt(c, "Does the policy value end at the sum promised? Asked of all nine policies:", 140, 846, "r", 25, SOFT, f)
    for j in range(9):
        z = ap(t, ck + 0.3 + j * 0.09, 0.35)
        circ(c, 166 + j * 62, 894, 22, mix(INK, GREEN, 0.3), a * z)
        check(c, 166 + j * 62, 894, 10, GREEN, a * z, z, 5)
    # the same sum, drawn from ¥4,750,000 up
    B, K, x, w = 916, 560 / 250000, 1240, 236
    Y = lambda v: B - (v - 4.75e6) * K
    line(c, x - 44, B, 1824, B, MUTED, a * ap(t, t0 + 0.4), 2)
    y = B
    for i in range(3):
        v0 = [4.75e6, w29, w29 + np_][i]
        h = (Y(v0) - Y(v0 + st[i][2])) if i else (B - Y(w29))
        h *= io(P(t, on[i], on[i] + 0.9))
        y -= h
        rect(c, x, y, w, h - (1 if i else 0), st[i][3], a)
        txt(
            c,
            (f"{w29:,.0f}", f"+{np_:,.0f}", f"+{it:,.0f}")[i],
            x + w / 2,
            y + h / 2 + 12,
            "s",
            31,
            INK,
            a * P(t, on[i] + 0.5, on[i] + 0.9),
            0.5,
        )
    g = a * P(t, on[0], on[0] + 0.3)  # the bar is cut short at the foot
    for k in range(10):
        line(c, x + k * w / 10, B - 14 + 8 * (k % 2), x + (k + 1) * w / 10, B - 14 + 8 * ((k + 1) % 2), DARK, g, 5)
    f = a * ap(t, on[0])
    line(c, x - 44, Y(S), 1824, Y(S), BLUE, f, 5)
    txt(c, "¥5,000,000", 1824, Y(S) - 20, "b", 36, BLUE, f, 1)
    for j in range(6):
        z = P(t, on[3] + 0.2 + j * 0.07, on[3] + 1.1 + j * 0.07)
        sparkle(c, x + 14 + j * 40, Y(S), 30 * math.sin(math.pi * z), WHITE, a)
    for i, (l, col, tt) in enumerate(
        (("Dies in the last year", BLUE, T("whether the")), ("Alive at 60", LIME, T("that year or")))
    ):
        f = a * ap(t, tt)
        y = 436 + i * 176
        card(c, 1530, y, 294, 136, col, f, 16)
        txt(c, l, 1554, y + 50, "r", 26, SOFT, f)
        txt(c, "¥5,000,000", 1554, y + 102, "b", 40, col, f)


# a thousand policies: whole ones leave as the model's surrenders and deaths add up
def _fates():
    fate, gone = {}, 0
    order = np.random.default_rng(11).permutation(1000)
    for kind, name in enumerate(("left", "dead")):
        cum = np.cumsum(A_[name]) * 1000
        for j in range(round(cum[-1])):
            fate[int(order[gone])] = (int(np.searchsorted(cum, min(j + 0.5, cum[-1]))), kind)
            gone += 1
    return fate


FATE = _fates()
GONE = [[sum(1 for m, d in FATE.values() if m < k and d == w) for k in range(N + 1)] for w in (0, 1)]


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand endowments")
    q = a * ap(t, t0 + 0.2)
    i = month_at(t, [(T("Over thirty"), 0), (T("make it to", 0.2), N)])
    k = int(i)
    fin = T("And all of them")
    flash = P(t, fin, fin + 0.5)
    for j in range(1000):
        x, y = 107 + j % 50 * 22, 251 + j // 50 * 22
        e = ap(t, t0 + 0.15 + (j % 50 + j // 50) * 0.012, 0.35)
        m, d = FATE.get(j, (N + 1, 2))
        u = clamp((i - m) / 8)
        if d == 2:
            z = P(t, fin + (j % 50) * 0.008, fin + 0.35 + (j % 50) * 0.008)
            circ(c, x, y, 7.5 + 3 * math.sin(math.pi * z), mix(SOFT, LIME, z), a * e)
        elif u <= 0:
            circ(c, x, y, 7.5, SOFT, a * e)
        elif d == 1:
            circ(c, x, y, 7.5 + 3.5 * math.sin(math.pi * u), BLUE, a)
        else:
            circ(c, x, y, 7.5, mix(TEAL, DIM, P(u, 0.3, 1)), a * lerp(1, 0.4, P(u, 0.3, 1)))
    g = str(30 + k // 12)
    txt(c, "Age", 1824 - tw(g, "b", 72) - 20, 142, "r", 34, MUTED, q, 1)
    txt(c, g, 1824, 146, "b", 72, WHITE, q, 1)
    lp, dd = GONE[0][k], GONE[1][k]
    for j, (n, l, v, col, tt) in enumerate(
        (
            ("Surrendered", "paid the surrender value", lp, TEAL, T("four hundred and sixty", -0.3)),
            ("Death claims", "¥5,000,000 each", dd, BLUE, T("and forty")),
            ("Still in force", "¥5,000,000 each, at sixty", 1000 - lp - dd, LIME, T("The other")),
        )
    ):
        f = a * ap(t, t0 + 0.4 + j * 0.1) * lerp(0.55, 1, ap(t, tt))
        y = 238 + j * 152
        hot = flash if j == 2 else 0
        card(c, 1254, y, 570, 134, col, f, 18, mix(PANEL, col, 0.22 * hot), 2 + hot)
        txt(c, n if j < 2 or not flash else "Paid in full", 1290, y + 58, "s", 36, WHITE, f)
        txt(c, l, 1290, y + 98, "r", 24, MUTED, f)
        txt(c, f"{v:,}", 1790, y + 90, "b", 66, col if j < 2 else mix(SOFT, LIME, flash), f, 1)
    X = lambda m: 170 + m / N * 1490
    Y = lambda v: 930 - v * 180
    line(c, 170, 930, X(N) + 31, 930, MUTED, q, 2)
    line(c, 170, Y(1), X(N), Y(1), LINE, q, 1.5)
    txt(c, "100%", 156, Y(1) + 8, "r", 22, MUTED, q, 1)
    txt(c, "0%", 156, 938, "r", 22, MUTED, q, 1)
    L = [(X(m), Y(A_["pif"][m] if m < N else A_["pif_end"])) for m in list(range(0, k, 4)) + [k]]
    if k:
        area(c, L, [(x, 930) for x, _ in L], SOFT, a * 0.18)
        poly(c, L, SOFT, a, 5)
    circ(c, *L[-1], 9, WHITE, q)
    for g in range(30, 61, 5):
        txt(c, str(g), X((g - 30) * 12), 966, "r", 23, MUTED, q, 0.5)
    txt(c, "Policies in force, by age", X(150), Y(0.84), "s", 28, SOFT, q)
    e = io(P(t, fin, fin + 0.7))
    rect(c, X(N) + 5, Y(A_["pif_end"]), 26, 930 - Y(A_["pif_end"]), LIME, a * P(e, 0, 0.3), 3)
    txt(c, "49.5%", X(N) + 40, Y(A_["pif_end"]) + 30, "b", 30, LIME, a * e)
    txt(c, "paid", X(N) + 40, Y(A_["pif_end"]) + 62, "r", 25, SOFT, a * e)


YR = dict(
    prem=YEARLY(A_, ("prem",)),
    death=YEARLY(A_, ("death",)),
    surr=YEARLY(A_, ("surr",)),
    cost=YEARLY(A_, COSTS),
    mat=YEARLY(A_, ("mat",)),
)


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    txt(c, "Projection[1]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    pr, oth, one, out_, so = T("For each"), T("over thirty"), T("Then, in one"), T("two and a half"), T("So what")
    r = io(P(t, one - 0.2, out_ + 0.3))
    X0, BW = 210, 1614 / 30
    K, Z = math.exp(lerp(math.log(210 / 181140), math.log(560 / 2.543e6), r)), lerp(520, 352, r)
    X = lambda i: X0 + i * BW
    f = a * ap(t, t0 + 0.2)
    line(c, X0, Z, X(30), Z, MUTED, f, 2)
    txt(c, "¥0", X0 - 14, Z + 8, "r", 22, MUTED, f, 1)
    for v, w, l in (
        (1e5, 1 - 3 * r, "¥100,000"),
        (-1e5, 1 - 3 * r, "−¥100,000"),
        (-2e5, 1 - 3 * r, "−¥200,000"),
        (-1e6, 3 * r - 2, "−¥1 million"),
        (-2e6, 3 * r - 2, "−¥2 million"),
    ):
        line(c, X0, Z - v * K, X(30), Z - v * K, LINE, f * clamp(w), 1.2)
        txt(c, l, X0 - 14, Z - v * K + 8, "r", 22, MUTED, f * clamp(w), 1)
    for i in range(30):
        x, w = X(i) + 4, BW - 8
        h = YR["prem"][i] * K * out(P(t, pr + i * 0.05, pr + 0.5 + i * 0.05))
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        y = Z
        for k, col in (("cost", MUTED), ("death", BLUE), ("surr", TEAL)):
            v = YR[k][i] * K * out(P(t, oth + i * 0.02, oth + 0.5 + i * 0.02))
            rect(c, x, y + 1, w, max(0, v - 1), col, a, 2)
            y += v
        if i == 29:
            v = YR["mat"][i] * K * io(P(t, one + 0.2, out_ + 0.5))
            rect(c, x, y + 1, w, max(0, v - 1), LIME, a, 4)
    x = key(c, X0, 250, "Premiums", AMBER, a * ap(t, pr))
    for l, col in (("Expenses and commission", MUTED), ("Death claims", BLUE), ("Surrenders", TEAL)):
        x = key(c, x, 250, l, col, a * ap(t, oth))
    key(c, x, 250, "Paid at 60", LIME, a * ap(t, one))
    f = a * ap(t, out_ + 0.1)
    txt(c, "¥2,474,505", X(29) - 26, 712, "b", 64, LIME, f, 1)
    txt(c, "in the last month", X(29) - 26, 756, "r", 30, SOFT, f, 1)
    f = a * ap(t, out_ + 0.3)
    txt(c, "¥3,931,163", X0 + 40, 486, "b", 56, AMBER, f)
    txt(c, "of premiums, over 30 years", X0 + 40, 530, "r", 30, SOFT, f)
    f = a * ap(t, so)
    card(c, X0 + 40, 610, 700, 236, LIME, f, 20)
    txt(c, "49.49%", X0 + 76, 704, "b", 76, WHITE, f)
    txt(c, "of the policies", X0 + 76 + 312, 676, "r", 30, SOFT, f)
    txt(c, "are still in force", X0 + 76 + 312, 714, "r", 30, SOFT, f)
    txt(c, "× ¥5,000,000 each", X0 + 76, 800, "b", 50, LIME, f)
    arrow(c, X0 + 756, 690, X(29) - 420, 690, LIME, f, 4, io(P(t, so + 0.4, so + 1.0)))
    for y_ in (1, 5, 10, 15, 20, 25, 30):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 956, "r", 23, MUTED, a * ap(t, t0 + 0.3), 0.5)
    txt(c, "policy year", X0 - 14, 956, "r", 22, MUTED, a * ap(t, t0 + 0.3), 1)
    txt(c, "Expected amounts per year for one policy sold, undiscounted", X0, 988, "r", 22, MUTED, a * ap(t, t0 + 0.3))


YC = dict(
    prem=YEARLY(C_, ("prem",)),
    death=YEARLY(C_, ("death",)),
    surr=YEARLY(C_, ("surr",)),
    cost=YEARLY(C_, COSTS),
    paid=YEARLY(C_, ("staged", "mat")),
)
MISS = [C_["P"] * C_["wv"][12 * y] for y in range(C_["m"])]  # premium that is waived, by year


def s_steps(c, t, a, t0):
    T = lambda w, d=0: at("steps", w, d)
    head(c, t, a, t0, "The results", "The child’s policy")
    txt(c, "Projection[2]", 1824, 96, "m", 27, MUTED, a * ap(t, t0 + 0.3), 1)
    st, two, wv, just, six = T("pays out in"), T("and the two"), T("And the waiver"), T("It is just"), T("about six")
    X0, BW = 210, 1614 / 22
    X = lambda i: X0 + i * BW
    K, Z = 330 / 640000, 372
    f = a * ap(t, t0 + 0.2)
    line(c, X0, Z, X(22), Z, MUTED, f, 2)
    for v, l in ((1e5, "¥100,000"), (0, "¥0"), (-2e5, "−¥200,000"), (-4e5, "−¥400,000"), (-6e5, "−¥600,000")):
        line(c, X0, Z - v * K, X(22), Z - v * K, LINE, f * (v != 0), 1.2)
        txt(c, l, X0 - 14, Z - v * K + 8, "r", 22, MUTED, f, 1)
    n = 0
    for i in range(22):
        x, w = X(i) + 6, BW - 12
        h = YC["prem"][i] * K * out(P(t, t0 + 0.3 + i * 0.03, t0 + 0.8 + i * 0.03))
        rect(c, x, Z - h, w, h, AMBER, a, 3)
        y = Z
        for k, col in (("cost", MUTED), ("death", PURPLE), ("surr", TEAL)):
            v = YC[k][i] * K * out(P(t, t0 + 0.5 + i * 0.03, t0 + 1.0 + i * 0.03))
            rect(c, x, y + 1, w, max(0, v - 1), col, a, 2)
            y += v
        if YC["paid"][i]:
            big = i in (17, 21)
            s = (two if big else st) + n * 0.12 * (not big)
            n += 1
            v = YC["paid"][i] * K * io(P(t, s, s + 0.7))
            rect(c, x, y + 1, w, max(0, v - 1), LIME, a, 4)
            if big:
                txt(
                    c, yen(YC["paid"][i]), x - (26 if i == 17 else 14), y + v - 12, "b", 34, LIME, a * ap(t, s + 0.5), 1
                )
    x = key(c, X0, 250, "Premiums", AMBER, a * ap(t, t0 + 0.4))
    for l, col, tt in (
        ("Expenses and commission", MUTED, t0 + 0.6),
        ("Surrenders", TEAL, t0 + 0.7),
        ("Paid to the child", LIME, st),
    ):
        x = key(c, x, 250, l, col, a * ap(t, tt))
    f = a * ap(t, two)
    line(c, X(17), Z - 74, X(17), 740, SOFT, f, 3, [6, 9])
    txt(c, "premiums have stopped", X(17) + 16, Z - 44, "s", 27, SOFT, f)
    # the waiver, on a scale of its own
    f = a * ap(t, wv)
    B, KW = 926, 150 * K
    line(c, X0, B, X(17), B, MUTED, f, 2)
    txt(c, "Premium that the waiver keeps away, each year", X0, 806, "s", 30, PINK, f)
    txt(c, "enlarged 150 times", X0, 840, "r", 24, MUTED, a * ap(t, just))
    for i, v in enumerate(MISS):
        h = v * KW * out(P(t, just - 0.2 + i * 0.05, just + 0.3 + i * 0.05))
        up(c, X(i) + 6, B, BW - 12, h, PINK, a)
        if i == 16:
            txt(c, yen(v), X(i) + BW / 2, B - h - 12, "s", 26, PINK, a * ap(t, just + 1.0), 0.5)
    f = a * ap(t, six - 0.1)
    txt(c, "¥6.42", 1824, 850, "b", 76, PINK, f, 1)
    txt(c, "of every ¥1,000 due", 1824, 894, "r", 29, SOFT, f, 1)
    for y_ in (1, 3, 6, 9, 12, 15, 18, 20, 22):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 956, "r", 23, MUTED, a * ap(t, t0 + 0.3), 0.5)
    txt(c, "policy year", X0 - 14, 956, "r", 22, MUTED, a * ap(t, t0 + 0.3), 1)
    txt(c, "Expected amounts per year for one policy sold, undiscounted", X0, 988, "r", 22, MUTED, a * ap(t, t0 + 0.3))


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
            ("Endowment_JP_S", "the model", "the model"),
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
    txt(c, "jplib/products/endowment", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "waiver"), ("The model", "model", "land"), ("The results", "thousand", "steps")],
)
