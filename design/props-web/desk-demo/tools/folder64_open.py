# итоговая проверка раскрытой папки: python f64_final.py <base> <out>
import sys, os, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
LAY = 'ditems=603,0.02,0.27,0.04;601,-0.36,0.36,0.1;602,-0.33,0.39,0.02;49,0.36,0.44,-0.2;dev,0.33,0.1,0.5;24,0.22,-0.02,0.18'
def boot(b, q):
    msgs = []; bad = []; pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text[:160]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)[:300]))
    pg.on('response', lambda r: bad.append('%d %s' % (r.status, r.url[-70:])) if r.status >= 400 else None)
    pg.goto(base + 'lite.html?clean=1&' + q); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(5000); pg.evaluate('window.__phTime(0)'); return pg, msgs, bad
def steps(pg, n=30):
    for i in range(n): pg.evaluate('window.__phTime(40)')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    # 1. раскрытая на столе в свободном месте, при лампе и без
    for lamp in (1, 0):
        pg, msgs, bad = boot(b, 'lamp=%d&fopen=603&%s' % (lamp, LAY)); pg.wait_for_timeout(1500); pg.evaluate('window.__phTime(40)'); pg.screenshot(path='%s/desk_open_%d.png' % (out, lamp))
        if lamp == 1: print('items', json.dumps([[q['id'], round(q['x'], 3), round(q['z'], 3), round(q['y0'], 4)] for q in pg.evaluate('window.__deskItems()')]))
        print('desk lamp', lamp, 'fold', json.dumps(pg.evaluate("window.__fold('603')")), 'msgs', sorted(set(msgs)), 'bad', bad); pg.close()
    # 2. раскрытие в руках по долям хода; три папки раскрытые в руках; раскрытая поверх стопки
    pg, msgs, bad = boot(b, 'lamp=1')
    pg.evaluate("window.__devHold('603')"); steps(pg, 20)
    try: pg.wait_for_function("window.__devFull('603') === 2", timeout=90000); pg.wait_for_timeout(1500)
    except Exception as e: print('full maps not loaded', e)
    pg.evaluate('window.__ptAct()'); pg.wait_for_timeout(1800); steps(pg, 40); pg.screenshot(path='%s/hold603_open.png' % out)
    for i in range(11):
        pg.evaluate("window.__foldA('603', %f)" % (i / 10)); steps(pg, 2); pg.screenshot(path='%s/a_%02d.png' % (out, i))
    for name, o in (('list', {'yaw': 0, 'pitch': 0, 'z': 2.3, 'x': 0.13, 'y': 0.03}), ('hinge', {'yaw': 0.5, 'pitch': 0.5, 'z': 2.2, 'x': 0.0, 'y': 0}), ('tilt', {'yaw': -0.6, 'pitch': 0.45, 'z': 1.3, 'x': 0, 'y': 0})):
        pg.evaluate('window.__inT(%s)' % json.dumps(o)); steps(pg); pg.screenshot(path='%s/hold603_%s.png' % (out, name))
    pg.evaluate('window.__inDrop()'); steps(pg, 40); pg.screenshot(path='%s/desk_onpile.png' % out); print('onpile', json.dumps(pg.evaluate("window.__fold('603')")))
    pg.evaluate("window.__devHold('603')"); steps(pg, 30); pg.screenshot(path='%s/hold603_again.png' % out); pg.evaluate('window.__ptAct()'); pg.wait_for_timeout(1800); steps(pg, 40); pg.screenshot(path='%s/hold603_closed_again.png' % out)
    pg.evaluate('window.__inDrop()'); steps(pg, 40); pg.screenshot(path='%s/desk_back_closed.png' % out); print('closed again', json.dumps(pg.evaluate("window.__fold('603')")))
    for k in ('602', '601'):
        pg.evaluate("window.__devHold('%s')" % k); steps(pg, 20)
        try: pg.wait_for_function("window.__devFull('%s') === 2" % k, timeout=90000); pg.wait_for_timeout(800)
        except Exception as e: print('full maps not loaded', e)
        pg.evaluate('window.__ptAct()'); pg.wait_for_timeout(1800); steps(pg, 40); pg.screenshot(path='%s/hold%s_open.png' % (out, k)); pg.evaluate('window.__ptAct()'); pg.wait_for_timeout(1800); steps(pg, 20); pg.evaluate('window.__inDrop()'); steps(pg, 40)
    print('hands', 'msgs', sorted(set(msgs)), 'bad', bad); pg.close(); b.close()
