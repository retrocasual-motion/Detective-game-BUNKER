# Emma: the bun must not be seen from the front (author 03.12: Kate's bun is seen, Emma's is not).
# A small dark piece of the bun beside the neck is replaced with the plain backdrop; the face is not touched.
# Run: python hide_bun.py -> files with the suffix "b" next to the originals
import cv2
import numpy as np

P = "E:/Projects/bunker-media/references/characters/emma/"
HEAD, BODY, ROLL = (.2, .05, .6), (.4, .06, .22), (.42, .08, .16)     # crop x0, y0, width of the 400 px preview
JOBS = [("sheet_v1/EM_anchor_v1", HEAD, (282, 276, 306, 328)), ("sheet_v1/EM_expr_speak_v1", HEAD, (282, 278, 306, 330)),
        ("sheet_v1/EM_expr_smile_v1", HEAD, (314, 348, 336, 390)), ("sheet_v1/EM_expr_displeased_v1", HEAD, (305, 318, 325, 350)),
        ("sheet_v1/EM_body_front_blazer_v1p", BODY, (253, 296, 284, 356)),
        ("sheet_v1/EM_body_front_shoulders_v1", BODY, (266, 312, 300, 388)), ("interview_m_v1/EM_IS_M_2_c", ROLL, (285, 282, 305, 326))]

for f, (cx, cy, cw), (x0, y0, x1, y1) in JOBS:
    im = cv2.imdecode(np.fromfile(P + f + ".png", np.uint8), 1)
    h, w = im.shape[:2]
    k = cw * w / 400
    x0, x1, y0, y1 = x0 - 6, x1 + 14, y0 - 5, y1 + 14                      # room for the stray hairs of the bun
    X0, X1 = int(cx * w + x0 * k), int(cx * w + x1 * k)
    Y0, Y1 = int(cy * h + y0 * k), int(cy * h + y1 * k)
    box = im[Y0:Y1, X0:X1].copy()
    lum = cv2.cvtColor(box, cv2.COLOR_BGR2GRAY).astype(np.float32)
    f3 = cv2.GaussianBlur(box, (0, 0), max(.6, .25 * k)).astype(np.float32)
    ref = f3[:, -int(3 * k):].reshape(-1, 3).mean(0)
    warm = (f3[..., 2] - f3[..., 0]) - (ref[2] - ref[0])
    skin = ((warm > 24) & (lum > .50 * ref.mean())).astype(np.uint8)       # lit skin: warmer than the wall, lighter than hair
    e = lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(q * k) + 1,) * 2)
    skin = cv2.morphologyEx(skin, cv2.MORPH_OPEN, e(1.0))
    skin = cv2.morphologyEx(skin, cv2.MORPH_CLOSE, e(1.0))
    n, lab, st, _ = cv2.connectedComponentsWithStats(skin)
    skin = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 20 * k * k]).astype(np.float32)
    skin = (cv2.GaussianBlur(skin, (0, 0), .7 * k) > .52).astype(np.float32)
    near = cv2.dilate(1 - skin, e(2.6))                                    # the dark hair line left right at the skin edge
    dark = ((lum < .70 * ref.mean()) & (near > 0)).astype(np.float32)
    skin *= 1 - cv2.dilate(dark, np.ones((3, 3), np.uint8), iterations=max(2, int(.5 * k)))
    skin = (cv2.GaussianBlur(skin, (0, 0), .5 * k) > .5).astype(np.float32)
    skin *= 1 - cv2.dilate(dark, np.ones((3, 3), np.uint8), iterations=max(1, int(.25 * k)))
    H, W = skin.shape
    ys, xs = np.mgrid[:H, :W]
    win = np.clip((W - xs) / (6 * k), 0, 1) * np.clip(ys / (3 * k), 0, 1) * np.clip((H - ys) / (6 * k), 0, 1)
    a = (cv2.GaussianBlur(1 - skin, (0, 0), max(.7, .22 * k)) * win)[..., None]
    col = cv2.blur(box[:, -int(4 * k):].astype(np.float32).mean(1)[:, None], (1, int(12 * k) | 1))
    noise = np.random.default_rng(1).normal(0, 1.0, (H, W, 1))
    im[Y0:Y1, X0:X1] = np.clip(box * (1 - a) + (col + noise) * a, 0, 255).astype(np.uint8)
    out = im[Y0:Y1, X0:X1]                                                 # last dark specks on the edge
    cl = cv2.morphologyEx(out, cv2.MORPH_CLOSE, e(1.3))
    sp = ((cl.mean(2) - out.mean(2) > 14) & (near > 0)).astype(np.float32)
    sp = (cv2.GaussianBlur(cv2.dilate(sp, np.ones((3, 3), np.uint8)), (0, 0), .8) * win)[..., None]
    im[Y0:Y1, X0:X1] = (out * (1 - sp) + cl * sp).astype(np.uint8)
    cv2.imencode(".png", im)[1].tofile(P + f + "b.png")
    cv2.imencode(".png", cv2.resize(im[Y0 - int(30 * k):Y1 + int(20 * k), X0 - int(50 * k):X1 + int(25 * k)], (400, 400)))[1].tofile(P + "_z" + f.split("_")[-2] + f.split("_")[-1] + ".png")
    print(f, "ok")
