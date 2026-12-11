# lite_under_gif.py <base> <out_dir> <метка:лампа:время хода мс>[,…] — гифки вида «Под стол» из лёгкой страницы (время страницы ведётся вручную, 20 кадров в секунду)
# На каждую метку две гифки: <метка> — под стол и короб в руки; <метка>p — «Положить», затем взгляд под стол на пустой открытый короб. И ленты кадров для проверки.
import sys, io, os
import numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
base, out, jobs = sys.argv[1], sys.argv[2], sys.argv[3]
FPS, DT = 20, 50; font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 30); os.makedirs(out, exist_ok=True)
def save(fr, tag):
    for im in fr:
        d = ImageDraw.Draw(im); d.rectangle([0, 0, 58, 44], fill=(0, 0, 0)); d.text((10, 5), tag, font=font, fill=(255, 255, 255))
    # палитра — по четырём кадрам хода, иначе цвета, которых нет в одном кадре, сереют
    mos = Image.new('RGB', (1600, 900)); [mos.paste(fr[int((len(fr) - 1) * q)], ((i % 2) * 800, (i // 2) * 450)) for i, q in enumerate((0.05, 0.35, 0.6, 0.85))]; pal = mos.quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); g = [x.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for x in fr]
    g[0].save('%s/lite_under_%s.gif' % (out, tag), save_all=True, append_images=g[1:], duration=DT, loop=0)
    sel = [fr[i] for i in np.linspace(0, len(fr) - 1, min(36, len(fr))).astype(int)]; sh = Image.new('RGB', (6 * 400, ((len(sel) + 5) // 6) * 225)); [sh.paste(x.resize((400, 225)), ((i % 6) * 400, (i // 6) * 225)) for i, x in enumerate(sel)]; sh.save('%s/lite_strip_%s.jpg' % (out, tag), quality=85)
    print(tag, len(fr), 'frames', os.path.getsize('%s/lite_under_%s.gif' % (out, tag)) // 1024, 'KB')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for job in jobs.split(','):
        tag, lamp, ms = job.split(':'); ms = int(ms); msgs = []; pg = b.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1)
        pg.on('pageerror', lambda e: msgs.append('ERR ' + str(e)[:300])); pg.on('console', lambda m: msgs.append(m.text[:200]) if m.type == 'error' else None)
        pg.goto(base + 'lite.html?clean=1&lamp=%s&unms=%d' % (lamp, ms)); pg.wait_for_function('window.__ready === true', timeout=120000); pg.wait_for_timeout(4000); pg.evaluate('window.__phTime(0)'); fr = []
        def run(sec):
            for i in range(max(1, round(sec * FPS))): pg.evaluate('window.__phTime(%d)' % DT); pg.wait_for_timeout(25); fr.append(Image.open(io.BytesIO(pg.screenshot())).convert('RGB').resize((800, 450), Image.LANCZOS))
        run(0.6); pg.keyboard.press('ArrowDown'); run(ms / 1000 + 0.05); run(0.9)
        x, y = pg.evaluate('window.__unPt("seized")'); pg.mouse.click(x, y); run(0.3 + ms / 1000 + 0.1); run(0.4)
        pg.mouse.move(700, 450); pg.mouse.down()
        for i in range(1, 13): pg.mouse.move(700 + 12 * i, 450 - 3 * i); run(0.05)
        for i in range(11, -7, -1): pg.mouse.move(700 + 12 * i, 450 - 3 * i); run(0.05)
        pg.mouse.up(); run(0.6); save(fr, tag); fr = []
        run(0.5); pg.keyboard.press('Escape'); run(0.5); run(0.5); pg.evaluate('window.__unState({empty: true})'); pg.keyboard.press('ArrowDown'); run(ms / 1000 + 0.05); run(1.5); pg.keyboard.press('ArrowUp'); run(ms / 1000 + 0.05); run(0.5); save(fr, tag + 'p')
        print(tag, 'msgs', msgs[:5]); pg.close()
    b.close()
