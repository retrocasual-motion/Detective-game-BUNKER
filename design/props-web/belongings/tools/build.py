# Собрать страницу одним файлом: python build.py <tex кадров> <tex 3D> <t3.js> <куда.html>
import sys, os, json, base64, glob
t, d, js, out = sys.argv[1:5]; h = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../belongings.html'), encoding='utf8').read()
b = lambda f: 'data:image/%s;base64,' % ('jpeg' if f.endswith('jpg') else 'webp') + base64.b64encode(open(f, 'rb').read()).decode()
tex = {n.split('.')[0]: b(f'{t}/{n}') for n in ('room.jpg', 'photo_f.webp', 'photo_b.webp', 'receipt.webp', 'back.webp')}
tex.update({os.path.basename(f)[:-5]: b(f) for f in glob.glob(d + '/td_*.webp')}); M = json.load(open(t + '/meta.json')); M['geo'] = json.load(open(d + '/geo.json')); M['cam'] = json.load(open(d + '/cam.json')); M['evbox'] = json.load(open(d + '/evbox.json'))
h = h.replace('/*IMG*/', 'window.IMG=' + json.dumps(dict(meta=M, tex=tex))).replace('/*T3*/', open(js, encoding='utf8').read().replace('</script', '<\\/script')); open(out, 'w', encoding='utf8').write(h); print(round(len(h) / 1e6, 2), 'МБ')
