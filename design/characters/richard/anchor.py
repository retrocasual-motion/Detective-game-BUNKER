# Richard's anchor from RA-8: light streaks, the mole, dark stubble dots and the faint folds between the eyebrows are softened; pores stay; neutral colour.
import cv2, numpy as np
D = "E:/Projects/bunker-media/references/characters/richard/sheet_v1/"; im = cv2.imread(D + "RA-8.png"); H, W = im.shape[:2]; f = im.astype(np.float32)
def zone(*els, s=35):   # (x, y, rx, ry, strength)
    m = np.zeros((H, W), np.float32)
    for x, y, a, b, v in els: cv2.ellipse(m, (x, y), (a, b), 0, 0, 360, v, -1)
    return cv2.GaussianBlur(m, (0, 0), s)[..., None]
K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
# 1. light streaks: his left cheek and the middle of the forehead
base = G(cv2.morphologyEx(G(im, 1.5), cv2.MORPH_OPEN, K(31)), 5).astype(np.float32); mid = G(f, 14)
t = np.clip((G(f, 2).mean(2) - base.mean(2) - 5) / 9, 0, 1); t = G(t, 3)[..., None]
m = zone((2480, 2750, 190, 420, 1), (1710, 1010, 60, 230, 1), (1790, 1290, 260, 270, .8))
hi = f - G(f, 3); f = f + (np.minimum(mid, f + 2) + hi * .8 - f) * t * m * .9
# long vertical streaks of the shaded cheek: whatever is constant along y and thin along x
v = cv2.GaussianBlur(f, (0, 0), sigmaX=1.5, sigmaY=22); st = v - cv2.GaussianBlur(v, (0, 0), sigmaX=26, sigmaY=1)
f -= np.clip(st, -12, 14) * zone((2500, 2640, 105, 400, 1), (2410, 2800, 60, 200, 1), s=25) * .95
# 2. dark dots: cheeks, lip, chin, jaw
clean = G(cv2.morphologyEx(im, cv2.MORPH_CLOSE, K(19)), 2).astype(np.float32)
t = np.clip((clean.mean(2) - im.mean(2) - 10) / 18, 0, 1); t = G(t, 1.6)[..., None]
f += (clean - im) * t * .85 * zone((1230, 2650, 200, 450, 1), (2450, 2650, 190, 450, 1), (1620, 2560, 200, 70, 1), (2100, 2560, 170, 70, 1), (1850, 3180, 460, 110, .45), (1900, 3500, 500, 200, .8))
# 3. the mole on the forehead: skin from the side
x, y, r = 1226, 1332, 34; p = f[y - r:y + r, x - 90 - r:x - 90 + r].copy(); p += f[y - r - 20:y + r + 20, x - r - 20:x + r + 20].mean((0, 1)) - p.mean((0, 1))
w = np.zeros((2 * r, 2 * r), np.float32); cv2.circle(w, (r, r), 17, 1, -1); w = G(w, 5)[..., None]; f[y - r:y + r, x - r:x + r] += (p - f[y - r:y + r, x - r:x + r]) * w
# 4. faint folds between the eyebrows
f -= (G(f, 5) - G(f, 50)) * zone((1840, 1610, 150, 140, 1), s=30) * .7
# 5. colour: 45 percent to a neutral wall, a little lighter
bg = np.median(f[:500, :500].reshape(-1, 3), 0); f *= 1 + (bg.mean() / bg - 1) * .45; f = 255 * np.clip(f / 255, 0, 1) ** .86
out = np.clip(f + .5, 0, 255).astype(np.uint8); cv2.imwrite(D + "RH_anchor_v2.png", out); cv2.imwrite(D + "RH_anchor_v2_2k.png", cv2.resize(out, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
cv2.imwrite(".preview/richard_portrait/portret.jpg", cv2.resize(out, (1500, int(1500 * H / W)), interpolation=cv2.INTER_AREA), [1, 94])
cv2.imwrite(".preview/rost/_a.jpg", out[800:2300, 900:2800], [1, 92]); cv2.imwrite(".preview/rost/_b.jpg", out[2100:3600, 900:2800], [1, 92])
