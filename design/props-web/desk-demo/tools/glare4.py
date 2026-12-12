# все вещи в руках, обход по кругу: python glare4.py <base> <папка> <метка> [доп. параметры] [вещи] [лампы]
# 18 углов × 3 наклона; считаются точки вещи, выбитые в белое (≥ 250) и очень светлые (≥ 235); самый светлый кадр каждой вещи сохраняется
import sys, os, json, math, io
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
base, out, tag = sys.argv[1:4]; q = sys.argv[4] if len(sys.argv) > 4 else ''; ids = (sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] else '24,48,47,49,50,dev,s51').split(','); lamps = [int(v) for v in (sys.argv[6] if len(sys.argv) > 6 else '1,0').split(',')]
os.makedirs(out, exist_ok=True); res = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in lamps:
        msgs = []; pg = b.new_page(viewport={'width': 960, 'height': 540}, device_scale_factor=1)
        pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:200]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
        pg.goto(base + 'lite.html?clean=1&lamp=%d%s' % (lamp, q)); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(3000)
        pg.evaluate('window.__phTime(0)'); a0 = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'), dtype=int)
        for k in ids:
            if k == 'dev': pg.evaluate('window.__dev({ yaw: 0, pitch: 0, z: 1 })')
            elif k.startswith('s'): pg.evaluate("window.__sheetHold('%s')" % k)
            else:
                pg.evaluate("window.__devHold('%s')" % k)
                try: pg.wait_for_function("window.__devFull('%s') === 2" % k, timeout=60000)
                except Exception: pass
            for i in range(20): pg.evaluate('window.__phTime(40)')
            n250 = 0; best = (-1, None, None); mxv = 0
            for pitch in (-0.45, 0.0, 0.45):
                for j in range(18):
                    yaw = j * math.pi / 9; pg.evaluate('window.__inT(%s)' % json.dumps({'yaw': yaw, 'pitch': pitch, 'z': 1, 'x': 0, 'y': 0}))
                    for i in range(10): pg.evaluate('window.__phTime(40)')
                    png = pg.screenshot(); a = np.asarray(Image.open(io.BytesIO(png)).convert('RGB'), dtype=int); mx = a.max(axis=2); ch = np.abs(a - a0).max(axis=2) > 6
                    n250 += int(((mx >= 250) & ch).sum()); n = int(((mx >= 235) & ch).sum()); mxv = max(mxv, int((mx * ch).max()))
                    if n > best[0] or best[1] is None: best = (n, png, (j * 20, pitch))
            open('%s/%s_%d_%s.png' % (out, k, lamp, tag), 'wb').write(best[1]); res['%s_%d' % (k, lamp)] = [n250, best[0], mxv]
            print(tag, 'лампа', lamp, 'вещь %-4s' % k, 'выбито в белое (54 кадра): %6d' % n250, '| очень светлых в худшем кадре: %6d' % best[0], 'поза', best[2], '| самая светлая точка', mxv)
            if k == 'dev': pg.evaluate('window.__dev({ on: false, e: 0 })')
            else: pg.evaluate('window.__inDrop()')
            for i in range(24): pg.evaluate('window.__phTime(40)')
        print(tag, 'лампа', lamp, 'сообщения', msgs[:6]); pg.close()
    b.close()
json.dump(res, open('%s/res_%s.json' % (out, tag), 'w'))
