# Mika, video 06, WIDE shot (04.12): the approved medium frame v1 fits the plate window IS_M exactly (3378 px, x 1074, y 200), so the frame is put
# into the empty wide plate and its wall is levelled by a smooth field; only the lower legs are missing - build_wide06_job.py adds them.
# Run: python wide_base.py -> interview_m_v2/_wide_base.png, _wide_low.png (the fragment for the generator)
import cv2
import numpy as np

C = "E:/Projects/bunker-media/references/"
D = C + "characters/mika/interview_m_v1/"
X, Y, W = 1074, 200, 3378
pl = cv2.imread(C + "locations/interview_set/v1/IS_wide_empty_1.png").astype(np.float32)
v = cv2.imread(D + "MK_IS_M_v1.png")
H = round(W * v.shape[0] / v.shape[1])
v = cv2.resize(v, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
p = pl[Y:Y + H, X:X + W]
h, w = 189, 338
f = lambda a: cv2.resize(cv2.GaussianBlur(a, (0, 0), 14), (w, h), interpolation=cv2.INTER_AREA)
r = np.log((f(p) + 1) / (f(v) + 1))
known = np.zeros((h, w), bool)
known[0], known[:, 0], known[:, -1] = 1, 1, 1
known[-1, :103] = 1                                              # bottom edge: wall only (the chair and the legs are free)
known[-1, 270:] = 1
z = np.where(known[..., None], r, r[known].mean(0))
for s in (32, 16, 8, 4, 2, 1):                                   # membrane: coarse blur passes, then relaxation
    for _ in range(400):
        z = cv2.blur(z.astype(np.float32), (2 * s + 1, 2 * s + 1), borderType=cv2.BORDER_REPLICATE)
        z[known] = r[known]
g = np.exp(cv2.resize(z.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC))
out = pl.copy()
out[Y:Y + H, X:X + W] = v * g
a = np.ones((H, W, 1), np.float32)                               # soft border
k = 60
ramp = np.linspace(0, 1, k, dtype=np.float32)
a[:, :k, 0] *= ramp; a[:, -k:, 0] *= ramp[::-1]; a[:k, :, 0] *= ramp[:, None]
b = np.ones(W, bool); b[1050:2640] = False                       # below the chair and legs no fade
a[-k:, b, 0] *= ramp[::-1][:, None]
out[Y:Y + H, X:X + W] = out[Y:Y + H, X:X + W] * a + p * (1 - a)
out = np.clip(out + .5, 0, 255).astype(np.uint8)
cv2.imwrite(D + "_wide_base.png", out)
cv2.imwrite(D + "_wide_low.png", out[1497:3072, 1700:4500])
cv2.imwrite(".preview/mika_wide/_a.jpg", cv2.resize(out, (1920, 1072), interpolation=cv2.INTER_AREA))
