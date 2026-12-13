"""Лист 20: распечатка вызовов узла связи (матричный принтер бюро, A-317). Бумага — NB3 (W20-2), печать — наша, бумажка Коннора — NB3 (W20-3 + рука HW-C3).

  python sheet20_final.py <медиа/probes/doc_aging>   (строки — из вёрстки layouts/20_node_formats.html, #A1 pre)

Пишет 20/w20_sheet.png (без бумажки), 20/w20_note.png (с бумажкой) — RGBA, 18,2 px/мм.
Принятый вид (автор 13.12 — с бумажкой) — 20/final/r20.png, _height, _normal, _lit, .json: вещь для 3D-стола.
Отпечатки пальцев из кадра NB3 убраны: рисунок линий — ложная улика (P-1). Отверстия — опора печати: точка ставится
по сетке отверстий, поэтому строки идут вместе с листом, а не поверх него."""
import os, re, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pin_font import dots  # noqa: E402
D = sys.argv[1]; P = lambda *a: os.path.join(D, *a)
rng = np.random.default_rng(20); blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
im8 = cv2.imread(P('20', 'nb3_W20-2.jpg')); H, W = im8.shape[:2]

# 1. отпечатки: заплатка того же поля двумя отверстиями выше (шаг 12,7 мм — отверстия и перфорация совпадают)
def heal(img, x0, y0, x1, y1, dy, dxa, dxb):             # dxa → dxb: наклон пунктира сверху вниз по заплатке
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); xx = xx + dxa + (dxb - dxa) * (yy - y0) / (y1 - y0)
    src = cv2.remap(img, xx, yy + dy, cv2.INTER_CUBIC); m = np.zeros(src.shape[:2], np.uint8)
    cv2.rectangle(m, (6, 6), (m.shape[1] - 7, m.shape[0] - 7), 255, -1)
    return cv2.seamlessClone(src, img, m, ((x0 + x1) // 2, (y0 + y1) // 2), cv2.NORMAL_CLONE)
for b in ((4380, 1220, 4676, 1540, -468, 3, 1), (4380, 1690, 4676, 1960, -468, 2, -6)): im8 = heal(im8, *b)
im = im8.astype(np.float32) / 255
mean = np.median(im[600:2600:7, 800:4200:7].reshape(-1, 3), 0); im = np.clip(im * np.array([.955, .985, 1.0]) * mean[2] / mean, 0, 1).astype(np.float32)  # розоватый оттенок → дешёвая белая
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)

# 2. контур: лист светлее стола; отверстия и щель надрыва остаются дырами
out0 = (cv2.dilate((blur(g, 2) > .62).astype(np.uint8), np.ones((61, 61), np.uint8)) == 0).astype(np.float32)
small = lambda x: cv2.resize(x, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA)
bg0 = cv2.resize(blur(small(g * out0), 30) / np.maximum(blur(small(out0), 30), 1e-4), (W, H), interpolation=cv2.INTER_LINEAR)  # стол под листом
hard = (blur(g, 1.2) > np.maximum(bg0 + .075, .53)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(hard); hard = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(1 - hard)
holes = []
for j in range(1, n):
    if st[j, 4] < 2500: hard[lab == j] = 1              # мелкая тень складки — это бумага
    elif 60 < st[j, 2] < 110 and 60 < st[j, 3] < 110: holes.append(cen[j])
holes = np.array(holes); Lh = holes[holes[:, 0] < W / 2]; Rh = holes[holes[:, 0] > W / 2]
alpha = np.clip((blur(hard.astype(np.float32), 1.3) - .3) / .55, 0, 1)

# 3. сетка листа: мм → пиксели по столбцам отверстий
def column(h):
    h = h[np.argsort(h[:, 1])]; y0 = 138 * 2.891 + 12 * 2.891; k = np.round((h[:, 1] - 430) / 234.3)
    v = 6.35 + 12.7 * k; return np.polyfit(v, h[:, 0], 2), np.polyfit(v, h[:, 1], 2)
(lx, ly), (rx, ry) = column(Lh), column(Rh); print('отверстий', len(Lh), len(Rh), 'px/мм', (np.polyval(rx, 70) - np.polyval(lx, 70)) / 228.3)
def to_px(u, v):
    t = (u - 6.35) / 228.3
    return (1 - t) * np.polyval(lx, v) + t * np.polyval(rx, v), (1 - t) * np.polyval(ly, v) + t * np.polyval(ry, v)

# 4. удары иголок
html = open(os.path.join(HERE, '../../documents/layouts/20_node_formats.html'), encoding='utf8').read()
text = re.search(r'<div id="A1"><pre>(.*?)</pre>', html, re.S).group(1).split('\n')
PIN, COL, CPI, LF, U0, V0 = .353, .40, 2.54, 6.35, 22.0, 12.9                  # мм: иголка, колонка, 10 знаков/дюйм, шаг строки
k_line = rng.uniform(.84, 1.0, 40); d_line = np.where(np.arange(40) % 2, .07, -.05)          # лента и обратный ход головки
wear = {0: .10, 2: -.06, 6: .12}                                            # у иголок свой нажим: верхняя и нижняя слабее
tone = blur(rng.normal(0, 1, (40, 90)).astype(np.float32), 5); tone /= tone.std()
ink = np.zeros((H, W), np.float32)
for l, t in enumerate(text):
    for c, x, y in dots(t):
        for k in (0, .13):                                                  # двойной удар со сдвигом
            u = U0 + c * CPI + x * COL + k + d_line[l] + rng.normal(0, .014); v = V0 + l * LF + y * PIN + rng.normal(0, .010)
            cx, cy = to_px(u, v); f = (k_line[l] + .06 * tone[l, c] - wear.get(y, 0)) * rng.uniform(.84, 1)
            q1 = np.zeros((14, 14), np.float32); ix, iy = int(cx) - 7, int(cy) - 7
            cv2.circle(q1, (int((cx - ix) * 16), int((cy - iy) * 16)), int(2.95 * 16), float(np.clip(f, 0, 1)), -1, cv2.LINE_AA, 4)
            z = ink[iy:iy + 14, ix:ix + 14]; z[:] = 1 - (1 - z) * (1 - .80 * q1)
ink = blur(ink, .9)
hp = g - blur(g, 5); hp /= hp[1000:2000, 1000:2400].std()
ink *= np.clip(1 + .09 * hp, .45, 1.15)                 # краска ложится на ворс, в ямки не попадает
line_fold = np.abs(g - blur(g, 7)); near = np.zeros_like(g); near[:, 2600:2740] = 1
ink *= 1 - .75 * blur(near, 8) * np.clip((blur(line_fold, 1.2) - .03) / .05, 0, 1)            # на ребре сгиба стёрлась
INK = np.array([.20, .17, .18], np.float32)
put = lambda img, d, c: img * (1 - d[..., None] * (1 - c))
sheet = put(im, .93 * np.clip(ink, 0, 1), INK)

# 5. бумажка: вырезка с тенью из W20-3, уменьшена и чуть довёрнута; рука — HW-C3, верхний блок
q = cv2.imread(P('20', 'nb3_W20-3.jpg')).astype(np.float32) / 255; X0, Y0, X1, Y1 = 3240, 1620, 4560, 2760; q = q[Y0:Y1, X0:X1]
gq = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY)                                    # контур бумажки — вручную по кадру: тень под углом жёлтая
EDGE = [(127, 273), (400, 238), (750, 185), (1127, 127), (1139, 250), (1156, 430), (1166, 520), (1173, 620), (1185, 770), (1190, 815),
        (1189, 834), (1140, 861), (1093, 880), (1045, 894), (993, 907), (900, 923), (760, 947), (520, 980), (238, 1019), (190, 715), (160, 490)]
m = np.zeros(gq.shape, np.uint8); cv2.fillPoly(m, [np.array(EDGE)], 1, cv2.LINE_AA)
box = cv2.minAreaRect(np.argwhere(m)[:, ::-1].astype(np.float32)); print('бумажка', box)
far = (cv2.dilate(m, np.ones((191, 191), np.uint8)) == 0).astype(np.float32)
bg = blur(gq * far, 90) / np.maximum(blur(far, 90), 1e-2)
dist = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
ring = ((dist > 5) & (far == 0)).astype(np.float32); s0 = np.clip(gq / np.maximum(bg, .3), .35, 1)
shade = blur(s0 * ring + (1 - ring) * 0, 5) / np.maximum(blur(ring, 5), 1e-2); shade[blur(ring, 5) < .02] = 1
fade = np.clip(1.5 - dist / 62, 0, 1); shade = 1 - (1 - np.clip(shade, 0, 1)) * fade * fade * (3 - 2 * fade)
h = cv2.imread(P('hand', 'nb3_HW-C3.jpg'), 0).astype(np.float32) / 255; h = h[36:800, 130:1560]; pen = np.clip((.80 - h) / .62, 0, 1)
(cx, cy), _, _ = box; hw = 900; hs = hw / pen.shape[1]
M = cv2.getRotationMatrix2D((pen.shape[1] / 2, pen.shape[0] / 2), 3.2, hs); M[:, 2] += (cx - pen.shape[1] / 2 + 2, cy - pen.shape[0] / 2 + 34)
pen = cv2.warpAffine(pen, M, (q.shape[1], q.shape[0]), flags=cv2.INTER_AREA)
pen = np.clip(pen * 1.12, 0, 1) * np.clip(1 + .05 * rng.normal(0, 1, pen.shape), .8, 1)
q0 = q.copy(); q = put(q, .93 * pen, np.array([.13, .105, .105], np.float32))
SC, ANG, TX, TY = .78, -5.0, 3960, 2490
M = cv2.getRotationMatrix2D((cx, cy), ANG, SC); M[:, 2] += (TX - cx, TY - cy)
w = lambda x, bv: cv2.warpAffine(x, M, (W, H), flags=cv2.INTER_AREA, borderValue=bv)
ma = np.clip((blur(w(m.astype(np.float32), 0), 1.1) - .35) / .45, 0, 1)[..., None]
core = cv2.erode(m, np.ones((7, 7), np.uint8)); kk = blur(core.astype(np.float32), 6); fill = blur(q * core[..., None], 6) / np.maximum(kk, 1e-3)[..., None]
q = np.where((core > 0)[..., None], q, np.where((kk > .02)[..., None], fill, q))              # край без серой каймы стола
note = (sheet * blur(w(shade, 1), 1)[..., None]) * (1 - ma) + w(q, (0, 0, 0)) * ma
# 6. срез
ys, xs = np.nonzero(hard); y0, y1, x0, x1 = ys.min() - 40, ys.max() + 40, xs.min() - 20, xs.max() + 20
for name, c in (('w20_sheet', sheet), ('w20_note', note)):
    cv2.imwrite(P('20', name + '.png'), (np.dstack([np.clip(c, 0, 1), alpha])[y0:y1, x0:x1] * 255 + .5).astype(np.uint8))
# 7. вещь для стола: рельеф с чистой бумаги (без печати и руки) — волна, сгиб, край бумажки; слабый, как у листов 19 и 37
import json
from assemble import normal_map  # noqa: E402
OUT = P('20', 'final'); os.makedirs(OUT, exist_ok=True); S = 18.24 / 7.05; RELIEF = 1.8 * S
inside = hard.astype(np.float32); core = blur(cv2.erode(hard, np.ones((15, 15), np.uint8)).astype(np.float32), 10)
def band(x, k, a, b, dead):
    small_ = lambda z: cv2.resize(z, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    loc = lambda s_: blur(small_(x * k), s_ / 4) / np.maximum(blur(small_(k), s_ / 4), 1e-3)
    h_ = blur(cv2.resize(loc(a) - loc(b), (W, H), interpolation=cv2.INTER_CUBIC), 5)      # без ступенек увеличения
    return np.clip(h_ / np.percentile(np.abs(h_[dead]), 99.7), -1, 1)
hn = band(g, inside, 22, 200, cv2.erode(hard, np.ones((61, 61), np.uint8)) > 0) * .9 * core
ms = ma[..., 0]; flat = 1 - blur(np.clip(cv2.dilate(ms, np.ones((5, 5), np.uint8)), 0, 1), 6)
hn = hn * flat + .25 * blur(ms, 2.5)                                        # бумажка лежит сверху ровной ступенькой
hn += np.clip((g - blur(g, 3)) / .012, -2, 2) * .0012 * inside * (1 - ms)
nrm = normal_map(hn, RELIEF); L = np.array([-.55, -.55, .63], np.float32); L /= np.linalg.norm(L); lit = np.clip(nrm @ L, 0, 1) / L[2]
u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8); cut = lambda x: x[y0:y1, x0:x1]; wr = lambda n_, x: cv2.imwrite(os.path.join(OUT, n_), x)
wr('r20.png', np.dstack([u8(cut(note)), u8(cut(alpha))])); wr('r20_lit.png', np.dstack([u8(cut(note * lit[..., None])), u8(cut(alpha))]))
wr('r20_height.png', (np.clip(.5 + cut(hn) * .5, 0, 1) * 65535).astype(np.uint16)); wr('r20_normal.png', cv2.cvtColor(u8(cut(nrm) * .5 + .5), cv2.COLOR_RGB2BGR))
meta = {'size': [int(x1 - x0), int(y1 - y0)], 'px_per_mm': 18.24, 'relief': round(RELIEF, 2), 'holes': len(holes),
        'lamp_shade_std': round(float(lit[cv2.erode(hard, np.ones((61, 61), np.uint8)) > 0].std()), 3)}
json.dump(meta, open(os.path.join(OUT, 'r20.json'), 'w'), indent=1); print(meta)
