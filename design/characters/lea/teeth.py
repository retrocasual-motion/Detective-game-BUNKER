# Lea, teeth less yellow: inside an ellipse over the mouth the yellowish light pixels lose their yellow.
# Run: python teeth.py file x,y,rx,ry  (pixels of the 2K file) -> file + "t"
import sys
import cv2
import numpy as np

S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/"
im = cv2.imread(S + sys.argv[1] + ".png")
lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
x, y, rx, ry = map(int, sys.argv[2].split(","))
m = np.zeros(im.shape[:2], np.float32)
cv2.ellipse(m, (x, y), (rx, ry), 0, 0, 360, 1, -1)
L, a, b = (lab[..., i].copy() for i in range(3))
m *= np.clip((b - a) / 5, 0, 1) * np.clip((L - 35) / 12, 0, 1) * np.clip((9 - a) / 3, 0, 1)
m = cv2.GaussianBlur(m, (0, 0), 2)
lab[..., 2] -= m * np.clip(b - 7, 0, None) * .75
lab[..., 0] += m * 2
cv2.imwrite(S + sys.argv[1] + "t.png", np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8))
