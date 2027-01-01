"""The cover image (1920 x 1080): the product name on the left, an investment inside a life insurance policy on the right."""

from scenes import *


def thumb(c):
    c.drawImage(BG, 0, 0)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(100, 84, 150, 150), 18, 18), True)
    c.drawImageRect(LOGO, skia.Rect.MakeXYWH(100, 84, 150, 150), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    c.restore()
    txt(c, "lifelib", 284, 194, "b", 108, WHITE)
    txt(c, "United Kingdom", 102, 322, "s", 64, AMBER)
    for i, s in enumerate(("Unit-Linked", "Bond")):
        txt(c, s, 92, 506 + i * 184, "b", 168, WHITE)
    txt(c, "How it works, and", 100, 832, "s", 58, TEAL)
    txt(c, "how lifelib models it", 100, 906, "s", 58, TEAL)
    txt(c, "uklib · ULB_UK_S", 102, 980, "m", 38, MUTED)
    x, y, w, h = 1190, 290, 620, 590
    policy(c, x, y, w, h, 1)
    txt(c, "Investment", x + w / 2, y + h - 58, "b", 78, WHITE, 1, 0.5)
    txt(c, "Life insurance", x + 44, y + 92, "b", 62, BLUE)
    txt(c, "£", x + w - 128, y - 62, "b", 130, AMBER, 1, 1)
    u, v = x + w - 84, y + 128  # the tip of the arrow
    line(c, u, y - 156, u, v - 50, AMBER, 1, 20)
    head_ = [(u - 36, v - 48), (u + 36, v - 48), (u, v)]
    area(c, head_[:2], [head_[2]], AMBER, 1)
    poly(c, [*head_, head_[0]], AMBER, 1, 10)
