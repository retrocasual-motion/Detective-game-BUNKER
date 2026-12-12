# изъятые устройства на столе: python dev_shot.py <base> <папка> [доп. параметры] [вещи вблизи через запятую]
# общий вид, вид у доски и вырезка каждой вещи вблизи, лампа горит и погашена; плотность 2
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image
base, out = sys.argv[1], sys.argv[2]; q = sys.argv[3] if len(sys.argv) > 3 else ''; near = sys.argv[4].split(',') if len(sys.argv) > 4 else ['50', '47', '24', '49', '48']
os.makedirs(out, exist_ok=True)
ZM = {'50': 500, '47': 700, '24': 1500, '49': 1500, '48': 1500}; HW = {'50': 1500, '47': 1300, '24': 900, '49': 1000, '48': 800}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in (1, 0):
        msgs = []; pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=2); pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:200]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
        pg.goto(base + 'lite.html?clean=1&lamp=%d%s' % (lamp, q)); pg.wait_for_function('window.__ready === true', timeout=180000)
        pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(4000)
        if lamp: print(json.dumps(pg.evaluate('window.__devs'), ensure_ascii=False))
        its = pg.evaluate('window.__deskItems()'); it = {t['id']: t for t in its}
        if lamp: print(json.dumps([[t['id'], round(t['x'], 3), round(t['z'], 3), round(t['y0'], 4), round(t['castK'], 2)] for t in its]))
        pg.screenshot(path='%s/all_%d.png' % (out, lamp))
        for k in near:
            if k not in it: continue
            x, y = it[k]['sx'], it[k]['sy'] + (90 if k == '50' else 6); pg.mouse.move(x, y); pg.mouse.wheel(0, -ZM[k]); pg.wait_for_timeout(1300); f = '%s/n%s_%d.png' % (out, k, lamp); pg.screenshot(path=f)
            im = Image.open(f); w = HW[k]; h = int(w * 0.6); cx, cy = int(2 * x), int(2 * y); x0 = max(0, min(im.width - 2 * w, cx - w)); y0 = max(0, min(im.height - 2 * h, cy - h)); im.crop((x0, y0, x0 + 2 * w, y0 + 2 * h)).save(f)
            pg.mouse.wheel(0, 4000); pg.wait_for_timeout(900)
        pg.keyboard.press('ArrowUp'); pg.wait_for_timeout(2500); pg.screenshot(path='%s/wall_%d.png' % (out, lamp))
        print('лампа', lamp, 'сообщения', msgs[:8]); pg.close()
    b.close()
