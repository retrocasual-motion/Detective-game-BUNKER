# Anchor from GA-4: the small dent and the hard shadow between the eyebrows are softened, the pores stay.
import cv2, numpy as np
D = "E:/Projects/bunker-media/references/characters/gabriel/sheet_v1/"; im = cv2.imread(D + "GA-4.png").astype(np.float32)
m = np.zeros(im.shape[:2], np.float32); cv2.ellipse(m, (1785, 1525), (105, 120), 0, 0, 360, 1, -1); cv2.ellipse(m, (1870, 1600), (55, 80), 0, 0, 360, .6, -1); m = cv2.GaussianBlur(m, (0, 0), 28)[..., None]
Y, X = slice(1100, 2000), slice(1300, 2300); z = im[Y, X]; im[Y, X] = z - (cv2.GaussianBlur(z, (0, 0), 4) - cv2.GaussianBlur(z, (0, 0), 48)) * m[Y, X] * .85
im = np.clip(im + .5, 0, 255).astype(np.uint8); cv2.imwrite(D + "GB_anchor_v1.png", im); cv2.imwrite(D + "GB_anchor_v1_2k.png", cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
cv2.imwrite(".preview/gabriel_portrait/_z.jpg", im[1300:2300, 1000:2800], [1, 92]); cv2.imwrite(".preview/gabriel_portrait/portret.jpg", cv2.resize(im, (1350, 1808), interpolation=cv2.INTER_AREA), [1, 94])
