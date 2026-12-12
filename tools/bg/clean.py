"""Vymazání postav z malovaných pozadí (Gemini) pomocí GrabCut masky + LaMa inpaintingu.
Použití: python3 clean.py <číslo|all> [--masks]   (--masks = jen náhled masek)
Vstup: IN/<n>.jpg ; výstup: OUT/<n>.png   (cesty viz níže)"""
import sys, os, cv2, numpy as np
IN = os.environ.get('BG_IN', '/tmp/bgn/in')
OUT = os.environ.get('BG_OUT', '/tmp/bgn/out')
LAMA = os.environ.get('LAMA', '/tmp/lama/big-lama.pt')
# n -> seznam boxů (x0,y0,x1,y1) v pixelech originálu 2576 px široký; 'r' = jen obdélník (bez grabcut)
JOBS = {
 1: [(150,775,345,1185)],
 2: [(225,730,415,1135)],
 3: [(255,760,445,1150)],
 4: [(165,755,365,1155)],
 6: [(155,765,340,1155)],
 7: [(235,785,430,1195), (1850,540,2085,890,'r')],
 8: [(0,755,170,1155)],
 9: [(1245,780,1440,1195)],
 10: [(1095,645,1275,1005), (1705,785,2055,1180)],
 11: [(1515,785,1715,1200), (675,875,1305,1180)],
 12: [(775,620,1015,990), (1785,875,2075,1175), (1940,740,2135,1165), (880,75,1005,190)],
 13: [(710,800,910,1200), (1210,790,1455,1175), (1925,600,2115,950)],
}
def mask_for(img, box):
    x0,y0,x1,y1 = box[:4]
    m = np.zeros(img.shape[:2], np.uint8)
    if len(box) > 4 and box[4] == 'r':
        m[y0:y1, x0:x1] = 255; return m
    gc = np.full(img.shape[:2], cv2.GC_BGD, np.uint8)
    gc[y0:y1, x0:x1] = cv2.GC_PR_BGD
    w, h = x1-x0, y1-y0
    gc[y0+int(h*.1):y1-int(h*.04), x0+int(w*.2):x1-int(w*.2)] = cv2.GC_PR_FGD
    gc[y0+int(h*.3):y0+int(h*.7), x0+int(w*.4):x1-int(w*.4)] = cv2.GC_FGD
    bg = np.zeros((1,65)); fg = np.zeros((1,65))
    cv2.grabCut(img, gc, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
    m = np.where((gc==cv2.GC_FGD)|(gc==cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    # nechat jen největší komponentu a zaplnit díry
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        keep = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = np.where(lab==keep, 255, 0).astype(np.uint8)
    cnts,_ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(m, cnts, -1, 255, -1)
    return m
def build_mask(img, boxes):
    m = np.zeros(img.shape[:2], np.uint8)
    for b in boxes: m |= mask_for(img, b)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19,19)))
    return m
_model = None
def lama(crop, mask):
    global _model
    import torch
    if _model is None: _model = torch.jit.load(LAMA, map_location='cpu').eval()
    h, w = crop.shape[:2]; ph, pw = (8-h%8)%8, (8-w%8)%8
    c = np.pad(crop, ((0,ph),(0,pw),(0,0)), mode='reflect'); mk = np.pad(mask, ((0,ph),(0,pw)), mode='reflect')
    ti = torch.from_numpy(c[:,:,::-1].copy()).permute(2,0,1)[None].float()/255
    tm = torch.from_numpy((mk>127).astype(np.float32))[None,None]
    with torch.no_grad(): out = _model(ti, tm)[0].permute(1,2,0).numpy()
    return (np.clip(out,0,1)*255).astype(np.uint8)[:,:,::-1][:h,:w]
def clean(img, mask):
    ys, xs = np.where(mask>0)
    pad = 160
    x0,x1 = max(0,xs.min()-pad), min(img.shape[1], xs.max()+pad)
    y0,y1 = max(0,ys.min()-pad), min(img.shape[0], ys.max()+pad)
    crop, mk = img[y0:y1,x0:x1], mask[y0:y1,x0:x1]
    res = lama(crop, mk)
    soft = cv2.GaussianBlur(mk, (0,0), 3).astype(np.float32)[...,None]/255
    out = img.copy().astype(np.float32)
    out[y0:y1,x0:x1] = crop*(1-soft) + res*soft
    return out.astype(np.uint8)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    ids = list(JOBS) if sys.argv[1]=='all' else [int(sys.argv[1])]
    for n in ids:
        img = cv2.imread(f'{IN}/{n}.jpg')
        m = build_mask(img, JOBS[n])
        if '--masks' in sys.argv:
            ov = img.copy(); ov[m>0] = (0.5*ov[m>0] + [0,0,127]).astype(np.uint8)
            cv2.imwrite(f'{OUT}/mask_{n}.jpg', ov); continue
        # kroky po oblastech, aby crop nebyl zbytečně velký
        out = img
        for b in JOBS[n]:
            mb = np.zeros_like(m); mb |= (build_mask(img,[b]))
            out = clean(out, mb)
        cv2.imwrite(f'{OUT}/{n}.png', out); print('ok', n, flush=True)
