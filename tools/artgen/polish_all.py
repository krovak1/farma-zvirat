"""Vezme surové obrázky z art_raw/ (výstup generátorů) a vyrobí z nich hotovou grafiku v art/:
pozadí dostanou malířský filtr, barevné ladění a texturu, postavy plastické stínování.
Použití:  python polish_all.py   (nebo celé: ./build_art.sh)"""
import os, shutil, sys
import polish

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
RAW, OUT = os.path.join(ROOT, "art_raw"), os.path.join(ROOT, "art")
SKIP = ("sky", "clouds", "shadow", "hesla_", "rug", "_fg")   # tyto soubory se jen zkopírují
os.makedirs(OUT, exist_ok=True)
for f in sorted(os.listdir(RAW)):
    if not f.endswith(".png"): continue
    src, dst = os.path.join(RAW, f), os.path.join(OUT, f)
    if f.endswith("_bg.png"):
        polish.polish_bg(src, dst, ink_strength=.22)
    elif any(k in f for k in SKIP):
        shutil.copyfile(src, dst)
    else:
        polish.polish_sprite(src, dst, strength=.4)
    print("OK", f, flush=True)
