"""The cover image (1920 x 1080): the product name on the left; on the right, a stock index that rises and falls, and savings
that only ever go up."""

from scenes import *


def thumb(c):
    c.drawImage(BG, 0, 0)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 84, 150, 150), 18, 18), True)
    c.drawImageRect(LOGO, skia.Rect.MakeXYWH(100, 84, 150, 150), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.restore()
    txt(c, "lifelib", 284, 194, "b", 108, WHITE)
    txt(c, "Germany", 102, 322, "s", 64, AMBER)
    for i, s in enumerate(("Index-", "Participation", "Annuity")):
        txt(c, s, 94, 455 + i * 134, "b", 136, WHITE)
    txt(c, "Indexpolice", 101, 818, "s", 58, SOFT)
    txt(c, "How it works, and how lifelib models it", 101, 904, "s", 43, TEAL)
    txt(c, "delib · Index_DE_S", 102, 980, "m", 38, MUTED)
    x, y, w, h = 1060, 200, 764, 720
    picture(c, x, y, w, h, 1, 1, 13, 1)
    txt(c, "Stock index", x + 4, y + 66, "b", 66, PINK)
    txt(c, "Savings", x + 30, y + h - 34, "b", 74, TEAL)
