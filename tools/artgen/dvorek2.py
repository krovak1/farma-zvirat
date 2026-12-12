"""Dvůr farmy – nové zpracování pozadí (v2): vrstvená krajina s poli a vsí, udusaný dvůr, dřevo, kopka sena,
vyježděná silnice s kalužemi, polní cesta za humna vpravo od plotu (zapečená do pozadí).
python3 dvorek2.py [cílový soubor]  (výchozí ../../art_raw/dvorek_bg.png)"""
import math, random, sys
from common import *
from dvorek import ridge, fence, chalupa, well, tree, mailbox, sign, W, H, OUT, tufts, flowers, foliage

def field_patch(c, pts, col_a, col_b, rows=7, seed=1, alpha=1.0):
    """pole na svahu: plocha + rovnoběžné brázdy"""
    c.poly(pts, (col_a, col_b), tex=.12, alpha=alpha)
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    for i in range(1, rows):
        t = i / rows
        a = (x0 + (x3 - x0) * t, y0 + (y3 - y0) * t); b = (x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)
        c.capsule(a, b, .7, shade(col_b, .82), alpha=.45)

def far_land(c):
    # nejvzdálenější kopce
    ridge(c, 290, 30, 1, (160, 196, 184), (184, 212, 196), wl=(300, 140, 70), tex=.03)
    # pole na vzdáleném svahu (mozaika)
    fp = [((120, 286), (200, 284), (214, 296), (104, 298), (236, 188, 84), (214, 166, 68)),
          ((210, 284), (290, 284), (300, 297), (222, 298), (150, 186, 96), (126, 164, 80)),
          ((300, 285), (372, 286), (386, 298), (312, 298), (206, 170, 90), (180, 146, 70)),
          ((470, 284), (560, 283), (576, 297), (462, 298), (240, 206, 90), (222, 184, 70)),
          ((570, 283), (650, 284), (664, 296), (586, 297), (140, 178, 90), (116, 154, 76)),
          ((780, 283), (860, 283), (876, 296), (790, 297), (230, 196, 84), (210, 172, 66)),
          ((870, 283), (960, 284), (970, 296), (886, 296), (184, 150, 90), (158, 126, 70))]
    for a, b, cc, d, c1, c2 in fp:
        field_patch(c, [a, b, cc, d], c1, c2, rows=6, seed=1, alpha=.85)
    # ves a kostelík na kopci
    rnd = random.Random(3)
    for x, w_, h_ in ((486, 16, 10), (506, 14, 9), (524, 18, 11), (546, 13, 8), (566, 16, 10)):
        y = 286
        c.rect(x, y - h_, w_, h_, ((238, 226, 206), (206, 192, 170)), tex=.1)
        c.poly([(x - 2, y - h_), (x + w_ / 2, y - h_ - 6), (x + w_ + 2, y - h_)], ((178, 84, 62), (150, 62, 48)), tex=.1)
    c.rect(520, 260, 7, 22, ((240, 232, 214), (210, 200, 180)), tex=.1)                 # věž
    c.poly([(518, 260), (523.5, 244), (529, 260)], (150, 70, 52), alpha=1)
    c.rect(523, 241, 1.2, 5, (230, 200, 100))
    # střední kopce s brázdami
    v = c.layer()
    ridge(v, 282, 40, 3, (130, 178, 128), (110, 156, 108), x0=300, x1=W + 20, wl=(340, 160, 80), tex=.04)
    for i in range(-30, 40):
        x = 300 + i * 11
        v.poly([(x, 306), (x + 3, 306), (x + 112 + i * 1.5, 224), (x + 108 + i * 1.5, 224)], (62, 110, 62), alpha=.45, lock=True)
    c.merge(v)
    ridge(c, 304, 22, 2, (98, 152, 100), (88, 138, 90), wl=(240, 110, 60), tex=.04)
    rnd = random.Random(8)
    for i in range(46):
        x = rnd.uniform(-10, 960)
        if 80 < x < 470 or 540 < x < 880: continue
        r = rnd.uniform(9, 18)
        foliage(c, x, 302 - r * .5, r, r * .8, 14, i + 100, (44, 96, 60), (92, 146, 84), bsize=(3, 6))
    # opar na horizontu
    c.soft(480, 296, 520, 14, (236, 244, 222), 14, .38)

def ground(c):
    c.rect(-10, 296, W + 20, H - 290, ((126, 170, 90), (76, 126, 52)), tex=.14)
    rnd = random.Random(2)
    for i in range(46):
        c.soft(rnd.uniform(0, W), rnd.uniform(310, 465), rnd.uniform(40, 130), rnd.uniform(8, 24), rnd.choice([(156, 202, 100), (62, 108, 46), (112, 160, 72), (140, 176, 84)]), 8, .35)
    tufts(c, 340, 0, W, 300, 408, 12, [(66, 116, 46), (88, 140, 58), (110, 162, 70), (54, 100, 40)], h=(4, 9))
    # udusaný dvůr před domem (nepravidelná hliněná plocha) + vyšlapaná stezka ke studni
    c.poly([(92, 346), (200, 340), (340, 343), (452, 350), (520, 360), (560, 376), (520, 400), (420, 412), (250, 414), (130, 408), (70, 390)], ((196, 170, 124), (168, 140, 96)), tex=.2, alpha=.75)
    c.soft(300, 380, 230, 24, (210, 188, 142), 10, .35)
    for _ in range(90):
        x, y = rnd.uniform(90, 540), rnd.uniform(350, 410)
        c.ell(x, y, rnd.uniform(1, 2.6), rnd.uniform(.7, 1.5), shade((176, 154, 124), rnd.uniform(.7, 1.2)), alpha=.85)
    for _ in range(260):
        x, y = rnd.uniform(86, 560), rnd.uniform(342, 414)
        edge = abs(((x - 320) / 250) ** 2 + ((y - 380) / 36) ** 2 - 1)
        if edge < .35 or rnd.random() < .06:
            for k in range(2):
                c.capsule((x + k * 1.3, y + 1), (x + k * 1.6 - 1, y - rnd.uniform(3, 7)), .7, (70 + rnd.randint(0, 40), 132 + rnd.randint(0, 40), 50), alpha=.95)
    # chodníček ke dveřím z plochých kamenů
    c.poly([(268, 342), (298, 342), (324, 416), (238, 416)], ((200, 176, 132), (176, 150, 106)), tex=.18)
    for i, (xx, yy) in enumerate(((283, 346), (280, 358), (286, 371), (276, 384), (284, 398), (272, 410))):
        c.ell(xx, yy, 13 + i * 1.5, 4.5 + i * .5, shade((172, 164, 150), 1.0 + (i % 2) * .1), tex=.25)
        c.ell(xx, yy - 1, 11 + i * 1.4, 2.8 + i * .3, (206, 198, 184), alpha=.5)

def road(c):
    """vyježděná silnice dole: sedlina s dvěma kolejemi, kameny, kaluže a zarostlé okraje"""
    rnd = random.Random(31)
    top = [(-20, 424), (0, 418), (120, 414), (300, 423), (470, 416), (640, 424), (800, 415), (980, 419)]
    c.poly(top + [(980, 480), (-20, 480)], ((194, 160, 112), (150, 118, 80)), tex=.2)
    c.poly(top + [(980, 428), (-20, 432)], (224, 198, 150), alpha=.45)
    c.soft(480, 452, 520, 18, (118, 92, 62), 12, .35)
    for yy, amp in ((440, 2.4), (456, 2.8)):
        pts = [(x, yy + math.sin(x / 70 + yy) * amp) for x in range(-10, 980, 14)]
        for a, b in zip(pts, pts[1:]):
            c.capsule(a, b, 7.5, (104, 78, 52), alpha=.5)
            c.capsule((a[0], a[1] - 3.4), (b[0], b[1] - 3.4), 2.2, (236, 212, 164), alpha=.5)
    for _ in range(220):
        x, y = rnd.uniform(0, 960), rnd.uniform(424, 468)
        c.ell(x, y, rnd.uniform(1, 3.2), rnd.uniform(.7, 1.7), shade((176, 154, 124), rnd.uniform(.65, 1.25)), alpha=.85)
    # kaluže s odrazem oblohy
    for cx, cy, rx, ry in ((410, 448, 34, 6), (700, 458, 26, 4.5), (120, 452, 22, 4)):
        c.ell(cx, cy, rx + 2, ry + 1.2, (104, 78, 52), alpha=.7)
        c.ell(cx, cy, rx, ry, ((150, 196, 226), (112, 160, 200)), alpha=.9)
        c.ell(cx - rx * .25, cy - ry * .3, rx * .55, ry * .35, (236, 248, 255), alpha=.55)
    tufts(c, 150, 0, W, 414, 426, 5, [(96, 140, 62), (120, 160, 70), (78, 124, 54)], h=(3, 7))

def lane(c):
    """polní cesta za humna: vpravo od plotu, od silnice podél konce plotu nahoru ke kopcům; napravo pole pšenice"""
    rnd = random.Random(14)
    # pšenice napravo
    c.poly([(924, 298), (960, 298), (960, 422), (934, 422), (930, 372), (934, 330)], ((216, 180, 78), (178, 140, 50)), tex=.22)
    for i in range(210):
        y = rnd.uniform(302, 420); x = rnd.uniform(922 + (y - 300) * .02, 964)
        if x < 936 and y > 360: continue
        hgt = 9 + (y - 300) * .09
        base = rnd.choice([(226, 188, 84), (206, 164, 62), (180, 140, 48), (240, 208, 110)])
        c.capsule((x, y), (x + rnd.uniform(-1.6, 1.6), y - hgt), .9, base)
        c.ell(x + .2, y - hgt - 2, 1.5, 3.8, shade(base, 1.12)); c.capsule((x, y - hgt - 4), (x + 1, y - hgt - 8), .4, (250, 226, 150))
    # cesta (křivka od silnice vzhůru): střed(x,y,půlšířka)
    ctr = [(872, 420, 46), (884, 396, 34), (902, 368, 24), (910, 342, 16), (904, 320, 10), (895, 304, 5.5)]
    def spl(p, n=12):
        out = []
        for i in range(len(p) - 1):
            a, b = p[i], p[i + 1]
            for t in range(n): u = t / n; out.append(tuple(a[k] + (b[k] - a[k]) * u for k in range(3)))
        out.append(p[-1]); return out
    s = spl(ctr)
    L = [(x - w, y) for x, y, w in s]; R = [(x + w, y) for x, y, w in s]
    poly = L + R[::-1]
    c.shadow(poly, 0, 2, 2, .3, (50, 70, 28))
    c.poly(poly, ((204, 176, 126), (170, 138, 92)), tex=.2)
    # zarostlý střed a dvě vyjeté koleje
    for off in (-.52, .52):
        pts = [(x + off * w, y) for x, y, w in s]
        for a, b, (_, _, w) in zip(pts, pts[1:], s):
            c.capsule(a, b, max(.9, w * .17), (122, 94, 62), alpha=.45)
    mid = [(x, y) for x, y, w in s]
    for a, b, (_, _, w) in zip(mid, mid[1:], s):
        c.capsule(a, b, max(.7, w * .12), (110, 164, 70), alpha=.6)
    for x, y, w in s[::2]:
        for _ in range(3):
            px = x + rnd.uniform(-w, w) * .85
            c.ell(px, y + rnd.uniform(-1, 1), rnd.uniform(.8, 2.2), rnd.uniform(.5, 1.2), shade((178, 156, 126), rnd.uniform(.7, 1.2)), alpha=.8)
    # okraje: kopřivy a tráva přerůstající cestu
    for x, y, w in s:
        for side in (-1, 1):
            if rnd.random() < .7:
                bx = x + side * (w + rnd.uniform(-2, 2))
                for k in range(3):
                    c.capsule((bx + k * 1.4 - 1.5, y + 1.2), (bx + k * 1.7 - 2 + rnd.uniform(-1, 1), y - rnd.uniform(3, 7)), .7, (66 + rnd.randint(0, 40), 130 + rnd.randint(0, 45), 48), alpha=.95)

def props(c):
    rnd = random.Random(40)
    # hromada dřeva u pravé zdi domu
    c.shadow([(436, 346), (476, 346), (496, 352), (432, 352)], -8, 2, 3, .3, (30, 50, 20))
    for row in range(4):
        for col in range(6 - row // 2):
            x = 438 + col * 6.5 + (row % 2) * 3; y = 342 - row * 6.4
            c.ell(x, y, 3.4, 3.4, (170 + rnd.randint(-14, 14), 126 + rnd.randint(-10, 10), 84), tex=.2)
            c.ell(x, y, 1.6, 1.6, (210, 170, 120))
    c.rect(434, 316, 3, 30, (96, 66, 42)); c.rect(476, 316, 3, 30, (96, 66, 42))
    # kopka sena vpravo od ořešáku
    c.shadow([(790, 368), (868, 368), (890, 376), (780, 376)], -10, 2, 4, .3, (30, 50, 20))
    c.poly([(790, 368), (798, 342), (810, 326), (824, 318), (840, 326), (852, 344), (862, 368)], ((244, 214, 108), (196, 160, 56)), tex=.3)
    c.poly([(838, 326), (852, 344), (862, 368), (836, 368)], (150, 116, 40), alpha=.35)
    c.ell(826, 322, 3, 2, (255, 232, 140))
    for i in range(34):
        x = rnd.uniform(796, 856); y = rnd.uniform(332, 366)
        c.capsule((x, y), (x + rnd.uniform(-5, 5), y + rnd.uniform(3, 8)), .6, rnd.choice([(246, 220, 124), (200, 164, 60), (224, 190, 88)]), alpha=.8)
    # kolečko u levé strany
    c.shadow([(112, 388), (160, 388), (172, 394), (108, 394)], -6, 2, 3, .28, (30, 50, 20))
    c.poly([(118, 366), (156, 366), (150, 384), (124, 384)], ((150, 112, 76), (110, 78, 52)), tex=.2)
    c.ell(146, 386, 8, 8, (50, 40, 36)); c.ell(146, 386, 4, 4, (150, 140, 128))
    c.capsule((118, 368), (98, 376), 1.6, (126, 90, 60)); c.capsule((120, 372), (100, 384), 1.6, (126, 90, 60))
    # záhonek s květinami pod oknem
    c.ell(96, 360, 34, 6, (84, 58, 40), alpha=.55)
    flowers(c, 22, 66, 130, 352, 362, 61, [(255, 255, 255), (250, 214, 90), (232, 100, 120), (200, 120, 220)], r=(1.4, 2.4))

def light(c):
    # zlatá hodinka: paprsky z pravého horního rohu a teplý opar
    for i, (x0, x1) in enumerate(((560, 640), (640, 740), (730, 800), (830, 900))):
        c.poly([(x0 + 260, 0), (x1 + 260, 0), (x1 - 150, 470), (x0 - 150, 470)], (255, 236, 170), alpha=.045, lock=True)
    c.glow(850, 70, 760, (255, 226, 150), .2, 1.2, lock=True)
    c.glow(0, 470, 520, (20, 40, 20), .26, 1.3, lock=True)
    c.vignette(.42)

def bg(dest=OUT + "dvorek_bg.png"):
    c = Cv(W, H, 3)
    far_land(c)
    ground(c)
    fence(c, 450, 548, 322)
    fence(c, 668, 884, 318)
    lane(c)
    road(c)
    chalupa(c); well(c); tree(c); mailbox(c); sign(c)
    props(c)
    rnd = random.Random(55)
    for _ in range(26):
        x, y = rnd.uniform(130, 420), rnd.uniform(339, 350)
        r = rnd.uniform(2, 4.5)
        c.ell(x, y, r, r * .6, shade((150, 146, 136), rnd.uniform(.75, 1.15)), tex=.2)
    tufts(c, 90, 90, 440, 338, 352, 33, [(70, 120, 50), (96, 150, 62)], h=(5, 10))
    tufts(c, 50, 540, 680, 355, 372, 34, [(70, 120, 50), (96, 150, 62)], h=(5, 10))
    flowers(c, 40, 540, 880, 380, 412, 4, [(255, 255, 255), (250, 220, 90), (240, 110, 120)])
    light(c)
    c.save(dest)

if __name__ == "__main__":
    bg(sys.argv[1] if len(sys.argv) > 1 else OUT + "dvorek_bg.png")
