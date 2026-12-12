# inbox_lite.py <base> <out_dir> — лоток «Входящие» в лёгкой странице против полной: пары состояний 0…6 писем, день и ночь, числа разницы;
# щелчки настоящей мышью по лотку в обеих страницах (3 → 4 → 5 → 6 → 0 → 1), курсор над лотком; путь к доске с пустым лотком и с шестью письмами.
import sys, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); font = ImageFont.truetype('arialbd.ttf', 22)
BOX = (0, 520, 760, 950)      # лоток в окне 1920×1080
def label(im, t):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 14 + int(d.textlength(t, font=font)), 32), fill=(0, 0, 0)); d.text((7, 4), t, fill=(255, 255, 255), font=font); return im
def strip(fs, name, cols=None):
    cols = cols or len(fs); rows = (len(fs) + cols - 1) // cols; w, h = fs[0].size; s = Image.new('RGB', (cols * (w + 4), rows * (h + 4)), (26, 26, 26))
    for i, f in enumerate(fs): s.paste(f, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    s.save(os.path.join(out, name), quality=90)
shots = {}; paths = {}; T = os.path.join(out, '_t.png')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for page in ('index.html', 'lite.html'):
        for lamp in (1, 0):
            pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1); msgs = []
            pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
            pg.goto(base + page + '?clean=1&lamp=%d' % lamp, timeout=180000); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(2500); pg.wait_for_function('!!window.__inboxPt()', timeout=120000)
            snap = lambda: (pg.screenshot(path=T), Image.open(T).convert('RGB'))[1]
            for n in range(7):
                pg.evaluate('window.__inbox(%d)' % n); pg.wait_for_timeout(500); pg.mouse.move(5, 5); pg.wait_for_timeout(200); shots[(page, lamp, n)] = snap().crop(BOX)
            pg.evaluate('window.__inbox(3)'); pg.wait_for_timeout(300)
            if lamp:
                q = pg.evaluate('window.__inboxPt()'); pg.mouse.move(q[0], q[1]); pg.wait_for_timeout(200); cur = pg.evaluate("getComputedStyle(document.querySelector('canvas')).cursor"); seq = []
                for k in range(5): pg.mouse.click(q[0], q[1]); pg.wait_for_timeout(450); seq.append(pg.evaluate('window.__inbox()'))      # между щелчками пауза длиннее двойного щелчка
                pg.mouse.move(5, 5); print(page, 'щелчки по лотку от трёх писем:', seq, '; курсор над лотком:', cur, flush=True)
                for n in (0, 6):      # путь к доске: пустой лоток и шесть писем
                    pg.evaluate('window.__inbox(%d)' % n); pg.evaluate('window.__phTime(0)'); pg.evaluate("window.__view('wall')"); fr = []
                    for k in range(8): pg.evaluate('window.__phTime(%d)' % (0 if k == 0 else 60)); fr.append(snap())
                    pg.evaluate('window.__phTime(3000)'); pg.evaluate("window.__view('desk')"); pg.evaluate('window.__phTime(3000)'); paths[(page, n)] = fr
            print(page, lamp, 'сообщения:', [m for m in msgs if 'favicon' not in m][:4], flush=True); pg.close()
    b.close()
os.remove(T)
for lamp in (1, 0):
    rows = []
    for n in range(7):
        a, c = shots[('index.html', lamp, n)], shots[('lite.html', lamp, n)]; d = ImageChops.difference(a, c).convert('L'); st = ImageStat.Stat(d); h = d.histogram()
        print('лампа %d, писем %d: средняя разница %.2f из 255, точек больше 12 — %.2f %%, наибольшая %d' % (lamp, n, st.mean[0], 100.0 * sum(h[13:]) / (a.width * a.height), d.getextrema()[1]), flush=True)
        r = Image.new('RGB', (a.width * 2 + 6, a.height), (26, 26, 26)); r.paste(label(a.copy(), '1 — полная · писем %d' % n), (0, 0)); r.paste(label(c.copy(), '2 — лёгкая'), (a.width + 6, 0)); rows.append(r)
    s = Image.new('RGB', (rows[0].width * 2 + 6, (rows[0].height + 6) * 4), (26, 26, 26))
    for i, r in enumerate(rows): s.paste(r, ((i % 2) * (r.width + 6), (i // 2) * (r.height + 6)))
    s.save(os.path.join(out, 'pairs_%s.jpg' % ('on' if lamp else 'off')), quality=90)
    fs = []
    for n in (0, 1, 3, 6):      # крупно: лоток в 2 раза
        for page in ('index.html', 'lite.html'):
            f = shots[(page, lamp, n)].crop((90, 60, 530, 260)); fs.append(label(f.resize((f.width * 2, f.height * 2), Image.LANCZOS), ('1 — полная · ' if page == 'index.html' else '2 — лёгкая · ') + 'писем %d' % n))
    strip(fs, 'zoom_%s.jpg' % ('on' if lamp else 'off'), 2)
for n in (0, 6):
    fs = []
    for page in ('index.html', 'lite.html'):
        for k, f in enumerate(paths[(page, n)]): fs.append(label(f.resize((640, 360), Image.LANCZOS), ('1 — полная' if page == 'index.html' else '2 — лёгкая') + ' · писем %d' % n if k == 0 else str(k)))
    strip(fs, 'path_%d.jpg' % n, 8)
    for k, (a, c) in enumerate(zip(paths[('index.html', n)], paths[('lite.html', n)])):
        d = ImageChops.difference(a, c).convert('L'); h = d.histogram(); print('путь, писем %d, кадр %d: средняя разница %.2f, точек больше 12 — %.2f %%' % (n, k, ImageStat.Stat(d).mean[0], 100.0 * sum(h[13:]) / (a.width * a.height)), flush=True)
