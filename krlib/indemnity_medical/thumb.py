"""The thumbnail of the Indemnity Medical explainer. A player can lay a play button over the middle, so that is left empty."""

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
    for i, s in enumerate(("Indemnity", "Medical")):
        txt(c, s, 92, 506 + i * 184, "b", 168)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "krlib · Medical_KR_S", 102, 980, "m", 38, MUTED)
    # what comes back of a patient's costs, and what stays with the patient
    y0, h, w = 92, 790, 342
    for x, back, name, col, ink in ((1092, 0.8, "main contract", MAIN, INK), (1482, 0.7, "rider", RIDER, WHITE)):
        own_h = h * (1 - back)
        own(c, x, y0, w, own_h, 1)
        own_txt(c, f"patient {1 - back:.0%}", x + w / 2, y0 + own_h / 2 + 17, 48, 1)
        rect(c, x, y0 + own_h + 4, w, h * back - 4, col, 1, 12)
        ym = y0 + own_h + h * back / 2
        txt(c, f"{back:.0%}", x + w / 2, ym + 20, "b", 128, ink, 1, 0.5)
        txt(c, "paid back", x + w / 2, ym + 84, "b", 50, ink, 1, 0.5)
        txt(c, name, x + w / 2, 950, "b", 46, WHITE, 1, 0.5)
