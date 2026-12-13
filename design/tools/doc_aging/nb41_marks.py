"""Блокнот Мики (41): пометки и рисунки (кадры NB3 DK41-1, DK41-2) поверх страниц.

python -X utf8 design/tools/doc_aging/nb41_marks.py   → 41/marks/pNN.jpg
"""
import os, sys
import cv2
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from nb41_pages import M, PLATE, load, page, paint, save

INK = np.float32([0x8f, 0x50, 0x24])
BOX = {  # кадр, x0, y0, x1, y1
 'hook': (1, 300, 150, 560, 760), 'fish': (1, 920, 150, 1480, 860), 'bare': (1, 1650, 150, 2080, 830),
 'radio': (1, 170, 980, 700, 1560), 'door': (1, 910, 1030, 1390, 1540), 'smile': (1, 1560, 1130, 2140, 1450),
 'under': (2, 120, 370, 890, 530), 'ring': (2, 990, 280, 1650, 540), 'arrow': (2, 1750, 300, 2090, 500),
 'who': (2, 130, 640, 520, 880), 'n1': (2, 620, 640, 755, 880), 'n2': (2, 790, 640, 960, 880), 'n3': (2, 1000, 640, 1160, 880),
 'tick': (2, 1205, 640, 1395, 880), 'd6': (2, 1430, 640, 1755, 880), 'score': (2, 1825, 640, 2260, 880),
 'cal': (2, 130, 985, 815, 1545), 'dots': (2, 1140, 965, 1850, 1545)}


def ink_alpha(p):
    g = np.asarray(Image.open(p).convert('RGB')).astype(np.float32)[..., :2].mean(-1) / 255
    bg = cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)), (0, 0), 25)
    return np.clip((np.clip((bg - g) / np.maximum(bg - .15, 1e-3), 0, 1) - .10) / .55, 0, 1)


def marks():
    F = {n: ink_alpha(f'{M}marks/nb3_DK41-{n}.jpg') for n in (1, 2)}; out = {}
    for k, (f, x0, y0, x1, y1) in BOX.items():
        a = F[f][y0:y1, x0:x1]; yy, xx = np.nonzero(a > .3)
        out[k] = a[max(yy.min() - 3, 0):yy.max() + 4, max(xx.min() - 3, 0):xx.max() + 4]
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
        print('  кольцо:', [tuple(int(v) for v in st[i]) for i in big])
        al = al * (cv2.dilate(np.isin(lab, big).astype(np.uint8), np.ones((5, 5), np.uint8)) == 0)
    return al, 0


def shift12(q, al):
    return al, (75 if q['text'].startswith(('Дата', 'Девичья')) else 0)


def main():
    L, P = load(); D = marks()
    for pg in (1, 4, 5, 6, 8, 11, 12, 13, 14):
        im, pos = page(pg, L, P[PLATE[pg]], {13: noring, 12: shift12}.get(pg))
        if pg == 1:
            a, b, y = at(pos, 'п.3. Главное. Источник: нет.', 'Источник: нет.')
            im = put(im, D, 'under', a - 10, y + 12, b - a + 30, 34)
            im0 = im; im = put(im0, D, 'cal', 1130, 1900, 560, fat=2); save(im, f'{M}marks/p01_cal.jpg')
            save(put(im0, D, 'hook', 1560, 1180, 150, fat=2), f'{M}marks/p01_hook.jpg')
            im = put(im, D, 'hook', 1560, 1180, 150, fat=2)
        if pg == 4:
            im = put(im, D, 'radio', 1270, 1230, 440, fat=2)
        if pg == 5:
            im = put(im, D, 'dots', 420, 1130, 620, fat=2); im = put(im, D, 'score', 1180, 1500, 330)
        if pg == 6:
            a, b, y = at(pos, 'д.5. Выдача. Таблица — две партии,', 'две партии,')
            im = put(im, D, 'ring', a - 45, y - 105, b - a + 80, 165)
        if pg == 8:
            a, b, y = at(pos, 'Версия: главный не он — «офис».', '«офис».')
            im = put(im, D, 'ring', a - 35, y - 105, b - a + 60, 165)
            im = put(im, D, 'arrow', b + 5, y - 150, 150, rot=10); im = put(im, D, 'who', b + 110, y - 260, 250)
        if pg == 11:
            x, y, w, _ = pos['Знает.']; im = put(im, D, 'under', x - 5, y + 14, w + 20, 34)
            im = put(im, D, 'fish', 1270, 1080, 440, fat=2)
        if pg == 12:
            for k, t, w in (('n1', 'Дата рождения — ?', 46), ('n2', 'Девичья фамилия матери — ?', 62)):
                x, y, _, _ = pos[t]; h = w * D[k].shape[0] / D[k].shape[1]; im = put(im, D, k, x - 85, y - h, w)
            x, y, _, _ = pos['Девичья фамилия матери — ?']; y += 208
            h = 60 * D['n3'].shape[0] / D['n3'].shape[1]; im = put(im, D, 'n3', x - 85, y - h, 60)
            im = put(im, D, 'tick', x + 5, y - 92, 85); im = put(im, D, 'd6', x + 130, y - 88, 185)
        if pg == 14:
            im = put(im, D, 'bare', 1290, 560, 330, fat=2)
        save(im, f'{M}marks/p{pg:02d}.jpg')


main()
