# lite_inbox.py — выгрузка лотка «Входящие» для лёгкой страницы (lite.html): вид лотка с 0…6 письмами.
# Запуск (после lite_export.py, lite_live.py и lite_phone.py, тот же размер окна): python tools/lite_inbox.py <base_url> <папка lite> [WxH окна, 1920x1080]
# Полная страница (index.html) отдаёт кадр до плёнки с заданным числом писем (window.__liteLive: inbox) и контур лотка (window.__liteInbox).
# В папку ложится (всё — на оба состояния лампы, on/off):
#   inbox_<on|off>.webp — лист из 7 клеток в ряд: лоток с 0, 1, … 6 письмами (участок — всё, что меняется: листы, их тени на дне и стенках лотка);
#   lp_ib_<on|off>_<i>.webp — такой же лист на опорных кадрах пути к доске (пока лоток в кадре);
#   в live.json добавляется inbox: участок, контур лотка (для щелчка), сколько писем в исходном кадре (base).
import sys, os, io, json, base64
from playwright.sync_api import sync_playwright
from PIL import Image, ImageFilter
import numpy as np
base, out = sys.argv[1], sys.argv[2]; W, H = (int(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '1920x1080').split('x')); NS = 7
man0 = json.load(open(os.path.join(out, 'lite.json'), encoding='utf-8')); K = man0['path']['K'] if 'path' in man0 else 0; FW, FH = man0['size']
live = json.load(open(os.path.join(out, 'live.json'), encoding='utf-8')); assert live['size'] == [FW, FH], 'live.json снят для другого кадра: сначала lite_live.py'
OV = man0.get('over', [1, 1]); MST = OV[0] > 1 or OV[1] > 1; VW, VH = int(round(W * OV[0])), int(round(H * OV[1]))
png = lambda u: Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB')
total = 0
def save(im, name, q=90):
    global total
    f = os.path.join(out, name); im.save(f, 'WEBP', quality=q, method=6, exact=True); total += os.path.getsize(f); print('  %s  %d×%d  %d КБ' % (name, im.width, im.height, os.path.getsize(f) // 1024), flush=True)
def bbox(a, b, thr):
    d = np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max(axis=2) > thr; d &= np.asarray(Image.fromarray(d.astype(np.uint8) * 255).filter(ImageFilter.BoxBlur(2))) >= 60      # точка в счёт, только если рядом (5×5) изменилось ещё хотя бы пять: редкие точки шума по всему столу (до 7 уровней) участок больше не растягивают
    xs = np.where(d.sum(axis=0) >= 3)[0]; ys = np.where(d.sum(axis=1) >= 3)[0]      # одиночные точки шума участок не растягивают: в счёт идут столбцы и строки, где изменилось хотя бы три точки
    return None if not len(xs) or not len(ys) else [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
def uni(a, b): return b if a is None else a if b is None else [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
def pad(r, p, w, h): return [max(0, r[0] - p), max(0, r[1] - p), min(w, r[2] + p), min(h, r[3] + p)]
def cross(a, b): return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
for old in os.listdir(out):
    if old.startswith(('inbox_', 'lp_ib_')): os.remove(os.path.join(out, old))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': VW, 'height': VH}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + 'index.html?clean=1&view=desk' + ('&mst=%s,%s' % (OV[0], OV[1]) if MST else ''), timeout=180000); pg.wait_for_function('window.__ready === true', timeout=180000); pg.wait_for_timeout(4000)
    def shot(lamp, o, i=0):
        im = png(pg.evaluate('([l, o, i, K]) => window.__liteLive(l, o, i, K)', [lamp, o, i, K]))
        return im.resize((im.width // 2, im.height // 2), Image.LANCZOS) if i else im
    L2 = (('on', 1), ('off', 0)); mx = lambda a, b: int(np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).max())
    for k in range(8):      # страница после загрузки ещё досчитывает карты: ждём, пока кадр не станет повторяться
        B = {n: shot(l, {}) for n, l in L2}; d = max(mx(shot(l, {}), B[n]) for n, l in L2); print('повтор кадра: наибольшая разница', d, flush=True)
        if d <= 2: break
        pg.wait_for_timeout(2500)
    assert d <= 2, 'кадр не повторяется'; assert B['on'].size == (FW, FH), (B['on'].size, FW, FH)
    geo = pg.evaluate('window.__liteInbox()'); assert geo, 'лотка с письмами в сцене нет'; BASE = geo['base']
    # ---- у стола: участок — всё, что меняется от числа писем; вне участка кадр обязан совпасть с исходным
    F = {(n, s): shot(l, {'inbox': s}) for n, l in L2 for s in range(NS)}; r = None
    for k in F: r = uni(r, bbox(F[k], B[k[0]], 4))
    r = pad(r, 14, FW, FH); miss = 0
    for k in F: a = np.abs(np.asarray(F[k], np.int16) - np.asarray(B[k[0]], np.int16)).max(axis=2); a[r[1]:r[3], r[0]:r[2]] = 0; miss = max(miss, int(a.max()))
    same = max(mx(F[(n, BASE)], B[n]) for n, l in L2); print('лоток: участок', r, '; вне участка наибольшая разница', miss, '; состояние', BASE, 'против исходного кадра', same, flush=True); assert same <= 2, 'в исходном кадре не %d письма' % BASE
    oth = {'лоток дисковода': live['tray']['rect'], 'лампа вызова': live['ring']['rect'], 'цепочка': live['chain']['rect']}
    if live.get('disc'): oth['диск'] = live['disc']['rect']
    if live.get('phone'): oth['трубка'] = live['phone']['hs']['rect']
    for nm, q in oth.items(): assert not cross(r, q), ('участок писем заходит на участок другой живой части', nm, r, q)
    w, h = r[2] - r[0], r[3] - r[1]
    for n, l in L2:
        sheet = Image.new('RGB', (NS * w, h))
        for s in range(NS): sheet.paste(F[(n, s)].crop(r), (s * w, 0))
        save(sheet, 'inbox_%s.webp' % n, 92)
    ib = {'n': NS, 'base': BASE, 'rect': r, 'hull': [[round(q[0] * FW, 1), round(q[1] * FH, 1)] for q in geo['hull']]}
    # ---- опорные кадры пути: тот же лист участком, пока лоток виден
    if K:
        P = live.setdefault('path', {'size': [FW // 2, FH // 2], 'on': {}, 'off': {}})
        for i in range(1, K + 1):
            for n, l in L2:
                b0 = shot(l, {}, i); fs = [shot(l, {'inbox': s}, i) for s in range(NS)]; q = None; e = P[n].setdefault(str(i), {}); e.pop('ib', None)
                for f in fs: q = uni(q, bbox(f, b0, 4))
                if q and (q[2] - q[0]) * (q[3] - q[1]) > 30:
                    q = pad(q, 10, b0.width, b0.height); e['ib'] = q; sheet = Image.new('RGB', (NS * (q[2] - q[0]), q[3] - q[1]))
                    for s in range(NS): sheet.paste(fs[s].crop(q), (s * (q[2] - q[0]), 0))
                    save(sheet, 'lp_ib_%s_%d.webp' % (n, i), 88)
                if not e: P[n].pop(str(i))
    pg.evaluate('window.__liteLive(1, {})'); print('сообщения:', [m for m in msgs if 'favicon' not in m][:6]); b.close()
live['inbox'] = ib; open(os.path.join(out, 'live.json'), 'w', encoding='utf-8').write(json.dumps(live, ensure_ascii=False))
print('всего %.2f МБ' % (total / 1048576))
