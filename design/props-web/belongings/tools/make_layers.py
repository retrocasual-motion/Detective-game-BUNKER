# Вещи по отдельности (PB-7 лицо, PB-9 оборот, PB-8 бумажник и фото, PB-10 бумаги) -> webp для страницы. Запуск: python make_layers.py <media 45> <work> <tex>
import sys, os, json, cv2, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
D, O, T = sys.argv[1:4]; os.makedirs(T, exist_ok=True); M = {}
def comps(n):
    a = Image.open(f'{D}/PB-{n}.png').convert('RGBA'); al = np.asarray(a)[..., 3]; s = cv2.resize((al > 40).astype(np.uint8), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); s = cv2.dilate((s > 0).astype(np.uint8), np.ones((9, 9)))
    c, l, st, ce = cv2.connectedComponentsWithStats(s); out = []
    for i in range(1, c):
        if st[i][4] < 800: continue
        x, y, w, h = [int(v) * 4 for v in st[i][:4]]; k = np.asarray(a.crop((x, y, x + w, y + h))).copy(); own = cv2.resize((l[y // 4:(y + h) // 4, x // 4:(x + w) // 4] == i).astype(np.uint8), (k.shape[1], k.shape[0]), interpolation=cv2.INTER_NEAREST); k[..., 3] *= own; out.append((x + w / 2, y + h / 2, Image.fromarray(k)))
    return out
def save(n, im, w, q=88):
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im; im.save(f'{T}/{n}.webp', quality=q, method=6); M[n] = [im.width, im.height]
def names(c):   # сетка: верхний ряд 4, нижний 3
    c = sorted(c, key=lambda v: v[0]); H = 1800; up = [v for v in c if v[1] < H]; dn = [v for v in c if v[1] >= H]
    return dict(zip(['wallet', 'watch', 'sdA', 'sdB'], up)) | dict(zip(['torch', 'bp', 'pills'], dn))
F, B = names(comps(7)), names(comps(9)); SZ = dict(wallet=1200, watch=690, sdA=276, sdB=272, torch=304, bp=1600, pills=472)
for n in F:
    f, b = F[n][2], B[n][2]; W, H = max(f.width, b.width), max(f.height, b.height)
    for t, i in (('f', f), ('b', b)):
        p = Image.new('RGBA', (W, H)); p.paste(i, ((W - i.width) // 2, (H - i.height) // 2)); save(f'{n}_{t}', p, SZ[n])
w = sorted(comps(8), key=lambda v: v[0]); op = w[0][2]; ph = min(w[1:], key=lambda v: v[1])[2]; save('open', op, 1800); [save(f'photo_{k}', Image.open(f'{D}/../../../case_frames/FINAL/45/45-1_{v}.png').convert('RGBA'), 1280, 86) for k, v in (('f', 'front'), ('b', 'back'))]  # принятая карточка 6×9 (ART-162), а не проба PB-8
s = sorted(comps(10), key=lambda v: v[0]); sheet = s[-1][2]; l = sorted(s[:-1], key=lambda v: v[1]); save('slip', l[-1][2], 700)
q = sheet.crop((round(sheet.width * .54), round(sheet.height * .54), round(sheet.width * .95), round(sheet.height * .95))).convert('RGB'); save('back', q, 700)      # изнанка сложенного листа
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport=dict(width=900, height=1200), device_scale_factor=2); g.goto('file:///' + os.path.abspath(O + '/receipt_print.html').replace('\\', '/')); g.wait_for_timeout(600); g.screenshot(path=O + '/print.png'); b.close()
pr = np.asarray(Image.open(O + '/print.png').convert('RGB').resize(sheet.size, Image.LANCZOS)).astype(np.float32) / 255; a = np.asarray(sheet).copy(); a[..., :3] = a[..., :3] * pr; save('receipt', Image.fromarray(a), 1500, 90)
tr = json.load(open(O + '/tray.json'))
for n in tr:
    for t in 'ts': Image.open(f'{O}/{t}_{n}.png').save(f'{T}/{t}_{n}.webp', quality=90, method=6)
json.dump(dict(size=M, tray=tr), open(T + '/meta.json', 'w')); print(M)
