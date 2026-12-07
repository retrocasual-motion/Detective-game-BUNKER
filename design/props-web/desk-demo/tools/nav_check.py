# nav_check.py — стрелки «к доске» / «к столу» как у игрока: обычные часы страницы, кнопки и клавиши, разные окна; замер.
# Запуск: python tools/nav_check.py <base_url> <out_dir> [страница=lite.html] [WxH,WxH,…=1366x768,1280x800,2560x1080] [доп. параметры адреса]
# На каждое окно: кадр стола с кнопкой, щелчок по «К доске», кадр посреди пути и у доски, клавиша «вниз», кадр стола. Печатает замер (window.__perf).
import sys, os
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; page = sys.argv[3] if len(sys.argv) > 3 else 'lite.html'; sizes = (sys.argv[4] if len(sys.argv) > 4 else '1366x768,1280x800,2560x1080').split(','); extra = sys.argv[5] if len(sys.argv) > 5 else ''
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for sz in sizes:
        W, H = (int(v) for v in sz.split('x')); pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []
        pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
        pg.goto(base + page + '?x=1' + extra); pg.wait_for_function('window.__ready === true', timeout=90000); pg.wait_for_timeout(1500)
        shot = lambda n: pg.screenshot(path=os.path.join(out, '%s_%s.png' % (sz, n)))
        shot('1_desk'); up = pg.locator('#navUp'); print(sz, 'кнопка «К доске» видна:', up.is_visible())
        up.click(); pg.wait_for_timeout(300); shot('2_mid'); print('  посреди пути', pg.evaluate('window.__cam()'))
        pg.wait_for_timeout(700); shot('3_wall'); print('  у доски', pg.evaluate('window.__cam()'), 'кнопка «К столу» видна:', pg.locator('#navDown').is_visible())
        if sz == sizes[0]: print(pg.evaluate('window.__perf()'))
        pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(1000); shot('4_desk'); print('  снова стол', pg.evaluate('window.__cam()'))
        print('  сообщения:', [m for m in msgs if 'favicon' not in m][:6]); pg.close()
    b.close()
