# Nik, video 07, v2: he sits on the real chair. NS4-1 (seat_v1) is put into the empty plate; head, discs and arms come from NK_IS_M_v1, the tattoo from tattoo.py.
# Run from the repo root (PYTHONPATH=design/characters/nik). -> interview_m_v1/NK_IS_W_v2.png, NK_IS_M_v2.png (+_1080)
import cv2, numpy as np
from tattoo import put
C = "E:/Projects/bunker-media/references/"; N = C + "characters/nik/"; D = N + "interview_m_v1/"; R = ".preview/nik_wide/"
X0, X1, S = 1532, 3990, 5504 / 3378                                              # plate fragment and the scale of the medium frame
pl = cv2.imread(C + "locations/interview_set/v1/IS_wide_empty_1.png")
big = cv2.resize(pl[:, X0:X1], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC).astype(np.float32); H, W = big.shape[:2]
g0 = cv2.imread(N + "seat_v1/NS4-1.png"); v = cv2.imread(D + "NK_IS_M_v1.png")
A = np.float32([[.6349, -.0016, -13.6956 / .4], [.0016, .6349, 103.5675 / .4]]) * S; g = cv2.warpAffine(g0, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def P(*p):                                                                       # polygon in a 1000 px view of NS4-1 -> canvas mask
    q = np.array(p, np.float32) * 3.712; q = q @ A[:, :2].T + A[:, 2]; m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [q.astype(np.int32)], 255); return m
soft = lambda m, s: cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), s)
def small(m, s=8): return cv2.resize(m, (W // s, H // s), interpolation=cv2.INTER_AREA)
def blow(z): return cv2.resize(z, (W, H), interpolation=cv2.INTER_LINEAR)
# 1. matte of the man and the chair
body = P((425, 110), (575, 110), (580, 290), (665, 340), (745, 430), (765, 630), (850, 700), (885, 1050), (930, 1190), (760, 1190), (690, 1110), (360, 1110), (290, 1190), (120, 1190), (180, 1040), (190, 700), (300, 625), (310, 350), (420, 290))
s = small(g); gc = np.where(small(cv2.dilate(body, np.ones((41, 41)))) > 100, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8)
gc[small(P((450, 150), (550, 150), (555, 300), (640, 360), (680, 580), (800, 720), (840, 1030), (800, 1030), (740, 760), (560, 740), (440, 740), (300, 760), (270, 1030), (215, 1030), (220, 720), (320, 600), (340, 380), (440, 310))) > 200] = cv2.GC_FGD
gc[small(P((350, 820), (725, 820), (725, 990), (350, 990))) > 200] = cv2.GC_BGD
cv2.grabCut(s, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); fg = ((gc == 1) | (gc == 3)).astype(np.float32)
# 2. the room colour: smooth field outside the man; the man gets the colour he had in v1
gs, bs = small(g).astype(np.float32), small(big); ok = (cv2.dilate(fg, np.ones((45, 45))) < .5).astype(np.float32); b = lambda z, k: cv2.GaussianBlur(z * k[..., None], (0, 0), 28) / (cv2.GaussianBlur(k, (0, 0), 28)[..., None] + 1e-5)
far = cv2.GaussianBlur(ok, (0, 0), 28)[..., None]; F = np.where(far > 1e-3, b(bs, ok) / (b(gs, ok) + 1e-3), 1); mean = (bs * ok[..., None]).sum((0, 1)) / (gs * ok[..., None]).sum((0, 1))
t = np.clip(far * 8, 0, 1); F = F * t + mean * (1 - t); F = cv2.GaussianBlur(F.astype(np.float32), (0, 0), 12)
G = lambda a: cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
U = np.float32([[1.0683, -.0063, 315.813 / .4], [.0006, 1.0784, -45.6811 / .4]])  # NS4-1 -> v1
U3, A3 = np.vstack([U, [0, 0, 1]]), np.vstack([A, [0, 0, 1]]); V = (A3 @ np.linalg.inv(U3))[:2]; vw = cv2.warpAffine(v, V, (W, H), flags=cv2.INTER_AREA).astype(np.float32)
def local(box, mode=cv2.MOTION_AFFINE, pad=1.0):                                 # fine local alignment of v1 to the new frame inside a polygon
    x, y, w, h = cv2.boundingRect(box); e = int(60); x, y = max(x - e, 0), max(y - e, 0); w, h = w + 2 * e, h + 2 * e; k = .5
    q = lambda a: cv2.GaussianBlur(cv2.createCLAHE(2, (4, 4)).apply(cv2.resize(G(a[y:y + h, x:x + w]), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)), (0, 0), 2)
    M = np.eye(2, 3, dtype=np.float32); cc, M = cv2.findTransformECC(q(g), q(vw), M, mode, (3, 300, 1e-6), cv2.resize(box[y:y + h, x:x + w], None, fx=k, fy=k), 5); M[:, 2] /= k; print("local", round(cc, 3), M.round(3).tolist())
    o = np.zeros_like(vw); o[y:y + h, x:x + w] = cv2.warpAffine(vw[y:y + h, x:x + w], M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); return o
tor = P((340, 420), (440, 420), (440, 600), (340, 560)), P((480, 450), (530, 450), (530, 610), (480, 610)), P((560, 500), (640, 510), (660, 570), (570, 600)), P((465, 670), (550, 670), (510, 760), (460, 740))
pg = np.sum([vw[m > 0].mean(0) for m in tor], 0) / np.sum([g[m > 0].mean(0) for m in tor], 0); print("man gain", pg.round(3), "room gain", mean.round(3))
fb = blow(cv2.GaussianBlur(fg, (0, 0), 1.0))[..., None]
gb = gs * F; L = lambda z: z.mean(-1, keepdims=True) + 1e-3                      # wall, skirting and floor get the tint of the plate row by row, brightness (shadows) stays
row = (bs * ok[..., None]).sum(1, keepdims=True) / (ok.sum(1)[:, None, None] + 1e-3); row = row / L(row)
free = (cv2.dilate(fg, np.ones((5, 5))) < .5).astype(np.float32); q = lambda z, k, a, c: cv2.GaussianBlur(z, (0, 0), sigmaX=a, sigmaY=c)
den = q(free, 0, 22, 3)[..., None] + 1e-4; loc = q(gb * free[..., None], 0, 22, 3) / den; loc = loc / L(loc); F = F * np.where(den > .02, row / (loc + 1e-3), 1)
f = g.astype(np.float32) * (blow(cv2.GaussianBlur(F.astype(np.float32), (0, 0), 3)) * (1 - fb) + pg.astype(np.float32) * fb)
arms = P((300, 580), (460, 580), (500, 660), (590, 580), (720, 580), (690, 660), (570, 785), (440, 785)); z = cv2.GaussianBlur(f, (0, 0), 3); sk = ((z[..., 2] - z[..., 0] > 14) & (z[..., 2] > 95) & (arms > 0)).astype(np.uint8) * 255
sk = cv2.morphologyEx(cv2.morphologyEx(sk, cv2.MORPH_CLOSE, np.ones((25, 25))), cv2.MORPH_OPEN, np.ones((25, 25))); core = P((465, 670), (550, 670), (510, 760), (460, 740)) > 0
cg = vw[core].mean(0) / f[core].mean(0); print("skin gain", cg.round(3)); f *= 1 + soft(sk, 5)[..., None] * (cg.astype(np.float32) - 1)
# 3. head with the neck, and the tattooed forearm, from v1
def paste(m, s, src):
    global f
    w = soft(m, s)[..., None]; f = f * (1 - w) + src * w
head = P((415, 100), (590, 100), (590, 240), (570, 275), (552, 300), (548, 345), (520, 375), (480, 375), (455, 345), (447, 300), (428, 275), (412, 240)); h = local(head)
hs, fs = small(h), small(f); k = free * (small(head) > 128); k2 = cv2.GaussianBlur(k, (0, 0), 14)[..., None] + 1e-4; r = cv2.GaussianBlur(fs * k[..., None], (0, 0), 14) / k2 / (cv2.GaussianBlur(hs * k[..., None], (0, 0), 14) / k2 + 1e-3)
r = np.where(k2 > 2e-3, r, 1).astype(np.float32); h = h * (blow(r) * (1 - fb) + fb); paste(head, 7, h)
arm = P((590, 618), (625, 590), (665, 600), (672, 625), (640, 655), (610, 675), (590, 655)); a = local(arm); paste(arm, 8, a)
m = P(*[(248 + 15 * np.cos(t), 712 + 15 * np.sin(t)) for t in np.linspace(0, 6.2, 24)]); w = soft(m, 9)[..., None]; e = (cv2.dilate(m, np.ones((41, 41))) == 0).astype(np.float32)      # a stain on the knee: smooth tone from around + weave from beside
lf = cv2.GaussianBlur(f * e[..., None], (0, 0), 35) / (cv2.GaussianBlur(e, (0, 0), 35)[..., None] + 1e-4); t = np.roll(f, (-190, 0), (0, 1)); f = f * (1 - w) + (lf + t - cv2.GaussianBlur(t, (0, 0), 12)) * w
# 4. into the plate: everything near the man and the chair
near = cv2.dilate(small(cv2.max(body, blow(fg * 255).astype(np.uint8))), np.ones((19, 19))); near = cv2.GaussianBlur(near.astype(np.float32) / 255, (0, 0), 8); near = blow(np.clip(near * 1.15, 0, 1))[..., None]
o = big * (1 - near) + f * near
o += cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.3)[..., None] * 3
o = np.clip(o + .5, 0, 255).astype(np.uint8)
Y, XM = 285, 994                                                                # he leans forward and sits a little left: the medium frame looks 85 px lower and 80 px to the left
full = cv2.resize(pl, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC); x0 = round(X0 * S); full[:H, x0:x0 + W] = o[:full.shape[0], :full.shape[1] - x0]
qy, qx = round(Y * S) + 890, round(1074 * S) + 4530; q = full[qy - 600:qy + 600, qx - 600:qx + 600].astype(np.float32); m = np.zeros(q.shape[:2], np.float32); cv2.ellipse(m, (600, 600), (330, 230), 0, 0, 360, 1, -1)   # a bluish spot on the wall of the plate
B = lambda a, k: cv2.resize(cv2.GaussianBlur(cv2.resize(a * k[..., None], (150, 150), interpolation=cv2.INTER_AREA), (0, 0), 16) / (cv2.GaussianBlur(cv2.resize(k, (150, 150), interpolation=cv2.INTER_AREA), (0, 0), 16)[..., None] + 1e-3), (1200, 1200))
r = B(q, 1 - m) / (cv2.resize(cv2.GaussianBlur(cv2.resize(q, (150, 150), interpolation=cv2.INTER_AREA), (0, 0), 5), (1200, 1200)) + 1e-3); m = cv2.GaussianBlur(m, (0, 0), 60)[..., None]; full[qy - 600:qy + 600, qx - 600:qx + 600] = np.clip(q * (1 + (r - 1) * m) + .5, 0, 255)
wide = cv2.resize(full, (5504, 3072), interpolation=cv2.INTER_AREA); cv2.imwrite(D + "NK_IS_W_v2.png", wide); cv2.imwrite(D + "NK_IS_W_v2_1080.png", cv2.resize(wide, (1920, 1080), interpolation=cv2.INTER_AREA))
med = full[round(Y * S):round(Y * S) + 3072, round(XM * S):round(XM * S) + 5504]; print(med.shape); cv2.imwrite(D + "NK_IS_M_v2.png", med); cv2.imwrite(D + "NK_IS_M_v2_1080.png", cv2.resize(med, (1920, 1080), interpolation=cv2.INTER_AREA))
for n, x, y, d in (("face", 400, 90, 200), ("arm", 440, 560, 260), ("knee", 170, 640, 200), ("feet", 100, 1000, 250), ("feet2", 680, 1000, 250)):
    q = np.float32([x, y]) * 3.712 @ A[:, :2].T + A[:, 2]; e = int(d * 3.712 * A[0, 0]); cv2.imwrite(R + f"_{n}.jpg", cv2.resize(o[int(q[1]):int(q[1]) + e, int(q[0]):int(q[0]) + e], (700, 700), interpolation=cv2.INTER_AREA))
cv2.imwrite(R + "_o.jpg", cv2.resize(np.clip(o, 0, 255).astype(np.uint8), (1200, 1500), interpolation=cv2.INTER_AREA))
