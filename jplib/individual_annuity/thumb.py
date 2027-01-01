"""The thumbnail of the Individual Annuity in Japan explainer. A play button can lie over the middle, so that is left empty."""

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
    txt(c, "Japan", 102, 322, "s", 64, AMBER)
    for i, s in enumerate(("Individual", "Annuity")):
        txt(c, s, 92, 506 + i * 184, "b", 168)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "jplib · Annuity_JP_S", 102, 980, "m", 38, MUTED)
    # thirty premiums, five years without any, and ten payments: one bar a year, to scale
    x0, p, Y, k = 1124, 15.84, 896, 590 / B
    X = lambda i: x0 + i * p
    line(c, x0 - 14, Y + 4, 1846, Y + 4, MUTED, 1, 6)
    for i in range(NP + GAP_Y + K):
        h = PREM * k if i < NP else 0 if i < NP + GAP_Y else B * k
        rect(c, X(i), Y - h, p - 3.6, h, AMBER if i < NP else TEAL, 1, 3)
    q = [curve((X(12), Y - 226), (X(14), 190), (X(40) - 2, 250), i / 400) for i in range(401)]  # the money on its way
    s = [0.0]
    for u, v in zip(q, q[1:]):
        s.append(s[-1] + math.dist(u, v))
    for i in range(10):
        v = i / 9
        circ(c, *q[min(range(401), key=lambda j: abs(s[j] - v * s[-1]))], 15, mix(AMBER, TEAL, v))  # evenly spaced
    txt(c, "Pay in", X(15), 976, "b", 60, AMBER, 1, 0.5)
    txt(c, "Income", 1846, 976, "b", 60, TEAL, 1, 1)
