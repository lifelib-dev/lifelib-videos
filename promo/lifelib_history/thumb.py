"""The thumbnail of the lifelib history video. LinkedIn can lay a play button over the middle, so the middle holds only the arrow between the two years."""

import skia
from scenes import *

PAST = (160, 175, 198)  # PAST: the first year sits back, so the eye lands on today


def lockup(c, y, s=0.44, z=160, gap=40):
    """logo chart and wordmark, side by side, centred on the picture"""
    cw = 500 * s
    w = cw + gap + tw("lifelib", "b", z)
    x = W / 2 - w / 2
    cashchart(c, x, y, s, 9)
    txt(c, "lifelib", x + cw + gap, y + 227.5 * s + F("b", z).getMetrics().fCapHeight * 0.5, "b", z)


def years(c, cy, z=270, gap=330):
    """2018 -> 2026 around the centre; the arrow sits where a play button would"""
    cap = F("b", z).getMetrics().fCapHeight
    by = cy + cap / 2
    txt(c, "2018", W / 2 - gap / 2, by, "b", z, PAST, 1, 1)
    txt(c, "2026", W / 2 + gap / 2, by, "b", z)
    x0, x1 = W / 2 - gap / 2 + 62, W / 2 + gap / 2 - 62
    p = skia.Paint(
        AntiAlias=True,
        Color=skia.Color(*AMBER),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=18,
        StrokeCap=skia.Paint.kRound_Cap,
        StrokeJoin=skia.Paint.kRound_Join,
    )
    path = skia.Path()
    path.moveTo(x0, cy)
    path.lineTo(x1, cy)
    path.moveTo(x1 - 52, cy - 50)
    path.lineTo(x1, cy)
    path.lineTo(x1 - 52, cy + 50)
    c.drawPath(path, p)


def skyline(c, ay, x0=110, x1=1810, top=205, ramp=0.45):
    """commits per month over the nine years, with the releases marked, as on the video's timeline; early years are dimmer"""
    ppm = (x1 - x0) / len(COM)
    k = top / max(COM)
    for i, v in enumerate(COM):
        rect(c, x0 + (i + 0.15) * ppm, ay - v * k, ppm * 0.7, v * k, TEAL, 0.95 - ramp * (1 - i / (len(COM) - 1)), 2)
    line(c, x0, ay, x1, ay, MUTED, 0.8, 2)
    for m in REL:
        circ(c, x0 + m * ppm, ay, 3.6, WHITE)
    for m in FEAT:
        circ(c, x0 + m * ppm, ay, 6.5, AMBER)
    for y in range(2018, 2027):
        x = x0 + (y - 2018) * 12 * ppm
        line(c, x, ay, x, ay + 12, MUTED, 0.8, 2)
        txt(c, str(y), x + 9, ay + 38, "s", 26, MUTED)


def thumb(c):
    c.drawImage(BG, 0, 0)
    lockup(c, 54)
    txt(c, "A look back", W / 2, 376, "s", 60, TEAL, 1, 0.5)
    years(c, H / 2)
    txt(c, "Open-source actuarial models in Python", W / 2, 742, "r", 54, SOFT, 1, 0.5)
    skyline(c, 992)
