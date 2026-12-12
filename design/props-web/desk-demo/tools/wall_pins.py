# wall_pins.py <base> <out> <варианты лёгкой через |, напр. "&pink=1.9&thk=0.8|…"> — булавки и нить у доски: полная против лёгкой, день и ночь
import sys, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
import numpy as np
base, out = sys.argv[1], sys.argv[2]; var = sys.argv[3].split('|') if len(sys.argv) > 3 else ['']
os.makedirs(out, exist_ok=True); font = ImageFont.truetype('arialbd.ttf', 18)
Z = {'булавка 1': (745, 232, 805, 282), 'булавка 2': (1113, 288, 1173, 338), 'нить': (900, 262, 1040, 312)}
def red(a, r, n):
    c = np.asarray(a.crop(r), np.float32).reshape(-1, 3); i = np.argsort(-(c[:, 0] - c[:, 1]))[:n]; return [int(v) for v in c[i].mean(axis=0).round()]
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for lamp in (1, 0):
        for name, page, q in ([] if len(sys.argv) > 4 else [('полная', 'index.html', '')]) + [('лёгкая ' + (v or 'как есть'), 'lite.html', v) for v in var]:
            pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
            pg.goto(base + page + '?clean=1&view=wall&lamp=%d%s' % (lamp, q)); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(3000)
            f = os.path.join(out, '_t.png'); pg.screenshot(path=f); im = Image.open(f).convert('RGB'); os.remove(f); res[(lamp, name)] = im; pg.close()
            print(lamp, name, {k: red(im, r, 30 if 'бул' in k else 120) for k, r in Z.items()}, flush=True)
    b.close()
for lamp in (1, 0):
    rows = [(n, im) for (l, n), im in res.items() if l == lamp]; s = Image.new('RGB', (3 * 366, len(rows) * 206), (0, 0, 0)); d = ImageDraw.Draw(s)
    for j, (n, im) in enumerate(rows):
        for i, r in enumerate(Z.values()):
            c = im.crop(r); k = 360 / c.width; c = c.resize((360, min(200, int(c.height * k))), Image.LANCZOS); s.paste(c, (i * 366, j * 206))
        d.rectangle([0, j * 206, 8 + d.textlength(n, font=font), j * 206 + 22], fill=(0, 0, 0)); d.text((4, j * 206 + 1), n, fill=(255, 255, 255), font=font)
    s.save(os.path.join(out, 'wallpins_%s.png' % ('on' if lamp else 'off')))
