"""Critical Illness Cover explainer: the product, and the CI_UK_S model of uklib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__, hold=dict(extra=0.7))
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, teal cover and the policies in force, pink a diagnosis, red a death,
# blue the main benefit, lime and purple the smaller ones for an early cancer and for a child, grey lapses and costs.
# A small square is £1,000 wherever money is counted in squares.
D = film.data  # model point 1: a man of 40 who does not smoke, £100,000 for 25 years; one value per policy month
N = D["n"]
YEARS = N // 12
gbp = lambda v, d=0: f"{'−' if v < 0 else ''}£{abs(v):,.{d}f}"


# ---------- shapes ----------
def squares(c, x, y, n, rows, p, col, a=1.0, q=1.0, up=True, wave=False, sw=0):
    """n squares in columns of `rows`, p apart, from the corner (x, y); q from 0 to 1 fills them in"""
    if a < 0.004 or q <= 0:
        return
    s, cols = p * 0.86, -(-n // rows)
    for i in range(n):
        k, r = divmod(i, rows)
        d = (k + r) / max(1, cols + rows - 2) if wave else i / max(1, n - 1)
        e = out(clamp((q * 1.35 - d) / 0.35))
        if e > 0:
            m, v = x + k * p + s / 2, (y - r * p - s / 2) if up else (y + r * p + s / 2)
            rect(c, m - s * e / 2, v - s * e / 2, s * e, s * e, col, a, p * 0.14, sw)


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def dashbox(c, x, y, w, h, col, a, r=14, sw=3):
    if a > 0.004:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw, False, [12, 10]))


WELL = (
    (0, 0),
    (0.14, 0),
    (0.2, 0.13),
    (0.27, 0),
    (0.35, 0),
    (0.39, -0.13),
    (0.44, 1),
    (0.5, -0.34),
    (0.55, 0),
    (0.66, 0),
    (0.75, 0.25),
    (0.85, 0),
    (1, 0),
)
ILL = ((0, 0), (0.1, 0.16), (0.2, -0.3), (0.31, 1.45), (0.4, -0.75), (0.5, 1.1), (0.6, -0.55), (0.7, 0.6), (0.79, -0.2), (1, 0))


def heartbeat(c, x0, x1, y, h, a, q=1.0, beats=4, ill=True, w=5, col=PINK):
    """the line of a heart monitor, drawn up to the fraction q; the last beat goes wrong if ill"""
    if a < 0.004 or q <= 0:
        return
    u = (x1 - x0) / beats
    pts = [(x0 + (k + i) * u, y - v * h) for k in range(beats) for i, v in (ILL if ill and k == beats - 1 else WELL)]
    x = lerp(x0, x1, q)
    seen = [p for p in pts if p[0] <= x]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if xa <= x < xb:
            seen.append((x, lerp(ya, yb, (x - xa) / (xb - xa))))
            break
    for ww, aa in ((w * 4, 0.07), (w * 2.4, 0.13), (w, 1)):
        poly(c, seen, col, a * aa, ww)
    if q < 1:
        circ(c, *seen[-1], w * 1.8, WHITE, a)


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
def story(c, x0, y0, p, t, a, t1, t2, t3):
    """twelve years of premiums, an illness, and the lump sum, all to one scale; the cover image draws it too"""
    s, x1 = p * 0.86, x0 + 12 * p + 0.2 * p
    for i in range(12):  # a year of premiums is £660
        u = t1 + (t2 - t1) * i / 12
        e = out(P(t, u, u + 0.45))
        rect(c, x0 + i * p, y0 - 0.66 * s * e, s, 0.66 * s * e, AMBER, a, 4)
    heartbeat(c, x0, x1, y0 - 5.2 * p, 2.5 * p, a, P(t, t1, t2), w=p / 6.5)
    f = a * ap(t, t2 - 0.05, 0.4)
    line(c, x1, y0 - 10.1 * p, x1, y0, PINK, f, 4)
    circ(c, x1, y0 - 10.1 * p, p * 0.33, PINK, f)
    squares(c, x1 + 0.45 * p, y0, 100, 10, p, BLUE, a, P(t, t3, t3 + 1.2), wave=True)
    return x0 + 6 * p, x1, x1 + 5.45 * p  # the middle of each part


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    x0, y0, p = 1096, 802, 32
    ill, dia = T("when a serious", 0.35), T("is diagnosed", 0.1)
    m = story(c, x0, y0, p, t, a, 0.5, ill, dia)
    line(c, x0 - 10, y0 + 9, x0 + 22.7 * p, y0 + 9, SOFT, a * ap(t, 0.3, 0.8), 3)
    txt(c, "Premiums", m[0], y0 + 60, "s", 34, AMBER, a * ap(t, 0.8), 0.5)
    txt(c, "Serious illness", m[1] - 18, y0 - 9.9 * p, "s", 34, PINK, a * ap(t, ill), 1)
    txt(c, "£100,000", m[2], y0 + 60, "b", 40, BLUE, a * ap(t, dia + 0.3), 0.5)
    v = ap(t, 0.3, 0.8)
    txt(c, "United Kingdom", 104, 300 + 24 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Critical", "Illness Cover")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 95, 456 + i * 154 + 30 * (1 - v), "b", 146, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 716 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "uklib · CI_UK_S", 104, 794 + 20 * (1 - v), "m", 32, MUTED, a * v)


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Whichever comes first")
    five, life, man, sum_, age, cost = (
        T("about four"),
        T("come with", -0.1),
        T("This one covers", -0.1),
        T("for a hundred", 0.1),
        T("until he's", -0.3),
        T("It costs", -0.1),
    )
    # the facts, on the left
    f = a * ap(t, t0 + 0.3)
    for y, col, cue in ((226, LINE, 0), (478, TEAL, man), (730, AMBER, cost)):
        card(c, 96, y, 374, 236, mix(LINE, col, P(t, cue, cue + 0.4)), f * (1 if y == 226 else lerp(0.45, 1, P(t, cue, cue + 0.4))), 20)
    for i in range(5):  # five policies: an illness in all, a death in four
        x, g = 130 + i * 63, f * ap(t, five - 0.3 + i * 0.1)
        rect(c, x, 250, 52, 64, INK, g, 8)
        rect(c, x + 6, 256, 40, 23, PINK, g, 5)
        e = ap(t, life + i * 0.12) if i < 4 else 0
        rect(c, x + 7, 286, 38, 21, DIM, g * 0.8 * (1 - e), 4, 2)
        rect(c, x + 6, 285, 40, 23, RED, g * e, 5)
    txt(c, "4 in 5", 130, 372, "b", 48, WHITE, a * ap(t, five))
    txt(c, "come with life cover", 130, 408, "r", 28, SOFT, a * ap(t, life))
    for x, s, col, cue in ((130, "illness", PINK, five), (250, "death", RED, life)):
        rect(c, x, 424, 20, 20, col, a * ap(t, cue), 5)
        txt(c, s, x + 30, 441, "s", 25, col, a * ap(t, cue))
    txt(c, "£100,000", 130, 566, "b", 60, TEAL, a * ap(t, sum_))
    txt(c, "for a man of 40,", 130, 622, "r", 29, SOFT, a * ap(t, man + 0.1))
    txt(c, "until he is 65", 130, 664, "r", 29, SOFT, a * ap(t, age + 0.3))
    g = a * ap(t, cost + 0.3)
    txt(c, "£55", 130, 818, "b", 60, AMBER, g)
    txt(c, "a month", 130 + tw("£55", "b", 60) + 16, 818, "s", 32, WHITE, g)
    txt(c, "£16,500 in 25 years", 130, 874, "r", 29, SOFT, a * ap(t, cost + 1.0))
    txt(c, "a placeholder in uklib", 130, 916, "r", 26, MUTED, a * ap(t, cost + 1.0))
    # three ways it can go, on the right
    BX, BW = 536, 34.4
    X = lambda g: BX + (g - 40) * BW
    rows = (
        ("A diagnosis", 52.4, PINK, T("If he's"), T("it pays the full"), T("and then it ends")),
        ("A death", 58.4, RED, T("If he dies"), T("it pays the same"), T("it pays the same", 0.5)),
        ("Neither", 65, SOFT, T("And if neither"), T("it pays nothing", -0.1), 1e9),
    )
    grow = X(40) + 25 * BW * io(P(t, age - 0.3, age + 1.1))
    for i, (name, g, col, on, pays, ends) in enumerate(rows):
        y = 226 + i * 252
        h = P(t, on, on + 0.4)
        f = a * ap(t, t0 + 0.35 + i * 0.1)
        card(c, 500, y, 1324, 236, mix(LINE, col, h * (0.9 if i < 2 else 0.7)), f, 20)
        txt(c, name, BX, y + 54, "b", 36, mix(MUTED, WHITE, max(h, 0.35)), f)
        over = P(t, ends, ends + 0.6)
        for x0, x1, k in ((40, g, 1), (g, 65, 1 - over)):  # the cover, before and after the event
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(X(x0), y, X(x1), y + 236))
            rect(c, X(40), y + 84, grow - X(40), 58, TEAL, a * 0.9 * k, 6)
            c.restore()
        txt(c, "covered for £100,000", X(40) + 18, y + 122, "s", 26, INK, a * P(t, age + 0.3, age + 0.8))
        for k in range(25):  # and the premiums, a year at a time
            s = cost + 0.2 + k * 0.05
            e = out(P(t, s, s + 0.4))
            gone = over if 40 + k > g else 0
            w = lerp(BW - 4, min(BW - 4, X(g) - X(40 + k) - 2), over) if gone == 0 else BW - 4
            rect(c, X(40 + k) + 2, y + 152 + 26 * (1 - e), w, 26 * e, AMBER, a * (1 - gone), 4)
            rect(c, X(40 + k) + 3, y + 153, BW - 6, 24, DIM, f * max(1 - e, gone) * 0.7, 4, 1.6)
        for k in range(40, 66, 5):
            txt(c, str(k), X(k), y + 212, "r", 22, MUTED, f, 0.5)
        if i < 2:
            dashbox(c, X(g) + 2, y + 85, X(65) - X(g) - 3, 56, DIM, a * over, 6, 2)
            txt(c, "the policy ends", (X(g) + X(65)) / 2, y + 122, "s", 26, SOFT, a * P(over, 0.5, 1), 0.5)
            e = out(P(t, on + 0.1, on + 0.5))
            line(c, X(g), y + 58, X(g), y + 58 + 122 * e, col, a * h, 4)
            circ(c, X(g), y + 46, 11, col, a * h)
            s = ("diagnosed at 52", "dies at 58")[i]
            txt(c, s, X(g) + 22, y + 56, "s", 27, col, a * ap(t, on + 0.1))
            if i == 0:
                txt(c, ", survives 14 days", X(g) + 22 + tw(s, "s", 27), y + 56, "s", 27, col, a * ap(t, T("and survives", 0.1)))
            squares(c, 1452, y + 196, 100, 10, 15.6, BLUE, a, P(t, pays, pays + 0.9), wave=True)
            f = a * ap(t, pays + 0.35)
            txt(c, "£100,000", 1624, y + 116, "b", 40, BLUE, f)
            txt(c, ("paid once", "the same")[i], 1624, y + 156, "r", 28, SOFT, f)
        else:
            line(c, X(65), y + 74, X(65), y + 184, SOFT, a * h, 4)
            dashbox(c, 1452, y + 41, 154, 154, SOFT, a * ap(t, pays), 12)
            txt(c, "£0", 1529, y + 138, "b", 56, WHITE, a * ap(t, pays), 0.5)
            f = a * ap(t, T("There's no cash", -0.1))
            txt(c, "no cash", 1624, y + 112, "s", 30, SOFT, f)
            txt(c, "value, either", 1624, y + 150, "s", 30, SOFT, f)
    f = a * ap(t, five)
    txt(c, "New policies in 2024: 0.4 million with life cover, 88,000 without. Source: ABI figures in the FCA’s market study MS24/1.4. Ages 52 and 58 are examples.", 96, 991, "r", 22, MUTED, f)


# the conditions of one insurer, as uklib's research notes list them
CONDITIONS = """Aorta graft surgery|Aplastic anaemia|Bacterial meningitis|Benign brain tumour|Blindness|Cancer|Cardiac arrest
Cardiomyopathy|Coma|Coronary artery bypass|Creutzfeldt-Jakob disease|Deafness|Dementia|Encephalitis|Heart attack
Heart valve replacement|Kidney failure|Liver failure|Loss of a hand or foot|Loss of speech|Major organ transplant
Motor neurone disease|Multiple sclerosis|Multiple system atrophy|Open heart surgery|Paralysis of a limb
Parkinson’s disease|Primary pulmonary hypertension|Progressive supranuclear palsy|Removal of an eyeball
Respiratory failure|Spinal stroke|Stroke|Systemic lupus erythematosus|Third-degree burns
Total and permanent disability|Traumatic brain injury""".replace("\n", "|").split("|")
assert len(CONDITIONS) == 37


def _chips(names, z, pad, gap, rows, x, w):
    """(name, x, row, width) for each name: rows of about the same length, stretched to the width w"""
    size = [tw(n, "r", z) + 2 * pad for n in names]
    best = {(0, 0): (0, [])}  # (names placed, rows used): (raggedness, where the rows start)
    for r in range(1, rows + 1):
        for j in range(r, len(names) + 1):
            for i in range(r - 1, j):
                free = w - sum(size[i:j]) - gap * (j - i - 1)
                if free >= 0 and (i, r - 1) in best:
                    v = best[i, r - 1][0] + free * free
                    if (j, r) not in best or v < best[j, r][0]:
                        best[j, r] = v, best[i, r - 1][1] + [i]
    cuts = best[len(names), rows][1] + [len(names)]
    chips = []
    for r, (i, j) in enumerate(zip(cuts, cuts[1:])):
        more = (w - sum(size[i:j]) - gap * (j - i - 1)) / (j - i)
        u = x
        for k in range(i, j):
            chips.append((names[k], u, r, size[k] + more))
            u += size[k] + more + gap
    return chips


CHIPS = _chips(CONDITIONS, 25, 14, 10, 6, 96, 1728)
_r = np.random.default_rng(8)
JIT = _r.uniform(-1, 1, (3, 7, 3))


def cells(c, x, y, t, a, sick, deep):
    """a few cells above a membrane: sick from 0 to 1 turns some into a cancer, and deep lets it grow through"""
    w, m = 226, y + 104
    rect(c, x, m, w, 66, mix(PANEL, TEAL, 0.16), a, 8)
    for i in range(9):  # fibres of the tissue
        u, v = x + 8 + (i * 61) % (w - 54), m + 16 + (i * 29) % 44
        line(c, u, v, u + 26 + i % 3 * 8, v + 3 * math.sin(i), mix(PANEL, SOFT, 0.3), a * 0.8, 2)
    for r in range(3):
        for k in range(7):
            ill = 2 <= k <= 4
            e = out(clamp(sick * 2.2 - abs(k - 3) * 0.3 - (2 - r) * 0.15)) if ill else 0
            g, s = JIT[r, k], 1 + 0.02 * e * math.sin(t * 3 + k * 2 + r)
            u, v = x + 17 + k * 32 + 2 * e * g[0], y + 17 + r * 33 + 2 * e * g[1]
            rect(c, u - 14.5 * s, v - 14.5 * s, 29 * s, 29 * s, mix(mix(PANEL, SOFT, 0.26), PINK, e), a, 10)
            circ(c, u + 2 * g[0], v + 2 * g[1], lerp(4.5, 7, e), mix(DIM, (110, 30, 75), e), a)
    gap = 50 * clamp(deep * 3)
    u = x + 17 + 3 * 32
    line(c, x + 3, m - 1, u - gap, m - 1, SOFT, a, 5)
    line(c, u + gap, m - 1, x + w - 3, m - 1, SOFT, a, 5)
    for i, (k, r) in enumerate(((3, 0), (2.1, 0.1), (3.9, 0.1), (2.6, 1), (3.6, 1))):
        e = io(clamp(deep * 2.4 - 0.5 - i * 0.2))
        if e > 0:
            u, v = x + 17 + lerp(3, k, e) * 32, lerp(m - 18, m + 17 + r * 30, e)
            rect(c, u - 14, v - 13, 28, 27, PINK, a * clamp(e * 4), 10)
            circ(c, u, v, 7, (110, 30, 75), a * clamp(e * 4))


def heart(c, x, y, s, col, a=1.0, sw=0, harm=0.0):
    """a heart, s = its width, (x, y) = its middle; harm from 0 to 1 darkens a part of the muscle"""
    p = skia.Path()
    p.moveTo(x, y + 0.46 * s)
    p.cubicTo(x - 0.62 * s, y + 0.08 * s, x - 0.56 * s, y - 0.44 * s, x - 0.25 * s, y - 0.44 * s)
    p.cubicTo(x - 0.1 * s, y - 0.44 * s, x - 0.02 * s, y - 0.34 * s, x, y - 0.24 * s)
    p.cubicTo(x + 0.02 * s, y - 0.34 * s, x + 0.1 * s, y - 0.44 * s, x + 0.25 * s, y - 0.44 * s)
    p.cubicTo(x + 0.56 * s, y - 0.44 * s, x + 0.62 * s, y + 0.08 * s, x, y + 0.46 * s)
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a, sw))
        if harm > 0:
            c.save()
            c.clipPath(p, True)
            circ(c, x + 0.3 * s, y + 0.3 * s, 0.42 * s * harm, (92, 24, 62), a)
            c.restore()


def s_list(c, t, a, t0):
    T = lambda w, d=0: at("list", w, d)
    head(c, t, a, t0, "How it works", "What is on the list?")
    forty, own, can, hrt, mini, rule = (
        T("About forty", -0.2),
        T("each with its own"),
        T("A cancer", -0.1),
        T("A heart attack", -0.1),
        T("And a mini-stroke", -0.1),
        T("By the industry's"),
    )
    must = (T("cancer, heart", -0.05), T("heart attack and", -0.05), T("stroke.", -0.05))
    core = {"Cancer": (can, must[0]), "Heart attack": (hrt, must[1]), "Stroke": (mini, must[2])}
    f = a * ap(t, forty + 0.4)
    txt(c, "33 to 46", 1824, 118, "b", 58, WHITE, f, 1)
    txt(c, "conditions, depending on the insurer", 1824, 160, "r", 27, SOFT, f, 1)
    back = P(t, can - 0.2, can + 0.4)
    for i, (n, x, r, w) in enumerate(CHIPS):
        e, place = ap(t, forty + i * 0.035, 0.4), 0.45 * ap(t, t0 + 0.4 + i * 0.02, 0.4)
        glow = math.sin(math.pi * P(t, own + x / 1900 * 0.9, own + 0.5 + x / 1900 * 0.9))
        y = lerp(360, 220, io(P(t, can - 0.7, can + 0.1))) + r * 53
        if n in core:
            on, m = core[n]
            g = P(t, on, on + 0.3)
            pop = math.sin(math.pi * P(t, m, m + 0.5))
            card(c, x, y, w, 43, mix(mix(LINE, WHITE, glow * 0.6), PINK, g), a * max(e, place), 21, mix(mix(INK, PINK, 0.85 * g), WHITE, 0.4 * pop), 2)
            txt(c, n, x + w / 2, y + 30, "s" if g > 0.5 else "r", 25, mix(SOFT, INK, g), a * e, 0.5)
        else:
            k = e * lerp(1, 0.5, back)
            card(c, x, y, w, 43, mix(LINE, WHITE, glow * 0.6), a * max(k, place * (e < 1)), 21, INK, 2)
            txt(c, n, x + w / 2, y + 30, "r", 25, mix(SOFT, WHITE, glow), a * k, 0.5)
    for i, (name, on, yes, no) in enumerate(
        (
            ("Cancer", can, ("grown into the", "tissue around it"), ("still where it began:", "carcinoma in situ")),
            ("Heart attack", hrt, ("a part of the heart", "muscle has died"), ("angina: pain, but", "no such damage")),
            ("Stroke", mini, ("brain tissue has", "died, symptoms last"), ("a mini-stroke, over", "within a day")),
        )
    ):
        x, y = 96 + i * 584, 560
        f = a * ap(t, on)
        m = must[i]
        pop = math.sin(math.pi * P(t, m, m + 0.6))
        k = P(t, m, m + 0.3)
        card(c, x, y, 560, 396, mix(LINE, PINK, lerp(0.5, 1, k)), f, 20, mix(PANEL, PINK, 0.22 * pop), lerp(2, 3.5, k))
        txt(c, name, x + 32, y + 56, "b", 38, WHITE, f)
        w = tw("in every policy", "s", 24) + 44
        pill(c, x + 530 - w, y + 20, "in every policy", PINK, a * ap(t, m), 24, mix(INK, PINK, 0.15))
        line(c, x + 280, y + 92, x + 280, y + 366, LINE, f, 2)
        go = on + 0.35
        for j, (sign, words) in enumerate((("counts", yes), ("doesn’t count", no))):
            u = x + 27 + j * 280
            g = f * (1 if j == 0 else ap(t, go + 0.4) if i < 2 else 1)
            col = GREEN if j == 0 else MUTED
            if i == 0:
                cells(c, u, y + 92, t, g, P(t, go, go + 0.9), P(t, T("grown into", -0.1), T("grown into", 1.6)) if j == 0 else 0)
            elif i == 1:
                beat = 1 + 0.03 * max(0, math.sin(t * 7.5)) ** 3
                heart(c, u + 113, y + 176, 150 * beat, PINK, g, 0, P(t, T("has to have damaged"), T("has to have damaged", 1.2)) if j == 0 else 0)
            else:
                X = lambda hours: u + 10 + hours * 4.6
                for hours, s in ((0, "0"), (24, "24 hours")):
                    line(c, X(hours), y + 144, X(hours), y + 230, SOFT if hours else MUTED, g, 2, [3, 9] if hours else None)
                    txt(c, s, X(hours), y + 256, "r", 22, MUTED, g, 0.5)
                full = T("over within", -0.1) if j else T("And a mini", 0.2)
                e = io(P(t, full, full + (0.9 if j else 1.8)))
                txt(c, "symptoms", X(0) + 12, y + 134, "s", 24, PINK, g)
                rect(c, X(0), y + 150, (X(15 if j else 46) - X(0)) * e, 58, PINK, g, 10)
            yy = y + 306
            (check if j == 0 else cross)(c, u + 9, yy - 8, 10, col, g, P(t, go + j * 0.4, go + 0.5 + j * 0.4), 5)
            txt(c, sign, u + 32, yy, "s", 27, col, g)
            wrap(c, words, u, yy + 34, "r", 25, SOFT, g, 0, 1.26)
    f = a * ap(t, rule)
    txt(c, "Minimum standards: ABI Guide to Minimum Standards for Critical Illness Cover", 96, 991, "r", 22, SOFT, f)
    txt(c, "One insurer’s list of 37, in short names. The definitions are shortened, too.", 1824, 991, "r", 22, MUTED, a * ap(t, forty), 1)


def s_extra(c, t, a, t0):
    T = lambda w, d=0: at("extra", w, d)
    head(c, t, a, t0, "How it works", "Two smaller benefits")
    ear, qua, chi, hal, cap_, nei, stay, on = (
        T("An early breast", -0.1),
        T("pays a quarter", -0.1),
        T("and a child's", -0.1),
        T("pays half", -0.1),
        T("each up to", -0.1),
        T("Neither one"),
        T("That stays", -0.05),
        T("and the policy goes"),
    )
    q = a * ap(t, t0 + 0.2)
    # the cover: a hundred squares of £1,000
    p, x0, y0 = 40, 96, 716
    beat = clamp(math.sin(math.pi * P(t, nei, nei + 0.9)) + math.sin(math.pi * P(t, stay, stay + 0.9)))
    squares(c, x0, y0, 100, 10, p, mix(TEAL, WHITE, 0.45 * beat), a, P(t, t0 + 0.2, t0 + 1.2), wave=True)
    txt(c, "Main cover", x0, 250, "s", 32, SOFT, q)
    txt(c, "£100,000", x0, 302, "b", lerp(54, 58, beat), TEAL, q)
    # a copy of some of its squares for each of the smaller benefits
    for i, (x, title, n, cols, col, cue, move, share) in enumerate(
        (
            (556, ("An early breast", "or prostate cancer"), 25, 5, LIME, ear, qua, "a quarter of the cover"),
            (1202, ("A child’s", "serious illness"), 50, 10, PURPLE, chi, hal, "half of the cover"),
        )
    ):
        h = P(t, cue, cue + 0.4)
        f = q * lerp(0.45, 1, h)
        w, gx, gy = 622, x + 36, 372
        card(c, x, 222, w, 516, mix(LINE, col, h), f, 20)
        for j, s in enumerate(title):
            txt(c, s, gx, 278 + j * 46, "b", 38, mix(SOFT, WHITE, h), f)
        for k in range(n):
            u, r = k % cols, k // cols
            d = move + 0.1 + (cols - 1 - u) * 0.04
            e = io(P(t, d, d + 0.9))
            if e <= 0:
                continue
            z = p * 0.86
            sx, sy = x0 + u % 5 * p, y0 - z - (4 - r + (5 if u > 4 else 0)) * p  # the square it is copied from
            bx, by = lerp(sx, gx + u * p, e), lerp(sy, gy + r * p, e)
            cut = P(t, cap_ + 0.4, cap_ + 0.9) if k >= 25 else 0
            rect(c, bx, by, z, z, col, a * P(e, 0, 0.1) * (1 - cut), p * 0.14)
            rect(c, bx + 1, by + 1, z - 2, z - 2, DIM, a * cut, p * 0.14, 2)
        txt(c, share, gx, 636, "s", 32, WHITE, a * ap(t, move + 0.7))
        txt(c, "up to £25,000", gx, 688, "s", 32, col, a * ap(t, cap_))
        txt(c, "£25,000", x + w - 36, 690, "b", 56, col, a * ap(t, cap_ + 0.4), 1)
        if i:
            wrap(c, ("cut off by", "the limit"), gx + 10 * p + 12, gy + 3.7 * p, "r", 26, MUTED, a * ap(t, cap_ + 0.6))
    # the policy goes on
    X = lambda g: 250 + (g - 40) * 62.96
    f = a * ap(t, t0 + 0.5)
    for s, y in (("Cover", 842), ("Premiums", 902)):
        txt(c, s, 96, y, "s", 28, SOFT, f)
    go = io(P(t, on - 0.2, on + 1.3))
    x1 = lerp(X(54), X(65), go)
    rect(c, X(40), 806, X(65) - X(40), 54, TEAL, f * 0.16, 8)
    rect(c, X(40), 806, x1 - X(40), 54, mix(TEAL, WHITE, 0.45 * beat), f, 8)
    for g in range(25):
        rect(c, X(40 + g) + 3, 876, 57, 36, DIM, f * 0.7, 6, 1.6)
        rect(c, X(40 + g) + 2, 875, 59, 38, AMBER, f * clamp((x1 - X(40 + g)) / 62.96), 6)
    for g in range(40, 66, 5):
        txt(c, str(g), X(g), 946, "r", 23, MUTED, f, 0.5)
    txt(c, "covered for £100,000", X(40) + 18, 842, "s", 27, INK, f)
    for g, col, s, l in ((46.5, LIME, qua + 0.6, "early cancer"), (54, PURPLE, hal + 0.6, "a child’s illness")):
        e = a * ap(t, s)
        line(c, X(g), 782, X(g), 913, col, e, 4)
        circ(c, X(g), 772, 11, col, e)
        txt(c, l, X(g) + 22, 782, "s", 27, col, e)
        txt(c, "£25,000", X(g) + 36 + tw(l, "s", 27), 782, "s", 27, col, a * ap(t, cap_ + 0.4))
    txt(c, "still covered for £100,000", X(54) + 18, 842, "s", 27, INK, a * P(go, 0.55, 0.8))
    txt(c, "The ages are examples. A policy pays at most two claims for children.", 96, 991, "r", 22, MUTED, a * ap(t, cap_))


year = lambda v: [sum(v[12 * y : 12 * y + 12]) for y in range(YEARS)]
AGE60 = 240  # the month the video steps through: the first one at age 60
MP = D["mp"]
MALE = {"M": "Male", "F": "Female"}
LAPSE = [1 - (1 - D["lapsed"][i] / (D["pif"][i] - D["claim"][i])) ** 12 for i in range(0, N, 12)]
# a few rows of each input file, under the names of the columns
CSVS = [
    (
        "model_point_table",
        "the policies, and what they pay",
        (("contract_type", "sum_assured", "premium_mth"), *((MP[i]["contract_type"], MP[i]["sum_assured"], MP[i]["premium_mth"]) for i in "126")),
    ),
    (
        "ci_rate_table",
        "the chance of a diagnosis, and of dying",
        (("sex", "smoker", "age", "i_ci", "q_d"), *(("M", "NS", 40 + i, f"{D['ci'][i]:g}", f"{D['qd'][i]:g}") for i in (0, 5, 10))),
    ),
    (
        "lapse_table",
        "how many stop paying, by policy year",
        (("policy_year", "lapse_rate"), *((y + 1, f"{LAPSE[y]:.2f}") for y in range(3))),
    ),
]
assert sorted(n + ".csv" for n, _, _ in CSVS) == D["files"]


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "CI_UK_S")
    sp, da, ra, ind, pj, mo = (
        T("two spaces", -0.1),
        T("Data reads", -0.1),
        T("The rates in", 0.1),
        T("as the industry's"),
        T("Projection takes", -0.1),
        T("and projects"),
    )
    pill(c, 384, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l, rows) in enumerate(CSVS):
        on = da + 0.25 + i * 0.2
        f = a * ap(t, t0 + 0.7 + i * 0.1) * lerp(0.6, 1, P(t, on, on + 0.3))
        y = 224 + i * 242
        g = P(t, ra, ra + 0.4) if i else 0
        card(c, 96, y, 500, 222, mix(LINE, AMBER, g), f, 14, INK)
        txt(c, n + ".csv", 120, y + 42, "m", 26, WHITE, f)
        txt(c, l, 120, y + 76, "r", 24, SOFT, f)
        ends = [0]
        for j in range(len(rows[0])):  # each column as wide as its widest cell
            ends.append(ends[-1] + max(tw(str(r[j]), "m", 20) for r in rows) + (24 if i else 16))
        for r, row in enumerate(rows):
            for j, v in enumerate(row):
                txt(c, str(v), 120 + ends[j], y + 114 + r * 29, "m", 20, DIM if r == 0 else MUTED, f)
        if i:
            w = tw("placeholder", "s", 20) + 44
            pill(c, 584 - w, y + 12, "placeholder", AMBER, a * g, 20)
        pipe(c, [(598, y + 111), (640, y + 111), (684, 577)], t + i * 0.13, AMBER, f * 0.9 * P(t, on, on + 0.4), 2, 0.6, 5)
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 684, 477, 276, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 822, 561, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 822, 615, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(960, 577), (1056, 577)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1056, 477, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1201, 561, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1201, 615, "m", 27, TEAL, f * h, 0.5)
    f = a * ap(t, ind)
    card(c, 684, 742, 662, 188, mix(LINE, AMBER, 0.6), f, 18, INK)
    lock(c, 742, 838, 46, AMBER, f)
    txt(c, "The industry’s own tables, by the CMI,", 796, 800, "s", 27, WHITE, f)
    txt(c, "are for subscribers only.", 796, 838, "s", 27, WHITE, f)
    txt(c, "Put your own rates in these files.", 796, 890, "r", 26, SOFT, a * ap(t, ind + 1.2))
    for i, (k, who, l) in enumerate(
        (
            (1, "", "the policy of this video"),
            (2, "", "illness only, no life cover"),
            (3, "", "a premium that can change"),
            (7, f", {MALE[MP['7']['joint_sex']].lower()} {MP['7']['joint_age']:.0f}", "two lives, one payment"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.22)
        y = 224 + i * 182
        m = MP[str(k)]
        pipe(c, [(1346, 577), (1390, 577), (1390, y + 80), (1434, y + 80)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1434, y, 390, 160, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1460, y + 42, "M", 27, WHITE, f)
        txt(c, f"{MALE[m['sex']]} {m['age_at_entry']}{who}, {gbp(m['premium_mth'], 2 if m['premium_mth'] % 1 else 0)}{'' if who else ' a month'}", 1460, y + 77, "s", 25, TEAL, f)
        txt(c, l, 1460, y + 108, "r", 23, SOFT, f)
        n = P(t, mo, mo + 1.6) * YEARS
        for j in range(YEARS):
            rect(c, 1460 + j * 13.6, y + 125, 10, 18, mix(LINE, TEAL, clamp(n - j)), f, 3)


# ten thousand men of 60 in one year, at the model's rates: [only diagnosed, both, only dead]
ILLS, DEATHS = (round(1e4 * D[k][20], 6) for k in ("ci", "qd"))
BOTH = round(DEATHS * D["k"], 6)
assert (ILLS, DEATHS, BOTH, round(1e4 * D["q"][20], 6)) == (110, 60, 6, 164)
MEN = np.random.default_rng(11).choice(10000, 164, replace=False)
PIT = 6.9
GRID = None


def grid():
    """ten thousand small dots, drawn once"""
    global GRID
    if GRID is None:
        s = skia.Surface(1728, 280)
        for i in range(10000):
            circ(s.getCanvas(), 3.2 + i % 250 * PIT, 3.2 + i // 250 * PIT, 2.35, mix(PANEL, TEAL, 0.62))
        GRID = s.makeImageSnapshot()
    return GRID


def s_overlap(c, t, a, t0):
    T = lambda w, d=0: at("overlap", w, d)
    head(c, t, a, t0, "The model", "Two rates, one claim")
    men, ill, dead, both, six, twice, so = (
        T("Take ten thousand", -0.1),
        T("a hundred and ten", -0.1),
        T("and sixty deaths", 0.1),
        T("That looks"),
        T("But six"),
        T("A policy never"),
        T("a hundred and sixty-four", -0.3),
    )
    f = a * ap(t, men)
    txt(c, "10,000 men aged 60, in one year", 1824, 168, "s", 32, WHITE, f, 1)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 222, 1728 * io(P(t, men, men + 1.0)), 290))
    c.drawImage(grid(), 96, 226, skia.SamplingOptions(), pt(WHITE, a * lerp(1, 0.6, P(t, ill, ill + 0.5))))
    c.restore()
    # those who are diagnosed and those who die, where they stand, and gathered into columns of six
    g, r0, x1, x2, y0 = 33, 12.2, 109, 846, 616
    mv = io(P(t, twice + 0.1, twice + 1.0))
    x2 = lerp(x2, x1 + 18 * g, mv)
    hot = ap(t, six)
    for kind, n, first, cue, col, x0 in (("dead", 60, 104, dead, RED, x2), ("ill", 110, 0, ill, PINK, x1)):
        for j in range(n):
            i = MEN[first + j]
            s = cue + j / n * 0.7
            e = ap(t, s, 0.3)
            if e <= 0:
                continue
            gx, gy = 99.2 + i % 250 * PIT, 229.2 + i // 250 * PIT
            k, r = divmod(j + 4, 6) if kind == "ill" else divmod(j, 6)
            u = io(P(t, s + 0.4, s + 1.3))
            x, y, z = lerp(gx, x0 + k * g, u), lerp(gy, y0 + r * g, u), lerp(5, r0, u)
            circ(c, gx, gy, 5 * e, col, a * 0.9)
            pair = j >= 104 if kind == "ill" else j < 6
            if pair:  # the same six men stand in both groups
                circ(c, gx, gy, 11, WHITE, a * hot, 3)
            if pair and kind == "dead":
                circ(c, x, y, z * e, col, a * (1 - P(mv, 0.9, 1)))
                circ(c, x, y, z * 0.5 * hot, PINK, a * (1 - P(mv, 0.9, 1)))
                circ(c, x, y, z + 5, WHITE, a * hot * (1 - mv), 2.5)
            else:
                circ(c, x, y, z * e, col, a)
                if pair:
                    circ(c, x, y, z * 0.5 * hot, RED, a)
                    circ(c, x, y, z + 5, WHITE, a * hot, 2.5)
    txt(c, "110 diagnoses", x1 - 12, 572, "b", 42, PINK, a * ap(t, ill + 0.5))
    txt(c, "60 deaths", lerp(x2 - 12, x2 + g + 12, mv), 572, "b", 42, RED, a * ap(t, dead + 0.5))
    f = a * hot * (1 - mv)
    for r in range(6):
        line(c, x1 + 18 * g + 22, y0 + r * g, 846 - 22, y0 + r * g, WHITE, f * 0.6, 2, [2, 8])
    f *= 1 - P(mv, 0, 0.2)
    txt(c, "the same six men", (x1 + 18 * g + 846) / 2, y0 + 6 * g + 24, "s", 27, WHITE, f, 0.5)
    f = a * P(mv, 0.7, 1)
    check(c, x1 + 18 * g - 142, y0 + 6 * g + 16, 11, GREEN, f, 1)
    txt(c, "paid once, on diagnosis", x1 + 18 * g - 118, y0 + 6 * g + 24, "s", 27, GREEN, f)
    # the two sums
    for y, s, minus, col in ((632, both, 0, WHITE), (768, so, 1, GREEN)):
        f = a * ap(t, s)
        k = 1 - 0.55 * P(t, twice, twice + 0.5) * (1 - minus)
        x = 1200
        for w, cc in (("110", PINK), (" + ", SOFT), ("60", RED)) + (((" − ", SOFT), ("6", WHITE)) if minus else ()):
            txt(c, w, x, y, "b", 46, cc, f * k)
            x += tw(w, "b", 46)
        v = "164" if minus else "170"
        txt(c, v, 1712, y + 18, "b", 108, col, f * k, 1)
        txt(c, "claims", 1824, y + 18, "s", 30, col, f * k, 1)
        if not minus:
            line(c, 1712 - tw(v, "b", 108) - 8, y - 20, 1720, y - 20, WHITE, a * P(t, twice, twice + 0.2), 6)
    # the same in the model's own cells
    f = a * ap(t, t0 + 0.4)
    card(c, 96, 852, 1728, 106, LINE, f, 16, INK)
    x = 130
    for s, v, cue, col in (
        ("claim_rate(240)", f"{D['q'][20]:.4f}", so, GREEN),
        (" = ", "=", ill, SOFT),
        ("ci_rate(240)", f"{D['ci'][20]:.4f}", ill, PINK),
        (" + ", "+", dead, SOFT),
        ("mort_rate(240)", f"{D['qd'][20]:.4f}", dead, RED),
        (" × (1 − overlap_k)", f" × (1 − {D['k']:.2f})", six, WHITE),
    ):
        g = a * ap(t, cue)
        txt(c, s, x, 896, "m", 30, mix(MUTED, col, P(t, cue, cue + 0.4)), f)
        w = tw(s, "m", 30)
        one = s in (" = ", " + ")
        txt(c, v, x + (w / 2 if one else 0), 938, "M", 30, col, g, 0.5 if one else 0)
        x += w
    txt(c, "The rates are uklib’s placeholders, not the industry’s own.", 96, 991, "r", 22, MUTED, a * ap(t, ill))


IF_, CL = D["pif"], {k: D[k][AGE60] for k in ("main", "ap", "child")}
MON = D["month"]
STEP = [
    ("pols_if(240)", "still in force, of one policy sold", IF_[AGE60], TEAL, "A third of", 7),
    ("premiums(240)", f"{IF_[AGE60]:.7f} × £55", D["prem"][AGE60], AMBER, "and they pay", 2),
    ("expenses(240)", f"{IF_[AGE60]:.7f} × {gbp(MON['upkeep'], 2)}, which grows by 3% a year", -D["exp"][AGE60], MUTED, "Running costs", 2),
    ("claims(240, 'MAIN')", f"{IF_[AGE60]:.7f} × {MON['q']:.7f} × £100,000", -CL["main"], BLUE, "Then comes", 2),
    ("claims(240, 'AP') and 'CHILD'", f"early cancers {gbp(CL['ap'], 2)}, children {gbp(CL['child'], 2)}", -CL["ap"] - CL["child"], LIME, "The two smaller", 2),
    ("claim_expenses(240)", "£250 for every claim on the main benefit", -D["cexp"][AGE60], MUTED, "and so does", 2),
    ("pols_claim(240), pols_lapse(240)", f"{D['claim'][AGE60]:.7f} claim, {D['lapsed'][AGE60]:.7f} lapse", -D["claim"][AGE60] - D["lapsed"][AGE60], MUTED, "Last", 7),
    ("pols_if(241)", "still in force, into the next month", IF_[AGE60 + 1], TEAL, "and the rest", 7),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 240", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take the first")), 1)
    txt(c, "twenty years in, at age 60", 1824, 136, "r", 27, MUTED, a * ap(t, T("twenty years")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    for i, (n, l, v, col, _, dp) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < 7 else 0))
        run = math.sin(math.pi * P(t, T("runs in", i * 0.15), T("runs in", 0.5 + i * 0.15)))
        f = a * ap(t, t0 + 0.3 + i * 0.06) * lerp(0.4, 1, max(h, run))
        y = 224 + i * 92
        card(c, 96, y, 1020, 82, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 41, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 50, "s", 26, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 186, y + 37, "M", 27, WHITE, f)
        txt(c, l, 186, y + 67, "r", 23, SOFT, f)
        txt(c, f"{'−' if v < 0 else ''}{'£' if dp == 2 else ''}{abs(v):,.{dp}f}", 1090, y + 55, "b", 42, SOFT if col == MUTED else col, f * h, 1)
    # the money of the month as a waterfall, one bar for each of steps 2 to 6, then what is left
    X, w, z, k = lambda j: 1226 + j * 101, 88, 474, 9.0
    q = a * ap(t, t0 + 0.4)
    txt(c, "Cash flow of the month", 1226, 252, "s", 28, SOFT, q)
    line(c, 1216, z, 1834, z, MUTED, q, 2)
    lv = 0.0
    for j in range(5):
        _, _, v, col, _, _ = STEP[j + 1]
        s = on[j + 1]
        e = io(P(t, s, s + 0.9))
        y1, y2 = z - lv * k, z - (lv + v * e) * k
        f = a * P(t, s, s + 0.1)
        rect(c, X(j), min(y1, y2), w, max(3, abs(y2 - y1)), col, f, 5)
        if j == 3:  # the part of it for children
            rect(c, X(j), lerp(y1, y2, CL["ap"] / (CL["ap"] + CL["child"])), w, abs(y2 - y1) * CL["child"] / (CL["ap"] + CL["child"]), PURPLE, f, 1)
        if j:
            line(c, X(j - 1) + w, y1, X(j), y1, SOFT, f * 0.7, 2)
        lv += v
        top = min(y1, y2) - 14 if j == 0 else max(y1, y2) + 30
        txt(c, f"{'−' if v < 0 else ''}£{abs(v):.2f}", X(j) + w / 2, top, "s", 23, SOFT if col == MUTED else col, f * P(e, 0.7, 1), 0.5)
    s = on[5] + 0.9
    e = io(P(t, s, s + 0.8))
    f = a * P(t, s, s + 0.1)
    net = D["net"][AGE60]
    h = -net * k * e
    rect(c, X(5), z, w, h, WHITE, f * 0.12, 5)
    rect(c, X(5) + 1.5, z + 1.5, w - 3, max(0, h - 3), WHITE, f, 5, 3)
    txt(c, "Net", 1824, z - 56, "s", 27, WHITE, f, 1)
    txt(c, gbp(net, 2), 1824, z - 16, "b", 36, WHITE, f * P(e, 0.8, 1), 1)
    f = a * ap(t, on[0])
    txt(c, "In force", 1226, 894, "s", 28, TEAL, f)
    e = io(P(t, on[7], on[7] + 1.0))
    v = lerp(IF_[AGE60], IF_[AGE60 + 1], e)
    bar = io(P(t, on[0], on[0] + 0.9))
    rect(c, 1226, 914, 598, 26, INK, f, 13)
    rect(c, 1226, 914, 598 * lerp(1, v, bar), 26, TEAL, f, 13)
    txt(c, f"{lerp(1, v, bar):.1%}", 1824, 894, "b", 34, TEAL, f, 1)
    txt(c, "Expected amounts for one policy sold.", 96, 991, "r", 22, MUTED, a * ap(t, on[1]))


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1 = T("And so it goes", 0.1), T("until he's", 0.4)
    s = AGE60 + (N - 8 - AGE60) * io(P(t, s0, s1)) ** 1.3
    last = min(N - 1, int(s) + 7) if t > s0 else AGE60
    cols = [
        ("t", 168, WHITE),
        ("age", 250, SOFT),
        ("in force", 430, TEAL),
        ("claims", 616, PINK),
        ("lapses", 802, SOFT),
        ("next month", 1000, TEAL),
        ("net", 1194, WHITE),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(AGE60, int(s) - 1), min(N, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == AGE60 else ap(t, T("The next month") + 0.1 + min(i - AGE60 - 1, 6) * 0.2))
        nxt = IF_[i + 1] if i + 1 < N else 0.0
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        row = (
            f"{i}",
            str(D["age"] + i // 12),
            *(f"{v:.7f}" if v else "0" for v in (IF_[i], D["claim"][i], D["lapsed"][i], nxt)),
            f"{'−' if D['net'][i] < 0 else ''}£{abs(D['net'][i]):,.2f}",
        )
        for (n, x, col), v in zip(cols, row):
            txt(c, v, x, y + 4, "M" if n == "next month" else "m", 25, col, vis, 1)
    for i in range(3):  # what is left at the end of a month is in force at the start of the next
        e = P(t, T("The next month", 0.1 + i * 0.3), T("The next month", 0.6 + i * 0.3))
        y = Y + (AGE60 + i - s) * RH + 52
        if y > 200:
            poly(c, [(1008, y - 4), (1014, y - 4), (1014, y + 24), (444, y + 24), (444, y + RH - 4), (438, y + RH - 4)], TEAL, a * 0.9, 3, e)
    c.restore()
    X = lambda i: 1390 + i / N * 434
    F_ = lambda v: 850 - v * 400
    txt(c, f"{last + 1}", 1824, 330, "b", 104, WHITE, q, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, q, 1)
    line(c, 1390, 850, 1824, 850, MUTED, q, 2)
    for v in (0.5, 1):
        line(c, 1390, F_(v), 1824, F_(v), LINE, q, 1.5)
        txt(c, f"{v:.0%}", 1376, F_(v) + 8, "r", 22, MUTED, q, 1)
    for g in range(40, 66, 5):
        txt(c, str(g), X((g - 40) * 12), 884, "r", 23, MUTED, q, 0.5)
    txt(c, "age", X(150), 918, "r", 23, MUTED, q, 0.5)
    pts = [(X(i), F_(IF_[i])) for i in sorted(set(range(0, last + 1, 4)) | {last})]
    done = P(t, s1, s1 + 0.3) * (last == N - 1)
    if last == N - 1:
        pts.append((X(N), F_(D["end"])))
    area(c, pts, [(x, 850) for x, _ in pts], TEAL, q * 0.3)
    poly(c, pts, TEAL, q, 5)
    line(c, X(N), F_(D["end"]), X(N), 850, TEAL, q * done, 5)
    circ(c, *pts[-1], 9, TEAL, q)
    txt(c, "In force", X(70), F_(0.72), "s", 28, TEAL, q)
    txt(c, "the cover runs out", 1824, F_(0.6), "s", 27, WHITE, a * ap(t, T("the cover runs")), 1)


# a thousand policies: each leaves when the model's running total of lapses, diagnoses or deaths reaches one more
def _fates():
    fate = []
    dead = [x - y for x, y in zip(D["claim"], D["ill"])]
    for kind, flow in (("lapse", D["lapsed"]), ("ill", D["ill"]), ("dead", dead)):
        cum, k = 0.0, 0
        for m, v in enumerate(flow):
            cum += 1000 * v
            while k < round(cum):
                fate.append((kind, m))
                k += 1
    fate += [("end", N)] * (1000 - len(fate))
    order = np.random.default_rng(5).permutation(len(fate))
    return [fate[i] for i in order]


FATE = _fates()
COUNT = {k: sum(1 for f, _ in FATE if f == k) for k in ("lapse", "end", "ill", "dead")}
assert COUNT == dict(lapse=666, end=240, ill=63, dead=31)
_seat = dict.fromkeys(COUNT, 0)
SEAT = []  # where each policy goes when they are sorted: lapses, those that reach the end, and the claims on the right
for _k, _ in FATE:
    _j = _seat[_k]
    _seat[_k] += 1
    _x, _r = (_j // 20, _j % 20) if _k in ("lapse", "end") else (_j % 5, _j // 5 + (0 if _k == "ill" else 13))
    SEAT.append(((_x + dict(lapse=0, end=35.3).get(_k, 48.6)) * 21, _r * 21))
LAPSES, ILLNESS = ([1000 * v for v in year(D[k])] for k in ("lapsed", "ill"))
DYING = [1000 * v - w for v, w in zip(year(D["claim"]), ILLNESS)]


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    go, gone, run, nil, pay, ill, dead, without = (
        T("of these policies", 0.3),
        T("Two thirds", -0.1),
        T("Two hundred and forty", 0.2),
        T("and nothing is"),
        T("Ninety-four", -0.1),
        T("sixty-three for"),
        T("and thirty-one", 0.1),
        T("Without the life"),
    )
    mi = (N + 5) * P(t, go, run - 0.1) ** 1.15  # the month, and a moment more for the last to change colour
    mv = io(P(t, run, run + 1.2))
    hit = {"end": P(t, run + 0.9, run + 1.5), "ill": P(t, ill, ill + 0.5), "dead": P(t, dead, dead + 0.5)}
    no = P(t, without + 0.2, without + 0.8)
    for i, (kind, m) in enumerate(FATE):
        x0, y0 = i % 52 * 21.3, i // 52 * 21
        e = ap(t, t0 + 0.15 + (i % 52 + i // 52) * 0.012, 0.35)
        x, y = 107 + lerp(x0, SEAT[i][0], mv), 244 + lerp(y0, SEAT[i][1], mv)
        u = clamp((mi - m) / 4)
        if kind == "lapse":
            circ(c, x, y, 7.3, mix(TEAL, MUTED, P(u, 0, 0.5)), a * e * lerp(1, 0.4, P(u, 0.3, 1)))
            continue
        r = 7.3 + 1.6 * math.sin(math.pi * hit[kind])
        col = mix(TEAL, dict(end=TEAL, ill=PINK, dead=RED)[kind], u)
        circ(c, x, y, r, col, a * e * (1 - no * (kind == "dead")))
        if kind == "dead":
            circ(c, x, y, 6.2, RED, a * e * no, 2.2)
    txt(c, "Age", 1716, 142, "r", 34, MUTED, q, 1)
    txt(c, str(min(65, 40 + int(mi) // 12)), 1824, 146, "b", 72, WHITE, q, 1)
    seen = sum(1 for k, m in FATE if k == "lapse" and m < mi)
    for n, l, v, col, tt, sub, y, h in (
        ("Lapse", "they stop paying, and it ends", seen, MUTED, gone, gone + 0.8, 226, 122),
        ("Run to the end", "nothing is paid", COUNT["end"], TEAL, run, nil, 362, 122),
        ("Pay out", "", COUNT["ill"] + COUNT["dead"], WHITE, pay, pay, 498, 160),
    ):
        f = a * ap(t, tt)
        card(c, 1264, y, 560, h, col, f, 18)
        txt(c, n, 1296, y + 52, "s", 34, WHITE, f)
        txt(c, l, 1296, y + 92, "r", 25, SOFT, a * ap(t, sub))
        txt(c, f"{v}", 1796, y + 82, "b", 66, SOFT if col == MUTED else col, f, 1)
    txt(c, "63 for an illness", 1296, 590, "s", 27, PINK, a * ap(t, ill))
    f = a * ap(t, dead)
    s = "31 for a death"
    txt(c, s, 1296, 632, "s", 27, RED, f)
    f = a * ap(t, without + 0.2)
    txt(c, "£0 without life cover", 1296 + tw(s, "s", 27) + 24, 632, "s", 27, WHITE, f)
    # when they lapse, and when they claim: each row on a scale of its own
    X = lambda y: 380 + y * 57.76
    for yb, n, parts, top, lab in (
        (806, "Lapses", ((LAPSES, MUTED),), 100, "{:.0f}"),
        (936, "Claims", ((ILLNESS, PINK), (DYING, RED)), 6, "{:.1f}"),
    ):
        txt(c, n, 96, yb - 40, "s", 29, WHITE, q)
        txt(c, "in each year of age", 96, yb - 8, "r", 24, MUTED, q)
        line(c, X(0) - 6, yb + 1, 1824, yb + 1, MUTED, q, 2)
        for y in range(YEARS):
            e, base = clamp(mi / 12 - y), yb
            for v, col in parts:
                h = v[y] / top * 92 * e
                rect(c, X(y), base - h, 50, h, col, a, 3)
                base -= h
            if y in (0, YEARS - 1):
                txt(c, lab.format(sum(v[y] for v, _ in parts)), X(y) + 25, base - 9, "s", 23, SOFT, a * P(e, 0.5, 1), 0.5)
    for g in range(40, 65, 5):
        txt(c, str(g), X(g - 40) + 25, 966, "r", 23, MUTED, q, 0.5)
    txt(c, "Expected numbers, rounded to whole policies. Without life cover: Projection[2].", 96, 991, "r", 22, MUTED, q)


YR = {k: year(D[k]) for k in ("prem", "main", "net")}
YR["small"] = year([x + y for x, y in zip(D["ap"], D["child"])])
YR["cost"] = year([x + y for x, y in zip(D["exp"], D["cexp"])])


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z, K = 196, 65, 596, 0.53
    X = lambda i: X0 + i * BW
    pre, cla, ten, aft, lev, early = (
        T("The premium never", -0.1),
        T("but a claim", -0.1),
        T("So for ten"),
        T("After that"),
        T("That's what"),
        T("the early years"),
    )
    for v in (600, 400, 200, -200, -400, -600):
        line(c, X0, Z - v * K, X(25), Z - v * K, LINE, q, 1.2)
        txt(c, gbp(v), X0 - 14, Z - v * K + 8, "r", 23, MUTED, q, 1)
    txt(c, "£0", X0 - 14, Z + 8, "r", 23, MUTED, q, 1)
    show = lambda i: t0 + 0.5 + i * 0.09
    for i in range(YEARS):
        e = out(P(t, show(i), show(i) + 0.6))
        x, w = X(i) + 5, BW - 10
        f = a * (1 - 0.5 * (P(t, ten, ten + 0.4) * (1 - P(t, aft, aft + 0.4)) if i >= 10 else P(t, aft, aft + 0.4) * (1 - P(t, lev, lev + 0.4))))
        rect(c, x, Z - YR["prem"][i] * K * e, w, YR["prem"][i] * K * e, AMBER, f, 4)
        y = Z + 1
        for k, col in (("main", BLUE), ("small", LIME), ("cost", MUTED)):
            h = YR[k][i] * K * e
            rect(c, x, y, w, h - 0.7, col, f, 3)
            y += h
    line(c, X0, Z, X(25), Z, MUTED, q, 2)
    # what is left each year
    nt = [(X(i) + BW / 2, Z - v * K) for i, v in enumerate(YR["net"])]
    grown = 9 * io(P(t, ten, ten + 1.2)) + 15 * io(P(t, aft, aft + 1.2))
    poly(c, nt, INK, a, 11, grown / 24)
    poly(c, nt, WHITE, a, 5, grown / 24)
    x = 1824
    for l, col in (("Net", WHITE), ("Costs", MUTED), ("Smaller benefits", LIME), ("Main benefit", BLUE), ("Premiums", AMBER)):
        x -= tw(l, "s", 27)
        txt(c, l, x, 171, "s", 27, WHITE, q)
        rect(c, x - 34, 150, 22, 22, col, q, 5) if col != WHITE else line(c, x - 40, 161, x - 12, 161, WHITE, q, 5)
        x -= 66
    # the years in which more comes in, and those in which more goes out
    for i0, i1, s, l1, l2, mid in ((0, 10, ten, "more comes in", "than goes out", 6.4), (10, 25, aft, "more goes out", "than comes in", 19.4)):
        f = a * ap(t, s)
        x0, x1 = X(i0) + 6, X(i1) - 6
        u = io(P(t, s, s + 0.6))
        poly(c, [(x0, 240), (x0, 226), (lerp(x0, x1, u), 226)], WHITE, f, 3)
        line(c, x1, 226, x1, 240, WHITE, f * P(u, 0.95, 1), 3)
        txt(c, l1, X(mid), 274, "b", 36, WHITE, f, 0.5)
        txt(c, l2, X(mid), 310, "r", 28, SOFT, f, 0.5)
    f = a * ap(t, early)
    pipe(c, [(X(6.4) + 150, 280), (X(19.4) - 160, 280)], t, WHITE, f, 6, 0.45, 7)
    arrow(c, X(19.4) - 162, 280, X(19.4) - 150, 280, WHITE, f, 4)
    txt(c, "the early years pay for the later ones", (X(6.4) + X(19.4)) / 2, 326, "s", 28, WHITE, f, 0.5)
    # the premium and the risk it is paid for, by age
    f = a * ap(t, pre - 0.3)
    card(c, 276, 786, 622, 154, LINE, f, 16, INK)
    for x, s, col, title, v, form in (
        (300, pre, AMBER, "Premium, a month", [D["premium"]] * YEARS, gbp),
        (606, cla, PINK, "Chance of a claim", D["q"], "{:.2%}".format),
    ):
        g = a * ap(t, s)
        txt(c, title, x, 823, "s", 27, col, g)
        line(c, x, 908, x + 268, 908, MUTED, f, 1.5)
        pts = [(x + i / 24 * 268, 908 - u / max(v) * (66 if col == PINK else 44)) for i, u in enumerate(v)]
        poly(c, pts, col, g, 5, io(P(t, s, s + 1.2)))
        txt(c, f"{form(v[0])} at 40", x, 931, "s", 21, col, g)
        txt(c, f"{form(v[-1])} at 64", x + 268, 931, "s", 21, col, a * ap(t, s + 1.0), 1)
    txt(c, "×10", 612, 877, "b", 38, PINK, a * ap(t, T("ten times")))
    for y_ in (1, 5, 10, 15, 20, 25):
        txt(c, str(y_), X(y_ - 1) + BW / 2, 962, "r", 23, MUTED, q, 0.5)
    txt(c, "year", X0 - 14, 962, "r", 22, MUTED, q, 1)
    txt(c, "Expected amounts per year for one policy sold, undiscounted. £55 is a placeholder, not a market price, so this shows no profit or loss.", 96, 991, "r", 22, MUTED, q)


BEN, MORE = ([sum(d[k]) for k in ("main", "ap", "child")] for d in (D, D["trend"]))


def s_trend(c, t, a, t0):
    T = lambda w, d=0: at("trend", w, d)
    head(c, t, a, t0, "The results", "What if illness is found more often?")
    q = a * ap(t, t0 + 0.2)
    defs, two, fifth, guar, why, rev, uk = (
        T("and so do"),
        T("If the chance", 0.2),
        T("the insurer would"),
        T("The premium is", -0.1),
        T("That's why"),
        T("with a premium they can"),
        T("And uklib"),
    )
    # the chance of a diagnosis, by age
    X = lambda g: 180 + (g - 40) * 33.0
    Y = lambda v: 690 - v / 0.026 * 380
    txt(c, "The chance of a diagnosis, each year", 96, 256, "s", 30, WHITE, q)
    for v in (0, 0.01, 0.02):
        line(c, X(40), Y(v), X(64), Y(v), MUTED if v == 0 else LINE, q, 2 if v == 0 else 1.3)
        txt(c, f"{v:.0%}", X(40) - 14, Y(v) + 8, "r", 23, MUTED, q, 1)
    for g in range(40, 65, 5):
        txt(c, str(g), X(g), 724, "r", 23, MUTED, q, 0.5)
    txt(c, "age", X(64), 724, "r", 23, MUTED, q, 0.5)
    lo = [(X(40 + i), Y(v)) for i, v in enumerate(D["ci"])]
    e = io(P(t, two, two + 2.2))
    hi = [(X(40 + i), Y(lerp(v, w, e))) for i, (v, w) in enumerate(zip(D["ci"], D["trend"]["ci"]))]
    area(c, hi, lo, PINK, a * 0.3 * P(e, 0, 0.1))
    poly(c, hi, PINK, a * P(e, 0, 0.1), 5, 1, [14, 12])
    poly(c, lo, PINK, q, 6, io(P(t, t0 + 0.3, t0 + 1.6)))
    txt(c, f"{D['ci'][-1]:.1%}", X(64) + 14, Y(D["ci"][-1]) + 10, "b", 32, PINK, a * ap(t, t0 + 1.5))
    f = a * P(e, 0.8, 1)
    txt(c, f"{D['trend']['ci'][-1]:.1%}", X(64) + 14, Y(D["trend"]["ci"][-1]) + 10, "b", 32, PINK, f)
    txt(c, "what if it grew by 2% a year?", X(56.4), Y(0.0141), "s", 28, PINK, a * ap(t, two + 0.6), 1)
    # the definitions move, too
    f = a * ap(t, defs - 0.3)
    txt(c, "The industry’s model definitions", 96, 800, "s", 30, WHITE, f)
    line(c, 104, 838, 1000, 838, MUTED, f, 3)
    for i, (x, s, l) in enumerate(
        ((112, "1999", "first set"), (330, "2014", "reviewed"), (548, "2018", "early thyroid cancer|may be left out"), (806, "2022", "all kinds of|dementia come in"))
    ):
        g = a * ap(t, defs + i * 0.25)
        circ(c, x, 838, 9, WHITE, g)
        txt(c, s, x - 10, 880, "b", 30, WHITE, g)
        wrap(c, l.split("|"), x - 10, 914, "r", 24, SOFT, g, 0, 1.25)
    # what the insurer pays out
    f = a * ap(t, two)
    txt(c, "Benefits paid in 25 years, per policy sold", 1096, 256, "s", 30, WHITE, f)
    W_ = 560 / sum(MORE)
    for y, v, s, l, col in ((282, BEN, two + 0.2, "in the model", SOFT), (374, MORE, fifth, "with 2% more each year", PINK)):
        g = a * ap(t, s)
        e = io(P(t, s, s + 1.0))
        x = 1096
        for u, cc in zip(v, (BLUE, LIME, PURPLE)):
            rect(c, x, y, u * W_ * e - 1, 44, cc, g, 3)
            x += u * W_ * e
        txt(c, gbp(sum(v)), 1824, y + 36, "b", 38, WHITE, g, 1)
        txt(c, l, 1096, y + 74, "r", 25, col, g)
    x = 1096 + sum(BEN) * W_
    g = a * ap(t, fifth + 0.8)
    txt(c, "a fifth more", 1096 + sum(MORE) * W_, 448, "s", 27, WHITE, g, 1)
    line(c, x, 366, x, 426, WHITE, g, 3, [4, 8])
    # and what it can charge for that
    L = lambda y: 1470 + y * 12.6
    for y, s, n, l1, l2, tag in (
        (486, guar, "Guaranteed", "fixed for all 25 years", "the policy of this video", "Projection[1]"),
        (724, why, "Reviewable", "may change every", "five years", "Projection[3]"),
    ):
        f = a * ap(t, s)
        top = y == 486
        col = AMBER
        card(c, 1096, y, 728, 218, col, f, 18)
        txt(c, n, 1128, y + 52, "b", 38, WHITE, f)
        txt(c, l1, 1128, y + 96, "r", 26, SOFT, f if top else a * ap(t, rev))
        txt(c, l2, 1128, y + 130, "r", 26, SOFT, (f if top else a * ap(t, rev)) * (0 if top else 1))
        txt(c, tag, 1128, y + 188, "M", 26, TEAL, f if top else a * ap(t, uk))
        line(c, L(0), y + 168, L(25), y + 168, MUTED, f, 2)
        for g in (0, 5, 10, 15, 20, 25):
            txt(c, str(g), L(g), y + 196, "r", 21, MUTED, f, 0.5)
        if top:
            e = io(P(t, s + 0.2, s + 1.2))
            poly(c, [(L(0), y + 100), (L(25), y + 100)], AMBER, f, 7, e)
            txt(c, "£55", L(0), y + 82, "s", 27, AMBER, f)
            lock(c, L(25) - 18, y + 76, 30, AMBER, f)
        else:
            for k in range(5):
                e = io(P(t, rev + k * 0.3, rev + 0.4 + k * 0.3))
                poly(c, [(L(5 * k), y + 100), (L(5 * k + 5), y + 100)], AMBER, a * (1 if k == 0 else 0.55), 7, e if k else io(P(t, s + 0.2, s + 0.8)), None if k == 0 else [2, 14])
                if k:
                    g = a * ap(t, rev + k * 0.3)
                    arrow(c, L(5 * k), y + 92, L(5 * k), y + 50, WHITE, g, 4)
                    arrow(c, L(5 * k), y + 108, L(5 * k), y + 150, WHITE, g, 4)
    txt(c, "A what-if: uklib ships ci_trend = 0, and this is 0.02. Definitions: ABI Guide to Minimum Standards for Critical Illness Cover, 2022.", 96, 991, "r", 22, MUTED, a * ap(t, defs))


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
            ("CI_UK_S", "the model", "the model"),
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
    txt(c, "uklib/products/critical_illness", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "extra"), ("The model", "model", "repeat"), ("The results", "thousand", "trend")],
)
