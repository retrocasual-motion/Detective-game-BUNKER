# Young Richard's portrait from RYA-2: the eyes are untouched; the aged folds under them, the forehead lines and the folds between the eyebrows are softened, specks are gone, the eyebrows a little darker.
import sys; sys.path.insert(0, "design/characters")
import cv2, numpy as np
from skin_calm import calm, G
D = "E:/Projects/bunker-media/references/characters/richard/sheet_v1/"; im = cv2.imread(D + "RYA-2.png"); H, W = im.shape[:2]
im = calm(im, (1390, 2290, 210, 330, 0), (2330, 2320, 200, 330, 0), (1852, 3020, 440, 170, 0), (1533, 2529, 140, 75, -15), (2193, 2540, 140, 80, 15), (1852, 3320, 460, 180, 0), (1480, 2880, 160, 160, 0), (2230, 2880, 170, 170, 0), q=1.7)
m = np.zeros((H, W), np.uint8); cv2.circle(m, (1858, 2031), 17, 255, -1); im = cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA)
f = im.astype(np.float32)
def zone(*els, s=30):
    m = np.zeros((H, W), np.float32)
    for x, y, a, b, v in els: cv2.ellipse(m, (x, y), (a, b), 0, 0, 360, v, -1)
    return G(m, s)[..., None]
f -= (G(f, 3) - G(f, 34)) * zone((1440, 2050, 250, 85, 1), (2250, 2035, 240, 85, 1), (1235, 1915, 60, 80, .8), (2470, 1905, 50, 80, .8), s=20) * .72
f -= (G(f, 3) - G(f, 40)) * zone((1885, 1370, 620, 150, .7), (1830, 1650, 130, 170, .85), s=34) * .85
b = zone((1470, 1700, 250, 50, 1), (2240, 1690, 250, 50, 1), s=16); d = np.clip((G(f, 60) - G(f, 2)).mean(2, keepdims=True) / 18, 0, 1); f *= 1 - .24 * b * d     # eyebrows
out = (f + .5).clip(0, 255).astype(np.uint8); cv2.imwrite(D + "RHY_anchor_v1.png", out); cv2.imwrite(D + "RHY_anchor_v1_2k.png", cv2.resize(out, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
cv2.imwrite(".preview/rost/s1.jpg", out[1000:3500, 950:2750], [1, 90])
