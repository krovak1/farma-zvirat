import math, random
from common import *
from stodola import planks

W, H = 960, 470
OUT = "../../art_raw/"

def sack(c, x, by, w, h, seed):
    rnd = random.Random(seed)
    c.shadow([(x - w / 2, by - 3), (x + w / 2 + 8, by - 3), (x + w / 2 + 8, by + 4), (x - w / 2, by + 4)], -4, 2, 3, .35, (30, 20, 10))
    pts = [(x - w / 2 + 3, by - h), (x + w / 2 - 3, by - h), (x + w / 2 + 2, by - h * .5), (x + w / 2 - 1, by), (x - w / 2 + 1, by), (x - w / 2 - 2, by - h * .5)]
    f = rnd.uniform(.9, 1.1)
    c.poly(pts, (shade((218, 192, 140), f * 1.05), shade((176, 148, 98), f)), tex=.2)
    c.poly([(x - w / 2 + 3, by - h), (x + w / 2 - 3, by - h), (x + w / 2 - 6, by - h + 6), (x - w / 2 + 6, by - h + 6)], (150, 120, 80), alpha=.6)
    c.rect(x - w / 2 + 4, by - h * .62, w - 8, 2, (100, 76, 48), alpha=.7)
    c.text(x - 8, by - h * .5, "ZRNO", 6, (110, 60, 40))

def bg():
    c = Cv(W, H, 3)
    rnd = random.Random(14)
    planks(c, 0, 0, W, 330, (140, 104, 68), 21, pw=16)
    c.rect(0, 0, W, 330, (24, 16, 10), alpha=.3)
    for x in range(-40, W + 80, 190):
        c.capsule((x, 0), (x + 26, 330), 14, (74, 50, 34), tex=.2)
    c.capsule((0, 44), (W, 54), 18, (58, 38, 26), tex=.2)
    c.capsule((0, 150), (W, 150), 12, (74, 50, 34), tex=.2)
    # přihrádky na obilí
    for i, (x, label) in enumerate(((200, "PŠENICE"), (390, "JEČMEN"), (580, "OVES"))):
        c.rect(x, 170, 160, 160, (60, 40, 28)); c.rect(x + 6, 176, 148, 148, ((100, 70, 44), (74, 50, 32)), tex=.15)
        c.poly([(x + 6, 300), (x + 154, 300), (x + 154, 324), (x + 6, 324)], ((226, 190, 98), (186, 146, 64)), tex=.25)
        c.rect(x + 40, 184, 80, 20, (230, 220, 190)); c.text(x + 46, 186, label, 10, (90, 40, 30))
    # okno se světlem
    c.rect(780, 90, 110, 80, (255, 244, 210)); c.rect(780, 90, 110, 80, ((255, 252, 230), (255, 226, 160)))
    c.rect(832, 90, 6, 80, (74, 50, 34))
    c.poly([(780, 170), (890, 170), (960, 420), (700, 440)], (255, 236, 170), alpha=.18)
    # podlaha
    c.rect(0, 330, W, 140, ((150, 112, 70), (110, 78, 48)), tex=.2)
    for i in range(-14, 15):
        xt = 480 + i * 56; xb = 480 + i * 100
        f = rnd.uniform(.88, 1.1)
        c.poly([(xt, 330), (xt + 55, 330), (xb + 99, 470), (xb, 470)], (shade((156, 116, 74), f), shade((112, 80, 50), f)), tex=.18)
        c.poly([(xt, 330), (xt + 1.4, 330), (xb + 2.4, 470), (xb, 470)], (60, 40, 26), alpha=.7)
    for _ in range(500):
        x = rnd.uniform(0, W); y = rnd.uniform(334, 468)
        c.ell(x, y, rnd.uniform(.8, 1.8), rnd.uniform(.6, 1.2), shade((236, 204, 120), rnd.uniform(.7, 1.15)), alpha=.85)
    # pytle
    for i, (x, by, w, h) in enumerate(((60, 350, 60, 44), (118, 352, 56, 40), (84, 316, 58, 40), (38, 396, 60, 44), (884, 354, 64, 46), (930, 352, 56, 44), (904, 316, 60, 42))):
        sack(c, x, by, w, h, i)
    # váha
    c.shadow([(670, 360), (760, 360), (770, 370), (660, 370)], -6, 2, 3, .35, (30, 20, 10))
    c.rect(700, 300, 6, 58, (60, 60, 66)); c.rect(680, 352, 46, 8, (80, 80, 86))
    c.rect(660, 296, 90, 6, (90, 90, 96))
    for sx in (662, 748):
        c.capsule((sx, 300), (sx - 4, 332), 1, (150, 150, 156)); c.capsule((sx, 300), (sx + 4, 332), 1, (150, 150, 156))
        c.ell(sx, 334, 18, 5, (170, 170, 180))
    # žebřík do půdy
    for lx in (470, 494):
        c.capsule((lx, 340), (lx - 14, 150), 4.4, (146, 106, 66), tex=.2)
    for i in range(9):
        t = i / 8
        c.capsule((470 - 14 * t, 340 - 190 * t), (494 - 14 * t, 340 - 190 * t), 3, (126, 90, 56), tex=.2)
    # lampa
    c.capsule((300, 0), (300, 80), 2, (30, 26, 26)); c.rect(290, 78, 20, 26, (34, 30, 30)); c.rect(293, 82, 14, 18, (255, 214, 130))
    c.glow(300, 92, 160, (255, 214, 130), .4, 1.6)
    c.glow(840, 130, 560, (255, 236, 170), .12, 1.2, lock=True)
    c.vignette(.5)
    c.save(OUT + "sypka_bg.png")

if __name__ == "__main__":
    bg(); print("hotovo")
