# lite_phone_hi.py — крупный вид телефона для лёгкой страницы (lite.html), вариант T-C: приближение без смены ракурса.
# Запуск (после lite_phone.py): python tools/lite_phone_hi.py <base_url> <папка lite> [масштаб, 2] [N — шагов подъёма трубки, 16]
# Кадра стола на крупный телефон не хватает (кнопка в нём около 70×35 точек). Полная страница (index.html) снимает участок кадра вокруг телефона во весь холст
# (window.__liteLive, o.reg): камера стоит на месте, ракурс и свет те же, точек — в «масштаб» раз больше по каждой стороне.
# В папку ложится (всё — на оба состояния лампы, on/off; имена начинаются с ph2_, лёгкая грузит их, когда крупный вид впервые понадобился):
#   ph2_<on|off>.webp — участок целиком, телефон в покое;
#   ph2_rg_<on|off>.webp — горит лампа вызова (то, что при этом меняется);
#   ph2_hs_<on|off>.webp — лист кадров подъёма трубки, с прозрачностью (как hs_*.webp);
#   ph2_key_<on|off>_<h0|rg|h1>.webp — лист 4×4 утопленных кнопок (как key_*.webp);
#   в live.json, phone.hi: s — масштаб, rect — участок в точках кадра стола, view — кадр 16 : 9, где телефон занимает 0,6 ширины, size — размер участка в точках,
#     ring, hs, keys — места частей в точках участка.
# Цифры экранчика лёгкая страница рисует сама по углам экранчика (они заданы долями кадра и от масштаба не зависят).
import sys, os, io, json, base64
from playwright.sync_api import sync_playwright
from PIL import Image, ImageFilter
import numpy as np
base, out = sys.argv[1], sys.argv[2]; SC = int(sys.argv[3]) if len(sys.argv) > 3 else 2; NH = int(sys.argv[4]) if len(sys.argv) > 4 else 16
man0 = json.load(open(os.path.join(out, 'lite.json'), encoding='utf-8')); FW, FH = man0['size']; OV = man0.get('over', [1, 1]); assert OV[0] > 1 or OV[1] > 1, 'нужен кадр с запасом (lite_export.py с mst)'
live = json.load(open(os.path.join(out, 'live.json'), encoding='utf-8')); assert live['size'] == [FW, FH] and 'phone' in live, 'сначала lite_live.py и lite_phone.py'
PH = live['phone']; HU = PH['hull']; pts = [q for k in HU['keys'] for q in k] + HU['hs0'] + HU['hs1']
bx = [min(q[0] for q in pts) - 30, min(q[1] for q in pts), max(q[0] for q in pts) + 30, max(q[1] for q in pts)]      # телефон в кадре стола (кнопки и трубка; корпус чуть шире)
vw = (bx[2] - bx[0]) / 0.6; vh = vw * 9 / 16; cx = (bx[0] + bx[2]) / 2; cy = (bx[1] + bx[3]) / 2; V = [round(cx - vw / 2), round(cy - vh / 2), round(cx + vw / 2), round(cy + vh / 2)]      # кадр 16 : 9: телефон — 0,6 ширины
rw = int(vw * 1.25 / 2 + 0.5) * 2; rh = int(vh * 1.25 / 2 + 0.5) * 2; x0 = int(min(max(0, cx - rw / 2), FW - rw)); y0 = int(min(max(0, cy - rh / 2), FH - rh)); R = [x0, y0, x0 + rw, y0 + rh]      # участок — с запасом на окна другой формы
HW, HH = rw * SC, rh * SC; reg = [R[0] / FW, R[1] / FH, R[2] / FW, R[3] / FH]; print('телефон', [round(v) for v in bx], 'кадр', V, 'участок', R, '→', HW, '×', HH, flush=True)
png = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB')
total = 0
def save(im, name, q=90):
    global total
    f = os.path.join(out, name); im.save(f, 'WEBP', quality=q, method=6, exact=True); total += os.path.getsize(f); print('  %s  %d×%d  %d КБ' % (name, im.width, im.height, os.path.getsize(f) // 1024), flush=True)
def bbox(a, b, thr):
    d = np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(axis=2) > thr; ys, xs = np.where(d)
    return None if not len(xs) else [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
def soft(a, b, thr=4, grow=13, blur=3):
    d = (np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(axis=2) > thr).astype(np.uint8) * 255
    return Image.fromarray(d, 'L').filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(blur))
def uni(a, b): return b if a is None else a if b is None else [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
def pad(r, p, w, h): return [max(0, r[0] - p), max(0, r[1] - p), min(w, r[2] + p), min(h, r[3] + p)]
for old in os.listdir(out):
    if old.startswith('ph2_'): os.remove(os.path.join(out, old))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': HW // 2, 'height': HH // 2}, device_scale_factor=1); msgs = []      # холст полной страницы вдвое крупнее окна
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + 'index.html?clean=1&view=desk&mst=%s,%s' % (OV[0], OV[1]), timeout=180000); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(4000)
    shot = lambda lamp, o: png(pg.evaluate('([l, o]) => window.__liteLive(l, o)', [lamp, dict(o, reg=reg)]))
    L2 = (('on', 1), ('off', 0)); mx = lambda a, b: int(np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max())
    for k in range(8):
        B = {n: shot(l, {}) for n, l in L2}; d = max(mx(shot(l, {}), B[n]) for n, l in L2); print('повтор кадра: наибольшая разница', d, flush=True)
        if d <= 2: break
        pg.wait_for_timeout(2500)
    assert d <= 2, 'кадр не повторяется'; assert B['on'].size == (HW, HH), (B['on'].size, HW, HH)
    for n, l in L2:      # участок должен совпасть с тем же местом кадра стола (тот сжат с потерями и мельче)
        f = os.path.join(out, 'room_%s.webp' % n)
        if os.path.exists(f): a = np.asarray(Image.open(f).convert('RGB').crop(R), np.int16); dd = np.abs(a - np.asarray(B[n].resize((rw, rh), Image.LANCZOS), np.int16)).max(axis=2); print('сверка с кадром стола, %s: средняя %.2f из 255, точек больше 12 — %.2f %%' % (n, dd.mean(), 100 * (dd > 12).mean()), flush=True)
        save(B[n], 'ph2_%s.webp' % n, 90)
    # ---- лампа вызова
    RG = {n: shot(l, {'lit': True}) for n, l in L2}; rr = None
    for n, l in L2: rr = uni(rr, bbox(RG[n], B[n], 3))
    rr = pad(rr, 24, HW, HH)
    for n, l in L2: save(RG[n].crop(rr), 'ph2_rg_%s.webp' % n, 90)
    # ---- трубка
    rhs = None
    for n, l in L2:
        for o in ({'hs': 1}, {'hs': 0.75}, {'hs': 0.5}, {'hs': 0.25}): rhs = uni(rhs, bbox(shot(l, o), B[n], 6))
    rhs = pad(rhs, 28 * SC, HW, HH); hw, hh = rhs[2] - rhs[0], rhs[3] - rhs[1]; hc = max(1, min(NH, 8192 // hw)); hr = (NH + hc - 1) // hc; print('трубка: участок', rhs, 'лист', hc, '×', hr, flush=True)
    miss = 0; UP = {}
    for n, l in L2:
        sheet = Image.new('RGBA', (hc * hw, hr * hh)); b0 = B[n].crop(rhs)
        for j in range(1, NH + 1):
            f = shot(l, {'hs': j / NH}); c = f.crop(rhs).convert('RGBA'); c.putalpha(soft(c.convert('RGB'), b0, 4, 13 * SC + 1, 3 * SC)); sheet.paste(c, (((j - 1) % hc) * hw, ((j - 1) // hc) * hh))
            if j in (NH // 2, NH): a = np.abs(np.asarray(f, np.int16) - np.asarray(B[n], np.int16)).max(axis=2); a[rhs[1]:rhs[3], rhs[0]:rhs[2]] = 0; miss = max(miss, int(a.max()))
            if j == NH: UP[n] = f
        save(sheet, 'ph2_hs_%s.webp' % n, 88)
    print('трубка: вне участка наибольшая разница', miss, flush=True)
    # ---- кнопки
    hx = lambda q: ((q[0] - R[0]) * SC, (q[1] - R[1]) * SC); kp = [hx(q) for k in HU['keys'] for q in k]
    pr = pad([int(min(q[0] for q in kp)), int(min(q[1] for q in kp)), int(max(q[0] for q in kp)) + 1, int(max(q[1] for q in kp)) + 1], 60 * SC, HW, HH)
    ST = (('h0', {}), ('rg', {'lit': True}), ('h1', {'hs': 1})); KF = {}; NK = len(HU['keys']); rk = [None] * NK
    for n, l in L2:
        for sn, so in ST:
            b0 = (B[n] if sn == 'h0' else RG[n] if sn == 'rg' else UP[n]).crop(pr)
            for c in range(1, NK + 1):
                f = shot(l, dict(so, key=c)).crop(pr); KF[(n, sn, c)] = f; r = bbox(f, b0, 4); assert r, ('кнопка не меняет кадр', n, sn, c); rk[c - 1] = uni(rk[c - 1], r)
        print('кнопки сняты:', n, flush=True)
    kw = max(r[2] - r[0] for r in rk) + 12 * SC; kh = max(r[3] - r[1] for r in rk) + 12 * SC; rects = []
    for r in rk: cxk, cyk = (r[0] + r[2]) // 2, (r[1] + r[3]) // 2; xk = min(max(0, cxk - kw // 2), pr[2] - pr[0] - kw); yk = min(max(0, cyk - kh // 2), pr[3] - pr[1] - kh); rects.append([xk, yk, xk + kw, yk + kh])
    for n, l in L2:
        for sn, so in ST:
            sheet = Image.new('RGB', (4 * kw, 4 * kh))
            for c in range(1, NK + 1): sheet.paste(KF[(n, sn, c)].crop(rects[c - 1]), (((c - 1) % 4) * kw, ((c - 1) // 4) * kh))
            save(sheet, 'ph2_key_%s_%s.webp' % (n, sn), 92)
    print('кнопки: клетка', kw, '×', kh, flush=True)
    pg.evaluate('window.__liteLive(1, {})'); print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
PH['hi'] = {'s': SC, 'rect': R, 'view': V, 'size': [HW, HH], 'ring': rr, 'hs': {'rect': rhs, 'cols': hc, 'rows': hr}, 'keys': {'rects': [[r[0] + pr[0], r[1] + pr[1], r[2] + pr[0], r[3] + pr[1]] for r in rects], 'cols': 4, 'rows': 4}}
open(os.path.join(out, 'live.json'), 'w', encoding='utf-8').write(json.dumps(live, ensure_ascii=False))
print('всего %.2f МБ' % (total / 1048576))
