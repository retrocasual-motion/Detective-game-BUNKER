# The one tattoo of Nik put on finished pictures: old single-needle ink under the skin (multiply, soft spread lines, uneven fading, hairs stay on top).
# put(im, cx, cy, h, angle, sx): centre and full height in pixels, angle = degrees clockwise of the flames from "up", sx = width squeeze where the arm turns away.
import cv2, numpy as np
C = "E:/Projects/bunker-media/references/characters/nik/"
INK = cv2.imread(C + "tattoo_v1/NK_tattoo_ink.png", 0).astype(np.float32) / 255
INK = np.pad(INK, 60); INK = cv2.dilate(INK, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (6, 6))); ys, xs = np.where(INK > .3); INK = INK[ys.min() - 20:ys.max() + 20, xs.min() - 20:xs.max() + 20]
def put(im, cx, cy, h, angle, sx=1.0, power=.55, seed=3):
    H, W = INK.shape; s = h / H; a = np.deg2rad(angle); c, d = np.cos(a), np.sin(a)
    A = np.array([[c, -d], [d, c]]) @ np.diag([s * sx, s]); M = np.hstack([A, (np.array([cx, cy]) - A @ [W / 2, H / 2])[:, None]])
    src = .8 * cv2.GaussianBlur(INK, (0, 0), max(6.0, .6 / s)) + .3 * cv2.GaussianBlur(INK, (0, 0), 20)   # spread of old ink + clean downscale
    m = cv2.warpAffine(src, M.astype(np.float32), (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR)
    n = np.random.default_rng(seed).normal(0, 1, (64, 64)).astype(np.float32); k = int(h * 1.6); n = cv2.GaussianBlur(cv2.resize(n, (k, k), interpolation=cv2.INTER_CUBIC), (0, 0), h / 60 + .5)
    f = np.ones(im.shape[:2], np.float32); y, x = int(cy - k / 2), int(cx - k / 2); Y, X = slice(max(y, 0), min(y + k, f.shape[0])), slice(max(x, 0), min(x + k, f.shape[1]))
    f[Y, X] = 1 + .16 * (n / n.std())[Y.start - y:Y.stop - y, X.start - x:X.stop - x]
    m = np.clip(m * 1.35, 0, 1) * np.clip(f, .55, 1.25) * power
    t = np.array([.66, .50, .36], np.float32)                                    # BGR left by blue-grey ink
    return np.clip(im * (1 - m[..., None] * (1 - t)), 0, 255).astype(np.uint8)
if __name__ == "__main__":
    S = C + "sheet_v1/"; P = ".preview/nik_tattoo/"
    i = cv2.imread(S + "NK_hands_v1.png"); k = i.shape[1] / 2213
    m = np.zeros(i.shape[:2], np.uint8)                                          # black specks on the arms and nails
    for x, y, r in ((488, 460, 8), (508, 530, 8), (519, 438, 6), (1643, 437, 8), (1046, 1076, 9), (1153, 1132, 15), (1284, 1354, 9)): cv2.circle(m, (int(x * k), int(y * k)), int(r * k), 255, -1)
    i = cv2.inpaint(i, m, 7, cv2.INPAINT_TELEA); i = put(i, 1960, 440, 262, 22, .95); cv2.imwrite(S + "NK_hands_v2.png", i); cv2.imwrite(P + "_h.jpg", i[150:900, 1500:2350])
    L = []
    for n, v, x, y, g in (("body_34", "v1", 1141, 1190, 11), ("body_side", "v1", 1035, 1190, 20), ("body_front", "v2", 1192, 1190, 2)):
        j = put(cv2.imread(S + f"NK_{n}_{v}.png"), x, y, 68, g, .95); cv2.imwrite(S + f"NK_{n}_{v}t.png", j); L.append(cv2.resize(j[1000:1500, x - 220:x + 220], None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC))
    cv2.imwrite(P + "_b.jpg", np.hstack(L))
    i = cv2.imread(C + "interview_m_v1/NK_IS_M_4.png"); k = i.shape[1] / 1920; i = put(i, 1142 * k, 841 * k, 58 * k, 50, .95); cv2.imwrite(P + "_m.jpg", i[int(680 * k):int(1060 * k), int(780 * k):int(1330 * k)])
