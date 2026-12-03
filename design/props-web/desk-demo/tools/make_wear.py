# make_wear.py — карты второй итерации комнаты следователя из фото GEN76 (kie.ai, Nano Banana Pro); отзыв автора 02.12 (ART-130):
# «каждый объект — как дисковод», «однородный бамп разбавлять», стакан «зафейковать», рама доски «без затайленной текстуры», стена неоднороднее.
#   mon_front_*   — рамка монитора анфас (MB1): одна картинка на всю голову монитора, рамка модели ложится на рамку фото (разметка печатается);
#   mon_foot_*    — пластина ножки сверху (MF1); mon_plastic_* — плитка того же пластика (шея, корпус, спинка), 11 см без шва;
#   whisky_side   — жидкость со льдом за гранями стакана (GS1, вид сбоку на чёрном), развёрнута вокруг цилиндра (перед ±75° и его зеркало);
#   caustic       — каустика на столе (GC1, вид сверху на чёрном): накладка светом, сам стакан с фото вырезан;
#   frame_w_*     — дерево рамы доски (FW1): четыре разные полосы, по одной на планку, без повтора;
#   wall_w_*      — большой участок стены 3,2 × 1,8 м (WL1): цвет и крупная карта (шероховатость и маска силы рельефа).
# ORM: R — AO (1), G — шероховатость, B — маска силы мелкого рельефа (1 — полный, меньше — сглажен: затёртые места).
# Запуск: python tools/make_wear.py <gen76> <tex>
import sys, os
import numpy as np, cv2
GEN, OUT = sys.argv[1], sys.argv[2]
u8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
lum = lambda im: cv2.cvtColor(u8(im), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(0.4, s), borderType=cv2.BORDER_REFLECT)
rd = lambda n: cv2.imread(os.path.join(GEN, n)).astype(np.float32) / 255.0
def normal_from(h, k):
    h = np.ascontiguousarray(h, np.float32); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) * k; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) * k
    n = np.dstack([-gx, gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
n_img = lambda n: cv2.cvtColor(((n * 0.5 + 0.5) * 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR)
def ramp(n, k): t = np.arange(n, dtype=np.float32) / (n - 1); return np.clip(np.sin(np.pi * t) * k, 0, 1)
def tile2(f):
    h, w = f.shape[:2]; wx = ramp(w, 1.6).reshape(1, w, *([1] * (f.ndim - 2))); wy = ramp(h, 1.6).reshape(h, 1, *([1] * (f.ndim - 2)))
    g = f * wx + np.roll(f, w // 2, 1) * (1 - wx); return g * wy + np.roll(g, h // 2, 0) * (1 - wy)
def save(name, alb, nrm, rough, mask=None, q=92):
    cv2.imwrite(os.path.join(OUT, name + '_a.jpg'), u8(alb), [cv2.IMWRITE_JPEG_QUALITY, q])
    if nrm is not None: cv2.imwrite(os.path.join(OUT, name + '_n.png'), n_img(nrm), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    cv2.imwrite(os.path.join(OUT, name + '_orm.jpg'), u8(np.dstack([np.ones_like(rough) if mask is None else mask, rough, np.ones_like(rough)])), [cv2.IMWRITE_JPEG_QUALITY, q])
def box(dark, k=0.3): ys = np.where(dark.mean(1) > k)[0]; xs = np.where(dark.mean(0) > k)[0]; return xs[0], ys[0], xs[-1] + 1, ys[-1] + 1
def wear(a, zone=None, r0=0.6):                 # общий разбор «плоского» фото пластика: мелкий рельеф, шероховатость, маска силы рельефа
    g = lum(a)
    if zone is not None: g = np.where(zone, g, float(np.median(g[zone])))
    fine = g - blur(g, 2.0); big = blur(g, 5) - blur(g, 70)             # затёртые места на фото светлее и глаже: там рельеф слабее, блеск больше
    return normal_from(blur(fine, 0.6), 6.0), np.clip(r0 - 2.5 * big + 1.5 * np.abs(fine), 0.3, 0.9), np.clip(0.8 - 6.0 * big, 0.25, 1.0)

# ---------------- монитор: голова анфас
im = rd('MB1_monitor_front.png'); x0, y0, x1, y1 = box(im.mean(2) < 0.43); h = im[y0:y1, x0:x1]; H, W = h.shape[:2]
scr = (h[..., 0] > h[..., 2] * 1.25) & (h.mean(2) < 0.4); sx0, sy0, sx1, sy1 = box(scr, 0.5)
print('mon head', W, H, 'aspect', round(W / H, 4), '| screen uv: left', round(sx0 / W, 4), 'right', round(sx1 / W, 4), 'top', round(1 - sy0 / H, 4), 'bottom', round(1 - sy1 / H, 4))
bez = np.ones((H, W), bool); bez[sy0 - 6:sy1 + 6, sx0 - 6:sx1 + 6] = False; white = h.mean(2) > 0.5; med = np.median(h[bez & ~white], axis=0)
m = blur(white.astype(np.float32), 2.5)[..., None]; h = h * (1 - np.clip(m * 3, 0, 1)) + med * np.clip(m * 3, 0, 1)                 # белый фон за скруглёнными углами → цвет пластика
TW = 3072; TH = int(round(TW * H / W / 4) * 4); h = cv2.resize(h, (TW, TH), interpolation=cv2.INTER_AREA); bz = cv2.resize(bez.astype(np.uint8), (TW, TH)) > 0
nrm, rough, mask = wear(h, bz); save('mon_front', h, nrm, rough, mask); bez_med = float(np.median(lum(h)[bz])); print('mon bezel median', round(bez_med, 3))
# ---------------- монитор: пластина ножки сверху и плитка пластика
im = rd('MF1_monitor_foot.png'); x0, y0, x1, y1 = box(im.mean(2) < 0.43); f = im[y0:y1, x0:x1]; white = f.mean(2) > 0.42; med = np.median(f[~white], axis=0)
m = np.clip(blur(white.astype(np.float32), 3.0) * 3, 0, 1)[..., None]; f = f * (1 - m) + med * m; f = cv2.resize(f, (2048, int(round(2048 * f.shape[0] / f.shape[1] / 4) * 4)), interpolation=cv2.INTER_AREA)
f = f * (bez_med / float(np.median(lum(f))))                                                                                          # тон пластины — как у рамки: один множитель материала на обе
nrm, rough, mask = wear(f); save('mon_foot', f, nrm, rough, mask); print('mon foot', f.shape[1], f.shape[0])
c = f[f.shape[0] // 2 - 450:f.shape[0] // 2 + 450, 1024 - 450:1024 + 450]; lo = np.dstack([blur(c[..., k], 120) for k in range(3)]); c = tile2(c - lo * 0.6 + lo.reshape(-1, 3).mean(0) * 0.6); c = cv2.resize(c, (1024, 1024), interpolation=cv2.INTER_AREA)
nrm, rough, mask = wear(c); save('mon_plastic', c, nrm, rough, mask)

# ---------------- стакан: жидкость со льдом, развёртка вокруг цилиндра
s = rd('GS1_glass_side.png'); l = s.max(2); xs = np.where((l > 0.08).mean(0) > 0.02)[0]; cx = (xs[0] + xs[-1]) / 2; R = (xs[-1] - xs[0]) / 2 * 0.93; YT, YB = 1085, 1800
th = (np.linspace(-1, 1, 1024, dtype=np.float32)) * np.radians(58); mx = np.tile((cx + R * np.sin(th))[None, :], (512, 1)).astype(np.float32); my = np.tile(np.linspace(YT, YB, 512, dtype=np.float32)[:, None], (1, 1024))
w = cv2.remap(s, mx, my, cv2.INTER_LINEAR); w = np.hstack([w, w[:, ::-1]]); cv2.imwrite(os.path.join(OUT, 'whisky_side.jpg'), u8(w), [cv2.IMWRITE_JPEG_QUALITY, 93]); print('whisky side', w.shape, 'mean', (w.reshape(-1, 3).mean(0)[::-1] * 255).round())
# блики пустой части стакана (над жидкостью, с кромкой и льдом над поверхностью): тот же снимок на чёрном, развёрнут так же — накладывается сложением цвета
ys = np.where((l > 0.08).mean(1) > 0.02)[0]; Y0 = ys[0] - 6; my = np.tile(np.linspace(Y0, YT, 640, dtype=np.float32)[:, None], (1, 1024)); mx = np.tile((cx + (R / 0.93 * 0.985) * np.sin(th))[None, :], (640, 1)).astype(np.float32)
hl = cv2.remap(s, mx, my, cv2.INTER_LINEAR); hl = np.clip((hl - 0.03) / 0.97, 0, 1) * np.clip(0.35 + (1 - np.linspace(0, 1, 640, dtype=np.float32)) / 0.3, 0, 1)[:, None, None];      # к зеркалу жидкости блики слабее: иначе верх виски белеет
hl = np.hstack([hl, hl[:, ::-1]]); cv2.imwrite(os.path.join(OUT, 'glass_hl.jpg'), u8(hl), [cv2.IMWRITE_JPEG_QUALITY, 93]); print('glass highlights', hl.shape, 'rim row', Y0)
# ---------------- каустика: веер света от стакана по столу (стакан с фото вырезан)
c = rd('GC1_caustic.png'); l = c.max(2); ring = l[:, 150:1000] > 0.45; rx0, ry0, rx1, ry1 = box(ring, 0.03); gr = (ry1 - ry0) / 2; gx, gy = 150 + rx0 + gr, (ry0 + ry1) / 2; ppm = gr / 0.038      # справа к кольцу примыкает веер — радиус берётся по высоте
print('caustic glass centre', round(gx), round(gy), 'r', round(gr), 'px per m', round(ppm))
LEN, WID = 0.22, 0.114; q = c[int(gy - WID / 2 * ppm):int(gy + WID / 2 * ppm), int(gx):int(gx + LEN * ppm)]; q = np.clip((q - 0.055) / 0.9, 0, 1)
hh, ww = q.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); d = np.hypot(xx, yy - hh / 2); q = q * np.clip((d - gr * 1.28) / (gr * 0.3), 0, 1)[..., None]
fade = np.clip((ww - xx) / (ww * 0.12), 0, 1) * np.clip(np.minimum(yy, hh - 1 - yy) / (hh * 0.1), 0, 1); q = q * fade[..., None]
q[..., 1] = np.clip(q[..., 1] * 1.3 + q[..., 2] * 0.06, 0, 1); q[..., 0] = np.maximum(q[..., 0], q[..., 2] * 0.1)      # фото вышло красно-оранжевым («лазер»): теплее к янтарю
q = cv2.resize(q, (1024, int(round(1024 * hh / ww / 4) * 4)), interpolation=cv2.INTER_AREA); q = q * 0.3 + blur(q, 4) * 0.4 + blur(q, 14) * 0.3; q = q * (np.clip((1 - np.linspace(0, 1, q.shape[1], dtype=np.float32)) / 0.5, 0, 1) ** 1.3)[None, :, None] * np.clip((0.82 - np.abs(np.linspace(-1, 1, q.shape[0], dtype=np.float32))) / 0.3, 0, 1)[:, None, None]; cv2.imwrite(os.path.join(OUT, 'caustic.jpg'), u8(q), [cv2.IMWRITE_JPEG_QUALITY, 93]); print('caustic', q.shape, 'plane m', LEN, WID)

# ---------------- рама доски: четыре полосы дерева, у каждой планки своя (снимок — 1,65 × 0,92 м)
wd = rd('FW1_frame_wood.png'); PPM = wd.shape[1] / 1.65; RH = int(round(0.06 * PPM)); rows = [wd[y:y + RH] for y in (int(a) for a in sys.argv[3].split(','))] if len(sys.argv) > 3 else [wd[y:y + RH] for y in (80, 1620, 2240, 2840)]
at = np.vstack([cv2.resize(r, (4096, 148), interpolation=cv2.INTER_AREA) for r in rows]); g = lum(at); fine = g - blur(g, 1.6); big = blur(g, 6) - blur(g, 60)
save('frame_w', at, normal_from(blur(fine, 0.5), 4.0), np.clip(0.4 + 1.6 * big + 1.4 * np.abs(fine), 0.25, 0.8)); print('frame atlas', at.shape, 'row m', 0.06, 'mean', (at.reshape(-1, 3).mean(0)[::-1] * 255).round())

# ---------------- стена: большой участок с неровной покраской
wl = rd('WL1_wall.png'); Hh, Ww = wl.shape[:2]
if len(sys.argv) > 4:                                                      # заплатка на резкое пятно: x0,y0,x1,y1,сдвиг x,сдвиг y
    px0, py0, px1, py1, sx, sy = (int(v) for v in sys.argv[4].split(',')); m = np.zeros((Hh, Ww), np.float32); m[py0:py1, px0:px1] = 1; m = blur(m, 60)[..., None]; wl = wl * (1 - m) + np.roll(np.roll(wl, -sx, 1), -sy, 0) * m
wl = cv2.resize(wl, (4096, int(round(4096 * Hh / Ww / 4) * 4)), interpolation=cv2.INTER_AREA)
wl = np.clip(wl + 1.2 * np.dstack([blur(wl[..., k], 14) - blur(wl[..., k], 240) for k in range(3)]), 0, 1)      # пятна покраски на «плоском» фото едва видны — усилены вдвое
g = lum(wl); big = blur(g, 12) - blur(g, 220); mid = blur(g, 3) - blur(g, 30); big /= float(big.std()) + 1e-6; mid /= float(mid.std()) + 1e-6
save('wall_w', wl, None, np.clip(0.66 - 0.06 * big - 0.03 * mid, 0.45, 0.88), np.clip(0.5 + 0.3 * big + 0.16 * mid, 0.04, 1.0)); print('wall', wl.shape, 'mean', (wl.reshape(-1, 3).mean(0)[::-1] * 255).round(), 'big std', round(float(big.std()), 4))
