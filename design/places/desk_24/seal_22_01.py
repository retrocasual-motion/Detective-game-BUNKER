"""22-01: та же подпись Дэна на пломбе, что на 24-11 (было — чужие каракули: читалось бы как «переклеено»).
python seal_22_01.py SRC OUT SIG.png — меняется только внутренность полоски пломбы."""
import sys, numpy as np, cv2
from PIL import Image
src, out, sig = sys.argv[1:4]
X, Y = 3300, 1380; full = np.asarray(Image.open(src).convert('RGB')).copy(); a = full[Y:Y + 180, X:X + 320].astype(np.float32)
seal = np.int32([[45, 60], [58, 60], [152, 62], [186, 74], [184, 112], [150, 101], [58, 100], [45, 97]])
m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [seal], 255)
g = a.mean(2); bg = cv2.medianBlur(g.astype(np.uint8), 31).astype(np.float32)
pen = ((bg - g > 9) & (m > 0)).astype(np.uint8); pen = cv2.dilate(pen, np.ones((3, 3), np.uint8)) & (m > 0)
clean = cv2.inpaint(a.astype(np.uint8), pen, 4, cv2.INPAINT_TELEA).astype(np.float32)
n = np.random.default_rng(5).normal(0, 1, g.shape).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), .9); n *= 2.4 / n.std()
clean += (n * cv2.GaussianBlur(pen.astype(np.float32), (0, 0), 1))[..., None]
s = np.asarray(Image.open(sig).convert('RGBA'))[..., 3].astype(np.float32) / 255; h, w = s.shape; k = 4
quad = np.float32([[66, 59], [172, 62], [172, 108], [66, 102]])
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), quad * k)
t = cv2.resize(cv2.warpPerspective(s, M, (320 * k, 180 * k), flags=cv2.INTER_AREA), (320, 180), interpolation=cv2.INTER_AREA)
t = (cv2.GaussianBlur(t, (0, 0), .6) * .95)[..., None]
r = clean * (1 - t) + clean * np.float32([.22, .25, .40]) * t
full[Y:Y + 180, X:X + 320] = np.clip(r + .5, 0, 255).astype(np.uint8); Image.fromarray(full).save(out)
