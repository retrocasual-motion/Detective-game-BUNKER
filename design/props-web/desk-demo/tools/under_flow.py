# under_flow.py — проба «под столом» настоящей камерой: кадр комнаты (полная страница демо, свободная точка глаза window.__eye) + набор under.js с коробами.
# Камера идёт из вида «Стол» (глаз 1,24 / 1,17, наклон −11°) в вид «Под стол» (глаз 0,95 / 1,25, наклон −34°): следователь нагибается. Угол зрения один.
# python under_flow.py <base_url> <out_dir> stills | take:<метка>:<лампа>:<время хода>[,…] | put:<метка>:<лампа>:<время хода>[,…]
import sys, io, os, base64, math
import numpy as np
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
base, out, jobs = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else 'stills')
W, H, FPS, TA, TP = 1600, 900, 20, 0.3, 0.45
CD, CU = (1.24, 1.17, -11.0), (0.95, 1.25, -34.0)
os.makedirs(out, exist_ok=True)
png = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1])))
ease = lambda t: (1 - math.cos(math.pi * min(1, max(0, t)))) / 2
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); msgs = []; rooms = {}; rc = {}
    def room(lamp, c):
        k = (lamp, round(c, 4))
        if k in rc: return rc[k]
        if lamp not in rooms:
            pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); pg.on('pageerror', lambda e: msgs.append('room ' + str(e)[:300]))
            pg.goto(base + 'index.html?clean=1&view=desk&lamp=%d' % lamp); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(5000); rooms[lamp] = pg
        pg = rooms[lamp]; y, z, pt = [CD[i] + (CU[i] - CD[i]) * c for i in range(3)]; pg.evaluate('window.__eye(%s,%s,%s)' % (y, z, pt)); pg.wait_for_timeout(120)
        rc[k] = Image.open(io.BytesIO(pg.screenshot())).convert('RGBA'); return rc[k]
    st = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); st.on('pageerror', lambda e: msgs.append(str(e)[:300])); st.on('console', lambda m: msgs.append(m.text[:200]) if m.type in ('error', 'warning') else None)
    st.goto(base + 'under_probe.html?' + (sys.argv[4] if len(sys.argv) > 4 else '')); st.wait_for_function('window.__ready === true', timeout=120000); st.wait_for_timeout(1500); print('clear', str(st.evaluate('window.__clear()'))[:120])
    def shot(lamp, c=0, a=0, u=0, put=0, spin=0, empty=0):
        s = png(st.evaluate('window.__frame({lamp:%d,c:%s,a:%s,u:%s,put:%s,spin:%s,empty:%d})' % (lamp, c, a, u, put, spin, empty))); r = room(lamp, c).copy(); r.alpha_composite(s); return r.convert('RGB')
    if jobs == 'stills':
        for lamp in (1, 0):
            shot(lamp, 1).save('%s/still_under_%d.png' % (out, lamp)); shot(lamp, 0, 1, 1).save('%s/still_hand_%d.png' % (out, lamp)); shot(lamp, 1, 1).save('%s/still_near_%d.png' % (out, lamp)); shot(lamp, 1, empty=1).save('%s/still_empty_%d.png' % (out, lamp))
            for i, e in enumerate((0.25, 0.5, 0.75)): shot(lamp, 1 - e, 1, e).save('%s/still_mid%d_%d.png' % (out, i, lamp))
            for i, e in enumerate((0.3, 0.6, 0.9)): shot(lamp, 0, put=e).save('%s/still_put%d_%d.png' % (out, i, lamp))
        print(msgs); b.close(); sys.exit()
    font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 30)
    for job in jobs.split(','):
        kind, tag, lamp, D = job.split(':'); lamp, D = int(lamp), float(D); n = max(2, round(D * FPS)); na = max(2, round(TA * FPS)); npt = max(2, round(TP * FPS)); K = lambda **k: tuple(sorted(k.items()))
        if kind == 'take':
            seq = [K()] * int(0.8 * FPS) + [K(c=ease(i / n)) for i in range(1, n + 1)] + [K(c=1)] * int(1.0 * FPS) + [K(c=1, a=ease(i / na)) for i in range(1, na + 1)]
            seq += [K(c=1 - ease(i / n), a=1, u=ease(i / n)) for i in range(1, n + 1)] + [K(a=1, u=1)] * int(0.5 * FPS) + [K(a=1, u=1, spin=0.55 * math.sin(2 * math.pi * i / 36)) for i in range(1, 37)] + [K(a=1, u=1)] * int(0.6 * FPS)
        else:
            seq = [K(a=1, u=1)] * int(0.7 * FPS) + [K(put=ease(i / npt)) for i in range(1, npt + 1)] + [K(empty=1)] * int(0.6 * FPS) + [K(c=ease(i / n), empty=1) for i in range(1, n + 1)] + [K(c=1, empty=1)] * int(1.6 * FPS)
            seq += [K(c=1 - ease(i / n), empty=1) for i in range(1, n + 1)] + [K(empty=1)] * int(0.5 * FPS)
        cache = {}; fr = []
        for q in seq:
            if q not in cache:
                im = shot(lamp, **dict(q)).resize((800, 450), Image.LANCZOS); d = ImageDraw.Draw(im); d.rectangle([0, 0, 44, 44], fill=(0, 0, 0)); d.text((13, 5), tag, font=font, fill=(255, 255, 255)); cache[q] = im
            fr.append(cache[q])
        pal = fr[len(fr) // 3].quantize(200, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        g = [x.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for x in fr]; g[0].save('%s/under_v2_%s.gif' % (out, tag), save_all=True, append_images=g[1:], duration=int(1000 / FPS), loop=0)
        uq = []; [uq.append(x) for x in fr if not uq or uq[-1] is not x]      # лента для проверки: только кадры, где что-то меняется
        sel = [uq[i] for i in np.linspace(0, len(uq) - 1, min(30, len(uq))).astype(int)]; sh = Image.new('RGB', (6 * 400, ((len(sel) + 5) // 6) * 225)); [sh.paste(x.resize((400, 225)), ((i % 6) * 400, (i // 6) * 225)) for i, x in enumerate(sel)]; sh.save('%s/strip_v2_%s.jpg' % (out, tag), quality=85)
        print(kind, tag, len(fr), 'frames,', len(uq), 'unique', os.path.getsize('%s/under_v2_%s.gif' % (out, tag)) // 1024, 'KB')
    print(msgs); b.close()
