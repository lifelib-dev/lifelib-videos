"""The thumbnail of the Cancer Insurance (Korea) explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "South Korea", 102, 340, "s", 64, AMBER)
    for i, s in enumerate(("Cancer", "Insurance")):
        txt(c, s, 90, 510 + i * 170, "b", 172)
    txt(c, "How it works, and", 100, 816, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 890, "s", 58, TEAL)
    txt(c, "krlib · Cancer_KR_S", 102, 964, "m", 38, MUTED)
    # the same picture as the title scene: what a cancer of each group pays, in squares of ₩1,000,000
    skyline(c, 1088, 880, 27.2, 1, (1, 1, 1, 1), 30)
