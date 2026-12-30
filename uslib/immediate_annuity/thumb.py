"""The thumbnail of the Single Premium Immediate Annuity explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "Single Premium", 96, 392, "b", 92, AMBER)
    for i, s in enumerate(("Immediate", "Annuity")):
        txt(c, s, 92, 554 + i * 162, "b", 158)
    txt(c, "How it works, and", 100, 852, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 932, "s", 62, TEAL)
    y = 890
    rect(c, 1138, y - 700, 176, 700, AMBER, 1, 14)
    for k in range(9):
        h = 176 * 1.085**k
        rect(c, 1356 + k * 54, y - h, 40, h, TEAL, 1 if k < 5 else (9.4 - k) / 5, 8)
    line(c, 1112, y, 1846, y, SOFT, 0.9, 6)
    txt(c, "Premium", 1226, 976, "b", 58, AMBER, 1, 0.5)
    txt(c, "Income for life", 1592, 976, "b", 58, TEAL, 1, 0.5)
