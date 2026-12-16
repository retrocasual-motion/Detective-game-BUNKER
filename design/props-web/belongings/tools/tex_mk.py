# Вещи Сато и Уолш: карты всех сторон из принятых снимков. python tex_mk.py <probes> <куда>
import sys, cv2, numpy as np
P, O = sys.argv[1:3]; rd = lambda f: cv2.imdecode(np.fromfile(P + '/' + f, np.uint8), 1)
def sv(n, i, h, q=88):
    i = cv2.resize(i, (max(2, round(i.shape[1] * h / i.shape[0])), h), interpolation=cv2.INTER_AREA if h < i.shape[0] else cv2.INTER_CUBIC); b = cv2.imencode('.webp', i, [cv2.IMWRITE_WEBP_QUALITY, q])[1]; b.tofile(f'{O}/td_{n}.webp'); print(n, i.shape[:2], len(b) // 1024, 'КБ')
def flat(i, q, w, h): return cv2.warpPerspective(i, cv2.getPerspectiveTransform(np.float32(q), np.float32([[0, 0], [w, 0], [w, h], [0, h]])), (w, h), flags=cv2.INTER_AREA)
gr = lambda a: np.dstack([a @ np.float32([.114, .587, .299])] * 3).clip(0, 255).astype(np.uint8)   # чёрное — без цветного шума
rect = lambda i, x, y, X, Y: i[round(y):round(Y), round(x):round(X)]
def mask(i, polys, soft=1.2):   # вырезка по контуру: за краем — тот же цвет, чтобы не было каймы
    m = np.zeros(i.shape[:2], np.uint8)
    for p in polys: cv2.fillPoly(m, [np.int32(np.round(np.float32(p) * 16))], 255, cv2.LINE_AA, 4)
    f = cv2.inpaint(i, ((cv2.dilate(m, np.ones((13, 13))) > 0) & (cv2.erode(m, np.ones((5, 5))) < 255)).astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA); k = cv2.GaussianBlur(m, (0, 0), soft); return np.dstack([np.where(m[..., None] > 250, i, f), k])
# ---- блокнот: обложка без наклейки (решение автора 16.12) и без резинки; резинка с узлом — отдельной полосой
c2, c1 = rd('belongings/41/NB_CV2.jpg'), rd('belongings/41/NB_CV1.jpg'); k = 2.01; B = [78 * k, 103.5 * k, 734 * k, 1147.5 * k]
a = rect(c2, *B).astype(np.float32); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w] / np.float32(w); z = np.clip(1.25 - np.hypot((xx - .42) / .40, (yy - .74) / .50), 0, 1)[..., None] ** .6; lo = cv2.GaussianBlur(a, (0, 0), 5); hi = a - lo; a = lo * (1 - .10 * z) + np.where(hi > 0, hi * (1 - .25 * z), hi * (1 - .15 * z)); g = a @ np.float32([.114, .587, .299]); w = np.clip((cv2.GaussianBlur(g, (0, 0), 3) - 45) / 45, 0, 1)[..., None]; a = np.dstack([g * .98, g * .99, g]) * (1 - w) + a * w; sv('nb_f', np.clip(a * 1.0 + 1.5 * (1 - w), 0, 255).astype(np.uint8), 1800, 94)   # чёрная кожа — без цветных пятен сжатия
q = 812 / 750; X0, Y0, X1, Y1 = 62 * q, 806 * q, 688 * q, 916 * q; b = gr(rect(c1, X0 * k, Y0 * k, X1 * k, Y1 * k)); pol = lambda *p: [((x * q - X0) * k, (y * q - Y0) * k) for x, y in p]
sv('nb_el', mask(b, [pol((64, 872), (530, 872), (548, 874), (684, 872), (684, 908), (560, 909), (64, 908)), pol((534, 884), (548, 869), (606, 824), (622, 813), (634, 818), (649, 842), (642, 853), (580, 886), (570, 899), (548, 903), (534, 897))]), 237, 92)
s2 = rd('belongings/41/SV_NB-S2.jpg'); kk = 2720 / 900; r = lambda *v: rect(s2, *[q * kk for q in v])
bk = r(124.5, 71.5, 354.5, 435); sv('nb_b', bk, 1100); sv('nb_sp', cv2.rotate(r(545, 157, 775, 197), cv2.ROTATE_90_CLOCKWISE), 800)
pg = r(437, 90, 464, 352); sv('nb_pg', pg, 900); band = r(380 - 250, 366.5, 160, 376); sv('nb_bd', gr(band), 40, 92)
# ---- страницы: один и тот же лист, 14 снимков; у настоящего блокнота строк на три больше — вставка трёх пустых строк ниже записей, по шагу сетки
R = 'doc_aging/41/final/'; W, H0 = 1000, 1372; Q = [(228, 276), (2046, 274), (2048, 2764), (240, 2768)]
def page(i): return flat(rd(R + f'p{i:02d}.jpg'), Q, W, H0)
ref = cv2.cvtColor(page(5), cv2.COLOR_BGR2GRAY).astype(np.float32).mean(1); ref -= cv2.GaussianBlur(ref[:, None], (1, 61), 0)[:, 0]
per = max(np.arange(54, 62, .05), key=lambda p: sum(np.interp(np.arange(600, 1200) + p * n, np.arange(H0), ref) @ ref[600:1200] for n in (1, 2))); n3 = round(per * 3); print('шаг сетки', per)
def grow(p): y = 1216; f = 14; a, b = p[:y], p[y - n3:]; t = np.linspace(0, 1, f)[:, None, None]; s = (p[y:y + f] * (1 - t) + p[y - n3:y - n3 + f] * t).astype(np.uint8); return np.vstack([a, s, b[f:]])
for i in range(1, 15): sv(f'p{i:02d}', grow(page(i)), 1545, 82)
e = page(5); m = round(per * 8); o = round(per * 6); lf = lambda q: cv2.GaussianBlur(q.astype(np.float32), (0, 0), 60); n = e[o:o + m].astype(np.float32) - lf(e)[o:o + m] + lf(np.vstack([e[m:2 * m][::-1], e[m:]]))[:m]; w = np.clip((np.arange(m)[:, None, None] - m + 40) / 40, 0, 1); e[:m] = np.clip(n * (1 - w) + e[:m] * w, 0, 255); sv('p15', grow(e), 1545, 82)
# ---- конверт: оборот без клапана — со снимка открытого, клапан снаружи и изнутри, кружки — отдельно, шнурок — кодом
i = rd('doc_aging/46/final_front.png'); x, y, X1, Y1 = 265, 308, 3331, 2537; dx, dy = X1 - x, Y1 - y; sv('env_d', rect(i, x + dx * .010, y + dy * .006, X1 - dx * .006, Y1 - dy * .062), 1200, 78)
op = rd('doc_aging/46/final_open.png'); t = op.shape[1] / 1558; sv('env_o', flat(op, [(226 * t, 378 * t), (1192 * t, 380 * t), (1193 * t, 1018 * t), (228 * t, 1016 * t)], 1800, 1200), 1200, 78)
pi = [(246, 377), (236, 352), (250, 268), (310, 203), (1103, 203), (1164, 268), (1181, 352), (1172, 377)]; c = rect(op, 224 * t, 196 * t, 1194 * t, 378 * t); sv('env_i', mask(c, [[((px - 224) * t, (py - 196) * t) for px, py in pi]]), 340, 92)
cl = rd('belongings/46/EV_NS.jpg'); t = cl.shape[1] / 1080; po = [(36, 100), (990, 103), (987, 190), (978, 206), (925, 256), (780, 267), (640, 273), (600, 279), (530, 283), (470, 277), (130, 268), (72, 203), (60, 150), (50, 118)]; c = rect(cl, 36 * t, 102 * t, 989 * t, 286 * t); sv('env_c', mask(c, [[((px - 36) * t, (py - 102) * t) for px, py in po]]), 420, 92)
for n, (cx, cy) in dict(d1=(518.5, 194), d2=(518.5, 382)).items():
    c = rect(cl, (cx - 60) * t, (cy - 60) * t, (cx + 60) * t, (cy + 60) * t); A = np.linspace(0, 2 * np.pi, 90, endpoint=False); r = (51.6 + .7 * np.sin(3 * A + cy) + .5 * np.sin(7 * A)) * t; sv('env_' + n, mask(c, [np.stack([60 * t + r * np.cos(A), 60.4 * t + r * np.sin(A)], 1)]), 256, 92)
# ---- разговорник: обложка, торцы, три разворота
i = rd(R + 'rz_cover.jpg'); sv('rz_f', flat(i, [(506, 616), (2998, 592), (2984, 4426), (482, 4362)], 1000, 1500), 1500); s1 = rd('belongings/41/SV_RZ-S1.jpg'); sv('rz_b', rect(s1, 131, 266, 788, 1268), 1200)
t2 = rd('belongings/41/SV_RZ-S2.jpg'); k = 1752 / 675; r = lambda *v: rect(t2, *[q * k for q in v]); sv('rz_s', cv2.rotate(r(71, 94, 603, 131), cv2.ROTATE_90_CLOCKWISE), 1000); sv('rz_p', cv2.rotate(r(74, 325, 600, 358), cv2.ROTATE_90_CLOCKWISE), 900)
for n, o in ((34, 0), (90, 0), (92, 0)): i = rd(R + f'rz_{n:03d}.jpg'); L = [(109, 95), (498, 85), (498, 687), (119, 690)]; G = [(501, 86), (901, 83), (904, 685), (502, 687)]; sv(f'rp{n}', flat(i, np.float32(L) * 4, 1000, 1500), 1500, 84); sv(f'rp{n + 1}', flat(i, np.float32(G) * 4, 1000, 1500), 1500, 84)
