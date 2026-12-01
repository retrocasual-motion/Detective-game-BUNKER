# pack_web.py — привести запечённое к типам файлов, которые отдаёт страница-артефакт (GLB и EXR она не отдаёт):
#   bake/room_baked.glb → bake/room_baked.gltf.json (тот же glTF, двоичная часть — строкой base64 внутри);
#   bake/lm_<слой>.npy  → bake/lm_<слой>.png (8 бит, кривая sRGB, свой множитель слоя в layers.json, шум в полшага против полос).
# Запуск: python tools/pack_web.py bake
import os, sys, json, struct, base64
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import numpy as np, cv2
D = sys.argv[1]
# --- GLB → glTF с встроенным буфером
b = open(os.path.join(D, 'room_baked.glb'), 'rb').read()
assert b[:4] == b'glTF'; n = struct.unpack('<I', b[12:16])[0]; js = json.loads(b[20:20 + n]); o = 20 + n
m = struct.unpack('<I', b[o:o + 4])[0]; assert b[o + 4:o + 8] == b'BIN\x00'; binb = b[o + 8:o + 8 + m]
js['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(binb).decode('ascii')
json.dump(js, open(os.path.join(D, 'room_baked.gltf.json'), 'w'), separators=(',', ':'))
# --- числа слоя (их пишет bake_room.py) → PNG
info = json.load(open(os.path.join(D, 'layers.json'))); info['scale'] = {}; info['flipV'] = False
rs = np.random.RandomState(7)
for layer in ('board', 'lamp', 'window'):
    im = np.load(os.path.join(D, 'lm_' + layer + '.npy'))[::-1, :, ::-1].astype(np.float32)        # Blender: строки снизу вверх, RGB → сверху вниз, BGR
    im = np.maximum(im, 0); im = cv2.GaussianBlur(cv2.medianBlur(im, 3), (0, 0), 0.9)                 # отражённый свет плавный: одиночные «светлячки» трассировки убрать
    S = float(np.percentile(im, 99.95)) * 1.15 + 1e-6
    v = np.clip(im / S, 0, 1); enc = np.where(v <= 0.0031308, v * 12.92, 1.055 * np.power(v, 1 / 2.4) - 0.055)
    q = np.clip(np.floor(enc * 255 + rs.uniform(0, 1, enc.shape)), 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(D, 'lm_' + layer + '.png'), q, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    info['scale'][layer] = S; print(layer, 'max', float(im.max()), 'scale', S, 'png', os.path.getsize(os.path.join(D, 'lm_' + layer + '.png')))
json.dump(info, open(os.path.join(D, 'layers.json'), 'w'), indent=1)
print('ok', os.path.getsize(os.path.join(D, 'room_baked.gltf.json')))
