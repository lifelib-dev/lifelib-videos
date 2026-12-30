"""modelx, a look back at 2026: every release in turn, along a timeline of commits."""

import datetime
import math

import numpy as np
import skia

from videokit import *

film = Film(__file__)
ST, EN, TOTAL, at = film.ST, film.EN, film.TOTAL, film.at

BLUE = (96, 150, 250)  # a little deeper than the uslib videos' blue

# ---------- data ----------
YEAR = film.data
WEEKS = YEAR["weeks"]
REL = YEAR["rel"]  # REL: [package, version, day of the year]
DOY = lambda m, d=1: datetime.date(2026, m, d).timetuple().tm_yday
MN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
ASOF = datetime.date.fromisoformat(YEAR["asof"])

# ---------- logo ----------
SQ = [
    ((72, 19, 323, 323), (133, 194, 255)),
    ((39, 136, 225, 226), (0, 127, 255)),
    ((5, 243, 137, 137), (0, 87, 179)),
]  # the modelx logo, in its 400-unit square
CUT = [(25, 122, 253, 254), (-9, 230, 164, 164)]  # the gap around the middle and the front square


def logo(c, x, y, s, t=9.0, a=1.0):
    """the modelx logo, its three squares arriving back to front; s = px per logo unit"""
    for i, ((u, v, w, h), col) in enumerate(SQ):
        q = out(P(t, 0.25 * i, 0.25 * i + 0.7))
        if q <= 0:
            continue
        c.save()
        for j in range(i, 2):
            if P(t, 0.25 * (j + 1), 0.25 * (j + 1) + 0.7) > 0:
                cu, cv, cw, ch = CUT[j]
                c.clipRect(skia.Rect.MakeXYWH(x + cu * s, y + cv * s, cw * s, ch * s), skia.ClipOp.kDifference, True)
        d = (1 - q) * 46 * s
        rect(c, x + u * s - d, y + v * s + d, w * s, h * s, col, a * q)
        c.restore()


# ---------- diagrams: fn(c, t, a) in an 860 x 590 box; t runs from the start of the shot ----------
NB = (86, 104, 130)  # the border of a node at rest


def node(c, x, y, w, name, val, col, a, q=1.0, hot=0.0):
    """a formula node: name over value; hot = 0 at rest, 1 lit in its colour"""
    y += 12 * (1 - q)
    rect(c, x, y, w, 84, mix(PANEL, col, 0.16 * hot), a * q, 12)
    rect(c, x, y, w, 84, mix(NB, col, hot), a * q, 12, 2 + hot)
    txt(c, name, x + w / 2, y + 36, "M", 22, WHITE, a * q, 0.5)
    txt(c, val, x + w / 2, y + 66, "m", 20, MUTED, a * q, 0.5)


def cursor(c, x, y, a):
    if a < 0.004:
        return
    p = skia.Path()
    p.moveTo(x, y)
    for u, v in ((0, 27), (7, 21), (12, 32), (17, 30), (12, 19), (20, 19)):
        p.lineTo(x + u, y + v)
    p.close()
    c.drawPath(p, pt(WHITE, a))
    c.drawPath(p, pt(INK, a, 1.5))


def d_analyzer(c, t, a):
    """claims(t=3) of lifelib's BasicTerm_S: what it is calculated from, and what is calculated from it (values from modelx)"""
    T = lambda w, d=0: at("analyzer", w) - S[0][0] + d
    k, pre, dep = T("One click"), T("what a value", -0.1), T("and what depends", -0.15)
    sel = P(t, k, k + 0.2)
    hp = io(P(t, pre, pre + 0.45))
    hd = io(P(t, dep, dep + 0.4))
    hd2 = io(P(t, dep + 0.25, dep + 0.65))
    links = [
        ((256, 192), (299, 280), TEAL, hp),
        ((256, 402), (299, 314), TEAL, hp),
        ((561, 297), (604, 297), AMBER, hd),
        ((735, 249), (735, 180), AMBER, hd2),
        ((735, 345), (735, 414), AMBER, hd2),
    ]
    for i, (p0, p1, col, h) in enumerate(links):
        line(c, *p0, *p1, NB, a * P(t, 0.9 + i * 0.08, 1.3 + i * 0.08) * 0.8 * (1 - h), 2)
        arrow(c, *p0, *p1, col, a, 3, h)
    for i, (n, v, y) in enumerate((("claim_pp(t=3)", "622000", 150), ("pols_death(t=3)", "0.0000535", 360))):
        node(c, 0, y, 250, n, v, TEAL, a, out(P(t, 0.45 + 0.12 * i, 0.9 + 0.12 * i)), hp)
    node(c, 305, 255, 250, "claims(t=3)", "33.2867", WHITE, a, out(P(t, 0.3, 0.75)), sel)
    for i, (n, v, y, h) in enumerate(
        (
            ("pv_claims()", "5501.19", 255, hd),
            ("pv_net_cf()", "910.921", 90, hd2),
            ("net_premium_pp()", "63.2244", 420, hd2),
        )
    ):
        node(c, 610, y, 250, n, v, AMBER, a, out(P(t, 0.7 + 0.12 * i, 1.15 + 0.12 * i)), h)
    txt(c, "Precedents", 125, 112, "s", 28, TEAL, a * hp, 0.5)
    txt(c, "Dependents", 735, 52, "s", 28, AMBER, a * hd, 0.5)
    r = P(t, k, k + 0.7)
    circ(c, 430, 297, 30 + 110 * r, WHITE, a * (1 - r) * 0.7 * (r > 0), 3)
    m = out(P(t, k + 0.15, k + 0.5))
    y = 356 + 8 * (1 - m)
    card(c, 305, y, 250, 100, NB, a * m, 12, INK, 1.5)  # the menu of spyder-modelx 0.15
    rect(c, 311, y + 6, 238, 42, TEAL, a * m * 0.3 * hp * (1 - hd), 8)
    rect(c, 311, y + 52, 238, 42, AMBER, a * m * 0.3 * hd, 8)
    txt(c, "Analyze precedents", 325, y + 35, "r", 21, WHITE, a * m)
    txt(c, "Analyze dependents", 325, y + 81, "r", 21, WHITE, a * m)
    p1, p2 = io(P(t, k + 0.3, pre + 0.05)), io(P(t, dep - 0.35, dep + 0.05))
    cursor(
        c,
        lerp(lerp(lerp(540, 468, io(P(t, k - 0.6, k - 0.05))), 525, p1), 525, p2),
        lerp(lerp(lerp(470, 300, io(P(t, k - 0.6, k - 0.05))), 374, p1), 420, p2),
        a * P(t, k - 0.6, k - 0.35),
    )
    txt(c, "BasicTerm_S.Projection, from lifelib", 0, 572, "r", 24, MUTED, a * P(t, 0.6, 1.1))


INFO = [
    "Cells: Fibo.Seq.fib(n)",
    "is_derived: False",
    "is_cached: True",
    "allow_none: None",
    "formula:",
    "    def fib(n):",
    "        return n if n < 2 else fib(n - 1) + fib(n - 2)",
    "cached values: 11",
    "    1: 1",
    "    0: 0",
    "    2: 1",
    "    3: 2",
    "    ...",
]  # repr(fib.info), as modelx prints it


def d_info(c, t, a):
    T = lambda w, d=0: at("info", w) - S[1][0] + d
    q = out(P(t, 0.3, 0.8))
    card(c, 0, 0, 860, 170, None, a * q)
    m = P(t, T("macros", 0.1), T("macros", 0.6))
    for i, (s, hl) in enumerate(
        (
            ("Fibo/", 0),
            ("├── __init__.py", 0),
            ("├── _macros.py", 1),
            ("├── _system.json", 0),
            ("└── Seq/__init__.py", 0),
        )
    ):
        txt(c, s, 26, 38 + i * 29, "m", 21, mix(SOFT, AMBER, hl * m), a * q * P(t, 0.35 + i * 0.08, 0.7 + i * 0.08))
    x = 330
    line(c, x, 22, x, 148, LINE, a * q * m, 2)
    txt(c, "_macros.py", x + 28, 44, "M", 21, AMBER, a * m)
    for i, s in enumerate(("def run(n=10):", "    return mx_model.Seq.fib(n)")):
        txt(
            c,
            s,
            x + 28,
            88 + i * 30,
            "m",
            21,
            WHITE,
            a * out(P(t, T("macros", 0.35 + 0.2 * i), T("macros", 0.8 + 0.2 * i))),
        )
    txt(c, "saved with the model", 834, 148, "r", 21, MUTED, a * P(t, T("saved together"), T("saved together", 0.5)), 1)
    b = T("and a new info", -0.2)
    q = out(P(t, b, b + 0.5))
    card(c, 0, 190 + 14 * (1 - q), 860, 400, TEAL, a * q)
    cmd = ">>> fib.info"
    n = int(clamp((t - b - 0.5) * 22, 0, len(cmd)))
    txt(c, cmd[:n], 26, 232, "M", 21, TEAL, a * q)
    if n < len(cmd) and int(t * 3) % 2 == 0:
        rect(c, 26 + tw(cmd[:n], "M", 21) + 2, 214, 11, 22, TEAL, a * q)
    e = b + 0.5 + len(cmd) / 22 + 0.25
    for i, s in enumerate(INFO):
        z = P(t, e + i * 0.09, e + i * 0.09 + 0.2)
        txt(c, s, 26, 262 + i * 24.5, "m", 20, WHITE if s[0] != " " else SOFT, a * z)


def d_core(c, t, a):
    """lines of modelx/core in v0.31.1 and in v0.32.0"""
    T = lambda w, d=0: at("core", w) - S[2][0] + d
    k = 0.068
    g = io(P(t, T("was rebuilt", -0.1), T("was rebuilt", 1.0)))
    q = out(P(t, 0.3, 0.8))
    txt(c, "v0.31.1", 0, 34, "s", 24, MUTED, a * q)
    txt(c, "v0.32.0", 330, 34, "s", 24, MUTED, a * g)
    y = 56
    for n, u, v in (("model.py", 2388, 1417), ("space.py", 2874, 2490)):
        rect(c, 0, y, 250, u * k, (58, 76, 104), a * q, 10)
        txt(c, n, 20, y + 36, "M", 23, WHITE, a * q)
        txt(c, f"{u:,} lines", 20, y + 66, "r", 21, SOFT, a * q)
        h = lerp(u, v, g) * k
        rect(c, 330, y, 250, h, mix((58, 76, 104), (30, 110, 120), g), a * g, 10)
        txt(c, n, 350, y + 36, "M", 23, WHITE, a * g)
        txt(c, f"{round(lerp(u, v, g)):,} lines", 350, y + 66, "r", 21, SOFT, a * g)
        arrow(c, 262, y + 44, 318, y + 44, MUTED, a * g, 2.5, g)
        y += u * k + 16
    new = [("inheritance/", 772), ("edit/", 1034), ("refs.py", 221), ("dynamic.py", 336), ("itemspaces.py", 153)]
    y = 56
    for i, (n, v) in enumerate(new):
        s = out(P(t, T("was rebuilt", 0.5 + i * 0.12), T("was rebuilt", 1.0 + i * 0.12)))
        h = max(40, v * k)
        rect(c, 620 + 20 * (1 - s), y, 240, h, PANEL, a * s, 10)
        rect(c, 620 + 20 * (1 - s), y, 240, h, TEAL, a * s * 0.8, 10, 2)
        txt(c, n, 638 + 20 * (1 - s), y + 27, "M", 20, TEAL, a * s)
        txt(c, f"{v:,}", 846 + 20 * (1 - s), y + 27, "r", 19, MUTED, a * s, 1)
        y += h + 9
    txt(c, "new modules", 620, 34, "s", 24, TEAL, a * out(P(t, T("was rebuilt", 0.4), T("was rebuilt", 0.9))))
    p0 = T("nine phases", -0.25)
    for i in range(9):
        s = out(P(t, p0 + i * 0.11, p0 + i * 0.11 + 0.3))
        x = i * 64
        circ(c, x + 110, 484, 22 * s, TEAL, a * s * 0.16)
        circ(c, x + 110, 484, 22 * s, TEAL, a * s, 2.5)
        txt(c, str(i), x + 110, 492, "M", 23, WHITE, a * s, 0.5)
    txt(c, "phases", 0, 492, "r", 23, MUTED, a * P(t, p0, p0 + 0.3))
    s = out(P(t, T("public interface"), T("public interface", 0.5)))
    w = tw("Public API preserved", "s", 25) + 80
    rect(c, 0, 530 + 10 * (1 - s), w, 54, INK, a * s, 27)
    rect(c, 0, 530 + 10 * (1 - s), w, 54, GREEN, a * s, 27, 2)
    check(c, 31, 557 + 10 * (1 - s), 9, GREEN, a * s, P(t, T("public interface", 0.2), T("public interface", 0.6)))
    txt(c, "Public API preserved", 56, 566 + 10 * (1 - s), "s", 25, WHITE, a * s)


def d_speed(c, t, a):
    """run time and memory, v0.32 as the full bar; where the release notes give a range, the lighter tail of the bar spans it"""
    T = lambda w, d=0: at("speed", w) - S[3][0] + d
    GREY = (96, 112, 138)
    rows = [
        ("Calling a Cells", "sweep of 28 lifelib models", "24–30% faster", T("Calling", -0.1), 0.70, 0.76),
        (
            "Exported model, with __slots__",
            "BasicTerm_SC, Python 3.13 and 3.14",
            "21–28% faster",
            T("and export", -0.1),
            0.72,
            0.79,
        ),
    ]
    for i, (n, sub, res, t0, lo, hi) in enumerate(rows):
        y = i * 172
        q = out(P(t, 0.3 + 0.15 * i, 0.75 + 0.15 * i))
        txt(c, n, 0, y + 30, "s", 29, WHITE, a * q)
        txt(c, sub, 860, y + 30, "r", 21, MUTED, a * q, 1)
        for j in range(2):
            rect(c, 96, y + 48 + 46 * j, 764, 34, (24, 38, 60), a * q, 8)
        p = out(P(t, t0 + 0.2, t0 + 0.9))
        rect(c, 96, y + 48, 764 * p, 34, GREY, a * q, 8)
        txt(c, "v0.32", 0, y + 73, "m", 22, SOFT, a * q)
        txt(c, "run time", 846, y + 73, "s", 22, INK, a * q * P(p, 0.8, 1), 1)
        p = out(P(t, t0 + 0.5, t0 + 1.2))
        rect(c, 96, y + 94, 764 * hi * p, 34, TEAL, a * q * 0.38, 8)
        rect(c, 96, y + 94, 764 * lo * p, 34, TEAL, a * q, 8)
        txt(c, "v0.33", 0, y + 119, "m", 22, SOFT, a * q)
        txt(c, res, 96 + 764 * lo * p - 14, y + 119, "s", 22, INK, a * q * P(p, 0.6, 1), 1)
    t0 = T("now writes", -0.2)
    y = 344
    q = out(P(t, 0.6, 1.05))
    txt(c, "Memory of one ItemSpace", 0, y + 30, "s", 29, WHITE, a * q)
    txt(c, "Projection of BasicTerm_SC, exported", 860, y + 30, "r", 21, MUTED, a * q, 1)
    for j, (lab, v, col) in enumerate((("v0.32", 1632, GREY), ("v0.33", 616, TEAL))):
        yy = y + 48 + j * 46
        p = out(P(t, t0 + 0.2 + 0.3 * j, t0 + 0.9 + 0.3 * j))
        rect(c, 96, yy, 764, 34, (24, 38, 60), a * q, 8)
        rect(c, 96, yy, 764 * v / 1632 * p, 34, col, a * q, 8)
        txt(c, lab, 0, yy + 25, "m", 22, SOFT, a * q)
        txt(c, f"{v:,} bytes", 96 + 764 * v / 1632 * p - 14, yy + 25, "s", 22, INK, a * q * P(p, 0.6, 1), 1)
    t0 = T("no longer", -0.1)
    s = out(P(t, t0, t0 + 0.45))
    w = tw("Export: no longer experimental", "s", 25) + 80
    y = 516 + 10 * (1 - s)
    rect(c, 0, y, w, 54, INK, a * s, 27)
    rect(c, 0, y, w, 54, GREEN, a * s, 27, 2)
    check(c, 31, y + 27, 9, GREEN, a * s, P(t, t0 + 0.2, t0 + 0.6))
    txt(c, "Export: no longer experimental", 56, y + 36, "s", 25, WHITE, a * s)


def d_threads(c, t, a):
    T = lambda w, d=0: at("threads", w) - S[4][0] + d
    hi = P(t, T("on eight", -0.1), T("on eight", 0.3))
    col = mix(MUTED, AMBER, hi)
    txt(c, "8 threads", 0, 30, "s", 27, col, a * P(t, 0.3, 0.7))
    txt(c, "one range of model points each", 860, 30, "r", 22, MUTED, a * P(t, 0.5, 0.9), 1)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(50, 40, 810, 300))
    for i in range(8):
        y = 66 + i * 34
        q = out(P(t, 0.3 + i * 0.05, 0.7 + i * 0.05))
        line(c, 50, y, 860, y, LINE, a * q, 2)
        for j in range(14):
            x = 50 + ((t * (300 + 23 * ((i * 5) % 7)) + j * 61 + i * 37) % 854) - 22
            f = math.sin(math.pi * clamp((x - 28) / 810))
            rect(c, x, y - 9, 18, 18, TEAL, a * q * f * 0.9, 4)
    c.restore()
    for i in range(8):
        txt(c, str(i + 1), 18, 74 + i * 34, "m", 20, col, a * out(P(t, 0.3 + i * 0.05, 0.7 + i * 0.05)), 0.5)
    t0 = T("one benchmark", -0.1)
    q = out(P(t, t0, t0 + 0.4))
    v = round(78309 * io(P(t, t0 + 0.2, T("model points", 0.2))))
    txt(c, f"{v:,}", 0, 452, "b", 124, TEAL, a * q)
    txt(c, "model points per second", 8, 498, "r", 32, SOFT, a * q)
    txt(c, "BasicTerm_SC, compiled, on free-threaded Python 3.14", 8, 552, "r", 22, MUTED, a * q)
    for i, (n, l) in enumerate((("14.3×", ["compiled model,", "against the export"]), ("5.38×", ["on eight threads"]))):
        s = out(P(t, T("model points", 0.3 + 0.3 * i), T("model points", 0.8 + 0.3 * i)))
        y = 366 + i * 82 + 10 * (1 - s)
        card(c, 520, y, 340, 70, AMBER, a * s, 12, INK)
        txt(c, n, 538, y + 46, "b", 36, AMBER, a * s)
        for j, ln in enumerate(l):
            txt(c, ln, 668, y + 43 - 12 * (len(l) - 1) + 24 * j, "r", 20, SOFT, a * s)


def flow(c, x0, y0, x1, y1, t, col, a, n=3, ph=0.0, both=True):
    line(c, x0, y0, x1, y1, LINE, a, 2.5)
    for u in range(n):
        v = (t * 0.5 + u / n + ph) % 1
        circ(c, lerp(x0, x1, v), lerp(y0, y1, v), 5, col, a * math.sin(math.pi * v))
        if both:
            v = (t * 0.5 + (u + 0.5) / n + ph) % 1
            circ(c, lerp(x1, x0, v), lerp(y1, y0, v), 4, MUTED, a * math.sin(math.pi * v) * 0.8)


def d_mcp(c, t, a):
    T = lambda w, d=0: at("mcp", w) - S[5][0] + d
    q = out(P(t, 0.3, 0.8))
    card(c, 0, 120, 250, 280, BLUE, a * q)
    txt(c, "modelx session", 125, 162, "s", 25, WHITE, a * q, 0.5)
    pos = [(125, 215), (66, 285), (184, 285), (66, 355), (184, 355)]
    for u, v in ((0, 1), (0, 2), (1, 3), (2, 4), (1, 4)):
        line(c, *pos[u], *pos[v], LINE, a * q, 3)
    for i, (x, y) in enumerate(pos):
        circ(c, x, y, 17, BLUE, a * q)
    b0 = T("A new bridge", -0.1)
    s = out(P(t, b0, b0 + 0.5))
    f = a * s
    flow(c, 250, 260, 330, 260, t, TEAL, f)
    rect(c, 330, 205, 215, 110, TEAL, f, 18)
    txt(c, "modelx-bridge", 437, 256, "M", 23, INK, f, 0.5)
    txt(c, "JSON protocol", 437, 287, "r", 20, (16, 56, 62), f, 0.5)
    m0 = T("and an MCP", -0.1)
    s = out(P(t, m0, m0 + 0.5))
    f = a * s
    flow(c, 437, 205, 437, 68, t, PURPLE, f, 2, 0.2)
    flow(c, 437, 68, 640, 68, t, PURPLE, f, 3, 0.7)
    card(c, 640, 20, 220, 96, PURPLE, f, 14, INK)
    txt(c, "modelx-mcp", 750, 60, "M", 23, WHITE, f, 0.5)
    txt(c, "MCP server", 750, 90, "r", 20, MUTED, f, 0.5)
    flow(c, 750, 116, 750, 160, t, PURPLE, f, 2, 0.4)
    a0 = T("opened up", -0.1)
    s = out(P(t, a0, a0 + 0.5))
    f = a * s
    card(c, 640, 160 + 12 * (1 - s), 220, 96, PURPLE, f, 14)
    sparkle(c, 672, 208 + 12 * (1 - s), 13, PURPLE, f)
    txt(c, "AI assistant", 694, 216 + 12 * (1 - s), "s", 24, WHITE, f)
    s = out(P(t, b0 + 0.5, b0 + 1.0))
    f = a * s
    flow(c, 545, 285, 640, 362, t, TEAL, f, 3, 0.6)
    card(c, 640, 314, 220, 96, TEAL, f, 14)
    txt(c, "lifelib Studio", 750, 354, "s", 24, WHITE, f, 0.5)
    txt(c, "frontend", 750, 384, "r", 20, MUTED, f, 0.5)
    x = 0
    for i, (n, l, w_) in enumerate(
        (
            ("get_formulas", "its formulas", "its formulas"),
            ("get_value", "its values", "its values"),
            ("trace", "how each number was calculated", "and how each"),
        )
    ):
        t0 = T(w_, -0.1)
        s = out(P(t, t0, t0 + 0.4))
        w = tw(n, "M", 22) + 36
        y = 452 + 10 * (1 - s)
        rect(c, x, y, w, 50, INK, a * s, 12)
        rect(c, x, y, w, 50, PURPLE, a * s * 0.9, 12, 2)
        txt(c, n, x + 18, y + 33, "M", 22, WHITE, a * s)
        txt(c, l, x + 4, y + 82, "r", 21, MUTED, a * s)
        x += max(w, tw(l, "r", 21)) + 38
    s = out(P(t, T("read a live", 0.2), T("read a live", 0.7)))
    txt(c, "Read-only by default", 860, 574, "s", 22, GREEN, a * s, 1)
    check(c, 860 - tw("Read-only by default", "s", 22) - 22, 566, 7, GREEN, a * s, 1, 3)


KINDS = [
    "Model",
    "UserSpace",
    "ItemSpace",
    "DynamicSpace",
    "Cells",
    "DynamicCells",
    "Macro",
    "ReferenceProxy",
    "DynamicReferenceProxy",
    "PandasData",
    "ExcelRange",
    "ModuleData",
]


def d_next(c, t, a):
    T = lambda w, d=0: at("next", w) - S[6][0] + d
    t0 = T("a stable", -0.2)
    e = out(P(t, 0.3, 0.8))
    q = e * lerp(0.45, 1, out(P(t, t0, t0 + 0.5)))
    y0 = 14 * (1 - e)
    card(c, 0, y0, 860, 250, None, a * e)
    txt(c, "API for tools", 26, y0 + 46, "s", 30, WHITE, a * q)
    txt(c, "12 class names, frozen from v0.34", 834, y0 + 46, "r", 22, MUTED, a * q, 1)
    x, y = 26, y0 + 74
    for i, n in enumerate(KINDS):
        w = tw(n, "m", 18) + 46
        if x + w > 836:
            x = 26
            y += 54
        s = out(P(t, t0 + 0.3 + i * 0.06, t0 + 0.6 + i * 0.06))
        rect(c, x, y, w, 42, INK, a * s, 10)
        rect(c, x, y, w, 42, TEAL, a * s * 0.7, 10, 1.5)
        lock(c, x + 19, y + 24, 12, TEAL, a * s)
        txt(c, n, x + 34, y + 27, "m", 18, WHITE, a * s)
        x += w + 10
    t0 = T("and a way", -0.2)
    e = out(P(t, 0.45, 0.95))
    q = e * lerp(0.45, 1, out(P(t, t0, t0 + 0.5)))
    y0 = 280 + 14 * (1 - e)
    card(c, 0, y0, 860, 310, None, a * e)
    txt(c, "Capped ItemSpaces", 26, y0 + 46, "s", 30, WHITE, a * q)
    txt(c, "for exported and compiled models", 834, y0 + 46, "r", 22, MUTED, a * q, 1)
    N, CAP = 30, 6
    h = clamp((t - t0 - 0.5) / max(1.5, S[6][1] - S[6][0] - 0.7 - t0 - 0.5)) * (N + 1)
    for i in range(N):
        x = 26 + i * 27
        kept = clamp(h - i) * (1 - clamp(h - i - CAP))
        done = clamp(h - i - CAP)
        rect(c, x, y0 + 72, 22, 22, mix(mix((30, 46, 70), TEAL, kept), (52, 68, 92), done), a * q, 4)
    txt(c, "model points", 26, y0 + 122, "r", 20, MUTED, a * q)
    txt(c, f"at most {CAP} kept in memory", 834, y0 + 122, "r", 20, TEAL, a * q * P(h, 3, 6), 1)
    X = lambda i: 26 + i * 27
    Y = lambda v: y0 + 284 - v * 4.3
    line(c, 26, y0 + 284, 834, y0 + 284, LINE, a * q, 2)
    n = int(min(h, N))
    pts = [(X(i), Y(i)) for i in range(n + 1)] + ([(X(min(h, N)), Y(min(h, N)))] if h > n else [])
    poly(c, pts, MUTED, a * q, 3, 1, [8, 8])
    poly(
        c,
        [(X(i), Y(min(i, CAP))) for i in range(n + 1)] + ([(X(min(h, N)), Y(min(h, N, CAP)))] if h > n else []),
        TEAL,
        a * q,
        4,
    )
    txt(c, "memory, without a cap", 640, y0 + 176, "r", 20, MUTED, a * q * P(h, 14, 18), 1)
    txt(c, "with a cap", 834, y0 + 244, "r", 20, TEAL, a * q * P(h, 14, 18), 1)


# ---------- the four panels of v0.32.0 ----------
_rg = np.random.default_rng(5)
HEX = ["".join(_rg.choice(list("0123456789abcdef"), 2)) for _ in range(120)]
ROWS = [int(v) for v in _rg.integers(90, 300, 9)]


def d_robust(c, t, a, on):
    """full width: on = when each panel lights up, from the start of the shot"""
    info = [
        ("transactions", "Edits roll back", "A failed edit leaves", "the model unchanged"),
        ("serializer 8", "Readable IO specs", "Input files declared as text,", "no longer pickled"),
        ("write_model", "Byte-stable saves", "Save, read, save again:", "identical files"),
        ("ItemSpaces", "Selective clearing", "An edit deletes only the", "ItemSpaces it can affect"),
    ]
    for i, (tag, n, l1, l2) in enumerate(info):
        s = t - on[i]
        q = out(P(s, 0, 0.5))
        e = out(P(t, 0.35 + i * 0.15, 0.95 + i * 0.15))
        rect(c, 97 + i * 442, 206 + 30 * (1 - e), 400, 558, (62, 88, 118), a * e * (1 - q), 20, 2)
        if q <= 0:
            continue
        b = a * q
        c.save()
        c.translate(96 + i * 442, 205 + 30 * (1 - q))
        rect(c, 0, 0, 402, 560, PANEL, b, 20)
        txt(c, tag, 28, 50, "m", 23, AMBER, b)
        txt(c, n, 28, 96, "s", 34, WHITE, b)
        txt(c, l1, 28, 495, "r", 24, MUTED, b)
        txt(c, l2, 28, 527, "r", 24, MUTED, b)
        c.translate(28, 125)
        if i == 0:  # three steps of an edit; the third fails, and the first two are undone
            fail = P(s, 1.5, 1.8)
            back = [io(P(s, 2.5 - k * 0.35, 3.0 - k * 0.35)) for k in range(3)]
            rect(c, 0, 250, 346, 54, (40, 58, 84), b, 10)
            txt(c, "model", 173, 285, "m", 22, SOFT, b, 0.5)
            for k in range(3):
                z = out(P(s, 0.4 + k * 0.4, 0.8 + k * 0.4)) * (1 - back[k])
                col = mix(TEAL, RED, fail) if k == 2 else TEAL
                rect(
                    c,
                    1,
                    191 - k * 62,
                    344,
                    52,
                    DIM,
                    b * back[k] * 0.8,
                    10,
                    1.5,
                )
                rect(c, 40 * (1 - z), 190 - k * 62, 346, 54, col, b * z, 10)
                txt(c, ("add_bases", "inherit cells", "inherit refs")[k], 173, 225 - k * 62, "m", 22, INK, b * z, 0.5)
                txt(
                    c,
                    ("add_bases", "inherit cells", "inherit refs")[k],
                    173,
                    225 - k * 62,
                    "m",
                    22,
                    DIM,
                    b * back[k],
                    0.5,
                )
            z = P(s, 1.6, 1.9) * (1 - back[2])
            line(c, 306, 80, 326, 100, WHITE, b * z, 4)
            line(c, 326, 80, 306, 100, WHITE, b * z, 4)
            z = out(P(s, 3.1, 3.5))
            check(c, 22, 277, 8, GREEN, b * z, 1, 3.5)
            txt(c, "rolled back", 346, 30, "s", 22, GREEN, b * z, 1)
        elif i == 1:  # a pickle, then the same declared as text
            m = io(P(s, 1.6, 2.1))
            o = 1 - io(P(s, 1.2, 1.6))
            txt(c, "_data/iospecs.pickle", 0, 22, "M", 20, MUTED, b * o)
            txt(c, "_data/iospecs.py", 0, 22, "M", 20, TEAL, b * m)
            for r in range(8):
                txt(
                    c,
                    " ".join(HEX[r * 11 : r * 11 + 11]),
                    0,
                    66 + r * 31,
                    "m",
                    17.5,
                    DIM,
                    b * o * P(s, 0.2 + r * 0.05, 0.5 + r * 0.05),
                )
            for r, ln in enumerate(
                (
                    "# modelx: iospecs",
                    "(1, 'PandasData', 1,",
                    " 'files/data.csv',",
                    " {'file_type': 'csv'},",
                    " {'sheet': None, ...})",
                )
            ):
                txt(
                    c,
                    ln,
                    0,
                    66 + r * 34,
                    "m",
                    20,
                    MUTED if r == 0 else WHITE,
                    b * out(P(s, 1.7 + r * 0.12, 2.1 + r * 0.12)),
                )
        elif i == 2:  # two saves, row for row the same
            for k in range(2):
                x = k * 196
                z = out(P(s, 0.2 + k * 0.7, 0.7 + k * 0.7))
                rect(c, x, 0, 150, 300, (13, 28, 48), b * z, 10)
                txt(c, ("save", "save again")[k], x + 75, 330, "r", 21, MUTED, b * z, 0.5)
                for r, v in enumerate(ROWS):
                    rect(
                        c,
                        x + 14,
                        18 + r * 30,
                        (v - 80) * 0.55 * out(P(s, 0.3 + k * 0.7 + r * 0.04, 0.7 + k * 0.7 + r * 0.04)),
                        12,
                        mix(MUTED, TEAL, P(s, 1.7 + r * 0.07, 1.9 + r * 0.07)),
                        b * z,
                        6,
                    )
            z = out(P(s, 1.7, 2.1))
            txt(c, "=", 173, 166, "b", 54, TEAL, b * z, 0.5)
        else:  # three base Spaces and their ItemSpaces; an edit to the middle one clears only its own
            ed = P(s, 1.1, 1.4)
            for k in range(3):
                x = k * 120
                z = out(P(s, 0.2 + k * 0.1, 0.6 + k * 0.1))
                col = mix((58, 76, 104), AMBER, ed) if k == 1 else (58, 76, 104)
                rect(c, x, 0, 106, 50, col, b * z, 10)
                txt(c, ("Base1", "Base2", "Base3")[k], x + 53, 33, "m", 21, mix(WHITE, INK, ed * (k == 1)), b * z, 0.5)
                for r in range(4):
                    g = out(P(s, 1.5 + r * 0.12, 1.9 + r * 0.12)) if k == 1 else 0
                    y = 74 + r * 58
                    rect(c, x + 6, y, 94, 44, mix(TEAL, (26, 40, 62), g), b * z, 8)
                    rect(
                        c,
                        x + 6,
                        y,
                        94,
                        44,
                        DIM,
                        b * z * g,
                        8,
                        1.5,
                    )
                    txt(c, f"[{k * 4 + r + 1}]", x + 53, y + 30, "m", 20, mix(INK, DIM, g), b * z, 0.5)
            r_ = P(s, 1.1, 1.9)
            rect(
                c, 120 - 14 * r_, -14 * r_, 106 + 28 * r_, 50 + 28 * r_, AMBER, b * (1 - r_) * (r_ > 0), 10 + 10 * r_, 3
            )
            txt(c, "edited: Base2    cleared: 4 of 12", 0, 334, "r", 21, MUTED, b * P(s, 2.0, 2.4))
        c.restore()


# ---------- shots ----------
w_ = at
E_ = lambda n: EN[n] + GAP * 0.55
S = [  # start, end, date/version, title, description lines, diagram, small note
    (
        ST["analyzer"] - 0.35,
        E_("analyzer"),
        "25 January 2026 · spyder-modelx 0.15",
        "MxAnalyzer",
        ["Precedents and dependents", "of any value, from a menu", "or a toolbar button"],
        d_analyzer,
        "Released together with modelx v0.30.1",
    ),
    (
        ST["info"] - 0.35,
        E_("info"),
        "17 and 31 May 2026 · v0.31",
        "Macros and info",
        ["Macros travel with the saved", "model, and any object can", "describe itself"],
        d_info,
        "",
    ),
    (
        ST["core"] - 0.35,
        E_("core"),
        "12 – 17 July 2026",
        "A rebuilt core",
        ["Inheritance, editing, references", "and dynamic Spaces, each given", "a module of its own"],
        d_core,
        "",
    ),
    (
        ST["speed"] - 0.35,
        E_("speed"),
        "5 September 2026 · v0.33.0",
        "Built for speed",
        ["Faster calls in modelx, and a", "faster, smaller exported model"],
        d_speed,
        "",
    ),
    (
        ST["threads"] - 0.35,
        E_("threads"),
        "5 September 2026 · modelx-cython 0.1.0",
        "Free-threaded",
        ["Shared Spaces are exported", "with a lock, so threads can", "share one compiled model"],
        d_threads,
        "Benchmark from the modelx-cython release notes",
    ),
    (
        ST["mcp"] - 0.35,
        E_("mcp"),
        "7 October 2026 · modelx-bridge · modelx-mcp",
        "Open to AI",
        ["One bridge serves an AI client", "and lifelib Studio alike"],
        d_mcp,
        "",
    ),
    (
        ST["next"] - 0.35,
        E_("next"),
        "In development, December 2026",
        "What’s next",
        ["A stable API for the tools", "around modelx, and bounded", "memory for large runs"],
        d_next,
        "",
    ),
]
ROBUST = (ST["robust"] - 0.35, E_("robust"))
ROBUST_ON = [w_("robust", s) - 0.2 - ROBUST[0] for s in ("A failed", "Input files", "Saved models", "And an edit")]
RECAP = (ST["recap"] - 0.35, ST["end"] - 0.5)
MORPH = RECAP[1]
# playhead (time, day of the year): arrive at the day by that time
KEY = [
    (0, 1),
    (S[0][0], 1),
    (S[0][0] + 1.3, DOY(1, 25)),
    (S[1][0], DOY(1, 25)),
    (S[1][0] + 1.2, DOY(5, 17)),
    (w_("info", "and a new") - 0.3, DOY(5, 17)),
    (w_("info", "and a new") + 0.4, DOY(5, 31)),
    (S[2][0], DOY(5, 31)),
    (S[2][0] + 1.2, DOY(7, 17)),
    (ROBUST[0], DOY(7, 17)),
    (ROBUST[0] + 1.0, DOY(8, 8)),
    (S[3][0], DOY(8, 9)),
    (S[3][0] + 1.0, DOY(9, 5)),
    (S[5][0], DOY(9, 5)),
    (S[5][0] + 1.1, DOY(10, 7)),
    (S[6][0], DOY(10, 7)),
    (S[6][0] + 2.2, DOY(12, 28)),
    (TOTAL, DOY(12, 28)),
]


def day(t):
    for (t0, d0), (t1, d1) in zip(KEY, KEY[1:]):
        if t <= t1:
            return lerp(d0, d1, io(P(t, t0, t1)))
    return KEY[-1][1]


X0, X1, AY = 96, 1824, 962
DX = lambda d: X0 + (d - 1) / 365 * (X1 - X0)
LAB = {
    "0.30.1": (1, -7),
    "0.31.0": (1, -7),
    "0.31.1": (0, 9),
    "0.32.0": (1, -7),
    "0.33.0": (1, -7),
}  # modelx versions named on the timeline: alignment and shift of each label


def timeline(c, t):
    a = out(P(t, S[0][0] - 0.5, S[0][0] + 0.3))
    f = a * (1 - P(t, MORPH, MORPH + 0.4))
    if f <= 0:
        return
    now = day(t)
    ppw = (X1 - X0) * 7 / 365
    k = 96 / max(WEEKS)
    line(c, X0, AY, X1, AY, LINE, f, 2)
    line(c, X0, AY, DX(now), AY, MUTED, f * 0.8, 2)
    for m in range(12):
        x = DX(DOY(m + 1))
        line(c, x, AY, x, AY + 12, MUTED, f * 0.8, 2)
        txt(c, MN[m], x + 9, AY + 38, "s", 25, WHITE if DOY(m + 1) <= now else DIM, f)
    for i, v in enumerate(WEEKS):
        h = v * k * out((now - i * 7 - 1) / 5)
        rect(c, X0 + i * ppw + ppw * 0.14, AY - h, ppw * 0.72, h, TEAL, f * 0.9, 2)
    n = 0
    for pkg, ver, d in REL:
        if d > now + 0.2:
            continue
        n += 1
        q = out(P(now, d - 1.5, d - 0.2))
        x = DX(d)
        if pkg == "modelx":
            y = AY - 104
            al, dx = LAB[ver]
            line(c, x, AY, x, y + 8, AMBER, f * q * 0.55, 1.5)
            circ(c, x, AY, 8, AMBER, f)
            txt(c, "v" + ver, x + dx, y, "M", 21, AMBER, f * q, al)
        else:
            circ(
                c,
                x + (9 if pkg in ("spymx-kernels", "modelx-mcp", "modelx-cython") and ver != "0.0.9" else 0),
                AY + (0 if pkg != "modelx-cython" or ver == "0.0.9" else -15),
                5,
                WHITE,
                f,
            )
    rect(c, 1168, 1032, 14, 22, TEAL, f * 0.8, 2)
    txt(c, "commits per week", 1194, 1052, "r", 22, MUTED, f)
    circ(c, 1420, 1044, 7, AMBER, f)
    txt(c, "modelx release", 1438, 1052, "r", 22, MUTED, f)
    circ(c, 1626, 1044, 5, WHITE, f)
    txt(c, "related package", 1642, 1052, "r", 22, MUTED, f)
    g = f * (1 - P(t, RECAP[0] - 0.3, RECAP[0] + 0.1))
    px = DX(now)
    if g > 0:
        line(c, px, AY, px, 826, AMBER, g, 2.5)
        s = f"{MN[datetime.date.fromordinal(datetime.date(2026, 1, 1).toordinal() + int(clamp(now, 1, 365)) - 1).month - 1]} 2026"
        bx = clamp(px - 82, X0 - 20, X1 - 144)
        rect(c, bx, 786, 164, 44, AMBER, g, 10)
        txt(c, s, bx + 82, 817, "s", 27, INK, g, 0.5)
        txt(c, "release" if n == 1 else "releases", 1824, 88, "r", 28, MUTED, g, 1)
        txt(c, str(n), 1824 - tw("release" if n == 1 else "releases", "r", 28) - 14, 88, "b", 46, TEAL, g, 1)


def shots(c, t):
    for s, e, dt, ti, de, fn, note in S:
        if not s <= t < e:
            continue
        lt = t - s
        a = out(P(lt, 0.02, 0.4)) * (1 - P(t, e - 0.28, e))
        u = 26 * (1 - out(P(lt, 0, 0.55)))
        txt(c, dt, 96, 262 + u, "m", 30, AMBER, a)
        z = 92
        while tw(ti, "b", z) > 760:
            z -= 2
        txt(c, ti, 92, 366 + u, "b", z, WHITE, a)
        for i, l in enumerate(de):
            txt(c, l, 96, 436 + i * 54 + u, "r", 38, SOFT, a * P(lt, 0.15, 0.5))
        if note:
            txt(c, note, 96, 436 + len(de) * 54 + 26 + u, "r", 25, MUTED, a * P(lt, 0.4, 0.8))
        c.save()
        c.translate(960, 172)
        fn(c, lt, a)
        c.restore()


PKG = [
    ("modelx", ["0.30.1", "0.31.0", "0.31.1", "0.32.0", "0.33.0"], "the core library"),
    ("spyder-modelx", ["0.15.0", "0.15.1", "0.15.2"], "Spyder plugin"),
    ("spymx-kernels", ["0.3.0", "0.4.0"], "kernels for the plugin"),
    ("modelx-cython", ["0.0.9", "0.1.0"], "compiles exported models"),
    ("modelx-bridge", ["0.10.0"], "JSON protocol over modelx"),
    ("modelx-mcp", ["0.1.0"], "MCP server"),
]


def recap(c, t):
    lt = t - RECAP[0]
    a = out(P(lt, 0, 0.4)) * (1 - P(t, RECAP[1], RECAP[1] + 0.4))
    T = lambda w, d=0: at("recap", w) - RECAP[0] + d
    r0, p0, s0, a0 = T("fourteen", -0.2), T("across six", -0.1), T("a test suite", -0.2), T("and development", -0.1)
    u = out(P(lt, r0, r0 + 1.2))
    v = out(P(lt, s0, s0 + 1.4))
    for i, (n, l, t0) in enumerate(
        (
            (f"{round(len(REL) * u)}", "releases", r0),
            (f"{round(len(PKG) * out(P(lt, p0, p0 + .8)))}", "packages", p0),
            (f"{round(lerp(*YEAR['tests'], v)):,}", f"tests in the suite, up from {YEAR['tests'][0]:,}", s0),
            (f"{round(YEAR['ncommit'] * out(P(lt, s0 + .5, s0 + 1.7)))}", "commits to modelx", s0 + 0.5),
        )
    ):
        q = a * out(P(lt, t0 - 0.1, t0 + 0.4))
        x = 96 + (0, 330, 640, 1290)[i]
        txt(c, n, x, 190, "b", 118, (TEAL, AMBER, WHITE, WHITE)[i], q)
        txt(c, l, x + 4, 242, "r", 30, MUTED, q)
    for i, (n, vs, l) in enumerate(PKG):
        q = a * out(P(lt, p0 + 0.1 + i * 0.1, p0 + 0.6 + i * 0.1))
        x = 96 + (i % 3) * 586
        y = 312 + (i // 3) * 190 + 16 * (1 - out(P(lt, p0 + 0.1 + i * 0.1, p0 + 0.6 + i * 0.1)))
        card(c, x, y, 556, 164, AMBER if i == 0 else LINE, q)
        txt(c, n, x + 24, y + 48, "M", 29, WHITE, q)
        txt(c, l, x + 24, y + 80, "r", 21, MUTED, q)
        xx = x + 24
        for ver in vs:
            w = tw(ver, "m", 18) + 22
            rect(c, xx, y + 102, w, 40, INK, q, 10)
            rect(c, xx, y + 102, w, 40, AMBER if i == 0 else MUTED, q * 0.7, 10, 1.5)
            txt(c, ver, xx + 11, y + 128, "m", 18, WHITE, q)
            xx += w + 8
    k = out(P(lt, a0, a0 + 0.5))
    s = "Accelerated by AI"
    w = tw(s, "s", 27) + 78
    x = 1824 - w + 18 * (1 - k)
    rect(c, x, 716, w, 52, INK, a * k, 26)
    rect(c, x, 716, w, 52, PURPLE, a * k, 26, 2)
    sparkle(c, x + 31, 742, 11, PURPLE, a * k)
    txt(c, s, x + 54, 751, "s", 27, WHITE, a * k)
    txt(
        c,
        f"Counted on {ASOF.day} {ASOF:%B %Y}; modelx v0.34 is still in development",
        96,
        751,
        "r",
        24,
        MUTED,
        a * P(lt, s0 + 0.8, s0 + 1.3),
    )


def frame(c, t):
    c.drawImage(BG, 0, 0)
    e0 = S[0][0] - 0.1
    if t < e0:  # title
        a = 1 - P(t, e0 - 0.45, e0)
        L = 0.92
        logo(c, W / 2 - 200 * L, 96, L, t - 0.2, a)
        v = out(P(t, 0.9, 1.7))
        txt(c, "modelx", W / 2, 668 + 30 * (1 - v), "b", 190, WHITE, a * v, 0.5)
        v = out(P(t, 1.7, 2.5))
        txt(c, "Use Python like a spreadsheet", W / 2, 752 + 20 * (1 - v), "r", 40, SOFT, a * v, 0.5)
        t0 = at("title", "This is")
        v = out(P(t, t0, t0 + 0.7))
        txt(c, "2026: a look back", W / 2, 866 + 20 * (1 - v), "s", 62, TEAL, a * v, 0.5)
    timeline(c, t)
    shots(c, t)
    if ROBUST[0] <= t < ROBUST[1]:
        lt = t - ROBUST[0]
        a = out(P(lt, 0, 0.4)) * (1 - P(t, ROBUST[1] - 0.28, ROBUST[1]))
        txt(c, "8 August 2026 · v0.32.0", 96, 82, "m", 30, AMBER, a)
        txt(c, "The new core, put to work", 94, 158, "b", 66, WHITE, a)
        d_robust(c, lt, a, ROBUST_ON)
    if RECAP[0] <= t < RECAP[1] + 0.5:
        recap(c, t)
    if t >= MORPH:
        lt = t - MORPH
        L = 0.78
        logo(c, W / 2 - 200 * L, 92, L, lt - 0.3)
        v = out(P(lt, 0.9, 1.6))
        txt(c, "modelx", W / 2, 566 + 24 * (1 - v), "b", 170, WHITE, v, 0.5)
        v = out(P(lt, 1.3, 2.0))
        txt(c, "Thank you to every user and contributor", W / 2, 654, "s", 44, TEAL, v, 0.5)
        v = out(P(lt, 1.9, 2.6))
        rect(c, W / 2 - 330, 716, 660, 92, INK, v, 16)
        rect(c, W / 2 - 330, 716, 660, 92, TEAL, v, 16, 3)
        txt(c, "$ pip install modelx", W / 2, 776, "M", 42, WHITE, v, 0.5)
        v = out(P(lt, 2.4, 3.1))
        txt(c, "modelx.io   ·   github.com/fumitoh/modelx", W / 2, 886, "r", 34, MUTED, v, 0.5)
        v = out(P(lt, 3.0, 3.7))
        txt(c, "See you in 2027", W / 2, 972, "s", 40, AMBER, v, 0.5)
        film.fade(c, t)
