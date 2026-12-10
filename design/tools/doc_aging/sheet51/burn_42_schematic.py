"""Схемы сгорания половины 42 (дешёвые, кодом, для выбора автора; PLAN_51 §5.3, канон 42).

python burn_42_schematic.py <t2_42.png> <layout_51.json> <out.jpg>
Рисует 3 варианта рядом: сгорело (тёмный фон стола), нагар у кромки, потемнение; рамки слов —
зелёные (должны читаться: «в 1998», «за рулём», «версия», «…арт»), красные (не должны: канон L990, 02 E03).
"""
import sys, json, cv2, numpy as np

K = 7.5619  # px/мм листа

# граница сгоревшей правой части: ломаная сверху вниз (x, y мм); справа от неё — сгорело
RIGHT = {
    1: [(97, 100), (92, 116), (83, 121.5), (86, 124), (68, 127.5), (52, 131), (46, 140), (44, 152), (46, 165), (56, 173),
        (74, 178), (92, 182), (99, 185), (97, 191), (86, 196), (79, 202), (77, 206), (78, 210), (85, 218), (88, 230),
        (86, 242), (82, 256), (90, 272), (98, 297)],
    2: [(97, 100), (92, 116), (83, 121.5), (90, 126), (95, 140), (93, 160), (96, 178), (99, 185), (97, 191), (90, 197),
        (80, 203), (77, 206), (79, 211), (86, 220), (88, 232), (85, 246), (84, 262), (92, 280), (98, 297)],
    3: [(97, 100), (92, 116), (83, 121.5), (86, 124), (68, 127.5), (52, 131), (46, 140), (44, 152), (46, 165), (56, 173),
        (74, 178), (92, 182), (99, 185), (97, 191), (86, 196), (79, 202), (77, 206), (78, 210), (85, 218), (88, 230),
        (86, 242), (82, 256), (90, 272), (98, 297)],
}
# нижний левый угол: ломаная от левого края до низа; ниже-левее — сгорело (съедает «НХ», «арт» остаётся)
CORNER = {
    1: [(0, 250), (14, 256), (27, 262), (38, 265), (45, 268.5), (45.5, 276), (49, 286), (56, 297)],
    2: [(0, 236), (12, 246), (24, 256), (36, 263), (45, 268.5), (45.5, 276), (49, 286), (56, 297)],
    3: [(0, 250), (14, 256), (27, 262), (38, 265), (45, 268.5), (45.5, 276), (49, 286), (56, 297)],
}
NAMES = {1: '1 — справа сгорело с заливом в середине, угол снизу; остальное тёмно-бурое, светлее у обрывков',
         2: '2 — справа край ровнее, середина не выгорела, а обуглилась (чёрная, держится); угол больше',
         3: '3 — как 1, но потемнение пятнами по складкам: лист был смят в кулаке (новый след, DV-I)'}

GOOD = [('в 1998', 118.5, 65, 80), ('за рулём', 186.7, 76, 91), ('версия', 206.2, 60, 72)]
BAD = ['погиб.', 'И потом?', 'анкете', 'Даррен', 'Колдер.', 'семья', 'Мать', 'Лондон,', 'Германии.', 'Вывод:']


def poly_mask(pts, close, H, W):
    p = np.array([(x * K, y * K) for x, y in pts + close], np.int32)
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [p], 1); return m


def noise(H, W, cell, seed):
    g = np.random.default_rng(seed).random((H // cell + 3, W // cell + 3)).astype(np.float32)
    return cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)[:H, :W]


def warp(xx, yy, H, W, seed, amp):
    """неровная форма пятен: координаты сдвинуты шумом на ±amp мм"""
    return (xx + (noise(H, W, int(4 * K), seed) - 0.5) * 2 * amp,
            yy + (noise(H, W, int(4 * K), seed + 1) - 0.5) * 2 * amp)


def islands(H, W, v):
    """где бумага прогрелась меньше. У четырёх обрывков — обязательно; ещё столько же «пустых» пятен на полях,
    на пустой строке и под текстом, чтобы обрывки не выглядели подсвеченными. Пятна рыжие, не белые."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / K
    wx, wy = warp(xx, yy, H, W, 50 + v, 1.6)
    isl = np.zeros((H, W), np.float32)
    win = [(w[2], w[3], w[1] + 2.0, 2.3) for w in GOOD] + [(46, 58, 273.5, 3.0)]
    rng = np.random.default_rng(60 + v)
    decoys = [(3, 20, 140 + rng.random() * 30, 5), (2, 16, 200 + rng.random() * 20, 6), (6, 22, 252 + rng.random() * 8, 4),
              (24, 40, 266, 2.5)]
    if v == 3:
        decoys += [(4, 14, 120 + rng.random() * 8, 3), (8, 22, 178 + rng.random() * 6, 3)]
    for i, (x0, x1, yc, sy) in enumerate(win + decoys):
        cx, sx = (x0 + x1) / 2 + 1.0, (x1 - x0) / 2 + 2.5
        k = 1.0 if i < len(win) else 0.75
        isl = np.maximum(isl, k * np.exp(-(((wx - cx) / sx) ** 4 + ((wy - yc) / sy) ** 2)))
    n = noise(H, W, int(1.6 * K), 70 + v) * 0.6 + noise(H, W, int(0.6 * K), 80 + v) * 0.4
    return np.clip(isl * (0.75 + 0.5 * n), 0, 1)


def variant(v, img, H, W):
    right = poly_mask(RIGHT[v], [(210, 297), (210, 100)], H, W)
    corner = poly_mask(CORNER[v], [(0, 297)], H, W)
    burned = np.clip(right + corner, 0, 1)
    d = cv2.distanceTransform((1 - burned).astype(np.uint8), cv2.DIST_L2, 5) / K   # мм до сгоревшего
    n = noise(H, W, int(6 * K), v) * 0.6 + noise(H, W, int(2 * K), v + 9) * 0.4
    nf = noise(H, W, int(0.7 * K), v + 19)
    char = np.clip(1 - (d - 0.5 - 1.6 * n - 0.6 * nf) / 1.2, 0, 1)                # чёрная кромка 1–3 мм
    if v == 3:   # смятый лист: тёмное по складкам, светлее в ложбинах
        crump = noise(H, W, int(7 * K), 33) * 0.6 + noise(H, W, int(2.2 * K), 34) * 0.4
        base = 0.92 + 0.12 * np.clip((crump - 0.3) * 2.5, 0, 1)
    else:
        base = 0.97 + 0.06 * n
    dark = np.clip(base - 0.54 * islands(H, W, v), 0, 1)
    dark = np.maximum(dark, np.clip(1 - d / (3 + 4 * n), 0, 1))                       # у кромки темнее
    if v == 2:   # середина не прогорела насквозь, а обуглилась: чёрная, в трещинах, бумага держится
        bay = poly_mask(RIGHT[1], [(99, 185), (99, 125)], H, W) * (1 - right)
        db = cv2.distanceTransform((1 - bay).astype(np.uint8), cv2.DIST_L2, 5) / K
        cb = np.clip(1 - (db - 1.5 * n - 0.8 * nf) / 1.5, 0, 1)
        char = np.maximum(char, cb * (0.7 + 0.3 * noise(H, W, int(0.35 * K), v + 29)))
        dark = np.maximum(dark, np.clip(1 - db / (3 + 4 * n), 0, 1))
    # бумага: 0 — исходная, 0.5 — рыжая, 1 — чёрно-бурая; текст чёрный, но тонет в тёмном
    tan = np.array([0.50, 0.68, 0.84], np.float32); deep = np.array([0.03, 0.045, 0.065], np.float32)
    t = np.clip(dark, 0, 1)[..., None]
    tone = np.where(t < 0.5, 1 + (tan - 1) * (t / 0.5), tan + (deep - tan) * ((t - 0.5) / 0.5))
    # обугленная бумага темнеет до цвета краски: контраст текста падает вместе с бумагой
    vis = np.clip((1 - t) / 0.4, 0.06, 1)
    out = tone * (1 - (1 - img[..., :3]) * vis)
    out = out * (1 - char[..., None]) + np.array([0.035, 0.035, 0.045]) * char[..., None]
    a = img[..., 3] * (1 - burned)
    bg = np.full_like(out, 0.10)
    return out * a[..., None] + bg * (1 - a[..., None])


def main():
    src, lay, out = sys.argv[1:4]
    img = cv2.imread(src, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    H, W = img.shape[:2]
    L = json.load(open(lay, encoding='utf-8'))
    boxes_bad = []
    for l in L['lines']:
        for w, x0, x1 in l['words']:
            if w in BAD and l['top'] > 120:
                boxes_bad.append((l['top'], l['bottom'], x0, x1))
    tiles = []
    for v in (1, 2, 3):
        t = variant(v, img, H, W)
        t = (np.clip(t, 0, 1) * 255).astype(np.uint8)
        for top, bot, x0, x1 in boxes_bad:
            cv2.rectangle(t, (int(x0 * K), int(top * K)), (int(x1 * K), int(bot * K)), (40, 40, 220), 2)
        for _, base, x0, x1 in GOOD:
            cv2.rectangle(t, (int(x0 * K), int((base - 0.6) * K)), (int(x1 * K), int((base + 4.6) * K)), (40, 200, 40), 3)
        cv2.rectangle(t, (int(46 * K), int(269 * K)), (int(58 * K), int(278 * K)), (40, 200, 40), 3)
        t = t[int(108 * K):, :int(150 * K)]
        cv2.putText(t, str(v), (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 3, (255, 255, 255), 6)
        tiles.append(t)
    cv2.imwrite(out, np.hstack([np.pad(x, ((0, 0), (0, 12), (0, 0))) for x in tiles]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(json.dumps(NAMES, ensure_ascii=False))


if __name__ == '__main__':
    main()
