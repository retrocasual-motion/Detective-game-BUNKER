"""Снимки Дэна 24-03 и 24-04: на лист у тела кладётся принятый бланк HX-MED-03 (ART-163) вместо прежней таблицы из девяти строк.
python -X utf8 form_hx.py <папка media> <папка выхода>
Меняются только пиксели внутри листа: чистый лист берётся из исходной вырезки NB3 (место — по совпадению деталей), печать и рука — с hx/final/r26-5.png."""
import json, os, sys
import cv2, numpy as np
M, OUT = sys.argv[1:3]; CF = os.path.join(M, 'case_frames'); os.makedirs(OUT, exist_ok=True)
f = cv2.imread(os.path.join(M, 'probes/doc_aging/hx/final/r26-5.png'), -1).astype(np.float32); FH, FW = f.shape[:2]
pap = np.median(f[FH * 7 // 10:FH * 9 // 10, FW // 3:FW * 2 // 3, :3].reshape(-1, 3), 0)
a = f[..., 3:] / 255; flat = np.clip(f[..., :3] / pap, 0, 1.0) * a + np.float32([58, 64, 70]) / 255 * (1 - a); flat[f[..., 3] < 8] = np.float32([58, 64, 70]) / 255
g_ = flat.mean(2); lt = cv2.resize(cv2.dilate(cv2.resize(g_, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), np.ones((23, 23), np.uint8)), (FW, FH)); lt = cv2.GaussianBlur(lt, (0, 0), 30)
flat = flat / np.maximum(lt, .5)[..., None]; s0 = int(FW * .24); c0 = flat[FH - s0:, :s0]; c0[:] = 1 - (1 - c0) * .45                              # износ бумаги со снимка почти не виден, замятый угол — слабо
flat[-60:, :60] = 1                                                                # сбитый кончик угла на снимке не виден
# записи и номер на снимке не читаются (L905): штрихи руки перемешаны мелким искажением, но остаются резкими; печать — как есть
C = json.load(open(os.path.join(M, 'probes/doc_aging/hx/form.json'))); MM = FW / 210; vx = C['date'][0] + 60 * MM; zone = np.zeros((FH, FW), np.uint8)
zone[int(C['no'][1] - 9 * MM):int(C['no'][1] + 3 * MM), int(C['no'][0] - MM):int(C['no'][0] + 30 * MM)] = 1; zone[int(C['date'][1]):int(C['ck1'][1] - 2 * MM), int(vx):] = 1; zone[int(C['sg'][1]):int(C['sg'][1] + 30 * MM), int(vx):] = 1
jx, jy = (cv2.GaussianBlur(np.random.default_rng(i).normal(0, 1, (FH, FW)).astype(np.float32), (0, 0), 10) for i in (9, 10)); yy, xx = np.mgrid[:FH, :FW].astype(np.float32)
only = np.where((np.clip(flat[..., 0] - flat[..., 1], 0, 1) > .05)[..., None] & (zone > 0)[..., None], flat, 1).astype(np.float32); prn = np.where(only < 1, 1, flat)  # рука отдельно от линеек
sm = cv2.remap(only, xx + jx / jx.std() * 15, yy + jy / jy.std() * 11, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); sm = cv2.GaussianBlur(sm, (0, 0), 3)
flat = np.where(zone[..., None] > 0, prn * sm, flat).astype(np.float32)
for k, n, q in (('24-03', 'N3-76_sep3', [(1540, 1029), (1833, 1273), (1415, 1588), (1122, 1344)]), ('24-04', 'N3-77_sep4', [(789, 606), (605, 387), (1185, 226), (1394, 479)])):
    im = cv2.imread(os.path.join(CF, 'FINAL/24', k + '.png')); b = cv2.imread(os.path.join(CF, 'nb3', n + '.jpg')); h, w = im.shape[:2]
    s = cv2.SIFT_create(12000); ka, da = s.detectAndCompute(cv2.cvtColor(cv2.resize(im, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA), 6), None); kb, db = s.detectAndCompute(cv2.cvtColor(b, 6), None)
    m = [x for x, y in cv2.BFMatcher().knnMatch(db, da, k=2) if x.distance < .75 * y.distance]
    A, _ = cv2.estimateAffinePartial2D(np.float32([kb[x.queryIdx].pt for x in m]), np.float32([ka[x.trainIdx].pt for x in m]) / .6, method=cv2.RANSAC, ransacReprojThreshold=3)
    p = cv2.transform(np.float32([q]), A)[0]; x0, y0 = np.int32(p.min(0) - 60); x1, y1 = np.int32(p.max(0) + 60); Z = 4; sz = ((x1 - x0) * Z, (y1 - y0) * Z)   # счёт в 4 раза крупнее, потом уменьшение — без ступенек
    T = np.float32([[Z, 0, -x0 * Z], [0, Z, -y0 * Z], [0, 0, 1]]); down = lambda i: cv2.resize(i, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    bz = cv2.warpAffine(b, (T @ np.vstack([A, [0, 0, 1]]))[:2], sz, flags=cv2.INTER_CUBIC).astype(np.float32)
    hs = cv2.cvtColor(np.clip(bz, 0, 255).astype(np.uint8), 40); wh = ((hs[..., 1] < 40) & (hs[..., 2] > 150)).astype(np.uint8)
    pz = (p - [x0, y0]) * Z; seed = np.zeros_like(wh); cv2.fillPoly(seed, [np.int32(pz)], 1)
    wh = cv2.morphologyEx(wh, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); _, lb = cv2.connectedComponents(wh); sh = (lb == np.bincount(lb[(seed > 0) & (wh > 0)]).argmax()).astype(np.uint8)
    core = cv2.erode(sh, np.ones((3, 3), np.uint8), iterations=7).astype(np.float32); core = down(cv2.GaussianBlur(core, (0, 0), 4))                             # кромку листа оставляем прежнюю
    G = cv2.getPerspectiveTransform(np.float32([[0, 0], [FW, 0], [FW, FH], [0, FH]]), np.float32(pz)); pre = max(1., FW / (np.linalg.norm(pz[1] - pz[0])) * .5)
    ink = cv2.warpPerspective(cv2.GaussianBlur(flat, (0, 0), pre), G, sz, flags=cv2.INTER_LINEAR, borderValue=(1, 1, 1)); ink = down(ink); ink = cv2.GaussianBlur(ink, (0, 0), .45)
    ink = np.clip(ink + .22 * (ink - cv2.GaussianBlur(ink, (0, 0), 1.2)), 0, 1.02)                                                                               # резкость мыльницы
    old = im[y0:y1, x0:x1].astype(np.float32); bd = down(bz); q_ = (core > .98); lo = (old.mean(2) > np.percentile(old[q_].mean(1), 55)) & q_                     # чистые места старого листа
    W = lo.astype(np.float32); g = np.stack([cv2.GaussianBlur(old[..., c] * W, (0, 0), 16) / np.maximum(cv2.GaussianBlur(bd[..., c] * W, (0, 0), 16), 1e-3) for c in range(3)], 2)
    g0 = np.array([np.median(old[lo][:, c] / bd[lo][:, c]) for c in range(3)]); g = np.where(cv2.GaussianBlur(W, (0, 0), 16)[..., None] > .05, g, g0)
    gr = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, old.shape[:2]).astype(np.float32), (0, 0), .7) * 2.2
    new = bd * g * ink + gr[..., None]; res = old * (1 - core[..., None]) + new * core[..., None]
    o = im.copy(); o[y0:y1, x0:x1] = np.clip(res + .5, 0, 255).astype(np.uint8); cv2.imwrite(os.path.join(OUT, k + '_hx.png'), o)
    d = np.abs(o.astype(int) - im).max(2) > 0; yy, xx = np.nonzero(d); print(k, 'совпадений', len(m), 'лист px', p.round().tolist(), 'изменено', [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())], 'свет', g0.round(3).tolist())
    cv2.imwrite(os.path.join(OUT, k + '_z.jpg'), cv2.resize(np.hstack([im[y0:y1, x0:x1], o[y0:y1, x0:x1]]), None, fx=2.5, fy=2.5, interpolation=cv2.INTER_CUBIC), [1, 95])
