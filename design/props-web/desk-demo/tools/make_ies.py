# make_ies.py <папка с .ies> <ies.js> — настоящие фотометрические файлы светильников (IESNA LM-63, тип C) в таблицы для шейдера.
# У каждого профиля: сила света по углу от оси (0…90°, шаг 1°) и по азимуту (шаг 15°; у осесимметричных — одна строка), пик приведён к 1.
# Источник файлов — примеры three.js r170 (examples/ies, набор с ieslibrary.com). Файлы читаются как данные; запуск: python -I (без сторонних модулей).
import sys, os, re, json
SRC, OUT = sys.argv[1], sys.argv[2]
NAMES = {'007cfb11e343e2f42e3b476be4ab684e': ('IES-A', 'BEGA 50975.6K3, 7,9 Вт'), '1a936937a49c63374e6d4fbed9252b29': ('IES-B', 'трековый прожектор ELS DT106, отражатель 15°'),
         '06b4cfdc8805709e767b5e2e904be8ad': ('IES-C', 'BEGA 50899.2K3, 11,5 Вт'), '02a7562c650498ebb301153dbbf59207': ('IES-D', 'BEGA 84659K4, прожектор 62 Вт')}
def interp(x, xs, ys):
    if x <= xs[0]: return ys[0]
    if x > xs[-1]: return 0.0
    for i in range(1, len(xs)):
        if x <= xs[i]: return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])
    return ys[-1]
def parse(path):
    t = open(path, encoding='latin-1').read(); i = t.upper().index('TILT='); rest = t[i:].split('\n', 1)[1]
    v = [float(x) for x in re.findall(r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?', rest)]
    mult, nv, nh, ptype = v[2], int(v[3]), int(v[4]), int(v[5]); k = 13
    va = v[k:k + nv]; k += nv; ha = v[k:k + nh]; k += nh; c = [[x * mult for x in v[k + h * nv:k + (h + 1) * nv]] for h in range(nh)]
    assert len(c[-1]) == nv, 'файл короче, чем обещает заголовок'
    return va, ha, c, ptype
res = []
for key, (lab, desc) in NAMES.items():
    va, ha, c, ptype = parse(os.path.join(SRC, key + '.ies')); assert ptype == 1, ptype
    cv = [[interp(float(a), va, row) for a in range(91)] for row in c]; mx = max(max(r) for r in cv)
    spread = max(max(r[j] for r in cv) - min(r[j] for r in cv) for j in range(91))
    if len(ha) == 1 or spread < 1e-3 * mx: rows = cv[:1]
    else:
        hm = ha[-1]; rows = []
        for th in range(0, 360, 15):
            a = th if hm >= 359 else (360 - th if th > 180 else th) if hm >= 179 else (180 - th % 180 if th % 180 > 90 else th % 180)
            rows.append([interp(float(a), ha, [r[j] for r in cv]) for j in range(91)])
    pk = max(max(r) for r in rows); rows = [[x / pk for x in r] for r in rows]; env = [max(r[j] for r in rows) for j in range(91)]
    half = next((j for j in range(91) if env[j] < 0.5 and j > env.index(max(env))), 90)
    res.append({'id': lab, 'name': desc, 'nv': 91, 'nh': len(rows), 'peak': round(pk, 1), 'half': half, 'data': [round(x, 4) for r in rows for x in r]})
    print(lab, desc, '| строк', len(rows), '| пик', round(pk), 'кд на', env.index(max(env)), '° | половина силы на', half, '° | на оси', round(sum(r[0] for r in rows) / len(rows), 3), '| углы файла до', va[-1], '°, азимут до', ha[-1], '°')
open(OUT, 'w', encoding='utf-8', newline='\n').write('// Профили светильников из файлов IES (tools/make_ies.py). Сила света: строки — азимут, столбцы — угол от оси 0…90°.\nexport const IES = ' + json.dumps(res, ensure_ascii=False) + ';\n')
