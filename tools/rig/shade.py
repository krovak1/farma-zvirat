"""Společné dokončení sprite: čistý měkký stín pod nohama + odstranění světlých zbytků stínu z listu."""
import numpy as np
from PIL import Image, ImageFilter

def clean_slivers(img, rows=0.07):
    """průhlednost pro světlé, málo sytě zbarvené pixely v nejnižších řádcích (zbytky stínu z konceptu)"""
    a = np.asarray(img).copy(); H = a.shape[0]
    ys = np.nonzero(a[..., 3].max(1) > 0)[0]
    if not len(ys): return img
    y1 = ys.max(); y0 = int(y1 - (y1 - ys.min()) * rows)
    rgb = a[..., :3].astype(np.float32); mx = rgb.max(2); sat = mx - rgb.min(2)
    m = (np.arange(H)[:, None] >= y0) & (mx > 185) & (sat < 55)
    a[..., 3][m] = 0
    return Image.fromarray(a)

def add_shadow(img, strength=0.2, width=0.46, height=0.055):
    img = img.convert('RGBA'); a = np.asarray(img)[..., 3]
    ys = np.nonzero(a.max(1) > 40)[0]
    if not len(ys): return img
    y1 = ys.max(); y0 = ys.min(); band = a[max(y0, y1 - 14): y1 + 1]
    xs = np.nonzero(band.max(0) > 40)[0]
    cx = float(xs.min() + xs.max()) / 2; fw = float(xs.max() - xs.min())
    full = np.nonzero(a.max(0) > 40)[0]; bw = float(full.max() - full.min())
    rx = max(fw * 0.62, bw * width); ry = float(max(4, (y1 - y0) * height))
    sh = Image.new('L', img.size, 0)
    from PIL import ImageDraw
    d = ImageDraw.Draw(sh); cy = y1 - ry * 0.35
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=int(255 * strength))
    sh = sh.filter(ImageFilter.GaussianBlur(float(max(1.5, ry * .45))))
    out = Image.new('RGBA', img.size, (0, 0, 0, 0)); out.putalpha(sh)
    out.paste((22, 16, 10, 255), mask=sh)
    out.alpha_composite(img)
    return out

def finish(img, slivers=True):
    if slivers: img = clean_slivers(img)
    return add_shadow(img)
