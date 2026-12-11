# lite_check.py — проверка лёгкой страницы (lite.html): лампа по кадрам, окна разной формы, замер.
# Запуск: python tools/lite_check.py <base_url> <out_dir>
# Между нажатиями «Лампа» — 16 шагов (640 мс): пока цепочка тянется и возвращается (до 470 мс), новое нажатие не принимается.
# Серии (шаг часов 40 мс, window.__phTime): lamp_off / lamp_on — кнопка «Лампа» на столе; hand_off / hand_on — то же с вещью
# в руках. Отдельно: окна 1366x768, 1280x800, 2560x1080, 390x844 (покой и вещь в руках), сдвиг и увеличение кадра мышью,
# текст кнопки «Скорость», объём скачанного, сообщения консоли.
import sys, os
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); msgs = []
    def open_(W, H, q=''):
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
        pg.goto(base + 'lite.html?clean=1' + q); pg.wait_for_function('window.__ready === true', timeout=60000); pg.wait_for_timeout(1500); pg.evaluate('window.__phTime(0)'); return pg
    def series(pg, tag, k):
        for i in range(k): pg.evaluate('window.__phTime(40)'); pg.screenshot(path=os.path.join(out, '%s_%02d.png' % (tag, i)))
    pg = open_(1920, 1080); pg.screenshot(path=os.path.join(out, 'a_on.png'))
    pg.evaluate("document.getElementById('bLamp').click()"); series(pg, 'lamp_off', 16)
    pg.evaluate("document.getElementById('bLamp').click()"); series(pg, 'lamp_on', 16); pg.screenshot(path=os.path.join(out, 'a_on2.png'))
    x, y = pg.evaluate('window.__devPt()'); pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); series(pg, 'lift', 15)
    pg.evaluate("document.getElementById('bLamp').click()"); series(pg, 'hand_off', 16)
    pg.evaluate("document.getElementById('bLamp').click()"); series(pg, 'hand_on', 16)
    pg.keyboard.press('Escape'); series(pg, 'drop', 15)
    # кадр комнаты: колесо — увеличение к указателю, левая кнопка — сдвиг, двойной щелчок — вернуть
    pg.mouse.move(500, 300)
    for i in range(6): pg.mouse.wheel(0, -100); pg.evaluate('window.__phTime(40)')
    for i in range(8): pg.evaluate('window.__phTime(40)')
    pg.screenshot(path=os.path.join(out, 'pz_zoom.png'))
    pg.mouse.down(); pg.mouse.move(900, 500, steps=4); pg.mouse.up()
    for i in range(8): pg.evaluate('window.__phTime(40)')
    pg.screenshot(path=os.path.join(out, 'pz_pan.png'))
    pg.mouse.dblclick(900, 500)
    for i in range(14): pg.evaluate('window.__phTime(40)')
    pg.screenshot(path=os.path.join(out, 'pz_back.png'))
    print('--- Скорость (1920x1080) ---'); print(pg.evaluate('window.__perf()'))
    r = pg.evaluate("performance.getEntriesByType('resource').map((r) => [r.name.split('/').slice(-2).join('/'), r.encodedBodySize || r.transferSize || 0])")
    loc = sum(v for n, v in r if 'jsdelivr' not in n and 'three' not in n); print('скачано со страницы %.1f МБ в %d файлах; из них библиотека three.js %.1f МБ' % (sum(v for n, v in r) / 1048576, len(r), (sum(v for n, v in r) - loc) / 1048576))
    for n, v in sorted(r, key=lambda t: -t[1])[:8]: print('   %6d КБ  %s' % (v // 1024, n))
    pg.close()
    for W, H in ((1366, 768), (1280, 800), (2560, 1080), (390, 844)):
        pg = open_(W, H); pg.screenshot(path=os.path.join(out, 'win_%dx%d.png' % (W, H)))
        pg.evaluate('window.__dev({ e: 1, yaw: 0.5, pitch: 0.2 })'); pg.screenshot(path=os.path.join(out, 'win_%dx%d_hand.png' % (W, H))); print('%dx%d' % (W, H), pg.evaluate('window.__dev()')); pg.close()
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
