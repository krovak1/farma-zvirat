import math, random
from common import *

W, H = 960, 470
OUT = "../../art_raw/"

def barrel(c, cx, by, w, h, seed):
    rnd = random.Random(seed)
    c.shadow([(cx - w / 2, by - 4), (cx + w / 2, by - 4), (cx + w / 2 + 14, by + 6), (cx - w / 2, by + 6)], -6, 2, 3, .4, (10, 8, 10))
    pts = [(cx - w / 2 + 6, by - h), (cx + w / 2 - 6, by - h), (cx + w / 2, by - h * .55), (cx + w / 2 - 6, by), (cx - w / 2 + 6, by), (cx - w / 2, by - h * .55)]
    c.poly(pts, ((128, 84, 52), (84, 54, 34)), tex=.2)
    for i in range(1, 7):
        x = cx - w / 2 + i * w / 7
        c.rect(x - .5, by - h, 1, h, (50, 32, 20), alpha=.6)
    for fy in (by - h * .85, by - h * .2):
        c.rect(cx - w / 2 + 1, fy, w - 2, 5, ((90, 92, 98), (50, 52, 58)))
    c.rect(cx - w / 2 + 6, by - h, 6, h, (255, 220, 170), alpha=.14)
    c.ell(cx, by - h * .5, 5, 5, (30, 26, 24)); c.rect(cx - 2, by - h * .5, 4, 14, (70, 70, 76))
    c.ell(cx, by - h * .5 + 15, 3, 2, (170, 40, 50), alpha=.8)

def bg():
    c = Cv(W, H, 3)
    rnd = random.Random(2)
    c.rect(0, 0, W, 330, ((46, 42, 46), (84, 76, 72)), tex=.08)
    # kamenné zdivo
    y = 0
    while y < 330:
        x = -rnd.uniform(0, 40); hh = rnd.uniform(24, 34)
        while x < W:
            ww = rnd.uniform(34, 62)
            f = rnd.uniform(.8, 1.15) * (0.75 + 0.35 * y / 330)
            c.poly([(x + 1.5, y + 1.5), (x + ww - 1.5, y + 1.5), (x + ww - 2, y + hh - 1.5), (x + 2, y + hh - 1.5)], (shade((104, 96, 90), f), shade((78, 72, 68), f)), tex=.22)
            x += ww
        y += hh
    # klenby
    for ax in (150, 480, 810):
        c.poly([(ax - 170, 330), (ax - 150, 330), (ax - 100, 90), (ax, 30), (ax + 100, 90), (ax + 150, 330), (ax + 170, 330), (ax + 120, 70), (ax, -10), (ax - 120, 70)], ((60, 52, 50), (40, 34, 34)), tex=.12)
    c.rect(0, 0, W, 30, (20, 16, 18), alpha=.6)
    # podlaha – dlaždice
    c.rect(0, 326, W, 144, ((72, 66, 64), (46, 42, 44)), tex=.15)
    yy = 326; row = 0
    while yy < 470:
        hh = 8 + (yy - 326) * .16
        xx = -(row % 2) * 40
        while xx < W:
            ww = 50 + (yy - 326) * .5
            f = rnd.uniform(.85, 1.12)
            c.poly([(xx + 1, yy + 1), (xx + ww - 1, yy + 1), (xx + ww - 1, yy + hh - 1), (xx + 1, yy + hh - 1)], (shade((84, 78, 76), f), shade((62, 58, 58), f)), tex=.2)
            xx += ww
        yy += hh; row += 1
    c.soft(300, 440, 70, 14, (34, 44, 60), 6, .6)
    c.soft(300, 440, 40, 7, (90, 120, 150), 4, .25)
    # schody nahoru
    c.poly([(20, 330), (20, 40), (210, 40), (210, 330)], (14, 12, 16))
    c.poly([(30, 50), (200, 50), (200, 100), (30, 100)], (230, 214, 160), alpha=.0)
    c.glow(115, 60, 130, (255, 226, 160), .5, 1.5)
    for i in range(9):
        sx = 40 + i * 18; sy = 310 - i * 28
        c.poly([(sx, sy), (sx + 90, sy), (sx + 90, sy - 24), (sx, sy - 24)], ((130, 90, 58), (84, 58, 38)), tex=.15)
        c.rect(sx, sy - 24, 90, 3, (190, 150, 100), alpha=.7)
    c.rect(18, 36, 8, 300, (70, 48, 32), tex=.2)
    # police s lahvemi
    c.shadow([(330, 100), (530, 100), (530, 140), (330, 140)], 4, 4, 3, .4, (10, 8, 10))
    for sy in (140, 210):
        c.rect(326, sy, 210, 8, ((130, 90, 58), (84, 58, 38)), tex=.15)
        x = 336
        while x < 524:
            col = rnd.choice([(40, 88, 52), (150, 90, 30), (50, 70, 40), (110, 56, 40)])
            hh = rnd.uniform(34, 52)
            c.rect(x, sy - hh, 10, hh, (shade(col, 1.3), shade(col, .75)), tex=.1)
            c.rect(x + 3, sy - hh - 7, 4, 8, shade(col, .7))
            c.rect(x + 1.4, sy - hh * .55, 7.2, 8, (232, 220, 190))
            x += 14
    # sudy
    barrel(c, 380, 340, 90, 100, 1); barrel(c, 500, 346, 100, 112, 2); barrel(c, 292, 345, 70, 82, 3)
    # cela – vyhloubená
    c.shadow([(580, 112), (880, 112), (880, 334), (580, 334)], -6, 0, 3, .5, (0, 0, 0))
    c.rect(570, 104, 320, 240, ((38, 34, 38), (26, 22, 26)), tex=.1)
    c.rect(594, 124, 272, 206, ((22, 18, 22), (36, 30, 30)))
    c.glow(730, 226, 150, (255, 190, 100), .35, 1.5)
    c.poly([(594, 304), (866, 304), (866, 330), (594, 330)], ((150, 120, 66), (110, 84, 44)), tex=.3)
    for _ in range(90):
        x = rnd.uniform(596, 862); y = rnd.uniform(300, 328)
        c.capsule((x, y), (x + rnd.uniform(-7, 7), y - rnd.uniform(1, 5)), .8, shade((200, 168, 90), rnd.uniform(.7, 1.1)), alpha=.8)
    c.rect(606, 280, 80, 26, ((126, 86, 54), (84, 58, 36)), tex=.2); c.rect(612, 306, 6, 24, (66, 44, 28)); c.rect(674, 306, 6, 24, (66, 44, 28))
    # lucerna
    c.capsule((480, 0), (480, 60), 2, (30, 26, 26))
    c.rect(470, 58, 20, 24, (34, 30, 30)); c.rect(473, 62, 14, 16, (255, 204, 110))
    c.glow(480, 70, 230, (255, 190, 100), .42, 1.6)
    c.glow(480, 220, 700, (255, 170, 80), .14, 1.2, lock=True)
    # pavučina, kapky
    for i in range(7):
        c.capsule((0, 0), (46 + i * 4, 40 - i * 4), .5, (210, 210, 220), alpha=.5)
    c.vignette(.62)
    c.save(OUT + "sklep_bg.png")
    # mříže
    f = Cv(W, H, 3)
    for i in range(0, 16):
        x = 598 + i * 17.2
        f.capsule((x, 116), (x, 334), 4.6, ((70, 72, 78)))
        f.capsule((x - 1, 116), (x - 1, 334), 1.4, (150, 152, 160), alpha=.7)
    for yy in (122, 226, 318):
        f.rect(590, yy, 284, 7, ((86, 88, 96), (44, 46, 52)))
    f.rect(584, 108, 296, 10, (50, 52, 58)); f.rect(584, 330, 296, 8, (50, 52, 58))
    f.rect(836, 214, 28, 36, ((96, 92, 70), (58, 54, 40))); f.ell(850, 214, 11, 14, (96, 92, 70)); f.ell(850, 214, 6, 8, (20, 20, 20))
    f.rect(842, 222, 16, 20, ((140, 120, 60), (92, 76, 34)))
    f.ell(850, 232, 2.2, 3, (20, 16, 10))
    f.save(OUT + "sklep_fg.png")

if __name__ == "__main__":
    bg(); print("hotovo")
