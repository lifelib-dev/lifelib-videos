"""The thumbnail of the Long-Term Care explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    for i, s in enumerate(("Long-Term", "Care Insurance")):
        txt(c, s, 93, 530 + i * 150, "b", 140)
    txt(c, "How it works, and", 100, 804, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 884, "s", 62, TEAL)
    txt(c, "krlib · LTC_KR_S", 102, 966, "m", 38, MUTED)
    # the paper that names the grade, and the cash that it releases, as in the title scene
    cert(c, 1176, 96, 1.3, "2", 1)
    arrow(c, 1586, 300, 1634, 300, SOFT, 1, 8)
    coin(c, 1752, 300, 100, BLUE, 1)
    txt(c, "once", 1752, 462, "b", 46, BLUE, 1, 0.5)
    for i in range(10):
        coin(c, 1232 + i % 5 * 141, 706 + i // 5 * 132, 56, LIME, 1)
    txt(c, "every month", 1514, 964, "b", 46, LIME, 1, 0.5)
