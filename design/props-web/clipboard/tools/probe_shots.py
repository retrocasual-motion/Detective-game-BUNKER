import sys, os
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; views = (sys.argv[3] if len(sys.argv) > 3 else 'desk,top,clip,low,corner,side,back').split(','); extra = sys.argv[4] if len(sys.argv) > 4 else ''; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for v in views:
        msgs = []; pg = b.new_page(viewport={'width': 1600, 'height': 1000}, device_scale_factor=1); pg.on('pageerror', lambda e: msgs.append(str(e)[:300])); pg.on('console', lambda m: msgs.append(m.text[:200]) if m.type in ('error', 'warning') else None)
        pg.goto(base + 'clipboard_probe.html?view=%s%s' % (v, extra)); pg.wait_for_function('window.__ready === true', timeout=120000); pg.wait_for_timeout(600)
        pg.screenshot(path='%s/%s%s.png' % (out, v, extra.replace('&', '_').replace('=', ''))); print(v, sorted(set(msgs))[:4]); pg.close()
    b.close()
