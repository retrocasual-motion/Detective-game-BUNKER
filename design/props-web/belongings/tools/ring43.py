"""Обводка номера ручкой на вырезке Эммы: чернила из SV_RG-2 (NB3) -> снимок 43-2 и вырезка в рамке FR-4.
Запуск: python ring43.py <папка 43>"""
import sys, cv2, numpy as np
D = sys.argv[1]
house = cv2.imread(f'{D}/SV_HS-8.jpg'); frame = cv2.imread(f'{D}/SV_FR-4.jpg')
X0, Y0, X1, Y1 = 940, 180, 1900, 900                      # тот же вырез, что отдавали генератору
W, H = X1 - X0, Y1 - Y0
g = cv2.resize(cv2.imread(f'{D}/SV_RG-2.jpg'), (W, H), interpolation=cv2.INTER_AREA)
src = house[Y0:Y1, X0:X1]

def sift_h(a, b, lo=0.75):
    s = cv2.SIFT_create(8000)
    ka, da = s.detectAndCompute(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), None); kb, db = s.detectAndCompute(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None)
    m = [p for p, q in cv2.BFMatcher().knnMatch(da, db, k=2) if p.distance < lo * q.distance]
    M, inl = cv2.findHomography(np.float32([ka[i.queryIdx].pt for i in m]), np.float32([kb[i.trainIdx].pt for i in m]), cv2.RANSAC, 3)
    print('совпадений', len(m), 'точных', int(inl.sum())); return M

g = cv2.warpPerspective(g, sift_h(g, src), (W, H), borderMode=cv2.BORDER_REPLICATE)
f, s = g.astype(np.float32), src.astype(np.float32)
# чернила: стало заметно синее, чем было
blue = (f[..., 0] - f[..., 1:].max(2)) - (s[..., 0] - s[..., 1:].max(2))
a = np.clip((blue - 14) / 40, 0, 1)
n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.25).astype(np.uint8), connectivity=8)
keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 120])
a *= cv2.dilate(keep.astype(np.uint8), np.ones((5, 5), np.uint8)); a = cv2.GaussianBlur(a, (0, 0), 0.7)
print('площадь чернил', round(float(a.mean()), 4), 'связных частей', int(len(np.unique(lab[keep]))))
out = house.copy(); out[Y0:Y1, X0:X1] = (s * (1 - a[..., None]) + f * a[..., None]).clip(0, 255).astype(np.uint8)
cv2.imwrite(f'{D}/SV_HS-9.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 96])

A = np.zeros(house.shape[:2], np.float32); A[Y0:Y1, X0:X1] = a
M = sift_h(house, frame); size = (frame.shape[1], frame.shape[0])
A = cv2.warpPerspective(A, M, size, flags=cv2.INTER_AREA)[..., None]; ink = cv2.warpPerspective(out, M, size, flags=cv2.INTER_AREA).astype(np.float32)
res = frame * (1 - A) + ink * A
cv2.imwrite(f'{D}/SV_FR-6.jpg', res.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
