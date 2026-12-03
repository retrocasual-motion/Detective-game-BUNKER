# perf.py — замер скорости страницы демо в headless Chrome (Playwright): вызывает window.__perf() (кнопка «Скорость»).
# Запуск:  python tools/perf.py <base_url> "имя=index.html?параметры@WxH" ...
# Цифры этого компьютера — не цифры ноутбука игрока: смотреть на видеокарту в выводе и сравнивать варианты между собой.
import sys
from playwright.sync_api import sync_playwright
base = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'])
    for a in sys.argv[2:]:
        name, rest = a.split('=', 1); size = (1366, 768)
        if '@' in rest: rest, s = rest.rsplit('@', 1); size = tuple(int(v) for v in s.split('x'))
        pg = b.new_page(viewport={'width': size[0], 'height': size[1]}, device_scale_factor=1); msgs = []
        pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
        pg.goto(base + rest); pg.wait_for_function('window.__ready === true', timeout=60000); pg.wait_for_timeout(1500)
        print('== ' + name); print(pg.evaluate('window.__perf()')); print('; '.join(msgs)); pg.close()
    b.close()
