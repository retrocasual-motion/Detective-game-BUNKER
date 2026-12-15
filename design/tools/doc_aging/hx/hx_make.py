"""Пара бланков HX-MED-03 № 0589/08: сборка двух вещей.   python -X utf8 hx_make.py <media>/probes/doc_aging

  r26-5 — переписанный лист (папка Адама, клапан): бледно-голубая бумага, синяя паста, два отверстия, замятый левый нижний угол;
  r991-20 — ксерокопия подлинника (пачка П-02): чёрно-белая, чистые сгибы вчетверо, потёртые края, «МК-02» и «К.У.» чёрной ручкой.
Вид бланка — как на кадрах Дэна 24-03 и 24-04 (A-311). Знак в шаблоне бланка — крошечная картинка: напечатался серым пятном,
формы не видно ни на бумаге, ни на копии (L915, F107).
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
    """печать бланка: множитель цвета бумаги (1 — чисто); знак — круглое мутное пятно"""
    g = cv2.resize(cv2.imread(os.path.join(O, 'form.png')), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x, y, w = (int(v) for v in C['mk'][:3]); yy, xx = np.mgrid[:w, :w] / w - .5; rr = np.hypot(xx, yy)
    z = np.clip((.47 - rr) / .20, 0, 1); z = z * z * (3 - 2 * z) * .60 * (1 + .10 * noise(2, 12, (w, w)) + .05 * noise(3, 3, (w, w))) * (1 + .09 * noise(4, .9, (w, w)))
    g[y:y + w, x:x + w] *= 1 - np.clip(z, 0, 1)[..., None] * (1 - np.float32([.36, .35, .33]))
    n = (1 - .10 * np.clip(noise(6, 1.2), 0, 2)) * (1 - .05 * np.clip(noise(7, 60), 0, 2)); return blur(1 - (1 - g) * n[..., None], .55)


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
    V = C['date'][0] + 62 * MM; at = lambda c, dy: (V + 12 + R(14), C[c][1] + dy * MM + R(5))
    put(a, f % 'no', C['no'][0] + 14 + R(6), C['no'][1] - 7 + R(2), S * .95)
    for c in ('date', 'size', 'bp', 'temp', 'cmp'): put(a, f % c, *at(c, 6.5 if c == 'cmp' else 7.4), rot=R(.5))
    ck = 'ck1' if k == 'n' else 'ck2'; x, y = C[ck][0] + 2 * MM, C[ck][1] + C[ck][3] / 2; put(a, f % 'x', x - 29 + R(3), y + 29 + R(3), .56, base='b')
    if k == 'n': put(a, f % 'al', *at('al', 8.6), rot=.4)
    else:
        put(a, f % 'al1', *at('al', 9.2)); put(a, f % 'al2', V + 14, C['al'][1] + 18.2 * MM)
        put(a, f % 'dp1', C['dp'][0] + 96 * MM, C['dp'][1] + 18 * MM); X, Y, w, h = put(a, f % 'dp2', V + 10, C['dp'][1] + 28 * MM)
        t = np.linspace(0, 1, 90); px = X + w * (.628 + .345 * t); py = Y + h * .80 + 5 - 9 * t + 2.2 * np.sin(t * 5 + .6)     # черта под «препаратов» — одним ходом
        u = np.zeros((H, W), np.uint8)
        for i in range(89): cv2.line(u, (int(px[i] * 16), int(py[i] * 16)), (int(px[i + 1] * 16), int(py[i + 1] * 16)), 255, 6 if .08 < t[i] < .86 else 4, cv2.LINE_AA, 4)
        np.maximum(a, blur(u.astype(np.float32) / 255, .7), out=a)
    sg = C['sg']; put(a, f % 'name', V + 8, sg[1] + 12.4 * MM + R(5), width=S * 469 * (1 if k == 'o' else 1.03))
    q = a * 0; put(q, 'signatures/kate_sig_K2-%s.png' % ('2' if k == 'o' else '6'), sg[0] + (116 if k == 'o' else 121) * MM, sg[1] + (20.6 if k == 'o' else 21.4) * MM, width=37 * MM, base='b')
    q = np.clip(cv2.dilate(q, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) ** .55, 0, 1)                         # подпись — тем же стержнем, что строки
    return np.clip(np.maximum(a, q), 0, 1)


def out(name, col, al, hgt, rep):
    n = normal_map(hgt, REL); lit = np.clip(n @ LIGHT, 0, 1) / LIGHT[2]; o = os.path.join(FIN, name); k = al[..., None]
    cv2.imwrite(o + '.png', np.dstack([u8(col), u8(al)])); cv2.imwrite(o + '_height.png', (np.clip(hgt, 0, 1) * 65535).astype(np.uint16))
    cv2.imwrite(o + '_normal.png', u8(n[..., ::-1] * .5 + .5)); cv2.imwrite(o + '_lit.png', np.dstack([u8(col * lit[..., None]), u8(al)]))
    cv2.imwrite(o + '_on_desk.jpg', u8(col * lit[..., None] * k + np.float32([40, 47, 58]) / 255 * (1 - k)), [cv2.IMWRITE_JPEG_QUALITY, 94])
    rep.update(size=[W, H], px_per_mm=round(MM, 2)); json.dump(rep, open(o + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(name, rep)


def wear(a, sa, b, sb):
    g = worn(a, W, H) ** sa * worn(b, W, H) ** sb; lo = blur(g, 47); return np.clip(g / lo * lo ** .62, .6, 1.06), g, lo


def lay(paper, toner, pen, ink):
    c = paper * (toner if toner.ndim == 3 else 1 - toner[..., None] * (1 - np.float32([.17, .16, .16]))); e = pen[..., None] * (.89 + .07 * np.clip(noise(21, 2.5), -1.5, 1) - .05 * np.clip(noise(22, .8) - 1, 0, 2))[..., None]
    return c * (1 - e) + np.float32(ink) / 255 * e * (.55 + .45 * paper.mean(2, keepdims=True))


def lib(p, rot=False):
    g = cv2.imread(LIB + p, 0).astype(np.float32); g = np.rot90(g).copy() if rot else g; return g


def rewritten(F):
    pen = entries('n'); wr, g, lo = wear('2r', .70, '4h', .35)
    paper = np.ones((H, W, 3), np.float32) * np.float32([.948, .936, .918]) * (1 + .006 * noise(31, .8))[..., None]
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
    subprocess.run([sys.executable, '-X', 'utf8', os.path.join(os.path.dirname(HERE), 'punch_holes.py'), tmp + '.png', tmp + 'o.png', '--seed', '9', '--x', '9.2', '--relief', str(REL)], check=True)
    z = cv2.imread(tmp + 'o.png', -1).astype(np.float32) / 255; h = cv2.imread(tmp + 'o_height.png', -1).astype(np.float32) / 65535
    out('r26-5', z[..., :3], al * z[..., 3], h, dict(лист='26 п. 5, переписанный', бумага='почти белая, холодный тон (как на 24-03)', рука='KH1 другими экземплярами, KJ4, K2-6'))


def smudge(g0, x, y, w, hh, rot, k, sd):
    """бледный мазок пальца в графите: зерно — кусок HF-W14aa, форма — смазанный овал; множитель цвета"""
    Y, X = np.mgrid[:H, :W].astype(np.float32); a = np.deg2rad(rot); u = ((X - x * MM) * np.cos(a) + (Y - y * MM) * np.sin(a)) / MM; v = (-(X - x * MM) * np.sin(a) + (Y - y * MM) * np.cos(a)) / MM
    q = np.hypot(u / w, v / hh) + .16 * noise(sd, 34) + .07 * noise(sd + 1, 10) + .18 * np.clip(v / hh, 0, 1); m = np.clip((1.05 - q) / .80, 0, 1); m = m * m * (3 - 2 * m)
    t = g0 / blur(g0, 40); t = np.clip((1.02 - t) / .16, 0, 1.6); t = np.resize(np.tile(t, (2, 2)), (H, W)) if t.shape != (H, W) else t
    return 1 - m * k * (.45 + .55 * t)


def copy(F, sm=False):
    pen = entries('o'); F = np.clip((1 - F.mean(2)) / .80, 0, 1)
    d = np.clip(F * .92 + (1 - F) * pen * .86, 0, 1); d = cv2.GaussianBlur(d, (0, 0), 1.1); d = np.clip((d - .10) * 1.28, 0, 1)   # второе поколение тонера
    M = cv2.getRotationMatrix2D((W / 2, H / 2), -.45, .992); M[:, 2] += (9, -14); d = cv2.warpAffine(d, M, (W, H), flags=cv2.INTER_CUBIC)
    d = np.clip(d, 0, 1) * (1 - .16 * np.clip(noise(41, 1.0), 0, 2)) * (1 - .07 * np.clip(noise(42, 50), -1, 2))
    r = np.random.default_rng(43); sp = np.zeros((H, W), np.float32)                                              # мушки стекла и барабана
    for _ in range(45): cv2.circle(sp, (int(r.integers(20, W - 20)), int(r.integers(20, H - 20))), int(r.choice([1, 1, 1, 2, 3], p=[.35, .25, .2, .15, .05])), float(r.uniform(.25, .8)), -1)
    yy = np.arange(H)[:, None]; edge = H - 7.5 * MM + 6 * np.sin(np.arange(W) / 700)[None]; strip = np.clip((yy - edge) / 14, 0, 1) * (.46 + .035 * noise(44, .9) + .05 * noise(45, 120))   # крышка: серая полоса внизу
    bg = .012 + .005 * np.clip(noise(46, 140), -1, 2); mk = np.zeros((H, W), np.uint8)
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(mk); ImageDraw.Draw(im).text((W - 46 * MM, H - 14.6 * MM), 'МК-02', font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf', int(3.6 * MM)), fill=255); mk = blur(np.asarray(im).astype(np.float32) / 255, .9)
    tn = np.clip(np.maximum.reduce([d, blur(sp, .8), strip, mk * .85]) + bg, 0, 1)
    # сгибы вчетверо — чистые: библиотека TL-289 (белые протёртые заломы, лёгкая помятость), без графита и пыли; перекрёсток — чуть ниже середины, строки графы целы
    cx, cy = int(W * .497), int(149.9 * MM) + 20; L = lib('fold/TL-289.png')[:, :1925]; L /= np.median(L); ph, pw = L.shape; z = blur(L, 3)
    lx = int(np.argmax(z.mean(0)[int(pw * .4):int(pw * .6)]) + pw * .4); ly = int(np.argmax(z.mean(1)[int(ph * .4):int(ph * .6)]) + ph * .4)
    mx = np.interp(np.arange(W), [0, cx, W - 1], [30, lx, pw - 30]).astype(np.float32); my = np.interp(np.arange(H), [0, cy, H - 1], [30, ly, ph - 30]).astype(np.float32)
    G = cv2.remap(L, np.tile(mx, (H, 1)), np.tile(my[:, None], (1, W)), cv2.INTER_CUBIC)
    Y, X = np.mgrid[:H, :W].astype(np.float32); wob = lambda sd: 2.4 * noise(sd, 46) + .9 * noise(sd + 50, 9); dx, dy = (X - cx - wob(47)) / MM, (Y - cy - wob(48)) / MM; dc = np.hypot(dx, dy)
    ex = lambda t, w, k=1.3: np.exp(-(np.abs(t) / w) ** k); near = np.maximum(ex(dx, 2.6, 2), ex(dy, 2.6, 2))
    ln = np.clip((G / blur(G, 22) - 1.05) / .16, 0, 1) * near; f = noise(49, 1.6) * .6 + noise(50, 4) * .5                     # ln — сама протёртая линия с библиотечного листа
    core = np.clip(1.5 - dc / 1.5 + .55 * f, 0, 1); thin = np.clip(1.15 - np.minimum(np.abs(dx), np.abs(dy)) / .16 + .45 * f, 0, 1)
    lost = blur(np.clip(np.maximum.reduce([ln * .42, thin * .55, core]), 0, 1), .7); tn *= 1 - .90 * lost                 # тонер стёрся только на самом заломе
    cr = blur(G * (1 - near) + near * blur(G, 30), 9); cr = np.clip(cr / blur(cr, 120), .95, 1.04)                       # помятость листа — мягкая, без пятен
    # свет на сложенном листе: четверти лежат под разным наклоном; у залома — светлая кромка и узкая тень рядом
    tilt = lambda t, near_, far: np.sign(t) * (near_ * np.exp(-np.abs(t) / 9) + far * np.exp(-np.abs(t) / 45))
    soft = lambda t: np.tanh(t / .25) * np.abs(tilt(t, .034, .016))
    sh = .972 * (1 + soft(dx) * 1.25) * (1 - soft(dy) * 1.25) * (1 - .36 * ex(dx + .42, .34)) * (1 - .38 * ex(dy - .44, .36)) * (1 - .10 * ex(dx + 1., 1.7)) * (1 - .09 * ex(dy - 1.1, 1.8))
    wr, g, lo = wear('4r', .30, '1h', .15); paper = np.ones((H, W, 3), np.float32) * np.float32([.934, .946, .951]) * (1 + .006 * noise(52, .8))[..., None]
    ku = np.zeros((H, W), np.float32); put(ku, 'hx/n_ku.png', W - 31 * MM, H - 11.4 * MM, .35)
    col = lay(paper, tn, np.zeros((H, W), np.float32), PEN['black']); col = col * (1 - ku[..., None] * .93) + np.float32(PEN['black']) / 255 * ku[..., None] * .93
    col *= (wr * cr ** .30 * sh)[..., None]; k = .55 * lost[..., None]; col = col * (1 - k) + k * np.float32([.925, .94, .948]) * (1 + .035 * np.clip(noise(53, 1.1), -1.5, 1.5))[..., None]
    h = .5 + np.clip((blur(g, 1.9) - blur(g, 14)) / .05, -1.5, 1.5) * .014 + (cr - 1) * .80
    h += .095 * ex(dx, .55) - .105 * ex(dy, .60) + .030 * ex(dx, 3.5) - .032 * ex(dy, 3.5) - .02 * blur(core, 3)     # одна складка гребнем, вторая впадиной
    # края пожившие: кромка чуть неровная и мягкая, углы сбиты, у концов сгибов — надрывы; узкая примятость вдоль края
    ed = np.minimum.reduce([X, W - 1 - X, Y, H - 1 - Y]) / MM; n1, n2, n3 = noise(60, 26), noise(61, 5), noise(62, 110)
    bite = .10 + .022 * n1 + .022 * n2 + .05 * np.clip(n3, 0, 2) + .28 * np.clip(n1 - 2.1, 0, 1)
    for (u, v), r in {(0, 0): 1.9, (1, 0): 2.6, (0, 1): 2.3, (1, 1): 1.6}.items():
        q = np.hypot(np.clip(r - np.abs(X - u * (W - 1)) / MM, 0, None), np.clip(r - np.abs(Y - v * (H - 1)) / MM, 0, None)) - r; ed = np.where(q > -r, np.minimum(ed, -q), ed)
    for t, e_, dep in ((dx, Y, 2.6), (dx, H - 1 - Y, 1.7), (dy, X, 1.5), (dy, W - 1 - X, 3.1)):                          # надрывы на концах сгибов: узкий клин
        ee = e_ / MM; bite = np.maximum(bite, np.where((ee < dep) & (np.abs(t) < .30 * (1 - ee / dep) + .03), 9, 0))
    al = blur(np.clip((ed - bite) * MM / 1.6 + .5, 0, 1), .6)
    rim = np.clip(1 - (ed - bite) / (1.5 + .45 * np.clip(n3, -1.6, 2)), 0, 1) ** 1.6; wv = noise(63, 20) * np.exp(-np.clip(ed, 0, None) / 3.2)
    col *= ((1 - .13 * rim * (1 + .35 * n2)) * (1 + .034 * np.clip(wv, -2, 2)))[..., None]; col = col + (rim * .06)[..., None] * (np.float32([.80, .83, .84]) - col); h += .030 * wv - .05 * rim
    for (u, v), s_, d_ in (((1, 0), 12., .9), ((0, 1), 17., 1.)):                                                         # два угла загибали: чистый залом наискось
        c_ = (np.abs(X - u * (W - 1)) + np.abs(Y - v * (H - 1)) * 1.22) / MM - s_ - .22 * noise(64 + int(s_), 34)
        col *= ((1 - .24 * d_ * ex(c_ - .28, .24)) * (1 + .030 * ex(c_ + .1, .2)) * (1 - .045 * d_ * (np.tanh(-c_ / .25) + 1) / 2))[..., None]; h += d_ * (.05 * ex(c_, .45) + .015 * np.clip(-c_ / 6, 0, 1))
    if sm:                                                                                                               # вариант: след пальца в графите у правого края (намёк F69)
        g0 = cv2.resize(lib('graphite_ink/HF-W14aa.png', True), (W, H), interpolation=cv2.INTER_AREA); g0 = np.roll(g0, (int(28 * MM), int(76 * MM)), (0, 1))
        col *= (smudge(g0, 197, 196, 6.2, 9.5, 24, .24, 80) * smudge(g0, 189, 210, 4.6, 6, 30, .11, 84))[..., None]
    out('r991-20' + ('_g' if sm else ''), np.clip(col, 0, 1), al, h, dict(лист='L991 л. 20, ксерокопия подлинника', перекрёсток_мм=[round(cx / MM, 1), round(cy / MM, 1)], сгибы='TL-289, без графита', рука='KH1, K2-2; «К.У.» — KJ4'))


if __name__ == '__main__':
    F = form(); w = sys.argv[2:] or ['n', 'o']
    if 'n' in w: rewritten(F)
    if 'o' in w: copy(F)
    if 'g' in w: copy(F, True)
