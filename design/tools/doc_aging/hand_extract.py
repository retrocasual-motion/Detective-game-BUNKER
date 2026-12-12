"""Рукописные строки из кадра NB3 (HW-…, design/documents/nb3/HAND_PROMPTS.md) → RGBA по строкам для вёрстки.

Чернила вынимаются как в sig_extract.py (VOICE): альфа по темноте в R/G, пылинки < 40 px убираются, перекраска в пасту
листа. Строки одного варианта делятся по связным пятнам: пятно идёт в строку, к базовой линии которой ближе его центр,
поэтому хвосты «р», «у» верхней строки не обрезаются нижней.

python -P -E -X utf8 hand_extract.py <кадр> x0,y0,x1,y1 <y раздела строк ...> <выход-префикс> [--ink #1f2f7c] [--min-area 40]
Выход: <префикс>_1.png, _2.png … (+ .json с рамкой источника).
"""
import argparse, json, os
import cv2
import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('box'); ap.add_argument('splits'); ap.add_argument('out')
    ap.add_argument('--ink', default='#1f2f7c'); ap.add_argument('--pad', type=int, default=10)
    ap.add_argument('--min-area', type=int, default=40)   # мельче — пылинка; мелкий почерк: точки «13.10.09» ~20 px
    a = ap.parse_args()
    bx0, by0, bx1, by1 = map(int, a.box.split(','))
    splits = [int(s) - by0 for s in a.splits.split(',') if s]
    im = np.asarray(Image.open(a.src).convert('RGB')).astype(np.float32)[by0:by1, bx0:bx1] / 255
    paper = np.median(im.reshape(-1, 3), axis=0)
    dark = np.clip((paper[:2].mean() - im[..., :2].mean(-1)) / max(paper[:2].mean() - 0.15, 1e-3), 0, 1)
    alpha = np.clip((dark - 0.06) / 0.7, 0, 1) ** 0.9
    n, lab, st, cen = cv2.connectedComponentsWithStats((alpha > 0.2).astype(np.uint8))
    ink = np.array([int(a.ink[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
    bounds = [-1e9] + splits + [1e9]
    for k in range(len(bounds) - 1):
        ids = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= a.min_area and bounds[k] <= cen[i][1] < bounds[k + 1]]
        m = np.isin(lab, ids).astype(np.uint8)
        near = cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0
        # тонкие хвосты рядом со своим пятном, но не чужие пятна
        other = cv2.dilate((np.isin(lab, [i for i in range(1, n) if i not in ids]) & (lab > 0)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        al = alpha * (near & ~(other & ~m.astype(bool)))
        ys, xs = np.nonzero(al > 0.15)
        y0, y1 = max(ys.min() - a.pad, 0), min(ys.max() + a.pad, al.shape[0])
        x0, x1 = max(xs.min() - a.pad, 0), min(xs.max() + a.pad, al.shape[1])
        al = al[y0:y1, x0:x1]
        out = np.zeros(al.shape + (4,), np.uint8); out[..., :3] = ink; out[..., 3] = (al * 255 + .5).astype(np.uint8)
        p = f'{a.out}_{k + 1}.png'
        Image.fromarray(out, 'RGBA').save(p)
        json.dump({'src': os.path.basename(a.src), 'box': [bx0 + int(x0), by0 + int(y0), bx0 + int(x1), by0 + int(y1)],
                   'ink': a.ink}, open(p[:-4] + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
        print(p, out.shape[1], out.shape[0])


if __name__ == '__main__':
    main()
