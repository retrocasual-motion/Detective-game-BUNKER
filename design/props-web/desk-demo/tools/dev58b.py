# итерация 58: перемотка диктофона (стрелка и ползунок) сбоку; экран телефона на столе (scrdesk=1) при лампе и без — для решения автора
import sys, os, json, math, io
from playwright.sync_api import sync_playwright
from PIL import Image
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); W, H = 1280, 720
SCAN = """() => { const m = {}; for (let y = 3; y < innerHeight; y += 4) for (let x = 3; x < innerWidth; x += 4) { const k = window.__part(x, y); if (k) (m[k] = m[k] || []).push([x, y]); }
  const r = {}; for (const k in m) { const a = m[k], cx = a.reduce((s, p) => s + p[0], 0) / a.length, cy = a.reduce((s, p) => s + p[1], 0) / a.length; let b = a[0], bd = 1e9; for (const p of a) { const d = Math.hypot(p[0] - cx, p[1] - cy); if (d < bd) { bd = d; b = p; } } r[k] = { n: a.length, at: b, c: [cx, cy], all: a }; } return r; }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in ('1', '0'):
        msgs = []; pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:200]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
        pg.goto(base + 'lite.html?scrdesk=1&lamp=' + lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(4000)
        rec = lambda: pg.evaluate('window.__rec()'); st = lambda: pg.evaluate('window.__ptState()')
        if lamp == '1':
            it = {t['id']: t for t in pg.evaluate('window.__deskItems()')}['dev']; pg.mouse.move(it['sx'], it['sy']); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(1500)
            pg.evaluate("window.__inT(%s)" % json.dumps({'yaw': -1.57, 'pitch': 0, 'z': 1.4, 'x': 0, 'y': 0})); pg.wait_for_timeout(900); parts = pg.evaluate(SCAN); pg.screenshot(path=out + '/rec_side.png')
            # где ползунок, а где пустое место прорези: пробуем точки зоны «вперёд»
            for name in ('btn_ff', 'btn_rew'):
                pts = parts[name]['all']; done = {}
                for (x, y) in pts[::max(1, len(pts) // 12)]:
                    t0 = rec()['t']; pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(300); pg.mouse.move(x + 5, y + 2); pg.wait_for_timeout(250); r = rec(); yw = st()['T']['yaw']; pg.mouse.up(); pg.wait_for_timeout(250)
                    kind = 'зона' if r['wind'] else 'ползунок'
                    if kind not in done: done[kind] = (round(t0, 1), round(r['t'], 1), r['wind'], r['lamp'], round(yw, 3), rec()['wind'])
                print(name, '(лента до, после 0,55 с, wind, лампочка, поворот вещи, wind после отпускания):', done)
                if name == 'btn_ff': pg.mouse.move(*parts['btn_rec']['at']); pg.mouse.down(); pg.wait_for_timeout(150); pg.mouse.up(); pg.wait_for_timeout(1200)
            # ползунок: взять и вести вдоль прорези
            sl = [q for q in parts['btn_ff']['all']]; x, y = parts['btn_ff']['c']; x2, y2 = parts['btn_rew']['c']; mxp = ((x + x2) / 2, (y + y2) / 2); t0 = rec()['t']
            pg.mouse.move(*mxp); pg.mouse.down(); pg.wait_for_timeout(150)
            for i in range(1, 9): pg.mouse.move(mxp[0] + (x - mxp[0]) * i / 8 * 1.2, mxp[1] + (y - mxp[1]) * i / 8 * 1.2); pg.wait_for_timeout(60)
            pg.wait_for_timeout(400); r = rec(); pg.screenshot(path=out + '/rec_slider.png'); pg.mouse.up(); pg.wait_for_timeout(300); print('ползунок от середины к «вперёд»: часть под указателем', pg.evaluate("window.__part(%f, %f)" % mxp), '| лента %.1f → %.1f, wind %s → %s' % (t0, r['t'], r['wind'], rec()['wind']))
            pg.keyboard.press('Escape'); pg.wait_for_timeout(1800)
        pg.evaluate("window.__devHold('48')"); pg.wait_for_function("window.__devFull('48') === 2", timeout=60000); pg.wait_for_timeout(1800); pg.mouse.move(30, H - 30); pg.keyboard.press('Escape'); pg.wait_for_timeout(2000)
        im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); im.save('%s/desk_scr_on_%s.png' % (out, lamp)); it = {t['id']: t for t in pg.evaluate('window.__deskItems()')}['48']; print('лампа', lamp, 'телефон на столе, экран горит: место на экране', round(it['sx']), round(it['sy']), '| сообщения', msgs[:5]); pg.close()
    b.close()
