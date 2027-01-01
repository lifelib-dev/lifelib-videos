"""The thumbnail of the Term Assurance explainer. A play button can lie over the middle, so that is left empty."""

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
    txt(c, "United Kingdom", 102, 342, "s", 64, AMBER)
    for i, s in enumerate(("Term", "Assurance")):
        txt(c, s, 93, 512 + i * 176, "b", 162)
    txt(c, "How it works, and", 100, 812, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 886, "s", 58, TEAL)
    txt(c, "uklib · Term_UK_S", 102, 972, "m", 38, MUTED)
    # the three shapes, each over its level premium
    x, w = 1138, 686
    for j, (k, n) in enumerate(zip(SHAPES, ("Level", "Decreasing", "Family income"))):
        y = 78 + j * 318
        txt(c, n, x, y + 44, "b", 56, WHITE)
        outline(c, k, x, y + 68, w, 176, 1, 1, BLUE, 5, 20)
        for i in range(20):
            rect(c, x + i * w / 20 + 2, y + 254, w / 20 - 4, 18, AMBER, 1, 4)
