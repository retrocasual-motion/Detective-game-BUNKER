# fetch_cat.py <out> <prefix> <limit> <Category name> [...] — фото из категорий Wikimedia Commons (с паузами)
import sys, os, json, time, urllib.request, urllib.parse
out, pre, LIMIT, cats = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
os.makedirs(out, exist_ok=True); UA = {'User-Agent': 'reference-fetch/1.0 (python urllib)'}
def api(params):
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(params, format='json'))
    for w in (0, 10, 30, 70):
        time.sleep(2.0 + w)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except Exception as e: print('retry', str(e)[:60], flush=True)
    return {}
if pre == 'LIST':
    for q in cats:
        r = api({'action': 'query', 'list': 'search', 'srsearch': q, 'srnamespace': 14, 'srlimit': 20})
        print(q, '->', [x['title'] for x in r.get('query', {}).get('search', [])], flush=True)
    sys.exit()
titles = []
for c in cats:
    r = api({'action': 'query', 'list': 'categorymembers', 'cmtitle': 'Category:' + c, 'cmtype': 'file', 'cmlimit': 80})
    t = [x['title'] for x in r.get('query', {}).get('categorymembers', [])]; print(c, len(t), flush=True)
    titles += [x for x in t if x not in titles]
src = []; n = 0
for i in range(0, len(titles), 20):
    r = api({'action': 'query', 'titles': '|'.join(titles[i:i + 20]), 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata|mime', 'iiurlwidth': 1600})
    for pg in r.get('query', {}).get('pages', {}).values():
        ii = (pg.get('imageinfo') or [None])[0]
        if not ii or ii.get('mime') not in ('image/jpeg', 'image/png') or ii.get('width', 0) < 900: continue
        n += 1; f = '%s-%02d%s' % (pre, n, '.jpg' if ii['mime'] == 'image/jpeg' else '.png')
        try: time.sleep(1.5); data = urllib.request.urlopen(urllib.request.Request(ii.get('thumburl') or ii['url'], headers=UA), timeout=60).read()
        except Exception as e: print('skip', pg['title'], str(e)[:50], flush=True); n -= 1; time.sleep(8); continue
        open(os.path.join(out, f), 'wb').write(data); em = ii.get('extmetadata', {})
        src.append({'file': f, 'title': pg['title'], 'page': ii.get('descriptionurl'), 'author': (em.get('Artist', {}).get('value') or '')[:200], 'license': em.get('LicenseShortName', {}).get('value')})
        print(f, pg['title'][:90], flush=True)
        if n >= LIMIT: break
    if n >= LIMIT: break
json.dump(src, open(os.path.join(out, 'SOURCES.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('saved', n)
