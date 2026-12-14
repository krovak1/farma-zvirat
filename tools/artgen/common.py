import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

def hexc(s):
    s = s.lstrip('#')
    return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))

def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def shade(c, f):
    return tuple(max(0, min(255, v * f)) for v in c)

FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

class Cv:
    """Plátno v herních jednotkách; kreslí se k-krát zvětšené a při uložení se zmenší (antialiasing)."""
    def __init__(self, w, h, k=3, out=2):
        self.w, self.h, self.k, self.out = w, h, k, out
        self.W, self.H = int(w * k), int(h * k)
        self.im = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        self._n = None

    # ---------- základ
    def noise(self):
        if self._n is None:
            rng = np.random.default_rng(7)
            n = np.zeros((self.H, self.W), np.float32)
            for s, wt in ((3, .35), (9, .4), (30, .25)):
                g = rng.standard_normal((self.H // s + 2, self.W // s + 2)).astype(np.float32)
                n += np.asarray(Image.fromarray(g, 'F').resize((self.W, self.H), Image.BICUBIC)) * wt
            n /= n.std() * 2.5
            self._n = n
        return self._n

    def P(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def _col(self, fill, w, h):
        if isinstance(fill[0], (int, float)):
            arr = np.empty((h, w, 3), np.float32)
            arr[:] = fill[:3]
            return arr
        a = np.array(fill[0][:3], np.float32)
        b = np.array(fill[1][:3], np.float32)
        if len(fill) > 2 and fill[2] == 'h':
            t = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
        else:
            t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        return np.broadcast_to(a + (b - a) * t, (h, w, 3)).copy()

    def _paint(self, mask, x0, y0, fill, tex=0.0, alpha=1.0, lock=False):
        w, h = mask.size
        arr = self._col(fill, w, h)
        if tex:
            n = self.noise()[y0:y0 + h, x0:x0 + w]
            arr = arr * (1 + tex * n[:, :, None])
        arr = np.clip(arr, 0, 255)
        if alpha < 1 or lock:
            m = np.asarray(mask, np.float32) * alpha
            if lock:
                reg = np.asarray(self.im.crop((x0, y0, x0 + w, y0 + h)).getchannel('A'), np.float32) / 255
                m = m * reg
            mask = Image.fromarray(m.astype(np.uint8), 'L')
        patch = Image.fromarray(arr.astype(np.uint8), 'RGB').convert('RGBA')
        patch.putalpha(mask)
        self.im.alpha_composite(patch, (x0, y0))

    def _box(self, pp, pad=2):
        x0 = max(int(min(p[0] for p in pp)) - pad, 0)
        y0 = max(int(min(p[1] for p in pp)) - pad, 0)
        x1 = min(int(max(p[0] for p in pp)) + pad + 1, self.W)
        y1 = min(int(max(p[1] for p in pp)) + pad + 1, self.H)
        return x0, y0, x1, y1

    # ---------- tvary
    def poly(self, pts, fill, tex=0.0, alpha=1.0, lock=False):
        pp = self.P(pts)
        x0, y0, x1, y1 = self._box(pp)
        if x1 <= x0 or y1 <= y0:
            return
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pp], fill=255)
        self._paint(m, x0, y0, fill, tex, alpha, lock)

    def rect(self, x, y, w, h, fill, **kw):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill, **kw)

    def ell(self, cx, cy, rx, ry, fill, rot=0.0, **kw):
        n = 40
        c, s = math.cos(rot), math.sin(rot)
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + ex * c - ey * s, cy + ex * s + ey * c))
        self.poly(pts, fill, **kw)

    def capsule(self, a, b, wd, fill, **kw):
        k = self.k
        pp = self.P([a, b])
        pad = int(wd * k) + 3
        x0, y0, x1, y1 = self._box(pp, pad)
        if x1 <= x0 or y1 <= y0:
            return
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        d = ImageDraw.Draw(m)
        p0 = (pp[0][0] - x0, pp[0][1] - y0)
        p1 = (pp[1][0] - x0, pp[1][1] - y0)
        r = wd * k / 2
        d.line([p0, p1], fill=255, width=max(1, int(wd * k)))
        for p in (p0, p1):
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)
        self._paint(m, x0, y0, fill, kw.get('tex', 0), kw.get('alpha', 1.0), kw.get('lock', False))

    def soft(self, cx, cy, rx, ry, fill, blur, alpha=1.0, lock=False):
        k = self.k
        pad = int(blur * k * 3)
        x0 = max(int((cx - rx) * k) - pad, 0); y0 = max(int((cy - ry) * k) - pad, 0)
        x1 = min(int((cx + rx) * k) + pad, self.W); y1 = min(int((cy + ry) * k) + pad, self.H)
        if x1 <= x0 or y1 <= y0:
            return
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).ellipse([(cx - rx) * k - x0, (cy - ry) * k - y0, (cx + rx) * k - x0, (cy + ry) * k - y0], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(blur * k))
        self._paint(m, x0, y0, fill, 0, alpha, lock)

    def shadow(self, pts, dx, dy, blur, alpha, color=(25, 35, 15), lock=False):
        k = self.k
        pp = self.P([(x + dx, y + dy) for x, y in pts])
        pad = int(blur * k * 3)
        x0, y0, x1, y1 = self._box(pp, pad)
        if x1 <= x0 or y1 <= y0:
            return
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pp], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(blur * k))
        self._paint(m, x0, y0, color, 0, alpha, lock)

    def glow(self, cx, cy, r, color, alpha=0.5, power=2.0, lock=False, ry=None):
        k = self.k
        ry = ry or r
        x0 = max(int((cx - r) * k), 0); y0 = max(int((cy - ry) * k), 0)
        x1 = min(int((cx + r) * k), self.W); y1 = min(int((cy + ry) * k), self.H)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.sqrt(((xx - cx * k) / (r * k)) ** 2 + ((yy - cy * k) / (ry * k)) ** 2)
        a = np.clip(1 - d, 0, 1) ** power * alpha
        self._paint(Image.fromarray((a * 255).astype(np.uint8), 'L'), x0, y0, color, 0, 1.0, lock)

    def text(self, x, y, s, size, fill, rot=0.0, font=FONT_B):
        k = self.k
        f = ImageFont.truetype(font, int(size * k))
        tmp = Image.new("L", (int(size * k * len(s) * 0.9) + 20, int(size * k * 1.6)), 0)
        ImageDraw.Draw(tmp).text((5, 5), s, font=f, fill=255)
        if rot:
            tmp = tmp.rotate(rot, expand=True, resample=Image.BICUBIC)
        x0, y0 = int(x * k), int(y * k)
        x0 = max(x0, 0); y0 = max(y0, 0)
        w = min(tmp.size[0], self.W - x0); h = min(tmp.size[1], self.H - y0)
        self._paint(tmp.crop((0, 0, w, h)), x0, y0, fill)

    def vignette(self, strength=0.5, color=(10, 8, 20), lock=True):
        k = self.k
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        d = np.sqrt(((xx - self.W / 2) / (self.W / 2)) ** 2 + ((yy - self.H / 2) / (self.H / 2)) ** 2)
        a = np.clip((d - 0.55) / 0.9, 0, 1) ** 1.6 * strength
        self._paint(Image.fromarray((a * 255).astype(np.uint8), 'L'), 0, 0, color, 0, 1.0, lock)

    def layer(self):
        c = Cv(self.w, self.h, self.k, self.out)
        c._n = self._n
        return c

    def merge(self, other):
        self.im.alpha_composite(other.im)

    def blur(self, px):
        self.im = self.im.filter(ImageFilter.GaussianBlur(px * self.k))

    def save(self, path, size=None):
        size = size or (int(self.w * self.out), int(self.h * self.out))
        self.im.resize(size, Image.LANCZOS).save(path, optimize=True)

# ---------- opakující se motivy
def foliage(cv, cx, cy, rx, ry, n, seed, dark, light, bsize=(5, 11), light_dir=(0.6, -0.8), tex=0.18):
    rnd = random.Random(seed)
    items = []
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r = math.sqrt(rnd.random())
        x, y = cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r
        nx, ny = (x - cx) / rx, (y - cy) / ry
        li = 0.5 + 0.5 * (nx * light_dir[0] + ny * light_dir[1]) / 1.4 + rnd.uniform(-.18, .18)
        items.append((li, x, y))
    items.sort()
    for li, x, y in items:
        li = max(0, min(1, li))
        s = rnd.uniform(*bsize)
        cv.ell(x, y, s, s * rnd.uniform(.7, 1), mix(dark, light, li), rot=rnd.uniform(0, 3), tex=tex)

def tufts(cv, n, x0, x1, y0, y1, seed, cols, h=(5, 11), w=1.4, lock=False):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        hh = h[0] + (h[1] - h[0]) * ((y - y0) / max(1, y1 - y0) * .6 + rnd.random() * .4)
        for _ in range(rnd.randint(3, 5)):
            lean = rnd.uniform(-hh * .45, hh * .45)
            c = rnd.choice(cols)
            bx = x + rnd.uniform(-2, 2)
            cv.poly([(bx - w / 2, y), (bx + w / 2, y), (bx + lean, y - hh * rnd.uniform(.7, 1.1))], c, lock=lock)

def flowers(cv, n, x0, x1, y0, y1, seed, cols, r=(1.2, 2.2)):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        rr = rnd.uniform(*r) * (0.7 + 0.5 * (y - y0) / max(1, y1 - y0))
        cv.ell(x, y, rr, rr * .8, rnd.choice(cols))
        cv.ell(x, y, rr * .35, rr * .3, (250, 215, 80))

def roof(cv, xb0, xb1, xt0, xt1, yb, yt, rows, base, seed=1, tw=9):
    rnd = random.Random(seed)
    cv.poly([(xb0, yb), (xb1, yb), (xt1, yt), (xt0, yt)], shade(base, .55))
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows
        y0 = yt + (yb - yt) * t0; y1 = yt + (yb - yt) * t1
        xl1 = xt0 + (xb0 - xt0) * t1; xr1 = xt1 + (xb1 - xt1) * t1
        xl0 = xt0 + (xb0 - xt0) * t0; xr0 = xt1 + (xb1 - xt1) * t0
        n = max(4, int((xr1 - xl1) / tw))
        off = (r % 2) * .5
        for i in range(-1, n + 1):
            u0 = (i + off) / n; u1 = (i + off + 1) / n
            xa = xl1 + (xr1 - xl1) * u0; xb = xl1 + (xr1 - xl1) * u1
            if xb < xl1 - 1 or xa > xr1 + 1:
                continue
            xa = max(xa, xl1 + (xl0 - xl1) * 0); xb = min(xb, xr1)
            xa = max(xa, xl1)
            if xb - xa < 1.5:
                continue
            f = rnd.uniform(.82, 1.12) * (0.92 + 0.14 * (1 - t1))
            c = shade(base, f)
            my = (y0 + y1) / 2
            cv.poly([(xa, y0 - .6), (xb, y0 - .6), (xb, y1 - 2.2), ((xa + xb) / 2 + 1, y1 + .4), ((xa + xb) / 2 - 1, y1 + .4), (xa, y1 - 2.2)], c, tex=.12)
            cv.poly([(xa, y1 - 2.6), (xb, y1 - 2.6), ((xa + xb) / 2 + 1, y1 + .2), ((xa + xb) / 2 - 1, y1 + .2)], shade(base, .62), alpha=.55)
