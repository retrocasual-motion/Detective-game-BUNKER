"""24-11: листок с двери убран, на выступе стены справа горит красный маячок (EL-1 вариант 1, автор 12.12).
python beacon_24_11.py FRAME NB3 OUT
FRAME — 24-11 4000×3000 с подписью на пломбе; NB3 — EL-2_beacon.jpg (вырезка кадра (1600,0)-(4000,1800)).
Генератор снял красный свет коридора: берём только дверь под листком и стену у маячка, красный тон стен возвращаем из кадра."""
import sys, numpy as np, cv2
from PIL import Image
fr, nb, out = sys.argv[1:4]
A = np.asarray(Image.open(fr).convert('RGB')).astype(np.float32); X, Y, W, H = 1600, 0, 2400, 1800
o = A[Y:Y + H, X:X + W].copy(); n = np.asarray(Image.open(nb).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
yy, xx = np.mgrid[:H, :W].astype(np.float32)
def poly(p, f):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(p)], 255); return G(m.astype(np.float32) / 255, f)
# совмещение по рельефу без света
E = lambda a: G((lambda g: g / (G(g, 40) + 8))(cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)), 2)
m = np.full((H, W), 255, np.uint8); m[500:1500, :700] = 0; m[:1200, 1050:1550] = 0
cc, w = cv2.findTransformECC(E(o), E(n), np.eye(2, 3, dtype=np.float32), cv2.MOTION_AFFINE, (3, 300, 1e-7), m, 5); print('совпадение', round(cc, 4))
n = cv2.warpAffine(n, w, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
# 1. дверь под листком: тон — по кольцу вокруг листа
hole = poly([(195, 725), (610, 725), (610, 1265), (195, 1265)], 1) > .5
ok = (~hole).astype(np.float32); ok[:, 900:] = 0; s = 60
g = np.stack([G(o[..., i] * ok, s) / np.maximum(G(n[..., i] * ok, s), 1e-3) for i in range(3)], -1)
md = poly([(185, 715), (620, 715), (620, 1275), (185, 1275)], 9)[..., None]
print('шов', [round(float((n * g - o)[a:b, c:d].mean()), 2) for a, b, c, d in ((760, 1240, 165, 180), (760, 1240, 625, 640), (690, 705, 220, 590), (1285, 1300, 220, 590))])
r = o * (1 - md) + n * g * md
# вертикальная ступенька тона слева от листка (есть и в исходнике) — сгладить по горизонтали
nar = cv2.GaussianBlur(r, (0, 0), sigmaX=2.5, sigmaY=45); wid = cv2.GaussianBlur(r, (0, 0), sigmaX=45, sigmaY=45)
r += (wid - nar) * poly([(150, 560), (330, 560), (330, 1340), (150, 1340)], 22)[..., None]
# 2. стена у маячка
obj = np.maximum(poly([(1560, 0), (1625, 0), (1625, 600), (1560, 600)], 1), poly([(1290, 560), (1640, 560), (1640, 960), (1290, 960)], 1)) > .5
edges = [(0, 1166), (135, 1166), (1010, 1140)]
ex = np.interp(yy[:, 0], [e[0] for e in edges], [e[1] for e in edges])                      # правый край наличника
px = np.interp(yy[:, 0], [0, 1030], [1762, 1714])                                            # ребро выступа
corner = np.interp(yy[:, 0], [0, 1010], [1504, 1466])                                        # внутренний угол
zone = np.where(xx < corner[:, None], 0, 1); gain = np.ones((H, W, 3), np.float32)
fr_z = ((xx > px[:, None] + 25) & (xx < px[:, None] + 330) & (yy < 1010)); prof = np.ones((H, 3), np.float32)
for y in range(0, 1010):
    a, b = max(0, y - 25), min(1010, y + 25); q = fr_z[a:b]; prof[y] = o[a:b][q].mean(0) / n[a:b][q].mean(0)
prof[1010:] = prof[1009]
for z, x0, x1 in ((0, ex, corner), (1, corner, px)):
    q = (zone == z) & (xx > x0[:, None] + 8) & (xx < x1[:, None] - 8) & ~obj
    top = q & (yy < 330); ref = o[top].mean(0) / n[top].mean(0) / prof[:330].mean(0)
    gz = prof * ref; gain = np.where((zone == z)[..., None], gz[:, None, :], gain)
gain = np.stack([G(gain[..., i].astype(np.float32), 6) for i in range(3)], -1)
glass = poly([(1300, 720), (1315, 660), (1370, 632), (1520, 628), (1560, 605), (1620, 612), (1628, 760), (1600, 880), (1560, 885), (1500, 862), (1350, 845), (1310, 800)], 5)[..., None]
gain = gain * (1 - glass) + glass * np.float32([1., .9, .9])
low = np.clip((yy - 1012) / 14, 0, 1)[..., None]; gain = gain * (1 - low) + low
left = np.where(yy < 131, np.clip((xx - 1010) / 260, 0, 1), np.clip((xx - ex[:, None]) / 3, 0, 1)); left = np.where(yy < 131, left * left * (3 - 2 * left), left); right = np.clip((px[:, None] - xx) / 5, 0, 1); bot = np.clip((1130 - yy) / 110, 0, 1)
mw = G((left * right * bot).astype(np.float32), 1.0)[..., None]
r = r * (1 - mw) + n * gain * mw
# слабый отсвет на ребре наличника
rim = np.exp(-((yy - 730) / 230) ** 2 - ((ex[:, None] - xx) / 34) ** 2) * (xx < ex[:, None] + 1); r += G(rim.astype(np.float32), 1)[..., None] * np.float32([34, 2, 2])
A[Y:Y + H, X:X + W] = r
Image.fromarray(np.clip(A + .5, 0, 255).astype(np.uint8)).save(out)
