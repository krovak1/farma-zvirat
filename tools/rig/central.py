"""Postavy z hlavní (střední) kresby konceptového listu: přirozené končetiny bez kloubů.
python3 central.py <ludva|hospodsky|napoleon|prase> <výstupní složka>"""
import sys, numpy as np, cv2
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
from shade import finish

CFG = {  # crop v pixelech listu, cílová výška v textuře, plátno, země (feet)
 'venda':    dict(sheet='koncept_inspektor.jpg', base='venda', crop=(340, 150, 740, 640), canvas=(200, 320), feet=308, height=290, thr=34, sat=.12),
 'napoleon': dict(sheet='koncept_napoleon', base='bonifac', crop=(405, 185, 700, 620), canvas=(260, 340), feet=337, height=326, thr=34, sat=.10),
 'prase':    dict(sheet='koncept_prase',     base='septal',  crop=(410, 185, 700, 620), canvas=(220, 300), feet=297, height=288, thr=32, sat=.14),
 'ludva':    dict(sheet='koncept_ludva',     base='ludva',   crop=(405, 190, 700, 620), canvas=(200, 270), feet=268, height=256, thr=32, sat=.14),
 'hospodsky':dict(sheet='koncept_hospodsky', base='hospodsky', crop=(425, 185, 725, 620), canvas=(220, 262), feet=260, height=250, thr=32, sat=.14),
}

def clean_leaders(arr, sat_max):
    g = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)
    bh = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    mk = ((bh > 38) & (hsv[..., 1] < sat_max * 255) & (g < 150)).astype(np.uint8) * 255
    mk = cv2.dilate(mk, np.ones((3, 3), np.uint8))
    return cv2.inpaint(arr, mk, 3, cv2.INPAINT_TELEA)

def cut(cfg):
    p = cfg['sheet'] if cfg['sheet'].endswith('.jpg') else f"chars/{cfg['sheet']}.jpg"
    im = Image.open(p).convert('RGB').crop(cfg['crop'])
    arr = clean_leaders(np.asarray(im).copy(), cfg['sat'])
    A = arr.astype(np.float32)
    edge = np.concatenate([A[:5].reshape(-1, 3), A[-5:].reshape(-1, 3), A[:, :5].reshape(-1, 3), A[:, -5:].reshape(-1, 3)])
    bg = np.median(edge, axis=0)
    d = np.sqrt(((A - bg) ** 2).sum(2))
    mx = A.max(2); sat = mx - A.min(2)
    m = d > cfg['thr']
    dark = d > 95
    yb = np.nonzero(dark.any(1))[0].max()
    band = np.zeros_like(m); band[max(0, yb - 26):] = True
    m &= ~(band & (mx > 170) & (sat < 60))
    m = ndi.binary_closing(m, iterations=1)
    lab, n = ndi.label(m); sizes = ndi.sum(m, lab, range(1, n + 1))
    m = lab == (1 + int(np.argmax(sizes)))
    # opening odstraní zbytky tenkých čar; rekonstrukce (do 6 px) vrátí tenké části (bič, hůl)
    core = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(core); sizes = ndi.sum(core, lab, range(1, n + 1))
    core = lab == (1 + int(np.argmax(sizes)))
    rec = core.copy()
    for _ in range(3): rec = ndi.binary_dilation(rec, iterations=2) & m
    holes = ndi.binary_fill_holes(rec) & ~rec
    hl, hn = ndi.label(holes)
    for i in range(1, hn + 1):
        ys = np.nonzero((hl == i).any(1))[0]
        if ys.max() < yb - 26: rec |= hl == i
    rec = ndi.binary_erosion(rec, iterations=1)
    a = Image.fromarray((rec * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
    rgba = Image.fromarray(arr).convert('RGBA'); rgba.putalpha(a)
    bb = rgba.getbbox(); cfg['_off'] = (bb[0], bb[1])
    return rgba.crop(bb)

def breathe(img, k):
    w, h = img.size; nh = int(h * (1 + k)); r = img.resize((w, nh), Image.LANCZOS)
    out = Image.new('RGBA', (w, h + 3), (0, 0, 0, 0)); out.alpha_composite(r, (0, h + 3 - nh)); return out

def render(img, cfg, k):
    s = cfg['height'] / img.height
    im = img.resize((max(1, int(img.width * s)), cfg['height']), Image.LANCZOS)
    im = breathe(im, k) if k else im
    cw, ch = cfg['canvas']; out = Image.new('RGBA', (max(cw, im.width + 10), ch), (0, 0, 0, 0))
    out.alpha_composite(im, ((out.width - im.width) // 2, cfg['feet'] - im.height))
    return finish(out)



def venda_frames(img, cfg, outdir):
    """idle (dýchání + mrknutí) a chůze (houpání, kývání, smykové vlnění nohou) z jediné pózy"""
    import math
    s = cfg['height'] / img.height
    base = img.resize((max(1, int(img.width * s)), cfg['height']), Image.LANCZOS)
    cw, ch = cfg['canvas']
    def place(im):
        out = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        out.alpha_composite(im, ((cw - im.width) // 2, cfg['feet'] - im.height)); return finish(out)
    # idle
    place(base).save(f'{outdir}/venda_idle.png')
    place(breathe(base, .02)).save(f'{outdir}/venda_idle2.png')
    # mrknutí: kůže přes oči (souřadnice v ořezu výřezu)
    ox, oy = cfg['_off']
    from PIL import ImageDraw
    bl = base.copy(); d = ImageDraw.Draw(bl)
    for ex, ey in ((216, 101), (246, 100)):                  # oči ve výřezu
        x = (ex - ox) * s; y = (ey - oy) * s
        d.ellipse([x - 7, y - 4.5, x + 7, y + 4.5], fill=(232, 190, 150, 255)); d.line([x - 6, y + 1, x + 6, y + 1], fill=(60, 44, 40, 255), width=2)
    place(breathe(bl, .01)).save(f'{outdir}/venda_idle3.png')
    # chůze: nohy jako dvě kosti (otáčení kolem boků), vzdálená ruka se vlní, tělo nadskakuje
    W, H = base.size
    P = lambda x, y: ((x - ox) * s, (y - oy) * s)            # souřadnice výřezu -> sprite
    hipx, hipy = P(207, 316); splitx = P(214, 0)[0]
    cutY = P(0, 316)[1]
    arr = np.asarray(base).astype(np.float32)
    alpha = arr[..., 3] / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    def soft(v, lo, hi): return np.clip((v - lo) / max(1e-6, hi - lo), 0, 1)
    # váhy
    w_front = (xx >= splitx).astype(np.float32)               # pravá noha (vpředu)
    w_back = 1 - w_front
    w_body = (yy < cutY).astype(np.float32)                   # tělo nad boky
    # vzdálená ruka: pás vpravo od vesty
    ax0, ay0 = P(262, 165); ay1 = P(0, 312)[1]
    arm = soft(xx, ax0 - 3, ax0 + 3) * soft(yy, ay0, ay0 + 6) * (1 - soft(yy, ay1 - 4, ay1))
    shx, shy = P(268, 172)
    def layer(w):
        l = arr.copy(); l[..., 3] = arr[..., 3] * w; return Image.fromarray(l.astype(np.uint8))
    leg_b = layer(w_back * (yy >= cutY - 3)); leg_f = layer(w_front * (yy >= cutY - 3))
    body = arr.copy(); body[..., 3] = arr[..., 3] * np.maximum(w_body, 0)
    for i in range(8):
        ph = i / 8; sn = math.sin(2 * math.pi * ph); cs = math.cos(2 * math.pi * ph)
        out = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        ox_c = (cw - W) // 2; oy_c = cfg['feet'] - H
        bob = abs(math.sin(2 * math.pi * ph)) * 3.5
        A = 15
        lb = leg_b.rotate(-A * sn, resample=Image.BICUBIC, center=(hipx, hipy))
        lf = leg_f.rotate(A * sn, resample=Image.BICUBIC, center=(hipx, hipy))
        # zdvih nohy, která jde dopředu
        lb = ImageChops_offset(lb, 0, -int(4 * max(0, -sn))); lf = ImageChops_offset(lf, 0, -int(4 * max(0, sn)))
        out.alpha_composite(lb, (ox_c, int(oy_c))); out.alpha_composite(lf, (ox_c, int(oy_c)))
        # tělo + vlnění vzdálené ruky (posun podle maxima kolem ramene)
        bd = body.copy()
        dx = (-9 * sn) * arm * soft(yy, shy, shy + 90)
        mapx = (xx - dx).astype(np.float32); mapy = yy.astype(np.float32)
        warped = cv2.remap(bd, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        bi = Image.fromarray(np.where(arm[..., None] > 0.01, warped, bd).astype(np.uint8))
        bi = bi.rotate(1.2 * sn, resample=Image.BICUBIC, center=(hipx, hipy))
        out.alpha_composite(bi, (ox_c, int(oy_c - bob)))
        finish(out).save(f'{outdir}/venda_walk_{i}.png')

def ImageChops_offset(im, dx, dy):
    from PIL import ImageChops
    return ImageChops.offset(im, dx, dy)

if __name__ == '__main__':
    name, outdir = sys.argv[1], sys.argv[2]; cfg = CFG[name]
    img = cut(cfg); img.save(f'chars/{name}_central.png')
    if name == 'venda':
        venda_frames(img, cfg, outdir); print('ok venda', img.size); sys.exit(0)
    for tag, k in (('0', 0), ('h', .009), ('1', .018)):
        render(img, cfg, k).save(f"{outdir}/{cfg['base']}_{tag}.png")
    print('ok', name, img.size)

