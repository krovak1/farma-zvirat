"""Cutout loutka pro prasata z konceptových listů (stejné rozložení dílů).
python3 rigchar.py <napoleon|prase> <výstupní složka> [--preview]"""
import sys, json, os, math
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

OX, OY = 720, 170          # počátek výřezu v listu (2x náhled -> /2)
BOX_STD = {  # (x0,y0,x1,y1) v souřadnicích 2x výřezu
 'head': (250, 40, 495, 268), 'torso': (272, 262, 482, 582),
 'uarm_l': (212, 308, 292, 432), 'larm_l': (165, 428, 252, 530), 'hand_l': (158, 498, 214, 575),
 'uarm_r': (470, 310, 556, 436), 'larm_r': (508, 438, 574, 548), 'hand_r': (512, 524, 570, 592),
 'uleg_l': (268, 570, 354, 716), 'uleg_r': (388, 576, 474, 718),
 'lleg_l': (238, 718, 340, 880), 'lleg_r': (404, 722, 476, 892),
}
BOX_BYS = {
 'head': (290, 20, 425, 182), 'torso': (283, 175, 452, 458),
 'uarm_l': (230, 220, 282, 322), 'larm_l': (180, 330, 246, 418), 'hand_l': (163, 395, 216, 466),
 'uarm_r': (460, 222, 527, 332), 'larm_r': (494, 338, 542, 432), 'hand_r': (488, 410, 546, 492),
 'uleg_l': (272, 458, 352, 588), 'uleg_r': (384, 462, 458, 590),
 'lleg_l': (235, 590, 332, 738), 'lleg_r': (394, 590, 458, 748),
}
BOX_OPI = {
 'head': (255, 20, 430, 215), 'torso': (270, 200, 450, 470),
 'uarm_l': (200, 235, 278, 348), 'larm_l': (148, 350, 240, 478), 'hand_l': None,
 'uarm_r': (458, 235, 535, 348), 'larm_r': (495, 352, 575, 498), 'hand_r': None,
 'uleg_l': (262, 475, 340, 605), 'uleg_r': (376, 478, 450, 605),
 'lleg_l': (225, 610, 330, 770), 'lleg_r': (385, 612, 460, 772),
}
LAYOUT = {'opi': (BOX_OPI, 880, 180), 'std': (BOX_STD, 720, 170), 'bys': (BOX_BYS, 880, 180)}
CHARS = {
 'ludva':    dict(layout='std', sheet='chars/koncept_ludva.jpg', canvas=(200, 270), feet=268, height=250, thr=34, base='ludva', eyes=[(26, 56), (58, 56)], erad=(8, 5)),
 'hospodsky':dict(layout='std', sheet='chars/koncept_hospodsky.jpg', canvas=(220, 262), feet=260, height=252, thr=34, base='hospodsky', eyes=[(17, 45), (42, 45)], erad=(8, 5), recolor=True, prop=dict(side='r', box=(1015,205,1082,280), dx=-14, dy=-6)),
 'opilec':   dict(layout='opi', sheet='chars/koncept_opilec.jpg', canvas=(200, 280), feet=278, height=262, thr=34, base='opilec', tilt=2.0,
                  prop=dict(side='r', box=(1204, 208, 1264, 276), dx=-12, dy=-48)),
 'byznysak': dict(layout='bys', sheet='chars/koncept_byznysak.jpg', canvas=(200, 300), feet=298, height=280, thr=34, base='kalous', eyes=[(11, 41), (31, 41)], erad=(5, 4), tipsy=True, prop_always=False, prop=dict(side='r', box=(1183,330,1240,395), dx=-14, dy=-6)),
 'napoleon': dict(sheet='chars/koncept_napoleon.jpg', canvas=(260, 340), feet=337, height=336, thr=40, eyes=[(53, 60), (74, 59)], erad=(7, 4)),
 'prase':    dict(sheet='chars/koncept_prase.jpg',    canvas=(220, 300), feet=297, height=280, thr=34, legup=58, fixhips=True, eyes=[(32, 63), (72, 63)], erad=(6, 5)),
}

def cut(A, name, thr, layout='std'):
    box, OX, OY = LAYOUT[layout]
    x0, y0, x1, y1 = [int(v / 2) for v in box[name]]
    x0 += OX; x1 += OX; y0 += OY; y1 += OY
    sub = A[y0:y1, x0:x1]
    edge = np.concatenate([sub[0], sub[-1], sub[:, 0], sub[:, -1]])
    bg = np.median(edge, axis=0)
    d = np.sqrt(((sub - bg) ** 2).sum(2))
    fg = d > thr
    fg = ndi.binary_opening(fg, iterations=2)          # odstraní tenké spojky/popisky
    fg = ndi.binary_closing(fg, iterations=2)
    fg = ndi.binary_fill_holes(fg)
    lab, n = ndi.label(fg)
    sizes = ndi.sum(fg, lab, range(1, n + 1))
    keep = lab == (1 + int(np.argmax(sizes)))
    keep = ndi.binary_fill_holes(keep)
    keep = ndi.binary_erosion(keep, iterations=1)
    m = Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))
    rgba = Image.fromarray(sub.astype(np.uint8)).convert('RGBA'); rgba.putalpha(m)
    return rgba.crop(rgba.getbbox())

def cut_all(cfg):
    A = np.asarray(Image.open(cfg['sheet']).convert('RGB')).astype(np.float32)
    lay = cfg.get('layout', 'std')
    return {k: (Image.new('RGBA', (2, 2), (0, 0, 0, 0)) if LAYOUT[lay][0][k] is None else cut(A, k, cfg['thr'], lay)) for k in BOX_STD}

def rotate_about(im, deg, pivot):
    """otočí obrázek kolem pivotu (lokální px); vrací (obraz, offset pivotu v novém obraze)"""
    import math
    w, h = im.size
    pad = int(max(w, h) * 1.2)
    big = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); big.paste(im, (pad, pad))
    c = (pivot[0] + pad, pivot[1] + pad)
    r = big.rotate(-deg, resample=Image.BICUBIC, center=c)
    return r, c

def build(P, breath=0.0, prop=None, legup=58, phi=None):
    """složí loutku na velké plátno; vrací (obraz, bod chodidel)"""
    W, H = 700, 900
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    T = P['torso']; tx = W // 2 - T.width // 2; ty = 260 - int(2.5 * breath) + (0 if phi is None else int(3 * math.cos(4 * math.pi * phi)))
    def put(img, x, y, deg=0.0, pivot=None):
        if deg:
            img, c = rotate_about(img, deg, pivot or (img.width / 2, 0))
            cv.alpha_composite(img, (int(x - c[0]), int(y - c[1])))
        else:
            cv.alpha_composite(img, (int(x), int(y)))
    def topx(im, rows=6):
        a = np.asarray(im)[:rows, :, 3]; xs = np.nonzero(a.max(0) > 60)[0]
        return xs.mean() if len(xs) else im.width / 2
    ov = 9
    # nohy (vzadu) - řetěz horní+dolní noha otáčený kolem kyčle
    legs = {}
    sw = 0.0 if phi is None else math.sin(2 * math.pi * phi)
    for side, sx, sg in (('l', 0.30, 1), ('r', 0.70, -1)):
        u, l = P['uleg_' + side], P['lleg_' + side]
        ux = tx + T.width * sx; uy = ty + T.height - legup
        ang = 0.0 if phi is None else 13 * sw * sg
        lift = 0.0 if phi is None else 7 * max(0.0, math.cos(2 * math.pi * phi) * sg)
        chain = Image.new('RGBA', (220, 420), (0, 0, 0, 0)); cx = 110
        chain.alpha_composite(l, (int(cx - topx(l)), u.height - 18))
        chain.alpha_composite(u, (int(cx - topx(u)), 0))
        rc, c = rotate_about(chain, ang, (cx, 4))
        cv.alpha_composite(rc, (int(ux - c[0]), int(uy - c[1] - lift)))
        legs[side] = (ux, uy + u.height + l.height - 18 - lift)
    # ruce: horní paže za trupem (zakryje kloubový disk), předloktí + ruka před trupem
    swing = {'l': -2.2 * breath, 'r': 2.2 * breath}
    if phi is not None:
        swing = {'l': -14 * math.sin(2 * math.pi * phi), 'r': 14 * math.sin(2 * math.pi * phi)}
    front = []
    for side, sx, inward in (('l', 0.07, 5), ('r', 0.93, -5)):
        ua, la, ha = P['uarm_' + side], P['larm_' + side], P['hand_' + side]
        sh = (tx + T.width * sx + inward, ty + 28)
        ang = swing[side]; cx = 150
        back = Image.new('RGBA', (300, 520), (0, 0, 0, 0)); fr = Image.new('RGBA', (300, 520), (0, 0, 0, 0))
        fr.alpha_composite(ha, (int(cx - topx(ha)), ua.height + la.height - 2 * ov))
        fr.alpha_composite(la, (int(cx - topx(la)), ua.height - ov))
        if prop and prop['side'] == side:
            fr.alpha_composite(prop['img'], (int(cx - topx(ha) + prop['dx']), ua.height + la.height - 2 * ov + prop['dy']))
        back.alpha_composite(ua, (int(cx - topx(ua)), 0))
        rb, c = rotate_about(back, ang, (cx, 4)); rf, _ = rotate_about(fr, ang, (cx, 4))
        pos = (int(sh[0] - c[0]), int(sh[1] - c[1]))
        cv.alpha_composite(rb, pos); front.append((rf, pos))
    cv.alpha_composite(T, (tx, ty))
    for rf, pos in front: cv.alpha_composite(rf, pos)
    # hlava
    Hd = P['head']
    hx = tx + T.width * 0.5 - Hd.width * 0.5; hy = ty + 14 - Hd.height + 2
    hr, hc = rotate_about(Hd, 1.0 * breath, (Hd.width / 2, Hd.height - 4))
    cv.alpha_composite(hr, (int(hx + Hd.width / 2 - hc[0]), int(hy + Hd.height - 4 - hc[1])))
    return cv, (W // 2, max(legs['l'][1], legs['r'][1]))

def render(P, cfg, breath, prop=None, tilt=0.0, phi=None):
    cv, foot = build(P, breath, prop, cfg.get('legup', 58), phi)
    if tilt:
        cv = cv.rotate(tilt, resample=Image.BICUBIC, center=(350, 700))
    bb = cv.getbbox(); crop = cv.crop(bb)
    s = cfg['height'] / crop.height
    crop = crop.resize((max(1, int(crop.width * s)), cfg['height']), Image.LANCZOS)
    cw, ch = cfg['canvas']
    out = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(crop, ((cw - crop.width) // 2, cfg['feet'] - crop.height))
    from shade import finish
    return finish(out, slivers=False)

def fix_pig_hips(P):
    """odstraní z trupu prasete kloubové kotouče (rameno, boky) - dotvoří je okolím"""
    import cv2
    t = np.asarray(P['torso']).copy(); H, W = t.shape[:2]
    rgb = np.ascontiguousarray(t[..., :3]); f = rgb.astype(np.float32) / 255
    mx = f.max(2); mn = f.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
    yy, xx = np.mgrid[0:H, 0:W]
    brown = (f[..., 0] > f[..., 1]) & (sat > .28) & (mx < .66) & (yy > .84 * H)
    pink = (f[..., 0] > .78) & (sat > .12) & (sat < .5) & (xx > .72 * W) & (yy < .45 * H)
    # levé rameno: nenápadnější kotouč u okraje
    pinkl = (f[..., 0] > .78) & (sat > .12) & (sat < .5) & (xx < .12 * W) & (yy < .45 * H)
    mk = ((brown | pink | pinkl) & (t[..., 3] > 200)).astype(np.uint8) * 255
    mk = cv2.dilate(mk, np.ones((3, 3), np.uint8), iterations=1)
    mk[t[..., 3] < 200] = 0
    t[..., :3] = cv2.inpaint(rgb, mk, 7, cv2.INPAINT_TELEA)
    P['torso'] = Image.fromarray(t); return P

def blink_head(head, eyes, rad):
    from PIL import ImageDraw
    a = np.asarray(head).astype(np.float32); out = head.copy(); d = ImageDraw.Draw(out)
    for (ex, ey) in eyes:
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        ring = (((xx - ex) / (rad[0] * 1.9)) ** 2 + ((yy - ey) / (rad[1] * 1.9)) ** 2 < 1) & (((xx - ex) / rad[0]) ** 2 + ((yy - ey) / rad[1]) ** 2 > 1.0) & (a[..., 3] > 200)
        px = a[ring][:, :3]; lum = px.mean(1)
        px = px[(lum > np.percentile(lum, 35)) & (lum < np.percentile(lum, 95))] if len(px) > 8 else px
        col = tuple(int(v) for v in np.median(px, 0)) + (255,) if len(px) else (226, 176, 138, 255)
        d.ellipse([ex - rad[0], ey - rad[1], ex + rad[0], ey + rad[1]], fill=col)
        d.line([ex - rad[0] + 1, ey + 1, ex + rad[0] - 1, ey + 1], fill=(58, 42, 38, 255), width=2)
    return out

def recolor_blue(P):
    import colorsys
    def to_blue(im, y0=0.0):
        a = np.asarray(im.convert('RGBA')).copy(); rgb = a[..., :3].astype(np.float32) / 255
        mx = rgb.max(2); mn = rgb.min(2); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        brown = (r > g) & (g >= b) & (sat > 0.32) & (mx < 0.62)       # tmavě hnědá = kalhoty
        yy = np.arange(a.shape[0])[:, None] / a.shape[0]
        sel = brown & (yy >= y0)
        # hnědá -> indigo (zachová stínování přes jas)
        v = mx
        tgt = np.stack([v * 0.62, v * 0.80, v * 1.15], -1).clip(0, 1)
        rgb[sel] = tgt[sel]
        a[..., :3] = (rgb * 255).astype(np.uint8); return Image.fromarray(a)
    for k in ('uleg_l', 'uleg_r'): P[k] = to_blue(P[k])
    P['torso'] = to_blue(P['torso'], 0.80)
    return P

if __name__ == '__main__':
    name, outdir = sys.argv[1], sys.argv[2]
    cfg = CHARS[name]; P = cut_all(cfg)
    if cfg.get('recolor'):
        P = recolor_blue(P)
    if cfg.get('fixhips'):
        P = fix_pig_hips(P)
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(f'chars/{name}_parts', exist_ok=True)
    for k, im in P.items(): im.save(f'chars/{name}_parts/{k}.png')
    base = cfg.get('base') or {'napoleon': 'bonifac', 'prase': 'septal'}[name]
    prop = None
    if cfg.get('prop'):
        pc = cfg['prop']; A = np.asarray(Image.open(cfg['sheet']).convert('RGB')).astype(np.float32)
        x0, y0, x1, y1 = pc['box']; sub = A[y0:y1, x0:x1]
        edge = np.concatenate([sub[0], sub[-1], sub[:, 0], sub[:, -1]]); bgc = np.median(edge, axis=0)
        fg = ndi.binary_fill_holes(ndi.binary_closing(np.sqrt(((sub - bgc) ** 2).sum(2)) > 40, iterations=2))
        lab, n = ndi.label(fg); keep = lab == (1 + int(np.argmax(ndi.sum(fg, lab, range(1, n + 1)))))
        keep = ndi.binary_erosion(keep, iterations=1)
        im = Image.fromarray(sub.astype(np.uint8)).convert('RGBA'); im.putalpha(Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)))
        prop = dict(img=im.crop(im.getbbox()), side=pc['side'], dx=pc['dx'], dy=pc['dy']); prop['img'].save(f'chars/{name}_prop.png')
    render(P, cfg, 0.0, prop if cfg.get('prop_always', True) else None, tilt=cfg.get('tilt', 0)).save(f'{outdir}/{base}_0.png')
    render(P, cfg, 1.0, prop if cfg.get('prop_always', True) else None, tilt=cfg.get('tilt', 0)).save(f'{outdir}/{base}_1.png')
    pp = prop if cfg.get('prop_always', True) else None
    render(P, cfg, 0.5, pp, tilt=cfg.get('tilt', 0)).save(f'{outdir}/{base}_h.png')
    if cfg.get('eyes'):
        Pb = dict(P); Pb['head'] = blink_head(P['head'], cfg['eyes'], cfg['erad'])
        render(Pb, cfg, 0.5, pp, tilt=cfg.get('tilt', 0)).save(f'{outdir}/{base}_b.png')
        if cfg.get('tipsy'): render(Pb, cfg, 0.5, prop, tilt=3.0).save(f'{outdir}/{base}_medb.png')
    if cfg.get('walk', True):
        for i in range(8): render(P, cfg, 0.0, pp, tilt=cfg.get('tilt', 0), phi=i / 8).save(f'{outdir}/{base}_walk_{i}.png')
    if cfg.get('tipsy'):
        render(P, cfg, 1.0, prop, tilt=3.0).save(f'{outdir}/{base}_med2.png')
        render(P, cfg, 0.5, prop, tilt=3.0).save(f'{outdir}/{base}_medh.png')
        render(P, cfg, 0.5, prop, tilt=3.0).save(f'{outdir}/{base}_med.png')
    print('ok', base)
