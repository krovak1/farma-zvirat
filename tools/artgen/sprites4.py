import math, random
from common import *
from sprites import part, OL, OUT

def kalous(frame, med=False):
    cv = Cv(100, 150, 8, 2)
    skin, skin_d = (240, 196, 160), (210, 160, 126)
    suit, suit_d = (92, 104, 122), (62, 72, 90)
    for x in (42, 60):
        cv.rect(x - 7, 96, 14, 44, OL); cv.rect(x - 5.8, 97, 11.6, 42, suit_d)
        cv.poly([(x - 8, 138), (x + 8, 138), (x + 16, 144), (x + 16, 148), (x - 8, 148)], OL); cv.poly([(x - 6.6, 139), (x + 6.6, 139), (x + 14.6, 144.4), (x + 14.6, 146.6), (x - 6.6, 146.6)], (36, 30, 32))
    body = [(28, 52), (74, 50), (80, 100), (24, 102)]
    cv.poly([(x + (2 if x > 50 else -2), y + (-2 if y < 76 else 2)) for x, y in body], OL)
    cv.poly(body, (suit, suit_d), tex=.05)
    cv.poly([(46, 52), (58, 52), (52, 100)], (246, 244, 238))
    cv.poly([(50, 54), (54, 54), (56, 90), (52, 96), (48, 90)], (30, 130, 140))
    cv.poly([(28, 52), (46, 52), (40, 80)], (74, 86, 104)); cv.poly([(74, 50), (58, 52), (64, 80)], (74, 86, 104))
    if med:
        for (a, b, c) in (((30, 58), (26, 80), (46, 82)), ((72, 56), (76, 78), (56, 82))):
            cv.capsule(a, b, 11, OL); cv.capsule(a, b, 9, suit); cv.capsule(b, c, 9, OL); cv.capsule(b, c, 7.4, skin)
        cv.ell(50, 82, 5, 5, OL); cv.ell(50, 82, 4, 4, skin)
    else:
        cv.capsule((30, 58), (24, 84), 11, OL); cv.capsule((30, 58), (24, 84), 9, suit); cv.ell(24, 88, 5.4, 5.4, OL); cv.ell(24, 88, 4.2, 4.2, skin)
        hd = (82, 70) if frame == 0 else (80, 56)
        cv.capsule((72, 58), (80, 78), 11, OL); cv.capsule((72, 58), (80, 78), 9, suit)
        cv.capsule((80, 78), hd, 9, OL); cv.capsule((80, 78), hd, 7.4, skin)
        cv.rect(hd[0] - 4, hd[1] - 12, 11, 15, OL); cv.rect(hd[0] - 3, hd[1] - 11, 9, 13, (240, 250, 255), alpha=.9)
        cv.ell(hd[0] + 1.6, hd[1] - 11, 3.4, 1.6, (255, 230, 90)); cv.ell(hd[0] + 1.6, hd[1] - 11, 1.6, .8, (255, 255, 200))
        cv.ell(hd[0] + 2, hd[1] + 3, 4.6, 4.6, OL); cv.ell(hd[0] + 2, hd[1] + 3, 3.6, 3.6, skin)
    # aktovka u nohou
    cv.rect(70, 128, 26, 18, OL); cv.rect(71.6, 129.6, 22.8, 14.8, ((140, 88, 52), (98, 60, 34)), tex=.1)
    cv.capsule((78, 129), (88, 129), 2.4, OL); cv.capsule((78, 129), (88, 129), 1, (200, 170, 90)); cv.rect(81, 135, 6, 3, (230, 190, 90))
    # hlava
    cv.rect(46, 38, 10, 14, skin_d)
    cv.ell(52, 28, 16, 18, OL); cv.ell(52, 28, 14.4, 16.4, skin)
    cv.poly([(36, 24), (38, 10), (52, 6), (66, 10), (68, 24), (64, 18), (52, 16), (40, 18)], OL)
    cv.poly([(37.4, 22), (39.4, 11.4), (52, 7.6), (64.6, 11.4), (66.6, 22), (63, 17), (52, 14.6), (41, 17)], ((58, 46, 40), (34, 26, 24)), tex=.1)
    if med:
        cv.capsule((44, 28), (50, 28), 1.8, (60, 40, 36)); cv.capsule((56, 28), (62, 28), 1.8, (60, 40, 36))
        cv.capsule((46, 36), (58, 36), 1.6, (190, 90, 90)); cv.ell(52, 38, 4, 1.8, (200, 110, 110))
    else:
        for ex in (46, 58):
            cv.ell(ex, 27, 4.6, 3.8, (255, 255, 255)); cv.ell(ex + .8, 27.4, 2, 2, (40, 40, 50))
            cv.ell(ex, 27, 6.6, 6.2, (60, 60, 70), alpha=.0)
        for ex in (46, 58):
            cv.capsule((ex - 6, 27), (ex + 6, 27), .0, (0, 0, 0), alpha=.0)
        cv.capsule((40, 22), (51, 22.6), 1.6, (60, 46, 40)); cv.capsule((64, 22), (53, 22.6), 1.6, (60, 46, 40))
        cv.capsule((46, 37), (58, 36.6), 1.5, (190, 90, 90))
        cv.ell(52, 38, 5, 2.4, (255, 255, 255), alpha=.8)
    return cv

def hospodsky():
    cv = Cv(90, 100, 8, 2)
    skin = (232, 184, 142)
    body = [(18, 44), (72, 42), (78, 100), (12, 100)]
    cv.poly([(x + (2 if x > 45 else -2), y + (-2 if y < 70 else 0)) for x, y in body], OL)
    cv.poly(body, ((236, 232, 220), (200, 194, 180)))
    cv.poly([(26, 46), (64, 46), (68, 100), (22, 100)], ((176, 70, 60), (130, 44, 40)), tex=.05)
    cv.capsule((18, 56), (10, 80), 12, OL); cv.capsule((18, 56), (10, 80), 10, (236, 232, 220))
    cv.capsule((72, 56), (60, 74), 12, OL); cv.capsule((72, 56), (60, 74), 10, (236, 232, 220))
    cv.ell(58, 76, 8, 6, OL); cv.ell(58, 76, 6.6, 4.8, (230, 230, 240), alpha=.9)
    cv.ell(45, 28, 18, 20, OL); cv.ell(45, 28, 16.4, 18.4, skin)
    cv.poly([(27, 26), (30, 12), (60, 12), (63, 26), (58, 16), (32, 16)], (200, 190, 170), alpha=.0)
    cv.ell(45, 12, 13, 5, (216, 206, 190), alpha=.0)
    for ex in (38, 52):
        cv.ell(ex, 26, 3.4, 3, (255, 255, 255)); cv.ell(ex + .6, 26.2, 1.6, 1.6, (40, 40, 40))
    cv.capsule((33, 21), (41, 22), 2.2, (110, 100, 96)); cv.capsule((57, 21), (49, 22), 2.2, (110, 100, 96))
    cv.ell(45, 33, 3, 3.6, (214, 150, 120))
    cv.poly([(30, 36), (45, 33), (60, 36), (56, 41), (45, 38), (34, 41)], (80, 70, 66)); cv.poly([(33, 36), (45, 34), (57, 36), (54, 39), (45, 37), (36, 39)], (120, 106, 100))
    cv.ell(27, 28, 3.2, 4.4, OL); cv.ell(63, 28, 3.2, 4.4, OL); cv.ell(27, 28, 2, 3.4, skin); cv.ell(63, 28, 2, 3.4, skin)
    return cv

def hen(frame, color="white"):
    cv = Cv(70, 70, 8, 2)
    if color == "white":
        c1, c2 = (252, 248, 240), (214, 208, 198)
    else:
        c1, c2 = (196, 128, 70), (140, 86, 44)
    for x in (30, 40):
        cv.capsule((x, 50), (x + 1, 66), 2.4, OL); cv.capsule((x, 50), (x + 1, 66), 1.2, (232, 168, 60))
        cv.poly([(x - 4, 66), (x + 6, 66), (x + 8, 68), (x - 4, 68)], (232, 168, 60))
    tail = [(14, 36), (4, 20), (10, 18), (20, 28), (24, 34)]
    cv.poly([(x, y) for x, y in tail], OL); cv.poly([(x + .5, y) for x, y in [(14.6, 35), (6, 22), (10.4, 20), (19, 29), (23, 34)]], c2)
    cv.ell(34, 40, 22, 17, OL); cv.ell(34, 40, 20.4, 15.6, (c1, c2), tex=.05)
    cv.ell(30, 42, 11, 8, c2, alpha=.5, rot=.4)
    cv.poly([(26, 38), (42, 34), (38, 46), (24, 46)], c2, alpha=.0)
    hx, hy = (52, 26) if frame == 0 else (56, 42)
    cv.poly([(44, 34), (50, 24), (58, 28), (52, 40)], OL) if frame == 0 else cv.poly([(46, 38), (54, 38), (60, 46), (50, 46)], OL)
    cv.ell(hx, hy, 8.6, 7.6, OL); cv.ell(hx, hy, 7.2, 6.2, c1)
    cv.poly([(hx + 5, hy - 2), (hx + 15, hy + 1), (hx + 5, hy + 3)], OL); cv.poly([(hx + 5.4, hy - 1), (hx + 13, hy + 1), (hx + 5.4, hy + 2)], (240, 180, 50))
    cv.ell(hx + 1, hy - 1.4, 1.6, 1.6, (20, 20, 20))
    for i in range(3):
        cv.ell(hx - 3 + i * 3, hy - 7, 2.6, 3, (196, 40, 50))
    cv.ell(hx + 4, hy + 4, 2, 3, (196, 40, 50))
    return cv

def vrana(frame):
    cv = Cv(50, 56, 8, 2)
    cv.poly([(6, 38), (0, 50), (10, 46), (18, 40)], OL); cv.poly([(7, 38.6), (2, 47), (10, 44.4), (17, 40)], (30, 30, 40))
    cv.ell(22, 32, 14, 11, OL, rot=-.4); cv.ell(22, 32, 12.4, 9.6, ((50, 50, 62), (22, 22, 32)), rot=-.4)
    cv.ell(20, 32, 8, 5, (110, 120, 150), alpha=.35, rot=-.5)
    for x in (22, 28):
        cv.capsule((x, 40), (x, 50), 1.8, OL); cv.capsule((x, 40), (x, 50), .9, (90, 70, 60))
    hx, hy = (34, 20) if frame == 0 else (30, 20)
    cv.ell(hx, hy, 8, 7.4, OL); cv.ell(hx, hy, 6.6, 6, (40, 40, 52))
    d = 1 if frame == 0 else -1
    cv.poly([(hx + 5 * d, hy - 2), (hx + 15 * d, hy + 1), (hx + 5 * d, hy + 3.4)], OL); cv.poly([(hx + 5.6 * d, hy - 1), (hx + 13 * d, hy + 1.2), (hx + 5.6 * d, hy + 2.6)], (70, 70, 80))
    cv.ell(hx + 1.6 * d, hy - 1.6, 2, 2, (250, 220, 90)); cv.ell(hx + 1.8 * d, hy - 1.6, .8, .8, (10, 10, 10))
    return cv

def bedna(opened):
    cv = Cv(80, 60, 8, 2)
    cv.shadow([(4, 54), (76, 54), (80, 58), (2, 58)], 0, 0, 2, .4, (20, 20, 10))
    cv.rect(4, 14, 72, 42, OL)
    cv.rect(5.6, 15.6, 68.8, 38.8, ((176, 132, 84), (128, 90, 54)), tex=.2)
    for i in range(1, 4):
        cv.rect(5.6, 15.6 + i * 9.7, 68.8, 1, (80, 54, 34), alpha=.8)
    cv.rect(5.6, 15.6, 4, 38.8, (110, 76, 46)); cv.rect(70.4, 15.6, 4, 38.8, (110, 76, 46))
    cv.text(13, 24, "HOTEL", 11, (200, 40, 44))
    for (x, y) in ((8, 18), (72, 18), (8, 50), (72, 50)):
        cv.ell(x, y, 1.4, 1.4, (60, 60, 66))
    if not opened:
        cv.rect(2, 8, 76, 10, OL); cv.rect(3.6, 9.6, 72.8, 6.8, ((190, 146, 96), (150, 108, 66)), tex=.2)
        for x in (12, 30, 50, 68): cv.ell(x, 13, 1.3, 1.3, (60, 60, 66))
    else:
        cv.poly([(2, 6), (60, 0), (78, 8), (22, 16)], OL); cv.poly([(3.6, 6.4), (59, 1.8), (75, 8), (22, 14)], ((190, 146, 96), (150, 108, 66)), tex=.2)
        for (x, y) in ((16, 20), (30, 18), (44, 20), (58, 18), (24, 24), (38, 24), (52, 24)):
            cv.ell(x, y, 5.8, 4.6, OL); cv.ell(x, y, 4.8, 3.8, (246, 236, 214)); cv.ell(x - 1.4, y - 1.2, 1.6, 1, (255, 255, 255))
    return cv

if __name__ == "__main__":
    for i in (0, 1):
        kalous(i).save(OUT + f"kalous_{i}.png"); hen(i, "white").save(OUT + f"bozena_{i}.png"); hen(i, "brown").save(OUT + f"slepice_{i}.png"); vrana(i).save(OUT + f"vrana_{i}.png")
    kalous(0, True).save(OUT + "kalous_med.png"); hospodsky().save(OUT + "hospodsky.png")
    bedna(False).save(OUT + "bedna_closed.png"); bedna(True).save(OUT + "bedna_open.png")
    print("hotovo")
