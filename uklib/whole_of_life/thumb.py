"""The thumbnail of the Whole of Life explainer, UK. A player can put a play button in the middle: that is left empty."""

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
    txt(c, "Whole", 91, 514, "b", 216)
    txt(c, "of Life", 91, 714, "b", 216)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "uklib · WOL_UK_S", 102, 980, "m", 38, MUTED)
    # the premiums paid in, against what the plan pays out
    X = lambda m: 1150 + m / 336 * 674  # months since the start
    Y = lambda v: 880 - v * 0.082
    tip = TIP + 1
    line(c, X(0), Y(0), X(336), Y(0), MUTED, 1, 3)
    area(c, [(X(0), Y(SA)), (X(tip), Y(SA))], [(X(0), Y(0)), (X(tip), Y(30 * tip))], BLUE, 0.26)
    up = [(X(tip), Y(SA)), (X(STOP), Y(7200)), (X(336), Y(7200))]
    area(c, up, [(X(tip), Y(SA)), (X(336), Y(SA))], PURPLE, 0.42)
    line(c, X(0), Y(SA), X(336), Y(SA), BLUE, 1, 12)
    poly(c, [(X(0), Y(0)), (X(STOP), Y(7200)), (X(336), Y(7200))], AMBER, 1, 12)
    circ(c, X(tip), Y(SA), 30, INK, 1)
    circ(c, X(tip), Y(SA), 30, PURPLE, 1, 9)
    txt(c, "Pays out", X(0), Y(SA) - 32, "b", 66, BLUE)
    txt(c, "Paid in", X(336), Y(7200) - 34, "b", 66, AMBER, 1, 1)
    line(c, X(tip) + 12, Y(SA) + 34, X(tip) + 32, Y(SA) + 88, PURPLE, 1, 6)
    wrap(c, ["The tipping", "point"], 1484, Y(SA) + 158, "b", 66, WHITE, 1, 0, 1.15)
