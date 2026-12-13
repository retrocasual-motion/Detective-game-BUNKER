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
wr('td_dial', cv2.resize(gr, (512, 512), interpolation=cv2.INTER_AREA), 88)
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
    z = cv2.resize(z, (q, round(z.shape[0] * q / z.shape[1])), interpolation=cv2.INTER_AREA); wr('td_' + n, z, 84); wr('td_' + n + '_n', normal(z, .016), 78)
json.dump(G, open(f'{O}/geo.json', 'w')); print('контур корпуса', len(cc), 'профиль', len(G['sd']['v']), 'ручка с', round(hs / TH, 3))
