"""The cover image of the Term Life in South Korea explainer. A play button can lie over the middle, which stays empty."""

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
    txt(c, "South Korea", 102, 322, "s", 64, AMBER)
    for i, s in enumerate(("Term", "Life")):
        txt(c, s, 91, 514 + i * 204, "b", 224)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "krlib · Term_KR_S", 102, 980, "m", 38, MUTED)
    # the two kinds of premium, to scale: one for twenty years, or a lower one that is set again after ten
    x, p, k = 1180, 33, 0.0135
    for name, terms, y0, v in (("Level", "20 years", 404, [PM] * 20), ("Renewable", "10 + 10 years", 968, Y3[:20])):
        y = y0 - max(v) * k - 40
        txt(c, name, x - 4, y, "b", 68, WHITE)
        txt(c, terms, x + 20 * p - 5, y, "s", 40, SOFT, 1, 1)
        for i, m in enumerate(v):
            rect(c, x + i * p, y0 - m * k, p - 5, m * k, AMBER, 1, 5)
        line(c, x - 6, y0 + 8, x + 20 * p + 1, y0 + 8, SOFT, 0.8, 4)
    again(c, x + 10 * p - 62, 968 - L[0] * k - 74, 42, 1)
