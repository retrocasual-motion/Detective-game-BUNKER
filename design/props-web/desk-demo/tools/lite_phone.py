# lite_phone.py — выгрузка живого телефона для лёгкой страницы (lite.html): трубка, кнопки (12 цифровых и 3 служебные), экранчик.
# Запуск (после lite_export.py и lite_live.py, тот же размер окна): python tools/lite_phone.py <base_url> <папка lite> [WxH окна, 1920x1080] [N — шагов подъёма трубки, 16]
# Полная страница (index.html) отдаёт кадр до плёнки в заданном виде телефона (window.__liteLive: hs, key, lit, lcdFill) и места его частей (window.__litePhone).
# В папку ложится (всё — на оба состояния лампы, on/off):
#   hs_<on|off>.webp — лист кадров подъёма трубки: N шагов от рычага до места «снята» (шнур — в покое для каждого шага); с прозрачностью: непрозрачно только то,
#     что отличается от исходного кадра (участок трубки заходит на участок лотка дисковода — без маски снятая трубка срезала бы край выдвинутого лотка);
#   key_<on|off>_<h0|rg|h1>.webp — лист 4×4: каждая кнопка утоплена (клеток 16, кнопок 15) (h0 — трубка лежит, rg — горит лампа вызова, h1 — трубка снята);
#   lp_hs_<on|off>_<i>.webp — снятая трубка на опорных кадрах пути к доске;
#   в live.json добавляется phone: участки, контуры кнопок и трубки (для щелчка), углы экранчика (у стола и на опорных кадрах пути), цвет цифр.
# Цифры экранчика лёгкая страница рисует сама (те же сегменты, что в полной) и кладёт в кадр по углам экранчика.
import sys, os, io, json, base64
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
base, out = sys.argv[1], sys.argv[2]; W, H = (int(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080').split('x')); NH = int(sys.argv[4]) if len(sys.argv) > 4 else 16
man0 = json.load(open(os.path.join(out, 'lite.json'), encoding='utf-8')); K = man0['path']['K'] if 'path' in man0 else 0; FW, FH = man0['size']
live = json.load(open(os.path.join(out, 'live.json'), encoding='utf-8')); assert live['size'] == [FW, FH], 'live.json снят для другого кадра: сначала lite_live.py'
OV = man0.get('over', [1, 1]); MST = OV[0] > 1 or OV[1] > 1; VW, VH = int(round(W * OV[0])), int(round(H * OV[1]))
png = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB')
total = 0
def save(im, name, q=90):
    global total
    f = os.path.join(out, name); im.save(f, 'WEBP', quality=q, method=6, exact=True); total += os.path.getsize(f); print('  %s  %d×%d  %d КБ' % (name, im.width, im.height, os.path.getsize(f) // 1024), flush=True)
def bbox(a, b, thr):
    d = np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(axis=2) > thr; ys, xs = np.where(d)
    return None if not len(xs) else [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
def soft(a, b, thr=4, grow=13, blur=3):      # маска «что изменилось»: порог, расширение на несколько точек, мягкий край
    d = (np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(axis=2) > thr).astype(np.uint8) * 255
    return Image.fromarray(d, 'L').filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(blur))
def uni(a, b): return b if a is None else a if b is None else [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
def pad(r, p, w, h): return [max(0, r[0] - p), max(0, r[1] - p), min(w, r[2] + p), min(h, r[3] + p)]
for old in os.listdir(out):
    if old.startswith(('hs_', 'key_', 'lp_hs_')): os.remove(os.path.join(out, old))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': VW, 'height': VH}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + 'index.html?clean=1&view=desk' + ('&mst=%s,%s' % (OV[0], OV[1]) if MST else '')); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(4000)
    def shot(lamp, o, i=0):
        im = png(pg.evaluate('([l, o, i, K]) => window.__liteLive(l, o, i, K)', [lamp, o, i, K]))
        return im.resize((im.width // 2, im.height // 2), Image.LANCZOS) if i else im
    L2 = (('on', 1), ('off', 0)); mx = lambda a, b: int(np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max())
    for k in range(8):      # страница после загрузки ещё досчитывает карты: ждём, пока кадр не станет повторяться
        B = {n: shot(l, {}) for n, l in L2}; d = max(mx(shot(l, {}), B[n]) for n, l in L2); print('повтор кадра: наибольшая разница', d, flush=True)
        if d <= 2: break
        pg.wait_for_timeout(2500)
    assert d <= 2, 'кадр не повторяется'; assert B['on'].size == (FW, FH), (B['on'].size, FW, FH)
    geo = pg.evaluate('window.__litePhone()'); assert geo, 'телефона в сцене нет'
    px = lambda q: [round(q[0] * FW, 1), round(q[1] * FH, 1)]
    # ---- трубка: участок — всё, что меняется при подъёме (сама трубка, шнур, рычаг, тени)
    rh = None
    for n, l in L2:
        for o in ({'hs': 1}, {'hs': 0.75}, {'hs': 0.5}, {'hs': 0.25}): rh = uni(rh, bbox(shot(l, o), B[n], 6))
    rh = pad(rh, 28, FW, FH); hw, hh = rh[2] - rh[0], rh[3] - rh[1]; hc = max(1, min(NH, 8000 // hw)); hr = (NH + hc - 1) // hc; assert hw * hh < 1200 * 900, ('участок трубки слишком велик', rh); print('трубка: участок', rh, 'лист', hc, '×', hr, flush=True)
    miss = 0; UP = {}
    for n, l in L2:
        sheet = Image.new('RGBA', (hc * hw, hr * hh)); b0 = B[n].crop(rh)
        for j in range(1, NH + 1):
            f = shot(l, {'hs': j / NH}); c = f.crop(rh).convert('RGBA'); c.putalpha(soft(c.convert('RGB'), b0)); sheet.paste(c, (((j - 1) % hc) * hw, ((j - 1) // hc) * hh))
            if j in (NH // 2, NH):      # вне участка кадр должен совпасть с исходным (кроме шума)
                a = np.abs(np.asarray(f, np.int16) - np.asarray(B[n], np.int16)).max(axis=2); a[rh[1]:rh[3], rh[0]:rh[2]] = 0; miss = max(miss, int(a.max()))
            if j == NH: UP[n] = f
        save(sheet, 'hs_%s.webp' % n, 90)
    print('трубка: вне участка наибольшая разница', miss, flush=True)
    # ---- кнопки: утоплена каждая, в трёх видах телефона; клетка у всех кнопок одного размера
    xs = [q[0] * FW for k in geo['keys'] for q in k]; ys = [q[1] * FH for k in geo['keys'] for q in k]; pr = pad([int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1], 60, FW, FH)      # кнопки ищем только у клавиатуры
    ST = (('h0', {}), ('rg', {'lit': True}), ('h1', {'hs': 1})); RG = {n: shot(l, {'lit': True}) for n, l in L2}; KF = {}; NK = len(geo['keys']); rk = [None] * NK
    for n, l in L2:
        for sn, so in ST:
            b0 = (B[n] if sn == 'h0' else RG[n] if sn == 'rg' else UP[n]).crop(pr)
            for c in range(1, NK + 1):
                f = shot(l, dict(so, key=c)).crop(pr); KF[(n, sn, c)] = f; r = bbox(f, b0, 4); assert r, ('кнопка не меняет кадр', n, sn, c); rk[c - 1] = uni(rk[c - 1], r)
        print('кнопки сняты:', n, flush=True)
    kw = max(r[2] - r[0] for r in rk) + 12; kh = max(r[3] - r[1] for r in rk) + 12; rects = []
    for r in rk: cx, cy = (r[0] + r[2]) // 2, (r[1] + r[3]) // 2; x0 = min(max(0, cx - kw // 2), pr[2] - pr[0] - kw); y0 = min(max(0, cy - kh // 2), pr[3] - pr[1] - kh); rects.append([x0, y0, x0 + kw, y0 + kh])
    for n, l in L2:
        for sn, so in ST:
            sheet = Image.new('RGB', (4 * kw, 4 * kh))
            for c in range(1, NK + 1): sheet.paste(KF[(n, sn, c)].crop(rects[c - 1]), (((c - 1) % 4) * kw, ((c - 1) // 4) * kh))
            save(sheet, 'key_%s_%s.webp' % (n, sn), 93)
    print('кнопки: клетка', kw, '×', kh, flush=True)
    # ---- экранчик: цвет цифр — по кадру с залитым экранчиком, внутри его углов
    ink = {}; q4 = [(q[0] * FW, q[1] * FH) for q in geo['lcd']]; cx = sum(q[0] for q in q4) / 4; cy = sum(q[1] for q in q4) / 4; inner = [(cx + (x - cx) * 0.7, cy + (y - cy) * 0.7) for x, y in q4]
    lr = [int(min(x for x, y in q4)) - 2, int(min(y for x, y in q4)) - 2, int(max(x for x, y in q4)) + 3, int(max(y for x, y in q4)) + 3]; mk = Image.new('L', (lr[2] - lr[0], lr[3] - lr[1]), 0); ImageDraw.Draw(mk).polygon([(x - lr[0], y - lr[1]) for x, y in inner], fill=255); mk = np.asarray(mk) > 0
    for n, l in L2: a = np.asarray(shot(l, {'lcdFill': True}).crop(lr), np.float32)[mk]; e = np.asarray(B[n].crop(lr), np.float32)[mk]; ink[n] = [round(float(v), 1) for v in a.mean(axis=0)]; print('экранчик', n, 'цифры', ink[n], 'пустой', [round(float(v), 1) for v in e.mean(axis=0)], flush=True)
    ph = {'n': NH, 'lift': geo['lift'], 'hs': {'rect': rh, 'cols': hc, 'rows': hr}, 'keys': {'rects': [[r[0] + pr[0], r[1] + pr[1], r[2] + pr[0], r[3] + pr[1]] for r in rects], 'cols': 4, 'rows': 4},
          'hull': {'keys': [[px(q) for q in k] for k in geo['keys']], 'hs0': [px(q) for q in geo['hs0']], 'hs1': [px(q) for q in geo['hs1']]}, 'lcd': {'q': geo['lcd'], 'ink': ink}, 'path': {}}
    # ---- опорные кадры пути: снятая трубка участком и углы экранчика
    if K:
        P = live.setdefault('path', {'size': [FW // 2, FH // 2], 'on': {}, 'off': {}})
        for i in range(1, K + 1):
            q = pg.evaluate('([i, K]) => window.__litePath(1, i, K, 8, 8, false).then((o) => o.lcd)', [i, K])
            if q and all(-0.2 < c[0] < 1.2 and -0.2 < c[1] < 1.2 and c[2] > 0 for c in q): ph['path'][str(i)] = q
            for n, l in L2:
                b0 = shot(l, {}, i); f = shot(l, {'hs': 1}, i); r = bbox(f, b0, 4); e = P[n].setdefault(str(i), {}); e.pop('hs', None)
                if r and (r[2] - r[0]) * (r[3] - r[1]) > 30: r = pad(r, 14, b0.width, b0.height); e['hs'] = r; c = f.crop(r).convert('RGBA'); c.putalpha(soft(c.convert('RGB'), b0.crop(r), 4, 7, 2)); save(c, 'lp_hs_%s_%d.webp' % (n, i), 88)
                if not e: P[n].pop(str(i))
    pg.evaluate('window.__liteLive(1, {})'); print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
live['phone'] = ph; open(os.path.join(out, 'live.json'), 'w', encoding='utf-8').write(json.dumps(live, ensure_ascii=False))
print('всего %.2f МБ' % (total / 1048576))
