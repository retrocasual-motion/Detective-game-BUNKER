# make_coat.py <вход.png> <выход.webp> [контроль.jpg] — вешалка с пальто (GEN77 CO1/CO2) → картинка с прозрачным фоном для плоскости в углу комнаты.
# Фон фото — ровная тёмная стена: предмет отделяется GrabCut по уменьшенной копии, край маски размывается на пару пикселей.
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]; im = cv2.imread(src); H, W = im.shape[:2]; k = 640 / W; sm = cv2.resize(im, (640, round(H * k)), interpolation=cv2.INTER_AREA); h, w = sm.shape[:2]
# яркость фото поднимается для разметки: вешалка почти сливается со стеной
lab = cv2.cvtColor(sm, cv2.COLOR_BGR2LAB); lab[..., 0] = cv2.createCLAHE(3.0, (8, 8)).apply(lab[..., 0]); work = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
mask = np.full((h, w), cv2.GC_PR_BGD, np.uint8); x0, x1 = int(w * 0.2), int(w * 0.8); mask[int(h * 0.02):int(h * 0.985), x0:x1] = cv2.GC_PR_FGD
mask[:, :int(w * 0.12)] = cv2.GC_BGD; mask[:, int(w * 0.88):] = cv2.GC_BGD; mask[:int(h * 0.015)] = cv2.GC_BGD
bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64); cv2.grabCut(work, mask, None, bg, fg, 10, cv2.GC_INIT_WITH_MASK)
m = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)).astype(np.uint8)
n, lb, stt, _ = cv2.connectedComponentsWithStats(m, 8); keep = np.zeros_like(m)
for i in range(1, n):
    if stt[i, cv2.CC_STAT_AREA] > 0.0015 * h * w: keep[lb == i] = 1
a = cv2.resize(keep.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); a = np.clip(cv2.GaussianBlur(a, (0, 0), 2.2) * 1.25 - 0.12, 0, 1)
ys, xs = np.where(a > 0.05); bx = (max(0, xs.min() - 12), max(0, ys.min() - 12), min(W, xs.max() + 12), min(H, ys.max() + 4)); print('box', bx, 'of', W, H)
rgba = np.dstack([im, (a * 255).round().astype(np.uint8)])[bx[1]:bx[3], bx[0]:bx[2]]; s = 1400 / rgba.shape[0]; rgba = cv2.resize(rgba, (round(rgba.shape[1] * s), 1400), interpolation=cv2.INTER_AREA)
cv2.imwrite(out, rgba, [cv2.IMWRITE_WEBP_QUALITY, 92]); print(out, rgba.shape, 'w/h', round(rgba.shape[1] / rgba.shape[0], 4))
if len(sys.argv) > 3:
    al = rgba[..., 3:4].astype(np.float32) / 255; chk = np.hstack([rgba[..., :3] * al + np.array([60, 20, 90]) * (1 - al), rgba[..., :3] * al + np.array([18, 20, 24]) * (1 - al)]); cv2.imwrite(sys.argv[3], chk.astype(np.uint8))
