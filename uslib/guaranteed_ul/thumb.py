"""The thumbnail of the Guaranteed Universal Life explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    for i, s in enumerate(("Guaranteed", "Universal", "Life")):
        txt(c, s, 92, 430 + i * 160, "b", 158)
    txt(c, "How it works, and", 100, 872, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 952, "s", 62, TEAL)
    y, h, w = 260, 610, 300
    x1, x2 = 1160, 1520
    line(c, x1 - 40, y, x2 + w + 40, y, BLUE, 1, 9)
    txt(c, "Death benefit", (x1 + x2 + w) / 2, 214, "b", 62, BLUE, 1, 0.5)
    for x, lev, col in ((x1, 44, TEAL), (x2, 370, PINK)):
        c.drawPath(cup(x, y, w, h), pt(INK, 0.6))
        liquid(c, x, y, w, h, lev, 1.2, 1, col)
        c.drawPath(cup(x, y, w, h), pt(SOFT, 0.9, 8, True) if x == x1 else pt(PINK, 1, 8, False, [24, 18]))
    for x, a, b, col in ((x1, "Real", "account", TEAL), (x2, "Shadow", "account", PINK)):
        txt(c, a, x + w / 2, 938, "b", 58, col, 1, 0.5)
        txt(c, b, x + w / 2, 1000, "b", 58, col, 1, 0.5)
