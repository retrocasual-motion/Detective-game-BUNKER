"""П-01 — заполненные анкеты самооценки (восемь человек × дни 1–12) и П-02 — чистый бланк VL-31/A-01.

  python -X utf8 forms_make.py <media>/probes/doc_aging hands          контрольный лист вырезок рук (p01/hands_check.jpg)
  python -X utf8 forms_make.py <media>/probes/doc_aging N3 G4 blank …   листы: буква человека + день
  python -X utf8 forms_make.py <media>/probes/doc_aging all            все 96 и чистый
  → p01/final/q_<человек>_<день>.png (RGBA), _height, _normal, _lit, _on_desk.jpg

Бланк — design/documents/layouts/p01_questionnaire.html (render.js, масштаб 3.123426 → p01/form_*). Рука — NB3, у каждого свой кадр
(имя ×4, числа 1–12 ×2, строка, галочки ×30), промпты — design/documents/nb3/HAND_FORMS.md. Износ — кадры ART-157 (wear_add).
Отметки на шкалах — вид, не улика (решение 10.12: числа не сочинять): ровный ряд у каждого человека с дрожанием ±1;
согласовано только со своими же строками (Габриэль д. 8–9 — сон, усталость; Дэн д. 9 — усталость).
"""
import json, os, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from assemble import normal_map  # noqa: E402
import wear_add  # noqa: E402
D = sys.argv[1]; O = os.path.join(D, 'p01'); FIN = os.path.join(O, 'final'); os.makedirs(FIN, exist_ok=True); wear_add.D = D
blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
E = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
bgr = lambda h: np.float32([int(h[i:i + 2], 16) for i in (5, 3, 1)]) / 255
LIGHT = np.array([-.55, -.55, .63], np.float32); LIGHT /= np.linalg.norm(LIGHT)
MM = 2480 / 210; REL = 3.0; CSS = 2480 / 794
TONE = np.float32([.893, .910, .914])                          # BGR: расходная белая, серее бланков актов (PP-B)
# кадр; паста (HANDS.md); высота цифр, мм; строк со словами; чьи слова; сдвиг наклона; густота; уровни шести шкал; разброс
P = {
 'A': dict(f='AD1', ink='#1f2f7c', h=4.0, rows=0, lv=(6, 6, 4, 5, 6, 6), sd=.8),
 'E': dict(f='EM1', ink='#1a1a1a', h=3.4, rows=2, lv=(5, 6, 4, 6, 7, 5), sd=.9, dark=1, slant=.12),
 'D': dict(f='DN1', ink='#2a3050', h=4.8, rows=2, lv=(5, 5, 4, 5, 4, 7), sd=.9, slant=.16, say={9: 0}),
 'K': dict(f='KT1', ink='#33338c', h=3.7, rows=0, lv=(6, 6, 3, 5, 5, 6), sd=.7, slant=.52),
 'L': dict(f='LE1', ink='#4a4a4a', h=4.0, rows=2, lv=(6, 6, 4, 4, 4, 5), sd=.9, dark=1, pencil=1, say={1: 0}),
 'M': dict(f='MS1', ink='#24508f', h=3.3, rows=2, lv=(6, 8, 3, 4, 8, 6), sd=1.1, slant=.08, say={2: 0}),
 'N': dict(f='NQ1', ink='#1b2a6e', h=4.4, rows=2, lv=(8, 7, 2, 3, 6, 8), sd=.5, slant=-.05, say={3: 0}),
 'G': dict(f='GQ1', ink='#2a52b5', h=4.1, rows=3, lv=(7, 6, 4, 5, 4, 7), sd=.8, say={4: 0, 8: 1, 9: 2}, fix={4: {0: 7}, 8: {0: 2}, 9: {0: 3, 3: 9}}),
}
BOX = {b['id']: b for b in json.load(open(os.path.join(O, 'form_boxes.json')))['boxes']}


def ink_of(path, dark):
    g = cv2.imread(path).astype(np.float32) / 255; r = g[..., 2] if not dark else g.mean(2)
    bg = blur(cv2.morphologyEx(blur(r, 2), cv2.MORPH_CLOSE, E(45)), 40); d = 1 - r / bg
    a = np.clip((d - (.10 if dark else .14)) / (.42 if dark else .46), 0, 1)
    if not dark: a *= np.clip((blur(g.max(2) - g.min(2), 1.5) - .05) / .10, 0, 1); a = np.maximum(a, cv2.morphologyEx(a, cv2.MORPH_CLOSE, E(3)) * .94)
    _, lab, st, _ = cv2.connectedComponentsWithStats((a > .22).astype(np.uint8)); keep = st[:, 4] >= 12; keep[0] = False
    return a * cv2.dilate(keep[lab].astype(np.uint8), E(3))


def split(on, n):
    """n отрезков по самым широким пустым промежуткам"""
    e = np.flatnonzero(np.diff(np.r_[False, on, False].astype(int))); seg = [[p, q] for p, q in zip(e[::2], e[1::2])]
    while len(seg) > n:
        i = int(np.argmin([seg[i + 1][0] - seg[i][1] for i in range(len(seg) - 1)])); seg[i][1] = seg[i + 1][1]; del seg[i + 1]
    assert len(seg) == n, (n, seg); return seg


def rows_of(a, n):
    """строки идут с лёгким уклоном — выровнять кадр, затем резать; хвосты соседней строки отсекаются по связным частям"""
    best = (0, 0)
    for d in np.arange(-2.5, 2.51, .25):
        r = cv2.warpAffine(a, cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0] / 2), d, 1), a.shape[::-1]); s = (np.diff(blur(r, 2).sum(1)) ** 2).sum()
        if s > best[0]: best = (s, d)
    a = cv2.warpAffine(a, cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0] / 2), best[1], 1), a.shape[::-1], flags=cv2.INTER_CUBIC); a = np.clip(a, 0, 1)
    k = cv2.morphologyEx((a > .3).astype(np.uint8), cv2.MORPH_CLOSE, E(6)); _, lab, st, cen = cv2.connectedComponentsWithStats(k)
    big = [i for i in range(1, len(st)) if st[i, 4] > 120]; y = np.array([cen[i][1] for i in big]); o = np.argsort(y); c = np.linspace(y.min(), y.max(), n)
    w = np.array([st[i, 4] for i in big], float) ** .5
    for _ in range(60):
        g = np.abs(y[:, None] - c[None]).argmin(1); c = np.array([np.average(y[g == j], weights=w[g == j]) if (g == j).any() else c[j] for j in range(n)])
    out = []
    for j in range(n):
        m = np.zeros(a.shape, np.uint8)
        for i in range(1, len(st)):
            if np.abs(cen[i][1] - c).argmin() == j: m[lab == i] = 1
        ys = np.flatnonzero(m.any(1)); out.append((a * cv2.dilate(m, E(2)))[max(ys[0] - 4, 0):ys[-1] + 5])
    return out


def trim(c):
    xs = np.flatnonzero((c > .25).any(0)); ys = np.flatnonzero((c > .25).any(1)); return c[max(ys[0] - 3, 0):ys[-1] + 4, max(xs[0] - 3, 0):xs[-1] + 4]


def base_of(c, dig=False):
    """низ букв; у цифр — просто нижний край"""
    if dig: return int(np.flatnonzero((c > .3).any(1))[-1])
    n = blur((c > .35).sum(1).astype(np.float32).reshape(-1, 1), 1.5)[:, 0]; r = np.flatnonzero(n >= n.max() * .5); return int(r[-1])


def one(c):
    """галочка — одна черта, без точек рядом"""
    k = cv2.dilate((c > .2).astype(np.uint8), E(1)); _, lab, st, _ = cv2.connectedComponentsWithStats(k); return trim(c * (lab == 1 + np.argmax(st[1:, 4])))


_H = {}


def hand(k):
    if k in _H: return _H[k]
    p = P[k]; a = ink_of(os.path.join(D, f'hand/nb3_HW-{p["f"]}.jpg'), p.get('dark')); R = rows_of(a, 6 + p['rows'])
    cut = lambda r, n: [r[:, max(s - 3, 0):q + 4] for s, q in split((r > .3).any(0), n)]
    names = cut(R[0], 4); nums = [cut(R[1], 12), cut(R[2], 12)]; say = [trim(r) for r in R[3:3 + p['rows']]]; ticks = [one(t) for r in R[-3:] for t in cut(r, 10)]
    dh = np.median([trim(x).shape[0] for x in nums[0][:9]]); s = p['h'] * MM / dh
    _H[k] = dict(names=[trim(x) for x in names], nums=[[trim(x) for x in r] for r in nums], say=say, ticks=ticks, s=s); return _H[k]


def vary(c, rng, k=1., sl=0.):
    b = base_of(c); g = 30 + int(abs(sl) * c.shape[0]); c = cv2.copyMakeBorder(c, 24, 24, g, g, cv2.BORDER_CONSTANT); b += 24; H, W = c.shape
    yy, xx = np.mgrid[:H, :W].astype(np.float32); sh = rng.uniform(-.07, .07) * k - sl
    wob = lambda s, v: (lambda n: n / (np.abs(n).max() + 1e-6) * v * k)(blur(rng.normal(0, 1, (H, W)).astype(np.float32), s))
    mx = (xx - W / 2) / (1 + rng.uniform(-.07, .08) * k) + W / 2 + sh * (yy - b) + wob(26, 2.6); my = (yy - b) / (1 + rng.uniform(-.06, .08) * k) + b + wob(30, 2.4)
    return np.clip(cv2.remap(c, mx, my, cv2.INTER_CUBIC), 0, 1)


def put(a, c, x, y, s, rot=0., press=1., mid=False, dig=False):
    """x — левый край, y — линия под буквами; mid — центр"""
    if rot: c = cv2.warpAffine(cv2.copyMakeBorder(c, 14, 14, 8, 8, cv2.BORDER_CONSTANT), cv2.getRotationMatrix2D((c.shape[1] / 2, c.shape[0] / 2), rot, 1), (c.shape[1] + 16, c.shape[0] + 28), flags=cv2.INTER_CUBIC)
    b = base_of(c, dig) * s; r = cv2.resize(np.clip(c, 0, 1), None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); r = np.clip(r, 0, 1)
    X, Y = (int(x - r.shape[1] / 2), int(y - r.shape[0] / 2)) if mid else (int(x), int(y - b)); v = a[Y:Y + r.shape[0], X:X + r.shape[1]]; np.maximum(v, r[:v.shape[0], :v.shape[1]] * press, out=v)


FORM = cv2.imread(os.path.join(O, 'form_print.png')).astype(np.float32) / 255; H0, W0 = FORM.shape[:2]


def sheet(k, day):
    blank = k == 'blank'; seed = 3101 if blank else 1000 + 'AEDKLMNG'.index(k) * 100 + day; rng = np.random.default_rng(seed)
    M = cv2.getRotationMatrix2D((W0 / 2, H0 / 2), rng.normal(0, .07), 1); M[:, 2] += rng.normal(0, 4, 2)                             # бланк на листе сидит не идеально
    warp = lambda x, v: cv2.warpAffine(x, M, (W0, H0), flags=cv2.INTER_CUBIC, borderValue=v); pr = np.clip(warp(FORM, (1, 1, 1)), 0, 1)
    a = np.zeros((H0, W0), np.float32); col2 = []
    if not blank:
        p, h = P[k], hand(k); s = h['s']; sl = p.get('slant', 0.); b = lambda i: BOX[i]; press = rng.uniform(.84, 1)
        line = lambda i: b(i)['y'] + b(i)['h'] - rng.uniform(5, 13)
        put(a, vary(h['nums'][rng.integers(2)][day - 1], rng, .9, sl), b('day')['x'] + rng.uniform(52, 92) * CSS, line('day'), s * 1.12, press=press, dig=True)
        ok = [0, 1, 3] if k == 'K' else [0, 1, 2, 3]                                                                              # у Кейт третье имя — с чертой под «ш»
        put(a, vary(h['names'][ok[rng.integers(len(ok))]], rng, .8, sl), b('name')['x'] + rng.uniform(12, 70) * CSS, line('name'), s * 1.05, rot=rng.uniform(-.5, 1.0), press=press)
        lv = [int(np.clip(round(v + rng.normal(0, p['sd'])), 1, 10)) for v in p['lv']]
        if day == 3: lv[2] = min(lv[2] + 1, 10)
        for r, v in p.get('fix', {}).get(day, {}).items(): lv[r] = v
        order = rng.permutation(30)
        for r, v in enumerate(lv):
            c = b(f'c{r}_{v}'); t = vary(h['ticks'][order[r]], rng, 1.3, sl * .45); ts = 6.6 * MM / np.median([x.shape[1] for x in h['ticks']]) * rng.uniform(.88, 1.16) * (1.12 if k in 'DG' else .84 if k in 'ME' else 1)
            put(a, t, c['x'] + c['w'] / 2 + rng.normal(6, 11), c['y'] + c['h'] / 2 + rng.normal(0, 13), ts, rot=rng.uniform(-4, 4), press=press * rng.uniform(.9, 1), mid=True)
        if day in p.get('say', {}):
            x = h['say'][p['say'][day]]; put(a, vary(x, rng, .3, sl), b('add1')['x'] + rng.uniform(8, 20) * CSS, line('add1'), s, press=press)
        if k == 'G':                                                                                                               # пометка координатора вверху, другой рукой и пастой
            e = hand('E'); z = np.zeros_like(a); put(z, vary(e['say'][day % 2], rng, .35, P['E']['slant']), rng.uniform(80, 150) * CSS, rng.uniform(56, 66) * CSS, e['s'] * .95, rot=rng.uniform(-.2, .9), press=rng.uniform(.88, 1)); col2 = [(z, bgr(P['E']['ink']))]
        a = warp(a, 0)
    fr = list('12345'); ka, kb = rng.choice(fr, 2, replace=False); ta, tb = rng.choice(list('nrhv'), 2); pa, pb = (.45, .2) if blank else (rng.uniform(.55, .85), rng.uniform(.25, .45))
    g = wear_add.turn(wear_add.sheet(ka, W0, H0), ta) ** pa * wear_add.turn(wear_add.sheet(kb, W0, H0), tb) ** pb; lo = blur(g, 30); wear = g / lo * lo ** .62
    grain = blur(rng.normal(0, 1, (H0, W0)).astype(np.float32), 1.2); grain /= grain.std(); fib = blur(rng.normal(0, 1, (H0, W0)).astype(np.float32), 4); fib /= fib.std()
    col = TONE * (pr * .97 + .03) * (np.clip(wear, .6, 1.06) * (1 + .006 * grain + .004 * fib))[..., None]; hh = np.zeros((H0, W0), np.float32)
    toner = 1 - pr.mean(2); col *= (1 + .05 * toner * np.clip(grain, -2, 2))[..., None]
    for z, c in ([(a, bgr(P[k]['ink']))] if not blank else []) + col2:
        z = np.clip(z, 0, 1); pen = not blank and P[k].get('pencil')
        if pen: den = np.clip(z * (.92 + .15 * np.clip(grain * .8 + fib * .4, -1.6, 1.3)), 0, 1) * .95                                # графит ложится на зерно
        else: den = z * (.93 + .05 * np.clip(grain, -1.5, 1.5)); hh -= .010 * blur(z, 1.5)
        col = col * (1 - den[..., None] * (1 - c / TONE))
    h = .5 + np.clip((blur(g, 1.2) - blur(g, 9)) / .05, -1.5, 1.5) * .056 + np.clip(blur(lo, 8) - 1, -.1, .1) * .44 + .0022 * grain + .0022 * fib + hh
    pad = 12; al = np.zeros((H0, W0), np.float32)                                                                                  # край — резаный, чуть живой
    e = lambda n: blur(rng.normal(0, 1, (1, n)).astype(np.float32), 160)[0] * 22 + 3 + rng.uniform(0, 2); yy, xx = np.mgrid[:H0, :W0].astype(np.float32)
    dd = np.minimum(np.minimum(xx - e(H0)[:, None], W0 - 1 - e(H0)[:, None] - xx), np.minimum(yy - e(W0)[None], H0 - 1 - e(W0)[None] - yy)); cr = 7.
    cxy = [(cr, cr), (W0 - 1 - cr, cr), (cr, H0 - 1 - cr), (W0 - 1 - cr, H0 - 1 - cr)]; al = np.clip(dd + .5, 0, 1)
    n = normal_map(h, REL); lit = np.clip(n @ LIGHT, 0, 1) / LIGHT[2]; o = os.path.join(FIN, f'q_{k}_{day:02d}' if not blank else 'q_blank'); kk = al[..., None]
    cv2.imwrite(o + '.png', np.dstack([u8(col), u8(al)])); cv2.imwrite(o + '_height.png', (np.clip(h, 0, 1) * 65535).astype(np.uint16)); cv2.imwrite(o + '_normal.png', u8(n[..., ::-1] * .5 + .5))
    cv2.imwrite(o + '_lit.png', np.dstack([u8(col * lit[..., None]), u8(al)]))
    cv2.imwrite(o + '_on_desk.jpg', u8(col * lit[..., None] * kk + np.float32([40, 47, 58]) / 255 * (1 - kk)), [cv2.IMWRITE_JPEG_QUALITY, 93]); print(os.path.basename(o), '' if blank else lv)


def check():
    out = []
    for k in P:
        h = hand(k); a = np.zeros((760, 2480), np.float32); s = h['s']; x = 20
        for c in h['names']: put(a, c, x, 90, s); x += int(c.shape[1] * s) + 60
        for r in range(2):
            x = 20
            for c in h['nums'][r]: put(a, c, x, 190 + r * 90, s, dig=True); x += 130
        for i, c in enumerate(h['say']): put(a, c, 20 + (i % 2) * 1220, 390 + (i // 2) * 90, s)
        for i, c in enumerate(h['ticks']): put(a, c, 50 + (i % 15) * 160, 580 + (i // 15) * 110, 6.6 * MM / np.median([t.shape[1] for t in h['ticks']]), mid=True)
        out.append(1 - a[..., None] * (1 - bgr(P[k]['ink'])))
    cv2.imwrite(os.path.join(O, 'hands_check.jpg'), u8(np.vstack(out)))


if __name__ == '__main__':
    for x in sys.argv[2:]:
        if x == 'hands': check()
        elif x == 'blank': sheet('blank', 0)
        elif x == 'all':
            for k in P:
                for d in range(1, 13): sheet(k, d)
            sheet('blank', 0)
        else: sheet(x[0], int(x[1:]))
