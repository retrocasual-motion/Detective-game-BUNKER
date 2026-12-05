# Nik, video 07, seat, round 5 (author 04.12: the hands must stay as they were, the chair must be the same everywhere).
# Layout: the empty plate with its real chair + legs of NS-16 scaled to the real knee height + the upper body with the hands of NK_IS_W_v1.
import cv2, numpy as np
C = "E:/Projects/bunker-media/references/"; N = C + "characters/nik/"; D = N + "interview_m_v1/"
pl = cv2.imread(C + "locations/interview_set/v1/IS_wide_empty_1.png"); v = cv2.imread(D + "NK_IS_W_v1.png"); g = cv2.imread(N + "seat_v1/NS-16.png")
H, W = pl.shape[:2]; X0, X1 = 1532, 3990
CX, FLOOR, S_UP, S_LEG, DY = 2761, 3010, .95, .865, 95                          # chair axis, soles, scale of the upper body and of the legs, how much lower he sits
def cut(im, w, fg, pr):                                                          # grabCut on a view of width w
    s = cv2.resize(im, (w, round(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_AREA); m = np.full(s.shape[:2], cv2.GC_BGD, np.uint8)
    for p in pr: cv2.fillPoly(m, [np.array(p)], cv2.GC_PR_FGD)
    for p in fg: cv2.fillPoly(m, [np.array(p)], cv2.GC_FGD)
    cv2.grabCut(s, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); return cv2.resize(((m == 1) | (m == 3)).astype(np.float32), (im.shape[1], im.shape[0]))
up = cut(v, 1920, [[(930, 170), (1005, 170), (1010, 300), (1100, 350), (1120, 560), (1030, 610), (985, 690), (940, 690), (900, 610), (820, 560), (840, 350), (925, 300)]],
         [[(890, 130), (1045, 130), (1050, 290), (1165, 340), (1165, 590), (1060, 640), (1000, 712), (920, 712), (880, 640), (775, 590), (780, 340), (885, 290)]])
lg = cut(g, 640, [[(200, 470), (255, 470), (262, 560), (262, 770), (215, 780), (222, 700), (200, 560)], [(392, 560), (395, 470), (448, 470), (446, 560), (428, 700), (432, 780), (385, 770), (385, 700)]],
         [[(180, 448), (262, 447), (272, 500), (270, 565), (280, 775), (250, 798), (190, 798), (210, 715), (186, 560)], [(378, 500), (388, 447), (462, 448), (462, 560), (440, 715), (446, 798), (395, 798), (368, 770), (380, 565)]])
o = pl.astype(np.float32)
def put(im, m, A, e):
    global o
    M = cv2.GaussianBlur(cv2.warpAffine(m, A, (W, H)), (0, 0), e)[..., None]; o = o * (1 - M) + cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_LINEAR) * M
for d in (-1, 1): cv2.fillPoly(o, [np.array([(CX + d * x, y) for x, y in ((10, 1790), (330, 1760), (430, 1900), (430, 2010), (250, 2040), (60, 1975), (10, 1960))], np.int32)], (84, 58, 50))     # thighs, seen almost end-on
k = 2458 / g.shape[1] * S_LEG; put(g, lg, np.float32([[k, 0, CX - k * g.shape[1] * 322 / 640], [0, k, FLOOR - k * g.shape[0] * 795 / 800]]), 3)
put(v, up, np.float32([[S_UP, 0, CX - S_UP * 2775], [0, S_UP, 2006 * (1 - S_UP) + DY]]), 2)
o = np.clip(o, 0, 255).astype(np.uint8); cv2.imwrite(D + "_seat5.png", o[:, X0:X1])
cv2.imwrite(".preview/nik_wide/_l.jpg", cv2.resize(o[:, X0:X1], (1000, 1250), interpolation=cv2.INTER_AREA))
