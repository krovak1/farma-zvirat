"""Nový Venda: pořádná postava s kostrou (IK nohy), 8fázová chůze a 3 klidové snímky (dech, mrknutí)."""
import math
from common import *
OUT = "../../art_raw/"
OL = (38, 28, 30)

SKIN, SKIN_D = (236, 190, 148), (204, 150, 112)
HAIR, HAIR_D = (122, 110, 100), (78, 66, 58)
SHIRT, SHIRT_D = (58, 104, 52), (36, 72, 34)          # zelená bunda #2D5A27
VEST, VEST_D = (44, 62, 100), (28, 42, 74)            # modrá vesta #1E2D4A
TROU, TROU_D = (132, 114, 82), (92, 78, 54)           # khaki #786548
SHOE, SHOE_D = (84, 56, 40), (52, 34, 24)             # holínky
TIE, TIE_D = (226, 128, 20), (170, 90, 10)            # oranžová reflexní #D97706
BAG, BAG_D = (150, 104, 62), (100, 66, 40)

def limb(cv, a, b, w0, w1, col, cold, ol=1.5):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d, dx / d
    def poly(g):
        return [(a[0] + nx * (w0 / 2 + g), a[1] + ny * (w0 / 2 + g)), (b[0] + nx * (w1 / 2 + g), b[1] + ny * (w1 / 2 + g)),
                (b[0] - nx * (w1 / 2 + g), b[1] - ny * (w1 / 2 + g)), (a[0] - nx * (w0 / 2 + g), a[1] - ny * (w0 / 2 + g))]
    cv.poly(poly(ol), OL); cv.ell(a[0], a[1], w0 / 2 + ol, w0 / 2 + ol, OL); cv.ell(b[0], b[1], w1 / 2 + ol, w1 / 2 + ol, OL)
    cv.poly(poly(0), (col, cold), tex=.05); cv.ell(a[0], a[1], w0 / 2, w0 / 2, col); cv.ell(b[0], b[1], w1 / 2, w1 / 2, col)
    # stín na zadní straně, světlo vpředu (světlo zprava)
    cv.poly([(a[0] - nx * w0 / 2, a[1] - ny * w0 / 2), (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2), (b[0] - nx * w1 * .12, b[1] - ny * w1 * .12), (a[0] - nx * w0 * .12, a[1] - ny * w0 * .12)], cold, alpha=.5)

def ik(hip, foot, l1=31, l2=31, bend=1):
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]
    d = min(math.hypot(dx, dy), l1 + l2 - .01)
    a = math.atan2(dy, dx)
    c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    t = math.acos(max(-1, min(1, c)))
    ang = a - bend * t
    return (hip[0] + math.cos(ang) * l1, hip[1] + math.sin(ang) * l1), (hip[0] + math.cos(a) * d, hip[1] + math.sin(a) * d)

def shoe(cv, ank, ang, far):
    col, cold = (SHOE_D, (40, 24, 18)) if far else (SHOE, SHOE_D)
    ca, sa = math.cos(ang), math.sin(ang)
    def T(x, y): return (ank[0] + x * ca - y * sa, ank[1] + x * sa + y * ca)
    outline = [T(-6, -5), T(4, -6), T(10, -1), T(17, 2), T(17, 6), T(-7, 6)]
    cv.poly([(x + (1.4 if x > ank[0] else -1.4), y + (1.4 if y > ank[1] else -1.4)) for x, y in outline], OL)
    cv.poly(outline, (col, cold), tex=.05)
    cv.poly([T(-7, 4), T(17, 4), T(17, 7), T(-7, 7)], (46, 40, 40) if not far else (30, 26, 26))
    cv.poly([T(4, -5), T(9, -2), T(12, 0), T(6, -1)], (255, 255, 255), alpha=.25)
    cv.capsule(T(2, -3), T(7, -.5), .7, (220, 210, 190), alpha=.8 if not far else .4)

def leg_pose(phi, S=16, lift=9, ground=154):
    """phi 0..1 jedné nohy; vrací pozici kotníku a úhel chodidla."""
    if phi < .5:
        u = phi / .5
        x = S - 2 * S * u
        y = ground - 5
        ang = -.45 * max(0, (u - .62) / .38) ** 2
    else:
        u = (phi - .5) / .5
        x = -S + 2 * S * u
        y = ground - 5 - lift * math.sin(math.pi * u)
        ang = -.4 * math.cos(math.pi * u) * (1 - .3 * u) + .1 * u
    return (x, y), ang

def venda(phase, idle=False, breath=0.0, blink=False, tilt=0.0):
    cv = Cv(100, 160, 8, 2)
    phi = phase  # 0..1
    bob = 0 if idle else 2.6 * (1 - math.cos(4 * math.pi * phi)) / 2 - 1.2   # nejníže při dvojí oporě
    hip = (49, 88.5 + (0 if idle else 1.6 - 2.6 * abs(math.cos(2 * math.pi * phi))))
    lean = 0 if idle else .02
    sh = (hip[0] + math.sin(lean) * 38 + 1.0, hip[1] - 39 + (-.8 * breath if idle else 0))
    # pozice nohou (kotníky)
    def foot_for(p):
        if idle:
            return (50 + (5 if p else -6), 149), 0
        (dx, y), ang = leg_pose(p)
        return (49 + dx, y), ang
    farA, nearA = foot_for(0.5 if not idle else 1), foot_for(0.0 if not idle else 0)
    (fa, aa), (fn, an) = farA, nearA
    if not idle:
        fa, aa = leg_pose((phi + .5) % 1.0); fa = (49 + fa[0], fa[1])
        fn, an = leg_pose(phi % 1.0); fn = (49 + fn[0], fn[1])

    def draw_leg(hp, ank, ang, far):
        knee, ank2 = ik(hp, ank, 32, 31, bend=1)
        col, cold = (TROU_D, (60, 44, 32)) if far else (TROU, TROU_D)
        limb(cv, hp, knee, 15, 13, col, cold)
        mid = (knee[0] + (ank2[0] - knee[0]) * .42, knee[1] + (ank2[1] - knee[1]) * .42)
        limb(cv, knee, mid, 12.6, 12, col, cold)
        bc, bcd = ((SHOE_D, (36, 24, 18)) if far else (SHOE, SHOE_D))
        limb(cv, mid, (ank2[0], ank2[1]), 13.2, 12, bc, bcd)
        cv.capsule((mid[0] + 1, mid[1]), (ank2[0] + 1, ank2[1] - 4), 1.2, (255, 255, 255), alpha=.18)
        cv.rect(mid[0] - 8, mid[1] - 1, 16, 2.4, (36, 26, 20)) if False else None
        shoe(cv, (ank2[0] + 1, ank2[1] + 1), ang, far)
    def arm_angles(sign):
        if idle: return .08 * sign + (.03 * breath), .35
        t = -.62 * math.sin(2 * math.pi * phi) * sign
        return t, .25 + .55 * max(0, math.sin(2 * math.pi * phi + (0 if sign > 0 else math.pi)) * -1 * -1) * .6 + .1
    def draw_arm(sign, far):
        t, flex = arm_angles(sign)
        if not far:
            pass
        sc, scold = ((SHIRT_D, (150, 156, 158)) if far else (SHIRT, SHIRT_D))
        sk = SKIN_D if far else SKIN
        if far:
            el = (sh[0] + 21 * math.sin(t), sh[1] + 21 * math.cos(t))
            a2 = t + flex
            hd = (el[0] + 19 * math.sin(a2), el[1] + 19 * math.cos(a2))
        else:
            tgt = (sh[0] + 13, sh[1] + 27 + (0 if idle else .6 * math.sin(4 * math.pi * phi)))
            el, hd = ik((sh[0], sh[1] + 1), tgt, 21, 19, bend=-1)
        limb(cv, (sh[0], sh[1] + 1), el, 12.5, 11, sc, scold)
        cv.rect(el[0] - 6, el[1] - 2, 12, 1.4, (150, 160, 166), alpha=.6) if False else None
        limb(cv, el, (el[0] + (hd[0] - el[0]) * .84, el[1] + (hd[1] - el[1]) * .84), 11, 9.4, sc, scold)
        cv.capsule((el[0] + (hd[0] - el[0]) * .78, el[1] + (hd[1] - el[1]) * .78), (el[0] + (hd[0] - el[0]) * .8, el[1] + (hd[1] - el[1]) * .8), 5.4, (24, 50, 24), alpha=.6)
        limb(cv, (el[0] + (hd[0] - el[0]) * .8, el[1] + (hd[1] - el[1]) * .8), hd, 7.2, 6.6, sk, SKIN_D, ol=1.2)
        cv.ell(hd[0], hd[1] + 1.5, 5.4, 5.8, OL); cv.ell(hd[0], hd[1] + 1.5, 4.0, 4.4, sk)
        cv.ell(hd[0] + 1.4, hd[1] + 3.2, 1.8, 2.4, SKIN_D, alpha=.8)
        if not far:
            cv.ell(hd[0] + 1.5, hd[1] + 1.5, 5.4, 5.6, OL); cv.ell(hd[0] + 1.5, hd[1] + 1.5, 4.1, 4.3, sk)
            cv.ell(hd[0] + 3.6, hd[1] + 3.2, 1.8, 2.4, SKIN_D, alpha=.8)

    # --- zadní noha a ruka
    draw_leg((hip[0] - 1.5, hip[1]), fa, aa, True)
    draw_arm(-1, True)
    # --- tašku na zádech (zadní strana)
    sway = 0 if idle else math.sin(2 * math.pi * phi) * 1.6
    bx, by = sh[0] - 17 + sway, hip[1] - 14
    cv.poly([(bx - 1.6, by - 1.6), (bx + 17.6, by - 1.6), (bx + 17.6, by + 20), (bx - 1.6, by + 20)], OL)
    cv.poly([(bx, by), (bx + 16, by), (bx + 16, by + 18.4), (bx, by + 18.4)], (BAG, BAG_D), tex=.12)
    cv.poly([(bx, by), (bx + 16, by), (bx + 16, by + 7.4), (bx, by + 9)], BAG_D, alpha=.7); cv.ell(bx + 8, by + 8, 1.6, 1.6, (224, 190, 96))
    # --- trup
    tw0, tw1 = 35, 33
    top = sh[1] - 3
    torso = [(hip[0] - tw0 / 2 - 1, hip[1] + 2), (hip[0] + tw0 / 2 - 1, hip[1] + 2), (sh[0] + tw1 / 2 - 1 + math.sin(lean) * 4, top + 4), (sh[0] - tw1 / 2 + 1, top)]
    cv.poly([(x + (-1.6 if i in (0, 3) else 1.6), y + (-1.6 if i > 1 else 1.6)) for i, (x, y) in enumerate(torso)], OL)
    cv.poly(torso, (SHIRT, SHIRT_D), tex=.05)
    # vesta
    vt = [(torso[0][0] + 1, torso[0][1] - 1), (torso[1][0] - 1, torso[1][1] - 1), (torso[2][0] - 1.5, torso[2][1] + 7), (torso[3][0] + 1.5, torso[3][1] + 7)]
    cv.poly(vt, (VEST, VEST_D), tex=.08)
    cv.poly([(vt[0][0], vt[0][1]), (vt[0][0] + 9, vt[0][1]), (vt[3][0] + 8, vt[3][1]), (vt[3][0], vt[3][1])], (20, 28, 48), alpha=.45)
    cv.poly([(vt[1][0] - 6, vt[1][1]), (vt[1][0], vt[1][1]), (vt[2][0], vt[2][1]), (vt[2][0] - 5, vt[2][1])], (130, 160, 210), alpha=.25)
    for k in range(3): cv.ell(torso[1][0] - 5.5 - k * .6, hip[1] - 8 - k * 9, 1.4, 1.4, (214, 190, 120))
    # reflexní pruh a nášivka
    cv.poly([(vt[0][0] + .6, hip[1] - 17), (vt[1][0] - .6, hip[1] - 17), (vt[1][0] - .6, hip[1] - 13.4), (vt[0][0] + .6, hip[1] - 13.4)], (TIE, TIE_D))
    cv.poly([(vt[0][0] + .6, hip[1] - 12.4), (vt[1][0] - .6, hip[1] - 12.4), (vt[1][0] - .6, hip[1] - 11.4), (vt[0][0] + .6, hip[1] - 11.4)], (226, 232, 238), alpha=.85)
    cv.ell(sh[0] + 7, sh[1] + 12, 4.2, 4.6, OL); cv.ell(sh[0] + 7, sh[1] + 12, 3.2, 3.6, (178, 40, 50)); cv.ell(sh[0] + 7, sh[1] + 12, 1.4, 1.4, (240, 220, 140))
    # límec bundy
    cv.poly([(sh[0] - 6, top + 2), (sh[0] + 7, top + 2), (sh[0] + 3, top + 9), (sh[0] - 3, top + 9)], (SHIRT, SHIRT_D))
    # průkaz na šňůrce
    tsw = 0 if idle else math.sin(2 * math.pi * phi + 1) * 1.6
    tx = sh[0] + 2
    cv.capsule((tx - 4, top + 4), (tx + 1 + tsw * .4, top + 18), .9, (30, 30, 36)); cv.capsule((tx + 6, top + 4), (tx + 1 + tsw * .4, top + 18), .9, (30, 30, 36))
    cv.poly([(tx - 3 + tsw, top + 17), (tx + 4.4 + tsw, top + 17), (tx + 4.4 + tsw, top + 27), (tx - 3 + tsw, top + 27)], OL)
    cv.poly([(tx - 2 + tsw, top + 18), (tx + 3.4 + tsw, top + 18), (tx + 3.4 + tsw, top + 26), (tx - 2 + tsw, top + 26)], (240, 242, 244))
    cv.rect(tx - 1.4 + tsw, top + 19, 2.6, 3, (150, 120, 100)); cv.rect(tx - 1.4 + tsw, top + 23.4, 3.6, .8, (120, 130, 150))
    # pásek, kalhoty nahoře
    cv.rect(hip[0] - tw0 / 2 - .6, hip[1] - 3, tw0 + .8, 7, (52, 40, 30)); cv.rect(hip[0] - 3, hip[1] - 2.4, 6, 5.6, (196, 168, 96))
    # popruh tašky přes hruď
    cv.capsule((sh[0] - 12 + sway * .3, sh[1] + 2), (hip[0] + 11, hip[1] - 14), 2.6, (96, 64, 38)); cv.capsule((sh[0] - 12 + sway * .3, sh[1] + 2), (hip[0] + 11, hip[1] - 14), 1.5, (150, 104, 62))
    # --- přední noha
    draw_leg((hip[0] + 2, hip[1]), fn, an, False)
    # --- krk a hlava
    hy = sh[1] - 21 + (0 if idle else .8 * math.cos(4 * math.pi * phi)) - (.6 * breath if idle else 0)
    hx = sh[0] + 1.5 + math.sin(lean) * 3 + tilt
    cv.poly([(hx - 5, hy + 12), (hx + 5, hy + 12), (hx + 5.4, sh[1] - 1), (hx - 4.6, sh[1] - 1)], OL)
    cv.poly([(hx - 4, hy + 12), (hx + 4, hy + 12), (hx + 4.4, sh[1] - 1), (hx - 3.6, sh[1] - 1)], (SKIN_D, (190, 138, 100)))
    cv.ell(hx, hy, 17.6, 18.6, OL)
    cv.ell(hx, hy, 16.2, 17.2, (SKIN, SKIN), tex=.04)
    cv.ell(hx - 4, hy + 5, 14, 12, SKIN_D, alpha=.35)
    cv.ell(hx + 8, hy - 3, 6, 10, (255, 236, 210), alpha=.2)
    # ucho
    cv.ell(hx - 6, hy + 2, 4.4, 5.4, OL); cv.ell(hx - 6, hy + 2, 3.2, 4.2, SKIN_D); cv.ell(hx - 6, hy + 2.4, 1.4, 2.4, (190, 120, 96))
    # šedivé vlasy za uchem
    cv.poly([(hx - 19, hy + 5), (hx - 18, hy - 8), (hx - 10, hy - 12), (hx - 8, hy + 4), (hx - 12, hy + 9)], OL)
    cv.poly([(hx - 18, hy + 4), (hx - 17, hy - 7), (hx - 10.4, hy - 10.6), (hx - 9, hy + 3), (hx - 12, hy + 7.6)], (HAIR, HAIR_D), tex=.1)
    cv.poly([(hx - 9, hy - 2), (hx - 6, hy - 5), (hx - 5, hy + 6), (hx - 8, hy + 7)], HAIR_D, alpha=.8)
    # obočí
    cv.capsule((hx + 3, hy - 7.4), (hx + 12.6, hy - 6.4), 2.0, (84, 72, 62))
    # brýle
    ex = hx + 9
    if blink:
        cv.capsule((hx + 5.6, hy - 1.0), (hx + 12.4, hy - .4), 1.3, (50, 36, 30))
    else:
        cv.ell(ex, hy - 1.0, 4.0, 4.4, OL); cv.ell(ex, hy - 1.0, 3.2, 3.6, (255, 255, 255)); cv.ell(ex + 1.3, hy - .8, 2.0, 2.4, (70, 96, 70)); cv.ell(ex + 1.7, hy - .8, 1.0, 1.3, (18, 18, 24)); cv.ell(ex + .8, hy - 2.4, .7, .7, (255, 255, 255))
        # obroučky (obrys)
    for g, col in ((1.0, OL),):
        cv.capsule((ex - 6.4, hy - 4.8), (ex + 6.6, hy - 4.8), 1.2, (34, 30, 34)); cv.capsule((ex - 6.4, hy + 3.2), (ex + 6.6, hy + 3.2), 1.2, (34, 30, 34))
        cv.capsule((ex - 6.4, hy - 4.8), (ex - 6.4, hy + 3.2), 1.2, (34, 30, 34)); cv.capsule((ex + 6.6, hy - 4.8), (ex + 6.6, hy + 3.2), 1.2, (34, 30, 34))
    cv.capsule((ex - 6.4, hy - 3), (hx - 8, hy - 1.4), 1.0, (34, 30, 34))          # stranice k uchu
    cv.poly([(ex - 6, hy - 4.4), (ex - 1, hy - 4.4), (ex - 4, hy + 2.6), (ex - 6, hy + 2.6)], (255, 255, 255), alpha=.28)
    # nos, knír, ústa
    cv.poly([(hx + 15.2, hy + 1), (hx + 21.4, hy + 6.4), (hx + 16, hy + 8)], OL); cv.poly([(hx + 15.0, hy + 1.8), (hx + 19.8, hy + 6), (hx + 15.6, hy + 7)], (SKIN, SKIN_D))
    cv.poly([(hx + 7, hy + 8.4), (hx + 20, hy + 7.4), (hx + 22, hy + 10.4), (hx + 14, hy + 11.8), (hx + 8, hy + 11.2)], OL)
    cv.poly([(hx + 8, hy + 8.8), (hx + 19.4, hy + 8), (hx + 20.6, hy + 10), (hx + 14, hy + 11), (hx + 9, hy + 10.4)], ((92, 78, 70), (60, 48, 42)), tex=.12)
    cv.capsule((hx + 10, hy + 14), (hx + 17, hy + 13.2), 1.1, (150, 80, 76))
    cv.ell(hx + 5, hy + 8, 3.6, 2.4, (230, 140, 130), alpha=.3)
    # čepice (zelená, kšilt doprava)
    cap = [(hx - 19.4, hy - 4), (hx - 18, hy - 15), (hx - 10, hy - 23), (hx + 2, hy - 26), (hx + 13, hy - 23), (hx + 18, hy - 14), (hx + 19.4, hy - 6.6), (hx - 2, hy - 8.6), (hx - 12, hy - 7)]
    cv.poly([(x + (x - hx) * .05, y + (y - hy) * .05) for x, y in cap], OL)
    cv.poly(cap, ((70, 120, 60), (40, 84, 38)), tex=.1)
    cv.poly([(hx + 2, hy - 26), (hx + 13, hy - 23), (hx + 18, hy - 14), (hx + 8, hy - 20)], (120, 170, 100), alpha=.55)
    cv.poly([(hx + 14, hy - 8.4), (hx + 28, hy - 4.6), (hx + 28.4, hy - 2.4), (hx + 14, hy - 5)], OL)
    cv.poly([(hx + 14.6, hy - 8), (hx + 27, hy - 4.8), (hx + 27, hy - 3.4), (hx + 14.6, hy - 5.8)], ((54, 100, 48), (30, 66, 30)))
    cv.ell(hx + 5, hy - 15, 4.2, 4.2, OL); cv.ell(hx + 5, hy - 15, 3.2, 3.2, (226, 232, 238)); cv.ell(hx + 5, hy - 15, 1.4, 1.4, (178, 40, 50))
    cv.rect(hx - 19, hy - 8.2, 38.6, 2.2, (30, 70, 30), alpha=.5)
    # podložka s papíry u břicha (před trupem, pod rukou)
    bx_, by_ = sh[0] + 5, sh[1] + 12
    cv.poly([(bx_ - 1.5, by_ - 1.5), (bx_ + 15.5, by_ - 1.5), (bx_ + 15.5, by_ + 27), (bx_ - 1.5, by_ + 27)], OL)
    cv.poly([(bx_, by_), (bx_ + 14, by_), (bx_ + 14, by_ + 25.5), (bx_, by_ + 25.5)], ((150, 108, 70), (110, 76, 46)), tex=.12)
    cv.poly([(bx_ + 1.6, by_ + 3), (bx_ + 12.4, by_ + 3), (bx_ + 12.4, by_ + 24), (bx_ + 1.6, by_ + 24)], ((250, 250, 244), (222, 224, 220)))
    for k in range(5): cv.capsule((bx_ + 3, by_ + 7 + k * 3.4), (bx_ + 11 - (k % 2) * 3, by_ + 7 + k * 3.4), .45, (90, 100, 120), alpha=.85)
    cv.rect(bx_ + 4.4, by_ - 2.2, 5.2, 4.2, (150, 154, 160)); cv.rect(bx_ + 5.4, by_ - 2.6, 3.2, 1.4, (90, 94, 100))
    # přední ruka
    draw_arm(1, False)
    return cv

def shadow_tex():
    c = Cv(100, 30, 4, 2)
    c.soft(50, 15, 36, 8, (0, 0, 0), 5, .55)
    c.save(OUT + "shadow.png")

if __name__ == "__main__":
    for i in range(8):
        venda(i / 8).save(OUT + f"venda_walk_{i}.png")
    venda(0, idle=True, breath=0).save(OUT + "venda_idle.png")
    venda(0, idle=True, breath=1, tilt=.5).save(OUT + "venda_idle2.png")
    venda(0, idle=True, breath=.5, blink=True).save(OUT + "venda_idle3.png")
    print("ok")
