"""The thumbnail of the Whole Life explainer, South Korea. A player can put a play button in the middle: that is left empty."""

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
    txt(c, "Whole", 91, 514, "b", 224)
    txt(c, "Life", 91, 718, "b", 224)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "krlib · WholeLife_KR_S", 102, 980, "m", 38, MUTED)
    # the surrender value every second year, half of it locked until the last premium
    X = lambda y: 1180 + (y / 2 - 1) * 50
    B, K, w = 820, 560 / SA, 42
    top = []
    for y in range(2, 27, 2):
        h = VAL[12 * y] * K
        own = h / 2 if y < 20 else h
        rect(c, X(y), B - own, w, own, TEAL, 1, 5)
        top.append((X(y), B - h, w, h - own))
    locked(c, top, 1.5)
    line(c, 1180, B, 1824, B, MUTED, 1, 3)
    line(c, 1186, B - SA * K, 1818, B - SA * K, BLUE, 1, 12)
    txt(c, "Death benefit", 1180, B - SA * K - 32, "b", 66, BLUE)
    padlock(c, X(10) + w / 2, B - VAL[120] * K - 124, 110, WHITE, 1)
    padlock(c, X(22) + w / 2, B - VAL[264] * K - 84, 110, TEAL, 1, 1)
    rect(c, 1180, B + 24, X(20) + w - 1180, 104, AMBER, 1, 8)
    txt(c, "Premiums", (1180 + X(20) + w) / 2, B + 97, "b", 62, INK, 1, 0.5)
