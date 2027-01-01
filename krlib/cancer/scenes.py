"""Cancer Insurance explainer: the product, and the Cancer_KR_S model of krlib."""

import math

import numpy as np
import skia

from videokit import *

film = Film(__file__)
at = film.at

# ---------- data ----------
# Colours keep one meaning throughout: amber premium, bronze the money saved up for a policy, teal cover and the policies never
# diagnosed, pink a diagnosis and the policies that have had one, blue the lump sums, purple drug or radiation treatment, lime
# operations and hospital days, grey lapses, expenses and commission. The four groups of cancer are four shades of blue, the
# lighter the more they pay. A small square is always worth ₩1,000,000.
D = film.data  # model point 1: male 40, ₩45,000 a month; one value per policy month
N = D["n"]
G1, G2, G3, G4 = (186, 214, 254), BLUE, (66, 120, 214), (58, 92, 160)
SAVED = (202, 138, 60)
GROUPS = (  # as the narrator counts them: colour, ₩ million, share of the sum insured
    (G1, 60, "200%"),
    (G2, 30, "100%"),
    (G3, 18, "60%"),
    (G4, 6, "20%"),
)
won = lambda v, d=0: f"{'−' if v < 0 else ''}₩{abs(v):,.{d}f}"


def tower(c, x, y, n, p, col, a=1.0, q=1.0, cols=6, sw=0):
    """n squares in rows of `cols`, p apart, from the corner (x, y) up; q from 0 to 1 piles them up"""
    if a < 0.004 or q <= 0:
        return
    s = p * 0.86
    for i in range(n):
        r, k = divmod(i, cols)
        e = out(clamp((q * 1.35 - i / max(1, n - 1)) / 0.35))
        if e > 0:
            m, v = x + k * p + s / 2, y - r * p - s / 2
            rect(c, m - s * e / 2, v - s * e / 2, s * e, s * e, col, a, p * 0.14, sw)


def cross(c, x, y, s, col, a=1.0, p=1.0, w=5):
    poly(c, [(x - s, y - s), (x + s, y + s)], col, a, w, clamp(p * 2))
    poly(c, [(x + s, y - s), (x - s, y + s)], col, a, w, clamp(p * 2 - 1))


def person(c, x, y, s, col, a=1.0):
    """a head and shoulders, s = shoulder width, (x, y) = middle of the figure"""
    if a < 0.004:
        return
    circ(c, x, y - 0.42 * s, 0.27 * s, col, a)
    p = skia.Path()
    p.moveTo(x - 0.5 * s, y + 0.62 * s)
    p.lineTo(x - 0.5 * s, y + 0.4 * s)
    p.cubicTo(x - 0.5 * s, y - 0.2 * s, x + 0.5 * s, y - 0.2 * s, x + 0.5 * s, y + 0.4 * s)
    p.lineTo(x + 0.5 * s, y + 0.62 * s)
    p.close()
    c.drawPath(p, pt(col, a))


def part(c, x, y, s, col, a, f):
    """a person, the first f of the width in colour"""
    if a < 0.004 or f <= 0:
        return
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x - s / 2, y - s, s * f, 2 * s))
    person(c, x, y, s, col, a)
    c.restore()


def shape(d, mirror=False):
    """a path from (command, points...), optionally mirrored at x = 0"""
    p, k = skia.Path(), -1 if mirror else 1
    for f, *v in d:
        v = [k * z if i % 2 == 0 else z for i, z in enumerate(v)]
        dict(M=p.moveTo, L=p.lineTo, C=p.cubicTo)[f](*v)
    return p


# ---------- scenes: fn(c, t, a, t0), t in seconds of the video, t0 = start of the scene ----------
SKY = ("leukemia", "stomach", "colon", "thyroid")


def skyline(c, x0, y0, p, a, q, z=30):
    """what a cancer of each group pays, in squares of ₩1,000,000; the thumbnail draws it too"""
    for i, ((col, n, _), s) in enumerate(zip(GROUPS, SKY)):
        x = x0 + i * 7 * p
        tower(c, x, y0, n, p, col, a, q[i])
        f = a * P(q[i], 0.5, 1)
        txt(c, s, x + 2.93 * p, y0 - (n // 6) * p - 0.6 * z, "s", z, WHITE, f, 0.5)
        txt(c, f"₩{n} million", x + 2.93 * p, y0 + 1.75 * z, "b", z, mix(col, WHITE, 0.35) if i > 1 else col, f, 0.5)
    line(c, x0 - 8, y0 + 7, x0 + 26.9 * p + 8, y0 + 7, SOFT, a * 0.9, 3)


def s_title(c, t, a, t0):
    T = lambda w, d=0: at("title", w, d)
    pays, kind = T("how much it pays"), T("depends on")
    q = [P(t, s, s + 1.1) for s in (pays - 0.1, pays + 0.35, kind + 0.1, kind + 0.55)]
    skyline(c, 1052, 760, 29.2, a * ap(t, 0.3, 0.8), q, 27)
    v = ap(t, 0.3, 0.8)
    txt(c, "South Korea", 104, 282 + 24 * (1 - v), "s", 46, AMBER, a * v)
    for i, s in enumerate(("Cancer", "Insurance")):
        v = ap(t, 0.4 + i * 0.12, 0.8)
        txt(c, s, 94, 462 + i * 182 + 30 * (1 - v), "b", 180, WHITE, a * v)
    v = ap(t, T("Here is"))
    txt(c, "How it works, and how lifelib models it", 104, 748 + 20 * (1 - v), "r", 46, TEAL, a * v)
    v = ap(t, T("how lifelib"))
    txt(c, "krlib · Cancer_KR_S", 104, 826 + 20 * (1 - v), "m", 32, MUTED, a * v)


# ---------- the body: outlines relative to the middle of the figure ----------
_half = [
    ("C", 34, 412, 100, 408, 134, 432),
    ("C", 164, 446, 170, 480, 172, 520),
    ("C", 176, 600, 190, 690, 192, 760),
    ("C", 196, 800, 188, 824, 176, 824),
    ("C", 164, 824, 160, 800, 158, 764),
    ("C", 152, 690, 138, 610, 128, 548),
    ("C", 122, 600, 112, 660, 114, 712),
    ("C", 116, 770, 132, 810, 131, 870),
    ("C", 130, 920, 126, 950, 122, 988),
    ("L", 13, 988),
    ("C", 12, 950, 8, 924, 0, 914),
]
BODY = [shape([("M", 0, 340), ("L", 25, 346), ("L", 26, 382)] + _half, m) for m in (False, True)]
LUNG = [
    ("M", 12, 452),
    ("C", 30, 428, 68, 456, 75, 556),
    ("C", 78, 590, 62, 592, 36, 574),
    ("C", 20, 564, 13, 540, 12, 452),
]
LIVER = [("M", -94, 616), ("C", -60, 590, 8, 594, 32, 610), ("C", 8, 642, -20, 650, -50, 678), ("C", -82, 694, -102, 662, -94, 616)]
STOMACH = [
    ("M", 42, 598),
    ("C", 82, 594, 96, 642, 76, 678),
    ("C", 58, 708, 20, 710, 4, 694),
    ("C", 28, 688, 46, 668, 44, 642),
    ("C", 42, 622, 30, 606, 42, 598),
]
COLON = [
    ("M", -62, 832),
    ("C", -66, 800, -70, 740, -58, 732),
    ("C", -40, 722, 44, 742, 58, 730),
    ("C", 72, 738, 66, 796, 58, 812),
    ("C", 44, 838, 8, 830, 4, 872),
]
DROP = [("M", 164, 566), ("C", 168, 582, 181, 590, 181, 604), ("C", 181, 628, 147, 628, 147, 604), ("C", 147, 590, 160, 582, 164, 566)]


def body(c, x, a, lit):
    """a figure with its organs; lit = {organ: 0 to 1}, and an organ has the colour of its group"""
    if a < 0.004:
        return
    c.save()
    c.translate(x, 0)
    skin = mix(PANEL, SOFT, 0.17)
    for m in BODY:
        c.drawPath(m, pt(skin, a))
    c.drawOval(skia.Rect.MakeLTRB(-55, 226, 55, 360), pt(skin, a))
    off = mix(PANEL, SOFT, 0.33)
    col = lambda k, g: mix(off, GROUPS[g][0], lit.get(k, 0))
    edge = pt(skin, a, 4)
    # group 2
    line(c, 0, 408, 0, 452, off, a, 8)
    for m in (False, True):
        c.drawPath(shape(LUNG, m), pt(col("lung", 1), a))
    for k, d in (("liver", LIVER), ("stomach", STOMACH)):
        c.drawPath(shape(d), pt(col(k, 1), a))
        c.drawPath(shape(d), edge)
    # group 1
    b = col("brain", 0)
    for u, v, r in ((-27, 276, 19), (-14, 260, 21), (10, 257, 22), (29, 270, 20), (26, 286, 15), (4, 282, 23), (-16, 286, 16)):
        circ(c, u, v, r, b, a)
    line(c, 15, 300, 19, 322, b, a, 11)
    for d in (
        [("M", -32, 268), ("C", -20, 260, -18, 276, -6, 268)],
        [("M", -4, 250), ("C", 4, 262, 14, 246, 18, 260)],
        [("M", 2, 284), ("C", 10, 270, 22, 290, 36, 274)],
        [("M", -26, 288), ("C", -16, 278, -8, 296, 4, 296)],
    ):
        c.drawPath(shape(d), pt(skin, a, 3.4, True))
    b = col("bone", 0)
    line(c, -152, 512, -164, 642, b, a, 13)
    for u, v in ((-159, 503), (-146, 502), (-171, 651), (-158, 653)):
        circ(c, u, v, 9.5, b, a)
    c.drawPath(shape(DROP), pt(col("blood", 0), a))
    # group 3
    c.drawPath(shape(COLON), pt(col("colon", 2), a, 21, True))
    circ(c, 46, 546, 21, skin, a)
    circ(c, 46, 546, 17, col("breast", 2), a)
    circ(c, 46, 546, 5, skin, a)
    circ(c, 0, 896, 13, skin, a)
    circ(c, 0, 896, 10.5, col("prostate", 2), a)
    # group 4
    b = col("thyroid", 3)
    for s in (-1, 1):
        c.save()
        c.translate(s * 12, 388)
        c.rotate(-s * 14)
        c.drawOval(skia.Rect.MakeLTRB(-9, -17, 9, 17), pt(mix(b, WHITE, 0.0), a))
        c.restore()
    rect(c, -12, 387, 24, 9, b, a, 4)
    c.restore()


LABEL = {  # organ: side, height of the text, and the point on the body
    "brain": ("brain", 1, 272, 44, 274),
    "blood": ("leukemia", 1, 604, 184, 600),
    "bone": ("bone", -1, 586, -170, 582),
    "lung": ("lung", 1, 462, 52, 480),
    "liver": ("liver", -1, 706, -92, 664),
    "stomach": ("stomach", 1, 690, 84, 660),
    "colon": ("colon", 1, 776, 74, 768),
    "breast": ("breast", 1, 534, 66, 544),
    "prostate": ("prostate", 1, 900, 14, 896),
    "thyroid": ("thyroid", 1, 392, 24, 388),
}
COUNT_IN = (  # when each group is named, and its organs
    ("Leukemia, brain", ("blood", "brain", "bone")),
    ("Most others", ("stomach", "lung", "liver")),
    ("Colon, breast", ("colon", "breast", "prostate")),
    ("And thyroid", ("thyroid",)),
)
NAMED = dict(blood="Leukemia", brain="brain and", bone="bone cancer", stomach="stomach", lung="or lung", liver="or lung")
NAMED |= dict(colon="Colon", breast="breast", prostate="prostate", thyroid="thyroid")


def s_product(c, t, a, t0):
    T = lambda w, d=0: at("product", w, d)
    head(c, t, a, t0, "What it is", "Four groups of cancer")
    # the policy: what is paid, and for how long it is covered
    X = lambda y: 860 + (y - 40) * 16.07
    hun, pays, stop, back, fixed, sort = T("until he's"), T("He pays"), T("and if he stops"), T("he gets nothing"), T("It pays fixed"), T("it sorts")
    gone = P(t, stop + 0.2, stop + 0.9) * (1 - P(t, fixed - 0.2, fixed + 0.3))
    f = a * ap(t, t0 + 0.4)
    txt(c, "A man of 40", 860, 132, "s", 34, WHITE, f)
    txt(c, "sum insured ₩30 million (100%)", 1824, 132, "r", 27, SOFT, f, 1)
    e = io(P(t, t0 + 0.5, hun + 0.4))
    cut = X(51)
    for x0, x1, k in ((X(40), cut, 0), (cut, X(100), 1)):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(x0, 160, x1, 212))
        rect(c, X(40), 166, (X(100) - X(40)) * e, 40, TEAL, a * (1 - 0.82 * gone * k), 6)
        c.restore()
    txt(c, "covered until 100", X(40) + 16, 195, "s", 27, INK, a * P(e, 0.3, 0.6))
    for i in range(20):
        s = pays + 0.1 + i * 0.075
        v = out(P(t, s, s + 0.4))
        k = gone if i >= 11 else 0
        rect(c, X(40 + i), 214 + 20 * (1 - v), 16.07 - 2.4, 40 * v, AMBER, a * v * (1 - 0.82 * k), 4)
    f = a * ap(t, pays + 0.3)
    txt(
        c,
        "₩45,000 a month for 20 years",
        X(60) + 18,
        244,
        "s",
        30,
        AMBER,
        f * (1 - P(t, back - 0.2, back)) + f * P(t, fixed, fixed + 0.3) * P(t, back, back + 0.1),
    )
    f = a * ap(t, back - 0.05) * (1 - P(t, fixed - 0.2, fixed + 0.1))
    txt(c, "stops early: nothing back", X(60) + 18, 244, "s", 30, WHITE, f)
    for y in (40, 60, 80, 100):
        txt(c, str(y), X(y), 288, "r", 23, MUTED, a * ap(t, t0 + 0.5), {40: 0, 100: 1}.get(y, 0.5))
    # the body, and what each group pays
    lit = {k: ap(t, T(w, -0.1), 0.4) for k, w in NAMED.items()}
    q = a * ap(t, t0 + 0.3)
    body(c, 372, q, lit)
    for k, (s, side, y, u, v) in LABEL.items():
        g = next(i for i, (_, o) in enumerate(COUNT_IN) if k in o)
        f = a * lit[k]
        x = 372 + side * 206
        line(c, x - side * 6, y - 8, 372 + u, v, mix(GROUPS[g][0], WHITE, 0.3), f * 0.8, 2)
        txt(c, s, x, y, "s", 25, WHITE, f, 0 if side > 0 else 1)
    f = a * ap(t, fixed) * (1 - P(t, sort - 0.1, sort + 0.2))
    lock(c, 1180, 560, 64, SOFT, f)
    txt(c, "fixed amounts", 1270, 548, "b", 54, WHITE, f)
    txt(c, "whatever the treatment costs", 1270, 592, "r", 30, SOFT, f * ap(t, T("whatever")))
    p, base = 34, 774
    for i, ((cue, _), (col, n, pc), l) in enumerate(
        zip(
            COUNT_IN,
            GROUPS,
            (
                ("leukemia, brain,", "bone"),
                ("stomach, lung, liver", "and most others"),
                ("colon, breast, prostate,", "cervix, uterus, ovary"),
                ("thyroid, most skin,", "in situ, borderline"),
            ),
        )
    ):
        x = 716 + i * 280
        s = T(cue)
        say = T(("sixty million", "pay thirty", "eighteen", "just six")[i], -0.05)
        f = a * ap(t, sort + 0.1 + i * 0.2)
        g = f * lerp(0.55, 1, P(t, s, s + 0.3))
        for r in range(10):  # the empty places
            for k in range(6):
                rect(c, x + k * p, base - r * p - 29.2, 29.2, 29.2, DIM, f * 0.22, 5)
        txt(c, f"Group {i + 1}", x, 414, "b", 34, WHITE, g)
        tower(c, x, base, n, p, col, a, P(t, say - 0.4, say + (0.8 if i < 3 else 0.2)))
        line(c, x - 4, base + 7, x + 203, base + 7, SOFT, g * 0.8, 3)
        h = a * ap(t, say)
        txt(c, f"₩{n} million", x, base + 60, "b", 42, WHITE, h)
        txt(c, pc, x, base + 95, "s", 25, SOFT, h)
        wrap(c, l, x, base + 136, "r", 23, WHITE, g * ap(t, s))
    f = a * ap(t, sort + 0.3)
    rect(c, 716, 964, 20, 20, SOFT, f, 4)
    txt(c, "= ₩1,000,000. Each group pays once, and in group 4, each kind of cancer pays once.", 746, 982, "r", 23, MUTED, f)


SITES = (  # new cancers in 2024, and the share that is alive after five years, against everyone of the same age and sex
    ("Thyroid", 34046, 3),
    ("Lung", 31833, 1),
    ("Colon and rectum", 31283, 2),
    ("Breast", 31052, 2),
    ("Stomach", 27137, 1),
    ("Prostate", 22350, 2),
    ("Liver", 14059, 1),
)
ALL = 281760
ALIVE = (("Thyroid", 100.1, 3), ("Prostate", 97.7, 2), ("Breast", 94.9, 2), ("Stomach", 78.9, 1), ("Lung", 44.0, 1), ("Liver", 40.4, 1))


def s_why(c, t, a, t0):
    T = lambda w, d=0: at("why", w, d)
    head(c, t, a, t0, "What it is", "Why so little for the thyroid?")
    q = a * ap(t, t0 + 0.2)
    most, one, five, alive = T("It's the cancer"), T("about one in eight"), T("And five years"), T("as likely to be")
    card(c, 96, 222, 840, 692, LINE, q, 20)
    txt(c, "New cancers in Korea, 2024", 132, 280, "s", 34, WHITE, q)
    K = 440 / SITES[0][1]
    for i, (n, v, g) in enumerate(SITES):
        y = 318 + i * 62
        hot = P(t, most, most + 0.4)
        e = out(P(t, t0 + 0.4 + i * 0.07, t0 + 1.2 + i * 0.07))
        txt(c, n, 364, y + 30, "s", 27, mix(SOFT, WHITE, hot if i == 0 else 0), q, 1)
        rect(c, 384, y, v * K * e, 42, GROUPS[g][0], a, 6)
        if i == 0:
            rect(c, 384, y, v * K, 42, WHITE, a * hot, 6, 3)
        txt(c, f"{v / ALL:.1%}", 384 + v * K + 16, y + 30, "s", 27, mix(SOFT, WHITE, hot if i == 0 else 0), a * ap(t, t0 + 0.9 + i * 0.07))
    line(c, 383, 312, 383, 318 + 6 * 62 + 48, MUTED, q, 2)
    f = a * ap(t, one - 0.1)
    for j in range(8):
        e = ap(t, one - 0.1 + j * 0.06, 0.3)
        person(c, 166 + j * 62, 846, 48, mix(PANEL, SOFT, 0.27) if j else WHITE, a * e)
    txt(c, "one in eight", 682, 862, "b", 42, WHITE, f)
    card(c, 976, 222, 848, 692, LINE, q * lerp(0.5, 1, P(t, five - 0.2, five + 0.3)), 20)
    f = a * ap(t, five - 0.1)
    txt(c, "Alive after five years", 1012, 280, "s", 34, WHITE, f)
    txt(c, "compared with everyone of the same age and sex", 1012, 320, "r", 26, SOFT, f)
    X = lambda v: 1160 + v * 5.3
    line(c, X(100), 356, X(100), 850, WHITE, f * 0.9, 2.5)
    txt(c, "100%: the same", X(100) - 14, 886, "s", 26, WHITE, a * ap(t, alive), 1)
    for i, (n, v, g) in enumerate(ALIVE):
        y = 366 + i * 82
        s = five + 0.2 + i * 0.16
        e = io(P(t, s, s + 0.9))
        txt(c, n, 1144, y + 38, "s", 27, WHITE if i == 0 else SOFT, f, 1)
        rect(c, X(0), y, v * 5.3 * e, 54, GROUPS[g][0], a, 6)
        if i == 0:
            rect(c, X(0), y, v * 5.3, 54, WHITE, a * ap(t, alive), 6, 3)
        txt(c, f"{v:.1f}%", X(v) + 14 if v < 90 else X(v) - 16, y + 38, "s", 28, WHITE, a * P(e, 0.7, 1), 0 if v < 90 else 1)
    # what the colours say
    x = 96
    txt(c, "The policy pays", x, 954, "r", 25, SOFT, q)
    x += tw("The policy pays", "r", 25) + 26
    for col, n, _ in GROUPS[1:]:
        rect(c, x, 934, 24, 24, col, q, 5)
        s = f"₩{n} million"
        txt(c, s, x + 34, 954, "s", 25, WHITE, q)
        x += 34 + tw(s, "s", 25) + 34
    txt(
        c,
        "Source: national cancer statistics, Ministry of Health and Welfare and National Cancer Center, Korea (December 2026). Survival: diagnosed 2020 to 2024.",
        96,
        991,
        "r",
        21,
        MUTED,
        q,
    )


def s_start(c, t, a, t0):
    """what a diagnosis pays, by when it comes: a terrace for each group"""
    T = lambda w, d=0: at("start", w, d)
    head(c, t, a, t0, "How it works", "The first year")
    last, others, ninety, before, void, back, year, half = (
        T("The last group"),
        T("The others have"),
        T("ninety days"),
        T("A diagnosis before"),
        T("void", -0.1),
        T("and the premiums"),
        T("And in the first"),
        T("pays only half", 0.1),
    )
    q = a * ap(t, t0 + 0.2)
    X0, X1, Y0, K = 262, 1640, 800, 8.6
    X = lambda m: X0 + m * 91.8
    txt(c, "What a diagnosis pays, by when it comes", 1824, 174, "r", 30, SOFT, q, 1)
    for v in (0, 20, 40, 60):
        line(c, X0, Y0 - v * K, X1, Y0 - v * K, LINE if v else MUTED, q, 1.5 if v else 2.5)
        txt(c, f"₩{v} million" if v else "₩0", X0 - 18, Y0 - v * K + 9, "r", 24, MUTED, q, 1)
    h = io(P(t, half, half + 0.9))  # the first year is cut to one half
    dim = P(t, void, void + 0.35) * (1 - P(t, year - 0.3, year + 0.3))
    for i, (col, n, _) in enumerate(GROUPS):
        m0 = 0 if i == 3 else 3
        s = last if i == 3 else others + 0.5 + (2 - i) * 0.25
        e = out(P(t, s, s + 0.8))
        k = 1 - 0.86 * dim if i < 3 else 1
        for x0, x1, v in ((X(m0), X(12), n * lerp(1, 0.5, h)), (X(12), X1, n)):
            rect(c, x0, Y0 - v * K * e, x1 - x0 + (0.5 if x0 < X(12) else 0), v * K * e, mix(INK, col, 0.86), a * k)
            rect(c, x0, Y0 - v * K * e, x1 - x0 + (0.5 if x0 < X(12) else 0), 4, col, a * k * P(e, 0, 0.1))
        f = a * P(e, 0.5, 1) * k
        y = Y0 - n * K
        txt(c, f"Group {i + 1}", X1 + 16, y + (28 if i < 3 else 20), "s", 27, WHITE, f)
        txt(c, f"₩{n} million", X1 + 16, y + (60 if i < 3 else 50), "r", 25, SOFT, f)
    # the wait, of three groups
    f = a * ap(t, others - 0.1)
    hatch(c, X(0) + 2, Y0 - 60 * K, X(3) - X(0) - 4, (60 - 6 * (1 - 0.5 * h)) * K - 3, MUTED, f * lerp(1, 0.75, h))
    txt(c, "90 days", X(1.5), Y0 - 46 * K, "b", 56, WHITE, a * ap(t, ninety - 0.1), 0.5)
    txt(c, "groups 1 to 3", X(1.5), Y0 - 41.4 * K, "r", 28, SOFT, a * ap(t, ninety - 0.1), 0.5)
    txt(c, "not covered yet", X(1.5), Y0 - 37.6 * K, "r", 28, SOFT, a * ap(t, ninety - 0.1), 0.5)
    txt(c, "Group 4 is covered from day one", X(0) + 16, Y0 - 9 * K + 10, "s", 26, WHITE, a * ap(t, last + 0.3) * (1 - P(t, others - 0.3, others)))
    # the months, and the premiums of the first of them
    for m in range(16):
        f = q * (1 if m % 3 == 0 else 0.5)
        line(c, X(m), Y0, X(m), Y0 + (12 if m % 3 == 0 else 7), MUTED, f, 2)
    for m, s in ((0, "day one"), (3, "91st day"), (12, "one year")):
        txt(c, s, X(m), Y0 + 42, "s" if m in (3, 12) else "r", 26, SOFT, q, 0.5 if m else 0)
    txt(c, "months", X1, Y0 + 42, "r", 24, MUTED, q, 1)
    f = a * ap(t, t0 + 0.5)
    txt(c, "Premiums", X0 - 18, Y0 + 104, "s", 26, SOFT, f, 1)
    r = io(P(t, back + 0.1, back + 1.0)) * (1 - P(t, year - 0.3, year + 0.2))
    for m in range(15):
        u, hit = X(m) + 4, m < 3
        rect(c, u, Y0 + 72, 83.8, 46, AMBER, f * (1 - 0.55 * P(t, void, void + 0.4) * (1 - P(t, year - 0.3, year + 0.2)) * (m > 2)), 8)
        if hit:  # the share for groups 1 to 3 goes back
            rect(c, u + 2, Y0 + 74, 79.8, 30, INK, f * r, 6)
    # a diagnosis too early
    f = a * ap(t, before) * (1 - P(t, year - 0.3, year + 0.2))
    x = X(2.74)
    line(c, x, Y0 - 62 * K, x, Y0 - 2, PINK, f, 4)
    circ(c, x, Y0 - 62 * K, 12, PINK, f)
    txt(c, "diagnosed too early", x + 24, Y0 - 62 * K + 10, "s", 28, PINK, f)
    e = P(t, void, void + 0.22)
    f = a * P(e, 0, 0.5) * (1 - P(t, year - 0.3, year + 0.1))
    if f > 0.004:
        c.save()
        c.translate(X(8.4), Y0 - 34 * K)
        c.rotate(-8)
        k = lerp(1.7, 1, out(e))
        c.scale(k, k)
        rect(c, -235, -98, 470, 196, INK, f * 0.85, 22)
        rect(c, -235, -98, 470, 196, RED, f, 22, 9)
        txt(c, "VOID", 0, 55, "b", 154, RED, f, 0.5)
        c.restore()
        txt(c, "groups 1 to 3", X(8.4), Y0 - 15 * K, "s", 32, SOFT, f * ap(t, void + 0.3), 0.5)
    f = a * r
    arrow(c, X(3) - 6, Y0 + 140, X(0) + 4, Y0 + 140, AMBER, f, 4, r)
    txt(c, "The premiums for groups 1 to 3 are paid back. Group 4 goes on.", X(3) + 16, Y0 + 150, "s", 27, AMBER, f)
    # the first year
    f = a * ap(t, year + 0.1)
    line(c, X(0), Y0 - 62.5 * K, X(12), Y0 - 62.5 * K, WHITE, f, 3)
    for m in (0, 12):
        line(c, X(m), Y0 - 62.5 * K - 9, X(m), Y0 - 62.5 * K + 9, WHITE, f, 3)
    txt(c, "the first year: one half", X(6), Y0 - 64.3 * K, "s", 32, WHITE, a * ap(t, half), 0.5)
    txt(c, "in full", X(13.5), Y0 - 64.3 * K, "s", 32, WHITE, a * ap(t, half + 0.5), 0.5)


def s_claim(c, t, a, t0):
    """a diagnosis at 54, and the rest of the policyholder's life"""
    T = lambda w, d=0: at("claim", w, d)
    head(c, t, a, t0, "How it works", "The first diagnosis")
    q = a * ap(t, t0 + 0.2)
    diag, pays, first2, ends, goes = T("a diagnosis"), T("It pays", 0.1), T("in the first two"), T("it ends"), T("The cover goes")
    X = lambda y: 262 + (y - 40) * 26.03
    xd = X(54)
    # the lanes of the cover and the premiums
    for s, y in (("Cover", 796), ("Premiums", 852)):
        txt(c, s, 244, y, "s", 27, SOFT, q, 1)
    beat = math.sin(math.pi * P(t, goes, goes + 0.9))
    rect(c, X(40), 766, X(100) - X(40), 42, TEAL, q, 7)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(xd, 760, 1830, 812))
    rect(c, X(40), 766, X(100) - X(40), 42, mix(TEAL, WHITE, 0.55), a * beat, 7)
    c.restore()
    txt(c, "still covered, until 100", xd + 24, 796, "s", 28, INK, a * ap(t, goes))
    for i in range(20):
        off = P(t, ends + 0.1 + (i - 14) * 0.08, ends + 0.5 + (i - 14) * 0.08) if i >= 14 else 0
        rect(c, X(40 + i), 822, 23.6, 42, AMBER, q * (1 - off), 5)
        rect(c, X(40 + i) + 1, 823, 21.6, 40, DIM, q * off, 5, 2)
    txt(c, "no more premiums", X(60) + 20, 853, "s", 29, AMBER, a * ap(t, ends + 0.5))
    line(c, X(40), 882, X(100), 882, MUTED, q, 2)
    for y in range(40, 101, 10):
        line(c, X(y), 882, X(y), 892, MUTED, q, 2)
        txt(c, str(y), X(y), 924, "r", 25, MUTED, q, {40: 0, 100: 1}.get(y, 0.5))
    txt(c, "age", 244, 924, "r", 25, MUTED, q, 1)
    # the two things
    for i, (s, l, cue, l2) in enumerate(
        (("It pays", "once for each group", pays, pays + 0.3), ("It ends the premiums", "in groups 1 and 2 only", ends, first2))
    ):
        y = 356 + i * 168
        f = a * ap(t, T("does two", i * 0.25))
        h = P(t, cue, cue + 0.3)
        circ(c, 130, y - 15, 32, mix(DIM, (BLUE, AMBER)[i], h), f)
        txt(c, str(i + 1), 130, y - 2, "b", 36, mix(WHITE, INK, h), f, 0.5)
        txt(c, s, 184, y, "b", 40, WHITE, f * lerp(0, 1, ap(t, min(cue, l2))))
        txt(c, l, 184, y + 42, "r", 27, SOFT, a * ap(t, l2))
    # the diagnosis
    f = a * ap(t, diag)
    line(c, xd, 258, xd, 258 + 612 * out(P(t, diag, diag + 0.6)), PINK, f, 4)
    circ(c, xd, 252, 13, PINK, f)
    txt(c, "stomach cancer, at 54", xd + 28, 262, "s", 31, PINK, f)
    # what it pays, in squares of ₩1,000,000
    p, base = 36, 604
    drug, once, op, day = T("The first chemo", 0.1), T("won, once", 0.3), T("Every operation", 0.1), T("so does every day", 0.3)
    for x, cue, l1, l2, amount, note, col in (
        (676, pays, "Lump sum,", "group 2", "₩30 million", "once", G2),
        (940, drug, "First chemotherapy", "or radiotherapy", "₩10 million", "once", PURPLE),
        (1248, op, "Every", "operation", "₩5 million", "open, others ₩1 million", LIME),
        (1562, day, "Every day in", "the hospital", "₩50,000", "up to 180 days a stay", LIME),
    ):
        f = a * ap(t, cue)
        txt(c, l1, x, 346, "s", 29, WHITE, f)
        txt(c, l2, x, 382, "s", 29, WHITE, f)
        line(c, x - 4, base + 8, x + 218, base + 8, SOFT, f * 0.7, 2.5)
        txt(c, amount, x, base + 62, "b", 42, WHITE, f)
        txt(c, note, x, base + 99, "r", 25, SOFT, f * (ap(t, once) if note == "once" and col == PURPLE else 1))
    tower(c, 676, base, 30, p, G2, a, P(t, pays, pays + 1.0))
    tower(c, 940, base, 10, p, PURPLE, a, P(t, drug + 0.1, drug + 0.9))
    tower(c, 1248, base, 5, p, LIME, a, P(t, op + 0.1, op + 0.6), 5)
    for i in range(20):  # twenty hospital days make up a square
        s = day + 0.1 + i * 0.05
        e = out(P(t, s, s + 0.25))
        rect(c, 1562 + i % 5 * 20, base - 77 + i // 5 * 20, 17 * e, 17 * e, LIME, a * e, 3)
    f = a * ap(t, day + 0.9)
    arrow(c, 1672, base - 38, 1722, base - 38, SOFT, f, 3)
    tower(c, 1740, base - 22, 1, p, LIME, f)
    txt(c, "20 days", 1562, base - 92, "r", 24, SOFT, f)
    rect(c, 96, 965, 20, 20, SOFT, q, 4)
    txt(
        c,
        "= ₩1,000,000. The age, the cancer and the care are an illustration. In the last group, a diagnosis pays and changes nothing else.",
        126,
        983,
        "r",
        23,
        MUTED,
        q,
    )


AGES = (30, 40, 50, 60, 70, 80)
PINK2 = (255, 214, 232)


def s_risk(c, t, a, t0):
    T = lambda w, d=0: at("risk", w, d)
    head(c, t, a, t0, "How it works", "How likely is a claim?")
    q = a * ap(t, t0 + 0.2)
    men, women, at40, at80 = T("more than two men"), T("more than one woman"), T("At forty"), T("By eighty")
    card(c, 96, 222, 560, 714, LINE, q, 20)
    txt(c, "Cancer at some point in life", 132, 280, "s", 34, WHITE, q)
    for i, (n, l, k, v, s, col) in enumerate(
        (("Men", "more than two in five", 5, 0.432, men, PINK), ("Women", "more than one in three", 3, 0.370, women, PINK2))
    ):
        y = 352 + i * 282
        txt(c, n, 132, y, "s", 32, SOFT, q)
        txt(c, f"{v:.1%}", 620, y + 10, "b", 66, col, a * ap(t, s + 0.5), 1)
        for j in range(k):
            x = 176 + j * 92
            person(c, x, y + 92, 78, mix(PANEL, SOFT, 0.24), q)
            e = P(t, s + j * 0.16, s + 0.35 + j * 0.16)
            part(c, x, y + 92, 78, col, a * (e > 0), clamp(v * k - j) * e)
        txt(c, l, 132, y + 190, "r", 29, SOFT, a * ap(t, s + 0.3))
    txt(c, "over a life of average length, 2024", 132, 906, "r", 25, MUTED, q)
    # the chance of a diagnosis by age
    X = lambda y: 780 + (y - 30) * 18.3
    K = 620 / 3000
    Y = lambda v: 890 - v * 1e5 * K
    txt(c, "Chance of a diagnosis in a year, per 100,000", 1824, 174, "r", 30, SOFT, q, 1)
    for v in (0, 1000, 2000, 3000):
        line(c, X(30), 890 - v * K, X(80), 890 - v * K, LINE if v else MUTED, q, 1.5 if v else 2.5)
        txt(c, f"{v:,}", X(30) - 16, 890 - v * K + 8, "r", 24, MUTED, q, 1)
    for y in AGES:
        txt(c, str(y), X(y), 926, "r", 25, MUTED, q, 0.5)
    txt(c, "age", X(80) + 46, 926, "r", 25, MUTED, q)
    go = P(t, t0 + 0.5, t0 + 3.2)

    def rate(sex, y):  # between the published ages as in the model
        u, v = D["inc"][sex][str(y // 10 * 10)], D["inc"][sex][str(y // 10 * 10 + 10)]
        return u * (v / u) ** (y % 10 / 10)

    for sex, col in (("F", PINK2), ("M", PINK)):
        poly(c, [(X(y), Y(rate(sex, y))) for y in range(30, 81)], col, q, 5, go)
        for y in AGES:
            circ(c, X(y), Y(D["inc"][sex][str(y)]), 7, col, a * P(go, (y - 30) / 50 - 0.01, (y - 30) / 50 + 0.02))
    txt(c, "Men", X(80) + 22, Y(D["inc"]["M"]["80"]) + 10, "s", 28, PINK, a * P(go, 0.95, 1))
    txt(c, "Women", X(80) + 22, Y(D["inc"]["F"]["80"]) + 10, "s", 28, PINK2, a * P(go, 0.95, 1))
    for x, age, s, hi, lo in ((804, "40", at40, "F", "M"), (1128, "80", at80, "M", "F")):
        f = a * ap(t, s)
        card(c, x, 262, 306, 306, mix(LINE, PINK, 0.6), f, 18)
        txt(c, f"At {age}", x + 28, 314, "s", 32, WHITE, f)
        r = D["inc"][hi][age] / D["inc"][lo][age]
        txt(c, f"{r:.1f}×", x + 280, 320, "b", 50, WHITE, a * ap(t, s + 1.0), 1)
        top = D["inc"][hi][age]
        for j, sx in enumerate((hi, lo)):
            v = D["inc"][sx][age]
            e = io(P(t, s + 0.3 + j * 0.3, s + 1.0 + j * 0.3))
            y = 352 + j * 102
            txt(c, "Women" if sx == "F" else "Men", x + 28, y + 24, "s", 27, SOFT, f)
            txt(c, f"{v * 1e5:,.0f}", x + 280, y + 26, "b", 34, WHITE, a * P(e, 0.5, 1), 1)
            rect(c, x + 28, y + 40, 252 * v / top * e, 30, PINK2 if sx == "F" else PINK, a, 6)
        u = X(int(age))
        for sx in "MF":
            circ(c, u, Y(D["inc"][sx][age]), 15, WHITE, f, 3)
    txt(
        c,
        "Lifetime risk: national cancer statistics, Ministry of Health and Welfare and National Cancer Center, Korea (December 2026). By age: reference rates of the Korea",
        96,
        966,
        "r",
        21,
        MUTED,
        q,
    )
    txt(c, "Insurance Development Institute (KIDI), in force since April 2024, without thyroid and other skin cancer.", 96, 992, "r", 21, MUTED, q)


CSVS = [
    ("model_point_table", "the policies, and what they pay"),
    ("incidence_table", "the chance of a diagnosis, by age"),
    ("tier_share_table", "how it splits into the groups"),
    ("tier_table", "what each group pays"),
    ("survival_table", "the danger in the years after"),
    ("care_table", "hospital days, operations, drugs"),
    ("mort_table", "the chance of dying, by age"),
    ("lapse_table", "how many give up, by policy year"),
]
assert sorted(n + ".csv" for n, _ in CSVS) == D["files"]
MP = {r["point_id"]: r for r in D["mp"]}
assert (MP[3]["chassis"], MP[3]["wait_months"], MP[8]["diag_module"], MP[10]["similar_ratio"]) == ("gaengsin", 0, 0, 0.7)


def s_model(c, t, a, t0):
    T = lambda w, d=0: at("model", w, d)
    head(c, t, a, t0, "The model", "Cancer_KR_S")
    sp, da, pj, mo = T("two spaces", -0.1), T("Data reads", -0.1), T("Projection takes", -0.1), T("and projects")
    pill(c, 540, 128, "built with modelx", TEAL, a * ap(t, T("is built")), 25)
    for i, (n, l) in enumerate(CSVS):
        f = a * ap(t, t0 + 0.7 + i * 0.06) * lerp(0.6, 1, P(t, da + 0.25 + i * 0.1, da + 0.55 + i * 0.1))
        y = 222 + i * 95
        card(c, 96, y, 450, 84, LINE, f, 12, INK)
        txt(c, n + ".csv", 118, y + 36, "m", 24, WHITE, f)
        txt(c, l, 118, y + 67, "r", 22, MUTED, f)
        pipe(
            c,
            [(548, y + 42), (612, y + 42), (688, 597)],
            t + i * 0.13,
            AMBER,
            f * 0.9 * P(t, da + 0.25, da + 0.6),
            2,
            0.6,
            5,
        )
    h = P(t, da, da + 0.4)
    f = a * ap(t, t0 + 0.4) * lerp(0.6, 1, P(t, sp, sp + 0.4))
    card(c, 688, 497, 264, 200, mix(LINE, AMBER, h), f, 18)
    txt(c, "Data", 820, 581, "b", 48, WHITE, f, 0.5)
    txt(c, "reads each file once", 820, 635, "r", 25, SOFT, f * h, 0.5)
    h = P(t, pj, pj + 0.4)
    f = a * ap(t, t0 + 0.55) * lerp(0.6, 1, P(t, sp + 0.15, sp + 0.55))
    pipe(c, [(952, 597), (1050, 597)], t, AMBER, f * h, 3, 0.7, 6)
    card(c, 1050, 497, 290, 200, mix(LINE, TEAL, h), f, 18)
    txt(c, "Projection", 1195, 581, "b", 46, WHITE, f, 0.5)
    txt(c, "[point_id]", 1195, 635, "m", 27, TEAL, f * h, 0.5)
    for i, (k, l) in enumerate(
        (
            (1, "the policy of this video"),
            (3, "renews every ten years"),
            (8, "pays for care, no lump sums"),
            (10, "group 4 pays 70%, not 20%"),
        )
    ):
        f = a * ap(t, pj + 0.6 + i * 0.22)
        y = 222 + i * 190
        pipe(c, [(1340, 597), (1388, 597), (1388, y + 85), (1424, y + 85)], t + i * 0.2, TEAL, f, 3, 0.6, 6)
        card(c, 1424, y, 400, 171, TEAL, f, 16)
        txt(c, f"Projection[{k}]", 1450, y + 44, "M", 27, WHITE, f)
        txt(c, f"{'Man' if MP[k]['sex'] == 'M' else 'Woman'} of {MP[k]['issue_age']}, {won(MP[k]['premium'])} a month", 1450, y + 81, "s", 25, TEAL, f)
        txt(c, l, 1450, y + 113, "r", 23, SOFT, f)
        n = P(t, mo, mo + 2.2) * 25
        for j in range(25):
            rect(c, 1450 + j * 14, y + 131, 9.8, 20, mix(LINE, TEAL, clamp(n - j)), f, 3)


AGE59 = 228  # the dots of the three states: the last year of premiums
STATE = (  # who is in it, and the cell
    ("Never diagnosed", "in groups 1 to 3", "pols_healthy(t)", TEAL, D["healthy"]),
    ("Group 3", "still paying", "pols_minor(t)", PINK, D["minor"]),
    ("Group 1 or 2", "free of premiums", "pols_waived(t)", PINK, D["waived"]),
)


def s_states(c, t, a, t0):
    T = lambda w, d=0: at("states", w, d)
    head(c, t, a, t0, "The model", "Three states")
    q = a * ap(t, t0 + 0.2)
    txt(c, "Dots: of a thousand policies sold, those in force at age 59", 1824, 174, "r", 27, MUTED, q, 1)
    cues = T("Never diagnosed", -0.1), T("Diagnosed with a", -0.1), T("Or diagnosed", -0.1)
    still, free, four, pays, stays = T("and still paying"), T("and free of"), T("The fourth group"), T("it pays its", 0.1), T("and the policy stays")
    w, h, y = 470, 424, 250
    xs = (96, 725, 1354)
    for i, ((l1, l2, cell, col, v), x, cue) in enumerate(zip(STATE, xs, cues)):
        g = max(P(t, cue, cue + 0.4), 0.8 * math.sin(math.pi * P(t, T("one of three", i * 0.3), T("one of three", 0.7 + i * 0.3))))
        f = q * lerp(0.45, 1, g)
        card(c, x, y, w, h, mix(LINE, col, g), f, 20)
        txt(c, l1, x + 32, y + 56, "b", 38, WHITE, f)
        txt(c, l2, x + 32, y + 94, "r", 27, SOFT, f * (1 if i == 0 else ap(t, (still, free)[i - 1])))
        txt(c, cell, x + 32, y + 136, "m", 26, col, f)
        n = round(1000 * v[AGE59])
        for j in range(n):
            e = out(P(t, cue + 0.2 + j * 0.7 / n, cue + 0.5 + j * 0.7 / n))
            circ(c, x + 38 + j % 35 * 11.6, y + 170 + j // 35 * 11.9, 4.7 * e, col, a)
        txt(c, f"{n}", x + w - 30, y + 58, "b", 46, col, a * ap(t, cue + 0.6), 1)
    # from one state to another
    for s, x0, x1, yy, l1, l2 in (
        (cues[1], 572, 719, 520, "diagnosis", ("₩18 million",)),
        (cues[2] + 0.4, 1201, 1348, 520, "another one", ("₩30 million", "or 60 million")),
    ):
        f = a * ap(t, s)
        arrow(c, x0, yy, x1, yy, PINK, f, 5, io(P(t, s, s + 0.6)))
        txt(c, l1, (x0 + x1) / 2 - 2, yy - 20, "s", 24, PINK, f, 0.5)
        wrap(c, l2, (x0 + x1) / 2 - 2, yy + 38, "s", 23, WHITE, a * ap(t, s + 0.4), 0.5, 1.3)
    s = cues[2]
    f = a * ap(t, s)
    e = io(P(t, s, s + 0.9))
    poly(c, [(331, 246), (331, 216), (1589, 216), (1589, 240)], PINK, f, 5, e)
    if e > 0.99:
        arrow(c, 1589, 224, 1589, 246, PINK, f, 5)
    l = "diagnosis, ₩30 million or ₩60 million"
    w_ = tw(l, "s", 25)
    rect(c, 960 - w_ / 2 - 16, 198, w_ + 32, 36, (11, 25, 43), f * P(e, 0.35, 0.5))
    txt(c, l, 960, 225, "s", 25, WHITE, f * P(e, 0.5, 0.8), 0.5)
    # the money
    card(c, 96, 858, 1728, 84, LINE, q, 16, INK)
    txt(c, "The insurer", 960, 912, "b", 36, WHITE, q, 0.5)
    for x, s in ((xs[0] + 50, cues[0] + 0.5), (xs[1] + 50, still)):
        f = a * ap(t, s)
        pipe(c, [(x, 676), (x, 856)], t, AMBER, f, 4, 0.6, 9)
        txt(c, "premiums", x + 26, 776, "s", 31, AMBER, f)
    f = a * ap(t, free)
    line(c, xs[2] + 50, 690, xs[2] + 50, 840, DIM, f, 4, [4, 14])
    txt(c, "no premiums", xs[2] + 76, 776, "s", 31, SOFT, f)
    # the fourth group: six million, and back to the same state
    for i, x in enumerate(xs):
        s = four + i * 0.25
        f = a * ap(t, s)
        e = io(P(t, pays, stays + 0.9))
        u, v = x + 300, 682
        poly(c, [(u, v), (u, v + 142), (u + 146, v + 142), (u + 146, v + 12)], G4, f, 5, e)
        if e > 0.99:
            arrow(c, u + 146, v + 26, u + 146, v, G4, f, 5)
        txt(c, "Group 4", u + 73, v + 62, "s", 27, WHITE, f, 0.5)
        tower(c, u + 73 - 6 * 9 + 1.4, v + 104, 6, 18, mix(G4, WHITE, 0.25), a, P(t, pays + i * 0.1, pays + 0.6 + i * 0.1))
    txt(
        c,
        "Deaths come out of every state, lapses only out of the first two: where no premium is due, nobody misses one.",
        96,
        985,
        "r",
        23,
        MUTED,
        a * ap(t, free + 0.3),
    )


LATER = ("Year 1", "Year 2", "Year 3", "Year 4", "Year 5", "Later")


def s_clock(c, t, a, t0):
    T = lambda w, d=0: at("clock", w, d)
    head(c, t, a, t0, "The model", "A clock for every diagnosis")
    q = a * ap(t, t0 + 0.2)
    danger, need, one, rest, first, fifth = (
        T("The danger"),
        T("so is the need"),
        T("the first five years", -0.1),
        T("the rest", -0.1),
        T("In the first year"),
        T("After the fifth"),
    )
    # the clock: a sector for each of the first five years, and one for all the years after them
    k = P(t, one, rest - 0.2) * 5 + P(t, rest, rest + 0.5) * 0.98
    cx, cy, R = 336, 590, 232
    f = q
    circ(c, cx, cy, R + 14, INK, f)
    circ(c, cx, cy, R + 14, SOFT, f, 5)
    for i in range(6):
        hit = clamp(k - i) if i < 5 else clamp((k - 5) / 0.9)
        p = skia.Path()
        p.moveTo(cx, cy)
        p.arcTo(skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R), -90 + i * 60 + 1.2, 57.6, False)
        p.close()
        c.drawPath(p, pt(mix(mix(PANEL, PINK, 0.1), PINK, hit * (1 - 0.13 * i)), f))
        an = math.radians(-90 + i * 60 + 30)
        x, y = cx + 158 * math.cos(an), cy + 158 * math.sin(an)
        txt(
            c,
            str(i + 1) if i < 5 else "later",
            x,
            y + (16 if i < 5 else 10),
            "b" if i < 5 else "s",
            46 if i < 5 else 29,
            mix(SOFT, INK, clamp(hit * 2) if i < 4 else 0) if i < 4 else mix(SOFT, WHITE, hit),
            f,
            0.5,
        )
    an = math.radians(-90 + k * 60)
    line(c, cx, cy, cx + 196 * math.cos(an), cy + 196 * math.sin(an), WHITE, f, 9)
    circ(c, cx, cy, 17, WHITE, f)
    txt(c, "years since the diagnosis", cx, 888, "s", 29, WHITE, f, 0.5)
    txt(c, "pols_waived_dur(t, k)", cx, 930, "m", 25, PINK, a * ap(t, one), 0.5)
    txt(c, "pols_minor_dur(t, k)", cx, 964, "m", 25, PINK, a * ap(t, one), 0.5)
    # what changes with it: the danger, and the care
    X = lambda i: 700 + i * 190
    for y, title, cue in ((262, "Extra risk of dying in the next twelve months", danger), (590, "Care paid out in a month, for each patient", need)):
        txt(c, title, 700, y, "s", 33, WHITE, a * ap(t, cue))
    rows = [sum(v.values()) for v in D["care"]]
    go = P(t, one - 0.35, one)  # from here on, only the years that the hand has passed are lit
    for i in range(6):
        hot = lerp(1, lerp(0.45, 1, clamp((k - i) / 0.25)), go) if i else 1
        last = P(t, first, first + 0.3)
        lit = lerp(hot, 1 if (i == 0 and t < fifth) or (i == 5 and t >= fifth) else 0.38, last)
        s = danger + 0.2 + i * 0.12
        e = out(P(t, s, s + 0.7))
        v = 1 - math.exp(-D["hazard"][i])
        h = v * 1180 * e
        m = lerp(lit, 0.38, last)
        rect(c, X(i), 490 - h, 128, h, PINK, a * m, 6)
        txt(c, f"{v:.1%}", X(i) + 64, 490 - v * 1180 - 14, "s", 29, WHITE, a * m * P(e, 0.5, 1), 0.5)
        s = need + 0.1 + i * 0.1
        e = out(P(t, s, s + 0.7))
        y = 892
        for key, col in (("TREAT", PURPLE), ("SURGERY", LIME), ("HOSP", LIME)):
            h = D["care"][i][key] * 2.45e-4 * e
            if h > 0.5:
                rect(c, X(i), y - h, 128, h, col, a * lit, 3)
            y -= h + (2 if key == "TREAT" and h > 1 else 0)
        f = a * lit * P(e, 0.5, 1)
        big = i in (0, 5) and last > 0
        txt(c, won(rows[i]), X(i) + 64, 892 - rows[i] * 2.45e-4 - 16, "b" if big else "s", 34 if big else 28, WHITE, f, 0.5)
        txt(c, LATER[i], X(i) + 64, 930, "s", 27, mix(MUTED, WHITE, lerp(0.4, lit, go)), a * ap(t, danger), 0.5)
    for y in (491, 893):
        line(c, 694, y, 1784, y, MUTED, a * ap(t, danger if y < 600 else need), 2)
    f = a * ap(t, need + 0.3)
    x = 1246
    for s, col in (("first treatment", PURPLE), ("operations, hospital days", LIME)):
        rect(c, x, 622, 22, 22, col, f, 5)
        txt(c, s, x + 32, 642, "r", 25, SOFT, f)
        x += 46 + tw(s, "r", 25) + 22
    l = (
        "The risk is for men, groups 1 and 2. Over five years it adds up to the 65.9% survival published for 2019 to 2023.",
        "How it is split, and how often care is needed, are krlib’s own assumptions: no Korean source publishes them.",
    )
    wrap(c, l, 700, 968, "r", 20.5, MUTED, a * ap(t, need + 0.5), 0, 1.2)


AGE50 = 120  # the month the video steps through: ten years in, at age 50
IF = [x + y + z for x, y, z in zip(D["healthy"], D["minor"], D["waived"])]
SICK = [y + z for y, z in zip(D["minor"], D["waived"])]
PAY = [x + y for x, y in zip(D["healthy"], D["minor"])]
LUMP, CARE = ("DIAG_HIGH", "DIAG_GEN", "DIAG_MINOR", "DIAG_SIMILAR"), ("TREAT", "SURGERY", "HOSP")
CL = {k: v[AGE50] for k, v in D["claims"].items()}
LS, CR = sum(CL[k] for k in LUMP), sum(CL[k] for k in CARE)
COSTS = D["exp"][AGE50] + D["cexp"][AGE50] + D["comm"][AGE50]
STEP = [
    ("pols_if(120)", "still in force, of one policy sold", IF[AGE50], TEAL, "Seventy-eight", 7),
    ("premiums(120)", f"{PAY[AGE50]:.7f} who pay × ₩45,000", D["prem"][AGE50], AMBER, "almost all", 2),
    (
        "claims(120, 'DIAG_…')",
        f"₩60, 30, 18 and 6 million, × {sum(v for k, v in D['new'].items() if k != 'DIAG_HIGH'):.7f} diagnoses",
        -LS,
        BLUE,
        "Then come",
        2,
    ),
    ("claims(120), for care", f"{SICK[AGE50]:.7f} already diagnosed × ₩{CR / SICK[AGE50]:,.0f}", -CR, PURPLE, "and the care", 2),
    ("claims(120, 'DEATH')", f"{D['dead'][AGE50]:.7f} die × ₩{D['saved']:,.0f} saved up for each", -CL["DEATH"], SAVED, "When someone", 2),
    ("expenses, claim_expenses, commissions", "looking after the policies, paying the claims, 3% to the agent", -COSTS, MUTED, "Expenses and", 2),
    (
        "pols_death(120), pols_lapse(120)",
        f"{D['dead'][AGE50]:.7f} die, {D['lapsed'][AGE50]:.7f} lapse",
        -D["dead"][AGE50] - D["lapsed"][AGE50],
        MUTED,
        "Last",
        7,
    ),
    ("pols_if(121)", "still in force, into the next month", IF[AGE50 + 1], TEAL, "and the rest", 7),
]


def s_month(c, t, a, t0):
    T = lambda w, d=0: at("month", w, d)
    head(c, t, a, t0, "The model", "One month, step by step")
    txt(c, "Projection[1], t = 120", 1824, 96, "m", 27, MUTED, a * ap(t, T("Take one")), 1)
    txt(c, "ten years in, at age 50", 1824, 136, "r", 27, MUTED, a * ap(t, T("ten years")), 1)
    on = [T(s[4], -0.1) for s in STEP]
    M = len(STEP) - 1
    for i, (n, l, v, col, _, dp) in enumerate(STEP):
        h = P(t, on[i], on[i] + 0.3)
        act = h * (1 - (P(t, on[i + 1], on[i + 1] + 0.4) if i < M else 0))
        run = math.sin(math.pi * P(t, T("runs in", i * 0.15), T("runs in", 0.5 + i * 0.15)))
        f = a * ap(t, t0 + 0.3 + i * 0.07) * lerp(0.4, 1, max(h, run))
        y = 220 + i * 93
        card(c, 96, y, 1020, 83, mix(LINE, col, h), f, 14, mix(PANEL, col, 0.2 * act))
        circ(c, 142, y + 41, 20, col, f * lerp(0.25, 1, h))
        txt(c, str(i + 1), 142, y + 50, "s", 25, INK if h > 0.5 else WHITE, f, 0.5)
        txt(c, n, 184, y + 37, "M", 26, WHITE, f)
        txt(c, l, 184, y + 67, "r", 22, SOFT, f)
        txt(
            c,
            f"{'−' if v < 0 else ''}{abs(v):,.{dp}f}",
            1090,
            y + 55,
            "b",
            40,
            SOFT if col == MUTED else mix(col, WHITE, 0.25) if col == SAVED else col,
            f * h,
            1,
        )
    # the money of the month as a waterfall, one bar for each of steps 2 to 6, then what is left
    X, w, z, k = lambda j: 1236 + j * 101, 83, 744, 0.0134
    q = a * ap(t, t0 + 0.4)
    txt(c, "Cash flow of the month, in won", 1236, 248, "s", 28, SOFT, q)
    line(c, 1226, z, 1834, z, MUTED, q, 2)
    lv = 0.0
    for j in range(5):
        _, _, v, col, _, _ = STEP[j + 1]
        s = on[j + 1]
        e = io(P(t, s, s + 0.9))
        y1, y2 = z - lv * k, z - (lv + v * e) * k
        f = a * P(t, s, s + 0.1)
        rect(c, X(j), min(y1, y2), w, max(3, abs(y2 - y1)), col, f, 5)
        if j == 1:  # the four groups
            y = y1
            for (col_, _, _), v_ in zip(GROUPS, (2 * CL["DIAG_HIGH"], CL["DIAG_GEN"] - CL["DIAG_HIGH"], CL["DIAG_MINOR"], CL["DIAG_SIMILAR"])):
                rect(c, X(j), y, w, v_ * k * e, col_, f)
                y += v_ * k * e
        if j == 2:
            v_ = (y2 - y1) * (1 - CL["TREAT"] / CR)
            rect(c, X(j), y2 - v_, w, v_, LIME, f, 4)
        if j:
            line(c, X(j - 1) + w, y1, X(j), y1, SOFT, f * 0.7, 2)
        circ(c, X(j) + w / 2, z + 34, 18, col, f)
        txt(c, str(j + 2), X(j) + w / 2, z + 42, "s", 23, INK, f, 0.5)
        lv += v
    s = on[5] + 1.0
    e = io(P(t, s, s + 0.8))
    f = a * P(t, s, s + 0.1)
    net = D["net"][AGE50]
    rect(c, X(5), z - net * k * e, w, net * k * e, WHITE, f * 0.12, 5)
    rect(c, X(5) + 1.5, z - net * k * e + 1.5, w - 3, max(0, net * k * e - 3), WHITE, f, 5, 3)
    txt(c, "Net", X(5) + w / 2, z + 43, "s", 27, WHITE, f, 0.5)
    txt(c, f"{net:,.2f}", X(5) + w, z - (net + COSTS) * k - 18, "b", 34, WHITE, f * P(e, 0.8, 1), 1)
    f = a * ap(t, on[0])
    txt(c, "In force", 1236, 872, "s", 28, TEAL, f)
    e = io(P(t, on[M], on[M] + 1.0))
    v = lerp(IF[AGE50], IF[AGE50 + 1], e)
    bar = P(t, on[0], on[0] + 0.9)
    rect(c, 1236, 892, 588, 26, INK, f, 13)
    rect(c, 1236, 892, 588 * lerp(1, v, io(bar)), 26, TEAL, f, 13)
    txt(c, f"{lerp(1, v, io(bar)):.1%}", 1824, 872, "b", 34, TEAL, f, 1)
    txt(c, "Expected amounts for one policy sold.", 1236, 966, "r", 23, MUTED, a * ap(t, on[1]))


def s_repeat(c, t, a, t0):
    T = lambda w, d=0: at("repeat", w, d)
    head(c, t, a, t0, "The model", "Then repeat")
    q = a * ap(t, t0 + 0.2)
    RH, Y = 78, 308
    s0, s1 = T("And so it goes", 0.1), T("until he would", 0.9)
    s = AGE50 + (N - 9 - AGE50) * io(P(t, s0, s1)) ** 1.5
    last = min(N - 2, int(s) + 7) if t > s0 else AGE50
    cols = [
        ("t", 178, WHITE),
        ("age", 262, SOFT),
        ("in force", 444, TEAL),
        ("diagnosed", 636, PINK),
        ("die or lapse", 830, SOFT),
        ("next month", 1020, TEAL),
        ("net", 1204, WHITE),
    ]
    card(c, 96, 226, 1140, 710, LINE, q, 18)
    for n, x, col in cols:
        txt(c, n, x, 276, "s", 25, mix(MUTED, col, 0.7), q, 1)
    line(c, 112, 296, 1220, 296, LINE, q, 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(96, 298, 1140, 630))
    for i in range(max(AGE50, int(s) - 1), min(N - 1, int(s) + 10)):
        y = Y + (i - s) * RH + 52
        vis = q * (ap(t, t0 + 0.3) if i == AGE50 else ap(t, T("The next month") + 0.1 + min(i - AGE50 - 1, 6) * 0.2))
        if i % 2 and vis > 0:
            rect(c, 104, y - 50, 1124, RH, (28, 44, 70), vis * 0.5, 8)
        row = (
            f"{i:,}",
            str(D["age"] + i // 12),
            *(f"{v:.7f}" for v in (IF[i], SICK[i], D["dead"][i] + D["lapsed"][i], IF[i + 1])),
            f"{'−' if D['net'][i] < 0 else ''}{abs(D['net'][i]):,.2f}",
        )
        for (n, x, col), v in zip(cols, row):
            txt(c, v, x, y + 4, "M" if n == "next month" else "m", 25, col, vis, 1)
    for i in range(3):  # what is left at the end of a month is in force at the start of the next
        e = P(t, T("The next month", 0.1 + i * 0.3), T("The next month", 0.6 + i * 0.3))
        y = Y + (AGE50 + i - s) * RH + 52
        if y > 200:
            poly(
                c,
                [(1028, y - 4), (1034, y - 4), (1034, y + 24), (458, y + 24), (458, y + RH - 4), (452, y + RH - 4)],
                TEAL,
                a * 0.9,
                3,
                e,
            )
    c.restore()
    X = lambda i: 1390 + i / 720 * 434
    F_ = lambda v: 850 - v * 400
    txt(c, f"{last + 1:,}", 1824, 330, "b", 104, WHITE, q, 1)
    txt(c, "months calculated", 1824, 376, "r", 28, MUTED, q, 1)
    line(c, 1390, 850, 1824, 850, MUTED, q, 2)
    for v in (0.5, 1):
        line(c, 1390, F_(v), 1824, F_(v), LINE, q, 1.5)
        txt(c, f"{v:.0%}", 1376, F_(v) + 8, "r", 22, MUTED, q, 1)
    for g in range(40, 101, 20):
        txt(c, str(g), X((g - 40) * 12), 884, "r", 23, MUTED, q, {40: 0, 100: 1}.get(g, 0.5))
    txt(c, "age", 1376, 884, "r", 23, MUTED, q, 1)
    idx = sorted(set(range(0, last + 1, 6)) | {last + 1})
    up, mid = [(X(i), F_(IF[i])) for i in idx], [(X(i), F_(SICK[i])) for i in idx]
    area(c, up, mid, TEAL, q * 0.25)
    area(c, mid, [(x, 850) for x, _ in mid], PINK, q * 0.6)
    poly(c, mid, PINK, q, 3)
    poly(c, up, TEAL, q, 5)
    circ(c, *up[-1], 9, TEAL, q)
    txt(c, "In force", 1824, F_(0.9), "s", 28, TEAL, q, 1)
    txt(c, "of them, diagnosed", 1824, F_(0.8), "s", 26, PINK, q * ap(t, s0), 1)


# a thousand policies: each leaves when the model's running total of lapses, deaths and first diagnoses reaches one more
def _fates():
    fate = []
    ends = [v + (D["healthy"][-1] if i == N - 1 else 0) for i, v in enumerate(D["dead_healthy"])]
    for kind, flow in (("lapse", D["lapsed_healthy"]), ("never", ends), ("sick", D["first"])):
        cum, k = 0.0, 0
        for m, v in enumerate(flow):
            cum += 1000 * v
            while k < round(cum):
                fate.append((kind, m))
                k += 1
    order = np.random.default_rng(5).permutation(len(fate))
    return [fate[i] for i in order]


FATE = _fates()
COUNT = {k: sum(1 for f, _ in FATE if f == k) for k in ("lapse", "never", "sick")}
assert COUNT == dict(lapse=313, never=411, sick=276)
SIXTY = 240
BY60 = {k: sum(1 for f, m in FATE if f == k and m < SIXTY) for k in COUNT}
_seat = dict(lapse=0, never=0, sick=0)
SEAT = []  # where each policy goes when they are sorted into three blocks of 20 rows
for _k, _ in FATE:
    _j = _seat[_k]
    _seat[_k] += 1
    SEAT.append(((_j // 20 + dict(lapse=0, never=17, sick=39)[_k]) * 20.6, _j % 20 * 20.6))
year = lambda v: [sum(v[12 * y : 12 * y + 12]) for y in range(60)]
LAPSES, FIRSTS = [1000 * v for v in year(D["lapsed_healthy"])], [1000 * v for v in year(D["first"])]


def s_thousand(c, t, a, t0):
    T = lambda w, d=0: at("thousand", w, d)
    head(c, t, a, t0, "The results", "A thousand policies")
    q = a * ap(t, t0 + 0.2)
    gone, by60, back, kept, other, four, after = (
        T("Three hundred"),
        T("before sixty", 0.4),
        T("with nothing back"),
        T("Four hundred"),
        T("The other two"),
        T("And for four"),
        T("after sixty"),
    )
    mi = month_at(t, [(gone - 0.1, 0), (by60, SIXTY), (back, SIXTY), (kept - 0.1, 720)])
    mv = io(P(t, kept - 0.5, kept + 0.7))
    dn = P(t, kept + 0.3, kept + 0.9)
    dy = P(t, other, other + 0.6)
    for i, (kind, m) in enumerate(FATE):
        x0, y0 = i % 50 * 21.9, i // 50 * 20.6
        e = ap(t, t0 + 0.15 + (i % 50 + i // 50) * 0.012, 0.35)
        x, y = 107 + lerp(x0, SEAT[i][0], mv), 236 + lerp(y0, SEAT[i][1], mv)
        if kind == "lapse":
            u = clamp((mi - m) / 5)
            circ(c, x, y, 7.2, mix(TEAL, MUTED, P(u, 0, 0.5)), a * e * lerp(1, 0.5, P(u, 0.3, 1)))
        else:
            hot = math.sin(math.pi * (dn if kind == "never" else dy))
            wait = 0.65 * dn * (1 - dy) if kind == "sick" else 0
            circ(c, x, y, 7.2 + 1.5 * hot, mix(TEAL, PINK, dy if kind == "sick" else 0), a * e * (1 - wait))
    txt(c, "Age", 1676, 142, "r", 34, MUTED, q, 1)
    txt(c, str(min(100, 40 + int(mi) // 12)), 1824, 146, "b", 72, WHITE, q, 1)
    seen = sum(1 for k, m in FATE if k == "lapse" and m < mi)
    for j, (n, l, v, col, tt) in enumerate(
        (
            ("Given up", f"{BY60['lapse']} of them before 60, with nothing back", seen, MUTED, gone),
            ("Kept, no diagnosis", "in the first three groups", COUNT["never"], TEAL, kept),
            ("Kept, and diagnosed", "more than one in four", COUNT["sick"], PINK, other),
        )
    ):
        f = a * ap(t, tt)
        y = 226 + j * 144
        card(c, 1254, y, 570, 128, col, f, 18)
        txt(c, n, 1286, y + 54, "s", 34, WHITE, f)
        txt(c, l, 1286, y + 96, "r", 24, SOFT, f * (ap(t, by60 - 0.4) if j == 0 else 1))
        txt(c, f"{v}", 1796, y + 62, "b", 60, SOFT if col == MUTED else col, f, 1)
    # when they are given up, and when the diagnosis comes: each row on a scale of its own
    X = lambda y: 380 + y * 24.1
    f = a * ap(t, t0 + 0.4)
    rect(c, X(0) - 4, 684, X(20) - X(0) + 2, 256, AMBER, f * 0.1, 8)
    txt(c, "the years with premiums", X(0) + 130, 714, "s", 25, AMBER, f)
    for yb, n, l, rows, top, col in (
        (806, "Given up", "in each year of age", LAPSES, 46, MUTED),
        (936, "First diagnoses", "in each year of age", FIRSTS, 10.5, PINK),
    ):
        txt(c, n, 96, yb - 40, "s", 29, WHITE, q)
        txt(c, l, 96, yb - 8, "r", 24, MUTED, q)
        line(c, X(0) - 6, yb + 1, 1824, yb + 1, MUTED, q, 2)
        for y, v in enumerate(rows):
            e = clamp((mi / 12 - y)) if col == MUTED else out(P(t, other + 0.1 + y * 0.03, other + 0.6 + y * 0.03))
            h = v / top * 88 * e
            if h > 0.3:
                hot = P(t, four, four + 0.4) if col == PINK and y < 20 else 0
                rect(c, X(y), yb - h, 19, h, mix(col, PANEL, 0.45 * hot), a, 3)
        k = rows.index(max(rows))
        if col == MUTED:
            txt(c, f"{rows[k]:.0f}", X(0) - 12, yb - 66, "s", 25, SOFT, a * P(mi / 12, 0, 1), 1)
        else:
            txt(c, f"{rows[k]:.1f}", X(k) + 9.5, yb - 86, "s", 25, col, a * ap(t, other + 1.5), 0.5)
    for s, k, x, al in ((f"{BY60['sick']} before 60", four, X(20) - 14, 1), (f"{COUNT['sick'] - BY60['sick']} after 60", after, X(20) + 14, 0)):
        txt(c, s, x, 841, "b", 29, WHITE, a * ap(t, k), al)
    for g in range(40, 101, 10):
        txt(c, str(g), X(g - 40) + (0 if g == 100 else 9.5), 968, "r", 23, MUTED, q, 1 if g == 100 else 0.5)


YR = {k: year(D[k]) for k in ("prem", "net")}
YR["lump"] = year([sum(v) for v in zip(*(D["claims"][k] for k in LUMP))])
YR["care"] = year([a + b for a, b in zip(D["claims"]["SURGERY"], D["claims"]["HOSP"])])
YR["treat"] = year(D["claims"]["TREAT"])
YR["saved"] = year([a + b for a, b in zip(D["claims"]["DEATH"], D["claims"]["LAPSE"])])
YR["cost"] = year([a + b + e for a, b, e in zip(D["exp"], D["cexp"], D["comm"])])
BEN = [a + b + e for a, b, e in zip(YR["lump"], YR["care"], YR["treat"])]
OUT = (("lump", BLUE), ("care", LIME), ("treat", PURPLE), ("saved", SAVED), ("cost", MUTED))


def s_cash(c, t, a, t0):
    T = lambda w, d=0: at("cash", w, d)
    head(c, t, a, t0, "The results", "The insurer’s cash flows")
    q = a * ap(t, t0 + 0.2)
    X0, BW, Z, K = 236, 26.47, 540, 5.3e-4
    X = lambda i: X0 + i * BW
    first, more, sixty, stop, fifths = T("After the first"), T("more comes in"), T("But at sixty"), T("the premiums stop"), T("and four fifths")
    for v in (400000, 200000, -200000, -400000, -600000):
        line(c, X0, Z - v * K, X(60), Z - v * K, LINE, q, 1.2)
        txt(c, won(v), X0 - 14, Z - v * K + 8, "r", 22, MUTED, q, 1)
    txt(c, "₩0", X0 - 14, Z + 8, "r", 23, MUTED, q, 1)
    show = lambda i: t0 + 0.5 if i == 0 else first - 0.1 + i * 0.1 if i < 20 else stop + (i - 20) * 0.03
    for i in range(60):
        e = out(P(t, show(i), show(i) + 0.6))
        x, w = X(i) + 2.5, BW - 5
        rect(c, x, Z - YR["prem"][i] * K * e, w, YR["prem"][i] * K * e, AMBER, a, 3)
        y = Z + 1
        for k, col in OUT:
            h = YR[k][i] * K * e
            rect(c, x, y, w, h - 1, col, a, 2)
            y += h
    line(c, X0, Z, X(60), Z, MUTED, q, 2)
    # what is left each year
    nt = [(X(i) + BW / 2, Z - YR["net"][i] * K) for i in range(60)]
    grown = clamp(sum(clamp((t - show(i) - 0.35) / 0.1) for i in range(60)) - 1, 0, 59)
    poly(c, nt, INK, a, 9, grown / 59)
    poly(c, nt, WHITE, a, 4, grown / 59)
    x = 1824
    for l, col in (
        ("Net", WHITE),
        ("Costs", MUTED),
        ("Savings paid out", SAVED),
        ("First treatment", PURPLE),
        ("Other care", LIME),
        ("Lump sums", BLUE),
        ("Premiums", AMBER),
    ):
        x -= tw(l, "s", 25)
        txt(c, l, x, 247, "s", 25, WHITE, q)
        rect(c, x - 32, 227, 21, 21, col, q, 5) if col != WHITE else line(c, x - 37, 238, x - 11, 238, WHITE, q, 5)
        x -= 58
    f = a * ap(t, t0 + 0.9) * (1 - P(t, more - 0.3, more))
    txt(c, "In the first year, setting up the policy and", X(1) + 22, Z + 250, "r", 28, SOFT, f)
    txt(c, "the commission cost more than comes in.", X(1) + 22, Z + 288, "r", 28, SOFT, f)
    f = a * ap(t, more)
    txt(c, "more in than out", X(20) + 22, Z - 176, "s", 32, WHITE, f * (1 - P(t, sixty - 0.2, sixty + 0.1)))
    f = a * ap(t, sixty)
    line(c, X(20), 300, X(20), 916, WHITE, f, 3, [4, 10])
    txt(c, "At 60, the premiums stop", X(20) + 22, 330, "b", 36, WHITE, f)
    # the benefits before and after
    f = a * ap(t, fifths - 0.1)
    b = sum(BEN[:20]) / sum(BEN)
    y = 384
    txt(c, "Lump sums and care", X(20) + 22, y + 34, "s", 28, WHITE, f)
    x, w = X(20) + 320, X(60) - X(20) - 320
    e = io(P(t, fifths, fifths + 1.0))
    rect(c, x, y, w * b, 50, mix(INK, BLUE, 0.45), f, 4)
    rect(c, x + w * b + 3, y, (w * (1 - b) - 3) * e, 50, BLUE, f, 4)
    txt(c, f"{b:.0%}", x + w * b / 2, y + 36, "b", 32, WHITE, f, 0.5)
    txt(c, f"{1 - b:.0%} still to come", x + w * b + 24, y + 36, "b", 32, INK, f * P(e, 0.6, 1))
    for g in range(40, 101, 10):
        txt(c, str(g), X(g - 40), 952, "r", 23, MUTED, q, {40: 0, 100: 1}.get(g, 0.5))
    txt(c, "age", X0 - 14, 952, "r", 23, MUTED, q, 1)
    txt(c, "Projection[1], expected amounts per year for one policy sold, without interest", 96, 988, "r", 22, MUTED, q)


def s_price(c, t, a, t0):
    T = lambda w, d=0: at("price", w, d)
    head(c, t, a, t0, "The results", "Is the premium enough?")
    q = a * ap(t, t0 + 0.2)
    own, mkt, rate, last, take = T("It's krlib's"), T("not a market"), T("Even with"), T("To last until"), T("about sixty-six")
    X = lambda i: 262 + i / 720 * 1562
    Z, K = 628, 3.3e-5
    for v in (10, 5, -5):
        line(c, X(0), Z - v * 1e6 * K, X(720), Z - v * 1e6 * K, LINE, q, 1.3)
        txt(c, f"{'−' if v < 0 else ''}₩{abs(v)} million", X(0) - 16, Z - v * 1e6 * K + 8, "r", 23, MUTED, q, 1)
    txt(c, "₩0", X(0) - 16, Z + 8, "r", 23, MUTED, q, 1)
    now, ok = D["fund"]["now"], D["fund"]["enough"]
    zero = next(i for i in range(240, N) if now[i] < 0)
    k = list(range(0, 720, 4)) + [720]
    P1 = [(X(i), Z - now[i] * K) for i in k]
    P2 = [(X(i), Z - ok[i] * K) for i in k]
    # the premium of the video
    n = month_at(t, [(t0 + 0.5, 0), (rate + 0.4, 240), (T("at seventy-six", 0.3), zero), (last, 720)]) / 4
    j = int(n)
    up = P1[: j + 1] + ([(lerp(P1[j][0], P1[j + 1][0], n - j), lerp(P1[j][1], P1[j + 1][1], n - j))] if j < 180 else [])
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(X(0), 200, X(zero), Z))
    area(c, up, [(x, Z) for x, _ in up], SAVED, a * 0.5)
    c.restore()
    if up[-1][0] > X(zero):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(X(zero), Z, X(720) + 2, 960))
        p = skia.Path()
        p.moveTo(X(zero), Z)
        for v in [v for v in up if v[0] > X(zero)]:
            p.lineTo(*v)
        p.lineTo(up[-1][0], Z)
        p.close()
        c.clipPath(p, True)
        hatch(c, X(zero), Z, X(720) - X(zero), 260, MUTED, a)
        c.restore()
    poly(c, up, SAVED, a, 6)
    line(c, X(0), Z, X(720), Z, MUTED, q, 2.5)
    # the one that lasts
    e = io(P(t, last, take + 0.9))
    poly(c, P2, AMBER, a, 6, e)
    f = a * ap(t, take)
    txt(c, "₩66,289 a month", 1052, 282, "b", 42, AMBER, f)
    txt(c, "lasts until 100", 1052, 334, "r", 29, SOFT, f)
    circ(c, X(720), Z, 11, AMBER, a * P(e, 0.95, 1))
    f = a * ap(t, t0 + 0.5)
    txt(c, "₩45,000 a month", X(0) + 24, 282, "b", 42, mix(SAVED, WHITE, 0.25), f)
    txt(c, "krlib’s own example,", X(0) + 24, 334, "r", 29, SOFT, a * ap(t, own))
    txt(c, "not a market price", X(0) + 24, 372, "r", 29, SOFT, a * ap(t, mkt))
    f = a * ap(t, T("at seventy-six", -0.1))
    circ(c, X(zero), Z, 12, WHITE, f)
    txt(c, "runs out at 76", X(zero) - 18, Z + 54, "b", 40, WHITE, f, 1)
    for g in range(40, 101, 10):
        txt(c, str(g), X((g - 40) * 12), 936, "r", 25, MUTED, q, {40: 0, 100: 1}.get(g, 0.5))
    txt(c, "age", X(0) - 16, 936, "r", 25, MUTED, q, 1)
    txt(c, "The money left from one policy sold, with interest", 1824, 174, "r", 30, SOFT, q, 1)
    l = "Premiums less benefits and costs, with interest of 2.5% a year. "
    txt(c, l, 96, 985, "r", 22.5, MUTED, q)
    txt(c, "₩66,289 is a what-if, solved with the model: none of krlib’s own policies has it.", 96 + tw(l, "r", 22.5), 985, "r", 22.5, MUTED, a * ap(t, take))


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
            ("Cancer_KR_S", "the model", "the model"),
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
    txt(c, "krlib/products/cancer", W / 2, 858, "m", 32, AMBER, a * v, 0.5)
    v = ap(t, at("end", "part of"))
    txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 934, "r", 34, SOFT, a * v, 0.5)


frame = film.play(
    globals(),
    [("The product", "product", "risk"), ("The model", "model", "repeat"), ("The results", "thousand", "price")],
)
