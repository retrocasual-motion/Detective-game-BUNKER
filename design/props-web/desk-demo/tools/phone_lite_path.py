# phone_lite_path.py <base> <out> — путь к доске со снятой трубкой и цифрами: полная против лёгкой по кадрам; щелчки по всем кнопкам в обеих страницах
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); font = ImageFont.truetype('arialbd.ttf', 22)
fr = {}; seq = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for page in ('index.html', 'lite.html'):
        for lamp in (1, 0):
            pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1); msgs = []
            pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
            pg.goto(base + page + '?clean=1&lamp=%d' % lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(2500); pg.wait_for_function('!!window.__phonePt(1)', timeout=120000)
            if lamp:
                st = []; pg.evaluate('window.__phTime(0)')
                for c in list(range(1, 17)) + [17, 3, 13, 17, 15, 14, 16]:
                    q = pg.evaluate('window.__phonePt(%d)' % c); pg.mouse.click(q[0], q[1]); pg.evaluate('window.__phTime(%d)' % (1200 if c == 17 else 260)); s = json.loads(pg.evaluate('window.__phoneState()')); st.append((c, s.get('digits'), s.get('last'), s.get('hs')))
                seq[page] = st; pg.mouse.move(5, 5)
                cur = []
                for c in (5, 17):
                    q = pg.evaluate('window.__phonePt(%d)' % c); pg.mouse.move(q[0], q[1]); pg.wait_for_timeout(120); cur.append(pg.evaluate("getComputedStyle(document.querySelector('canvas')).cursor"))
                pg.mouse.move(5, 5); print(page, 'курсор над кнопкой и трубкой:', cur, flush=True)
            pg.evaluate("window.__phone({ hs: 1, digits: '5123', lit: false })"); pg.evaluate('window.__phTime(100)'); pg.evaluate("window.__view('wall')")
            for k in range(7):
                pg.evaluate('window.__phTime(%d)' % (0 if k == 0 else 70)); pg.wait_for_timeout(250 if page == 'lite.html' else 60); f = os.path.join(out, '_t.png'); pg.screenshot(path=f); fr[(page, lamp, k)] = Image.open(f).convert('RGB')
            print(page, lamp, 'сообщения:', [m for m in msgs if 'favicon' not in m][:4], flush=True); pg.close()
    b.close()
os.remove(os.path.join(out, '_t.png'))
print('щелчки одинаковы в обеих страницах:', seq['index.html'] == seq['lite.html'], flush=True)
for a, c in zip(seq['index.html'], seq['lite.html']): print('  ', a, '' if a == c else '≠ ' + str(c), flush=True)
BOX = (1150, 520, 1920, 1080)
for lamp in (1, 0):
    cells = []
    for k in range(7):
        a, c = fr[('index.html', lamp, k)].crop(BOX), fr[('lite.html', lamp, k)].crop(BOX); d = ImageChops.difference(a, c).convert('L'); h = d.histogram()
        print('лампа %d, путь, кадр %d: средняя разница %.2f, точек больше 12 — %.3f %%, наибольшая %d' % (lamp, k, ImageStat.Stat(d).mean[0], 100.0 * sum(h[13:]) / (a.width * a.height), d.getextrema()[1]), flush=True)
        if k < 5:
            for im, t in ((a, '1 — полная · кадр %d' % k), (c, '2 — лёгкая')):
                dr = ImageDraw.Draw(im); dr.rectangle((0, 0, 14 + int(dr.textlength(t, font=font)), 32), fill=(0, 0, 0)); dr.text((7, 4), t, fill=(255, 255, 255), font=font); cells.append(im)
    w, h = cells[0].size; s = Image.new('RGB', (2 * (w + 4), 5 * (h + 4)), (26, 26, 26))
    for i, im in enumerate(cells): s.paste(im, ((i % 2) * (w + 4), (i // 2) * (h + 4)))
    s.save(os.path.join(out, 'path_pairs_%s.jpg' % ('on' if lamp else 'off')), quality=90)
