# Mika, anchor from MA-1: the crimped pattern in the hair on the right is smoothed along the strands, tiny dots on the cheeks removed. -> sheet_v2/MK_anchor_v1 (+_2k)
import cv2
import numpy as np
D = "E:/Projects/bunker-media/references/characters/mika/"
im = cv2.imread(D + "interview_m_v1/MA-1.png")
k = im.shape[1] / 900
m = np.zeros(im.shape[:2], np.uint8)                             # dots: points of the close-up (270,330)-(620,680) shown 1196 px
for x, y, r in ((346, 465, 9), (1016, 686, 9), (846, 605, 13), (957, 415, 9)):
    cv2.circle(m, (int((270 + x * 350 / 1196) * k), int((330 + y * 350 / 1196) * k)), int(r * 350 / 1196 * k), 255, -1)
im = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA)
x0, y0, x1, y1 = (int(v * k) for v in (500, 60, 760, 760))
a = im[y0:y1, x0:x1].astype(np.float32)
g = cv2.GaussianBlur(cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 3)
gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
b = lambda z: cv2.GaussianBlur(z, (0, 0), 45)
th = .5 * np.arctan2(2 * b(gx * gy), b(gx * gx) - b(gy * gy)) + np.pi / 2
vx, vy = np.cos(th).astype(np.float32), np.sin(th).astype(np.float32)
f = np.sign(vy) + (vy == 0)
vx, vy = vx * f, vy * f
yy, xx = np.mgrid[:a.shape[0], :a.shape[1]].astype(np.float32)
noise = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), .9) * 60   # new fine hairs along the strand
a = np.dstack([a, noise])
acc, n = np.zeros_like(a), 0
for s in (1, -1):                                                # average along the strand
    px, py = xx.copy(), yy.copy()
    for i in range(26):
        acc += cv2.remap(a, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); n += 1
        ux, uy = cv2.remap(vx, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), cv2.remap(vy, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        px += s * 2 * ux; py += s * 2 * uy
acc /= n
a, hairs, acc = a[..., :3], acc[..., 3:], acc[..., :3]
hairs = hairs / hairs.std()
fine = acc - cv2.GaussianBlur(acc, (0, 0), 6)
acc += fine * .9 + hairs * (2 + .16 * acc)                                                 # keep the strands crisp
lum = cv2.GaussianBlur(a.max(2), (0, 0), 8)
hair = np.clip((150 - lum) / 25, 0, 1)
zone = np.zeros(a.shape[:2], np.float32)
cv2.fillPoly(zone, [((np.array([(560, 110), (640, 150), (712, 330), (722, 560), (715, 690), (650, 700), (625, 520), (612, 400), (575, 270), (520, 180)]) - (500, 60)) * k).astype(np.int32)], 1)
w = (hair * cv2.GaussianBlur(zone, (0, 0), 25))[..., None]
im[y0:y1, x0:x1] = np.clip(a * (1 - w) + acc * w, 0, 255).astype(np.uint8)
cv2.imwrite(D + "sheet_v2/MK_anchor_v1.png", im)
cv2.imwrite(D + "sheet_v2/MK_anchor_v1_2k.png", cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
