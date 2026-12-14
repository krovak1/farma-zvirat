"""Rotující lopatky větrných mlýnů: vymaže lopatky z pozadí (LaMa) a uloží je jako samostatný sprite.
python3 sails.py   (pracuje nad art/<room>_bg.png; spouštět jen jednou na čisté pozadí, záloha *_bg_orig.png)"""
import cv2, numpy as np, math, os, shutil, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from clean import clean
ART = os.path.join(os.path.dirname(__file__), '..', '..', 'art')

def arm_poly(hub, th, u0, u1, v0, v1):
    c, s = math.cos(th), math.sin(th)
    pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    return np.array([[hub[0] + u*c - v*s, hub[1] + u*s + v*c] for u, v in pts], np.int32)

def run(room, name, hub, th0, L, sail_w, r0, sprite_name, inner=60, tower=None, axis_off=0):
    bgp = f'{ART}/{room}_bg.png'; orig = f'{ART}/{room}_bg_orig.png'
    if not os.path.exists(orig): shutil.copy(bgp, orig)
    img = cv2.imread(orig)
    m = np.zeros(img.shape[:2], np.uint8); core = np.zeros_like(m); tight = np.zeros_like(m)
    for k in range(4):
        th = math.radians(th0 + 90 * k)
        cv2.fillPoly(m, [arm_poly(hub, th, r0, L + 16, -16, sail_w + 16)], 255)
        cv2.fillPoly(tight, [arm_poly(hub, th, r0 - 2, L + 5, -9, sail_w + 7)], 255)
        cv2.fillPoly(core, [arm_poly(hub, th, r0 + 6, L - 4, -4, sail_w - 2)], 255)
    cv2.circle(m, hub, r0, 0, -1); cv2.circle(tight, hub, r0, 0, -1); cv2.circle(core, hub, r0 + 4, 0, -1)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    src = img
    if tower is not None:
        poly = np.zeros(m.shape, np.uint8); cv2.fillPoly(poly, [np.array(tower, np.int32)], 255)
        ax = hub[0] + axis_off
        W = img.shape[1]; xs = np.arange(W); mx = np.clip((2 * ax - xs).astype(int), 0, W - 1)
        mir = img[:, mx]; mirm = m[:, mx]; mirp = poly[:, mx]
        ok = (m > 0) & (poly > 0) & (mirm == 0) & (mirp > 0)
        ok = cv2.erode(ok.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        src = img.copy(); src[ok] = mir[ok]
        m = np.where(ok, 0, m).astype(np.uint8)
        # horní tělo věže: dlaždice z čistého pásu cihel (y 625-665) se stejným zúžením
        def hw(y): return 65 + (y - 370) * (75 - 65) / 330.0
        ys, xs = np.where((m > 0) & (poly > 0))
        fill = np.zeros_like(m)
        for y, x in zip(ys, xs):
            if 372 <= y <= 500:
                k = (y - 372) % 56; ys_ = 616 + (k if k < 28 else 55 - k)
                xsrc = int(round(ax + (x - ax) * hw(ys_) / hw(y)))
                src[y, x] = img[ys_, xsrc]; fill[y, x] = 255
        m = np.where(fill > 0, 0, m).astype(np.uint8)
        # okraj zrcadlení změkčit
    out = clean(src, m)
    cv2.imwrite(bgp, out)
    # sprite: čtverec okolo středu (2x textura = 1:1 s bg)
    R = L + 24; x0, y0 = hub[0] - R, hub[1] - R
    def crop(a): return a[max(0, y0):hub[1] + R, max(0, x0):hub[0] + R]
    pad = lambda a, fill: cv2.copyMakeBorder(a, max(0, -y0), 0, max(0, -x0), 0, cv2.BORDER_CONSTANT, value=fill)
    o, c2 = crop(img), crop(out)
    diff = np.abs(o.astype(int) - c2.astype(int)).sum(2)
    a = np.clip((diff - 30) / 60.0, 0, 1)
    t = crop(tight).astype(float) / 255
    a = a * t
    a = np.maximum(a, crop(core).astype(float) / 255)
    b_, g_, r_ = [o[:, :, i].astype(int) for i in range(3)]
    notsky = ((b_ <= r_ + 8) & (g_ <= r_ + 10)).astype(float)       # nebe a listí pryč
    a = a * cv2.GaussianBlur(notsky, (0, 0), 0.6)
    # kořeny lopatek (u < inner) nahradit vlastními trámy
    yy, xx = np.mgrid[0:o.shape[0], 0:o.shape[1]]
    ru = np.hypot(xx - (hub[0] - max(0, x0)), yy - (hub[1] - max(0, y0)))
    a = np.where(ru < inner, 0, a)
    a = cv2.morphologyEx((a * 255).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    rgb = cv2.cvtColor(o, cv2.COLOR_BGR2RGB)
    alpha = a.copy()
    for k in range(4):                                                  # trámy od středu
        th = math.radians(th0 + 90 * k); c_, s_ = math.cos(th), math.sin(th)
        p0 = (int(hub[0] - max(0, x0) + c_ * 6), int(hub[1] - max(0, y0) + s_ * 6)); p1 = (int(p0[0] + c_ * (inner + 14)), int(p0[1] + s_ * (inner + 14)))
        cv2.line(rgb, p0, p1, (60, 34, 20), 15, cv2.LINE_AA); cv2.line(rgb, p0, p1, (128, 78, 40), 9, cv2.LINE_AA)
        cv2.line(alpha, p0, p1, 255, 15, cv2.LINE_AA)
    a = alpha
    rgba = np.dstack([rgb, a])
    Image.fromarray(rgba, 'RGBA').save(f'{ART}/{sprite_name}.png')
    print(room, 'ok', rgba.shape, 'hub stage', hub[0] / 2, hub[1] / 2)

if __name__ == '__main__':
    run('mlyn', 'mlyn', (580, 380), 20.2, 310, 80, 14, 'mlyn_lopatky', 62,
        tower=[(580, 182), (662, 366), (645, 370), (655, 700), (500, 700), (505, 370), (498, 366)], axis_off=2)
