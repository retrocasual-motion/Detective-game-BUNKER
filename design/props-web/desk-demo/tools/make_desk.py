# make_desk.py — карты столешницы следователя (2,2 × 0,94 м): дерево из скана и слой лака со следами работы.
# Дерево — скан с Poly Haven (CC0) или прежнее фото GEN52; оно ложится на стол целиком, без повтора (плитка не видна).
# Лак — отдельный слой: где он цел, где затёрт руками, царапины, круги от стакана, пыль у стены, волнистость плёнки.
# Выход (в <tex>): desk_<v>_a.jpg — цвет 8192 × 3500 (0,27 мм на точку); desk_<v>_n.png — рельеф дерева; desk_<v>_orm.jpg — шероховатость дерева;
#   desk_coat.jpg — лак: R — сколько лака, G — его шероховатость; desk_coat_n.png — рельеф лака (царапины, волнистость). Слой лака общий для вариантов.
# Запуск: python tools/make_desk.py <папка сканов polyhaven> <tex> a|b|c [coat]
import sys, os, numpy as np, cv2
PH, TEX, VAR = sys.argv[1], sys.argv[2], sys.argv[3]; COAT = 'coat' in sys.argv[4:]
W, H, DW, DD = 8192, 3500, 2.2, 0.94; PPM = W / DW; W2, H2 = W // 2, H // 2
rng = np.random.default_rng(462)

def fbm(w, h, cell_m, octaves=4, seed=0):
    """Плавный шум 0…1; cell_m — размер крупнейшей ячейки, м."""
    r = np.random.default_rng(1000 + seed); out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0; ppm = w / DW
    for o in range(octaves):
        c = max(2, cell_m / (2 ** o) * ppm); g = r.random((int(h / c) + 3, int(w / c) + 3), dtype=np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.5
    out /= tot; lo, hi = np.percentile(out[::8, ::8], (1, 99)); return np.clip((out - lo) / (hi - lo + 1e-6), 0, 1)
sig = lambda v: 1 / (1 + np.exp(-np.clip(v, -30, 30)))
u8 = lambda v: (np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8)

# ---------- следы работы (в осях стола, метры: x — вдоль, z — к сидящему; строка 0 — у стены)
def wear(w, h):
    ppm = w / DW; x = ((np.arange(w, dtype=np.float32) + 0.5) / ppm - DW / 2)[None, :]; z = ((np.arange(h, dtype=np.float32) + 0.5) / ppm - DD / 2)[:, None]; k = w / 4096
    n1, n2, n3 = fbm(w, h, 0.5, 4, 1), fbm(w, h, 0.12, 4, 2), fbm(w, h, 0.03, 3, 3)
    # место рук: перед сидящим, шире у края; затёрто неровно
    work = np.exp(-((x - 0.05) / 0.62) ** 2) * sig((z - 0.12) / 0.09) * (0.45 + 0.55 * n1) * (0.6 + 0.4 * n2)
    work = np.clip(work + 0.5 * np.exp(-((x + 0.62) / 0.2) ** 2 - ((z - 0.3) / 0.16) ** 2) * n2, 0, 1)                    # и там, куда кладут папки
    # царапины: много мелких (чаще в месте рук), немного длинных
    scr = np.zeros((h, w), np.uint8); dens = (0.25 + work); dens = dens / dens.max()
    for i in range(1500):
        while True:
            px, py = rng.integers(0, w), rng.integers(0, h)
            if rng.random() < dens[py, px]: break
        ln = np.exp(rng.normal(np.log(0.022), 0.7)) * ppm; a = rng.normal(0, 0.45) if rng.random() < 0.7 else rng.uniform(0, np.pi)
        q = (int(px + np.cos(a) * ln), int(py + np.sin(a) * ln)); cv2.line(scr, (int(px), int(py)), q, int(rng.uniform(40, 200)), 1, cv2.LINE_AA)
    for i in range(18):
        px, py = rng.uniform(0.05, 0.95) * w, rng.uniform(0.25, 0.97) * h; a = rng.normal(0, 0.6); ln = rng.uniform(0.08, 0.3) * ppm; pts = [(px, py)]
        for s in range(4): a += rng.normal(0, 0.07); pts.append((pts[-1][0] + np.cos(a) * ln / 4, pts[-1][1] + np.sin(a) * ln / 4))
        cv2.polylines(scr, [np.array(pts, np.int32)], False, int(rng.uniform(120, 255)), max(1, int(round(k))), cv2.LINE_AA)
    scr = scr.astype(np.float32) / 255
    # круги от стакана: справа у края (свежий) и слева (старый, едва виден); кольцо неполное
    ring = np.zeros((h, w), np.float32)
    for cx, cz, r, wd, s, sd in ((0.63, 0.2, 0.037, 0.0016, 1.0, 7), (0.69, 0.235, 0.037, 0.0014, 0.55, 8), (-0.9, -0.05, 0.034, 0.002, 0.35, 9)):
        d = np.hypot(x - cx, z - cz); ang = np.arctan2(z - cz, x - cx); part = np.clip(0.55 + 0.6 * np.sin(ang * 1.0 + sd) + 0.25 * np.sin(ang * 3.0 + sd * 2), 0, 1)
        ring += s * np.exp(-((d - r) / wd) ** 2) * part * (d < r + 0.02)
    # пыль: полоса у стены и дальние углы
    dust = np.clip(sig((-z - 0.33) / 0.05) * (0.5 + 0.5 * n2) + 0.5 * sig((np.abs(x) - 0.95) / 0.06) * sig((-z - 0.1) / 0.1) * n1, 0, 1)
    # разводы от ладоней и тряпки
    smudge = np.clip((n2 - 0.55) * 2.2, 0, 1) * (0.3 + 0.7 * work)
    # кромка у сидящего: лак стёрт рукавами (полоса 1,5 см), неровно
    edge = np.clip(sig((z - (DD / 2 - 0.016)) / 0.004) * (0.35 + 0.65 * n3), 0, 1)
    return dict(work=work, scr=scr, ring=np.clip(ring, 0, 1), dust=dust, smudge=smudge, edge=edge, n1=n1, n2=n2, n3=n3)

# ---------- слой лака (общий)
if COAT or not os.path.exists(os.path.join(TEX, 'desk_coat_n.png')):
    m = wear(W2, H2)
    amount = np.clip(0.92 - 0.34 * m['work'] - 0.5 * m['edge'] - 0.08 * m['n1'], 0.2, 1)
    rough = np.clip(0.08 + 0.05 * m['n1'] + 0.2 * m['work'] + 0.24 * m['dust'] + 0.5 * m['scr'] + 0.22 * m['ring'] + 0.1 * m['smudge'] + 0.25 * m['edge'], 0.08, 0.9)
    cv2.imwrite(os.path.join(TEX, 'desk_coat.jpg'), u8(np.dstack([np.zeros_like(rough), rough, amount])), [cv2.IMWRITE_JPEG_QUALITY, 93])      # BGR: R — лак, G — шероховатость
    # рельеф плёнки лака, м: царапины (15 мкм), мелкая «шагрень» (3 мм) и пологая волнистость (9 см)
    ppm = W2 / DW; hgt = -15e-6 * m['scr'] + 2.2e-6 * (fbm(W2, H2, 0.0035, 2, 21) - 0.5) + 170e-6 * (fbm(W2, H2, 0.09, 3, 22) - 0.5) - 8e-6 * m['ring']; hgt = hgt.astype(np.float32)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8 * ppm; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8 * ppm
    gx *= 10; gy *= 10      # усиление ×10 (материал: clearcoatNormalScale 0,1): уклоны волнистости меньше шага 8-битной карты
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1); n = np.dstack([nz, (gy * nz), (-gx * nz)])                                # BGR: B = z, G = +y (вверх картинки), R = +x
    cv2.imwrite(os.path.join(TEX, 'desk_coat_n.png'), u8(n * 0.5 + 0.5), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    print('coat: amount', round(float(amount.mean()), 2), 'rough', round(float(rough.mean()), 2), 'max slope', round(float(np.percentile(np.hypot(gx, gy), 99)), 4))

# ---------- дерево
def place(img, rot, r0, hf, size):
    """Скан → стол: повернуть волокном вдоль стола, взять полосу по глубине (доли высоты), растянуть на всю столешницу."""
    if rot: img = np.rot90(img, 1)
    hh = img.shape[0]; img = img[int(r0 * hh):int((r0 + hf) * hh)]; return cv2.resize(np.ascontiguousarray(img), size, interpolation=cv2.INTER_AREA if img.shape[1] >= size[0] else cv2.INTER_LANCZOS4)
if VAR == 'a':                                                      # прежнее фото столешницы (GEN52 W1)
    alb = cv2.resize(cv2.imread(os.path.join(TEX, 'wood_a.jpg')), (W, H), interpolation=cv2.INTER_LANCZOS4)
    rg = cv2.resize(cv2.imread(os.path.join(TEX, 'wood_orm.jpg'))[..., 1], (W2, H2), interpolation=cv2.INTER_AREA)
    nor = cv2.resize(cv2.imread(os.path.join(TEX, 'wood_n.png')), (W2, H2), interpolation=cv2.INTER_AREA); tint, sat = (1, 1, 1), 1.0
else:
    sid, rot, r0, hf, tint, sat = {'b': ('wood_table_001', True, 0.104, 0.627, (1.5, 1.52, 1.6), 0.85), 'c': ('dark_wood', False, 0.24, 0.47, (1.0, 1.03, 1.1), 0.8)}[VAR]
    d = os.path.join(PH, sid); alb = place(cv2.imread(os.path.join(d, 'diff_8k.jpg')), rot, r0, hf, (W, H))
    rg = place(cv2.imread(os.path.join(d, 'rough_4k.jpg'), cv2.IMREAD_GRAYSCALE), rot, r0, hf, (W2, H2))
    nsrc = cv2.imread(os.path.join(d, 'nor_4k.jpg'))
    if rot: nsrc = np.dstack([nsrc[..., 0], nsrc[..., 2], 255 - nsrc[..., 1]])       # поворот картинки на 90° поворачивает и вектор: x' = −y, y' = x (каналы B, G, R)
    nor = place(nsrc, rot, r0, hf, (W2, H2))
m = wear(W, H); a = alb.astype(np.float32) / 255
g = a.mean(2, keepdims=True); a = np.clip((g + (a - g) * sat) * np.array(tint, np.float32), 0, 1)
if VAR != 'a': lo = cv2.GaussianBlur(a, (0, 0), 40); a = np.clip(lo + (a - lo) * 0.78, 0, 1)      # полосы волокна у скана резче, чем под старым лаком                      # скан насыщеннее, чем дерево под старым лаком
a *= (0.95 + 0.1 * m['n1'])[..., None]                                                                               # пятна тона
a = a * (1 + 0.14 * m['work'])[..., None] + 0.012 * m['work'][..., None]                                               # затёртое место светлее и белёсее
a = a * (1 + 0.5 * m['scr'] * (0.4 + 0.6 * m['n2']))[..., None]                                                        # царапины в лаке светлее
a = a * (1 + 0.1 * m['ring'])[..., None] + 0.01 * m['ring'][..., None]
a = a * (1 + 0.3 * m['edge'])[..., None]; dust = (0.05 * m['dust'])[..., None]; a = a * (1 - dust) + np.array((0.3, 0.33, 0.35), np.float32) * dust
cv2.imwrite(os.path.join(TEX, 'desk_%s_a.jpg' % VAR), u8(a), [cv2.IMWRITE_JPEG_QUALITY, 90])
r = rg.astype(np.float32) / 255; wk = cv2.resize(m['work'], (W2, H2), interpolation=cv2.INTER_AREA)
base = np.clip(0.52 + (r - float(r.mean())) * 0.9 + 0.12 * wk, 0.25, 0.95)                                             # дерево под лаком матовое; блеск даёт лак
cv2.imwrite(os.path.join(TEX, 'desk_%s_orm.jpg' % VAR), u8(np.dstack([np.zeros_like(base), base, np.ones_like(base)])), [cv2.IMWRITE_JPEG_QUALITY, 92])
cv2.imwrite(os.path.join(TEX, 'desk_%s_n.png' % VAR), nor, [cv2.IMWRITE_PNG_COMPRESSION, 9])
print(VAR, 'albedo mean (B, G, R)', (a.reshape(-1, 3)[::97].mean(0) * 255).round(1), 'base rough', round(float(base.mean()), 2),
      [(f, os.path.getsize(os.path.join(TEX, f)) // 1024) for f in sorted(os.listdir(TEX)) if f.startswith('desk_' + VAR) or f.startswith('desk_coat')])
