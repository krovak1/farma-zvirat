"""Byznysmen Kalous z uživatelova konceptu (preview.webp): vystřižení, smazání šipky a aktovky -> art/kalous_0.png, kalous_1.png, kalous_h.png, kalous_med*.png"""
import cv2, numpy as np, sys, os
from PIL import Image
SRC = sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads/193614d9-image.webp'
ART = os.path.join(os.path.dirname(__file__), '..', '..', 'art')
im = Image.open(SRC).convert('RGB').crop((590, 190, 800, 565)); S = 3
im = im.resize((im.width * S, im.height * S), Image.LANCZOS)
img = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); H, W = img.shape[:2]
# šipka přes sako
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'bg'))
from clean import lama
am = np.zeros((H, W), np.uint8); cv2.line(am, (0, 487), (262, 405), 255, 17); cv2.circle(am, (248, 410), 14, 255, -1)
img = lama(img, am)
# GrabCut
gc = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
gc[40:1095, 20:530] = cv2.GC_PR_FGD
gc[:, :14] = cv2.GC_BGD; gc[:, 535:] = cv2.GC_BGD; gc[:30] = cv2.GC_BGD; gc[1100:] = cv2.GC_BGD
gc[490:900, 352:] = cv2.GC_BGD            # bar a stolička vpravo dole
gc[900:, 440:] = cv2.GC_BGD
gc[:140, :150] = cv2.GC_BGD            # popisek
gc[:290, 330:] = cv2.GC_BGD            # strop/obraz vpravo nahoře
gc[:300, 520:] = cv2.GC_BGD
gc[700:, :160] = cv2.GC_BGD            # aktovka
# jistě popředí: trup a nohy
cv2.fillPoly(gc, [np.array([(180, 330), (330, 330), (340, 640), (300, 900), (220, 900), (150, 640)], np.int32)], cv2.GC_FGD)
cv2.fillPoly(gc, [np.array([(100, 940), (210, 940), (210, 1040), (100, 1040)], np.int32)], cv2.GC_FGD)
cv2.fillPoly(gc, [np.array([(260, 1010), (390, 1010), (390, 1070), (260, 1070)], np.int32)], cv2.GC_FGD)
cv2.fillPoly(gc, [np.array([(160, 80), (300, 80), (310, 230), (170, 230)], np.int32)], cv2.GC_FGD)
bg = np.zeros((1, 65)); fg = np.zeros((1, 65))
cv2.grabCut(img, gc, None, bg, fg, 8, cv2.GC_INIT_WITH_MASK)
m = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(m, cnts, -1, 255, -1)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
a = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.6)
rgba = np.dstack([cv2.cvtColor(img, cv2.COLOR_BGR2RGB), a])
ys, xs = np.where(m > 0); x0, x1, y0, y1 = xs.min() - 6, xs.max() + 6, ys.min() - 6, ys.max() + 6
out = Image.fromarray(rgba[y0:y1, x0:x1], 'RGBA')
th = 300; out = out.resize((round(out.width * th / out.height), th), Image.LANCZOS)
# zbytky béžové podlahy/pozadí (spojené s okrajem) pryč; obličej a ruce se nechají
o = np.array(out); r_, g_, b_, al = [o[:, :, i].astype(int) for i in range(4)]
cand = ((r_ - b_ > 28) & (r_ - b_ < 80) & (r_ > 185) & (g_ > 160) & (al > 0)).astype(np.uint8)
edge = (al > 0) & (cv2.erode((al > 128).astype(np.uint8), np.ones((9, 9), np.uint8)) == 0)
nl, lab, st, _ = cv2.connectedComponentsWithStats(cand)
hh, ww = al.shape
for i in range(1, nl):
    x, y, w, h, area = st[i]
    cy = y + h / 2
    if area < 25 or cy < hh * 0.30: continue
    if not edge[lab == i].any(): continue
    if x > ww * 0.62 and cy < hh * 0.52: continue      # pravá ruka s půllitrem
    if x < ww * 0.30 and cy > hh * 0.60 and area > 600: pass
    o[lab == i, 3] = 0
wh = (r_ > 225) & (g_ > 225) & (b_ > 215) & (al > 0)
yy, xx = np.mgrid[0:hh, 0:ww]
o[wh & (yy > hh * 0.15) & (yy < hh * 0.26) & ((xx < ww * 0.43) | (xx > ww * 0.71)), 3] = 0
out = Image.fromarray(o, 'RGBA')
out.save('/tmp/gt/kalous_cut.png'); print(out.size)
if '--install' in sys.argv: out.save(os.path.join(ART, 'kalous_0.png'))
