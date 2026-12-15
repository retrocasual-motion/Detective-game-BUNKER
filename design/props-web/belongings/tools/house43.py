"""Снимок дома для рамки Эммы: щит из HS-6 и правки из HS-4 возвращаются на полный кадр HS-3.
python house43.py <папка probes/belongings/43>"""
import sys, cv2, numpy as np
D = sys.argv[1]
rd = lambda n: cv2.imread(f'{D}/SV_{n}.jpg')
base, h4, h6 = rd('HS-3'), rd('HS-4'), rd('HS-6')
H, W = base.shape[:2]

def align(src, M0=None):
    s, b = (cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in (src, base))
    o = cv2.SIFT_create(9000)
    ks, ds = o.detectAndCompute(s, None); kb, db = o.detectAndCompute(b, None)
    m = [p for p, q in cv2.BFMatcher().knnMatch(ds, db, k=2) if p.distance < .72 * q.distance]
    M, inl = cv2.estimateAffine2D(np.float32([ks[p.queryIdx].pt for p in m]), np.float32([kb[p.trainIdx].pt for p in m]),
                                  ransacReprojThreshold=4)
    print(len(m), int(inl.sum()), np.round(M, 3).tolist())
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA if abs(M[0, 0]) < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), M

a4, _ = align(h4)
a6, M6 = align(h6)

def soft(polys, r):
    m = np.zeros((H, W), np.float32)
    for p in polys: cv2.fillPoly(m, [np.int32(p)], 1)
    return cv2.GaussianBlur(m, (0, 0), r)[..., None]

def tone(src, mask):
    """подгоняет средний тон кольца вокруг маски"""
    ring = (cv2.dilate((mask[..., 0] > .5).astype(np.uint8), np.ones((61, 61))) > 0) & (mask[..., 0] < .05)
    return np.clip(src.astype(np.float32) + (base[ring].astype(np.float32).mean(0) - src[ring].astype(np.float32).mean(0)), 0, 255)

out = base.astype(np.float32)
R = lambda x0, y0, x1, y1: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
# из HS-4: калитка без листа, нет обрубка стенки, нет веток
for box, r in ((R(2160, 820, 2620, 1170), 14), (R(1060, 660, 1460, 830), 16), (R(1640, 1275, 1780, 1350), 10)):
    m = soft([box], r); out = out * (1 - m) + tone(a4, m) * m
# из HS-6: щит и столб
P = lambda pts: (np.c_[np.float32(pts) * (2400 / 1900), np.ones(len(pts))] @ M6.T)
board = P([[752, 232], [1192, 198], [1202, 556], [764, 566]]); post = P([[945, 540], [1006, 540], [1022, 1140], [962, 1140]])
m = soft([board, post], 4); out = out * (1 - m) + tone(a6, m) * m
cv2.imwrite(f'{D}/SV_HS-7.jpg', out.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
