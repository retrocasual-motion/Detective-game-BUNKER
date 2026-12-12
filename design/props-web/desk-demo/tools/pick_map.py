# карта захвата: какая вещь берётся в каждой точке экрана — цветными точками поверх кадра. python pick_map.py <base> <папка> <параметры>
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
base, out, q = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True)
COL = {'p32': (255, 0, 0), 'act11': (0, 200, 0), 'act11b': (0, 120, 255), 's51': (255, 0, 255), 's42': (255, 220, 0), 'f': (0, 255, 255), 'box': (255, 128, 0), 'dev': (255, 255, 255)}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto(base + 'lite.html?clean=1&' + q); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(2000); f = out + '/pick_src.png'; pg.screenshot(path=f)
    x0, y0, x1, y1, st = 500, 760, 1000, 960, 5
    ids = pg.evaluate('([x0, y0, x1, y1, st]) => { const r = []; for (let y = y0; y < y1; y += st) { const row = []; for (let x = x0; x < x1; x += st) row.push(window.__deskPick(x, y)); r.push(row); } return r; }', [x0, y0, x1, y1, st])
    K = 4; im = Image.open(f).convert('RGB').crop((x0, y0, x1, y1)).resize(((x1 - x0) * K, (y1 - y0) * K), Image.LANCZOS); d = ImageDraw.Draw(im); cnt = {}
    for j, row in enumerate(ids):
        for i, v in enumerate(row):
            cnt[v] = cnt.get(v, 0) + 1
            if v: cx, cy = (i * st + 0.5) * K, (j * st + 0.5) * K; d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=COL.get(v, (128, 128, 128)))
    im.save(out + '/_pick.jpg', quality=90); print(json.dumps(cnt)); b.close()
