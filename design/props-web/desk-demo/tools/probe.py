# probe.py <url> <file.js> — открыть страницу демо (с &dbg=1) и выполнить отладочный JS, напечатать результат
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': int(sys.argv[3]) if len(sys.argv) > 3 else 2400, 'height': int(sys.argv[4]) if len(sys.argv) > 4 else 1350}, device_scale_factor=1); pg.goto(sys.argv[1]); pg.wait_for_function('window.__ready === true', timeout=40000); pg.wait_for_timeout(600)
    print(pg.evaluate(open(sys.argv[2], encoding='utf-8').read())); b.close()
