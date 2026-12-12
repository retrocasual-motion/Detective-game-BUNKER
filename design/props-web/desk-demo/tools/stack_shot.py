# стопка листов: python stack_shot.py <base> <папка> [доп. параметры] — общий вид и вблизи, лампа горит и погашена; плотность 2
import sys, os, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; q = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in (1, 0):
        msgs = []; pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=2); pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:160]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:200]))
        pg.goto(base + 'lite.html?clean=1&stack=1&lamp=%d%s' % (lamp, q)); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(2500)
        its = pg.evaluate('window.__deskItems()'); 
        if lamp: print(json.dumps([[t['id'], round(t['x'], 3), round(t['z'], 3), round(t['y0'], 4)] for t in its]))
        pg.screenshot(path='%s/all_%d.png' % (out, lamp)); it = {t['id']: t for t in its}
        for nm, k, n in (('near', 'act11b', 900), ('edge', 's42', 1700), ('top', 's51', 1700)):
            pg.mouse.move(it[k]['sx'], it[k]['sy']); pg.mouse.wheel(0, -n); pg.wait_for_timeout(1000); pg.screenshot(path='%s/%s_%d.png' % (out, nm, lamp)); pg.mouse.wheel(0, 4000); pg.wait_for_timeout(800)
        print('лампа', lamp, 'сообщения', msgs[:5]); pg.close()
    b.close()
