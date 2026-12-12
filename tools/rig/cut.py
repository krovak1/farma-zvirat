import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
im = Image.open('koncept_inspektor.jpg').convert('RGB')
A = np.asarray(im).astype(np.float32)
OX, OY = 750, 180
# boxy v souřadnicích 2x náhledu rig.png (x0,y0,x1,y1)
BOX = {
 'head': (225, 20, 395, 212), 'torso': (225, 198, 400, 450),
 'uarm_l': (158, 245, 228, 372), 'larm_l': (118, 370, 195, 478), 'hand_l': (100, 452, 178, 540),
 'uarm_r': (410, 250, 482, 376), 'larm_r': (445, 380, 505, 494), 'hand_r': (440, 474, 508, 565),
 'pelvis': (242, 456, 360, 545),
 'uleg_l': (214, 526, 292, 668), 'uleg_r': (326, 530, 410, 668),
 'lleg_l': (165, 676, 290, 860), 'lleg_r': (342, 684, 416, 855),
 'bag': (500, 245, 668, 448),
}
def cut(name):
    x0, y0, x1, y1 = [int(v / 2) for v in BOX[name]]
    x0 += OX; x1 += OX; y0 += OY; y1 += OY
    sub = A[y0:y1, x0:x1]
    # barva pozadí = medián okraje
    edge = np.concatenate([sub[0], sub[-1], sub[:, 0], sub[:, -1]])
    bg = np.median(edge, axis=0)
    d = np.sqrt(((sub - bg) ** 2).sum(2))
    fgm = d > 38
    fgm = ndi.binary_closing(fgm, iterations=2)
    fgm = ndi.binary_fill_holes(fgm)
    lab, n = ndi.label(fgm)
    if n == 0: return None
    sizes = ndi.sum(fgm, lab, range(1, n + 1))
    keep = lab == (1 + int(np.argmax(sizes)))
    keep = ndi.binary_fill_holes(keep)
    keep = ndi.binary_erosion(keep, iterations=1)
    m = Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))
    rgba = Image.fromarray(sub.astype(np.uint8)).convert('RGBA')
    rgba.putalpha(m)
    bb = rgba.getbbox()
    POS[name] = (x0 + bb[0], y0 + bb[1])
    return rgba.crop(bb)
POS = {}
out = {}
for k in BOX:
    p = cut(k)
    p.save(f'part_{k}.png'); out[k] = p
    print(k, p.size)
# kontaktní list
W = sum(p.width for p in out.values()) + 20 * len(out)
sheet = Image.new('RGBA', (1400, 700), (120, 150, 110, 255))
x = y = 10; rowh = 0
for k, p in out.items():
    if x + p.width > 1390: x = 10; y += rowh + 10; rowh = 0
    sheet.alpha_composite(p, (x, y)); x += p.width + 12; rowh = max(rowh, p.height)
sheet.save('parts.png')

import json; json.dump(POS, open('pos.json','w'))
for k,p in out.items(): print(k, POS[k], p.size, 'center', (POS[k][0]+p.width//2, POS[k][1]+p.height//2))
