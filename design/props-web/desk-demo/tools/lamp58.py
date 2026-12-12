# итерация 58: лампочки ручки 49 и диктофона 462, было (модули из HEAD, подмена ответа сервера) и стало, при лампе комнаты и без
# python lamp58.py <base> <папка>
import sys, os, io, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); here = os.path.dirname(os.path.abspath(__file__))
OLD = {'dev49/pen49.js': open(os.path.join(here, 'old_pen49.js'), 'rb').read(), 'dev462/recorder462.js': open(os.path.join(here, 'old_recorder462.js'), 'rb').read()}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for ver in ('old', 'new'):
        for lamp in ('1', '0'):
            ctx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1); pg = ctx.new_page()
            if ver == 'old':
                for k, body in OLD.items(): pg.route('**/' + k, lambda r, rq, body=body: r.fulfill(body=body, content_type='text/javascript'))
            pg.goto(base + 'lite.html?clean=1&lamp=' + lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(3000)
            def pair(name, T):
                pg.evaluate("window.__inT(%s)" % json.dumps(T)); pg.wait_for_timeout(900); a = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); pg.evaluate("window.__penLamp(true)"); pg.wait_for_timeout(700); c = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
                bb = ImageChops.difference(a, c).convert('L').point(lambda v: 255 if v > 6 else 0).getbbox(); c.save('%s/%s_%s_%s.png' % (out, name, ver, lamp)); print(ver, 'лампа', lamp, name, 'область', bb, 'самая светлая точка', max(c.crop(bb).convert('L').getdata()) if bb else None); pg.evaluate("window.__penLamp(false)")
            pg.evaluate("window.__devHold('49')"); pg.wait_for_function("window.__devFull('49') === 2", timeout=60000); pg.wait_for_timeout(1500); pair('pen', {'yaw': 0, 'pitch': 0, 'z': 1.5, 'x': 0, 'y': 0}); pair('penT', {'yaw': 0.5, 'pitch': 0.5, 'z': 2.2, 'x': 0, 'y': 0}); pg.keyboard.press('Escape'); pg.wait_for_timeout(1900)
            it = {t['id']: t for t in pg.evaluate('window.__deskItems()')}['dev']; pg.mouse.move(it['sx'], it['sy']); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(1500); pair('rec', {'yaw': 0, 'pitch': 0, 'z': 1.4, 'x': 0, 'y': 0}); pair('recT', {'yaw': -0.5, 'pitch': 0.4, 'z': 2.2, 'x': 0, 'y': 0}); ctx.close()
    b.close()
