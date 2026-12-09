import math, random
from common import *
from dvorek import ridge, fence

W, H = 960, 470
OUT = "../../art_raw/"

def planks(cv, x, y, w, h, base, seed, pw=9.0, tex=.14):
    rnd = random.Random(seed)
    cv.rect(x, y, w, h, shade(base, .6))
    xx = x
    while xx < x + w - .5:
        ww = min(pw + rnd.uniform(-1, 1), x + w - xx)
        f = rnd.uniform(.9, 1.1)
        cv.rect(xx, y, ww - .8, h, (shade(base, f * 1.08), shade(base, f * .88)), tex=tex)
        for _ in range(rnd.randint(0, 2)):
            cv.ell(xx + ww / 2, y + rnd.uniform(.1, .9) * h, 1.3, 2.6, shade(base, .5), alpha=.8)
        xx += ww

def hay_bale(cv, x, y, r=17):
    cv.shadow([(x - r, y - 2), (x + r + 8, y - 2), (x + r + 8, y + 5), (x - r, y + 5)], -6, 2, 3, .3, (30, 40, 15))
    cv.rect(x - r, y - r * 1.5, r * 2, r * 1.5, ((226, 190, 98), (186, 146, 64)), tex=.2)
    cv.ell(x - r, y - r * .75, r * .45, r * .75, (200, 160, 76), tex=.2)
    rnd = random.Random(int(x))
    for _ in range(40):
        a = rnd.uniform(0, 1)
        cv.capsule((x - r + a * r * 2, y - rnd.uniform(1, r * 1.45)), (x - r + a * r * 2 + rnd.uniform(-3, 3), y - rnd.uniform(1, r * 1.45)), .7, shade((226, 190, 98), rnd.uniform(.7, 1.15)), alpha=.7)
    for yy in (y - r * 1.1, y - r * .4):
        cv.rect(x - r, yy, r * 2, 1.4, (110, 84, 44))

def bg():
    c = Cv(W, H, 3)
    ridge(c, 292, 38, 11, (150, 190, 176), (176, 208, 190), wl=(300, 140, 70), tex=.03)
    ridge(c, 306, 24, 12, (96, 150, 98), (88, 138, 90), wl=(240, 110, 60), tex=.04)
    rnd = random.Random(8)
    c.rect(-10, 296, W + 20, H - 290, ((124, 168, 88), (84, 132, 58)), tex=.14)
    for i in range(36):
        c.soft(rnd.uniform(0, W), rnd.uniform(310, 465), rnd.uniform(40, 120), rnd.uniform(8, 22), rnd.choice([(150, 196, 96), (66, 112, 48), (108, 156, 70)]), 8, .35)
    tufts(c, 240, 0, W, 300, 400, 13, [(66, 116, 46), (88, 140, 58), (110, 162, 70)], h=(4, 9))
    # dvůr – udusaná hlína
    c.poly([(0, 372), (180, 360), (520, 356), (800, 366), (980, 372), (980, 480), (0, 480)], ((190, 158, 112), (156, 124, 84)), tex=.18)
    for _ in range(160):
        c.ell(rnd.uniform(0, 960), rnd.uniform(380, 468), rnd.uniform(1, 2.8), rnd.uniform(.7, 1.5), shade((168, 146, 116), rnd.uniform(.7, 1.2)), alpha=.8)
    for yy in (410, 428):
        pts = [(x, yy + math.sin(x / 80) * 3) for x in range(-10, 980, 20)]
        for a, b in zip(pts, pts[1:]):
            c.capsule(a, b, 2.4, (120, 92, 62), alpha=.25)
    # stodola
    c.shadow([(60, 336), (620, 336), (700, 366), (30, 372)], -10, 3, 7, .36, (30, 40, 20))
    red = (156, 58, 48)
    gable = [(58, 168), (340, 66), (622, 168)]
    v = c.layer()
    v.poly(gable, ((176, 72, 58), (150, 54, 44)), tex=.1)
    x = 58
    while x < 622:
        v.rect(x, 60, .9, 120, (90, 30, 26), alpha=.55, lock=True)
        x += 9.2
    c.merge(v)
    planks(c, 60, 166, 560, 176, red, 3)
    c.rect(60, 318, 560, 24, ((120, 112, 104), (90, 84, 78)), tex=.2)
    for i in range(12):
        c.rect(62 + i * 47, 318, 1.5, 24, (60, 56, 52), alpha=.6)
    c.shadow([(60, 160), (620, 160), (620, 176), (60, 176)], 0, 8, 4, .45, (40, 20, 18))
    # střecha (hrany štítu)
    for a, b in (((52, 172), (340, 62)), ((340, 62), (628, 172))):
        c.capsule(a, b, 13, (60, 50, 50), tex=.15)
        c.capsule((a[0], a[1] - 3), (b[0], b[1] - 3), 4, (110, 96, 94), alpha=.7)
    c.rect(52, 162, 576, 8, (96, 56, 44))
    # půdní okno
    c.rect(312, 98, 56, 50, (240, 232, 212))
    c.rect(316, 102, 48, 42, (30, 24, 28))
    for i in range(30):
        c.capsule((318 + rnd.uniform(0, 44), 144), (318 + rnd.uniform(0, 44), 118 + rnd.uniform(0, 20)), .9, shade((226, 190, 98), rnd.uniform(.7, 1.1)))
    c.rect(338, 102, 3, 42, (240, 232, 212))
    # velká vrata
    c.rect(356, 196, 164, 146, (240, 232, 212))
    for lx in (362, 441):
        planks(c, lx, 202, 77, 140, (122, 80, 52), lx, pw=8, tex=.2)
        c.capsule((lx + 2, 204), (lx + 75, 340), 4.4, (240, 232, 212))
        c.capsule((lx + 75, 204), (lx + 2, 340), 4.4, (240, 232, 212))
    c.rect(438, 202, 4, 140, (30, 24, 24))
    for yy in (230, 312):
        c.rect(362, yy, 156, 3.6, (40, 36, 36))
    for hx in (432, 447):
        c.ell(hx, 274, 3.4, 3.4, (36, 32, 32)); c.ell(hx - .5, 273.4, 1.6, 1.6, (190, 190, 200))
    c.poly([(344, 342), (532, 342), (540, 354), (336, 354)], ((176, 170, 156), (130, 124, 112)), tex=.2)
    # tabule s hesly
    c.shadow([(96, 188), (330, 188), (330, 316), (96, 316)], 4, 5, 3, .4, (40, 20, 18))
    c.rect(92, 184, 242, 134, (210, 196, 160))
    c.rect(96, 188, 234, 126, ((238, 230, 208), (214, 204, 176)), tex=.08)
    for i in range(7):
        c.soft(rnd.uniform(110, 320), rnd.uniform(196, 306), rnd.uniform(14, 30), rnd.uniform(5, 10), (190, 178, 150), 4, .2)
    for sx in (92, 328):
        for sy in (184, 312):
            c.ell(sx + 3, sy + 3, 2, 2, (80, 70, 60))
    # žebřík u stěny
    for lx in (580, 604):
        c.capsule((lx, 340), (lx - 22, 214), 4.4, (146, 106, 66), tex=.2)
    for i in range(9):
        t = i / 8
        c.capsule((580 - 22 * t, 340 - 126 * t), (604 - 22 * t, 340 - 126 * t), 3, (126, 90, 56), tex=.2)
    # kopa sena, koryto, vidle
    hay_bale(c, 648, 360, 20); hay_bale(c, 694, 366, 16); hay_bale(c, 672, 330, 14)
    c.shadow([(780, 392), (880, 392), (900, 404), (770, 404)], -12, 2, 3, .3, (30, 40, 15))
    c.poly([(770, 372), (884, 372), (874, 400), (780, 400)], ((146, 106, 66), (104, 74, 46)), tex=.22)
    c.poly([(776, 372), (878, 372), (876, 378), (778, 378)], (66, 120, 150))
    c.poly([(776, 372), (830, 372), (826, 378), (778, 378)], (170, 210, 230), alpha=.6)
    c.capsule((330, 338), (350, 226), 3, (150, 110, 70), tex=.2)
    for dx in (-4, 0, 4):
        c.capsule((350 + dx - 2, 226), (350 + dx - 3, 210), 1.3, (110, 110, 118))
    c.capsule((344, 226), (356, 226), 1.6, (110, 110, 118))
    # plot a keře
    fence(c, 730, 960, 330)
    for i in range(10):
        bx = rnd.uniform(0, 50) + i * 5
        foliage(c, 20 + i * 4, 332, 28, 20, 24, 400 + i, (40, 96, 46), (110, 170, 78), bsize=(4, 8))
    tufts(c, 80, 40, 640, 338, 356, 20, [(70, 120, 50), (96, 150, 62)], h=(5, 10))
    flowers(c, 40, 0, 960, 380, 410, 5, [(255, 255, 255), (250, 220, 90), (232, 100, 120)])
    c.glow(850, 70, 700, (255, 232, 170), .14, 1.2, lock=True)
    c.glow(0, 470, 500, (20, 40, 20), .2, 1.3, lock=True)
    c.vignette(.4)
    c.save(OUT + "stodola_bg.png")

if __name__ == "__main__":
    import sys
    bg(); print("hotovo")
