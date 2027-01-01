"""The cover image: one payment, and an income for life, with some surplus on top of the guaranteed part."""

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
    txt(c, "Germany", 102, 330, "s", 62, AMBER)
    for i, s in enumerate(("Immediate", "Life Annuity")):
        txt(c, s, 93, 474 + i * 146, "b", 138, WHITE)
    txt(c, "Sofortrente", 101, 712, "s", 66, SOFT)
    for i, s in enumerate(("How it works, and", "how lifelib models it")):
        txt(c, s, 101, 822 + i * 68, "s", 54, TEAL)
    txt(c, "delib · Sofort_DE_S", 102, 982, "m", 38, MUTED)
    # the payment, and the income: a part that is guaranteed, and the surplus on top
    Z, h = 896, 600
    rect(c, 1120, Z - h, 160, h, AMBER, 1, 12)
    txt(c, "€", 1200, Z - h / 2 + 40, "b", 124, INK, 1, 0.5)
    n = 13
    for i in range(n):
        stack(c, 1316 + i * 42, Z, 31, 0.72, GUAR, SURP * 1.25 * 1.02**i, min(1, (n - i) / 5), r=5, gap=4)
    line(c, 1100, Z, 1862, Z, MUTED, 1, 4)
    txt(c, "once", 1200, 974, "b", 58, AMBER, 1, 0.5)
    txt(c, "every month, for life", 1316, 974, "b", 58, TEAL)
