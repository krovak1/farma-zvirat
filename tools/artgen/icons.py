"""Ikony předmětů do inventáře (64x64 jednotek -> 128 px)."""
import math
from common import *
from sprites import OL

OUTD = "../../art/"

def opoly(cv, pts, fill, g=1.7, **kw):
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    big = []
    for x, y in pts:
        d = math.hypot(x - cx, y - cy) or 1
        big.append((x + (x - cx) / d * g, y + (y - cy) / d * g))
    cv.poly(big, OL); cv.poly(pts, fill, **kw)

def oell(cv, x, y, rx, ry, fill, g=1.6, **kw):
    cv.ell(x, y, rx + g, ry + g, OL); cv.ell(x, y, rx, ry, fill, **kw)

def ocap(cv, a, b, w, fill, g=1.6, **kw):
    cv.capsule(a, b, w + g * 2, OL); cv.capsule(a, b, w, fill, **kw)

def new():
    cv = Cv(64, 64, 8, 2)
    return cv

def finish(cv, name):
    # měkký stín pod předmětem + uložení
    cv.save(OUTD + "icon_%s.png" % name)

def base(cv):
    cv.soft(32, 56, 22, 4, (0, 0, 0), 3, alpha=.35)

PAPER = ((250, 244, 226), (222, 210, 178))

def paper(cv, x, y, w, h, rot=0):
    pts = [(x, y), (x + w, y + 1), (x + w - 1, y + h), (x + 1, y + h - 1)]
    opoly(cv, pts, PAPER, tex=.05)
    return pts

def lines(cv, x, y, w, n, gap=4, col=(120, 110, 100)):
    for i in range(n):
        ww = w - (7 if i % 3 == 2 else 0)
        cv.rect(x, y + i * gap, ww, 1.3, col)

def prukaz():
    cv = new(); base(cv)
    opoly(cv, [(8, 16), (56, 14), (57, 50), (9, 52)], ((64, 104, 170), (38, 66, 118)), tex=.04)
    cv.rect(11, 20, 46, 3, (240, 200, 80))
    opoly(cv, [(13, 26), (28, 25.6), (28.4, 44), (13.4, 44.4)], (214, 226, 238), g=1.1)
    oell(cv, 20.5, 32, 4.2, 4.6, (232, 184, 140), g=.8); cv.ell(20.5, 42, 7, 5, (232, 118, 60))
    lines(cv, 32, 28, 20, 4, 4.2, (230, 236, 246))
    oell(cv, 50, 46, 3, 3, (240, 200, 80), g=.8)
    cv.glow(24, 20, 20, (255, 255, 255), .12, lock=True)
    finish(cv, "prukaz")

def dopis():
    cv = new(); base(cv)
    paper(cv, 12, 10, 40, 46)
    import random
    r = random.Random(4)
    cols = [(30, 30, 30), (160, 40, 40), (40, 60, 120), (20, 20, 20)]
    for row in range(4):
        x = 17
        for k in range(5 - row % 2):
            w = r.randint(4, 7); h = r.randint(5, 8)
            c = r.choice([(250, 250, 250), (240, 220, 160), (210, 230, 240)])
            cv.rect(x, 17 + row * 9 + r.uniform(-1, 1), w, h, c)
            cv.rect(x + 1, 19 + row * 9, w - 2, 2, r.choice(cols))
            x += w + 1.4
    oell(cv, 44, 50, 6, 6, (170, 40, 40), g=1)
    cv.text(41.5, 46, "?", 9, (255, 220, 200))
    finish(cv, "dopis")

def hrabe():
    cv = new(); base(cv)
    ocap(cv, (14, 56), (46, 12), 4.2, ((176, 132, 80), (126, 88, 48)), tex=.1)
    opoly(cv, [(38, 14), (56, 22), (55, 26), (36, 18)], ((150, 156, 164), (92, 98, 108)))
    for i in range(5):
        t = i / 4
        a = (38 + t * 17, 17 + t * 8); b = (36 + t * 17 + 5, 30 + t * 8 + 4)
        ocap(cv, a, b, 2.2, ((190, 196, 204), (110, 116, 126)), g=1)
    cv.glow(34, 22, 12, (255, 255, 255), .14, lock=True)
    finish(cv, "hrabe")

def bucket(cv, water=True, rim=(60, 70, 82)):
    pts = [(14, 20), (50, 20), (45, 54), (19, 54)]
    opoly(cv, pts, ((150, 160, 172), (84, 94, 108)), tex=.05)
    cv.rect(19, 30, 26, 2, (66, 76, 90), alpha=.8); cv.rect(18, 42, 28, 2, (66, 76, 90), alpha=.8)
    cv.poly([(16, 20), (24, 20), (22, 54), (19.4, 54)], (230, 236, 244), alpha=.35)
    oell(cv, 32, 20, 18, 4.6, (70, 80, 94))
    if water:
        cv.ell(32, 21, 15.5, 3.4, (92, 168, 220)); cv.ell(30, 20.4, 7, 1.4, (190, 232, 255))
    else:
        cv.ell(32, 21, 15.5, 3.4, (30, 34, 42))
    cv.capsule((15, 20), (32, 4), 2, OL, alpha=1); 
    cv.capsule((32, 6), (49, 20), 2.2, OL)
    cv.capsule((16, 19), (32, 6), .9, (200, 206, 214)); cv.capsule((32, 6), (48, 19), .9, (200, 206, 214))

def kbelik():
    cv = new(); base(cv); bucket(cv); finish(cv, "kbelik")

def rag(cv, col, col_d):
    pts = [(10, 22), (22, 14), (36, 18), (52, 12), (56, 28), (50, 40), (54, 52), (36, 50), (24, 56), (12, 48), (16, 36)]
    opoly(cv, pts, (col, col_d), g=1.8, tex=.12)
    for (a, b) in (((18, 26), (32, 28)), ((22, 40), (44, 38)), ((30, 20), (40, 46))):
        cv.capsule(a, b, 1, col_d, alpha=.5)
    cv.glow(24, 26, 16, (255, 255, 255), .12, lock=True)

def hadr():
    cv = new(); base(cv); rag(cv, (214, 196, 150), (160, 140, 96)); finish(cv, "hadr")

def mokry_hadr():
    cv = new(); base(cv); rag(cv, (130, 138, 128), (82, 92, 90))
    for (x, y, s) in ((20, 52, 3), (34, 58, 2.2), (46, 56, 2.6)):
        cv.poly([(x, y - s * 1.8), (x + s, y), (x, y + s * .8), (x - s, y)], (96, 170, 224))
        cv.ell(x - s * .3, y - s * .2, s * .3, s * .4, (220, 244, 255))
    finish(cv, "mokry_hadr")

def vypis():
    cv = new(); base(cv)
    paper(cv, 12, 8, 40, 48)
    cv.text(16, 10, "KATASTR", 5.6, (80, 70, 60))
    lines(cv, 16, 22, 32, 6, 3.6)
    cv.rect(16, 24.6, 32, 4, (200, 190, 160), alpha=.5)
    oell(cv, 42, 46, 6.4, 6.4, (190, 60, 60), g=.8, alpha=.9)
    cv.ell(42, 46, 4, 4, (190, 60, 60), alpha=.0)
    cv.text(37.4, 42, "K", 8, (250, 220, 210))
    finish(cv, "vypis")

def kniha():
    cv = new(); base(cv)
    opoly(cv, [(10, 12), (50, 10), (54, 54), (14, 56)], ((56, 120, 82), (30, 78, 52)), tex=.06)
    cv.poly([(10, 12), (16, 11.8), (20, 55.6), (14, 56)], (24, 62, 42))
    cv.poly([(50, 10), (54, 54), (53, 54.4), (49, 10.6)], (240, 232, 205))
    for i in range(4):
        cv.rect(14, 44 + i * 0, 0, 0, (0, 0, 0))
    opoly(cv, [(24, 20), (46, 19), (46.6, 32), (24.6, 33)], (232, 200, 100), g=.9)
    cv.text(25.6, 21, "ÚČET", 6, (70, 40, 20))
    cv.capsule((22, 40), (48, 39), 1.4, (232, 200, 100)); cv.capsule((22, 45), (48, 44), 1.4, (232, 200, 100))
    cv.glow(26, 20, 22, (255, 255, 255), .14, lock=True)
    finish(cv, "kniha")

def bottle(cv, liquid=None, label=False):
    body = [(22, 26), (42, 26), (44, 54), (20, 54)]
    opoly(cv, [(28, 6), (36, 6), (36, 26), (28, 26)], (170, 210, 190), g=1.6)
    opoly(cv, [(20, 28), (44, 28), (46, 56), (18, 56)], (170, 214, 196), g=1.7, alpha=1)
    if liquid:
        cv.poly([(19.6, 38), (44.4, 38), (45.6, 55), (18.4, 55)], liquid, alpha=.95)
        cv.ell(32, 38, 12.4, 2.6, tuple(min(255, int(v * 1.25)) for v in liquid))
    cv.rect(28, 3.4, 8, 4, (140, 90, 50)); cv.rect(28, 3.4, 8, 1.2, (190, 140, 90))
    cv.poly([(22, 30), (26, 30), (25, 52), (21, 52)], (255, 255, 255), alpha=.4)
    if label:
        opoly(cv, [(22, 40), (42, 40), (42, 51), (22, 51)], (245, 236, 200), g=.9)
        cv.text(23.4, 41, "SLIVOVICE", 2.9, (110, 40, 40))
        cv.ell(32, 47.6, 2.6, 2.6, (190, 60, 60))

def _x(): pass

def lahev():
    cv = new(); base(cv); bottle(cv); finish(cv, "lahev")

def slivovice():
    cv = new(); base(cv); bottle(cv, (96, 40, 110), True); finish(cv, "slivovice")

def klicek():
    cv = new(); base(cv)
    gold = ((250, 214, 110), (190, 140, 50))
    oell(cv, 20, 22, 11, 11, gold)
    cv.ell(20, 22, 4.4, 4.4, (60, 40, 20)); cv.ell(20, 22, 4.4, 4.4, (0, 0, 0), alpha=0)
    ocap(cv, (28, 30), (50, 52), 5, gold)
    cv.rect(42, 48, 0, 0, gold)
    opoly(cv, [(44, 49), (50, 55), (53, 52), (47, 46)], gold, g=1.2)
    opoly(cv, [(37, 41), (42, 46), (45, 43), (40, 38)], gold, g=1.2)
    cv.glow(16, 18, 14, (255, 255, 255), .25, lock=True)
    finish(cv, "klicek")

def formular():
    cv = new(); base(cv)
    paper(cv, 12, 8, 40, 48)
    cv.text(16, 9.4, "FORMULÁŘ", 5, (60, 60, 90))
    for i in range(4):
        y = 22 + i * 8
        cv.rect(17, y, 4.4, 4.4, (40, 40, 60)); cv.rect(18, y + 1, 2.4, 2.4, (250, 246, 232))
        cv.rect(25, y + 2.2, 22, 1.2, (120, 120, 140))
    finish(cv, "formular")

def razitko():
    cv = new(); base(cv)
    wood = ((190, 130, 80), (130, 82, 46))
    oell(cv, 32, 14, 8, 8, wood, g=1.6, tex=.1)
    opoly(cv, [(28, 18), (36, 18), (37, 36), (27, 36)], wood, tex=.1)
    opoly(cv, [(14, 36), (50, 36), (52, 48), (12, 48)], ((60, 66, 76), (34, 38, 46)))
    opoly(cv, [(16, 48), (48, 48), (47, 53), (17, 53)], ((200, 50, 50), (150, 30, 36)), g=1)
    cv.rect(14, 38, 36, 1.4, (150, 156, 168))
    cv.glow(28, 12, 12, (255, 255, 255), .2, lock=True)
    finish(cv, "razitko")

def potvrzeni():
    cv = new(); base(cv)
    paper(cv, 12, 8, 40, 48)
    cv.text(14, 11, "POTVRZENÍ", 4.6, (70, 60, 50))
    lines(cv, 16, 22, 32, 4, 4)
    cv.capsule((18, 44), (24, 40), 1, (40, 50, 120)); cv.capsule((24, 40), (28, 46), 1, (40, 50, 120)); cv.capsule((28, 46), (36, 38), 1, (40, 50, 120))
    oell(cv, 42, 44, 8, 8, (190, 50, 50), g=.8, alpha=.92)
    cv.ell(42, 44, 5.6, 5.6, (240, 130, 120), alpha=.0)
    cv.capsule((38, 44), (41, 47), 1.6, (255, 230, 220)); cv.capsule((41, 47), (46, 40), 1.6, (255, 230, 220))
    finish(cv, "potvrzeni")

def vejce():
    cv = new(); base(cv)
    for (x, y, rx, ry, c, c2) in ((24, 40, 11, 14, (252, 244, 226), (214, 196, 160)), (42, 44, 10, 13, (238, 214, 176), (196, 160, 112))):
        oell(cv, x, y, rx, ry, (c, c2), g=1.6)
        cv.soft(x - 3, y - 5, 3, 5, (255, 255, 255), 2, alpha=.7)
    cv.poly([(8, 56), (30, 50), (56, 54), (56, 60), (8, 60)], (226, 190, 100), alpha=.9)
    for i in range(8):
        cv.capsule((10 + i * 6, 58), (14 + i * 6, 52), 1, (190, 150, 70), alpha=.9)
    finish(cv, "vejce")

def smlouva():
    cv = new(); base(cv)
    paper(cv, 10, 10, 44, 44)
    cv.text(14, 11, "SMLOUVA", 5.4, (70, 60, 50))
    lines(cv, 15, 24, 34, 4, 4)
    cv.capsule((16, 46), (22, 42), 1, (40, 50, 120)); cv.capsule((22, 42), (26, 48), 1, (40, 50, 120)); cv.capsule((26, 48), (38, 42), 1, (40, 50, 120))
    for a, b in (((46, 50), (42, 62)), ((50, 50), (54, 62))):
        cv.capsule(a, b, 3.4, OL); cv.capsule(a, b, 2, (190, 40, 50))
    oell(cv, 48, 48, 5.4, 5.4, (210, 50, 56), g=1)
    cv.soft(46.4, 46.4, 1.6, 1.6, (255, 200, 200), 1.2, alpha=.8)
    finish(cv, "smlouva")

for f in (prukaz, dopis, hrabe, kbelik, hadr, mokry_hadr, vypis, kniha, lahev, slivovice, klicek, formular, razitko, potvrzeni, vejce, smlouva):
    f()
print("ok")
