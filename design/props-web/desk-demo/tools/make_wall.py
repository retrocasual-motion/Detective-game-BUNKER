# make_wall.py — стена кабинета из сгенерированных карт (GEN57 WK1 — краска при плоском свете, GEN58 — карта высот той же поверхности).
# Порядок по правилу автора (03.12): принятый эталон K7 → генерация карт → сюда. Процедурных узоров нет: прежние пробы отклонены.
# Что делается с картами: убирается затемнение к краям кадра (у генерации оно есть), плитка делается повторяемой без шва
# (кадр смешивается со своей же копией, сдвинутой на полплитки), из высот считается карта нормалей.
# Выход (в <tex>): wall_k_a.jpg — цвет; wall_k_n.png — нормали (плитка 0,6 м; высота зерна HMM мм); цвет — плитка 1,2 м.
# Запуск: python tools/make_wall.py <tex> <краска.png> <высоты.png> [высота зерна, мм = 0.12]
import sys, os, numpy as np, cv2
TEX, ALB, HGT = sys.argv[1], sys.argv[2], sys.argv[3]; HMM = float(sys.argv[4]) if len(sys.argv) > 4 else 0.12; N, T = 2048, 1.2; PX = 0.6 / N      # карта высот кладётся вдвое мельче цвета (плитка 0,6 м): на генерации зерно вышло крупнее, чем на эталоне
def flat(a, sg=160):
    """Убрать плавное затемнение к краям: делим на сильно размытую копию, средний тон сохраняется."""
    lo = cv2.GaussianBlur(a, (0, 0), sg, borderType=cv2.BORDER_REFLECT); return a / np.maximum(lo, 1e-3) * (lo.reshape(-1, a.shape[-1]).mean(0) if a.ndim == 3 else float(lo.mean()))
def tile(a):
    """Плитка без шва: у краёв берётся та же картинка, сдвинутая на полплитки (там её середина — она непрерывна)."""
    x = np.abs(np.linspace(-1, 1, N, dtype=np.float32)); w = np.clip((1 - x) / 0.25, 0, 1); w = w * w * (3 - 2 * w); m = np.minimum(w[None, :], w[:, None])
    if a.ndim == 3: m = m[..., None]
    return a * m + np.roll(a, (N // 2, N // 2), (0, 1)) * (1 - m)
b = int(0.012 * N)
a = cv2.resize(cv2.imread(ALB)[b:-b, b:-b], (N, N), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; a = tile(flat(a))
cv2.imwrite(os.path.join(TEX, 'wall_k_a.jpg'), (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
h = cv2.resize(cv2.imread(HGT, cv2.IMREAD_GRAYSCALE)[b:-b, b:-b], (N, N), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
h = tile(flat(h)); h = cv2.GaussianBlur(np.pad(h, 8, mode='wrap'), (0, 0), 0.8)[8:-8, 8:-8]; lo, hi = np.percentile(h, (1, 99)); h = (np.clip((h - lo) / (hi - lo + 1e-6), 0, 1) - 0.5) * HMM * 0.001
gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * PX); gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * PX)      # +y — вверх картинки
nz = 1 / np.sqrt(gx * gx + gy * gy + 1); n = np.dstack([nz, -gy * nz, -gx * nz]) * 0.5 + 0.5
cv2.imwrite(os.path.join(TEX, 'wall_k_n.png'), (np.clip(n, 0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
print('цвет (B, G, R)', (a.reshape(-1, 3).mean(0) * 255).round(1), 'уклон 99 %', round(float(np.percentile(np.hypot(gx, gy), 99)), 3),
      [(f, os.path.getsize(os.path.join(TEX, f)) // 1024) for f in ('wall_k_a.jpg', 'wall_k_n.png')])
