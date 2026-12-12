# lite_fly.py — подлёт камеры к телефону для лёгкой страницы (lite.html): опорные кадры пути стол → телефон и живой телефон в конечной позе.
# Запуск (после lite_export.py, lite_live.py, lite_phone.py, lite_inbox.py): python tools/lite_fly.py <base_url> <папка lite> [K — шагов пути, 8] [сетка глубины, 648x324] [крупность последнего кадра к кадру стола, 0.75] [N — шагов подъёма трубки, 16]
# В игре камера подлетает к телефону сама (game-web/src/room/camera.ts, phonePose): 600 мс, глаз по прямой, наклон до 58°. Полная страница (index.html) умеет то же
# (goPhone, phPose) и отдаёт опорные кадры: window.__litePath(лампа, i, K, сетка…, 'phone') — кадр i из K+1 (0 — стол, K — у телефона), глубина в узлах сетки, маска «перед стеной».
# В папку ложится (всё — на оба состояния лампы, on/off; лёгкая грузит это следом за остальным):
#   fly_<on|off>_<i>.webp — опорные кадры 1…K (промежуточные — вдвое мельче кадра стола, с запасом обзора; последний — в «крупность» раз от кадра стола: в нём игрок набирает номер);
#   fd_<i>.png — глубина кадров 0…K (красный и зелёный — старший и младший байт обратного расстояния, синий — узел на разрыве глубины); fm_<i>.png — что стоит перед стеной;
#   lq_<t0|t1|rg|dk|hs|ib|led>_<on|off>_<i>.webp — живые части на опорных кадрах: лоток дисковода выдвинут (без диска / с диском), лампа вызова, диск на столе, снятая трубка,
#     лист «Входящие» на 0…6 писем, огонёк привода (только там, где часть видна и меняет кадр);
#   ph3_rg_<on|off>.webp, ph3_hs_<on|off>.webp (лист кадров подъёма трубки, с прозрачностью), ph3_key_<on|off>_<h0|rg|h1>.webp (лист 4×4 утопленных кнопок) — телефон в последнем кадре.
#   lite.json, fly: K, grid, dz, frames, poses (desk, phone), near, far, mask, size — размер промежуточных кадров, end — размер последнего.
#   live.json, fly: on/off — участки частей по кадрам; lcd — углы экранчика по кадрам; phone — телефон в последнем кадре (ring, hs, keys — в точках последнего кадра; hull — контуры для щелчка в точках кадра стола).
import sys, os, io, json, base64
from playwright.sync_api import sync_playwright
from PIL import Image, ImageFilter
import numpy as np
base, out = sys.argv[1], sys.argv[2]; K = int(sys.argv[3]) if len(sys.argv) > 3 else 8; GX, GY = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else '648x324').split('x'))
ES = float(sys.argv[5]) if len(sys.argv) > 5 else 0.75; NH = int(sys.argv[6]) if len(sys.argv) > 6 else 16; ZN, ZF = 0.1, 12.0
man0 = json.load(open(os.path.join(out, 'lite.json'), encoding='utf-8')); FW, FH = man0['size']; OV = man0.get('over', [1, 1]); assert OV[0] > 1 or OV[1] > 1, 'нужен кадр с запасом (lite_export.py с mst)'
live = json.load(open(os.path.join(out, 'live.json'), encoding='utf-8')); assert live['size'] == [FW, FH] and 'phone' in live, 'сначала lite_live.py и lite_phone.py'
NS = live['inbox']['n'] if 'inbox' in live else 0; PW, PH = FW // 2, FH // 2; EW, EH = int(FW * ES / 2 + 0.5) * 2, int(FH * ES / 2 + 0.5) * 2; SZ = lambda i: (EW, EH) if i == K else (PW, PH)
png = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB')
total = 0
def save(im, name, q=90):
    global total
    f = os.path.join(out, name); im.save(f, 'WEBP', quality=q, method=6, exact=True); total += os.path.getsize(f); print('  %s  %d×%d  %d КБ' % (name, im.width, im.height, os.path.getsize(f) // 1024), flush=True)
def save_png(im, name):
    global total
    f = os.path.join(out, name); im.save(f, optimize=True); total += os.path.getsize(f)
def bbox(a, b, thr):
    d = np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(axis=2) > thr; ys, xs = np.where(d)
    return None if not len(xs) else [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
def soft(a, b, thr=4, grow=13, blur=3):
    d = (np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(axis=2) > thr).astype(np.uint8) * 255
    return Image.fromarray(d, 'L').filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(blur))
def uni(a, b): return b if a is None else a if b is None else [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
def pad(r, p, w, h): return [max(0, r[0] - p), max(0, r[1] - p), min(w, r[2] + p), min(h, r[3] + p)]
def edges(dv):      # узел на разрыве глубины: сосед заметно ближе или дальше
    pd = np.pad(dv, 1, mode='edge'); e = np.zeros(dv.shape, bool); near = dv.copy()
    for dy in (0, 1, 2):
        for dx in (0, 1, 2):
            o = pd[dy:dy + dv.shape[0], dx:dx + dv.shape[1]]; e |= np.abs(o - dv) / np.maximum(o, dv) > 0.06; near = np.maximum(near, o)
    return e, near
for old in os.listdir(out):
    if old.startswith(('fly_', 'fd_', 'fm_', 'lq_', 'ph3_', 'ph2_')): os.remove(os.path.join(out, old))      # ph2_ — прежний крупный вид (приближение кадра), его заменяет подлёт
fly = {'K': K, 'grid': [GX, GY], 'dz': [1 / ZF, 1 / ZN - 1 / ZF], 'frames': [], 'size': [PW, PH], 'end': [EW, EH]}; LF = {'on': {}, 'off': {}, 'lcd': {}}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': FW // 2, 'height': FH // 2}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + 'index.html?clean=1&view=desk&mst=%s,%s' % (OV[0], OV[1]), timeout=180000); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(4000)
    def shot(lamp, o, i):
        im = png(pg.evaluate('([l, o, i, K]) => window.__liteLive(l, o, i, K)', [lamp, dict(o, route='phone'), i, K])); assert im.size == (FW, FH), im.size
        return im.resize(SZ(i), Image.LANCZOS)
    L2 = (('on', 1), ('off', 0)); mx = lambda a, b: int(np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max())
    for k in range(8):      # страница после загрузки ещё досчитывает карты: ждём, пока кадр не станет повторяться
        B = {n: shot(l, {}, K) for n, l in L2}; d = max(mx(shot(l, {}, K), B[n]) for n, l in L2); print('повтор кадра: наибольшая разница', d, flush=True)
        if d <= 2: break
        pg.wait_for_timeout(2500)
    assert d <= 2, 'кадр не повторяется'
    # ---- опорные кадры: цвет на оба состояния лампы, глубина и маска — один раз
    for n, l in L2:
        for i in range(K + 1):
            d = pg.evaluate('window.__litePath(%d, %d, %d, %d, %d, %s, "phone")' % (l, i, K, GX, GY, 'true' if l else 'false')); im = png(d.pop('color'))
            if i > 0: save(im.resize(SZ(i), Image.LANCZOS), 'fly_%s_%d.webp' % (n, i), 90 if i == K else 86)
            if 'depth' in d:
                g = d['depth']; z = np.frombuffer(base64.b64decode(g['data']), dtype=np.float32).reshape(g['h'], g['w'])[::-1]; z = np.where(z > 0, z, ZF); dv = 1.0 / np.clip(z, ZN, ZF)
                edge, near = edges(dv); dv = np.where(edge, near, dv); edge, near = edges(dv)
                v = np.clip(np.rint((dv - fly['dz'][0]) / fly['dz'][1] * 65535), 0, 65535).astype(np.uint32); save_png(Image.fromarray(np.stack([(v >> 8).astype(np.uint8), (v & 255).astype(np.uint8), (edge * 255).astype(np.uint8)], axis=2), 'RGB'), 'fd_%d.png' % i)
                m = d['mask']; mk = np.frombuffer(base64.b64decode(m['data']), dtype=np.uint8).reshape(m['h'], m['w'])[::-1]; save_png(Image.fromarray(mk, 'L'), 'fm_%d.png' % i); fly['mask'] = [m['w'], m['h']]
                fly['frames'].append({'e': d['e'], **d['cam']}); fly.update({'near': d['near'], 'far': d['far'], 'poses': d['poses']})
                q = d.get('lcd')
                if i > 0 and q and all(-0.2 < c[0] < 1.2 and -0.2 < c[1] < 1.2 and c[2] > 0 for c in q): LF['lcd'][str(i)] = q
                print('  кадр %d: глубина %.2f…%.2f м, на разрыве %.1f %% узлов, перед стеной %.1f %% кадра' % (i, float(z.min()), float(z.max()), 100 * edge.mean(), 100 * (mk > 127).mean()), flush=True)
    # ---- живые части на опорных кадрах: участками
    BK = {}; UP = {}; RGK = {}
    for n, l in L2:
        for i in range(1, K + 1):
            w, h = SZ(i); b0 = shot(l, {}, i); e = {}; P = 14 if i < K else 24
            if i == K: BK[n] = b0
            for key, o, thr in (('t0', {'out': 1}, 5), ('t1', {'out': 1, 'disc': True}, 5), ('dk', {'dk': 1}, 4), ('led', {'led': True}, 3)) + ((('rg', {'lit': True}, 2),) if i < K else ()):
                f = shot(l, o, i); r = bbox(f, b0, thr)
                if r and (r[2] - r[0]) * (r[3] - r[1]) > 30: r = pad(r, P, w, h); e[key] = r; save(f.crop(r), 'lq_%s_%s_%d.webp' % (key, n, i), 88)
            if i < K:
                f = shot(l, {'hs': 1}, i); r = bbox(f, b0, 4)
                if r and (r[2] - r[0]) * (r[3] - r[1]) > 30: r = pad(r, P, w, h); e['hs'] = r; c = f.crop(r).convert('RGBA'); c.putalpha(soft(c.convert('RGB'), b0.crop(r), 4, 7, 2)); save(c, 'lq_hs_%s_%d.webp' % (n, i), 88)
            if NS and bbox(shot(l, {'inbox': 0}, i), b0, 4):
                fs = [shot(l, {'inbox': s}, i) for s in range(NS)]; q = None
                for f in fs: q = uni(q, bbox(f, b0, 4))
                if q and (q[2] - q[0]) * (q[3] - q[1]) > 30:
                    q = pad(q, 10, w, h); e['ib'] = q; sheet = Image.new('RGB', (NS * (q[2] - q[0]), q[3] - q[1]))
                    for s in range(NS): sheet.paste(fs[s].crop(q), (s * (q[2] - q[0]), 0))
                    save(sheet, 'lq_ib_%s_%d.webp' % (n, i), 88)
            if e: LF[n][str(i)] = e
            print('части: лампа %s, кадр %d — %s' % (n, i, ', '.join(sorted(e)) or 'нет'), flush=True)
    # ---- телефон в последнем кадре: лампа вызова, трубка, кнопки
    S2 = EW / FW; rr = None
    for n, l in L2: RGK[n] = shot(l, {'lit': True}, K); rr = uni(rr, bbox(RGK[n], BK[n], 3))
    rr = pad(rr, 24, EW, EH)
    for n, l in L2: save(RGK[n].crop(rr), 'ph3_rg_%s.webp' % n, 90)
    rhs = None
    for n, l in L2:
        for o in ({'hs': 1}, {'hs': 0.75}, {'hs': 0.5}, {'hs': 0.25}): rhs = uni(rhs, bbox(shot(l, o, K), BK[n], 6))
    rhs = pad(rhs, 40, EW, EH); hw, hh = rhs[2] - rhs[0], rhs[3] - rhs[1]; hc = max(1, min(NH, 8192 // hw)); hr = (NH + hc - 1) // hc; print('трубка: участок', rhs, 'лист', hc, '×', hr, flush=True)
    miss = 0
    for n, l in L2:
        sheet = Image.new('RGBA', (hc * hw, hr * hh)); b0 = BK[n].crop(rhs)
        for j in range(1, NH + 1):
            f = shot(l, {'hs': j / NH}, K); c = f.crop(rhs).convert('RGBA'); c.putalpha(soft(c.convert('RGB'), b0, 4, 21, 5)); sheet.paste(c, (((j - 1) % hc) * hw, ((j - 1) // hc) * hh))
            if j in (NH // 2, NH): a = np.abs(np.asarray(f, np.int16) - np.asarray(BK[n], np.int16)).max(axis=2); a[rhs[1]:rhs[3], rhs[0]:rhs[2]] = 0; miss = max(miss, int(a.max()))
            if j == NH: UP[n] = f
        save(sheet, 'ph3_hs_%s.webp' % n, 88)
    print('трубка: вне участка наибольшая разница', miss, flush=True)
    geo = pg.evaluate('window.__litePhone("phone")'); assert geo, 'телефона в сцене нет'; kp = [(q[0] * EW, q[1] * EH) for k in geo['keys'] for q in k]
    pr = pad([int(min(q[0] for q in kp)), int(min(q[1] for q in kp)), int(max(q[0] for q in kp)) + 1, int(max(q[1] for q in kp)) + 1], 80, EW, EH)
    ST = (('h0', {}), ('rg', {'lit': True}), ('h1', {'hs': 1})); KF = {}; NK = len(geo['keys']); rk = [None] * NK
    for n, l in L2:
        for sn, so in ST:
            b0 = (BK[n] if sn == 'h0' else RGK[n] if sn == 'rg' else UP[n]).crop(pr)
            for c in range(1, NK + 1):
                f = shot(l, dict(so, key=c), K).crop(pr); KF[(n, sn, c)] = f; r = bbox(f, b0, 4); assert r, ('кнопка не меняет кадр', n, sn, c); rk[c - 1] = uni(rk[c - 1], r)
        print('кнопки сняты:', n, flush=True)
    kw = max(r[2] - r[0] for r in rk) + 20; kh = max(r[3] - r[1] for r in rk) + 20; rects = []
    for r in rk: cxk, cyk = (r[0] + r[2]) // 2, (r[1] + r[3]) // 2; xk = min(max(0, cxk - kw // 2), pr[2] - pr[0] - kw); yk = min(max(0, cyk - kh // 2), pr[3] - pr[1] - kh); rects.append([xk, yk, xk + kw, yk + kh])
    for n, l in L2:
        for sn, so in ST:
            sheet = Image.new('RGB', (4 * kw, 4 * kh))
            for c in range(1, NK + 1): sheet.paste(KF[(n, sn, c)].crop(rects[c - 1]), (((c - 1) % 4) * kw, ((c - 1) // 4) * kh))
            save(sheet, 'ph3_key_%s_%s.webp' % (n, sn), 92)
    print('кнопки: клетка', kw, '×', kh, flush=True)
    pg.evaluate('window.__liteLive(1, {})'); print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
px = lambda q: [round(q[0] * FW, 1), round(q[1] * FH, 1)]
LF['phone'] = {'n': NH, 'ring': rr, 'hs': {'rect': rhs, 'cols': hc, 'rows': hr}, 'keys': {'rects': [[r[0] + pr[0], r[1] + pr[1], r[2] + pr[0], r[3] + pr[1]] for r in rects], 'cols': 4, 'rows': 4},
               'hull': {'keys': [[px(q) for q in k] for k in geo['keys']], 'hs0': [px(q) for q in geo['hs0']], 'hs1': [px(q) for q in geo['hs1']]}, 'lcd': geo['lcd']}
man0['fly'] = fly; live['fly'] = LF; live['phone'].pop('hi', None)
open(os.path.join(out, 'lite.json'), 'w', encoding='utf-8').write(json.dumps(man0, ensure_ascii=False)); open(os.path.join(out, 'live.json'), 'w', encoding='utf-8').write(json.dumps(live, ensure_ascii=False))
print('всего %.2f МБ' % (total / 1048576)); print('FLY DONE')
