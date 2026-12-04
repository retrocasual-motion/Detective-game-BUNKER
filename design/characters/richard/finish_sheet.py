# Richard's sheet by code: dark specks on the cheeks, the jaw and the chin of the turned heads are filled from the skin around them (only there: the lines stay); the right profile is the mirrored left one; full-length heads are 11 % smaller.
import sys; sys.path.insert(0, "design/characters")
import cv2, numpy as np
from head_scale import shrink
from skin_calm import calm
D = "E:/Projects/bunker-media/references/characters/richard/sheet_v1/RH_"
R = lambda n: cv2.imread(D + n + ".png"); W = lambda n, a: cv2.imwrite(D + n + ".png", a)
a = calm(R("head_34L_v5"), (1010, 1270, 190, 270, 10), (900, 1180, 90, 90, 0), (700, 1620, 270, 110, 0), (860, 1500, 130, 110, 0), (740, 1300, 110, 50, 12), (1080, 1600, 130, 180, 25), (540, 1290, 60, 60, 0)); W("head_34L_v6", a)
b = calm(R("head_34R_v5"), (740, 1330, 160, 260, -10), (800, 1560, 190, 130, 25), (1000, 1660, 200, 80, 10), (640, 1650, 110, 180, -20), (1010, 1385, 80, 60, -20), (1010, 1270, 70, 60, 0)); W("head_34R_v6", b)
c = calm(R("head_profL_v5"), (770, 1200, 190, 250, 0), (640, 1500, 250, 110, 0), (440, 1300, 60, 50, 0), (760, 1660, 110, 160, 30), (430, 1110, 60, 50, 0)); W("head_profL_v6", c); W("head_profR_v6", c[:, ::-1])
for n, p in (("body_front", (842, 467, 600, 125)), ("body_34", (830, 491, 625, 125))): W(n + "_v2", shrink(R(n + "_v1"), .89, *p))
cv2.imwrite(".preview/rost/q1.jpg", np.hstack([a[700:1800, 400:1300], b[700:1800, 400:1300]]), [1, 92]); cv2.imwrite(".preview/rost/q2.jpg", c[500:1800, 300:1500], [1, 92])
