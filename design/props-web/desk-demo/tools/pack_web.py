# pack_web.py — привести запечённое к файлам, которые отдаёт страница-артефакт (GLB и EXR она не отдаёт):
#   bake/room_baked.glb → bake/room_baked.gltf.json (тот же glTF, двоичная часть — строкой base64 внутри);
#   bake/lm_<карта>_<слой>.npy → bake/lm_<карта>_<слой>.png — 16 бит на канал, значение = √(свет / множитель):
#   в 8 битах тёмные места шли ступенями и шумом («пикселизация света», отзыв автора 02.12). Множители — в layers.json.
# Запуск: python tools/pack_web.py bake
import os, sys, json, struct, base64
import numpy as np, cv2
D = sys.argv[1]
b = open(os.path.join(D, 'room_baked.glb'), 'rb').read()
assert b[:4] == b'glTF'; n = struct.unpack('<I', b[12:16])[0]; js = json.loads(b[20:20 + n]); o = 20 + n
m = struct.unpack('<I', b[o:o + 4])[0]; assert b[o + 4:o + 8] == b'BIN\x00'; binb = b[o + 8:o + 8 + m]
# Лишние атрибуты точек (цвета COLOR_n: в них Blender превращает служебный атрибут сдвига стены) странице не нужны, а файл с ними
# выходит за предел страницы-артефакта — 16 МБ на файл. Убираем их и собираем двоичную часть заново только из нужных кусков.
for me in js['meshes']:
    for pr in me['primitives']:
        for k in [k for k in pr['attributes'] if k.startswith('COLOR_') or k.startswith('_')]: del pr['attributes'][k]
used = sorted({a for me in js['meshes'] for pr in me['primitives'] for a in list(pr['attributes'].values()) + ([pr['indices']] if 'indices' in pr else [])})
assert not js.get('animations') and not js.get('skins') and not js.get('images')
amap = {a: i for i, a in enumerate(used)}; js['accessors'] = [js['accessors'][a] for a in used]
for me in js['meshes']:
    for pr in me['primitives']:
        pr['attributes'] = {k: amap[v] for k, v in pr['attributes'].items()}
        if 'indices' in pr: pr['indices'] = amap[pr['indices']]
vused = sorted({a['bufferView'] for a in js['accessors']}); vmap = {v: i for i, v in enumerate(vused)}; out = bytearray(); views = []
for v in vused:
    bv = dict(js['bufferViews'][v]); o0 = bv.get('byteOffset', 0); out += bytes(-len(out) % 4); bv['byteOffset'] = len(out); out += binb[o0:o0 + bv['byteLength']]; views.append(bv)
for a in js['accessors']: a['bufferView'] = vmap[a['bufferView']]
js['bufferViews'] = views; binb = bytes(out); js['buffers'][0]['byteLength'] = len(binb)
js['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(binb).decode('ascii')
json.dump(js, open(os.path.join(D, 'room_baked.gltf.json'), 'w'), separators=(',', ':'))
info = json.load(open(os.path.join(D, 'layers.json'))); info['scale'] = {}
if os.path.exists(os.path.join(D, 'push.json')): info['push'] = json.load(open(os.path.join(D, 'push.json')))      # сцена запечена со сдвинутой стеной
for name in info['res']:
    for layer in info.get('layers', ['base', 'lamp']):
        key = name + '_' + layer
        im = np.maximum(np.load(os.path.join(D, 'lm_' + key + '.npy'))[::-1, :, ::-1].astype(np.float32), 0)      # строки сверху вниз, BGR
        hot = cv2.medianBlur(im, 3); im = np.where(im > hot * 2.5 + 1e-4, hot, im)                                   # одиночные «светлячки» трассировки
        if layer == 'lamp' and name != 'hero': im = cv2.GaussianBlur(cv2.medianBlur(cv2.medianBlur(im, 5), 5), (0, 0), 1.2)    # свет, прошедший сквозь стекло лампы, шумит цветными точками
        if layer == 'lamp' and name == 'hero':                                                                       # вещи стола: тот же шум точками на панели системного блока (автор 03.12: «опять появился шум, эти точки»).
            m5 = cv2.medianBlur(cv2.medianBlur(im, 5), 5); d = np.abs(im - m5).max(2, keepdims=True) / (m5.max(2, keepdims=True) + 1e-3)      # Точка — то, что сильно отличается от окружения 5 × 5; ровные места и границы теней остаются как были
            w = cv2.GaussianBlur(np.clip((d - 0.06) / 0.1, 0, 1), (0, 0), 0.8); w = w[..., None] if w.ndim == 2 else w; im = im * (1 - w) + m5 * w
        S = float(np.percentile(im, 99.98)) * 1.1 + 1e-6
        q = (np.sqrt(np.clip(im / S, 0, 1)) * 65535).round().astype(np.uint16)
        f = os.path.join(D, 'lm_' + key + '.png'); cv2.imwrite(f, q, [cv2.IMWRITE_PNG_COMPRESSION, 9]); info['scale'][key] = S
        print(key, 'max', float(im.max()), 'scale', round(S, 4), 'png', os.path.getsize(f) // 1024, 'КБ')
json.dump(info, open(os.path.join(D, 'layers.json'), 'w'), indent=1)
print('ok', os.path.getsize(os.path.join(D, 'room_baked.gltf.json')) // 1024, 'КБ')
