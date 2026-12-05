# Nik's head in the frames was too low (height/width 1.36, the portrait has 1.48): taller by 5 %, narrower by 4 %, the wall and the collar stay. v6 -> v7.
import cv2, numpy as np
D = "E:/Projects/bunker-media/references/characters/nik/interview_m_v1/"
S = lambda t: t * t * (3 - 2 * t)
F = lambda v, a, b: S(np.clip((v - a) / (b - a), 0, 1))  # 0 at a, 1 at b
def warp(im, cx, top, chin, k, sy=1.055, sx=.955):
    h, w = im.shape[:2]; y, x = np.mgrid[:h, :w].astype(np.float32)
    W = (1 - F(abs(x - cx), 290 * k, 700 * k)) * F(y, top - 460 * k, top - 60 * k) * (1 - F(y, chin - 60 * k, chin + 190 * k))
    return cv2.remap(im, np.float32(x + W * (x - cx) * (1 / sx - 1)), np.float32(y + W * np.minimum(y - chin, 0) * (1 / sy - 1)), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
def out(n, im): cv2.imwrite(D + n + ".png", im); cv2.imwrite(D + n + "_1080.png", cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA))
if __name__ == "__main__":
    m, w = cv2.imread(D + "NK_IS_M_v6.png"), cv2.imread(D + "NK_IS_W_v6.png")
    # the same point in the wide frame
    g = lambda i, q: cv2.SIFT_create(4000).detectAndCompute(i[q[1]:q[1] + q[2], q[0]:q[0] + q[2]], None)
    a, b = g(m, (2266, 440, 900)), g(w, (2463, 440, 600)); t = [i for i, j in cv2.BFMatcher().knnMatch(b[1], a[1], k=2) if i.distance < .75 * j.distance]
    T, _ = cv2.estimateAffinePartial2D(np.float32([a[0][i.trainIdx].pt for i in t]) + (2266, 440), np.float32([b[0][i.queryIdx].pt for i in t]) + (2463, 440), ransacReprojThreshold=2)
    P = lambda x, y: T @ (x, y, 1); k = float(T[0, 0]); print("scale", round(k, 3))
    M = warp(m, 2746, 518, 1250, 1); Wd = warp(w, P(2746, 0)[0], P(0, 518)[1], P(0, 1250)[1], k); out("NK_IS_M_v7", M); out("NK_IS_W_v7", Wd)
    c = lambda i: i[330:1430, 2196:3296]; cv2.imwrite(".preview/rost/nk.jpg", np.vstack([np.hstack([cv2.resize(c(i), (960, 960), interpolation=3) for i in (m, M)]), np.hstack([cv2.resize(i, (960, 536), interpolation=3) for i in (M, Wd)])]), [1, 94])
