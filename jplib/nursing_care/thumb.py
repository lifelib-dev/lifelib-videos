"""The thumbnail of the Nursing Care explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "Japan", 102, 386, "s", 64, AMBER)
    for i, s in enumerate(("Nursing Care", "Insurance")):
        txt(c, s, 92, 540 + i * 156, "b", 150)
    txt(c, "How it works, and", 100, 812, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 892, "s", 62, TEAL)
    txt(c, "jplib · LTC_JP_S", 102, 966, "m", 38, MUTED)
    # the ladder of benefits, as in the title scene
    y0 = 906
    for (_, h, ls), (n, col), x in zip(STAIR, LEVEL, (1096, 1352, 1608)):
        h = h * 1.22 + 16
        rect(c, x, y0 - h, 240, h, col, 1, 18)
        for j, s in enumerate(ls):
            txt(c, s, x + 120, y0 - h + 68 + j * 50, "b", 43, INK, 1, 0.5)
        txt(c, n, x + 120, y0 + 58, "b", 38, col, 1, 0.5)
    line(c, 1076, y0 + 4, 1866, y0 + 4, SOFT, 0.9, 6)
    person(c, 1728, y0 - h - 72, 108, WHITE)  # on the last step
