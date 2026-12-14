"""Ikony předmětů Aktu V (vidle, vzduchovka, kuličky, nabitá vzduchovka, klíč od klece). Zapisuje jen icon_*.png."""
from icons import *

def vidle():
    cv = new(); base(cv)
    ocap(cv, (14, 56), (44, 14), 2.2, (150, 108, 66))
    ocap(cv, (34, 26), (50, 24), 2.0, (170, 176, 184))
    for dx in (-6, 0, 6):
        ocap(cv, (34 + dx * .8, 24 + dx * .3), (46 + dx * .8, 8 + dx * .3), 1.5, (180, 186, 194))
    finish(cv, "vidle")

def _gun(cv):
    ocap(cv, (10, 50), (54, 16), 2.4, (150, 150, 158))
    ocap(cv, (10, 50), (30, 36), 3.6, (140, 92, 52))
    opoly(cv, [(8, 50), (18, 46), (22, 58), (10, 60)], ((140, 92, 52), (100, 64, 36)))
    ocap(cv, (30, 36), (34, 40), 1.6, (90, 90, 96))

def vzduchovka():
    cv = new(); base(cv); _gun(cv); finish(cv, "vzduchovka")

def kulicky():
    cv = new(); base(cv)
    for (x, y) in ((22, 40), (36, 42), (30, 30), (44, 32), (18, 28)):
        oell(cv, x, y, 6, 6, (170, 176, 188), g=1.4); cv.soft(x - 2, y - 2, 2, 2, (250, 250, 255), 2, alpha=.7)
    finish(cv, "kulicky")

def vzduchovka_nabita():
    cv = new(); base(cv); _gun(cv)
    for (x, y) in ((46, 50), (52, 44), (40, 54)):
        oell(cv, x, y, 3.6, 3.6, (200, 206, 216), g=1.2)
    finish(cv, "vzduchovka_nabita")

def klic_klec():
    cv = new(); base(cv)
    oell(cv, 18, 20, 9, 9, (120, 128, 138)); oell(cv, 18, 20, 3.4, 3.4, (50, 46, 40), g=0)
    ocap(cv, (24, 26), (50, 52), 2.8, (120, 128, 138))
    opoly(cv, [(42, 44), (52, 48), (50, 58), (42, 54)], (120, 128, 138))
    opoly(cv, [(36, 38), (44, 36), (46, 42), (38, 46)], (120, 128, 138))
    cv.soft(12, 15, 3, 2, (230, 235, 245), 2, alpha=.5)
    finish(cv, "klic_klec")

for f in (vidle, vzduchovka, kulicky, vzduchovka_nabita, klic_klec): f()
print("ok")
