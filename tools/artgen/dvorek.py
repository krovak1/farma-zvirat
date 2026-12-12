import math, random
from common import *

W, H = 960, 470
OUT = "../../art_raw/"

def sky():
    c = Cv(W, H, 2)
    c.rect(0, 0, W, 330, ((70, 150, 225), (190, 228, 247)))
    c.glow(850, 70, 260, (255, 240, 190), .75, 1.6)
    c.glow(850, 70, 60, (255, 250, 225), .9, 1.0)
    c.save(OUT + "dvorek_sky.png")

def clouds():
    c = Cv(W, 200, 2)
    rnd = random.Random(4)
    spots = [(90, 70, 1.1), (330, 45, .8), (520, 95, 1.3), (760, 55, .9), (890, 105, .7)]
    for cx, cy, s in spots:
        for off in (-W, 0, W):
            for i in range(9):
                dx = (i - 4) * 18 * s + rnd.uniform(-8, 8)
                rx = rnd.uniform(26, 44) * s; ry = rnd.uniform(11, 20) * s
                yy = cy + rnd.uniform(-8, 8) * s - abs(i - 4) * 1.5 * s
                c.soft(cx + off + dx, yy + 6 * s, rx, ry, (196, 214, 238), 5, .55)
            for i in range(9):
                dx = (i - 4) * 18 * s + rnd.uniform(-6, 6)
                rx = rnd.uniform(22, 38) * s; ry = rnd.uniform(10, 17) * s
                yy = cy + rnd.uniform(-6, 4) * s - abs(i - 4) * 2 * s
                c.soft(cx + off + dx, yy, rx, ry, (255, 255, 255), 4, .85)
    c.save(OUT + "dvorek_clouds.png")

def ridge(cv, base_y, amp, seed, col_top, col_bot, x0=-20, x1=W + 20, wl=(260, 120, 70), tex=.05, bottom=330):
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in wl]
    pts = []
    x = x0
    while x <= x1:
        y = base_y - amp * sum(math.sin(x / w * 6.28 + p) * (1 / (i + 1)) for i, (w, p) in enumerate(zip(wl, ph))) / 1.6
        pts.append((x, y)); x += 8
    pts += [(x1, bottom), (x0, bottom)]
    cv.poly(pts, (col_top, col_bot), tex=tex)
    return pts

def window(cv, x, y, w, h, shut=(74, 118, 82), flowers_on=True, seed=1):
    rnd = random.Random(seed)
    cv.shadow([(x - 4, y - 4), (x + w + 4, y - 4), (x + w + 4, y + h + 4), (x - 4, y + h + 4)], 4, 4, 2.5, .35, (60, 45, 30))
    cv.rect(x - 5, y - 5, w + 10, h + 10, (238, 230, 208))
    cv.rect(x - 5, y - 5, w + 10, 2, (255, 252, 240))
    cv.rect(x, y, w, h, ((38, 62, 78), (96, 128, 142)))
    cv.poly([(x + 3, y + h), (x + w * .45, y), (x + w * .72, y), (x + 12, y + h)], (255, 255, 255), alpha=.18)
    cv.poly([(x + w * .55, y + h), (x + w * .85, y), (x + w - 3, y), (x + w - 3, y + 14), (x + w * .7, y + h)], (255, 255, 255), alpha=.1)
    cv.rect(x + w / 2 - 1.5, y, 3, h, (238, 230, 208))
    cv.rect(x, y + h * .45, w, 3, (238, 230, 208))
    cv.poly([(x, y), (x + w * .38, y), (x + w * .2, y + h * .8), (x, y + h * .8)], (225, 205, 190), alpha=.55)
    for side in (-1, 1):
        sx = x - 19 if side < 0 else x + w + 5
        cv.shadow([(sx, y - 3), (sx + 14, y - 3), (sx + 14, y + h + 3), (sx, y + h + 3)], 2, 3, 1.5, .3, (30, 40, 30))
        cv.rect(sx, y - 3, 14, h + 6, (shut, shade(shut, .8)), tex=.1)
        for j in range(1, int(h / 6)):
            cv.rect(sx + 1, y - 3 + j * 6.2, 12, 1.1, shade(shut, .6), alpha=.7)
    cv.rect(x - 8, y + h + 5, w + 16, 5, (205, 196, 176))
    cv.rect(x - 8, y + h + 5, w + 16, 1.5, (240, 234, 215))
    if flowers_on:
        cv.rect(x - 6, y + h + 9, w + 12, 13, ((122, 78, 48), (90, 56, 34)), tex=.15)
        for i in range(26):
            fx = x - 4 + rnd.uniform(0, w + 8); fy = y + h + 7 + rnd.uniform(-5, 4)
            cv.ell(fx, fy, 3.4, 2.6, (60, 120, 50))
        for i in range(16):
            fx = x - 2 + rnd.uniform(0, w + 4); fy = y + h + 3 + rnd.uniform(-5, 2)
            cv.ell(fx, fy, 2.6, 2.6, rnd.choice([(214, 48, 60), (232, 70, 80), (240, 110, 120)]))
            cv.ell(fx - .6, fy - .6, 1, 1, (255, 200, 200))

def door(cv, x, y, w, h):
    cv.shadow([(x - 6, y - 6), (x + w + 6, y - 6), (x + w + 6, y + h), (x - 6, y + h)], 3, 3, 2.5, .35, (60, 45, 30))
    cv.rect(x - 7, y - 7, w + 14, h + 7, (225, 214, 190), tex=.05)
    cv.rect(x - 7, y - 7, w + 14, 3, (246, 240, 224))
    top = [(x, y + 18)] + [(x + w / 2 + math.cos(math.pi - a * math.pi / 14) * w / 2, y + 18 - math.sin(a * math.pi / 14) * 18) for a in range(15)] + [(x + w, y + h), (x, y + h)]
    cv.poly(top, ((126, 78, 40), (92, 55, 28)), tex=.22)
    for i in range(1, 5):
        cv.rect(x + i * w / 5 - .6, y + 2, 1.3, h - 2, (58, 34, 16), alpha=.8)
        cv.rect(x + i * w / 5 + .7, y + 2, .8, h - 2, (170, 118, 70), alpha=.35)
    for yy in (y + 24, y + h - 26):
        cv.rect(x, yy, w, 4, (40, 36, 36)); cv.ell(x + 5, yy + 2, 3.2, 3.2, (40, 36, 36))
    cv.ell(x + w - 9, y + h * .52, 3.5, 3.5, (20, 18, 18)); cv.ell(x + w - 9.6, y + h * .52 - .6, 2.2, 2.2, (210, 170, 80))
    cv.poly([(x - 12, y + h), (x + w + 12, y + h), (x + w + 16, y + h + 11), (x - 16, y + h + 11)], ((190, 186, 172), (140, 136, 124)), tex=.18)
    cv.rect(x - 12, y + h, w + 24, 1.6, (232, 228, 214))

def chalupa(cv):
    # stín na zemi
    cv.shadow([(110, 338), (430, 338), (470, 360), (80, 365)], -10, 2, 6, .34, (30, 50, 20))
    # stěna
    cv.rect(112, 178, 316, 163, ((238, 226, 190), (214, 198, 160)), tex=.07)
    cv.rect(112, 300, 316, 41, ((184, 168, 134), (150, 134, 106)), tex=.16)
    rnd = random.Random(9)
    for _ in range(14):
        cv.soft(rnd.uniform(130, 410), rnd.uniform(200, 320), rnd.uniform(14, 36), rnd.uniform(6, 14), (170, 150, 118), 5, .16)
    # odpadlá omítka s cihlami
    for (bx, by, bw, bh) in ((128, 296, 44, 28), (386, 290, 34, 32)):
        cv.poly([(bx, by + 4), (bx + bw * .4, by - 3), (bx + bw, by + 2), (bx + bw - 3, by + bh), (bx + 4, by + bh - 2)], (154, 84, 62), tex=.12)
        for r_ in range(5):
            for c_ in range(int(bw / 11) + 1):
                cv.rect(bx + c_ * 11 + (r_ % 2) * 5, by + r_ * 6, 9.5, 4.6, shade((176, 98, 70), rnd.uniform(.85, 1.12)), alpha=.9, lock=False)
    for x_ in (120, 418):
        cv.rect(x_, 178, 10, 163, (205, 190, 150), alpha=.5)
    # střecha
    cv.shadow([(96, 178), (444, 178), (390, 182), (150, 182)], 0, 12, 6, .5, (50, 35, 20))
    roof(cv, 92, 448, 150, 390, 182, 96, 15, (176, 76, 54), seed=3)
    cv.poly([(92, 182), (448, 182), (448, 187), (92, 187)], (110, 60, 44))
    cv.poly([(150, 96), (390, 96), (392, 101), (148, 101)], (130, 62, 46))
    # komín
    cv.rect(340, 70, 36, 44, ((176, 118, 92), (132, 82, 62)), tex=.2)
    cv.rect(336, 66, 44, 7, (110, 72, 58))
    cv.rect(340, 70, 10, 44, (255, 220, 190), alpha=.22)
    # okna a dveře
    window(cv, 142, 205, 56, 62, seed=2)
    window(cv, 342, 205, 56, 62, seed=5)
    door(cv, 246, 238, 56, 100)
    # lucerna
    cv.rect(309, 232, 2, 14, (40, 36, 36)); cv.rect(304, 246, 12, 16, (40, 36, 36))
    cv.rect(306, 248, 8, 12, (255, 214, 120)); cv.glow(310, 254, 26, (255, 220, 140), .45, 1.6)
    # popínavka
    for i in range(70):
        vx = 118 + rnd.uniform(-6, 10); vy = 330 - i * 2.1 + rnd.uniform(-3, 3)
        cv.ell(vx + math.sin(i * .4) * 5, vy, rnd.uniform(3, 5), rnd.uniform(2.4, 4), shade((70, 130, 60), rnd.uniform(.7, 1.2)), rot=rnd.uniform(0, 3))

def well(cv):
    cx, by = 606, 366
    cv.shadow([(556, by - 8), (656, by - 8), (692, by + 6), (532, by + 6)], -12, 2, 4, .34, (30, 50, 20))
    # zadní hrana
    cv.rect(560, by - 52, 92, 52, ((178, 172, 160), (120, 116, 108)), tex=.2)
    rnd = random.Random(5)
    for r_ in range(4):
        for c_ in range(6):
            x_ = 561 + c_ * 15.2 + (r_ % 2) * 7
            cv.poly([(x_, by - 50 + r_ * 13 + 1), (x_ + 13.5, by - 50 + r_ * 13 + 1), (x_ + 13.5, by - 50 + r_ * 13 + 11.5), (x_, by - 50 + r_ * 13 + 11.5)],
                    shade((176, 170, 158), rnd.uniform(.82, 1.15)), tex=.2)
    cv.poly([(560, by - 52), (652, by - 52), (652, by), (560, by)], (30, 28, 40), alpha=.0)
    cv.ell(cx, by - 52, 46, 13, (96, 92, 86))
    cv.ell(cx, by - 52, 38, 9, (16, 20, 26))
    cv.ell(cx, by - 51, 30, 6, (28, 50, 66), alpha=.8)
    cv.poly([(560, by - 52), (566, by - 52), (566, by), (560, by)], (255, 255, 255), alpha=.0)
    cv.rect(640, by - 52, 12, 52, (40, 40, 50), alpha=.16)
    # trámy a stříška
    for px in (566, 640):
        cv.rect(px, by - 108, 7, 60, ((126, 84, 52), (88, 56, 34)), tex=.2)
    cv.rect(562, by - 112, 88, 7, (104, 68, 42), tex=.15)
    cv.shadow([(552, by - 112), (660, by - 112), (606, by - 140)], 0, 8, 3, .3, (40, 30, 20))
    roof(cv, 548, 664, 584, 628, by - 106, by - 142, 5, (150, 64, 46), seed=7, tw=8)
    # hřídel a lano
    cv.rect(572, by - 96, 62, 6, (150, 108, 70), tex=.2)
    cv.ell(606, by - 93, 6, 6, (120, 82, 50))
    cv.capsule((606, by - 90), (606, by - 54), 1.6, (206, 188, 150))
    cv.rect(599, by - 76, 14, 15, ((140, 100, 66), (96, 64, 40)), tex=.2)

def tree(cv):
    cv.shadow([(712, 330), (756, 330), (770, 352), (700, 352)], -50, 6, 9, .3, (30, 50, 20))
    cv.shadow([(700, 340), (760, 340), (790, 365), (680, 365)], -65, 2, 10, .22, (30, 50, 20))
    # kmen
    cv.poly([(716, 345), (722, 300), (724, 230), (746, 230), (748, 300), (756, 346), (748, 342), (734, 349), (722, 342)], ((120, 90, 62), (84, 60, 40)), tex=.28)
    for i in range(9):
        x_ = 724 + i * 2.6
        cv.capsule((x_, 238 + (i % 3) * 5), (x_ + (i % 2) * 2 - 1, 330), 1, (56, 40, 28), alpha=.6)
    cv.rect(740, 236, 6, 100, (200, 170, 130), alpha=.18)
    cv.capsule((728, 238), (692, 188), 12, (96, 70, 48), tex=.25)
    cv.capsule((742, 238), (786, 186), 12, (96, 70, 48), tex=.25)
    # koruna
    D1, L1 = (28, 76, 40), (150, 200, 82)
    foliage(cv, 735, 178, 96, 78, 420, 11, D1, L1, bsize=(7, 13))
    foliage(cv, 700, 198, 52, 44, 130, 12, (30, 82, 44), (138, 190, 78), bsize=(6, 11))
    foliage(cv, 778, 196, 54, 46, 130, 13, (30, 82, 44), (146, 196, 80), bsize=(6, 11))
    foliage(cv, 740, 150, 62, 44, 140, 14, (36, 92, 48), (176, 214, 96), bsize=(5, 10))
    rnd = random.Random(2)
    for _ in range(60):
        a = rnd.uniform(0, 6.28); r = rnd.random() ** .5
        x, y = 740 + math.cos(a) * 80 * r, 160 + math.sin(a) * 60 * r
        if x - 740 + (160 - y) * .2 > 6:
            cv.ell(x, y, rnd.uniform(1.6, 3), rnd.uniform(1.2, 2.2), (232, 240, 150), alpha=.75)

def mailbox(cv):
    cv.shadow([(36, 360), (48, 360), (50, 372), (34, 372)], -14, 2, 2, .3, (30, 50, 20))
    cv.rect(37, 296, 9, 78, ((130, 94, 60), (92, 64, 40)), tex=.25)
    cv.shadow([(20, 280), (68, 280), (68, 306), (20, 306)], 3, 3, 2, .3, (30, 40, 20))
    cv.poly([(20, 306), (20, 290), (30, 281), (58, 281), (68, 290), (68, 306)], ((196, 52, 56), (140, 30, 38)), tex=.1)
    cv.poly([(20, 290), (30, 281), (58, 281), (68, 290), (60, 288), (30, 288)], (236, 120, 118), alpha=.55)
    cv.rect(23, 299, 42, 1.6, (100, 22, 28), alpha=.8)
    cv.rect(26, 294, 14, 4, (250, 236, 220)); cv.rect(40, 292, 6, 2, (80, 80, 90))
    cv.rect(64, 274, 3, 20, (80, 60, 40)); cv.rect(57, 272, 10, 7, (232, 190, 60))
    for yy, ww in ((303, 15), (309, 11)):
        cv.rect(23, yy - 2, ww, 1, (50, 20, 20), alpha=.0)

def sign(cv):
    cv.shadow([(924, 345), (934, 345), (936, 366), (922, 366)], -14, 2, 2, .3, (30, 50, 20))
    cv.rect(924, 262, 9, 108, ((132, 96, 62), (92, 64, 40)), tex=.25)
    cv.shadow([(884, 258), (958, 258), (958, 286), (884, 286)], 3, 4, 2, .3, (30, 40, 20))
    cv.poly([(886, 262), (944, 262), (958, 272), (944, 284), (886, 284)], ((236, 202, 112), (198, 160, 78)), tex=.2)
    cv.poly([(886, 262), (944, 262), (958, 272), (886, 272)], (255, 250, 220), alpha=.25)
    cv.text(891, 267, "STODOLA", 8.6, (80, 44, 24))
    cv.ell(891, 273, 1.6, 1.6, (90, 70, 50)); cv.ell(946, 273, 1.6, 1.6, (90, 70, 50))

def fence(cv, x0, x1, y):
    rnd = random.Random(21)
    cv.shadow([(x0, y - 4), (x1, y - 4), (x1, y + 3), (x0, y + 3)], -4, 3, 3, .25, (30, 50, 20))
    for rail in (y - 24, y - 12):
        cv.rect(x0, rail, x1 - x0, 4, ((150, 118, 84), (110, 82, 56)), tex=.2)
    x = x0
    while x < x1:
        hh = 36 + rnd.uniform(-2, 2)
        cv.poly([(x, y), (x + 8, y), (x + 8, y - hh + 5), (x + 4, y - hh), (x, y - hh + 5)], ((166, 130, 92), (112, 84, 58)), tex=.25)
        cv.rect(x + 5.5, y - hh + 5, 2.5, hh - 5, (60, 40, 28), alpha=.25)
        x += 11

def path(cv):
    cv.poly([(-20, 418), (0, 414), (140, 410), (300, 420), (470, 414), (640, 421), (800, 412), (980, 416), (980, 480), (-20, 480)], ((196, 164, 118), (160, 128, 88)), tex=.18)
    cv.poly([(-20, 418), (0, 414), (140, 410), (300, 420), (470, 414), (640, 421), (800, 412), (980, 416), (980, 421), (-20, 424)], (222, 196, 150), alpha=.5)
    cv.poly([(268, 342), (298, 342), (322, 416), (240, 416)], ((196, 164, 118), (176, 144, 100)), tex=.18)
    rnd = random.Random(31)
    for _ in range(140):
        x, y = rnd.uniform(0, 960), rnd.uniform(420, 468)
        cv.ell(x, y, rnd.uniform(1, 2.6), rnd.uniform(.7, 1.5), shade((170, 150, 120), rnd.uniform(.7, 1.2)), alpha=.8)
    for yy in (440, 452):
        pts = [(x, yy + math.sin(x / 70) * 2) for x in range(-10, 980, 20)]
        for a, b in zip(pts, pts[1:]):
            cv.capsule(a, b, 2.4, (120, 92, 62), alpha=.28)
    tufts(cv, 120, 0, 960, 414, 424, 5, [(96, 140, 62), (120, 160, 70)], h=(3, 6))

def bg():
    c = Cv(W, H, 3)
    # kopce
    ridge(c, 292, 38, 1, (150, 190, 176), (176, 208, 190), wl=(300, 140, 70), tex=.03)
    v = c.layer()
    pts = ridge(v, 280, 46, 3, (128, 176, 128), (110, 156, 108), x0=300, x1=W + 20, wl=(340, 160, 80), tex=.04)
    for i in range(-30, 40):
        x = 300 + i * 11
        v.poly([(x, 306), (x + 3, 306), (x + 112 + i * 1.5, 220), (x + 108 + i * 1.5, 220)], (62, 110, 62), alpha=.5, lock=True)
    c.merge(v)
    ridge(c, 304, 24, 2, (96, 150, 98), (88, 138, 90), wl=(240, 110, 60), tex=.04)
    # řada dalekých stromů
    rnd = random.Random(8)
    for i in range(46):
        x = rnd.uniform(-10, 960)
        if 80 < x < 470 or 540 < x < 880:
            continue
        r = rnd.uniform(9, 18)
        foliage(c, x, 302 - r * .5, r, r * .8, 14, i + 100, (44, 96, 60), (92, 146, 84), bsize=(3, 6))
    # země
    c.rect(-10, 296, W + 20, H - 290, ((124, 168, 88), (78, 128, 54)), tex=.14)
    for i in range(36):
        c.soft(rnd.uniform(0, W), rnd.uniform(310, 465), rnd.uniform(40, 120), rnd.uniform(8, 22), rnd.choice([(150, 196, 96), (66, 112, 48), (108, 156, 70)]), 8, .35)
    tufts(c, 260, 0, W, 300, 400, 12, [(66, 116, 46), (88, 140, 58), (110, 162, 70), (54, 100, 40)], h=(4, 9))
    fence(c, 450, 548, 322)
    fence(c, 668, 884, 318)
    path(c)
    chalupa(c)
    well(c)
    tree(c)
    mailbox(c)
    sign(c)
    # kameny, květiny, trávy u objektů
    rnd = random.Random(55)
    for _ in range(26):
        x, y = rnd.uniform(130, 420), rnd.uniform(339, 350)
        r = rnd.uniform(2, 4.5)
        c.ell(x, y, r, r * .6, shade((150, 146, 136), rnd.uniform(.75, 1.15)), tex=.2)
    tufts(c, 90, 90, 440, 338, 352, 33, [(70, 120, 50), (96, 150, 62)], h=(5, 10))
    tufts(c, 50, 540, 680, 355, 372, 34, [(70, 120, 50), (96, 150, 62)], h=(5, 10))
    flowers(c, 40, 120, 430, 346, 356, 3, [(255, 255, 255), (250, 220, 90), (200, 120, 220)])
    flowers(c, 40, 540, 900, 380, 412, 4, [(255, 255, 255), (250, 220, 90), (240, 110, 120)])
    # světlo a atmosféra
    c.glow(850, 70, 700, (255, 232, 170), .16, 1.2, lock=True)
    c.glow(0, 470, 500, (20, 40, 20), .22, 1.3, lock=True)
    c.vignette(.4)
    c.save(OUT + "dvorek_bg.png")

def fg():
    c = Cv(W, H, 3)
    rnd = random.Random(77)
    for side in (0, 1):
        x0, x1 = (0, 190) if side == 0 else (780, 960)
        tufts(c, 46, x0, x1, 452, 470, 40 + side, [(40, 96, 40), (64, 128, 50), (90, 150, 64), (30, 80, 36)], h=(22, 46), w=2.6)
        flowers(c, 9, x0, x1, 446, 462, 41 + side, [(255, 255, 255), (250, 214, 90), (232, 100, 120)], r=(3.4, 5))
    tufts(c, 40, 190, 780, 462, 472, 44, [(40, 96, 40), (64, 128, 50), (90, 150, 64)], h=(10, 22), w=2.2)
    c.blur(.7)
    c.save(OUT + "dvorek_fg.png")

if __name__ == "__main__":
    import os, sys
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1:] or ["sky", "clouds", "bg", "fg"]
    for w in what:
        if w == 'bg':
            import dvorek2; dvorek2.bg()      # nové pozadí dvora (v2)
        else:
            globals()[w]()
        print("hotovo", w, flush=True)
