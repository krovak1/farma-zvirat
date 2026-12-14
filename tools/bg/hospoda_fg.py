"""Pult v hospodě jako popředí (art/hospoda_fg.png): hospodský stojí ZA pultem, pult, kohout a půllitry jsou před ním."""
import cv2, numpy as np, os
from PIL import Image
ART = os.path.join(os.path.dirname(__file__), '..', '..', 'art')
bg = cv2.cvtColor(cv2.imread(f'{ART}/hospoda_bg.png'), cv2.COLOR_BGR2RGB)
H, W = bg.shape[:2]
m = np.zeros((H, W), np.uint8)
cv2.fillPoly(m, [np.array([(1108, 566), (1920, 566), (1920, 740), (1118, 740), (1118, 602), (1108, 602)], np.int32)], 255)
r, g, b = [bg[:, :, i].astype(int) for i in range(3)]
v = bg.max(2).astype(int)
tap = ((np.abs(r - b) < 42) & (v > 80)) | (v < 58)
box = np.zeros((H, W), bool); box[462:586, 1372:1452] = True
wallbrown = (np.abs(r - 112) + np.abs(g - 72) + np.abs(b - 46))
mugs = np.zeros((H, W), bool)
for x0, x1 in ((1560, 1616), (1732, 1790), (1796, 1850)): mugs[522:588, x0:x1] = True
mugmask = mugs & (wallbrown > 85)
extra = ((tap & box) | mugmask).astype(np.uint8) * 255
extra = cv2.morphologyEx(extra, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
extra = cv2.dilate(extra, np.ones((3, 3), np.uint8))
m = np.maximum(m, extra)
a = cv2.GaussianBlur(m, (0, 0), 1.0)
Image.fromarray(np.dstack([bg, a]), 'RGBA').save(f'{ART}/hospoda_fg.png')
print('ok')
