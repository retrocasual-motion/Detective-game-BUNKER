# Richard's anchor from RA-4: neutral white balance, a little lighter, dark stubble dots and the small crease over the eyebrow softened; pores stay.
import cv2, numpy as np
D = "E:/Projects/bunker-media/references/characters/richard/sheet_v1/"; im = cv2.imread(D + "RA-4.png"); H, W = im.shape[:2]
f = im.astype(np.float32)
def zone(*els):   # (x, y, rx, ry, strength)
    m = np.zeros((H, W), np.float32)
    for x, y, a, b, s in els: cv2.ellipse(m, (x, y), (a, b), 0, 0, 360, s, -1)
    return cv2.GaussianBlur(m, (0, 0), 40)[..., None]
# 1. dots: only what is darker than its 13 px surroundings, on cheeks / lip / chin / forehead, not on eyes, mouth line and hair
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)); clean = cv2.GaussianBlur(cv2.morphologyEx(im, cv2.MORPH_CLOSE, k), (0, 0), 2).astype(np.float32)
dark = np.clip((clean.mean(2) - f.mean(2) - 14) / 22, 0, 1); dark = cv2.GaussianBlur(dark, (0, 0), 1.6)[..., None]
m = zone((1400, 2200, 190, 420, 1), (2450, 2250, 150, 420, 1), (1880, 2390, 330, 80, 1), (1850, 2900, 420, 190, 1), (1850, 1000, 560, 330, 1))
f = f + (clean - f) * dark * m * .8
# 2. crease over his left eyebrow
m = zone((2120, 1420, 90, 130, 1), (1800, 1400, 110, 150, .6)); f -= (cv2.GaussianBlur(f, (0, 0), 5) - cv2.GaussianBlur(f, (0, 0), 45)) * m * .6
# a red dot on the neck
m = zone((2018, 3781, 45, 45, 1.6)).clip(0, 1); f += (cv2.GaussianBlur(f, (0, 0), 60) - cv2.GaussianBlur(f, (0, 0), 8)) * m
# 3. white balance by the wall, 40 percent: the skin keeps its warmth
bg = np.median(f[:500, :500].reshape(-1, 3), 0); g = (bg.mean() / bg); f *= 1 + (g - 1) * .4
f = 255 * np.clip(f / 255, 0, 1) ** .86
out = np.clip(f + .5, 0, 255).astype(np.uint8); cv2.imwrite(D + "RH_anchor_v1.png", out); cv2.imwrite(D + "RH_anchor_v1_2k.png", cv2.resize(out, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
cv2.imwrite(".preview/richard_portrait/portret.jpg", cv2.resize(out, (1500, int(1500 * H / W)), interpolation=cv2.INTER_AREA), [1, 94])
cv2.imwrite(".preview/rost/_a.jpg", np.vstack([out[3350:4250, 950:2950], np.hstack([out[2200:3200, 1300:2300], im[2200:3200, 1300:2300]])]), [1, 92])
