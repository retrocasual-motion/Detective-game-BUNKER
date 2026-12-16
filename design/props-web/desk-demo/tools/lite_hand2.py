# lite_hand2.py <страница> <out_dir> <метка> — (1) крышка под острым углом, (2) для сравнения вещи стола в руках: лист и папка
import sys, os
from playwright.sync_api import sync_playwright
url, out, tag = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True); q = lambda lamp: url + ('&' if '?' in url else '?') + 'clean=1&lamp=%d' % lamp
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1); pg.goto(q(1)); pg.wait_for_function('window.__ready === true', timeout=120000); pg.wait_for_timeout(4000); pg.evaluate('window.__phTime(0)')
    pg.keyboard.press('ArrowDown'); [pg.evaluate('window.__phTime(50)') for i in range(24)]; x, y = pg.evaluate('window.__unPt("seized")'); pg.mouse.click(x, y); [pg.evaluate('window.__phTime(50)') for i in range(40)]
    for i, pit in enumerate((-0.2, -0.3, -0.36, -0.42)):
        pg.evaluate('window.__unState({ yaw: 0.25, pit: %f })' % pit); pg.evaluate('window.__phTime(50)'); pg.wait_for_timeout(300); pg.screenshot(path='%s/graze_%s_%d.png' % (out, tag, i))
    pg.close()
    for lamp in (1, 0):
        pg = b.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1); pg.goto(q(lamp)); pg.wait_for_function('window.__ready === true', timeout=120000); pg.wait_for_timeout(4000); pg.evaluate('window.__phTime(0)')
        ids = pg.evaluate('window.__deskItems ? JSON.stringify(window.__deskItems()) : ""'); print(ids[:600]) if lamp else None
        for nm, call in (('sheet', 'window.__sheetHold("a")'), ('fold', 'window.__devHold("601")')):
            try:
                pg.evaluate(call); [pg.evaluate('window.__phTime(50)') for i in range(30)]; pg.wait_for_timeout(300); pg.screenshot(path='%s/cmp_%s_%d.png' % (out, nm, lamp)); pg.evaluate('window.__inDrop()'); [pg.evaluate('window.__phTime(50)') for i in range(30)]
            except Exception as e: print(nm, str(e)[:200])
        pg.close()
    b.close()
