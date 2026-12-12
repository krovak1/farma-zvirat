"""Zvířata: vyříznutí hlavní (boční) kresby z konceptového listu + dýchání.
python3 cutanimal.py <ovce|slepice|kun> <výstupní složka>"""
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
CROP = (365, 175, 740, 625)
CROP_KOZA = (405, 195, 830, 560)
CFG = {  # name: (soubor-základ, canvas, šířka kresby v textuře, thr)
 'ovce':    dict(out='ovce',    canvas=(170, 172), w=150, thr=30, feet=168, hole=10**6),
 'slepice': dict(out='slepice', canvas=(160, 192), w=140, thr=34, feet=188),
 'bozena':  dict(out='bozena',  canvas=(160, 192), w=140, thr=34, feet=188, src='slepice'),
 'koza':    dict(out='goat',    canvas=(230, 220), w=212, thr=32, feet=216, crop=CROP_KOZA, hole=10**6, despike=True, ssat=60, floodbg=True, retouch=((146, 104, 170, 130),)),
 'kun':     dict(out='zdenek',  canvas=(280, 302), w=262, thr=34, feet=298),
}
def cut(name, cfg):
    im = Image.open(f'chars/koncept_{name}.jpg').convert('RGB').crop(cfg.get('crop', CROP))
    A = np.asarray(im).astype(np.float32)
    edge = np.concatenate([A[:6].reshape(-1, 3), A[-6:].reshape(-1, 3), A[:, :6].reshape(-1, 3), A[:, -6:].reshape(-1, 3)])
    bg = np.median(edge, axis=0)
    d = np.sqrt(((A - bg) ** 2).sum(2))
    m = d > cfg['thr']
    mx = A.max(2); sat = mx - A.min(2)
    dark = d > 95
    yb = np.nonzero(dark.any(1))[0].max()                   # spodek chodidel
    band = np.zeros_like(m); band[max(0, yb - 22):] = True
    shadow = band & (mx > 175) & (sat < cfg.get('ssat', 34))
    m &= ~shadow
    m = ndi.binary_closing(m, iterations=1)
    lab, n = ndi.label(m); sizes = ndi.sum(m, lab, range(1, n + 1))
    m = lab == (1 + int(np.argmax(sizes)))
    holes = ndi.binary_fill_holes(m) & ~m
    hl, hn = ndi.label(holes); hs = ndi.sum(holes, hl, range(1, hn + 1))
    for i, sz in enumerate(hs):
        ys = np.nonzero((hl == (i + 1)).any(1))[0]
        if sz < cfg.get('hole', 900) and ys.max() < yb - 26: m |= hl == (i + 1)
    m = ndi.binary_opening(m, iterations=1)
    lab, n = ndi.label(m); sizes = ndi.sum(m, lab, range(1, n + 1))
    rec = lab == (1 + int(np.argmax(sizes)))
    if cfg.get('despike'):
        op = ndi.binary_opening(rec, iterations=3)
        rec = ndi.binary_dilation(op, iterations=5) & rec
    rec = ndi.binary_erosion(rec, iterations=1)
    a = Image.fromarray((rec * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
    rgba = im.convert('RGBA'); rgba.putalpha(a)
    out = rgba.crop(rgba.getbbox())
    if cfg.get('floodbg'):
        arr = np.asarray(out).copy(); H, W = arr.shape[:2]
        lum = arr[..., :3].astype(np.float32).mean(2); alpha = arr[..., 3] > 0
        barrier = ndi.binary_dilation(lum < 150, iterations=1)
        light = alpha & ~barrier & (lum > 170); light[: int(H * .62)] = False
        lab, n = ndi.label(light)
        kill = np.zeros_like(alpha)
        for i in range(1, n + 1):
            comp = lab == i
            if comp[-1].any() or comp[-4:].any(): kill |= comp
        kill = ndi.binary_dilation(kill, iterations=1) & (lum > 160)
        arr[..., 3][kill] = 0
        out = Image.fromarray(arr)
    if cfg.get('retouch'):
        import cv2
        arr = np.asarray(out).copy(); rgb = np.ascontiguousarray(arr[..., :3])
        for (x0, y0, x1, y1) in cfg['retouch']:
            sub = rgb[y0:y1, x0:x1].astype(np.float32).mean(2); med = np.median(sub)
            mk = np.zeros(rgb.shape[:2], np.uint8); mk[y0:y1, x0:x1] = ((sub < med - 45) * 255).astype(np.uint8)
            mk = cv2.dilate(mk, np.ones((3, 3), np.uint8)); rgb = cv2.inpaint(rgb, mk, 3, cv2.INPAINT_TELEA)
        arr[..., :3] = rgb; out = Image.fromarray(arr)
    return out

def whiten(img):
    """oranžová slepice -> bílá: peří zesvětlit a odbarvit, hřebínek/zobák/nohy ponechat"""
    import colorsys
    a = np.asarray(img).astype(np.float32) / 255; rgb = a[..., :3]
    mx = rgb.max(2); mn = rgb.min(2); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    # odstín (stupně)
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    feather = (h > 12) & (h < 36) & (sat > .35) & ~((mx > .86) & (sat > .72))
    H, W = sat.shape; yy, xx = np.mgrid[0:H, 0:W]
    feather &= ~((xx > .55 * W) & (yy < .37 * H)) & (yy < .80 * H)
    # nohy a zobák (žlutooranžové, jasné) zůstanou; peří -> bílé se stínováním
    v = mx ** 0.42
    white = np.stack([v * 1.0, v * .985, v * .94], -1).clip(0, 1)
    rgb2 = rgb.copy(); rgb2[feather] = white[feather]
    a2 = a.copy(); a2[..., :3] = rgb2
    return Image.fromarray((a2 * 255).astype(np.uint8))

def breathe(img, k):
    """nádech: natažení nahoru o k % (kotvené u nohou) + drobné zvednutí"""
    w, h = img.size
    nh = int(h * (1 + k)); r = img.resize((w, nh), Image.LANCZOS)
    out = Image.new('RGBA', (w, h + 3), (0, 0, 0, 0)); out.alpha_composite(r, (0, h + 3 - nh)); return out

def render(img, cfg, k):
    s = cfg['w'] / img.width
    im = img.resize((cfg['w'], int(img.height * s)), Image.LANCZOS)
    im = breathe(im, k) if k else im
    cw, ch = cfg['canvas']; out = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(im, ((cw - im.width) // 2, cfg['feet'] - im.height))
    from shade import finish
    return finish(out)

if __name__ == '__main__':
    name, outdir = sys.argv[1], sys.argv[2]; cfg = CFG[name]
    img = cut(cfg.get('src', name), CFG[cfg.get('src', name)])
    if name == 'bozena': img = whiten(img)
    img.save(f'chars/{name}_cut.png')
    render(img, cfg, 0).save(f"{outdir}/{cfg['out']}_0.png"); render(img, cfg, 0.018).save(f"{outdir}/{cfg['out']}_1.png"); render(img, cfg, 0.009).save(f"{outdir}/{cfg['out']}_h.png")
    print('ok', name, img.size)
