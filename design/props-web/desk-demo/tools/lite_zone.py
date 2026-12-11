# lite_zone.py <base> <out_dir> <метка=unl>[ <метка=unl>…] — кадры вида «Под стол» при лампе и без для наборов поправок света и замер участков против референса
import sys, subprocess
from playwright.sync_api import sync_playwright
base, out = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for a in sys.argv[3:]:
        tag, _, unl = a.partition('=')
        for lamp in (1, 0):
            pg = b.new_page(viewport={'width': 1600, 'height': 900}, device_scale_factor=1); pg.goto(base + 'lite.html?clean=1&lamp=%d&view=under&unl=%s' % (lamp, unl)); pg.wait_for_function('window.__ready === true', timeout=120000); pg.wait_for_timeout(3500); pg.screenshot(path='%s/z_%s_%d.png' % (out, tag, lamp)); pg.close()
    b.close()
for a in sys.argv[3:]:
    tag = a.partition('=')[0]; print('=====', a); sys.stdout.flush(); subprocess.run([sys.executable, '-E', '-P', '-X', 'utf8', 'under_zones.py', '%s/z_%s_1.png' % (out, tag), '%s/z_%s_0.png' % (out, tag)])
