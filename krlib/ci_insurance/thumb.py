"""The thumbnail of the Korean Critical Illness Insurance explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "South Korea", 102, 340, "s", 64, AMBER)
    for i, s in enumerate(("Critical Illness", "Insurance")):
        txt(c, s, 93, 486 + i * 142, "b", 130)
    txt(c, "How it works, and", 100, 800, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 874, "s", 58, TEAL)
    txt(c, "krlib · CI_KR_S", 102, 952, "m", 38, MUTED)
    # the same picture as the title scene: premiums, an illness and the early payment, then a death and the last part
    x, y, p = 1044, 838, 34.5
    m = story(c, x, y, p, 1e9, 1, 0, 0, 0, 0)
    line(c, x - 10, y + 10, x + 22.3 * p, y + 10, SOFT, 0.9, 5)
    txt(c, "Premiums", m[0], y + 70, "b", 40, AMBER, 1, 0.5)
    txt(c, "₩80 million", m[2] - 4, y + 70, "b", 36, BLUE, 1, 0.5)
    txt(c, "₩20 million", 1834, y + 70, "b", 36, PURPLE, 1, 1)
    txt(c, "Illness", m[1] - 22, y - 10.2 * p, "b", 42, PINK, 1, 1)
    txt(c, "Death", m[3] - 22, y - 10.2 * p, "b", 42, RED, 1, 1)
