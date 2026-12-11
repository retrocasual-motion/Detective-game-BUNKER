# lite_pack.py — собрать папку лёгкой страницы для публикации: только те файлы, которые страница действительно загружает.
# Запуск: python tools/lite_pack.py <base_url> <папка демо на диске> <папка сборки>
# Открывает lite.html, ждёт готовности (оба состояния лампы), берёт список загруженных файлов своего сервера и копирует их
# с теми же путями; lite.html ложится как index.html. Печатает список для публикации (путь на странице → файл на диске).
import sys, os, shutil, json
from urllib.parse import urlparse, unquote
from playwright.sync_api import sync_playwright
base, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
    pg.add_init_script('performance.setResourceTimingBufferSize(4000)')      # по умолчанию браузер помнит 250 загрузок — файлов у страницы больше
    pg.goto(base + 'lite.html?clean=1'); pg.wait_for_function('window.__ready === true', timeout=60000); pg.wait_for_timeout(3000)
    if pg.evaluate('!!window.__phoneView'):      # кадры подлёта к телефону грузятся после остальных живых частей — дождаться (кнопка «К телефону» появляется, когда всё загружено)
        pg.wait_for_function("!document.getElementById('bPhone').hidden", timeout=180000); pg.wait_for_timeout(500)
    names = pg.evaluate("performance.getEntriesByType('resource').map((r) => r.name)"); b.close()
host = urlparse(base).netloc; rel = sorted({unquote(urlparse(n).path).lstrip('/') for n in names if urlparse(n).netloc == host})
if os.path.isdir(out): shutil.rmtree(out)
os.makedirs(out); files = [('index.html', 'lite.html')] + [(r, r) for r in rel if r not in ('lite.html', 'favicon.ico')]; total = 0; lst = []
for as_, f in files:
    a = os.path.join(src, f); d = os.path.join(out, as_); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(a, d); total += os.path.getsize(d); lst.append({'as': as_, 'path': os.path.abspath(d).replace(os.sep, '/')})
open(os.path.join(out, '_files.json'), 'w', encoding='utf-8').write(json.dumps(lst, ensure_ascii=False))
print('файлов %d, всего %.1f МБ, самый большой %.1f МБ' % (len(lst), total / 1048576, max(os.path.getsize(t['path']) for t in lst) / 1048576))
for t in lst: print('  ', t['as'])
