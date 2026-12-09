# Доводка кадров NB3 для Эммы (EM3-1) и Дэна (DN3-1) — как adam/finish_nb3.py.
# python finish_nb3_em_dn.py crop   -> <who>/interview_nb3/<ID>_crop.png и in/ для SeedVR2
# python finish_nb3_em_dn.py mix    -> <FILE>.png (5504 x 3072) и _1080
import sys, os, cv2, numpy as np
C = "E:/Projects/bunker-media/references/"
JOBS = {  # зрачки замерены в 100 % на кадре 2720 x 1530; EYE_Y — SCALE.md (987 - 784 * рост / 183)
    "emma": dict(id="EM3-2", src="EM3-2.png",  # EM3-1 + руки скрещены (красная рамка, автор 10.12)
                  out="EM_IS_M_v3", eyes=((1306, 352), (1407, 352)), eye_y=246),
    "dan":  dict(id="DN3-1", src="DN3-1.jpg", out="DN_IS_M_v4", eyes=((1313, 304), (1407, 304)), eye_y=194),
}
PUPILS = 75
PATCHES = [(0.03, 0.05, 0.13, 0.25), (0.87, 0.05, 0.97, 0.25), (0.03, 0.35, 0.13, 0.55), (0.87, 0.35, 0.97, 0.55)]

def wall(a):
    h, w = a.shape[:2]
    return np.array([a[int(y0*h):int(y1*h), int(x0*w):int(x1*w)].reshape(-1, 3).mean(0) for x0, y0, x1, y1 in PATCHES])

def crop(who, j):
    D = C + f"characters/{who}/interview_nb3/"
    im = cv2.imread(D + j["src"]).astype(np.float32); H, W = im.shape[:2]
    (ex0, ey), (ex1, _) = j["eyes"]
    s = PUPILS / ((ex1 - ex0) * 1920 / W); wc, hc = W / s, H / s
    x0, y0 = (ex0 + ex1) / 2 - wc / 2, ey - j["eye_y"] / 1080 * hc
    M = np.float32([[1 / s, 0, x0], [0, 1 / s, y0]])
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    plate = cv2.imread(C + "locations/interview_set/v1/IS_M_window_empty.png").astype(np.float32)
    g = (wall(plate) / wall(out)).mean(0)
    os.makedirs(D + "in", exist_ok=True)
    res = np.clip(out * g + .5, 0, 255).astype(np.uint8)
    cv2.imwrite(D + j["id"] + "_crop.png", res); cv2.imwrite(D + "in/" + j["id"] + "_crop.png", res)
    print(who, "scale", round(s, 3), "offset", round(x0), round(y0), "gain", g.round(3))

def mix(who, j):
    D = C + f"characters/{who}/interview_nb3/"
    up = cv2.imread(D + "up/" + j["id"] + "_crop.png")
    if up.shape[:2] != (3072, 5504): up = cv2.resize(up, (5504, 3072), interpolation=cv2.INTER_LANCZOS4)
    lo = cv2.resize(cv2.imread(D + j["id"] + "_crop.png"), (5504, 3072), interpolation=cv2.INTER_LANCZOS4)
    up = np.clip(lo * .4 + up.astype(np.float32) * .6 + .5, 0, 255).astype(np.uint8)
    cv2.imwrite(D + j["out"] + ".png", up)
    cv2.imwrite(D + j["out"] + "_1080.png", cv2.resize(up, (1920, 1080), interpolation=cv2.INTER_AREA))

for who, j in JOBS.items():
    if len(sys.argv) > 2 and who != sys.argv[2]: continue
    (crop if sys.argv[1] == "crop" else mix)(who, j)
