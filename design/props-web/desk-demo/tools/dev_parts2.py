# антенна стойки (ищем позу, где она под указателем), лампочка ручки, возврат на стол с открытой крышкой и включённым питанием — сериями кадров
import sys, os, json, math
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; lamp = sys.argv[3] if len(sys.argv) > 3 else '1'; os.makedirs(out, exist_ok=True); W, H = 1280, 720
SCAN = """() => { const m = {}; for (let y = 4; y < innerHeight; y += 6) for (let x = 4; x < innerWidth; x += 6) { const k = window.__part(x, y); if (k) (m[k] = m[k] || []).push([x, y]); }
  const r = {}; for (const k in m) { const a = m[k], cx = a.reduce((s, p) => s + p[0], 0) / a.length, cy = a.reduce((s, p) => s + p[1], 0) / a.length; let b = a[0], bd = 1e9; for (const p of a) { const d = Math.hypot(p[0] - cx, p[1] - cy); if (d < bd) { bd = d; b = p; } } r[k] = { n: a.length, at: b }; } return r; }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    msgs = []; pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:200]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
    pg.goto(base + 'lite.html?lamp=' + lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(4000)
    st = lambda: pg.evaluate('window.__ptState()'); act = lambda: pg.evaluate('window.__dev().act'); shot = lambda n: pg.screenshot(path='%s/%s_%s.png' % (out, n, lamp))
    def hold(k):
        pg.evaluate("window.__devHold('%s')" % k)
        try: pg.wait_for_function("window.__devFull('%s') === 2" % k, timeout=60000)
        except Exception: pass
        pg.wait_for_timeout(1500)
    hold('50'); found = None
    for yaw, pitch in ((0, 0.5), (0, 0.9), (math.pi, 0.3), (math.pi, 0.7), (0.6, 0.6), (-0.6, 0.6), (0, -0.5)):
        pg.evaluate("window.__inT(%s)" % json.dumps({'yaw': yaw, 'pitch': pitch, 'z': 1, 'x': 0, 'y': 0})); pg.wait_for_timeout(800); parts = pg.evaluate(SCAN)
        if 'antenna' in parts and (not found or parts['antenna']['n'] > found[2]['n']): found = (yaw, pitch, parts['antenna'])
    print('антенна под указателем при позе', found and (round(found[0], 2), found[1], found[2]))
    if found:
        pg.evaluate("window.__inT(%s)" % json.dumps({'yaw': found[0], 'pitch': found[1], 'z': 1, 'x': 0, 'y': 0})); pg.wait_for_timeout(800); x, y = pg.evaluate(SCAN)['antenna']['at']; shot('50_ant_a'); pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); ser = []
        for i in range(8): pg.wait_for_timeout(200); ser.append(st()['ant']); shot('50_ant_%d' % i)
        print('антенна по кадрам:', ser, '| в руках', act())
    pg.click('#heldA'); pg.wait_for_timeout(600); pg.evaluate("window.__inT({ yaw: 0.5, pitch: 0.25, z: 1, x: 0, y: 0 })"); pg.wait_for_timeout(900); shot('50_on_ant'); print('перед «положить»:', {k: v for k, v in st().items() if k in ('ant', 'power')})
    pg.keyboard.press('Escape')
    for i in range(7): pg.wait_for_timeout(170); shot('50_drop_%d' % i)
    pg.wait_for_timeout(1500); shot('50_down'); print('стойку положили: в руках', act())
    hold('50'); print('снова в руках:', {k: v for k, v in st().items() if k in ('ant', 'power', 'tune', 'mode')}); pg.keyboard.press('Escape'); pg.wait_for_timeout(1800)
    hold('47'); pg.click('#heldA'); pg.wait_for_timeout(1500); pg.keyboard.press('Escape')
    for i in range(7): pg.wait_for_timeout(170); shot('47_drop_%d' % i)
    pg.wait_for_timeout(1500); shot('47_down'); print('ноутбук положили: в руках', act()); hold('47'); print('снова в руках: крышка', st()['lid']); shot('47_again'); pg.keyboard.press('Escape'); pg.wait_for_timeout(1800)
    hold('49'); pg.evaluate("window.__inT({ yaw: 0, pitch: 0, z: 2.6, x: 0, y: 0 })"); pg.wait_for_timeout(900); parts = pg.evaluate(SCAN); x, y = parts['btn_play']['at']; l0 = st()['lamp']; shot('49_lamp_off'); pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(700); shot('49_lamp_on'); print('ручка: пуск → лампочка', l0, '→', st()['lamp'])
    pg.mouse.move(40, 400); pg.wait_for_timeout(200); x, y = parts['btn_next']['at']; pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); 
    for i in range(5): pg.wait_for_timeout(120); shot('49_blink_%d' % i)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(1800); hold('49'); print('ручка снова в руках: лампочка', st()['lamp']); pg.keyboard.press('Escape'); pg.wait_for_timeout(1500)
    print('сообщения', msgs[:8]); b.close()
