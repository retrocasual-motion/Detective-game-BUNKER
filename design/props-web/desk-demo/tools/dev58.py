# итерация 58: диктофон (защёлка пуска, ход ленты по кадрам, перемотка, красная, ползунок), лампочки ручки и диктофона, экраны телефона, камеры и ноутбука
# python dev58.py <base> <папка> [лампа] [доп. параметры адреса]
import sys, os, json, math, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
base, out = sys.argv[1], sys.argv[2]; lamp = sys.argv[3] if len(sys.argv) > 3 else '1'; q = sys.argv[4] if len(sys.argv) > 4 else ''; os.makedirs(out, exist_ok=True); W, H = 1280, 720
SCAN = """() => { const m = {}; for (let y = 3; y < innerHeight; y += 4) for (let x = 3; x < innerWidth; x += 4) { const k = window.__part(x, y); if (k) (m[k] = m[k] || []).push([x, y]); }
  const r = {}; for (const k in m) { const a = m[k], cx = a.reduce((s, p) => s + p[0], 0) / a.length, cy = a.reduce((s, p) => s + p[1], 0) / a.length; let b = a[0], bd = 1e9; for (const p of a) { const d = Math.hypot(p[0] - cx, p[1] - cy); if (d < bd) { bd = d; b = p; } } r[k] = { n: a.length, at: b }; } return r; }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    msgs = []; pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:200]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
    pg.goto(base + 'lite.html?lamp=' + lamp + q); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(4000)
    st = lambda: pg.evaluate('window.__ptState()'); rec = lambda: pg.evaluate('window.__rec()'); act = lambda: pg.evaluate('window.__dev().act')
    def shot(n, box=None):
        im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); (im.crop(box) if box else im).save('%s/%s_%s.png' % (out, n, lamp)); return im
    def pose(o): pg.evaluate("window.__inT(%s)" % json.dumps(o)); pg.wait_for_timeout(900)
    def hold(k):
        pg.evaluate("window.__devHold('%s')" % k)
        try: pg.wait_for_function("window.__devFull('%s') === 2" % k, timeout=60000)
        except Exception: pass
        pg.wait_for_timeout(1500)
    def drop(): pg.mouse.move(30, H - 30); pg.keyboard.press('Escape'); pg.wait_for_timeout(1900)
    def click(x, y, ms=60): pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(ms); pg.mouse.up()
    # ---- диктофон
    it = {t['id']: t for t in pg.evaluate('window.__deskItems()')}['dev']; click(it['sx'], it['sy']); pg.wait_for_timeout(1500); best = None
    for yaw, pitch in ((0, 0), (0, 0.6), (0, -0.6), (0.9, 0), (-0.9, 0), (1.57, 0), (-1.57, 0), (0.7, 0.5), (-0.7, 0.5)):
        pose({'yaw': yaw, 'pitch': pitch, 'z': 1.4, 'x': 0, 'y': 0}); parts = pg.evaluate(SCAN); print('  диктофон поза', (yaw, pitch), {n: v['n'] for n, v in parts.items()})
        if not best or len(parts) > len(best[1]): best = ((yaw, pitch), parts)
    (yaw, pitch), parts = best; pose({'yaw': yaw, 'pitch': pitch, 'z': 1.4, 'x': 0, 'y': 0}); parts = pg.evaluate(SCAN); print('диктофон: поза', (yaw, pitch), 'части', sorted(parts), '| в руках', act(), '|', rec())
    if 'btn_play' in parts:
        x, y = parts['btn_play']['at']; click(x, y, 200); pg.wait_for_timeout(300); r0 = rec(); ims = []
        for i in range(5): ims.append(shot('rec_play_%d' % i)); pg.wait_for_timeout(260)
        r1 = rec(); d = [ImageChops.difference(ims[i], ims[i + 1]).convert('L').point(lambda v: 255 if v > 10 else 0).histogram()[255] for i in range(4)]
        print('  пуск: ', r0, '→', r1, '| отличий между кадрами (точек):', d, '| поворот вещи', st()['T']['yaw'])
        if 'btn_ff' in parts:
            x2, y2 = parts['btn_ff']['at']; t0 = rec()['t']; pg.mouse.move(x2, y2); pg.mouse.down(); pg.wait_for_timeout(250); pg.mouse.move(x2 + 12, y2 + 3); pg.wait_for_timeout(350); ra = rec(); ya = st()['T']['yaw']; pg.mouse.up(); pg.wait_for_timeout(300); rb = rec()
            print('  перемотка вперёд 0,6 с при пуске: лента %.1f → %.1f, wind %s → %s, пуск идёт: %s | поворот вещи %.3f' % (t0, ra['t'], ra['wind'], rb['wind'], rb['tr'], ya))
        if 'btn_stop' in parts: x2, y2 = parts['btn_stop']['at']; click(x2, y2, 200); pg.wait_for_timeout(500); print('  стоп:', rec())
        if 'btn_rew' in parts: x2, y2 = parts['btn_rew']['at']; t0 = rec()['t']; pg.mouse.move(x2, y2); pg.mouse.down(); pg.wait_for_timeout(500); ra = rec(); pg.mouse.up(); pg.wait_for_timeout(300); print('  перемотка назад 0,5 с: лента %.1f → %.1f, лампочка при перемотке %s → после %s' % (t0, ra['t'], ra['lamp'], rec()['lamp']))
        click(x, y, 200); pg.wait_for_timeout(1500); ra = rec()
        if 'btn_rec' in parts: x2, y2 = parts['btn_rec']['at']; click(x2, y2, 200); pg.wait_for_timeout(1200); print('  красная при пуске: лента %.1f → %.1f (начало %.1f), пуск %s' % (ra['t'], rec()['t'], rec()['t0'], rec()['tr']))
        click(x, y, 200); pg.wait_for_timeout(800); shot('rec_lamp'); print('  перед «положить»:', rec()); drop(); print('  положили: в руках', act(), '|', rec())
    # ---- лампочки
    it = {t['id']: t for t in pg.evaluate('window.__deskItems()')}['dev']; click(it['sx'], it['sy']); pg.wait_for_timeout(1500); pose({'yaw': yaw, 'pitch': pitch, 'z': 1.4, 'x': 0, 'y': 0}); a = shot('rec_l0'); pg.evaluate("window.__penLamp(true)"); pg.wait_for_timeout(600); c = shot('rec_l1'); bb = ImageChops.difference(a, c).convert('L').point(lambda v: 255 if v > 5 else 0).getbbox(); print('лампочка диктофона: область', bb)
    if bb: cx, cy = (bb[0] + bb[2]) // 2, (bb[1] + bb[3]) // 2; bx = (max(0, cx - 120), max(0, cy - 90), max(0, cx - 120) + 240, max(0, cy - 90) + 180); t = Image.new('RGB', (960, 360)); t.paste(a.crop(bx).resize((480, 360), Image.LANCZOS), (0, 0)); t.paste(c.crop(bx).resize((480, 360), Image.LANCZOS), (480, 0)); t.save('%s/lampR_%s.png' % (out, lamp))
    pg.evaluate("window.__penLamp(false)"); drop()
    hold('49'); pose({'yaw': 0, 'pitch': 0, 'z': 1.5, 'x': 0, 'y': 0}); a = shot('pen_l0'); pg.evaluate("window.__penLamp(true)"); pg.wait_for_timeout(600); c = shot('pen_l1'); bb = ImageChops.difference(a, c).convert('L').point(lambda v: 255 if v > 5 else 0).getbbox(); print('лампочка ручки: область', bb)
    if bb: cx, cy = (bb[0] + bb[2]) // 2, (bb[1] + bb[3]) // 2; bx = (max(0, cx - 120), max(0, cy - 90), max(0, cx - 120) + 240, max(0, cy - 90) + 180); t = Image.new('RGB', (960, 360)); t.paste(a.crop(bx).resize((480, 360), Image.LANCZOS), (0, 0)); t.paste(c.crop(bx).resize((480, 360), Image.LANCZOS), (480, 0)); t.save('%s/lampP_%s.png' % (out, lamp))
    drop()
    # ---- экраны
    import numpy as np
    def mx(im): a = np.asarray(im.crop((0, 90, W, 640)), dtype=int).max(axis=2); return int(a.max()), int((a >= 250).sum())
    hold('48'); pg.wait_for_timeout(800); print('телефон: плашка', pg.evaluate("document.getElementById('heldA').textContent"), '| самая светлая точка, выбито:', mx(shot('scr48'))); pose({'yaw': 0.5, 'pitch': -0.3, 'z': 1.6, 'x': 0, 'y': 0}); print('  под углом:', mx(shot('scr48_t')))
    pg.click('#heldA'); pg.wait_for_timeout(500); shot('scr48_off'); print('  экран выключен кнопкой:', pg.evaluate("document.getElementById('heldA').textContent")); pg.click('#heldA'); pg.wait_for_timeout(400); drop(); shot('desk_after48')
    hold('24'); pose({'yaw': math.pi, 'pitch': 0, 'z': 1, 'x': 0, 'y': 0}); print('камера: самая светлая точка, выбито:', mx(shot('scr24'))); pose({'yaw': math.pi + 0.5, 'pitch': -0.35, 'z': 1.3, 'x': 0, 'y': 0}); print('  под углом:', mx(shot('scr24_t'))); drop()
    hold('47'); pg.click('#heldA'); pg.wait_for_timeout(1800); print('ноутбук: самая светлая точка, выбито:', mx(shot('scr47'))); pose({'yaw': 0.5, 'pitch': -1.0, 'z': 1.3, 'x': 0, 'y': -0.06}); print('  под углом:', mx(shot('scr47_t'))); drop(); shot('desk_end')
    print('сообщения', msgs[:8]); b.close()
