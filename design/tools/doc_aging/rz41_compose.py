"""Вещи Мики (41): печать и рука на фотографиях раскрытых книг (NB3, страницы пустые).

Разговорник: 34–35 с её пометками (линии — кадр MK41-1, ручка #24508f, карандаш) и словарь 90–93 без пометок.
Книга: первый лист с надписью Фрэнка (HW-FR1b), ширина 66 мм.
python -X utf8 design/tools/doc_aging/rz41_compose.py [rz|book]   → 41/final/rz_034.jpg, rz_090, rz_092.jpg, book_open.jpg
"""
import json, sys
import cv2, numpy as np
B = 'E:/Projects/bunker-media/probes/doc_aging/'; D = B + '41/'; T = D + 'things/'
BLUE = np.float32([0x8f, 0x50, 0x24]) / 255; LEAD = np.float32([.42, .42, .42])


def outline(photo, xs):
    """Верх и низ страницы по столбцам, сглажено."""
    g = cv2.GaussianBlur(photo.min(2).astype(np.float32), (0, 0), 2); t, b = [], []
    for x in xs:
        c = np.nonzero(g[:, x] > 150)[0]; t.append(c.min()); b.append(c.max())
    f = lambda v: np.poly1d(np.polyfit(xs, v, 4))
    return f(t), f(b)


def warp(photo, ink, x0, x1, xs, gut):
    """Слой печати ink (0..1, множитель) — на страницу x0..x1; gut — с какой стороны корешок (+1 справа, −1 слева)."""
    top, bot = outline(photo, xs); H, W = photo.shape[:2]; h, w = ink.shape[:2]
    x = np.arange(x0, x1); y = np.arange(H); X, Y = np.meshgrid(x, y)
    u = (X - x0) / (x1 - x0); d = (1 - u) if gut > 0 else u
    d = d + .012 * np.exp(-d / .05) - .012 * np.exp(-1 / .05); u = (1 - d) if gut > 0 else d   # у корешка лист уходит вниз — буквы чуть уже
    tt, bb = top(X), bot(X); v = (Y - tt) / (bb - tt)
    m = cv2.remap(ink, (u * w).astype(np.float32), (v * h).astype(np.float32), cv2.INTER_AREA if w < (x1 - x0) else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1))
    photo[:, x0:x1] *= m


def soft(p):
    """Печать: чуть мягче и не чёрная."""
    i = cv2.imread(p).astype(np.float32) / 255; i = cv2.GaussianBlur(i, (0, 0), 1.1)
    return 1 - (1 - i) * .90


def strokes():
    """Нижняя линия каждой пары + два карандашных следа → маски."""
    g = cv2.imread(T + 'nb3_MK41-1.jpg').astype(np.float32); r = g[..., 2]; bg = cv2.GaussianBlur(cv2.morphologyEx(r, cv2.MORPH_CLOSE, np.ones((31, 31))), (0, 0), 15)
    a = np.clip((bg - r) / bg / .55 - .08, 0, 1); s = 2816 / 1200; off = (900, 0)
    ink = a > .25; rows = []; ys = np.nonzero(ink[:, 800:2100].any(1))[0]
    for y in ys:
        if rows and y - rows[-1][1] < 14: rows[-1][1] = y
        else: rows.append([y, y])
    L = []
    for y0, y1 in [r for r in rows if r[1] - r[0] > 15]:
        c = a[y0 - 4:y1 + 5, 800:2100].copy(); xs = np.nonzero((c > .25).any(0))[0]; keep = np.zeros_like(c); last = None
        for x in range(xs.max(), xs.min() - 1, -1):            # ведём нижнюю линию справа налево
            col = np.nonzero(c[:, x] > .2)[0]
            if not len(col): continue
            runs = np.split(col, np.nonzero(np.diff(col) > 1)[0] + 1)
            k = runs[-1] if last is None else min(runs, key=lambda q: abs(q.mean() - last))
            if last is not None and abs(k.mean() - last) > 4: continue
            last = k.mean() if last is None else .7 * last + .3 * k.mean()
            lo, hi = max(int(last) - 4, 0), int(last) + 6; keep[lo:hi, x] = c[lo:hi, x]
        yy, xx = np.nonzero(keep > .2); L.append(keep[max(yy.min() - 2, 0):yy.max() + 3, xx.min():xx.max() + 1])
    P = []
    for box in ((2550, 560, 2750, 720), (2600, 720, 2750, 920)):
        c = a[box[1]:box[3], box[0]:box[2]]; yy, xx = np.nonzero(c > .15); P.append(c[yy.min():yy.max() + 1, xx.min():xx.max() + 1])
    return L, P


def lay(ink, a, x, y, w, col, h=None, k=1.):
    h = int(h or a.shape[0] * w / a.shape[1]); w = int(w); a = np.clip(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA) * k, 0, 1)[..., None]; x, y = int(x), int(y)
    ink[y:y + h, x:x + w] *= 1 - a * (1 - col)


def phrase():
    P = cv2.imread(T + 'nb3_TN41-5.jpg').astype(np.float32); ink = soft(T + 'print/rz_034.png'); L, pen = strokes()
    for (t, x0, y0, x1, y1), a, k in zip(json.load(open(T + 'print/marks.json', encoding='utf8')), [L[i] for i in (0, 1, 2, 3, 4)], (3, -4, 2, 6, -2)):
        w = int((x1 - x0) * 2 + 14); m = (a > .2).astype(np.uint8); cols = [x for x in range(a.shape[1]) if m[:, x].any()]
        yc = np.interp(np.arange(a.shape[1]), cols, [np.average(np.arange(a.shape[0]), weights=a[:, x] + 1e-6) for x in cols])
        yc = cv2.GaussianBlur(yc[None].astype(np.float32), (0, 0), 3)[0] * w / a.shape[1]; yc = np.interp(np.arange(w), np.linspace(0, w - 1, len(yc)), yc)   # ось её линии
        r = np.random.default_rng(len(t)); n = cv2.GaussianBlur(r.normal(0, 1, (1, w)).astype(np.float32), (0, 0), 14)[0] * 5; f = cv2.GaussianBlur(r.normal(0, 1, (1, w)).astype(np.float32), (0, 0), 3)[0] * 2.4
        e = np.minimum(np.arange(w) / 10, (w - 1 - np.arange(w)) / 34).clip(0, 1) ** .6; half = (2.25 + .35 * n.clip(-1, 1)) * (.45 + .55 * e)       # нажим: начало плотнее, конец сходит на нет
        Y = np.arange(int(yc.max()) + 12)[:, None] - 5; a = np.clip(half - np.abs(Y - yc) + .5, 0, 1) * (.86 + .10 * f.clip(-1, 1)) * (.35 + .65 * e)
        lay(ink, a.astype(np.float32), x0 * 2 - 6 + k, y1 * 2 - 12, w, BLUE, a.shape[0])
        if 'dónde' in t:
            lay(ink, pen[0], x0 * 2 + 97, y1 * 2 - 6, 18, LEAD * .75, 24, 2.2); lay(ink, pen[1], x1 * 2 + 290, y0 * 2 + 6, 11, LEAD, 62, 1.5)
    return put(P, ink, clean=420)      # у края серое от пальцев — не чистим


def tone(P):
    """Бумага обоих кадров — один тёплый белый."""
    return P * (np.float32([222, 231, 235]) / np.median(P[900:2700, 1200:2200].reshape(-1, 3), 0))


def dust(P, x, c=0):
    """Пылинки на пустых страницах — убрать: игрок примет их за пометки."""
    g = P.min(2); r = np.zeros_like(g, np.uint8); s = np.s_[720:2880, x[0] + 60 + c:x[2] - 60]
    q = g[s]; d = cv2.morphologyEx(cv2.GaussianBlur(q, (0, 0), 1), cv2.MORPH_CLOSE, np.ones((35, 35), np.uint8)) - q
    m = (d > 16).astype(np.uint8); m[:, x[1] - x[0] - c - 130:x[1] - x[0] - c + 20] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((5, 5), np.uint8)), connectivity=8)
    for i in range(1, n):
        if 25 < st[i, 4] < 1500 and d[lab == i].max() > 22: r[s][lab == i] = 1
    r = cv2.dilate(r, np.ones((7, 7), np.uint8)); print('пылинок, px:', int(r.sum()))
    f = cv2.inpaint(np.clip(P, 0, 255).astype(np.uint8), r, 7, cv2.INPAINT_TELEA).astype(np.float32)
    return np.where(r[..., None] > 0, f + np.random.default_rng(1).normal(0, 1.2, g.shape + (1,)), P).astype(np.float32)


def put(P, ink, x=(836, 2398, 4010), skip=70, clean=0):
    P = dust(tone(P), x, clean); xs = list(range(x[0] + skip, x[1] - 60, 60)); xr = list(range(x[1] + 60, x[2] - 20, 60))
    w = ink.shape[1] // 2; warp(P, ink[:, :w].copy(), x[0], x[1], xs, 1); warp(P, ink[:, w:].copy(), x[1], x[2], xr, -1); return P


def book():
    P = cv2.imread(T + 'nb3_OB41-1.jpg').astype(np.float32); h = cv2.imread(B + 'hand/nb3_HW-FR1b.jpg').astype(np.float32) / 255
    h = np.clip(h / np.percentile(h, 92, axis=(0, 1)), 0, 1); a = np.clip((1 - h.min(2) - .10) / .4, 0, 1); yy, xx = np.nonzero(a > .4)
    s = np.s_[yy.min() - 8:yy.max() + 9, xx.min() - 8:xx.max() + 9]; h, a = h[s], a[s]
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .15).astype(np.uint8), connectivity=8)
    for i in range(1, n):
        if st[i, 4] < 60: a[lab == i] = 0
    W, H = 2100, 3400; mm = W / 105; ink = np.ones((H, W, 3), np.float32); w = int(66 * mm); hh = int(a.shape[0] * w / a.shape[1])
    h = cv2.resize(h, (w, hh), interpolation=cv2.INTER_AREA); a = cv2.resize(a, (w, hh), interpolation=cv2.INTER_AREA)[..., None]
    x, y = int(19 * mm), int(26 * mm); ink[y:y + hh, x:x + w] = 1 - a * (1 - h)
    warp(P, ink, 2389, 3960, list(range(2480, 3850, 60)), -1); return P


def save(P, n, crop):
    P = P[crop[1]:crop[3], crop[0]:crop[2]]; cv2.imwrite(D + 'final/' + n + '.jpg', np.clip(P, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94]); print(n, P.shape)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else ''
    if what in ('', 'rz'):
        save(phrase(), 'rz_034', (400, 250, 4400, 3420))
        for n in ('090', '092'):
            save(put(cv2.imread(T + 'nb3_TN41-4.jpg').astype(np.float32), soft(T + f'print/rz_{n}.png'), (838, 2397, 4040), 40), f'rz_{n}', (400, 250, 4400, 3420))
    if what in ('', 'book'): save(book(), 'book_open', (400, 120, 4400, 3460))
