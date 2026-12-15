"""Подпись из кадра NB3 (шесть вариантов на белом листе) → RGBA для вёрстки (способ SIG-N, подпись Ника).

Кадр делится на сетку 2×3 (колонки × ряды), из ячейки вынимаются чернила по разнице с бумагой (синяя паста темнее
в красном и зелёном каналах), обрезаются по краю чернил и перекрашиваются в пасту листа. Альфа — плотность чернил,
поэтому нажим и тонкие хвосты сохраняются.

python -P -E -X utf8 sig_extract.py <кадр NB3> <ячейка 1–6> <выход.png> [--ink #1b2a6e] [--grid 2x3]
Ячейки: 1 2 / 3 4 / 5 6 (слева направо, сверху вниз).
--box x0,y0,x1,y1 (px кадра) — вместо ячейки, когда подпись шире ячейки (полная «А. Коул» в SIG-A2).
"""
import argparse, json, os
import cv2
import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('cell', type=int); ap.add_argument('out')
    ap.add_argument('--ink', default='#1b2a6e'); ap.add_argument('--grid', default='2x3')
    ap.add_argument('--pad', type=int, default=12)
    ap.add_argument('--box', default='')
    a = ap.parse_args()
    cols, rows = map(int, a.grid.split('x'))
    im = np.asarray(Image.open(a.src).convert('RGB')).astype(np.float32) / 255
    H, W, _ = im.shape
    r, c = divmod(a.cell - 1, cols)
    if a.box:
        bx0, by0, bx1, by1 = map(int, a.box.split(','))
        cell = im[by0:by1, bx0:bx1]
    else:
        cell = im[r * H // rows:(r + 1) * H // rows, c * W // cols:(c + 1) * W // cols]
    paper = np.median(cell.reshape(-1, 3), axis=0)
    dark = np.clip((paper[:2].mean() - cell[..., :2].mean(-1)) / max(paper[:2].mean() - 0.15, 1e-3), 0, 1)
    alpha = np.clip((dark - 0.06) / 0.7, 0, 1) ** 0.9
    # пятна чернил: точки и буквы инициалов оставить, пылинки (< 40 px) и всё, что касается края ячейки (край листа) — убрать
    n, lab, st, _ = cv2.connectedComponentsWithStats((alpha > 0.2).astype(np.uint8))
    h, w = alpha.shape
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 40
            and st[i, 0] > 0 and st[i, 1] > 0 and st[i, 0] + st[i, 2] < w and st[i, 1] + st[i, 3] < h]
    near = cv2.dilate(np.isin(lab, keep).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0   # тонкие хвосты штриха рядом
    alpha = alpha * near
    ys, xs = np.nonzero(alpha > 0.15)
    if not len(ys):
        raise SystemExit('в ячейке нет чернил')
    y0, y1 = max(ys.min() - a.pad, 0), min(ys.max() + a.pad, alpha.shape[0])
    x0, x1 = max(xs.min() - a.pad, 0), min(xs.max() + a.pad, alpha.shape[1])
    alpha = alpha[y0:y1, x0:x1]
    ink = np.array([int(a.ink[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
    out = np.zeros(alpha.shape + (4,), np.uint8)
    out[..., :3] = ink
    out[..., 3] = (alpha * 255 + .5).astype(np.uint8)
    Image.fromarray(out, 'RGBA').save(a.out)
    json.dump({'src': f'{os.path.basename(a.src)}, ' + (f'рамка {a.box}' if a.box else f'ячейка {a.cell}'), 'size_px': [int(x1 - x0), int(y1 - y0)], 'ink': a.ink},
              open(os.path.splitext(a.out)[0] + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(a.out, out.shape[1], out.shape[0])


if __name__ == '__main__':
    main()
