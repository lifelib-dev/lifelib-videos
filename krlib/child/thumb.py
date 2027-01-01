"""The thumbnail of the Children's Insurance explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "South Korea", 102, 386, "s", 64, AMBER)
    for i, s in enumerate(("Children’s", "Insurance")):
        txt(c, s, 92, 540 + i * 156, "b", 156)
    txt(c, "How it works, and", 100, 812, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 892, "s", 62, TEAL)
    txt(c, "krlib · Child_KR_S", 102, 966, "m", 38, MUTED)
    # the picture of the title scene: a baby, and a clock of a hundred years
    x, y, r = 1416, 556, 378
    ring(c, x, y, r, 1, 1, 1.25)
    baby(c, x, y - 90, 106, 1, 0)
