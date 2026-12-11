"""Рукописная записка: строки руки NB3 (hand_extract.py) на чистую бумагу NB3 — по линейкам, одной толщиной штриха.

Порядок (записка 44, автор 11.12): бумага и рука — разными кадрами NB3 (в одном кадре NB3 пишет как шрифт), потом
этот скрипт: общий масштаб по высоте заглавных, базовая линия строки — на линейку, толщина штриха подгоняется
(ink_even.adjust) под ширину шариковой ручки в мм, паста — по таблице HANDS.md, чернила кладутся умножением на бумагу
(фактура и сгибы видны сквозь штрих).

python -P -E -X utf8 note_compose.py spec.json
spec: {"paper": путь, "out": путь, "px_per_mm": 9.8, "cap_mm": 4.6, "stroke_mm": 0.44,
       "lines": [{"file": путь, "rule_y": 514, "x": 322, "ink": "#2a52b5"}, ...]}
"""
import json, sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('\\', 1)[0].rsplit('/', 1)[0])
from ink_even import adjust, measure


def dense_rows(al):
    cnt = (al > 80).sum(1); thr = cnt.max() * 0.35
    rows = np.where(cnt >= thr)[0]
    return rows[0], rows[-1]


def main():
    sp = json.load(open(sys.argv[1], encoding='utf-8'))
    paper = np.asarray(Image.open(sp['paper']).convert('RGB')).astype(np.float32)
    ppm = sp['px_per_mm']; cap = sp['cap_mm'] * ppm; stroke = sp['stroke_mm'] * ppm
    pieces = [np.asarray(Image.open(l['file']).convert('RGBA')) for l in sp['lines']]
    caps = [dense_rows(p[..., 3]) for p in pieces]
    src_cap = float(np.median([b - t for t, b in caps]))
    s = cap / src_cap
    out = paper.copy(); rep = []
    for l, p, (t, b) in zip(sp['lines'], pieces, caps):
        w = max(round(p.shape[1] * s), 1)
        best = None
        for k in range(-8, 9):
            for g in (1.3, 1.15, 1.0, 0.9, 0.8, 0.7):
                d, wd = measure(adjust(p, k, g), w)
                e = abs(wd - stroke) / stroke + abs(d - 0.78) * 0.5
                if best is None or e < best[0]: best = (e, k, g, d, wd)
        _, k, g, d, wd = best
        q = Image.fromarray(adjust(p, k, g), 'RGBA'); h = max(round(q.height * s), 1)
        q = np.asarray(q.resize((w, h), Image.LANCZOS)).astype(np.float32)
        al = q[..., 3:4] / 255
        ink = np.array([int(l['ink'][i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
        x0 = l['x']; y0 = round(l['rule_y'] - b * s) + l.get('lift', -1)
        reg = out[y0:y0 + h, x0:x0 + w]
        al = al[:reg.shape[0], :reg.shape[1]]
        out[y0:y0 + h, x0:x0 + w] = reg * (1 - al * (1 - ink))
        rep.append({'file': l['file'], 'k': k, 'g': g, 'density': round(d, 3), 'stroke_px': round(wd, 2), 'at': [x0, y0, w, h]})
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sp['out'])
    json.dump({'scale': s, 'target_stroke_px': stroke, 'lines': rep}, open(sp['out'][:-4] + '.json', 'w'), indent=1)
    print(json.dumps({'scale': round(s, 3), 'target_stroke_px': round(stroke, 2), 'lines': [(r['k'], r['g'], r['stroke_px']) for r in rep]}))


if __name__ == '__main__':
    main()
