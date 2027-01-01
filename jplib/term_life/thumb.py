"""The thumbnail of the Term Life in Japan explainer. A play button can lie over the middle, so that is left empty."""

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
    txt(c, "Japan", 102, 322, "s", 64, AMBER)
    for i, s in enumerate(("Term", "Life")):
        txt(c, s, 91, 514 + i * 204, "b", 224)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "jplib · Term_JP_S", 102, 980, "m", 38, MUTED)
    # the coverage stays the same while each renewal resets the premium: the model's own premiums, to scale
    x, p, y0, k = 1186, 129, 912, 500 / L[4]
    w = p - 11
    rect(c, x, 96, 5 * p - 11, 150, BLUE, 0.95, 18)
    txt(c, "Same coverage", x + (5 * p - 11) / 2, 193, "b", 66, INK, 1, 0.5)
    for i, v in enumerate(L):
        h = v * k
        rect(c, x + i * p, y0 - h, w, h, AMBER, 1, min(10, h / 2))
        txt(c, str(AGE + 10 * i), x + i * p + w / 2, y0 + 72, "b", 50, WHITE, 1, 0.5)
        if i:
            again(c, x + i * p + w / 2, y0 - h - 54, 29, 1)
    line(c, x - 6, y0 + 8, x + 5 * p - 5, y0 + 8, SOFT, 0.8, 4)
    txt(c, "Age", x - 20, y0 + 72, "b", 50, MUTED, 1, 1)
    txt(c, "New premium", x, 376, "b", 54, AMBER)
    txt(c, "at each renewal", x, 440, "b", 46, WHITE)
