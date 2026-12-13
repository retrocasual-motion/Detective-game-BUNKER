"""22-01: вклейка комнаты анкет в проём двери (DOOR_22-01.md). Меняется только проём; рама, стены и пол коридора — из исходника.
python door_22_01.py SRC NB_OUT DST [NB_STRIPS]   NB_STRIPS — откуда взять три полосы на дальней стене, если в NB_OUT их нет."""
import sys, numpy as np, cv2
src, nb, dst = sys.argv[1:4]
X, Y, W, H = 0, 400, 1215, 2160
full = cv2.imread(src); a = full[Y:Y+H, X:X+W].astype(np.float32)
L = [(101,229),(121,545),(139,850),(150,1000),(165,1200),(183,1560),(200,1700),(217,1960),(229,2160)]
R = [(536,319),(552,600),(564,850),(584,1160),(591,1280),(604,1560),(626,1992)]
op = np.int32(L + [(626,2160)] + R[::-1])
ins = np.zeros((H, W), np.uint8); cv2.fillPoly(ins, [op], 255)
out_m = (cv2.dilate(ins, np.ones((25, 25))) == 0).astype(np.uint8)          # всё вне проёма — для привязки и цвета
def load(p):
    b = cv2.resize(cv2.imread(p), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    g = lambda z: cv2.GaussianBlur(cv2.cvtColor(np.clip(z, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY), (0, 0), 1.2)
    M = np.eye(2, 3, dtype=np.float32)
    cc, M = cv2.findTransformECC(g(a), g(b), M, cv2.MOTION_AFFINE, (3, 200, 1e-6), out_m, 5)
    b = cv2.warpAffine(b, M, (W, H), flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    ring = (cv2.dilate(ins, np.ones((161, 161))) > 0) & (out_m > 0)
    W0 = (slice(330, 560), slice(150, 500)); k = a[W0].mean((0, 1)) / b[W0].mean((0, 1)); b *= k     # цвет — по стене комнаты, она есть и в исходнике
    print(p, 'ecc %.4f' % cc, 'сдвиг', M[:, 2].round(2), 'цвет', k.round(3), 'разница у рамы %.2f' % np.abs(a[ring] - b[ring]).mean())
    return b
b = load(nb)
if len(sys.argv) > 4:                                                        # полосы за лампой и стеллажом: только там, где видна стена
    s = load(sys.argv[4]); y0, y1 = 955, 1085
    wall = np.median(b[880:930, 160:200].reshape(-1, 3), 0); d = np.abs(b - wall).max(2)
    m = np.zeros((H, W), np.float32); 
    for y in range(y0, y1): m[y, 130:int(356 + (y - 983) * .07)] = 1                  # до стойки стеллажа
    m[y0:1004, 379:414] = 1                                                            # между стойкой и бумагой
    m *= (cv2.GaussianBlur(d, (0, 0), 1.2) < 17); m = cv2.medianBlur((m * 255).astype(np.uint8), 9).astype(np.float32) / 255; m[cv2.dilate(((wall - b).max(2) > 20).astype(np.uint8), np.ones((3, 3))) > 0] = 0
    lamp = np.int32([(199,1026),(206,1012),(231,1000),(272,984),(310,1048),(308,1068),(215,1042)]); cv2.fillPoly(m, [lamp], 0)   # плафон цветом как стена
    m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
    sw = np.median(s[880:930, 160:200].reshape(-1, 3), 0); b = b * (1 - m) + (s * (wall / sw)) * m
m = cv2.GaussianBlur(ins.astype(np.float32) / 255, (0, 0), 1.6)
m[1860:] *= np.clip((1975 - np.arange(1860, H)) / 115, 0, 1)[:, None]
m = m[..., None]; full[Y:Y+H, X:X+W] = np.clip(a * (1 - m) + b * m + .5, 0, 255).astype(np.uint8)
cv2.imwrite(dst, full)
