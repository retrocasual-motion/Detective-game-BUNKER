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
    shot('0_box')
    bg = lambda n: g.evaluate(f"(()=>{{const b=BAGS.find(q=>q.n==='{n}'),v=b.api.tg.children[0].getWorldPosition(new THREE.Vector3());const d=-v.z;return[innerWidth/2+F1*v.x/d*K,innerHeight/2-F1*v.y/d*K]}})()")
    def drag(x, y, dx, dy): g.mouse.move(x, y); g.mouse.down(); g.mouse.move(x + dx / 4, y + dy / 4, steps=3); g.mouse.move(x + dx, y + dy, steps=6); g.mouse.up(); g.evaluate('__t(16)')
    g.mouse.move(*bg('dan')); g.evaluate('__t(200)'); shot('0b_hover'); drag(900, 780, -160, 30); shot('0c_turn'); run('0d_reset', lambda: g.mouse.click(1500, 850, button='right'), 260, 3)
    run('1_bag', k(*bg('dan')), 980, 11); drag(760, 560, 260, 60); shot('1b_turn'); drag(760, 560, 330, -20); shot('1c_back'); run('1d_box', lambda: g.keyboard.press('Escape'), 1080, 11); run('1e_bag', k(*bg('dan')), 980, 2)
    run('2_tray', k(760, 560), 2060, 17)
    g.mouse.move(718, 385); g.evaluate('__t(200)'); shot('2b_hover')
    drag(800, 250, 230, -90); shot('2c_turn'); drag(800, 450, -420, 160); shot('2d_top'); g.mouse.move(800, 450); g.mouse.wheel(0, -900); g.evaluate('__t(16)'); shot('2e_zoom')  # лоток крутится вместе с вещами
    q = g.evaluate('(()=>{setTray();const p=fromWorld(W3.g,F0);return[innerWidth/2+p.x*K,innerHeight/2+p.y*K]})()'); print('бумажник в повёрнутом лотке', q); run('2f_take_turned', k(*q), 560, 6); run('2g_back', lambda: g.keyboard.press('Escape'), 520, 6); run('2h_reset', lambda: g.mouse.click(1500, 850, button='right'), 260, 5)
    run('3_watch', k(718, 385), 560, 8); drag(800, 450, 250, 60); shot('3b_drag'); drag(800, 450, 160, -140); shot('3c_back'); g.mouse.move(800, 440); g.mouse.wheel(0, -900); g.evaluate('__t(16)'); shot('3d_zoom'); run('4_back', k(120, 700), 520, 5)
    run('5_sd', k(880, 490), 560, 5); drag(800, 450, 120, 160); shot('5b_drag'); g.mouse.move(700, 500); g.mouse.wheel(0, -900); g.evaluate('__t(16)'); shot('5c_zoom'); run('5d_back', k(120, 700), 520, 5)
    run('6_wallet', k(620, 490), 560, 5); drag(800, 450, 150, 60); shot('6b_drag'); run('7_open', k(800, 450), 800, 8); drag(1000, 450, -90, 70); shot('7b_drag')
    run('7b2_home', lambda: g.mouse.click(1500, 850, button='right'), 260, 3); run('7c_card', k(1130, 330), 1120, 11); drag(800, 450, 330, -20); shot('7d_cardback'); g.mouse.move(700, 450); g.mouse.wheel(0, -900); g.evaluate('__t(16)'); shot('7e_cardzoom'); run('7f_cardin', k(60, 800), 1000, 8)
    run('8_photo', k(540, 480), 1120, 11); drag(800, 450, 340, 20); shot('8b_drag'); run('8c_lay', k(1500, 130), 640, 5); run('9_slip', k(560, 480), 1880, 14); drag(800, 450, 120, 60); g.mouse.move(800, 300); g.mouse.wheel(0, -500); g.evaluate('__t(16)'); shot('9b_zoom')
    for n, t in (('a1', 1780), ('a2', 1000), ('a3', 660), ('a4', 520), ('a5', 1360), ('a6', 1080)): run(n, lambda: g.keyboard.press('Escape'), t, 8)
    for n in ('kate', 'nick', 'mika', 'emma'): run('b_' + n, k(*bg(n)), 980, 2); run('b_' + n + '_x', lambda: g.keyboard.press('Escape'), 1080, 2)
    print(sorted(set(ms))[:8]); b.close()
