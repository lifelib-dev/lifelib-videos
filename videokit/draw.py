"""The look that the videos share: palette, fonts, easing, and shapes drawn with skia.

Coordinates are pixels of a 1920 x 1080 frame, c is a skia canvas, and a is an opacity from 0 to 1.
Everything here is imported into scenes.py by `from videokit import *`.
"""

import math
from pathlib import Path

import skia

_HERE = Path(__file__).parent
W, H, FPS = 1920, 1080, 30

# ---------- easing ----------
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
P = lambda t, a, b: clamp((t - a) / (b - a)) if b > a else float(t >= a)  # progress of t from a to b, as 0 to 1
out = lambda x: 1 - (1 - clamp(x)) ** 3  # starts fast, settles gently
io = lambda x: (lambda v: v * v * v * (v * (6 * v - 15) + 10))(clamp(x))  # slow at both ends
lerp = lambda a, b, p: a + (b - a) * p
mix = lambda u, v, p: tuple(lerp(x, y, p) for x, y in zip(u, v))  # lerp for colours
ap = lambda t, t0, d=0.5: out(P(t, t0, t0 + d))  # something appears at t0, over d seconds


def month_at(t, keys):
    """a value that eases through (time, value) keys, and holds before the first and after the last"""
    v = keys[0][1]
    for (t0, m0), (t1, m1) in zip(keys, keys[1:]):
        if t >= t0:
            v = lerp(m0, m1, io(P(t, t0, t1)))
    return v


# ---------- palette ----------
TEAL, AMBER, WHITE, MUTED = (45, 212, 191), (251, 191, 36), (241, 245, 249), (148, 163, 184)
RED, BLUE, PURPLE, GREEN = (248, 113, 113), (96, 165, 250), (180, 140, 250), (74, 200, 130)
LIME, PINK = (190, 235, 80), (244, 130, 190)
PANEL, LINE, DIM, SOFT, INK, DARK = (
    (20, 32, 54),
    (52, 68, 92),
    (70, 88, 112),
    (203, 213, 225),
    (12, 22, 38),
    (13, 28, 48),
)


# ---------- text ----------
def _face(name):
    face = skia.Typeface.MakeFromFile(str(_HERE / "fonts" / name))
    if face is None:
        raise FileNotFoundError(f"cannot read the font {name}")
    return face


TF = dict(
    b=_face("InterDisplay-Bold.otf"),
    s=_face("Inter-SemiBold.otf"),
    r=_face("Inter-Regular.otf"),
    m=_face("JetBrainsMono-Regular.ttf"),
    M=_face("JetBrainsMono-Bold.ttf"),
)
_f = {}


def F(k, s):
    """a font: k is b bold, s semibold, r regular, m mono or M mono bold, and s the size"""
    if (k, s) not in _f:
        f = skia.Font(TF[k], s)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        _f[k, s] = f
    return _f[k, s]


def tw(s, k, z):
    """the width of a text"""
    return F(k, z).measureText(s)


def txt(c, s, x, y, k, z, col=WHITE, a=1.0, al=0):
    """al 0 left, .5 centre, 1 right; y = baseline"""
    if a > 0.004:
        c.drawString(s, x - al * tw(s, k, z), y, F(k, z), pt(col, a))


def wrap(c, ls, x, y, k, z, col, a, al=0, lh=1.36):
    """several lines of text, one under the other"""
    for i, l in enumerate(ls):
        txt(c, l, x, y + i * z * lh, k, z, col, a, al)


usd = lambda v, d=0: f"{'−' if v < 0 else ''}${abs(v):,.{d}f}"


# ---------- basic shapes ----------
def pt(col, a=1.0, w=0, cap=False, dash=None):
    """a paint: a fill, or a stroke of width w"""
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*[int(v) for v in col[:3]], int(255 * clamp(a))))
    if w:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
        if dash:
            p.setPathEffect(skia.DashPathEffect.Make(dash, 0))
    return p


def rect(c, x, y, w, h, col, a=1.0, r=0, sw=0):
    if a > 0.004 and w > 0 and h > 0:
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, pt(col, a, sw))


def circ(c, x, y, r, col, a=1.0, sw=0):
    if a > 0.004 and r > 0:
        c.drawCircle(x, y, r, pt(col, a, sw))


def line(c, x0, y0, x1, y1, col, a=1.0, w=2, dash=None):
    if a > 0.004:
        c.drawLine(x0, y0, x1, y1, pt(col, a, w, True, dash))


def poly(c, pts, col, a=1.0, w=3, p=1.0, dash=None):
    """polyline revealed up to fraction p"""
    if a < 0.004 or p <= 0 or len(pts) < 2:
        return
    n = p * (len(pts) - 1)
    k = int(n)
    q = [tuple(v) for v in pts[: k + 1]]
    if k < len(pts) - 1:
        q.append((lerp(pts[k][0], pts[k + 1][0], n - k), lerp(pts[k][1], pts[k + 1][1], n - k)))
    path = skia.Path()
    path.moveTo(*q[0])
    for v in q[1:]:
        path.lineTo(*v)
    c.drawPath(path, pt(col, a, w, True, dash))
    return q[-1]


def area(c, up, lo, col, a):
    """the area between two polylines"""
    if len(up) < 2 or a < 0.004:
        return
    p = skia.Path()
    p.moveTo(*up[0])
    for v in up[1:]:
        p.lineTo(*v)
    for v in reversed(lo):
        p.lineTo(*v)
    p.close()
    c.drawPath(p, pt(col, a))


def arrow(c, x0, y0, x1, y1, col, a=1.0, w=3, p=1.0):
    """a straight arrow, drawn up to fraction p"""
    if a < 0.004 or p <= 0:
        return
    x1, y1 = lerp(x0, x1, p), lerp(y0, y1, p)
    line(c, x0, y0, x1, y1, col, a, w)
    an = math.atan2(y1 - y0, x1 - x0)
    for s in (2.6, -2.6):
        line(c, x1, y1, x1 + 13 * math.cos(an + s), y1 + 13 * math.sin(an + s), col, a, w)


def brace(c, x, y0, y1, col, a, w=3):
    """a square bracket along a height"""
    if y1 - y0 > 2:
        line(c, x, y0, x, y1, col, a, w)
        line(c, x - 9, y0, x, y0, col, a, w)
        line(c, x - 9, y1, x, y1, col, a, w)


def hatch(c, x, y, w, h, col, a):
    """a box filled with diagonal lines"""
    if h < 1 or w < 1 or a < 0.004:
        return
    rect(c, x, y, w, h, col, a * 0.14)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    k = 0
    while k < w + h:
        line(c, x + k, y, x + k - h, y + h, col, a * 0.38, 2)
        k += 24
    c.restore()


# ---------- icons and labels ----------
def card(c, x, y, w, h, col=None, a=1.0, r=14, fill=PANEL, sw=2):
    rect(c, x, y, w, h, fill, a, r)
    if col:
        rect(c, x, y, w, h, col, a * 0.8, r, sw)


def pill(c, x, y, s, col, a, z=25, fill=INK):
    """a rounded label; returns its width"""
    w = tw(s, "s", z) + 44
    rect(c, x, y, w, z * 2, fill, a, z)
    rect(c, x, y, w, z * 2, col, a, z, 2.5)
    txt(c, s, x + 22, y + z * 1.36, "s", z, WHITE, a)
    return w


def head(c, t, a, t0, kick, title, k="s"):
    """the heading of a scene: a small amber line, and the title under it"""
    u = 22 * (1 - out(P(t, t0, t0 + 0.55)))
    txt(c, kick, 96, 96 + u, k, 28, AMBER, a)
    txt(c, title, 93, 174 + u, "b", 66, WHITE, a)


def check(c, x, y, s, col, a=1.0, p=1.0, w=4):
    poly(c, [(x - s, y), (x - s * 0.3, y + s * 0.7), (x + s, y - s * 0.7)], col, a, w, p)


def sparkle(c, x, y, r, col, a):
    p = skia.Path()
    for i in range(8):
        an = -math.pi / 2 + i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.3
        (p.moveTo if i == 0 else p.lineTo)(x + rr * math.cos(an), y + rr * math.sin(an))
    p.close()
    if a > 0.004:
        c.drawPath(p, pt(col, a))


def lock(c, x, y, s, col, a=1.0):
    """a small padlock, s = body width, (x, y) = centre of the body"""
    rect(c, x - s / 2, y - s * 0.35, s, s * 0.8, col, a, s * 0.15)
    c.drawArc(skia.Rect.MakeXYWH(x - s * 0.3, y - s * 0.85, s * 0.6, s * 0.9), 180, 180, False, pt(col, a, s * 0.16))


# ---------- an account: a container with a liquid in it, and money running through pipes ----------
def cup(x, y, w, h, r=26):
    """an open container: straight sides, rounded bottom corners"""
    p = skia.Path()
    p.moveTo(x, y)
    p.lineTo(x, y + h - r)
    p.quadTo(x, y + h, x + r, y + h)
    p.lineTo(x + w - r, y + h)
    p.quadTo(x + w, y + h, x + w, y + h - r)
    p.lineTo(x + w, y)
    return p


def liquid(c, x, y, w, h, lev, t, a, col=TEAL, r=26):
    """fill the container up to lev px, with a moving surface"""
    if a < 0.004 or lev <= 0.5:
        return
    c.save()
    c.clipPath(cup(x, y - 40, w, h + 40, r), True)
    am = min(5, lev * 0.25)
    p = skia.Path()
    s = y + h - lev
    p.moveTo(x, y + h)
    for i in range(41):
        u = i / 40
        p.lineTo(x + w * u, s + am * math.sin(u * 9 + t * 2.4) * 0.7 + am * math.sin(u * 5 - t * 1.7) * 0.5)
    p.lineTo(x + w, y + h)
    p.close()
    g = skia.Paint(
        AntiAlias=True,
        Shader=skia.GradientShader.MakeLinear(
            [(0, s), (0, y + h)],
            [skia.Color(*col, int(235 * a)), skia.Color(*[int(v * 0.5) for v in col], int(235 * a))],
        ),
    )
    c.drawPath(p, g)
    c.restore()


def tank(c, x, y, w, h, lev, t, a, col=TEAL):
    c.drawPath(cup(x, y, w, h), pt(INK, a * 0.6))
    liquid(c, x, y, w, h, lev, t, a, col)
    c.drawPath(cup(x, y, w, h), pt(SOFT, a * 0.85, 5, True))


def pipe(c, pts, t, col, a, n=5, sp=0.45, r=7, part="line dots"):
    """dots running along a polyline; pipes that meet are drawn lines first, then dots"""
    if a < 0.004:
        return
    if "line" in part:
        poly(c, pts, LINE, a, 4)
    if "dots" not in part:
        return
    L = [math.dist(p, q) for p, q in zip(pts, pts[1:])]
    S_ = sum(L)
    for i in range(n):
        v = (t * sp + i / n) % 1
        d = v * S_
        k = 0
        while k < len(L) - 1 and d > L[k]:
            d -= L[k]
            k += 1
        f = d / L[k]
        circ(
            c,
            lerp(pts[k][0], pts[k + 1][0], f),
            lerp(pts[k][1], pts[k + 1][1], f),
            r,
            col,
            a * min(1, math.sin(math.pi * v) * 2.5),
        )


# ---------- a made-up stock market, for scenes that only need to look like one ----------
JAG = [
    0,
    0.05,
    0.02,
    0.09,
    0.05,
    0.13,
    0.1,
    0.19,
    0.13,
    0.17,
    0.26,
    0.21,
    0.3,
    0.24,
    0.34,
    0.3,
    0.41,
    0.33,
    0.29,
    0.4,
    0.47,
    0.42,
    0.53,
    0.5,
    0.61,
]
wig = (
    lambda u: 0.55 * math.sin(u * 7.3 + 0.4)
    + 0.4 * math.sin(u * 15.1 + 2.0)
    + 0.28 * math.sin(u * 29.7 + 1.0)
    + 0.16 * math.sin(u * 53.0 + 0.5)
)


# ---------- background and logo ----------
def _bg():
    s = skia.Surface(W, H)
    c = s.getCanvas()
    p = skia.Paint(
        Dither=True,
        Shader=skia.GradientShader.MakeLinear([(0, 0), (W * 0.5, H)], [skia.Color(9, 16, 33), skia.Color(14, 38, 58)]),
    )
    c.drawPaint(p)
    return s.makeImageSnapshot()


BG = _bg()
LOGO_FILE = _HERE / "logo.png"
LOGO = skia.Image.open(str(LOGO_FILE))
