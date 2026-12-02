# Removes the brown blotchy stain from the lower pocket of Dan's vest (author 03.12: "неприятный шум").
# The generator's edit did not remove it, so it is done here: inside a feathered mask over the pocket body
# the mid-scale blotches are lifted to the pocket's broad tone (lighten-only, colour pulled to the broad tone);
# the canvas weave, seams and folds (fine detail) stay as they are.
# Usage: python clean_pocket.py <src.png> <dst.png> <x0> <y0> <x1> <y1>   (pocket body box in pixels)
import sys
import numpy as np
import cv2

src, dst = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3:7])
img = cv2.imread(src, cv2.IMREAD_COLOR).astype(np.float32)
h, w = img.shape[:2]
k = max(w, h) / 4800.0                      # scale against the 4K anchor

lab = cv2.cvtColor(img / 255.0, cv2.COLOR_BGR2Lab)
mid = cv2.GaussianBlur(lab, (0, 0), 16 * k)    # blotch scale
broad = cv2.GaussianBlur(lab, (0, 0), 160 * k)  # pocket's overall tone

mask = np.zeros((h, w), np.float32)
cv2.ellipse(mask, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1.0, -1)
mask = cv2.GaussianBlur(mask, (0, 0), 45 * k)

d = broad - mid
d[..., 0] = np.maximum(d[..., 0], 0)          # lightness: lighten only
out = lab + d * mask[..., None]
res = cv2.cvtColor(out, cv2.COLOR_Lab2BGR) * 255.0
cv2.imwrite(dst, np.clip(res, 0, 255).astype(np.uint8))
print("ok", dst)
