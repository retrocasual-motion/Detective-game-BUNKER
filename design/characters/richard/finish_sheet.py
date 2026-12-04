# Richard's sheet by code: dark specks on the cheeks, the jaw and the chin of the turned heads are filled from the skin around them (only there: the lines stay); the right profile is the mirrored left one; full-length heads are 11 % smaller.
import sys; sys.path.insert(0, "design/characters")
import cv2, numpy as np
from head_scale import shrink
D = "E:/Projects/bunker-media/references/characters/richard/sheet_v1/RH_"
R = lambda n: cv2.imread(D + n + ".png"); W = lambda n, a: cv2.imwrite(D + n + ".png", a)
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
def calm(im, *zones, k=15):                              # zones: x, y, rx, ry, angle
    f = im.astype(np.float32); z = np.zeros(im.shape[:2], np.float32)
    for x, y, a, b, t in zones: cv2.ellipse(z, (x, y), (a, b), t, 0, 360, 1, -1)
    lab = cv2.cvtColor(f / 255, cv2.COLOR_BGR2LAB); w = G(lab, 3); skin = ((w[..., 1] > 4) & (w[..., 2] > 5) & (w[..., 0] > 20)).astype(np.uint8)
    z = G(z, 22) * G(cv2.erode(skin, K(17)).astype(np.float32), 5); L = lab[..., 0]; s = G(L, 1.1)
    c = G(cv2.morphologyEx(s, cv2.MORPH_CLOSE, K(k)), 3); c -= G(c, 18) - G(L, 18)           # the light of the place stays
    dark = np.clip((c - s) / 1.2, 0, 1); dark = G(cv2.dilate(dark, K(3)), 1); grain = np.clip(L - G(L, 1.2), -.8, .8)
    lab[..., 0] = L + (c + grain * .9 - L) * dark * z * .9
    m = skin * z
    for i in (1, 2): q = G(lab[..., i] * skin, 14) / (G(skin.astype(np.float32), 14) + 1e-3); lab[..., i] += (q - lab[..., i]) * m * .6
    return (cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).clip(0, 1) * 255 + .5).astype(np.uint8)
a = calm(R("head_34L_v5"), (1010, 1270, 190, 270, 10), (900, 1180, 90, 90, 0), (700, 1620, 270, 110, 0), (860, 1500, 130, 110, 0), (740, 1300, 110, 50, 12), (1080, 1600, 130, 180, 25), (540, 1290, 60, 60, 0)); W("head_34L_v6", a)
b = calm(R("head_34R_v5"), (740, 1330, 160, 260, -10), (800, 1560, 190, 130, 25), (1000, 1660, 200, 80, 10), (640, 1650, 110, 180, -20), (1010, 1385, 80, 60, -20), (1010, 1270, 70, 60, 0)); W("head_34R_v6", b)
c = calm(R("head_profL_v5"), (770, 1200, 190, 250, 0), (640, 1500, 250, 110, 0), (440, 1300, 60, 50, 0), (760, 1660, 110, 160, 30), (430, 1110, 60, 50, 0)); W("head_profL_v6", c); W("head_profR_v6", c[:, ::-1])
for n, p in (("body_front", (842, 467, 600, 125)), ("body_34", (830, 491, 625, 125))): W(n + "_v2", shrink(R(n + "_v1"), .89, *p))
cv2.imwrite(".preview/rost/q1.jpg", np.hstack([a[700:1800, 400:1300], b[700:1800, 400:1300]]), [1, 92]); cv2.imwrite(".preview/rost/q2.jpg", c[500:1800, 300:1500], [1, 92])
