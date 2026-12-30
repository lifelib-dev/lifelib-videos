"""The thumbnail of the Term Life explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    for i, s in enumerate(("Term", "Life")):
        txt(c, s, 90, 480 + i * 226, "b", 246)
    txt(c, "How it works, and", 100, 872, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 952, "s", 62, TEAL)
    # the coverage over ten level premiums, then the jump: the model's own premiums, to scale
    x, p, y0, k = 1186, 40, 912, 66 / 140
    w = 10 * p - 9
    rect(c, x, 96, w, 150, BLUE, 0.95, 18)
    txt(c, "Coverage", x + w / 2, 193, "b", 66, INK, 1, 0.5)
    dashbox(c, x + 10 * p, 96, 6 * p - 9, 150, BLUE, 0.95, 18, 5)
    for i in range(16):
        h = AP[i] * k
        rect(c, x + i * p, y0 - h, p - 9, h, AMBER, 1, 6)
    line(c, x - 6, y0 + 8, x + 16 * p - 3, y0 + 8, SOFT, 0.8, 4)
    txt(c, "Level premium", x + w / 2 - 6, y0 + 76, "b", 54, AMBER, 1, 0.5)
    txt(c, "Jump", x + 13 * p - 4, y0 + 76, "b", 54, WHITE, 1, 0.5)
