# Kate, video 04: the generator drew the envelope as a big bright sheet (a shouting clue). Here it is lowered into the
# pocket so that only a worn corner peeks out; the white scuffs of the bag are evened out. Face and hands untouched.
# Run: python fix_envelope.py -> KT_IS_M_1_d.png and its 1080 copy
import cv2
import numpy as np

D = "E:/Projects/bunker-media/references/characters/kate/interview_m_v1/"
im = cv2.imdecode(np.fromfile(D + "KT_IS_M_1_c.png", np.uint8), 1)
X, Y, W, H = 2300, 1900, 1000, 900
c = im[Y:Y + H, X:X + W]
src = c.copy()
rng = np.random.default_rng(2)


def poly(pts, blur=1.2):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.int32(pts)], 255, cv2.LINE_AA)
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), blur)[..., None]


def clone(dst, patch, mask, center):
    return cv2.seamlessClone(patch, dst, mask, center, cv2.NORMAL_CLONE)


out = c.copy()
# 1. sweater behind the envelope: knit from 250 px higher, tone matched by the surroundings
knit = im[Y - 250:Y - 250 + H, X:X + W].copy()
zone = np.zeros((H, W), np.uint8)
cv2.fillPoly(zone, [np.int32([(290, 40), (740, 140), (740, 212), (225, 212), (225, 150)])], 255)
hint = out.copy()                                                    # the border of the clone must be knit, not paper
hint[190:230] = cv2.resize(knit[190:230], (W, 40))
ring = cv2.GaussianBlur(src[150:185, 170:260].reshape(-1, 3).mean(0)[None, None].astype(np.float32), (1, 1), 1)[0, 0]
left = src[60:180, 170:250].reshape(-1, 3).mean(0)
right = src[100:190, 745:800].reshape(-1, 3).mean(0)
low = cv2.GaussianBlur(knit.astype(np.float32), (0, 0), 25)
u = np.clip((np.arange(W) - 210) / 560, 0, 1)[None, :, None]
tone = left * (1 - u) + right * u
fill = knit - low + tone
top = cv2.GaussianBlur(src.astype(np.float32), (0, 0), 12)[30:34, :].mean(0)[None]
v = np.clip((np.arange(H) - 40) / 120, 0, 1)[:, None, None]
fill = fill - tone + (top * (1 - v) + tone * v)
m = poly([(300, 45), (335, 48), (560, 95), (745, 145), (745, 260), (200, 260), (235, 190)], 7)
m = m * (np.arange(H)[:, None, None] < 260)
keep = poly([(0, 0), (W, 0), (W, 40), (0, 40)], 1)
out = out * (1 - m) + np.clip(fill, 0, 255) * m * (1 - keep) + out * m * keep

lf = poly([(150, 186), (272, 187), (236, 345), (150, 345)], 5)            # the real left part of the flap comes back
rf = poly([(716, 203), (760, 203), (760, 345), (700, 345)], 2)
out = out * (1 - lf) + src * lf
out = out * (1 - rf) + src * rf

# 2. the flap of the bag, rebuilt with the canvas of the pocket
canvas = src[395:555, 225:405].astype(np.float32)
tex = canvas - cv2.GaussianBlur(canvas, (0, 0), 14)
tex = np.tile(np.hstack([tex, tex[:, ::-1]]), (1, 3, 1))[:, :W]
flap_l = src[215:330, 185:235].reshape(-1, 3).mean(0)
full = np.zeros((H, W, 3), np.float32)
full[185:345] = tex + flap_l * np.linspace(1.08, .74, 160)[:, None, None]
edge = [(166, 188), (300, 186), (450, 188), (600, 192), (728, 203)]
fp = poly(edge + [(722, 345), (163, 345)], 1.3)
vis = poly([(150, 170), (258, 170), (222, 345), (150, 345)], 11)       # the visible left part of the real flap stays
vr = poly([(722, 200), (760, 200), (760, 345), (700, 345)], 4)
fp = fp * (1 - vis) * (1 - vr)
out = out * (1 - fp) + full * fp
rim = np.zeros((H, W), np.float32)
cv2.polylines(rim, [np.int32(edge) + [0, 4]], False, 1, 5, cv2.LINE_AA)
rim = cv2.GaussianBlur(rim, (0, 0), 1.6)[..., None] * (1 - vis) * .16
out = out * (1 + rim)
st = np.zeros((H, W), np.float32)
for x in range(250, 715, 11):                                         # stitching along the flap edge
    y = np.interp(x, [p[0] for p in edge], [p[1] for p in edge]) + 17
    cv2.line(st, (x, int(y)), (x + 6, int(y)), 1, 2, cv2.LINE_AA)
out = out * (1 - .16 * cv2.GaussianBlur(st, (0, 0), .9)[..., None])

# 3. the envelope again, pushed down: only its worn corner is above the pocket edge (y = 343)
dy = 222
paper = np.roll(src, dy, 0).astype(np.float32)
pm = poly([(326, 66 + dy), (400, 80 + dy), (522, 118 + dy), (722, 165 + dy), (722, 343), (308, 343)], 1.0)
pm = pm * (np.arange(H)[:, None, None] < 343)
sh = cv2.GaussianBlur(pm, (0, 0), 6)[..., None] * (np.arange(H)[:, None, None] < 343)
out = out * (1 - .35 * sh * (1 - pm))
g = paper.mean(2, keepdims=True)
out = out * (1 - pm) + (paper * .8 + g * .2) * np.float32([.70, .70, .72]) * pm

# 4. white scuffs and the tear on the pocket -> quiet, even canvas
for (x0, y0, x1, y1), (sx, sy) in [((606, 368, 668, 478), (500, 400)), ((582, 628, 676, 716), (470, 640)),
                                   ((170, 480, 224, 660), (290, 480)), ((224, 664, 280, 700), (320, 640))]:
    w, h = x1 - x0, y1 - y0
    a = np.zeros((H, W), np.float32)
    cv2.ellipse(a, ((x0 + x1) // 2, (y0 + y1) // 2), (w // 2 - 2, h // 2 - 2), 0, 0, 360, 1, -1)
    a = cv2.GaussianBlur(a, (0, 0), 6)[..., None]
    pt = src[sy:sy + h, sx:sx + w].astype(np.float32)
    pt = pt - cv2.GaussianBlur(pt, (0, 0), 12)
    lo = cv2.medianBlur(np.clip(out, 0, 255).astype(np.uint8), 151).astype(np.float32)[y0:y1, x0:x1]
    al = a[y0:y1, x0:x1]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - al) + (lo + pt) * al

im[Y:Y + H, X:X + W] = np.clip(out, 0, 255).astype(np.uint8)
cv2.imencode(".png", im)[1].tofile(D + "KT_IS_M_1_d.png")
cv2.imencode(".png", cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA))[1].tofile(D + "KT_IS_M_1_d_1080.png")
cv2.imencode(".png", im[Y:Y + H, X:X + W])[1].tofile(D + "_a.png")
