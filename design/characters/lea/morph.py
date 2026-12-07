# Lea: a real blend of LE-M7 (face T, younger) and LE-P5. Geometry is moved part of the way to P, the light and colour of the
# skin are mixed, the fine texture is mostly that of T, softened - the skin comes out in the middle of the two.
# Run: python morph.py  -> LE-X1.png (eyes of T), LE-X2.png (eyes of P)
import cv2
import numpy as np
from morph_prep import S, canvas

#            T (LE-M7)      P (LE-P5)
PTS = [((462, 641), (460, 655)), ((946, 641), (947, 650)), ((335, 645), (330, 662)), ((578, 678), (573, 680)),
       ((838, 672), (835, 675)), ((1065, 655), (1075, 660)), ((460, 605), (458, 612)), ((460, 692), (460, 692)),
       ((945, 604), (945, 606)), ((945, 690), (945, 688)), ((268, 565), (255, 590)), ((350, 486), (350, 490)),
       ((595, 542), (590, 545)), ((805, 532), (795, 550)), ((1000, 488), (1030, 490)), ((1110, 545), (1145, 580)),
       ((573, 960), (563, 960)), ((843, 960), (848, 960)), ((735, 920), (705, 930)), ((715, 1028), (705, 1040)),
       ((632, 988), (635, 990)), ((790, 988), (775, 990)), ((715, 640), (705, 650)), ((500, 1158), (500, 1183)),
       ((918, 1153), (910, 1178)), ((700, 1140), (705, 1145)), ((705, 1185), (705, 1188)), ((700, 1265), (700, 1270)),
       ((192, 700), (188, 700)), ((207, 870), (205, 880)), ((245, 1050), (245, 1060)), ((300, 1240), (300, 1250)),
       ((400, 1368), (400, 1385)), ((500, 1445), (500, 1455)), ((600, 1495), (600, 1500)), ((740, 1510), (730, 1520)),
       ((850, 1480), (850, 1490)), ((1000, 1385), (1000, 1395)), ((1100, 1265), (1100, 1285)), ((1150, 1130), (1155, 1130)),
       ((1190, 890), (1195, 900)), ((500, 300), (500, 300)), ((800, 300), (800, 300)), ((650, 100), (650, 100))]
EDGE = [(x, y) for x in (0, 350, 700, 1050, 1400) for y in (0, 1600)] + [(x, y) for x in (0, 1400) for y in (400, 800, 1200)]
T = np.array([a for a, _ in PTS] + EDGE, float)
P = np.array([b for _, b in PTS] + EDGE, float)
H, W = 1600, 1400


def tps(dst, src, step=8):
    """backward map: for every pixel of the result, where to take it (thin plate spline dst -> src)"""
    u = lambda r2: r2 * np.log(r2 + 1e-9)
    n = len(dst)
    d = ((dst[:, None] - dst[None]) ** 2).sum(-1)
    A = np.zeros((n + 3, n + 3))
    A[:n, :n] = u(d) + np.eye(n) * 2000
    A[:n, n], A[:n, n + 1:], A[n, :n], A[n + 1:, :n] = 1, dst, 1, dst.T
    w = np.linalg.solve(A, np.vstack([src, np.zeros((3, 2))]))
    gy, gx = np.mgrid[0:H + step:step, 0:W + step:step].astype(float)
    g = np.stack([gx.ravel(), gy.ravel()], 1)
    K = u(((g[:, None] - dst[None]) ** 2).sum(-1))
    m = (K @ w[:n] + w[n] + g @ w[n + 1:]).reshape(*gx.shape, 2).astype(np.float32)
    big = cv2.resize(m, (m.shape[1] * step, m.shape[0] * step), interpolation=cv2.INTER_LINEAR)
    off = (step - 1) / 2                                                      # resize samples at pixel centres
    return cv2.warpAffine(big, np.float32([[1, 0, -off], [0, 1, -off]]), (W, H), borderMode=cv2.BORDER_REPLICATE)


def poly(points, blur):
    m = np.zeros((H, W), np.float32)
    cv2.fillPoly(m, [np.round(points).astype(np.int32)], 1)
    return cv2.GaussianBlur(m, (0, 0), blur)[..., None]


ct, Mt = canvas("LE-M7")
cp, _ = canvas("LE-P5")
full = cv2.imread(S + "LE-M7.png")
for name, shape, mix, eyes in (("LE-X1", .45, .45, 0.), ("LE-X2", .5, .55, 1.)):
    G = T + shape * (P - T)
    mt, mp = tps(G, T), tps(G, P)
    t = cv2.remap(ct, mt, None, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    p = cv2.remap(cp, mp, None, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    skin = np.array([[235, 520], [240, 420], [300, 290], [400, 190], [650, 130], [830, 160], [930, 300], [1020, 480], [1090, 600],
                     [1130, 760], [1150, 900], [1130, 1080], [1075, 1230], [980, 1345], [850, 1435], [730, 1465], [610, 1450],
                     [500, 1395], [400, 1320], [320, 1210], [270, 1050], [235, 860], [222, 700]], float)
    m = poly(skin, 28)
    inner = skin.astype(np.int32)
    sel = poly(skin, 1)[..., 0] > .9
    p += t[sel].mean(0) * 1.03 - p[sel].mean(0)                                # same overall tone, a touch lighter
    lo = lambda a, s=7: cv2.GaussianBlur(a, (0, 0), s)
    tl, pl = lo(t), lo(p)
    face = tl * (1 - mix) + pl * mix + (t - tl) * .72 + (p - pl) * .42
    for c in ((456, 650), (946, 648)):                                         # eyes whole from one woman: no double highlights
        e = np.zeros((H, W), np.float32)
        cv2.ellipse(e, c, (150, 78), 0, 0, 360, 1, -1)
        e = cv2.GaussianBlur(e, (0, 0), 14)[..., None]
        one = t if eyes == 0 else p + (lo(face, 60) - lo(p, 60))
        if eyes == 0:
            one = t + (lo(face, 60) - lo(t, 60))
        face = face * (1 - e) + one * e
    res = t * (1 - m) + face * m
    back = cv2.warpAffine(res, Mt, (full.shape[1], full.shape[0]), flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP)
    b = np.zeros((H, W), np.float32)
    b[60:-60, 60:-60] = 1
    b = cv2.warpAffine(cv2.GaussianBlur(b, (0, 0), 20), Mt, (full.shape[1], full.shape[0]), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP)
    out = full * (1 - b[..., None]) + back * b[..., None]
    cv2.imwrite(S + name + ".png", np.clip(out, 0, 255).astype(np.uint8))
