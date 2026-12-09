# disc38.py <base> <out_dir> <tag> <query> [<name>=<json для __set>;...] — кадры пробы диска: первый кадр по адресу, дальше по списку поз
import sys, os, json
from playwright.sync_api import sync_playwright
base, out, tag, q = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
poses = [p.split('=', 1) for p in sys.argv[5].split(';')] if len(sys.argv) > 5 and sys.argv[5] else []
W, H = (int(v) for v in (sys.argv[6] if len(sys.argv) > 6 else '1000x1000').split('x'))
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:400]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:400]))
    pg.goto(base + 'disc_test.html?' + q)
    try: pg.wait_for_function('window.__ready === true', timeout=60000)
    except Exception as e: print('не запустилась:', str(e)[:100])
    pg.wait_for_timeout(600); pg.screenshot(path=os.path.join(out, tag + '.png'))
    for name, js in poses:
        pg.evaluate('window.__set(%s)' % js); pg.wait_for_timeout(150); pg.screenshot(path=os.path.join(out, tag + '_' + name + '.png'))
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
