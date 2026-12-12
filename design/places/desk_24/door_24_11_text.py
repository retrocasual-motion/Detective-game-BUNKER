"""24-11: подпись Дэна на пломбе (SIG-D, probes/doc_aging/27/dansig_N.png) и печать листка «РЕЖИМ ТРЕВОГИ».
python door_24_11_text.py SRC OUT SIG.png "x,y x,y x,y x,y"(лист: ЛВ ПВ ПН ЛН) "x,y …"(место подписи на пломбе)
Координаты — в пикселях SRC. Чернила и краска умножаются на бумагу кадра, размытие — как у кадра."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src, out, sig, q1, q2 = sys.argv[1:6]
Q = lambda s: np.float32([[float(v) for v in p.split(',')] for p in s.split()])
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255; H, W = im.shape[:2]; k = W / 2336
def warp(layer, quad, sup=4):
    """слой 0…1 → в четырёхугольник кадра, с 4-кратным запасом"""
    x0, y0 = np.floor(quad.min(0)) - 4; x1, y1 = np.ceil(quad.max(0)) + 4; w, h = int(x1 - x0), int(y1 - y0)
    lh, lw = layer.shape; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [lw, 0], [lw, lh], [0, lh]]), (quad - [x0, y0]).astype(np.float32) * sup)
    a = cv2.warpPerspective(layer, M, (w * sup, h * sup), flags=cv2.INTER_AREA); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    return int(x0), int(y0), a
def ink(layer, quad, col, dens, blur):
    x, y, a = warp(layer, quad); a = cv2.GaussianBlur(a, (0, 0), blur)[..., None] * dens
    r = im[y:y + a.shape[0], x:x + a.shape[1]]; r[:] = r * (1 - a) + r * np.float32(col) * a
L = Image.new('L', (840, 1188), 0); d = ImageDraw.Draw(L)
def line(t, y, w):
    s = 40
    while ImageFont.truetype('arialbd.ttf', s + 2).getlength(t) < w: s += 2
    f = ImageFont.truetype('arialbd.ttf', s); d.text((420, y), t, 255, f, anchor='mm')
line('РЕЖИМ', 500, 560); line('ТРЕВОГИ', 680, 700)
ink(np.asarray(L).astype(np.float32) / 255, Q(q1), (.10, .10, .11), .93, .55 * k)
s = Image.open(sig).convert('RGBA'); ink(np.asarray(s)[..., 3].astype(np.float32) / 255, Q(q2), (.16, .20, .42), .95, .45 * k)
Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(out)
