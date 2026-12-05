# Finishing Richard's three frames by code: crop, stray details out, the portrait background, the tape and web-video look of the old film.
# python frames_finish.py -> RH_film13_v1.png, RH_oldfilm_clean_v1.png, RH_oldfilm_v1.png, RH_site_v1.png
import cv2, numpy as np
R = "E:/Projects/bunker-media/references/characters/richard/"; O = R + "frames_v1/"; rng = np.random.default_rng(4)


def put(i, src, dst, r, soft=.35):  # copy a round patch, its tone led to the new place
    (x, y), (u, v), n = src, dst, r * 2; a, b = i[y - n:y + n, x - n:x + n].astype(np.float32), i[v - n:v + n, u - n:u + n].astype(np.float32)
    Y, X = np.mgrid[-n:n, -n:n]; d = np.hypot(X, Y); ring = (d > r * 1.1) & (d < r * 1.7); m = np.clip((r * 1.1 - d) / (r * soft), 0, 1)[..., None]
    i[v - n:v + n, u - n:u + n] = np.clip(b * (1 - m) + (a + b[ring].mean(0) - a[ring].mean(0)) * m, 0, 255)


# film 13: the office
i = cv2.imread(O + "RF2-film.png"); k = i.shape[0] / 1100; p = lambda *a: tuple(round(z * k) for z in a)
put(i, p(660, 690), p(678, 628), round(13 * k))
x, y, w = p(104, 62, 1700); cv2.imwrite(O + "RH_film13_v1.png", cv2.resize(i[y:y + w * 9 // 16, x:x + w], (3200, 1800), interpolation=cv2.INTER_AREA))
# the old film: the laboratory
i = cv2.imread(O + "RF3-old.png"); k = i.shape[0] / 1100
def fill(i, pts, grain):  # a small thing is closed with its surroundings, plus the grain of the cloth
    q = np.int32([p(*z) for z in pts]); (a, b), (c, d) = q.min(0) - 60, q.max(0) + 60; s = i[b:d, a:c]; m = cv2.fillPoly(np.zeros(s.shape[:2], np.uint8), [q - (a, b)], 255)
    f = cv2.inpaint(s, m, 25, cv2.INPAINT_TELEA).astype(np.float32); f = cv2.GaussianBlur(f, (0, 0), 6) + cv2.GaussianBlur(rng.normal(0, grain, f.shape[:2]).astype(np.float32), (0, 0), 1.6)[..., None]
    w = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 2.5)[..., None]; i[b:d, a:c] = np.clip(s * (1 - w) + f * w, 0, 255)


c = p(983, 505); fill(i, [(983 + 11 * np.cos(z), 505 + 11 * np.sin(z)) for z in np.linspace(0, 6.28, 24)], 2)
fill(i, ((1094, 576), (1122, 561), (1128, 566), (1127, 580), (1096, 592)), 5)
fill(i, ((798, 775), (810, 772), (812, 812), (800, 812)), 4)
x, y, w = p(300, 62, 1150); c = cv2.resize(i[y:y + w * 3 // 4, x:x + w], (1920, 1440), interpolation=cv2.INTER_AREA); cv2.imwrite(O + "RH_oldfilm_clean_v1.png", c)
v = cv2.resize(c, (640, 480), interpolation=cv2.INTER_AREA).astype(np.float32)
v = cv2.cvtColor(np.clip((v - 128) * 1.08 + 130, 0, 255) / 255, cv2.COLOR_BGR2YCrCb)
l = v[..., 0]; l = cv2.GaussianBlur(l, (0, 0), sigmaX=1.0, sigmaY=.3); l += (l - cv2.GaussianBlur(l, (0, 0), sigmaX=2.2, sigmaY=.3)) * .8  # tape: soft along the line, with an edge halo
l += cv2.GaussianBlur(rng.normal(0, .05, l.shape).astype(np.float32), (0, 0), sigmaX=1.4, sigmaY=.4)
ch = cv2.GaussianBlur(v[..., 1:], (0, 0), sigmaX=5, sigmaY=1) + cv2.GaussianBlur(rng.normal(0, .05, v[..., 1:].shape).astype(np.float32), (0, 0), sigmaX=7, sigmaY=1.2)
ch = np.roll(ch, 3, 1); ch[..., 0] = (ch[..., 0] - .5) * 1.12 + .508; ch[..., 1] = (ch[..., 1] - .5) * 1.1 + .5
sh = np.cumsum(rng.normal(0, .12, 480)); sh = (sh - cv2.blur(sh.astype(np.float32)[:, None], (1, 61))[:, 0]) * .8; sh[-9:] += np.linspace(2, 16, 9)  # lines drift, torn at the bottom
X, Y = np.meshgrid(np.arange(640, dtype=np.float32), np.arange(480, dtype=np.float32)); X += np.float32(sh)[:, None]
t = cv2.remap(np.dstack([l, ch]).astype(np.float32), X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
t = np.uint8(np.clip(cv2.cvtColor(np.clip(t, 0, 1), cv2.COLOR_YCrCb2BGR) * 255, 0, 255))
t = cv2.resize(t, (480, 360), interpolation=cv2.INTER_AREA); t = cv2.imdecode(cv2.imencode(".jpg", t, [1, 44])[1], 1)  # web video of 2008
cv2.imwrite(O + "RH_oldfilm_v1.png", cv2.resize(t, (1440, 1080), interpolation=cv2.INTER_LINEAR))
# the site: the accepted portrait on a cool studio background
i = cv2.imread(R + "sheet_v1/RH_anchor_v3.png"); i = cv2.resize(i, (1856, 2304), interpolation=cv2.INTER_AREA); h, w = i.shape[:2]
s = cv2.resize(i, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); m = np.full(s.shape[:2], cv2.GC_PR_FGD, np.uint8)
m[:, :70] = m[:, -70:] = m[:30] = cv2.GC_PR_BGD; m[:300, :60] = m[:300, -60:] = m[:25] = cv2.GC_BGD; m[500:] = cv2.GC_FGD; cv2.ellipse(m, (230, 173), (109, 120), 0, 0, 360, cv2.GC_FGD, -1); m[280:420, 178:290] = cv2.GC_FGD
m, _, _ = cv2.grabCut(s, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK); m = np.uint8((m == 0) | (m == 2)) * 255
n, lab = cv2.connectedComponents(m); m = np.uint8((lab == lab[5, 5]) | (lab == lab[5, -5])) * 255
a = cv2.GaussianBlur(cv2.ximgproc.guidedFilter(s, m, 4, 20).astype(np.float32) / 255, (0, 0), .6) if hasattr(cv2, "ximgproc") else cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, (0, 0), 1)
a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)[..., None]
Y, X = np.mgrid[0:h, 0:w]; d = np.hypot((X - w * .5) / w, (Y - h * .5) / h)[..., None]
tone = np.float32([1.04, .97, .9]) * (1.02 - .34 * np.clip(d - .25, 0, 1)); r = i * (1 - a) + i * tone * a
r = np.uint8(np.clip(r, 0, 255)); cv2.imwrite(O + "RH_site_v1.png", r)
