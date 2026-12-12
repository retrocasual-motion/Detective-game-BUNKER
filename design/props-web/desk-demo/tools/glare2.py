# мелкий обход одной вещи: python glare2.py <base> <папка> <вещь> <метка> [доп. параметры] [лампа]
import sys, os, json, math, io
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
base, out, k, tag = sys.argv[1:5]; q = sys.argv[5] if len(sys.argv) > 5 else ''; lamp = int(sys.argv[6]) if len(sys.argv) > 6 else 1
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': 960, 'height': 540}, device_scale_factor=1)
    pg.goto(base + 'lite.html?clean=1&lamp=%d%s' % (lamp, q)); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(3000)
    pg.evaluate('window.__phTime(0)'); a0 = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'), dtype=int)
    if k == 'dev': pg.evaluate('window.__dev({ yaw: 0, pitch: 0, z: 1 })')
    else:
        pg.evaluate("window.__devHold('%s')" % k)
        try: pg.wait_for_function("window.__devFull('%s') === 2" % k, timeout=60000)
        except Exception: pass
    for i in range(20): pg.evaluate('window.__phTime(40)')
    rows = []; best = (-1, None, None)
    for pitch in (-0.45, -0.2, 0.0, 0.2, 0.45):
        row = []
        for j in range(36):
            yaw = j * math.pi / 18; pg.evaluate('window.__inT(%s)' % json.dumps({'yaw': yaw, 'pitch': pitch, 'z': 1, 'x': 0, 'y': 0}))
            for i in range(10): pg.evaluate('window.__phTime(40)')
            png = pg.screenshot(); a = np.asarray(Image.open(io.BytesIO(png)).convert('RGB'), dtype=int); mx = a.max(axis=2); ch = np.abs(a - a0).max(axis=2) > 6
            n = int(((mx >= 250) & ch).sum()); row.append(n)
            if n > best[0]: best = (n, png, (j * 10, pitch))
        rows.append(row); print(tag, k, 'наклон %5.2f' % pitch, ' '.join('%4d' % v for v in row))
    open('%s/%s_%s.png' % (out, k, tag), 'wb').write(best[1]); print(tag, k, 'худший', best[0], 'поза (угол°, наклон)', best[2], 'сумма', sum(sum(r) for r in rows)); b.close()
