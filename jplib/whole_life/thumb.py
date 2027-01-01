"""The thumbnail of the Whole Life explainer, Japan. A player can put a play button in the middle: that is left empty."""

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
    txt(c, "Japan", 100, 384, "s", 72, AMBER)
    txt(c, "Whole", 92, 550, "b", 176)
    txt(c, "Life", 92, 732, "b", 176)
    txt(c, "How it works, and", 100, 856, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 936, "s", 62, TEAL)
    X = lambda y: 1180 + y / 40 * 644
    B, H_ = 800, 520
    Y = lambda v: B - v / SA * H_
    L = [(X(d), Y(0.7 * V_[d])) for d in range(16)] + [(X(d), Y(V_[d])) for d in range(15, 41)]
    area(c, L, [(x, B) for x, _ in L], TEAL, 0.45)
    poly(c, L, TEAL, 1, 11)
    line(c, X(0), B, X(40), B, MUTED, 1, 3)
    line(c, X(0), Y(SA), X(40), Y(SA), BLUE, 1, 11)
    txt(c, "Death benefit", X(0), Y(SA) - 30, "b", 66, BLUE)
    wrap(c, ["Surrender", "value"], X(28), 622, "b", 72, WHITE, 1, 0.5, 1.15)
    for i in range(15):
        rect(c, X(i) + 2, B + 24, 12, 104, AMBER, 1, 3)
    txt(c, "15 premiums", X(15) + 24, B + 96, "b", 60, AMBER)
