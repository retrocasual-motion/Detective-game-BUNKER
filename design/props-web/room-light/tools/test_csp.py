# test_csp.py — проверка страницы при запретах страницы-артефакта: загрузка по data: и blob: через fetch и XHR отклоняется.
# Запуск: python tools/test_csp.py http://127.0.0.1:8751/        → печатает, загрузилось ли запечённое и включается ли режим C
import sys
from playwright.sync_api import sync_playwright
base = sys.argv[1]
BLOCK = """
const f0 = window.fetch; window.__blocked = [];
window.fetch = (u, o) => { const s = String(u && u.url || u); if (/^(data|blob):/.test(s)) { window.__blocked.push(s.slice(0, 40)); return Promise.reject(new TypeError('blocked by CSP (test)')); } return f0(u, o); };
const x0 = XMLHttpRequest.prototype.open; XMLHttpRequest.prototype.open = function (m, u) { if (/^(data|blob):/.test(String(u))) { window.__blocked.push(String(u).slice(0, 40)); throw new TypeError('blocked by CSP (test)'); } return x0.apply(this, arguments); };
"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 720}); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None)
    pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.add_init_script(BLOCK)
    pg.goto(base + 'index.html'); pg.wait_for_function('window.__ready === true', timeout=30000)
    baked = pg.evaluate('window.__st.baked'); blocked = pg.evaluate('window.__blocked')
    pg.evaluate("document.getElementById('mC').click()"); pg.wait_for_timeout(300); mode = pg.evaluate('window.__st.mode'); dis = pg.evaluate("document.getElementById('mC').disabled")
    hint = pg.evaluate("document.getElementById('hint').textContent")
    print('запечённое загружено:', baked, '| режим после нажатия C:', mode, '| кнопка C выключена:', dis)
    print('отклонено запросов data:/blob::', len(blocked), blocked[:2]); print('подпись:', hint[:120]); print('сообщения:', [m[:160] for m in msgs][:4])
    b.close()
