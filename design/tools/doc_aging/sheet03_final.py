"""Лист 03: чистая бумага NB3 (кадры W30-4 и W30-1, свои повороты) + наша вёрстка по слоям → вещь для стола, 13 px/мм.

  python -X utf8 sheet03_make.py <media>/probes/doc_aging ../../documents/layouts/03_suspension.html
  node render.js <вёрстка> <media>/probes/doc_aging/03/r03 1 3.4383
  python -X utf8 sheet03_final.py <media>/probes/doc_aging     → 03/final/r03.png, _height, _normal, _lit, .json

Бумага и её свет — как у протоколов (wear_add.sheet, ART-157). Отверстия — punch_holes.py (ART-155).
"""
import json, os, subprocess, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wear_add as wa  # noqa: E402
from assemble import normal_map  # noqa: E402
wa.D = sys.argv[1]; D = os.path.join(sys.argv[1], '03'); OUT = os.path.join(D, 'final'); os.makedirs(OUT, exist_ok=True)
PPM, W, H, RELIEF = 13.0, 2730, 3861, 6.0
blur = wa.blur; u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
a, b = wa.turn(wa.sheet('4', W, H), 'v'), wa.turn(wa.sheet('1', W, H), 'h')
g = a ** wa.A * b ** wa.B; lo = blur(g, 30); paper = np.clip(g / lo * lo ** wa.WAVE, .6, 1.06)[..., None] * wa.TONE
# край: чуть неровный, без каймы
rng = np.random.default_rng(3)
def edge(n):
    v = cv2.GaussianBlur(rng.normal(size=(n, 1)).astype(np.float32), (1, 1801), 300, borderType=cv2.BORDER_REFLECT)[:, 0]
    w = cv2.GaussianBlur(rng.normal(size=(n, 1)).astype(np.float32), (1, 61), 9, borderType=cv2.BORDER_REFLECT)[:, 0]
    return 4 + v / v.std() * .7 + w / w.std() * .07
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cl = lambda x: np.clip(x, 0, 1)
alpha = cl(xx - edge(H)[:, None]) * cl(W - 1 - xx - edge(H)[:, None]) * cl(yy - edge(W)[None]) * cl(H - 1 - yy - edge(W)[None])
# слои: краска и удар литер ложатся на ворс, строки чуть идут за волной
lay = lambda n: 1 - cv2.resize(cv2.imread(os.path.join(D, f'r03_{n}.png')), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
hp = g - blur(g, 4); hp /= max(hp[600:3000, 400:2300].std(), 1e-5); rough = np.clip(1 + .07 * hp, .6, 1.2)[..., None]
wav = blur(lo, 60) - 1; fol = lambda x: cv2.remap(x, xx, yy + np.clip(wav * 40, -3, 3), cv2.INTER_LINEAR)
pr, ty, pen, stm = fol(lay('print')) * .95, fol(lay('type')) * rough, fol(lay('connor')) * rough, fol(lay('stamp')) * np.clip(rough, .6, 1.1)
img = paper
for x in (pr, ty, pen, stm): img = img * (1 - np.clip(x, 0, 1))
# рельеф: заломы и волна бумаги, удар литер, нажим ручки; штамп рельефа не даёт
mid = blur(g, 1.2) - blur(g, 9); h = .5 + np.clip(mid / .05, -1.5, 1.5) * .028 + np.clip(blur(lo, 8) - 1, -.1, .1) * .22
h += np.clip((g - blur(g, 2.5)) / .012, -2, 2) * .0006 - blur(ty.max(2), 1.0) * .008 - blur(pen.max(2), 1.0) * .006
nrm = normal_map(h, RELIEF); Lt = np.float32([-.55, -.55, .63]); Lt /= np.linalg.norm(Lt); lit = np.clip(nrm @ Lt, 0, 1) / Lt[2]
tmp = os.path.join(OUT, '_t'); cv2.imwrite(tmp + '.png', u8(img)); cv2.imwrite(tmp + '_height.png', (cl(h) * 65535).astype(np.uint16))
subprocess.run([sys.executable, '-X', 'utf8', os.path.join(HERE, 'punch_holes.py'), tmp + '.png', os.path.join(OUT, 'r03.png'), '--seed', '3', '--relief', str(RELIEF)], check=True)
f = os.path.join(OUT, 'r03.png'); fin = cv2.imread(f, cv2.IMREAD_UNCHANGED); fin[..., 3] = u8(fin[..., 3] / 255 * alpha); cv2.imwrite(f, fin)
cv2.imwrite(os.path.join(OUT, 'r03_lit.png'), np.dstack([u8(fin[..., :3] / 255 * lit[..., None]), fin[..., 3]]))
for x in ('_t.png', '_t_height.png', 'r03_on_desk.jpg'):
    if os.path.exists(os.path.join(OUT, x)): os.remove(os.path.join(OUT, x))
want = cv2.dilate(((pr + ty + pen + stm).max(2) > .12).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
gray = cv2.cvtColor(u8(img), cv2.COLOR_BGR2GRAY); free = ~want & (alpha > .5)
meta = {'size': [W, H], 'px_per_mm': PPM, 'relief': RELIEF, 'paper': ['W30-4 v', 'W30-1 h'], 'extra_ink_px': int(((gray < 130) & free).sum()),
        'paper_tone': float(np.median(gray[free])), 'paper_std': round(float(gray[free].std()), 2)}
json.dump(meta, open(os.path.join(OUT, 'r03.json'), 'w'), indent=1); print(meta)
