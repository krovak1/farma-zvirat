"""Dokončovací vrstva grafiky: malířský filtr (Kuwahara), inkoustové linky, barevné ladění, bloom, textura plátna a plasticita postav."""
import sys, os, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

def kuwahara(rgb, r=3):
    k = r + 1
    g = rgb @ np.array([.299, .587, .114], np.float32)
    def box(a): return ndi.uniform_filter(a, size=k, mode="nearest")
    mean = np.stack([box(rgb[..., c]) for c in range(3)], -1)
    var = box(g * g) - box(g) ** 2
    sh = r // 2 + 1
    best = None; bv = None
    for dy, dx in ((-sh, -sh), (-sh, sh), (sh, -sh), (sh, sh)):
        m = np.roll(mean, (dy, dx), (0, 1)); v = np.roll(var, (dy, dx), (0, 1))
        if best is None: best, bv = m.copy(), v.copy()
        else:
            sel = v < bv
            best[sel] = m[sel]; bv = np.where(sel, v, bv)
    return best

def grade(rgb, warm=1.0):
    l = (rgb @ np.array([.299, .587, .114], np.float32))[..., None]
    rgb = rgb + (1 - l) ** 2 * np.array([-.025, .0, .05], np.float32) + l ** 2 * np.array([.045, .02, -.03], np.float32) * warm
    rgb = rgb * 1.0
    rgb = np.clip(rgb, 0, 1)
    rgb = rgb * rgb * (3 - 2 * rgb) * .35 + rgb * .65          # jemný S-křivka kontrast
    m = rgb.mean(-1, keepdims=True)
    return np.clip(m + (rgb - m) * 1.14, 0, 1)

def bloom(rgb, thr=.72, sigma=16, amt=.28):
    l = rgb @ np.array([.299, .587, .114], np.float32)
    b = np.clip(l - thr, 0, 1)[..., None] * rgb * 3
    b = np.stack([ndi.gaussian_filter(b[..., c], sigma) for c in range(3)], -1)
    return np.clip(rgb + b * amt, 0, 1)

def canvas(rgb, seed=3, amt=.03):
    rng = np.random.default_rng(seed)
    h, w = rgb.shape[:2]
    lo = ndi.zoom(rng.standard_normal((h // 24 + 2, w // 24 + 2)).astype(np.float32), 24, order=3)[:h, :w]
    hi = ndi.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), 0.8)
    t = (lo * .6 + hi * 1.6)
    t /= t.std() * 3
    return np.clip(rgb * (1 + t[..., None] * amt * 2.2) + rng.standard_normal((h, w, 1)).astype(np.float32) * .006, 0, 1)

def ink(rgb, alpha, strength=.28, sigma=1.2):
    l = ndi.gaussian_filter(rgb @ np.array([.299, .587, .114], np.float32), sigma)
    gx, gy = ndi.sobel(l, 0), ndi.sobel(l, 1)
    e = np.clip(np.hypot(gx, gy) * 5.0 - .10, 0, 1)
    e = ndi.gaussian_filter(e, .7)
    tint = np.array([.12, .08, .10], np.float32)
    return rgb * (1 - e[..., None] * strength) + tint * e[..., None] * strength * .5

def polish_bg(path, out=None, ink_strength=.3, warm=1.0):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im, np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    # předvyplnit průhledné oblasti, ať Kuwahara nevytahuje černé okraje
    mask = al > .02
    if (~mask).any():
        idx = ndi.distance_transform_edt(~mask, return_distances=False, return_indices=True)
        rgb = rgb[idx[0], idx[1]]
    orig = rgb.astype(np.float32)
    rgb = kuwahara(orig, 2) * .58 + orig * .42   # část původní kresby zůstane, aby byly čitelné nápisy
    rgb = ink(rgb, al, ink_strength)
    rgb = grade(rgb, warm)
    rgb = bloom(rgb)
    rgb = canvas(rgb)
    o = np.dstack([np.clip(rgb, 0, 1), al])
    Image.fromarray((o * 255).astype(np.uint8), "RGBA").save(out or path, optimize=True)

def polish_sprite(path, out=None, strength=.45, paint=False):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im, np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    h, w = al.shape
    sc = max(h, w) / 300.0
    hmap = ndi.gaussian_filter(al, 5.0 * sc) * 2 + ndi.gaussian_filter(al, 14.0 * sc)
    gy, gx = np.gradient(hmap)
    k = 26.0 / sc
    nx, ny, nz = -gx * k, -gy * k, np.ones_like(gx)
    n = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    L = np.array([-.55, -.7, .55], np.float32); L /= np.linalg.norm(L)
    lam = (nx * L[0] + ny * L[1] + nz * L[2]) / n
    shade = 1 + (lam - lam[al > .5].mean()) * strength * 2.0
    shade = np.clip(shade, .62, 1.28)
    # barevné stíny (do modra) a teplé světlo
    o = rgb * shade[..., None]
    cool = np.clip(1 - shade, 0, .4)[..., None] * np.array([-.5, -.2, .6], np.float32) * .35
    warmc = np.clip(shade - 1, 0, .3)[..., None] * np.array([.4, .22, -.1], np.float32) * .6
    o = np.clip(o + cool + warmc, 0, 1)
    # jemné vyhlazení uvnitř (stejný malířský filtr, ale lehčí) a zrno
    if paint:
        o = kuwahara(o.astype(np.float32), 2) * al[..., None] + o * (1 - al[..., None])
    o = grade(o, .6)
    res = np.dstack([np.clip(o, 0, 1), al])
    Image.fromarray((res * 255).astype(np.uint8), "RGBA").save(out or path, optimize=True)

if __name__ == "__main__":
    pass
