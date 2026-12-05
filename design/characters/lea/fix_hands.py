# Lea, hands: LE_hands_v2 had the ring mark on the RIGHT hand -> mirrored; the mark is made fainter, the skin less red, veins softer.
import cv2
import numpy as np

S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/LE_hands_v2"
im = cv2.flip(cv2.imread(S + ".png"), 1)
lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
H, W = lab.shape[:2]
hand = cv2.GaussianBlur((lab[..., 2] > 5).astype(np.float32), (0, 0), 3)
a = lab[..., 1]
a -= hand * np.clip(a - 9, 0, None) * .35
L = lab[..., 0]


def ell(x, y, rx, ry, ang, soft):
    m = np.zeros((H, W), np.float32)
    cv2.ellipse(m, (int(x * W), int(y * H)), (int(rx * W), int(ry * W)), ang, 0, 360, 1, -1)
    return cv2.GaussianBlur(m, (0, 0), soft)


for x in (.29, .71):                                     # backs of the hands: soften the relief of the veins, keep the pores
    m = ell(x, .4, .085, .13, 0, 35) * hand
    L -= .55 * m * (cv2.GaussianBlur(L, (0, 0), 7) - cv2.GaussianBlur(L, (0, 0), 45))
x, y = 1 - (.1 + .8 * 245 / 1200), .1 + .85 * 520 / 952  # the ring mark
m = ell(x, y, .032, .022, 0, 8)
for c in range(3):
    ch = lab[..., c]
    base = cv2.GaussianBlur(ch, (0, 0), sigmaX=6, sigmaY=60)
    ch -= .6 * m * (cv2.GaussianBlur(ch, (0, 0), 4) - base)
out = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
cv2.imwrite(S + "c.png", np.clip(out * 255 + .5, 0, 255).astype(np.uint8))
print(W, H, round(x * W), round(y * H))
