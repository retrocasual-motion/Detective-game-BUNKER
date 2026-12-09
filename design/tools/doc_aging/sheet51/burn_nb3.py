"""Обгорание половины 42 через NB3 по карте зон (ART-151, вариант B-A, автор 10.12).

Кодом — только задание (карта зон) и сборка; вид обгорания — NB3 (RULES_FROM_MEMORY: повреждения — генерацией).

Шаг 1 — кадр и карта для NB3:
  python -P -X utf8 burn_nb3.py frame <t2f_42.png> <layout_51.json> <папка>
    пишет burn_frame.jpg (половина на ровном синем фоне), burn_map.png (та же рамка, зоны цветом), burn_frame.json.
    Зоны: чёрное — сгорело (фон), бордо — тёмное, текст не читается, оранжевое — потемнело,
    зелёное — обгорело, но читается («в 1998», «за рулём», «версия», «…арт»), белое — рваный край к 51, не трогать.
  Кадр + карта + образец W9 → NB3 (промпт BURN-1, design/documents/nb3/DOC_W_PROMPTS.md).
Шаг 2 — собрать:
  python -P -X utf8 burn_nb3.py merge <папка> <ответ NB3.jpg> <t2f_42.png> <layout_51.json> <выход_префикс>
    ответ NB3 выравнивается по кадру (по буквам), переводится в координаты листа; прозрачность — по синему фону
    (сгоревшее), цвет бумаги и нагар — из NB3; буквы — наши (точный текст), видимость букв падает вместе с бумагой
    (на обугленной бумаге краска теряется сама). Рваный край к 51 — наш. Пишет <префикс>.png (RGBA, лист),
    <префикс>_view.jpg (на тёмном столе) и <префикс>.json (контраст слов: зелёные должны читаться, красные — нет).
"""
import os, sys, json, cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

K = 7.5619                                        # px/мм листа (вёрстка 2×)
BLUE = np.array([0.80, 0.33, 0.10], np.float32)   # BGR, ровный синий фон — далёк от бурого и чёрного
X0, Y0, S = -10, 85, 230                          # окно кадра, мм

# граница сгоревшей правой части (x, y мм) сверху вниз; справа от неё — сгорело
RIGHT = [(97, 0), (97, 100), (92, 116), (83, 121.5), (86, 124), (68, 127.5), (52, 131), (46, 140), (44, 152), (46, 165),
         (56, 173), (74, 178), (92, 182), (99, 185), (97, 191), (86, 196), (79, 202), (77, 206), (78, 210), (85, 218),
         (88, 230), (86, 242), (82, 256), (90, 272), (98, 297)]
# нижний левый угол: ниже-левее — сгорело (съедает «НХ», «…арт» x 46–58 остаётся)
CORNER = [(0, 250), (14, 256), (27, 262), (38, 265), (45, 268.5), (45.5, 276), (49, 286), (56, 297)]
GOOD = [('в 1998', 118.5, 65, 80), ('за рулём', 186.7, 76, 91), ('версия', 206.2, 60, 72)]
SIG = (46, 269, 58, 278)


def poly(pts, H, W):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array([(x * K, y * K) for x, y in pts], np.int32)], 1)
    return m


def zones(img, L):
    """карта зон в координатах листа: 0 вне листа, 1 сгорело, 2 тёмное, 3 потемнело, 4 читается, 5 край к 51"""
    H, W = img.shape[:2]
    a = img[..., 3] > 127
    gone = (poly(RIGHT + [(210, 297), (210, 0)], H, W) | poly(CORNER + [(0, 297)], H, W)).astype(bool) & a
    dark = np.zeros((H, W), np.uint8)
    ls = [l for l in L['lines'] if l['top'] > 120]
    # одним пятном, без светлых полос на пустых строках; левая граница — неровная (±4 мм), не по линейке
    ys = np.arange(H) / K
    rng = np.random.default_rng(5); kn = np.interp(ys, np.linspace(0, 297, 14), rng.uniform(-4, 4, 14))
    for y in range(int((ls[0]['top'] - 2) * K), int((ls[-1]['bottom'] + 2) * K)):
        dark[y, int((13 + kn[y]) * K):int(145 * K)] = 1
    dark = dark > 0
    keep = patches(L, H, W, dark & a & ~gone)
    top = np.zeros((H, W), np.uint8)
    for x in range(W):
        ys = np.where(a[:, x])[0]
        if len(ys):
            top[ys[0], x] = 1
    band = cv2.dilate(top, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(5 * K),) * 2)) > 0
    band &= a & ~(cv2.dilate(gone.astype(np.uint8), np.ones((int(4 * K),) * 2, np.uint8)) > 0)
    z = np.zeros((H, W), np.uint8)
    z[a] = 3; z[a & dark] = 2; z[a & (keep > 0)] = 4; z[band] = 5; z[gone] = 1
    return z


SEED = int(os.environ.get('BURN_SEED', '1'))
FORBID = ['Даррен', 'Колдер.', 'сказал,', 'что', 'вёл', 'он.', 'Так', 'записали.', 'семья', 'знает?', 'Мать', 'думает,',
          'Лондон,', 'Германии.', 'Вывод:', 'Эпизод', 'чувство', 'вины;', 'изоляции', 'устойчив.', 'Пьяный.', 'Всё.',
          'травма', 'головы,', 'никому', 'рассказывали.', 'Расследование', 'официальная', 'Ехали', 'города,', 'выпивши.']
READ = [('погиб.', 123.4, 25, 37)] + GOOD


def patches(L, H, W, area):
    """светлые места (BURN-3, автор 10.12): хаотичный рисунок по всему тёмному из шума нескольких масштабов;
    обязательные слова — внутри неровных пятен с захватом соседних букв; запретных слов пятна не касаются"""
    rng = np.random.default_rng(SEED)
    f = (noise(H, W, int(6 * K), SEED) * 0.45 + noise(H, W, int(2.6 * K), SEED + 1) * 0.35
         + noise(H, W, int(1.1 * K), SEED + 2) * 0.2)
    f = (f - f[area].mean()) / (f[area].std() + 1e-6)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / K
    bias = np.zeros((H, W), np.float32)
    for _, top, x0, x1 in READ:
        cx, cy = (x0 + x1) / 2, top + 2.5
        rx, ry = (x1 - x0) / 2 + rng.uniform(0.8, 2.5), rng.uniform(2.3, 3.4)
        bias = np.maximum(bias, 1.7 * np.exp(-(((xx - cx) / rx) ** 4 + ((yy - cy) / ry) ** 2)) * (0.75 + 0.5 * noise(H, W, int(1.5 * K), SEED + 10)))
    cx, cy = (SIG[0] + SIG[2]) / 2, (SIG[1] + SIG[3]) / 2
    bias = np.maximum(bias, 2.2 * np.exp(-(((xx - cx) / 10) ** 2 + ((yy - cy) / 7) ** 2)))
    forb = np.zeros((H, W), np.uint8)
    for l in L['lines']:
        if l['top'] < 120: continue
        for w, x0, x1 in l['words']:
            if w in FORBID:
                cv2.rectangle(forb, (int((x0 - 0.2) * K), int((l['top'] + 0.3) * K)), (int((x1 + 0.2) * K), int((l['bottom'] - 0.1) * K)), 1, -1)
    fb = cv2.GaussianBlur(cv2.dilate(forb, np.ones((int(1.2 * K),) * 2, np.uint8)).astype(np.float32), (0, 0), 0.6 * K)
    nz2 = noise(H, W, int(1.5 * K), SEED + 9)
    # крупные обманки (автор 10.12: пятна у нужных слов не должны быть самыми большими): 5–7 пятен 8–15 мм
    nb, tries = 0, 0
    bigm = np.zeros((H, W), np.float32)
    while nb < int(rng.integers(5, 8)) and tries < 500:
        tries += 1
        cx, cy = rng.uniform(16, 95), rng.uniform(128, 262)
        if not area[int(cy * K), int(cx * K)]: continue
        if any(abs(cy - (r[1] + 2.5)) < 7 and abs(cx - (r[2] + r[3]) / 2) < 14 for r in READ): continue
        rx, ry = rng.uniform(4, 7.5), rng.uniform(2.2, 4)
        bb = 1.5 * np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) * (0.6 + 0.8 * nz2)
        bias = np.maximum(bias, bb); bigm = np.maximum(bigm, bb)
        nb += 1
    tl = np.zeros((H, W), np.float32)                        # строки текста: обрывки чаще ложатся на буквы
    for l in L['lines']:
        if l['top'] > 120: tl[int(l['top'] * K):int(l['bottom'] * K)] = 1
    g = f + bias - 3.0 * fb + 0.45 * cv2.GaussianBlur(tl, (0, 0), 0.8 * K)
    thr = np.quantile(g[area & (bias < 0.05)], 1 - float(os.environ.get('BURN_COVER', '0.14')))
    pm = g > thr
    boxes = [(int((top + 0.5) * K), int((top + 4.5) * K), int(x0 * K), int(x1 * K)) for _, top, x0, x1 in READ]
    boxes.append((int(SIG[1] * K), int(SIG[3] * K), int(SIG[0] * K), int(SIG[2] * K)))
    for _ in range(12):                    # само слово — целиком, но без прямых краёв: поднимаем поле вокруг
        miss = [b for b in boxes if (g[b[0]:b[1], b[2]:b[3]] <= thr).mean() > 0.002]
        if not miss: break
        for y0, y1, x0, x1 in miss:           # овал с шумом, а не прямоугольник: без прямых краёв у слова
            cx, cy, rx, ry = (x0 + x1) / 2 / K, (y0 + y1) / 2 / K, (x1 - x0) / 2 / K + 1.5, (y1 - y0) / 2 / K + 1.2
            g += 0.35 * np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) * (0.6 + 0.8 * nz2)
    pm = g > thr
    pm &= ~(forb > 0)
    # прочие слова: пятно открывает не больше 1–2 букв (≈ 35 % слова, не больше 4 мм) — обрывки, не слова.
    # Лишнее гасится размытым штрафом в поле шума и порог берётся заново — края пятен остаются природными
    def is_read(top, x0, x1):
        return any(abs(top - r[1]) < 2 and x0 < r[3] + 0.3 and x1 > r[2] - 0.3 for r in READ)
    pen = np.zeros((H, W), np.uint8)
    for l in L['lines']:
        if l['top'] < 120: continue
        y0, y1 = int((l['top'] + 0.3) * K), int((l['bottom'] - 0.1) * K)
        for w, x0, x1 in l['words']:
            if is_read(l['top'], x0, x1) or w in FORBID: continue
            a0, a1 = int(x0 * K), int(x1 * K)
            seg = pm[y0:y1, a0:a1]
            if seg.size == 0 or not seg.any(): continue
            cols = np.where(seg.any(0))[0]
            keep_w = int(min(0.35 * (a1 - a0), 4 * K))
            if len(cols) <= keep_w: continue
            c = int(rng.choice(cols)); k0 = max(c - keep_w // 2, 0)
            pen[y0:y1, a0:a1] = 1; pen[y0:y1, a0 + k0:a0 + k0 + keep_w] = 0
    pb = cv2.GaussianBlur(pen.astype(np.float32), (0, 0), 0.7 * K)
    pm = ((g - 3.0 * pb * (bigm < 0.4)) > thr) & ~(forb > 0)   # крупные обманки не режем: текст в них приглушается в merge
    pm = cv2.morphologyEx(pm.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return pm


def req_components(lab, nl, dx=0.0, dy=0.0):
    req = np.zeros(nl, bool); req[0] = True
    for _, top, x0, x1 in READ + [('sig', SIG[1], SIG[0], SIG[2])]:
        h = 4.5 if _ != 'sig' else SIG[3] - SIG[1]
        sl = lab[int((top - dy) * K):int((top + h - dy) * K), int((x0 - dx) * K):int((x1 - dx) * K)]
        req[np.unique(sl)] = True
    return req


def noise(H, W, cell, seed):
    g = np.random.default_rng(seed).random((H // cell + 3, W // cell + 3)).astype(np.float32)
    return cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)[:H, :W]


COLORS = {0: BLUE, 1: (0, 0, 0), 2: (0.16, 0.18, 0.55), 3: (0.35, 0.62, 0.95), 4: (0.35, 0.85, 0.35), 5: (1, 1, 1)}


def frame(src, lay, od):
    img = cv2.imread(src, cv2.IMREAD_UNCHANGED); H, W = img.shape[:2]
    z = zones(img, json.load(open(lay, encoding='utf-8')))
    cw = int(S * K); m = np.float32([[1, 0, -X0 * K], [0, 1, -Y0 * K]])
    r = cv2.warpAffine(img.astype(np.float32) / 255, m, (cw, cw), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    al = r[..., 3:4]
    sh = cv2.GaussianBlur(r[..., 3], (0, 0), 5)[..., None]
    bg = np.broadcast_to(BLUE, r[..., :3].shape) * (1 - 0.35 * np.roll(np.roll(sh, 5, 0), 3, 1))
    cv2.imwrite(f'{od}/burn_frame.jpg', ((bg * (1 - al) + r[..., :3] * al) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    zf = cv2.warpAffine(z, m, (cw, cw), flags=cv2.INTER_NEAREST, borderValue=0)
    g = cv2.cvtColor((r[..., :3] * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
    col = np.zeros((cw, cw, 3), np.float32)
    for k, c in COLORS.items():
        col[zf == k] = c
    txt = (zf >= 2) & (zf <= 4)                        # текст просвечивает сквозь зону, чтобы NB3 видел, что где
    col[txt] = (col * (0.55 + 0.45 * g))[txt]
    cv2.imwrite(f'{od}/burn_map.png', (col * 255).astype(np.uint8))
    cv2.imwrite(f'{od}/burn_zones_sheet.png', z)
    json.dump({'x0_mm': X0, 'y0_mm': Y0, 'size_mm': S, 'px_per_mm': K, 'blue_bgr': BLUE.tolist(), 'sheet': [W, H]},
              open(f'{od}/burn_frame.json', 'w'))


MUST_NOT = ['Даррен', 'Колдер.', 'семья', 'Мать', 'Лондон,', 'Германии.', 'Вывод:', 'сказал,', 'вёл']


def merge(od, nb3, src, lay, pre):
    from nb3_hybrid import fill
    meta = json.load(open(f'{od}/burn_frame.json')); cw = int(S * K)
    ours = cv2.imread(src, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; H, W = ours.shape[:2]
    z = cv2.imread(f'{od}/burn_zones_sheet.png', cv2.IMREAD_GRAYSCALE)
    fr = cv2.imread(f'{od}/burn_frame.jpg').astype(np.float32) / 255
    n = cv2.resize(cv2.imread(nb3).astype(np.float32) / 255, (cw, cw), interpolation=cv2.INTER_AREA)
    m = np.float32([[1, 0, -X0 * K], [0, 1, -Y0 * K]])
    # выравнивание по буквам там, где лист цел (край и читаемые окна)
    zf = cv2.warpAffine(z, m, (cw, cw), flags=cv2.INTER_NEAREST, borderValue=0)
    ink = lambda g: cv2.GaussianBlur(np.clip((0.6 - g) / 0.4, 0, 1), (0, 0), 1.5)
    FREE = os.environ.get('BURN_FREE') == '1'                       # BURN-5: NB3 без нашей карты тёмного
    mask = cv2.dilate(((zf == 4) | (zf == 5)).astype(np.uint8), np.ones((41, 41), np.uint8))
    if FREE:
        mask = cv2.dilate((zf == 5).astype(np.uint8), np.ones((41, 41), np.uint8)) | ((zf > 1) & (cv2.cvtColor(n, cv2.COLOR_BGR2GRAY) > 0.45)).astype(np.uint8)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        _, warp = cv2.findTransformECC(ink(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)), ink(cv2.cvtColor(n, cv2.COLOR_BGR2GRAY)), warp,
                                       cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), mask, 5)
        n = cv2.warpAffine(n, warp, (cw, cw), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    except cv2.error:
        pass
    back = cv2.warpAffine(n, m, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    # фон: синий; прозрачность по «синеве» B − max(G, R)
    blu = lambda x: x[..., 0] - np.maximum(x[..., 1], x[..., 2])
    bgc = np.median(n[zf == 0], axis=0); bb = float(blu(bgc[None, None])[0, 0])
    a_n = 1 - np.clip((blu(back) - 0.06) / (bb * 0.85 - 0.06), 0, 1)
    al = ours[..., 3]
    A = np.minimum(al, a_n)
    A = np.where((z == 5) | (z == 0), al, A)                        # рваный край к 51 — наш (и всё у его кромки)
    C = np.clip((back - bgc * (1 - A[..., None])) / np.maximum(A[..., None], 0.05), 0, 1)
    C = np.where((z == 5)[..., None], np.minimum(C, ours[..., :3] * 1.02), C)
    # волокно рваного края (полупрозрачное) — наш цвет: смесь с синим фоном NB3 даёт жёлто-синюю кайму
    fib = cv2.dilate(((((al < 0.98) & (al > 0)) | ((a_n < 0.95) & (al > 0.02))) & ((z == 5) | (z == 0))).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    fw = cv2.GaussianBlur(fib.astype(np.float32), (0, 0), 1.5)[..., None]
    C = C * (1 - fw) + ours[..., :3] * fw
    # синий ореол у кромки убрать: синий канал не выше красно-зелёного
    C[..., 0] = np.minimum(C[..., 0], np.maximum(C[..., 1], C[..., 2]) + 0.03)
    # буквы: наши. Бумагу NB3 чистим от его букв только там, где буквы видны (светлая бумага);
    # в тёмном фактура нагара NB3 остаётся как есть — там буквы и так теряются
    g_o = cv2.cvtColor(ours[..., :3], cv2.COLOR_BGR2GRAY); g_n = cv2.cvtColor(C, cv2.COLOR_BGR2GRAY)
    light = cv2.GaussianBlur(g_n, (0, 0), 2 * K)                   # тон бумаги вокруг (≈ 2 мм)
    near = cv2.dilate((g_o < 0.85).astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
    hole = (((g_n < light * 0.75) & near) & (light > 0.32) & (z != 1)).astype(np.uint8)   # только буквы самого NB3
    hole = cv2.dilate(hole, np.ones((7, 7), np.uint8))
    paper_o = fill(ours[..., :3], cv2.dilate((g_o < 0.85).astype(np.uint8), np.ones((7, 7), np.uint8)))
    paper_n = np.where((hole > 0)[..., None], fill(C, hole), C)
    inkr = np.clip(ours[..., :3] / np.maximum(paper_o, 1e-3), 0, 1)
    Lp = cv2.GaussianBlur(cv2.cvtColor(paper_n, cv2.COLOR_BGR2GRAY), (0, 0), 0.5 * K)
    vis = np.clip((Lp - 0.12) / 0.4, 0, 1) ** 1.5
    win = cv2.GaussianBlur(cv2.dilate(((z == 4) | (z == 5)).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 0.4 * K)
    # в обманках (пятна зоны 4 без обязательных слов) буквы только проступают — обрывки, не текст
    nl4, lab4 = cv2.connectedComponents((z == 4).astype(np.uint8))
    req = req_components(lab4, nl4)
    dec = cv2.GaussianBlur((~req[lab4]).astype(np.float32), (0, 0), 0.6 * K)
    win = win * (1 - 0.82 * dec)
    vis = np.where((z == 2) & (not FREE), vis * (0.04 + 0.96 * win), vis)
    # крупные обманки (> 60 мм²) открывают целые слова — там буквы только призраком
    ar4 = np.bincount(lab4.ravel(), minlength=nl4)
    bigd = cv2.GaussianBlur(((~req[lab4]) & (ar4[lab4] > 60 * K * K)).astype(np.float32), (0, 0), 1.2 * K)
    if not FREE: vis = vis * (1 - 0.95 * np.clip(bigd * 2, 0, 1))
    out = paper_n * (1 - (1 - inkr) * vis[..., None])
    out = out * (1 - fw) + ours[..., :3] * fw                       # у рваного края — наш лист как есть
    rgba = np.dstack([np.clip(out, 0, 1), A])
    cv2.imwrite(pre + '.png', (rgba * 255 + .5).astype(np.uint8))
    tbl = np.full((H, W, 3), 0.10, np.float32)
    view = tbl * (1 - A[..., None]) + out * A[..., None]
    cv2.imwrite(pre + '_view.jpg', (np.clip(view, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    # проверка: контраст слова = 1 − тёмные буквы / бумага (по яркости), на листе
    L = json.load(open(lay, encoding='utf-8')); gv = cv2.cvtColor(np.clip(view, 0, 1), cv2.COLOR_BGR2GRAY)
    def con(x0, x1, top, bot):
        r = (slice(int(top * K), int(bot * K)), slice(int(x0 * K), int(x1 * K)))
        if A[r].mean() < 0.5: return 0.0
        ink_px = (g_o[r] < 0.5) & (A[r] > 0.5)
        if ink_px.sum() < 5: return 0.0
        return round(float(1 - np.median(gv[r][ink_px]) / max(np.median(Lp[r]), 1e-3)), 3)
    rep = {'must_read': {}, 'must_not': {}, 'warp': warp.round(4).tolist(),
           'burned_share_of_zone1': round(float((A[z == 1] < 0.5).mean()), 3),
           'paper_lost_outside_zone1': round(float(((A < 0.5) & (al > 0.5) & (z != 1)).mean() / max((al > 0.5).mean(), 1e-6)), 3)}
    for w, base, x0, x1 in GOOD:
        rep['must_read'][w] = con(x0, x1, base, base + 4.5)
    rep['must_read']['…арт'] = con(SIG[0], SIG[2], SIG[1], SIG[3])
    for l in L['lines']:
        for w, x0, x1 in l['words']:
            if w in MUST_NOT and l['top'] > 120:
                rep['must_not'][w] = con(x0, x1, l['top'], l['bottom'])
    goodw = {'в', '1998-м', 'за', 'рулём', 'версия'}
    rep['other_readable'] = {}
    for l in L['lines']:
        if l['top'] < 120: continue
        for w, x0, x1 in l['words']:
            c = con(x0, x1, l['top'], l['bottom'])
            if c > 0.25 and w not in goodw:
                rep['other_readable'][f"{w}@{l['top']:.0f}"] = c
    json.dump(rep, open(pre + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False))


def mock(od):
    """грубый макет обгорания прямо на кадре (BURN-2): сгоревшее — синим, тёмные зоны — бурым; NB3 делает настоящим"""
    fr = cv2.imread(f'{od}/burn_frame.jpg').astype(np.float32) / 255; cw = fr.shape[0]
    z = cv2.imread(f'{od}/burn_zones_sheet.png', cv2.IMREAD_GRAYSCALE)
    m = np.float32([[1, 0, -X0 * K], [0, 1, -Y0 * K]])
    zf = cv2.warpAffine(z, m, (cw, cw), flags=cv2.INTER_NEAREST, borderValue=0)
    tgt = np.select([zf == 2, zf == 3, zf == 4, zf == 5], [1.0, 0.5, 0.2, 0.0], 0.0).astype(np.float32)
    nl, lab = cv2.connectedComponents((zf == 4).astype(np.uint8))
    rg = np.random.default_rng(SEED + 7)
    area_c = np.bincount(lab.ravel(), minlength=nl)
    big = area_c > (60 * K * K)                                                    # больше ~60 мм² — крупное пятно
    lv = np.where(big, rg.uniform(0.15, 0.3, nl), rg.uniform(0.3, 0.72, nl)).astype(np.float32)
    tgt = np.where(zf == 4, lv[lab], tgt)
    req = req_components(lab, nl, X0, Y0)
    bigd = cv2.GaussianBlur(((~req[lab]) & big[lab]).astype(np.float32), (0, 0), 1.0 * K)
    gone = (zf == 1)
    d = cv2.distanceTransform((~gone).astype(np.uint8), cv2.DIST_L2, 5) / K
    tgt = np.maximum(tgt, np.clip(1 - d / 6, 0, 1) * (zf != 5))
    dk = cv2.GaussianBlur(tgt, (0, 0), 3.5 * K)
    dk = np.where(zf == 4, np.minimum(dk, tgt + 0.1), dk)
    dk = cv2.GaussianBlur(dk, (0, 0), 0.8 * K)
    tan = np.array([0.50, 0.68, 0.84], np.float32); deep = np.array([0.03, 0.045, 0.065], np.float32)
    t = dk[..., None]
    tone = np.where(t < 0.5, 1 + (tan - 1) * (t / 0.5), tan + (deep - tan) * ((t - 0.5) / 0.5))
    vis = np.clip((0.95 - t) / 0.5, 0.0, 1) ** 1.5
    vis = vis * (1 - 0.85 * np.clip(bigd * 2, 0, 1))[..., None]                    # в крупных обманках — текст призраком
    paper = (fr.sum(2) > 0) & (zf > 0)
    # текст оставить только в окнах и у рваного края: остальной NB3 не должен ни сохранить, ни выдумать
    from nb3_hybrid import fill
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    # в обманках текста в макете нет: буквы туда кладёт merge (иначе NB3 рисует свои и они двоятся с нашими)
    keep = cv2.dilate((((zf == 4) & req[lab]) | (zf == 5)).astype(np.uint8), np.ones((int(0.6 * K),) * 2, np.uint8)) > 0
    keep |= (zf == 3)
    ink = cv2.dilate((g < 0.8).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    fr = np.where((ink & ~keep & paper)[..., None], fill(fr, (ink & ~keep & paper).astype(np.uint8)), fr)
    out = np.where(paper[..., None], tone * (1 - (1 - fr) * vis), fr)
    sh = cv2.GaussianBlur((paper & ~gone).astype(np.float32), (0, 0), 5)[..., None]
    bg = np.broadcast_to(BLUE, fr.shape) * (1 - 0.35 * np.roll(np.roll(sh, 5, 0), 3, 1))
    out = np.where((gone | (zf == 0))[..., None], bg, out)
    cv2.imwrite(f'{od}/burn_mock.jpg', (np.clip(out, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])


def outline(od):
    """BURN-5B: чистая половина, вырезано только сгоревшее (синим) — тон и нагар NB3 решает сам по образцам"""
    fr = cv2.imread(f'{od}/burn_frame.jpg').astype(np.float32) / 255; cw = fr.shape[0]
    z = cv2.imread(f'{od}/burn_zones_sheet.png', cv2.IMREAD_GRAYSCALE)
    m = np.float32([[1, 0, -X0 * K], [0, 1, -Y0 * K]])
    zf = cv2.warpAffine(z, m, (cw, cw), flags=cv2.INTER_NEAREST, borderValue=0)
    gone = (zf == 1)
    sh = cv2.GaussianBlur(((zf > 0) & ~gone).astype(np.float32), (0, 0), 5)[..., None]
    bg = np.broadcast_to(BLUE, fr.shape) * (1 - 0.35 * np.roll(np.roll(sh, 5, 0), 3, 1))
    out = np.where((gone | (zf == 0))[..., None], bg, fr)
    cv2.imwrite(f'{od}/burn_outline.jpg', (np.clip(out, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])


if __name__ == '__main__':
    if sys.argv[1] == 'frame':
        frame(*sys.argv[2:5])
    elif sys.argv[1] == 'outline':
        outline(sys.argv[2])
    elif sys.argv[1] == 'mock':
        mock(sys.argv[2])
    elif sys.argv[1] == 'merge':
        merge(*sys.argv[2:7])
