# Mika's sheet, retouch by code: the second ring on the left hand, shoe badges, an extra ink spot; the left profile is the mirrored right one.
# Run: python clean_sheet.py
import cv2, numpy as np
from ink import reskin, stroke
S = "E:/Projects/bunker-media/references/characters/mika/sheet_v2/"
rng = np.random.default_rng(1)


def z(o, pts, k=5):                                   # points measured on a crop enlarged k times, o = its corner
    return np.array([[o[0] + x / k, o[1] + y / k] for x, y in pts]).round().astype(np.int32)


def heal(a, m, grain=2.0):                            # fill from the sides, soft edge, film grain back
    f = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA).astype(np.float32)
    f += cv2.GaussianBlur(rng.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), .7)[..., None] * grain * 1.8
    w = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1)[..., None]
    return (a * (1 - w) + f * w).clip(0, 255).astype(np.uint8)


def canvas(a, m, src):                                # plain black canvas instead of a badge, colour from the patch src = x, y, w, h
    x, y, w, h = src; c = a[y:y + h, x:x + w].reshape(-1, 3).astype(np.float32).mean(0)
    f = c + cv2.GaussianBlur(rng.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), .8)[..., None] * 4
    k = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), .7)[..., None]
    return (a * (1 - k) + f * k).clip(0, 255).astype(np.uint8)


def gap(a, p, q, col, t=2):                             # the dark line between two fingers, where the ring crossed it
    m = np.zeros(a.shape[:2], np.float32); cv2.line(m, tuple(int(v) for v in p), tuple(int(v) for v in q), 1, t, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), .7)[..., None]
    return (a * (1 - m) + np.array(col, np.float32) * m).clip(0, 255).astype(np.uint8)


def blank(a): return np.zeros(a.shape[:2], np.uint8)


a = cv2.imread(S + "MK_body_front_v1.png"); m = blank(a)
cv2.polylines(m, [z((1017, 1365), [(448, 375), (490, 392), (538, 406)])], False, 255, 7); a = heal(a, m)
m = blank(a); cv2.fillPoly(m, [z((746, 2224), [(322, 90), (345, 75), (386, 62), (388, 180), (398, 225), (385, 262), (335, 262)])], 255)
cv2.fillPoly(m, [z((746, 2224), [(703, 112), (728, 118), (722, 275), (694, 275), (706, 200)])], 255); a = canvas(a, m, (746 + 54, 2224 + 55, 16, 20))
cv2.imwrite(S + "MK_body_front_v1c.png", a)

a = cv2.imread(S + "MK_body_34_v2.png"); m = blank(a)
cv2.polylines(m, [z((881, 1365), [(303, 482), (330, 510), (380, 528), (448, 516)])], False, 255, 9); a = heal(a, m)
m = blank(a); o = (780, 2186); cv2.ellipse(m, tuple(int(v) for v in z(o, [(425, 320)])[0]), (21, 26), 0, 0, 360, 255, -1)
k = blank(a); cv2.fillPoly(k, [z(o, [(300, 237), (365, 222), (512, 214), (518, 260), (522, 350), (560, 470), (300, 470)])], 255); a = canvas(a, m & k, (o[0] + 62, o[1] + 92, 24, 14))
for p, t in (([(300, 470), (285, 560)], 4), ([(450, 470), (437, 565)], 2)):
    a = gap(a, *z((881, 1365), p), (58, 52, 66), t)
cv2.imwrite(S + "MK_body_34_v2c.png", a)

a = cv2.imread(S + "MK_body_side_v2.png"); m = blank(a)
cv2.polylines(m, [z((763, 1365), [(229, 498), (250, 525), (300, 540), (372, 518)])], False, 255, 9); a = heal(a, m)
for p, t in (([(223, 470), (227, 565)], 3), ([(373, 480), (371, 570)], 3)):
    a = gap(a, *z((763, 1365), p), (72, 62, 66), t)
cv2.imwrite(S + "MK_body_side_v2c.png", a)

a = cv2.imread(S + "MK_hands_v2.png").astype(np.float32); o = (672, 931)      # ink spot under the ring: keep the skin texture, change the colour
m = blank(a); cv2.ellipse(m, tuple(int(v) for v in z(o, [(370, 290)], 3)[0]), (26, 29), 0, 0, 360, 255, -1)
ring = blank(a); cv2.polylines(ring, [z(o, [(255, 265), (290, 205), (400, 145), (560, 125)], 3)], False, 255, 16); m[ring > 0] = 0
low = cv2.GaussianBlur(a, (0, 0), 2.5); f = cv2.inpaint(a.clip(0, 255).astype(np.uint8), m, 8, cv2.INPAINT_TELEA).astype(np.float32)
f = cv2.GaussianBlur(f, (0, 0), 2.5) + (a - low); w = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 2)[..., None]; w[ring > 0] = 0
a = a * (1 - w) + f * w
m = blank(a); cv2.ellipse(m, (250 + 651, 400 + 878), (50, 60), -20, 0, 360, 255, -1); a = reskin(a, m, 4, 4)      # the soft generated blot
h = lambda x, y: (250 + x, 400 + y)
a = stroke(a, h(792, 762), h(836, 846), .05, 4.4, .85, 1)        # the pen slipped along the index finger, twice
a = stroke(a, h(766, 796), h(797, 836), .04, 3.8, .55, 2)
a = stroke(a, h(633, 862), h(692, 889), -.07, 4.2, .7, 8)        # middle finger, where the pen rests
a = stroke(a, h(742, 352), h(700, 428), .05, 4.0, .35, 4)        # an older, half washed one on the back of the hand
cv2.imwrite(S + "MK_hands_v3.png", a.clip(0, 255).astype(np.uint8))

cv2.imwrite(S + "MK_head_profL_v3.png", cv2.imread(S + "MK_head_profR_v1.png")[:, ::-1])
