# fetch_cat.py — фото-референсы с Wikimedia Commons по категориям (поиск по словам даёт мусор: «Meridian» — это и город).
# Запуск: python tools/fetch_cat.py find <слово> [<слово> …]                      → показать подходящие категории
#         python tools/fetch_cat.py get <папка> <префикс> <сколько с категории> <Категория> [<Категория> …]
import sys, os, json, time, urllib.request, urllib.parse
UA = {'User-Agent': 'reference-fetch/1.0 (python urllib)'}
def api(params):
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(params, format='json'))
    for w in (0, 8, 25, 60):
        time.sleep(1.2 + w)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except Exception as e: print('retry', str(e)[:60])
    return {}
if sys.argv[1] == 'find':
    for q in sys.argv[2:]:
        r = api({'action': 'query', 'list': 'search', 'srsearch': q, 'srnamespace': 14, 'srlimit': 12})
        print(q, '→', ' | '.join(x['title'] for x in r.get('query', {}).get('search', [])))
    sys.exit()
out, pre, per, cats = sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5:]
os.makedirs(out, exist_ok=True); sp = os.path.join(out, 'SOURCES.json'); src = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else []; n = len(src)
have = {s['title'] for s in src}
for cat in cats:
    r = api({'action': 'query', 'generator': 'categorymembers', 'gcmtitle': cat, 'gcmtype': 'file', 'gcmlimit': 60, 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata|mime', 'iiurlwidth': 1600})
    pages = sorted(r.get('query', {}).get('pages', {}).values(), key=lambda p: -((p.get('imageinfo') or [{}])[0].get('width', 0))); got = 0
    for pg in pages:
        ii = (pg.get('imageinfo') or [None])[0]
        if not ii or ii.get('mime') not in ('image/jpeg', 'image/png') or ii.get('width', 0) < 900 or pg['title'] in have: continue
        n += 1; f = '%s-%02d%s' % (pre, n, '.jpg' if ii['mime'] == 'image/jpeg' else '.png')
        try: time.sleep(1.2); data = urllib.request.urlopen(urllib.request.Request(ii.get('thumburl') or ii['url'], headers=UA), timeout=60).read()
        except Exception as e: print('skip', pg['title'], str(e)[:50]); n -= 1; continue
        open(os.path.join(out, f), 'wb').write(data); em = ii.get('extmetadata', {}); have.add(pg['title']); got += 1
        src.append({'file': f, 'title': pg['title'], 'category': cat, 'page': ii.get('descriptionurl'), 'author': (em.get('Artist', {}).get('value') or '')[:200], 'license': em.get('LicenseShortName', {}).get('value')})
        print(f, cat, '|', pg['title'][:80])
        if got >= per: break
    print(cat, 'взято', got, 'из', len(pages))
json.dump(src, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('saved', n)
