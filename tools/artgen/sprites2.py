import math, random
from common import *
from sprites import part, OL, OUT

FONT_I = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Oblique.ttf"

def septal(frame):
    cv = Cv(110, 150, 8, 2)
    pink, pink_d = (240, 166, 160), (206, 124, 124)
    # nohy a boty
    for x, far in ((46, True), (62, False)):
        c = (52, 54, 72) if far else (68, 72, 96)
        cv.rect(x - 6.4, 96, 13.6, 42, OL); cv.rect(x - 5, 97, 10.8, 40, c)
        cv.poly([(x - 8, 136), (x + 8, 136), (x + 18, 143), (x + 18, 147), (x - 8, 147)], OL)
        cv.poly([(x - 6.6, 137), (x + 6.6, 137), (x + 16, 143.4), (x + 16, 145.6), (x - 6.6, 145.6)], (70, 46, 36))
    # tělo – vesta
    body = [(32, 62), (76, 60), (82, 104), (28, 106)]
    cv.poly([(x + (2 if x > 50 else -2), y + (-2 if y < 80 else 2)) for x, y in body], OL)
    cv.poly(body, ((96, 112, 140), (62, 76, 104)), tex=.06)
    cv.poly([(48, 62), (62, 61), (56, 100)], (246, 242, 232))
    cv.poly([(48, 62), (56, 100), (40, 103), (36, 62)], (80, 94, 122), alpha=.0)
    for yy in (74, 84, 94):
        cv.ell(58, yy, 1.8, 1.8, (230, 200, 110))
    cv.capsule((38, 88), (52, 92), 1, (230, 200, 110))
    # paže s podložkou
    if frame == 0:
        el, hd = (86, 86), (84, 66)
    else:
        el, hd = (86, 88), (92, 72)
    cv.capsule((72, 68), el, 12, OL); cv.capsule((72, 68), el, 10, (96, 112, 140))
    cv.capsule(el, hd, 10, OL); cv.capsule(el, hd, 8, pink)
    cv.rect(hd[0] - 4, hd[1] - 16, 21, 26, OL)
    cv.rect(hd[0] - 2.8, hd[1] - 14.8, 18.6, 23.6, (156, 112, 70))
    cv.rect(hd[0] - 1, hd[1] - 12.4, 15, 19, (246, 242, 230))
    for i in range(4):
        cv.rect(hd[0] + .6, hd[1] - 9 + i * 4.2, 11.6, .9, (80, 80, 90))
    cv.ell(hd[0] + 3, hd[1] + 10, 5.4, 5.4, OL); cv.ell(hd[0] + 3, hd[1] + 10, 4.2, 4.2, pink)
    # druhá paže
    cv.capsule((38, 68), (30, 90), 12, OL); cv.capsule((38, 68), (30, 90), 10, (62, 76, 104))
    cv.ell(30, 94, 5.6, 5.6, OL); cv.ell(30, 94, 4.4, 4.4, pink_d)
    # hlava
    cv.ell(56, 40, 24, 22, OL); cv.ell(56, 40, 22.4, 20.4, pink)
    cv.ell(48, 46, 16, 12, pink_d, alpha=.3)
    cv.poly([(36, 26), (28, 14), (46, 20)], OL); cv.poly([(37, 25), (31, 16), (44, 21)], pink_d)
    cv.poly([(70, 22), (78, 11), (82, 28)], OL); cv.poly([(71, 23), (77, 14), (80, 27)], pink_d)
    # rypák
    cv.ell(74, 46, 12.4, 9.4, OL); cv.ell(74, 46, 11, 8, (250, 186, 180))
    cv.ell(71, 46, 1.8, 2.6, (150, 70, 80)); cv.ell(77.4, 46, 1.8, 2.6, (150, 70, 80))
    # brýle
    for ex in (52, 66):
        cv.ell(ex, 36, 6.4, 6.4, (60, 60, 70)); cv.ell(ex, 36, 5.2, 5.2, (236, 244, 250))
        cv.ell(ex + .8, 36.4, 2.3, 2.5, (40, 30, 30)); cv.ell(ex + 1.4, 35.6, .8, .8, (255, 255, 255))
    cv.capsule((58, 36), (60, 36), 1.4, (60, 60, 70))
    cv.capsule((56, 30), (66, 28.6), 1.6, (190, 110, 112))
    cv.capsule((66, 53), (78, 52), 1.2, (150, 70, 80))
    # buřinka
    cv.ell(56, 21, 17, 4.4, OL); cv.ell(56, 21, 15.8, 3.4, (52, 48, 58))
    cv.poly([(43, 21), (45, 8), (68, 8), (70, 21)], OL); cv.poly([(44.6, 20), (46.4, 9.4), (66.6, 9.4), (68.4, 20)], (66, 62, 74))
    cv.rect(45, 15, 24, 3.4, (150, 40, 50))
    return cv

def zdenek(frame):
    cv = Cv(170, 130, 8, 2)
    brown, brown_d = (150, 98, 58), (108, 68, 40)
    gy = 124
    for x, far in ((50, True), (126, True), (58, False), (118, False)):
        c = brown_d if far else brown
        cv.capsule((x, 78), (x + (3 if frame else 0), gy - 6), 11, OL); cv.capsule((x, 78), (x + (3 if frame else 0), gy - 6), 9, c)
        cv.rect(x - 6 + (3 if frame else 0), gy - 8, 13, 9, OL); cv.rect(x - 4.8 + (3 if frame else 0), gy - 7, 10.6, 6.8, (56, 44, 38))
    body = [(30, 52), (60, 44), (110, 44), (136, 52), (140, 76), (126, 92), (50, 92), (30, 80)]
    cv.poly([(x + (2 if x > 80 else -2), y + (-2 if y < 60 else 2)) for x, y in body], OL)
    cv.poly(body, ((168, 114, 70), (122, 80, 46)), tex=.07)
    cv.ell(86, 62, 40, 10, (190, 136, 88), alpha=.5)
    cv.ell(60, 80, 24, 9, (96, 60, 34), alpha=.25)
    # krk a hlava dolů (pase se)
    neck = [(120, 46), (140, 54), (154, 92), (140, 98)]
    cv.poly([(x + 2, y) for x, y in neck], OL); cv.poly(neck, brown)
    hx, hy = (152, 100) if frame == 0 else (152, 96)
    cv.ell(hx + 4, hy, 22, 10.4, OL, rot=1.1); cv.ell(hx + 4, hy, 20.4, 8.8, brown, rot=1.1)
    cv.ell(hx + 10, hy + 10, 7, 5, (200, 160, 130), rot=1.0)
    cv.ell(hx - 2, hy - 3, 2.4, 2.4, (30, 24, 24)); cv.ell(hx - 2.4, hy - 3.6, .8, .8, (255, 255, 255))
    cv.poly([(hx - 12, hy - 14), (hx - 6, hy - 24), (hx - 2, hy - 12)], OL); cv.poly([(hx - 11, hy - 14), (hx - 6.4, hy - 21.6), (hx - 3, hy - 13)], brown_d)
    # hříva
    for i in range(9):
        t = i / 8
        cv.capsule((118 + t * 30, 46 + t * 36), (122 + t * 30, 58 + t * 36), 5, (40, 30, 30))
    # chomout
    cv.capsule((130, 60), (144, 88), 9, OL); cv.capsule((130, 60), (144, 88), 7, (150, 40, 44))
    cv.capsule((130, 60), (144, 88), 2, (230, 190, 90))
    # ocas
    sw = 6 if frame else 0
    cv.poly([(28, 56), (14 - sw, 80), (10 - sw, 104), (20 - sw, 100), (24, 76), (34, 64)], OL)
    cv.poly([(29, 58), (17 - sw, 80), (14 - sw, 100), (20 - sw, 97), (25, 76), (32, 64)], (46, 34, 32))
    return cv

def hadr():
    cv = Cv(40, 40, 8, 2)
    cv.poly([(6, 2), (34, 2), (36, 14), (30, 30), (24, 22), (18, 36), (12, 24), (4, 28), (6, 12)], OL)
    cv.poly([(7.4, 3.6), (32.6, 3.6), (34.4, 14), (29.6, 26), (24, 19.6), (18, 31), (12.4, 21), (6, 24), (7.6, 12)], ((226, 222, 206), (186, 178, 156)), tex=.1)
    cv.capsule((10, 8), (30, 8), 1, (150, 120, 90), alpha=.8)
    cv.save(OUT + "hadr.png")

def hesla():
    FB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
    n = Cv(234, 124, 4, 2)
    lines = ["HESLA FARMY ZLATÝ KLAS", "1. Výbor rozhoduje, ostatní souhlasí.", "2. Co není zakázáno, povolí výbor.", "3. Všichni jsou si rovni,", "    jen někdo více dohlíží.", "4. Práce je radost. Radost je povinná.", "5. Farmář odjel. Neptejte se."]
    y = 6
    for i, s in enumerate(lines):
        n.text(8, y, s, 9.4 if i == 0 else 7.6, (96, 30, 30) if i == 0 else (70, 36, 34), font=FB)
        y += 17 if i == 0 else 15
    for i in range(7):
        n.capsule((20 + i * 30, 112), (20 + i * 30 + 2, 124), 1.5, (96, 30, 30), alpha=.5)
    n.save(OUT + "hesla_new.png")
    o = Cv(234, 124, 4, 2)
    old = ["HESLA FARMY (psal Ludva)", "1. Farma patří těm, kdo na ní dřou.", "2. Žádné zvíře není víc než jiné.", "3. Kdo píše hesla, píše dějiny,", "    tak čtěte, co tu stálo dřív.", "7. Zmizím-li, hledejte pod kobercem", "    v kanceláři. Ludva."]
    y = 6
    for i, s in enumerate(old):
        col = (30, 50, 110) if i < 5 else (150, 30, 30)
        o.text(8, y, s, 9.0 if i == 0 else 7.8, col, font=FONT_I)
        y += 17 if i == 0 else 15
    o.save(OUT + "hesla_old.png")

def rug(moved):
    cv = Cv(300, 100, 6, 2)
    if not moved:
        pts = [(30, 20), (270, 20), (292, 88), (8, 88)]
        cv.shadow(pts, 0, 3, 3, .35, (20, 10, 10))
        cv.poly(pts, ((150, 34, 44), (110, 24, 36)), tex=.12)
        inner = [(44, 30), (256, 30), (274, 78), (26, 78)]
        cv.poly(inner, (226, 190, 110), alpha=.0)
        for k, (a, b) in enumerate((((40, 28), (260, 28)), ((22, 80), (278, 80)))):
            cv.capsule(a, b, 3, (226, 190, 110))
        for i in range(9):
            x = 52 + i * 24
            cv.poly([(x, 52), (x + 8, 40), (x + 16, 52), (x + 8, 64)], (226, 190, 110), alpha=.9)
        for i in range(24):
            cv.capsule((14 + i * 11, 88), (14 + i * 11, 94), 1.4, (226, 190, 110))
    else:
        pts = [(10, 52), (92, 20), (150, 34), (80, 90), (6, 88)]
        cv.shadow(pts, 0, 3, 3, .35, (20, 10, 10))
        cv.poly(pts, ((150, 34, 44), (96, 20, 30)), tex=.12)
        cv.capsule((16, 56), (88, 26), 3, (226, 190, 110))
        cv.poly([(88, 24), (150, 34), (80, 90), (60, 70)], (200, 60, 64), alpha=.35)
    cv.save(OUT + ("rug_moved.png" if moved else "rug.png"))

if __name__ == "__main__":
    septal(0).save(OUT + "septal_0.png"); septal(1).save(OUT + "septal_1.png")
    zdenek(0).save(OUT + "zdenek_0.png"); zdenek(1).save(OUT + "zdenek_1.png")
    hadr(); hesla(); rug(False); rug(True)
    print("hotovo")
