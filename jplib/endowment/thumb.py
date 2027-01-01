"""The thumbnail of the Endowment explainer. A player can lay a play button over the middle, so that is left empty."""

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
    txt(c, "Japan", 100, 446, "s", 64, AMBER)
    txt(c, "Endowment", 93, 594, "b", 136)
    txt(c, "How it works, and", 100, 742, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 822, "s", 62, TEAL)
    txt(c, "jplib · Endowment_JP_S", 103, 900, "m", 38, MUTED)
    # the title's picture, whole: the same sum on a death and at the end, and the savings that grow to it
    x, y, w, h, bw = 1106, 268, 560, 600, 96
    emblem(c, x, y, w, h, bw, 1, (0.5, 1), 1, 1, lw=9)
    for l, u, col in (("If you die", x + w / 2 - bw / 2, BLUE), ("If you live", x + w + 18 + bw / 2, LIME)):
        txt(c, l, u, y - 36, "b", 54, col, 1, 0.5)
        txt(c, "¥", u, y + 86, "b", 72, INK, 1, 0.5)
    txt(c, "Savings", x + w - 146, y + h - 40, "b", 60, INK, 1, 0.5)
    txt(c, "Premiums", x + 2, y + h + 138, "b", 54, AMBER)
