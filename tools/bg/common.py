import cv2, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from clean import lama, clean
U = os.environ.get('UPL', '/mnt/user-data/uploads/')
ART = os.path.join(os.path.dirname(__file__), '..', '..', 'art')
SRC = {'mlynv':'85b31fee','mlyn':'07633055','sklipek':'a33249fd','kaple':'79a0b950','chlev':'0a92089c',
       'sklep':'40a0e5f4','kancelar':'b3710904','rozcesti':'95c78fdc','stodola':'d11bf6d6','sypka':'3cebf847','dvorek':'5d4e45e3','hospoda':'de4f7c2a'}
K = 1920/2576          # originál -> 2x textura (stage = textura/2)
def load(room):
    return cv2.imread(f'{U}{SRC[room]}-image.jpg')
def erase(img, mask, grow=9):
    m = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grow*2+1,)*2))
    return clean(img, m)
def ell_mask(shape, parts):
    m = np.zeros(shape[:2], np.uint8)
    for (cx,cy,rx,ry) in parts: cv2.ellipse(m,(int(cx),int(cy)),(int(rx),int(ry)),0,0,360,255,-1)
    return m
def refine(img, rough, rect, grow=14):
    """GrabCut uvnitř rect; rough = hrubá maska objektu"""
    gc = np.full(img.shape[:2], cv2.GC_BGD, np.uint8)
    d = cv2.dilate(rough, np.ones((grow*2+1,)*2, np.uint8)); e = cv2.erode(rough, np.ones((grow*2+1,)*2, np.uint8))
    gc[d>0] = cv2.GC_PR_BGD; gc[rough>0] = cv2.GC_PR_FGD; gc[e>0] = cv2.GC_FGD
    bg = np.zeros((1,65)); fg = np.zeros((1,65))
    cv2.grabCut(img, gc, None, bg, fg, 5, cv2.GC_INIT_WITH_MASK)
    m = np.where((gc==cv2.GC_FGD)|(gc==cv2.GC_PR_FGD),255,0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n>1: m = np.where(lab==1+np.argmax(st[1:,cv2.CC_STAT_AREA]),255,0).astype(np.uint8)
    cnts,_ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(m,cnts,-1,255,-1)
    return m
def cutout(img, mask, pad=6):
    """-> (RGBA PIL ve velikosti 2x textury, anchor stage (x,y) = střed spodku)"""
    from PIL import Image
    ys,xs = np.where(mask>0); x0,x1,y0,y1 = xs.min()-pad, xs.max()+pad, ys.min()-pad, ys.max()+pad
    a = cv2.GaussianBlur(mask,(0,0),1.2)[y0:y1,x0:x1]
    rgba = np.dstack([cv2.cvtColor(img[y0:y1,x0:x1],cv2.COLOR_BGR2RGB), a])
    im = Image.fromarray(rgba,'RGBA'); w,h = im.size
    im = im.resize((max(1,round(w*K)),max(1,round(h*K))), Image.LANCZOS)
    return im, (round((x0+x1)/2*K/2), round((ys.max())*K/2))
def save_bg(room, img):
    from PIL import Image
    im = Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)).resize((1920,940), Image.LANCZOS)
    im.save(f'{ART}/{room}_bg.png')
