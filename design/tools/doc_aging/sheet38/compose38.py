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
    (M + 'hand/kate38_KJ1_v3.png', [0, 237, 352, 464, 600, 726, 832, 936, 1061, 1186, 1313, 1530]),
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


DROP = {4, 14, 17, 18}      # NZ-B (автор 11.12; 04.10 Моро возвращена 13.12, J1-A): без 07.10 Пирс, 13.10 11:30 Пирс, 17.10 Миллер, 19.10 Сато
FILL = 0.44                  # TS-B (автор 11.12): почерк крупнее v1 примерно на четверть (v1 — 0,34 шага)
V = 'v3'                     # v3 (13.12): +04.10 Моро, 06.10 — средний палец (ячейка из HW-KJ6)
KW = 0.88                    # графы описания (жалоба, осмотр, сделано) — мельче: где писать много, рука сжимается


def words(p, b, gap=10, k=0.45):
    """Слова строки: пробелы ищутся по выпрямленной копии (наклон влево сводит пробелы в проекции)."""
    m = p > 60; H, W = m.shape; pad = int(k * H) + 2
    st = np.zeros((H, W + 2 * pad), bool)
    for y in range(H):
        d = int(round(k * (b - y))); st[y, pad + d:pad + d + W] = m[y]
    xs = np.where(st.any(0))[0] - pad
    segs = []; a = q = xs[0]
    for x in xs[1:]:
        if x - q > gap: segs.append((a, q + 1)); a = x
        q = x
    segs.append((a, q + 1))
    # обратно в координаты куска: граница слова — по середине пробела
    return [(max(a2, 0), min(b2, W)) for a2, b2 in segs]


def wrap(p, b, maxw):
    """Перенос ячейки по словам той же рукописью: слово не режется. Возвращает [(кусок, базовая)]."""
    if p.shape[1] <= maxw:
        return [(p, b)]
    segs = words(p, b); out = []; cur = [segs[0]]
    for sg in segs[1:]:
        if sg[1] - cur[0][0] + 12 > maxw: out.append(cur); cur = [sg]
        else: cur.append(sg)
    out.append(cur)
    cuts = [0] + [(out[i][-1][1] + out[i + 1][0][0]) // 2 for i in range(len(out) - 1)] + [p.shape[1]]
    H, W = p.shape; k = 0.45
    yy = np.arange(H)[:, None]; xx = np.arange(W)[None, :]
    xd = xx + np.round(k * (b - yy))               # разрез идёт по наклону письма, не по вертикали
    res = []
    for i in range(len(out)):
        lo = -1e9 if i == 0 else cuts[i]; hi = 1e9 if i == len(out) - 1 else cuts[i + 1]
        q = np.where((xd >= lo) & (xd < hi), p, 0).astype(p.dtype)
        xs = np.where((q > 60).any(0))[0]
        res.append((q[:, max(xs[0] - 6, 0):xs[-1] + 7], b))
    return res


def join(a, b, gap=6):
    """Две строки ячейки — в одну (продолжение влезло): по базовой линии, пробел как между словами."""
    (pa, ba), (pb, bb) = a, b
    top = max(ba, bb); bot = max(pa.shape[0] - ba, pb.shape[0] - bb)
    out = np.zeros((top + bot, pa.shape[1] + gap + pb.shape[1]), np.float32)
    out[top - ba:top - ba + pa.shape[0], :pa.shape[1]] = pa
    out[top - bb:top - bb + pb.shape[0], pa.shape[1] + gap:] = np.maximum(out[top - bb:top - bb + pb.shape[0], pa.shape[1] + gap:], pb)
    return out, top


def flow(lst, maxw):
    """Строки ячейки под ширину: длинные — перенос по словам, короткие соседние — склеиваются."""
    lines = [w for p, b in lst for w in wrap(p, b, maxw)]
    out = [lines[0]]
    for ln in lines[1:]:
        if out[-1][0].shape[1] + 6 + ln[0].shape[1] <= maxw: out[-1] = join(out[-1], ln)
        else: out.append(ln)
    return out


def main():
    pieces = load_pieces()
    ent_of = [-1]
    for e, ent in enumerate(ENTRIES):
        ent_of += [e] * len(ent)
    head = [(c, p, b) for li, c, p, b in pieces if li == 0]
    ents = {}
    for li, c, p, b in pieces:
        e = ent_of[li]
        if e < 0 or e in DROP: continue
        ents.setdefault(e, {}).setdefault(c, []).append((p, b))
    rep = {'drop': sorted(DROP), 'fill': FILL}
    P1 = SPREADS[0]['page']
    p1 = load_paper(SPREADS[0]['paper'])
    P1['lines'], P1['fit'] = ruled_lines(p1, P1['xr'], (P1['x0'], P1['x1']))
    step = float(np.median(np.diff(P1['lines'])))
    hs = [dense_h(p) for li, c, p, b in pieces if c in (0, 1)]
    wmax = [max([p.shape[1] for li, c, p, _ in pieces if c == j and li > 0] + [0]) for j in range(7)]
    wmax[6] = max(wmax[6], 0.9 * max(p.shape[1] for li, c, p, _ in pieces if c == 6 and li == 0))   # «Подп.» в шапке помещается
    pad = 12
    s = FILL * step / float(np.median(hs))
    while True:                                     # графы 3–5 переносятся по словам; ширины — под наименьшее число строк
        avail = P1['x1'] - 8 - (P1['margin'] + 8) - pad * 5
        R = (avail - sum(wmax[j] * s for j in (1, 2, 6))) / KW
        best = None
        for l5 in range(int(wmax[5]) + 4, 380, -8):  # «Осмотр» — по самой длинной строке, «Сделано» — сколько нужно, остальное «Жалобе»
            for _ in (0,):
                lim = {4: wmax[4] + 4, 5: l5}
                lim[3] = R / s - lim[4] - lim[5]
                try:
                    rws = [[(c, p, b) for c, p, b in head]]
                    for e in sorted(ents):
                        cols = {c: (flow(lst, lim[c]) if c in (3, 5) else lst) for c, lst in ents[e].items()}
                        if any(q.shape[1] > lim.get(c, 1e9) + 1 for c, v in cols.items() for q, _ in v):
                            raise ValueError
                        n = max(len(v) for v in cols.values())
                        for r in range(n):
                            rws.append([(c, v[r][0], v[r][1]) for c, v in cols.items() if r < len(v)])
                except ValueError:
                    continue
                cost = len(rws) * 1000 - lim[3]   # меньше строк; при равенстве — шире «Жалоба»
                if best is None or cost < best[2]:
                    best = (rws, lim, cost)
        rows, lim, _ = best

        if len(rows) <= ROWS_P1 or s < 0.37 * step / float(np.median(hs)):
            break
        s *= 0.97
    widths = [wmax[j] * s for j in range(7)]
    for c in lim: widths[c] = lim[c] * s * KW
    rep.update(scale=round(s, 4), step=step, rows=len(rows), fill_real=round(s * float(np.median(hs)) / step, 3))
    global LP
    LP = line_pieces(*LABEL)
    s_eq = s * float(np.median(hs)) / float(np.median([dense_h(p) for p, _ in LP]))

    for k, S in enumerate(SPREADS):
        r0 = 0 if k == 0 else ROWS_P1
        part = rows[r0:r0 + ROWS_P1]
        if not part:
            continue
        P = S['page']
        paper = p1 if k == 0 else load_paper(S['paper'])
        if 'lines' not in P:
            P['lines'], P['fit'] = ruled_lines(paper, P['xr'], (P['x0'], P['x1']))
        H, W, _ = paper.shape
        ink = np.zeros((H, W), np.float32)
        put = putter(ink)
        cx = [P['margin'] + 8]
        for j in range(1, 6):
            cx.append(cx[-1] + widths[j] + pad)
        top, bot = P['lines'][0] - step * 0.95, P['lines'][ROWS_P1 - 1] + 3
        segs = []
        for x in cx[1:]:                            # её линейки между графами: лёгкий перекос, концы неровные
            x0 = x - pad * 0.55 + rng.normal(0, 0.8)
            segs.append((x0, top + rng.normal(0, 2), x0 + rng.normal(0, 1.6), bot + rng.normal(0, 3)))
        ink[:] = np.maximum(ink, pen_lines(H, W, segs))
        for row, cells_ in enumerate(part):
            for c, p, b in cells_:
                sc = s * (1 + rng.normal(0, 0.03)) * (0.9 if (k == 0 and row == 0) else (KW if c in (3, 4, 5) else 1))
                x = P['x0'] + 16 + rng.normal(0, 2) if c == 0 else cx[c - 1] + rng.normal(0, 2.0)
                if c == 6 and row == 0 and k == 0:          # шапка «Подп.» — между линейкой и краем листа
                    sc = min(sc, (P['x1'] - 8 - x) / p.shape[1])
                y = float(P['fit'][row](x + p.shape[1] * sc / 2)) - 4 + rng.normal(0, 0.8)
                put(p, x, y, b, sc)
        if k == 0:                                  # внутренняя сторона обложки: логин её рукой
            lp, lb = LP[3]
            put_rot(ink, lp, 300, 330, lb, s_eq * 1.15, 1.2)
        out = S['out'].replace('sheet38_', 'sheet38_' + V + '_')
        finish(paper, ink, out)
        rep[out.rsplit('/', 1)[1]] = {'colx': [round(v) for v in cx]}
        print(out)
    # обложка: наклейка, три строки её рукой, поворот как у наклейки (принята в v2, дальше не пересобирается)
    if V != 'v2':
        json.dump(rep, open(M + '38/sheet38_' + V + '.json', 'w'), indent=1); print(rep); return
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
    out = COVER['out'].replace('sheet38_', 'sheet38_' + V + '_')
    finish(paper, ink, out); rep['cover_scale'] = round(sl, 4); print(out)
    json.dump(rep, open(M + '38/sheet38_' + V + '.json', 'w'), indent=1)
    print(rep)


if __name__ == '__main__':
    main()
