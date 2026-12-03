# Mika, video 06, final frame from MF-1 (04.12), code only: shoe badge removed, one accidental ballpoint line on the index finger
# (canon hint, ink.py) instead of the generated dot, wall colour as on the IS plate, fine grain. Run from the repo root: python design/characters/mika/finish_video06.py
import cv2
import numpy as np
from ink import stroke

C = "E:/Projects/bunker-media/references/"
D = C + "characters/mika/interview_m_v1/"
im = cv2.imread(D + "MF-1.png")
HH, WW = im.shape[:2]
K = WW / 1920
rng = np.random.default_rng(6)


def at(box, x, y, w=600, h=596):                                 # point on a 600 x 596 close-up of a 1920-frame box -> full frame
    return np.array([(box[0] + x / w * (box[2] - box[0])) * K, (box[1] + y / h * (box[3] - box[1])) * K])


RH, SHOE = (780, 400, 1000, 650), (630, 840, 890, 1072)


def heal(mask, r=9, grain=2.2, soft=3):                          # inpaint + grain of the surroundings
    global im
    ys, xs = np.where(mask)
    y0, y1, x0, x1 = max(ys.min() - 80, 0), min(ys.max() + 80, HH), max(xs.min() - 80, 0), min(xs.max() + 80, WW)
    a, m = im[y0:y1, x0:x1], mask[y0:y1, x0:x1]
    b = cv2.inpaint(a, m, r, cv2.INPAINT_TELEA).astype(np.float32)
    b += cv2.GaussianBlur(rng.normal(0, 1, b.shape[:2]).astype(np.float32), (0, 0), 1.2)[..., None] * grain * 2
    w = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), soft)[..., None]
    im[y0:y1, x0:x1] = np.clip(a * (1 - w) + b * w, 0, 255).astype(np.uint8)


# the generated dot under the middle ring: clean skin from lower on the same finger
X0, Y0 = 2408 + 180, 1204 + 120                                  # points measured on a 5x close-up
m = np.zeros((HH, WW), np.uint8)
cv2.fillPoly(m, [(np.array([(285, 455), (330, 424), (380, 408), (440, 400), (472, 401), (478, 450), (466, 520), (430, 556), (360, 560), (300, 520)]) / 5 + (X0, Y0)).round().astype(np.int32)], 255)
sl = np.s_[Y0 + 60:Y0 + 135, X0 + 40:X0 + 125]
src = im[Y0 + 60 + 86:Y0 + 135 + 86, X0 + 40 + 12:X0 + 125 + 12].astype(np.float32)
w = cv2.GaussianBlur(m[sl].astype(np.float32) / 255, (0, 0), 2)[..., None]
im[sl] = (im[sl] * (1 - w) + src * w).clip(0, 255).astype(np.uint8)

# the ankle badge: canvas of the shoe from the neighbouring area
cx, cy = at(SHOE, 2303 - 1815, 252)
s = 260 / 600 * K
m = np.zeros((HH, WW), np.uint8)
cv2.ellipse(m, (int(cx), int(cy)), (int(27 * s), int(73 * s)), -10, 0, 360, 255, -1)
y0, y1, x0, x1 = int(cy - 100 * s), int(cy + 100 * s), int(cx - 60 * s), int(cx + 60 * s)
a = im[y0:y1, x0:x1].copy()
low = cv2.GaussianBlur(cv2.inpaint(a, m[y0:y1, x0:x1], 15, cv2.INPAINT_TELEA), (0, 0), 4).astype(np.float32)
tex = cv2.GaussianBlur(rng.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), 1.6)[..., None] * 9   # canvas
w = cv2.GaussianBlur((m[y0:y1, x0:x1] > 0).astype(np.float32), (0, 0), 4)[..., None]
im[y0:y1, x0:x1] = np.clip(a * (1 - w) + (low + tex) * w, 0, 255).astype(np.uint8)

# wall: colour of the plate; the person and the chair are tinted only a little
f = im.astype(np.float32)
pl = cv2.resize(cv2.imread(C + "locations/interview_set/v1/IS_M_window_empty.png"), (WW, HH)).astype(np.float32)
patch = lambda z: np.stack([z[int(q * HH):int((q + .2) * HH), int(x * WW):int((x + .1) * WW)].reshape(-1, 3).mean(0) for x, q in ((.03, .05), (.87, .05), (.87, .35), (.75, .1))])
gain = (patch(pl) / patch(f)).mean(0)
print("gains BGR", gain.round(3))
sm = cv2.resize(im, (WW // 4, HH // 4), interpolation=cv2.INTER_AREA)
q = sm.shape[1] / 1920
gc = np.full(sm.shape[:2], cv2.GC_PR_BGD, np.uint8)
body = np.array([(960, 40), (1060, 50), (1130, 160), (1130, 330), (1240, 380), (1290, 560), (1290, 740), (1265, 1090), (625, 1090), (625, 900), (560, 520), (560, 400), (700, 350), (850, 340), (850, 150), (900, 60)]) * q
core = np.array([(970, 80), (1050, 90), (1090, 200), (1100, 340), (1210, 420), (1250, 560), (1240, 720), (1180, 780), (1180, 1060), (700, 1060), (680, 820), (640, 520), (600, 440), (720, 390), (880, 400), (890, 160)]) * q
out = np.ones_like(gc)
cv2.fillPoly(out, [body.astype(np.int32)], 0)
gc[cv2.erode(out, np.ones((13, 13))) == 1] = cv2.GC_BGD
cv2.fillPoly(gc, [core.astype(np.int32)], cv2.GC_FGD)
cv2.grabCut(sm, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
wall = ((gc == cv2.GC_BGD) | (gc == cv2.GC_PR_BGD)).astype(np.float32)
cv2.imwrite(".preview/mika_final/_w.jpg", (wall * 255).astype(np.uint8))
w = cv2.resize(cv2.GaussianBlur(wall, (0, 0), 3), (WW, HH))[..., None]
f *= 1 + (gain - 1) * (w + (1 - w) * .25)

# the hint: one short accidental pen line on the index finger, nothing else (author 04.12)
f = stroke(f, (2408 + 338, 1204 + 238), (2408 + 352, 1204 + 276), .05, 2.4, .7, 1)
lab = cv2.cvtColor(np.clip(f, 0, 255) / 255, cv2.COLOR_BGR2LAB)
lab[..., 0] += cv2.GaussianBlur(rng.normal(0, 1, (HH, WW)).astype(np.float32), (0, 0), 1.3) * 1.6
out = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8)
cv2.imwrite(D + "MK_IS_M_v1.png", out)
cv2.imwrite(D + "MK_IS_M_v1_1080.png", cv2.resize(out, (1920, 1080), interpolation=cv2.INTER_AREA))
