"""The thumbnail of the Classic Deferred Annuity in Germany explainer. A play button can lie over the middle, so that is left empty."""

import skia

from scenes import *


def thumb(c):
    c.drawImage(BG, 0, 0)
    z = 140
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 64, z, z), 18, 18), True)
    c.drawImageRect(LOGO, skia.Rect.MakeXYWH(100, 64, z, z), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.restore()
    txt(c, "lifelib", 272, 167, "b", 100)
    txt(c, "Germany", 102, 288, "s", 60, AMBER)
    for i, s in enumerate(("Classic", "Deferred", "Annuity")):
        txt(c, s, 93, 424 + i * 136, "b", 142)
    txt(c, "Klassische Rentenversicherung", 101, 776, "s", 46, SOFT)
    txt(c, "How it works, and", 100, 860, "s", 54, TEAL)
    txt(c, "how lifelib models it", 100, 926, "s", 54, TEAL)
    txt(c, "delib · RV_DE_S", 102, 996, "m", 38, MUTED)
    # seventeen premiums, the savings that they build, and a pension that goes on: one bar a year, to scale
    Y, k, p = 880, 118 / PREM, 19.2
    X = lambda i: 1062 + i * p
    hill(c, X, Y, 600 / 58_789, NP, 1, 1)
    for i in range(41):
        h = (PREM if i < NP else 12 * PENSION) * k
        rect(c, X(i) + 2, Y - h, p - 4, h, AMBER if i < NP else TEAL, 1 - 0.95 * io(P(i, 27, 41)), 3)
    line(c, 1048, Y + 3, 1850, Y + 3, MUTED, 1, 5)
    txt(c, "Pay in", X(NP / 2), 964, "b", 58, AMBER, 1, 0.5)
    txt(c, "Pension for life", 1850, 964, "b", 58, TEAL, 1, 1)
