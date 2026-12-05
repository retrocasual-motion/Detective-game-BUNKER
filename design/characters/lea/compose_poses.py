# Lea, roll 05, hand poses: the head of LE_IS_M_v1 is put back on LP-* (an edit of the whole frame softens the face), colour as in v1.
# Run: python compose_poses.py B C D E -> LP-?_c.png
import sys
import cv2
import numpy as np

D = "E:/Projects/bunker-media/references/characters/lea/interview_m_v1/"
v1 = cv2.imread(D + "LE_IS_M_v1.png").astype(np.float32)
H, W = v1.shape[:2]
X, Y, S = 2260, 130, 1040                                        # head fragment, as in fix_video05.py
g = lambda a: cv2.GaussianBlur(cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY), (0, 0), 3).astype(np.float32)
P = [(.03, .05, .13, .25), (.87, .05, .97, .25), (.03, .35, .13, .55), (.87, .35, .97, .55)]
mean = lambda a: np.array([a[int(b * H):int(d * H), int(x * W):int(c * W)].reshape(-1, 3).mean(0) for x, b, c, d in P])
for n in sys.argv[1:]:
    a = cv2.imread(D + f"LP-{n}.png").astype(np.float32)
    a *= (mean(v1) / mean(a)).mean(0)
    new = a[Y:Y + S, X:X + S]
    old = v1[Y:Y + S, X:X + S]
    m = np.zeros((S, S), np.float32)
    cv2.ellipse(m, (int(.475 * S), int(.52 * S)), (int(.215 * S), int(.335 * S)), 0, 0, 360, 1, -1)   # the face with the hairline
    cc, M = cv2.findTransformECC(g(new), g(old), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE, (3, 400, 1e-6), (m * 255).astype(np.uint8), 5)
    face = cv2.warpAffine(old, M, (S, S), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.GaussianBlur(m, (0, 0), 14)[..., None]
    a[Y:Y + S, X:X + S] = new * (1 - m) + face * m
    cv2.imwrite(D + f"LP-{n}_c.png", np.clip(a, 0, 255).astype(np.uint8))
    print(n, "ecc", round(cc, 4), M.round(3).tolist())
