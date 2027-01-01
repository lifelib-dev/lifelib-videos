"""The thumbnail of the Term Life in Germany explainer. A play button can lie over the middle, so that is left empty."""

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
    txt(c, "Germany", 102, 342, "s", 64, AMBER)
    for i, s in enumerate(("Term", "Life")):
        txt(c, s, 93, 506 + i * 172, "b", 178)
    txt(c, "Risikolebensversicherung", 101, 754, "s", 52, SOFT)
    txt(c, "How it works, and", 100, 838, "s", 54, TEAL)
    txt(c, "how lifelib models it", 100, 904, "s", 54, TEAL)
    txt(c, "delib · RLV_DE_S", 102, 982, "m", 38, MUTED)
    # the two premiums, over the 25 years
    x, w, base, k = 1138, 686, 964, 0.55
    premiums(c, x, base, w, k, 1, sw=7)
    lock(c, x + 20, base - G * k - 44, 38, AMBER)
    txt(c, "the most you can pay", x + 56, base - G * k - 30, "b", 56, WHITE)
    rect(c, x + w / 2 - 250, base - Z * k / 2 - 54, 500, 108, AMBER)
    txt(c, "what you pay", x + w / 2, base - Z * k / 2 + 22, "b", 66, INK, 1, 0.5)
