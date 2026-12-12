# папка дела в лёгкой странице: python folder60_shots.py <base> <папка> [id вещи]
# при лампе и без: стол, папка в руках — лицо, оборот, закладка, торец листов, корешок; сообщения консоли и незагруженные файлы
import sys, os, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; k = sys.argv[3] if len(sys.argv) > 3 else '603'; os.makedirs(out, exist_ok=True)
VIEWS = [('face', {'yaw': 0, 'pitch': 0, 'z': 1, 'x': 0, 'y': 0}), ('tilt', {'yaw': 0.7, 'pitch': 0.3, 'z': 1.4}), ('back', {'yaw': 3.14159, 'pitch': 0.15, 'z': 1}),
         ('label', {'yaw': 0.15, 'pitch': -0.1, 'z': 3.2}), ('edge', {'yaw': 1.42, 'pitch': 0.08, 'z': 3.4}), ('spine', {'yaw': -1.2, 'pitch': 0.12, 'z': 2.6}), ('foot', {'yaw': 0.25, 'pitch': -1.3, 'z': 3.0})]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in (1, 0):
        msgs = []; bad = []; pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
        pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:160]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
        pg.on('response', lambda r: bad.append('%d %s' % (r.status, r.url[-70:])) if r.status >= 400 else None)
        pg.goto(base + 'lite.html?clean=1&lamp=%d' % lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(5000)
        pg.evaluate('window.__phTime(0)'); pg.screenshot(path='%s/desk_%d.png' % (out, lamp))
        ok = pg.evaluate("window.__devHold('%s')" % k)
        for i in range(20): pg.evaluate('window.__phTime(40)')
        try: pg.wait_for_function("window.__devFull('%s') === 2" % k, timeout=90000); pg.wait_for_timeout(1500)
        except Exception as e: print('full maps not loaded', e)
        for name, o in VIEWS:
            pg.evaluate('window.__inT(%s)' % json.dumps(o))
            for i in range(30): pg.evaluate('window.__phTime(40)')
            pg.screenshot(path='%s/%s_%d.png' % (out, name, lamp))
        pg.evaluate('window.__inDrop()')
        for i in range(24): pg.evaluate('window.__phTime(40)')
        pg.screenshot(path='%s/desk_after_%d.png' % (out, lamp)); print('lamp', lamp, 'hold', ok, 'msgs', sorted(set(msgs)), 'bad', bad); pg.close()
    b.close()
