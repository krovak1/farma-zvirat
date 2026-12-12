from akt4_lib import *

def scarecrow(c, sx, by):
    c.shadow([(sx - 18, by - 2), (sx + 18, by - 2), (sx + 46, by + 7), (sx - 4, by + 7)], 0, 0, 4, .35, (20, 40, 15))
    # pole + příčný trám
    c.capsule((sx, by), (sx, by - 126), 4.6, (116, 84, 54), tex=.2)
    c.capsule((sx - 52, by - 92), (sx + 52, by - 94), 3.8, (110, 78, 50), tex=.2)
    # kabát
    c.poly([(sx - 26, by - 104), (sx + 26, by - 104), (sx + 31, by - 50), (sx - 31, by - 50)], ((88, 118, 156), (56, 82, 118)), tex=.2)
    c.poly([(sx - 26, by - 104), (sx - 6, by - 104), (sx - 8, by - 50), (sx - 31, by - 50)], (40, 60, 90), alpha=.35)
    c.rect(sx - 1, by - 100, 2, 50, (36, 52, 78), alpha=.8)
    for yy in (by - 90, by - 76, by - 62): c.ell(sx + 6, yy, 1.8, 1.8, (232, 216, 160))
    # záplaty
    c.poly([(sx + 8, by - 84), (sx + 22, by - 86), (sx + 21, by - 70), (sx + 9, by - 69)], (176, 78, 62), tex=.15)
    c.poly([(sx - 25, by - 66), (sx - 12, by - 64), (sx - 14, by - 54), (sx - 26, by - 55)], (196, 170, 90), tex=.15)
    for i in range(6): c.rect(sx + 8, by - 84 + i * 3, 13, .7, (50, 30, 24), alpha=.6)
    # rukávy
    for side in (-1, 1):
        c.poly([(sx + side * 26, by - 102), (sx + side * 54, by - 100), (sx + side * 56, by - 82), (sx + side * 27, by - 84)], ((84, 112, 150), (54, 78, 112)), tex=.2)
        for i in range(5):
            a = (i - 2) * .22
            c.capsule((sx + side * 55, by - 91), (sx + side * (64 + abs(i - 2) * -2), by - 91 + math.sin(a) * 14 + 6), 1.0, (224, 196, 98))
    # sláma zespodu kabátu
    for i in range(14):
        xx = sx - 28 + i * 4.2
        c.capsule((xx, by - 50), (xx + math.sin(i) * 3, by - 40 - (i % 3) * 3), .9, (224, 196, 98), alpha=.95)
    # hlava
    c.ell(sx, by - 118, 13, 14, ((238, 212, 160), (210, 176, 124)), tex=.15)
    c.ell(sx + 4, by - 121, 5, 6, (255, 240, 205), alpha=.3)
    c.ell(sx - 4.5, by - 120, 2.2, 2.2, (30, 24, 20)); c.ell(sx + 4.5, by - 120, 2.2, 2.2, (30, 24, 20))
    for i in range(5): c.capsule((sx - 5 + i * 2.5, by - 111 + (1 if 0 < i < 4 else 0)), (sx - 2.5 + i * 2.5, by - 111 + (1 if 0 < i < 4 else 0)), .8, (60, 40, 30))
    c.ell(sx, by - 114.5, 2, 2.4, (200, 130, 100))
    # klobouk
    c.ell(sx, by - 128, 24, 6.5, (62, 70, 60)); c.ell(sx, by - 129, 23, 5, (86, 96, 82))
    c.poly([(sx - 12, by - 128), (sx + 12, by - 128), (sx + 9, by - 148), (sx - 9, by - 148)], ((84, 94, 80), (56, 64, 54)), tex=.15)
    c.rect(sx - 10, by - 136, 20, 4, (190, 56, 56))
    c.poly([(sx + 6, by - 134), (sx + 11, by - 134), (sx + 16, by - 140), (sx + 14, by - 142)], (232, 200, 70))
    # vrána na rameni
    cx_, cy_ = sx + 54, by - 98
    c.ell(cx_, cy_ - 6, 7, 5, (26, 26, 34)); c.ell(cx_ + 6, cy_ - 11, 3.6, 3.4, (26, 26, 34)); c.poly([(cx_ + 9, cy_ - 12), (cx_ + 15, cy_ - 10), (cx_ + 9, cy_ - 9)], (210, 170, 70))
    c.poly([(cx_ - 5, cy_ - 6), (cx_ - 15, cy_ - 2), (cx_ - 6, cy_ - 2)], (22, 22, 30)); c.ell(cx_ + 7, cy_ - 12, .9, .9, (230, 230, 230))

def signpost(c, px):
    c.shadow([(px - 8, 418), (px + 8, 418), (px + 44, 430), (px - 8, 430)], -14, 2, 3, .34, (20, 40, 15))
    c.rect(px - 6, 186, 12, 236, ((134, 96, 62), (88, 60, 38)), tex=.22)
    c.rect(px + 1, 186, 4, 236, (214, 176, 130), alpha=.2)
    c.poly([(px - 8, 186), (px + 8, 186), (px, 176)], (104, 72, 46))
    for (y, txt, d, col) in ((206, "MLÝN", 1, (238, 214, 150)), (244, "KAPLE", -1, (230, 204, 146)), (282, "SKLÍPEK", 1, (240, 196, 130)), (320, "FARMA", -1, (222, 204, 154))):
        x0, x1 = (px + 2, px + 106) if d > 0 else (px - 106, px - 2)
        tip = x1 + 20 if d > 0 else x0 - 20
        pts = [(x0, y), (x1, y), (tip, y + 14), (x1, y + 28), (x0, y + 28)] if d > 0 else [(x1, y), (x0, y), (tip, y + 14), (x0, y + 28), (x1, y + 28)]
        c.shadow(pts, 3, 4, 2, .35, (30, 24, 16))
        c.poly(pts, (col, shade(col, .8)), tex=.2)
        c.poly(pts[:3] if d > 0 else pts[:3], (255, 250, 220), alpha=.12)
        c.rect(min(x0, x1), y + 2, abs(x1 - x0), 1.4, (255, 250, 225), alpha=.35)
        c.ell(x0 + (5 if d > 0 else abs(x1 - x0) - 5), y + 14, 1.7, 1.7, (80, 64, 50))
        tx = (x0 + 12) if d > 0 else (x0 + 10)
        c.text(tx, y + 6, txt, 13, (74, 44, 26))
        arrow = "→" if d > 0 else "←"
        c.text((x1 - 2) if d > 0 else (x0 + 2), y + 6, "", 11, (74, 44, 26))

def wheat_patch(c, x0, x1, y0, y1, seed):
    rnd = random.Random(seed)
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    c.soft(cx, cy + 4, rx + 6, ry + 2, (176, 150, 70), 7, .85)
    pts = []
    for i in range(60):
        pts.append((i, cx + math.cos(i / 60 * 6.283) * rx * (1 + .05 * math.sin(i * 1.7)), cy + math.sin(i / 60 * 6.283) * ry * (1 + .06 * math.cos(i * 2.3))))
    c.poly([(x, y) for _, x, y in pts], ((200, 170, 82), (172, 140, 62)), tex=.12)
    for _ in range(int(rx * ry / 5)):
        a = rnd.uniform(0, 6.283); r = math.sqrt(rnd.random())
        x = cx + math.cos(a) * rx * r * .97; y = cy + math.sin(a) * ry * r * .97 + 8
        h = 10 + (y - y0) * .2
        sh = rnd.uniform(.85, 1.15)
        c.capsule((x, y), (x + rnd.uniform(-2, 2), y - h), .9, shade((206, 176, 84), sh), alpha=.95)
        c.ell(x + rnd.uniform(-1, 1), y - h - 2, 1.1, 2.6, shade((232, 200, 98), sh))

def poppies(c, n, x0, x1, y0, y1, seed):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        c.capsule((x, y), (x, y + 5), .6, (60, 110, 44))
        c.ell(x, y, 2.4, 2, (214, 46, 52)); c.ell(x, y, .8, .8, (40, 20, 20))

def cellar(c, dx, by):
    """Sklípek zahloubený do kopce: kamenný portál, vinná réva, dubová vrata."""
    # kopec
    hp = [(dx - 150, by + 14)] + [(dx + math.cos(math.pi - a * math.pi / 20) * 150 + 10, by + 14 - math.sin(a * math.pi / 20) * 136) for a in range(21)] + [(dx + 170, by + 14)]
    c.poly(hp, ((116, 170, 78), (72, 120, 48)), tex=.14)
    tufts(c, 60, dx - 120, dx + 150, by - 100, by, 91, [(70, 120, 50), (96, 150, 62), (54, 100, 40)], h=(4, 9))
    # portál
    c.shadow([(dx - 38, by - 98), (dx + 38, by - 98), (dx + 38, by), (dx - 38, by)], 4, 3, 3, .45, (20, 30, 15))
    pts = [(dx - 40, by), (dx - 40, by - 70)] + [(dx + math.cos(math.pi - a * math.pi / 12) * 40, by - 70 - math.sin(a * math.pi / 12) * 34) for a in range(13)] + [(dx + 40, by)]
    c.poly(pts, ((172, 166, 154), (118, 112, 104)), tex=.24)
    for i in range(12):
        a = math.pi - i * math.pi / 11.0
        c.capsule((dx + math.cos(a) * 28, by - 70 - math.sin(a) * 24), (dx + math.cos(a) * 41, by - 70 - math.sin(a) * 35), .9, (66, 62, 58), alpha=.7)
    for r_ in range(7): c.rect(dx - 40, by - r_ * 10 - 2, 12, 1.1, (66, 62, 58), alpha=.55); c.rect(dx + 28, by - r_ * 10 - 2, 12, 1.1, (66, 62, 58), alpha=.55)
    pts = [(dx - 29, by), (dx - 29, by - 68)] + [(dx + math.cos(math.pi - a * math.pi / 12) * 29, by - 68 - math.sin(a * math.pi / 12) * 24) for a in range(13)] + [(dx + 29, by)]
    c.poly(pts, ((120, 76, 42), (84, 52, 28)), tex=.22)
    for i in range(1, 6): c.rect(dx - 29 + i * 58 / 6 - .5, by - 88, 1.1, 88, (46, 28, 16), alpha=.75)
    for yy in (by - 66, by - 26): c.rect(dx - 29, yy, 58, 4, (36, 34, 34)); c.ell(dx - 24, yy + 2, 3, 3, (36, 34, 34))
    c.ell(dx + 17, by - 40, 3.6, 3.6, (20, 18, 18)); c.ell(dx + 16.4, by - 40.6, 2.2, 2.2, (214, 170, 80))
    c.rect(dx - 24, by - 8, 48, 8, (30, 22, 14), alpha=.0)
    # cedulka
    c.rect(dx - 22, by - 122, 44, 15, ((126, 90, 58), (88, 62, 38)), tex=.2); c.text(dx - 19, by - 121, "SKLÍPEK", 9, (240, 224, 186))
    c.capsule((dx - 16, by - 108), (dx - 16, by - 100), .8, (60, 44, 30)); c.capsule((dx + 16, by - 108), (dx + 16, by - 100), .8, (60, 44, 30))
    # prah
    c.poly([(dx - 46, by + 2), (dx + 46, by + 2), (dx + 52, by + 10), (dx - 52, by + 10)], ((190, 184, 170), (140, 134, 122)), tex=.2)
    # réva
    for i in range(46):
        vx = dx - 44 + math.sin(i * .5) * 4 + (i % 3) * 1.3; vy = by - 20 - i * 2.2
        foliage(c, vx, vy, 5, 4, 4, i + 5, (46, 100, 40), (120, 172, 62), bsize=(2.2, 4))

def bg():
    c = Cv(W, H, 3)
    sky(c, 330, .05)
    hills(c, seed=5, base=300, skip=[(100, 230), (640, 960)])
    # kaple v dálce na pahorku
    c.poly([(0, 316), (60, 296), (230, 292), (330, 314), (330, 330), (0, 330)], ((124, 172, 92), (92, 142, 64)), tex=.1)
    chapel(c, 150, 304, .36, 4)
    # vinice
    c.poly([(470, 300), (520, 250), (600, 214), (720, 200), (830, 214), (920, 250), (980, 300)], ((120, 170, 86), (92, 146, 64)), tex=.12)
    vineyard(c, 500, 940, 214, 300, 9)
    c.soft(720, 214, 70, 10, (170, 210, 110), 6, .5)
    windmill(c, 720, 222, .42, .4, 3)
    ground(c, 312, 3)
    # lán obilí vlevo se strašákem
    wheat_patch(c, 140, 440, 352, 428, 11)
    poppies(c, 26, 170, 410, 366, 420, 3)
    # cesty – rozcestí
    road(c, [(500, 330, 9), (500, 372, 26), (512, 420, 44), (500, 480, 72)], seed=1)
    road(c, [(500, 368, 24), (380, 352, 19), (250, 338, 11), (112, 324, 4)], seed=2)
    road(c, [(506, 372, 22), (610, 352, 18), (700, 338, 10), (800, 330, 4)], seed=3)
    road(c, [(560, 362, 14), (680, 378, 16), (780, 390, 17), (826, 394, 20)], seed=4)
    # sklípek
    cellar(c, 822, 388)
    # strašák, rozcestník
    scarecrow(c, 290, 412)
    signpost(c, 500)
    tree(c, 70, 336, .8, 11)
    tree(c, 920, 340, .95, 12)
    # kameny a květiny
    rnd = random.Random(55)
    for _ in range(22):
        x, y = rnd.uniform(0, 960), rnd.uniform(436, 466)
        r = rnd.uniform(2, 5)
        c.ell(x, y, r, r * .6, shade((150, 146, 136), rnd.uniform(.75, 1.15)), tex=.2)
    flowers(c, 70, 0, 960, 380, 462, 5, [(255, 255, 255), (250, 220, 90), (240, 110, 120), (200, 120, 220)])
    c.glow(800, 90, 700, (255, 232, 170), .16, 1.2, lock=True)
    c.glow(0, 470, 500, (20, 40, 20), .22, 1.3, lock=True)
    c.vignette(.38)
    c.save(OUT + "rozcesti_bg.png")

if __name__ == "__main__":
    bg()
