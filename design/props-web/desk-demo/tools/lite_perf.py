# lite_perf.py <base> <out_dir> [доп. параметры адреса] — первый и повторный ход лёгкой страницы в настоящем времени: длительности кадров (мс).
# Ходы: под стол и обратно, к доске и обратно, короб в руки и «Положить». Для каждого — первый раз и второй раз.
import sys, os, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; extra = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(out, exist_ok=True)
REC = """() => { window.__fr = []; let last = performance.now(); const f = (t) => { window.__fr.push(Math.round((t - last) * 10) / 10); last = t; window.__raf = requestAnimationFrame(f); }; window.__raf = requestAnimationFrame((t) => { last = t; window.__raf = requestAnimationFrame(f); }); }"""
def stat(a):
    a = a[1:] if len(a) > 1 else a; s = sorted(a); return 'кадров %3d, худший %6.1f мс, 3 худших %s, медиана %.1f' % (len(a), s[-1], [round(x) for x in s[-3:]], s[len(s) // 2])
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); pg = b.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1); msgs = []
    pg.on('pageerror', lambda e: msgs.append('ERR ' + str(e)[:300])); pg.on('console', lambda m: msgs.append(m.text[:200]) if m.type == 'error' else None)
    pg.goto(base + 'lite.html?' + extra); pg.wait_for_function('window.__ready === true', timeout=120000); pg.wait_for_timeout(5000)
    def run(name, act, ms=1300):
        pg.evaluate(REC); act(); pg.wait_for_timeout(ms); fr = pg.evaluate('() => { cancelAnimationFrame(window.__raf); return window.__fr; }'); print('%-28s %s' % (name, stat(fr)))
    for n in ('первый', 'второй'):
        run('под стол, ' + n, lambda: pg.keyboard.press('ArrowDown')); run('к столу, ' + n, lambda: pg.keyboard.press('ArrowUp'))
    for n in ('первый', 'второй'):
        run('под стол', lambda: pg.keyboard.press('ArrowDown'))
        x, y = pg.evaluate('window.__unPt("seized")'); run('короб в руки, ' + n, lambda: pg.mouse.click(x, y), 1800); run('положить, ' + n, lambda: pg.keyboard.press('Escape'), 1200)
    for n in ('первый', 'второй'):
        run('к доске, ' + n, lambda: pg.evaluate('document.getElementById("navUp") && document.getElementById("navUp").click()')); run('от доски, ' + n, lambda: pg.keyboard.press('Escape'))
    print('msgs', msgs[:5]); b.close()
