"""Одна ручка — один вид штриха: выравнивает толщину и густоту чернил у вырезок руки одного человека на листе.

Автор 11.12: «если он на одном документе пишет одной и той же ручкой, то это должно быть заметно». Цвет пасты
у вырезок и так один (sig_extract / hand_extract перекрашивают в пасту листа), но у NB3 штрих разной толщины: подпись
и инициалы, уменьшенные в графе, выходят тоньше и бледнее строк. Скрипт меряет штрих каждой вырезки в том размере,
в каком она стоит на рендере (ширина в px рендера = ширина CSS × масштаб render.js), и подгоняет «подгоняемые»
под среднее «эталонных»: ширина штриха (эллипс k px в исходнике: k > 0 — шире, k < 0 — тоньше) и гамма альфы.

python -P -E -X utf8 ink_even.py --ref файл.png:ширина ... --fit файл.png:ширина ...
Выход: <файл>_even.png рядом с каждым подгоняемым (+ .json с k, g и замерами).
"""
import argparse, json
import cv2
import numpy as np
from PIL import Image


def alpha(path):
    return np.asarray(Image.open(path).convert('RGBA'))


def adjust(a, k, g):
    al = a[..., 3].astype(np.float32) / 255
    if k:   # k > 0 — штрих шире, k < 0 — тоньше
        el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (abs(k), abs(k)))
        al = cv2.dilate(al, el) if k > 0 else cv2.erode(al, el)
    b = a.copy(); b[..., 3] = ((al ** g) * 255 + .5).astype(np.uint8)
    return b


def measure(a, w):
    im = Image.fromarray(a, 'RGBA'); h = max(round(im.height * w / im.width), 1)
    al = np.asarray(im.resize((w, h), Image.LANCZOS))[..., 3] / 255
    m = al > 0.25
    e = cv2.Canny((m * 255).astype(np.uint8), 50, 150) > 0
    return float(al[al > 0.1].mean()), float(2 * m.sum() / max(e.sum(), 1))   # густота, толщина штриха в px


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ref', nargs='+', required=True); ap.add_argument('--fit', nargs='+', required=True)
    a = ap.parse_args()
    spl = lambda s: (s.rsplit(':', 1)[0], int(s.rsplit(':', 1)[1]))
    refs = [measure(alpha(p), w) for p, w in map(spl, a.ref)]
    td, tw = np.mean([r[0] for r in refs]), np.mean([r[1] for r in refs])
    print(f'эталон: густота {td:.3f}, толщина {tw:.2f}')
    for p, w in map(spl, a.fit):
        src = alpha(p); best = None
        for k in range(-8, 9):
            for g in (1.3, 1.15, 1.0, 0.9, 0.8, 0.7, 0.6):
                d, t = measure(adjust(src, k, g), w)
                err = abs(d - td) / td + abs(t - tw) / tw
                if best is None or err < best[0]:
                    best = (err, k, g, d, t)
        _, k, g, d, t = best
        out = p[:-4] + '_even.png'
        Image.fromarray(adjust(src, k, g), 'RGBA').save(out)
        d0, t0 = measure(src, w)
        json.dump({'src': p, 'k': k, 'g': g, 'was': [round(d0, 3), round(t0, 2)], 'now': [round(d, 3), round(t, 2)],
                   'ref': [round(td, 3), round(tw, 2)]}, open(out[:-4] + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
        print(f'{out}: k={k} g={g}; было {d0:.3f}/{t0:.2f} → {d:.3f}/{t:.2f}')


if __name__ == '__main__':
    main()
