# части вещей в руках (итерация 57): клавиши уходят под указателем и возвращаются, сдвиг больше 7 пикселей — поворот вещи, ручки стойки идут за указателем,
# антенна и переключатель — по щелчку, крышка ноутбука и питание стойки — кнопкой плашки, лампочка ручки; после «положить» всё как лежало.
# python dev_parts.py <base> <папка> [вещи] [лампа]
import sys, os, json, math
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; ids = (sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else '47,24,49,48,50,dev').split(','); lamp = sys.argv[4] if len(sys.argv) > 4 else '1'
os.makedirs(out, exist_ok=True); W, H = 1280, 720
SCAN = """() => { const m = {}; for (let y = 4; y < innerHeight; y += 6) for (let x = 4; x < innerWidth; x += 6) { const k = window.__part(x, y); if (k) (m[k] = m[k] || []).push([x, y]); }
  const r = {}; for (const k in m) { const a = m[k], cx = a.reduce((s, p) => s + p[0], 0) / a.length, cy = a.reduce((s, p) => s + p[1], 0) / a.length; let b = a[0], bd = 1e9, f = a[0], fd = -1; for (const p of a) { const d = Math.hypot(p[0] - cx, p[1] - cy); if (d < bd) { bd = d; b = p; } if (d > fd) { fd = d; f = p; } } r[k] = { n: a.length, at: b, c: [cx, cy], far: f }; } return r; }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    msgs = []; pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:200]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
    pg.goto(base + 'lite.html?lamp=' + lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(4000)
    st = lambda: pg.evaluate('window.__ptState()'); act = lambda: pg.evaluate('window.__dev().act')
    shot = lambda n: pg.screenshot(path='%s/%s_%s.png' % (out, n, lamp))
    shot('desk0')
    for k in ids:
        if k == 'dev': it = {t['id']: t for t in pg.evaluate('window.__deskItems()')}['dev']; pg.mouse.move(it['sx'], it['sy']); pg.mouse.down(); pg.mouse.up()
        else:
            pg.evaluate("window.__devHold('%s')" % k)
            try: pg.wait_for_function("window.__devFull('%s') === 2" % k, timeout=60000)
            except Exception: pass
        pg.wait_for_timeout(1500)
        if k in ('48', '24'): pg.evaluate("window.__inT({ yaw: %s, pitch: 0, z: 1, x: 0, y: 0 })" % ('0' if k == '48' else 'Math.PI')); pg.wait_for_timeout(900)      # у камеры клавиши сзади
        if k == '49': pg.evaluate("window.__inT({ yaw: 0, pitch: 0, z: 2.2, x: 0, y: 0 })"); pg.wait_for_timeout(900)
        parts = pg.evaluate(SCAN); s0 = st(); print('==', k, 'в руках', act(), '| части:', {n: v['n'] for n, v in parts.items()}, '| плашка:', pg.evaluate("document.getElementById('heldA').hidden ? null : document.getElementById('heldA').textContent"))
        keys = [n for n in parts if s0 and n in s0['keys']]
        for n in keys[:4]:
            x, y = parts[n]['at']; pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(350); d1 = st(); 
            if n == keys[0]: shot('%s_key_down' % k)
            pg.mouse.up(); pg.wait_for_timeout(450); d2 = st()
            print('  клавиша %-12s нажата %.3f → отпущена %.3f | поворот вещи %.3f → %.3f | в руках %s' % (n, d1['keys'][n], d2['keys'][n], s0['T']['yaw'], d2['T']['yaw'], act()))
        if keys:      # протяжка с клавиши — поворот, клавиша отпущена
            n = keys[0]; x, y = parts[n]['at']; pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(200); pg.mouse.move(x + 60, y, steps=6); pg.wait_for_timeout(300); d1 = st(); pg.mouse.up(); pg.wait_for_timeout(300)
            print('  протяжка с клавиши %s: глубина %.3f, поворот %.3f → %.3f' % (n, d1['keys'][n], s0['T']['yaw'], d1['T']['yaw'])); pg.evaluate("window.__inT(%s)" % json.dumps(s0['T'])); pg.wait_for_timeout(700)
        if k == '50':
            for n in ('knob_tune', 'jog'):
                if n not in parts: print('  нет части', n); continue
                cx, cy = parts[n]['c']; fx, fy = parts[n]['far']; r = max(10, 0.6 * math.hypot(fx - cx, fy - cy)); a0 = st(); pg.mouse.move(cx + r, cy); pg.mouse.down()
                for i in range(1, 13): pg.mouse.move(cx + r * math.cos(i * math.pi / 12), cy + r * math.sin(i * math.pi / 12)); pg.wait_for_timeout(30)
                pg.mouse.up(); pg.wait_for_timeout(300); a1 = st(); print('  %s: обвели пол-оборота по часовой → настройка %s → %s, колесо %s → %s | поворот вещи %.3f → %.3f' % (n, a0['tune'], a1['tune'], a0['jog'], a1['jog'], a0['T']['yaw'], a1['T']['yaw']))
            shot('50_off')
            if 'sw_mode' in parts: x, y = parts['sw_mode']['at']; m0 = st()['mode']; pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(600); print('  переключатель:', m0, '→', st()['mode'])
            if 'antenna' in parts:
                x, y = parts['antenna']['at']; pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); ser = []
                for i in range(8): pg.wait_for_timeout(180); ser.append(st()['ant']); shot('50_ant_%d' % i)
                print('  антенна по кадрам:', ser, '| в руках', act())
            pg.click('#heldA'); pg.wait_for_timeout(900); print('  питание:', st()['power'], '| плашка:', pg.evaluate("document.getElementById('heldA').textContent")); shot('50_on')
            pg.evaluate("window.__inT({ yaw: 0, pitch: 0, z: 2.4, x: 0, y: 0.05 })"); pg.wait_for_timeout(900); shot('50_on_near')
        if k == '47':
            pg.click('#heldA'); ser = []
            for i in range(9): pg.wait_for_timeout(170); ser.append(round(st()['lid'], 3)); shot('47_lid_%d' % i)
            pg.wait_for_timeout(1200); shot('47_open'); print('  крышка по кадрам:', ser, '→', round(st()['lid'], 3), '| плашка:', pg.evaluate("document.getElementById('heldA').textContent"))
            parts = pg.evaluate(SCAN); print('  части при открытой крышке:', {n: v['n'] for n, v in parts.items()})
            for n in [n for n in parts if n in s0['keys']][:3]:
                x, y = parts[n]['at']; pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(350); d1 = st(); pg.mouse.up(); pg.wait_for_timeout(400); d2 = st(); print('  клавиша %-12s нажата %.3f → отпущена %.3f | в руках %s' % (n, d1['keys'][n], d2['keys'][n], act()))
            pg.mouse.move(W / 2, H * 0.3); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(500); print('  щелчок по экрану при открытой крышке: в руках', act())
            pg.mouse.move(W / 2, H / 2); pg.mouse.down(); pg.mouse.move(W / 2 + 160, H / 2 - 40, steps=6); pg.mouse.up(); pg.wait_for_timeout(700); shot('47_open_turn')
        if k == '49':
            if 'btn_play' in parts:
                x, y = parts['btn_play']['at']; pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(600); print('  пуск → лампочка', st()['lamp']); shot('49_lamp')
        # положить: всё как лежало
        pg.mouse.move(40, H - 40); pg.keyboard.press('Escape'); ser = []
        for i in range(6): pg.wait_for_timeout(170); shot('%s_drop_%d' % (k, i)) if k in ('47', '50') else None
        pg.wait_for_timeout(1500); print('  положили: в руках', act(), '| состояние', pg.evaluate("(() => { const d = window.__devs && window.__devs.U ? null : null; return null; })()"))
    pg.wait_for_timeout(800); shot('desk1')
    from PIL import Image, ImageChops
    a = Image.open('%s/desk0_%s.png' % (out, lamp)).convert('RGB'); c = Image.open('%s/desk1_%s.png' % (out, lamp)).convert('RGB'); d = ImageChops.difference(a, c).convert('L'); hi = d.point(lambda v: 255 if v > 8 else 0)
    print('стол до и после: наибольшая разница', d.getextrema()[1], '| точек > 8:', hi.histogram()[255], '| охват', hi.getbbox())
    print('сообщения', msgs[:8]); b.close()
