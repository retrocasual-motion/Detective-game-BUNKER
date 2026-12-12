# lite_desk.py — свет стола для вещей, которые кладёт игра (итерация 47): карта света, глубина кадра, занятые места.
# Запуск: python tools/lite_desk.py <base_url> <папка lite> <папка для просмотра> [WxH окна, 1920x1080] [запас кадра, 1.35x1.2] [ширина карты, 384]
# Полная страница отдаёт (window.__liteDesk, window.__liteDeskDepth):
#   top — сколько света уходит от белого матового листа на столе (шейдер самого стола, запечённый свет; зерно запекания сглаживается здесь, 2,5 см);
#   dirs — то же для граней вверх / вправо / влево / к сидящему на высоте 4 см (свет подвижных вещей: живые источники с тенями и снимок комнаты);
#   visA, visB — свет одной лампы с тенями и без; high — высота стоящего на столе в нижних 3 см; глубину кадра стола без подвижных вещей.
# В папку lite ложится:
#   desk_on.png, desk_off.png — карта света, 3 × 2 участка (ряд 0 каждого участка — ближний край стола):
#       [ верх | вправо (+X) | влево (−X) ]
#       [ к сидящему (+Z) | доля света лампы | свободно (1) или занято (0) ]
#     яркости в том же виде, что свет доски (light_*.png): слева цвет, справа показатель. Боковые грани приведены к уровню верха:
#     грань = живой свет грани × (свет листа на столе / живой свет грани «вверх»), множитель сглажен — у верха и боков один масштаб;
#   desk_d.png — глубина кадра: красный и зелёный — старший и младший байт, расстояние = 0.2 + число / 65535 × 4 м; 65535 — пусто;
#   desk.json — границы стола, размеры карт, камера кадра.
import sys, os, json, base64
from playwright.sync_api import sync_playwright
from PIL import Image, ImageFilter
import numpy as np
base, out, view = sys.argv[1], sys.argv[2], sys.argv[3]; W, H = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else '1920x1080').split('x'))
OV = [float(v) for v in (sys.argv[5] if len(sys.argv) > 5 else '1.35x1.2').split('x')]; MST = OV[0] > 1 or OV[1] > 1; VW, VH = int(round(W * OV[0])), int(round(H * OV[1])); TW = int(sys.argv[6]) if len(sys.argv) > 6 else 384
os.makedirs(out, exist_ok=True); os.makedirs(view, exist_ok=True)
def exp_png(v):
    mx = np.maximum(v.max(axis=2), 1e-30); e = np.clip(np.ceil(np.log2(mx)), -127, 127); m = np.clip(np.rint(v / (2.0 ** e)[..., None] * 255), 0, 255).astype(np.uint8); eb = (e + 128).astype(np.uint8)
    return Image.fromarray(np.concatenate([m, np.repeat(eb[..., None], 3, axis=2)], axis=1), 'RGB')
def blur(a, r):      # размытие по Гауссу, края продолжаются
    n = int(3 * r); k = np.exp(-0.5 * (np.arange(-n, n + 1) / r) ** 2); k /= k.sum(); o = a.astype(np.float32)
    for ax in (0, 1):
        pad = [(0, 0)] * o.ndim; pad[ax] = (n, n); q = np.pad(o, pad, mode='edge'); o = sum(k[i] * np.take(q, range(i, i + o.shape[ax]), axis=ax) for i in range(2 * n + 1))
    return o
def calm(a, free, r):      # зерно запекания: среднее по свободным местам вокруг (занятые в него не входят). У края занятого места свет продолжается внутрь —
    f = free[..., None]; fw = blur(f, r); return np.where(fw > 0.02, blur(a * f, r) / np.maximum(fw, 1e-6), a).astype(np.float32)      # иначе лист у самой вещи брал бы с соседней точки карты темноту под ней
lum = lambda a: a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722
def show(a, k, name):      # просмотр: яркость × k, кривая 2,2; дальний край стола — сверху
    Image.fromarray((np.clip(a * k, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).save(os.path.join(view, name))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': VW, 'height': VH}, device_scale_factor=1); msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: msgs.append('pageerror: ' + str(e)))
    pg.goto(base + 'index.html?clean=1&view=desk' + ('&mst=%s,%s' % (OV[0], OV[1]) if MST else '')); pg.wait_for_function('window.__ready === true', timeout=60000); pg.wait_for_timeout(4000)
    info = None; total = 0
    for name, lamp in (('on', 1), ('off', 0)):
        d = pg.evaluate('window.__liteDesk(%d, %d)' % (lamp, TW))
        if not d: print('свет стола не выгружен'); sys.exit(1)
        w, h = d['w'], d['h']; arr = lambda t: np.frombuffer(base64.b64decode(t), dtype=np.float16).astype(np.float32).reshape(h, w, 3)
        top = arr(d['top']); dirs = {k: arr(v) for k, v in d['dirs'].items()}; va, vb = lum(arr(d['visA'])), lum(arr(d['visB'])); high = arr(d['high'])[..., 0]
        blk = high > d['y'] + 0.0015
        # занятое: на сантиметр шире (вещь не кладут вплотную) и без дыр — лампа снизу пустая, внутрь основания свет «с пола» не берётся
        for _ in range(2): q = np.pad(blk, 1, mode='edge'); blk = q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]
        out_ = np.zeros_like(blk); out_[0, :] = out_[-1, :] = out_[:, 0] = out_[:, -1] = True; out_ &= ~blk
        while True:
            q = np.pad(out_, 1, mode='constant'); n = (q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~blk
            if (n == out_).all(): break
            out_ = n
        free = out_.astype(np.float32)
        # масштаб живого света к свету листа на столе: сглаженное отношение, только по свободным местам (под вещами оба света — не свет листа)
        fw = blur(free[..., None], 5)[..., 0]; num = blur(top * free[..., None], 5); den = blur(dirs['py'] * free[..., None], 5); C = np.clip(num / np.maximum(den, 1e-6), 0.2, 5.0); C[fw < 0.05] = 1.0
        side = {k: calm(np.maximum(dirs[k] * C, 0), free, 3) for k in ('px', 'nx', 'pz')}
        # свет листа снят с запечённой карты стола, в ней зерно трассировки (±12 %): на дереве его не видно, на ровной коробке оно читалось как узор, стоящий на месте.
        # Свет меняется плавно — сглаживание на 2,5 см (5 точек карты) зерно убирает, тени от лампы и лотка остаются
        raw = top; top = calm(top, free, 5)
        vis = np.where(vb > 1e-3 * float(vb.max()), np.clip(va / np.maximum(vb, 1e-6), 0, 1), 1.0).astype(np.float32) if lamp else np.ones((h, w), np.float32); g3 = lambda a: np.repeat(a[..., None], 3, axis=2)      # за краем конуса лампы её света нет — доля там не нужна
        atlas = np.concatenate([np.concatenate([top, side['px'], side['nx']], axis=1), np.concatenate([side['pz'], g3(vis), g3(free)], axis=1)], axis=0)
        f = os.path.join(out, 'desk_%s.png' % name); exp_png(atlas).save(f, optimize=True); total += os.path.getsize(f)
        k = 0.8 / max(float(np.percentile(lum(top), 99.5)), 1e-6)
        for nm, a in (('top', top), ('py_live', dirs['py']), ('px', side['px']), ('nx', side['nx']), ('pz', side['pz']), ('nz_live', dirs['nz'])): show(a, k, 'desk_%s_%s.png' % (name, nm))
        show(g3(vis), 1, 'desk_%s_vis.png' % name); show(g3(free), 1, 'desk_%s_free.png' % name); show(np.clip(C / 2, 0, 1), 1, 'desk_%s_scale.png' % name)
        m = free > 0.5; q = lambda a: float(lum(a)[m].mean())
        deep = blur(free, 6) > 0.999; g0 = lambda a: lum(calm(a, free, 16)); hp = lambda a: 100 * float(np.sqrt((((lum(a) - g0(a)) / np.maximum(g0(a), 1e-6))[deep] ** 2).mean()))
        print('  зерно света листа (отличие от сглаженного на 8 см): снято %.1f %%, в карте %.1f %%' % (hp(raw), hp(top)))
        print('%s: карта %d×%d, стол x %.3f…%.3f, z %.3f…%.3f, отклонение места на карте света %.5f' % (name, w, h, *d['bb'], d['err']))
        print('  свободно %.1f %% стола; свет листа: средний %.4f, наибольший %.3f; живой свет вверх: средний %.4f (отношение %.2f); вправо %.4f, влево %.4f, к сидящему %.4f, к стене %.4f; файл %d КБ' % (100 * m.mean(), q(top), float(lum(top)[m].max()), q(dirs['py']), q(top) / max(q(dirs['py']), 1e-9), q(side['px']), q(side['nx']), q(side['pz']), q(dirs['nz'] * C), os.path.getsize(f) // 1024))
        info = {'bb': d['bb'], 'y': d['y'], 'hh': d['hh'], 'tile': [w, h], 'grid': [3, 2]}
    d = pg.evaluate('window.__liteDeskDepth(2)'); w, h = d['w'], d['h']; z = np.frombuffer(base64.b64decode(d['data']), dtype=np.float32).reshape(h, w); Z0, ZR = 0.2, 4.0
    u = np.where(z <= 0, 65535, np.clip(np.rint((z - Z0) / ZR * 65535), 0, 65534)).astype(np.uint16); im = np.zeros((h, w, 3), np.uint8); im[..., 0] = u >> 8; im[..., 1] = u & 255
    f = os.path.join(out, 'desk_d.png'); Image.fromarray(im, 'RGB').save(f, optimize=True); total += os.path.getsize(f)
    zz = z[z > 0]; print('глубина кадра %d×%d: %.2f…%.2f м, пусто %.1f %%, файл %d КБ' % (w, h, float(zz.min()), float(zz.max()), 100 * float((z <= 0).mean()), os.path.getsize(f) // 1024))
    Image.fromarray((np.clip(1 - (z - 0.5) / 2.5, 0, 1) * 255).astype(np.uint8)[::-1]).resize((w // 2, h // 2)).save(os.path.join(view, 'desk_depth.png'))
    info['depth'] = {'size': [w, h], 'z0': Z0, 'zr': ZR, 'cam': d['cam']}
    json.dump(info, open(os.path.join(out, 'desk.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('всего %.2f МБ; сообщения:' % (total / 1e6), [m for m in msgs if 'favicon' not in m][:6]); b.close()
