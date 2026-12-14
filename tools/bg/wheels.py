"""Ozubená kola ve mlýně (mlynv): vystřihne je z pozadí jako točivé sprity a díru po nich doplní LaMa.
Zdroj: art/mlynv_bg_orig.png (záloha čistého malovaného pozadí)."""
import cv2, numpy as np, os, shutil, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from clean import clean
ART = os.path.join(os.path.dirname(__file__), '..', '..', 'art')
WH = [('mlynv_kolo_velke', (378, 320), 192), ('mlynv_kolo_stredni', (678, 228), 116), ('mlynv_kolo_male', (225, 520), 112)]
def circ(shape, c, r):
    m = np.zeros(shape[:2], np.uint8); cv2.circle(m, c, int(r), 255, -1, cv2.LINE_AA); return m
bgp = f'{ART}/mlynv_bg.png'; orig = f'{ART}/mlynv_bg_orig.png'
if not os.path.exists(orig): shutil.copy(bgp, orig)
img = cv2.imread(orig)
big = circ(img.shape, WH[0][1], WH[0][2] + 4)
mask = np.zeros(img.shape[:2], np.uint8)
for _, c, r in WH: mask |= circ(img.shape, c, r + 12)
mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
# každé kolo zvlášť přes LaMa (malá maska = rozumný výsledek), potom se dotvoří trám
out = img.copy()
for _, c, r in sorted(WH, key=lambda w: -w[2]):
    mk = cv2.dilate(circ(img.shape, c, r + 12), np.ones((5, 5), np.uint8))
    out = clean(out, mk)
H, Wd = mask.shape
cv2.imwrite(bgp, out)
for i, (n, c, r) in enumerate(WH):
    m = circ(img.shape, c, r)
    if i > 0: m = cv2.bitwise_and(m, cv2.bitwise_not(big))      # velké kolo je přes menší
    # průhlednost podle rozdílu od vyplněného pozadí + jádro uvnitř kola (kruh bez zubů r-14)
    diff = np.abs(img.astype(int) - out.astype(int)).sum(2)
    a = np.clip((diff - 25) / 50.0, 0, 1) * (m / 255.0)
    core = circ(img.shape, c, r - 26)
    if i > 0: core = cv2.bitwise_and(core, cv2.bitwise_not(big))
    a = np.maximum(a, core / 255.0)
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.8)
    R = r + 12; x0, y0 = c[0] - R, c[1] - R
    rgba = np.dstack([cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (a * 255).astype(np.uint8)])[y0:c[1] + R, x0:c[0] + R]
    Image.fromarray(rgba, 'RGBA').save(f'{ART}/{n}.png')
    print(n, 'stage', c[0] / 2, c[1] / 2, rgba.shape)
