# Проверка движения по кадрам: python frames.py <index.html> <куда>. Часы страницы идут шагами (window.__t).
import sys, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
src, out = os.path.abspath(sys.argv[1]).replace('\\', '/'), sys.argv[2]; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu']); g = b.new_page(viewport=dict(width=1600, height=900)); ms = []
    g.on('console', lambda m: ms.append(m.text[:200]) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: ms.append('ERR ' + str(e)[:300]))
    g.goto('file:///' + src); g.wait_for_function('window.__ready===true'); g.wait_for_timeout(500); g.evaluate('__t(0)')
    def shot(n): g.screenshot(path=f'{out}/{n}.jpg', type='jpeg', quality=88); return Image.open(f'{out}/{n}.jpg').convert('RGB')
    def run(name, act, ms_, n):
        act(); g.wait_for_timeout(30); fr = []; h = ms_ / n
        for i in range(n):
            g.evaluate(f'__t({h})'); g.wait_for_timeout(15); fr.append((round((i + 1) * h), shot('_t')))
        for _ in range(40): g.evaluate('__t(60)'); g.wait_for_timeout(8)
        e = shot(name); fr.append(('итог', e)); w, hh = 800, 450; c = 3; r = -(-len(fr) // c); s = Image.new('RGB', (c * w, r * hh))
        for i, (t, f) in enumerate(fr): f = f.resize((w, hh)); ImageDraw.Draw(f).text((8, 6), str(t) if t != 'итог' else 'end', fill='yellow', font_size=24); s.paste(f, (i % c * w, i // c * hh))
        s.save(f'{out}/seq_{name}.jpg', quality=86); print(name, g.evaluate('__st()'), flush=True)
    k = lambda x, y: (lambda: (g.mouse.move(x, y), g.mouse.down(), g.mouse.up()))
    shot('0_box'); run('1_bag', k(845, 440), 850, 8); run('2_tray', k(800, 450), 1570, 11)
    g.mouse.move(670, 390); g.evaluate('__t(200)'); shot('2b_hover')
    run('3_watch', k(670, 390), 520, 8)
    def drag(): g.mouse.move(800, 450); g.mouse.down(); g.mouse.move(860, 450, steps=4); g.mouse.move(1010, 450, steps=6)
    drag(); shot('3b_drag'); run('3c_flip', g.mouse.up, 260, 2); g.mouse.move(820, 400); g.mouse.wheel(0, -600); shot('3d_zoom'); run('4_back', k(120, 700), 460, 5)
    run('5_wallet', k(590, 510), 520, 5); run('6_open', k(800, 450), 640, 8); run('7_photo', k(560, 450), 840, 8); run('7b_back', k(800, 450), 420, 5)
    run('8_lay', k(1450, 130), 460, 5); run('9_slip', k(560, 450), 1600, 11); g.mouse.move(800, 300); g.mouse.wheel(0, -500); shot('9b_zoom')
    for n, t in (('a1', 1280), ('a2', 720), ('a3', 560), ('a4', 520), ('a5', 800), ('a6', 800)): run(n, lambda: g.keyboard.press('Escape'), t, 5)
    print(sorted(set(ms))[:8]); b.close()
