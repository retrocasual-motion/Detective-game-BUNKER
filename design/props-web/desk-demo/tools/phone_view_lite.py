# phone_view_lite.py — проверка крупного вида телефона в лёгкой странице (вариант T-C: приближение без смены ракурса)
# Запуск: python tools/phone_view_lite.py <base_url> <папка для кадров> [WxH окна, 1920x1080]
# 1. Вид «К телефону» в каждом состоянии (покой; трубка снята, цифры, утоплена «5»; лампа вызова и утоплена «3»; лоток выдвинут с диском) — с подробным участком
#    и без него (window.__phoneHi(false)): уменьшенные вчетверо кадры должны совпасть (участок лежит на месте и в том же состоянии), а резкость — вырасти.
# 2. Щелчки мышью в крупном виде: кнопки и трубка отвечают так же, как у стола.
# 3. Движение по кадрам в крупном виде: подъём трубки, нажатие кнопки, сам подлёт (кадр приближается, ракурс не меняется).
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
base, out = sys.argv[1], sys.argv[2]; W, H = (int(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080').split('x')); os.makedirs(out, exist_ok=True); T = os.path.join(out, '_t.png')
font = ImageFont.truetype('arialbd.ttf', 26)
def label(im, t):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 16 + int(d.textlength(t, font=font)), 38), fill=(0, 0, 0)); d.text((8, 4), t, fill=(255, 255, 255), font=font); return im
def strip(fs, name, cols):
    w, h = fs[0].size; rows = (len(fs) + cols - 1) // cols; o = Image.new('RGB', (cols * w + (cols - 1) * 4, rows * h + (rows - 1) * 4), (26, 26, 26))
    for i, f in enumerate(fs): o.paste(f, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    o.save(os.path.join(out, name), quality=90)
sharp = lambda im: float(np.asarray(im.convert('L').filter(ImageFilter.FIND_EDGES), np.float32)[4:-4, 4:-4].std())
STATES = (('покой', "window.__phone({ hs: 0, digits: '', lit: false }); window.__drive({ out: 0, disc: false, led: false })"),
          ('трубка снята, цифры, кнопка 5', "window.__phone({ hs: 1, digits: '5123', key: 5 })"),
          ('лампа вызова, кнопка 3', "window.__phone({ hs: 0, digits: '', lit: true, key: 3 })"),
          ('лоток с диском, трубка снята', "window.__phone({ hs: 1, digits: '', lit: false }); window.__drive({ out: 1, disc: true, led: true })"))
RESET = "window.__phone({ hs: 0, digits: '', lit: false }); window.__drive({ out: 0, disc: false, led: false })"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in (1, 0):
        nm = 'on' if lamp else 'off'; pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []
        pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
        pg.goto(base + 'lite.html?clean=1&lamp=%d' % lamp, timeout=180000); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_function('!!window.__phonePt(1)', timeout=120000); pg.wait_for_timeout(1500)
        def snap(box=None):
            pg.screenshot(path=T); im = Image.open(T).convert('RGB'); return im.crop(box) if box else im
        home = snap(); z = pg.evaluate('window.__phoneView(true, true)'); pg.wait_for_function('window.__phoneHi().st === 2', timeout=120000); pg.wait_for_timeout(600); hi = pg.evaluate('window.__phoneHi()')
        if lamp: print('вид «К телефону»: приближение %.2f, сдвиг %.2f, %.2f; точек холста на точку кадра %.2f; участок %s' % (z[0], z[1], z[2], hi['z'], hi), flush=True)
        pairs = []
        for name, js in STATES:
            pg.evaluate(RESET); pg.evaluate(js); pg.evaluate('window.__phoneHi(true)'); pg.wait_for_timeout(500); pg.mouse.move(5, 5); pg.wait_for_timeout(200); a = snap()
            pg.evaluate('window.__phoneHi(false)'); pg.wait_for_timeout(300); c = snap(); pg.evaluate('window.__phoneHi(true)')
            sa, sc = a.resize((W // 4, H // 4), Image.LANCZOS), c.resize((W // 4, H // 4), Image.LANCZOS); d = np.abs(np.asarray(sa, np.int16) - np.asarray(sc, np.int16)).max(axis=2)
            print('лампа %d, %s: уменьшенные кадры — средняя разница %.2f из 255, точек больше 12 — %.2f %%, наибольшая %d; резкость %.1f → %.1f' % (lamp, name, d.mean(), 100 * (d > 12).mean(), d.max(), sharp(c), sharp(a)), flush=True)
            pairs += [label(c.copy(), '1 — кадр стола · ' + name), label(a.copy(), '2 — крупный вид · ' + name)]
            if name == STATES[1][0]: a.save(os.path.join(out, 'view_%s.jpg' % nm), quality=93); c.save(os.path.join(out, 'view_%s_low.jpg' % nm), quality=93)
        strip([q.resize((W // 2, H // 2), Image.LANCZOS) for q in pairs], 'pairs_%s.jpg' % nm, 2)
        # щелчки мышью в крупном виде
        pg.evaluate(RESET); pg.wait_for_timeout(300); log = []
        def tap(c):
            q = pg.evaluate('window.__phonePt(%d)' % c); pg.mouse.click(q[0], q[1]); pg.wait_for_timeout(420); s = json.loads(pg.evaluate('window.__phoneState()')); log.append((c, s['digits'], s['last'], s['hs']))
        for c in [17, 5, 1, 2, 3, 13, 17, 15, 14]: tap(c)
        pg.mouse.move(5, 5); print('лампа %d, щелчки в крупном виде:' % lamp, log, flush=True)
        # движение по кадрам: трубка, кнопка
        box = (W // 6, 0, W - W // 6, H); pg.evaluate(RESET); pg.wait_for_timeout(300); pg.evaluate('window.__phTime(0)')
        q = pg.evaluate('window.__phonePt(17)'); pg.mouse.click(q[0], q[1]); pg.mouse.move(5, 5); fs = [snap(box)]
        for k in range(11): pg.evaluate('window.__phTime(30)'); fs.append(snap(box))
        pg.evaluate('window.__phTime(1500)'); strip([label(f.resize((f.width // 3, f.height // 3), Image.LANCZOS), '%d мс' % (i * 30)) for i, f in enumerate(fs)], 'lift_%s.jpg' % nm, 4)
        q = pg.evaluate('window.__phonePt(8)'); pg.mouse.click(q[0], q[1]); pg.mouse.move(5, 5); kb = (int(q[0]) - 260, int(q[1]) - 190, int(q[0]) + 260, int(q[1]) + 190); fs = [snap(kb)]
        for ms in (20, 20, 20, 20, 40, 40, 40, 30, 30): pg.evaluate('window.__phTime(%d)' % ms); fs.append(snap(kb))
        strip([label(f, '%d мс' % t) for f, t in zip(fs, (0, 20, 40, 60, 80, 120, 160, 200, 230, 260))], 'key_%s.jpg' % nm, 5); pg.evaluate('window.__phTime(1500)')
        # подлёт: от стола к телефону и обратно
        pg.evaluate(RESET); pg.evaluate('window.__phoneView(false, true)'); pg.wait_for_timeout(400); pg.evaluate('window.__phTime(0)'); pg.evaluate('window.__phoneView(true, false)'); fs = [snap()]
        for k in range(9): pg.evaluate('window.__phTime(50)'); fs.append(snap())
        pg.evaluate('window.__phTime(600)'); fs.append(snap()); strip([label(f.resize((W // 3, H // 3), Image.LANCZOS), '%d мс' % (i * 50)) for i, f in enumerate(fs)], 'fly_%s.jpg' % nm, 4)
        pg.evaluate('window.__phoneView(false, true)'); pg.wait_for_timeout(500); back = snap(); d = np.abs(np.asarray(back, np.int16) - np.asarray(home, np.int16)).max(axis=2)
        print('лампа %d, стол до и после крупного вида: наибольшая разница %d, точек больше 10 — %d' % (lamp, d.max(), int((d > 10).sum())), flush=True)
        print('лампа %d сообщения:' % lamp, [m for m in msgs if 'favicon' not in m][:6], flush=True); pg.close()
    b.close()
os.remove(T)
