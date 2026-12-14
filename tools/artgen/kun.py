"""Zdeněk – tahací kůň (překreslený: plynulé křivky, kloubové nohy, chomout, postroj)."""
import math
from common import *
from sprites import OL, OUT
from icons import opoly

def spline(pts, closed=True, n=8):
    P = pts + pts[:3] if closed else [pts[0]] + pts + [pts[-1]]
    out = []
    rng = range(len(pts)) if closed else range(len(P) - 3)
    for i in rng:
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3] if i + 3 < len(P) else P[-1]
        if closed: p0 = pts[(i - 1) % len(pts)] if i == 0 else p0
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out

COAT = ((176, 112, 62), (128, 76, 40))
COAT_D = ((130, 82, 46), (92, 56, 32))
MANE = (44, 30, 26)
HOOF = (58, 46, 42)

def leg(cv, x, kind, far, lift=0, gy=124):
    c = COAT_D if far else COAT
    if kind == "front":
        pts = [(x - 6.5, 70), (x + 6.5, 70), (x + 5.8, 94), (x + 4.4, 104), (x + 4.4, 117), (x + 5.4, 121 - lift), (x - 5.6, 121 - lift), (x - 4.4, 117), (x - 4.8, 105), (x - 6, 92)]
    else:
        pts = [(x - 7, 66), (x + 8, 66), (x + 8, 90), (x + 4.4, 103), (x + 4.6, 117), (x + 5.6, 121 - lift), (x - 5.6, 121 - lift), (x - 4.2, 117), (x - 3.6, 106), (x - 9, 88)]
    sp = spline(pts, True, 6)
    opoly(cv, sp, c, g=1.5, tex=.06)
    cv.rect(pts[7][0] - 1, 108, 9.4, 3, c[1], alpha=.0)
    # kopyto + paspárek
    h = [(x - 5.8, 118 - lift), (x + 6, 118 - lift), (x + 7.2, 124 - lift), (x - 7, 124 - lift)]
    opoly(cv, h, ((92, 76, 68), (50, 40, 36)), g=1.2)
    cv.poly([(x - 5.2, 111 - lift), (x + 5.6, 111 - lift), (x + 6.4, 118 - lift), (x - 6, 118 - lift)], (230, 214, 190), alpha=.5 if not far else .3)

def kun(frame):
    cv = Cv(170, 130, 8, 2)
    sw = 1 if frame else 0
    # vzdálené nohy
    leg(cv, 50, "hind", True); leg(cv, 112, "front", True, lift=3 * sw)
    # ocas (za tělem)
    tail = [(34, 52), (22, 62), (16 - 4 * sw, 84), (14 - 5 * sw, 106), (20 - 5 * sw, 110), (26 - 3 * sw, 90), (32, 72), (38, 60)]
    opoly(cv, spline(tail), (MANE, (28, 20, 20)), g=1.4)
    for i in range(5):
        cv.capsule((20 - 4 * sw + i, 70 + i * 6), (18 - 5 * sw + i, 98 + i), .8, (90, 66, 56), alpha=.5)
    L = cv.layer()
    # trup
    body = [(120, 42), (100, 44), (74, 45), (52, 40), (34, 46), (28, 62), (32, 82), (50, 94), (80, 97), (106, 96), (124, 90), (132, 72), (130, 54)]
    opoly(L, spline(body), COAT, g=1.8, tex=.07)
    L.soft(78, 52, 38, 6, (230, 168, 108), 4, alpha=.55)      # světlo na hřbetě
    L.soft(80, 90, 40, 5, (70, 42, 26), 4, alpha=.45)         # stín břicha
    L.soft(40, 68, 9, 20, (120, 74, 42), 5, alpha=.3)         # stehno
    L.capsule((46, 60), (58, 90), 1.2, (110, 66, 36), alpha=.35)
    L.capsule((112, 56), (110, 82), 1.2, (110, 66, 36), alpha=.3)
    # postroj: popruh přes hřbet a břicho
    L.capsule((96, 44), (98, 96), 4.4, OL); L.capsule((96, 44), (98, 96), 3, (90, 56, 34))
    L.capsule((80, 45), (116, 74), 2.2, OL); L.capsule((80, 45), (116, 74), 1.2, (90, 56, 34))
    # krk a hlava (sklopená, uvolněná)
    neck = [(112, 40), (132, 36), (148, 52), (156, 76), (152, 92), (140, 94), (130, 76), (122, 60)]
    opoly(L, spline(neck), COAT, g=1.8, tex=.06)
    L.soft(138, 50, 12, 5, (232, 170, 110), 3, alpha=.5)
    hy = 2 * sw
    head = [(146, 80 + hy), (156, 82 + hy), (164, 96 + hy), (168, 112 + hy), (164, 120 + hy), (156, 117 + hy), (150, 104 + hy), (142, 94 + hy)]
    opoly(L, spline(head), COAT, g=1.7, tex=.05)
    L.soft(165, 114 + hy, 5, 5, (212, 170, 140), 1.6, alpha=.95)            # čenich
    L.ell(165.4, 116 + hy, 1.1, .8, (50, 30, 30))
    L.ell(153, 92 + hy, 3.1, 2.4, (24, 18, 18)); L.ell(152.2, 91.2 + hy, 1, .8, (255, 255, 255))
    L.capsule((148, 90 + hy), (158, 90 + hy), 1.2, (96, 58, 34), alpha=.6)   # víčko
    # ucho
    opoly(L, [(141, 82 + hy), (138, 66 + hy), (146, 74 + hy), (148, 84 + hy)], COAT_D, g=1.2)
    # hříva
    for i in range(11):
        t = i / 10
        a = (114 + t * 28, 38 + t * 22 + (math.sin(t * 6) * 1.2)); b = (a[0] - 6 + t * 2, a[1] + 9 + (i % 2) * 3)
        L.capsule(a, b, 5.2, OL); L.capsule(a, b, 3.8, MANE)
    opoly(L, [(139, 76 + hy), (142, 72 + hy), (150, 80 + hy), (146, 88 + hy)], (MANE, (30, 22, 22)), g=1.1)
    # chomout
    ring = [(124, 52), (136, 48), (146, 66), (144, 90), (134, 94), (126, 76)]
    opoly(L, spline(ring), ((158, 46, 44), (112, 28, 30)), g=2, tex=.1)
    inner = [(128, 58), (136, 55), (142, 70), (140, 86), (134, 88), (130, 74)]
    L.poly(spline(inner), (78, 52, 40), alpha=.0)
    L.capsule((128, 52), (141, 88), 1.8, (232, 194, 94))
    L.ell(134, 49, 2.6, 2.6, (232, 194, 94)); L.ell(143, 70, 2, 2, (232, 194, 94))
    L.soft(132, 58, 5, 8, (255, 160, 140), 3, alpha=.3)
    import numpy as _np
    from PIL import Image as _I
    sh = int(13 * cv.k)
    L.im = _I.fromarray(_np.roll(_np.asarray(L.im), -sh, axis=0))
    cv.merge(L)
    # přední a zadní blízké nohy
    leg(cv, 58, "hind", False, lift=0); leg(cv, 122, "front", False)
    # rovnání stínů pod kopyty
    return cv

if __name__ == "__main__":
    kun(0).save(OUT + "zdenek_0.png"); kun(1).save(OUT + "zdenek_1.png")
