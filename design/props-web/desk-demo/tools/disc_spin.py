# spin1.py <base> <out> <page> [query] — диск в руках, записанной стороной: серия кадров при медленном повороте (перелив), лист кадров
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image
base, out, page = sys.argv[1], sys.argv[2], sys.argv[3]; q = sys.argv[4] if len(sys.argv) > 4 else ''
W, H = 1600, 900; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:300]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
    pg.goto(base + page + '#' + q); pg.wait_for_function('window.__ready === true', timeout=400000); pg.wait_for_timeout(1500)
    if os.environ.get('LAMP') == '0': pg.evaluate("document.getElementById('bLamp').click()"); pg.wait_for_timeout(2500)
    d = pg.evaluate('window.__discPt()'); pg.mouse.click(d[0], d[1]); pg.wait_for_timeout(2500); pg.screenshot(path=os.path.join(out, 'front.png'))
    cx, cy = W / 2, H / 2; pg.mouse.move(cx, cy); pg.mouse.down()
    for i in range(1, 21): pg.mouse.move(cx + 15 * i, cy); pg.wait_for_timeout(20)
    pg.mouse.up(); pg.wait_for_timeout(900); n = 0; fr = []
    def snap():
        global n; f = os.path.join(out, 's_%02d.png' % n); pg.screenshot(path=f); fr.append(f); n += 1
    snap(); x, y = cx, cy; pg.mouse.move(x, y); pg.mouse.down()
    for dx, dy in [(14, 0)] * 6 + [(0, -12)] * 5 + [(-14, 8)] * 6:
        x += dx; y += dy; pg.mouse.move(x, y); pg.wait_for_timeout(260); snap()
    pg.mouse.up(); pg.wait_for_timeout(400)
    for i in range(5): pg.mouse.wheel(0, -400); pg.wait_for_timeout(120)
    pg.wait_for_timeout(900); pg.screenshot(path=os.path.join(out, 'close.png'))
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:8]); b.close()
c = (440, 130, 1160, 770); cols = 6; ims = [Image.open(f).convert('RGB').crop(c).resize((360, 320), Image.LANCZOS) for f in fr]
rows = (len(ims) + cols - 1) // cols; sh = Image.new('RGB', (cols * 360, rows * 320), (0, 0, 0))
for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 360, (i // cols) * 320))
sh.save(os.path.join(out, 'sheet.png')); print('кадров', len(fr))
