# The second rescuer (cut out of RW-2) stands on the landing behind the first one. -> RH_newspaper_v3.png. Coordinates of the place are in an 1800-wide picture.
import cv2, numpy as np
B = "E:/Projects/bunker-media/references/characters/richard/steps_v3/"
o = cv2.imread(B + "RH_newspaper_v2.png").astype(np.float32); s = cv2.imread(B + "RW-2.png"); k = 4992 / 1800; q = 4992 / 1500
X, Y, H, EDGE = 1140, 314, 272, 265  # middle, feet, height, the edge of the top step that hides the feet
x0, y0, x1, y1 = [int(v * q) for v in (815, 65, 1030, 500)]; c = s[y0:y1, x0:x1]; g = cv2.GaussianBlur(c[..., 0], (0, 0), 3)
m = np.uint8(g < 118); m[int(345 * q):] = np.uint8(g[int(345 * q):] < 62); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
t = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); m = cv2.drawContours(np.zeros_like(m), [t], -1, 1, -1); m = cv2.erode(m, np.ones((5, 5), np.uint8))
z = H * k / (410 * q); size = (round(c.shape[1] * z), round(c.shape[0] * z)); f = c.astype(np.float32); f[m == 0] = 40
f = cv2.resize(f, size, interpolation=cv2.INTER_AREA); a = cv2.resize(m.astype(np.float32), size, interpolation=cv2.INTER_AREA)
b = 8.5; f = cv2.GaussianBlur(f * a[..., None], (0, 0), b) ; a = cv2.GaussianBlur(a, (0, 0), b); f = f / np.maximum(a, .02)[..., None] * .85 + 8
px, py = round(X * k - (922 - 815) * q * z), round(Y * k - (490 - 65) * q * z); A = np.zeros(o.shape[:2], np.float32); F = np.zeros_like(o)
v = slice(max(py, 0), py + size[1]); u = slice(px, px + size[0]); A[v, u] = a[max(-py, 0):]; F[v, u] = f[max(-py, 0):]
A *= np.clip((EDGE * k - np.arange(o.shape[0])) / 6 + .5, 0, 1)[:, None]
F += (cv2.GaussianBlur(np.random.default_rng(2).normal(0, 11, A.shape).astype(np.float32), (0, 0), 1.3) * 1.6)[..., None]
r = np.uint8(np.clip(o * (1 - A[..., None]) + F * A[..., None] + .5, 0, 255)); cv2.imwrite(B + "RH_newspaper_v3.png", r)
cv2.imwrite(".preview/rost/n2.jpg", cv2.resize(r, (1800, 1200), interpolation=cv2.INTER_AREA), [1, 94]); cv2.imwrite(".preview/rost/n3.jpg", r[0:1100, 2300:3700])
