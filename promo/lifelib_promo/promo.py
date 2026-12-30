import math, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30

# Pillow ignores ink alpha for text on this build: draw text through a mask instead
_orig_text = ImageDraw.ImageDraw.text


def _alpha_text(self, xy, text, fill=None, font=None, anchor=None, **kw):
    if not isinstance(fill, tuple) or len(fill) < 4 or fill[3] >= 255:
        return _orig_text(self, xy, text, fill=fill, font=font, anchor=anchor, **kw)
    if fill[3] <= 0:
        return
    l, t, r, b = self.textbbox(xy, text, font=font, anchor=anchor)
    l, t = int(math.floor(l)) - 2, int(math.floor(t)) - 2
    r, b = int(math.ceil(r)) + 2, int(math.ceil(b)) + 2
    mask = Image.new("L", (r - l, b - t), 0)
    ImageDraw.Draw(mask).text((xy[0] - l, xy[1] - t), text, fill=255, font=font, anchor=anchor)
    mask = mask.point(lambda v: v * fill[3] // 255)
    self._image.paste(
        Image.new(self._image.mode, mask.size, tuple(fill[:3]) + ((255,) if self._image.mode == "RGBA" else ())),
        (l, t),
        mask,
    )


ImageDraw.ImageDraw.text = _alpha_text

OUT = sys.argv[1] if len(sys.argv) > 1 else "lifelib_promo.mp4"
ONLY = float(sys.argv[2]) if len(sys.argv) > 2 else None  # render single still at t

FD = "/usr/share/fonts/truetype/"


def font(name, size):
    import glob

    p = glob.glob(f"/usr/share/fonts/**/{name}", recursive=True)[0]
    return ImageFont.truetype(p, size)


INTER_B = lambda s: font("Inter-Bold.otf", s) if _has("Inter-Bold.otf") else font("DejaVuSans-Bold.ttf", s)


def _has(n):
    import glob

    return bool(glob.glob(f"/usr/share/fonts/**/{n}", recursive=True))


SANS_B = "Inter-Bold.otf" if _has("Inter-Bold.otf") else "DejaVuSans-Bold.ttf"
SANS_SB = "Inter-SemiBold.otf" if _has("Inter-SemiBold.otf") else SANS_B
SANS = "Inter-Regular.otf" if _has("Inter-Regular.otf") else "DejaVuSans.ttf"
MONO = "JetBrainsMono-Regular.ttf"
MONO_B = "JetBrainsMono-Bold.ttf"
_fc = {}


def F(name, size):
    k = (name, size)
    if k not in _fc:
        _fc[k] = font(name, size)
    return _fc[k]


BG1 = np.array([10, 18, 36])
BG2 = np.array([16, 44, 66])
TEAL = (45, 212, 191)
AMBER = (251, 191, 36)
WHITE = (241, 245, 249)
MUTED = (148, 163, 184)
RED = (248, 113, 113)
BLUE = (96, 165, 250)
PURPLE = (192, 132, 252)

# background gradient + subtle grid
yy, xx = np.mgrid[0:H, 0:W]
g = (xx / W * 0.4 + yy / H * 0.6)[..., None]
BG = (BG1 * (1 - g) + BG2 * g).astype(np.uint8)
grid = (xx % 60 == 0) | (yy % 60 == 0)
BG[grid] = np.clip(BG[grid].astype(int) + 8, 0, 255)
BG_IMG = Image.fromarray(BG, "RGB")


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def prog(t, a, b):
    return clamp((t - a) / (b - a))


def mix(c, a):  # fade color toward background-ish via alpha
    return tuple(int(v) for v in c) + (int(255 * clamp(a)),)


def text_c(d, xy, s, f, fill, a=1.0, anchor="mm"):
    d.text(xy, s, font=f, fill=mix(fill, a), anchor=anchor)


def fade_scene(t, a, b, fin=0.5, fout=0.5, off=0.3):
    """alpha for a scene living in [a,b]; fade-in starts after previous scene has gone"""
    return min(ease(prog(t, a + off, a + off + fin)), 1 - ease_io(prog(t, b - fout, b)))


def logo_mark(d, cx, cy, s, a):
    # stylised stacked bars "cashflow" mark
    hs = [0.45, 0.7, 1.0, 0.8]
    cols = [TEAL, TEAL, AMBER, TEAL]
    bw = s * 0.18
    gap = s * 0.08
    x0 = cx - (4 * bw + 3 * gap) / 2
    for i, (h, c) in enumerate(zip(hs, cols)):
        x = x0 + i * (bw + gap)
        d.rounded_rectangle([x, cy + s / 2 - s * h, x + bw, cy + s / 2], radius=bw * 0.3, fill=mix(c, a))


# ---------------- scenes ----------------
def s_title(d, t):
    A = fade_scene(t, 0, 4.6, 0.01, 0.6, 0.0)
    if A <= 0:
        return
    p = ease(prog(t, 0.2, 1.4))
    logo_mark(d, W / 2, 380 - 30 * (1 - p), 170 * (0.6 + 0.4 * p), A * p)
    p2 = ease(prog(t, 0.7, 1.8))
    text_c(d, (W / 2, 580 + 40 * (1 - p2)), "lifelib", F(SANS_B, 170), WHITE, A * p2)
    p3 = ease(prog(t, 1.5, 2.5))
    text_c(d, (W / 2, 720 + 30 * (1 - p3)), "Actuarial models in Python", F(SANS, 58), TEAL, A * p3)
    p4 = ease(prog(t, 2.3, 3.2))
    text_c(d, (W / 2, 810), "open source  ·  MIT licensed", F(SANS, 34), MUTED, A * p4)


def s_problem(d, t):
    a, b = 4.3, 10.6
    A = fade_scene(t, a, b, 0.5, 0.6)
    if A <= 0:
        return
    lt = t - a
    text_c(
        d,
        (W / 2, 150),
        "Still running life models in spreadsheets?",
        F(SANS_B, 64),
        WHITE,
        A * ease(prog(lt, 0.1, 0.8)),
    )
    # spreadsheet grid
    rows, cols = 9, 8
    cw, ch = 150, 52
    gx = W / 2 - cols * cw / 2
    gy = 260
    rnd = random.Random(3)
    errs = {(2, 5): "#REF!", (4, 2): "#VALUE!", (6, 6): "#DIV/0!", (7, 3): "#N/A", (1, 1): "#NAME?"}
    gp = ease(prog(lt, 0.4, 1.4))
    for r in range(rows):
        for c in range(cols):
            x = gx + c * cw
            y = gy + r * ch
            cell_a = A * gp
            hdr = r == 0 or c == 0
            fillc = (30, 41, 59) if hdr else (22, 33, 52)
            d.rectangle([x, y, x + cw - 3, y + ch - 3], fill=mix(fillc, cell_a), outline=mix((51, 65, 85), cell_a))
            if r == 0 and c > 0:
                text_c(d, (x + cw / 2, y + ch / 2), chr(64 + c), F(MONO, 24), MUTED, cell_a)
            elif c == 0 and r > 0:
                text_c(d, (x + cw / 2, y + ch / 2), str(r), F(MONO, 24), MUTED, cell_a)
            elif r == 0 and c == 0:
                pass
            else:
                key = (r, c)
                i = list(errs).index(key) if key in errs else -1
                if i >= 0 and lt > 1.8 + i * 0.35:
                    ea = A * ease(prog(lt, 1.8 + i * 0.35, 2.1 + i * 0.35))
                    d.rectangle(
                        [x, y, x + cw - 3, y + ch - 3], fill=mix((90, 30, 40), ea), outline=mix(RED, ea), width=2
                    )
                    text_c(d, (x + cw / 2, y + ch / 2), errs[key], F(MONO_B, 24), RED, ea)
                else:
                    v = rnd.random() * 9000
                    text_c(d, (x + cw - 14, y + ch / 2), f"{v:,.0f}", F(MONO, 22), (203, 213, 225), cell_a * 0.8, "rm")
    pains = ["Hidden formula errors", "Painful version control", "No automated testing"]
    for i, s in enumerate(pains):
        pp = ease(prog(lt, 3.0 + i * 0.4, 3.5 + i * 0.4))
        x = W / 2 - 560 + i * 560
        f = F(SANS_SB, 40)
        fx = F("DejaVuSans-Bold.ttf", 38)
        wt = d.textlength(s, font=f) + 60
        sx = x - wt / 2
        yy_ = 870 + 20 * (1 - pp)
        d.text((sx, yy_), "✕", font=fx, fill=mix(RED, A * pp), anchor="lm")
        d.text((sx + 60, yy_), s, font=f, fill=mix((252, 165, 165), A * pp), anchor="lm")


CODE = [
    ("$ ", "pip install lifelib", "shell"),
    ("", "", "blank"),
    (">>> ", "import lifelib", "py"),
    (">>> ", 'lifelib.create("basiclife", "mylife")', "py"),
    ("", "", "blank"),
    (">>> ", "import modelx as mx", "py"),
    (">>> ", 'model = mx.read_model("mylife/BasicTerm_S")', "py"),
    (">>> ", "model.Projection.result_pv()", "py"),
]
KW = {"import": PURPLE, "as": PURPLE, "pip": TEAL, "install": TEAL}


def draw_code_line(d, x, y, prompt, s, f):
    d.text((x, y), prompt, font=f, fill=mix(MUTED, 1))
    x += d.textlength(prompt, font=f)
    # simple tokeniser
    import re

    for tok in re.findall(r'"[^"]*"?|\w+|\W', s):
        if tok.startswith('"'):
            col = AMBER
        elif tok in KW:
            col = KW[tok]
        elif tok in ("lifelib", "mx", "modelx"):
            col = TEAL
        elif tok in ("create", "read_model", "result_pv"):
            col = BLUE
        else:
            col = WHITE
        d.text((x, y), tok, font=f, fill=mix(col, 1))
        x += d.textlength(tok, font=f)
    return x


def s_code(d, t, img):
    a, b = 10.3, 18.6
    A = fade_scene(t, a, b, 0.5, 0.6)
    if A <= 0:
        return
    lt = t - a
    text_c(
        d,
        (W / 2, 130),
        "Real actuarial models in a few lines of Python",
        F(SANS_B, 60),
        WHITE,
        A * ease(prog(lt, 0.1, 0.8)),
    )
    # editor window on separate layer for alpha
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = 260, 215, W - 260, 940
    ld.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(13, 20, 33, 245), outline=(51, 65, 85, 255), width=2)
    ld.rounded_rectangle([x0, y0, x1, y0 + 56], radius=22, fill=(30, 41, 59, 255))
    ld.rectangle([x0, y0 + 30, x1, y0 + 56], fill=(30, 41, 59, 255))
    for i, c in enumerate([(248, 113, 113), (251, 191, 36), (74, 222, 128)]):
        ld.ellipse([x0 + 28 + i * 34, y0 + 18, x0 + 48 + i * 34, y0 + 38], fill=c + (255,))
    ld.text(((x0 + x1) / 2, y0 + 28), "IPython", font=F(SANS, 26), fill=MUTED + (255,), anchor="mm")
    f = F(MONO, 38)
    # typing
    cps = 48.0
    start = 0.7
    tcur = start
    y = y0 + 100
    cursor_xy = None
    for prompt, s, kind in CODE:
        if kind == "blank":
            y += 30
            tcur += 0.25
            continue
        n = int(clamp((lt - tcur) * cps, 0, len(s)))
        if lt >= tcur:
            ex = draw_code_line(ld, x0 + 50, y, prompt, s[:n], f)
            if n < len(s):
                cursor_xy = (ex, y)
        tcur += len(s) / cps + 0.25
        y += 66
    if lt > tcur:  # output table
        op = ease(prog(lt, tcur, tcur + 0.6))
        fo = F(MONO, 30)
        rows = [
            ("", "Premiums", "Claims", "Expenses", "Commissions", "Net Cashflow"),
            ("Policy 1", "1,094", "-456", "-112", "-54", "472"),
        ]
        cx = [x0 + 50, x0 + 250, x0 + 450, x0 + 640, x0 + 840, x0 + 1090]
        for ri, r in enumerate(rows):
            for ci, v in enumerate(r):
                col = MUTED if ri == 0 else (TEAL if ci == 5 else WHITE)
                ld.text((cx[ci], y + 10 + ri * 48), v, font=fo, fill=mix(col, op))
        ld.text((x1, y1 + 30), "illustrative output", font=F(SANS, 22), fill=mix(MUTED, op * 0.8), anchor="rm")
    elif cursor_xy and int(lt * 3) % 2 == 0:
        ld.rectangle([cursor_xy[0] + 2, cursor_xy[1] + 4, cursor_xy[0] + 22, cursor_xy[1] + 46], fill=TEAL + (255,))
    elif cursor_xy is None and int(lt * 3) % 2 == 0:
        pass
    p = ease(prog(lt, 0.2, 0.9))
    layer = Image.eval(layer, lambda v: v)  # noop
    alpha = layer.getchannel("A").point(lambda v: int(v * A * p))
    layer.putalpha(alpha)
    img.alpha_composite(layer, (0, int(40 * (1 - p))))


def s_chart(d, t):
    a, b = 18.3, 24.6
    A = fade_scene(t, a, b, 0.5, 0.6)
    if A <= 0:
        return
    lt = t - a
    text_c(d, (W / 2, 130), "Project cashflows, month by month", F(SANS_B, 60), WHITE, A * ease(prog(lt, 0.1, 0.8)))
    x0, x1, yb, top = 240, W - 240, 700, 250
    d.line([x0, yb, x1, yb], fill=mix((100, 116, 139), A), width=2)
    N = 40
    bw = (x1 - x0) / N
    prem = [100 * (0.985**i) for i in range(N)]
    claims = [35 + 45 * (i / N) ** 1.3 + 6 * math.sin(i * 0.9) for i in range(N)]
    claims = [c * (0.985**i) for i, c in enumerate(claims)]
    scale = (yb - top) / 110
    grow = lt - 0.6
    net_pts = []
    for i in range(N):
        pi = ease(prog(grow, i * 0.06, i * 0.06 + 0.5))
        x = x0 + i * bw + bw * 0.18
        hp = prem[i] * scale * pi
        hc = claims[i] * scale * 0.9 * pi
        d.rectangle([x, yb - hp, x + bw * 0.64, yb], fill=mix(TEAL, A * 0.85))
        d.rectangle([x, yb, x + bw * 0.64, yb + hc * 0.75], fill=mix(RED, A * 0.75))
        if pi > 0:
            net_pts.append((x + bw * 0.32, yb - (prem[i] - claims[i] * 0.9 - 8) * scale * pi))
    if len(net_pts) > 1:
        d.line(net_pts, fill=mix(AMBER, A), width=6, joint="curve")
        lx, ly = net_pts[-1]
        d.ellipse([lx - 9, ly - 9, lx + 9, ly + 9], fill=mix(AMBER, A))
    # legend
    lp = A * ease(prog(lt, 1.0, 1.6))
    items = [(TEAL, "Premiums"), (RED, "Claims & expenses"), (AMBER, "Net cashflow")]
    ws = [50 + d.textlength(s, font=F(SANS, 34)) for _, s in items]
    lx = W / 2 - (sum(ws) + 70 * (len(ws) - 1)) / 2
    for (c, s), w in zip(items, ws):
        d.rounded_rectangle([lx, 940, lx + 34, 974], radius=6, fill=mix(c, lp))
        d.text((lx + 50, 957), s, font=F(SANS, 34), fill=mix(WHITE, lp), anchor="lm")
        lx += w + 70
    text_c(d, (x1, 1010), "illustrative", F(SANS, 22), MUTED, lp * 0.7, "rm")


LIBS = [
    ("basiclife", "Basic life cashflow models", TEAL),
    ("savings", "Savings products, cash values", TEAL),
    ("appliedlife", "Comprehensive projection model", TEAL),
    ("annuallife", "Annual projection model", TEAL),
    ("assets", "Bond portfolio models", BLUE),
    ("ifrs17a", "IFRS 17 calculation model", BLUE),
    ("economic", "Hull-White, G2++, LMM & TVOG", BLUE),
    ("economic_curves", "Economic scenario algorithms", BLUE),
    ("uslib", "U.S. reference products", AMBER),
    ("uklib", "UK reference products", AMBER),
    ("jplib", "Japanese reference products", AMBER),
    ("frlib", "French reference products", AMBER),
]


def s_libs(d, t):
    a, b = 24.3, 31.6
    A = fade_scene(t, a, b, 0.5, 0.6)
    if A <= 0:
        return
    lt = t - a
    text_c(
        d, (W / 2, 130), "A growing library of ready-to-use models", F(SANS_B, 60), WHITE, A * ease(prog(lt, 0.1, 0.8))
    )
    cols, tw, th, gx, gy = 4, 390, 170, 30, 30
    ox = W / 2 - (cols * tw + (cols - 1) * gx) / 2
    oy = 240
    for i, (name, desc, c) in enumerate(LIBS):
        r, cc = divmod(i, cols)
        p = ease(prog(lt, 0.6 + i * 0.13, 1.1 + i * 0.13))
        if p <= 0:
            continue
        x = ox + cc * (tw + gx)
        y = oy + r * (th + gy) + 30 * (1 - p)
        aa = A * p
        d.rounded_rectangle(
            [x, y, x + tw, y + th], radius=18, fill=mix((22, 33, 52), aa), outline=mix(c, aa * 0.9), width=3
        )
        d.rectangle([x + 24, y + 30, x + 30, y + 80], fill=mix(c, aa))
        fs = 38
        while d.textlength(name, font=F(MONO_B, fs)) > tw - 80:
            fs -= 2
        d.text((x + 50, y + 55), name, font=F(MONO_B, fs), fill=mix(WHITE, aa), anchor="lm")
        fs = 25
        while d.textlength(desc, font=F(SANS, fs)) > tw - 50:
            fs -= 1
        d.text((x + 28, y + 125), desc, font=F(SANS, fs), fill=mix(MUTED, aa), anchor="lm")
    p = A * ease(prog(lt, 2.6, 3.2))
    text_c(d, (W / 2, 900), "…plus German, Korean reference models, cluster analysis and more", F(SANS, 34), MUTED, p)
    legend = [(TEAL, "Liability models"), (BLUE, "Assets, IFRS 17 & economic"), (AMBER, "Country reference models")]
    ws = [38 + d.textlength(s, font=F(SANS, 30)) for _, s in legend]
    lx = W / 2 - (sum(ws) + 70 * (len(ws) - 1)) / 2
    for (c, s), w in zip(legend, ws):
        d.ellipse([lx, 970, lx + 24, 994], fill=mix(c, p))
        d.text((lx + 38, 982), s, font=F(SANS, 30), fill=mix(WHITE, p), anchor="lm")
        lx += w + 70


FEATS = [
    ("Python ecosystem", "Works with pandas, NumPy and SciPy"),
    ("Readable formulas", "Trace dependencies like spreadsheet cells"),
    ("Model governance", "Version control with git, automated testing"),
    ("Built on modelx", "Fast, object-oriented modeling in Python"),
]


def s_feats(d, t):
    a, b = 31.3, 38.1
    A = fade_scene(t, a, b, 0.5, 0.6)
    if A <= 0:
        return
    lt = t - a
    text_c(d, (W / 2, 150), "Built for modern actuarial teams", F(SANS_B, 64), WHITE, A * ease(prog(lt, 0.1, 0.8)))
    for i, (h, s) in enumerate(FEATS):
        p = ease(prog(lt, 0.6 + i * 0.4, 1.2 + i * 0.4))
        if p <= 0:
            continue
        r, c = divmod(i, 2)
        x = W / 2 - 790 + c * 820 + (-40 if c == 0 else 40) * (1 - p)
        y = 300 + r * 280
        aa = A * p
        d.rounded_rectangle(
            [x, y, x + 760, y + 230], radius=22, fill=mix((22, 33, 52), aa), outline=mix((51, 65, 85), aa), width=2
        )
        d.ellipse([x + 40, y + 50, x + 110, y + 120], fill=mix(TEAL, aa))
        d.text((x + 75, y + 85), "✓", font=F("DejaVuSans-Bold.ttf", 40), fill=mix((10, 18, 36), aa), anchor="mm")
        d.text((x + 140, y + 85), h, font=F(SANS_B, 46), fill=mix(WHITE, aa), anchor="lm")
        d.text((x + 140, y + 155), s, font=F(SANS, 30), fill=mix(MUTED, aa), anchor="lm")


def s_end(d, t):
    a = 37.8
    A = ease(prog(t, a + 0.3, a + 1.0))
    if A <= 0:
        return
    lt = t - a
    p = ease(prog(lt, 0.0, 0.9))
    tw_ = d.textlength("lifelib", font=F(SANS_B, 140))
    total = 130 + 40 + tw_
    lx0 = W / 2 - total / 2
    logo_mark(d, lx0 + 65, 290, 130, A * p)
    d.text((lx0 + 170, 300), "lifelib", font=F(SANS_B, 140), fill=mix(WHITE, A * p), anchor="lm")
    p2 = A * ease(prog(lt, 0.5, 1.2))
    text_c(d, (W / 2, 450), "Open-source actuarial models, tools and examples", F(SANS, 46), TEAL, p2)
    p3 = A * ease(prog(lt, 1.0, 1.7))
    bx0, bx1 = W / 2 - 360, W / 2 + 360
    d.rounded_rectangle([bx0, 540, bx1, 640], radius=16, fill=mix((13, 20, 33), p3), outline=mix(TEAL, p3), width=3)
    d.text((W / 2, 590), "$ pip install lifelib", font=F(MONO_B, 46), fill=mix(WHITE, p3), anchor="mm")
    p4 = A * ease(prog(lt, 1.5, 2.2))
    text_c(d, (W / 2, 740), "lifelib.io", F(SANS_B, 60), WHITE, p4)
    text_c(d, (W / 2, 820), "github.com/lifelib-dev/lifelib", F(MONO, 38), MUTED, p4)
    p5 = A * ease(prog(lt, 2.0, 2.7))
    text_c(d, (W / 2, 940), "Free & open source  ·  MIT License  ·  Powered by modelx", F(SANS, 32), MUTED, p5)


DUR = 44.0


def frame(t):
    img = BG_IMG.convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    s_title(d, t)
    s_problem(d, t)
    s_code(d, t, img)
    d = ImageDraw.Draw(img, "RGBA")
    s_chart(d, t)
    s_libs(d, t)
    s_feats(d, t)
    s_end(d, t)
    # final fade to black
    fo = prog(t, DUR - 0.8, DUR)
    if fo > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))
    return img.convert("RGB")


if ONLY is not None:
    frame(ONLY).save(OUT)
    sys.exit()

ff = subprocess.Popen(
    [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        OUT,
    ],
    stdin=subprocess.PIPE,
)
import json, os

HOLDS = json.load(open("holds.json")) if os.path.exists("holds.json") else []  # [[sb_time, seconds], ...]


def sb_time(r):
    """map real time -> storyboard time, freezing at each hold point"""
    for at, hold in sorted(HOLDS):
        if r <= at:
            return r
        if r <= at + hold:
            return at
        r -= hold
    return r


REAL_DUR = DUR + sum(h for _, h in HOLDS)
n = int(round(REAL_DUR * FPS))
for i in range(n):
    ff.stdin.write(frame(sb_time(i / FPS)).tobytes())
    if i % 150 == 0:
        print(i, n, flush=True)
ff.stdin.close()
ff.wait()
print("done")
