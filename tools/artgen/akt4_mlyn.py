from akt4_lib import *
from akt4_lib import _catmull
from akt4_rozcesti import poppies

def cart(c, x, by):
    """Povoz naložený bednami HOTEL."""
    c.shadow([(x - 10, by), (x + 150, by), (x + 176, by + 10), (x + 4, by + 10)], -10, 2, 4, .4, (20, 30, 15))
    c.rect(x, by - 34, 140, 10, ((140, 100, 64), (96, 66, 40)), tex=.22)
    for wx in (x + 26, x + 112):
        c.ell(wx, by - 8, 20, 20, (60, 40, 28)); c.ell(wx, by - 8, 17, 17, ((150, 108, 70), (104, 72, 46)), tex=.2); c.ell(wx, by - 8, 5, 5, (50, 36, 26))
        for k in range(8):
            a = k * math.pi / 4
            c.capsule((wx, by - 8), (wx + math.cos(a) * 17, by - 8 + math.sin(a) * 17), 1.4, (80, 56, 36))
    crate(c, x + 6, by - 82, 62, 48, 1); crate(c, x + 72, by - 76, 58, 42, 2); crate(c, x + 28, by - 124, 60, 42, 3)
    c.capsule((x + 140, by - 30), (x + 190, by - 40), 2.4, (104, 72, 46))

def stone_pile(c, x, y, n, seed):
    rnd = random.Random(seed)
    for i in range(n):
        r = rnd.uniform(7, 13)
        px = x + rnd.uniform(-34, 34); py = y + rnd.uniform(-8, 6) - (abs(px - x) < 20) * rnd.uniform(0, 10)
        c.shadow([(px - r, py), (px + r, py), (px + r + 8, py + 4), (px, py + 4)], 0, 0, 1.6, .35, (20, 30, 15))
        c.ell(px, py - r * .5, r, r * .72, ((172, 168, 158), (118, 114, 106)), tex=.3)
        c.ell(px + r * .3, py - r * .8, r * .4, r * .22, (226, 222, 212), alpha=.5)

def exterior():
    c = Cv(W, H, 3)
    sky(c, 340, .15, sun=(820, 90))
    hills(c, seed=21, base=306, skip=[(520, 960)])
    c.poly([(380, 306), (470, 262), (620, 232), (800, 232), (960, 262), (980, 306)], ((120, 170, 86), (92, 146, 64)), tex=.12)
    vineyard(c, 420, 960, 232, 306, 27)
    ground(c, 322, 31)
    # cesta od mlýna k divákovi
    road(c, [(300, 372, 26), (330, 400, 40), (420, 430, 60), (520, 462, 90)], seed=6)
    road(c, [(360, 408, 30), (200, 412, 34), (60, 420, 40), (-10, 430, 44)], seed=7)
    windmill(c, 290, 392, 1.0, .35, 2)
    # plot za mlýnem
    for x in range(430, 560, 12):
        c.poly([(x, 352), (x + 7, 352), (x + 7, 316), (x + 3.5, 312), (x, 316)], ((166, 130, 92), (112, 84, 58)), tex=.25)
    c.rect(430, 328, 130, 4, (140, 106, 74)); c.rect(430, 340, 130, 4, (140, 106, 74))
    # cedule
    sx = 640
    c.shadow([(sx + 4, 400), (sx + 22, 400), (sx + 74, 414), (sx - 4, 414)], -10, 2, 3, .34, (20, 40, 15))
    for x_ in (sx + 4, sx + 94): c.rect(x_, 248, 9, 154, ((134, 96, 62), (88, 60, 38)), tex=.22)
    c.shadow([(sx - 20, 232), (sx + 120, 232), (sx + 120, 330), (sx - 20, 330)], 5, 5, 3, .4, (20, 30, 15))
    c.rect(sx - 22, 228, 144, 104, ((120, 86, 56), (88, 62, 40)), tex=.2)
    c.rect(sx - 17, 233, 134, 94, ((242, 232, 204), (212, 198, 164)), tex=.07)
    c.text(sx - 8, 237, "VĚTRNÝ MLÝN", 13, (140, 30, 30))
    c.text(sx - 8, 256, "Stavba století", 9.4, (50, 40, 34)); c.text(sx - 8, 270, "Otevření: letos", 9.4, (50, 40, 34))
    c.text(sx - 8, 282, "(vloni, předloni)", 8.6, (110, 70, 50))
    c.text(sx - 8, 298, "Odpracovala zvířata.", 9, (50, 40, 34)); c.text(sx - 8, 312, "Poděkování: výbor.", 9, (50, 40, 34))
    for (x_, y_) in ((sx - 12, 238), (sx + 112, 238), (sx - 12, 322), (sx + 112, 322)): c.ell(x_, y_, 1.6, 1.6, (70, 54, 40))
    # vůz s bednami, kameny
    cart(c, 760, 430)
    stone_pile(c, 540, 450, 16, 3)
    tree(c, 70, 348, .8, 33)
    poppies(c, 20, 20, 940, 440, 466, 5)
    flowers(c, 60, 0, 960, 380, 462, 7, [(255, 255, 255), (250, 220, 90), (240, 110, 120), (200, 120, 220)])
    c.glow(820, 90, 700, (255, 232, 170), .16, 1.2, lock=True)
    c.glow(0, 470, 500, (20, 40, 20), .22, 1.3, lock=True)
    c.vignette(.38)
    c.save(OUT + "mlyn_bg.png")

def wood_wall(c, rnd):
    c.rect(0, 0, W, 336, ((74, 54, 38), (118, 88, 62)), tex=.1)
    x = 0
    while x < W:
        ww = rnd.uniform(26, 34)
        f = rnd.uniform(.88, 1.12)
        c.rect(x, 0, ww - 1.4, 336, (shade((112, 82, 56), f), shade((84, 60, 40), f)), tex=.24)
        for _ in range(3): c.ell(x + ww / 2, rnd.uniform(20, 320), 1.4, 3, shade((84, 60, 40), .55), alpha=.7)
        x += ww
    for xx in range(20, W, 190):
        c.rect(xx, 0, 24, 336, ((92, 62, 40), (62, 42, 28)), tex=.22); c.rect(xx + 16, 0, 6, 336, (30, 20, 14), alpha=.3); c.rect(xx, 0, 5, 336, (200, 160, 110), alpha=.18)
    c.rect(0, 0, W, 34, ((46, 32, 22), (70, 50, 34)), tex=.2)
    for i in range(0, W, 120): c.poly([(i, 34), (i + 40, 34), (i + 20, 70)], (50, 34, 24), alpha=.4)

def gear(c, gx, gy, r, n, col):
    c.shadow([(gx - r, gy - r), (gx + r, gy - r), (gx + r, gy + r), (gx - r, gy + r)], 4, 5, 3, .35, (14, 10, 8))
    for k in range(n):
        a = k * 2 * math.pi / n
        c.poly([(gx + math.cos(a - .12) * r * .86, gy + math.sin(a - .12) * r * .86), (gx + math.cos(a - .09) * (r + 8), gy + math.sin(a - .09) * (r + 8)),
                (gx + math.cos(a + .09) * (r + 8), gy + math.sin(a + .09) * (r + 8)), (gx + math.cos(a + .12) * r * .86, gy + math.sin(a + .12) * r * .86)], shade(col, .85), tex=.2)
    c.ell(gx, gy, r, r, (shade(col, 1.15), shade(col, .8)), tex=.24)
    c.ell(gx, gy, r * .7, r * .7, (shade(col, .55)), alpha=.55)
    for k in range(6):
        a = k * math.pi / 3 + .3
        c.capsule((gx, gy), (gx + math.cos(a) * r * .7, gy + math.sin(a) * r * .7), 3.4, shade(col, .95), tex=.2)
    c.ell(gx, gy, r * .22, r * .22, (56, 40, 28)); c.ell(gx - r * .05, gy - r * .05, r * .08, r * .08, (170, 140, 100))

def sack(c, x, y, w, h, seed):
    rnd = random.Random(seed)
    c.shadow([(x, y), (x + w, y), (x + w + 8, y + 5), (x, y + 5)], -4, 0, 2, .4, (10, 8, 6))
    c.poly([(x + 4, y), (x + w - 4, y), (x + w, y - h * .5), (x + w - 6, y - h + 6), (x + w * .6, y - h), (x + w * .4, y - h + 3), (x + 6, y - h + 6), (x, y - h * .5)], ((226, 214, 184), (188, 174, 142)), tex=.22)
    c.rect(x + w * .35, y - h + 3, w * .3, 4, (150, 120, 90)); c.capsule((x + 6, y - h * .55), (x + w - 6, y - h * .5), .9, (170, 150, 118), alpha=.6)
    c.text(x + w * .22, y - h * .5, "MOUKA", max(6, w * .2), (120, 40, 40))
    for k in range(3): c.capsule((x + 4 + k * w / 3, y - 3), (x + 8 + k * w / 3, y - h * .8), .7, (150, 134, 106), alpha=.4)

def interior():
    c = Cv(W, H, 3)
    rnd = random.Random(4)
    wood_wall(c, rnd)
    # podlaha – široká prkna / kameny
    c.rect(0, 336, W, 134, ((128, 118, 104), (84, 76, 66)), tex=.2)
    yy = 336; row = 0
    while yy < 470:
        hh = 9 + (yy - 336) * .16; xx = -(row % 2) * 44
        while xx < W:
            ww = 56 + (yy - 336) * .5; f = rnd.uniform(.86, 1.14)
            c.poly([(xx + 1, yy + 1), (xx + ww - 1, yy + 1), (xx + ww - 1, yy + hh - 1), (xx + 1, yy + hh - 1)], (shade((150, 140, 124), f), shade((106, 98, 86), f)), tex=.24)
            xx += ww
        yy += hh; row += 1
    # soukolí
    c.rect(186, 0, 14, 96, ((90, 62, 40), (62, 42, 28)), tex=.22)
    gear(c, 190, 164, 88, 16, (150, 108, 68)); gear(c, 340, 118, 54, 10, (138, 98, 62)); gear(c, 112, 262, 48, 9, (132, 94, 60))
    c.capsule((190, 164), (112, 262), 5, (80, 56, 36), alpha=0)
    # násypka nad mlýnským kamenem
    c.shadow([(520, 62), (690, 62), (640, 196), (570, 196)], 5, 6, 4, .4, (14, 10, 8))
    c.poly([(516, 58), (694, 58), (642, 196), (568, 196)], ((150, 108, 70), (108, 76, 48)), tex=.2)
    for i in range(4): c.capsule((540 + i * 38, 62), (580 + i * 14, 194), .8, (70, 48, 32), alpha=.5)
    c.rect(512, 54, 186, 8, (96, 68, 44)); c.rect(596, 196, 20, 66, (120, 88, 58)); c.rect(560, 258, 92, 16, ((150, 140, 128), (100, 92, 82)), tex=.3)
    c.rect(524, 66, 8, 128, (255, 220, 170), alpha=.14)
    # brzdová páka
    c.shadow([(612, 214), (622, 214), (622, 340), (612, 340)], 4, 0, 2, .4, (14, 10, 8))
    c.rect(604, 210, 10, 132, ((92, 70, 52), (56, 42, 32)), tex=.24)
    c.capsule((609, 218), (574, 176), 6, (172, 46, 46)); c.ell(571, 173, 9, 9, (210, 56, 56)); c.ell(568, 170, 3, 3, (255, 160, 150))
    c.rect(598, 232, 22, 10, (58, 58, 64)); c.rect(598, 300, 22, 10, (58, 58, 64))
    # okénko s paprskem
    c.rect(764, 62, 80, 100, (44, 30, 22)); c.rect(770, 68, 68, 88, ((196, 224, 244), (244, 252, 255)))
    c.rect(802, 68, 3, 88, (60, 42, 30)); c.rect(770, 108, 68, 3, (60, 42, 30))
    c.poly([(770, 156), (838, 156), (730, 338), (560, 338)], (255, 236, 176), alpha=.16)
    c.poly([(800, 156), (838, 156), (800, 338), (700, 338)], (255, 240, 190), alpha=.1)
    for _ in range(40):
        t = rnd.random(); x = 770 - 210 * t + rnd.uniform(0, 68 * (1 - t) + 40 * t); y = 156 + 182 * t
        c.ell(x, y, rnd.uniform(.8, 1.8), rnd.uniform(.8, 1.8), (255, 248, 220), alpha=rnd.uniform(.3, .8))
    c.glow(800, 110, 220, (255, 236, 180), .35, 1.6)
    # poklop pod kamenem
    c.ell(470, 412, 90, 24, (18, 14, 12)); c.ell(470, 410, 80, 19, (6, 4, 4))
    c.ell(470, 420, 80, 19, (14, 10, 8), alpha=.0)
    # žebřík a pytle
    sack(c, 856, 420, 56, 60, 1); sack(c, 906, 428, 50, 54, 2); sack(c, 872, 362, 54, 56, 3)
    c.capsule((690, 210), (700, 340), 2.6, (110, 78, 50)); c.capsule((724, 212), (734, 340), 2.6, (110, 78, 50))
    for i in range(7): c.capsule((694 + i * 0.6, 230 + i * 17), (728 + i * 0.6, 232 + i * 17), 2, (130, 94, 62))
    # bedny HOTEL
    crate(c, 38, 362, 76, 54, 1); crate(c, 120, 378, 66, 46, 2); crate(c, 54, 312, 72, 50, 3)
    # ven (dveře)
    c.shadow([(0, 296), (50, 296), (50, 402), (0, 402)], 3, 0, 2, .5, (10, 8, 6))
    c.rect(0, 292, 50, 112, (50, 34, 24)); c.rect(4, 298, 40, 106, ((130, 90, 56), (92, 62, 38)), tex=.22)
    for i in range(1, 4): c.rect(4 + i * 10, 298, 1, 106, (50, 32, 20), alpha=.7)
    c.rect(4, 320, 40, 5, (38, 34, 34)); c.rect(4, 378, 40, 5, (38, 34, 34))
    c.glow(24, 350, 80, (255, 240, 200), .25, 1.5)
    # lucerna
    c.rect(399, 0, 2, 84, (30, 26, 24)); c.poly([(388, 84), (412, 84), (416, 112), (384, 112)], (58, 48, 40)); c.ell(400, 100, 6, 9, (255, 224, 140)); c.glow(400, 100, 160, (255, 190, 100), .5, 1.6)
    c.vignette(.5)
    c.save(OUT + "mlynv_bg.png")

def kamen():
    for name, shift in (("mlynv_kamen.png", 0), ("mlynv_kamen2.png", 86)):
        c = Cv(300, 100, 8)
        x = 110 + shift
        c.shadow([(x - 92, 80), (x + 92, 80), (x + 104, 94), (x - 80, 94)], 0, 0, 4, .45, (8, 6, 6))
        c.ell(x, 64, 92, 24, ((126, 122, 114), (84, 82, 76)), tex=.25)
        c.rect(x - 92, 46, 184, 18, ((108, 106, 100), (72, 70, 66)), tex=.25)
        c.ell(x, 46, 92, 24, ((176, 172, 162), (140, 136, 126)), tex=.32)
        c.ell(x, 46, 15, 5, (36, 32, 30))
        for k in range(16):
            a = k * math.pi / 8
            c.capsule((x + math.cos(a) * 18, 46 + math.sin(a) * 5), (x + math.cos(a) * 84, 46 + math.sin(a) * 21), .9, (104, 100, 94), alpha=.6)
        c.ell(x - 40, 40, 26, 4, (240, 236, 226), alpha=.25)
        c.save(OUT + name)

def pole_cesta():
    """Polní cesta za humna: vpravo od plotu, od hlavní silnice podél konce plotu nahoru k pastvinám v kopcích."""
    import random
    rnd = random.Random(7)
    W, H = 170, 158                                    # na scéně: levý okraj x=795, horní okraj y=262 (spodek y=420)
    c = Cv(W, H, 8)
    pts = [(109, 20, 3), (108, 30, 5), (106, 46, 8), (103, 66, 13), (99, 92, 22), (95, 124, 31), (93, 156, 39)]
    road(c, pts, seed=11, base=((196, 166, 112), (166, 134, 88)))
    s = _catmull(pts)
    for i, p in enumerate(s):
        for side in (-1, 1):
            if rnd.random() < .55:
                x = p[0] + side * (p[2] + rnd.uniform(-1, 3)); y = p[1] + rnd.uniform(-1, 2)
                for k in range(3):
                    c.capsule((x + k * 1.6 - 2, y + 1.5), (x + k * 1.9 - 2.6 + rnd.uniform(-1, 1), y - rnd.uniform(3, 6)), .7, (74 + rnd.randint(0, 40), 140 + rnd.randint(0, 40), 54), alpha=.95)
            if rnd.random() < .12:
                c.ell(p[0] + side * (p[2] + 4), p[1] - 1, 1.3, 1.3, rnd.choice([(244, 214, 80), (240, 240, 232), (226, 110, 96)]))
    # cedulka vlevo od cesty, pod plotem
    c.rect(72, 70, 4, 28, ((120, 86, 56), (84, 58, 38)), tex=.18)
    c.shadow([(66, 98), (80, 98), (86, 102), (70, 102)], 0, 0, 1.2, .4, (30, 50, 20))
    c.poly([(40, 66), (82, 66), (88, 72), (82, 78), (40, 78)], ((232, 214, 150), (206, 186, 120)), tex=.15)
    c.text(43, 68, "ZA HUMNA", 6, (70, 44, 28))
    c.save(OUT + "pole_cesta.png", (340, 316))

if __name__ == "__main__":
    exterior(); interior(); kamen()
