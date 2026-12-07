# The rescuer is farther away (RW-1): from the new picture only the stairs and the door are taken, everything else is the accepted RH_newspaper_v1. -> RH_newspaper_v2.png
import cv2, numpy as np
B = "E:/Projects/bunker-media/references/characters/richard/steps_v3/"
o, n = (cv2.imread(B + f + ".png") for f in ("RH_newspaper_v1", "RW-1")); k = 4992 / 1800; s = 4
G = lambda i: cv2.GaussianBlur(cv2.resize(cv2.cvtColor(i, 6), None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA), (0, 0), 2)
z = np.full((832, 1248), 255, np.uint8); z[:520, 600:990] = 0  # not the places where the fireman stands
cc, A = cv2.findTransformECC(G(o), G(n), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE, (3, 300, 1e-7), z, 5); A[:, 2] *= s; print("match", round(cc, 4), A.round(4).tolist())
n = cv2.warpAffine(n, A, (4992, 3328), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); o = o.astype(np.float32)
P = [(905, -40), (1450, -40), (1450, 300), (1420, 470), (1370, 745), (1222, 745), (1185, 600), (1110, 500), (1052, 400), (1052, 222), (905, 222)]
m = cv2.fillPoly(np.zeros(o.shape[:2], np.uint8), [np.int32([(x * k, y * k) for x, y in P])], 255); w = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 5 * k)[..., None]
r = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((41, 41), np.uint8)) > 0; g = o[r].mean() / n[r].mean(); print("gain", round(float(g), 3))
r = np.uint8(np.clip(o * (1 - w) + n * g * w + .5, 0, 255)); cv2.imwrite(B + "RH_newspaper_v2.png", r); cv2.imwrite(".preview/rost/n2.jpg", cv2.resize(r, (1800, 1200), interpolation=cv2.INTER_AREA), [1, 94])
cv2.imwrite(".preview/rost/n3.jpg", cv2.resize(r[0:2200, 2300:4300], (1400, 1540), interpolation=cv2.INTER_AREA))
