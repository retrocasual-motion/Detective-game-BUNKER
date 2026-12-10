"""LV-A на образце AD-1, третья версия: тёмная панель коридора опускается до полос.
Стена над панелью отражается вниз (шов незаметен), яркость выравнивается по шву и плавно темнеет к полу;
где над панелью таблички и коробки — участок копируется вбок с соседней чистой стены со сдвигом по высоте."""
import sys
import numpy as np
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
H, W, _ = im.shape
L = im.mean(2)
R, G = im[..., 0], im[..., 1]
stripe = ((G - R) >= 8) & (G >= 38)

DOORS = [(686, 822), (1372, 1446), (1626, 1776)]
# грязные участки: (x0, x1, откуда брать — сдвиг по x)
DIRTY = [(466, 672, -200), (826, 876, 60), (1296, 1372, -90), (1540, 1582, -45), (1792, 2026, 395), (2070, 2186, 205)]
CLEAN = lambda x: 80 if 822 <= x < 1640 else 300

def med(a, k=41):
    out = a.copy()
    for x in range(W):
        w = a[max(0, x - k):x + k]; w = w[w > 0]
        if len(w): out[x] = int(np.median(w))
    return out

yp = np.zeros(W, int); ys = np.full(W, -1)
for x in range(W):
    d = np.diff(L[860:940, x]); yp[x] = int(np.argmin(d)) + 860
    s = np.where(stripe[yp[x] + 15:1500, x])[0]
    if len(s): ys[x] = s[0] + yp[x] + 15
bad = np.zeros(W, bool)
for a, b in DOORS: bad[a - 2:b + 2] = True
yp2 = yp.copy(); yp2[bad] = -1; yp2 = med(np.where(yp2 > 0, yp2, 0))
ys2 = ys.copy(); ys2[bad] = -1; ys2[ys2 < yp2 + 20] = -1; ys2 = med(np.where(ys2 > 0, ys2, 0))
def interp(pts, x0, x1):
    px, py = np.array(pts).T
    xs = np.arange(x0, x1); ys2[x0:x1] = np.round(np.interp(xs, px, py)).astype(int)
interp([(822, 1017), (950, 989), (1100, 968), (1250, 955), (1385, 947)], 822, 1372)
interp([(1446, 942), (1496, 942)], 1446, 1497)
interp([(1497, 977), (1560, 998), (1637, 1025)], 1497, 1626)
TOP = yp2 - 10
BOT = ys2 - 7
TOP[1448:1498] = 890; BOT[1448:1498] = 935
# у дверей медиана тянется с соседей — верх панели держим ровным
for a, b in DOORS:
    TOP[a - 2:a] = TOP[a - 8]; TOP[b:b + 2] = TOP[b + 8]
valid = np.array([not bad[x] and BOT[x] > TOP[x] + 10 for x in range(W)])

Ls = np.asarray(Image.fromarray(L.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) + 1
out = im.copy()
def fill(x):
    top, bot = TOP[x], BOT[x]; h = bot - top
    hs = min(h, CLEAN(x))
    band = im[top - hs:top, x][::-1]                      # отражение вниз от шва
    lum = Ls[top - hs:top, x][::-1]
    idx = (np.arange(h) % (2 * hs)); idx = np.where(idx < hs, idx, 2 * hs - 1 - idx)   # «пинг-понг», если панель выше
    seam = Ls[top - 2, x] * 0.97
    ramp = np.linspace(1.0, 0.86, h)
    v = band[idx] / lum[idx][:, None] * (seam * ramp)[:, None]
    return v
for x in range(W):
    if valid[x]:
        out[TOP[x]:BOT[x], x] = fill(x)
# грязные участки — копия соседней чистой стены вбок, со сдвигом по высоте панели
for a, b, dx in DIRTY:
    for x in range(a, b):
        if not valid[x]: continue
        xs_ = x + dx
        if xs_ >= W: xs_ = 2 * (W - 1) - xs_                 # отражение от края кадра
        step = -1 if dx > 0 and xs_ >= W - 1 else (1 if dx > 0 else -1)
        n = 0
        while not (0 <= xs_ < W and valid[xs_]) and n < 400: xs_ += step; n += 1
        if n >= 400: continue
        h = BOT[x] - TOP[x]; hs = BOT[xs_] - TOP[xs_]
        src = out[TOP[xs_]:BOT[xs_], xs_]
        t = np.linspace(0, hs - 1, h).astype(int)
        ma = out[TOP[a - 3]:BOT[a - 3], a - 3].mean(); mb = out[TOP[b + 3]:BOT[b + 3], b + 3].mean()
        t_ = (x - a) / max(1, b - a)
        k = (ma * (1 - t_) + mb * t_) / max(1.0, src.mean())        # средняя яркость — по краям участка
        out[TOP[x]:BOT[x], x] = src[t] * k
# вещи на стене — вернуть по маске (красная коробка; трубка и коробка справа)
red = (im[..., 0] - im[..., 1] > 35) & (im[..., 0] > 90)
keep = np.zeros((H, W), bool)
keep[900:990, 1520:1590] = red[900:990, 1520:1590]
keep[878:972, 2104:2150] = L[878:972, 2104:2150] < 40          # трубка до коробки (только сама трубка)
keep[972:1092, 2080:2172] = True                          # коробка
km = Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
keep = np.asarray(km) > 0
out[keep] = im[keep]
for x in range(W):
    if valid[x]: out[BOT[x]:BOT[x] + 2, x] *= 0.85        # кромка краски над полосами
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
print("ok")
