# Full-length references: generators draw heads too big. Shrinks the head (and, smoothly, the neck) by a warp; the face
# is not redrawn. Plain backdrop only.
# Run: python head_scale.py src dst factor cx chin_y base_y head_half_width     (pixels of src; base_y - collar bottom)
import sys
import cv2
import numpy as np


def shrink(img, s0, cx, chin, base, hw):
    h, w = img.shape[:2]
    ys = np.arange(h, dtype=np.float32)
    t = np.clip((ys - chin) / (base - chin), 0, 1)
    s = s0 + (1 - s0) * (t * t * (3 - 2 * t))          # s0 above the chin -> 1 at the collar
    yo = ys.copy()                                       # where each source row lands
    acc = np.cumsum(s[:base][::-1])[::-1]
    yo[:base] = base - acc
    rows = np.arange(h, dtype=np.float32)
    src_y = np.interp(rows, yo, ys)                      # inverse map of rows
    top = rows < yo[0]
    src_y[top] = 0
    sy = np.interp(src_y, ys, s)
    u = np.abs(np.arange(w, dtype=np.float32) - cx)[None, :]
    r1, r2 = hw * 1.15, hw * 2.4
    sv = sy[:, None]
    v = np.where(u <= sv * r1, u / sv, r1 + (u - sv * r1) * (r2 - r1) / (r2 - sv * r1))
    v = np.where(u >= r2, u, v)
    mx = cx + np.sign(np.arange(w, dtype=np.float32) - cx)[None, :] * v
    my = np.repeat(src_y[:, None], w, 1)
    return cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)


if __name__ == "__main__":
    src, dst = sys.argv[1:3]
    f = float(sys.argv[3])
    cx, chin, base, hw = map(int, sys.argv[4:8])
    out = shrink(cv2.imdecode(np.fromfile(src, np.uint8), 1), f, cx, chin, base, hw)
    cv2.imencode(".png", out)[1].tofile(dst)
