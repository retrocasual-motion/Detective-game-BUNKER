# Mika: code-only clean-up of the J3 portraits: folds between the eyebrows, small moles, lipstick-dark lips. Pores stay.
# Coordinates are taken on a face crop (420x580 of the 1000 px wide frame, shown 840x1160). Run: python clean_j3.py -> JC-1c, JC-2c, JD-2c
import cv2
import numpy as np

S = "E:/Projects/bunker-media/references/characters/mika/sheet_v1/"
K = 1.792
P = {"JC-1": dict(o=(290, 200), fold=[(375, 370, 95, 130)], spots=[(410, 235), (680, 895)], lips=(425, 915, 185, 80)),
     "JC-2": dict(o=(310, 220), fold=[(310, 370, 110, 130)], spots=[(355, 235), (195, 930)], lips=(380, 865, 180, 80)),
     "JD-2": dict(o=(270, 200), fold=[(315, 400, 110, 130), (690, 400, 60, 130)], spots=[(335, 273), (345, 222)], lips=(400, 935, 190, 80))}


def ell(shape, x, y, rx, ry, soft):
    m = np.zeros(shape, np.float32)
    cv2.ellipse(m, (int(x), int(y)), (int(rx), int(ry)), 0, 0, 360, 1, -1)
    return cv2.GaussianBlur(m, (0, 0), soft)


for n, p in P.items():
    im = cv2.imread(S + n + ".png")
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    ox, oy = (v * 3.584 for v in p["o"])
    f = lambda x, y: (ox + x * K, oy + y * K)
    sh = lab.shape[:2]
    for x, y, rx, ry in p["fold"]:  # vertical folds: long along y, narrow along x
        m = ell(sh, *f(x, y), rx * K * .8, ry * K * .8, 35)
        brow = cv2.GaussianBlur((cv2.GaussianBlur(lab[..., 0], (0, 0), 6) < 46).astype(np.float32), (0, 0), 12)
        m = m * np.clip(1 - 2.5 * brow, 0, 1)
        for c in range(3):
            ch = lab[..., c]
            st = cv2.GaussianBlur(ch, (0, 0), sigmaX=4, sigmaY=22) - cv2.GaussianBlur(ch, (0, 0), sigmaX=45, sigmaY=22)
            ch -= .8 * m * st
    for x, y in p["spots"]:
        x, y = (int(v) for v in f(x, y))
        r = 110
        a = lab[y - r:y + r, x - r:x + r]
        d = cv2.GaussianBlur(a[..., 0], (0, 0), 14) - cv2.GaussianBlur(a[..., 0], (0, 0), 2)
        near = ell(a.shape[:2], r, r, 42, 42, 8)
        h = cv2.dilate(((d > 1.2) & (near > .3)).astype(np.uint8), np.ones((11, 11), np.uint8)).astype(np.float32)
        w = cv2.GaussianBlur(1 - h, (0, 0), 16)[..., None] + 1e-4
        base = cv2.GaussianBlur(a * (1 - h)[..., None], (0, 0), 16) / w
        fine = np.roll(a - cv2.GaussianBlur(a, (0, 0), 6), (55, 55), (0, 1))
        hf = cv2.GaussianBlur(h, (0, 0), 5)[..., None]
        a[:] = a * (1 - hf) + (base + fine) * hf
    x, y, rx, ry = p["lips"]
    e = ell(sh, *f(x, y), rx * K, ry * K, 25)
    q = cv2.GaussianBlur(np.clip((lab[..., 1] - 15) / 6, 0, 1), (0, 0), 6) * e
    lab[..., 0] += 5 * q
    lab[..., 1] -= q * np.clip(lab[..., 1] - 14, 0, None) * .35
    lab[..., 2] += 2.5 * q
    out = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    cv2.imwrite(S + n + "c.png", np.clip(out * 255 + .5, 0, 255).astype(np.uint8))
