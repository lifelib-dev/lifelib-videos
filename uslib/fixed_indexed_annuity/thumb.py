"""The thumbnail of the Fixed Indexed Annuity explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    for i, l in enumerate(("Fixed", "Indexed", "Annuity")):
        txt(c, l, 92, 440 + i * 166, "b", 164)
    txt(c, "How it works, and", 100, 890, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 970, "s", 62, TEAL)
    x, y, w, h, lev = 1180, 440, 440, 540, 330
    s = y + h - lev
    yo = y + h - 90
    line(c, x + w, yo, W + 20, yo, BLUE, 0.45, 6)
    for i in range(4):
        circ(c, x + w + 62 + i * 78, yo, 22, BLUE)
    tank(c, x, y, w, h, lev, 1.2, 1)
    e = poly(c, [(1170 + i / 24 * 650, 375 - v * 400) for i, v in enumerate(JAG)], PINK, 1, 11)
    circ(c, *e, 20, PINK)
    txt(c, "Stock index", 1170, 180, "b", 60, PINK)
    txt(c, "Account", x + w / 2, s + 190, "b", 86, WHITE, 1, 0.5)
    txt(c, "Income", W - 36, yo - 118, "b", 60, BLUE, 1, 1)
    txt(c, "for life", W - 36, yo - 52, "b", 60, BLUE, 1, 1)
