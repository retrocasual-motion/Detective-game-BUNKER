# Young Richard's portrait from RYS-1 (Seedream 4.5 edit, 6.5 cr): half size, where it is really sharp; a few single spots filled, folds between the eyebrows softened. The skin itself is untouched.
import cv2, numpy as np
D = "E:/Projects/bunker-media/references/characters/richard/sheet_v1/"; G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
im = cv2.resize(cv2.imread(D + "RYS-1.png"), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); m = np.zeros(im.shape[:2], np.uint8)
for x, y, r in ((633, 1618, 6), (880, 1053, 6), (880, 1140, 6), (952, 1147, 6), (700, 1261, 5), (868, 1120, 5)): cv2.circle(m, (x, y), r, 255, -1)
z = np.zeros(im.shape[:2], np.uint8)
for x, y, a, b in ((1235, 1230, 60, 260), (560, 1330, 120, 180), (1170, 1400, 110, 130), (950, 1120, 50, 90), (870, 1600, 220, 90)): cv2.ellipse(z, (x, y), (a, b), 0, 0, 360, 1, -1)
g = G(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), .8); hit = (cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, np.ones((11, 11), np.uint8)) > 6).astype(np.uint8) * z; n, lb, st, _ = cv2.connectedComponentsWithStats(hit)
ok = np.array([0] + [int(3 < q[4] < 70 and max(q[2], q[3]) < 11) for q in st[1:]], np.uint8); print("specks", ok.sum()); m |= cv2.dilate(ok[lb] * 255, np.ones((4, 4), np.uint8))
f = cv2.inpaint(im, m, 4, cv2.INPAINT_TELEA).astype(np.float32); z = np.zeros(im.shape[:2], np.float32); cv2.ellipse(z, (870, 850), (85, 85), 0, 0, 360, 1, -1)
f -= (G(f, 1.2) - G(f, 22)) * G(z, 16)[..., None] * .7
out = (f + .5).clip(0, 255).astype(np.uint8); cv2.imwrite(D + "RHY_anchor_v2.png", out); cv2.imwrite(D + "face_young.png", cv2.resize(out[80:1830, 250:1510], (760, 1056), interpolation=cv2.INTER_AREA))
cv2.imwrite(".preview/rost/y0.jpg", cv2.resize(out[650:1750, 280:1500], None, fx=1.3, fy=1.3, interpolation=cv2.INTER_CUBIC), [1, 93]); cv2.imwrite(".preview/rost/y1.jpg", cv2.resize(out, (900, 1203), interpolation=cv2.INTER_AREA), [1, 93])
