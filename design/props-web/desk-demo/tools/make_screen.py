import sys, pathlib
from playwright.sync_api import sync_playwright
src, out = sys.argv[1], sys.argv[2]
JS = """() => { const p = document.querySelector('.win:not(.off)'); if (p) p.remove(); const t = document.querySelector('.task.on'); if (t) t.remove();
  const w = document.querySelector('.win.off'); if (w) { w.classList.remove('off'); w.style.left = '300px'; w.style.top = '150px'; }
  const k = document.querySelector('.task'); if (k) k.classList.add('on'); return w ? JSON.stringify(w.getBoundingClientRect()) : null; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1280, 'height': 1024}, device_scale_factor=1.6)
    pg.goto(pathlib.Path(src, '_screen_FS.html').as_uri()); pg.wait_for_timeout(900); print(pg.evaluate(JS)); pg.wait_for_timeout(300)
    pg.screenshot(path=out, type='jpeg', quality=93); b.close()
