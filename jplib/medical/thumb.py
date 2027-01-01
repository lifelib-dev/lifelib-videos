"""The thumbnail of the Medical Insurance explainer. A player can lay a play button over the middle, so that is left empty."""

import skia

from scenes import *


def thumb(c):
    c.drawImage(BG, 0, 0)
    z = 150
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 84, z, z), 18, 18), True)
    c.drawImageRect(LOGO, skia.Rect.MakeXYWH(100, 84, z, z), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.restore()
    txt(c, "lifelib", 284, 194, "b", 108)
    txt(c, "Japan", 102, 322, "s", 64, AMBER)
    for i, s in enumerate(("Medical", "Insurance")):
        txt(c, s, 92, 506 + i * 184, "b", 168)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "jplib · Medical_JP_S", 102, 980, "m", 38, MUTED)
    # a month with eight days in hospital, each paid the same
    x0, y0, px, py = 1092, 92, 104, 128
    card(c, x0, y0, 7 * px + 24, 5 * py + 30, LINE, 1, 26)
    for d in range(31):
        k = d + 3
        x, y = x0 + 16 + k % 7 * px, y0 + 20 + k // 7 * py
        on = 9 <= d < 17
        rect(c, x, y, px - 10, py - 10, BLUE if on else INK, 1 if on else 0.8, 14)
        txt(c, str(d + 1), x + (px - 10) / 2, y + 76, "b", 48, INK if on else DIM, 1, 0.5)
    w = tw(yen(DAY), "b", 132)
    txt(c, yen(DAY), x0 + 8, 912, "b", 132, BLUE)
    txt(c, "for each day", x0 + w + 40, 854, "b", 48, WHITE)
    txt(c, "in hospital", x0 + w + 40, 912, "b", 48, WHITE)
