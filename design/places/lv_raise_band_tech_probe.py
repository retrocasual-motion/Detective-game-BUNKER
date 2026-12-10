"""Проба: техническая (EYE_tehnicheskaya, олива служебной зоны) — панель поднята до 1,5 м. Кодом, бесплатно.
Линии полос замерены по кадру (три стены); шкала — по толщине полос: сейчас верх полос ≈ 0,97 м,
полосы 0,167 м → новый верх = верх − 3,17 × толщина полос. Стена в новой зоне перекрашивается в краску панели
(свет и фактура сохраняются), полосы сдвигаются вверх с дробным шагом, на старом месте — краска."""
import sys
import numpy as np
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
H, W, _ = im.shape
K = (1.5 - 0.97) / 0.167

def lines(x):
    if 203 <= x < 692:   # левая стена
        return 893 - 0.415 * (x - 230), 1007 - 0.570 * (x - 230)
    if 692 <= x < 1666:  # задняя стена
        return 690.0, 727.0
    if x >= 1666:        # правая стена
        return 718 + 0.1525 * (x - 1700), 764 + 0.21 * (x - 1700)
    return None

KEEP = [(692, 905, 0, H), (1406, 1666, 480, H), (1028, 1352, 530, 680), (2046, 2172, 566, 742),
        (210, 281, 683, 752), (221, 248, 0, 690), (598, 634, 776, 830), (580, 703, 810, H), (540, 703, 832, H),
        (485, 570, 878, H), (1022, 1412, 716, H),
        (1030, 1096, 700, 730), (1325, 1400, 692, 730)]
keep = np.zeros((H, W), bool)
for x0, x1, y0, y1 in KEEP:
    keep[y0:y1, x0:x1] = True
yy_, xx_ = np.mgrid[0:H, 0:W]
keep |= ((xx_ - 612) / 47.0) ** 2 + ((yy_ - 770) / 13.0) ** 2 <= 1          # маховик вентиля
R_, G_, B_ = im[..., 0], im[..., 1], im[..., 2]
from PIL import ImageDraw
pm = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(pm)
dr.polygon([(2060, 575), (2168, 576), (2158, 737), (2050, 730)], fill=255)   # щиток — по контуру
dr.rectangle([1033, 535, 1347, 673], fill=255)                              # перфощит
keep[566:742, 2046:2172] = False; keep[530:680, 1028:1352] = False
keep |= np.asarray(pm) > 0
keep = np.asarray(Image.fromarray(keep.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0

wall = im[700:726, 1780:1830].reshape(-1, 3).mean(0)
panel = im[800:840, 1780:1830].reshape(-1, 3).mean(0)
ratio = panel / wall
print("ratio", ratio.round(3))

out = im.copy()
rec = im * ratio
ys = np.arange(H, dtype=np.float32)
cols = [x for x in range(203, W) if lines(x)]
clean = [x for x in cols if not keep[int(2 * lines(x)[0] - lines(x)[1]) - 8:int(lines(x)[1]) + 3, x].any()]
def donor(x):
    same = [c for c in clean if ((c < 565) if x < 692 else ((c >= 1666) == (x >= 1666) and c >= 692))]
    return min(same, key=lambda c: abs(c - x))
seam_g = {}
KEEPCOLS = set()
for x in cols:
    bt, bb = lines(x); s = bb - bt; d = K * s; y15 = bt - d
    a, b = int(np.floor(y15)) - 1, int(np.ceil(bb)) + 2
    col_im = im[:, x]; col_rec = rec[:, x]
    samp = lambda arr, yy: np.stack([np.interp(yy, ys, arr[:, c]) for c in range(3)], 1)
    yy = np.arange(a, b, dtype=np.float32)
    res = col_im[a:b].copy()
    # полосы наверх
    m1 = (yy >= y15) & (yy < y15 + s)
    if x in clean:
        res[m1] = samp(col_im, yy[m1] + d)
    else:
        xd = donor(x); btd, bbd = lines(xd)
        res[m1] = samp(im[:, xd], btd + (yy[m1] - y15) * (bbd - btd) / s)
    # краска: стена → панель; старые полосы → отражение перекрашенной стены
    bm = bt - 3                                     # ось отражения чуть выше кромки полос
    m2 = (yy >= y15 + s) & (yy < bm)
    res[m2] = col_rec[a:b][m2]
    m3 = (yy >= bm) & (yy < bb + 1)
    src = 2 * bm - yy[m3]
    if keep[int(src.min()) - 1:int(src.max()) + 2, x].any() and x not in KEEPCOLS:
        xd = donor(x); btd, bbd = lines(xd); bmd = btd - 3
        g = im[int(bb) + 3:int(bb) + 16, x].mean(0) / np.maximum(1, im[int(bbd) + 3:int(bbd) + 16, xd].mean(0))
        res[m3] = samp(rec[:, xd], 2 * bmd - (bmd + (yy[m3] - bm) * (bbd - btd) / s)) * g
    else:
        res[m3] = samp(col_rec, src)
    # мягкая кромка у нового верха
    fr = np.clip(yy - (y15 - 0.5), 0, 1)[:, None]
    res = col_im[a:b] * (1 - fr) + res * fr
    kk = keep[a:b, x][:, None]
    out[a:b, x] = np.where(kk, col_im[a:b], res)
    # шов со старой панелью
    yb = int(round(bb))
    if not keep[yb - 14:yb + 18, x].any():
        seam_g[x] = im[yb + 3:yb + 16, x].mean(0) / np.maximum(1, out[yb - 14:yb - 2, x].mean(0))

xs = np.array(sorted(seam_g)); G = np.array([seam_g[x] for x in xs])
for wall_rng in [(203, 692), (692, 1666), (1666, W)]:
    sel = [x for x in cols if wall_rng[0] <= x < wall_rng[1]]
    ok = (xs >= wall_rng[0]) & (xs < wall_rng[1])
    if ok.sum() < 5: continue
    g = np.stack([np.interp(sel, xs[ok], G[ok, c]) for c in range(3)], 1)
    k = 41; g = np.stack([np.convolve(np.pad(g[:, c], k // 2, mode="edge"), np.ones(k) / k, "valid") for c in range(3)], 1)
    for i, x in enumerate(sel):
        bt, bb = lines(x); s = bb - bt; y15 = bt - K * s
        a, b = int(np.ceil(y15 + s)), int(round(bb))
        if b <= a: continue
        t = np.linspace(0, 1, b - a)[:, None]
        kk = keep[a:b, x][:, None]
        out[a:b, x] = np.where(kk, out[a:b, x], out[a:b, x] * (1 + (g[i] - 1) * t))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
print("ok")
