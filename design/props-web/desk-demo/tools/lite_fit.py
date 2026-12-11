# lite_fit.py <base> <out> — лёгкая страница в окнах разной формы: стол (лампа горит/погашена), доска, переход по кадрам; рамка — кадр 16:9
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); font = ImageFont.truetype('arialbd.ttf', 20)
WINS = ((1920, 1080, '16:9'), (1920, 1200, '16:10'), (1620, 1080, '3:2'), (1920, 940, 'окно браузера'), (2560, 1080, '21:9'), (1366, 768, '1366x768'), (3440, 1300, 'шире 21:9'), (1440, 1080, '4:3'))
MOVE = ((1920, 1200), (2560, 1080), (1920, 1080))
def mark(f, safe, t):
    im = Image.open(f).convert('RGB'); d = ImageDraw.Draw(im); d.rectangle([safe[0], safe[1], safe[2] - 1, safe[3] - 1], outline=(255, 0, 255), width=2)
    d.rectangle([0, 0, 16 + int(d.textlength(t, font=font)), 30], fill=(0, 0, 0)); d.text((8, 4), t, fill=(255, 255, 255), font=font); im.save(f.replace('.png', '_safe.jpg'), quality=88)
rep = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); msgs = []
    for w, h, name in WINS:
        for lamp in (1, 0):
            pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1)
            pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
            pg.goto(base + 'lite.html?clean=1&lamp=%d' % lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(2500); pg.evaluate('window.__phTime(0)')
            tag = '%dx%d_%d' % (w, h, lamp); f = os.path.join(out, 'desk_%s.png' % tag); pg.screenshot(path=f); fi = pg.evaluate('window.__fit()'); mark(f, fi['safe'], '%s · %d×%d · стол' % (name, w, h)); rep[tag] = fi
            if (w, h) in MOVE and lamp:
                pg.evaluate("window.__view('wall')")
                for k in range(11):
                    pg.evaluate('window.__phTime(%d)' % (0 if k == 0 else 60)); pg.screenshot(path=os.path.join(out, 'up_%s_%02d.png' % (tag, k)))
                pg.evaluate('window.__phTime(100)')
            else: pg.evaluate("window.__view('wall', true)"); pg.evaluate('window.__phTime(40)')
            f = os.path.join(out, 'wall_%s.png' % tag); pg.screenshot(path=f); fw = pg.evaluate('window.__fit()'); mark(f, fw['safe'], '%s · %d×%d · доска' % (name, w, h)); rep[tag + '_wall'] = fw
            if (w, h) in MOVE and lamp:
                pg.evaluate("window.__view('desk')")
                for k in range(11):
                    pg.evaluate('window.__phTime(%d)' % (0 if k == 0 else 60)); pg.screenshot(path=os.path.join(out, 'dn_%s_%02d.png' % (tag, k)))
            print(tag, 'стол', [round(v, 3) for v in fi['fit']], [round(v, 3) for v in fi['pz']], [round(v) for v in fi['safe']], '| доска', [round(v, 3) for v in fw['pz']], [round(v) for v in fw['safe']], flush=True); pg.close()
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:8]); b.close()
json.dump(rep, open(os.path.join(out, 'fit.json'), 'w'))
# листы: стол и доска во всех окнах (лампа горит и погашена), переходы
def sheet(names, cols, cw, fn):
    ims = [Image.open(os.path.join(out, n)).convert('RGB') for n in names]; th = [int(im.height * cw / im.width) for im in ims]; rows = (len(ims) + cols - 1) // cols
    rh = [max(th[r * cols:(r + 1) * cols]) for r in range(rows)]; S = Image.new('RGB', (cols * cw + (cols + 1) * 8, sum(rh) + (rows + 1) * 8), (24, 24, 24)); y = 8
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            if i < len(ims): S.paste(ims[i].resize((cw, th[i]), Image.LANCZOS), (8 + c * (cw + 8), y))
        y += rh[r] + 8
    S.save(os.path.join(out, fn), quality=88)
for lamp in (1, 0):
    sheet(['desk_%dx%d_%d_safe.jpg' % (w, h, lamp) for w, h, _ in WINS], 4, 800, 'sheet_desk_%d.jpg' % lamp); sheet(['wall_%dx%d_%d_safe.jpg' % (w, h, lamp) for w, h, _ in WINS], 4, 800, 'sheet_wall_%d.jpg' % lamp)
for w, h in MOVE:
    sheet(['up_%dx%d_1_%02d.png' % (w, h, k) for k in range(11)], 4, 800, 'sheet_up_%dx%d.jpg' % (w, h)); sheet(['dn_%dx%d_1_%02d.png' % (w, h, k) for k in range(11)], 4, 800, 'sheet_dn_%dx%d.jpg' % (w, h))
