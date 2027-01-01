"""The thumbnail of the Occupational Disability explainer. LinkedIn can lay a play button over the middle, so that is left empty."""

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
    txt(c, "Germany", 102, 368, "s", 64, AMBER)
    for i, s in enumerate(("Occupational", "Disability")):
        txt(c, s, 94, 502 + i * 134, "b", 130)
    txt(c, "Selbständige Berufsunfähigkeitsversicherung", 102, 704, "r", 38, SOFT)
    txt(c, "How it works, and", 100, 806, "s", 60, TEAL)
    txt(c, "how lifelib models it", 100, 882, "s", 60, TEAL)
    txt(c, "delib · BU_DE_S", 102, 960, "m", 38, MUTED)
    # the picture of the product, as in the title scene: one person in four falls ill, and is paid an income
    s, y = 166, 268
    for i, job in enumerate(FOUR):
        x = 1142 + i * 199
        worker(c, x, y, s, job, BLUE if i == 2 else mix(MUTED, WHITE, 0.25), 1 if i == 2 else 0.55)
        if i == 2:
            plaster(c, x + 56, y - 92, 94)
            txt(c, "1 in 4", x, y + 190, "b", 76, BLUE, 1, 0.5)
            line(c, x, y + 232, x, 602, BLUE, 0.9, 6, [2, 16])
    for i in range(4):
        month_page(c, 1059 + i * 199, 636, 168, BLUE, 1)
    txt(c, "a monthly income", 1440, 912, "b", 50, BLUE, 1, 0.5)
