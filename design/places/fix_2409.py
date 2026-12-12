"""24-09 после апскейла SeedVR2: убрать то, что апскейлер дорисовал.
1) В пустом месте полки (между A-23 и A-29) он вытянул из волокна задней стенки тёмный овальный контур — похоже на
   «след» вынутой папки, ложная улика. Тон стенки — из 2K, сглаженный вдоль волокна; мелкое зерно — с задней стенки верхней полки.
2) На тёмной боковине коробки внизу — бледная псевдонадпись: заливается тоном боковины.
3) Псевдоклеймо на петлях и знаки на табличке у лампы — латаются.
python fix_2409.py SRC OUT SRC_2K   (координаты — кадр 4000 × 3000, до наложения кодов)"""
import sys, numpy as np, cv2

src, out = sys.argv[1], sys.argv[2]
a = cv2.imread(src).astype(np.float32)

def feather(h, w, f):
    yy = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]; xx = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    return np.clip(np.minimum(yy, xx) / f, 0, 1)[..., None]

# 1 — задняя стенка в промежутке: тон — из 2K-исходника, сглаженный вдоль волокна (вертикально, внутри зоны);
#     мелкое зерно — с той же стенки верхней полки (донор без контура)
x0, y0, x1, y1 = 1420, 1158, 1620, 1792
src2k = cv2.imread(sys.argv[3]).astype(np.float32)
up2k = cv2.resize(src2k, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
r = a[y0:y1, x0:x1]
low = cv2.GaussianBlur(up2k[y0:y1, x0:x1], (0, 0), sigmaX=2.5, sigmaY=22, borderType=cv2.BORDER_REFLECT)
dx, dy = 1960, 620                                   # донор: задняя стенка верхней полки справа от степлера
don = a[dy:dy + 420, dx:dx + (x1 - x0)]               # 420 px до края полки; длиннее — зеркальным продолжением
don = np.vstack([don, don[::-1], don])[:y1 - y0]
fine = np.clip(don - cv2.GaussianBlur(don, (0, 0), 1.5), -9, 9)
new = low + fine
w = feather(y1 - y0, x1 - x0, 12)
a[y0:y1, x0:x1] = r * (1 - w) + new * w

# 2 — боковина коробки
x0, y0, x1, y1 = 978, 2280, 1030, 2390
r = a[y0:y1, x0:x1]
tone = cv2.GaussianBlur(cv2.medianBlur(r.astype(np.uint8), 31).astype(np.float32), (0, 0), 6)
tone += np.random.default_rng(9).normal(0, 1.5, tone.shape[:2])[..., None]
w = feather(y1 - y0, x1 - x0, 10)
a[y0:y1, x0:x1] = r * (1 - w) + np.minimum(tone, r.max()) * w

# 3 — псевдобуквы на металле: петли (клеймо на плече) и табличка у лампы — участок берётся из 2K (там знаков нет,
#     только мягкий блик) + зерно; края растушёваны
rng = np.random.default_rng(3)
for x0, y0, x1, y1 in [(800, 424, 870, 474),        # верхняя левая петля, плечо
                       (2668, 556, 2716, 590),      # верхняя правая петля
                       (852, 2622, 898, 2646),      # нижняя левая петля (в 2K знаки тоже есть — размыть)
                       (3592, 150, 3678, 204)]:     # табличка на двери под лампой
    r = a[y0:y1, x0:x1]
    new = up2k[y0:y1, x0:x1]
    if y0 > 2000: new = cv2.GaussianBlur(up2k[y0 - 20:y1 + 20, x0 - 20:x1 + 20], (0, 0), 5)[20:-20, 20:-20]
    new = new + rng.normal(0, 2.0, r.shape[:2]).astype(np.float32)[..., None]
    w = feather(y1 - y0, x1 - x0, 7)
    a[y0:y1, x0:x1] = r * (1 - w) + new * w

cv2.imwrite(out, np.clip(a, 0, 255).astype(np.uint8)); print("ok", out)
