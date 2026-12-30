"""The thumbnail of the Indexed Universal Life explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    for i, l in enumerate(("Indexed", "Universal", "Life")):
        txt(c, l, 92, 440 + i * 166, "b", 164)
    txt(c, "How it works, and", 100, 890, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 970, "s", 62, TEAL)
    x, y, w, h, lev = 1230, 440, 520, 540, 310
    s = y + h - lev
    c.drawPath(cup(x, y, w, h), pt(INK, 0.6))
    hatch(c, x, y, w, h - lev + 12, PURPLE, 1)
    liquid(c, x, y, w, h, lev, 1.2, 1)
    c.drawPath(cup(x, y, w, h), pt(SOFT, 0.9, 8, True))
    line(c, x - 60, y, x + w + 60, y, BLUE, 1, 8, [26, 20])
    e = poly(c, [(1170 + i / 24 * 650, 375 - v * 400) for i, v in enumerate(JAG)], PINK, 1, 11)
    circ(c, *e, 20, PINK)
    txt(c, "Stock index", 1170, 180, "b", 60, PINK)
    txt(c, "Account", x + w / 2, s + 190, "b", 92, WHITE, 1, 0.5)
