"""The cover image (1920 x 1080): the product name on the left; on the right, units that pile up while their price goes up
and down, the gate with the rate that is guaranteed, and the pension after it."""

from scenes import *


def thumb(c):
    c.drawImage(BG, 0, 0)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 84, 150, 150), 18, 18), True)
    c.drawImageRect(LOGO, skia.Rect.MakeXYWH(100, 84, 150, 150), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.restore()
    txt(c, "lifelib", 284, 194, "b", 108, WHITE)
    txt(c, "Germany", 102, 312, "s", 60, AMBER)
    for i, s in enumerate(("Unit-Linked", "Deferred", "Annuity")):
        txt(c, s, 93, 448 + i * 139, "b", 144, WHITE)
    txt(c, "Fondsgebundene Rentenversicherung", 102, 794, "s", 43, SOFT)
    txt(c, "How it works, and", 100, 868, "s", 50, TEAL)
    txt(c, "how lifelib models it", 100, 928, "s", 50, TEAL)
    txt(c, "delib · FRV_DE_S", 102, 994, "m", 36, MUTED)
    x, y, w, h = 1040, 200, 784, 720
    picture(c, x, y, w, h, 1, 1, 1, [1] * 7)
    txt(c, "Fund", x + 4, y + 250, "b", 76, TEAL)
    txt(c, "Rate", x + w * 0.6075, y + h * 0.5 - 28, "b", 64, PURPLE, 1, 0.5)
    txt(c, "Pension", x + w, y + h * 0.76 - 30, "b", 60, PINK, 1, 1)
