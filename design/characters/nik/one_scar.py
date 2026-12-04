# NK39: remove the extra scar (image left) and the upper broken part of the right one; keep a single line above his left eyebrow. Skin is borrowed from the same rows.
import cv2, numpy as np
D = "E:/Projects/bunker-media/references/characters/nik/types_v1/"
im = cv2.imread(D + "NK39.png")
def patch(im, pts, width, dx):
    m = np.zeros(im.shape[:2], np.uint8); cv2.polylines(m, [np.array(pts, np.int32)], False, 255, width)
    src = np.roll(im, dx, 1); x, y, w, h = cv2.boundingRect(m)
    return cv2.seamlessClone(src, im, m, (x + w // 2, y + h // 2), cv2.NORMAL_CLONE)
im = patch(im, [(351, 284), (354, 310), (361, 334), (368, 360)], 15, -22)
im = patch(im, [(548, 313), (543, 335), (546, 352)], 19, 26)
cv2.imwrite(D + "NK39_scar1.png", im)
cv2.imwrite(".preview/nik_faces/_c.jpg", cv2.resize(im[180:560, 230:670], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
