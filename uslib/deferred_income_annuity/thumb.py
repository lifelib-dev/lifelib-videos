"""The thumbnail of the Deferred Income Annuity explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

import math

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
    for i, l in enumerate(("Deferred", "Income", "Annuity")):
        txt(c, l, 92, 440 + i * 166, "b", 164)
    txt(c, "How it works, and", 100, 890, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 970, "s", 62, TEAL)
    Y = 890
    line(c, 1150, Y, 1836, Y, MUTED, 1, 6)
    rect(c, 1180, Y - 500, 170, 500, AMBER, 1, 14)
    for i in range(6):
        rect(c, 1446 + i * 68, Y - 280, 48, 280, TEAL, (1, 1, 1, 0.85, 0.5, 0.2)[i], 10)
    p0, p1, p2 = (1265, Y - 545), (1410, 90), (1600, Y - 330)  # the premium on its way to the income
    q = [
        tuple((1 - v) ** 2 * a + 2 * v * (1 - v) * b + v * v * d for a, b, d in zip(p0, p1, p2))
        for v in (i / 400 for i in range(401))
    ]
    s = [0.0]
    for u, v in zip(q, q[1:]):
        s.append(s[-1] + math.dist(u, v))
    for i in range(10):
        v = i / 9
        circ(c, *q[min(range(401), key=lambda j: abs(s[j] - v * s[-1]))], 15, mix(AMBER, TEAL, v))  # evenly spaced
    txt(c, "Pay now", 1265, 972, "b", 60, AMBER, 1, 0.5)
    txt(c, "Income for life", 1836, 972, "b", 60, TEAL, 1, 1)
