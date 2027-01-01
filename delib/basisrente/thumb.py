"""The thumbnail of the Rürup Pension explainer. A play button can lie over the middle, so that is left empty."""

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
    txt(c, "Germany", 102, 310, "s", 64, AMBER)
    for i, s in enumerate(("Rürup", "Pension")):
        txt(c, s, 92, 482 + i * 172, "b", 168)
    txt(c, "Basisrente", 100, 740, "s", 66, SOFT)
    txt(c, "How it works, and", 100, 842, "s", 56, TEAL)
    txt(c, "how lifelib models it", 100, 912, "s", 56, TEAL)
    txt(c, "delib · Basis_DE_S", 102, 984, "m", 38, MUTED)
    # twenty-two years of payments and the tax that they save, the account under lock, and a pension for life
    x0, p, Y, k = 1134, 14.4, 896, 224 / OUT[0]
    X = lambda i: x0 + i * p
    hill = [(X(i), Y - v / AV[-1] * 700) for i, v in enumerate(AV)]
    area(c, hill, [(x, Y) for x, _ in hill], LIME, 0.24)
    for i in range(50):
        a = 1 - 0.92 * io(P(i, 36, 50))
        v = PAY[i] if i < RY else OUT[i - RY]
        rect(c, X(i) + 1, Y - v * k, p - 3, v * k, AMBER if i < RY else TEAL, a, 3)
        if i < RY:
            rect(c, X(i) + 1, Y - v * k, p - 3, v * k * 0.42, PURPLE, a, 3)
    poly(c, hill, INK, 1, 24)
    poly(c, hill, LIME, 1, 10)
    line(c, x0 - 14, Y + 4, 1850, Y + 4, MUTED, 1, 6)
    lock(c, X(18), 560, 78, WHITE)
    txt(c, "Tax relief", X(0), 976, "b", 54, PURPLE)
    txt(c, "Income for life", 1850, 976, "b", 54, TEAL, 1, 1)
