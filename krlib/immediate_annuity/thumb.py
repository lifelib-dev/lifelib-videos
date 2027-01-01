"""The cover image: one payment, a monthly income, and the payment back at the end."""

from scenes import *


def thumb(c):
    c.drawImage(BG, 0, 0)
    z = 150
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 84, z, z), 15, 15), True)
    c.drawImageRect(
        LOGO, skia.Rect.MakeXYWH(100, 84, z, z), skia.SamplingOptions(skia.CubicResampler.Mitchell()), pt(WHITE)
    )
    c.restore()
    txt(c, "lifelib", 284, 194, "b", 108, WHITE)
    txt(c, "South Korea", 102, 322, "s", 64, AMBER)
    for i, s in enumerate(("Immediate", "Annuity")):
        txt(c, s, 92, 506 + i * 184, "b", 168, WHITE)
    for i, s in enumerate(("How it works, and", "how lifelib models it")):
        txt(c, s, 100, 832 + i * 74, "s", 58, TEAL)
    txt(c, "krlib · Immediate_KR_S", 102, 980, "m", 38, MUTED)
    # the payment, the income, and the payment back
    Z, h = 896, 560
    for x in (1112, 1702):
        rect(c, x, Z - h, 144, h, AMBER, 1, 12)
        txt(c, "₩", x + 72, Z - h / 2 + 36, "b", 104, INK, 1, 0.5)
    n = 11
    for i in range(n):
        rect(c, 1290 + i * 35.6, Z - 150, 24, 150, TEAL, 1, 5)
    line(c, 1096, Z, 1862, Z, MUTED, 1, 4)
    txt(c, "in", 1184, 976, "b", 60, AMBER, 1, 0.5)
    txt(c, "every month", 1480, 976, "b", 60, TEAL, 1, 0.5)
    txt(c, "back", 1774, 976, "b", 60, AMBER, 1, 0.5)
