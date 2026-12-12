# проверка устройств на столе: кнопка «Стойка», перенос вещи мышью, переходы к доске и к телефону по кадрам (шаг часов 40 мс), лампа и без
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in (1, 0):
        msgs = []; pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1); pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:200]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
        pg.goto(base + 'lite.html?lamp=%d' % lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(5000)
        get = lambda: {t['id']: t for t in pg.evaluate('window.__deskItems()')}
        pg.screenshot(path='%s/a_small_%d.png' % (out, lamp)); print('кнопка:', pg.inner_text('#bRack'))
        if lamp:
            pg.click('#bRack'); pg.wait_for_timeout(700); pg.screenshot(path='%s/a_big_%d.png' % (out, lamp)); print('кнопка:', pg.inner_text('#bRack'), [round(v, 3) for v in (get()['50']['x'], get()['50']['z'])])
            pg.click('#bRack'); pg.wait_for_timeout(700); pg.screenshot(path='%s/a_small2_%d.png' % (out, lamp))
            a = Image.open('%s/a_small_%d.png' % (out, lamp)).convert('RGB'); c = Image.open('%s/a_small2_%d.png' % (out, lamp)).convert('RGB')
            import numpy as np
            print('возврат к малой стойке, наибольшая разница:', int(np.abs(np.asarray(a, dtype=int) - np.asarray(c, dtype=int)).max()))
            # перенос камеры 24 мышью: вправо-вперёд на 150 точек
            it = get(); x, y = it['24']['sx'], it['24']['sy'] + 4; print('под указателем:', pg.evaluate('window.__deskPick(%f, %f)' % (x, y)))
            pg.mouse.move(x, y); pg.mouse.down();
            for i in range(1, 11): pg.mouse.move(x + 15 * i, y + 9 * i); pg.wait_for_timeout(30)
            pg.wait_for_timeout(300); pg.screenshot(path='%s/b_drag_%d.png' % (out, lamp)); pg.mouse.up(); pg.wait_for_timeout(300)
            it2 = get(); print('камера 24: было', [round(it['24'][k], 3) for k in ('x', 'z', 'y0')], 'стало', [round(it2['24'][k], 3) for k in ('x', 'z', 'y0')])
            # ноутбук в стойку не входит: тянем его к стойке
            x, y = it2['47']['sx'], it2['47']['sy'] + 10; pg.mouse.move(x, y); pg.mouse.down()
            for i in range(1, 21): pg.mouse.move(x + 30 * i, y - 14 * i); pg.wait_for_timeout(25)
            pg.wait_for_timeout(300); pg.screenshot(path='%s/b_drag47_%d.png' % (out, lamp)); pg.mouse.up(); it3 = get(); print('ноутбук 47: стало', [round(it3['47'][k], 3) for k in ('x', 'z', 'y0')])
            pg.evaluate("window.__deskSet('47', -0.5, 0.2, 0.1); window.__deskSet('24', 0.15, 0.02, 0.18)"); pg.wait_for_timeout(300)
        # переходы по кадрам
        pg.evaluate('window.__phTime(0)'); pg.evaluate("window.__view('wall')")
        for i in range(18): pg.evaluate('window.__phTime(40)'); pg.screenshot(path='%s/w%d_%02d.png' % (out, lamp, i))
        pg.evaluate("window.__view('desk')")
        for i in range(18): pg.evaluate('window.__phTime(40)')
        pg.screenshot(path='%s/w%d_back.png' % (out, lamp)); pg.evaluate('window.__phoneView(true)')
        for i in range(24): pg.evaluate('window.__phTime(40)'); pg.screenshot(path='%s/p%d_%02d.png' % (out, lamp, i))
        pg.evaluate('window.__phoneView(false)')
        for i in range(24): pg.evaluate('window.__phTime(40)')
        pg.screenshot(path='%s/p%d_back.png' % (out, lamp))
        print('лампа', lamp, 'сообщения', msgs[:8]); pg.close()
    b.close()
    for lamp in (1, 0):
        for tag, n, step in (('w', 18, 2), ('p', 24, 3)):
            fr = [Image.open('%s/%s%d_%02d.png' % (out, tag, lamp, i)).resize((640, 360)) for i in range(0, n, step)][:8]
            s = Image.new('RGB', (4 * 640, 2 * 360)); [s.paste(im, ((i % 4) * 640, (i // 4) * 360)) for i, im in enumerate(fr)]; s.save('%s/strip_%s%d.png' % (out, tag, lamp))
