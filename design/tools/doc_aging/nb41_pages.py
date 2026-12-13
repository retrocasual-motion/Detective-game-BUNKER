"""Блокнот Мики (41): 14 страниц — чистая страница NB3 (NF41-P1, P2) + строки её руки (nb41_lines.py) по клеткам.

Из кадра NB3 вырезается лишний узкий ряд клеток (34 px). Базовая линия — на каждой второй линейке, на 5–8 px выше.
python -X utf8 design/tools/doc_aging/nb41_pages.py
"""
import json, os, random
import cv2
import numpy as np
from PIL import Image

M = 'E:/Projects/bunker-media/probes/doc_aging/41/'
S = 1.3                                   # кадр 1752 px → 2278 px
ROW_L = [209, 272, 347, 424, 504, 584, 665, 746, 827, 907, 988, 1068, 1149, 1229, 1309, 1389, 1469, 1549, 1629,
         1709, 1789, 1869, 1949, 2029]    # линейки у x = 270 (после вырезки ряда)
TILT = -0.0075                            # линейка справа чуть выше
JOIN = {'Англ. —', 'Наживка —', 'раскладывает.', 'не стал — сразу,', 'Признала — дальше ни слова', 'правда, кто-нибудь'}
ROWS = {13: [5, 10, 12]}                  # стр. 13: «Капец.» отдельно, ночная строка ниже
PLATE = {1: 1, 2: 1, 3: 2, 4: 1, 5: 2, 6: 2, 7: 1, 8: 2, 9: 1, 10: 2, 11: 1, 12: 2, 13: 1, 14: 2}


def plate(n):
    im = cv2.imread(f'{M}nb3_NF41-P{n}.jpg').astype(np.float32)
    h, w = im.shape[:2]; out = np.zeros((h - 34, w, 3), np.float32)
    for x in range(w):
        c = int(round(1629 + TILT * (x - 270))) + 9
        col = np.concatenate([im[:c, x], im[c + 34:, x]])
        for t in range(8):                # мягкий стык
            a = (t + 1) / 9; col[c - 4 + t] = im[c - 4 + t, x] * (1 - a) + im[c + 30 + t, x] * a
        out[:, x] = col
    if n == 1:                            # чёрные штрихи генератора в правом загнутом углу похожи на письмо — убрать
        pg = np.zeros(out.shape[:2], np.float32)
        cv2.fillPoly(pg, [np.int32([[1418, 2124], [1576, 1990], [1578, 2012], [1500, 2078], [1458, 2122]])], 1)
        pg = cv2.GaussianBlur(pg, (0, 0), 2.5)
        c = cv2.GaussianBlur(cv2.morphologyEx(out, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), (0, 0), 1.5)
        m = cv2.GaussianBlur(cv2.dilate(np.clip((c.mean(-1) - out.mean(-1) - 25) / 30, 0, 1), np.ones((3, 3))), (0, 0), .8)
        out = out + (c - out) * (m * pg * .85)[..., None]
    return cv2.resize(out, None, fx=S, fy=S, interpolation=cv2.INTER_LANCZOS4).clip(0, 255)


def paint(im, al, ink, A):
    m = cv2.warpAffine(al, np.float32(A), (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR)[..., None] * .93
    lum = im.mean(-1, keepdims=True) / 225
    return im * (1 - m) + ink * np.clip(lum, .55, 1.05) * m


def page(pg, L, base, edit=None):
    """Страница и места её строк: текст → (x, y линии, ширина, наклон). edit(q, al, x) → (al, сдвиг x) — правка строки."""
    rnd = random.Random(410 + pg); im = base.copy(); rows = []; glue = False; pos = {}
    for q in [q for q in L if q['page'] == pg]:
        (rows[-1].append(q) if glue else rows.append([q])); glue = q['text'] in JOIN
    for r, row in enumerate(rows):
        idx = ROWS[pg][r] if pg in ROWS else 2 + 2 * r
        x = (258 + rnd.uniform(-9, 12)) * S; slope = rnd.uniform(-.0085, -.002); k = TILT + slope
        x0 = x; y0 = (ROW_L[idx] + TILT * (x / S - 270)) * S - rnd.uniform(5, 9)
        for q in row:
            a = np.asarray(Image.open(f"{M}lines/{q['file']}")); al = a[..., 3].astype(np.float32) / 255
            ink = a[0, 0, :3][::-1].astype(np.float32); dx = 0
            if edit: al, dx = edit(q, al)
            w = al.shape[1]; x += dx
            im = paint(im, al, ink, [[1, 0, x], [k, 1, y0 - q['base'] + k * (x - x0)]])
            pos[q['text']] = (x, y0 + k * (x - x0), w, k); x += w + 34
        if x - 34 > 1560 * S: print('  стр.', pg, 'строка', r + 1, 'до x =', round((x - 34) / S))
    return im, pos


def save(im, f):
    cv2.imwrite(f, im.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])


def load():
    return json.load(open(M + 'lines/lines.json', encoding='utf-8')), {1: plate(1), 2: plate(2)}


if __name__ == '__main__':
    os.makedirs(M + 'pages', exist_ok=True)
    L, P = load()
    for pg in range(1, 15):
        save(page(pg, L, P[PLATE[pg]])[0], f'{M}pages/p{pg:02d}.jpg')
    print('готово')
