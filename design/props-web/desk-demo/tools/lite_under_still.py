import sys, io
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in (1, 0):
        for nm, q in (('under', 'view=under'), ('empty', 'view=under&boxes=empty')):
            pg = b.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1); msgs = []; pg.on('pageerror', lambda e: msgs.append(str(e)[:200]))
            pg.goto(base + 'lite.html?clean=1&lamp=%d&%s' % (lamp, q)); pg.wait_for_function('window.__ready === true', timeout=120000); pg.wait_for_timeout(4000); pg.screenshot(path='%s/clean_%s_%d.png' % (out, nm, lamp)); print(nm, lamp, pg.evaluate('JSON.stringify(window.__unState())')[:90], msgs); pg.close()
    b.close()
