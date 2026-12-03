# Lea, strict profile LE_head_profL_v2: the nose sticks out a little too far -> moved back by a local warp, nothing is repainted.
import cv2
import numpy as np

S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/LE_head_profL_v2"
im = cv2.imread(S + ".png")
H, W = im.shape[:2]
y, x = np.mgrid[:H, :W].astype(np.float32)
TIP, PX = (.185 * W, .455 * H), .014 * W
g = np.exp(-((x - TIP[0]) / (.11 * W)) ** 2 - ((y - TIP[1]) / (.06 * H)) ** 2)
out = cv2.remap(im, x - PX * g, y + .1 * PX * g, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
cv2.imwrite(S + "c.png", out)
