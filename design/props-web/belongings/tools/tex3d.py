# Карты и контуры для трёх живых вещей Дэна: python tex3d.py <папка 45> <готовые tex> <куда>
# Исходники: 3d/TD-S1 (отвёртка с 4 сторон), 3d/TD-C1 (часы по частям), 3d/TD-W1 (торцы бумажника), tex — лицо, оборот и разворот бумажника.
import sys, os, json, numpy as np, cv2
D, T, O = sys.argv[1:4]; os.makedirs(O, exist_ok=True); G = {}
rd = lambda f: cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_UNCHANGED)
def wr(n, a, q=84): cv2.imencode('.webp', np.clip(a, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q])[1].tofile(f'{O}/{n}.webp')
def bg_mask(a, th=14):  # вещь на белом: True там, где вещь
    d = 255 - a[..., :3].min(2).astype(int); m = (d > th).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3))); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9)))
    n, l, s, _ = cv2.connectedComponentsWithStats(m); k = np.zeros_like(m)
    for i in range(1, n):
        if s[i, 4] > 3000: k[l == i] = 1
    c, _ = cv2.findContours(k, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(k, c, -1, 1, -1); return k.astype(bool)
def spread(a, m, er=3):  # фон залить цветом ближайшей точки вещи: на швах не будет белой каймы
    m = cv2.erode(m.astype(np.uint8), np.ones((er, er))).astype(np.uint8); _, l = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    idx = np.zeros(l.max() + 1, int); ys, xs = np.where(m > 0); idx[l[ys, xs]] = ys * a.shape[1] + xs; return a.reshape(-1, a.shape[2])[idx[l]].reshape(a.shape)
def normal(a, k, s1=1.0, s2=9.0):  # рельеф из светлоты: только мелкое, крупные тени фото не берём
    g = cv2.cvtColor(a[..., :3].astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); h = cv2.GaussianBlur(g, (0, 0), s1) - cv2.GaussianBlur(g, (0, 0), s2)
    h = np.clip(h, -26, 26); h = cv2.resize(h, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA); dx = cv2.Sobel(h, cv2.CV_32F, 1, 0) * k; dy = cv2.Sobel(h, cv2.CV_32F, 0, 1) * k
    n = np.dstack([np.ones_like(h), dy, -dx]); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * 127.5 + 127.5   # BGR: z, y, x
# ---------- отвёртка: четыре вида -> развёртка вокруг оси и два профиля
a = rd(f'{D}/3d/TD-S1_views.jpg')[..., :3].astype(np.float32); m = bg_mask(a); n, l, s, c = cv2.connectedComponentsWithStats(m.astype(np.uint8)); bs = sorted([s[i] for i in range(1, n) if s[i, 4] > 20000], key=lambda b: b[0]); assert len(bs) == 4, len(bs)
y0 = min(b[1] for b in bs); y1 = max(b[1] + b[3] for b in bs); Hh = y1 - y0; a2 = spread(a, m, 5); prof = []; cx = []
for b in bs:
    sub = m[y0:y1, b[0] - 4:b[0] + b[2] + 4]; w = sub.sum(1).astype(float); left = sub.argmax(1) + b[0] - 4; hb = slice(int(Hh * .6), int(Hh * .95)); cx.append(float(np.median((left + w / 2)[hb]))); prof.append(w / 2)
A = (prof[0] + prof[2]) / 2; B = (prof[1] + prof[3]) / 2; K = np.ones(5) / 5; A = np.convolve(np.pad(A, 2, 'edge'), K, 'valid'); B = np.convolve(np.pad(B, 2, 'edge'), K, 'valid')
A[:14] = A[15]; B[:8] = B[9]; TW, TH = 768, 1440; th = (np.arange(TW) + .5) / TW * 2 * np.pi - np.pi; v = (np.arange(TH) + .5) / TH * Hh; Av = np.interp(v, np.arange(Hh), A); Bv = np.interp(v, np.arange(Hh), B); out = np.zeros((TH, TW, 3), np.float32); ws = np.zeros((TH, TW, 1), np.float32)
for k in range(4):
    p = k * np.pi / 2; w = np.maximum(0, np.cos(th - p)) ** 10; r = (Av if k % 2 == 0 else Bv)[:, None]; X = (cx[k] + r * .97 * np.sin(th - p)[None]).astype(np.float32); Y = np.repeat((y0 + v)[:, None], TW, 1).astype(np.float32)
    out += cv2.remap(a2, X, Y, cv2.INTER_CUBIC) * w[None, :, None]; ws += w[None, :, None]
t = out / ws; hs = int(TH * (np.argmax(A > A.max() * .72) / Hh))      # где начинается ручка
def flat(z, k):  # убрать свет, запечённый по кругу: среднее по длине у каждой полосы
    mu = z.mean(0, keepdims=True); mu = cv2.GaussianBlur(np.concatenate([mu] * 3, 1), (0, 0), 14)[:, TW:2 * TW]; return z * ((mu.mean(1, keepdims=True) / mu) ** k)
bl = int(TH * .13); f = t.copy(); f[bl:hs - 4] = flat(t[bl:hs - 4], 1.0); f[:bl] *= .80; w = np.clip((np.arange(TH) - bl) / 70, 0, 1)[:, None, None]; t = np.where(np.arange(TH)[:, None, None] < hs, t * .80 * (1 - w) + f * w, t); t[hs:] = flat(t[hs:], .65); t[:hs - 2] = np.clip(t[:hs - 2] * 1.15, 0, 225); t[hs:] = np.clip(t[hs:] * 1.12, 0, 255)
from scipy.ndimage import gaussian_filter1d as g1  # торец воротника: строка карты тянется к стержню — мягкая по кругу, иначе лучи
q = g1(t, 34, axis=1, mode='wrap'); e = np.clip(1 - (np.arange(TH) - hs - .022 * TH) / (.022 * TH), 0, 1)[:, None, None] * (np.arange(TH) >= hs)[:, None, None]; e = e * .78; t = t * (1 - e) + q * e
wr('td_sd', t); wr('td_sd_n', normal(t, .014), 80); st = list(range(0, Hh, 8)) + [Hh - 1]; R = A.max()
G['sd'] = dict(L=215, hs=hs / TH, v=[round(i / (Hh - 1), 5) for i in st], a=[round(A[i] / Hh * 215, 3) for i in st], b=[round(B[i] / Hh * 215, 3) for i in st])
# ---------- часы: три отдельных снимка (TD-C2 циферблат, TD-C3 крышка, TD-C4 шлифовка); форма — кодом, с листа частей больше ничего не берём
from PIL import Image, ImageDraw, ImageFont
F = lambda n, z: ImageFont.truetype(f'C:/Windows/Fonts/{n}', z)
def line(d, x, y, t, f, sp, c):  # строка с разрядкой, по центру
    w = [d.textlength(q, font=f) for q in t]; x -= (sum(w) + sp * (len(t) - 1)) / 2
    for q, k1 in zip(t, w): d.text((x, y), q, font=f, fill=c, anchor='ls'); x += k1 + sp
def ring_text(im, t, f, r, a0, sp=0., c=255):  # надпись по кругу, верхом наружу; a0 — угол середины, градусы от двенадцати
    d = ImageDraw.Draw(im); w = [d.textlength(q, font=f) + sp for q in t]; n = im.width; a = np.radians(a0) - sum(w) / r / 2
    for q, k1 in zip(t, w):
        m1 = a + k1 / r / 2; g = Image.new('L', (int(f.size * 2.4),) * 2); ImageDraw.Draw(g).text((g.width / 2, g.width / 2), q, font=f, fill=c, anchor='ms'); g = g.rotate(-np.degrees(m1), Image.BICUBIC); im.paste(c, (int(n / 2 + r * np.sin(m1) - g.width / 2), int(n / 2 - r * np.cos(m1) - g.width / 2)), g); a += k1 / r
def disc(a, mk):  # центр и радиус круга по маске
    c, _ = cv2.findContours(mk.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea); (x, y), (p, q), _ = cv2.fitEllipse(c); return x, y, p / 2, q / 2
def cut(a, c, n, half):  # квадрат n×n вокруг круга; half — половина стороны в радиусах круга
    Y, X = np.mgrid[0:n, 0:n]; u = (X + .5) / n * 2 - 1; v = (Y + .5) / n * 2 - 1; r = (c[2] + c[3]) / 2 * half; return cv2.remap(a, (c[0] + u * r).astype(np.float32), (c[1] + v * r).astype(np.float32), cv2.INTER_AREA if r * 2 > n else cv2.INTER_CUBIC)
def rim(a, k, dark=None):  # круг по самому дальнему краю на каждом градусе
    e = cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (7, 7), 0), 40, 90); ys, xs = np.where(e > 0); cx, cy = a.shape[1] / 2, a.shape[0] / 2; t1 = np.round(np.degrees(np.arctan2(ys - cy, xs - cx))).astype(int); r1 = np.hypot(xs - cx, ys - cy); P1 = []
    for t2 in range(-180, 180):
        i = np.where((t1 == t2) & (r1 < a.shape[0] * k[1]) & (r1 > a.shape[0] * k[0]))[0]
        if len(i): q = i[np.argmax(r1[i])]; P1.append([xs[q], ys[q]])
    P1 = np.array(P1, np.float32)
    for _ in range(4): (x, y), (p, q), _a = cv2.fitEllipse(P1); d1 = np.hypot(P1[:, 0] - x, P1[:, 1] - y) - (p + q) / 4; P1 = P1[np.abs(d1) < max(3, 2 * np.std(d1))]
    return x, y, p / 2, q / 2
a = rd(f'{D}/3d/TD-C2_dial.jpg')[..., :3]; c = rim(a, (.38, .43)); print('циферблат', [round(q, 1) for q in c]); n = 1536; dl = cut(a, c, n, .985).astype(np.float32)
Y, X = np.mgrid[0:n, 0:n]; rr = np.hypot(X - n / 2 + .5, Y - n / 2 + .5) / (n / 2); an = np.arctan2(Y - n / 2, X - n / 2)
hl = rr < .098; src = cv2.remap(dl, (n / 2 + .13 * n / 2 * np.cos(an)).astype(np.float32), (n / 2 + .13 * n / 2 * np.sin(an)).astype(np.float32), cv2.INTER_LINEAR); w = np.clip((.098 - rr) / .006, 0, 1)[..., None]; dl = dl * (1 - w) + src * w   # отверстие под ось
Q = 3072; di = Image.new('L', (Q, Q)); d = ImageDraw.Draw(di); line(d, Q / 2, 915, 'VALMORET', F('constan.ttf', 150), 22, 255); line(d, Q / 2, 1015, 'GENÈVE', F('constan.ttf', 74), 20, 235); line(d, Q / 2, 2130, 'AUTOMATIC', F('constan.ttf', 66), 17, 225)
di = np.asarray(di.resize((n, n), Image.LANCZOS)).astype(np.float32)[..., None] / 255; wr('td_dial', dl * (1 - di) + np.array([205, 212, 214], np.float32) * di, 90)
# крышка: световой конус снят по углам, гравировка по кругу и знак; сторона карты 40 мм, радиус крышки 19,35
a = rd(f'{D}/3d/TD-C3_back.jpg')[..., :3]; c = rim(a, (.40, .47)); print('крышка', [round(v1, 1) for v1 in c])
n1 = 1536; bc = cut(a, c, n1, 20 / 19.35).astype(np.float32); pl = cv2.warpPolar(bc, (n1 // 2, 2048), (n1 / 2, n1 / 2), n1 / 2, cv2.INTER_LINEAR); lo = cv2.GaussianBlur(np.concatenate([pl] * 3), (0, 0), sigmaX=26, sigmaY=36)[2048:4096]; pl = np.clip(212 + (pl - lo) * .8, 60, 250); bc = cv2.warpPolar(pl, (n1, n1), (n1 / 2, n1 / 2), n1 / 2, cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); Y, X = np.mgrid[0:n1, 0:n1]; rr = np.hypot(X - n1 / 2, Y - n1 / 2) / (n1 / 2); bc[rr > .965] = 188
w = np.clip((.02 - rr) / .01, 0, 1)[..., None]; bc = bc * (1 - w) + 188 * w
e = Image.new('L', (2048, 2048)); f1 = F('constan.ttf', 84); ring_text(e, 'VALMORET  ·  GENÈVE', f1, 690, 0, 14); ring_text(e, 'STAINLESS STEEL  ·  SAPPHIRE CRYSTAL  ·  SWISS MADE', F('constan.ttf', 58), 690, 180, 9)
d = ImageDraw.Draw(e); d.ellipse((814, 814, 1234, 1234), outline=255, width=9); d.ellipse((838, 838, 1210, 1210), outline=255, width=4); d.text((1024, 1030), 'V', font=F('constan.ttf', 270), fill=255, anchor='mm'); line(d, 1024, 1330, '208 4417', F('constan.ttf', 56), 8, 255)
e = np.asarray(e.resize((n1, n1), Image.LANCZOS)).astype(np.float32) / 255; h = cv2.GaussianBlur(e, (0, 0), 1.0); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0) / 4; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1) / 4
wr('td_back', bc * (1 - .60 * e[..., None]) + 46 * np.clip(-(gx - gy), 0, 1)[..., None], 88); nn = np.dstack([np.ones_like(h), -gy * 2.2, gx * 2.2]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); wr('td_back_n', cv2.resize(nn, (1024, 1024), interpolation=cv2.INTER_AREA) * 127.5 + 127.5, 88)
# шлифовка: кадр 30 мм, крупные пятна света сняты, повтор — зеркальный
a = rd(f'{D}/3d/TD-C4_steel.jpg')[..., :3].astype(np.float32); a = 222 + (a - cv2.GaussianBlur(a, (0, 0), 60)) * .42; g = a.mean(2, keepdims=True); a = g + (a - g) * .3; wr('td_steel', cv2.resize(a, (1024, 1024), interpolation=cv2.INTER_AREA), 84); wr('td_steel_n', normal(a, .03, .6, 5), 80)
# ---------- бумажник: торцы полосами, стороны
a = rd(f'{D}/3d/TD-W1_edges.jpg')[..., :3].astype(np.float32); m = bg_mask(a, 18); n, l, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); bs = sorted([st[i] for i in range(1, n) if st[i, 4] > 40000], key=lambda b: b[1]); assert len(bs) == 4, len(bs); b = spread(a, m, 9); o = np.zeros((640, 1024, 3), np.float32)
for i, q in enumerate(bs): o[i * 160:(i + 1) * 160] = cv2.resize(b[q[1] + 3:q[1] + q[3] - 3, q[0] + 2:q[0] + q[2] - 2], (1024, 160), interpolation=cv2.INTER_AREA)
wr('td_we', o); wr('td_we_n', normal(o, .016), 78)
for n, q in (('wallet_f', 1024), ('wallet_b', 1024), ('open', 1800)):
    z = rd(f'{T}/{n}.webp'); z = z[..., :3].astype(np.float32) if z.shape[2] == 3 else spread(z[..., :3].astype(np.float32), z[..., 3] > 200, 7)
    if n != 'open': lo = cv2.GaussianBlur(z, (0, 0), 60); z = z * (np.median(lo.reshape(-1, 3), 0) / np.maximum(lo, 15)) ** .45
    z = cv2.resize(z, (q, round(z.shape[0] * q / z.shape[1])), interpolation=cv2.INTER_AREA)
    if n == 'open':  # карта с фото убрана: в прорези кожа соседнего кармана, к краю кармана темнее; настоящая карта — отдельная вещь
        x0, x1, y0, y1 = 1022, 1734, 114, 168; pt = cv2.resize(z[182:240, x0:x1], (x1 - x0, y1 - y0)); w = np.zeros(z.shape[:2], np.float32); w[y0 + 4:y1, x0 + 6:x1 - 6] = 1; w[:y1] = cv2.GaussianBlur(w[:y1], (0, 0), 2.2, borderType=cv2.BORDER_REPLICATE); w = w[y0:y1, x0:x1, None]
        sh = (1 - .45 * np.linspace(0, 1, y1 - y0) ** 2)[:, None, None]; z[y0:y1, x0:x1] = z[y0:y1, x0:x1] * (1 - w) + pt * sh * w
    wr('td_' + n, z, 84); wr('td_' + n + '_n', normal(z, .016), 78)
# ---------- абонемент CD-B (выбор автора 13.12): лицо над оборотом. На кадре отверстия оборота стояли не там — перенесены туда, где они на просвет
a = rd(f'{D}/card/CD_B.jpg')[..., :3].astype(np.float32); q = a.shape[1] / 1400; FB, BB = (103.5, 47.5, 1298.5, 800.5), (102.5, 867, 1298, 1618); HU, HV = ((295.5 - 103.5) / 1195, (517.5 - 103.5) / 1195), (506 - 47.5) / 753
Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32); P = lambda x, y, r: (slice(int((y - r) * q), int((y - r) * q) + int(2 * r * q)), slice(int((x - r) * q), int((x - r) * q) + int(2 * r * q)))
def lay(dst, src, rr, ft):  # круглая заплата с мягким краем, тон — по месту
    n = src.shape[0]; yy, xx = np.mgrid[0:n, 0:n]; d = np.hypot(xx - n / 2, yy - n / 2); w = np.clip((rr * q - d) / (ft * q), 0, 1)[..., None]; e = (d > (rr - ft) * q) & (d < rr * q); src = src + (np.median(a[dst][e], 0) - np.median(src[e], 0)); a[dst] = a[dst] * (1 - w) + src * w
hole = [a[P(783, 1081, 56)].copy(), a[P(1092, 1080, 56)].copy()]
lay(P(783, 1081, 56), a[P(880, 1400, 56)].copy(), 55, 8); lay(P(1092, 1080, 66), a[P(1080, 1440, 66)].copy(), 65, 10)
for u, h1 in zip(HU, hole): lay(P(BB[2] - u * (BB[2] - BB[0]), BB[1] + HV * (BB[3] - BB[1]), 56), h1, 52, 9)
o = [cv2.resize(a[int(b[1] * q):int(b[3] * q), int(b[0] * q):int(b[2] * q)], (1400, 882), interpolation=cv2.INTER_AREA) for b in (FB, BB)]; z = np.vstack(o); wr('td_card', z, 86); hs1 = cv2.cvtColor(np.clip(z, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)[..., 1]; ink = cv2.morphologyEx((hs1 > 62).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15))); ink[:270] = 1; ink = cv2.GaussianBlur(cv2.dilate(ink, np.ones((9, 9))).astype(np.float32), (0, 0), 2)[..., None]  # краска — не рельеф
m1 = 1 - ink; m1[m1 < .98] = 0; G1 = lambda q1: cv2.GaussianBlur(q1, (0, 0), 30); zb = G1(z * m1) / np.maximum(G1(np.repeat(m1, 3, 2)), 1e-3); d1 = (z - zb) * m1; zn = 190 + d1; wr('td_card_n', cv2.resize(normal(zn, .02), (1050, 1323), interpolation=cv2.INTER_AREA), 78); G['card'] = dict(u=HU, v=HV)
json.dump(G, open(f'{O}/geo.json', 'w')); print('профиль', len(G['sd']['v']), 'ручка с', round(hs / TH, 3))
