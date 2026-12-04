# lite_export.py — выгрузка для лёгкой страницы (lite.html): комната готовыми кадрами, свет для живой вещи файлами.
# Запуск: python tools/lite_export.py <base_url> <папка lite> [WxH окна, по умолчанию 1920x1080 — кадр считается вдвое крупнее]
# Полная страница (index.html) отдаёт через window.__lite(лампа): три кадра комнаты до плёнки (с вещью, с её тенью без неё,
# без вещи), грани снимка окружения, источники света, настройки обработки, камеру и место вещи.
# В папку ложится: room_on/off.webp — комната без вещи; dev_on/off_a.webp — участок с лежащей вещью; dev_on/off_g.webp —
# тот же участок с тенью и отражением вещи без неё; env_on/off.png — окружение (6 граней, цвет и показатель яркости); lite.json.
import sys, os, io, json, base64
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
import numpy as np
base, out = sys.argv[1], sys.argv[2]; W, H = (int(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080').split('x')); Q = 92
os.makedirs(out, exist_ok=True)
png = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + 'index.html?clean=1&view=desk'); pg.wait_for_function('window.__ready === true', timeout=60000); pg.wait_for_timeout(4000)
    st = {}
    for name, lamp in (('on', 1), ('off', 0)):
        d = pg.evaluate('window.__lite(%d)' % lamp); st[name] = d
        d['im'] = {k: png(d.pop(k)) for k in ('full', 'ghost', 'none')}; print(name, 'кадр', d['im']['none'].size)
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
# участок вещи: где кадры «с вещью» и «с тенью» отличаются от кадра без вещи — один на оба состояния лампы
box = None
for d in st.values():
    for k in ('full', 'ghost'):
        n = np.asarray(ImageChops.difference(d['im'][k], d['im']['none'])).max(axis=2) > 5; ys, xs = np.where(n)
        if len(xs): bb = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1); box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3]))
FW, FH = st['on']['im']['none'].size; PAD = 32; box = (max(0, box[0] - PAD), max(0, box[1] - PAD), min(FW, box[2] + PAD), min(FH, box[3] + PAD)); print('участок вещи', box, 'из', (FW, FH))
total = 0
def save(im, name):
    global total
    f = os.path.join(out, name); im.save(f, 'WEBP', quality=Q, method=6); total += os.path.getsize(f); print('  %s  %d КБ' % (name, os.path.getsize(f) // 1024))
man = {'size': [FW, FH], 'patch': list(box), 'states': {}}
for name, d in st.items():
    save(d['im']['none'], 'room_%s.webp' % name); save(d['im']['full'].crop(box), 'dev_%s_a.webp' % name); save(d['im']['ghost'].crop(box), 'dev_%s_g.webp' % name)
    # окружение: 6 граней половинной точности → PNG без потерь, слева цвет (0…255), справа общий показатель: яркость = цвет / 255 · 2^(показатель − 128)
    N = d['env']['size']; v = np.frombuffer(b''.join(base64.b64decode(f) for f in d['env']['faces']), dtype=np.float16).astype(np.float32).reshape(6 * N, N, 3); mx = np.maximum(v.max(axis=2), 1e-30)
    e = np.clip(np.ceil(np.log2(mx)), -127, 127); m = np.clip(np.rint(v / (2.0 ** e)[..., None] * 255), 0, 255).astype(np.uint8); eb = (e + 128).astype(np.uint8)
    f = os.path.join(out, 'env_%s.png' % name); Image.fromarray(np.concatenate([m, np.repeat(eb[..., None], 3, axis=2)], axis=1), 'RGB').save(f, optimize=True); total += os.path.getsize(f); print('  env_%s.png  %d КБ' % (name, os.path.getsize(f) // 1024))
    man['states'][name] = {k: d[k] for k in ('lights', 'grade', 'bloom', 'exp', 'envInt')}; man['states'][name]['env'] = d['env']['size']
man['cam'] = st['on']['cam']; man['dev'] = st['on']['dev']
f = os.path.join(out, 'lite.json'); open(f, 'w', encoding='utf-8').write(json.dumps(man, ensure_ascii=False)); total += os.path.getsize(f)
print('всего %.1f МБ' % (total / 1048576))
