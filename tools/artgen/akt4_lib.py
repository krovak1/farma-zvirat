"""Společná knihovna pro grafiku Aktu IV (krajina, cesty, stromy, mlýn, kaple)."""
import math, random
from common import *
from dvorek import ridge, fence
from stodola import planks

W, H = 960, 470
OUT = "../../art_raw/"

# ------------------------------------------------------------------ obloha, kopce, země
def sky(c, h=340, warm=0.0, sun=(800, 90)):
    c.rect(0, 0, W, h, ((64, 140, 220), (196, 228, 246)))
    c.glow(sun[0], sun[1], 300, (255, 238, 186), .7 + warm, 1.7)
    c.glow(sun[0], sun[1], 70, (255, 252, 230), .9, 1.0)
    rnd = random.Random(6)
    for cx, cy, s in ((110, 70, 1.1), (360, 46, .8), (560, 100, 1.2), (900, 120, .7), (700, 40, .8)):
        for i in range(9):
            dx = (i - 4) * 18 * s + rnd.uniform(-8, 8); yy = cy - abs(i - 4) * 2 * s + rnd.uniform(-6, 6) * s
            c.soft(cx + dx, yy + 6 * s, rnd.uniform(26, 44) * s, rnd.uniform(10, 18) * s, (190, 210, 238), 5, .5)
        for i in range(9):
            dx = (i - 4) * 18 * s + rnd.uniform(-6, 6); yy = cy - abs(i - 4) * 2.4 * s + rnd.uniform(-6, 3) * s
            c.soft(cx + dx, yy, rnd.uniform(22, 38) * s, rnd.uniform(10, 17) * s, (255, 255, 255), 4, .85)

def hills(c, seed=1, base=300, trees=True, skip=()):
    ridge(c, base - 12, 38, seed, (150, 190, 176), (176, 208, 190), wl=(300, 140, 70), tex=.03, bottom=base + 40)
    ridge(c, base - 4, 30, seed + 1, (116, 168, 120), (98, 150, 104), wl=(340, 160, 80), tex=.04, bottom=base + 40)
    ridge(c, base + 6, 18, seed + 2, (96, 150, 98), (88, 138, 90), wl=(240, 110, 60), tex=.04, bottom=base + 40)
    if trees:
        rnd = random.Random(seed + 7)
        for i in range(60):
            x = rnd.uniform(-10, W)
            if any(a < x < b for a, b in skip): continue
            r = rnd.uniform(8, 17)
            foliage(c, x, base + 4 - r * .5, r, r * .8, 14, i + 100, (44, 96, 60), (92, 146, 84), bsize=(3, 6))

def ground(c, y0=312, seed=3, patches=True):
    c.rect(-10, y0, W + 20, H - y0 + 10, ((124, 170, 88), (72, 124, 52)), tex=.14)
    rnd = random.Random(seed)
    if patches:
        for i in range(40):
            c.soft(rnd.uniform(0, W), rnd.uniform(y0 + 14, 465), rnd.uniform(40, 120), rnd.uniform(8, 22), rnd.choice([(150, 196, 96), (66, 112, 48), (108, 156, 70)]), 8, .35)
    tufts(c, 300, 0, W, y0 + 4, 420, seed + 2, [(66, 116, 46), (88, 140, 58), (110, 162, 70), (54, 100, 40)], h=(4, 9))

def vineyard(c, x0, x1, ytop, ybot, seed, cols=(104, 152, 70)):
    """Vinice na svahu: řady keřů sbíhající do perspektivy."""
    rnd = random.Random(seed)
    c.poly([(x0, ybot), (x0 + (x1 - x0) * .12, ytop), (x1 - (x1 - x0) * .1, ytop + 4), (x1, ybot)], ((118, 164, 80), (82, 128, 56)), tex=.08)
    n = 22
    for i in range(n + 1):
        t = i / n
        xa = x0 + (x1 - x0) * (.12 + .78 * t); xb = x0 + (x1 - x0) * t
        c.capsule((xa, ytop + 3), (xb, ybot), 2.6, (50, 86, 36), alpha=.9)
        for k in range(14):
            u = .05 + k * .07
            x = xa + (xb - xa) * u; y = ytop + 3 + (ybot - ytop - 3) * u
            r = 2.2 + 4.6 * u
            foliage(c, x, y, r * 1.3, r, 5, i * 20 + k, (52, 100, 40), (122, 170, 66), bsize=(1.8 + u * 2, 3.4 + u * 3))
        for k in range(0, 14, 3):
            u = .1 + k * .07
            x = xa + (xb - xa) * u; y = ytop + 3 + (ybot - ytop - 3) * u
            c.ell(x + 1, y + 1, 1.1 + u, 1.1 + u, (96, 52, 120), alpha=.8)

# ------------------------------------------------------------------ cesta
def _catmull(pts, n=14):
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            t = j / n
            f = lambda a, b, c_, d: .5 * ((2 * b) + (-a + c_) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (-a + 3 * b - 3 * c_ + d) * t ** 3)
            out.append(tuple(f(p0[k], p1[k], p2[k], p3[k]) for k in range(len(p1))))
    out.append(tuple(pts[-1]))
    return out

def road(c, pts, seed=1, base=((204, 174, 122), (168, 136, 92))):
    """pts = [(x, y, půlšířka), ...] od horizontu k divákovi (nebo naopak). Kreslí hliněnou cestu s koleji a okraji."""
    rnd = random.Random(seed)
    s = _catmull(pts)
    L, R = [], []
    for i, p in enumerate(s):
        a = s[max(i - 1, 0)]; b = s[min(i + 1, len(s) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        L.append((p[0] + nx * p[2], p[1] + ny * p[2] * .55)); R.append((p[0] - nx * p[2], p[1] - ny * p[2] * .55))
    def grow(g):
        cx = sum(x for x, y in L + R) / len(L + R)
        return [(x + (g if x > cx else -g) * .0, y) for x, y in L + R[::-1]]
    poly = L + R[::-1]
    # stín / okraj
    c.shadow(poly, 0, 2, 2.2, .35, (60, 44, 24))
    c.poly(poly, (150, 122, 80), alpha=1)
    inner = []
    for i, p in enumerate(s):
        pass
    c.poly(poly, base, tex=.2)
    # světlý okraj shora, tmavší spodní
    for side in (L, R):
        for a, b in zip(side, side[1:]):
            c.capsule(a, b, 1.6, (232, 208, 160), alpha=.55)
    # koleje
    for off in (-.45, .45):
        pts2 = []
        for i, p in enumerate(s):
            a = s[max(i - 1, 0)]; b = s[min(i + 1, len(s) - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
            pts2.append((p[0] + (-dy / d) * p[2] * off, p[1] + (dx / d) * p[2] * off * .55))
        for a, b, p in zip(pts2, pts2[1:], s):
            c.capsule(a, b, max(.8, p[2] * .14), (130, 100, 66), alpha=.42)
            c.capsule((a[0] + 1, a[1] - 1), (b[0] + 1, b[1] - 1), max(.5, p[2] * .06), (226, 200, 150), alpha=.35)
    # kamínky a stébla
    for p in s[::2]:
        for _ in range(4):
            x = p[0] + rnd.uniform(-p[2], p[2]) * .9; y = p[1] + rnd.uniform(-p[2], p[2]) * .45
            r = rnd.uniform(.8, 2.6) * (p[2] / 40 + .4)
            c.ell(x, y, r, r * .6, shade((170, 150, 120), rnd.uniform(.7, 1.2)), alpha=.85)
    for a in L[::3] + R[::3]:
        tufts(c, 3, a[0] - 4, a[0] + 4, a[1] - 3, a[1] + 3, int(a[0] * 7 + a[1]), [(70, 120, 50), (96, 150, 62), (54, 100, 40)], h=(3, 8))
    return s

# ------------------------------------------------------------------ strom
def tree(c, x, by, s=1.0, seed=1, light=(150, 200, 82), dark=(28, 76, 40)):
    c.shadow([(x - 16 * s, by - 2), (x + 16 * s, by - 2), (x + 40 * s, by + 10 * s), (x - 14 * s, by + 10 * s)], -22 * s, 2, 7 * s, .32, (30, 50, 20))
    tw = 11 * s
    c.poly([(x - tw, by + 2), (x - tw * .5, by - 36 * s), (x - 7 * s, by - 90 * s), (x + 7 * s, by - 90 * s), (x + tw * .5, by - 36 * s), (x + tw, by + 2), (x + tw * .4, by - 3 * s), (x - tw * .3, by + 3 * s)],
           ((124, 92, 62), (82, 58, 38)), tex=.28)
    for i in range(9):
        xx = x - 6 * s + i * 1.5 * s
        c.capsule((xx, by - 84 * s + (i % 3) * 5 * s), (xx + (i % 2) - .5, by - 4 * s), .8 * s, (56, 40, 28), alpha=.55)
    c.rect(x + 2 * s, by - 88 * s, 4 * s, 82 * s, (206, 176, 136), alpha=.18)
    c.capsule((x - 5 * s, by - 88 * s), (x - 38 * s, by - 132 * s), 7 * s, (96, 70, 48), tex=.25)
    c.capsule((x + 5 * s, by - 88 * s), (x + 40 * s, by - 134 * s), 7 * s, (96, 70, 48), tex=.25)
    cy = by - 150 * s
    foliage(c, x, cy, 84 * s, 66 * s, int(360 * s) + 60, seed, dark, light, bsize=(6 * s + 1, 12 * s + 2))
    foliage(c, x - 44 * s, cy + 18 * s, 44 * s, 38 * s, int(110 * s) + 30, seed + 1, (30, 82, 44), (138, 190, 78), bsize=(5 * s + 1, 10 * s + 1))
    foliage(c, x + 46 * s, cy + 16 * s, 46 * s, 40 * s, int(110 * s) + 30, seed + 2, (30, 82, 44), (146, 196, 80), bsize=(5 * s + 1, 10 * s + 1))
    foliage(c, x + 2 * s, cy - 26 * s, 54 * s, 38 * s, int(120 * s) + 30, seed + 3, (36, 92, 48), (176, 214, 96), bsize=(4 * s + 1, 9 * s + 1))
    rnd = random.Random(seed)
    for _ in range(int(50 * s) + 10):
        a = rnd.uniform(0, 6.28); r = rnd.random() ** .5
        xx, yy = x + math.cos(a) * 70 * s * r, cy - 6 * s + math.sin(a) * 52 * s * r
        if xx > x - 10 * s:
            c.ell(xx, yy, rnd.uniform(1.4, 2.6) * s + .4, rnd.uniform(1, 1.9) * s + .3, (232, 240, 150), alpha=.7)

# ------------------------------------------------------------------ chalupa/kaple
def arch_window(c, x, y, w, h, glow=False):
    c.shadow([(x - 3, y - 3), (x + w + 3, y - 3), (x + w + 3, y + h + 3), (x - 3, y + h + 3)], 3, 3, 2, .35, (60, 45, 30))
    pts = [(x - 4, y + h + 4), (x - 4, y + w / 2)] + [(x + w / 2 + math.cos(math.pi - a * math.pi / 12) * (w / 2 + 4), y + w / 2 - math.sin(a * math.pi / 12) * (w / 2 + 4)) for a in range(13)] + [(x + w + 4, y + h + 4)]
    c.poly(pts, (236, 228, 208))
    pts = [(x, y + h), (x, y + w / 2)] + [(x + w / 2 + math.cos(math.pi - a * math.pi / 12) * w / 2, y + w / 2 - math.sin(a * math.pi / 12) * w / 2) for a in range(13)] + [(x + w, y + h)]
    c.poly(pts, ((44, 76, 120), (108, 150, 190)) if not glow else ((255, 200, 110), (255, 236, 170)))
    c.poly([(x + 2, y + h), (x + w * .4, y + 4), (x + w * .62, y + 4), (x + 10, y + h)], (255, 255, 255), alpha=.2)
    c.rect(x + w / 2 - 1.2, y + 2, 2.4, h - 2, (236, 228, 208)); c.rect(x, y + h * .5, w, 2.4, (236, 228, 208))
    c.rect(x - 6, y + h + 3, w + 12, 4, (190, 182, 164)); c.rect(x - 6, y + h + 3, w + 12, 1.2, (240, 234, 216))

def chapel(c, cx, by, s=1.0, seed=3):
    """Kaplička: cx = střed, by = základna. Šířka ~ 260*s."""
    w, h = 250 * s, 150 * s
    x0 = cx - w / 2
    c.shadow([(x0, by - 4), (x0 + w, by - 4), (x0 + w + 20 * s, by + 8 * s), (x0 + 6 * s, by + 8 * s)], -14 * s, 2, 6 * s, .38, (30, 50, 20))
    c.rect(x0, by - h, w, h, ((240, 232, 210), (214, 202, 176)), tex=.07)
    rnd = random.Random(seed)
    for _ in range(12):
        c.soft(rnd.uniform(x0 + 10, x0 + w - 10), rnd.uniform(by - h + 20 * s, by - 20 * s), rnd.uniform(14, 34) * s, rnd.uniform(6, 14) * s, (170, 150, 118), 5, .17)
    c.rect(x0, by - h, 12 * s, h, (150, 136, 112), alpha=.28); c.rect(x0 + w - 8 * s, by - h, 8 * s, h, (255, 250, 230), alpha=.18)
    # sokl z kamene
    c.rect(x0, by - 22 * s, w, 22 * s, ((150, 144, 132), (108, 102, 94)), tex=.2)
    for r_ in range(2):
        for i in range(int(w / (22 * s)) + 1):
            xx = x0 + i * 22 * s + (r_ % 2) * 11 * s
            c.rect(xx, by - 22 * s + r_ * 11 * s, 21 * s, 1.2, (70, 66, 62), alpha=.6)
            c.rect(xx, by - 22 * s, 1.2, 22 * s, (70, 66, 62), alpha=.35)
    # střecha
    c.shadow([(x0 - 14 * s, by - h), (x0 + w + 14 * s, by - h), (x0 + w, by - h + 6), (x0, by - h + 6)], 0, 10 * s, 5 * s, .5, (50, 35, 20))
    roof(c, x0 - 18 * s, x0 + w + 18 * s, x0 + 56 * s, x0 + w - 56 * s, by - h + 4, by - h - 100 * s, 11, (176, 72, 50), seed=seed, tw=int(9 * s) + 3)
    c.rect(x0 - 18 * s, by - h + 1, w + 36 * s, 5 * s, (112, 60, 44))
    # věžička
    tx = cx - 22 * s
    c.rect(tx, by - h - 160 * s, 44 * s, 70 * s, ((242, 234, 212), (212, 200, 176)), tex=.06)
    c.rect(tx + 34 * s, by - h - 160 * s, 10 * s, 70 * s, (255, 250, 230), alpha=.2)
    c.ell(tx + 22 * s, by - h - 128 * s, 11 * s, 14 * s, (46, 36, 32))
    for j in range(5): c.rect(tx + 12 * s, by - h - 138 * s + j * 5 * s, 20 * s, 1.6 * s, (110, 80, 54))
    roof(c, tx - 5 * s, tx + 49 * s, tx + 20 * s, tx + 24 * s, by - h - 160 * s, by - h - 198 * s, 6, (150, 58, 44), seed=seed + 1, tw=int(7 * s) + 2)
    c.rect(cx - 1.5 * s, by - h - 232 * s, 3 * s, 36 * s, (52, 44, 40)); c.rect(cx - 9 * s, by - h - 220 * s, 18 * s, 3 * s, (52, 44, 40))
    # okna, dveře
    for wx in (x0 + 34 * s, x0 + w - 60 * s):
        arch_window(c, wx, by - 118 * s, 26 * s, 54 * s)
    dw, dh = 60 * s, 100 * s
    dx = cx - dw / 2
    c.shadow([(dx - 8, by - dh - 8), (dx + dw + 8, by - dh - 8), (dx + dw + 8, by), (dx - 8, by)], 4, 3, 3, .4, (50, 40, 30))
    pts = [(dx - 6 * s, by - 20 * s), (dx - 6 * s, by - dh + 24 * s)] + [(cx + math.cos(math.pi - a * math.pi / 14) * (dw / 2 + 6 * s), by - dh + 24 * s - math.sin(a * math.pi / 14) * (dw / 2 + 6 * s)) for a in range(15)] + [(dx + dw + 6 * s, by - 20 * s)]
    c.poly(pts, (150, 140, 124), tex=.15)
    pts = [(dx, by - 20 * s), (dx, by - dh + 24 * s)] + [(cx + math.cos(math.pi - a * math.pi / 14) * dw / 2, by - dh + 24 * s - math.sin(a * math.pi / 14) * dw / 2) for a in range(15)] + [(dx + dw, by - 20 * s)]
    c.poly(pts, ((128, 84, 48), (88, 56, 30)), tex=.22)
    for i in range(1, 6):
        c.rect(dx + i * dw / 6 - .5, by - dh + 12 * s, 1.1, dh - 30 * s, (52, 32, 18), alpha=.8)
    c.rect(cx - .8, by - dh + 12 * s, 1.6, dh - 30 * s, (30, 20, 12))
    for yy in (by - dh + 32 * s, by - 44 * s):
        c.rect(dx, yy, dw, 4 * s, (38, 34, 34)); c.ell(dx + 5 * s, yy + 2 * s, 3 * s, 3 * s, (38, 34, 34)); c.ell(dx + dw - 5 * s, yy + 2 * s, 3 * s, 3 * s, (38, 34, 34))
    c.ell(cx + 10 * s, by - 56 * s, 3.4 * s, 3.4 * s, (20, 18, 18)); c.ell(cx + 9.4 * s, by - 56.6 * s, 2.2 * s, 2.2 * s, (214, 172, 84))
    # schody
    for i in range(3):
        c.poly([(dx - (14 + i * 8) * s, by + (3 + i * 6) * s), (dx + dw + (14 + i * 8) * s, by + (3 + i * 6) * s), (dx + dw + (14 + i * 8) * s, by + (9 + i * 6) * s), (dx - (14 + i * 8) * s, by + (9 + i * 6) * s)],
               ((196, 190, 176), (146, 140, 128)), tex=.2)
        c.rect(dx - (14 + i * 8) * s, by + (3 + i * 6) * s, dw + (28 + i * 16) * s, 1.4, (242, 238, 224), alpha=.8)

# ------------------------------------------------------------------ mlýn
def windmill(c, cx, by, s=1.0, ang=.35, seed=2):
    """Zděný větrný mlýn s dřevěnou střechou a lopatkami. Výška věže ~ 200*s."""
    bw0, bw1, th = 96 * s, 62 * s, 210 * s
    c.shadow([(cx - bw0 / 2, by), (cx + bw0 / 2, by), (cx + bw0 / 2 + 70 * s, by + 16 * s), (cx - bw0 / 3, by + 16 * s)], -30 * s, 2, 8 * s, .38, (30, 50, 20))
    top = by - th
    body = [(cx - bw0 / 2, by), (cx + bw0 / 2, by), (cx + bw1 / 2, top), (cx - bw1 / 2, top)]
    c.poly(body, ((242, 236, 220), (204, 194, 172)), tex=.07)
    # stínování – válec: tmavá levá, světlá pravá strana
    c.poly([(cx - bw0 / 2, by), (cx - bw0 / 2 + 26 * s, by), (cx - bw1 / 2 + 16 * s, top), (cx - bw1 / 2, top)], (96, 80, 66), alpha=.3)
    c.poly([(cx + bw0 / 2 - 14 * s, by), (cx + bw0 / 2, by), (cx + bw1 / 2, top), (cx + bw1 / 2 - 9 * s, top)], (255, 250, 232), alpha=.3)
    rnd = random.Random(seed)
    # kamenný sokl
    sb = 46 * s
    c.poly([(cx - bw0 / 2, by), (cx + bw0 / 2, by), (cx + bw0 / 2 - 5 * s, by - sb), (cx - bw0 / 2 + 5 * s, by - sb)], ((158, 152, 140), (112, 106, 98)), tex=.22)
    for r_ in range(4):
        for i in range(6):
            xx = cx - bw0 / 2 + 4 * s + i * 17 * s + (r_ % 2) * 8 * s
            c.rect(xx, by - sb + r_ * sb / 4, 16 * s, 1.1, (70, 66, 62), alpha=.6)
            c.rect(xx, by - sb + r_ * sb / 4, 1.1, sb / 4, (70, 66, 62), alpha=.4)
    # omítka – praskliny
    for _ in range(10):
        c.soft(cx + rnd.uniform(-bw1 / 2, bw1 / 2), rnd.uniform(top + 20 * s, by - sb - 10 * s), rnd.uniform(8, 18) * s, rnd.uniform(5, 12) * s, (170, 150, 120), 4, .16)
    # trámy (hrázděná galerie)
    gy = top + 50 * s
    c.rect(cx - (bw1 / 2 + 20 * s), gy, bw1 + 40 * s, 6 * s, ((130, 94, 62), (90, 62, 40)), tex=.2)
    c.shadow([(cx - (bw1 / 2 + 20 * s), gy + 6 * s), (cx + (bw1 / 2 + 20 * s), gy + 6 * s), (cx + bw1 / 2, gy + 20 * s), (cx - bw1 / 2, gy + 20 * s)], 0, 4, 3, .3, (50, 36, 24))
    for i in range(7):
        xx = cx - (bw1 / 2 + 18 * s) + i * (bw1 + 36 * s) / 6
        c.rect(xx - 1.2 * s, gy - 14 * s, 2.4 * s, 14 * s, (100, 70, 46))
    c.rect(cx - (bw1 / 2 + 20 * s), gy - 15 * s, bw1 + 40 * s, 2.4 * s, (110, 76, 50))
    # střecha (kuželová, šindel)
    rx = bw1 / 2 + 14 * s
    ty = top - 4 * s
    c.shadow([(cx - rx, ty), (cx + rx, ty), (cx, ty - 74 * s)], 0, 8 * s, 4 * s, .4, (40, 30, 20))
    c.poly([(cx - rx, ty), (cx + rx, ty), (cx, ty - 74 * s)], ((120, 68, 46), (86, 48, 34)), tex=.15)
    for r_ in range(1, 9):
        t = r_ / 9
        yy = ty - 74 * s * t; hw = rx * (1 - t)
        c.rect(cx - hw, yy, 2 * hw, 1.3 * s, (60, 34, 24), alpha=.55)
        for i in range(int(hw / (5 * s))):
            c.rect(cx - hw + i * 10 * s + (r_ % 2) * 5 * s, yy, 1, 7 * s, (60, 34, 24), alpha=.3)
    c.poly([(cx + rx * .35, ty), (cx + rx, ty), (cx, ty - 74 * s)], (255, 224, 190), alpha=.14)
    c.rect(cx - 1.4 * s, ty - 86 * s, 2.8 * s, 14 * s, (60, 48, 40))
    # okno + dveře
    c.ell(cx, top + 86 * s, 9 * s, 13 * s, (232, 226, 208)); c.ell(cx, top + 86 * s, 6.4 * s, 10 * s, (46, 70, 96)); c.rect(cx - 1, top + 76 * s, 2, 20 * s, (232, 226, 208))
    c.rect(cx - 8 * s, top + 100 * s, 5 * s, 22 * s, (72, 112, 80)); c.rect(cx + 3 * s, top + 100 * s, 5 * s, 22 * s, (72, 112, 80))
    dw, dh = 34 * s, 56 * s
    c.poly([(cx - dw / 2 - 3 * s, by - sb * .2), (cx - dw / 2 - 3 * s, by - dh + 8 * s), (cx, by - dh - 6 * s), (cx + dw / 2 + 3 * s, by - dh + 8 * s), (cx + dw / 2 + 3 * s, by - sb * .2)], (176, 170, 156), tex=.2)
    c.poly([(cx - dw / 2, by - sb * .2), (cx - dw / 2, by - dh + 8 * s), (cx, by - dh - 2 * s), (cx + dw / 2, by - dh + 8 * s), (cx + dw / 2, by - sb * .2)], ((124, 82, 48), (86, 56, 32)), tex=.2)
    for i in range(1, 4): c.rect(cx - dw / 2 + i * dw / 4 - .4, by - dh + 4 * s, .9, dh - 12 * s, (50, 30, 16), alpha=.8)
    c.rect(cx - dw / 2, by - dh * .55, dw, 3 * s, (38, 34, 34)); c.ell(cx + dw * .3, by - dh * .38, 2.2 * s, 2.2 * s, (214, 172, 84))
    # lopatky
    hx, hy = cx, top + 10 * s
    sl = 150 * s
    for k in range(4):
        a = ang + k * math.pi / 2
        ex, ey = hx + math.cos(a) * sl, hy + math.sin(a) * sl
        nx, ny = -math.sin(a), math.cos(a)
        c.capsule((hx, hy), (ex, ey), 3.4 * s, (84, 58, 38))
        # rám lopatky
        q = [(hx + math.cos(a) * 24 * s, hy + math.sin(a) * 24 * s), (ex, ey), (ex + nx * 40 * s, ey + ny * 40 * s), (hx + math.cos(a) * 24 * s + nx * 36 * s, hy + math.sin(a) * 24 * s + ny * 36 * s)]
        c.poly(q, (236, 226, 196), alpha=.88)
        for j in range(1, 9):
            u = j / 9
            p0 = (hx + math.cos(a) * (24 + (sl / s - 24) * u) * s, hy + math.sin(a) * (24 + (sl / s - 24) * u) * s)
            c.capsule(p0, (p0[0] + nx * (36 + 4 * u) * s, p0[1] + ny * (36 + 4 * u) * s), .9 * s, (120, 88, 60), alpha=.75)
        c.capsule(q[3], q[2], 1.4 * s, (96, 66, 42)); c.capsule(q[0], q[3], 1.2 * s, (96, 66, 42))
    c.ell(hx, hy, 8 * s, 8 * s, (56, 40, 28)); c.ell(hx - 1.6 * s, hy - 1.6 * s, 3 * s, 3 * s, (150, 120, 90))

def crate(c, x, y, w, h, seed=1, label="HOTEL"):
    """Přepravka s cedulí HOTEL (x,y = levý horní roh)."""
    c.shadow([(x, y + h), (x + w, y + h), (x + w + 10, y + h + 5), (x + 2, y + h + 5)], -4, 1, 2.4, .4, (20, 30, 15))
    planks(c, x, y, w, h, (176, 136, 90), seed, pw=9)
    c.rect(x, y, w, 4, (110, 78, 50)); c.rect(x, y + h - 4, w, 4, (110, 78, 50))
    c.rect(x + 3, y + h * .3, w - 6, h * .38, (240, 232, 204)); c.text(x + 6, y + h * .3 + 1, label, max(7, w * .15), (162, 32, 32))
    c.rect(x + 3, y + h * .3, w - 6, 1.2, (255, 252, 236), alpha=.7)
