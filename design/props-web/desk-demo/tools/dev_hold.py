# dev_hold.py — проверка осмотра диктофона настоящей мышью, по кадрам (правило «движение — проверять по кадрам»).
# Запуск: python tools/dev_hold.py <base_url> <out_dir> [view=desk] [WxH] [доп. параметры адреса] [страница, по умолчанию index.html; лёгкая — lite.html]
# Часы страницы идут шагами (window.__phTime): между кадрами ровно 40 мс.
# Серии: b_lift — щелчок по вещи (подъём); c_rot — левая кнопка, поворот; d_zoom — колесо у окна кассеты;
#        e_pan — зажатое колесо, сдвиг; f_reset — правая кнопка (как было); g_drop — Esc (положить);
#        h_lift + i_miss — взять снова и щёлкнуть мимо (положить). В конце — сравнение кадра «до» и «после».
import sys, os, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; view = sys.argv[3] if len(sys.argv) > 3 else 'desk'; W, H = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else '1920x1080').split('x')); extra = sys.argv[5] if len(sys.argv) > 5 else ''; page = sys.argv[6] if len(sys.argv) > 6 else 'index.html'
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + page + '?clean=1&view=' + view + extra); pg.wait_for_function('window.__ready === true', timeout=60000); pg.wait_for_timeout(2500)
    n = [0]; log = []
    def step(tag, ms=40):
        pg.evaluate('window.__phTime(%d)' % ms); s = pg.evaluate('window.__dev()'); pg.screenshot(path=os.path.join(out, '%s_%02d.png' % (tag, n[0]))); log.append((tag, n[0], s)); n[0] += 1; return s
    def run(tag, k):
        n[0] = 0; s = None
        for i in range(k): s = step(tag)
        return s
    pg.evaluate('window.__phTime(0)'); x, y = pg.evaluate('window.__devPt()'); print('вещь на экране', round(x), round(y)); pg.screenshot(path=os.path.join(out, 'a_rest.png'))
    pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); print('после подъёма', run('b_lift', 15))
    cx, cy = W / 2, H / 2; pg.mouse.move(cx, cy); pg.mouse.down(); n[0] = 0
    for i in range(1, 7): pg.mouse.move(cx + 40 * i, cy, steps=2); s = step('c_rot')
    for i in range(1, 5): pg.mouse.move(cx + 240, cy + 30 * i, steps=2); s = step('c_rot')
    pg.mouse.up()
    for i in range(6): s = step('c_rot')
    print('после поворота', s)
    pg.mouse.click(cx, cy, button='right'); print('как было', run('c2_reset', 14))
    wx, wy = cx - 0.09 * H, cy - 0.12 * H; pg.mouse.move(wx, wy); n[0] = 0      # окно кассеты: левее и выше центра вещи
    for i in range(10): pg.mouse.wheel(0, -100); s = step('d_zoom')
    for i in range(8): s = step('d_zoom')
    print('после приближения', s)
    pg.mouse.move(cx, cy); pg.mouse.down(button='middle'); n[0] = 0
    for i in range(1, 6): pg.mouse.move(cx + 30 * i, cy + 24 * i, steps=2); s = step('e_pan')
    pg.mouse.up(button='middle')
    for i in range(5): s = step('e_pan')
    print('после сдвига', s)
    pg.mouse.click(cx, cy, button='right'); print('как было', run('f_reset', 16))
    pg.keyboard.press('Escape'); print('положили (Esc)', run('g_drop', 16)); pg.screenshot(path=os.path.join(out, 'z_after.png'))
    x, y = pg.evaluate('window.__devPt()'); pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); print('взяли снова', run('h_lift', 14))
    pg.mouse.move(60, H - 60); pg.mouse.down(); pg.mouse.up(); print('щелчок мимо', run('i_miss', 16))
    for t in log: print('  %s %02d  e=%.3f yaw=%.3f pitch=%.3f z=%.3f x=%.4f y=%.4f кадров комнаты=%d' % (t[0], t[1], t[2]['e'], t[2]['yaw'], t[2]['pitch'], t[2]['z'], t[2]['x'], t[2]['y'], t[2]['n']))
    try:
        from PIL import Image, ImageChops
        import numpy as np
        d = np.asarray(ImageChops.difference(Image.open(os.path.join(out, 'a_rest.png')).convert('RGB'), Image.open(os.path.join(out, 'z_after.png')).convert('RGB'))).max(axis=2)
        print('кадр до и после осмотра: наибольшая разница %d из 255, точек больше 10 — %d' % (int(d.max()), int((d > 10).sum())))
    except Exception as e: print('сравнение не выполнено:', e)
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
