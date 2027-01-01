"""The thumbnail of the Foreign-Currency Whole Life explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "Japan", 104, 322, "s", 66, AMBER)
    for i, s in enumerate(("Foreign-", "Currency", "Whole Life")):
        txt(c, s, 94, 454 + i * 148, "b", 148)
    txt(c, "How it works, and", 102, 836, "s", 58, TEAL)
    txt(c, "how lifelib models it", 102, 910, "s", 58, TEAL)
    txt(c, "jplib · FXWholeLife_JP_S", 104, 982, "m", 38, MUTED)
    x, y, w, h, lev = 1190, 440, 630, 540, 400
    for i, xx in enumerate((x + 128, x + w - 128)):
        coin(c, xx, 226, 128, i)
    for s, yy in ((1, 186), (-1, 266)):
        m, k = x + w / 2, 42
        line(c, m - k, yy, m + k, yy, WHITE, 1, 12)
        for d in (-1, 1):
            line(c, m + s * k, yy, m + s * (k - 24), yy + 24 * d, WHITE, 1, 12)
    c.drawPath(cup(x, y, w, h), pt(INK, 0.6))
    liquid(c, x, y, w, h, lev, 1.2, 1)
    c.drawPath(cup(x, y, w, h), pt(SOFT, 0.9, 8, True))
    txt(c, "Savings", x + w / 2, y + h - lev / 2 - 20, "b", 92, WHITE, 1, 0.5)
    txt(c, "in US dollars", x + w / 2, y + h - lev / 2 + 80, "b", 84, WHITE, 1, 0.5)
