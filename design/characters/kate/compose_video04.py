# Kate, video 04, final frame: body and hands of KT_IS_M_4 (author 03.12), head of KT_IS_M_1_e (true freckles and eyes),
# watch strap, envelope corner and bag from the edited crop KT_IS_hands. Run: python compose_video04.py -> KT_IS_M_v1.png
import os
import cv2
import numpy as np

D = "E:/Projects/bunker-media/references/characters/kate/interview_m_v1/"
rd = lambda f: cv2.imdecode(np.fromfile(D + f, np.uint8), 1)


def wr(f, a):
    cv2.imencode(".png", a)[1].tofile(D + f)


def ecc(ref, mov, mask, mode):
    g = lambda a: cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (0, 0), 2)
    M = np.eye(2, 3, dtype=np.float32)
    cc, M = cv2.findTransformECC(g(ref), g(mov), M, mode, (3, 300, 1e-7), mask, 5)
    print("ecc %.4f" % cc, M.round(4).tolist())
    return M


base, donor = rd("KT_IS_M_4_c.png"), rd("KT_IS_M_1_e.png")
# 1. the head
X, Y, W, H = 2150, 60, 1200, 1300
b, d = base[Y:Y + H, X:X + W], donor[Y:Y + H, X:X + W]
fm = np.zeros((H, W), np.uint8)
cv2.ellipse(fm, (600, 620), (270, 420), 0, 0, 360, 255, -1)
M = ecc(b, d, fm, cv2.MOTION_AFFINE)
w = cv2.warpAffine(d, M, (W, H), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
a = np.zeros((H, W), np.float32)
cv2.ellipse(a, (600, 560), (430, 470), 0, 0, 360, 1, -1)              # the head with its stray hairs
neck = 1030                                                           # cut across the neck, above the collar
a *= (np.arange(H)[:, None] < neck)
a = cv2.GaussianBlur(a, (0, 0), 14)
nb, nd = [np.float32(q[neck - 30:neck + 10, 500:700].reshape(-1, 3).mean(0)) for q in (b, w)]
print("neck tone", nb.round(), nd.round())
t = np.clip((np.arange(H) - 780) / (neck - 780), 0, 1)[:, None, None]   # neck tone meets the body
w = np.clip(w.astype(np.float32) * (1 + (nb / nd - 1) * t), 0, 255)
base[Y:Y + H, X:X + W] = (b * (1 - a[..., None]) + w * a[..., None]).astype(np.uint8)
wr("_h.png", base[Y:Y + H, X:X + W])

# 2. the hands crop
if os.path.exists(D + "KT_IS_hands.png"):
    x0, y0, x1, y1 = 2200, 2000, 3400, 2900
    c = base[y0:y1, x0:x1]
    e = cv2.resize(rd("KT_IS_hands.png"), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    M = ecc(c, e, None, cv2.MOTION_AFFINE)
    e = cv2.warpAffine(e, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    cf, ef = c.astype(np.float32), e.astype(np.float32)
    ef += cv2.GaussianBlur(cf, (0, 0), 60) - cv2.GaussianBlur(ef, (0, 0), 60)
    # the generator put the envelope under her hand: the bag comes back from the frame, a small corner goes in the pocket
    paper = ef.copy()
    h_, w_ = c.shape[:2]

    def poly(pts, blur):
        q = np.zeros((h_, w_), np.float32)
        cv2.fillPoly(q, [np.int32(pts)], 1, cv2.LINE_AA)
        return cv2.GaussianBlur(q, (0, 0), blur)[..., None]
    bag = cf.copy()
    sc = np.zeros((h_, w_), np.float32)
    cv2.ellipse(sc, (770, 628), (58, 66), 0, 0, 360, 1, -1)            # pale scuff of the old frame
    sc = cv2.GaussianBlur(sc, (0, 0), 8)[..., None]
    cl = cf[715:785, 380:530]                                           # clean canvas next to it
    cl = cl - cv2.GaussianBlur(cl, (0, 0), 10)
    cl = np.tile(np.hstack([cl, cl[:, ::-1]]), (3, 1, 1))[:200, :300]
    lo = np.zeros_like(cf)
    L, R = cf[540:690, 655:690].mean((0, 1)), cf[540:660, 828:842].mean((0, 1))
    k = np.clip((np.arange(w_) - 670) / 165, 0, 1)[None, :, None]
    lo[:] = L * (1 - k) + R * k
    lo[530:730, 640:940] += cl
    bag = bag * (1 - sc) + lo * sc
    pm = poly([(505, 560), (560, 535), (640, 560), (780, 490), (880, 520), (870, 560), (795, 672), (600, 618)], 4)
    ef = ef * (1 - pm) + bag * pm
    R2 = cv2.getRotationMatrix2D((782, 650), 143, .95)                  # the lower tip of the paper, turned to point up
    R2[:, 2] += np.float64([690 - 782, 655 - 650])
    tip = cv2.warpAffine(paper, R2, (w_, h_), flags=cv2.INTER_LANCZOS4)
    pt = np.float32([[640, 609], [782, 652], [856, 534]])[None]
    tri = cv2.transform(pt, R2)[0]
    tm = np.clip((poly(tri, 4) - .42) * 5, 0, 1)                        # worn, rounded corner
    tm = cv2.GaussianBlur(tm, (0, 0), .8)[..., None]
    seam = np.interp(np.arange(w_), [300, 480, 800], [676, 686, 692])[None, :]
    up = (np.arange(h_)[:, None] < seam - 1).astype(np.float32)[..., None]
    sh = cv2.GaussianBlur(tm * up, (0, 0), 5)[..., None]
    ef = ef * (1 - .4 * sh * up * (1 - tm))
    ef = ef * (1 - tm * up) + tip * np.float32([.90, .93, .96]) * tm * up
    m = np.zeros(c.shape[:2], np.float32)
    m[45:-45, 45:-45] = 1
    m = cv2.GaussianBlur(m, (0, 0), 15)[..., None]
    base[y0:y1, x0:x1] = np.clip(cf * (1 - m) + ef * m, 0, 255).astype(np.uint8)
    wr("_a.png", base[y0:y1, x0:x1])
    wr("KT_IS_M_v1.png", base)
    wr("KT_IS_M_v1_1080.png", cv2.resize(base, (1920, 1080), interpolation=cv2.INTER_AREA))
