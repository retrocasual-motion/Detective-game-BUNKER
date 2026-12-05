# Tom's sheet: the shots become the reference files; the right profile is the mirrored left one; an overview for the eye.
import cv2, numpy as np
B = "E:/Projects/bunker-media/references/characters/tom/sheet_v1/TB_"
for k in ("head_34L", "head_34R", "head_profL", "head_34L_beard", "body_front", "body_34"):
    i = cv2.imread(B + k + "_s1.png")
    if k.startswith("head"): i = cv2.resize(i, (i.shape[1] // 2, i.shape[0] // 2), interpolation=cv2.INTER_AREA)
    cv2.imwrite(B + k + "_v1.png", i)
cv2.imwrite(B + "head_profR_v1.png", cv2.imread(B + "head_profL_v1.png")[:, ::-1])
f = lambda k, h: (lambda i: cv2.resize(i, (round(i.shape[1] * h / i.shape[0]), h), interpolation=cv2.INTER_AREA))(cv2.imread(B + k + "_v1.png"))
top = np.hstack([f(k, 760) for k in ("anchor", "expr_smile", "head_34L", "head_34R")]); mid = np.hstack([f(k, 760) for k in ("head_profL", "head_profR", "head_34L_beard")])
low = np.hstack([f(k, 1000) for k in ("body_front", "body_34")])
W = top.shape[1]; pad = lambda a: cv2.copyMakeBorder(a, 0, 0, 0, W - a.shape[1], cv2.BORDER_CONSTANT, value=(235, 235, 235))
mid = np.hstack([mid, low[:760, :0]]) if False else mid
cv2.imwrite(B + "sheet_overview_v1.jpg", np.vstack([top, pad(np.hstack([mid, cv2.resize(low, (round(low.shape[1] * 760 / 1000), 760), interpolation=cv2.INTER_AREA)]))]), [1, 92])
