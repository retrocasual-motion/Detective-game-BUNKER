# Lea, roll 05, chosen pose LP-D (author 03.12: leg over leg): the faint mark of the removed ring on the left ring finger, wall spot removed.
# Run: python finish_pose.py -> LE_IS_M_v2.png, LE_IS_M_v2_1080.png
import cv2
import numpy as np

D = "E:/Projects/bunker-media/references/characters/lea/interview_m_v1/"
im = cv2.imread(D + "LP-D_c.png").astype(np.float32)
H, W = im.shape[:2]
y, x = np.mgrid[:H, :W].astype(np.float32)
for px, py, r in ((3499, 1113, 45), (4776, 1254, 22)):           # wall spots
    m = np.exp(-(((x - px) / r) ** 2 + ((y - py) / r) ** 2) ** 2)[..., None]
    im = im * (1 - m) + cv2.blur(im, (201, 201)) * m
# ring mark: a narrow band across the finger; cx, cy - centre, (ux, uy) - along the finger
cx, cy, ux, uy = 2486, 2578, -.56, .83
u = (x - cx) * ux + (y - cy) * uy
v = (x - cx) * -uy + (y - cy) * ux
u = u - (v / 34) ** 2 * 3                                        # the band wraps round the finger
m = np.exp(-(u / 8.5) ** 4) * np.clip((37 - np.abs(v)) / 8, 0, 1)
m = cv2.GaussianBlur(m, (0, 0), 2.2)
lab = cv2.cvtColor(im / 255, cv2.COLOR_BGR2LAB)
lab[..., 0] += 4.2 * m
lab[..., 1] -= 2.6 * m
edge = np.exp(-((u - 11) / 3.5) ** 2) * np.clip((34 - np.abs(v)) / 10, 0, 1)      # the dent: a soft shade on the lower edge
lab[..., 0] -= 1.8 * cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 1.5)
out = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8)
cv2.imwrite(D + "LE_IS_M_v2.png", out)
cv2.imwrite(D + "LE_IS_M_v2_1080.png", cv2.resize(out, (1920, 1080), interpolation=cv2.INTER_AREA))
cv2.imwrite(".preview/lea_video05/_z.jpg", cv2.resize(out[2400:2900, 2200:2800], (1200, 1000), interpolation=cv2.INTER_CUBIC))
cv2.imwrite(".preview/lea_video05/LE_video05_v2.jpg", cv2.resize(out, (1920, 1072), interpolation=cv2.INTER_AREA), [1, 93])
