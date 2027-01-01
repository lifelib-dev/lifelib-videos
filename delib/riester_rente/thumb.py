"""The thumbnail of the Riester Pension explainer. A play button can lie over the middle, so that is left empty."""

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
    txt(c, "Germany", 102, 322, "s", 64, AMBER)
    for i, s in enumerate(("Riester", "Pension")):
        txt(c, s, 92, 488 + i * 166, "b", 168)
    txt(c, "Riester-Rente", 101, 738, "s", 60, SOFT)
    txt(c, "How it works, and", 100, 838, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 910, "s", 58, TEAL)
    txt(c, "delib · Riester_DE_S", 102, 982, "m", 38, MUTED)
    # two of them pay into one account, and a pension comes out
    x, y, w, h = 1290, 480, 330, 376
    for pts, col in (
        ([(1268, 292), (1386, 292), (1386, 560)], AMBER),
        ([(1586, 292), (1524, 292), (1524, 560)], PURPLE),
        ([(x + w, 822), (1688, 822)], TEAL),
    ):
        poly(c, pts, col, 1, 9)
    person(c, 1190, 390, 210, AMBER, 1)
    state(c, 1710, 390, 210, PURPLE, 1)
    c.drawPath(cup(x, y, w, h), pt(INK, 1))
    for v, col in ((318, LIME), (236, PURPLE), (176, AMBER)):
        liquid(c, x, y, w, h, v, 2.0, 1, col)
    c.drawPath(cup(x, y, w, h), pt(WHITE, 1, 8, True))
    for j in range(9):
        rect(c, 1690 + j * 18, 856 - 130, 13, 130, TEAL, 1 - 0.9 * io(P(j, 3, 9)), 3)
    txt(c, "She pays in", 1190, 140, "b", 50, AMBER, 1, 0.5)
    txt(c, "So does the state", 1850, 140, "b", 50, PURPLE, 1, 1)
    txt(c, "A pension for life", 1850, 960, "b", 60, TEAL, 1, 1)
