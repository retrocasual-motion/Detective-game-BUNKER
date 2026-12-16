"""Убрать «грязный» общий шум и темноту бумаги после гибрида (автор 11.12, акт 10: «не нравится шум общий, который
делает бумагу грязной и тёмной»). Бумага = кадр без текста (текст закрашен по соседям); её крупные и средние пятна
тона (σ 3–60 px) выравниваются к ровному светлому тону, мелкое волокно (σ < 2 px) остаётся; загиб угла (зона KEEP)
и узкая полоса у края листа — как были. Текст и рука умножаются обратно — буква в букву.
python paper_clean.py SRC.png CLEAN_RENDER.png OUT.png [--tone 0.955] [--keep x0,y0,x1,y1] [--mid 0.25] [--fine 0.8]"""
import argparse, cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('clean'); ap.add_argument('out')
ap.add_argument('--tone', type=float, default=0.955); ap.add_argument('--mid', type=float, default=0.25)
ap.add_argument('--fine', type=float, default=1.0); ap.add_argument('--big', type=float, default=0.3); ap.add_argument('--keep', action='append', default=[])
a = ap.parse_args()
im = cv2.imread(a.src, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
alpha = im[..., 3:] if im.shape[2] == 4 else None
img = im[..., :3]; H, W = img.shape[:2]
cl = cv2.cvtColor(cv2.imread(a.clean), cv2.COLOR_BGR2GRAY)
text = cv2.dilate(((cl < 215) | (cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) < 150)).astype(np.uint8),
                  np.ones((7, 7), np.uint8))
paper = cv2.inpaint((img * 255).astype(np.uint8), text, 5, cv2.INPAINT_TELEA).astype(np.float32) / 255
ink = np.clip(img / np.maximum(paper, 1e-3), 0, 1)
low = cv2.GaussianBlur(paper, (0, 0), 60); mid = cv2.GaussianBlur(paper, (0, 0), 2.0)
fine = paper / np.maximum(mid, 1e-3); midr = mid / np.maximum(low, 1e-3)
col = np.median(paper[H // 4:3 * H // 4, W // 4:3 * W // 4].reshape(-1, 3), 0); col = col / col.max() * a.tone
# самый крупный тон (σ 150: мягкое потемнение к краям) — ослабленный, без пятен
big = cv2.GaussianBlur(paper, (0, 0), 150); bigr = big / np.median(big[H // 4:3 * H // 4, W // 4:3 * W // 4].reshape(-1, 3), 0)
new = col[None, None, :] * bigr ** a.big * midr ** a.mid * fine ** a.fine
# у самого края (6 px) и в зонах KEEP — прежняя бумага: тень края, загиб угла, дырки
yy, xx = np.mgrid[0:H, 0:W]
d = np.minimum.reduce([xx, W - 1 - xx, yy, H - 1 - yy]).astype(np.float32)
w = np.clip((d - 3) / 6, 0, 1)
for k in a.keep:
    x0, y0, x1, y1 = map(int, k.split(','))
    m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = 1
    # в зоне — только то, что заметно отличается от обычной бумаги (загиб и тень под ним), не прямоугольник
    g = cv2.GaussianBlur(cv2.cvtColor(paper, cv2.COLOR_BGR2GRAY), (0, 0), 3)
    med = np.median(cv2.cvtColor(paper, cv2.COLOR_BGR2GRAY)[H // 4:3 * H // 4, W // 4:3 * W // 4])
    dev = np.clip((np.abs(g - med) - 0.04) / 0.06, 0, 1) * m
    dev = cv2.GaussianBlur(cv2.dilate(dev, np.ones((9, 9), np.uint8)), (0, 0), 6)
    w = np.minimum(w, 1 - np.clip(dev, 0, 1))
out = np.clip((paper * (1 - w[..., None]) + new * w[..., None]) * ink, 0, 1)
res = np.dstack([out, alpha]) if alpha is not None else out
cv2.imwrite(a.out, (res * 255 + .5).astype(np.uint8)); print('ok', a.out, 'tone', np.round(col, 3))
