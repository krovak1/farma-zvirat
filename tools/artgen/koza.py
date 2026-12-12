"""Koza Karla – bílá, rohy a vous, otočená doleva (110x90 jednotek)."""
import math
from common import *
from sprites import OL, OUT
from icons import opoly
from kun import spline

W1 = ((252, 250, 244), (206, 204, 198))
W2 = ((222, 220, 214), (176, 174, 170))
HORN = ((226, 210, 160), (160, 140, 96))
HOOF = ((86, 74, 70), (46, 38, 36))

def leg(cv, x, far, hind, lift=0):
    c = W2 if far else W1
    if hind:
        pts = [(x - 5, 44), (x + 6, 44), (x + 6, 58), (x + 3.4, 66), (x + 3.4, 80), (x - 3.2, 80), (x - 3, 68), (x - 6.5, 58)]
    else:
        pts = [(x - 5, 44), (x + 5, 44), (x + 4.4, 62), (x + 3.2, 80 - lift), (x - 3, 80 - lift), (x - 3.4, 62)]
    opoly(cv, spline(pts, True, 5), c, g=1.3, tex=.05)
    opoly(cv, [(x - 4, 79 - lift), (x + 4.2, 79 - lift), (x + 5, 85 - lift), (x - 4.6, 85 - lift)], HOOF, g=1.1)

def koza(frame):
    cv = Cv(110, 90, 10, 2)
    sw = frame
    leg(cv, 78, True, True); leg(cv, 36, True, False, lift=2 * sw)
    # ocásek
    opoly(cv, [(90, 24), (98, 18), (101, 24 - 2 * sw), (94, 30)], W1, g=1.2)
    body = [(34, 24), (52, 20), (74, 22), (90, 26), (94, 38), (86, 54), (62, 58), (42, 56), (32, 46)]
    opoly(cv, spline(body), W1, g=1.6, tex=.07)
    cv.soft(62, 26, 22, 4, (255, 255, 255), 3, alpha=.6)
    cv.soft(62, 54, 24, 4, (160, 160, 168), 3, alpha=.45)
    for i in range(7):      # chlupatá srst – tahy
        x = 44 + i * 6.5
        cv.capsule((x, 32 + (i % 3) * 5), (x - 2, 40 + (i % 3) * 5), .8, (190, 190, 196), alpha=.5)
    # krk a hlava (doleva, zvednutá)
    neck = [(34, 26), (44, 20), (36, 15), (26, 8), (18, 13), (22, 24), (28, 34)]
    opoly(cv, spline(neck), W1, g=1.5, tex=.05)
    hy = 8 - sw * 1.5
    head = [(26, 4 + hy), (14, 3 + hy), (6, 9 + hy), (4, 15 + hy), (9, 18 + hy), (18, 17 + hy), (26, 12 + hy)]
    opoly(cv, spline(head), W1, g=1.4, tex=.04)
    cv.soft(6, 14 + hy, 3, 2.4, (240, 190, 190), 1.2, alpha=.9)       # čumák
    cv.ell(15, 7.6 + hy, 1.5, 1.2, (30, 24, 20)); cv.ell(15, 7.6 + hy, .5, 1, (230, 200, 60), alpha=.0)
    cv.ell(14.7, 7.2 + hy, .5, .4, (255, 255, 255))
    # vousy a rohy
    opoly(cv, [(10, 18 + hy), (13, 18 + hy), (13.4, 27 + hy), (11, 31 + hy), (8.6, 25 + hy)], (W1[0], W2[1]), g=1.0)
    for (a, b) in (((24, 2 + hy), (22, -8 + hy)), ((28, 3 + hy), (32, -7 + hy))):
        cv.capsule(a, b, 3.2, OL); cv.capsule(a, b, 2, HORN)
        cv.capsule(b, (b[0] + (-3 if a[0] < 26 else 3), b[1] - 4), 2.4, OL); cv.capsule(b, (b[0] + (-3 if a[0] < 26 else 3), b[1] - 4), 1.2, HORN)
    opoly(cv, [(28, 7 + hy), (36, 8 + hy), (40, 13 + hy), (31, 12 + hy)], W2, g=1.1)       # ucho
    leg(cv, 84, False, True, lift=0); leg(cv, 46, False, False)
    return cv

if __name__ == "__main__":
    for i in (0, 1): koza(i).save(OUT + "goat_%d.png" % i)
