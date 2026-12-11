"""Журнал 38 — разворот стр. 1–2 (Кейт): сборка.

Бумага — NB3 PJ38-1 (зелёная книга учёта, как на принятом фото 39-1, открыта на первом развороте: голубая линовка,
красное поле). Рука — NB3 HW-KJ1…3 (почерк Кейт по образцу листа 37), выправлена влево по словам (hand_slant.py 0,52),
вырезки прозрачные. Строки рукописи режутся на ячейки по графам, ячейки встают на строки линовки книги «без пропуска
строк»; длинная ячейка переносится на следующую строку в той же графе. Дата — на поле слева от красной линии. Графы
Кейт разлиновала сама той же ручкой по линейке поверх линовки книги. Одна паста #33338c, умножением на бумагу; рельеф
от нажима — слабое тиснение.

python -P -E -X utf8 compose38.py
"""
import json, sys
HERE = __file__.replace('\\', '/').rsplit('/', 1)[0]
sys.path.insert(0, HERE)
from layout38 import HEAD, ENTRIES
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

M = 'E:/Projects/bunker-media/probes/doc_aging/'
PAPER = M + '38/nb3_PJ38-1.jpg'
FRAMES = [  # (вырезка, разрезы строк, сколько визуальных строк)
    (M + 'hand/kate38_KJ1.png', [0, 237, 352, 464, 600, 726, 832, 936, 1061, 1186, 1313, 1530]),
    (M + 'hand/kate38_KJ2.png', [0, 351, 474, 601, 727, 838, 925, 1039, 1154, 1238, 1530]),
    (M + 'hand/kate38_KJ3.png', [0, 237, 346, 465, 600, 726, 851, 973, 1079, 1530]),
]
COLX = [0, 340, 580, 890, 1440, 1810, 2455, 2720]   # графы в кадрах NB3 (по центру куска)
INK = np.array([0x33, 0x33, 0x8c], np.float32) / 255
BG = 87.0
ROWS_P1 = 27                                        # строк линовки на странице: шапка + 26
rng = np.random.default_rng(38)


def bands(alpha, cuts):
    for i in range(len(cuts) - 1):
        yield alpha[cuts[i]:cuts[i + 1]]


def base_of(band):
    cnt = (band > 80).sum(1); r = np.where(cnt >= cnt.max() * 0.35)[0]
    return int(r[-1])


def cells(band, cols):
    """Куски строки по графам: компоненты по центру x; одна графа — вся строка."""
    if len(cols) == 1:
        xs = np.where((band > 60).any(0))[0]
        return {cols[0]: band[:, max(xs[0] - 6, 0):xs[-1] + 7]}
    lab, n = nd.label(nd.binary_dilation(band > 60, iterations=3))
    cm = nd.center_of_mass(band > 60, lab, range(1, n + 1))
    groups = {}
    for i, (cy, cx) in enumerate(cm):
        c = max(j for j in range(7) if cx >= COLX[j])
        groups.setdefault(c, []).append(i + 1)
    assert sorted(groups) == sorted(cols), (sorted(groups), cols)
    out = {}
    for c, ids in groups.items():
        m = np.isin(lab, ids) * band
        xs = np.where(m.any(0))[0]
        out[c] = m[:, max(xs[0] - 6, 0):xs[-1] + 7]
    return out


def peaks(d, x0, x1):
    p = d[:, x0:x1].mean(1); q = p - np.convolve(p, np.ones(31) / 31, 'same')
    return [y for y in range(200, 1530) if q[y] > 1.5 and q[y] == q[y - 2:y + 3].max()]


def ruled_lines(g, xr, span):
    """Строки линовки: опорные y по средней полосе, затем y(x) по окнам вдоль строки (страница чуть выгнута)."""
    d = g[..., 2] - g[..., 0]
    ref = [y for y in peaks(d, *xr)]
    ref = [y for i, y in enumerate(ref) if i == 0 or y - ref[i - 1] > 25]
    xs = np.arange(span[0] + 60, span[1] - 40, 90)
    fits = []
    for y0 in ref:
        px, py = [], []
        for x in xs:
            pk = [y for y in peaks(d, x - 45, x + 45) if abs(y - y0) < 14]
            if pk:
                px.append(x); py.append(min(pk, key=lambda y: abs(y - y0)))
        c = np.polyfit(px, py, 2) if len(px) >= 4 else np.array([0, 0, y0])
        fits.append(np.poly1d(c))
    return ref, fits


LABEL = (M + 'hand/kate38_KJ5.png', [0, 520, 788, 1016, 1530])           # 4 строки: VL-31 / журнал обращений / медик К. Уолш / учёт VL — k.walsh
COVER = dict(paper=M + '38/nb3_CV38-1.jpg', out=M + '38/sheet38_cover.png',
             tl=(1009, 437), w=500, h=290, ang=3.0)  # наклейка на обложке: левый верх, размер, поворот (против часовой)


def line_pieces(path, cuts):
    a = np.asarray(Image.open(path))[..., 3].astype(np.float32)
    out = []
    for band in bands(a, cuts):
        xs = np.where((band > 60).any(0))[0]
        out.append((band[:, max(xs[0] - 6, 0):xs[-1] + 7], base_of(band)))
    return out


def dense_h(p):
    cnt = (p > 80).sum(1); r = np.where(cnt >= cnt.max() * 0.35)[0]
    return r[-1] - r[0]


def put_rot(ink, a, x, y, b, sc, ang):
    """Кусок с поворотом ang° (против часовой) вокруг левой точки базовой линии; она встаёт в (x, y)."""
    im = Image.fromarray(a.astype(np.uint8))
    w, h = max(round(im.width * sc), 1), max(round(im.height * sc), 1)
    im = im.resize((w, h), Image.LANCZOS)
    r = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    t = np.radians(ang); cx, cy = w / 2, h / 2; px, py = 0 - cx, b * sc - cy
    nx = px * np.cos(t) + py * np.sin(t) + r.width / 2; ny = -px * np.sin(t) + py * np.cos(t) + r.height / 2
    q = np.asarray(r, np.float32) / 255
    x0, y0 = int(round(x - nx)), int(round(y - ny))
    reg = ink[y0:y0 + q.shape[0], x0:x0 + q.shape[1]]
    ink[y0:y0 + q.shape[0], x0:x0 + q.shape[1]] = np.maximum(reg, q[:reg.shape[0], :reg.shape[1]])


SPREADS = [  # (бумага, страница с записями, визуальные строки, выход)
    dict(paper=M + '38/nb3_PJ38-2.jpg', page=dict(x0=1250, margin=1411, x1=2318, xr=(1600, 2200)),
         rows=(0, ROWS_P1), out=M + '38/sheet38_p1.png'),
    dict(paper=M + '38/nb3_PJ38-3.jpg', page=dict(x0=166, margin=342, x1=1238, xr=(500, 1100)),
         rows=(ROWS_P1, 30), out=M + '38/sheet38_p2.png'),
]


def load_pieces():
    vis = [HEAD] + [l for e in ENTRIES for l in e]
    pieces = []                                     # (визуальная строка, графа, кусок, базовая)
    li = 0
    for path, cuts in FRAMES:
        a = np.asarray(Image.open(path))[..., 3].astype(np.float32)
        for band in bands(a, cuts):
            b = base_of(band)
            cols = [c for c, _ in vis[li]]
            for c, p in cells(band, cols).items():
                pieces.append((li, c, p, b))
            li += 1
    assert li == len(vis), (li, len(vis))
    return pieces


def load_paper(path):
    paper = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    sat = paper.max(2) - paper.min(2); g = paper.mean(2)
    paper[(sat < 14) & (g < 175)] *= BG / float(np.median(g[:60]))
    return paper


def finish(paper, ink, out):
    a = Image.fromarray((ink * 255).astype(np.uint8))
    emb = np.asarray(a.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255
    sh = np.roll(np.roll(emb, 2, 0), 2, 1) - emb
    o = paper * (1 - 0.05 * np.clip(sh, 0, 1)[..., None])
    o = o * (1 - ink[..., None] * (1 - INK))
    Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(out)


def putter(ink):
    def put(a, x, y, b, sc):
        im = Image.fromarray(a.astype(np.uint8))
        w, h = max(round(im.width * sc), 1), max(round(im.height * sc), 1)
        q = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
        x0, y0 = int(round(x)), int(round(y - b * sc))
        reg = ink[y0:y0 + h, x0:x0 + w]
        ink[y0:y0 + h, x0:x0 + w] = np.maximum(reg, q[:reg.shape[0], :reg.shape[1]])
    return put


def pen_lines(H, W, segs):
    """Линии её ручкой по линейке: тонкие, густота плавает, зерно и редкие пропуски пасты."""
    lines = Image.new('L', (W * 2, H * 2), 0)
    ld = ImageDraw.Draw(lines)
    for x0, y0, x1, y1 in segs:
        ld.line((x0 * 2, y0 * 2, x1 * 2, y1 * 2), fill=255, width=4)
    la = np.asarray(lines.resize((W, H), Image.LANCZOS), np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W]
    slow = 0.84 + 0.12 * np.sin(xx / 97.0 + 1.3) * np.sin(yy / 83.0 + 0.4) + 0.06 * np.sin((xx + yy) / 23.0)
    grain = np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255
    return la * slow * np.clip((grain - 0.30) / 0.25, 0.62, 1)


def main():
    pieces = load_pieces()
    rep = {}
    # масштаб и графы — по странице 1, одинаковые на обеих страницах (одна рука, одна линейка)
    P1 = SPREADS[0]['page']
    p1 = load_paper(SPREADS[0]['paper'])
    P1['lines'], P1['fit'] = ruled_lines(p1, P1['xr'], (P1['x0'], P1['x1']))
    step = float(np.median(np.diff(P1['lines'])))
    hs = []
    for _, c, p, b in pieces:
        if c in (0, 1):
            cnt = (p > 80).sum(1); r = np.where(cnt >= cnt.max() * 0.35)[0]; hs.append(r[-1] - r[0])
    s = 0.40 * step / float(np.median(hs))
    wmax = [max(p.shape[1] for _, c, p, _ in pieces if c == j) for j in range(7)]
    pad = 16
    avail = P1['x1'] - 8 - (P1['margin'] + 8)
    need = sum(w * s for w in wmax[1:]) + pad * 6
    if need > avail:
        s *= (avail - pad * 6) / (need - pad * 6)
    rep['scale'] = round(s, 4); rep['step'] = step
    global LP
    LP = line_pieces(*LABEL)
    hs_t = float(np.median(hs)); s_eq = s * hs_t / float(np.median([dense_h(p) for p, _ in LP]))
    rep['s_eq'] = round(s_eq, 4)

    for k, S in enumerate(SPREADS):
        P = S['page']
        paper = p1 if k == 0 else load_paper(S['paper'])
        if 'lines' not in P:
            P['lines'], P['fit'] = ruled_lines(paper, P['xr'], (P['x0'], P['x1']))
        assert len(P['lines']) >= ROWS_P1, (S['out'], len(P['lines']))
        H, W, _ = paper.shape
        ink = np.zeros((H, W), np.float32)
        put = putter(ink)
        cx = [P['margin'] + 8]
        for j in range(1, 6):
            cx.append(cx[-1] + wmax[j] * s + pad)
        top, bot = P['lines'][0] - step * 0.95, P['lines'][ROWS_P1 - 1] + 3
        segs = []
        for x in cx[1:]:                            # её линейки между графами: лёгкий перекос, концы неровные
            x0 = x - pad * 0.55 + rng.normal(0, 0.8)
            segs.append((x0, top + rng.normal(0, 2), x0 + rng.normal(0, 1.6), bot + rng.normal(0, 3)))
        ink[:] = np.maximum(ink, pen_lines(H, W, segs))
        r0, r1 = S['rows']
        for li, c, p, b in pieces:
            if not r0 <= li < r1:
                continue
            row = li - r0
            sc = s * (1 + rng.normal(0, 0.03)) * (0.92 if li == 0 else 1)
            x = P['x0'] + 18 + rng.normal(0, 2) if c == 0 else cx[c - 1] + rng.normal(0, 2.0)
            y = float(P['fit'][row](x + p.shape[1] * sc / 2)) - 5 + rng.normal(0, 0.8)
            put(p, x, y, b, sc)
        if k == 0:                                  # внутренняя сторона обложки: логин её рукой
            lp, lb = LP[3]
            put_rot(ink, lp, 300, 330, lb, s_eq * 1.1, 1.2)
        finish(paper, ink, S['out'])
        rep[S['out'].rsplit('/', 1)[1]] = {'colx': [round(v) for v in cx]}
        print(S['out'])
    # обложка: наклейка, три строки её рукой, поворот как у наклейки
    paper = load_paper(COVER['paper']); H, W, _ = paper.shape
    ink = np.zeros((H, W), np.float32)
    (x0, y0), lw, lh, ang = COVER['tl'], COVER['w'], COVER['h'], COVER['ang']
    longest = max(LP[i][0].shape[1] for i in range(3))
    sl = min(s_eq * 1.3, 0.82 * lw / longest)
    t = np.tan(np.radians(ang))
    for i, (yy, dx) in enumerate(((0.30, 0.10), (0.58, 0.07), (0.84, 0.09))):
        p, b = LP[i]
        x = x0 + dx * lw + rng.normal(0, 3); y = y0 + yy * lh - t * (x - x0) + rng.normal(0, 2)
        put_rot(ink, p, x, y, b, sl * (1 + rng.normal(0, 0.02)), ang + rng.normal(0, 0.6))
    finish(paper, ink, COVER['out']); rep['cover_scale'] = round(sl, 4); print(COVER['out'])
    json.dump(rep, open(M + '38/sheet38.json', 'w'), indent=1)
    print(rep)


if __name__ == '__main__':
    main()
