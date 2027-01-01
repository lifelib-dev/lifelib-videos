"""The thumbnail of the Critical Illness Cover explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "United Kingdom", 102, 340, "s", 64, AMBER)
    for i, s in enumerate(("Critical", "Illness Cover")):
        txt(c, s, 93, 486 + i * 142, "b", 130)
    txt(c, "How it works, and", 100, 800, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 874, "s", 58, TEAL)
    txt(c, "uklib · CI_UK_S", 102, 952, "m", 38, MUTED)
    # the same picture as the title scene: premiums, an illness, and the lump sum, in squares of £1,000
    x, y, p = 1060, 838, 34
    m = story(c, x, y, p, 1e9, 1, 0, 0, 0)
    line(c, x - 10, y + 10, x + 22.7 * p, y + 10, SOFT, 0.9, 5)
    txt(c, "Premiums", m[0], y + 72, "b", 42, AMBER, 1, 0.5)
    txt(c, "£100,000", m[2], y + 72, "b", 46, BLUE, 1, 0.5)
    txt(c, "Serious illness", m[1] - 20, y - 9.9 * p, "b", 42, PINK, 1, 1)
