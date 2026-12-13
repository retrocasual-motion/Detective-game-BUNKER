"""Конверт 46 (вещи К. Уолш): лицо с датой и раскрытый оборот со следом листа.

python -P -E compose46.py NB3_FRONT NB3_BACK HAND_ALPHA OUT_DIR
Лицо: кадр NB3 (E46-4) приводится к пропорции A2 (146 x 111 мм), дата Кейт — умножением, вмятина нажима по кромке штриха.
Оборот: кадр NB3 (E46-7); светящиеся линии швов — в тон бумаги и тень с наружной стороны; след края листа — одна
вмятина под сгибом: полоска выше сгиба залапана, ниже бумага чище.
"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
front, back, hand, out = sys.argv[1:5]
INK = np.array([0x33, 0x33, 0x8c], float) / 255
rng = np.random.default_rng(46)

# --- лицо
im = Image.open(front).convert('RGB'); W, H = im.size
x0, x1, y0, y1 = 275, 2056, 220, 1530                       # лист в кадре NB3
k = (x1 - x0) * 111 / 146 / (y1 - y0)
im = im.resize((W, round(H * k)), Image.LANCZOS)
a = np.asarray(im).astype(float) / 255
mm = (x1 - x0) / 146
h = Image.open(hand).split()[3]; h = h.crop(h.getbbox())
w = round(40 * mm); h = h.resize((w, round(h.height * w / h.width)), Image.LANCZOS).rotate(1.2, expand=True, resample=Image.BICUBIC)
ink = np.zeros(a.shape[:2]); hx, hy = round(x0 + 50 * mm), round(y0 * k + 43 * mm)
ink[hy:hy + h.height, hx:hx + h.width] = np.asarray(h) / 255.
paper = nd.gaussian_filter(rng.normal(size=ink.shape), .8); paper /= paper.std()
dens = np.clip(ink * (.93 + .05 * paper), 0, 1)
rel = nd.gaussian_filter(ink, 1.6)                          # канавка: свет слева сверху
groove = nd.shift(rel, (2, 2)) - nd.shift(rel, (-2, -2))
halo = nd.gaussian_filter(ink, 7)
a *= (1 - .10 * np.clip(groove, -1, 1) * (1 - ink) - .03 * halo)[..., None]
a *= 1 - dens[..., None] * (1 - INK)
Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out + '/env46_front.png')

# --- оборот
b = np.asarray(Image.open(back).convert('RGB')).astype(float)
L = b.mean(2); ox, oy = 150, 850; sub = L[oy:1960, ox:1610]
base = nd.median_filter(sub, 31)
r = np.clip(sub - base - 2.5, 0, None)
lab, n = nd.label(r > 0, structure=np.ones((3, 3)))
size = nd.sum(r > 0, lab, range(1, n + 1)); keep = np.isin(lab, 1 + np.where(size > 900)[0])
yy, xx = np.mgrid[:sub.shape[0], :sub.shape[1]]
keep &= (yy > 45) & (xx > 30) & (xx < 1428) & (yy < 1060)
m = nd.gaussian_filter(nd.binary_dilation(keep, iterations=3).astype(float), 1.2)
grain = sub - nd.gaussian_filter(sub, 3)
grain = np.where(keep, 0, grain)
new = sub * (1 - m) + (base + nd.gaussian_filter(rng.normal(size=sub.shape), .7) * 1.6) * m
line = keep.astype(float); sh = np.zeros_like(sub)
rs = nd.gaussian_filter(np.clip(sub - base, 0, None), 1.2)


def edge_line(pts, side, dark, soft):
    """Линия шва: ломаная уточняется по светлому гребню кадра; тонкая тень кромки + мягкая с наружной стороны."""
    global sh
    p = np.array(pts, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.arange(0, t[-1], 1.); x = np.interp(q, t, p[:, 0]); y = np.interp(q, t, p[:, 1])
    x, y = nd.gaussian_filter1d(x, 6, mode='nearest'), nd.gaussian_filter1d(y, 6, mode='nearest')
    tx, ty = np.gradient(x), np.gradient(y); nrm = np.hypot(tx, ty); nx, ny = -ty / nrm, tx / nrm
    o = np.arange(-11, 12); v = np.array([nd.map_coordinates(rs, [y + ny * e, x + nx * e], order=1) for e in o])
    off = np.where(v.max(0) > 2, o[v.argmax(0)], np.nan); ok = ~np.isnan(off)
    off = np.interp(q, q[ok], nd.median_filter(off[ok], 25)) if ok.any() else 0 * q
    off = nd.gaussian_filter1d(off, 6, mode='nearest'); x, y = x + nx * off, y + ny * off
    c = np.ones_like(sub); yi, xi = np.round(y).astype(int), np.round(x).astype(int)
    g = (yi >= 0) & (yi < c.shape[0]) & (xi >= 0) & (xi < c.shape[1]); c[yi[g], xi[g]] = 0
    dist, idx = nd.distance_transform_edt(c, return_indices=True)
    nmap = np.zeros(c.shape + (2,)); nmap[yi[g], xi[g]] = np.c_[ny, nx][g]
    near = nmap[idx[0], idx[1]]; s = ((yy - idx[0]) * near[..., 0] + (xx - idx[1]) * near[..., 1]) * side
    s = nd.gaussian_filter(np.where(s > 0, 1., 0.) * (dist < 40), 1.)
    sh = np.maximum(sh, dark * np.exp(-(dist / 1.3) ** 2) + soft * s * np.exp(-dist / 6.))


edge_line([(25, 45), (70, 60), (118, 85), (140, 112), (165, 150), (185, 190), (203, 232), (207, 241)], -1, .16, .13)      # левый боковой клапан
edge_line([(1425, 42), (1370, 68), (1325, 90), (1300, 125), (1275, 170), (1245, 232), (1241, 241)], 1, .15, .09)
edge_line([(57, 310), (65, 278), (85, 256), (110, 244), (150, 241), (700, 241), (1250, 241), (1300, 243), (1340, 252),
           (1372, 272), (1390, 305)], -1, .17, .12)                                                          # верхний край
edge_line([(40, 1051), (66, 972), (270, 620), (473, 269), (490, 256), (525, 250), (900, 250), (950, 254), (985, 269),
           (1186, 620), (1386, 966), (1399, 990)], -1, .15, .08)                                             # косые швы
# след листа: 4,5 мм под сгибом
pxmm = 1407 / 146; fold = 33 + (xx / 1400) * 8
edge = fold + 4.6 * pxmm + nd.gaussian_filter1d(rng.normal(size=sub.shape[1]), 60)[None] * 8
left = np.interp(yy, [30, 85, 130, 235], [20, 110, 150, 205]); right = np.interp(yy, [30, 85, 130, 235], [1410, 1330, 1300, 1245])
inside = nd.gaussian_filter(((xx > left + 4) & (xx < right - 4) & (yy > fold + 4) & (yy < 232)).astype(float), 2)
d = yy - edge
amp = np.clip(1 + .35 * (lambda v: v / v.std())(nd.gaussian_filter1d(rng.normal(size=sub.shape[1]), 45))[None], .35, 1.7)
dent = amp * (-15 * np.exp(-(d / 2.2) ** 2) + 7 * np.exp(-((d - 5) / 3.) ** 2) - 4 * np.exp(-((d + 6) / 7.) ** 2))
blot = nd.gaussian_filter(rng.normal(size=sub.shape), 14); blot /= blot.std()
dirt = np.where(d < 0, 1, np.exp(-np.clip(d, 0, None) / 2.)) * (8 + 2.2 * blot)
delta = (dent - dirt) * inside
f = np.clip((new * (1 - sh) + delta) / np.maximum(sub, 1), 0, 1.2)
reg = b[oy:1960, ox:1610] * f[..., None]
reg[..., 2] -= (dirt * inside * .25)                         # залапано — чуть теплее
b[oy:1960, ox:1610] = reg
Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(out + '/env46_back.png')
