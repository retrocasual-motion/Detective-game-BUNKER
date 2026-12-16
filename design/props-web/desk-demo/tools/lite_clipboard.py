# lite_clipboard.py — положить планшет с описью (design/props-web/clipboard/) в лёгкую страницу: модуль и два набора карт,
# каждый одной связкой — dev04/low.json и dev04/full.json (строка DEVS с lowb: true; предел артефакта — 512 файлов в версии).
# В артефакт идут три файла: dev04/clipboard.js, low.json, full.json. Карты файлами (dev04/textures/) кладутся только для пробной
# страницы белого света (clipboard/probes/clipboard_probe.html) — их не публиковать.
# python lite_clipboard.py <design/props-web/clipboard> <bunker-media/probes/3d/clipboard/textures> <desk_demo>
import sys, os, json, base64, shutil
mod, tex, demo = sys.argv[1:4]; b = os.path.join(demo, 'dev04'); USED = lambda f: f != 'sheet_blank_a.webp'      # чистый лист модуль не берёт (свой лист даёт игра)
shutil.copyfile(os.path.join(mod, 'clipboard.js'), os.path.join(b if os.path.isdir(b) else (os.makedirs(b) or b), 'clipboard.js'))
shutil.copyfile(os.path.join(mod, 'probes', 'clipboard_probe.html'), os.path.join(demo, 'clipboard_probe.html'))
for s in ('low', 'full'):
    os.makedirs(os.path.join(b, 'textures', s), exist_ok=True); fs = [f for f in sorted(os.listdir(os.path.join(tex, s))) if USED(f)]
    for f in fs: shutil.copyfile(os.path.join(tex, s, f), os.path.join(b, 'textures', s, f))
    ix = [['textures/%s/%s' % (s, f), 'image/webp', base64.b64encode(open(os.path.join(tex, s, f), 'rb').read()).decode('ascii')] for f in fs]
    open(os.path.join(b, s + '.json'), 'w', encoding='ascii', newline='').write(json.dumps(ix, separators=(',', ':')))
    print('dev04/%s.json: %d maps, %.1f MB' % (s, len(ix), os.path.getsize(os.path.join(b, s + '.json')) / 1e6))
