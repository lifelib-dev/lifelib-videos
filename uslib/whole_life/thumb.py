"""The thumbnail of the Whole Life explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "Whole", 92, 540, "b", 176)
    txt(c, "Life", 92, 722, "b", 176)
    txt(c, "How it works, and", 100, 850, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 930, "s", 62, TEAL)
    x, y, w, h, lev = 1190, 440, 560, 540, 330
    s = y + h - lev
    c.drawPath(cup(x, y, w, h), pt(INK, 0.6))
    hatch(c, x, y, w, h - lev + 12, PURPLE, 1)
    liquid(c, x, y, w, h, lev, 1.2, 1)
    c.drawPath(cup(x, y, w, h), pt(SOFT, 0.9, 8, True))
    for i in range(6):
        rect(c, x + 4, y - 40 - i * 34, w - 8, 26, PINK, 1, 6)  # what the dividends buy, a layer a year
    line(c, x - 60, y, x + w + 60, y, BLUE, 1, 8)
    txt(c, "+ Dividends", x + w / 2, 190, "b", 60, PINK, 1, 0.5)
    rect(c, x + 70, y + 54, w - 140, 104, INK, 0.85, 20)
    txt(c, "Death benefit", x + w / 2, y + 126, "b", 58, BLUE, 1, 0.5)
    txt(c, "Cash value", x + w / 2, s + 196, "b", 92, WHITE, 1, 0.5)
