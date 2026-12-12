# заданные позы одной вещи при разных параметрах: python glare3.py <base> <папка> <вещь> "<угол°,наклон;…>" "<метка=параметры|…>" [лампа]
import sys, os, json, math, io
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
base, out, k = sys.argv[1:4]; poses = [tuple(float(v) for v in s.split(',')) for s in sys.argv[4].split(';')]; vs = [v.split('=', 1) for v in sys.argv[5].split('|')]; lamp = int(sys.argv[6]) if len(sys.argv) > 6 else 1
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for tag, q in vs:
        pg = b.new_page(viewport={'width': 960, 'height': 540}, device_scale_factor=1)
        pg.goto(base + 'lite.html?clean=1&lamp=%d%s' % (lamp, q)); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(3000)
        pg.evaluate('window.__phTime(0)'); a0 = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'), dtype=int)
        if k == 'dev': pg.evaluate('window.__dev({ yaw: 0, pitch: 0, z: 1 })')
        else:
            pg.evaluate("window.__devHold('%s')" % k)
            try: pg.wait_for_function("window.__devFull('%s') === 2" % k, timeout=60000)
            except Exception: pass
        for i in range(20): pg.evaluate('window.__phTime(40)')
        r = []
        for n, (yd, pitch) in enumerate(poses):
            pg.evaluate('window.__inT(%s)' % json.dumps({'yaw': yd * math.pi / 180, 'pitch': pitch, 'z': 1, 'x': 0, 'y': 0}))
            for i in range(14): pg.evaluate('window.__phTime(40)')
            f = '%s/%s_%d_%s_%d.png' % (out, k, lamp, tag, n); pg.screenshot(path=f); a = np.asarray(Image.open(f).convert('RGB'), dtype=int); mx = a.max(axis=2); ch = np.abs(a - a0).max(axis=2) > 6; r.append('%d/%d' % (int(((mx >= 250) & ch).sum()), int(((mx >= 225) & ch).sum())))
        print(k, 'лампа', lamp, '%-8s' % tag, 'выбито ≥250 / светлее 225:', '  '.join(r)); pg.close()
    b.close()
