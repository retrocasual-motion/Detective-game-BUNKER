# r6_tex.py — карты волны 5: блики стакана без колец у кромки; кнопки телефона нейтральных цветов (PB-A/B/C)
import cv2, numpy as np, os, shutil
T = 'tex/'
if not os.path.exists(T + 'glass_hl_v24.jpg'): shutil.copy(T + 'glass_hl.jpg', T + 'glass_hl_v24.jpg')
a = cv2.imread(T + 'glass_hl_v24.jpg').astype(np.float32); h = a.shape[0]
y = np.arange(h, dtype=np.float32) / h; k = np.clip((y - 0.225) / 0.09, 0, 1); k = k * k * (3 - 2 * k)      # верх карты — эллипсы кромки с фото: на цилиндре они ложились кольцами
cv2.imwrite(T + 'glass_hl.jpg', np.clip(a * k[:, None, None], 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
p = cv2.imread(T + 'ph_top_a.jpg'); hsv = cv2.cvtColor(p, cv2.COLOR_BGR2HSV).astype(np.float32); H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
w = np.clip(1 - np.abs(H - 112) / 16, 0, 1) * np.clip((S - 60) / 90, 0, 1) * np.clip((V - 25) / 40, 0, 1); w = cv2.GaussianBlur(np.clip(w * 1.6, 0, 1), (0, 0), 1.2)
core = w > 0.9; vref = float(np.median(V[core])); print('blue px', int(core.sum()), 'V ref', vref)
for tag, rgb in (('a', (132, 134, 138)), ('b', (150, 141, 126)), ('c', (62, 63, 66))):
    sh = np.clip(V / vref, 0.2, 1.6)[..., None]; new = np.array(rgb[::-1], np.float32)[None, None, :] * sh
    # знаки на кнопках (белые, ненасыщенные) маской не задеты; у тёмного варианта блик кнопки приглушён
    out = p.astype(np.float32) * (1 - w[..., None]) + np.clip(new, 0, 255) * w[..., None]
    cv2.imwrite(T + 'ph_top_pb%s.jpg' % tag, np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92]); print('ph_top_pb' + tag)
    c = out[560:800, 820:1960]; cv2.imwrite('shots/w5/_pb_%s.jpg' % tag, np.clip(c, 0, 255).astype(np.uint8))
