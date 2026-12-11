"""Проверка половин 51/42 по чернилам листа: какая доля каждого слова на какой половине (канон L951, L990)."""
import sys, json, cv2, numpy as np
sheet, h51, h42, layout = sys.argv[1:5]
s = cv2.imread(sheet, 0); K = s.shape[1] / 210
A = {k: cv2.imread(p, cv2.IMREAD_UNCHANGED)[..., 3] for k, p in (('51', h51), ('42', h42))}
d = json.load(open(layout, encoding='utf-8'))
o = next(l for l in d['lines'] if l['text'].startswith('О.: (пауза)')); W = {w[0]: w for w in o['words']}
def share(x0, x1, y0, y1):
    ink = s[int(y0 * K):int(y1 * K), int(x0 * K):int(x1 * K)] < 130
    n = ink.sum(); return {k: round(float((ink & (a[int(y0 * K):int(y1 * K), int(x0 * K):int(x1 * K)] > 128)).sum() / max(n, 1)), 2) for k, a in A.items()}
rules = [('Было.', W['Было.'][1], W['Было.'][2], 119.5, 124, '51', 0.99), ('Я…', W['Я…'][1], W['Я…'][2], 119.5, 124, '51', 0.99),
         ('в', W['в'][1], W['в'][2], 119.5, 124, '42', 0.99), ('1998-м', W['1998-м'][1], W['1998-м'][2], 119.5, 124, '42', 0.97),
         ('не рассказывали?', 25, 56.5, 114, 119.3, '51', 0.99), ('(пауза)', W['(пауза)'][1], W['(пауза)'][2], 119.5, 124.4, '51', 0.99)]
res, bad = {}, []
for name, x0, x1, y0, y1, side, need in rules:
    sh = share(x0, x1, y0, y1); res[name] = sh
    if sh[side] < need: bad.append(f'{name}: на {side} только {sh[side]}')
sh = share(25, 36.6, 125.0, 128.2); res['погиб. (верхушки)'] = sh
if not (0.05 <= sh['51'] <= 0.45): bad.append(f'погиб.: на 51 доля {sh["51"]} (нужно 0,05–0,45 — только верхушки)')
print(json.dumps({'ok': not bad, 'bad': bad, 'shares': res}, ensure_ascii=False, indent=0))
