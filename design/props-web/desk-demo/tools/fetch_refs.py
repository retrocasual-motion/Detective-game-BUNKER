# fetch_refs.py — фото настоящих ламп-«банкиров» с Wikimedia Commons (поиск + категория). python fetch_refs.py <папка>
import sys, os, json, time, urllib.request, urllib.parse
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
UA = {'User-Agent': 'reference-fetch/1.0 (python urllib)'}
def api(params):
    url = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(params, format='json'))
    for w in (0, 8, 25, 60):
        time.sleep(1.5 + w)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except Exception as e: print('retry', str(e)[:60])
    return {}
titles = []
for q in ("banker's lamp", 'bankers lamp', 'banker lamp green', 'Emeralite', 'green desk lamp library', 'green glass desk lamp'):
    r = api({'action': 'query', 'list': 'search', 'srsearch': q, 'srnamespace': 6, 'srlimit': 20})
    for x in r.get('query', {}).get('search', []):
        if x['title'] not in titles: titles.append(x['title'])
for cat in ("Category:Banker's lamps", 'Category:Bankers lamps', 'Category:Emeralite'):
    try:
        r = api({'action': 'query', 'list': 'categorymembers', 'cmtitle': cat, 'cmtype': 'file', 'cmlimit': 50})
        for x in r.get('query', {}).get('categorymembers', []):
            if x['title'] not in titles: titles.append(x['title'])
    except Exception as e: print('cat', cat, e)
print('found', len(titles)); src = []; n = 0
for i in range(0, len(titles), 20):
    r = api({'action': 'query', 'titles': '|'.join(titles[i:i + 20]), 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata|mime', 'iiurlwidth': 1600})
    for pg in r.get('query', {}).get('pages', {}).values():
        ii = (pg.get('imageinfo') or [None])[0]
        if not ii or ii.get('mime') not in ('image/jpeg', 'image/png') or ii.get('width', 0) < 700: continue
        t = pg['title'].lower()
        if not any(k in t for k in ('lamp', 'emeralite', 'bankers', 'schreibtisch', 'desk', 'library', 'reading')): continue
        n += 1; ext = '.jpg' if ii['mime'] == 'image/jpeg' else '.png'; f = 'R15-%02d%s' % (n, ext)
        try:
            time.sleep(1.2); data = urllib.request.urlopen(urllib.request.Request(ii.get('thumburl') or ii['url'], headers=UA), timeout=60).read()
        except Exception as e: print('skip', pg['title'], e); n -= 1; continue
        open(os.path.join(out, f), 'wb').write(data); em = ii.get('extmetadata', {})
        src.append({'file': f, 'title': pg['title'], 'page': ii.get('descriptionurl'), 'author': (em.get('Artist', {}).get('value') or '')[:200], 'license': em.get('LicenseShortName', {}).get('value')})
        print(f, pg['title'][:90])
        if n >= 30: break
    if n >= 30: break
json.dump(src, open(os.path.join(out, 'SOURCES.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('saved', n)
