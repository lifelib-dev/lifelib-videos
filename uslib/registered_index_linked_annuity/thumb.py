"""The thumbnail of the Registered Index-Linked Annuity explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    for i, l in enumerate(("Registered", "Index-Linked", "Annuity")):
        txt(c, l, 94, 424 + i * 144, "b", 123)
    txt(c, "How it works, and", 100, 870, "s", 62, TEAL)
    txt(c, "how lifelib models it", 100, 950, "s", 62, TEAL)
    # the shape of the contract: a cap on the gains, a buffer under the losses
    X, Y, cp, bf = lambda u: 1486 + u * 334, lambda u: 560 - u * 400, 0.44, 0.42
    line(c, X(-1), Y(0), X(1), Y(0), LINE, 1, 5)
    line(c, X(0), Y(-0.8), X(0), Y(0.8), LINE, 1, 5)
    area(c, [(X(cp), Y(cp)), (X(1), Y(1))], [(X(cp), Y(cp)), (X(1), Y(cp))], RED, 0.34)
    area(c, [(X(-1), Y(bf - 1)), (X(-bf), Y(0)), (X(0), Y(0))], [(X(-1), Y(-1)), (X(0), Y(0))], TEAL, 0.32)
    poly(c, [(X(-1), Y(-1)), (X(1), Y(1))], PINK, 1, 10, 1, [30, 24])
    poly(c, [(X(-1), Y(bf - 1)), (X(-bf), Y(0)), (X(0), Y(0)), (X(cp), Y(cp)), (X(1), Y(cp))], TEAL, 1, 22)
    circ(c, X(1), Y(1), 20, PINK)
    txt(c, "Stock index", X(0.66), 176, "b", 60, PINK, 1, 1)
    txt(c, "Cap", X(1) + 6, Y(cp) + 92, "b", 80, WHITE, 1, 1)
    txt(c, "Buffer", X(-1) - 4, Y(0) - 42, "b", 80, WHITE)
