# Карты пакета: плёнка (BF-1, BF-2) -> свет плёнки, ярлык (BT-1) + рука Коннора (HW-C7…C9) -> восемь ярлыков, шнурок.
# python tex_bag.py <media/probes> <tex 3D>. Размеры: пакет 220 × 300 мм, ярлык 110 × 57 мм.
import sys, json, cv2, numpy as np
M, T = sys.argv[1:3]; B = M + '/belongings/bag/'; H = M + '/doc_aging/hand/'
f = lambda v: v.astype(np.float32); blur = lambda v, s: cv2.GaussianBlur(v, (0, 0), s)
wr = lambda n, v, q=90: cv2.imwrite(f'{T}/{n}.webp', np.clip(v, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q])
# --- плёнка: съёмка принятого вида A4 без вещей на чёрном (BF-1 лицо, BF-2 оборот). Цвет карты = то, что прибавляется к фону, рельефа нет
W, Hh = 1320, 1800
def film(n, flip):
    a = f(cv2.imread(B + n)); g = blur(a, 3).max(2); h, w = g.shape; ins = g > 12; ys = np.where(ins[:, w // 4:3 * w // 4].mean(1) > .5)[0]; y0, y1 = ys[0], ys[-1]
    ed = lambda y: (lambda q: (q[0], q[-1]))(np.where(ins[int(y) - 6:int(y) + 6].mean(0) > .5)[0]); t, d = ed(y0 + .07 * (y1 - y0)), ed(y1 - .02 * (y1 - y0)); pad = 5; print(n, 'края', y0, y1, t, d)
    m = cv2.getPerspectiveTransform(np.float32([[t[0] - pad, y0 - pad], [t[1] + pad, y0 - pad], [d[1] + pad, y1 + 3 * pad], [d[0] - pad, y1 + 3 * pad]]), np.float32([[0, 0], [W, 0], [W, Hh], [0, Hh]])); r = np.maximum(f(cv2.warpPerspective(a, m, (W, Hh), flags=cv2.INTER_AREA)) - 1.5, 0)
    red = np.clip((r[..., 2] - r[..., :2].max(2) - 12) / 30, 0, 1)[..., None]; l = r.mean(2); lo = blur(l, 9); dt = l - lo; k = np.clip((blur(np.abs(dt), 5) - 1.5) / 5, 0, 1); l2 = lo + dt * k          # слабый след снятых вещей (мерея кожи) гасится, складки остаются
    r = r * red + (1 - red) * np.dstack([l2, l2, l2]) * np.float32([1.0, 1, 1.0]); rl = np.where(red[:Hh // 12, W // 3:2 * W // 3, 0].mean(1) > .5)[0]; zl = np.argmax(l[int(Hh * .045):int(Hh * .1), W // 4:3 * W // 4].mean(1)) + int(Hh * .045); print('  красная кромка, мм от верха', rl.mean() / Hh * 300, 'застёжка', zl / Hh * 300)
    return r[:, ::-1] if flip else r
wr('td_bag_f', film('BF_1.jpg', False)); wr('td_bag_b', film('BF_2.jpg', True))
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
