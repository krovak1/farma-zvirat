import math, random
from common import *

OUT = "../../art_raw/"
OL = (34, 26, 30)

def part(cv, a, b, wd, col, ol=1.6):
    cv.capsule(a, b, wd + ol * 2, OL)
    cv.capsule(a, b, wd, col)

def venda(phase, idle=False, bob=0.0):
    """Postava ve 100x160 jednotkách, doprava, nohy na y=154."""
    cv = Cv(100, 160, 8, 2)
    p = phase
    base = 154 - bob
    hip = (50, 94 - bob)
    sh = (51, 58 - bob + (0.6 * math.sin(p * 2) if idle else 0))
    skin, skin_d = (236, 184, 140), (206, 150, 112)
    jeans, jeans_d = (66, 98, 150), (46, 70, 112)
    shirt, shirt_d = (232, 118, 60), (186, 84, 40)

    def leg(ph, far):
        t = 0.0 if idle else 0.62 * math.sin(ph)
        kb = 0.0 if idle else 0.75 * max(0.0, math.cos(ph))
        jc = jeans_d if far else jeans
        knee = (hip[0] + 29 * math.sin(t), hip[1] + 29 * math.cos(t))
        a2 = t - kb
        foot = (knee[0] + 28 * math.sin(a2), knee[1] + 28 * math.cos(a2))
        if foot[1] > base:
            foot = (foot[0], base)
        part(cv, hip, knee, 13, jc)
        part(cv, knee, foot, 11.5, jc)
        sc = shade((246, 246, 250), .78 if far else 1.0)
        cv.poly([(foot[0] - 5, foot[1] - 7), (foot[0] + 5, foot[1] - 7), (foot[0] + 17, foot[1] + 1), (foot[0] + 17, foot[1] + 4), (foot[0] - 7, foot[1] + 4)], OL)
        cv.poly([(foot[0] - 4, foot[1] - 6), (foot[0] + 4, foot[1] - 6), (foot[0] + 15, foot[1] + .5), (foot[0] + 15, foot[1] + 2.6), (foot[0] - 5.5, foot[1] + 2.6)], sc)
        cv.rect(foot[0] - 5.5, foot[1] + 1.6, 21, 1.8, (200, 60, 60) if not far else (140, 44, 44))

    def arm(ph, far):
        t = 0.0 if idle else -0.55 * math.sin(ph)
        sc = shirt_d if far else shirt
        el = (sh[0] + 22 * math.sin(t), sh[1] + 22 * math.cos(t))
        a2 = t + 0.55
        hd = (el[0] + 20 * math.sin(a2), el[1] + 20 * math.cos(a2))
        part(cv, sh, el, 11, sc)
        part(cv, el, hd, 8.6, skin_d if far else skin)
        cv.ell(hd[0], hd[1] + 2, 5.2, 5.2, OL)
        cv.ell(hd[0], hd[1] + 2, 4.0, 4.0, skin_d if far else skin)

    leg(p + math.pi, True)
    arm(p, True)
    # trup
    torso = [(34, 58 - bob), (66, 56 - bob), (68, 94 - bob), (33, 96 - bob)]
    cv.poly([(x + (-1.6 if i in (0, 3) else 1.6), y + (-1.6 if i < 2 else 1.6)) for i, (x, y) in enumerate(torso)], OL)
    cv.poly(torso, (shirt, shirt_d), tex=.06)
    cv.poly([(34, 58 - bob), (42, 57 - bob), (43, 95 - bob), (33, 96 - bob)], (140, 60, 30), alpha=.25)
    cv.poly([(60, 57 - bob), (66, 56 - bob), (68, 94 - bob), (62, 95 - bob)], (255, 190, 130), alpha=.22)
    cv.rect(33, 88 - bob, 35, 6, (60, 52, 64))
    cv.rect(46, 88.5 - bob, 6, 5, (200, 180, 110))
    cv.capsule((36, 62 - bob), (36, 92 - bob), 4, (60, 70, 100), alpha=.0)
    # batoh
    cv.poly([(30, 62 - bob), (38, 62 - bob), (38, 90 - bob), (30, 88 - bob)], OL)
    cv.poly([(31.4, 63 - bob), (37.5, 63 - bob), (37.5, 88.6 - bob), (31.4, 87.4 - bob)], (84, 110, 70))
    leg(p, False)
    # krk, hlava
    cv.rect(46, 44 - bob, 10, 16, OL); cv.rect(47.2, 44 - bob, 7.6, 16, skin_d)
    hy = 34 - bob + (0.5 * math.cos(p * 2) if not idle else 0)
    cv.ell(52, hy, 16.6, 17.6, OL)
    cv.ell(52, hy, 15, 16, skin)
    cv.ell(47, hy + 4, 12, 10, skin_d, alpha=.3)
    cv.ell(40, hy + 1, 3.6, 4.4, OL); cv.ell(40.2, hy + 1, 2.4, 3.2, skin_d)
    # vlasy
    cv.poly([(36, hy - 2), (37, hy - 12), (45, hy - 19), (58, hy - 21), (68, hy - 14), (69, hy - 8), (62, hy - 11), (56, hy - 8), (50, hy - 11), (44, hy - 5), (40, hy + 3)], OL)
    cv.poly([(37.4, hy - 3), (38.5, hy - 11), (46, hy - 17.6), (58, hy - 19.4), (66.6, hy - 13.4), (67, hy - 9.6), (61.6, hy - 12.2), (56, hy - 9.6), (50, hy - 12.6), (44.4, hy - 6.4), (41, hy + 1.6)], ((98, 66, 44), (62, 40, 28)), tex=.1)
    cv.poly([(50, hy - 18), (58, hy - 19.4), (66, hy - 14), (60, hy - 16)], (150, 108, 70), alpha=.7)
    # obličej
    cv.ell(59, hy - 1, 3.1, 3.5, (255, 255, 255)); cv.ell(60.2, hy - .6, 1.9, 2.2, (50, 40, 36)); cv.ell(60.6, hy - 1.3, .6, .6, (255, 255, 255))
    cv.capsule((55, hy - 6.2), (63.5, hy - 5.4), 1.7, (70, 46, 32))
    cv.poly([(65.4, hy + 1), (69.6, hy + 5), (65.6, hy + 6.4)], OL); cv.poly([(65.2, hy + 1.6), (68.4, hy + 4.7), (65.4, hy + 5.6)], skin)
    cv.capsule((58, hy + 10), (65, hy + 9.4), 1.3, (150, 70, 70))
    cv.ell(56, hy + 7.5, 3.6, 2.4, (240, 140, 130), alpha=.35)
    arm(p + math.pi, False)
    return cv

def save_venda():
    for i in range(8):
        c = venda(2 * math.pi * i / 8, bob=abs(math.sin(2 * math.pi * i / 8)) * 2.2)
        c.save(OUT + f"venda_walk_{i}.png")
    venda(0, idle=True).save(OUT + "venda_idle.png")
    venda(0, idle=True, bob=0.8).save(OUT + "venda_idle2.png")

def shadow_tex():
    c = Cv(100, 30, 4, 2)
    c.soft(50, 15, 36, 8, (0, 0, 0), 5, .55)
    c.save(OUT + "shadow.png")

def goat(frame):
    cv = Cv(110, 90, 8, 2)
    wh, wh_d = (244, 240, 232), (196, 190, 184)
    gy = 84
    # nohy
    for x, far in ((30, True), (78, True), (36, False), (72, False)):
        c = wh_d if far else wh
        cv.rect(x - 2.2, gy - 27, 5.4, 27, OL); cv.rect(x - 1, gy - 27, 3.4, 26, c)
        cv.rect(x - 2.4, gy - 3, 6.2, 4, OL); cv.rect(x - 1.4, gy - 2.4, 4.2, 3, (60, 50, 50))
    # tělo
    body = [(24, 38), (40, 32), (66, 33), (84, 40), (86, 58), (76, 62), (40, 62), (26, 58)]
    cv.poly([(x + (1.8 if x > 55 else -1.8), y + (-1.8 if y < 48 else 1.8)) for x, y in body], OL)
    cv.poly(body, ((250, 246, 238), (206, 200, 192)), tex=.08)
    for i in range(18):
        x = 30 + i * 3; cv.capsule((x, 40 + (i % 3) * 4), (x - 1.5, 46 + (i % 3) * 4), .8, (196, 190, 182), alpha=.7)
    cv.poly([(84, 42), (94, 41), (90, 50), (86, 54)], OL); cv.poly([(85, 43), (92.6, 42.4), (89, 49), (86, 52)], wh)
    # krk a hlava (dvě pozice)
    if frame == 0:
        neck = [(22, 40), (34, 34), (42, 52), (30, 56)]
        hc = (20, 28)
    else:
        neck = [(22, 40), (34, 34), (36, 56), (24, 58)]
        hc = (16, 41)
    # (hlava vlevo – koza se dívá k vlevo; po zrcadlení se dívá správně)
    cv.poly([(x + (-1.6 if x < 30 else 1.6), y) for x, y in neck], OL)
    cv.poly(neck, wh)
    cv.ell(hc[0], hc[1], 12.4, 9.4, OL, rot=.35)
    cv.ell(hc[0], hc[1], 10.8, 8, wh, rot=.35)
    cv.ell(hc[0] - 5, hc[1] + 3.6, 6.2, 5, (232, 220, 210), rot=.3)
    cv.ell(hc[0] - 9, hc[1] + 5, 1.2, 1, (80, 60, 60))
    cv.ell(hc[0] + 1, hc[1] - 1.6, 2.1, 2.1, (250, 220, 70)); cv.rect(hc[0] + .2, hc[1] - 2.2, 1.7, 1, (30, 20, 20))
    # rohy, vous
    cv.capsule((hc[0] + 6, hc[1] - 6), (hc[0] + 12, hc[1] - 19), 3.4, OL)
    cv.capsule((hc[0] + 6, hc[1] - 6), (hc[0] + 12, hc[1] - 19), 2, (150, 130, 106))
    cv.capsule((hc[0] + 10, hc[1] - 7), (hc[0] + 19, hc[1] - 16), 3.2, OL)
    cv.capsule((hc[0] + 10, hc[1] - 7), (hc[0] + 19, hc[1] - 16), 1.8, (160, 140, 114))
    cv.poly([(hc[0] - 7, hc[1] + 7), (hc[0] - 4, hc[1] + 7), (hc[0] - 5.4, hc[1] + 14)], (235, 230, 222))
    # provaz
    cv.capsule((hc[0] + 4, hc[1] + 6), (60, 56), 1.1, (140, 104, 66), alpha=.0)
    return cv

def kropacek(frame):
    cv = Cv(110, 130, 8, 2)
    # sedí na lavičce, nohy dolů, doprava jako dolů
    OLc = OL
    # nohy
    for x, far in ((46, True), (62, False)):
        c = (70, 82, 104) if far else (92, 106, 132)
        cv.capsule((x, 78), (x + 8, 96), 15, OLc); cv.capsule((x, 78), (x + 8, 96), 13, c)
        cv.capsule((x + 8, 96), (x + 9, 122), 12, OLc); cv.capsule((x + 8, 96), (x + 9, 122), 10.2, c)
        cv.poly([(x + 2, 120), (x + 14, 120), (x + 24, 124), (x + 24, 128), (x + 2, 128)], OLc)
        cv.poly([(x + 3.4, 121), (x + 13, 121), (x + 22, 124.4), (x + 22, 126.6), (x + 3.4, 126.6)], (74, 54, 40))
    # tělo
    tb = [(30, 40), (66, 36), (80, 62), (74, 86), (40, 88), (28, 64)]
    cv.poly([(x + (1.8 if x > 50 else -1.8), y) for x, y in tb], OLc)
    cv.poly(tb, ((200, 120, 60), (150, 80, 40)), tex=.07)
    cv.ell(56, 72, 24, 18, (210, 132, 72), alpha=.5)
    cv.rect(52, 40, 4, 46, (120, 60, 30), alpha=.4)
    for yy in (52, 62, 72):
        cv.ell(54, yy, 2.1, 2.1, (240, 210, 160))
    # hlava
    cv.ell(52, 28, 17, 18, OLc); cv.ell(52, 28, 15.4, 16.4, (226, 168, 124))
    cv.ell(60, 34, 9, 8, (214, 120, 100), alpha=.35)
    cv.poly([(34, 24), (70, 22), (72, 20), (66, 9), (48, 6), (36, 12)], OLc)
    cv.poly([(35.6, 23.6), (68.4, 21.8), (70, 19.6), (65, 10.4), (48, 7.6), (37, 13)], (74, 80, 92), tex=.1)
    cv.poly([(34, 24), (76, 21), (78, 25), (34, 28)], OLc); cv.poly([(35.4, 24.2), (74.6, 22.2), (75.8, 24.4), (35.4, 26.4)], (58, 64, 76))
    cv.ell(60, 27, 3, 2.2, (255, 255, 255)); cv.ell(61, 27.2, 1.6, 1.6, (40, 30, 30))
    cv.capsule((56, 22.6), (66, 23.4), 1.8, (150, 150, 150))
    cv.ell(66, 32, 4.4, 4.2, (232, 140, 120))
    cv.poly([(52, 37), (66, 36), (68, 41), (60, 40.4), (52, 41)], (170, 170, 170))
    cv.poly([(50, 41), (66, 41), (62, 47), (54, 47)], (188, 188, 188), alpha=.8)
    # paže s půllitrem
    if frame == 0:
        el, hd = (74, 74), (82, 62)
    else:
        el, hd = (74, 70), (74, 38)
    cv.capsule((66, 50), el, 12, OLc); cv.capsule((66, 50), el, 10, (186, 106, 54))
    cv.capsule(el, hd, 10, OLc); cv.capsule(el, hd, 8, (226, 168, 124))
    mx, my = hd
    cv.rect(mx - 7, my - 10, 17, 20, OLc)
    cv.rect(mx - 5.6, my - 8.6, 14.2, 17.4, (250, 200, 70) if frame == 0 else (255, 225, 110), alpha=1)
    cv.rect(mx - 5.6, my - 8.6, 14.2, 4.4, (255, 255, 250))
    cv.rect(mx - 4, my - 7, 2, 14, (255, 250, 200), alpha=.5)
    cv.capsule((mx + 10, my - 4), (mx + 10, my + 5), 3.2, OLc); cv.capsule((mx + 10, my - 4), (mx + 10, my + 5), 1.6, (190, 190, 200))
    cv.ell(mx + 3, my + 5, 5, 5, (226, 168, 124))
    return cv

def rake():
    cv = Cv(110, 30, 8, 2)
    cv.capsule((6, 20), (84, 8), 4.4, OL); cv.capsule((6, 20), (84, 8), 2.8, (150, 106, 66))
    cv.capsule((6, 20), (84, 8), 1, (200, 156, 108))
    cv.poly([(82, 2), (104, 6), (106, 13), (86, 16), (80, 10)], OL)
    cv.poly([(83, 4), (102, 7.4), (103.6, 11.8), (86, 14), (82.6, 9.4)], (112, 112, 120))
    for i in range(6):
        x = 86 + i * 3.5
        cv.capsule((x, 12 + i * .2), (x + 1.2, 24 - i * .2), 1.6, OL); cv.capsule((x, 12 + i * .2), (x + 1.2, 24 - i * .2), .9, (150, 150, 160))
    cv.save(OUT + "rake.png")

def notebook():
    cv = Cv(60, 30, 8, 2)
    cv.poly([(4, 24), (52, 20), (56, 8), (8, 11)], OL)
    cv.poly([(5.6, 22.6), (50.6, 18.8), (54.2, 9), (9, 12)], ((226, 206, 160), (196, 172, 122)))
    cv.poly([(5.6, 22.6), (50.6, 18.8), (51, 21), (6, 25)], (140, 100, 62))
    cv.poly([(10, 14), (24, 12.4), (24, 14), (10, 15.6)], (90, 70, 50), alpha=.7)
    cv.poly([(28, 12), (46, 10.2), (46, 11.8), (28, 13.6)], (90, 70, 50), alpha=.7)
    cv.save(OUT + "notebook.png")

if __name__ == "__main__":
    import os
    os.makedirs(OUT, exist_ok=True)
    save_venda(); shadow_tex(); rake(); notebook()
    goat(0).save(OUT + "goat_0.png"); goat(1).save(OUT + "goat_1.png")
    kropacek(0).save(OUT + "kropacek_0.png"); kropacek(1).save(OUT + "kropacek_1.png")
    print("hotovo")
