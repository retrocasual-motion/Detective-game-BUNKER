# phone_lite.py <base> <out_dir> — телефон в лёгкой странице против полной: пары состояний (трубка, кнопки, цифры, лампа вызова, вместе с выдвинутым лотком),
# день и ночь, числа разницы; движение по кадрам настоящей мышью (подъём трубки, нажатие кнопки, набор, трубка на рычаг) в обеих страницах; путь к доске со снятой трубкой.
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat
base, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); font = ImageFont.truetype('arialbd.ttf', 22)
BOX = (1380, 540, 1920, 950)      # телефон и дисковод в окне 1920×1080
RESET = "window.__drive({ out: 0, disc: false, led: false }); window.__phone({ hs: 0, digits: '', lit: false });"
STATES = (('трубка снята', "window.__phone({ hs: 1 })"), ('трубка на полпути', "window.__phone({ hs: 0.5 })"), ('снята, цифры, кнопка 5', "window.__phone({ hs: 1, digits: '0123456789*#', key: 5 })"),
          ('кнопка «сброс»', "window.__phone({ hs: 0, key: 14 })"), ('лампа вызова, кнопка 3', "window.__phone({ key: 3, lit: true })"), ('лоток с диском, трубка снята', "window.__drive({ out: 1, disc: true, led: false }); window.__phone({ hs: 1, digits: '555' })"))
def label(im, t):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 14 + int(d.textlength(t, font=font)), 32), fill=(0, 0, 0)); d.text((7, 4), t, fill=(255, 255, 255), font=font); return im
def strip(fs, name, cols=None):
    cols = cols or len(fs); rows = (len(fs) + cols - 1) // cols; w, h = fs[0].size; s = Image.new('RGB', (cols * (w + 4), rows * (h + 4)), (26, 26, 26))
    for i, f in enumerate(fs): s.paste(f, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    s.save(os.path.join(out, name), quality=90)
shots = {}; moves = {}; pts = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for page in ('index.html', 'lite.html'):
        for lamp in (1, 0):
            pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1); msgs = []
            pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
            pg.goto(base + page + '?clean=1&lamp=%d' % lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(2500)
            for name, js in STATES:
                pg.evaluate(RESET); pg.evaluate(js); pg.wait_for_timeout(900); pg.mouse.move(5, 5); pg.wait_for_timeout(300)
                f = os.path.join(out, '_t.png'); pg.screenshot(path=f); shots[(page, lamp, name)] = Image.open(f).convert('RGB').crop(BOX)
            pg.evaluate(RESET); pg.wait_for_timeout(400)
            if lamp:      # движение по кадрам: настоящая мышь, часы страницы идут шагами
                snap = lambda box=BOX: (pg.screenshot(path=os.path.join(out, '_t.png')), Image.open(os.path.join(out, '_t.png')).convert('RGB').crop(box))[1]
                tap = lambda c: (lambda q: pg.mouse.click(q[0], q[1]))(pg.evaluate('window.__phonePt(%d)' % c)); log = []
                pg.evaluate('window.__phTime(0)'); tap(17); up = [snap()]
                for k in range(13): pg.evaluate('window.__phTime(30)'); up.append(snap())
                pg.evaluate('window.__phTime(1500)'); pg.mouse.move(5, 5); log.append(('трубка снята', json.loads(pg.evaluate('window.__phoneState()'))))
                tap(5); pg.mouse.move(5, 5); key = [snap()]
                for ms in (40, 40, 60, 60, 60): pg.evaluate('window.__phTime(%d)' % ms); key.append(snap())
                for c in (1, 2, 3): tap(c); pg.evaluate('window.__phTime(260)')
                log.append(('набрано 5, 1, 2, 3', json.loads(pg.evaluate('window.__phoneState()')))); tap(13); pg.evaluate('window.__phTime(260)'); log.append(('стёрли знак', json.loads(pg.evaluate('window.__phoneState()'))))
                tap(17); dn = [snap()]
                for k in range(13): pg.evaluate('window.__phTime(30)'); dn.append(snap())
                pg.evaluate('window.__phTime(1500)'); log.append(('трубка на рычаге', json.loads(pg.evaluate('window.__phoneState()')))); tap(15); pg.evaluate('window.__phTime(260)'); log.append(('повтор', json.loads(pg.evaluate('window.__phoneState()'))))
                moves[page] = (up, key, dn); pts[page] = pg.evaluate('window.__phonePt(5)')
                for t, s in log: print('  ', page, t, {k: s.get(k) for k in ('digits', 'last', 'hs')}, flush=True)
                if page == 'lite.html':      # путь к доске со снятой трубкой и цифрами
                    pg.evaluate("window.__phone({ hs: 1, digits: '5123' })"); pg.evaluate('window.__phTime(100)'); pg.evaluate("window.__view('wall')"); pa = []
                    for k in range(8): pg.evaluate('window.__phTime(%d)' % (0 if k == 0 else 60)); pg.screenshot(path=os.path.join(out, '_t.png')); pa.append(Image.open(os.path.join(out, '_t.png')).convert('RGB').resize((960, 540), Image.LANCZOS))
                    strip(pa, 'path_up.jpg', 4)
            print(page, lamp, 'сообщения:', [m for m in msgs if 'favicon' not in m][:4], flush=True); pg.close()
    b.close()
os.remove(os.path.join(out, '_t.png'))
for lamp in (1, 0):
    rows = []
    for name, js in STATES:
        a, c = shots[('index.html', lamp, name)], shots[('lite.html', lamp, name)]; d = ImageChops.difference(a, c).convert('L'); st = ImageStat.Stat(d); h = d.histogram()
        print('лампа %d, %s: средняя разница %.2f из 255, точек больше 12 — %.2f %%, наибольшая %d' % (lamp, name, st.mean[0], 100.0 * sum(h[13:]) / (a.width * a.height), d.getextrema()[1]), flush=True)
        r = Image.new('RGB', (a.width * 2 + 6, a.height), (26, 26, 26)); r.paste(label(a.copy(), '1 — полная · ' + name), (0, 0)); r.paste(label(c.copy(), '2 — лёгкая'), (a.width + 6, 0)); rows.append(r)
    s = Image.new('RGB', (rows[0].width * 2 + 6, (rows[0].height + 6) * 3), (26, 26, 26))
    for i, r in enumerate(rows): s.paste(r, ((i % 2) * (r.width + 6), (i // 2) * (r.height + 6)))
    s.save(os.path.join(out, 'pairs_%s.jpg' % ('on' if lamp else 'off')), quality=90)
for i, nm in enumerate(('lift', 'key', 'down')):
    fs = []
    for page in ('index.html', 'lite.html'):
        for k, f in enumerate(moves[page][i]): fs.append(label(f.crop((120, 0, 540, 410)).copy(), ('1 — полная' if page == 'index.html' else '2 — лёгкая') if k == 0 else str(k)))
    strip(fs, 'move_%s.jpg' % nm, len(moves['index.html'][i]))
    for k, (a, c) in enumerate(zip(moves['index.html'][i], moves['lite.html'][i])):      # тот же шаг времени в двух страницах
        d = ImageChops.difference(a, c).convert('L'); h = d.histogram()
        print('движение %s, кадр %d: средняя разница %.2f, точек больше 12 — %.3f %%, наибольшая %d' % (nm, k, ImageStat.Stat(d).mean[0], 100.0 * sum(h[13:]) / (a.width * a.height), d.getextrema()[1]), flush=True)
px, py = pts['index.html'][0] - BOX[0], pts['index.html'][1] - BOX[1]      # крупно: кнопка 5 с экранчиком (в 4 раза) и трубка (в 2 раза)
zk = (int(px - 100), int(py - 95), int(px + 100), int(py + 55)); zh = (150, 70, 400, 350)
for nm, i, box, z, pick in (('key', 1, zk, 4, range(6)), ('lift', 0, zh, 2, (0, 2, 4, 6, 8, 10, 13)), ('down', 2, zh, 2, (0, 2, 4, 6, 8, 10, 13))):
    fs = []
    for page in ('index.html', 'lite.html'):
        for n, k in enumerate(pick):
            f = moves[page][i][k].crop(box); f = f.resize((f.width * z, f.height * z), Image.LANCZOS); fs.append(label(f, ('1 — полная' if page == 'index.html' else '2 — лёгкая') if n == 0 else 'кадр %d' % k))
    strip(fs, 'zoom_%s.jpg' % nm, len(pick))
for lamp in (1, 0):      # крупно: экранчик с цифрами и утопленная кнопка
    fs = []
    for name in ('снята, цифры, кнопка 5', 'лампа вызова, кнопка 3', 'лоток с диском, трубка снята'):
        for page in ('index.html', 'lite.html'):
            f = shots[(page, lamp, name)].crop((230, 110, 540, 330)); fs.append(label(f.resize((f.width * 3, f.height * 3), Image.LANCZOS), ('1 — полная · ' if page == 'index.html' else '2 — лёгкая · ') + name))
    strip(fs, 'zoom_pairs_%s.jpg' % ('on' if lamp else 'off'), 2)
