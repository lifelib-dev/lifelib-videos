"""The thumbnail of the Survivor Income Term explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "Japan", 102, 320, "s", 64, AMBER)
    for i, s in enumerate(("Survivor", "Income", "Term")):
        txt(c, s, 93, 474 + i * 144, "b", 160)
    txt(c, "How it works, and", 100, 846, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 916, "s", 58, TEAL)
    txt(c, "jplib · IncomeTerm_JP_S", 102, 982, "m", 38, MUTED)
    # one row for each of nine lives: premiums until the death, then an income, and always to the same end
    x, p, y, h, n = 1150, 42, 166, 82, 16
    for r in range(9):
        d, yb = 1 + int(1.75 * r), y + r * h
        for i in range(n):
            t = 12 if i < d else 62
            rect(c, x + i * p, yb - t, p - 8, t, AMBER if i < d else BLUE, 1, 4 if i < d else 8)
        circ(c, x + d * p - 4, yb - 6, 16, RED)
    xe = x + n * p + 2
    line(c, xe, y - 84, xe, y + 8 * h + 22, WHITE, 0.9, 5, [14, 13])
    txt(c, "Premiums", x, 940, "b", 54, AMBER)
    txt(c, "Income", xe, 940, "b", 54, BLUE, 1, 1)
