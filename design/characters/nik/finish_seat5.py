# Nik, video 07, final v3: NS6-1 in the empty plate; head, discs, forearms and hands are the pixels of NK_IS_M_v1. Run from the repo root after seat5_layout.py.
# -> interview_m_v1/NK_IS_W_v3.png, NK_IS_M_v3.png (+_1080)
import cv2, numpy as np
C = "E:/Projects/bunker-media/references/"; N = C + "characters/nik/"; D = N + "interview_m_v1/"; R = ".preview/nik_wide/"
X0, X1, S = 1532, 3990, 5504 / 3378
pl = cv2.imread(C + "locations/interview_set/v1/IS_wide_empty_1.png"); big = cv2.resize(pl[:, X0:X1], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC).astype(np.float32); H, W = big.shape[:2]
g0 = cv2.imread(N + "seat_v1/NS6-1.png"); v = cv2.imread(D + "NK_IS_M_v1.png"); lay = cv2.imread(D + "_seat5.png")
G = lambda a: cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY); CL = cv2.createCLAHE(3, (8, 8))
# 1. where the generated frame lies on the layout
a, b = cv2.resize(g0, None, fx=.4, fy=.4, interpolation=cv2.INTER_AREA), cv2.resize(lay, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA)
s = cv2.SIFT_create(12000, contrastThreshold=.01); k1, d1 = s.detectAndCompute(CL.apply(G(a)), None); k2, d2 = s.detectAndCompute(CL.apply(G(b)), None)
q = [x for x, y in cv2.BFMatcher().knnMatch(d1, d2, k=2) if x.distance < .75 * y.distance]; p1, p2 = np.float32([k1[x.queryIdx].pt for x in q]) / .4, np.float32([k2[x.trainIdx].pt for x in q]) / .6 * S
A, i = cv2.estimateAffine2D(p1, p2, ransacReprojThreshold=8); i = i.ravel() > 0; e = np.linalg.norm(p1[i] @ A[:, :2].T + A[:, 2] - p2[i], axis=1); print("fit", len(q), i.sum(), A.round(4).tolist(), "err", e.mean().round(1))
A = A.astype(np.float32); g = cv2.warpAffine(g0, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def P(*p): q = np.array(p, np.float32) * 3.712 @ A[:, :2].T + A[:, 2]; m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [q.astype(np.int32)], 255); return m
soft = lambda m, s: cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), s); small = lambda m: cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA); blow = lambda z: cv2.resize(z, (W, H), interpolation=cv2.INTER_LINEAR)
# 2. v1 on the same canvas (the numbers of seat5_layout.py)
CX, SU, DY = 2761, .95, 95; M = np.float32([[SU, 0, S * (SU * 1074 + CX - SU * 2775 - X0)], [0, SU, S * (SU * 200 + 2006 * (1 - SU) + DY)]]); vw = cv2.warpAffine(v, M, (W, H), flags=cv2.INTER_AREA).astype(np.float32)
# 3. matte and colour
body = P((425, 245), (575, 245), (580, 420), (665, 470), (708, 640), (714, 840), (718, 1192), (670, 1242), (330, 1242), (286, 1192), (286, 840), (298, 640), (340, 470), (420, 420))
gc = np.where(small(cv2.dilate(body, np.ones((31, 31)))) > 100, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8)
gc[small(P((455, 270), (545, 270), (550, 440), (645, 500), (675, 700), (655, 800), (635, 1000), (620, 1200), (590, 1200), (600, 900), (500, 840), (400, 900), (410, 1200), (365, 1200), (350, 1000), (330, 800), (330, 700), (355, 500), (450, 440))) > 200] = cv2.GC_FGD
gc[small(P((435, 925), (575, 925), (560, 1120), (450, 1120))) > 200] = cv2.GC_BGD
cv2.grabCut(small(g), gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); fg = ((gc == 1) | (gc == 3)).astype(np.float32)
gs, bs = small(g).astype(np.float32), small(big); ok = (cv2.dilate(fg, np.ones((45, 45))) < .5).astype(np.float32); B = lambda z, k, s: cv2.GaussianBlur(z * k[..., None], (0, 0), s) / (cv2.GaussianBlur(k, (0, 0), s)[..., None] + 1e-5)
far = np.clip(cv2.GaussianBlur(ok, (0, 0), 28)[..., None] * 8, 0, 1); mean = (bs * ok[..., None]).sum((0, 1)) / (gs * ok[..., None]).sum((0, 1)); F = B(bs, ok, 28) / (B(gs, ok, 28) + 1e-3) * far + mean * (1 - far); F = cv2.GaussianBlur(F.astype(np.float32), (0, 0), 12)
L = lambda z: z.mean(-1, keepdims=True) + 1e-3; gb = gs * F; row = (bs * ok[..., None]).sum(1, keepdims=True) / (ok.sum(1)[:, None, None] + 1e-3); row = row / L(row); free = (cv2.dilate(fg, np.ones((5, 5))) < .5).astype(np.float32)
Q = lambda z: cv2.GaussianBlur(z, (0, 0), sigmaX=22, sigmaY=3); den = Q(free)[..., None] + 1e-4; loc = Q(gb * free[..., None]) / den; loc = loc / L(loc); F = F * np.where(den > .02, row / (loc + 1e-3), 1)
tor = P((350, 560), (430, 560), (430, 700), (350, 680)), P((475, 560), (530, 560), (530, 720), (475, 720)), P((590, 620), (660, 620), (670, 680), (600, 690))
pg = np.sum([vw[m > 0].mean(0) for m in tor], 0) / np.sum([g[m > 0].mean(0) for m in tor], 0); print("man gain", pg.round(3), "room gain", mean.round(3))
fb = blow(cv2.GaussianBlur(fg, (0, 0), 1.0))[..., None]; f = g.astype(np.float32) * (blow(cv2.GaussianBlur(F.astype(np.float32), (0, 0), 3)) * (1 - fb) + pg.astype(np.float32) * fb)
# 4. head with the discs, forearms with the hands <- v1
def local(box, mode=cv2.MOTION_AFFINE):
    x, y, w, h = cv2.boundingRect(box); x, y = max(x - 60, 0), max(y - 60, 0); w, h = w + 120, h + 120; k = .5; z = lambda a: cv2.GaussianBlur(cv2.createCLAHE(2, (4, 4)).apply(cv2.resize(G(a[y:y + h, x:x + w]), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)), (0, 0), 2)
    T = np.eye(2, 3, dtype=np.float32); cc, T = cv2.findTransformECC(z(g), z(vw), T, mode, (3, 300, 1e-6), cv2.resize(box[y:y + h, x:x + w], None, fx=k, fy=k), 5); T[:, 2] /= k; print("local", round(cc, 3), T.round(3).tolist())
    o = np.zeros_like(vw); o[y:y + h, x:x + w] = cv2.warpAffine(vw[y:y + h, x:x + w], T, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); return o
head = P((412, 240), (588, 240), (590, 390), (565, 425), (550, 455), (545, 520), (540, 575), (475, 575), (470, 520), (452, 455), (435, 425), (410, 390)); h = local(head)
hs, fs = small(h), small(f); k = free * (small(head) > 128); k2 = cv2.GaussianBlur(k, (0, 0), 14)[..., None] + 1e-4; r = cv2.GaussianBlur(fs * k[..., None], (0, 0), 14) / k2 / (cv2.GaussianBlur(hs * k[..., None], (0, 0), 14) / k2 + 1e-3); r = np.where(k2 > 2e-3, r, 1).astype(np.float32)
h = h * (blow(r) * (1 - fb) + fb); w = soft(head, 7)[..., None]; f = f * (1 - w) + h * w
arms = P((310, 690), (385, 665), (455, 735), (480, 748), (520, 748), (590, 695), (640, 668), (690, 690), (675, 735), (590, 805), (540, 868), (450, 868), (420, 825), (340, 755)); t = local(arms, cv2.MOTION_TRANSLATION)
def skin(z): z = cv2.GaussianBlur(z, (0, 0), 3); return ((z[..., 2] - z[..., 0] > 16) & (z[..., 2] > 80)).astype(np.uint8) * 255
m = cv2.bitwise_and(skin(t), arms); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((31, 31))), cv2.MORPH_OPEN, np.ones((31, 31))); m = cv2.max(m, P((596, 712), (612, 704), (638, 703), (640, 722), (622, 744), (600, 743)))     # the whole tattoo, ink included
m = cv2.erode(m, np.ones((5, 5)))
w = soft(m, 3)[..., None]; f = f * (1 - w) + t * w
m = np.zeros((H, W), np.uint8); cv2.ellipse(m, (1849, 3405), (24, 8), 0, 0, 360, 255, -1); w = soft(m, 3)[..., None]; f = f * (1 - w) + np.roll(f, (-24, 20), (0, 1)) * w     # a leftover fingertip
# 5. into the plate
near = cv2.dilate(small(cv2.max(body, blow(fg * 255).astype(np.uint8))), np.ones((19, 19))); near = blow(np.clip(cv2.GaussianBlur(near.astype(np.float32) / 255, (0, 0), 8) * 1.15, 0, 1))[..., None]
o = big * (1 - near) + f * near + cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.3)[..., None] * 3; o = np.clip(o + .5, 0, 255).astype(np.uint8)
full = cv2.resize(pl, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC); x0 = round(X0 * S); full[:H, x0:x0 + W] = o[:full.shape[0], :full.shape[1] - x0]
Y, XM = 375, 1074                                                                # 200 px lower than for the others: he leans forward, and the seat must be in the frame
def spot(cx, cy):                                                                # a bluish spot on the wall of the plate
    z = full[cy - 600:cy + 600, cx - 600:cx + 600].astype(np.float32); m = np.zeros(z.shape[:2], np.float32); cv2.ellipse(m, (600, 600), (330, 230), 0, 0, 360, 1, -1); d = lambda a: cv2.resize(a, (150, 150), interpolation=cv2.INTER_AREA)
    r = cv2.resize(cv2.GaussianBlur(d(z * (1 - m[..., None])), (0, 0), 16) / (cv2.GaussianBlur(d(1 - m), (0, 0), 16)[..., None] + 1e-3) / (cv2.GaussianBlur(d(z), (0, 0), 5) + 1e-3), (1200, 1200)); m = cv2.GaussianBlur(m, (0, 0), 60)[..., None]; full[cy - 600:cy + 600, cx - 600:cx + 600] = np.clip(z * (1 + (r - 1) * m) + .5, 0, 255)
spot(round(1074 * S) + 4530, round(285 * S) + 890)
for n, im in (("W", cv2.resize(full, (5504, 3072), interpolation=cv2.INTER_AREA)), ("M", full[round(Y * S):round(Y * S) + 3072, round(XM * S):round(XM * S) + 5504])):
    cv2.imwrite(D + f"NK_IS_{n}_v3.png", im); sm = cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA); cv2.imwrite(D + f"NK_IS_{n}_v3_1080.png", sm); cv2.imwrite(R + f"_{n}.jpg", sm)
c = []
for x, y, d in ((400, 240, 200), (390, 680, 220), (290, 740, 220), (280, 1040, 210), (540, 1040, 210), (580, 690, 110)):
    q = np.float32([x, y]) * 3.712 @ A[:, :2].T + A[:, 2]; e = int(d * 3.712 * A[0, 0]); c.append(cv2.resize(o[int(q[1]):int(q[1]) + e, int(q[0]):int(q[0]) + e], (640, 640), interpolation=cv2.INTER_AREA))
cv2.imwrite(R + "_z.jpg", np.vstack([np.hstack(c[:3]), np.hstack(c[3:])]))
cv2.imwrite(R + "_q.jpg", cv2.resize(full[round(1600 * S):round(2250 * S), round(2200 * S):round(3330 * S)], (1500, 863), interpolation=cv2.INTER_AREA))
