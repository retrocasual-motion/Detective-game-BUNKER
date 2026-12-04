# Richard's anchor v3 from RA-9: leftover dots are filled in, blotchy colour slightly evened (the light of the skin is untouched: coring it made the face waxy), folds between the eyebrows and streaks of the shaded cheek softened. Lines of age and the fine skin texture stay.
import cv2, numpy as np
D = "E:/Projects/bunker-media/references/characters/richard/sheet_v1/"; im = cv2.imread(D + "RA-9.png"); H, W = im.shape[:2]
G = lambda a, s, t=0: cv2.GaussianBlur(a, (0, 0), sigmaX=s, sigmaY=t or s)
def zone(*els, s=30):   # (x, y, rx, ry, strength)
    m = np.zeros((H, W), np.float32)
    for x, y, a, b, v in els: cv2.ellipse(m, (x, y), (a, b), 0, 0, 360, v, -1)
    return G(m, s)[..., None]
K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
# skin: warm colour, inside the face and the neck, without eyes, brows, lips and nostrils
lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); w = G(lab, 6)
skin = ((w[..., 1] > 4) & (w[..., 2] > 5) & (w[..., 0] > 22)).astype(np.uint8)
part = np.zeros((H, W), np.uint8)
for x, y, a, b in ((1850, 1950, 740, 1150), (1850, 3350, 640, 600)): cv2.ellipse(part, (x, y), (a, b), 0, 0, 360, 1, -1)
for x, y, a, b in ((1490, 1815, 245, 115), (2205, 1815, 245, 115), (1500, 1690, 270, 75), (2220, 1680, 285, 80), (1875, 2660, 320, 75), (1850, 2335, 190, 45)): cv2.ellipse(part, (x, y), (a, b), 0, 0, 360, 0, -1)
skin = cv2.erode(skin * part, K(25)); M = G(skin.astype(np.float32), 12)[..., None] * skin[..., None]
# 1. dots: small round dark or red specks, not lines
g = G(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), 1.6); rd = G((lab[..., 1] * 2 + 100).clip(0, 255).astype(np.uint8), 2)
hit = ((cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, K(31)) > 6) | (cv2.morphologyEx(rd, cv2.MORPH_TOPHAT, K(31)) > 7)).astype(np.uint8) * skin; hit[:2130] = 0   # the lines of the forehead and of the eyes are left alone
n, lb, st, _ = cv2.connectedComponentsWithStats(hit); ok = np.zeros(n, np.uint8)
for i in range(1, n):
    x, y, a, b, s = st[i]; ok[i] = max(a, b) < 30 and s > 12 and max(a, b) / min(a, b) < (4 if 1540 < x < 1760 and 2420 < y < 2560 else 2.3)
dots = cv2.dilate(ok[lb], K(9))
for x, y, r in ((1225, 1134, 12), (1295, 1405, 14)): cv2.circle(dots, (x, y), r, 1, -1)
print("dots", int(ok.sum()))
fill = cv2.inpaint(im, dots, 7, cv2.INPAINT_TELEA).astype(np.float32); rng = np.random.default_rng(5)
t = G(dots.astype(np.float32), 2)[..., None]; fine = im.astype(np.float32) - G(im.astype(np.float32), 2); f = im * (1 - t) + (G(fill, 2) + np.roll(fine, (47, 31), (0, 1))) * t
f = f * M + im * (1 - M)
# 2. blotchy colour: the colour is smoothed, the light stays
lab = cv2.cvtColor((f / 255).clip(0, 1).astype(np.float32), cv2.COLOR_BGR2LAB); m = M[..., 0]; den = G(m, 26) + 1e-3
for c in (1, 2): lab[..., c] += (G(lab[..., c] * m, 26) / den - lab[..., c]) * m * .4
f = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).clip(0, 1) * 255
# 3. folds between the eyebrows and above them
f -= (G(f, 4) - G(f, 46)) * zone((1845, 1570, 130, 160, 1), s=32) * .6
# 4. vertical streaks of the shaded cheek; the tense chin is calmer
v = G(f, 2, 26); f -= np.clip(v - G(v, 26, 1), -10, 10) * zone((2410, 2430, 110, 380, 1), (1800, 1330, 420, 170, .65), s=28) * .85
f -= (G(f, 9) - G(f, 60)) * zone((1870, 2960, 330, 130, 1), (1860, 2800, 260, 70, .7), s=40) * .3
# 5. the last specks: above the lip, on the shaded cheek, at the corner of the mouth
c = f.clip(0, 255).astype(np.uint8); cl = G(cv2.morphologyEx(G(c, 1.2), cv2.MORPH_CLOSE, K(25)), 5).astype(np.float32); cl -= G(cl, 30) - G(f.astype(np.float32), 30); grain = np.roll(f - G(f, 2), (-160, -330), (0, 1))
f += (np.maximum(cl, f) + grain * .6 - f) * zone((1570, 2518, 62, 36, 1), (1690, 2492, 66, 80, 1), (2405, 2430, 60, 45, 1), (2425, 2612, 26, 30, 1), (1525, 2730, 45, 26, .8), s=12) * np.clip((cl - f).mean(2, keepdims=True) / 5, 0, 1)
out = (f + .5).clip(0, 255).astype(np.uint8); cv2.imwrite(D + "RH_anchor_v3.png", out); cv2.imwrite(D + "RH_anchor_v3_2k.png", cv2.resize(out, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
cv2.imwrite(".preview/richard_portrait/portret.jpg", cv2.resize(out, (2000, int(2000 * H / W)), interpolation=cv2.INTER_AREA), [1, 94])
cv2.imwrite(".preview/rost/u0.jpg", out[900:2300, 950:2750], [1, 92]); cv2.imwrite(".preview/rost/s0.jpg", out[2250:3050, 1400:2600], [1, 92]); cv2.imwrite(".preview/rost/m.jpg", cv2.resize(np.dstack([dots * 255, skin * 90, skin * 90]), None, fx=.2, fy=.2))
