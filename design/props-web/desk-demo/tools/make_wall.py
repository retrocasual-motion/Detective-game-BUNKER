# make_wall.py — рельеф стены кабинета: карта нормалей и карта впадин для трёх видов тёмной стены.
# Замечание автора 03.12: стена «как просто заливка… должна читаться фактура, что это стена… рельеф… не переборщить».
# Рельеф считается как высота (м) и повторяется без шва (шум строится через преобразование Фурье — он периодичен сам по себе).
# Плитка — 2,4 × 2,4 м, 2048 точек (1,2 мм на точку); фото краски стены лежит с другим шагом (1,5 м), поэтому повтор не виден.
#   p — штукатурка под покраску: пологие волны, мазки кельмы, редкие раковины;
#   s — «шуба»: крупное зерно набрызга;
#   c — бетон по дощатой опалубке: следы досок, раковины, отверстия стяжек.
# Выход (в <tex>): wall_<v>_n.png — нормали (уклоны записаны с усилением ×4: материал делит обратно), wall_<v>_c.jpg — впадины темнее, выступы светлее.
# Запуск: python tools/make_wall.py <tex> p|s|c
import sys, os, numpy as np, cv2
TEX, VAR = sys.argv[1], sys.argv[2]; N, T = 2048, 2.4; PX = T / N; MM = 0.001
rng = np.random.default_rng({'p': 11, 's': 12, 'c': 13}[VAR])
fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij')
def pn(lo, hi, ax=1.0, ay=1.0):
    """Периодический шум с длиной волны от lo до hi (м); ax, ay — растяжение по осям (больше — длиннее вдоль оси). Отклонение = 1."""
    f = np.hypot(fx * ax, fy * ay); f1, f2 = T / hi, T / lo; w = np.exp(-((np.log(f + 1e-6) - np.log(np.sqrt(f1 * f2))) / (0.5 * np.log(f2 / f1) + 0.2)) ** 2); w[0, 0] = 0
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * w).real; return (a / a.std()).astype(np.float32)
def wblur(a, sg):
    """Размытие с повтором через край (плитка без шва)."""
    k = int(sg * 4) + 2; return cv2.GaussianBlur(np.pad(a, k, mode='wrap'), (0, 0), sg)[k:-k, k:-k]
def stamp(img, x, y, r, v):
    """Круглая ямка с повтором через край."""
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            if -r <= x + ox < N + r and -r <= y + oy < N + r: cv2.circle(img, (int(x + ox), int(y + oy)), int(r), float(v), -1, cv2.LINE_AA)
h = np.zeros((N, N), np.float32)
if VAR == 'p':
    h += 1.3 * MM * pn(0.3, 1.0) + 0.45 * MM * pn(0.05, 0.2)
    s = np.zeros((N, N), np.float32)                                # мазки кельмы: широкие дуги внахлёст, у каждой свой уровень
    for i in range(520):
        x, y, a, ln, wd = rng.uniform(0, N), rng.uniform(0, N), rng.uniform(0, np.pi), rng.uniform(0.1, 0.32) / PX, int(rng.uniform(0.02, 0.06) / PX); pts = [(x, y)]; lv = float(rng.uniform(0, 1))
        for k in range(6): a += rng.normal(0, 0.16); pts.append((pts[-1][0] + np.cos(a) * ln / 6, pts[-1][1] + np.sin(a) * ln / 6))
        for ox in (-N, 0, N):
            for oy in (-N, 0, N): cv2.polylines(s, [np.array([(p[0] + ox, p[1] + oy) for p in pts], np.int32)], False, lv, wd, cv2.LINE_AA)
    h += 0.4 * MM * wblur(s, 2.0); h += 0.05 * MM * pn(0.003, 0.01)
    pit = np.zeros((N, N), np.float32)
    for i in range(160): stamp(pit, rng.uniform(0, N), rng.uniform(0, N), rng.uniform(1.5, 4), rng.uniform(0.3, 1))
    h -= 0.5 * MM * wblur(pit, 1.0)
elif VAR == 's':
    g = pn(0.007, 0.028); h += 0.9 * MM * pn(0.35, 1.0) + 1.0 * MM * np.clip(g * 0.6 + 0.35, 0, 1) ** 1.5 + 0.12 * MM * pn(0.003, 0.008)
else:
    h += 0.7 * MM * pn(0.3, 1.0); BH = N // 16; rows = np.arange(N) // BH                               # доски опалубки по 15 см
    lvl = rng.uniform(-0.7, 0.7, 16).astype(np.float32); h += MM * lvl[rows][:, None]                    # у каждой доски свой уровень — на стыке ступенька
    h += 0.3 * MM * pn(0.004, 0.02, 0.06, 1.0)                                                           # волокно досок: длинное вдоль стены
    seam = (np.arange(N) % BH < 2).astype(np.float32)[:, None] * np.ones((1, N), np.float32); h += 0.5 * MM * wblur(seam, 1.0)      # на стыке досок — выступивший наплыв
    pit = np.zeros((N, N), np.float32)
    for i in range(380): stamp(pit, rng.uniform(0, N), rng.uniform(0, N), np.exp(rng.normal(np.log(2.6), 0.5)), rng.uniform(0.4, 1))
    h -= 1.6 * MM * wblur(pit, 1.2); tie = np.zeros((N, N), np.float32)
    for i in range(4):
        for j in range(4): stamp(tie, (i + 0.5) * N / 4, (j + 0.5) * N / 4 + BH // 2, 0.011 / PX, 1.0)
    h -= 3.0 * MM * wblur(tie, 1.5)
gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * PX) * 4; gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * PX) * 4      # +y — вверх картинки
nz = 1 / np.sqrt(gx * gx + gy * gy + 1); n = np.dstack([nz, -gy * nz, -gx * nz]) * 0.5 + 0.5
cv2.imwrite(os.path.join(TEX, 'wall_%s_n.png' % VAR), (np.clip(n, 0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
cav = (h - wblur(h, 7)) / (0.35 * MM); c = np.clip(0.8 + 0.16 * np.clip(cav, -2.5, 1.2) + 0.05 * pn(0.2, 0.8), 0, 1)
cv2.imwrite(os.path.join(TEX, 'wall_%s_c.jpg' % VAR), (c * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
print(VAR, 'перепад высот, мм', round(float(h.max() - h.min()) / MM, 2), 'уклон 99 %', round(float(np.percentile(np.hypot(gx, gy), 99)) / 4, 3),
      [(f, os.path.getsize(os.path.join(TEX, f)) // 1024) for f in ('wall_%s_n.png' % VAR, 'wall_%s_c.jpg' % VAR)])
