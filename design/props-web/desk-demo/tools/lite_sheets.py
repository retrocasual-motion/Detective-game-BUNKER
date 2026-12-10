# lite_sheets.py — подготовить листы дела (сессия TECH) для лёгкой страницы: вырезка по охвату бумаги, карта нормалей,
# тени по форме листа (для стола и для доски) и список листов sheets.js, который читает lite.html.
# Запуск: python tools/lite_sheets.py <папка демо на диске> [tools/lite_sheets.json]
# Список листов — в tools/lite_sheets.json: id, name (подпись в подсказке осмотра), src (картинка листа RGBA),
# normal (карта нормалей того же размера, ось y — вниз по картинке), desk (место на столе: x, z, поворот).
# Исходные файлы TECH не меняются: всё пишется в <папка демо>/sheets/ и <папка демо>/sheets.js.
import sys, os, json, io
from PIL import Image, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
demo = sys.argv[1]; cfg = json.load(io.open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'lite_sheets.json'), encoding='utf-8'))
PPM = cfg.get('px_per_mm', 7.5619)      # точек на миллиметр у листов TECH: 1588 точек = 210 мм
A4W = 210.0 * PPM; CARD = 0.115          # ширина целого листа на доске, м (как cardW в lite.json)
out = os.path.join(demo, 'sheets'); os.makedirs(out, exist_ok=True); rows = []
for s in cfg['sheets']:
    im = Image.open(s['src']).convert('RGBA'); pad = 6; bb = im.getchannel('A').getbbox()
    bb = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad)); im = im.crop(bb); w, h = im.size; i = s['id']
    im.save(os.path.join(out, i + '.png')); row = {'id': i, 'name': s['name'], 'file': 'sheets/%s.png' % i, 'px': [w, h], 'wk': round(w / A4W, 5), 'desk': s['desk']}
    if s.get('normal'):
        Image.open(s['normal']).convert('RGB').crop(bb).save(os.path.join(out, i + '_n.png')); row['normal'] = 'sheets/%s_n.png' % i
    a = im.getchannel('A')
    md = 48; c = Image.new('L', (w + 2 * md, h + 2 * md), 0); c.paste(a, (md, md)); c = c.filter(ImageFilter.GaussianBlur(9))      # стол: поле 6 мм, размытие 1,2 мм — тень у самого листа
    t = Image.new('RGBA', c.size, (0, 0, 0, 0)); t.putalpha(c); t.save(os.path.join(out, i + '_shd.png')); row['shd'] = 'sheets/%s_shd.png' % i; row['md'] = md
    mw = int(round(0.024 / (CARD * w / A4W) * w)); c = Image.new('L', (w + 2 * mw, h + 2 * mw), 0); c.paste(a, (mw + 9, mw + 36))      # доска: поле 24 мм в размере листа доски, тень сдвинута вниз и вправо
    n = c.filter(ImageFilter.GaussianBlur(14)); f = c.filter(ImageFilter.GaussianBlur(42)); g = np.linspace(0, 1, c.size[1])[:, None]
    r = np.asarray(n, float) * (1 - 0.7 * g) + np.asarray(f, float) * 0.9 * g      # у булавки тень узкая, к низу листа шире и мягче: низ отходит от пробки
    t = Image.new('RGBA', c.size, (0, 0, 0, 0)); t.putalpha(Image.fromarray(np.clip(r, 0, 255).astype(np.uint8)))
    t.resize((c.size[0] // 2, c.size[1] // 2), Image.LANCZOS).save(os.path.join(out, i + '_shw.png')); row['shw'] = 'sheets/%s_shw.png' % i
    rows.append(row); print(i, 'охват', bb, 'размер', [w, h], 'мм', [round(w / PPM, 1), round(h / PPM, 1)])
js = '// sheets.js — листы дела в лёгкой странице (стол, осмотр в руках, доска). Файл пишет tools/lite_sheets.py по tools/lite_sheets.json: руками не править.\n' \
     '// file — картинка листа с прозрачностью по форме бумаги; normal — рельеф (ось y — вниз по картинке); shd, shw — тени по форме листа для стола и доски;\n' \
     '// px — размер картинки; wk — ширина листа в долях целого А4; md — поле тени стола в точках картинки; desk — место на столе: x, z, поворот.\n' \
     'export const SHEETS = ' + '[' + ','.join(chr(10) + ' ' + json.dumps(r, ensure_ascii=False) for r in rows) + chr(10) + ']' + ';\n'
io.open(os.path.join(demo, 'sheets.js'), 'w', encoding='utf-8', newline='').write(js); print('sheets.js:', len(rows), 'листов')
