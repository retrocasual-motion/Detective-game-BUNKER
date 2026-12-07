# Gabriel's sheet by code: the right profile is the mirrored left one; the full-length pictures are mirrored (the plaster belongs to the LEFT hand), the head is 10 % smaller,
# the dirty spots of the T-shirt are gone; two black specks on the nails are gone.
import sys; sys.path.insert(0, "design/characters")
import cv2, numpy as np
from head_scale import shrink
D = "E:/Projects/bunker-media/references/characters/gabriel/sheet_v1/GB_"
R = lambda n: cv2.imread(D + n + ".png"); W = lambda n, a: cv2.imwrite(D + n + ".png", a)
W("head_profR_v2", R("head_profL_v1")[:, ::-1])
def shirt(im):                                           # one even faded colour: the hue follows the brightness, the grey smudges disappear
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L, a, b = cv2.split(lab); h, w = L.shape
    m = ((b > 22) & (a < 19) & (a > -6) & (L > 38)).astype(np.uint8); m[:int(h * .2)] = 0; m[int(h * .60):] = 0
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9))), cv2.MORPH_CLOSE, np.ones((61, 61)))
    n, lb, st, _ = cv2.connectedComponentsWithStats(m); m = (lb == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    f = cv2.GaussianBlur(cv2.erode(m, np.ones((31, 31))).astype(np.float32), (0, 0), 6); q = m > 0
    bins = np.arange(30, 95, 5); B = [np.percentile(b[q & (abs(L - x) < 5)], 65) if (q & (abs(L - x) < 5)).sum() > 500 else np.nan for x in bins]; A = [np.median(a[q & (abs(L - x) < 5)]) if (q & (abs(L - x) < 5)).sum() > 500 else np.nan for x in bins]
    B, A = np.array(B), np.array(A); g = ~np.isnan(B); tb, ta = np.interp(L, bins[g], B[g]), np.interp(L, bins[g], A[g])
    k = f * .85; b2, a2 = b + (np.maximum(tb, b) - b) * k, a + (ta - a) * k * .6
    gap = cv2.GaussianBlur(np.maximum(tb - b - 3, 0).astype(np.float32), (0, 0), 6); L2 = L + np.minimum(gap * 1.1, 14) * f
    bp = lambda z, u, v: (lambda g: g(z * f, u) / (g(f, u) + 1e-3) - g(z * f, v) / (g(f, v) + 1e-3))(lambda t, e: cv2.GaussianBlur(t.astype(np.float32), (0, 0), e))
    L2 = L2 - np.minimum(bp(L2, 5, 55), 0) * f * .6                                   # a smudge is greyer and darker
    return np.clip(cv2.cvtColor(np.dstack([L2, a2, b2]).astype(np.float32), cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8)
for n, p in (("body_front", (850, 573, 690, 123)), ("body_34", (852, 552, 640, 125))): W(n + "_v2", shirt(shrink(R(n + "_v1"), .9, *p))[:, ::-1])
h = R("hands_v1")
m = np.zeros(h.shape[:2], np.uint8); cv2.circle(m, (941, 1374), 15, 255, -1); cv2.ellipse(m, (1626, 1557), (17, 11), 0, 0, 360, 255, -1); h = cv2.inpaint(h, m, 7, cv2.INPAINT_TELEA)
W("hands_v2", h)
P = ".preview/gabriel_sheet/"; cv2.imwrite(P + "_n.jpg", np.hstack([h[1250:1500, 820:1070], h[1430:1680, 1500:1750]]))
