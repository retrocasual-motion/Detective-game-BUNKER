# cork_detail.py <папка tex> — мелкая фактура пробки для приближения: tex/cork_a.jpg (GEN52) → tex/cork_d.jpg.
# Зачем: общая картинка доски (board_clean.jpg) даёт около 3 точек на мм, при приближении видны пиксели (автор, 07.12).
# Поверх неё шейдер пробки умножает этот образец в 10 точек на мм. Образец должен повторяться без шва и без пятен:
#   1) убираем крупные перепады яркости (делим на сильно размытую копию) — иначе пятно повторялось бы каждые 20 см;
#   2) края сшиваем перекрытием с сохранением контраста (обычное смешение двух кусков даёт мутную полосу);
#   3) берём только чистую середину: по краям у cork_a.jpg гладкие светлые заплатки (огрехи генерации), в плитке они повторялись бы.
# Печатает средний цвет в линейном пространстве и доли плитки от ширины исходника (2048 точек) — их подставляют в шейдер (index.html, patch()).
import sys, os
import cv2, numpy as np

tex = sys.argv[1]
src = cv2.imread(os.path.join(tex, 'cork_a.jpg')).astype(np.float32) / 255
W0 = src.shape[1]
src = src[100:1124, 590:1390]                                             # чистая середина: 800×1024

low = cv2.GaussianBlur(src, (0, 0), 60)                                  # крупные перепады
mean = src.reshape(-1, 3).mean(0)
flat = np.clip(src / np.maximum(low, 1e-3) * mean, 0, 1)

def seam(img, b, axis):
    """Сшить края по оси: первые b точек смешать с последними b, длина станет меньше на b."""
    img = np.moveaxis(img, axis, 0)
    n = img.shape[0]
    a = np.linspace(0, 1, b, dtype=np.float32).reshape(-1, *([1] * (img.ndim - 1)))
    a = a * a * (3 - 2 * a)
    m = img.mean(axis=tuple(range(img.ndim - 1)), keepdims=True)
    mix = m + (a * (img[:b] - m) + (1 - a) * (img[n - b:] - m)) / np.sqrt(a * a + (1 - a) * (1 - a))
    out = np.concatenate([mix, img[b:n - b]], 0)
    return np.moveaxis(out, 0, axis)

B = 96
out = seam(seam(flat, B, 1), B, 0)
cv2.imwrite(os.path.join(tex, 'cork_d.jpg'), np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])

chk = cv2.imread(os.path.join(tex, 'cork_d.jpg')).astype(np.float64)[:, :, ::-1] / 255
lin = np.where(chk <= 0.04045, chk / 12.92, ((chk + 0.055) / 1.055) ** 2.4)
print('mean', ', '.join('%.4f' % v for v in lin.reshape(-1, 3).mean(0)))
print('fw %.4f fh %.4f' % (out.shape[1] / W0, out.shape[0] / W0), 'size', out.shape[1], out.shape[0])
