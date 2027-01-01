"""The cover image of the German Endowment explainer. A player can put a play button in the middle: that is left empty."""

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
    txt(c, "Germany", 101, 426, "s", 64, AMBER)
    txt(c, "Endowment", 93, 578, "b", 136)
    txt(c, "kapitalbildende Lebensversicherung", 101, 652, "r", 43, SOFT)
    txt(c, "How it works, and", 100, 790, "s", 60, TEAL)
    txt(c, "how lifelib models it", 100, 866, "s", 60, TEAL)
    txt(c, "delib · KLV_DE_S", 102, 946, "m", 38, MUTED)
    # the title's picture, whole: what is guaranteed from the first day, the savings that grow to it, and the surplus
    x, b, w, k = 1130, 806, 700, 400 / S
    rect(c, x, b - 400, w - 8, 400, TEAL, 0.14)
    emblem(c, x, b, w, k, 1, 1, 1, 1)
    line(c, x, b, x + w - 8, b, MUTED, 1, 3)
    line(c, x, b - 400, x + w - 8, b - 400, TEAL, 1, 9)
    txt(c, "Surplus", x + w - 68, b - 508, "b", 62, LIME, 1, 1)
    txt(c, "Guaranteed", x, b - 430, "b", 62, TEAL)
    txt(c, "Premiums", x, b + 128, "b", 62, AMBER)
