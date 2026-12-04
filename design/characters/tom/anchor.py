# The main portrait (TA-4) and the smile (TA-3) at their sharp size; the faint crease above the nose is levelled out, the skin texture stays.
import cv2, numpy as np
B = "E:/Projects/bunker-media/references/characters/tom/sheet_v1/"
for s, d, c in (("TA-4", "TB_anchor_v1", (588, 175)), ("TA-3", "TB_expr_smile_v1", (585, 240))):
    i = cv2.imread(B + s + ".png"); H, W = i.shape[:2]; i = cv2.resize(i, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    x, y = c[0] + W // 4 - 550, c[1] + int(H * .12); g = lambda z: cv2.GaussianBlur(i, (0, 0), z)
    m = np.zeros(i.shape[:2], np.float32); cv2.ellipse(m, (x, y), (62, 95), 0, 0, 360, 1, -1); m = cv2.GaussianBlur(m, (0, 0), 18)[..., None]
    cv2.imwrite(B + d + ".png", np.clip(i - (g(3) - g(34)) * m * .75, 0, 255))
