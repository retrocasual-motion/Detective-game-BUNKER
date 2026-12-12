# устройства в руках: python dev_hold5.py <base> <папка> [вещи через запятую] [доп. параметры]
# для каждой вещи, лампа горит и погашена: подъём по кадрам (шаг часов 40 мс), вид в руках (лёгкие карты → чистовые), поворот, приближение, возврат по кадрам,
# сверка стола до и после (наибольшая разница), сообщения консоли и незагруженные файлы
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
base, out = sys.argv[1], sys.argv[2]; ids = sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] else ['47', '24', '49', '48', '50']; q = sys.argv[4] if len(sys.argv) > 4 else ''
os.makedirs(out, exist_ok=True)
def strip(files, name, cols=4, w=640):
    ims = [Image.open(f) for f in files]; h = round(w * ims[0].height / ims[0].width); rows = (len(ims) + cols - 1) // cols; s = Image.new('RGB', (cols * w, rows * h))
    for i, im in enumerate(ims): s.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
    s.save(name)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in (1, 0):
        msgs = []; bad = []; pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
        pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:200]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
        pg.on('response', lambda r: bad.append('%d %s' % (r.status, r.url[-70:])) if r.status >= 400 else None); pg.on('requestfailed', lambda r: bad.append('failed ' + r.url[-70:]))
        pg.goto(base + 'lite.html?clean=1&lamp=%d%s' % (lamp, q)); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(5000)
        pg.evaluate('window.__phTime(0)'); pg.screenshot(path='%s/desk0_%d.png' % (out, lamp))
        for k in ids:
            t = '%s/%s_%d' % (out, k, lamp); ok = pg.evaluate("window.__devHold('%s')" % k); up = []
            for i in range(16): pg.evaluate('window.__phTime(40)'); f = '%s_up%02d.png' % (t, i); pg.screenshot(path=f); up.append(f)
            strip(up[:16:2], t + '_up.png'); [os.remove(f) for f in up]
            pg.screenshot(path=t + '_a_low.png'); full = -1
            try: pg.wait_for_function("window.__devFull('%s') === 2" % k, timeout=60000); pg.wait_for_timeout(1500); full = 2
            except Exception as e: full = pg.evaluate("window.__devFull('%s')" % k)
            for i in range(3): pg.evaluate('window.__phTime(40)')
            pg.screenshot(path=t + '_a.png')
            for name, o in (('b', {'yaw': 0.75, 'pitch': 0.35}), ('c', {'yaw': 3.14159, 'pitch': 0.2}), ('d', {'yaw': 0.3, 'pitch': -0.25, 'z': 3})):
                pg.evaluate('window.__inT(%s)' % json.dumps(o))
                for i in range(30): pg.evaluate('window.__phTime(40)')
                pg.screenshot(path='%s_%s.png' % (t, name))
            pg.evaluate("window.__inT({ yaw: 0.75, pitch: 0.35, z: 1, x: 0, y: 0 })")
            for i in range(30): pg.evaluate('window.__phTime(40)')
            pg.evaluate('window.__inDrop()'); dn = []
            for i in range(16): pg.evaluate('window.__phTime(40)'); f = '%s_dn%02d.png' % (t, i); pg.screenshot(path=f); dn.append(f)
            strip(dn[:16:2], t + '_dn.png'); [os.remove(f) for f in dn]
            for i in range(4): pg.evaluate('window.__phTime(40)')
            st = pg.evaluate('window.__dev()'); print('лампа', lamp, 'вещь', k, 'взята', ok, 'чистовые карты', full, 'после возврата act', st['act'])
        pg.wait_for_timeout(800); pg.evaluate('window.__phTime(40)'); pg.screenshot(path='%s/desk1_%d.png' % (out, lamp))
        a = np.asarray(Image.open('%s/desk0_%d.png' % (out, lamp)).convert('RGB'), dtype=int); c = np.asarray(Image.open('%s/desk1_%d.png' % (out, lamp)).convert('RGB'), dtype=int); d = np.abs(a - c)
        print('лампа', lamp, 'стол до и после: наибольшая разница', int(d.max()), 'точек с разницей > 8:', int((d.max(axis=2) > 8).sum()), '| сообщения', msgs[:8], '| не загружено', bad[:8]); pg.close()
    b.close()
