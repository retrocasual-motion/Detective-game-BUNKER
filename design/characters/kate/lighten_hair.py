# Kate Walsh: lighten the hair of KM-B by code, the face and freckles stay pixel-identical (author 03.12).
# Hair mask: GrabCut from hand-made zones (coordinates of the 1600 px wide preview) + guided filter for fine strands.
# Run: python lighten_hair.py src dst gamma da db [mask_png]
import sys
import cv2
import numpy as np

src, dst, gamma, da, db = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6])
img = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR)
h, w = img.shape[:2]
k = w / 1600.0
P = lambda pts: np.int32([[x * k, y * k] for x, y in pts])

tri = np.full((h, w), cv2.GC_BGD, np.uint8)
# probable zone: everything around the head
cv2.fillPoly(tri, [P([(440, 900), (410, 600), (440, 350), (560, 170), (760, 85), (930, 85), (1110, 190), (1200, 380),
                      (1225, 600), (1180, 820), (1130, 930), (1070, 930), (1090, 300), (600, 300), (610, 1130),
                      (540, 1060), (470, 960)])], cv2.GC_PR_BGD)
cv2.fillPoly(tri, [P([(440, 620), (450, 340), (580, 160), (800, 100), (930, 110), (1100, 220), (1190, 420), (1200, 620),
                      (1120, 640), (1060, 360), (930, 280), (760, 420), (590, 520), (520, 620)])], cv2.GC_PR_FGD)
# sure hair: crown, fringe, right side, bun
for z in ([(500, 560), (500, 360), (640, 190), (820, 140), (860, 230), (700, 400), (560, 500), (520, 590)],
          [(900, 160), (1010, 170), (1120, 300), (1160, 480), (1130, 560), (1090, 400), (960, 250)],
          [(505, 900), (545, 860), (575, 930), (590, 1000), (550, 990)]):
    cv2.fillPoly(tri, [P(z)], cv2.GC_FGD)
# sure not hair: face, ears, neck
cv2.fillPoly(tri, [P([(585, 600), (640, 520), (790, 450), (935, 320), (1030, 400), (1075, 500), (1085, 620), (1060, 900),
                      (960, 1060), (820, 1090), (660, 1010), (590, 850)])], cv2.GC_BGD)
cv2.fillPoly(tri, [P([(488, 625), (520, 640), (535, 740), (548, 805), (500, 730)])], cv2.GC_BGD)
cv2.fillPoly(tri, [P([(1125, 640), (1155, 625), (1150, 700), (1105, 800)])], cv2.GC_BGD)
cv2.grabCut(img, tri, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
m = np.isin(tri, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.float32)

# guided filter: the mask edge follows single strands
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
r = int(14 * k) * 2 + 1
box = lambda x: cv2.boxFilter(x, -1, (r, r))
mg, mm = box(g), box(m)
a = (box(g * m) - mg * mm) / (box(g * g) - mg * mg + 4e-4)
b = mm - a * mg
m = np.clip(box(a) * g + box(b), 0, 1)
m = np.clip((m - .08) / .84, 0, 1)
hard = np.zeros((h, w), np.uint8)                      # never touch the inside of the face
cv2.fillPoly(hard, [P([(600, 600), (655, 525), (800, 455), (935, 330), (1025, 410), (1068, 510), (1078, 620), (1050, 900),
                       (960, 1060), (820, 1090), (660, 1010), (600, 850)])], 255)
m *= 1 - cv2.GaussianBlur(hard, (0, 0), 5 * k).astype(np.float32) / 255

lab = cv2.cvtColor(img.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
new = lab.copy()
new[..., 0] = 100 * (lab[..., 0] / 100) ** gamma
grow = np.clip(new[..., 0] / np.maximum(lab[..., 0], 4), 1, 1.8)   # keep saturation while lightening
sat = np.clip(lab[..., 0] / 20, 0, 1)
new[..., 1] = lab[..., 1] * (1 + (grow - 1) * .5) + da * sat
new[..., 2] = lab[..., 2] * (1 + (grow - 1) * .9) + db * sat
out = lab + (new - lab) * m[..., None]
res = np.clip(cv2.cvtColor(out, cv2.COLOR_LAB2BGR) * 255, 0, 255).round().astype(np.uint8)
cv2.imencode(".png", res)[1].tofile(dst)
if len(sys.argv) > 6:
    cv2.imencode(".png", (m * 255).astype(np.uint8))[1].tofile(sys.argv[6])
