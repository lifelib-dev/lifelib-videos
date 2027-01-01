"""The cover image (1920 x 1080): the product name on the left; on the right, funds that rise and fall, the net that catches
them, and the pension after it."""

from scenes import *


def thumb(c):
    c.drawImage(BG, 0, 0)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 84, 150, 150), 18, 18), True)
    c.drawImageRect(LOGO, skia.Rect.MakeXYWH(100, 84, 150, 150), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.restore()
    txt(c, "lifelib", 284, 194, "b", 108, WHITE)
    txt(c, "South Korea", 102, 322, "s", 64, AMBER)
    for i, s in enumerate(("Variable", "Annuity")):
        txt(c, s, 92, 506 + i * 184, "b", 168, WHITE)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "krlib · VA_KR_S", 102, 980, "m", 38, MUTED)
    x, y, w, h = 1060, 200, 764, 720
    picture(c, x, y, w, h, 1, 1, 1, 1, 0, [1] * 6, 0, 13)
    txt(c, "Funds", x + 4, y + 70, "b", 74, TEAL)
    txt(c, "Safety net", x + w * 0.36, y + h - 76, "b", 66, PURPLE, 1, 0.5)
    txt(c, "Pension", x + w, y + h * 0.6 - 24, "b", 62, PINK, 1, 1)
