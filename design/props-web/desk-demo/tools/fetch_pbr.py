# fetch_pbr.py — скачать набор карт (цвет, рельеф, шероховатость) скана с Poly Haven (лицензия CC0).
# Запуск: python tools/fetch_pbr.py <папка> <разрешение: 4k|8k> <id> [<id> …] [--maps=diff,nor,rough]   → <папка>/<id>/{diff,nor,rough}_<разрешение>.jpg, SOURCES.json
import sys, os, json, time, urllib.request
out, res, ids = sys.argv[1], sys.argv[2], [a for a in sys.argv[3:] if not a.startswith('--')]
ONLY = next((a[7:].split(',') for a in sys.argv[3:] if a.startswith('--maps=')), None)      # например --maps=diff: только карта цвета
UA = {'User-Agent': 'texture-fetch/1.0 (python urllib)'}
def get(url, binary=False):
    for w in (0, 5, 20):
        time.sleep(0.5 + w)
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read(); return d if binary else json.loads(d)
        except Exception as e: print('retry', str(e)[:80])
    raise SystemExit('не скачалось: ' + url)
src = []
for i in ids:
    f = get('https://api.polyhaven.com/files/' + i); info = get('https://api.polyhaven.com/info/' + i); d = os.path.join(out, i); os.makedirs(d, exist_ok=True)
    for key, name in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')):
        if ONLY and name not in ONLY: continue
        if key not in f: print(i, 'нет карты', key, list(f.keys())); continue
        u = f[key][res]['jpg']; p = os.path.join(d, '%s_%s.jpg' % (name, res))
        if not os.path.exists(p): open(p, 'wb').write(get(u['url'], True))
        print(i, name, res, os.path.getsize(p) // 1024, 'КБ')
    src.append({'id': i, 'name': info.get('name'), 'page': 'https://polyhaven.com/a/' + i, 'license': 'CC0', 'authors': list((info.get('authors') or {}).keys()), 'dimensions_mm': info.get('dimensions'), 'resolution': res})
json.dump(src, open(os.path.join(out, 'SOURCES_%s.json' % res), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('ok')
