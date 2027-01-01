"""The thumbnail of the Income Protection explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "United Kingdom", 102, 386, "s", 64, AMBER)
    for i, s in enumerate(("Income", "Protection")):
        txt(c, s, 92, 540 + i * 156, "b", 156)
    txt(c, "How it works, and", 100, 812, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 892, "s", 62, TEAL)
    txt(c, "uklib · IP_UK_S", 102, 966, "m", 38, MUTED)
    # the picture of the product, as in the title scene: pay, an illness, a wait, and the monthly income
    x0, pw, y0 = 1096, 63, 906
    income(c, 99, x0, y0, pw, 590, 1, 0, 0, 0, 0, (3, 3, 6), 0)
    line(c, x0 - 20, y0 + 4, x0 + 12 * pw + 8, y0 + 4, SOFT, 0.9, 6)
    for s, x, col in (("Pay", 1.4, WHITE), ("Wait", 4.4, MUTED), ("Income protection", 8.9, BLUE)):
        txt(c, s, x0 + x * pw, y0 + 60, "b", 40, col, 1, 0.5)
