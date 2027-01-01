"""The thumbnail of the Long-Term Care Annuity explainer.

LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "Germany", 102, 358, "s", 64, AMBER)
    for i, s in enumerate(("Long-Term", "Care Annuity")):
        txt(c, s, 93, 502 + i * 146, "b", 140)
    txt(c, "Pflegerentenversicherung", 100, 738, "s", 58, SOFT)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 904, "s", 58, TEAL)
    txt(c, "delib · Pflege_DE_S", 102, 978, "m", 38, MUTED)
    # monthly payments that follow the care grade, as in the title scene
    x0, y0, bw, k = 1170, 884, 32.8, 0.57
    line(c, x0 - 14, y0 + 3, x0 + 20 * bw + 8, y0 + 3, SOFT, 1, 4)
    x, y = skyline(c, x0, y0, bw, k, 1, lambda i: 1, r=36)[-1]
    person(c, x, y - 80, 120, WHITE)
