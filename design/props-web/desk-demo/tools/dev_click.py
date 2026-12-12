# щелчок мышью: каждое устройство берётся в руки и кладётся (Esc), протяжка не поднимает, диктофон и лист берутся как раньше, стойка в настоящем размере
import sys, os, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    msgs = []; pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:200]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
    pg.goto(base + 'lite.html?lamp=1'); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(4000)
    def items(): return {t['id']: t for t in pg.evaluate('window.__deskItems()')}
    def act(): return pg.evaluate('window.__dev().act')
    it = items(); print('вещи', sorted(it))
    for k in ['47', '24', '49', '48', '50']:
        x, y = it[k]['sx'], it[k]['sy'] + (30 if k == '50' else 4); pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(1200); a = act()
        # в руках: поворот левой, колесо, сдвиг средней
        pg.mouse.move(960, 540); pg.mouse.down(); pg.mouse.move(1100, 500, steps=6); pg.mouse.up(); pg.mouse.wheel(0, -400); pg.wait_for_timeout(700)
        if k in ('24', '50'): pg.screenshot(path='%s/click_%s.png' % (out, k))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(1200); print(k, 'щелчок → в руках', a, '| Esc → в руках', act())
    # протяжка не поднимает
    it = items(); x, y = it['24']['sx'], it['24']['sy'] + 4; pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x + 60, y + 30, steps=8); pg.mouse.up(); pg.wait_for_timeout(600); it2 = items()
    print('протяжка камеры: в руках', act(), 'место', round(it['24']['x'], 3), round(it['24']['z'], 3), '→', round(it2['24']['x'], 3), round(it2['24']['z'], 3))
    # диктофон и лист — как раньше
    x, y = it2['dev']['sx'], it2['dev']['sy']; pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(1200); a = act(); pg.screenshot(path=out + '/click_dev.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(1200); print('диктофон: в руках', a, '→', act())
    sh = [k for k in it2 if it2[k]['kind'] == 'flat' and k not in ('f',)]; k = sh[0]; x, y = it2[k]['sx'], it2[k]['sy']; pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(1200); a = act(); pg.screenshot(path=out + '/click_sheet.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(1200); print('лист', k, ': в руках', a, '→', act())
    # стойка в настоящем размере
    pg.click('#bRack'); pg.wait_for_timeout(600); pg.evaluate("window.__devHold('50')"); pg.wait_for_timeout(1500); pg.screenshot(path=out + '/rack_big.png'); pg.keyboard.press('Escape'); pg.wait_for_timeout(1200); pg.click('#bRack'); pg.wait_for_timeout(600); pg.screenshot(path=out + '/after.png')
    print('сообщения', msgs[:8]); b.close()
