# cam_move.py — переход камеры стол ↔ доска по кадрам (правило «движение — проверять по кадрам»).
# Запуск: python tools/cam_move.py <base_url> <out_dir> [страница=index.html] [WxH=1920x1080] [доп. параметры адреса] [шаг, мс=40]
# Часы страницы идут шагами (window.__phTime). Серии: up_NN — со стола к доске, dn_NN — обратно, mid_NN — разворот посреди пути
# (к доске, на полпути — назад). Печатает позу камеры на каждом кадре (window.__cam) и сравнивает стол «до» и «после».
import sys, os
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; page = sys.argv[3] if len(sys.argv) > 3 else 'index.html'; W, H = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else '1920x1080').split('x')); extra = sys.argv[5] if len(sys.argv) > 5 else ''; STEP = int(sys.argv[6]) if len(sys.argv) > 6 else 40
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + page + '?clean=1&view=desk' + extra); pg.wait_for_function('window.__ready === true', timeout=90000); pg.wait_for_timeout(2500); pg.evaluate('window.__phTime(0)')
    def series(tag, k):
        for i in range(k):
            pg.evaluate('window.__phTime(%d)' % STEP); c = pg.evaluate('window.__cam()'); pg.screenshot(path=os.path.join(out, '%s_%02d.png' % (tag, i))); print('  %s %02d' % (tag, i), c)
    N = 600 // STEP + 2
    pg.screenshot(path=os.path.join(out, 'a_desk.png'))
    pg.evaluate("window.__view('wall')"); series('up', N); pg.screenshot(path=os.path.join(out, 'b_wall.png'))
    pg.evaluate("window.__view('desk')"); series('dn', N); pg.screenshot(path=os.path.join(out, 'c_desk.png'))
    pg.evaluate("window.__view('wall')"); series('mid', N // 2 - 1); pg.evaluate("window.__view('desk')"); series('mid', N)
    try:
        from PIL import Image, ImageChops
        import numpy as np
        d = np.asarray(ImageChops.difference(Image.open(os.path.join(out, 'a_desk.png')).convert('RGB'), Image.open(os.path.join(out, 'c_desk.png')).convert('RGB'))).max(axis=2)
        print('стол до и после: наибольшая разница %d из 255, точек больше 10 — %d' % (int(d.max()), int((d > 10).sum())))
    except Exception as e: print('сравнение не выполнено:', e)
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
