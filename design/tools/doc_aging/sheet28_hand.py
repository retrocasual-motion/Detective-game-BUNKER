"""Лист 28: строки Коннора из кадров NB3 HW-C4…C6 → RGBA-вырезки для вёрстки 28_seizure.html.
python -X utf8 sheet28_hand.py <media>/probes/doc_aging   Рамки — в долях ширины кадра /4 (как на просмотре 1310×800).
"""
import sys, cv2, numpy as np
from PIL import Image
R = sys.argv[1]; INK = (0x1b, 0x1b, 0x22)
P = {'nb3_HW-C4.jpg': {
        'm1': (98, 15, 235, 95), 't1': (243, 10, 1012, 98), 'n1': (1030, 10, 1110, 80),
        'm2': (98, 92, 232, 165), 't2': (243, 85, 905, 172), 'n2': (925, 80, 1100, 160),
        'm3': (98, 170, 235, 235), 'n3': (590, 165, 662, 230), 'm4': (745, 160, 885, 235), 'n4': (1205, 160, 1270, 225),
        'm5': (98, 245, 238, 310), 'n5': (585, 240, 662, 305), 'm6': (745, 240, 885, 305), 'n6': (1175, 235, 1225, 300),
        'm7': (98, 320, 240, 380), 'n7': (592, 315, 662, 375), 'm8': (745, 310, 885, 375), 'n8': (1198, 305, 1262, 370),
        'm9': (98, 390, 238, 460), 't9': (248, 385, 880, 480), 'n9': (888, 385, 950, 450), 'comma': (652, 50, 672, 100)},
     'nb3_HW-C5.jpg': {'note1': (20, 5, 1300, 120), 'tray': (20, 150, 545, 300), 'pierce': (545, 150, 785, 300), 'dot': (785, 150, 840, 300), 'date': (20, 330, 1300, 470),
        'raw': (20, 500, 1300, 650), 'obj': (20, 670, 1300, 800)},
     'nb3_HW-C6.jpg': {'t3': (20, 0, 800, 110), 't4': (20, 135, 800, 235), 't5': (20, 270, 800, 385), 't6': (20, 410, 800, 525),
        't7': (20, 540, 800, 660), 't8': (20, 680, 800, 800)}}
for f, boxes in P.items():
    im = np.asarray(Image.open(f'{R}/hand/{f}').convert('RGB')).astype(np.float32).min(-1) / 255
    al = np.clip((np.clip((0.97 - im) / 0.82, 0, 1) - 0.06) / 0.7, 0, 1) ** 0.9
    n, lab, st, cen = cv2.connectedComponentsWithStats((al > 0.2).astype(np.uint8))
    for k, b in boxes.items():
        x0, y0, x1, y1 = [v * 4 for v in b]
        ids = [i for i in range(1, n) if st[i, 4] >= 60 and x0 <= cen[i][0] < x1 and y0 <= cen[i][1] < y1]
        if k == 'comma': ids = ids[:1]
        m = cv2.dilate(np.isin(lab, ids).astype(np.uint8), np.ones((7, 7), np.uint8))
        a = al * m
        if 'C4' in f: a = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))   # штрих C4 толще: одна ручка на листе
        ys, xs = np.nonzero(a > .15)
        a = a[max(ys.min() - 8, 0):ys.max() + 8, max(xs.min() - 8, 0):xs.max() + 8]
        o = np.zeros(a.shape + (4,), np.uint8); o[..., :3] = INK; o[..., 3] = a * 255
        Image.fromarray(o).save(f'{R}/28/hand/{k}.png'); print(k, o.shape[1], o.shape[0])
