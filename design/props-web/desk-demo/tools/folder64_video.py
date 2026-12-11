# раскрытие папки в руках настоящим временем: запись окна страницы. python f64_video.py <base> <out>
import sys, os, time, json, glob
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for f in glob.glob(out + '/*.webm'): os.remove(f)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    cx = b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1, record_video_dir=out, record_video_size={'width': 1280, 'height': 720}); t0 = time.monotonic(); pg = cx.new_page(); msgs = []
    pg.on('console', lambda m: msgs.append(m.text[:160]) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append(str(e)[:300]))
    pg.goto(base + 'lite.html?clean=1&lamp=1&ditems=603,0.265,0.27,0.03;601,-0.26,-0.05,0.1;602,-0.23,-0.02,0.02;49,0.5,0.22,-0.9;dev,0.4,0.02,0.5;24,0.2,-0.06,0.18'); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('window.__devs && window.__devs.done === true', timeout=180000); pg.wait_for_timeout(4000)
    ev = {}; T = lambda: round(time.monotonic() - t0, 2)
    ev['hold'] = T(); pg.evaluate("window.__devHold('603')")
    try: pg.wait_for_function("window.__devFull('603') === 2", timeout=90000)
    except Exception as e: print('full maps not loaded', e)
    pg.wait_for_timeout(1800); ev['open'] = T(); pg.evaluate('window.__ptAct()'); pg.wait_for_timeout(3200)
    ev['drop'] = T(); pg.evaluate('window.__inDrop()'); pg.wait_for_timeout(2600); ev['end'] = T()
    print(json.dumps(ev), sorted(set(msgs))); json.dump(ev, open(out + '/ev.json', 'w')); cx.close(); b.close()
print(glob.glob(out + '/*.webm'))
