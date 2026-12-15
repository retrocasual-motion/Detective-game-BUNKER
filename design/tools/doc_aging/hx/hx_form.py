"""Пустой бланк HX-MED-03 → картинка 300 точек/дюйм и места граф в точках.   python hx_form.py <папка>"""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
O = Path(sys.argv[1]); L = Path(__file__).resolve().parents[3] / 'documents/layouts/hx_med_03.html'
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport=dict(width=794, height=1123), device_scale_factor=3.125)
    g.goto(L.as_uri()); g.wait_for_timeout(700); g.screenshot(path=str(O / 'form.png'), clip=dict(x=0, y=0, width=793.7, height=1122.5))
    c = g.evaluate("""()=>Object.fromEntries([...document.querySelectorAll('[data-cell],[data-ck]')].map(e=>{const r=e.getBoundingClientRect();return [e.dataset.cell||'ck'+e.dataset.ck,[r.x,r.y,r.width,r.height].map(v=>v*3.125)]}))""")
    json.dump(c, open(O / 'form.json', 'w')); print(c); b.close()
