"""Разрыв 1, поправка автора 09.12: «слишком ровно и горизонтально, будто обводишь слово».
Линия идёт диагональю: слева ниже (≈130 мм у края), через верхушки «погиб.», под «Было. Я…», короткий излом (≈3 мм
вместо 6,5) между «Я…» и «в», над «в 1998» и дальше волной, задевая верхушки «разбил» (на 51 ниже «Я…» — только
верхушки букв, PLAN_51 §1), затем прежняя крутая часть через пустое поле (силуэт 22-02).
python -P -X utf8 tear_1b.py <layout_51.json>   — пишет tear.variants['1'] (прежний — в '1_a'), печатает проверку.
"""
import json, sys, random
import numpy as np
p = sys.argv[1]; d = json.load(open(p, encoding='utf-8'))
V = d['tear']['variants']; old = V.get('1_a') or V['1']; V['1_a'] = old   # '1_a' — прежняя (ступенька 6,5 мм)
oldp = np.array(old['points_mm'])
key = [(0, 130.0), (6, 129.3), (12, 128.4), (18, 127.5), (25, 126.6), (31, 126.5), (36.6, 126.45),
       (40, 125.8), (44, 124.65), (48, 124.0), (53, 123.7), (58, 123.6), (62.6, 123.55), (63.55, 123.5),
       (63.85, 122.7), (64.15, 121.55), (64.5, 120.5), (65.3, 119.75), (66.8, 119.3),
       (72, 118.85), (80, 118.7), (86, 118.85), (92, 119.45), (97, 119.75), (103, 119.6), (108, 119.1),
       (116, 117.7), (124, 116.3), (130, 115.0), (134, 114.1), (137.5, 112.6)]
right = [tuple(q) for q in oldp if q[0] >= 140.0]
key += right
rnd = random.Random(1951)
# шум: где рядом буквы — мелкий, в поле и у левого края — крупнее
pts = []
for (x0, y0), (x1, y1) in zip(key, key[1:]):
    n = max(1, int(np.hypot(x1 - x0, y1 - y0) / 0.5))
    for k in range(n):
        t = k / n; pts.append([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t])
pts.append(list(key[-1])); pts = np.array(pts)
nz = 0.0
for q in pts:
    x = q[0]
    if x >= 139.9: continue                      # правая часть — как была
    amp = 0.10 if 23 <= x <= 82 else 0.35
    nz = 0.8 * nz + rnd.uniform(-1, 1) * amp * 0.45
    q[1] += nz
pts = np.round(pts, 2)
xs, ys = pts[:, 0], pts[:, 1]
ty = lambda x: float(np.interp(x, xs, ys))
# проверка по чернилам самого листа (замер s51.png 09.12; строки сетки дают уровни на ~0,7 мм выше настоящих букв)
INK = {'O_base': 122.93, 'pauza_desc': 123.97, 'v_xh': 121.08, 'digits_top': 120.15, 'nerassk_desc': 118.82,
       'pogib_xh': (126.14, 127.86), 'razbil_top': 120.01}
errs = []
def need(cond, msg):
    if not cond: errs.append(msg)
for x in np.arange(25, 31.2, 0.1): need(ty(x) > 123.3, f'режет «О.:» x={x:.1f}')
for x in np.arange(31.3, 43.8, 0.1): need(ty(x) > INK['pauza_desc'] + 0.2, f'режет хвост «(пауза)» x={x:.1f}')
for x in np.arange(44.8, 63.52, 0.1): need(ty(x) > INK['O_base'] + 0.45, f'тесно под «Было. Я…» x={x:.1f} y={ty(x):.2f}')
for x in np.arange(64.56, 66.56, 0.1): need(ty(x) < INK['v_xh'] - 0.2, f'режет «в» x={x:.1f} y={ty(x):.2f}')
for x in np.arange(67.62, 80.18, 0.1): need(ty(x) < INK['digits_top'] - 0.15, f'режет «1998» x={x:.1f} y={ty(x):.2f}')
for x in np.arange(25, 56.5, 0.1): need(ty(x) > INK['nerassk_desc'] + 0.2, f'режет «не рассказывали?» x={x:.1f}')
lo, hi = INK['pogib_xh']
for x in np.arange(25, 36.6, 0.1): need(lo + 0.15 < ty(x) < lo + 0.8, f'«погиб.»: на 51 не только верхушки x={x:.1f} y={ty(x):.2f}')
for x in np.arange(81, 133, 0.1): need(ty(x) < INK['razbil_top'] + 0.6, f'на 51 больше верхушек «разбил…» x={x:.1f}')
errs = sorted(set(e.split(' x=')[0] for e in errs))
v = {'points_mm': pts.tolist(), 'left_edge_51_mm': round(float(ys[0]), 1), 'right_edge_51_mm': round(float(ys[-1]), 1),
     'ratio': round(float(ys[0] / ys[-1]), 2), 'cut_words': ['погиб. (верхушки на 51)', 'разбил (верх «б» на 51)'],
     'note_0912b': 'автор: «слишком ровно и горизонтально, будто обводишь слово» → диагональ слева, излом ≈3 мм, волна над «в 1998…»'}
V['1'] = v
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ошибки:', errs or 'нет', '| слева', v['left_edge_51_mm'], 'справа', v['right_edge_51_mm'], 'отношение', v['ratio'])
