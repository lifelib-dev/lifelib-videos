"""The thumbnail of the Pension Annuity explainer. A play button can lie over the middle, so that is left empty."""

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
    txt(c, "United Kingdom", 102, 322, "s", 64, AMBER)
    for i, s in enumerate(("Pension", "Annuity")):
        txt(c, s, 92, 506 + i * 184, "b", 168)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "uklib · PA_UK_S", 102, 980, "m", 38, MUTED)
    # the pot above, and the income for life that it buys below
    pot(c, 1560, 92, 262, 372, [(0.97, AMBER)], 1.3, 1)
    txt(c, "Pension pot", 1536, 372, "b", 60, AMBER, 1, 1)
    for i in range(3):
        circ(c, 1691, 504 + i * 40, 11, mix(AMBER, TEAL, (i + 1) / 4))
    Z, n, X = 896, 20, lambda i: 1112 + i * 37
    line(c, X(0) - 14, Z + 4, 1846, Z + 4, MUTED, 1, 6)
    for i in range(n):
        h = 156 * 1.035**i
        rect(c, X(i), Z - h, 28, h, TEAL, min(1, (n - i) / 7), 5)
    txt(c, "Income for life", 1846, 976, "b", 60, TEAL, 1, 1)
