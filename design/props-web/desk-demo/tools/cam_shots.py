# cam_shots.py — снимки вида «Стол» для запомненных вариантов камеры (панель «Камера» на странице демо).
# Варианты — JSON-файл со списком {n, h, z, pitch, fov} (их читает Claude из данных страницы-артефакта, коллекция cams).
# Запуск: python tools/cam_shots.py http://127.0.0.1:8752/ cams.json <папка>      → <папка>/cam<N>_on.png и cam<N>_off.png
import sys, os, json
from playwright.sync_api import sync_playwright
base, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True); cams = sorted(json.load(open(src, encoding='utf-8')), key=lambda q: q['n'])
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'])
    for q in cams:
        for name, lamp in (('on', 1), ('off', 0)):
            pg = b.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1)
            pg.goto('%sindex.html?view=desk&clean=1&lamp=%d&ch=%s&cz=%s&cp=%s&cf=%s' % (base, lamp, q['h'], q['z'], q['pitch'], q['fov']))
            pg.wait_for_function('window.__ready === true', timeout=40000); pg.wait_for_timeout(900)
            f = os.path.join(out, 'cam%d_%s.png' % (q['n'], name)); pg.screenshot(path=f); print(f); pg.close()
    b.close()
