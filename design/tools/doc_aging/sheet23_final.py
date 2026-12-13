"""Лист 23: бумага NB3 (W23-1 + износ W23-3) + тиснение NB3 (S23-1) + наша вёрстка по слоям → вещь для стола, 13 px/мм.

  python -X utf8 sheet23_make.py <media>/probes/doc_aging ../../documents/layouts/23_expert_report.html
  node render.js <вёрстка> <media>/probes/doc_aging/23/r23 1 3.4383
  python -X utf8 sheet23_final.py <media>/probes/doc_aging     → 23/final/r23.png, _height, _normal, _lit, .json

Текст, рисунок и подпись — наши (буква в букву), NB3 даёт только бумагу и свет тиснения. Отверстия — punch_holes.py.
"""
import json, os, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from assemble import normal_map  # noqa: E402
D = os.path.join(sys.argv[1], '23'); OUT = os.path.join(D, 'final'); os.makedirs(OUT, exist_ok=True); P = lambda n: os.path.join(D, n)
PPM, W, H, RELIEF = 13.0, 2730, 3861, 3.3
WAVE, WORN, SEAL = .85, .8, (452, 904, 36.0, -5.0)             # сила волн листа; доля износа W23-3; печать: центр в css px, Ø мм, поворот
blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
# 1. бумага: четыре угла кадра → лист A4, контур с его лёгкой волной остаётся
raw, wrn = (cv2.imread(P(f'nb3_{n}.jpg')).astype(np.float32) / 255 for n in ('W23-1', 'W23-3')); sat = raw.min(2)
gw = lambda i: np.maximum(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), .05)        # износ — только светом и тенью: розовый тон кадра не берём
lum = gw(raw) ** (1 - WORN) * gw(wrn) ** WORN; raw = np.where(sat[..., None] > .6, lum[..., None], raw)
hard = (blur(sat, 1.5) > .68).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(hard); hard = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
c = cv2.findContours(hard, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0][0][:, 0].astype(np.float32)
q = np.float32([c[np.argmin(c @ v)] for v in ((1, 1), (-1, 1), (-1, -1), (1, -1))])   # лв, пв, пн, лн
e = 11.0; T = cv2.getPerspectiveTransform(q, np.float32([[e, e], [W - e, e], [W - e, H - e], [e, H - e]]))
pap = cv2.warpPerspective(raw, T, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
m = cv2.warpPerspective(hard.astype(np.float32), T, (W, H)) > .5
def side(M, lo_, hi_):                                # край по строкам: положение сглажено, без зазубрин порога
    a = np.argmax(M, 1).astype(np.float32); b = M.shape[1] - np.argmax(M[:, ::-1], 1).astype(np.float32)
    a[:lo_], a[hi_:] = a[lo_], a[hi_ - 1]; b[:lo_], b[hi_:] = b[lo_], b[hi_ - 1]
    f_ = lambda v: cv2.GaussianBlur(v[:, None], (1, 271), 45, borderType=cv2.BORDER_REPLICATE)
    t = np.arange(M.shape[1], dtype=np.float32)[None]
    return np.clip(t - f_(a) - 1, 0, 1) * np.clip(f_(b) - t - 1.5, 0, 1)
alpha = side(m, 40, H - 40) * side(m.T, 40, W - 40).T; m = alpha
core = cv2.erode((m > .5).astype(np.uint8), np.ones((17, 17), np.uint8), borderValue=0)
_, lb = cv2.distanceTransformWithLabels(1 - core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)      # край без каймы стола: бумага
cy, cx_ = np.nonzero(core); near = np.zeros(lb.max() + 1, np.int64); near[lb[cy, cx_]] = cy * W + cx_    # продолжена от ближайшей точки листа
pap = pap.reshape(-1, 3)[near[lb]]
g = cv2.cvtColor(pap, cv2.COLOR_BGR2GRAY); lo = np.maximum(blur(g, 45), .3); med = np.median(g)
tone = np.float32([.893, .920, .934])                 # белая, но полежавшая: чуть тёплая, без желтизны
paper = (g / lo * (lo / med) ** WAVE)[..., None] * tone
# 2. слои вёрстки; у машинки и ручки краска ложится на ворс
lay = lambda n: 1 - cv2.resize(cv2.imread(P(f'r23_{n}.png')), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
hp = g - blur(g, 4); hp /= max(hp[600:3000, 400:2300].std(), 1e-5); rough = np.clip(1 + .07 * hp, .6, 1.2)[..., None]
pr, ty, pen = lay('print') * .95, lay('type'), lay('newman')
wav = (blur(lo, 60) / med - 1); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)          # строки чуть идут за волной листа
fol = lambda x: cv2.remap(x, xx, yy + np.clip(wav * 40, -3, 3), cv2.INTER_LINEAR)
pr, ty, pen = fol(pr), fol(ty) * rough, fol(pen) * rough
img = paper * (1 - pr) * (1 - np.clip(ty, 0, 1)) * (1 - np.clip(pen, 0, 1))
# 3. тиснение: свет — из кадра NB3 (отношение к ровной бумаге), высота — с чертежа печати
s = cv2.imread(P('nb3_S23-1.jpg'), 0).astype(np.float32) / 255; rel = s / np.maximum(blur(s, 70), .2)
art = 1 - cv2.resize(cv2.imread(P('seal_art.png'), 0), (2048, 2048), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
cx, cy, dia, ang = SEAL; f = dia * PPM / (1342 / 1600 * 2048)
A = cv2.getRotationMatrix2D((1024, 1024), ang, f); A[:, 2] += (cx * W / 794 - 1024, cy * H / 1123 - 1024)
r = np.hypot(*np.mgrid[-1024:1024, -1024:1024]); fade = np.clip((930 - r) / 50, 0, 1).astype(np.float32)
put = lambda x, sg: cv2.warpAffine(blur(x * fade, sg), A, (W, H), flags=cv2.INTER_LINEAR)
emb = put(rel - 1, .42 / f)
img *= (1 + 1.3 * emb)[..., None]
raised = put(art, 1.1 / f)
# 4. рельеф: волна и уголок из бумаги, удары литер, нажим ручки, тиснение
band = lo / med - blur(lo / med, 260); hn = blur(band, 12) / np.percentile(np.abs(band[core > 0]), 99.7) * .55
hn = np.clip(hn, -1, 1)                                # бумага за кромкой уже продолжена, к нулю не гасить: иначе каёмка
mid = blur(g, 1.6) - blur(g, 14); hn += np.clip(mid / .05, -1.5, 1.5) * .05     # заломы
hn += np.clip((g - blur(g, 2.5)) / .012, -2, 2) * .0012
hn -= blur(ty.max(2), 1.0) * .030 + blur(pen.max(2), 1.0) * .022
hn += blur(raised, 1.0) * .085
nrm = normal_map(hn, RELIEF); Lt = np.float32([-.55, -.55, .63]); Lt /= np.linalg.norm(Lt); lit = np.clip(nrm @ Lt, 0, 1) / Lt[2]
u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8); tmp = os.path.join(OUT, '_t')
cv2.imwrite(tmp + '.png', u8(img)); cv2.imwrite(tmp + '_height.png', (np.clip(.5 + hn * .5, 0, 1) * 65535).astype(np.uint16))
# 5. отверстия дырокола (ART-155)
subprocess.run([sys.executable, '-X', 'utf8', os.path.join(HERE, 'punch_holes.py'), tmp + '.png', os.path.join(OUT, 'r23.png'), '--seed', '23',
                '--relief', str(RELIEF)], check=True)
fin = cv2.imread(os.path.join(OUT, 'r23.png'), cv2.IMREAD_UNCHANGED); fin[..., 3] = u8(fin[..., 3] / 255 * alpha); cv2.imwrite(os.path.join(OUT, 'r23.png'), fin)
cv2.imwrite(os.path.join(OUT, 'r23_lit.png'), np.dstack([u8(fin[..., :3] / 255 * lit[..., None]), fin[..., 3]]))
for x in ('_t.png', '_t_height.png', 'r23_on_desk.jpg'): os.remove(os.path.join(OUT, x))
# 6. проверка: чернила только там, где вёрстка
want = cv2.dilate(((pr + ty + pen).max(2) > .12).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
extra = int(((cv2.cvtColor(u8(img), cv2.COLOR_BGR2GRAY) < 130) & ~want & (alpha > .5)).sum())
meta = {'size': [W, H], 'px_per_mm': PPM, 'relief': RELIEF, 'seal_css_mm_deg': SEAL, 'wave': WAVE, 'worn': WORN, 'extra_ink_px': extra,
        'lamp_shade_std': round(float(lit[core > 0].std()), 3)}
json.dump(meta, open(os.path.join(OUT, 'r23.json'), 'w'), indent=1); print(meta)
