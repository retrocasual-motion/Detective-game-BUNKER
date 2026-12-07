# Kate, full-length frames: puts the edited fragments of build_body_crop_job.py back, only where something was wrong
# (foot scribble, watch case on the outer wrist). Run: python clean_body.py [preview.jpg] -> KT_body_front_v1c, _side_v1c
import sys
import cv2
import numpy as np
from build_body_crop_job import CROPS, S

SPOTS = {"KT_bc_feetF": [(968, 2322, 1008, 2376), (970, 2284, 988, 2308)], "KT_bc_feetS": [(798, 2368, 846, 2408)],
         "KT_bc_wrist": [(814, 1384, 880, 1440)]}
out = {}
for k, (f, (x0, y0, x1, y1)) in CROPS.items():
    im = out.setdefault(f, cv2.imread(S + f + ".png"))
    src = cv2.resize(im[y0:y1, x0:x1], (1200, 900), interpolation=cv2.INTER_LANCZOS4)
    new = cv2.resize(cv2.imread(S + k + ".png"), (1200, 900), interpolation=cv2.INTER_AREA)
    W = np.eye(2, 3, dtype=np.float32)
    g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (0, 0), 2)
    cc, W = cv2.findTransformECC(g(src), g(new), W, cv2.MOTION_AFFINE, (3, 100, 1e-6), None, 5)
    new = cv2.warpAffine(new, W, (1200, 900), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    small = cv2.resize(new, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(float)
    m = np.zeros((y1 - y0, x1 - x0))
    for a, b, c, d in SPOTS[k]:
        m[b - y0:d - y0, a - x0:c - x0] = 1
    m = cv2.GaussianBlur(m, (0, 0), 2)[..., None]
    old = im[y0:y1, x0:x1].astype(float)
    ring = (m[..., 0] > .05) & (m[..., 0] < .5)                       # match the colour along the seam
    small += np.median(old[ring] - small[ring], 0)
    im[y0:y1, x0:x1] = np.clip(old * (1 - m) + small * m, 0, 255).astype(np.uint8)
    print(k, "ecc %.3f" % cc)
for f, im in out.items():
    cv2.imwrite(S + f.replace("_v1p", "_v1").replace("_v1", "_v1c") + ".png", im)
if len(sys.argv) > 1:
    cv2.imwrite(sys.argv[1], np.hstack([cv2.resize(out[f][b[1]:b[3], b[0]:b[2]], (640, 480), interpolation=cv2.INTER_CUBIC)
                                        for f, b in CROPS.values()]))
