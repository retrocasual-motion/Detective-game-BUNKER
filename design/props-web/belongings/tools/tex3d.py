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
# ---------- часы: лист частей остаётся одной картой, фон залит сталью, у полированного и шлифованного снят запечённый свет
a = rd(f'{D}/3d/TD-C1_parts.jpg')[..., :3].astype(np.float32); m = bg_mask(a, 16); H, W = m.shape; s = W / 2352; P = dict(front=(490, 418), back=(1176, 425), side=(1868, 425)); k = 48 / 586     # мм в точке листа (в точках 2352)
b = spread(a, m, 3); lo = cv2.GaussianBlur(b, (0, 0), 34); tg = np.array([180, 180, 181], np.float32); de = np.clip(b * (tg / np.maximum(lo, 12)) ** .72, 0, 238); yy, xx = np.mgrid[0:H, 0:W] / s
def ring(c, r0, r1, f=2.): d = np.hypot(xx - c[0], yy - c[1]); return (np.clip((d - r0) / f, 0, 1) * np.clip((r1 - d) / f, 0, 1))[..., None]
R1 = 205; dial = ring(P['front'], -5, R1, 1.5); bez = ring(P['front'], 211, 247); de = de * (1 - bez) + (de * .25 + tg * 1.1 * .75) * bez
bk = ring(P['back'], -5, 252); de = de * (1 - bk * .5) + tg * bk * .5 * (1 + .5 * (b / np.maximum(cv2.GaussianBlur(b, (0, 0), 6), 12) - 1)); t = de * (1 - dial) + b * dial
# циферблат без стрелок: места под стрелками берём из чистых секторов того же циферблата
cxp, cyp = P['front'][0] * s, P['front'][1] * s; N = 560; q = R1 * 2 * s / N; Y, X = np.mgrid[0:N, 0:N]; dl = cv2.remap(b, ((X - N / 2) * q + cxp).astype(np.float32), ((Y - N / 2) * q + cyp).astype(np.float32), cv2.INTER_CUBIC)
def turn(deg): return cv2.warpAffine(dl, cv2.getRotationMatrix2D((N / 2, N / 2), -deg, 1), (N, N), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
ang = np.degrees(np.arctan2(X - N / 2, N / 2 - Y)) % 360; rr = np.hypot(X - N / 2, Y - N / 2) / (N / 2)
def put(dst, src, a0, a1, r0=0, r1=1.1): w = np.clip(np.minimum((ang - a0) % 360, (a1 - ang) % 360) / 2.5, 0, 1) * (((ang - a0) % 360) < ((a1 - a0) % 360)) * np.clip((rr - r0) / .02, 0, 1) * np.clip((r1 - rr) / .02, 0, 1); return dst * (1 - w[..., None]) + src * w[..., None]
cl = dl.copy(); cl = put(cl, turn(30), 46, 75); cl = put(cl, turn(-30 * 1), 196, 226); cl = put(cl, turn(30), 280, 318, 0, .64)
plain = turn(105); cl = put(cl, plain, 12, 46, 0, .42); cl = put(cl, plain, 196, 226, 0, .42)
gr = cl.copy(); mid = cl[(rr > .50) & (rr < .56)].reshape(-1, 3); med = np.median(mid, 0); w = np.clip((.57 - rr) / .05, 0, 1)[..., None]; nz = np.random.default_rng(3).normal(0, 1.2, (N, N, 1)); gr = cl * (1 - w) + (med + 4 * np.cos(np.radians(2 * (ang - 40)))[..., None] + nz) * w
# марка (автор 13.12: сразу видно, что дорогие): окошко даты убрано — на его место метка с девятки; под двенадцатью имя, внизу тип и страна
from PIL import Image, ImageDraw, ImageFont
gr = put(gr, cv2.warpAffine(cl, cv2.getRotationMatrix2D((N / 2, N / 2), 180, 1), (N, N), flags=cv2.INTER_CUBIC), 76, 104, .50)
F = lambda n, z: ImageFont.truetype(f'C:/Windows/Fonts/{n}', z)
def line(d, x, y, t, f, sp, c):  # строка с разрядкой, по центру
    w = [d.textlength(q, font=f) for q in t]; x -= (sum(w) + sp * (len(t) - 1)) / 2
    for q, k1 in zip(t, w): d.text((x, y), q, font=f, fill=c, anchor='ls'); x += k1 + sp
def ring_text(im, t, f, r, a0, sp=0., c=255):  # надпись по кругу, верхом наружу; a0 — угол середины, градусы от двенадцати
    d = ImageDraw.Draw(im); w = [d.textlength(q, font=f) + sp for q in t]; n = im.width; a = np.radians(a0) - sum(w) / r / 2
    for q, k1 in zip(t, w):
        m1 = a + k1 / r / 2; g = Image.new('L', (int(f.size * 2.4),) * 2); ImageDraw.Draw(g).text((g.width / 2, g.width / 2), q, font=f, fill=c, anchor='ms'); g = g.rotate(-np.degrees(m1), Image.BICUBIC); im.paste(c, (int(n / 2 + r * np.sin(m1) - g.width / 2), int(n / 2 - r * np.cos(m1) - g.width / 2)), g); a += k1 / r
Q = 2048; di = Image.new('L', (Q, Q)); d = ImageDraw.Draw(di); line(d, Q / 2, 590, 'VALMORET', F('constan.ttf', 104), 15, 255); line(d, Q / 2, 660, 'GENÈVE', F('constan.ttf', 50), 14, 235); line(d, Q / 2, 1420, 'AUTOMATIC', F('constan.ttf', 46), 12, 225)
di = np.asarray(di.resize((1024, 1024), Image.LANCZOS)).astype(np.float32)[..., None] / 255; gd = cv2.resize(gr, (1024, 1024), interpolation=cv2.INTER_CUBIC); wr('td_dial', gd * (1 - di) + np.array([205, 212, 214], np.float32) * di, 88)
# крышка: гравировка по кругу и знак в середине; диаметр карты 40 мм
n1 = 1024; q = 40 / k * s / n1; Y1, X1 = np.mgrid[0:n1, 0:n1]; bc = cv2.remap(de, ((X1 - n1 / 2) * q + P['back'][0] * s).astype(np.float32), ((Y1 - n1 / 2) * q + P['back'][1] * s).astype(np.float32), cv2.INTER_CUBIC)
e = Image.new('L', (2048, 2048)); f1 = F('constan.ttf', 84); ring_text(e, 'VALMORET  ·  GENÈVE', f1, 690, 0, 14); ring_text(e, 'STAINLESS STEEL  ·  SAPPHIRE CRYSTAL  ·  SWISS MADE', F('constan.ttf', 58), 690, 180, 9)
d = ImageDraw.Draw(e); d.ellipse((814, 814, 1234, 1234), outline=255, width=9); d.ellipse((838, 838, 1210, 1210), outline=255, width=4); d.text((1024, 1030), 'V', font=F('constan.ttf', 270), fill=255, anchor='mm'); line(d, 1024, 1330, '208 4417', F('constan.ttf', 56), 8, 255)
e = np.asarray(e.resize((n1, n1), Image.LANCZOS)).astype(np.float32) / 255; h = cv2.GaussianBlur(e, (0, 0), .8); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0) / 4; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1) / 4
wr('td_back', bc * (1 - .60 * e[..., None]) + 46 * np.clip(-(gx - gy), 0, 1)[..., None], 86); nn = np.dstack([np.ones_like(h), -gy * 1.6, gx * 1.6]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); wr('td_back_n', nn * 127.5 + 127.5, 88)
S = 2048 / W; t = cv2.resize(t, (2048, round(H * S)), interpolation=cv2.INTER_AREA); wr('td_wt', t, 82); wr('td_wt_n', normal(t, .022, .7, 6), 78)
# контур корпуса с ушками (без заводной головки), мм
sub = m[:int(760 * s), :int(738 * s)].astype(np.uint8); c, _ = cv2.findContours(sub, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea)[:, 0].astype(float); c = np.c_[(c[:, 0] / s - P['front'][0]) * k, -(c[:, 1] / s - P['front'][1]) * k]
K = np.hanning(13); K /= K.sum(); cc = np.c_[[np.convolve(np.r_[c[-6:, i], c[:, i], c[:6, i]], K, 'valid') for i in (0, 1)]].T; cc = cv2.approxPolyDP(cc.astype(np.float32)[:, None], .06, True)[:, 0]; cc = cc[::-1] if cv2.contourArea(cc, True) < 0 else cc
G['wt'] = dict(k=k, P=P, sw=2352, sh=1568, case=np.round(cc, 3).tolist())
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
# ---------- карта CD-A2: лицо над оборотом; картон плотный, край ламината прозрачный; два лишних ударения над именем сняты
a = rd(f'{D}/card/CD_A2.jpg')[..., :3].astype(np.uint8); q = a.shape[1] / 1438; o = []; mk = np.zeros(a.shape[:2], np.uint8)
for x0, y0, x1, y1 in ((600, 307, 619, 324), (834, 307, 854, 324)): mk[int(y0 * q):int(y1 * q), int(x0 * q):int(x1 * q)] = 255
a = cv2.inpaint(a, mk, 5, cv2.INPAINT_TELEA)
for b, i in (((78, 21, 1363, 853), (106, 48, 1334, 823)), ((78, 867, 1362, 1696), (106, 891, 1334, 1664))):
    z = a[int(b[1] * q):int(b[3] * q), int(b[0] * q):int(b[2] * q)]; al = np.full(z.shape[:2], .34, np.float32); r = int(42 * q); X0, Y0, X1, Y1 = [int((i[j] - b[j % 2]) * q) for j in range(4)]; cv2.rectangle(al, (X0 + r, Y0), (X1 - r, Y1), 1, -1); cv2.rectangle(al, (X0, Y0 + r), (X1, Y1 - r), 1, -1)
    for cx1, cy1 in ((X0 + r, Y0 + r), (X1 - r, Y0 + r), (X0 + r, Y1 - r), (X1 - r, Y1 - r)): cv2.circle(al, (cx1, cy1), r, 1, -1)
    o.append(cv2.resize(np.dstack([z.astype(np.float32), cv2.GaussianBlur(al, (0, 0), 1.2) * 255]), (1400, 906), interpolation=cv2.INTER_AREA))
wr('td_card', np.vstack(o), 86)
json.dump(G, open(f'{O}/geo.json', 'w')); print('контур корпуса', len(cc), 'профиль', len(G['sd']['v']), 'ручка с', round(hs / TH, 3))
