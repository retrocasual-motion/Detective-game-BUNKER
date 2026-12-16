# lite_hand.py <страница> <out_dir> <метка> — короб в руках: лампа горит / погашена, три поворота; рядом для сравнения — вещь стола в руках (папка дела).
import sys, os
from playwright.sync_api import sync_playwright
url, out, tag = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in (1, 0):
        pg = b.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1); msgs = []; pg.on('pageerror', lambda e: msgs.append(str(e)[:200])); pg.on('console', lambda m: msgs.append(m.text[:200]) if m.type == 'error' else None)
        pg.goto(url + ('&' if '?' in url else '?') + 'clean=1&lamp=%d' % lamp); pg.wait_for_function('window.__ready === true', timeout=120000); pg.wait_for_timeout(4000); pg.evaluate('window.__phTime(0)')
        pg.keyboard.press('ArrowDown'); [pg.evaluate('window.__phTime(50)') for i in range(24)]; x, y = pg.evaluate('window.__unPt("seized")'); pg.mouse.click(x, y); [pg.evaluate('window.__phTime(50)') for i in range(40)]
        for nm, yaw, pit in (('a', 0, 0), ('b', 0.7, 0.42), ('c', -0.5, -0.6), ('d', 1.4, 0.47)):
            pg.evaluate('window.__unState({ yaw: %f, pit: %f })' % (yaw, pit)); pg.evaluate('window.__phTime(50)'); pg.wait_for_timeout(300); pg.screenshot(path='%s/hand_%s_%d_%s.png' % (out, tag, lamp, nm))
        print(tag, lamp, msgs[:4]); pg.close()
    b.close()
