# Lea: code-only clean-up of a fresh portrait (no new generation, so the skin keeps its pores).
# Softens: vertical forehead streaks, dark moles, light spots in the hair that look like earrings, red nose, too orange scarf.
# Run: python clean_portrait.py  -> LE-Q1c.png, LE-Q4c.png
import cv2
import numpy as np

S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/LE-"
# forehead, nose: ellipse x, y, rx, ry; skin: ellipses where moles are searched; hair: light spots x, y, r
P = {"Q1": dict(forehead=(1800, 1400, 420, 260), nose=(1800, 2130, 260, 330),
                skin=[(1330, 2330, 240, 380), (2280, 2330, 200, 400), (1800, 2920, 420, 170)],
                hair=[(1195, 2925, 75), (1000, 3125, 90)]),
     "Q4": dict(forehead=(1800, 1260, 480, 300), nose=(1790, 2100, 270, 360),
                skin=[(1270, 2330, 250, 420), (2320, 2330, 220, 420), (1790, 2960, 430, 170)],
                hair=[(1125, 2960, 75), (915, 3230, 80)])}


def ell(shape, x, y, rx, ry, soft):
    m = np.zeros(shape[:2], np.float32)
    cv2.ellipse(m, (x, y), (rx, ry), 0, 0, 360, 1, -1)
    return cv2.GaussianBlur(m, (0, 0), soft)


for n, p in P.items():
    im = cv2.imread(S + n + ".png")
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    L = lab[..., 0]
    m = ell(L.shape, *p["forehead"], 70)
    for c in range(3):  # what is long vertically and narrow horizontally is a streak
        ch = lab[..., c]
        st = cv2.GaussianBlur(ch, (0, 0), sigmaX=3, sigmaY=28) - cv2.GaussianBlur(ch, (0, 0), sigmaX=32, sigmaY=28)
        ch -= .85 * m * st
    skin = np.max([ell(L.shape, *e, 30) for e in p["skin"]], 0)
    g = cv2.GaussianBlur(L, (0, 0), 2)
    hat = cv2.morphologyEx(g, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))) - g
    mole = cv2.dilate((hat > 7).astype(np.uint8), np.ones((13, 13), np.uint8)) * (skin > .5)
    mf = cv2.GaussianBlur(mole.astype(np.float32), (0, 0), 4)[..., None] * .8
    w = cv2.GaussianBlur(1. - mole, (0, 0), 14)[..., None] + 1e-4
    around = cv2.GaussianBlur(lab * (1. - mole)[..., None], (0, 0), 14) / w
    fine = lab - cv2.GaussianBlur(lab, (0, 0), 14)
    fine = np.roll(fine, (60, 60), (0, 1))  # pores from the neighbouring skin
    lab = lab * (1 - mf) + (around + fine) * mf
    e = ell(L.shape, *p["nose"], 90)
    lab[..., 1] -= e * np.clip(lab[..., 1] - 13, 0, None) * .5
    for x, y, r in p["hair"]:
        h = ell(L.shape, x, y, r, r, 14)
        l = lab[..., 0]
        lab[..., 0] = l - np.clip(h * 1.3, 0, 1) * np.clip(l - 3, 0, None) * .97
        lab[..., 1:] *= (1 - h * .8)[..., None]
    b = lab[..., 2]
    sc = cv2.GaussianBlur(np.clip((b - 24) / 8, 0, 1), (0, 0), 4)
    sc[:2850] = 0
    sc = sc * (1 - skin)
    lab[..., 1] *= 1 - .4 * sc
    lab[..., 2] *= 1 - .24 * sc
    out = cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_LAB2BGR)
    cv2.imwrite(S + n + "c.png", np.clip(out * 255 + .5, 0, 255).astype(np.uint8))
    print(n, int(mole.sum()))
