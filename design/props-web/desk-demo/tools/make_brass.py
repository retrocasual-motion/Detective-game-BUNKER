# make_brass.py — латунь стойки лампы из фото GEN75 BR1 (плитка сатиновой состаренной латуни с токарными рисками, без света и теней).
# Из фото: шероховатость (потёртые и затёртые пальцами места матовее), рельеф рисок и пятна потемнения (множитель цвета).
# lampbrass_orm.jpg (G — шероховатость), lampbrass_n.png, lampbrass_t.jpg (тон: 1 — чистая латунь, темнее — патина). Запуск: python tools/make_brass.py <gen75> <tex>
import sys, os
import numpy as np, cv2
GEN, OUT = sys.argv[1], sys.argv[2]
u8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(0.4, s))
def ramp(n, k): t = np.arange(n, dtype=np.float32) / (n - 1); return np.clip(np.sin(np.pi * t) * k, 0, 1)
def tile2(f):
    h, w = f.shape[:2]; wx = ramp(w, 1.6).reshape(1, w); wy = ramp(h, 1.6).reshape(h, 1)
    g = f * wx + np.roll(f, w // 2, 1) * (1 - wx); return g * wy + np.roll(g, h // 2, 0) * (1 - wy)
s = cv2.imread(os.path.join(GEN, 'BR1_brass_satin.png')).astype(np.float32) / 255.0; n = s.shape[0]; m = int(n * 0.03); s = cv2.resize(s[m:-m, m:-m], (1024, 1024), interpolation=cv2.INTER_AREA)
g = cv2.cvtColor(u8(s), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0; g = g / (blur(g, 260) + 1e-4) * g.mean(); g = tile2(g)
tone = np.clip(blur(g, 6) / np.percentile(blur(g, 6), 90), 0.55, 1.0)                       # пятна потемнения
fine = g - blur(g, 1.6); gy = cv2.Sobel(np.ascontiguousarray(blur(fine, 0.5)), cv2.CV_32F, 0, 1, ksize=3) * 9.0; gx = cv2.Sobel(np.ascontiguousarray(blur(fine, 0.5)), cv2.CV_32F, 1, 0, ksize=3) * 3.0
nrm = np.dstack([-gx, gy, np.ones_like(g)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
rough = np.clip(0.27 + 0.5 * (1 - tone) + 1.4 * np.abs(fine), 0.16, 0.7)
cv2.imwrite(os.path.join(OUT, 'lampbrass_t.jpg'), u8(tone), [cv2.IMWRITE_JPEG_QUALITY, 93])
cv2.imwrite(os.path.join(OUT, 'lampbrass_orm.jpg'), u8(np.dstack([np.zeros_like(rough), rough, np.ones_like(rough)])), [cv2.IMWRITE_JPEG_QUALITY, 93])
cv2.imwrite(os.path.join(OUT, 'lampbrass_n.png'), cv2.cvtColor(((nrm * 0.5 + 0.5) * 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])
print('rough mean', round(float(rough.mean()), 3), 'tone mean', round(float(tone.mean()), 3))
