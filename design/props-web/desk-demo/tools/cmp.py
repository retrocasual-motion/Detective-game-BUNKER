# cmp.py <out.jpg> <цель> <демо> "x0,y0,x1,y1 (доли цели)" ["x0,y0,x1,y1 (доли демо)"] — участок цели рядом с участком демо, одной высоты
import sys, cv2, numpy as np
out, a, b = sys.argv[1], cv2.imread(sys.argv[2]), cv2.imread(sys.argv[3]); fa = [float(v) for v in sys.argv[4].split(',')]; fb = [float(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else fa
def cut(im, f): h, w = im.shape[:2]; return im[int(f[1] * h):int(f[3] * h), int(f[0] * w):int(f[2] * w)]
ca, cb = cut(a, fa), cut(b, fb); H = 760; r = [cv2.resize(c, (round(c.shape[1] * H / c.shape[0]), H), interpolation=cv2.INTER_AREA if c.shape[0] > H else cv2.INTER_CUBIC) for c in (ca, cb)]
cv2.imwrite(out, np.hstack([r[0], np.zeros((H, 8, 3), np.uint8), r[1]]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(out, a.shape, b.shape)
