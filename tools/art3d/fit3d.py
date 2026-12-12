"""Zpracuje surové 3D rendery (/tmp/r3d) na herní sprity v art/: odšumění, barvy, obrys, vložení do rámečku.
Použití: python3 fit3d.py <adresář_renderů> <art_adresář>"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageFilter

SRC, DST = sys.argv[1], sys.argv[2]

# rodina: (soubory v art/ -> zdroj), velikost rámečku, kotva spodní hrany, okraj
FAM = {
 "venda": ([("venda_walk_%d" % i, "venda_w%d" % i) for i in range(8)] + [("venda_idle", "venda_i0"), ("venda_idle2", "venda_i1")], (200, 320), 308, 8, None),
 "septal": ([("septal_0", "septal_0"), ("septal_1", "septal_1")], (220, 300), 296, 6, None),
 "bonifac": ([("bonifac_0", "bonifac_0"), ("bonifac_1", "bonifac_1")], (240, 340), 336, 6, None),
 "ludva": ([("ludva_0", "ludva_0"), ("ludva_1", "ludva_1")], (200, 270), 266, 6, None),
 "kalous": ([("kalous_0", "kalous_0"), ("kalous_1", "kalous_1"), ("kalous_med", "kalous_med")], (200, 300), 296, 6, None),
 "hospodsky": ([("hospodsky", "hospodsky")], (180, 200), 200, 4, 0.62),
 "zdenek": ([("zdenek_0", "zdenek_0"), ("zdenek_1", "zdenek_1")], (340, 260), 256, 6, None),
 "goat": ([("goat_0", "goat_0"), ("goat_1", "goat_1")], (220, 180), 176, 6, None),
 "ovce": ([("ovce_0", "ovce_0"), ("ovce_1", "ovce_1")], (140, 128), 124, 4, None),
 "bozena": ([("bozena_0", "bozena_0"), ("bozena_1", "bozena_1")], (140, 140), 136, 4, None),
 "slepice": ([("slepice_0", "slepice_0"), ("slepice_1", "slepice_1")], (140, 140), 136, 4, None),
 "vrana": ([("vrana_0", "vrana_0"), ("vrana_1", "vrana_1")], (100, 112), 108, 4, None),
}

def clean(path):
    im = np.asarray(Image.open(path).convert("RGBA"))
    rgb, a = im[..., :3].copy(), im[..., 3].copy()
    # barva pod průhledností: rozšířit okraj, aby nevznikaly šedé lemy
    rgb = cv2.fastNlMeansDenoisingColored(rgb, None, 7, 7, 5, 15)
    a = cv2.GaussianBlur(a, (0, 0), 1.0)
    return rgb, a

def grade(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.28, 0, 255)
    out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    out = (out - 128) * 1.10 + 128 - 4      # trochu kontrastu
    return np.clip(out, 0, 255).astype(np.uint8)

def outline(im, px=1.6, col=(38, 26, 30)):
    """Tmavý obrys kolem siluety (sjednocuje s malovanými pozadími)."""
    a = np.asarray(im.split()[3]).astype(np.float32) / 255
    k = int(px * 2) * 2 + 1
    dil = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    dil = cv2.GaussianBlur(dil, (0, 0), .5)
    base = Image.new("RGBA", im.size, (*col, 0))
    base.putalpha(Image.fromarray((np.clip(dil, 0, 1) * 235).astype(np.uint8)))
    base.alpha_composite(im)
    return base

for fam, (files, (W, H), bottom, pad, crop) in FAM.items():
    imgs = {}
    for dst, src in files:
        p = os.path.join(SRC, src + ".png")
        if not os.path.exists(p):
            print("CHYBÍ", p); continue
        rgb, a = clean(p)
        rgb = grade(rgb)
        imgs[dst] = np.dstack([rgb, a])
    if not imgs: continue
    # společný bbox všech snímků rodiny
    ys, xs = [], []
    for arr in imgs.values():
        m = arr[..., 3] > 40
        yy, xx = np.where(m); ys += [yy.min(), yy.max()]; xs += [xx.min(), xx.max()]
    y0, y1, x0, x1 = min(ys), max(ys), min(xs), max(xs)
    if crop:   # jen horní část postavy (hospodský za pultem)
        y1 = int(y0 + (y1 - y0) * crop)
    bh, bw = y1 - y0 + 1, x1 - x0 + 1
    s = min((bottom - pad) / bh, (W - 2 * pad) / bw)
    cx = (x0 + x1) / 2
    for dst, arr in imgs.items():
        im = Image.fromarray(arr, "RGBA")
        nw, nh = int(im.width * s), int(im.height * s)
        im = im.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ox = int(W / 2 - cx * s)
        oy = int(bottom - (y1 + 1) * s)
        canvas.alpha_composite(im, (ox, oy)) if ox >= 0 and oy >= 0 else canvas.paste(im, (ox, oy), im)
        # ořez spodní hrany (u hospodského) a obrys
        if crop:
            canvas.paste((0, 0, 0, 0), (0, bottom, W, H))
        canvas = outline(canvas)
        canvas.save(os.path.join(DST, dst + ".png"), optimize=True)
    print(fam, "ok scale %.3f" % s)
