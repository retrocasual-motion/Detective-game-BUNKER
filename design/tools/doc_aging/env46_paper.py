"""Конверт Кейт (46): после SeedVR2 бумага выходит «кожей». На ровной бумаге — исходный кадр + зерно крафта,
на шнурке, кружках, кромках и заломах — увеличенный. Вход up/in_*.png, up/up_*.png → up/paper_*.png."""
from pathlib import Path
import cv2
import numpy as np

U = Path('E:/Projects/bunker-media/probes/doc_aging/46/up')
rng = np.random.default_rng(46)
for n in ('front', 'closed', 'open'):
    a = cv2.imread(str(U / f'in_{n}.png')).astype(np.float32)
    b = cv2.imread(str(U / f'up_{n}.png')).astype(np.float32)
    H, W = b.shape[:2]
    F = W / a.shape[1]
    l = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
    # где исходник сам резкий (кромка, шнурок, залом) — оставить увеличенный
    g = cv2.GaussianBlur(a.mean(2), (0, 0), 2.2)
    e = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    hsv = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2HSV)
    red = ((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 90)
    grey = hsv[..., 1] < 62                                   # шнурок, люверс, фон
    k = np.clip((e - 22) / 30, 0, 1)
    k = np.maximum(k, (red | grey).astype(np.float32))
    k = cv2.GaussianBlur(cv2.dilate(k, np.ones((5, 5))), (0, 0), 2.5)
    k = np.clip(cv2.resize(k, (W, H)), 0, 1)
    k = (0.22 + 0.78 * k)[..., None]
    # зерно крафта: короткие волокна в разные стороны, без сетки
    fib = np.zeros((H, W), np.float32)
    for ang in rng.uniform(0, 180, 9):
        L = 15
        ker = np.zeros((L, L), np.float32)
        d = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))]) * L / 2
        cv2.line(ker, tuple(int(v) for v in L / 2 - d), tuple(int(v) for v in L / 2 + d), 1, 1)
        fib += cv2.filter2D((rng.random((H, W)) > 0.985).astype(np.float32), -1, ker)
    fib = cv2.GaussianBlur(fib, (0, 0), 0.8)
    fib = (fib - fib.mean()) / fib.std()
    fine = cv2.GaussianBlur(rng.normal(size=(H, W)).astype(np.float32), (0, 0), 0.8)
    grain = fib * 2.0 + fine / fine.std() * 1.8
    out = b * k + (l + grain[..., None]) * (1 - k)
    if n == 'open':                                           # бледно-зелёная нить по краю кармана → цвет бумаги
        y0, y1, x0, x1 = (int(v) for v in (H * .30, H * .46, W * .155, W * .755))
        r = out[y0:y1, x0:x1]
        ref = cv2.GaussianBlur(r, (0, 0), 25)
        Y, Yr = r.mean(2, keepdims=True), ref.mean(2, keepdims=True)
        rg, rgr = (r[..., 2] - r[..., 1]) / Y[..., 0], (ref[..., 2] - ref[..., 1]) / Yr[..., 0]
        m = np.clip((rgr * 0.72 - rg) / 0.05, 0, 1).astype(np.float32)      # зеленее соседней бумаги
        m = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5))), (0, 0), 1.5)
        m[:int(H * .035)] = 0                                               # сгиб клапана не трогать
        m = m[..., None]
        out[y0:y1, x0:x1] = r * (1 - m) + ref / Yr * (Yr + (Y - Yr) * 0.5) * m
    cv2.imwrite(str(U / f'paper_{n}.png'), out.clip(0, 255).astype(np.uint8))
