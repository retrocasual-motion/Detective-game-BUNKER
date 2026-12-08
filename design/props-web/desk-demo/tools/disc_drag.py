# disc_drag.py <base> <out_dir> [query] [WxH] [страница: index.html | lite.html] — проверка диска в комнате по кадрам: диск на столе, перенос к дисководу (лоток выезжает сам),
# укладка, заезд лотка, чтение; затем лоток кнопкой, диск забрали и отпустили в стороне. Кадры — настоящей мышью, в настоящем времени.
import sys, os, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; q = sys.argv[3] if len(sys.argv) > 3 else ''
W, H = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else '1600x900').split('x')); page = sys.argv[5] if len(sys.argv) > 5 else 'index.html'
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:300]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
    pg.goto(base + page + '#' + q)
    pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(1200)
    n = [0]
    def shot(name):
        n[0] += 1; pg.screenshot(path=os.path.join(out, '%02d_%s.png' % (n[0], name))); print('%02d %-14s' % (n[0], name), pg.evaluate('window.__disc()'))
    shot('desk')
    d = pg.evaluate('window.__discPt()'); s = pg.evaluate('window.__seatPt()'); print('диск', [round(v) for v in d], 'лоток', [round(v) for v in s])
    # щелчок — диск в руках; повернуть оборотом, положить (Esc)
    pg.mouse.click(d[0], d[1]); pg.wait_for_timeout(900); shot('in_hand'); print('в руках:', pg.evaluate("document.getElementById('heldT').textContent")[:40])
    cx, cy = W / 2, H / 2; pg.mouse.move(cx, cy); pg.mouse.down()
    for i in range(1, 21): pg.mouse.move(cx + 17 * i, cy - 3 * i); pg.wait_for_timeout(20)
    pg.mouse.up(); pg.wait_for_timeout(500); shot('in_hand_back'); pg.keyboard.press('Escape'); pg.wait_for_timeout(350); shot('putting'); pg.wait_for_timeout(700); shot('put_down')
    pg.mouse.move(d[0], d[1]); pg.wait_for_timeout(200); print('курсор:', pg.evaluate("document.getElementById('view').style.cursor"))
    pg.mouse.down(); pg.mouse.move(d[0] + 6, d[1] - 6, steps=3); pg.wait_for_timeout(350); shot('lifted')
    def go(f, steps=12, ms=25):
        x0, y0 = go.at; x1, y1 = d[0] + (s[0] - d[0]) * f, d[1] + (s[1] - d[1]) * f
        for i in range(1, steps + 1): pg.mouse.move(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps); pg.wait_for_timeout(ms)
        go.at = (x1, y1)
    go.at = (d[0] + 6, d[1] - 6)
    go(0.45); shot('carry'); go(0.75); shot('near'); pg.wait_for_timeout(500); shot('tray_moving'); go(1.0); shot('over_tray')
    pg.wait_for_timeout(1200); shot('tray_open'); pg.mouse.up(); pg.wait_for_timeout(180); shot('lowering'); pg.wait_for_timeout(450); shot('laid')
    pg.wait_for_timeout(700); shot('closing'); pg.wait_for_timeout(1300); shot('reading'); pg.wait_for_timeout(2600); shot('idle')
    # лоток кнопкой, диск забрать и отпустить в стороне
    e = pg.evaluate('window.__drivePt()'); pg.mouse.click(e[0], e[1]); pg.wait_for_timeout(2400); shot('ejected')
    t = pg.evaluate('window.__discPt()'); pg.mouse.move(t[0], t[1]); pg.wait_for_timeout(150); pg.mouse.down(); pg.mouse.move(t[0] - 8, t[1] + 4, steps=3)
    for i in range(1, 15): pg.mouse.move(t[0] + (d[0] + 120 - t[0]) * i / 14, t[1] + (d[1] + 60 - t[1]) * i / 14); pg.wait_for_timeout(25)
    pg.wait_for_timeout(300); shot('taken'); pg.mouse.up(); pg.wait_for_timeout(200); shot('back_fly'); pg.wait_for_timeout(700); shot('back_desk')
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:8]); b.close()
