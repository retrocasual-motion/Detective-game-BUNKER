# fly_lite.py — подлёт камеры к телефону: полная страница против лёгкой по кадрам (правило «движение — проверять по кадрам»).
# Запуск: python tools/fly_lite.py <base_url> <out_dir> [WxH=1920x1080] [шаг, мс=50]
# Часы обеих страниц идут шагами (window.__phTime). Серии: up — от стола к телефону, dn — обратно; у телефона — состояния (лампа вызова, трубка, кнопка, цифры), щелчки по всем кнопкам.
# Печатает позу камеры и разницу кадров полной и лёгкой; складывает листы пар (слева полная, справа лёгкая).
import sys, os, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat
base, out = sys.argv[1], sys.argv[2]; W, H = (int(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080').split('x')); STEP = int(sys.argv[4]) if len(sys.argv) > 4 else 50
os.makedirs(out, exist_ok=True); font = ImageFont.truetype('arialbd.ttf', 26); fr = {}; cams = {}; seq = {}; N = 800 // STEP      # ход к телефону — 800 мс (автор 10.12)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for page in ('index.html', 'lite.html'):
        for lamp in (1, 0):
            pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []; lite = page == 'lite.html'
            pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
            pg.goto(base + page + '?clean=1&lamp=%d' % lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(2500)
            if lite: pg.wait_for_function("!document.getElementById('bPhone').hidden", timeout=180000)
            def snap(tag):
                pg.wait_for_timeout(250 if lite else 80); f = os.path.join(out, '_t.png'); pg.screenshot(path=f); fr[(page, lamp, tag)] = Image.open(f).convert('RGB')
            pg.evaluate('window.__phTime(0)'); snap('desk0'); pg.evaluate('window.__phoneView(true)')
            for k in range(1, N + 1): pg.evaluate('window.__phTime(%d)' % STEP); cams[(page, lamp, 'up%02d' % k)] = pg.evaluate('window.__cam()'); snap('up%02d' % k)
            pg.evaluate('window.__phTime(%d)' % STEP); snap('end')
            if lamp:
                st = []
                for c in list(range(1, 16)) + [17, 3, 13, 17, 15, 14, 15]:
                    q = pg.evaluate('window.__phonePt(%d)' % c); pg.mouse.click(q[0], q[1]); pg.evaluate('window.__phTime(%d)' % (1200 if c == 17 else 260)); s = json.loads(pg.evaluate('window.__phoneState()')); st.append((c, s.get('digits'), s.get('last'), s.get('hs')))
                seq[page] = st; pg.mouse.move(5, 5)
            for tag, o in (('ring', "{ hs: 0, digits: '', lit: true }"), ('up_digits', "{ hs: 1, digits: '5123', lit: false }"), ('half', "{ hs: 0.5, digits: '', lit: false }"), ('key5', "{ hs: 0, key: 5, digits: '5', lit: false }")):
                pg.evaluate('window.__phone(%s)' % o); pg.evaluate('window.__phTime(40)'); snap(tag)
            pg.evaluate("window.__phone({ hs: 1, digits: '5123', lit: false })"); pg.evaluate('window.__phTime(40)'); pg.evaluate('window.__phoneView(false)')
            for k in range(1, N + 1): pg.evaluate('window.__phTime(%d)' % STEP); snap('dn%02d' % k)
            pg.evaluate("window.__phone({ hs: 0, digits: '', lit: false })"); pg.evaluate('window.__phTime(%d)' % STEP); snap('desk1')
            print(page, lamp, 'сообщения:', [m for m in msgs if 'favicon' not in m][:4], flush=True); pg.close()
    b.close()
os.remove(os.path.join(out, '_t.png'))
print('щелчки у телефона одинаковы в обеих страницах:', seq.get('index.html') == seq.get('lite.html'), flush=True)
for a, c in zip(seq.get('index.html', []), seq.get('lite.html', [])):
    if a != c: print('  ', a, '≠', c, flush=True)
tags = ['desk0'] + ['up%02d' % k for k in range(1, N + 1)] + ['end', 'ring', 'up_digits', 'half', 'key5'] + ['dn%02d' % k for k in range(1, N + 1)] + ['desk1']
for lamp in (1, 0):
    for t in tags:
        a, c = fr[('index.html', lamp, t)], fr[('lite.html', lamp, t)]; d = ImageChops.difference(a, c).convert('L'); h = d.histogram()
        print('лампа %d, %-9s: средняя разница %.2f, точек больше 12 — %.3f %%, больше 40 — %.3f %%, наибольшая %d' % (lamp, t, ImageStat.Stat(d).mean[0], 100.0 * sum(h[13:]) / (W * H), 100.0 * sum(h[41:]) / (W * H), d.getextrema()[1]), flush=True)
    d = ImageChops.difference(fr[('lite.html', lamp, 'desk0')], fr[('lite.html', lamp, 'desk1')]).convert('L'); print('лампа %d, лёгкая: стол до и после — наибольшая разница %d' % (lamp, d.getextrema()[1]), flush=True)
    for name, sel in (('up', ['up%02d' % k for k in range(1, N + 1, max(1, N // 6))] + ['end']), ('states', ['end', 'ring', 'up_digits', 'half', 'key5']), ('dn', ['dn%02d' % k for k in range(1, N + 1, max(1, N // 6))] + ['desk1'])):
        w, h = W // 2, H // 2; s = Image.new('RGB', (2 * (w + 4), len(sel) * (h + 4)), (26, 26, 26))
        for r, t in enumerate(sel):
            for cix, (pgn, lab) in enumerate((('index.html', '1 — полная · %s' % t), ('lite.html', '2 — лёгкая'))):
                im = fr[(pgn, lamp, t)].resize((w, h), Image.LANCZOS); dr = ImageDraw.Draw(im); dr.rectangle((0, 0, 14 + int(dr.textlength(lab, font=font)), 38), fill=(0, 0, 0)); dr.text((7, 4), lab, fill=(255, 255, 255), font=font); s.paste(im, (cix * (w + 4), r * (h + 4)))
        s.save(os.path.join(out, 'fly_%s_%d.jpg' % (name, lamp)), quality=88)
    for t in ('up03', 'up06', 'up09', 'end', 'up_digits', 'dn06'):
        if ('lite.html', lamp, t) in fr: fr[('lite.html', lamp, t)].save(os.path.join(out, 'lite_%s_%d.png' % (t, lamp))); fr[('index.html', lamp, t)].save(os.path.join(out, 'full_%s_%d.png' % (t, lamp)))
print('позы совпадают:', all(abs(cams[('index.html', l, t)]['p'][i] - cams[('lite.html', l, t)]['p'][i]) < 2e-3 for (pgn, l, t) in cams if pgn == 'index.html' for i in range(3)) and all(abs(cams[('index.html', l, t)][k] - cams[('lite.html', l, t)][k]) < 0.05 for (pgn, l, t) in cams if pgn == 'index.html' for k in ('pitch', 'yaw')))
print('FLYCHK DONE')
