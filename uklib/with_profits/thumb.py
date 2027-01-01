"""The cover image of the With-Profits explainer. A player can put a play button in the middle: that is left empty."""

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
    txt(c, "United Kingdom", 102, 322, "s", 64, AMBER)
    txt(c, "With-", 91, 514, "b", 224)
    txt(c, "Profits", 91, 718, "b", 224)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "uklib · WP_UK_S", 102, 980, "m", 38, MUTED)
    X = lambda k: 1180 + k / NM * 644
    Y = lambda v: 860 - (v - 23000) / 14000 * 600
    L = path(SHARE, NM, X, Y)
    area(c, L, [(x, 930) for x, _ in L], TEAL, 0.2)
    line(c, X(0), 930, X(NM), 930, MUTED, 1, 3)
    poly(c, steps(GUAR, NM - 0.01, X, Y), BLUE, 1, 9)
    poly(c, L, TEAL, 1, 7)
    P_ = path(PAY, NM, X, Y)
    poly(c, P_, DARK, 0.9, 22)
    poly(c, P_, WHITE, 1, 14)
    txt(c, "The fund", 1180, 250, "b", 62, TEAL)
    txt(c, "The payout", 1180, 326, "b", 62, WHITE)
    txt(c, "The guarantee", 1180, 402, "b", 62, BLUE)
