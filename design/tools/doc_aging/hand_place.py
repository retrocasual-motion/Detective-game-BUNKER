"""Ставит вырезанные строки руки NB3 (hand_extract.py) в вёрстку листа по базовой линии.

В вёрстке место строки — <img data-hand="ключ" src="" style="">. Спецификация (JSON):
  {"dir": "E:/Projects/bunker-media/probes/doc_aging/hand/",
   "cap": 16,                      # высота заглавных в CSS px (одна на все строки человека)
   "cap_from": "name",             # по какой строке мерить высоту заглавных
   "lift": 5,                      # базовая линия почерка на столько px выше линейки (TECH: 4–6)
   "lines": {"name": {"file": "gab_V1_1.png", "left": 8, "line": 45}, ...}}
line — y линейки в системе координат родителя img (px CSS). Поворота нет (ART-153: «по линии»).
Базовая линия строки — низ плотной полосы букв (ряды, где чернил > 35 % от максимума).

python -P -E -X utf8 hand_place.py <layout.html> <spec.json> [-o out.html]
"""
import argparse, json, re
import numpy as np
from PIL import Image


def band(path):
    al = np.asarray(Image.open(path).convert('RGBA'))[..., 3] > 80
    rows = al.sum(1).astype(float)
    ys = np.nonzero(rows > 0.35 * rows.max())[0]
    return int(ys.min()), int(ys.max()), al.shape[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('layout'); ap.add_argument('spec'); ap.add_argument('-o', default='')
    a = ap.parse_args()
    sp = json.load(open(a.spec, encoding='utf-8'))
    d = sp['dir']
    t, b, _ = band(d + sp['lines'][sp['cap_from']]['file'])
    s = sp['cap'] / (b - t)
    html = open(a.layout, encoding='utf-8').read()
    for key, ln in sp['lines'].items():
        top_, base, w = band(d + ln['file'])
        top = ln['line'] - sp['lift'] - base * s
        src = 'file:///' + (d + ln['file']).lstrip('/')
        style = f"width:{w * s:.1f}px;left:{ln['left']}px;top:{top:.1f}px"
        html, n = re.subn(rf'<img class="sig L-silva" data-hand="{key}" src="[^"]*" style="[^"]*">',
                          f'<img class="sig L-silva" data-hand="{key}" src="{src}" style="{style}">', html)
        assert n == 1, key
        print(key, ln['file'], style)
    open(a.o or a.layout, 'w', encoding='utf-8').write(html)


if __name__ == '__main__':
    main()
