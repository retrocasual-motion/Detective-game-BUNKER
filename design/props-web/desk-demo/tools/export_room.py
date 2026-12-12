# export_room.py — выгрузить формы кабинета и источники со страницы пробы для Blender.
# Запуск: python tools/export_room.py http://127.0.0.1:8751/ bake      → bake/room.glb, bake/lights.json
import sys, os, base64, json
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'])
    pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(base + 'index.html#src=code' + (sys.argv[3] if len(sys.argv) > 3 else ''), timeout=180000); pg.wait_for_function('window.__ready === true', timeout=180000)      # местный сервер однопоточный: первая загрузка бывает дольше 30 с
    r = pg.evaluate('window.__export()')
    open(os.path.join(out, 'room.glb'), 'wb').write(base64.b64decode(r['glb']))
    json.dump(r['lights'], open(os.path.join(out, 'lights.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if r.get('push'): json.dump(r['push'], open(os.path.join(out, 'push.json'), 'w', encoding='utf-8'), indent=1)      # числа сдвига стены и доски: по ним страница возвращает точки на прежние места
    print('glb', os.path.getsize(os.path.join(out, 'room.glb')), 'bytes; lights', len(r['lights']), '; errors', errs)
    b.close()
