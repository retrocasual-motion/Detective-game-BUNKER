# wall_drag.py — карточки и нити доски настоящей мышью, по кадрам.
# Запуск: python tools/wall_drag.py <base_url> <out_dir> [страница=index.html] [WxH=1920x1080] [доп. параметры адреса]
# Серии: drag_NN — лист «doc2» тянут вниз и вправо и отпускают; pull_NN — от кнопки «doc2» тянут нить к листу «ph2»;
# cut — двойной щелчок по нити «doc1 — ph1» снимает её; behind — лист уводят вниз, за лампу; desk — тот же расклад со стола.
# Печатает состояние доски (window.__wall) после каждого шага.
import sys, os
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; page = sys.argv[3] if len(sys.argv) > 3 else 'index.html'; W, H = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else '1920x1080').split('x')); extra = sys.argv[5] if len(sys.argv) > 5 else ''
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + page + '?clean=1&view=desk' + extra); pg.wait_for_function('window.__ready === true', timeout=90000); pg.wait_for_timeout(2500); pg.evaluate('window.__phTime(0)')
    pg.evaluate("window.__view('wall', true)"); pg.evaluate('window.__phTime(40)'); pg.wait_for_timeout(300)
    shot = lambda n: pg.screenshot(path=os.path.join(out, n + '.png')); st = lambda: pg.evaluate('window.__wall()'); pt = lambda i, dx=0, dy=0: pg.evaluate('window.__wallPt("%s", %f, %f)' % (i, dx, dy))
    shot('a_start'); print('начало', st())
    x, y = pt('doc2', 0, -0.06); pg.mouse.move(x, y); pg.mouse.down()                 # за бумагу, ниже кнопки
    for i in range(1, 7): pg.mouse.move(x + 30 * i, y + 22 * i, steps=2); pg.wait_for_timeout(60); shot('drag_%02d' % i)
    pg.mouse.up(); pg.wait_for_timeout(120); shot('drag_end'); print('после переноса', st())
    x, y = pt('doc2'); x2, y2 = pt('ph2', 0, -0.03); pg.mouse.move(x, y); pg.mouse.down()   # от кнопки — нить
    for i in range(1, 6): pg.mouse.move(x + (x2 - x) * i / 5, y + (y2 - y) * i / 5, steps=2); pg.wait_for_timeout(60); shot('pull_%02d' % i)
    pg.mouse.up(); pg.wait_for_timeout(120); shot('pull_end'); print('после нити', st())
    a, c = pt('doc1'), pt('ph1'); pg.mouse.dblclick((a[0] + c[0]) / 2, (a[1] + c[1]) / 2); pg.wait_for_timeout(150); shot('cut'); print('нить снята', st())
    x, y = pt('doc1', 0, -0.06); pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x - 60, H * 0.72, steps=6); pg.mouse.up(); pg.wait_for_timeout(150); shot('behind'); print('лист за лампой', st())
    pg.evaluate("window.__view('desk', true)"); pg.evaluate('window.__phTime(40)'); pg.wait_for_timeout(300); shot('desk')
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
