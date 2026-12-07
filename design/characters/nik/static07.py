# Roll 07 in the same fixed frame as everybody (plate window y = 200): the hands and the upper body go up a little, the chair and the legs stay.
# Input: the wide NK_IS_W_v3; rows are in the 1920x1080 medium frame. Output NK_IS_W_v4 / M_v4.
import cv2, numpy as np
D = "E:/Projects/bunker-media/references/characters/nik/interview_m_v1/"; F = 3378 / 1920
im = cv2.imread(D + "NK_IS_W_v3.png"); h, w = im.shape[:2]
fx = (np.arange(w) - 1074) / F; fy = (np.arange(h) - 200) / F
UP = 40                                                                          # the hands
Y = np.arange(-400, 2200.); src = np.interp(Y, [-400, 100, 310 + 130, 1090 - UP, 1108, 2200], [-400, 100 + 30, 373 + 130, 1090, 1108, 2200])
k = cv2.getGaussianKernel(31, 6).ravel(); src = np.convolve(np.pad(src, 15, mode="reflect", reflect_type="odd"), k, "valid")
d = np.interp(fy, Y, src) - fy
u = np.clip((np.abs(fx - 960) - 330) / 350, 0, 1); u = 1 - u * u * (3 - 2 * u)
low = np.clip((np.abs(fx - 960) - 150) / 90, 0, 1); low = 1 - low * low * (3 - 2 * low)                 # at the lap only the hands move
t = np.clip((fy - 640) / 260, 0, 1); t = (t * t * (3 - 2 * t))[:, None]
m = d[:, None] * (u[None] * (1 - t) + low[None] * t)
o = cv2.remap(im, np.repeat(np.arange(w, dtype=np.float32)[None], h, 0), (np.arange(h)[:, None] + m * F).astype(np.float32), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101)
for x0, x1, side in ((678, 700, -1), (1220, 1244, 1)):                             # the chair posts keep their height: their tips went up with the sleeves
    a, b, c, e = [round(v * F) + q for v, q in ((735, 200), (781, 200), (x0, 1074), (x1, 1074))]; z = o[a:b, c:e].astype(np.float32); dx = round(26 * F) * side
    wall = o[a:b, c + dx:e + dx].astype(np.float32); m = ((z[..., 0] > z[..., 2] - 2) & (z.mean(2) < wall.mean(2) - 12)).astype(np.uint8)
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3))).astype(np.float32), (0, 0), .8)[..., None]; o[a:b, c:e] = np.clip(z * (1 - m) + wall * m + .5, 0, 255)
M = cv2.resize(o[200:2100, 1074:4452], (5504, 3072), interpolation=cv2.INTER_CUBIC)
for n, a in (("W", o), ("M", M)):
    cv2.imwrite(D + f"NK_IS_{n}_v4.png", a); s = cv2.resize(a, (1920, 1080), interpolation=cv2.INTER_AREA); cv2.imwrite(D + f"NK_IS_{n}_v4_1080.png", s); cv2.imwrite(f".preview/rost/_nik{n}.jpg", s, [1, 94])
