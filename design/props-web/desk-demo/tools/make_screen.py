import sys, pathlib
from playwright.sync_api import sync_playwright
src, out = sys.argv[1], sys.argv[2]; VW = int(sys.argv[3]) if len(sys.argv) > 3 else 1638; LEFT = sys.argv[4] if len(sys.argv) > 4 else '470'      # экран 16 : 10 (MON-B, автор 03.12): 1638 × 1024, окно ближе к середине
JS = """() => { document.body.style.width = '%VW%px'; const p = document.querySelector('.win:not(.off)'); if (p) p.remove(); const t = document.querySelector('.task.on'); if (t) t.remove();
  const w = document.querySelector('.win.off'); if (w) { w.classList.remove('off'); w.style.left = '%LEFT%px'; w.style.top = '150px'; }
  const k = document.querySelector('.task'); if (k) k.classList.add('on'); return w ? JSON.stringify(w.getBoundingClientRect()) : null; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': VW, 'height': 1024}, device_scale_factor=1.6)
    pg.goto(pathlib.Path(src, '_screen_FS.html').as_uri()); pg.wait_for_timeout(900); print(pg.evaluate(JS.replace('%LEFT%', LEFT).replace('%VW%', str(VW)))); pg.wait_for_timeout(300)
    pg.screenshot(path=out, type='jpeg', quality=93); b.close()
