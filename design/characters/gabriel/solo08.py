# Roll 08 without Mika: the left part of both frames is the empty room (same camera), Gabriel is not touched. -> GB_IS_M_solo, GB_IS_W_solo
import cv2, numpy as np
O = "E:/Projects/bunker-media/references/characters/gabriel/interview_m_v1/"; L = "E:/Projects/bunker-media/references/locations/interview_set/v1/"; Z = lambda a, e: cv2.GaussianBlur(a, (0, 0), e)
H, W = 3072, 5504; rng = np.random.default_rng(8)
def make(src, plate, out, F, ox, oy, cut, soft):
    a = cv2.imread(O + src + ".png").astype(np.float32); p = cv2.resize(cv2.imread(L + plate + ".png"), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    Y, X = np.mgrid[:H, :W].astype(np.float32); X = (X - ox) / F; Y = (Y - oy) / F                                        # px of the 1920 medium frame
    d = .25 * np.exp(-((X - 655) / np.where(X < 655, 150, 110)) ** 2 - np.abs((Y - 860) / 440) ** 2.5); d *= np.clip((1150 - Y) / 120, 0, 1); p *= 1 - d[..., None] * np.float32([.9, 1.03, 1.])
    w = np.clip((cut + soft - X) / (2 * soft), 0, 1); w = w * w * (3 - 2 * w)
    q = (np.abs(X - cut) < soft) & (Y > 100) & (Y < 560); g = a[q].mean(0) / p[q].mean(0); print(out, g.round(3)); p *= 1 + (g - 1) * np.exp(-np.maximum(cut - X, 0) / 260)[..., None]
    # the strip of wall between the seam and the chair post gets the same shadow as the plate (row by row)
    c0, c1 = [int((cut + v) * F + ox) for v in (-soft * .5, soft * .5)]; k = cv2.GaussianBlur((p[:, c0:c1].mean(1) / a[:, c0:c1].mean(1))[None], (0, 0), 22 * F)[0][:, None]; v = np.clip((Y - 380) / 200, 0, 1) * np.clip((1150 - Y) / 40, 0, 1) * np.clip((700 - X) / 12, 0, 1)
    k = np.minimum(k, 1); d2 = np.clip((1150 - Y) / 1, 0, 1); a *= 1 + (k - 1) * v[..., None]
    p += Z(rng.normal(0, 1, (H, W)).astype(np.float32), 1.2)[..., None] * 2.5; o = np.uint8(np.clip(a * (1 - w[..., None]) + p * w[..., None] + .5, 0, 255))
    cv2.imwrite(O + out + ".png", o); s = cv2.resize(o, (1920, 1080), interpolation=cv2.INTER_AREA); cv2.imwrite(O + out + "_1080.png", s); return s
r = [make("GB_IS_M_v1", "IS_M_window_empty", "GB_IS_M_solo", W / 1920, 0, 0, 648, 26), make("GB_IS_W_v1", "IS_wide_empty_1", "GB_IS_W_solo", 3378 / 1920, 1074, 200, 646, 18)]
cv2.imwrite(".preview/rost/_a.jpg", np.vstack(r), [1, 93])
