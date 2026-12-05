# Left profile: only one scar, no marks; right profile = the left one mirrored, without the scar (the scar is above his left eyebrow).
import cv2, numpy as np
S = "E:/Projects/bunker-media/references/characters/nik/sheet_v1/"; im = cv2.imread(S + "NK_head_profL_v4.png")
def patch(im, pts, width, dx, dy):                               # points on the crop (300, 480)
    m = np.zeros(im.shape[:2], np.uint8); cv2.polylines(m, [np.array(pts, np.int32) + (300, 480)], False, 255, width); x, y, w, h = cv2.boundingRect(m)
    return cv2.seamlessClone(np.roll(np.roll(im, dx, 1), dy, 0), im, m, (x + w // 2, y + h // 2), cv2.NORMAL_CLONE)
im = patch(im, [(330, 215), (345, 262), (352, 300), (360, 345)], 34, -48, 0)
im = patch(im, [(252, 556), (268, 570)], 34, -50, -20); im = patch(im, [(212, 163), (214, 166)], 18, -26, -16)
cv2.imwrite(S + "NK_head_profL_v5.png", im)
r = patch(im, [(280, 100), (240, 140), (210, 180), (180, 215), (152, 262)], 34, -46, -10); cv2.imwrite(S + "NK_head_profR_v5.png", r[:, ::-1])
cv2.imwrite(".preview/nik_tattoo/_p.jpg", np.hstack([im[300:1300, 200:1100], r[300:1300, 200:1100][:, ::-1]]))
