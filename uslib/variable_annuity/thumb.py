"""The thumbnail of the Variable Annuity explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    for i, s_ in enumerate(("Variable", "Annuity")):
        txt(c, s_, 94, 478 + i * 188, "b", 190)
    txt(c, "How it works, and", 100, 806, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 886, "s", 62, TEAL)
    x, y, w, h, lev, top = 1190, 200, 560, 780, 370, 610
    s = y + h - lev
    g = y + h - top  # the market has fallen from top to lev; the guarantee has not
    c.drawPath(cup(x, y, w, h), pt(INK, 0.6))
    hatch(c, x + 4, g, w - 8, top - lev + 12, PURPLE, 1)
    liquid(c, x, y, w, h, lev, 1.2, 1)
    c.drawPath(cup(x, y, w, h), pt(SOFT, 0.9, 8, True))
    line(c, x - 60, g, x + w + 60, g, PINK, 1, 9, [26, 20])
    txt(c, "Guarantee", x + w / 2, g - 40, "b", 84, PINK, 1, 0.5)
    poly(c, [(x + 6 + j / 120 * (w - 12), s + 240 - 66 * wig(j / 120 * 1.7 + 2.0)) for j in range(121)], WHITE, 0.9, 8)
    txt(c, "Account", x + w / 2, s + 124, "b", 88, WHITE, 1, 0.5)
