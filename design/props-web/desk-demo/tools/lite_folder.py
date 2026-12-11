# lite_folder.py — положить папку дела (design/props-web/casefolder/) в лёгкую страницу: модуль, лёгкий набор карт файлами
# и чистовой набор одной связкой dev60/full.json (как у изъятых устройств, lite_devices.py; предел артефакта — 512 файлов).
# python lite_folder.py <design/props-web/casefolder> <bunker-media/probes/3d/casefolder/textures> <desk_demo>
import sys, os, json, base64, shutil
mod, tex, demo = sys.argv[1:4]; b = os.path.join(demo, 'dev60'); os.makedirs(os.path.join(b, 'textures', 'low'), exist_ok=True)
shutil.copyfile(os.path.join(mod, 'casefolder.js'), os.path.join(b, 'casefolder.js')); size = 0
for f in sorted(os.listdir(os.path.join(tex, 'low'))):
    shutil.copyfile(os.path.join(tex, 'low', f), os.path.join(b, 'textures', 'low', f)); size += os.path.getsize(os.path.join(tex, 'low', f))
ix = [['textures/full/' + f, 'image/webp', base64.b64encode(open(os.path.join(tex, 'full', f), 'rb').read()).decode('ascii')] for f in sorted(os.listdir(os.path.join(tex, 'full')))]
open(os.path.join(b, 'full.json'), 'w', encoding='ascii', newline='').write(json.dumps(ix, separators=(',', ':')))
print('dev60: low %.1f MB; full.json: %d maps, %.1f MB' % (size / 1e6, len(ix), os.path.getsize(os.path.join(b, 'full.json')) / 1e6))
