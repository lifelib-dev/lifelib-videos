"""lifelib, a look back, 2018 to 2026: every library in turn, along a timeline of commits and releases."""

import json
import math

import numpy as np
import skia
from PIL import Image

from videokit import *

film = Film(__file__, hold=dict(world=2.2))
ST, EN, TOTAL, at = film.ST, film.EN, film.TOTAL, film.at

BLUE = (96, 150, 250)  # a little deeper than the uslib videos' blue


def arrow(c, x0, y0, x1, y1, col, a=1.0, w=3):
    line(c, x0, y0, x1, y1, col, a, w)
    an = math.atan2(y1 - y0, x1 - x0)
    for s in (2.6, -2.6):
        line(c, x1, y1, x1 + 14 * math.cos(an + s), y1 + 14 * math.sin(an + s), col, a, w)


# ---------- data ----------
HIST = film.data
COM = HIST["commits"]
REL = [m for m, _ in HIST["rel"]]


def M(y, mo, d=1):
    return (y - 2018) * 12 + mo - 1 + (d - 1) / 31


def _logo():
    a = np.array(Image.open(LOGO_FILE).convert("RGB")).astype(int)
    ref = {
        "b": (76, 114, 176),
        "g": (85, 168, 104),
        "r": (196, 78, 82),
        "p": (129, 114, 178),
        "y": (204, 185, 116),
        "c": (100, 181, 205),
    }
    bars = []
    for i in range(43):
        best = None
        for x in range(
            max(0, round(3 + 11.72 * i)), min(499, round(8 + 11.72 * i)) + 1
        ):  # the net line hides parts of some columns
            l = [
                (
                    min(ref, key=lambda k: abs(v - ref[k]).sum())
                    if min(abs(v - np.array(q)).sum() for q in ref.values()) < 60
                    else "."
                )
                for v in a[:, x]
            ]
            if best is None or sum(v != "." for v in l) > sum(v != "." for v in best):
                best = l
        lab = best
        up = [j for j in range(0, 227) if lab[j] == "b"]
        segs = []
        for k in "grpyc":
            js = [j for j in range(229, 500) if lab[j] == k]
            if js:
                segs.append((k, js[0], js[-1] + 1))
        bars.append((11.72 * i, 227 - (min(up) if up else 226), segs))
    return bars


LOGO = _logo()
LC = dict(b=(92, 140, 214), g=(85, 178, 112), r=(222, 92, 96), p=(148, 132, 205), y=(222, 200, 120), c=(100, 190, 218))
NET = [
    (5, 271),
    (17, 117),
    (29, 144),
    (41, 166),
    (53, 185),
    (64, 193),
    (76, 206),
    (88, 218),
    (100, 227),
    (111, 234),
    (123, 240),
    (135, 244),
    (146, 247),
    (158, 250),
    (170, 252),
    (182, 254),
    (194, 255),
    (217, 256),
    (240, 255),
    (263, 253),
    (287, 250),
    (322, 246),
    (358, 242),
    (393, 238),
    (428, 235),
    (463, 233),
    (497, 231),
]


def cashchart(c, x, y, s, t, a=1.0, ups=True):
    """the lifelib logo's cashflow chart, drawn live. s = px per logo px"""
    line(c, x, y + 227.5 * s, x + 500 * s, y + 227.5 * s, MUTED, a * 0.5 * P(t, 0, 0.4), 1.5)
    for i, (bx, up, segs) in enumerate(LOGO):
        q = out(P(t, 0.03 * i, 0.03 * i + 0.7))
        w = 6.6 * s
        if ups:
            rect(c, x + (bx + 2.5) * s, y + (227 - up * q) * s, w, up * q * s, LC["b"], a)
        for k, u, v in segs:
            rect(c, x + (bx + 2.5) * s, y + (228 + (u - 228) * q) * s, w, (v - u) * q * s, LC[k], a)
    e = poly(c, [(x + u * s, y + v * s) for u, v in NET], AMBER, a, max(2.5, 3.4 * s), io(P(t, 0.7, 2.4)))
    if e:
        circ(c, *e, 4.5 * s, AMBER, a)


# ---------- diagrams: fn(c, t, a) in an 860 x 590 box ----------
def d_simple(c, t, a):
    pass  # drawn by the title->chart transition


def d_nested(c, t, a):
    N = 9
    xs = [40 + i * 95 for i in range(N)]
    ys = [430 - 300 * (1 - math.exp(-i * 0.3)) * 1.0 for i in range(N)]
    ys = [170 + 270 * (1 - math.exp(-i * 0.28)) for i in range(N)]
    line(c, 20, 540, 850, 540, LINE, a, 2)
    for i in range(N - 1):
        q = io(P(t, 0.4 + i * 0.13, 1.0 + i * 0.13))
        if q <= 0:
            continue
        for j, k in enumerate((-1.5, -0.5, 0.5, 1.5)):
            pts = [
                (xs[i] + u * 185, ys[i] + (k * 62 - 20) * (1 - math.exp(-2.4 * u)) + 40 * u)
                for u in np.linspace(0, 1, 16)
            ]
            poly(c, pts, PURPLE, a * 0.6, 2.5, q)
    poly(c, list(zip(xs, ys)), TEAL, a, 6, io(P(t, 0.1, 1.5)))
    for i in range(N):
        q = out(P(t, 0.1 + i * 0.16, 0.4 + i * 0.16))
        circ(c, xs[i], ys[i], 11 * q, (13, 28, 48), a)
        circ(c, xs[i], ys[i], 11 * q, TEAL, a, 4)
    q = a * P(t, 0.6, 1.1)
    circ(c, 540, 60, 7, TEAL, q)
    txt(c, "outer projection", 560, 69, "r", 26, WHITE, q)
    circ(c, 540, 102, 7, PURPLE, q)
    txt(c, "inner projections", 560, 111, "r", 26, WHITE, q)


def d_csm(c, t, a):
    it = [
        ("Opening", 0, 300, TEAL),
        ("New business", 300, 400, BLUE),
        ("Interest", 400, 432, BLUE),
        ("Release", 432, 330, RED),
        ("Closing", 0, 330, TEAL),
    ]
    line(c, 20, 520, 850, 520, LINE, a, 2)
    y = lambda v: 520 - v
    for i, (n, u, v, col) in enumerate(it):
        q = out(P(t, 0.15 + i * 0.28, 0.7 + i * 0.28))
        x = 40 + i * 166
        e = lerp(u, v, q)
        lo, hi = min(u, e), max(u, e)
        rect(c, x, y(hi), 124, hi - lo, col, a, 5)
        if i < 4:
            line(c, x + 124, y(v), x + 166, y(v), MUTED, a * q * 0.7, 2, [5, 6])
        txt(c, n, x + 62, 560, "r", 23, MUTED, a * q, 0.5)
    txt(c, "Contractual service margin", 435, 50, "s", 28, WHITE, a * P(t, 0.3, 0.8), 0.5)


RISK = [
    ("Mortality", 30, TEAL),
    ("Longevity", 20, BLUE),
    ("Lapse", 45, AMBER),
    ("Expense", 25, PURPLE),
    ("Catastrophe", 15, RED),
]
_cr = np.array(
    [
        [1, -0.25, 0, 0.25, 0.25],
        [-0.25, 1, 0.25, 0.25, 0],
        [0, 0.25, 1, 0.5, 0.25],
        [0.25, 0.25, 0.5, 1, 0.25],
        [0.25, 0, 0.25, 0.25, 1],
    ]
)
_rv = np.array([r[1] for r in RISK])
SCR = math.sqrt(_rv @ _cr @ _rv)


def d_scr(c, t, a):
    line(c, 20, 540, 850, 540, LINE, a, 2)
    k = 3.4
    q2 = io(P(t, 0.9, 1.7))
    acc = 0
    for i, (n, v, col) in enumerate(RISK):
        q = out(P(t, 0.1 + i * 0.09, 0.6 + i * 0.09))
        x = lerp(30 + i * 118, 200, q2)
        yb = 540 - lerp(0, acc * k, q2)
        w = lerp(92, 190, q2)
        rect(c, x, yb - v * k * q, w, v * k * q - 3 * q2, col, a, 4)
        txt(c, n, 180, yb - v * k / 2 + 9, "r", 25, MUTED, a * P(q2, 0.7, 1), 1)
        acc += v
    q3 = out(P(t, 1.7, 2.2))
    arrow(c, 430, 340, 430 + 70 * q3, 340, MUTED, a * q3)
    rect(c, 560, 540 - SCR * k * q3, 190, SCR * k * q3, TEAL, a, 4)
    txt(c, "Life SCR", 655, 540 - SCR * k - 24, "s", 32, WHITE, a * q3, 0.5)
    txt(c, "sum of risks", 295, 540 - acc * k - 24, "s", 28, WHITE, a * P(q2, 0.8, 1), 0.5)
    txt(c, "after diversification", 655, 580, "r", 24, MUTED, a * q3, 0.5)


def _sw():
    u = np.array([1, 2, 3, 5, 7, 10, 15, 20.0])
    r = np.array([0.2, 0.5, 0.9, 1.35, 1.7, 2.1, 2.45, 2.55]) / 100
    w = math.log(1.042)
    al = 0.12
    m = np.exp(-u * np.log(1 + r))
    mu = np.exp(-w * u)

    def Wf(t, v):
        mn, mx = np.minimum(t, v), np.maximum(t, v)
        return np.exp(-w * (t + v)) * (al * mn - 0.5 * np.exp(-al * mx) * (np.exp(al * mn) - np.exp(-al * mn)))

    z = np.linalg.solve(Wf(u[:, None], u[None, :]), m - mu)
    T = np.linspace(0.5, 60, 160)
    pr = np.exp(-w * T) + Wf(T[:, None], u[None, :]) @ z
    return u, r, T, pr ** (-1 / T) - 1


SW = _sw()


def d_sw(c, t, a):
    u, r, T, y = SW
    X = lambda v: 50 + v * 13
    Y = lambda v: 520 - v * 100 * 100
    line(c, 50, 520, 850, 520, LINE, a, 2)
    line(c, 50, 90, 50, 520, LINE, a, 2)
    q = P(t, 0.2, 0.8)
    line(c, 50, Y(0.042), 850, Y(0.042), AMBER, a * q, 2.5, [10, 9])
    txt(c, "ultimate forward rate", 850, Y(0.042) - 16, "r", 25, AMBER, a * q, 1)
    pts = [(X(v), Y(w)) for v, w in zip(T, y)]
    poly(c, pts, TEAL, a, 6, io(P(t, 0.3, 1.6)))
    for i in range(len(u)):
        s = out(P(t, 0.1 + 0.06 * i, 0.4 + 0.06 * i))
        circ(c, X(u[i]), Y(r[i]), 10 * s, WHITE, a)
    line(c, X(20), 130, X(20), 520, MUTED, a * q * 0.6, 2, [4, 8])
    txt(c, "observed", X(10), 562, "r", 25, MUTED, a * q, 0.5)
    txt(c, "extrapolated", X(40), 562, "r", 25, MUTED, a * q, 0.5)


def d_tree(c, t, a):
    fs = [
        "assumption.py",
        "build_input.py",
        "economic.py",
        "lifetable.py",
        "policy.py",
        "projection.py",
        "simplelife.py",
    ]
    q = io(P(t, 0.9, 1.7))
    for i, f in enumerate(fs):
        s = out(P(t, 0.05 * i, 0.35 + 0.05 * i))
        x = lerp(30 + (i % 2) * 40, 400, q)
        y = lerp(50 + i * 72, 280, q)
        rect(c, x, y, 270, 54, PANEL, a * s * (1 - P(q, 0.5, 0.95)), 9)
        txt(c, f, x + 20, y + 35, "m", 24, MUTED, a * s * (1 - P(q, 0.3, 0.7)))
    if q > 0.4:
        b = a * P(q, 0.5, 1)
        rect(c, 330, 60, 500, 450, PANEL, b, 18)
        rect(c, 330, 60, 500, 450, TEAL, b * 0.8, 18, 2.5)
        tr = [
            (0, "simplelife/model/", WHITE),
            (1, "BaseProj", TEAL),
            (1, "Economic", TEAL),
            (1, "Input", TEAL),
            (1, "LifeTable", TEAL),
            (1, "PV", TEAL),
            (1, "Projection", TEAL),
        ]
        for i, (l, s, col) in enumerate(tr):
            z = out(P(t, 1.25 + i * 0.07, 1.6 + i * 0.07))
            txt(c, s, 370 + l * 50, 122 + i * 57, "M" if l == 0 else "m", 29, col, a * z)
            if l:
                line(c, 384, 112 + i * 57, 406, 112 + i * 57, LINE, a * z, 2.5)
                line(c, 384, 112 + (i - 1) * 57 + 18, 384, 112 + i * 57, LINE, a * z, 2.5)


def grid(c, x, y, nx, ny, s, f, a, col):
    for j in range(ny):
        for i in range(nx):
            v = f(j * nx + i)
            rect(c, x + i * s, y + j * s, s - 4, s - 4, tuple(lerp(p, q, v) for p, q in zip((30, 46, 70), col)), a, 3)


def d_fast(c, t, a):
    k = P(t, 0.5, 6.0) * 300
    txt(c, "simplelife", 10, 60, "M", 30, WHITE, a)
    txt(c, "one policy at a time", 10, 100, "r", 25, MUTED, a)
    grid(c, 10, 130, 15, 20, 22, lambda i: clamp(k * 0.28 - i), a, BLUE)
    f = out(P(t, 1.2, 1.55))
    txt(c, "fastlife", 480, 60, "M", 30, WHITE, a)
    txt(c, "300 policies in parallel", 480, 100, "r", 25, MUTED, a)
    grid(c, 480, 130, 15, 20, 22, lambda i: f, a, TEAL)


def d_basic(c, t, a):
    k = clamp((t - 0.4) * 14, 0, 100)
    txt(c, "BasicTerm_S", 10, 60, "M", 30, WHITE, a)
    txt(c, "policy by policy", 10, 100, "r", 25, MUTED, a)
    grid(c, 10, 130, 10, 10, 34, lambda i: clamp(k - i), a, BLUE)
    txt(c, "BasicTerm_M", 480, 60, "M", 30, WHITE, a)
    txt(c, "10,000 policies at once", 480, 100, "r", 25, MUTED, a)
    w = P(t, 1.3, 1.9) * 24
    for i in range(20):
        rect(
            c,
            480 + i * 17,
            130,
            14,
            336,
            tuple(lerp(p, q, clamp(w - i * 1.05)) for p, q in zip((30, 46, 70), TEAL)),
            a,
            3,
        )
    q = out(P(t, 2.6, 3.1))
    txt(c, "about 580× faster per policy", 862, 520 + 10 * (1 - q), "s", 29, AMBER, a * q, 1)


_r = np.random.default_rng(7)
_z = _r.normal(size=(46, 60))
MCP = np.concatenate([np.ones((46, 1)), np.exp(np.cumsum((0.03 - 0.5 * 0.13**2) / 6 + 0.13 / math.sqrt(6) * _z, 1))], 1)


def d_mc(c, t, a):
    X = lambda i: 20 + i * 11
    Y = lambda v: 545 - (v - 0.45) * 265
    q = io(P(t, 0.2, 2.6))
    line(c, 20, 545, 680, 545, LINE, a, 2)
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 10, 860, 590))
    for p in MCP:
        lo = p[-1] < 1
        poly(c, [(X(i), Y(v)) for i, v in enumerate(p)], AMBER if lo else TEAL, a * (0.75 if lo else 0.4), 2.2, q)
    c.restore()
    line(c, 20, Y(1), 690, Y(1), WHITE, a * P(t, 0.1, 0.6), 3, [12, 9])
    txt(c, "guarantee", 706, Y(1) + 9, "s", 26, WHITE, a * P(t, 0.1, 0.6))
    if q >= 1:
        for p in MCP:
            if p[-1] < 1:
                circ(c, X(60), Y(p[-1]), 6 * out(P(t, 2.6, 2.9)), AMBER, a)
    txt(c, "shortfall", 706, Y(0.72) + 9, "s", 26, AMBER, a * P(t, 2.6, 3.0))


def d_engine(c, t, a):
    ins = ["Cash flows", "Actuals", "Discount rates"]
    outs = ["Present value", "CSM", "Loss component"]
    for i in range(3):
        q = out(P(t, 0.1 + 0.1 * i, 0.5 + 0.1 * i))
        y = 110 + i * 150
        for u in range(4):
            v = (t * 0.55 + u / 4 + i * 0.08) % 1
            al = a * q * math.sin(math.pi * v)
            circ(c, lerp(245, 335, v), lerp(y + 42, 302, v), 5, BLUE, al)
            if t > 0.9:
                circ(c, lerp(530, 610, v), lerp(302, y + 42, v), 5, TEAL, al)
        rect(c, 0, y, 240, 84, PANEL, a * q, 12)
        rect(c, 0, y, 240, 84, BLUE, a * q * 0.7, 12, 2)
        txt(c, ins[i], 120, y + 52, "r", 26, WHITE, a * q, 0.5)
        q = out(P(t, 0.9 + 0.15 * i, 1.4 + 0.15 * i))
        rect(c, 615, y, 240, 84, PANEL, a * q, 12)
        rect(c, 615, y, 240, 84, TEAL, a * q * 0.8, 12, 2)
        txt(c, outs[i], 735, y + 52, "r", 26, WHITE, a * q, 0.5)
    q = out(P(t, 0.3, 0.8))
    circ(c, 432, 302, 92 * q, (13, 28, 48), a)
    circ(c, 432, 302, 92 * q, AMBER, a, 4)
    txt(c, "IFRS 17", 432, 314, "b", 38, WHITE, a * q, 0.5)


def d_export(c, t, a):
    q = out(P(t, 0.1, 0.5))
    rect(c, 0, 90, 370, 400, PANEL, a * q, 16)
    txt(c, "modelx model", 185, 150, "s", 28, WHITE, a * q, 0.5)
    pos = [(185, 220), (95, 320), (275, 320), (95, 420), (275, 420)]
    for u, v in ((0, 1), (0, 2), (1, 3), (2, 4), (1, 4)):
        line(c, *pos[u], *pos[v], LINE, a * q, 3)
    for i, (x, y) in enumerate(pos):
        circ(c, x, y, 24, PURPLE, a * q)
    s = io(P(t, 0.7, 1.2))
    arrow(c, 390, 290, 390 + 85 * max(s, 0.01), 290, AMBER, a * s, 5)
    txt(c, "export", 432, 262, "M", 24, AMBER, a * s, 0.5)
    s = out(P(t, 1.1, 1.6))
    rect(c, 495, 90, 360, 400, PANEL, a * s, 16)
    rect(c, 495, 90, 360, 400, TEAL, a * s, 16, 3)
    txt(c, "Python package", 675, 150, "s", 28, WHITE, a * s, 0.5)
    for i in range(6):
        e = out(P(t, 1.3 + i * 0.1, 1.7 + i * 0.1))
        rect(
            c,
            535 + (i % 3 > 0) * 34,
            195 + i * 44,
            (250, 170, 210, 235, 190, 130)[i] * e,
            14,
            (PURPLE, TEAL, MUTED, BLUE, TEAL, MUTED)[i],
            a * 0.85,
            7,
        )


def d_applied(c, t, a):
    ins = [
        ("Products", BLUE),
        ("Model points", BLUE),
        ("Scenarios", BLUE),
        ("Assumptions", BLUE),
        ("Mortality", BLUE),
        ("Runs", BLUE),
    ]
    cx, cy = 430, 300
    k = out(P(t, 0.5, 1.1))
    for i, (n, col) in enumerate(ins):
        an = -math.pi / 2 + (i + 0.5) * math.pi / 3
        q = out(P(t, 0.1 + i * 0.1, 0.6 + i * 0.1))
        R = 1 + 0.5 * (1 - q)
        x, y = cx + 315 * R * math.cos(an), cy + 225 * R * math.sin(an)
        line(c, x, y, cx, cy, LINE, a * q, 3)
        v = (t * 0.6 + i * 0.17) % 1
        circ(c, lerp(x, cx, v), lerp(y, cy, v), 6, TEAL, a * q * math.sin(math.pi * v))
        rect(c, x - 112, y - 36, 224, 72, PANEL, a * q, 14)
        rect(c, x - 112, y - 36, 224, 72, col, a * q * 0.7, 14, 2)
        txt(c, n, x, y + 10, "r", 27, WHITE, a * q, 0.5)
    rect(c, cx - 160 * k, cy - 52 * k, 320 * k, 104 * k, TEAL, a, 18)
    txt(c, "IntegratedLife", cx, cy + 11, "M", 33, (9, 22, 38), a * P(k, 0.6, 1), 0.5)


def d_cython(c, t, a):
    for i, (n, s, col, y) in enumerate(
        (("Exported Python model", 7.5, MUTED, 130), ("Compiled with Cython", 1, TEAL, 330))
    ):
        q = out(P(t, 0.1 + 0.2 * i, 0.5 + 0.2 * i))
        txt(c, n, 0, y, "s", 30, WHITE, a * q)
        rect(c, 0, y + 28, 850, 56, (24, 38, 60), a * q, 10)
        rect(c, 0, y + 28, 850 * clamp((t - 0.5) / (0.42 * s)), 56, col, a * q, 10)
    q = out(P(t, 1.1, 1.6))
    txt(c, "about 7–8× faster", 0, 500, "s", 38, AMBER, a * q)


OLD = [
    ("simplelife", 0, 62),
    ("nestedlife", 56, 146),
    ("ifrs17sim", 56, 230),
    ("solvency2", 56, 314),
    ("fastlife", 56, 398),
]  # name, x, y


def curve(c, x0, y0, x1, y1, col, a, p, w=3.5):
    """an arrow along an S-curve, drawn up to fraction p"""
    if a < 0.004 or p <= 0:
        return
    xm = (x0 + x1) / 2
    B = lambda u: (
        (1 - u) ** 3 * x0 + 3 * u * (1 - u) * xm + u**3 * x1,
        (1 - u) ** 2 * (1 + 2 * u) * y0 + u * u * (3 - 2 * u) * y1,
    )
    pts = [B(u) for u in np.linspace(0, p, 3 + int(40 * p))]
    poly(c, pts, col, a, w)
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    an = math.atan2(yb - ya, xb - xa)
    for d in (2.6, -2.6):
        line(c, xb, yb, xb + 15 * math.cos(an + d), yb + 15 * math.sin(an + d), col, a, w)


def d_annual(c, t, a):
    """simplelife and the libraries built on it, left, give way to annuallife, right, in step with the narration"""
    T = lambda w, d=0: at("annual", w) - (ST["annual"] - 0.35) + d  # when a word is spoken, on this shot's clock
    p = out(P(t, T("annual life", -0.25), T("annual life", 0.3)))
    r1 = io(P(t, T("replaces", -0.1), T("replaces", 0.55)))
    r2 = io(P(t, T("and the old", -0.05), T("and the old", 0.6)))
    txt(c, "2018 – 2021", 2, 38, "s", 24, MUTED, a * P(t, 0.2, 0.6))
    txt(c, "2026", 472, 38, "s", 24, MUTED, a * p)
    line(c, 24, 124, 24, 429, LINE, a * P(t, 0.5, 0.9), 2.5)
    for i, (n, x, y) in enumerate(OLD):
        q = out(P(t, 0.3 + i * 0.13, 0.7 + i * 0.13))
        y += 14 * (1 - q)
        gone = (
            io(P(t, T("simple", 0.1), T("simple", 0.6)))
            if i == 0
            else io(P(t, T("old libraries", 0.1 + i * 0.08), T("old libraries", 0.6 + i * 0.08)))
        )
        if i:
            line(c, 24, y + 31, 56, y + 31, LINE, a * q, 2.5)
        rect(c, x, y, 250, 62, PANEL, a * q, 12)
        rect(c, x, y, 250, 62, (86, 104, 130), a * q * (1 - 0.5 * gone), 12, 2)
        txt(c, n, x + 22, y + 41, "m", 27, tuple(lerp(u, v, gone) for u, v in zip(WHITE, (112, 128, 152))), a * q)
    y = 62 + 20 * (1 - p)
    rect(c, 470, y, 390, 398, PANEL, a * p, 18)
    rect(c, 470, y, 390, 398, TEAL, a * p, 18, 2.5)
    txt(c, "annuallife", 498, y + 50, "M", 31, WHITE, a * p)
    for j, (n, l1, l2) in enumerate(
        (
            ("TradLife_A", "Annual projection of", "traditional life policies"),
            ("TradLife_A_EX1", "Nested projections for", "Solvency II capital"),
        )
    ):
        q = out(P(t, T("annual life", 0.1 + 0.3 * j), T("annual life", 0.6 + 0.3 * j)))
        y = 136 + j * 156 + 16 * (1 - q)
        rect(c, 494, y, 342, 140, (13, 28, 48), a * q, 12)
        txt(c, n, 516, y + 48, "M", 27, TEAL, a * q)
        txt(c, l1, 516, y + 86, "r", 22, MUTED, a * q)
        txt(c, l2, 516, y + 115, "r", 22, MUTED, a * q)
    curve(c, 258, 93, 484, 206, AMBER, a, r1)
    curve(c, 314, 345, 484, 362, AMBER, a, r2)


_rg = np.random.default_rng(3)
CL = [
    (cx + _rg.normal(0, 20), cy + _rg.normal(0, 20), k)
    for k, (cx, cy) in enumerate(((85, 90), (270, 110), (170, 225), (310, 250)))
    for _ in range(26)
]


def _hw():
    p = np.zeros((14, 41))
    p[:, 0] = 0.5
    for i in range(40):
        p[:, i + 1] = p[:, i] + 0.06 * (0.5 + 0.004 * i - p[:, i]) + 0.055 * _rg.normal(size=14)
    return p


HW = _hw()


def d_four(c, t, a, on):
    """full-width: 4 panels, on = list of local start times"""
    info = [
        ("assets", "22 May 2022", "Bond portfolios valued", "with QuantLib"),
        ("economic", "28 Aug 2022", "Hull-White short-rate", "simulation"),
        ("cluster", "10 Oct 2022", "Model point selection", "by cluster analysis"),
        ("economic_curves", "19 Nov 2022", "Curve and scenario algorithms", "from Gregor Fabjan’s project"),
    ]
    for i, (n, dt, l1, l2) in enumerate(info):
        s = t - on[i]
        q = out(P(s, 0, 0.5))
        e = out(P(t, 0.35 + i * 0.3, 0.95 + i * 0.3))
        rect(c, 97 + i * 442, 206 + 30 * (1 - e), 400, 558, (62, 88, 118), a * e * (1 - q), 20, 2)
        if q <= 0:
            continue
        b = a * q
        c.save()
        c.translate(96 + i * 442, 205 + 30 * (1 - q))
        rect(c, 0, 0, 402, 560, PANEL, b, 20)
        txt(c, dt, 28, 50, "m", 23, AMBER, b)
        txt(c, n, 28, 96, "M", 36, WHITE, b)
        txt(c, l1, 28, 495, "r", 24, MUTED, b)
        txt(c, l2, 28, 527, "r", 24, MUTED, b)
        c.translate(20, 125)
        if i == 0:
            line(c, 0, 310, 362, 310, LINE, b, 2)
            for k in range(12):
                h = (30 + (k * 37 % 23) + (190 if k == 11 else 95 if k in (4, 7) else 0)) * out(
                    P(s, 0.2 + k * 0.05, 0.7 + k * 0.05)
                )
                rect(c, 6 + k * 30, 310 - h, 21, h, TEAL, b, 3)
        elif i == 1:
            line(c, 0, 310, 362, 310, LINE, b, 2)
            for k, p in enumerate(HW):
                poly(
                    c,
                    [(j * 9, 290 - v * 260) for j, v in enumerate(p)],
                    (TEAL, BLUE, PURPLE)[k % 3],
                    b * 0.7,
                    2.2,
                    io(P(s, 0.2, 1.8)),
                )
        elif i == 2:
            for x, y, k in CL:
                m = P(s, 0.8, 1.3)
                circ(
                    c,
                    x - 10,
                    y,
                    6,
                    tuple(lerp(u, v, m) for u, v in zip(MUTED, (TEAL, AMBER, PURPLE, BLUE)[k])),
                    b * P(s, 0.1, 0.5),
                )
            for k, (x, y) in enumerate(((85, 90), (270, 110), (170, 225), (310, 250))):
                z = out(P(s, 1.1, 1.5))
                circ(c, x - 10, y, 58 * z, (TEAL, AMBER, PURPLE, BLUE)[k], b * z, 2.5)
        else:
            line(c, 0, 310, 362, 310, LINE, b, 2)
            u, r, T, y = SW
            for k, col in enumerate((BLUE, TEAL, AMBER)):
                poly(
                    c,
                    [(v * 6, 300 - (w * 100 * 52 + (k - 1) * 34 * (1 - math.exp(-v / 6)))) for v, w in zip(T, y)],
                    col,
                    b,
                    4,
                    io(P(s, 0.2 + 0.15 * k, 1.5 + 0.15 * k)),
                )
        c.restore()


# world
MX = lambda lon: 96 + (lon + 130) * 5.65
MY = lambda lat: 330 + (66 - lat) * 7.6


def _dots():
    ps = []
    for f in json.loads((film.dir / "land.json").read_text())["features"]:
        g = f["geometry"]
        for poly_ in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
            p = skia.Path()
            r = poly_[0]
            p.moveTo(*map(float, r[0][:2]))
            [p.lineTo(*map(float, v[:2])) for v in r[1:]]
            p.close()
            ps.append((p, p.getBounds()))
    s = skia.Surface(W, H)
    c = s.getCanvas()
    c.clear(0)
    for y in np.arange(334, 770, 12.0):
        for x in np.arange(96, 1826, 12.0):
            lon, lat = (x - 96) / 5.65 - 130, 66 - (y - 330) / 7.6
            if any(b.contains(lon, lat) and p.contains(lon, lat) for p, b in ps):
                circ(c, x, y, 3.6, (62, 88, 118), 1)
    return s.makeImageSnapshot()


DOTS = _dots()
CTY = [
    ("uslib", "United States", 12, "17 Aug", -98, 39, "the United States", (30, 74), 0),
    ("uklib", "United Kingdom", 7, "22 Aug", -2, 53, "the United Kingdom", (-54, -30), 1),
    ("jplib", "Japan", 9, "29 Aug", 138.5, 36.5, "Japan", (34, 74), 0.72),
    ("frlib", "France", 9, "13 Sep", 2.5, 46.5, "France", (-60, 66), 1),
    ("krlib", "Korea", 10, "21 Sep", 127.5, 37, "Korea", (-60, -28), 1),
    ("delib", "Germany", 10, "10 Oct", 10.5, 51.3, "Germany", (56, -36), 0),
]


def d_world(c, T, a):
    # the map waits, dim, then lights up west to east as the narrator says "went around the world"
    dim = 0.3 * out(P(T, WORLD[0] + 0.3, WORLD[0] + 1.2))
    sw = P(T, at("world", "lifelib went") - 0.2, at("world", "in just eight weeks") + 0.3)
    box = skia.Rect.MakeLTRB(0, 300, W, 790)
    lit = pt((255, 255, 255), a * 0.95)
    c.drawImage(DOTS, 0, 0, skia.SamplingOptions(), pt((255, 255, 255), a * dim))
    if 0 < sw < 1:
        x = lerp(60, 2200, sw)
        m = skia.Paint(
            Shader=skia.GradientShader.MakeLinear([(x - 330, 0), (x, 0)], [skia.ColorWHITE, skia.ColorTRANSPARENT]),
            BlendMode=skia.BlendMode.kDstIn,
        )
        c.saveLayer(box, None)
        c.drawImage(DOTS, 0, 0, skia.SamplingOptions(), lit)
        c.drawRect(box, m)
        c.restore()
    elif sw >= 1:
        c.drawImage(DOTS, 0, 0, skia.SamplingOptions(), lit)
    prev = None
    for lib, n, k, dt, lon, lat, w, (dx, dy), al in CTY:
        t0 = at("world", w) - 0.05
        s = T - t0
        x, y = MX(lon), MY(lat)
        if prev:
            h = abs(x - prev[0]) * 0.22 + 30
            pts = [(lerp(prev[0], x, u), lerp(prev[1], y, u) - h * 4 * u * (1 - u)) for u in np.linspace(0, 1, 40)]
            poly(c, pts, AMBER, a * 0.5, 2.5, io(P(s, -0.65, 0)))
        prev = (x, y)
        if s <= 0:
            continue
        r = P(s, 0, 0.9)
        circ(c, x, y, 10 + 60 * r, AMBER, a * (1 - r), 4)
        circ(c, x, y, 11 * out(P(s, 0, 0.3)), AMBER, a)
        q = out(P(s, 0.05, 0.45))
        lx, ly = x + dx, y + dy
        line(c, x, y, lerp(x, lx, q), lerp(y, ly, q), AMBER, a * 0.8, 2.5)
        bw = max(tw(lib, "M", 32), tw(f"{k} models · {dt}", "r", 22)) + 32
        bx = lx - al * bw
        by = ly - 40
        rect(c, bx, by, bw, 82, (12, 24, 42), a * q, 12)
        rect(c, bx, by, bw, 82, AMBER, a * q * 0.8, 12, 2)
        txt(c, lib, bx + 16, by + 37, "M", 32, WHITE, a * q)
        txt(c, f"{k} models · {dt}", bx + 16, by + 67, "r", 22, (190, 202, 218), a * q)


# ---------- shots ----------
w_ = at
E_ = lambda n: EN[n] + GAP * 0.55
S = [  # start, end, date/version, title, description lines, diagram, small note
    (
        w_("simplelife", "went live") - 0.1,
        E_("simplelife"),
        "1 January 2018 · v0.0.1",
        "simplelife",
        ["The first model: annual cash", "flow projection of term, whole", "life and endowment policies"],
        d_simple,
        "",
    ),
    (
        ST["ifrs"] - 0.35,
        w_("ifrs", "and an") - 0.05,
        "1 April 2018 · v0.0.5",
        "nestedlife",
        ["Projections within projections"],
        d_nested,
        "",
    ),
    (
        w_("ifrs", "and an") - 0.05,
        E_("ifrs"),
        "7 May 2018 · v0.0.6",
        "ifrs17sim",
        ["Simulating profit under IFRS 17,", "years before it took effect"],
        d_csm,
        "",
    ),
    (
        ST["solvency"] - 0.35,
        w_("solvency", "and Smith") - 0.25,
        "2 February 2019 · v0.0.10",
        "solvency2",
        ["Life-risk capital under", "Solvency II"],
        d_scr,
        "",
    ),
    (
        w_("solvency", "and Smith") - 0.25,
        E_("solvency") + 0.35,
        "27 December 2019 · v0.0.13",
        "smithwilson",
        ["Yield curves extended beyond", "the last market rate"],
        d_sw,
        "",
    ),
    (
        ST["fast"] - 0.05,
        w_("fast", "and with") - 0.1,
        "6 December 2020 · v0.0.15",
        "Models, rebuilt",
        ["From build scripts to models", "you read with one call"],
        d_tree,
        "",
    ),
    (
        w_("fast", "and with") - 0.1,
        E_("fast"),
        "14 February 2021 · v0.0.16",
        "fastlife",
        ["simplelife, reworked to run", "every policy in parallel"],
        d_fast,
        "",
    ),
    (
        ST["basic"] - 0.35,
        E_("basic"),
        "23 July 2021 · v0.1.1",
        "basiclife",
        ["A fresh start: monthly steps,", "and far simpler to read"],
        d_basic,
        "Based on a model contributed by Lewis Fogden",
    ),
    (
        ST["savings"] - 0.35,
        E_("savings"),
        "9 October 2021 · v0.3.0",
        "savings",
        ["Universal life, unit-linked,", "variable life and annuities"],
        d_mc,
        "",
    ),
    (
        ST["export"] - 0.35,
        w_("export", "and models") - 0.25,
        "13 May 2023 · v0.9.0",
        "ifrs17a",
        ["An IFRS 17 calculation engine", "in Python"],
        d_engine,
        "Based on Systemorph’s open-source engine",
    ),
    (
        w_("export", "and models") - 0.25,
        E_("export"),
        "19 August 2023 · v0.9.2",
        "Export to Python",
        ["Models become self-contained", "packages, independent of modelx"],
        d_export,
        "",
    ),
    (
        ST["applied"] - 0.35,
        w_("applied", "and in 2025") - 0.25,
        "7 July 2024 · v0.10.0",
        "appliedlife",
        ["A comprehensive model designed", "for real-world actuarial tasks"],
        d_applied,
        "",
    ),
    (
        w_("applied", "and in 2025") - 0.25,
        E_("applied"),
        "1 February 2025 · v0.11.0",
        "BasicTerm_SC",
        ["Optimized to be compiled", "with modelx-cython"],
        d_cython,
        "",
    ),
    (
        ST["annual"] - 0.35,
        E_("annual"),
        "17 May 2026 · v0.12.0",
        "annuallife",
        ["A new annual model that replaces", "simplelife and the old libraries", "built on it"],
        d_annual,
        "",
    ),
]
FOUR = (ST["four"] - 0.35, E_("four"))
FOUR_ON = [w_("four", s) - 0.2 - FOUR[0] for s in ("assets", "economic", "cluster", "and yield")]
WORLD = (ST["world"] - 0.35, E_("world") + 2.2)
RECAP = (WORLD[1], ST["end"] - 0.5)
MORPH = RECAP[1]
# playhead (time, month): arrive at month by time
KEY = (
    [
        (0, 0),
        (S[0][0], 0.05),
        (S[1][0] + 0.5, 3.0),
        (S[2][0] + 0.5, 4.2),
        (S[3][0] + 0.7, 13.05),
        (S[4][0] + 0.7, 23.85),
        (S[5][0] + 0.7, 35.15),
        (S[6][0] + 0.4, 37.45),
        (S[7][0] + 0.8, M(2021, 7, 23)),
        (S[8][0] + 0.5, M(2021, 10, 9)),
        (FOUR[0] + FOUR_ON[0] + 0.1, M(2022, 5, 22)),
        (FOUR[0] + FOUR_ON[1] + 0.1, M(2022, 8, 28)),
        (FOUR[0] + FOUR_ON[2] + 0.1, M(2022, 10, 10)),
        (FOUR[0] + FOUR_ON[3] + 0.1, M(2022, 11, 19)),
        (S[9][0] + 0.7, M(2023, 5, 13)),
        (S[10][0] + 0.5, M(2023, 8, 19)),
        (S[11][0] + 0.8, M(2024, 7, 7)),
        (S[12][0] + 0.6, M(2025, 2, 1)),
        (S[13][0] + 0.9, M(2026, 5, 17)),
        (at("annual", "and the old") + 0.5, M(2026, 6, 28)),
    ]
    + [
        (at("world", c[6]) + 0.1, m)
        for c, m in zip(
            CTY, (M(2026, 8, 17), M(2026, 8, 22), M(2026, 8, 29), M(2026, 9, 13), M(2026, 9, 21), M(2026, 10, 10))
        )
    ]
    + [(EN["world"] + 1.4, M(2026, 12, 27))]
)


def month(t):
    m = 0
    for (t0, m0), (t1, m1) in zip(KEY, KEY[1:]):
        if t >= t1:
            m = m1
            continue
        return lerp(m0, m1, io(P(t, max(t0, t1 - 1.05), t1)))
    return m


LIBC = [
    (0, 1),
    (3, 2),
    (4.15, 3),
    (13, 4),
    (23.8, 5),
    (37.4, 6),
    (M(2021, 7, 23), 7),
    (M(2021, 10, 9), 8),
    (M(2022, 5, 22), 9),
    (M(2022, 8, 28), 10),
    (M(2022, 10, 10), 11),
    (M(2022, 11, 19), 12),
    (M(2023, 5, 13), 13),
    (M(2024, 7, 7), 14),
    (M(2026, 5, 17), 15),
    (M(2026, 8, 17), 16),
    (M(2026, 8, 22), 17),
    (M(2026, 8, 29), 18),
    (M(2026, 9, 13), 19),
    (M(2026, 9, 21), 20),
    (M(2026, 10, 10), 21),
]
FEAT = [m for m, _ in LIBC]
MN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
FLAGS = [
    ("simplelife", 0, 3),
    ("nestedlife", 3, 2),
    ("ifrs17sim", 4.2, 1),
    ("solvency2", 13, 0),
    ("smithwilson", 23.85, 0),
    ("fastlife", 37.4, 2),
    ("basiclife", 42.7, 1),
    ("savings", 45.3, 0),
    ("assets", 52.7, 4),
    ("economic", 55.9, 3),
    ("cluster", 57.3, 2),
    ("economic_curves", 58.6, 1),
    ("ifrs17a", 64.4, 0),
    ("appliedlife", 78.2, 0),
    ("annuallife", M(2026, 5, 17), 0),
    ("uslib", M(2026, 8, 17), 1),
    ("uklib", M(2026, 8, 22), 2),
    ("jplib", M(2026, 8, 29), 3),
    ("frlib", M(2026, 9, 13), 4),
    ("krlib", M(2026, 9, 21), 5),
    ("delib", M(2026, 10, 10), 6),
]


def timeline(c, t):
    a = out(P(t, S[0][0] - 0.5, S[0][0] + 0.5))
    if a <= 0 or t > TOTAL:
        return
    z = io(P(t, RECAP[0] - 0.2, RECAP[0] + 1.4))
    mo_ = io(P(t, MORPH, MORPH + 1.3))
    ppm = 62 * (16 / 62) ** z
    now = lerp(month(t), 108, z)
    px = lerp(1180, 1824, z)
    ay = lerp(960, 905, z)
    k = lerp(118, 270, z) / 42
    X = lambda m: px + (m - now) * ppm
    f = a * (1 - P(t, MORPH, MORPH + 0.35))
    line(c, 0 if z < 1 else X(0), ay, px, ay, MUTED, f * 0.8, 2)
    line(c, px, ay, W, ay, LINE, f * (1 - z), 2)
    for y in range(2018, 2028):
        x = X((y - 2018) * 12)
        if -80 < x < W + 80 and y < 2027:
            line(c, x, ay, x, ay + 14, MUTED, f * 0.8, 2)
            txt(c, str(y), x + 10, ay + 42, "s", 27, WHITE if (y - 2018) * 12 <= now else DIM, f)
    # morph target
    L = 300 / 500
    lx, ly = W / 2 - 150, 120
    for i, v in enumerate(COM):
        x = X(i)
        w = ppm * 0.7
        if x > W + 5 or x + w < -5:
            continue
        h = v * k * out((now - i) / 0.8)
        bx, by, bw, bh, col = x + ppm * 0.15, ay - h, w, h, TEAL
        if mo_ > 0:
            j = min(42, i * 43 // 108)
            up = LOGO[j][1]
            bx, bw = lerp(bx, lx + (LOGO[j][0] + 2.5) * L, mo_), lerp(bw, 6.6 * L, mo_)
            bh = lerp(bh, up * L, mo_)
            by = lerp(by, ly + (227 - up) * L, mo_)
            col = tuple(lerp(p, q, mo_) for p, q in zip(TEAL, LC["b"]))
            if mo_ >= 1:
                continue
        rect(c, bx, by, bw, bh, col, a * lerp(0.8, 1, z), 2)
    for m in REL:
        if m <= now + 0.01 and -20 < X(m) < W:
            circ(c, X(m), ay, 5 * (1 - 0.4 * z), WHITE, f)
    for m in FEAT:
        if m <= now + 0.03 and -20 < X(m) < W:
            circ(c, X(m), ay, 9 * (1 - 0.35 * z), AMBER, f)
    g = f * (1 - z)
    rect(c, 1480, 1030, 14, 22, TEAL, f * 0.8, 2)
    txt(c, "commits per month", 1506, 1050, "r", 22, MUTED, f)
    circ(c, 1732, 1042, 5, WHITE, f)
    txt(c, "release", 1748, 1050, "r", 22, MUTED, f)
    if g > 0:
        line(c, px, ay, px, 822, AMBER, g, 2.5)
        m = clamp(now + 0.0001, 0, 107.99)
        s = f"{MN[int(m) % 12]} {2018 + int(m) // 12}"
        rect(c, px - 82, 782, 164, 44, AMBER, g, 10)
        txt(c, s, px, 813, "s", 27, (12, 22, 38), g, 0.5)
        n = max([v for q, v in LIBC if q <= now + 0.03] or [1])
        txt(c, "library" if n == 1 else "libraries", 1824, 88, "r", 28, MUTED, g, 1)
        txt(c, str(n), 1824 - tw("library" if n == 1 else "libraries", "r", 28) - 14, 88, "b", 46, TEAL, g, 1)
    if z > 0.5:
        for i, (n, m, l) in enumerate(FLAGS):
            q = f * out(P(t, RECAP[0] + 1.1 + i * 0.07, RECAP[0] + 1.5 + i * 0.07))
            y = 596 - l * 38
            x = X(m)
            r = m > 90
            line(c, x, y - 18, x, ay, AMBER, q * 0.4, 1.5)
            txt(c, n, x + (-9 if r else 9), y, "m", 23, WHITE, q, 1 if r else 0)


def shots(c, t):
    for s, e, dt, ti, de, fn, note in S:
        if not s <= t < e:
            continue
        lt = t - s
        a = out(P(lt, 0.02, 0.4)) * (1 - P(t, e - 0.28, e))
        u = 26 * (1 - out(P(lt, 0, 0.55)))
        txt(c, dt, 96, 262 + u, "m", 30, AMBER, a)
        z = 92
        while tw(ti, "b", z) > 740:
            z -= 2
        txt(c, ti, 92, 366 + u, "b", z, WHITE, a)
        for i, l in enumerate(de):
            txt(c, l, 96, 436 + i * 54 + u, "r", 38, (203, 213, 225), a * P(lt, 0.15, 0.5))
        if note:
            txt(c, note, 96, 436 + len(de) * 54 + 26 + u, "r", 25, MUTED, a * P(lt, 0.4, 0.8))
        c.save()
        c.translate(960, 150)
        fn(c, lt, a)
        c.restore()


def frame(c, t):
    c.drawImage(BG, 0, 0)
    # title -> first shot: logo chart travels to stage right
    s0, e0 = S[0][0], S[0][1]
    t1 = ST["simplelife"] - 0.3
    if t < e0:
        a = 1 - P(t, e0 - 0.28, e0)
        m = io(P(t, s0 - 0.6, s0 + 0.5))
        q = io(P(t, t1, t1 + 0.6))
        sz = lerp(0.74, 1.16, m)
        x = lerp(W / 2 - 250 * 0.74, 1130, m)
        y = lerp(110, 150, m)
        al = a * lerp(1, 0.0, q if m == 0 else 1 - m) if t < s0 else a
        dq = P(t, t1, t1 + 0.5) * (1 - P(t, s0 - 0.75, s0 - 0.35))
        cashchart(c, x, y, sz, t - 0.15, a * (1 - 0.0 * dq))
        b = 1 - P(t, t1 - 0.1, t1 + 0.35)
        v = out(P(t, 0.7, 1.5))
        txt(c, "lifelib", W / 2, 690 + 30 * (1 - v), "b", 190, WHITE, b * v, 0.5)
        v = out(P(t, 1.7, 2.5))
        txt(c, "A look back, 2018 – 2026", W / 2, 790 + 20 * (1 - v), "s", 50, TEAL, b * v, 0.5)
        v = out(P(t, 2.6, 3.4))
        txt(c, "Open-source actuarial models in Python", W / 2, 862, "r", 34, MUTED, b * v, 0.5)
        # big date
        v = out(P(t, t1 + 0.35, t1 + 0.9)) * (1 - P(t, s0 - 0.75, s0 - 0.4))
        txt(c, "1 January 2018", W / 2, 690 + 24 * (1 - out(P(t, t1 + 0.35, t1 + 0.9))), "b", 128, WHITE, v, 0.5)
        n = int(clamp((t - t1 - 0.8) * 26, 0, 22))
        s = "$ pip install lifelib"[:n]
        txt(c, s, W / 2 - tw("$ pip install lifelib", "m", 44) / 2, 790, "m", 44, AMBER, v)
    timeline(c, t)
    shots(c, t)
    if FOUR[0] <= t < FOUR[1]:
        lt = t - FOUR[0]
        a = out(P(lt, 0, 0.4)) * (1 - P(t, FOUR[1] - 0.28, FOUR[1]))
        txt(c, "2022: four new libraries in six months", 94, 142, "b", 66, WHITE, a)
        d_four(c, lt, a, FOUR_ON)
    if WORLD[0] <= t < WORLD[1]:
        lt = t - WORLD[0]
        a = out(P(lt, 0, 0.5)) * (1 - P(t, WORLD[1] - 0.3, WORLD[1]))
        txt(c, "2026: around the world in eight weeks", 94, 142, "b", 66, WHITE, a)
        txt(
            c,
            "Six new libraries of reference models for each country’s insurance products",
            96,
            204,
            "r",
            34,
            (203, 213, 225),
            a * P(lt, 0.4, 0.9),
        )
        d_world(c, t, a)
        q = a * out(P(t, EN["world"] + 0.15, EN["world"] + 0.7))
        k = out(P(t, at("world", "accelerated") - 0.1, at("world", "accelerated") + 0.45))
        s = "Accelerated by AI"
        w = tw(s, "s", 27) + 78
        x = 1824 - w + 18 * (1 - k)
        rect(c, x, 168, w, 52, (12, 24, 42), a * k, 26)
        rect(c, x, 168, w, 52, PURPLE, a * k, 26, 2)
        sparkle(c, x + 31, 194, 11, PURPLE, a * k)
        txt(c, s, x + 54, 203, "s", 27, WHITE, a * k)
        txt(
            c,
            "57 reference models in draft, and by December 38 in-force models beside them",
            96,
            256,
            "s",
            30,
            AMBER,
            q,
        )
    if RECAP[0] <= t < RECAP[1] + 0.5:
        lt = t - RECAP[0]
        a = 1 - P(t, RECAP[1], RECAP[1] + 0.4)
        u = out(P(lt, 0.9, 2.6))
        for i, (n, l) in enumerate(
            (
                (f"{round(lerp(1, 21, u))}", "libraries"),
                ("1" if lt < 2.45 else f"{round(lerp(1, 120, out(P(lt, 2.4, 4.4))))}+", "models"),
                (f"{round(56 * u)}", "releases on PyPI"),
                (f"{round(HIST['ncommit'] * u)}", "commits"),
            )
        ):
            q = a * out(P(lt, 0.6 + i * 0.12, 1.1 + i * 0.12))
            x = 96 + i * 452
            txt(c, n, x, 170, "b", 118, (TEAL, AMBER, WHITE, WHITE)[i], q)
            txt(c, l, x + 4, 222, "r", 32, MUTED, q)
    if t >= MORPH:
        lt = t - MORPH
        L = 0.6
        if lt >= 1.3:
            cashchart(c, W / 2 - 150, 120, L, 9, 1, True) if lt > 3 else None
        if 1.0 <= lt:
            # outgoings and net line join the morphed bars
            tt = lt - 1.0
            if lt >= 1.3 and lt <= 3:
                for bx, up, _ in LOGO:
                    rect(c, W / 2 - 150 + (bx + 2.5) * L, 120 + (227 - up) * L, 6.6 * L, up * L, LC["b"])
            if lt <= 3:
                cashchart(c, W / 2 - 150, 120, L, tt * 1.25, P(tt, 0, 0.2), False)
        v = out(P(lt, 0.9, 1.6))
        txt(c, "lifelib", W / 2, 590 + 24 * (1 - v), "b", 170, WHITE, v, 0.5)
        v = out(P(lt, 1.3, 2.0))
        txt(c, "Thank you to every contributor and user", W / 2, 678, "s", 44, TEAL, v, 0.5)
        v = out(P(lt, 1.9, 2.6))
        rect(c, W / 2 - 330, 748, 660, 92, (12, 22, 38), v, 16)
        rect(c, W / 2 - 330, 748, 660, 92, TEAL, v, 16, 3)
        txt(c, "$ pip install lifelib", W / 2, 808, "M", 42, WHITE, v, 0.5)
        v = out(P(lt, 2.4, 3.1))
        txt(c, "lifelib.io   ·   github.com/lifelib-dev/lifelib", W / 2, 920, "r", 34, MUTED, v, 0.5)
        film.fade(c, t)
