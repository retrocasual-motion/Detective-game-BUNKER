# Собрать страницу одним файлом: python build.py <tex> <куда.html>
import sys, os, json, base64, glob
t, out = sys.argv[1:3]; h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../belongings.html'), encoding='utf8').read()
tex = {os.path.basename(f).rsplit('.', 1)[0]: 'data:image/%s;base64,' % ('jpeg' if f.endswith('jpg') else 'webp') + base64.b64encode(open(f, 'rb').read()).decode() for f in glob.glob(t + '/*') if f.endswith(('webp', 'jpg')) and 'desk.' not in f}
h = h.replace('/*IMG*/', 'window.IMG=' + json.dumps(dict(meta=json.load(open(t + '/meta.json')), tex=tex))); open(out, 'w', encoding='utf8').write(h); print(round(len(h) / 1e6, 2), 'МБ')
