"""Лист 37 — таблица выдачи (Кейт): сборка.

Бумага (NB3 PP37-1) и рука (NB3 HW-KW7 строки таблицы, HW-KW8 шапка и низ) — разными кадрами. Рука выправлена
влево по словам (hand_slant.py, 0,52), вырезки прозрачные. Здесь: строки рукописи режутся на ячейки по пробелам,
ставятся в клетки, которые Кейт разлиновала сама её же ручкой по линейке (неровная густота, лёгкий перекос, концы
линий заходят за угол). Чернила одной пасты #33338c (одна ручка на листе), кладутся умножением на бумагу; рельеф от
сильного нажима — слабое тиснение по маске чернил. Подпись — K2-2, перекрашена в ту же пасту.

python -P -E -X utf8 compose37.py
"""
import json, sys
sys.path.insert(0, __file__.replace('\\', '/').rsplit('/', 2)[0])
from ink_even import adjust, measure
import numpy as np
from PIL import Image, ImageFilter

M = 'E:/Projects/bunker-media/probes/doc_aging/'
PAPER = M + '37/nb3_PP37-1.jpg'
ROWS = M + 'hand/kate37_rows.png'     # 6 строк × 11 ячеек
HEAD = M + 'hand/kate37_head.png'     # 5 строк: шапка 2, заголовки граф (11), низ 2
SIG = M + 'signatures/kate_sig_K2-2.png'
OUT = M + '37/sheet37_v1.png'
ROW_CUTS = [0, 390, 593, 777, 981, 1193, 1530]
HEAD_CUTS = [0, 405, 620, 840, 1050, 1530]
INK = np.array([0x33, 0x33, 0x8c], np.float32) / 255
BG = 87.0                               # серый фон, как у листа 27
PPM = 7.05                              # пикселей на мм (лист Letter 279,4 мм = 1970 px)
SX, SY = 183, 114                       # левый верхний угол листа в кадре
rng = np.random.default_rng(37)


def mm(x, y):
    return SX + x * PPM, SY + y * PPM


def tokens(alpha, y0, y1, n=None, gap=22):
    """Ячейки строки: куски по пробелам; лишние разрезы склеиваются по самым узким пробелам до n."""
    band = alpha[y0:y1]
    cols = (band > 60).sum(0) > 0
    xs = np.where(cols)[0]
    segs = []
    s = xs[0]; p = xs[0]
    for x in xs[1:]:
        if x - p > gap: segs.append([s, p + 1]); s = x
        p = x
    segs.append([s, p + 1])
    if n:
        while len(segs) > n:
            gaps = [segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)]
            i = int(np.argmin(gaps)); segs[i] = [segs[i][0], segs[i + 1][1]]; del segs[i + 1]
        assert len(segs) == n, (len(segs), n)
    out = []
    for a, b in segs:
        piece = band[:, max(a - 6, 0):b + 6]
        rows = np.where((piece > 60).sum(1) > 0)[0]
        out.append(piece[max(rows[0] - 6, 0):rows[-1] + 7])
    return out


def base_of(a):
    """Базовая линия куска: нижний край плотной части (без хвостов «р», «д»)."""
    cnt = (a > 80).sum(1); r = np.where(cnt >= cnt.max() * 0.35)[0]
    return r[-1]


def main():
    paper = np.asarray(Image.open(PAPER).convert('RGB')).astype(np.float32)
    g = paper.mean(2)
    bgm = g < 185
    paper[bgm] = paper[bgm] * (BG / 142.6)
    H, W, _ = paper.shape
    ink = np.zeros((H, W), np.float32)

    def put(a, x, y, s):
        """Кусок a (0..255) масштабом s, левый край x, базовая линия y (пиксели листа)."""
        b = base_of(a)
        im = Image.fromarray(a.astype(np.uint8))
        w, h = max(round(im.width * s), 1), max(round(im.height * s), 1)
        q = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
        x0, y0 = int(round(x)), int(round(y - b * s))
        reg = ink[y0:y0 + h, x0:x0 + w]
        ink[y0:y0 + h, x0:x0 + w] = np.maximum(reg, q[:reg.shape[0], :reg.shape[1]])
        return w

    ra = np.asarray(Image.open(ROWS))[..., 3].astype(np.float32)
    ha = np.asarray(Image.open(HEAD))[..., 3].astype(np.float32)
    rows = [tokens(ra, ROW_CUTS[i], ROW_CUTS[i + 1], 11) for i in range(6)]
    head = [tokens(ha, HEAD_CUTS[i], HEAD_CUTS[i + 1], n) for i, n in enumerate((1, 1, 11, 1, 1))]

    # масштаб руки: высота цифр времени (плотная часть) -> 3,6 мм
    hs = [np.subtract(*np.where((t > 80).sum(1) >= (t > 80).sum(1).max() * 0.35)[0][[-1, 0]]) for r in rows for t in r[2:]]
    s = 3.6 * PPM / float(np.median(hs))
    rep = {'scale': s}

    # сетка: графы (мм от левого края листа), строки
    colw = [40, 20] + [22.6] * 9
    left = 13.0
    cx = [left]
    for w in colw: cx.append(cx[-1] + w)
    top, rh = 40.0, 12.0
    ry = [top + i * rh for i in range(8)]          # 7 строк: заголовки + 6

    # линейки её ручкой: неровная густота, перекос, концы заходят за угол
    lines = Image.new('L', (W * 2, H * 2), 0)     # линейки — вдвое крупнее, потом вниз (мягкий край)
    from PIL import ImageDraw
    ld = ImageDraw.Draw(lines)

    def rule(x0, y0, x1, y1):
        (px0, py0), (px1, py1) = mm(x0, y0), mm(x1, y1)
        ld.line((px0 * 2, py0 * 2, px1 * 2, py1 * 2), fill=255, width=4)

    jit = lambda: rng.normal(0, 0.25)
    for i, y in enumerate(ry):
        rule(cx[0] - 1.2 + jit(), y + jit() * 0.4, cx[-1] + 1.0 + jit(), y + rng.normal(0, 0.5))
    for x in cx:
        rule(x + jit() * 0.4, ry[0] - 1.0 + jit(), x + rng.normal(0, 0.45), ry[-1] + 1.2 + jit())

    # шариковая по линейке: тонкая, густота плавает вдоль линии, зерно и редкие пропуски пасты
    la = np.asarray(lines.resize((W, H), Image.LANCZOS), np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W]
    slow = 0.84 + 0.12 * np.sin(xx / 97.0 + 1.3) * np.sin(yy / 83.0 + 0.4) + 0.06 * np.sin((xx + yy) / 23.0)
    grain = np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
    grain = np.clip((grain - 0.30) / 0.25, 0.62, 1)
    ink = np.maximum(ink, la * slow * grain)

    # шапка — две строки над таблицей
    put(head[0][0], *mm(left, 22.0), s * 0.92)
    put(head[1][0], *mm(left, 31.0), s * 0.92)
    # заголовки граф
    for j, t in enumerate(head[2]):
        put(t, *mm(cx[j] + 2.0 + rng.normal(0, 0.4), ry[1] - 3.2 + rng.normal(0, 0.3)), s * 0.88)
    # строки участников: имя и партия, затем время по дням (каждый день своя посадка)
    for i, r in enumerate(rows):
        for j, t in enumerate(r):
            dx = 2.0 + rng.normal(0, 0.4) if j < 2 else 2.6 + rng.normal(0, 0.5)
            dy = -3.1 + rng.normal(0, 0.3)
            sc = s * (1 + rng.normal(0, 0.035)) if j >= 2 else s
            put(t, *mm(cx[j] + dx, ry[i + 2] + dy), sc)
    # низ: расшифровка кода и строка о персонале
    put(head[3][0], *mm(left, ry[-1] + 11.0), s * 0.92)
    put(head[4][0], *mm(left, ry[-1] + 20.0), s * 0.92)
    # подпись K2-2, перекрашена в ту же пасту
    def rgba(al):
        q = np.zeros(al.shape + (4,), np.uint8); q[..., 3] = al.astype(np.uint8); return q
    # одна ручка: толщина и густота штриха подписи — как у текста (ink_even.measure на итоговом размере)
    tw = [measure(rgba(t), max(round(t.shape[1] * s), 1)) for r in rows for t in r[2:6]]
    td, ts = float(np.median([x[0] for x in tw])), float(np.median([x[1] for x in tw]))
    sp = np.asarray(Image.open(SIG).convert('RGBA'))
    sw_px = round(34 * PPM)
    best = None
    for k in range(-4, 9):
        for gm in (1.6, 1.4, 1.2, 1.0, 0.85):
            q = adjust(sp, k, gm); d, wd = measure(q, sw_px)
            if not (np.isfinite(d) and np.isfinite(wd)): continue
            e = abs(wd - ts) / ts + abs(d - td)
            if best is None or e < best[0]: best = (e, k, gm, d, wd)
    _, k, gm, d, wd = best
    sa = adjust(sp, k, gm)[..., 3].astype(np.float32)
    put(sa, *mm(205.0, ry[-1] + 21.5), sw_px / sa.shape[1])
    rep['text_stroke'] = [round(td, 3), round(ts, 2)]; rep['sig_fit'] = [k, gm, round(d, 3), round(wd, 2)]

    # рельеф от нажима: тень по маске чернил, сдвиг вниз-вправо, очень слабо
    a = Image.fromarray((ink * 255).astype(np.uint8))
    emb = np.asarray(a.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
    sh = np.roll(np.roll(emb, 2, 0), 2, 1) - emb
    out = paper * (1 - 0.05 * np.clip(sh, 0, 1)[..., None])
    out = out * (1 - ink[..., None] * (1 - INK))
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
    json.dump(rep, open(OUT[:-4] + '.json', 'w'), indent=1)
    print('scale', round(s, 3), OUT)


if __name__ == '__main__':
    main()
