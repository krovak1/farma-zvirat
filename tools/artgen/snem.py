import math, random
from common import *
from stodola import planks, hay_bale

W, H = 960, 470
OUT = "../../art_raw/"

def bg():
    c = Cv(W, H, 3)
    rnd = random.Random(12)
    planks(c, 0, 0, W, 330, (136, 98, 64), 8, pw=15)
    c.rect(0, 0, W, 330, (20, 14, 10), alpha=.3)
    for x in range(-40, W + 80, 170):
        c.capsule((x, 0), (x + 30, 330), 13, (74, 50, 34), tex=.2)
    c.capsule((0, 36), (W, 50), 18, (60, 40, 28), tex=.2)
    c.capsule((0, 110), (W, 110), 12, (74, 50, 34), tex=.2)
    # girlandy vlaječek
    for (x0, x1, y0) in ((0, 480, 70), (480, 960, 70)):
        pts = [(x0 + (x1 - x0) * t / 40, y0 + 40 * math.sin(t / 40 * math.pi)) for t in range(41)]
        for a, b in zip(pts, pts[1:]):
            c.capsule(a, b, 1.2, (40, 30, 26))
        for i in range(2, 40, 3):
            x, y = pts[i]
            col = [(190, 50, 56), (232, 196, 80), (60, 120, 90), (230, 230, 220)][i % 4]
            c.poly([(x - 8, y), (x + 8, y), (x, y + 18)], col, tex=.1)
    # okna se světlem
    for wx in (90, 790):
        c.rect(wx, 130, 90, 100, (255, 240, 200)); c.rect(wx + 40, 130, 6, 100, (74, 50, 34)); c.rect(wx, 176, 90, 6, (74, 50, 34))
        c.poly([(wx, 230), (wx + 90, 230), (wx + 150, 420), (wx - 60, 440)], (255, 236, 170), alpha=.12)
    # transparent
    c.shadow([(330, 66), (630, 66), (630, 140), (330, 140)], 4, 5, 3, .4, (30, 10, 10))
    c.poly([(330, 66), (630, 66), (630, 150), (610, 140), (590, 150), (570, 140), (550, 150), (530, 140), (510, 150), (490, 140), (470, 150), (450, 140), (430, 150), (410, 140), (390, 150), (370, 140), (350, 150), (330, 140)], ((170, 36, 44), (130, 26, 34)), tex=.1)
    c.text(352, 74, "VALNÁ HROMADA", 20, (240, 212, 120))
    c.text(398, 104, "ZLATÝ KLAS", 15, (240, 212, 120))
    # podlaha – sláma
    c.rect(0, 330, W, 140, ((212, 178, 106), (170, 134, 74)), tex=.2)
    for i in range(10):
        c.soft(rnd.uniform(0, W), rnd.uniform(340, 460), rnd.uniform(60, 140), rnd.uniform(10, 26), rnd.choice([(240, 206, 120), (150, 112, 60)]), 8, .4)
    for _ in range(900):
        x = rnd.uniform(0, W); y = rnd.uniform(332, 468); L = rnd.uniform(6, 16) * (0.6 + (y - 330) / 140); a = rnd.uniform(-.5, .5)
        c.capsule((x, y), (x + math.cos(a) * L, y + math.sin(a) * L * .5), .9, shade((226, 190, 98), rnd.uniform(.65, 1.2)), alpha=.9)
    # pódium
    c.shadow([(320, 340), (650, 340), (690, 366), (290, 366)], -8, 2, 5, .4, (50, 30, 10))
    c.poly([(330, 292), (640, 292), (660, 344), (310, 344)], ((166, 120, 78), (112, 78, 50)), tex=.2)
    c.poly([(310, 344), (660, 344), (660, 366), (310, 366)], ((120, 82, 52), (80, 54, 34)), tex=.2)
    for i in range(1, 12):
        c.rect(310 + i * 29.5, 344, 1.2, 22, (60, 38, 24), alpha=.7)
    c.poly([(330, 292), (640, 292), (642, 297), (328, 297)], (210, 170, 120), alpha=.7)
    # řečnický pult
    c.poly([(446, 244), (524, 244), (530, 296), (440, 296)], ((140, 96, 60), (96, 64, 40)), tex=.2)
    c.poly([(440, 240), (530, 240), (532, 248), (438, 248)], (190, 146, 98))
    c.ell(485, 270, 10, 10, (232, 196, 80)); c.ell(485, 270, 6, 6, (170, 36, 44))
    # balíky jako lavice
    for x in (90, 190, 290, 690, 790, 890):
        hay_bale(c, x, 462 if x in (90, 790) else 446, 20)
    c.glow(480, 160, 600, (255, 226, 160), .16, 1.3, lock=True)
    c.vignette(.5)
    c.save(OUT + "snem_bg.png")

if __name__ == "__main__":
    bg(); print("hotovo")
