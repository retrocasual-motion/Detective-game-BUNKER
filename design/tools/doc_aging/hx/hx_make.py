"""Пара бланков HX-MED-03 № 0589/08: сборка двух вещей.   python -X utf8 hx_make.py <media>/probes/doc_aging

  r26-5 — переписанный лист (папка Адама, клапан): бледно-голубая бумага, синяя паста, два отверстия, замятый левый нижний угол;
  r991-20 — ксерокопия подлинника (пачка П-02): чёрно-белая, сгибы вчетверо с графитной пылью, «МК-02» и «К.У.» чёрной ручкой.
Бланк размножали на ксероксе: мелкий знак залит тонером в серое пятно — формы не видно ни на бумаге, ни на копии (L915).
Прежде — hx_form.py и hx_hand.py. Выход: hx/final/<имя>.png (RGBA), _height, _normal, _lit, _on_desk.jpg."""
import json, os, subprocess, sys
import cv2, numpy as np
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from sheets_hand_final import worn, blur, u8, E, LIGHT  # noqa: E402
from assemble import normal_map  # noqa: E402
O = os.path.join(D, 'hx'); FIN = os.path.join(O, 'final'); os.makedirs(FIN, exist_ok=True)
LIB = 'E:/Projects/bunker-media/references/traces/library/'
W, H = 2480, 3508; MM = W / 210; C = json.load(open(os.path.join(O, 'form.json'))); REL = 6.0
S = .52                                                   # рука: px вырезки → px листа (цифра 4,3 мм, строчная 2,9 мм)
PEN = {'blue': (0x8c, 0x33, 0x33), 'black': (44, 38, 36)}


def noise(seed, s, shape=(H, W)):
    n = blur(np.random.default_rng(seed).normal(0, 1, shape).astype(np.float32), s); return n / n.std()


def form():
    """плотность тонера бланка 0..1: серые полосы — растром, знак — залитое пятно"""
    g = cv2.resize(cv2.imread(os.path.join(O, 'form.png')), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    d = np.clip((1 - g.mean(2)) / .66, 0, 1); x, y, w = (int(v * MM) for v in (25, 17.4, 10)); m = (slice(y - 30, y + w + 30), slice(x - 30, x + w + 30))
    q = (blur(d[m], 11) + .022 * noise(5, 5, d[m].shape) + .012 * noise(4, 1.5, d[m].shape)) > .17            # линии знака сплылись: пятно с рваным краем
    q = cv2.morphologyEx(q.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61)))
    v = noise(3, 1.1, q.shape); z = blur(q.astype(np.float32), 1.0) * np.clip(.66 + .07 * noise(2, 14, q.shape) - .10 * np.clip(v - 1.1, 0, 3) * 3, .12, 1); d[m] = np.clip(z, 0, 1)
    bar = (d > .03) & (d < .25); bar[m] = False; yy, xx = np.mgrid[:H, :W]
    dots = ((np.sin((xx + yy) * .74) + np.sin((xx - yy) * .74)) > .95) * .42; d = np.where(bar, blur(dots.astype(np.float32), .6), d)
    return blur(d * (1 - .10 * np.clip(noise(6, 1.2), 0, 2)) * (1 - .05 * np.clip(noise(7, 60), 0, 2)), .55)


def put(a, name, x, y, sc=S, rot=0., width=None, base='o'):
    """вырезка руки: x — левый край, y — линия строки (низ строчных)"""
    r = cv2.imread(os.path.join(D, name), -1)[..., 3].astype(np.float32) / 255; sc = width / r.shape[1] if width else sc
    r = cv2.copyMakeBorder(r, 8, 8, 8, 8, cv2.BORDER_CONSTANT)
    if rot: r = cv2.warpAffine(r, cv2.getRotationMatrix2D((r.shape[1] / 2, r.shape[0] / 2), rot, 1), r.shape[::-1], flags=cv2.INTER_CUBIC)
    r = cv2.resize(r, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    p = (r[:, :max(int(r.shape[1] * .3), 20)] > .3).sum(1); low = np.nonzero(p > p.max() * .5)[0][-1] if base == 'o' else r.shape[0]
    X, Y = int(x), int(y - low); v = a[Y:Y + r.shape[0], X:X + r.shape[1]]; np.maximum(v, r, out=v); return X, Y, r.shape[1], r.shape[0]


def entries(k):
    """k = o (подлинник) | n (переписанный): плотность чернил руки Кейт"""
    a = np.zeros((H, W), np.float32); f = 'hx/' + k + '_%s.png'; j = np.random.default_rng(3 if k == 'o' else 8); R = lambda s: j.uniform(-s, s)
    at = lambda c, dx, dy: (C[c][0] + dx * MM + R(14), C[c][1] + dy * MM + R(7))
    put(a, f % 'no', C['no'][0] + 30 + R(8), C['no'][1] - 7 + R(2), S * .95)
    for c, dx in (('date', 9), ('size', 9), ('bp', 9), ('temp', 9), ('cmp', 9)): put(a, f % c, *at(c, dx, 15.3), rot=R(.5))
    ck = 'ck1' if k == 'n' else 'ck2'; x, y = C[ck][0] + 2 * MM, C[ck][1] + C[ck][3] / 2; put(a, f % 'x', x - 29 + R(3), y + 29 + R(3), .56, base='b')
    L = C['al'][1], C['dp'][1]
    if k == 'n': put(a, f % 'al', C['al'][0] + 9 * MM, L[0] + 20 * MM - 12, rot=.4)
    else:
        put(a, f % 'al1', C['al'][0] + 5 * MM, L[0] + 20 * MM - 4); put(a, f % 'al2', C['al'][0] + 5.6 * MM, L[0] + 34 * MM - 4)
        put(a, f % 'dp1', C['dp'][0] + 5 * MM, L[1] + 33 * MM - 4); X, Y, w, h = put(a, f % 'dp2', C['dp'][0] + 6 * MM, L[1] + 47 * MM - 4)
        t = np.linspace(0, 1, 90); px = X + w * (.628 + .345 * t); py = Y + h * .80 + 5 - 9 * t + 2.2 * np.sin(t * 5 + .6)     # черта под «препаратов» — одним ходом
        u = np.zeros((H * 1, W), np.uint8)
        for i in range(89): cv2.line(u, (int(px[i] * 16), int(py[i] * 16)), (int(px[i + 1] * 16), int(py[i + 1] * 16)), 255, 6 if .08 < t[i] < .86 else 4, cv2.LINE_AA, 4)
        np.maximum(a, blur(u.astype(np.float32) / 255, .7), out=a)
    sg = C['sg']; put(a, f % 'name', sg[0] + 9 * MM, sg[1] + 17.2 * MM + R(5), width=S * 469 * (1 if k == 'o' else 1.03))
    put(a, 'signatures/kate_sig_K2-%s.png' % ('2' if k == 'o' else '6'), sg[0] + (70 if k == 'o' else 74) * MM, sg[1] + (22.6 if k == 'o' else 23.2) * MM, width=37 * MM, base='b')
    return np.clip(a, 0, 1)


def even(a, sg):
    """подпись тоньше строк — тем же стержнем: чуть шире и плотнее"""
    x, y, w, h = (int(v) for v in sg); s = (slice(y + 4, y + h + 60), slice(x + int(58 * MM), x + w)); p = a[s]
    a[s] = np.clip(cv2.dilate(p, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) ** .55, 0, 1); return a


def out(name, col, al, hgt, rep):
    n = normal_map(hgt, REL); lit = np.clip(n @ LIGHT, 0, 1) / LIGHT[2]; o = os.path.join(FIN, name); k = al[..., None]
    cv2.imwrite(o + '.png', np.dstack([u8(col), u8(al)])); cv2.imwrite(o + '_height.png', (np.clip(hgt, 0, 1) * 65535).astype(np.uint16))
    cv2.imwrite(o + '_normal.png', u8(n[..., ::-1] * .5 + .5)); cv2.imwrite(o + '_lit.png', np.dstack([u8(col * lit[..., None]), u8(al)]))
    cv2.imwrite(o + '_on_desk.jpg', u8(col * lit[..., None] * k + np.float32([40, 47, 58]) / 255 * (1 - k)), [cv2.IMWRITE_JPEG_QUALITY, 94])
    rep.update(size=[W, H], px_per_mm=round(MM, 2)); json.dump(rep, open(o + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(name, rep)


def wear(a, sa, b, sb):
    g = worn(a, W, H) ** sa * worn(b, W, H) ** sb; lo = blur(g, 47); return np.clip(g / lo * lo ** .62, .6, 1.06), g, lo


def lay(paper, toner, pen, ink):
    c = paper * (1 - toner[..., None] * (1 - np.float32([.17, .16, .16]))); e = pen[..., None] * (.89 + .07 * np.clip(noise(21, 2.5), -1.5, 1) - .05 * np.clip(noise(22, .8) - 1, 0, 2))[..., None]
    return c * (1 - e) + np.float32(ink) / 255 * e * (.55 + .45 * paper.mean(2, keepdims=True))


def lib(p, rot=False):
    g = cv2.imread(LIB + p, 0).astype(np.float32); g = np.rot90(g).copy() if rot else g; return g


def rewritten(F):
    pen = even(entries('n'), C['sg']); wr, g, lo = wear('2r', .70, '4h', .35)
    paper = np.ones((H, W, 3), np.float32) * np.float32([.935, .917, .880]) * (1 + .006 * noise(31, .8))[..., None]
    col = lay(paper, F, pen, PEN['blue']) * wr[..., None]
    h = .5 + np.clip((blur(g, 1.9) - blur(g, 14)) / .05, -1.5, 1.5) * .028 + np.clip(blur(lo, 12) - 1, -.1, .1) * .22 - .004 * blur(pen, 1.5)
    # замятый угол: мятая бумага библиотеки, только в углу; сам кончик чуть сбит
    t = lib('crumple/TL-122.png'); s = int(44 * MM); a1 = t[1850:3050, 60:1260]; a2 = np.rot90(t[300:1300, 300:1300]); cr = np.ones((s, s), np.float32)
    for z_, w_ in ((a1, 3.2), (a2, 2.4)):
        z_ = blur(cv2.resize(z_, (s, s), interpolation=cv2.INTER_AREA), 1.3); z_ = z_ / blur(z_, 60); cr *= np.clip(z_, .9, 1.08) ** w_
    yy, xx = np.mgrid[:s, :s] / s; q = np.clip(1.75 - (xx + (1 - yy)) * 1.75 + .08 * noise(33, 40, (s, s)), 0, 1); q = q * q * (3 - 2 * q)
    dg = ((xx * 44) + (1 - yy) * 44 * 1.18 - 17 - .25 * noise(34, 30, (s, s))); kn = np.exp(-(np.abs(dg) / .35) ** 1.4)          # залом: уголок загибали
    sl = (slice(H - s, H), slice(0, s)); cr = 1 + (cr - 1) * q; col[sl] *= (np.clip(cr, .78, 1.07) * (1 - .05 * (dg < 0)) * (1 - .10 * np.roll(kn, 4, 0)) * (1 + .03 * kn))[..., None]
    h[sl] += (cr - 1) * .30 + .035 * np.clip(-dg / 6, 0, 1) - .03 * kn
    al = np.ones((H, W), np.float32); e = np.zeros((H, W), np.uint8); cv2.fillPoly(e, [np.int32([(0, H - 22), (5, H - 13), (13, H - 5), (24, H), (0, H)])], 255); al *= 1 - blur(e.astype(np.float32) / 255, 1.0)
    tmp = os.path.join(O, '_p'); cv2.imwrite(tmp + '.png', u8(col)); cv2.imwrite(tmp + '_height.png', (np.clip(h, 0, 1) * 65535).astype(np.uint16))
    subprocess.run([sys.executable, '-X', 'utf8', os.path.join(os.path.dirname(HERE), 'punch_holes.py'), tmp + '.png', tmp + 'o.png', '--seed', '9', '--relief', str(REL)], check=True)
    z = cv2.imread(tmp + 'o.png', -1).astype(np.float32) / 255; h = cv2.imread(tmp + 'o_height.png', -1).astype(np.float32) / 65535
    out('r26-5', z[..., :3], al * z[..., 3], h, dict(лист='26 п. 5, переписанный', бумага='бледно-голубая HEXON', рука='KH1 другими экземплярами, KJ4, K2-6'))


def copy(F):
    pen = even(entries('o'), C['sg'])
    d = np.clip(F * .92 + (1 - F) * pen * .86, 0, 1); d = cv2.GaussianBlur(d, (0, 0), 1.1); d = np.clip((d - .10) * 1.28, 0, 1)   # второе поколение тонера
    M = cv2.getRotationMatrix2D((W / 2, H / 2), -.45, .992); M[:, 2] += (9, -14); d = cv2.warpAffine(d, M, (W, H), flags=cv2.INTER_CUBIC)
    d = np.clip(d, 0, 1) * (1 - .16 * np.clip(noise(41, 1.0), 0, 2)) * (1 - .07 * np.clip(noise(42, 50), -1, 2))
    r = np.random.default_rng(43); sp = np.zeros((H, W), np.float32)                                              # мушки стекла и барабана
    for _ in range(170): cv2.circle(sp, (int(r.integers(20, W - 20)), int(r.integers(20, H - 20))), int(r.choice([1, 1, 1, 2, 3], p=[.35, .25, .2, .15, .05])), float(r.uniform(.25, .8)), -1)
    yy = np.arange(H)[:, None]; edge = H - 7.5 * MM + 6 * np.sin(np.arange(W) / 700)[None]; strip = np.clip((yy - edge) / 14, 0, 1) * (.46 + .035 * noise(44, .9) + .05 * noise(45, 120))   # крышка: серая полоса внизу
    bg = .020 + .010 * np.clip(noise(46, 140), -1, 2); mk = np.zeros((H, W), np.uint8)
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(mk); ImageDraw.Draw(im).text((W - 46 * MM, H - 14.6 * MM), 'МК-02', font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf', int(3.6 * MM)), fill=255); mk = blur(np.asarray(im).astype(np.float32) / 255, .9)
    tn = np.clip(np.maximum.reduce([d, blur(sp, .8), strip, mk * .85]) + bg, 0, 1)
    # сгибы вчетверо: библиотека HF-W14 (графит в сгибах); перекрёсток — чуть ниже середины, строки графы целы
    cx, cy = int(W * .497), int(149.9 * MM) + 20; L = lib('graphite_ink/HF-W14aa.png', True); L = L / np.median(L); ph, pw = L.shape
    lx = int(np.argmin(blur(L, 3)[int(ph * .15):int(ph * .3)].mean(0)[int(pw * .4):int(pw * .6)]) + pw * .4); ly = int(np.argmin(blur(L, 3)[:, int(pw * .15):int(pw * .3)].mean(1)[int(ph * .4):int(ph * .6)]) + ph * .4)
    mx = np.interp(np.arange(W), [0, cx, W - 1], [14, lx, pw - 15]).astype(np.float32); my = np.interp(np.arange(H), [0, cy, H - 1], [14, ly, ph - 15]).astype(np.float32)
    G = cv2.remap(L, np.tile(mx, (H, 1)), np.tile(my[:, None], (1, W)), cv2.INTER_CUBIC); base = blur(G, 60); G = G / base * base ** .6
    Y, X = np.mgrid[:H, :W].astype(np.float32); dc = np.hypot(X - cx, Y - cy) / MM; dl = np.minimum(np.abs(X - cx - 2 * noise(47, 40)), np.abs(Y - cy - 2 * noise(48, 40))) / MM
    f = noise(49, 1.6) * .6 + noise(50, 4) * .5; lost = np.clip(1.25 - dl / .22 + .5 * f, 0, 1) * np.clip(.80 + .35 * noise(51, 70), 0, 1); core = np.clip(1.6 - dc / 1.9 + .55 * f, 0, 1)
    lost = blur(np.maximum(lost, core), .7); tn *= 1 - .93 * lost                                                 # на сгибе тонер осыпался
    wr, g, lo = wear('4r', .60, '1h', .35); paper = np.ones((H, W, 3), np.float32) * np.float32([.928, .940, .945]) * (1 + .006 * noise(52, .8))[..., None]
    ku = np.zeros((H, W), np.float32); put(ku, 'hx/n_ku.png', W - 31 * MM, H - 11.4 * MM, .35)
    col = lay(paper, tn, np.zeros((H, W), np.float32), PEN['black']); col = col * (1 - ku[..., None] * .93) + np.float32(PEN['black']) / 255 * ku[..., None] * .93
    col *= np.clip(wr * G ** .95, .35, 1.06)[..., None]; fib = core[..., None] * (.10 + .10 * np.clip(noise(53, 1.3), -1, 1))[..., None]; col = col * (1 - .5 * blur(core, 2)[..., None]) + .5 * blur(core, 2)[..., None] * np.float32([.86, .885, .895]) - fib * .5
    h = .5 + np.clip((blur(g, 1.9) - blur(g, 14)) / .05, -1.5, 1.5) * .024 + np.clip(blur(lo, 12) - 1, -.1, .1) * .20
    sg = lambda t, s, w: np.exp(-(np.abs(t) / (w * MM)) ** 1.3) * s
    h += sg(X - cx - 2 * noise(47, 40), .050, .8) - sg(Y - cy - 2 * noise(48, 40), .060, .8) - .03 * core * (1 + .5 * f)
    al = np.ones((H, W), np.float32)
    out('r991-20', np.clip(col, 0, 1), al, h, dict(лист='L991 л. 20, ксерокопия подлинника', перекрёсток_мм=[round(cx / MM, 1), round(cy / MM, 1)], рука='KH1, K2-2; «К.У.» — KJ4'))


if __name__ == '__main__':
    F = form(); w = sys.argv[2:] or ['n', 'o']
    if 'n' in w: rewritten(F)
    if 'o' in w: copy(F)
