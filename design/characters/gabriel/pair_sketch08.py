# Gabriel, roll 08: a small sketch of the frame - both people from GP1 on the two real chairs of the room (_room2.png), at their seated height (SCALE.md). Only a layout for the 4K photograph.
import cv2, numpy as np
O = "E:/Projects/bunker-media/references/characters/gabriel/interview_m_v1/"
g = cv2.resize(cv2.imread(O + "GP1.png"), (1920, 1080), interpolation=cv2.INTER_AREA); b = cv2.imread(O + "_room2.png").astype(np.float32)
# body outline (frame px of GP1), middle between the eyes, scale, target place of the eyes
V = [([(640, 200), (760, 260), (760, 470), (880, 560), (900, 800), (830, 900), (850, 1080), (420, 1080), (430, 880), (380, 800), (440, 520), (510, 460), (510, 260)], (655, 322), 1.07, (330, 289)),
     ([(1070, 125), (1225, 125), (1250, 190), (1250, 360), (1330, 430), (1270, 340), (1340, 300), (1460, 320), (1460, 640), (1470, 760), (1380, 780), (1350, 840), (1440, 980), (1450, 1080), (900, 1080), (920, 900), (880, 660), (890, 460), (1050, 370), (1040, 190)], (1144, 276), 1.045, (960, 246))]
for p, e, s, t in V:
    m = np.full((1080, 1920), cv2.GC_BGD, np.uint8); q = np.zeros_like(m); cv2.fillPoly(q, [np.int32(p)], 1); q = cv2.dilate(q, np.ones((15, 15))); m[q > 0] = cv2.GC_PR_FGD; z = cv2.erode(q, np.ones((95, 95))); m[z > 0] = cv2.GC_FGD
    d = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(g, m, None, *d, 6, cv2.GC_INIT_WITH_MASK); a = cv2.GaussianBlur(np.isin(m, (1, 3)).astype(np.float32), (0, 0), 1.5)
    A = np.float32([[s, 0, t[0] - s * e[0]], [0, s, t[1] - s * e[1]]]); w = cv2.warpAffine(a, A, (1920, 1080))[..., None]; b = b * (1 - w) + cv2.warpAffine(g, A, (1920, 1080), borderMode=cv2.BORDER_REPLICATE) * w
cv2.imwrite(O + "_sketch08.png", cv2.resize(np.uint8(b), (960, 540), interpolation=cv2.INTER_AREA))
