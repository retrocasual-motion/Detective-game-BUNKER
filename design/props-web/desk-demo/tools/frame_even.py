# frame_even.py — карта дерева рамы с ровным тоном: крупные перепады цвета (облака) убраны, мелкое волокно оставлено, светлые царапины сняты
# запуск из папки рабочей копии демо: python tools/frame_even.py [радиус=16] [доля облаков=0.1]; вход tex/frame_w2b_a.jpg, выход tex/frame_w2u_a.jpg; печатает среднюю линейную яркость
import sys
import numpy as np
from PIL import Image
R = float(sys.argv[1]) if len(sys.argv) > 1 else 16      # радиус размытия, точек: всё крупнее считается облаком
KEEP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.1  # сколько облаков оставить
src = Image.open('tex/frame_w2b_a.jpg').convert('RGB'); W, H = src.size
a = np.asarray(src).astype(np.float32) / 255.0
lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
from scipy.ndimage import gaussian_filter
def blur(x, r):      # размытие с заворотом по горизонтали (карта повторяется вдоль рейки)
    return np.stack([gaussian_filter(x[..., c], r, mode=('nearest', 'wrap')) for c in range(3)], axis=-1)
low = blur(lin, R); mean = lin.reshape(-1, 3).mean(0)
ratio = lin / np.maximum(low, 1e-4)                         # мелкое волокно: отношение к местному среднему
lum = ratio @ np.array([0.2126, 0.7152, 0.0722], np.float32)
hi = 1.10; k = np.minimum(1.0, hi / np.maximum(lum, 1e-4))  # светлые царапины: не светлее 1,10 местного среднего
ratio = ratio * k[..., None]
base = mean * (low / mean) ** KEEP                          # тон: общий средний цвет, от облаков — малая доля
out = np.clip(ratio * base, 0, 1)
srgb = np.where(out <= 0.0031308, out * 12.92, 1.055 * out ** (1 / 2.4) - 0.055)
Image.fromarray((srgb * 255 + 0.5).astype(np.uint8)).save('tex/frame_w2u_a.jpg', quality=93)
L = out @ np.array([0.2126, 0.7152, 0.0722], np.float32)
print('средняя линейная яркость', round(float(L.mean()), 4), 'было', round(float((lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)).mean()), 4))
print('разброс яркости по блокам 256: было', round(float(np.std([(lin[:, i:i + 256] @ np.array([0.2126, 0.7152, 0.0722], np.float32)).mean() for i in range(0, W, 256)]) / L.mean()), 3), 'стало', round(float(np.std([L[:, i:i + 256].mean() for i in range(0, W, 256)]) / L.mean()), 3))
