# планшет с описью: болванки на столе при свете комнаты. python clip_shots.py <base> <папка> <раскладка ditems> [варианты] [лампы]
import sys, os
from playwright.sync_api import sync_playwright
base, out, lay = sys.argv[1], sys.argv[2], sys.argv[3]; vs = (sys.argv[4] if len(sys.argv) > 4 else '1,2,3').split(','); lamps = (sys.argv[5] if len(sys.argv) > 5 else '1,0').split(','); os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for v in vs:
        for lamp in lamps:
            msgs = []; pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1); pg.on('pageerror', lambda e: msgs.append(str(e)[:200])); pg.on('console', lambda m: msgs.append(m.text[:140]) if m.type == 'error' else None)
            pg.goto(base + 'lite.html?clean=1&lamp=%s&ftex=tex/clip_v%s.png&fsz=0.229,0.328&ditems=%s' % (lamp, v, lay)); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(5000)
            pg.screenshot(path='%s/v%s_%s.png' % (out, v, lamp)); it = [t for t in pg.evaluate('window.__deskItems()') if t['id'] == 'f']; print(v, lamp, it and (round(it[0]['sx']), round(it[0]['sy'])), sorted(set(msgs))[:3]); pg.close()
    b.close()
