# Phase 46, этап B: болванки папки дела на столе при свете комнаты. python folder_shots.py <base> <папка> <место x,z,ry> [варианты] [лампы]
import sys, os
from playwright.sync_api import sync_playwright
base, out, at = sys.argv[1], sys.argv[2], sys.argv[3]; vs = (sys.argv[4] if len(sys.argv) > 4 else '1,2,3').split(','); lamps = (sys.argv[5] if len(sys.argv) > 5 else '1,0').split(','); os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for v in vs:
        for lamp in lamps:
            msgs = []; pg = b.new_page(viewport={'width': 1280, 'height': 720}, device_scale_factor=2); pg.on('pageerror', lambda e: msgs.append(str(e)[:200]))
            pg.goto(base + 'lite.html?clean=1&lamp=%s&ftex=tex/folder_v%s.png&fsz=0.253,0.305&ditems=f,%s' % (lamp, v, at)); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(3500)
            pg.screenshot(path='%s/v%s_%s.png' % (out, v, lamp)); it = [t for t in pg.evaluate('window.__deskItems()') if t['id'] == 'f']; print(v, lamp, it and (round(it[0]['sx']), round(it[0]['sy'])), msgs[:3]); pg.close()
    b.close()
