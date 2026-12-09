"""Ikony předmětů Aktu IV."""
from icons import *

def ryc():
    cv = new(); base(cv)
    ocap(cv, (26, 52), (38, 14), 2.4, (150, 108, 66))
    opoly(cv, [(32, 12), (46, 10), (50, 26), (40, 36), (30, 28)], ((190, 196, 204), (120, 128, 138)), tex=.06)
    cv.capsule((34, 14), (42, 14), 1, (120, 60, 40), alpha=.0)
    finish(cv, "ryc")

def olejnicka():
    cv = new(); base(cv)
    opoly(cv, [(14, 50), (42, 50), (46, 30), (34, 24), (18, 28)], ((210, 170, 70), (150, 110, 40)), tex=.08)
    ocap(cv, (40, 32), (56, 18), 2.2, (190, 150, 60))
    oell(cv, 57, 17, 3, 3, (230, 200, 90), g=1)
    ocap(cv, (22, 26), (36, 20), 2, (120, 90, 40))
    cv.soft(28, 40, 8, 5, (255, 240, 180), 3, alpha=.4)
    finish(cv, "olejnicka")

def klic_sklep():
    cv = new(); base(cv)
    oell(cv, 20, 22, 9, 9, (160, 120, 60)); oell(cv, 20, 22, 3.4, 3.4, (60, 46, 30), g=0)
    ocap(cv, (26, 28), (50, 52), 2.6, (150, 110, 56))
    opoly(cv, [(44, 46), (52, 50), (50, 58), (44, 54)], (150, 110, 56))
    opoly(cv, [(38, 40), (44, 38), (46, 44), (40, 46)], (150, 110, 56))
    cv.soft(14, 18, 3, 2, (230, 200, 120), 2, alpha=.5)
    finish(cv, "klic_sklep")

def poznamka():
    cv = new(); base(cv)
    paper(cv, 14, 10, 36, 44)
    lines(cv, 19, 20, 26, 5, 5)
    cv.text(18, 13, "Sud L:", 6, (80, 40, 40))
    cv.text(22, 46, "3x,1x", 7, (160, 40, 40))
    finish(cv, "poznamka")

def zavet():
    cv = new(); base(cv)
    paper(cv, 10, 8, 44, 48)
    for i in range(7):
        y = 14 + i * 5.6
        cv.capsule((15, y), (46 - (i % 3) * 5, y), .9, (50, 44, 40))
    cv.capsule((14, 26), (48, 26), 1.4, (190, 40, 50)); cv.capsule((14, 38), (40, 38), 1.4, (190, 40, 50))
    cv.text(15, 4, "7", 8, (120, 30, 30))
    finish(cv, "zavet")

def kniha_jizd():
    cv = new(); base(cv)
    opoly(cv, [(10, 12), (54, 12), (54, 54), (10, 54)], ((120, 44, 40), (80, 26, 26)), tex=.12)
    opoly(cv, [(14, 16), (50, 16), (50, 50), (14, 50)], ((238, 226, 190), (210, 196, 160)), tex=.05)
    for i in range(5):
        cv.rect(18, 22 + i * 6.5, 28, 1.2, (110, 100, 90))
        cv.rect(18, 22 + i * 6.5, 8, 1.2, (60, 50, 140))
    cv.text(17, 17, "JÍZDY", 6, (130, 30, 30))
    cv.rect(10, 12, 5, 42, (70, 22, 22))
    finish(cv, "kniha_jizd")

for f in (ryc, olejnicka, klic_sklep, poznamka, zavet, kniha_jizd): f()
print("ok")
