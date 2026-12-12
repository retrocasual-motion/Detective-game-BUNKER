# lite_live.py — выгрузка живых частей стола для лёгкой страницы (lite.html): цепочка лампы, лоток дисковода, лампа вызова телефона.
# Запуск (после lite_export.py, тот же размер окна): python tools/lite_live.py <base_url> <папка lite> [WxH окна, 1920x1080] [N — шагов хода лотка, 20]
# После него — tools/lite_phone.py (телефон): этот сценарий пишет live.json заново, без раздела phone.
# Полная страница (index.html) отдаёт кадр до плёнки в заданном виде (window.__liteLive): здесь из кадров режутся участки, которые меняются.
# В папку ложится (всё — на оба состояния лампы, on/off):
#   tray_<on|off>_<d0|d1>.webp — лист кадров лотка: N шагов выезда (огонёк горит), без диска и с диском; led_<on|off>.webp — огонёк у закрытого лотка;
#   ring_<on|off>.webp — участок с горящей лампой вызова; chain_bg_<on|off>.webp — участок у лампы без цепочки; chain_fg_<on|off>.png — сама цепочка,
#   вытянутая до щелчка, с прозрачным фоном; lp_<t0|t1|rg>_<on|off>_<i>.webp — те же состояния (лоток выдвинут без диска / с диском, лампа вызова) на опорных
#   кадрах пути к доске, чтобы открытый лоток в переходе не менялся; live.json — где что лежит в кадре.
#   Диск (итерация 38): кадры снимаются без него; disc_<on|off>.webp — участок «диск лежит на столе» (с тенью), lp_dk_… — он же на опорных кадрах пути;
#   в листах лотка d1 лежит настоящий диск; в live.json — disc: участок и числа комнаты (место на столе, место на лотке, высоты переноса).
import sys, os, io, json, base64, math
from playwright.sync_api import sync_playwright
from PIL import Image, ImageFilter
import numpy as np
base, out = sys.argv[1], sys.argv[2]; W, H = (int(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080').split('x')); N = int(sys.argv[4]) if len(sys.argv) > 4 else 20
man0 = json.load(open(os.path.join(out, 'lite.json'), encoding='utf-8')); K = man0['path']['K'] if 'path' in man0 else 0; FW, FH = man0['size']
OV = man0.get('over', [1, 1]); MST = OV[0] > 1 or OV[1] > 1; VW, VH = int(round(W * OV[0])), int(round(H * OV[1]))      # запас кадра — тот же, что у lite_export.py (lite.json: over)
png = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB')
total = 0
def save(im, name, q=90):
    global total
    f = os.path.join(out, name)
    if name.endswith('.png'): im.save(f, optimize=True)
    else: im.save(f, 'WEBP', quality=q, method=6)
    total += os.path.getsize(f); print('  %s  %d×%d  %d КБ' % (name, im.width, im.height, os.path.getsize(f) // 1024), flush=True)
def bbox(a, b, thr):
    d = np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(axis=2) > thr; ys, xs = np.where(d)
    return None if not len(xs) else [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
def uni(a, b): return b if a is None else a if b is None else [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
def pad(r, p, w, h): return [max(0, r[0] - p), max(0, r[1] - p), min(w, r[2] + p), min(h, r[3] + p)]
man = {'size': [FW, FH], 'n': N}
for old in os.listdir(out):
    if old.startswith(('tray_', 'led_', 'ring_', 'chain_', 'lp_', 'disc_')) or old == 'live.json': os.remove(os.path.join(out, old))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': VW, 'height': VH}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + 'index.html?clean=1&view=desk' + ('&mst=%s,%s' % (OV[0], OV[1]) if MST else '')); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(4000)
    def shot(lamp, o, i=0):
        im = png(pg.evaluate('([l, o, i, K]) => window.__liteLive(l, o, i, K)', [lamp, o, i, K]))
        return im.resize((im.width // 2, im.height // 2), Image.LANCZOS) if i else im
    L2 = (('on', 1), ('off', 0)); mx = lambda a, b: int(np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max())
    for k in range(8):      # страница после загрузки ещё досчитывает карты: ждём, пока кадр не станет повторяться (лампу при этом переключаем туда и обратно)
        B = {n: shot(l, {}) for n, l in L2}; d = max(mx(shot(l, {}), B[n]) for n, l in L2); print('повтор кадра: наибольшая разница', d, flush=True)
        if d <= 2: break
        pg.wait_for_timeout(2500)
    assert d <= 2, 'кадр не повторяется'; assert B['on'].size == (FW, FH), (B['on'].size, FW, FH)
    # ---- лоток: участок — всё, что меняется у выдвинутого лотка, на полпути и от огонька
    rt = None; rl = None; hit = None
    for n, l in L2:
        for o in ({'out': 1, 'disc': True}, {'out': 1}, {'out': 0.5, 'disc': True, 'led': True}, {'out': 0.25, 'led': True}): rt = uni(rt, bbox(shot(l, o), B[n], 16))      # порог высокий: слабые отсветы в стакане и на столе в участок не идут, край участка сходит на нет
        f = shot(l, {'led': True}); rl = uni(rl, bbox(f, B[n], 5)); rt = uni(rt, rl)
        if n == 'on': hit = bbox(shot(l, {'out': 1}), B[n], 16)
    rt = pad(rt, 56, FW, FH); rl = pad(rl, 14, FW, FH); tw, th = rt[2] - rt[0], rt[3] - rt[1]; cols = max(1, min(N, 8000 // tw)); rows = (N + cols - 1) // cols; assert tw * th < 1200 * 900 and rows * th < 16000, ('участок лотка слишком велик', rt); print('лоток: участок', rt, 'огонёк', rl, 'лист', cols, '×', rows, flush=True)
    miss = 0
    for n, l in L2:
        save(shot(l, {'led': True}).crop(rl), 'led_%s.webp' % n, 92)
        for d in (0, 1):
            sheet = Image.new('RGB', (cols * tw, rows * th))
            for j in range(1, N + 1):
                f = shot(l, {'out': j / N, 'disc': bool(d), 'led': True}); sheet.paste(f.crop(rt), (((j - 1) % cols) * tw, ((j - 1) // cols) * th))
                if j in (N // 3, N):      # вне участка кадр должен совпасть с исходным (кроме шума)
                    a = np.abs(np.asarray(f, np.int16) - np.asarray(B[n], np.int16)).max(axis=2); a[rt[1]:rt[3], rt[0]:rt[2]] = 0; miss = max(miss, int(a.max()))
            save(sheet, 'tray_%s_d%d.webp' % (n, d), 90)
    print('лоток: вне участка наибольшая разница', miss, flush=True)
    man['tray'] = {'rect': rt, 'cols': cols, 'rows': rows, 'led': rl, 'hit': hit}
    # ---- диск на столе: участок с диском и его тенью
    geo = pg.evaluate('window.__liteDisc ? window.__liteDisc() : null')
    if geo:
        rd = None; DKF = {}
        for n, l in L2: DKF[n] = shot(l, {'dk': 1}); rd = uni(rd, bbox(DKF[n], B[n], 20))      # порог высокий, как у лотка: слабые отсветы белого диска в стекле и на блоке в участок не идут
        rd = pad(rd, 24, FW, FH); geo['rect'] = rd; man['disc'] = geo; print('диск: участок', rd, flush=True)
        for n, l in L2: save(DKF[n].crop(rd), 'disc_%s.webp' % n, 93)
    # ---- лампа вызова
    rr = None; R = {}
    for n, l in L2: R[n] = shot(l, {'lit': True}); rr = uni(rr, bbox(R[n], B[n], 2))
    rr = pad(rr, 24, FW, FH); man['ring'] = {'rect': rr}
    for n, l in L2: save(R[n].crop(rr), 'ring_%s.webp' % n, 92)
    # ---- цепочка: участок без неё и сама она (вытянутая до щелчка) с прозрачным фоном
    c = pg.evaluate('window.__liteChain()'); mk = np.asarray(png(c['mask']).convert('L'), np.float32) / 255.0; ys, xs = np.where(mk > 0.5); mb = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
    pts = np.array(c['pts']); ky, ay = np.polyfit(pts[:, 0], pts[:, 2] * FH, 1); kx, ax = np.polyfit(pts[:, 0], pts[:, 1] * FW, 1); man['tray']['btn'] = [c['btn'][0] * FW, c['btn'][1] * FH]
    NC = {n: shot(l, {'noChain': True}) for n, l in L2}; rc = list(mb)
    for n, l in L2: rc = uni(rc, bbox(B[n], NC[n], 10))
    sw = int(math.ceil(0.17 * (c['len'] + c['travel']) * ky)) + 14; rc = [max(0, rc[0] - sw), max(0, rc[1] - 8), min(FW, rc[2] + sw), min(FH, rc[3] + 22)]
    al = Image.fromarray((np.clip(mk, 0, 1) * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(0.6))
    for n, l in L2:
        save(NC[n].crop(rc), 'chain_bg_%s.webp' % n, 94); f = shot(l, {'pull': 1}).convert('RGBA'); f.putalpha(al); save(f.crop(rc), 'chain_fg_%s.png' % n)
    man['chain'] = {'rect': rc, 'rim': mb[1], 'tip': mb[3], 'ax': float(ax), 'kx': float(kx), 'ay': float(ay), 'ky': float(ky), 'len': c['len'], 'vis': c['vis'], 'travel': c['travel']}
    print('цепочка: участок', rc, 'силуэт', mb, 'точек на метр %.0f' % ky, flush=True)
    # ---- опорные кадры пути: те же состояния участками
    if K:
        man['path'] = {'size': [FW // 2, FH // 2], 'on': {}, 'off': {}}
        for n, l in L2:
            for i in range(1, K + 1):
                b0 = shot(l, {}, i); e = {}
                for key, o, thr in (('t0', {'out': 1}, 5), ('t1', {'out': 1, 'disc': True}, 5), ('rg', {'lit': True}, 2)) + ((('dk', {'dk': 1}, 4),) if geo else ()):
                    f = shot(l, o, i); r = bbox(f, b0, thr)
                    if r and (r[2] - r[0]) * (r[3] - r[1]) > 30: r = pad(r, 14, b0.width, b0.height); e[key] = r; save(f.crop(r), 'lp_%s_%s_%d.webp' % (key, n, i), 88)
                if e: man['path'][n][str(i)] = e
    pg.evaluate('window.__liteLive(1, {})'); print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
f = os.path.join(out, 'live.json'); open(f, 'w', encoding='utf-8').write(json.dumps(man, ensure_ascii=False)); total += os.path.getsize(f)
print('всего %.2f МБ' % (total / 1048576))
