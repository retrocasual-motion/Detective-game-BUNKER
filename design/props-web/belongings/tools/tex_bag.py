# Карты пакета: плёнка (BG-1) -> свет плёнки и рельеф, ярлык (BT-1) + рука Коннора (HW-C7…C9) -> восемь ярлыков, шнурок.
# python tex_bag.py <media/probes> <tex 3D>. Размеры: пакет 220 × 300 мм, ярлык 110 × 57 мм.
import sys, json, cv2, numpy as np
M, T = sys.argv[1:3]; B = M + '/belongings/bag/'; H = M + '/doc_aging/hand/'
f = lambda v: v.astype(np.float32); blur = lambda v, s: cv2.GaussianBlur(v, (0, 0), s)
wr = lambda n, v, q=90: cv2.imwrite(f'{T}/{n}.webp', np.clip(v, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q])
# --- плёнка: выпрямить по четырём углам, убрать чёрный бархат
a = cv2.imread(B + 'SV_BG-1.jpg'); g = blur(a, 2).max(2); h, w = g.shape
ins = g > 24; ys = np.where(ins[:, w // 4:3 * w // 4].mean(1) > .5)[0]; xs = np.where(ins[h // 4:3 * h // 4].mean(0) > .5)[0]; x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]; print('пакет на снимке', x0, x1, y0, y1)
W, Hh = 1056, 1440; pad = 4
mt = cv2.getPerspectiveTransform(np.float32([[x0 - pad, y0 - pad], [x1 + pad, y0 - pad], [x1 + pad, y1 + pad], [x0 - pad, y1 + pad]]), np.float32([[0, 0], [W, 0], [W, Hh], [0, Hh]]))
r = f(cv2.warpPerspective(a, mt, (W, Hh), flags=cv2.INTER_AREA)); bg = np.median(f(a[:60]).reshape(-1, 3), 0); r = np.maximum(r - bg - 3, 0)
zb = int(Hh * .085)  # ниже застёжки — тело плёнки; у тела постоянная дымка приглушена, остаётся рисунок складок
lum = r.max(2); low = np.minimum(blur(lum, 60), 70); k = np.clip(1 - .55 * low / np.maximum(lum, 1), .18, 1); ramp = np.clip((np.arange(Hh) - zb) / 40, 0, 1)[:, None]; r *= (1 - ramp * (1 - k))[..., None]
red = np.clip((r[..., 2] - r[..., :2].max(2)) / 30, 0, 1)[..., None]; r = r * red + (1 - red) * r.mean(2, keepdims=True) * np.float32([.97, 1, 1.02])      # плёнка без синевы: слои складываются
wr('td_bag_f', r); body = r[zb:][::-1]; n = 60; wv = np.linspace(0, 1, n)[:, None, None]; bk = np.vstack([r[:zb], body]); bk[zb:zb + n] = r[zb:zb + n] * (1 - wv) + body[:n] * wv; bk = bk[:, ::-1]; wr('td_bag_b', bk)
def nrm(v, s):
    l = blur(v.max(2), 1.6); hgt = blur(l, 3) - blur(l, 46); gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=5) / 48; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=5) / 48; q = np.dstack([-gx * s, gy * s, np.ones_like(gx)]); q /= np.linalg.norm(q, axis=2, keepdims=True); return (q[..., ::-1] * .5 + .5) * 255
wr('td_bag_f_n', nrm(r, .16), 92); wr('td_bag_b_n', nrm(bk, .16), 92)
# --- ярлык: лицо и оборот с одного листа, свет выровнен, фон снаружи — цвет картона (край режет геометрия)
t = cv2.imread(B + 'SV_BT-1.jpg'); s = t.shape[1] / 1300; TW, TH = 1100, 570
def tag(x0, y0, x1, y1):
    q = f(cv2.resize(t[round(y0 * s):round(y1 * s), round(x0 * s):round(x1 * s)], (TW, TH), interpolation=cv2.INTER_CUBIC)); c = np.median(q[200:380, 500:700].reshape(-1, 3), 0); card = (q[..., 2] - q[..., 0] > 22); m = blur(f(card), 1.2)[..., None]; return q * m + c * (1 - m)
TF, TB = tag(90, 171.5, 606, 442), tag(695, 171.5, 1210.5, 442)
# --- рука: строки с белого листа -> чернила (альфа), паста Коннора #1b1b22
INK = np.float32([0x22, 0x1b, 0x1b])
def lines(n, col=(0, 1)):
    v = f(cv2.imread(f'{H}nb3_{n}.jpg', 0)); v = v[:, int(col[0] * v.shape[1]):int(col[1] * v.shape[1])]; bgv = blur(v, 60); al = np.clip((bgv - v - 26) / (bgv - 26 - 48), 0, 1); on = (al > .5).sum(1) > 0; ro = []; i = 0
    while i < len(on):
        if on[i]:
            j = i; gap = 0
            while j < len(on) and gap < 60: gap = 0 if on[j] else gap + 1; j += 1
            ro.append((i, j - gap)); i = j
        else: i += 1
    out = []
    for y0, y1 in [q for q in ro if q[1] - q[0] > 30]: c = np.where((al[y0:y1] > .5).any(0))[0]; out.append(al[max(0, y0 - 6):y1 + 6, max(0, c[0] - 6):c[-1] + 6])
    return out
L7, L8, D9, N9 = lines('HW-C7'), lines('HW-C8'), lines('HW-C9', (0, .55)), lines('HW-C9', (.55, 1)); print('строк', len(L7), len(L8), len(D9), len(N9)); assert (len(L7), len(L8), len(D9), len(N9)) == (5, 5, 4, 4)
def put(im, al, x, base, sc, rot):
    al = cv2.resize(al, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA); hh, ww = al.shape; p = np.zeros(im.shape[:2], np.float32); m2 = cv2.getRotationMatrix2D((0, hh / 2), rot, 1); m2[0, 2] += x; m2[1, 2] += base - hh; p = cv2.warpAffine(al, m2, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR)
    if (p[:, -22:] > .2).any(): print('  строка у края ярлыка', ww)
    p = np.minimum(p * 1.02, .96)[..., None]; return im * (1 - p) + (INK + .06 * im) * p
PPL = dict(lea=L7[0], mika=L7[1], nick=L7[2], emma=L7[3], gabriel=L7[4], dan=L8[0], kate=L8[1], adam=L8[2]); EX = dict(adam=L8[3], kate=L8[4]); rs = np.random.RandomState(9)
for i, (n, nm) in enumerate(PPL.items()):
    im = TF.copy(); q = rs.uniform(-1, 1, 9); sN = (1.0 if n in ('dan', 'kate', 'adam') else .80) * .80; Yy = (142, 285, 384, 500) if n in EX else (172, 336, 462)      # низ строк: у имени — с хвостами букв
    im = put(im, D9[i % 4], 266 + 8 * q[0], Yy[0] + 5 * q[1], .80, 1.2 + .9 * q[2]); im = put(im, nm, 258 + 8 * q[3], Yy[1] + 5 * q[4], sN, 1.0 + .9 * q[5]); im = put(im, N9[(i * 3 + 1) % 4], 276 + 12 * q[6], Yy[2] + 5 * q[7], .78, 1.1 + 1. * q[8])
    if n in EX: im = put(im, EX[n], 262, Yy[3], .56, .8)
    wr('td_tag_' + n, im, 92)
wr('td_tag_back', TB, 90)
# --- шнурок: прямой кусок, длинная сторона — вдоль
y0, y1, x0, x1 = [round(v * s) for v in (540, 580, 130, 1180)]; q = f(t[y0:y1, x0:x1]); m = blur(f(q[..., 2] - q[..., 0] > 14), 2); c = (m * np.arange(len(q))[:, None]).sum(0) / np.maximum(m.sum(0), 1); c = np.convolve(np.pad(c, 40, 'edge'), np.ones(81) / 81, 'valid'); HT = 18
X, Y = np.meshgrid(np.arange(q.shape[1], dtype=np.float32), np.linspace(-HT / 2 + 1, HT / 2 - 1, 64, dtype=np.float32)); v = cv2.remap(q, X, (Y + c[None]).astype(np.float32), cv2.INTER_CUBIC); v = v / np.maximum(blur(v, 24).max(2, keepdims=True), 30) * 190; v = v[:, :v.shape[1] // 2]; wr('td_string', cv2.resize(np.hstack([v, v[:, ::-1]]), (2048, 64)), 92)
json.dump(dict(film=[W, Hh]), open(T + '/bag.json', 'w'))
