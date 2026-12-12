# подъём листа в руки на настоящих часах: каждый кадр страницы (уменьшенный) — в одну полосу. python raf_rec.py <base> <папка> <имя> <параметры> <лист>
import sys, os, base64
from playwright.sync_api import sync_playwright
base, out, tag, q, sid = sys.argv[1:6]; os.makedirs(out, exist_ok=True)
HOOK = """() => { const c = document.querySelector('canvas'), o = window.requestAnimationFrame.bind(window); window.__rec = []; window.__recOn = false;
  window.requestAnimationFrame = (f) => o((t) => { f(t); if (window.__recOn && window.__rec.length < 140) { const k = document.createElement('canvas'); k.width = 384; k.height = 216; k.getContext('2d').drawImage(c, 0, 0, 384, 216); window.__rec.push([t, k]); } }); return c.width + 'x' + c.height; }"""
SHEET = """() => { const R = window.__rec, n = R.length, cols = 10, rows = Math.ceil(n / cols), k = document.createElement('canvas'); k.width = cols * 384; k.height = rows * 216; const x = k.getContext('2d'); const lum = [];
  R.forEach((r, i) => { x.drawImage(r[1], (i % cols) * 384, Math.floor(i / cols) * 216); const d = r[1].getContext('2d').getImageData(96, 54, 192, 130).data; let s = 0; for (let j = 0; j < d.length; j += 4) s += 0.299 * d[j] + 0.587 * d[j + 1] + 0.114 * d[j + 2]; lum.push([Math.round(r[0] - R[0][0]), Math.round(s / (d.length / 4))]); });
  return [k.toDataURL('image/jpeg', 0.85), lum]; }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto(base + 'lite.html?clean=1&' + q); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(2000); print(pg.evaluate(HOOK))
    for nm, act in (('up', "window.__sheetHold('%s')" % sid), ('dn', 'window.__inDrop()')):
        pg.evaluate('() => { window.__rec = []; window.__recOn = true; %s; }' % act); pg.wait_for_timeout(1600); pg.evaluate('() => { window.__recOn = false; }')
        url, lum = pg.evaluate(SHEET); open('%s/%s_%s.jpg' % (out, tag, nm), 'wb').write(base64.b64decode(url.split(',', 1)[1])); print(tag, nm, len(lum), 'кадров; (мс, яркость центра):', lum)
    b.close()
