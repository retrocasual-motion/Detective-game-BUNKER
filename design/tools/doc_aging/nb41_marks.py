"""Блокнот Мики (41): чистовые страницы — строки её рукой + рабочие пометки и пустой крючок (автор, 13.12).

Пометки — кадр NB3 DK41-2, крючок — DK41-3. Стр. 6 — «две партии» обведено; 8 — «офис» → «кто??»; 12 — вопросы 1–3, третий
пустой; 13 — «Капец.» без обводки; 14 — крючок. Остальные страницы — без пометок.
python -X utf8 design/tools/doc_aging/nb41_marks.py   → 41/final/p01…p14.jpg
"""
import os, sys
import cv2
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from nb41_pages import M, PLATE, load, page, paint, save

INK = np.float32([0x8f, 0x50, 0x24])
BOX = {  # кадр, x0, y0, x1, y1
 'ring': (2, 990, 280, 1650, 540), 'arrow': (2, 1750, 300, 2090, 500), 'who': (2, 130, 640, 520, 880),
 'n1': (2, 620, 640, 755, 880), 'n2': (2, 790, 640, 960, 880), 'n3': (2, 1000, 640, 1160, 880),
 'hook': (3, 900, 540, 1330, 1190)}


def ink_alpha(p):
    g = np.asarray(Image.open(p).convert('RGB')).astype(np.float32)[..., :2].mean(-1) / 255
    bg = cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)), (0, 0), 25)
    return np.clip((np.clip((bg - g) / np.maximum(bg - .15, 1e-3), 0, 1) - .10) / .55, 0, 1)


def marks(L):
    F = {n: ink_alpha(f'{M}marks/nb3_DK41-{n}.jpg') for n in (2, 3)}; out = {}
    for k, (f, x0, y0, x1, y1) in BOX.items():
        a = F[f][y0:y1, x0:x1]; yy, xx = np.nonzero(a > .3)
        out[k] = a[max(yy.min() - 3, 0):yy.max() + 4, max(xx.min() - 3, 0):xx.max() + 4]
    # «?» — из её же строки «Организатор — медик?»
    q = next(q for q in L if q['text'].endswith('медик?'))
    a = np.asarray(Image.open(f"{M}lines/{q['file']}"))[..., 3].astype(np.float32) / 255
    col = (a > .3).any(0); e = int(np.nonzero(col)[0].max()); s = e
    while col[max(s - 5, 0):s].any(): s -= 1
    out['q'] = a[:, s - 2:e + 3]; out['q_base'] = q['base']
    return out


def put(im, D, k, x, y, w, h=None, rot=0, fat=0):
    """Рисунок k: левый верхний угол x, y, ширина w (высота h — растянуть). fat — толщина штриха под строку."""
    a = D[k]; h = h or w * a.shape[0] / a.shape[1]
    if fat: a = cv2.dilate(a, np.ones((fat, fat), np.uint8))
    a = cv2.resize(a, (int(w), int(h)), interpolation=cv2.INTER_AREA)
    R = cv2.getRotationMatrix2D((w / 2, h / 2), rot, 1); R[0, 2] += x; R[1, 2] += y
    return paint(im, a, INK, R)


def at(pos, text, sub):
    """x начала и конца куска sub в строке text, линия в этом месте."""
    x, y, w, k = pos[text]; i = text.index(sub); n = len(text)
    a, b = x + w * i / n, x + w * (i + len(sub)) / n
    return a, b, y + k * ((a + b) / 2 - x)


def noring(q, al):
    """Стр. 13: «Капец.» без обводки — снять длинные штрихи."""
    if 'Капец' in q['text']:
        n, lab, st, _ = cv2.connectedComponentsWithStats((al > .2).astype(np.uint8), connectivity=8)
        big = [i for i in range(1, n) if st[i, 2] > 250]
        al = al * (cv2.dilate(np.isin(lab, big).astype(np.uint8), np.ones((5, 5), np.uint8)) == 0)
    return al, 0


def shift12(q, al):
    return al, (75 if q['text'].startswith(('Дата', 'Девичья')) else 0)


def main():
    L, P = load(); D = marks(L); os.makedirs(M + 'final', exist_ok=True)
    for pg in range(1, 15):
        im, pos = page(pg, L, P[PLATE[pg]], {13: noring, 12: shift12}.get(pg))
        if pg == 6:
            a, b, y = at(pos, 'д.5. Выдача. Таблица — две партии,', 'две партии,')
            im = put(im, D, 'ring', a - 22, y - 108, b - a + 58, 168)
        if pg == 8:
            a, b, y = at(pos, 'Версия: главный не он — «офис».', '«офис».')
            im = put(im, D, 'ring', a - 35, y - 105, b - a + 60, 165)
            im = put(im, D, 'arrow', b + 5, y - 145, 120, rot=14); im = put(im, D, 'who', b + 62, y - 262, 250)
        if pg == 12:
            for k, t, w in (('n1', 'Дата рождения — ?', 50), ('n2', 'Девичья фамилия матери — ?', 66)):
                x, y, _, _ = pos[t]; h = w * D[k].shape[0] / D[k].shape[1]; im = put(im, D, k, x - 88, y - h, w)
            x, y, _, _ = pos['Девичья фамилия матери — ?']; y += 209
            h = 64 * D['n3'].shape[0] / D['n3'].shape[1]; im = put(im, D, 'n3', x - 88, y - h, 64)
            im = paint(im, D['q'], INK, [[1, 0, x + 12], [0, 1, y - D['q_base']]])
        if pg == 14:
            im = put(im, D, 'hook', 1330, 585, 330, fat=2)
        save(im, f'{M}final/p{pg:02d}.jpg')
    print('готово')


main()
