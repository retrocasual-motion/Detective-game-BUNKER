# phone_drag.py — проверка трубки телефона настоящей мышью, по кадрам (правило «движение — проверять по кадрам»).
# Запуск: python tools/phone_drag.py <base_url> <out_dir> [view=phone] [WxH] [доп. параметры адреса]
# Часы страницы идут шагами (window.__phTime): между кадрами ровно 40 мс, сколько бы ни снимался сам снимок.
# Серии: b_click — щелчок (снять); c_down — щелчок (положить); d_pull — потянуть мышью (та же анимация снятия);
#        e_pull — потянуть ещё раз (укладка). В консоль — состояние после каждого шага.
import sys, os, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; view = sys.argv[3] if len(sys.argv) > 3 else 'phone'; W, H = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else '1920x1080').split('x')); extra = sys.argv[5] if len(sys.argv) > 5 else ''
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + 'index.html?clean=1&view=' + view + extra); pg.wait_for_function('window.__ready === true', timeout=60000); pg.wait_for_timeout(1200)
    n = [0]; log = []
    def step(tag, ms=40):
        s = json.loads(pg.evaluate('window.__phTime(%d)' % ms)); pg.screenshot(path=os.path.join(out, '%s_%02d.png' % (tag, n[0]))); log.append((tag, n[0], s['e'], s['c'])); n[0] += 1; return s
    pg.evaluate('window.__phTime(0)'); x, y = pg.evaluate('window.__phonePt(17)'); print('трубка на экране', round(x), round(y)); pg.screenshot(path=os.path.join(out, 'a_rest.png'))
    pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); n[0] = 0
    for i in range(9): s = step('b_click')
    print('после щелчка', s)
    x2, y2 = pg.evaluate('window.__phonePt(17)'); pg.mouse.move(x2, y2); pg.mouse.down(); pg.mouse.up(); n[0] = 0
    for i in range(9): s = step('c_down')
    print('после второго щелчка', s)
    x, y = pg.evaluate('window.__phonePt(17)'); pg.mouse.move(x, y); pg.mouse.down(); n[0] = 0
    for dx, dy in [(-4, -3), (-12, -10), (-30, -24), (-60, -40)]: pg.mouse.move(x + dx, y + dy, steps=2); s = step('d_pull')
    pg.mouse.up()
    for i in range(7): s = step('d_pull')
    print('потянули — снята', s)
    x3, y3 = pg.evaluate('window.__phonePt(17)'); pg.mouse.move(x3, y3); pg.mouse.down(); n[0] = 0
    for dx, dy in [(4, 3), (12, 10), (30, 24)]: pg.mouse.move(x3 + dx, y3 + dy, steps=2); s = step('e_pull')
    pg.mouse.up()
    for i in range(8): s = step('e_pull')
    print('потянули ещё раз — лежит', s)
    for t in log: print('  %s %02d  e=%.3f  c=(%.4f, %.4f)' % (t[0], t[1], t[2], t[3][0], t[3][1]))
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
