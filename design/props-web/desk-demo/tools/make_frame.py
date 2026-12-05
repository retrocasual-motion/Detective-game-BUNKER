# make_frame.py <фото дерева.png> <tex> <имя> — атлас рамы доски из большого фото дерева (GEN77 FW2-A/B/C, 1,65 × 0,93 м):
# четыре полосы по 6 см, у каждой планки своя; берутся самые спокойные полосы (меньше всего тёмных штрихов), оставшиеся штрихи приглушаются — отзыв автора 03.12.
import sys, os, numpy as np, cv2
src, OUT, name = sys.argv[1], sys.argv[2], sys.argv[3]
u8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(0.4, s), borderType=cv2.BORDER_REFLECT)
wd = cv2.imread(src).astype(np.float32) / 255.0; g = cv2.cvtColor(u8(wd), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
PPM = wd.shape[1] / 1.65; RH = int(round(0.06 * PPM)); dark = np.clip(blur(g, 6) - g - 0.02, 0, 1)      # тёмные штрихи: темнее своего окружения
wd = wd + (dark * 0.75)[..., None] * (wd / np.maximum(g, 0.05)[..., None]); score = dark.mean(1) + np.clip(g - blur(g, 25) - 0.035, 0, 1).mean(1) * 3; cs = np.concatenate([[0], np.cumsum(score)])
cand = sorted(((cs[y + RH] - cs[y]) / RH, y) for y in range(40, wd.shape[0] - RH - 40, 20)); rows = []
for sc, y in cand:
    if all(abs(y - r) > RH * 1.6 for r in rows): rows.append(y)
    if len(rows) == 4: break
rows.sort(); print(name, 'rows', rows, 'row px', RH)
at = np.vstack([cv2.resize(wd[y:y + RH], (4096, 148), interpolation=cv2.INTER_AREA) for y in rows]); ga = cv2.cvtColor(u8(at), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0; fine = ga - blur(ga, 1.6); big = blur(ga, 6) - blur(ga, 60)
h = np.ascontiguousarray(blur(fine, 0.5), np.float32); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) * 4.0; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) * 4.0; n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
rough = np.clip(0.4 + 1.6 * big + 1.4 * np.abs(fine), 0.25, 0.8)
cv2.imwrite(os.path.join(OUT, name + '_a.jpg'), u8(at), [cv2.IMWRITE_JPEG_QUALITY, 92]); cv2.imwrite(os.path.join(OUT, name + '_n.png'), cv2.cvtColor(((n * 0.5 + 0.5) * 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])
cv2.imwrite(os.path.join(OUT, name + '_orm.jpg'), u8(np.dstack([np.ones_like(rough), rough, np.ones_like(rough)])), [cv2.IMWRITE_JPEG_QUALITY, 92]); print('mean rgb', (at.reshape(-1, 3).mean(0)[::-1] * 255).round())
