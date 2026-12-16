import sys, os, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; q = sys.argv[3] if len(sys.argv) > 3 else ''; lamps = (sys.argv[4] if len(sys.argv) > 4 else '1,0').split(','); os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in lamps:
        msgs = []; pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1); pg.on('pageerror', lambda e: msgs.append(str(e)[:300])); pg.on('console', lambda m: msgs.append(m.text[:200]) if m.type in ('error', 'warning') else None)
        pg.goto(base + 'lite.html?clean=1&lamp=%s%s' % (lamp, q)); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(6000)
        pg.screenshot(path='%s/desk_l%s.png' % (out, lamp)); print(lamp, sorted(set(msgs))[:5], json.dumps(pg.evaluate("window.__devs['04']"))); 
        if lamp == lamps[0]: print(json.dumps(pg.evaluate("window.__deskItems ? window.__deskItems() : null"))[:1500])
        pg.close()
    b.close()
