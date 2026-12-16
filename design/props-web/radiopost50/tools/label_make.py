# -*- coding: utf-8 -*-
# label_make.py — снять вёрстку стойки радиопоста 50 со страницы tools/label_make.html (canvas, без генерации) и раскладку модели.
# Пишет в <out>: scale.png, marks.png (прозрачный), meter_sig.png, meter_psu.png, plate.png, print_rx.png, print_low.png (прозрачные),
#   layout.json (размеры из radiopost50.js — их читает tools/make_maps.py), label.png — ярлык бюро (tools/label_bureau.html).
# Запуск: python tools/label_make.py http://127.0.0.1:8750/ textures/pbr/src   (потом — tools/make_maps.py)
import sys, os, base64, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(base + 'tools/label_make.html')
    pg.wait_for_function('document.documentElement.dataset.ready', timeout=30000)
    for k in ('scale', 'marks', 'meter_sig', 'meter_psu', 'plate', 'print_rx', 'print_low', 'stk_low', 'print_back', 'keys_sym'):
        d = pg.evaluate("window.__label.%s.toDataURL('image/png')" % k)
        open(os.path.join(out, k + '.png'), 'wb').write(base64.b64decode(d.split(',')[1]))
    lay = pg.evaluate("import('../radiopost50.js').then(m => JSON.stringify(m.RADIO50))")
    open(os.path.join(out, 'layout.json'), 'w', encoding='utf-8').write(lay)
    print('fonts ok:', pg.evaluate("document.fonts.check('80px \"Segoe Print\"')"), 'errors:', errs)
    pg.goto(base + 'tools/label_bureau.html')
    pg.wait_for_function('document.documentElement.dataset.ready', timeout=30000)
    d = pg.evaluate("window.__label.color.toDataURL('image/png')")
    open(os.path.join(out, 'label.png'), 'wb').write(base64.b64decode(d.split(',')[1]))
    print('label ok, errors:', errs)
    b.close()
