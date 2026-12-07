# Seated height: the camera never moves, so the eye line must follow the person's real height (SCALE.md, rule 5).
# The finished frames are corrected by a smooth vertical warp: the head moves down with a small scale, the torso takes up the rest, the chair and the lap stay.
# All numbers are in the 1920x1080 medium frame. Run: python seat_height.py test|final [KT LE MK]
import sys
import cv2, numpy as np
C = "E:/Projects/bunker-media/references/characters/"; K = 5504 / 1920; F = 3378 / 1920          # medium file px, plate px per frame px
V = {  # eye before, eye after, head scale, end of the neck, row below which nothing moves, files in, file out
    "KT": (222, 264, .97, 385, 810, ["kate/interview_m_v1/KT_IS_M_v1"], "kate/interview_m_v1/KT_IS_M_v2"),
    "LE": (215, 254, .97, 390, 800, ["lea/interview_m_v2/LE_IS_M_v3", "lea/interview_m_v2/LE_IS_W_v1"], "lea/interview_m_v2/LE_IS_M_v4"),
    "MK": (210, 287, .95, 375, 880, ["mika/interview_m_v1/MK_IS_M_v1", "mika/interview_m_v1/MK_IS_W_v1"], "mika/interview_m_v1/MK_IS_M_v2")}

def rows(e0, e1, s, n, end):                                # target row -> source row and horizontal scale
    Y = np.arange(-400, 2200, dtype=np.float64); nt = e1 + (n - e0) * s
    src = np.where(Y <= nt, e0 + (Y - e1) / s, np.where(Y >= end, Y, np.interp(Y, [nt, end], [n, end])))
    top = e1 - 175; src = np.where(Y < top, src[Y == top] + (Y - top) * .5, src)          # the wall above the hair is stretched a little: the frame has no more of it
    k = cv2.getGaussianKernel(181, 30).ravel(); smooth = lambda a: np.convolve(np.pad(a, 90, mode="reflect", reflect_type="odd"), k, "valid")
    return Y, smooth(src), smooth(np.interp(Y, [nt, end], [1 / s, 1]))

def warp(im, p, wide):
    h, w = im.shape[:2]; Y, sy, sx = rows(*p)
    if wide: fx = (np.arange(w) - 1074) / F; fy = (np.arange(h) - 200) / F
    else: fx = np.arange(w) / K; fy = np.arange(h) / K
    u = np.clip((np.abs(fx - 960) - 430) / 420, 0, 1); u = 1 - u * u * (3 - 2 * u)          # the far wall stays
    d = np.interp(fy, Y, sy) - fy; z = np.interp(fy, Y, sx) - 1; q = F if wide else K
    mx = (np.arange(w)[None] + (fx - 960)[None] * z[:, None] * u[None] * q).astype(np.float32); my = (np.arange(h)[:, None] + d[:, None] * u[None] * q).astype(np.float32)
    return cv2.remap(im, mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101)

if __name__ == "__main__":
    t = []
    for k in sys.argv[2:] or list(V):
        v = V[k]; im = cv2.imread(C + v[5][0] + ".png"); o = warp(im, v[:5], False); sm = lambda a: cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_AREA)
        t += [np.hstack([sm(im)[:, 560:1360], sm(o)[:, 560:1360]])]
        if sys.argv[1] == "final":
            cv2.imwrite(C + v[6] + ".png", o); cv2.imwrite(C + v[6] + "_1080.png", sm(o))
            if len(v[5]) > 1:
                o = warp(cv2.imread(C + v[5][1] + ".png"), v[:5], True); n = C + v[5][1][:-1] + "2"; cv2.imwrite(n + ".png", o); cv2.imwrite(n + "_1080.png", sm(o))
    cv2.imwrite(".preview/rost/_t.jpg", np.hstack(t), [1, 93])
