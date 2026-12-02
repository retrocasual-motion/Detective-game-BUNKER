# Aligns the wall colour of a generated room-IS frame to the empty plate (per-channel gains), as was done by hand
# for EM_IS_M_*_c and AD_IS_M_*_c (02.12): the generator drifts the grey wall; gains measured on wall patches
# away from the person are applied to the whole frame (this also warms the skin a little - the author liked it
# on Emma). Patches are given as fractions of the frame, so plate and frame may differ in size.
# Usage: python wall_align.py <plate.png> <src.png> <dst.png>
import sys
import numpy as np
from PIL import Image

PATCHES = [(0.03, 0.05, 0.13, 0.25), (0.87, 0.05, 0.97, 0.25),   # upper left / upper right wall
           (0.03, 0.35, 0.13, 0.55), (0.87, 0.35, 0.97, 0.55)]   # middle left / middle right wall


def means(a):
    h, w = a.shape[:2]
    return np.array([a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3).mean(0)
                     for x0, y0, x1, y1 in PATCHES])


plate = np.asarray(Image.open(sys.argv[1]).convert("RGB"), np.float32)
src = np.asarray(Image.open(sys.argv[2]).convert("RGB"), np.float32)
mp, ms = means(plate), means(src)
gains = (mp / ms).mean(0)
print("plate", mp.round().astype(int).tolist())
print("frame", ms.round().astype(int).tolist())
print("gains", gains.round(3).tolist())
Image.fromarray(np.clip(src * gains, 0, 255).astype(np.uint8)).save(sys.argv[3])
