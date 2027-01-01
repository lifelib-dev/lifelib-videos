"""The thumbnail of the Pension Savings explainer. A play button can lie over the middle, so that is left empty."""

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
    for i, s in enumerate(("Pension", "Savings")):
        txt(c, s, 92, 506 + i * 184, "b", 168)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "krlib · Pension_KR_S", 102, 980, "m", 38, MUTED)
    # twenty years of premiums, the account that they build, and an income that goes on: one bar a year
    x0, p, Y, k = 1134, 14.4, 896, 250 / INC
    X = lambda i: x0 + i * p
    hill = [(X(m / 12), Y - S["av"][m] / FUND * 690) for m in range(0, T0 + 1, 3)]
    area(c, hill, [(x, Y) for x, _ in hill], LIME, 0.28)
    for i in range(50):
        v = PREM if i < NP else 0 if i < NP + GAP_Y else INC
        a = 1 - 0.92 * io(P(i, 34, 50))
        rect(c, X(i) + 1, Y - v * k, p - 3, v * k, AMBER if i < NP else TEAL, a, 3)
    poly(c, hill, INK, 1, 24)
    poly(c, hill, LIME, 1, 10)
    line(c, x0 - 14, Y + 4, 1850, Y + 4, MUTED, 1, 6)
    txt(c, "Pay in", X(10), 976, "b", 60, AMBER, 1, 0.5)
    txt(c, "Income for life", 1850, 976, "b", 60, TEAL, 1, 1)
