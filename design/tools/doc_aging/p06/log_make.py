"""П-06, лист 1 — журнал смен радиопоста (рука Ника), и чистый лист того же журнала (л. 7–9).

  python -X utf8 log_make.py <media>/probes/doc_aging     → p06/final/r986-1*, r986-7* (RGBA, _height, _normal, _lit, _on_desk.jpg)

Бумага — NB3 JP-2 (лист из конторской книги на кольцах: линейка, красные графы, 4 отверстия, след кружки).
Рука — NB3 HW-NK2 (заголовок, первые строки) и HW-NK3 (дни), по образцу подписи SIG-N 2. Промпты — design/documents/nb3/HAND_NICK.md.
Строки режутся на ячейки по графам, каждая встаёт на свою линейку; одна паста #1b2a6e; у каждого дня свой нажим, размах и наклон.
"""
import json, os, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from assemble import normal_map  # noqa: E402
import wear_add  # noqa: E402
D = sys.argv[1]; O = os.path.join(D, 'p06'); FIN = os.path.join(O, 'final'); os.makedirs(FIN, exist_ok=True)
blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
E = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
LIGHT = np.array([-.55, -.55, .63], np.float32); LIGHT /= np.linalg.norm(LIGHT)
INK = np.float32([0x6e, 0x2a, 0x1b]) / 255                     # BGR, паста Ника (HANDS.md)
OUTW, REL = 2480, 3.0
rng = np.random.default_rng(986)
wear_add.D = D
# лёгкий износ (автор 15.12): кадры и силы — как у протоколов (ART-157); журнальный лист листали каждый день, чистый лежал в книге
WEAR = {'r986-1': (('1n', .95), ('4h', .50)), 'r986-7': (('5r', .50), ('3v', .20))}

# ---------- бумага ----------
raw = cv2.imread(os.path.join(O, 'nb3_JP-2.jpg')).astype(np.float32) / 255
H0, W0 = raw.shape[:2]


def sheet_mask():
    hsv = cv2.cvtColor(u8(raw), cv2.COLOR_BGR2LAB).astype(np.float32); warm = hsv[..., 2] - 128        # лист тёплый, фон холодный
    m = ((blur(warm, 2) > 1.5) & (blur(raw.mean(2), 2) > .74)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, E(12)); _, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    f = np.zeros_like(m); cs = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    big = max(cs[0], key=cv2.contourArea); cv2.drawContours(f, [big], -1, 1, -1)
    f = cv2.copyMakeBorder(f, 80, 80, 80, 80, cv2.BORDER_CONSTANT); f = cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((61, 1), np.uint8)); f = cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((1, 61), np.uint8))[80:-80, 80:-80]   # зарубки там, где линейка выходит на край
    holes = [c for c in cs[0] if c is not big and 2500 < cv2.contourArea(c) < 20000 and cv2.boundingRect(c)[0] < W0 * .2]
    for c in holes: cv2.drawContours(f, [c], -1, 0, -1)
    return f, big, holes


MASK, BIG, HOLES = sheet_mask()
bx, by, bw, bh = cv2.boundingRect(BIG)
print('лист', bx, by, bw, bh, 'отверстий', len(HOLES))
PPM = bw / 210


def ruling():
    """строки линейки: y(x) по окнам; графы: x"""
    g = raw.mean(2); hp = blur(g, 14) - g
    prof = hp[:, int(bx + bw * .34):int(bx + bw * .82)].mean(1); pk = [y for y in range(by + 60, by + bh - 40) if prof[y] > .05 and prof[y] == prof[y - 12:y + 13].max()]
    fits = []
    for y0 in pk:
        xs = np.arange(bx + int(bw * .18), bx + bw - 60, 90); ys = []
        for x in xs:
            p = hp[y0 - 14:y0 + 15, x - 40:x + 41].mean(1); ys.append(y0 - 14 + p.argmax())
        c = np.polyfit(xs, ys, 1); r = np.abs(np.polyval(c, xs) - ys); c = np.polyfit(xs[r < 5], np.array(ys)[r < 5], 2); fits.append(np.poly1d(c))
    red = (raw[..., 2] - raw[..., 1]); rp = (red - blur(red, 14))[by + 100:by + bh - 100].mean(0)
    cols = [x for x in range(bx + 60, bx + bw - 60) if rp[x] > .04 and rp[x] == rp[x - 8:x + 9].max()]
    return pk, fits, cols


PK, LINES, COLS = ruling()
print('линеек', len(PK), 'шаг мм', round(float(np.median(np.diff(PK))) / PPM, 2), 'графы', COLS)


def paper():
    """тон ближе к нейтральному, мелкая случайная грязь генератора убрана; возвращает (лист, лист без следа кружки)"""
    p = raw.copy(); med = np.float32([np.median(p[..., c][MASK > 0]) for c in range(3)]); tgt = np.float32([.882, .902, .914])
    p *= tgt / med
    good = cv2.erode(MASK, E(6)) * (1 - cv2.dilate(line_mask(), E(5)))                       # бумага без линеек, отверстий и кромки
    sd = float((p.mean(2) - blur(p.mean(2), 4))[good > 0].std())
    def heal(q, m, s=16):
        """пятно заменяется тоном соседней бумаги; зерно — той же силы"""
        v = (good * (1 - cv2.dilate(m, E(5)))).astype(np.float32); fill = blur(q * v[..., None], s) / np.maximum(blur(v, s), 1e-4)[..., None]
        gr = rng.normal(0, 1, v.shape).astype(np.float32); gr = blur(gr, 1.1); gr *= sd / gr.std(); a = blur(m.astype(np.float32), 2.2)[..., None] * MASK[..., None]
        return q * (1 - a) + (fill + gr[..., None]) * a
    # круг кружки: центр и радиус по точкам следа
    lab = cv2.cvtColor(u8(p), cv2.COLOR_BGR2LAB).astype(np.float32); t = blur(lab[..., 2], 3) - blur(lab[..., 2], 70)
    reg = np.zeros((H0, W0), np.uint8); reg[int(by + bh * .66):int(by + bh * .96), int(bx + bw * .62):bx + bw - 30] = 1
    ys, xs = np.nonzero((t > 2.2) & (reg > 0)); A = np.c_[2 * xs, 2 * ys, np.ones(len(xs))]; best = None
    for _ in range(400):
        i = rng.integers(0, len(xs), 3)
        try: s = np.linalg.solve(A[i].astype(float), (xs[i] ** 2 + ys[i] ** 2).astype(float))
        except np.linalg.LinAlgError: continue
        r = np.sqrt(max(s[2] + s[0] ** 2 + s[1] ** 2, 0)); n = (np.abs(np.hypot(xs - s[0], ys - s[1]) - r) < 22).sum()
        if 350 < r < 650 and (best is None or n > best[0]): best = (n, s[0], s[1], r)
    _, cx, cy, r = best; print('кружка: радиус мм', round(r / PPM, 1), 'центр', round(cx), round(cy))
    yy, xx = np.mgrid[:H0, :W0].astype(np.float32); rr = np.hypot(xx - cx, yy - cy); an = np.arctan2(yy - cy, xx - cx)
    # одиночный мазок и серая точка рядом с кругом — лишние
    edge = cv2.erode(MASK, E(26)); free = (1 - cv2.dilate(line_mask(), E(2))) * edge
    z = ((t > 1.2) & (np.abs(rr - r) > 60)).astype(np.uint8); w = np.zeros_like(z); w[int(by + bh * .84):int(by + bh * .93), int(bx + bw * .93):bx + bw] = 1
    p = heal(p, cv2.dilate(z * w, E(9)) * free)
    g = p.mean(2); z = (blur(g, 1.5) < blur(g, 40) - .012).astype(np.uint8); w[:] = 0; w[int(by + bh * .742):int(by + bh * .764), int(bx + bw * .85):int(bx + bw * .875)] = 1
    p = heal(p, cv2.dilate(z * w, E(7)) * free)
    ring = (np.abs(rr - r) < 50).astype(np.uint8) * (1 - cv2.dilate(line_mask(), E(2))) * cv2.erode(MASK, E(12)); clean = heal(p, ring, 40)
    tint = ((np.abs(rr - r) < 50) & (line_mask() > 0) & (np.abs(xx - COLS[-1]) > 14) & (edge > 0)).astype(np.uint8)                   # линейка под следом — чистым куском той же линейки слева
    idx = np.abs(yy[..., None][::1, ::W0 - 1, :][:, 0, :] - np.float32(PK)[None]).argmin(1); xl = np.arange(W0, dtype=np.float32); shift = np.stack([f(xl - 1040) - f(xl) for f in LINES]).astype(np.float32)
    near = cv2.remap(p, xx - 1040, yy + shift[idx], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = blur(cv2.dilate(tint, E(1)).astype(np.float32), 1)[..., None]; clean = clean * (1 - a) + near * a
    # концы дуги — не обрубком: след сходит на нет
    hit = (t > 2.2) & (np.abs(rr - r) < 24); ang = np.linspace(-np.pi, np.pi, 721); on = np.array([hit[(np.abs(an - a) < .006) & (np.abs(rr - r) < 24)].mean() for a in ang[:-1]]) > .15
    z = np.r_[on, on, on].astype(np.uint8)[None]; z = cv2.morphologyEx(z, cv2.MORPH_CLOSE, np.ones((1, 61), np.uint8)); _, lb, st, _ = cv2.connectedComponentsWithStats(z)
    on = np.isin(lb[0], np.flatnonzero((st[:, 2] > 200) & (np.arange(len(st)) > 0))).reshape(3, 720).any(0)                                      # один след, без обрывков
    f = np.convolve(np.r_[on, on, on].astype(float), np.ones(21) / 21, 'same')[720:1440]; f = np.clip((f - .45) / .5, 0, 1); f = np.convolve(np.r_[f, f, f], np.ones(31) / 31, 'same')[720:1440] * f
    w = np.interp(an, ang[:-1], f).astype(np.float32); w = np.where(np.abs(rr - r) < 95, w, 1)[..., None]
    return clean + (p - clean) * w, clean


_LM = None


def line_mask():
    global _LM
    if _LM is None:
        _LM = np.zeros((H0, W0), np.uint8)
        for f in LINES:
            xs = np.arange(bx, bx + bw, 8); cv2.polylines(_LM, [np.int32(np.c_[xs, f(xs)])], False, 1, 9)
        for c in COLS: cv2.line(_LM, (c, by), (c, by + bh), 1, 11)
    return _LM


# ---------- рука ----------
def ink_of(path, fill=True):
    g = cv2.imread(path).astype(np.float32) / 255; r = g[..., 2]
    bg = cv2.morphologyEx(blur(r, 2), cv2.MORPH_CLOSE, E(45)); bg = blur(bg, 40)
    a = np.clip((1 - r / bg - .16) / .46, 0, 1); sat = g.max(2) - g.min(2); a *= np.clip((blur(sat, 1.5) - .06) / .10, 0, 1)
    if fill: a = np.maximum(a, cv2.morphologyEx(a, cv2.MORPH_CLOSE, E(3)) * .94)                     # у NB3 штрих светлый внутри — здесь он сплошной
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .25).astype(np.uint8)); keep = st[:, 4] >= 14; keep[0] = False
    return a * cv2.dilate(keep[lab].astype(np.uint8), E(3))


def cells(a, x0, x1, y0, y1, n):
    """n ячеек графы сверху вниз — по пустым полосам"""
    b = a[y0:y1, x0:x1]; on = np.r_[False, (b > .3).sum(1) > 1, False]; e = np.flatnonzero(np.diff(on.astype(int))); seg = [[p, q] for p, q in zip(e[::2], e[1::2])]
    while len(seg) > n:                                                                     # «Й», точки, хвосты — к ближайшей строке
        g = [seg[i + 1][0] - seg[i][1] for i in range(len(seg) - 1)]; i = int(np.argmin(g)); seg[i][1] = seg[i + 1][1]; del seg[i + 1]
    assert len(seg) == n, (x0, n, seg); out = []
    for p, q in seg:
        c = b[max(p - 4, 0):q + 4]; xs = np.flatnonzero((c > .3).any(0)); out.append(level(c[:, max(xs[0] - 4, 0):xs[-1] + 5]))
    return out


def base_of(c):
    n = (c > .35).sum(1); r = np.flatnonzero(n >= n.max() * .33); return int(r[-1])


def level(c):
    """длинная запись в кадре идёт в гору — выровнять по низу букв"""
    if c.shape[1] < 420 or c.shape[0] < 50: return c
    best = (0, 0)
    c = cv2.copyMakeBorder(c, 40, 40, 10, 10, cv2.BORDER_CONSTANT)
    for d in np.arange(-4, 4.01, .2):
        r = cv2.warpAffine(c, cv2.getRotationMatrix2D((c.shape[1] / 2, c.shape[0] / 2), d, 1), c.shape[::-1]); s = np.abs(np.diff(r.sum(1))).max()
        if s > best[0]: best = (s, d)
    r = cv2.warpAffine(c, cv2.getRotationMatrix2D((c.shape[1] / 2, c.shape[0] / 2), best[1] + .25, 1), c.shape[::-1], flags=cv2.INTER_CUBIC)
    ys = np.flatnonzero((r > .2).any(1)); xs = np.flatnonzero((r > .2).any(0)); return r[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]


def vary(c, k):
    """та же рука в другой день: размах, наклон, дрожание строки"""
    h, w = c.shape; b = base_of(c); c = cv2.copyMakeBorder(c, 24, 24, 34, 34, cv2.BORDER_CONSTANT); b += 24; H, W = c.shape
    sx, sh = 1 + rng.uniform(-.09, .11) * k, rng.uniform(-.10, .09) * k; yy, xx = np.mgrid[:H, :W].astype(np.float32)
    wob = lambda s, v: (lambda n: n / (np.abs(n).max() + 1e-6) * v * k)(blur(rng.normal(0, 1, (H, W)).astype(np.float32), s))
    mx = (xx - W / 2) / sx + W / 2 + sh * (yy - b) + wob(26, 3.2); my = (yy - b) / (1 + rng.uniform(-.08, .10) * k) + b + wob(30, 3.0)
    return np.clip(cv2.remap(c, mx, my, cv2.INTER_CUBIC), 0, 1)


SC = .80 * PPM / 14.4


def put(a, c, x, line, dy=None, sc=SC, rot=0., press=1., mid=False, kind='l'):
    """x — левый край (kind l) или центр (c); низ букв на линейке line(x)"""
    if rot: c = cv2.warpAffine(cv2.copyMakeBorder(c, 12, 12, 6, 6, cv2.BORDER_CONSTANT), cv2.getRotationMatrix2D((c.shape[1] / 2, c.shape[0] / 2), rot, 1), (c.shape[1] + 12, c.shape[0] + 24), flags=cv2.INTER_CUBIC)
    b = c.shape[0] / 2 + 37 / SC * SC if mid else base_of(c); r = cv2.resize(np.clip(c, 0, 1), None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA); b *= sc
    X = int(x if kind == 'l' else x - r.shape[1] / 2); Y = int(line(X + r.shape[1] / 2) - (rng.uniform(5, 13) if dy is None else dy) - b)
    if mid: Y = int(line(X) - 30 - rng.uniform(-5, 6) - r.shape[0] / 2)
    v = a[Y:Y + r.shape[0], X:X + r.shape[1]]; np.maximum(v, r * press, out=v); return X, Y, r.shape[1], r.shape[0]


def hand():
    k2 = ink_of(os.path.join(D, 'hand/nb3_HW-NK2.jpg')); k3 = ink_of(os.path.join(D, 'hand/nb3_HW-NK3.jpg')); f2, f3 = 2508 / 1700, 2508 / 2324
    X = lambda f, *v: [int(q * f) for q in v]
    title = cells(k2, *X(f2, 270, 1480), *X(f2, 25, 172), 1)[0]
    top = [cells(k2, *X(f2, a, b), *X(f2, 176, 1010), 8) for a, b in [(30, 268), (270, 560), (566, 1420), (1440, 1690)]]
    top[1][4] = cells(ink_of(os.path.join(D, 'hand/nb3_HW-NK2.jpg'), False), *X(f2, 270, 560), *X(f2, 176, 1010), 8)[4] ** 1.25      # зачёркнутое: цифры видны под чертой
    day = [cells(k3, *X(f3, a, b), 0, 1696, 14) for a, b in [(60, 420), (440, 700), (780, 1180), (1960, 2300)]]
    a = np.zeros((H0, W0), np.float32); L = LINES
    cx = [bx + int(bw * .0785), COLS[1] + int(2.6 * PPM), COLS[2] + int(3.2 * PPM), (COLS[-1] + bx + bw) / 2]
    # заголовок — в пустом верхе, чуть не по центру
    put(a, title, bx + bw * .30, lambda x: L[0](x) - 13.6 * PPM, dy=0, sc=SC * .92, rot=.3)
    heads = [top[i][0] for i in range(4)]
    for i, c in enumerate(heads): put(a, c, cx[i] + (0 if i in (0, 3) else [0, 6, 120][i]), L[0], dy=14, sc=SC * .86, kind='c' if i == 3 else 'l')
    press = [1, .97, 1.0, .98] + list(np.clip(rng.normal(.95, .06, 14), .80, 1)); box = {}
    posts = [top[2][4], top[2][5], top[2][6], top[2][7]] + day[2][:13]; inits = [top[3][i] for i in range(1, 8)] + day[3][:13]
    order = rng.permutation(14); used = [posts[3 + i] if 3 + i < len(posts) else posts[i] for i in order]
    for n in range(18):
        ln = L[n + 1]; p = press[n]; first = n < 4; k = 0 if first else 1.; jx = 0 if n < 2 else rng.uniform(-4, 14); rot = rng.uniform(-.6, .7)
        d = top[0][n + 1] if first else (day[0][n - 4] if n != 6 else top[0][7]); d = d if first else vary(d, .55)
        put(a, d, cx[0] + jx * .8, ln, rot=rot * .6, press=p, sc=SC * .86)
        if first: box[n] = put(a, top[1][n + 1], cx[1] + jx, ln, rot=0, press=p)
        else: put(a, vary(day[1][n - 4] if n < 17 else day[1][3], .8), cx[1] + 60 + rng.uniform(-30, 40), ln, rot=rng.uniform(-1.2, 1.6), press=p, mid=True)
        put(a, top[2][n + 1] if first else vary(used[n - 4], k), cx[2] + jx * 1.6, ln, rot=0 if first else rot, press=p, sc=SC * (1 if first else rng.uniform(.93, 1.05)))
        put(a, vary(inits[n], .5 if first else k), cx[3] + rng.uniform(-16, 16), ln, rot=rot, press=p, sc=SC * rng.uniform(.9, 1), kind='c')
    return np.clip(a, 0, 1), box


def relief(p, ink):
    g = p.mean(2).copy(); lm = cv2.dilate(line_mask(), E(2)); k = blur((1 - lm) * MASK.astype(np.float32), 7); g = np.where((lm > 0) | (MASK == 0), blur(g * (1 - lm) * MASK, 7) / np.maximum(k, 1e-3), g)
    ins = MASK.astype(np.float32); loc = lambda x, s: blur(x * ins, s) / np.maximum(blur(ins, s), 1e-3); h = loc(g, 10) - loc(g, 110)
    h = np.clip(h / np.percentile(np.abs(h[cv2.erode(MASK, E(30)) > 0]), 99.7), -1, 1) * .5 * blur(cv2.erode(MASK, E(5)).astype(np.float32), 5)
    h += np.clip((g - blur(g, 1.8)) / .012, -2, 2) * .0018 * ins
    return .5 + .5 * h - .012 * blur(ink, 1.6)                                              # нажим печатных букв чуть продавлен


def out(name, col, ink):
    pad = 14; a, b, c, d = by - pad, by + bh + pad, bx - pad, bx + bw + pad; s = OUTW / (d - c)
    al = np.clip((blur(MASK.astype(np.float32), 1.3) - .35) / .5, 0, 1); core = cv2.erode(MASK, E(5)).astype(np.float32); k = blur(core, 5)
    col = np.where(core[..., None] > 0, col, blur(col * core[..., None], 5) / np.maximum(k, 1e-3)[..., None])
    rs = lambda x: cv2.resize(x[a:b, c:d], None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h = rs(relief(CLEAN, ink)); col, al = rs(col), rs(al)
    (ka, pa), (kb, pb) = WEAR[name]; hh, ww = al.shape; g = wear_add.turn(wear_add.sheet(ka[0], ww, hh), ka[1]) ** pa * wear_add.turn(wear_add.sheet(kb[0], ww, hh), kb[1]) ** pb
    lo = blur(g, 30); col = col * np.clip(g / lo * lo ** .62, .6, 1.06)[..., None]; h = h + np.clip((blur(g, 1.2) - blur(g, 9)) / .05, -1.5, 1.5) * .056 + np.clip(blur(lo, 8) - 1, -.1, .1) * .44     # рельеф здесь вдвое слабее (REL 3 против 6)
    n = normal_map(h, REL); lit = np.clip(n @ LIGHT, 0, 1) / LIGHT[2]; o = os.path.join(FIN, name); kk = al[..., None]
    cv2.imwrite(o + '.png', np.dstack([u8(col), u8(al)])); cv2.imwrite(o + '_height.png', (np.clip(h, 0, 1) * 65535).astype(np.uint16)); cv2.imwrite(o + '_normal.png', u8(n[..., ::-1] * .5 + .5))
    cv2.imwrite(o + '_lit.png', np.dstack([u8(col * lit[..., None]), u8(al)])); cv2.imwrite(o + '_on_desk.jpg', u8(col * lit[..., None] * kk + np.float32([40, 47, 58]) / 255 * (1 - kk)), [cv2.IMWRITE_JPEG_QUALITY, 94])
    json.dump({'size': [al.shape[1], al.shape[0]], 'px_per_mm': round(PPM * s, 2), 'relief': REL, 'holes': len(HOLES)}, open(o + '.json', 'w'), indent=1); print(name, col.shape)


PAPER, CLEAN = paper(); INKA, BOX = hand()
den = INKA * (.93 + .07 * np.clip(blur(rng.normal(0, 1, INKA.shape).astype(np.float32), 1.1) * 2.2, -1, 1))
out('r986-1', PAPER * (1 - den[..., None] * (1 - INK / np.float32([.95, .95, .95]))), INKA)
out('r986-7', CLEAN, INKA * 0)
