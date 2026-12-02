# make_phone.py — карты телефона бюро из фото GEN74 (kie.ai, Nano Banana Pro): корпус строго сверху без трубки (PT1) и трубка сверху (PH1).
# Фото сняты плоско, без света и теней: цвет как есть, мелкий рельеф — из перепадов яркости, шероховатость — пыль матовее, клавиши глаже.
#   ph_top_*     — верх корпуса целиком одной картинкой (19 × 23,2 см): панель, клавиши, экранчик, лампа, гнёзда трубки, решётка;
#   ph_hand_*    — спинка трубки (вид сверху), белый фон фото закрашен цветом пластика;
#   ph_plastic_* — чистый пластик корпуса плиткой 3,2 см без шва (бока корпуса и трубки).
# ORM: G — шероховатость. Запуск: python tools/make_phone.py <gen74> <tex>
import sys, os
import numpy as np, cv2
GEN, OUT = sys.argv[1], sys.argv[2]
u8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
lum = lambda f: cv2.cvtColor(u8(f), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(0.4, s))
def normal_from(h, k):
    h = np.ascontiguousarray(h, np.float32); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) * k; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) * k
    n = np.dstack([-gx, gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
n_img = lambda n: cv2.cvtColor(((n * 0.5 + 0.5) * 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR)
def ramp(n, k): t = np.arange(n, dtype=np.float32) / (n - 1); return np.clip(np.sin(np.pi * t) * k, 0, 1)
def tile2(f):
    h, w = f.shape[:2]; wx = ramp(w, 1.6).reshape(1, w, *([1] * (f.ndim - 2))); wy = ramp(h, 1.6).reshape(h, 1, *([1] * (f.ndim - 2)))
    g = f * wx + np.roll(f, w // 2, 1) * (1 - wx); return g * wy + np.roll(g, h // 2, 0) * (1 - wy)
def save(name, alb, nrm, rough, q=93):
    cv2.imwrite(os.path.join(OUT, name + '_a.jpg'), u8(alb), [cv2.IMWRITE_JPEG_QUALITY, q]); cv2.imwrite(os.path.join(OUT, name + '_n.png'), n_img(nrm), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    cv2.imwrite(os.path.join(OUT, name + '_orm.jpg'), u8(np.dstack([np.zeros_like(rough), rough, np.ones_like(rough)])), [cv2.IMWRITE_JPEG_QUALITY, q])
def bbox(im, sel=None):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0; dark = g < 0.45
    if sel is not None: dark[:, :sel[0]] = False; dark[:, sel[1]:] = False
    rows = np.where(dark.mean(1) > 0.04)[0]; cols = np.where(dark[rows[0]:rows[-1]].mean(0) > 0.04)[0]; return cols[0], rows[0], cols[-1] + 1, rows[-1] + 1

# ---------------- верх корпуса
im = cv2.imread(os.path.join(GEN, 'PT1_phone_top.png')); H, W = im.shape[:2]; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
dark = g < 0.45; rows = np.where(dark.mean(1) > 0.5)[0]; cols = np.where(dark[rows[0]:rows[-1]].mean(0) > 0.5)[0]; x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
print('top box', x0, y0, x1, y1, 'aspect', round((x1 - x0) / (y1 - y0), 4))
TW = 2048; TH = int(round(TW / 0.8174 / 4) * 4); f = cv2.resize(im[y0:y1, x0:x1], (TW, TH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
zone = np.ones((TH, TW), bool); e = int(TW * 0.06); zone[e:-e, e:-e] = False; wh = zone & (f.mean(2) > 0.45); f[wh] = np.median(f[zone & ~wh], axis=0)      # скруглённые углы: белый фон закрашен
for _ in range(4): f = cv2.bilateralFilter(f, 11, 0.1, 6)      # на фото у панели мелкое зерно «под кожу» (автор: пластик гладкий) — сглажено, кромки клавиш, цифры и пыль целы
# чистый пластик: плитка из гладкого места под клавишами
t = f[int(TH * 0.83):int(TH * 0.97), int(TW * 0.55):int(TW * 0.72)]; t = cv2.resize(t, (512, 512), interpolation=cv2.INTER_AREA); lo = np.dstack([blur(t[..., c], 90) for c in range(3)]); t = np.clip(t / (lo + 1e-4) * lo.reshape(-1, 3).mean(0), 0, 1); t = tile2(t)
tg = lum(t); tf = tg - blur(tg, 1.6); save('ph_plastic', t, normal_from(blur(tf, 0.5), 5.0), np.clip(0.5 + 1.5 * np.abs(tf) + 3.0 * (blur(tg, 3) - tg.mean()), 0.3, 0.85))
mx, mn = f.max(2), f.min(2); hue = ((f[..., 0] > f[..., 2] * 1.3) | ((f[..., 2] > f[..., 0] * 1.6) & (f[..., 2] > f[..., 1] * 1.6))).astype(np.float32); sat = blur(np.clip(((mx - mn) / (mx + 1e-3) - 0.3) / 0.15, 0, 1) * hue, 2.0)[..., None]; fa = np.clip(f * (1 + 1.1 * sat), 0, 1) ** 1.6 * 1.25      # чёрный пластик темнее, цифры и значки почти не теряют: кривая вместо общего множителя (иначе панель под тёплой лампой уходит в коричневое)
fa = np.clip(fa, 0, 1)
# служебные клавиши: на фото они серо-синие и под тёплой лампой читались серыми — тело клавиши перекрашено в синий бюро (#1C346E, светлее под множитель материала), пыль и белые значки сохранены
BLUE = np.array([0.85, 0.32, 0.16], np.float32)
for u0, u1 in ((0.427, 0.535), (0.561, 0.666), (0.694, 0.8), (0.825, 0.933)):
    xa, xb, ya, yb = int(TW * u0), int(TW * u1), int(TH * 0.248), int(TH * 0.300); q = f[ya:yb, xa:xb]; l = q.mean(2); body = blur(((l < 0.5) & (q[..., 0] > q[..., 2] * 1.15)).astype(np.float32), 1.5)[..., None]; lm = float(np.median(l[l < 0.5]))
    fa[ya:yb, xa:xb] = fa[ya:yb, xa:xb] * (1 - body) + np.clip(BLUE * (l[..., None] / lm) ** 1.2, 0, 1) * body
g = lum(f); fine = g - blur(g, 2.0); dust = np.clip((blur(g, 3) - blur(g, 36)) * 9, 0, 1); bright = np.clip((g - 0.4) / 0.25, 0, 1)      # цифры и экранчик — без «рельефа»
save('ph_top', fa, normal_from(blur(fine, 0.6) * (1 - bright), 6.0), np.clip(0.5 + 0.3 * dust + 1.4 * np.abs(fine) - 0.12 * bright, 0.22, 0.9))
cv2.imwrite(os.path.join(OUT, '_ph_top_view.jpg'), u8(f), [cv2.IMWRITE_JPEG_QUALITY, 88])

# ---------------- трубка: левый вид (сверху)
im = cv2.imread(sys.argv[3] if len(sys.argv) > 3 else os.path.join(GEN, 'PH1_handset.png'));      # третий параметр — фото трубки с износом (GEN76 PH2, автор 02.12: «не хватает лёгкой потёртости»)
H, W = im.shape[:2]; x0, y0, x1, y1 = bbox(im, (0, W // 2))
print('handset box', x0, y0, x1, y1, 'w/h', round((x1 - x0) / (y1 - y0), 4))
h = im[y0:y1, x0:x1].astype(np.float32) / 255.0; hw = int(round(1536 * (x1 - x0) / (y1 - y0) / 4) * 4); h = cv2.resize(h, (hw, 1536), interpolation=cv2.INTER_AREA)
bg = blur((h.mean(2) > 0.42).astype(np.float32), 2.0) > 0.02; fill = np.median(h[~bg], axis=0); m = blur(bg.astype(np.float32), 3.0)[..., None]; h = h * (1 - m) + fill * m; h = np.minimum(h, fill * 1.3); h = h * 0.3 + h.mean(2, keepdims=True) * 0.7      # белый фон → цвет пластика; светлая кайма у края фото срезана
g = lum(h); fine = g - blur(g, 2.0); save('ph_hand', h, normal_from(blur(fine, 0.6), 5.0), np.clip(0.42 + 1.4 * np.abs(fine) + 2.0 * (blur(g, 4) - blur(g, 40)), 0.22, 0.8))
big = blur(g, 6) - blur(g, 60); cv2.imwrite(os.path.join(OUT, 'ph_hand_orm.jpg'), u8(np.dstack([np.clip(0.8 - 6.0 * big, 0.25, 1.0), np.clip(0.42 + 1.4 * np.abs(fine) + 2.0 * (blur(g, 4) - blur(g, 40)), 0.22, 0.8), np.ones_like(g)])), [cv2.IMWRITE_JPEG_QUALITY, 93])      # синий канал — маска силы рельефа (затёртые места глаже)
print('mean top', round(float(lum(f).mean()), 3), 'plastic', round(float(tg.mean()), 3), 'hand', round(float(g.mean()), 3), 'hand size', hw, 1536)
