"""The thumbnail of the Fixed Deferred Annuity explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    for i, s in enumerate(("Fixed", "Deferred", "Annuity")):
        txt(c, s, 92, 430 + i * 160, "b", 158)
    txt(c, "How it works, and", 100, 872, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 952, "s", 62, TEAL)
    x, y, w, h, lev = 1190, 300, 560, 680, 540
    s = "Guaranteed rate"
    k = tw(s, "b", 62) + 82
    padlock(c, x + w / 2 - k / 2 + 28, 182, 58, LIME)
    txt(c, s, x + w / 2 + k / 2, 206, "b", 62, LIME, 1, 1)
    c.drawPath(cup(x, y, w, h), pt(INK, 0.6))
    liquid(c, x, y, w, h, lev, 1.2, 1)
    for u, v, r in (
        (0.14, 0.30, 13),
        (0.30, 0.78, 10),
        (0.44, 0.12, 9),
        (0.62, 0.86, 13),
        (0.80, 0.22, 11),
        (0.88, 0.66, 14),
        (0.10, 0.62, 9),
        (0.55, 0.32, 11),
        (0.90, 0.42, 8),
        (0.24, 0.16, 8),
    ):
        circ(c, x + u * w, y + h - lev + 30 + v * (lev - 70), r, LIME, 0.95)
    c.drawPath(cup(x, y, w, h), pt(SOFT, 0.9, 8, True))
    rect(c, x - 34, y - 40, w + 68, 36, SOFT, 1, 14)
    txt(c, "Account", x + w / 2, y + h - lev / 2 + 24, "b", 92, WHITE, 1, 0.5)
