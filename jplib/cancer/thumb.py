"""The thumbnail of the Cancer Insurance explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "Japan", 102, 340, "s", 64, AMBER)
    for i, s in enumerate(("Cancer", "Insurance")):
        txt(c, s, 90, 510 + i * 170, "b", 172)
    txt(c, "How it works, and", 100, 816, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 890, "s", 58, TEAL)
    txt(c, "jplib · Cancer_JP_S", 102, 964, "m", 38, MUTED)
    # the same picture as the title scene: what is paid in, and what is paid out, in squares of ¥10,000
    x, y, p = 1120, 888, 37.5
    m = skyline(c, x, y, p, 1e9, 1, 0, 0, 0, 6)
    line(c, x - 10, y + 11, x + 19.8 * p, y + 11, SOFT, 0.9, 5)
    txt(c, "Premiums", m[0] - 6, y + 76, "b", 42, AMBER, 1, 0.5)
    txt(c, "Diagnosis", m[1], y + 76, "b", 42, BLUE, 1, 0.5)
    txt(c, "Treatment", m[2], y + 76, "b", 42, PURPLE, 1, 0.5)
