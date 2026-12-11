# lite_under.py <base> <out_dir> [query] — вид «Под стол» в лёгкой странице: кадры покоя и ленты переходов (время страницы ведётся вручную: window.__phTime)
import sys, io, os
from playwright.sync_api import sync_playwright
from PIL import Image
base, out, q = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else '')
W, H = 1600, 900
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in (1, 0):
        msgs = []; pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.on('pageerror', lambda e: msgs.append('ERR ' + str(e)[:400])); pg.on('console', lambda m: msgs.append(m.type + ' ' + m.text[:300]) if m.type in ('error', 'warning') else None)
        pg.goto(base + 'lite.html?lamp=%d&%s' % (lamp, q)); pg.wait_for_function('window.__ready === true', timeout=240000); pg.wait_for_timeout(1500)
        print('state', pg.evaluate('JSON.stringify(window.__unState())'))
        shot = lambda n: Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
        strip = []
        def step(n, ms=50):
            for i in range(n): pg.evaluate('window.__phTime(%d)' % ms); pg.wait_for_timeout(30); strip.append(shot(''))
        pg.mouse.move(800, 860); pg.wait_for_timeout(500); shot('').save('%s/desk_%d.png' % (out, lamp))      # указатель у нижнего края: стрелка проявилась
        pg.evaluate('window.__phTime(0)'); pg.keyboard.press('ArrowDown'); step(17)      # 0,85 с: под стол
        shot('').save('%s/under_%d.png' % (out, lamp))
        x, y = pg.evaluate('window.__unPt("seized")'); pg.mouse.move(x, y); pg.wait_for_timeout(100); cur = pg.evaluate('document.getElementById("view").style.cursor'); pg.mouse.click(x, y); step(24)      # 0,3 + 0,8 с: короб в руки
        shot('').save('%s/hand_%d.png' % (out, lamp)); print('cursor', cur, 'after take', pg.evaluate('JSON.stringify(window.__unState())'))
        pg.mouse.move(700, 450); pg.mouse.down(); pg.mouse.move(820, 430, steps=6); pg.mouse.up(); pg.wait_for_timeout(200); shot('').save('%s/hand_rot_%d.png' % (out, lamp))
        pg.keyboard.press('Escape'); step(11)      # «Положить»: 0,45 с
        print('after put', pg.evaluate('JSON.stringify(window.__unState())'))
        pg.evaluate('window.__unState({empty: true})'); pg.keyboard.press('ArrowDown'); step(17); shot('').save('%s/empty_%d.png' % (out, lamp))
        pg.keyboard.press('ArrowUp'); step(17); shot('').save('%s/back_%d.png' % (out, lamp))
        sh = Image.new('RGB', (8 * 400, ((len(strip) + 7) // 8) * 225)); [sh.paste(x.resize((400, 225)), ((i % 8) * 400, (i // 8) * 225)) for i, x in enumerate(strip)]; sh.save('%s/strip_%d.jpg' % (out, lamp), quality=85)
        print('lamp', lamp, 'frames', len(strip), 'msgs', msgs[:8]); pg.close()
    b.close()
