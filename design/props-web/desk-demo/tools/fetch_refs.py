# fetch_refs.py — фото-референсы с Wikimedia Commons по списку запросов (с паузами: сервис ограничивает частоту).
# Запуск: python tools/fetch_refs.py <папка> <префикс файлов> <слова в названии через запятую> <запрос> [<запрос> …]
#   пример: python tools/fetch_refs.py R16_desk_tops R16 desk,table,wood "old wooden desk" "worn table top"
import sys, os, json, time, urllib.request, urllib.parse
out, pre, keys, queries = sys.argv[1], sys.argv[2], sys.argv[3].lower().split(','), sys.argv[4:]
os.makedirs(out, exist_ok=True); UA = {'User-Agent': 'reference-fetch/1.0 (python urllib)'}; LIMIT = 28
def api(params):
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(params, format='json'))
    for w in (0, 8, 25, 60):
        time.sleep(1.5 + w)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except Exception as e: print('retry', str(e)[:60])
    return {}
titles = []
for q in queries:
    for x in api({'action': 'query', 'list': 'search', 'srsearch': q, 'srnamespace': 6, 'srlimit': 14}).get('query', {}).get('search', []):
        if x['title'] not in titles and any(k in x['title'].lower() for k in keys): titles.append(x['title'])
print('found', len(titles)); src = []; n = 0
for i in range(0, len(titles), 20):
    r = api({'action': 'query', 'titles': '|'.join(titles[i:i + 20]), 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata|mime', 'iiurlwidth': 1600})
    for pg in r.get('query', {}).get('pages', {}).values():
        ii = (pg.get('imageinfo') or [None])[0]
        if not ii or ii.get('mime') not in ('image/jpeg', 'image/png') or ii.get('width', 0) < 900: continue
        n += 1; f = '%s-%02d%s' % (pre, n, '.jpg' if ii['mime'] == 'image/jpeg' else '.png')
        try: time.sleep(1.2); data = urllib.request.urlopen(urllib.request.Request(ii.get('thumburl') or ii['url'], headers=UA), timeout=60).read()
        except Exception as e: print('skip', pg['title'], str(e)[:50]); n -= 1; continue
        open(os.path.join(out, f), 'wb').write(data); em = ii.get('extmetadata', {})
        src.append({'file': f, 'title': pg['title'], 'page': ii.get('descriptionurl'), 'author': (em.get('Artist', {}).get('value') or '')[:200], 'license': em.get('LicenseShortName', {}).get('value')})
        print(f, pg['title'][:90])
        if n >= LIMIT: break
    if n >= LIMIT: break
json.dump(src, open(os.path.join(out, 'SOURCES.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('saved', n)
