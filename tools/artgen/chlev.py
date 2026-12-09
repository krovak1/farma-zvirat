import math, random
from common import *
from stodola import planks, hay_bale

W, H = 960, 470
OUT = "../../art_raw/"

def bg():
    c = Cv(W, H, 3)
    rnd = random.Random(6)
    # zadní stěna
    planks(c, 0, 0, W, 330, (132, 96, 62), 4, pw=14)
    c.rect(0, 0, W, 330, (20, 14, 10), alpha=.25)
    # trámy
    for x in range(-40, W + 80, 150):
        c.capsule((x, 0), (x + 40, 330), 12, (74, 50, 34), tex=.2)
    c.capsule((0, 120), (W, 120), 14, (74, 50, 34), tex=.2)
    c.capsule((0, 40), (W, 60), 16, (60, 40, 28), tex=.2)
    # okno se slunečním světlem
    c.rect(700, 70, 150, 130, (255, 244, 210))
    c.rect(700, 70, 150, 130, ((255, 252, 230), (255, 226, 160)))
    c.rect(770, 70, 8, 130, (74, 50, 34)); c.rect(700, 128, 150, 8, (74, 50, 34))
    c.poly([(700, 200), (850, 200), (940, 430), (620, 470), (560, 330)], (255, 236, 170), alpha=.2)
    c.poly([(720, 200), (790, 200), (830, 430), (700, 440)], (255, 246, 200), alpha=.1)
    # žlab, seník
    c.shadow([(60, 336), (270, 336), (290, 350), (50, 350)], -6, 2, 3, .35, (30, 20, 10))
    c.poly([(60, 290), (270, 290), (258, 336), (72, 336)], ((136, 98, 62), (92, 64, 40)), tex=.22)
    c.poly([(68, 290), (262, 290), (260, 300), (70, 300)], (60, 110, 140))
    for i in range(7):
        x = 90 + i * 25
        c.capsule((x, 120), (x - 4, 220), 2.4, (120, 84, 52), tex=.2)
    c.poly([(80, 110), (260, 110), (250, 230), (90, 230)], (60, 40, 28), alpha=.0)
    c.rect(78, 104, 190, 10, (96, 64, 42)); c.rect(78, 228, 190, 8, (96, 64, 42))
    for _ in range(80):
        x = rnd.uniform(86, 260); y = rnd.uniform(116, 228)
        c.capsule((x, y), (x + rnd.uniform(-8, 8), y + rnd.uniform(4, 16)), .9, shade((226, 190, 98), rnd.uniform(.7, 1.1)), alpha=.9)
    # podlaha – sláma
    c.rect(0, 330, W, 140, ((210, 176, 104), (168, 132, 72)), tex=.2)
    for i in range(10):
        c.soft(rnd.uniform(0, W), rnd.uniform(340, 460), rnd.uniform(60, 140), rnd.uniform(10, 26), rnd.choice([(240, 206, 120), (150, 112, 60)]), 8, .4)
    for _ in range(900):
        x = rnd.uniform(0, W); y = rnd.uniform(332, 468)
        L = rnd.uniform(6, 16) * (0.6 + (y - 330) / 140)
        a = rnd.uniform(-.5, .5)
        c.capsule((x, y), (x + math.cos(a) * L, y + math.sin(a) * L * .5), .9, shade((226, 190, 98), rnd.uniform(.65, 1.2)), alpha=.9)
    # hromada slámy (pod ovcemi)
    c.shadow([(410, 352), (650, 352), (660, 372), (400, 372)], -6, 2, 6, .3, (50, 30, 10))
    for (x, y, rx, ry) in ((470, 348, 70, 24), (550, 346, 82, 28), (610, 352, 60, 20), (520, 338, 60, 22)):
        c.ell(x, y, rx, ry, ((236, 204, 120), (184, 144, 76)), tex=.2)
    for _ in range(260):
        a = rnd.uniform(0, 6.28); r = rnd.random() ** .5
        x = 540 + math.cos(a) * 100 * r; y = 346 + math.sin(a) * 26 * r
        c.capsule((x, y), (x + rnd.uniform(-9, 9), y + rnd.uniform(-4, 4)), 1, shade((236, 204, 120), rnd.uniform(.7, 1.15)), alpha=.9)
    # balíky v rohu
    hay_bale(c, 880, 348, 22); hay_bale(c, 920, 352, 18)
    # vrata – výjezd vlevo
    c.rect(0, 140, 40, 200, (180, 220, 150))
    c.glow(0, 250, 140, (255, 246, 200), .5, 1.4)
    c.rect(0, 140, 8, 200, (74, 50, 34))
    # cedule s heslem
    c.poly([(380, 176), (560, 170), (560, 232), (380, 238)], ((236, 226, 196), (210, 196, 160)), tex=.1)
    c.text(392, 184, "HLASOVAT JE RADOST", 11, (110, 36, 36))
    c.text(398, 206, "(ovce jsou pro)", 8, (110, 36, 36))
    # lucerna
    c.capsule((300, 0), (300, 70), 2, (30, 26, 26)); c.rect(290, 68, 20, 26, (34, 30, 30)); c.rect(293, 72, 14, 18, (255, 214, 130))
    c.glow(300, 82, 160, (255, 214, 130), .4, 1.6)
    c.glow(760, 120, 560, (255, 236, 170), .12, 1.2, lock=True)
    c.vignette(.45)
    c.save(OUT + "chlev_bg.png")

if __name__ == "__main__":
    bg(); print("hotovo")
