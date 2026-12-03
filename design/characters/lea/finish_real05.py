# Lea, video 05, final frame from RC-1 (04.12): skin detail and iris colour from the anchor (aligned by optical flow), a white gap in the hair
# that looks like an earring darkened, wall colour as on the IS plate (the person is tinted only a little), faint ring mark, fine grain.
# Run: python finish_real05.py -> interview_m_v2/LE_IS_M_v3.png (+_1080)
import sys
import cv2
import numpy as np

C = "E:/Projects/bunker-media/references/"
D = C + "characters/lea/interview_m_v2/"
im = cv2.imread(D + "RC-1.png").astype(np.float32)
an = cv2.imread(C + "characters/lea/sheet_v1/LE_anchor_v1.png").astype(np.float32)
X0, Y0, W, H = 2438, 330, 800, 800
k = 3584 / 900
src = np.float32([(363, 461), (543, 460), (458, 650)]) * k
dst = np.float32([(2733, 612.5), (2939.5, 615), (2833, 837.5)]) - (X0, Y0)
s = .31                                                          # scale anchor -> frame: blur before shrinking
M = cv2.getAffineTransform(np.float32(src), np.float32(dst))
a = cv2.warpAffine(cv2.GaussianBlur(an, (0, 0), .45 / s), M, (W, H), flags=cv2.INTER_LINEAR)
f = im[Y0:Y0 + H, X0:X0 + W].copy()


def norm(b):                                                     # the light is different: compare local contrast only
    g = cv2.cvtColor(b.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 1.5)
    m = cv2.GaussianBlur(g, (0, 0), 25)
    sd = np.sqrt(cv2.GaussianBlur((g - m) ** 2, (0, 0), 25)) + 6
    return np.clip((g - m) / sd * 45 + 128, 0, 255).astype(np.uint8)


dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
fl = cv2.GaussianBlur(dis.calc(norm(f), norm(a), None), (0, 0), 6)
y, x = np.mgrid[:H, :W].astype(np.float32)
a = cv2.remap(a, x + fl[..., 0], y + fl[..., 1], cv2.INTER_CUBIC)
print("flow, px:", np.abs(fl[300:560, 270:530]).mean().round(1), np.abs(fl[300:560, 270:530]).max().round(1))
lf, la = (cv2.cvtColor(np.clip(b, 0, 255) / 255, cv2.COLOR_BGR2LAB) for b in (f, a))
skin = ((lf[..., 0] > 38) & (la[..., 0] > 38) & (lf[..., 2] > 4)).astype(np.float32)
face = np.zeros((H, W), np.float32)
cv2.ellipse(face, (398, 400), (205, 285), 0, 0, 360, 1, -1)
inner = np.zeros((H, W), np.float32)                             # eyes and mouth are dark inside: keep them in the mask
cv2.ellipse(inner, (398, 395), (165, 200), 0, 0, 360, 1, -1)
m = cv2.erode(np.maximum(skin * face, inner), np.ones((9, 9)))
m = cv2.GaussianBlur(m, (0, 0), 7)
low = lambda z, r: cv2.GaussianBlur(z, (0, 0), r)
hi = la[..., 0] - low(la[..., 0], 7)
L = low(lf[..., 0], 7) + hi * 1.05
lf[..., 0] = lf[..., 0] * (1 - m) + L * m
for c in (1, 2):                                                 # uneven tone of the living skin, and the irises
    t = low(lf[..., c], 14) + (la[..., c] - low(la[..., c], 14))
    lf[..., c] = lf[..., c] * (1 - m) + t * m
for ex, ey in ((295, 283), (501, 285)):
    r = np.exp(-(((x - ex) ** 2 + (y - ey) ** 2) / 19 ** 2) ** 3)
    for c in (1, 2):
        lf[..., c] = lf[..., c] * (1 - r) + la[..., c] * r
im[Y0:Y0 + H, X0:X0 + W] = cv2.cvtColor(lf, cv2.COLOR_LAB2BGR) * 255

HH, WW = im.shape[:2]
g = im[930:1010, 2565:2620]                                      # the white gap in the hair
b = cv2.GaussianBlur((g.max(2) > 60).astype(np.float32), (0, 0), 3)[..., None]
b = np.clip(b * 4, 0, 1)
g[:] = g * (1 - b) + np.array([17, 11, 12], np.float32) * b

# wall: low-frequency colour of the plate on the wall and the chair, the person keeps natural colour
pl = cv2.resize(cv2.imread(C + "locations/interview_set/v1/IS_M_window_empty.png"), (WW, HH)).astype(np.float32)
def patch(z): return np.stack([z[int(q * HH):int((q + .2) * HH), int(p * WW):int((p + .1) * WW)].reshape(-1, 3).mean(0) for p, q in ((.03, .05), (.87, .05), (.03, .35), (.87, .35))])
gain = (patch(pl) / patch(im)).mean(0)
print("gains BGR", gain.round(3))
sm = cv2.resize(im, (WW // 4, HH // 4), interpolation=cv2.INTER_AREA)
gc = np.full(sm.shape[:2], cv2.GC_PR_BGD, np.uint8)              # the person and the chair: GrabCut from a rough outline (1920 x 1072 px)
body = np.array([(980, 60), (1100, 130), (1150, 380), (1260, 700), (1340, 780), (1500, 1090), (670, 1090), (680, 760), (690, 560), (820, 380), (850, 130)]) * sm.shape[1] / 1920
core = np.array([(985, 110), (1060, 180), (1080, 400), (1180, 720), (1290, 800), (1400, 1072), (760, 1072), (780, 800), (740, 620), (800, 430), (900, 330), (910, 160)]) * sm.shape[1] / 1920
out = np.ones_like(gc)
cv2.fillPoly(out, [body.astype(np.int32)], 0)
out = cv2.erode(out, np.ones((25, 25)))
gc[out == 1] = cv2.GC_BGD
cv2.fillPoly(gc, [core.astype(np.int32)], cv2.GC_FGD)
cv2.grabCut(np.clip(sm, 0, 255).astype(np.uint8), gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
wall = ((gc == cv2.GC_BGD) | (gc == cv2.GC_PR_BGD)).astype(np.float32)
cv2.imwrite(".preview/lea_real/_w.png", wall * 255)
w = cv2.resize(cv2.GaussianBlur(wall, (0, 0), 4), (WW, HH))[..., None]
TINT = .35
im *= (1 + (gain - 1) * (w + (1 - w) * TINT))

# the mark of the removed ring: base of the left ring finger
cx, cy, ang, half = 3661, 2137, 103, 33
if len(sys.argv) > 1: cx, cy, ang, half = map(float, sys.argv[1:5])
ux, uy = np.cos(np.radians(ang)), np.sin(np.radians(ang))
yy, xx = np.mgrid[:HH, :WW].astype(np.float32)
u = (xx - cx) * ux + (yy - cy) * uy
v = (xx - cx) * -uy + (yy - cy) * ux
u = u - (v / half) ** 2 * 3
q = cv2.GaussianBlur((np.exp(-(u / 8) ** 4) * np.clip((half - np.abs(v)) / 8, 0, 1)).astype(np.float32), (0, 0), 2.2)
lab = cv2.cvtColor(np.clip(im, 0, 255) / 255, cv2.COLOR_BGR2LAB)
lab[..., 0] += 4.6 * q
lab[..., 1] -= 2.6 * q
e = np.exp(-((u - 11) / 3.5) ** 2) * np.clip((half - 3 - np.abs(v)) / 10, 0, 1)
lab[..., 0] -= 1.8 * cv2.GaussianBlur(e.astype(np.float32), (0, 0), 1.5)
rng = np.random.default_rng(5)                                   # fine camera grain over everything
lab[..., 0] += cv2.GaussianBlur(rng.normal(0, 1, (HH, WW)).astype(np.float32), (0, 0), 1.3) * 2
out = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8)
cv2.imwrite(D + "LE_IS_M_v3.png", out)
cv2.imwrite(D + "LE_IS_M_v3_1080.png", cv2.resize(out, (1920, 1080), interpolation=cv2.INTER_AREA))
P = ".preview/lea_real/"
cv2.imwrite(P + "_f2.jpg", cv2.resize(out[430:1030, 2538:3138], (1200, 1200), interpolation=cv2.INTER_CUBIC))
cv2.imwrite(P + "_h2.jpg", cv2.resize(out[1950:2500, 3250:3850], (1200, 1100), interpolation=cv2.INTER_CUBIC))
cv2.imwrite(P + "LE_video05_v3.jpg", cv2.resize(out, (1920, 1072), interpolation=cv2.INTER_AREA), [1, 94])
