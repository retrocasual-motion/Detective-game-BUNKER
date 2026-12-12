# lite_devices.py — положить изъятые устройства дела в папку лёгкой страницы: модуль вещи и два набора карт —
# лёгкий (pack_low, «вещь на столе», ART-63) файлами и чистовой (pack, «вещь в руках») одной связкой dev<NN>/full.json:
# страница догружает связку при первом подъёме вещи. Связка нужна из-за предела артефакта — 512 файлов в версии
# (чистовых карт 130), и других двоичных файлов он не принимает. Сами вещи не меняются: файлы только копируются.
# Связка: JSON [[имя, тип, содержимое в base64], …] — страница ставит это адресом картинки (data:) вместо файла.
# Запуск: python tools/lite_devices.py <папка демо на диске> [папка проб 3D]
# Откуда: bunker-media/probes/3d/<NN>_*_web/ (модуль тот же, что в design/props-web/<вещь>/).
# Куда:   <папка демо>/dev<NN>/<модуль>.js, dev<NN>/textures/pbr/pack_low/*, у ноутбука — ещё наклейка HEXON (лёгкая).
import sys, os, shutil, json, base64

demo = sys.argv[1]
src = sys.argv[2] if len(sys.argv) > 2 else os.path.normpath(os.path.join(demo, '..'))
DEVS = [
    ('47', '47_laptop_web', 'laptop47.js', ['sticker_47_v4_rgba_low.png', 'sticker_47_v4_rough_low.png']),
    ('48', '48_phone_web', 'phone48.js', []),
    ('49', '49_pen_web', 'pen49.js', []),
    ('50', '50_radiopost_web', 'radiopost50.js', []),
    ('24', '24_camera_web', 'camera24.js', []),
]
total = 0
for n, folder, mod, extra in DEVS:
    a = os.path.join(src, folder); b = os.path.join(demo, 'dev' + n)
    files = [(os.path.join(a, mod), os.path.join(b, mod))] + [(os.path.join(a, f), os.path.join(b, f)) for f in extra]
    pk = os.path.join(b, 'textures', 'pbr', 'pack_low'); os.makedirs(pk, exist_ok=True)
    for f in sorted(os.listdir(os.path.join(a, 'textures', 'pbr', 'pack_low'))):
        files.append((os.path.join(a, 'textures', 'pbr', 'pack_low', f), os.path.join(pk, f)))
    full = [('textures/pbr/pack/' + f, os.path.join(a, 'textures', 'pbr', 'pack', f)) for f in sorted(os.listdir(os.path.join(a, 'textures', 'pbr', 'pack')))]
    full += [(f.replace('_low', ''), os.path.join(a, f.replace('_low', ''))) for f in extra]
    ix = [[name, 'image/png' if name.endswith('.png') else 'image/jpeg', base64.b64encode(open(src_f, 'rb').read()).decode('ascii')] for name, src_f in full]
    open(os.path.join(b, 'full.json'), 'w', encoding='ascii', newline='').write(json.dumps(ix, separators=(',', ':')))
    size = 0
    for p, q in files:
        shutil.copyfile(p, q); size += os.path.getsize(q)
    total += size
    print('dev%s: %d files, %.1f MB; full.json: %d maps, %.1f MB' % (n, len(files), size / 1e6, len(ix), os.path.getsize(os.path.join(b, 'full.json')) / 1e6))
print('total %.1f MB' % (total / 1e6))
