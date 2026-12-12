# lite_export.py — выгрузка для лёгкой страницы (lite.html): комната готовыми кадрами, свет для живой вещи файлами.
# Запуск: python tools/lite_export.py <base_url> <папка lite> [WxH окна, по умолчанию 1920x1080 — кадр считается вдвое крупнее] [K — число шагов пути к доске, 6] [сетка глубины, 480x270] [запас кадра, 1.35x1.2]
# Запас кадра (итерация 40): кадр снимается шире и выше окна 16 : 9 — в 1,35 раза по ширине (поровну по бокам) и в 1,2 раза по высоте (только вверх),
# чтобы в окне любой формы (от 3 : 2 до 21 : 9) кадр 16 : 9 был виден целиком, а остальное место занимала комната. В lite.json: over — запас, safe — кадр 16 : 9 в точках кадра.
# Полная страница (index.html) отдаёт через window.__lite(лампа): три кадра комнаты до плёнки (с вещью, с её тенью без неё,
# без вещи), грани снимка окружения, источники света, настройки обработки, камеру и место вещи.
# В папку ложится: room_on/off.webp — комната без вещи; dev_on/off_a.webp — участок с лежащей вещью; dev_on/off_g.webp —
# тот же участок с тенью и отражением вещи без неё; env_on/off.png — окружение (6 граней, цвет и показатель яркости); lite.json.
# Путь стол → доска (window.__litePath, K+1 опорных кадров, 0 — стол, K — доска, все с вещами стола; вещи в каждом сдвинуты проходом своего шага — frames[k].g): path_on/off_i.webp — кадры 1…K (вдвое мельче);
# plate_on/off.webp — плита доски (window.__litePlate): стена с доской без стола и вещей, шире кадра, — у доски показывается она; pd_i.png — глубина в узлах сетки (красный — обратное расстояние, синий — узел на разрыве глубины);
# pm_i.png — что стоит перед стеной (заслоняет листы доски). light_on/off.png — свет доски для живых листов (window.__liteLight).
import sys, os, io, json, base64
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops
import numpy as np
base, out = sys.argv[1], sys.argv[2]; W, H = (int(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080').split('x')); Q = 92
def edges(dv):      # узел на разрыве глубины: сосед заметно ближе или дальше
    pad = np.pad(dv, 1, mode='edge'); e = np.zeros(dv.shape, bool); near = dv.copy()
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            o = pad[dy:dy + dv.shape[0], dx:dx + dv.shape[1]]; e |= np.abs(o - dv) / np.maximum(o, dv) > 0.06; near = np.maximum(near, o)
    return e, near
OV = [float(v) for v in (sys.argv[6] if len(sys.argv) > 6 else '1.35x1.2').split('x')]; MST = OV[0] > 1 or OV[1] > 1; VW, VH = int(round(W * OV[0])), int(round(H * OV[1]))
K = int(sys.argv[4]) if len(sys.argv) > 4 else 6; GX, GY = (int(v) for v in (sys.argv[5] if len(sys.argv) > 5 else '480x270').split('x')); ZN, ZF = 0.3, 12.0; QP = 86
total = 0
def save(im, name, q=Q):
    global total
    f = os.path.join(out, name); im.save(f, 'WEBP', quality=q, method=6); total += os.path.getsize(f); print('  %s  %d КБ' % (name, os.path.getsize(f) // 1024))
def save_png(im, name):
    global total
    f = os.path.join(out, name); im.save(f, optimize=True); total += os.path.getsize(f); print('  %s  %d КБ' % (name, os.path.getsize(f) // 1024))
def exp_png(v):      # яркости (h, w, 3) → картинка: слева цвет (0…255), справа общий показатель: яркость = цвет / 255 · 2^(показатель − 128)
    mx = np.maximum(v.max(axis=2), 1e-30); e = np.clip(np.ceil(np.log2(mx)), -127, 127); m = np.clip(np.rint(v / (2.0 ** e)[..., None] * 255), 0, 255).astype(np.uint8); eb = (e + 128).astype(np.uint8)
    return Image.fromarray(np.concatenate([m, np.repeat(eb[..., None], 3, axis=2)], axis=1), 'RGB')
os.makedirs(out, exist_ok=True)
png = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': VW, 'height': VH}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + 'index.html?clean=1&view=desk' + ('&mst=%s,%s' % (OV[0], OV[1]) if MST else '')); pg.wait_for_function('window.__ready === true', timeout=60000); pg.wait_for_timeout(4000)
    st = {}
    for name, lamp in (('on', 1), ('off', 0)):
        d = pg.evaluate('window.__lite(%d)' % lamp); st[name] = d
        d['im'] = {k: png(d.pop(k)) for k in ('full', 'ghost', 'none')}; print(name, 'кадр', d['im']['none'].size)
    # путь к доске: глубина и маска у обоих состояний лампы одни — снимаются один раз
    path = {'K': K, 'grid': [GX, GY], 'dz': [1 / ZF, 1 / ZN - 1 / ZF], 'frames': []}; wall = None; haze = {}
    for name, lamp in (('on', 1), ('off', 0)):
        lt = pg.evaluate('window.__liteLight(%d)' % lamp)
        if lt:
            v = np.frombuffer(base64.b64decode(lt['data']), dtype=np.float16).astype(np.float32).reshape(lt['h'], lt['w'], 3); save_png(exp_png(v), 'light_%s.png' % name); haze[name] = lt['haze']
            wall = {'bb': lt['bb'], 'z': lt['z'], 'E': lt['E'], 'cardW': lt['cardW'], 'light': [lt['w'], lt['h']]}; print('  свет доски %s: наибольшая яркость %.2f, средняя %.3f' % (name, float(v.max()), float(v.mean())))
        for i in range(K + 1):
            d = pg.evaluate('window.__litePath(%d, %d, %d, %d, %d, %s)' % (lamp, i, K, GX, GY, 'true' if lamp else 'false')); im = png(d.pop('color'))
            if i > 0: save(im.resize((im.width // 2, im.height // 2), Image.LANCZOS), 'path_%s_%d.webp' % (name, i), QP)
            if 'depth' in d:
                g = d['depth']; z = np.frombuffer(base64.b64decode(g['data']), dtype=np.float32).reshape(g['h'], g['w'])[::-1]; z = np.where(z > 0, z, ZF); dv = 1.0 / np.clip(z, ZN, ZF)
                edge, near = edges(dv); dv = np.where(edge, near, dv); edge, near = edges(dv)      # край вещи целиком уходит с вещью (узлы у разрыва берут ближнюю глубину): растягивается только фон рядом, сам край не ломается «лесенкой»; растянутым участкам доверяют меньше
                r = np.clip(np.rint((dv - path['dz'][0]) / path['dz'][1] * 255), 0, 255).astype(np.uint8); save_png(Image.fromarray(np.stack([r, np.zeros_like(r), (edge * 255).astype(np.uint8)], axis=2), 'RGB'), 'pd_%d.png' % i)
                m = d['mask']; mk = np.frombuffer(base64.b64decode(m['data']), dtype=np.uint8).reshape(m['h'], m['w'])[::-1]; save_png(Image.fromarray(mk, 'L'), 'pm_%d.png' % i); path['mask'] = [m['w'], m['h']]
                path['frames'].append({'e': d['e'], 'g': d.get('g', 0), **d['cam']}); path.update({'near': d['near'], 'far': d['far'], 'poses': d['poses']})
                if d.get('wx') and d['wx']['g'] > 0: path['wx'] = d['wx']      # проход к доске: длина для окна 16 : 9, граница «вещи стола», места камеры у стола и у доски
                print('  кадр %d: глубина %.2f…%.2f м, на разрыве %.1f %% узлов, перед стеной %.1f %% кадра' % (i, float(z.min()), float(z.max()), 100 * edge.mean(), 100 * (mk > 127).mean()))
    for name, lamp in (('on', 1), ('off', 0)):
        d = pg.evaluate('window.__litePlate(%d)' % lamp); save(png(d.pop('color')), 'plate_%s.webp' % name); path['plate'] = d
    for name in ('wall_on.webp', 'wall_off.webp'):      # прежний кадр у доски страница больше не берёт
        if os.path.exists(os.path.join(out, name)): os.remove(os.path.join(out, name))
    print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
# участок вещи: где кадры «с вещью» и «с тенью» отличаются от кадра без вещи — один на оба состояния лампы
box = None
for d in st.values():
    for k in ('full', 'ghost'):
        n = np.asarray(ImageChops.difference(d['im'][k], d['im']['none'])).max(axis=2) > 5; ys, xs = np.where(n)
        if len(xs): bb = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1); box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3]))
FW, FH = st['on']['im']['none'].size; PAD = 32; box = (max(0, box[0] - PAD), max(0, box[1] - PAD), min(FW, box[2] + PAD), min(FH, box[3] + PAD)); print('участок вещи', box, 'из', (FW, FH))
sx0 = int(round(FW * (1 - 1 / OV[0]) / 2)); sy0 = int(round(FH * (1 - 1 / OV[1])))
man = {'size': [FW, FH], 'over': OV, 'safe': [sx0, sy0, FW - sx0, FH], 'patch': list(box), 'states': {}}
for name, d in st.items():
    save(d['im']['none'], 'room_%s.webp' % name); save(d['im']['full'].crop(box), 'dev_%s_a.webp' % name); save(d['im']['ghost'].crop(box), 'dev_%s_g.webp' % name)
    # окружение: 6 граней половинной точности → PNG без потерь, слева цвет (0…255), справа общий показатель: яркость = цвет / 255 · 2^(показатель − 128)
    N = d['env']['size']; v = np.frombuffer(b''.join(base64.b64decode(f) for f in d['env']['faces']), dtype=np.float16).astype(np.float32).reshape(6 * N, N, 3); save_png(exp_png(v), 'env_%s.png' % name)
    man['states'][name] = {k: d[k] for k in ('lights', 'grade', 'bloom', 'exp', 'envInt')}; man['states'][name]['env'] = d['env']['size']
    if name in haze: man['states'][name]['haze'] = haze[name]
man['cam'] = st['on']['cam']; man['dev'] = st['on']['dev']
if wall and path['frames']: man['path'] = path; man['wall'] = wall
f = os.path.join(out, 'lite.json'); open(f, 'w', encoding='utf-8').write(json.dumps(man, ensure_ascii=False)); total += os.path.getsize(f)
print('всего %.1f МБ' % (total / 1048576))
