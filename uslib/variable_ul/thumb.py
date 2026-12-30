"""The thumbnail of the Variable Universal Life explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    [txt(c, s_, 94, 410 + i * 158, "b", 160) for i, s_ in enumerate(("Variable", "Universal", "Life"))]
    txt(c, "How it works, and", 100, 850, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 930, "s", 62, TEAL)
    x, y, w, h, lev = 1190, 250, 560, 730, 400
    s = y + h - lev
    c.drawPath(cup(x, y, w, h), pt(INK, 0.6))
    hatch(c, x, y, w, h - lev + 12, PURPLE, 1)
    liquid(c, x, y, w, h, lev, 1.2, 1)
    c.drawPath(cup(x, y, w, h), pt(SOFT, 0.9, 8, True))
    line(c, x - 60, y, x + w + 60, y, BLUE, 1, 8, [26, 20])
    txt(c, "Death benefit", x + w / 2, 206, "b", 60, BLUE, 1, 0.5)
    rect(c, x + 60, y + 104, w - 120, 104, INK, 0.85, 20)
    txt(c, "Amount at risk", x + w / 2, y + 176, "b", 58, PURPLE, 1, 0.5)
    poly(c, [(x + 6 + j / 120 * (w - 12), s + 250 - 70 * wig(j / 120 * 1.7 + 2.0)) for j in range(121)], WHITE, 0.9, 8)
    txt(c, "Account", x + w / 2, s + 130, "b", 92, WHITE, 1, 0.5)
