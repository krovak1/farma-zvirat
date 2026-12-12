from akt4_lib import *
from sklep import barrel

def lamp(c, x, y, r=130):
    c.rect(x - 1, 0, 2, y - 16, (30, 26, 24))
    c.poly([(x - 8, y - 14), (x + 8, y - 14), (x + 11, y + 6), (x - 11, y + 6)], (58, 48, 40))
    c.rect(x - 8, y - 16, 16, 3, (40, 34, 30)); c.rect(x - 4, y - 22, 8, 7, (50, 42, 36))
    c.ell(x, y - 3, 5.5, 8, (255, 224, 140)); c.ell(x, y - 4, 2.6, 4.4, (255, 250, 220))
    c.glow(x, y - 3, r, (255, 190, 100), .55, 1.6)
    c.glow(x, y + 60, r * 1.1, (255, 200, 120), .12, 1.4, ry=r * 1.6)

def vault(c, ax, span):
    hw = span / 2
    pts = [(ax - hw, 330)] + [(ax - hw, 150)] + [(ax + math.cos(math.pi - a * math.pi / 16) * hw, 150 - math.sin(a * math.pi / 16) * 126) for a in range(17)] + [(ax + hw, 330)]
    c.poly(pts, ((26, 20, 20), (42, 34, 32)))
    for k in range(17):
        a = math.pi - k * math.pi / 16
        c.capsule((ax + math.cos(a) * (hw - 3), 150 - math.sin(a) * 124), (ax + math.cos(a) * (hw + 14), 150 - math.sin(a) * 138), 6, ((130, 114, 94)), tex=.2)
    c.rect(ax - hw - 18, 150, 18, 190, ((122, 108, 92), (84, 74, 64)), tex=.24); c.rect(ax + hw, 150, 18, 190, ((122, 108, 92), (84, 74, 64)), tex=.24)

def shelf(c, x, y, w, seed):
    rnd = random.Random(seed)
    c.shadow([(x, y - 44), (x + w, y - 44), (x + w, y + 6), (x, y + 6)], 3, 3, 2, .45, (6, 4, 6))
    c.rect(x, y, w, 7, ((140, 98, 62), (92, 64, 40)), tex=.2)
    xx = x + 5
    while xx < x + w - 12:
        col = rnd.choice([(40, 88, 52), (150, 90, 30), (60, 76, 44), (116, 56, 44), (30, 60, 40)])
        hh = rnd.uniform(34, 46)
        c.rect(xx, y - hh, 10, hh, (shade(col, 1.35), shade(col, .75)), tex=.1)
        c.rect(xx + 3, y - hh - 8, 4, 9, shade(col, .65))
        c.rect(xx + 1.4, y - hh * .55, 7.2, 8, (232, 220, 190))
        c.rect(xx + 2, y - hh + 3, 2, hh - 6, (255, 255, 255), alpha=.2)
        xx += 13.5

def bg():
    c = Cv(W, H, 3)
    rnd = random.Random(9)
    c.rect(0, 0, W, 336, ((50, 40, 38), (96, 78, 64)), tex=.08)
    y = 0
    while y < 336:
        x = -rnd.uniform(0, 40); hh = rnd.uniform(22, 32)
        while x < W:
            ww = rnd.uniform(34, 62); f = rnd.uniform(.8, 1.18) * (.72 + .4 * y / 336)
            c.poly([(x + 1.5, y + 1.5), (x + ww - 1.5, y + 1.5), (x + ww - 2, y + hh - 1.5), (x + 2, y + hh - 1.5)], (shade((126, 104, 84), f), shade((98, 80, 64), f)), tex=.24)
            x += ww
        y += hh
    for ax in (240, 600, 940): vault(c, ax, 280)
    c.rect(0, 0, W, 40, (16, 12, 14), alpha=.6)
    # podlaha – dlaždice v perspektivě
    c.rect(0, 330, W, 140, ((92, 74, 60), (58, 46, 40)), tex=.16)
    yy = 330; row = 0
    while yy < 470:
        hh = 8 + (yy - 330) * .17; xx = -(row % 2) * 42
        while xx < W:
            ww = 52 + (yy - 330) * .5; f = rnd.uniform(.85, 1.15)
            c.poly([(xx + 1, yy + 1), (xx + ww - 1, yy + 1), (xx + ww - 1, yy + hh - 1), (xx + 1, yy + hh - 1)], (shade((112, 92, 74), f), shade((84, 68, 56), f)), tex=.22)
            xx += ww
        yy += hh; row += 1
    c.glow(480, 420, 520, (255, 190, 110), .16, 1.5, ry=110)
    # schody nahoru (vlevo), světlo shora
    c.rect(0, 40, 100, 296, (14, 12, 14))
    c.glow(36, 90, 160, (255, 236, 190), .55, 1.5)
    for i in range(8):
        sy = 330 - i * 32
        c.poly([(0, sy), (94 - i * 8, sy), (94 - i * 8, sy - 28), (0, sy - 28)], ((156, 128, 100), (104, 82, 62)), tex=.2)
        c.rect(0, sy - 28, 94 - i * 8, 3, (216, 190, 150), alpha=.7)
    # police s lahvemi na zadní zdi
    shelf(c, 128, 200, 150, 1); shelf(c, 128, 270, 150, 2)
    # nápis křídou na tabuli
    c.shadow([(310, 108), (460, 108), (460, 190), (310, 190)], 3, 3, 2, .4, (6, 4, 6))
    c.rect(306, 104, 156, 88, ((124, 88, 58), (84, 58, 38)), tex=.2)
    c.rect(312, 110, 144, 76, ((38, 46, 44), (28, 34, 32)), tex=.06)
    for i, t in enumerate(("Co se ve sklípku", "řekne, ve sklípku", "zůstane. Ráno tak", "jako tak nevíš.")):
        c.text(318, 114 + i * 17, t, 10.5, (232, 232, 220))
    # sud na stojanu – bílé / růžové / červené
    c.shadow([(310, 352), (690, 352), (710, 366), (330, 366)], 0, 0, 4, .45, (6, 4, 6))
    c.rect(304, 340, 380, 16, ((118, 80, 50), (76, 52, 34)), tex=.2)
    for xx in (330, 440, 560, 660): c.rect(xx, 354, 12, 14, (70, 48, 32))
    for (cx, col, name) in ((378, (240, 230, 160), "BÍLÉ"), (490, (236, 168, 166), "RŮŽOVÉ"), (602, (150, 44, 60), "ČERVENÉ")):
        barrel(c, cx, 342, 100, 112, int(cx))
        c.shadow([(cx - 34, 238), (cx + 34, 238), (cx + 34, 266), (cx - 34, 266)], 2, 2, 1.5, .4, (6, 4, 6))
        c.rect(cx - 33, 236, 66, 30, ((240, 232, 210), (208, 198, 172)), tex=.06)
        c.rect(cx - 31, 238, 62, 4, col); c.ell(cx - 28, 252, 1.3, 1.3, (80, 60, 40)); c.ell(cx + 28, 252, 1.3, 1.3, (80, 60, 40))
        c.text(cx - 28, 246, name, 11 if len(name) < 6 else 8.4, (56, 44, 38))
    # Ludvův sud – velký, tmavý
    barrel(c, 760, 358, 140, 168, 77)
    c.shadow([(714, 218), (806, 218), (806, 262), (714, 262)], 2, 2, 2, .4, (6, 4, 6))
    c.rect(710, 214, 96, 48, ((70, 46, 32), (44, 30, 22)), tex=.15); c.rect(714, 218, 88, 40, (30, 22, 18), alpha=.5)
    c.text(722, 220, "L U D V A", 13, (236, 196, 96)); c.text(730, 240, "ročník  ?", 9.4, (206, 176, 104))
    c.rect(710, 214, 96, 2, (255, 230, 150), alpha=.4)
    # malý prázdný sud vpravo
    barrel(c, 896, 414, 72, 90, 55)
    c.rect(868, 346, 56, 20, (240, 232, 206)); c.text(872, 349, "PRÁZDNÝ", 8.4, (150, 40, 40))
    # stůl s lavicí
    c.shadow([(110, 424), (320, 424), (344, 442), (134, 442)], 0, 0, 5, .5, (6, 4, 6))
    c.rect(112, 384, 208, 14, ((172, 124, 80), (128, 90, 56)), tex=.2); c.rect(112, 384, 208, 2, (232, 196, 140), alpha=.6)
    for x in (122, 296): c.rect(x, 398, 12, 36, (96, 66, 42)); c.rect(x, 398, 4, 36, (150, 112, 76), alpha=.5)
    c.rect(130, 436, 170, 10, ((140, 100, 64), (100, 70, 44)), tex=.2)
    c.rect(188, 362, 16, 22, (236, 228, 208)); c.ell(196, 362, 8, 2.6, (252, 246, 228)); c.rect(203, 366, 6, 12, (214, 204, 176))
    c.rect(238, 372, 7, 12, (240, 230, 190)); c.ell(241.5, 370, 2, 3.6, (255, 212, 110)); c.glow(241, 368, 52, (255, 204, 120), .45, 1.6)
    c.ell(150, 380, 9, 3, (80, 40, 40), alpha=.6)
    # lampy
    lamp(c, 230, 94, 150); lamp(c, 560, 70, 170); lamp(c, 850, 94, 150)
    # pavučiny a zelené vlhké skvrny
    for (x, y0, dx_) in ((104, 44, 1), (940, 44, -1)):
        for k in range(6): c.capsule((x, y0), (x + dx_ * (14 + k * 8), y0 + 6 + k * 10), .5, (214, 214, 220), alpha=.5)
        for k in range(1, 5):
            c.capsule((x + dx_ * 8 * k, y0 + 4 * k), (x + dx_ * (10 + 8 * k), y0 + 20 + 4 * k), .5, (214, 214, 220), alpha=.35)
    for x, y0 in ((420, 210), (870, 150), (60, 320), (700, 300)):
        c.soft(x + 30, y0, 34, 12, (70, 120, 60), 10, .22)
    # drobné kameny na podlaze
    for _ in range(16):
        x, y = rnd.uniform(0, W), rnd.uniform(380, 466); r = rnd.uniform(2, 5)
        c.ell(x, y, r, r * .6, shade((130, 112, 94), rnd.uniform(.7, 1.1)), tex=.2)
    c.vignette(.55)
    c.save(OUT + "sklipek_bg.png")

if __name__ == "__main__":
    bg()
