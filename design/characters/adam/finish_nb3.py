# Adam, video 01, medium shot from Nano Banana 3 (AM-2, 09.12): head size and eye line to SCALE.md by a small
# crop (the generator drew the head a little small: pupils 70 px on 1920 instead of 75), wall colour to the IS plate.
# Then SeedVR2 7B up to the camera size (5504 x 3072), see SKIN.md.
# Run: python finish_nb3.py crop   -> interview_nb3/AM-2_crop.png
#      python finish_nb3.py final  -> interview_nb3/AD_IS_M_v2.png (+_1080) from the SeedVR2 output
import sys
import cv2
import numpy as np

C = "E:/Projects/bunker-media/references/"
D = C + "characters/adam/interview_nb3/"
EYES = ((1309, 332), (1408, 332))          # pupils measured at 100 % on AM-2.jpg (2720 x 1530)
PUPILS, EYE_Y = 75, 203                     # SCALE.md, frame 1920 x 1080
PATCHES = [(0.03, 0.05, 0.13, 0.25), (0.87, 0.05, 0.97, 0.25), (0.03, 0.35, 0.13, 0.55), (0.87, 0.35, 0.97, 0.55)]


def wall(a):
    h, w = a.shape[:2]
    return np.array([a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3).mean(0) for x0, y0, x1, y1 in PATCHES])


if sys.argv[1] == "crop":
    im = cv2.imread(D + "AM-2.jpg").astype(np.float32)
    H, W = im.shape[:2]
    d = (EYES[1][0] - EYES[0][0]) * 1920 / W
    s = PUPILS / d                                                        # how much closer
    wc, hc = W / s, H / s
    cx = (EYES[0][0] + EYES[1][0]) / 2
    x0, y0 = cx - wc / 2, EYES[0][1] - EYE_Y / 1080 * hc
    print(f"pupils {d:.1f} -> {PUPILS}, scale {s:.3f}, window x {x0:.0f} y {y0:.0f} w {wc:.0f} h {hc:.0f}")
    M = np.float32([[1 / s, 0, x0], [0, 1 / s, y0]])                     # output pixel -> source pixel
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    plate = cv2.imread(C + "locations/interview_set/v1/IS_M_window_empty.png").astype(np.float32)
    g = (wall(plate) / wall(out)).mean(0)
    print("wall gains BGR", g.round(3))
    cv2.imwrite(D + "AM-2_crop.png", np.clip(out * g + .5, 0, 255).astype(np.uint8))
else:
    up = cv2.imread(D + "up/AM-2_crop.png")
    up = cv2.resize(up, (5504, 3072), interpolation=cv2.INTER_LANCZOS4) if up.shape[:2] != (3072, 5504) else up
    lo = cv2.resize(cv2.imread(D + "AM-2_crop.png"), (5504, 3072), interpolation=cv2.INTER_LANCZOS4)
    up = np.clip(lo * .4 + up.astype(np.float32) * .6 + .5, 0, 255).astype(np.uint8)   # strength 60 % (SKIN.md)
    x0, y0, x1, y1 = 720, 860, 920, 960                                   # a scuff on the wall left of him: clean wall (walls-clean)
    g = cv2.cvtColor(up[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
    mk = (np.abs(cv2.GaussianBlur(g, (0, 0), 20) - g) > 2.5).astype(np.uint8)
    mk = cv2.dilate(mk, np.ones((7, 7), np.uint8))
    up[y0:y1, x0:x1] = cv2.inpaint(up[y0:y1, x0:x1], mk, 9, cv2.INPAINT_TELEA)
    cv2.imwrite(D + "AD_IS_M_v2.png", up)
    cv2.imwrite(D + "AD_IS_M_v2_1080.png", cv2.resize(up, (1920, 1080), interpolation=cv2.INTER_AREA))
    print("done", up.shape)
