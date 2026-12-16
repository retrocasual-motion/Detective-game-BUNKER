# make_maps.py — карты чистового короба вещдоков «Изъятое при осмотре места» (вид W3, выбор автора 11.12) из фото граней NB3
# (prompts/EB_faces.md, EBF-1…8): выравнивание по контуру до точного размера → надписи вёрсткой → рельеф из яркости
# на двух масштабах → нормаль (OpenGL, +Y вверх) и шероховатость → один файл evbox.json (у страницы-артефакта предел числа файлов).
# Размер по игре (room/decor.ts SEIZED_BOX): 42 × 32 × 20 см. Тексты — те же, что на принятой болванке 3a (tools/box_dummy.py).
# Запуск:  python -E -P -X utf8 make_maps.py <папка gen с EBF-*.jpg> <папка out>
import sys, os, io, json, base64
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
gen, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
PX, PXL = 40, 80                                   # точек на сантиметр: картон и лента; ярлык (его читают)
W, D, H, LH, LO, R = 42.0, 32.0, 20.0, 7.5, 0.4, 0.45      # короб, высота крышки, свес крышки, радиус сгиба
LW, LD = W + 2 * LO, D + 2 * LO
TW, TC = 5.0, 5.6                                  # лента и ширина её карты (с запасом на неровный край)
LIDY = 0.2                                         # крышка лежит на 2 мм выше кромки стенок (толщина картона)
# путь ленты от нижнего конца на передней стенке до нижнего конца на задней, см (тот же расчёт — в evbox.js)
BR = 1.6                                           # мостик ленты через стык: от кромки крышки до стенки, по высоте
T_WALL = (H + LIDY - LH - BR) - 6.0                # по стенке: от 6 см над дном до начала мостика
T_BRIDGE = float(np.hypot(LO, BR)); T_RIM = LH - R; T_ARC = np.pi * R / 2; T_TOP = LD - 2 * R
T_S1 = T_WALL + T_BRIDGE + T_RIM + T_ARC; T_LEN = 2 * T_S1 + T_TOP
FONT = 'C:/Windows/Fonts/bahnschrift.ttf'; MARK = 'E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'
BLUE, INK, PEN, PRINT = (28, 52, 110), (38, 36, 34), (26, 30, 60), (232, 230, 222)
ROWS = [('Дело №', '09-1128', 0), ('Содержимое:', 'Изъятое при осмотре места · 5 предметов', 0), ('Дата изъятия:', '28.10.2009', 0), ('Изъял:', '', 1)]
# ярлыки остальных коробов бюро (тот же бланк Ф. ВД-1): тексты — из канона, новых нет. personal — файлы 40–46 пакета («28.10.2009 · изъяты…») и
# восемь пакетов (семеро и А. Коул, design/documents/tech/40-46_belongings_mechanic.md); papers — A-319 (отметка рукой «Не разбирали.» — рукой NB3, здесь её нет);
# bank — подпись короба в игре (hold/HeldScene.tsx: «Ячейка № 845 · вскрыта 17.11.2009»). Число — зерно росчерка-заглушки: подписывал один человек, росчерк один.
LABELS = {'label': (ROWS, 5), 'label_personal': ([('Дело №', '09-1128', 0), ('Содержимое:', 'Личные вещи · 8 пакетов', 0), ('Дата изъятия:', '28.10.2009', 0), ('Изъял:', '', 1)], 5),
          'label_papers': ([('Дело №', '09-1128', 0), ('Содержимое:', 'Бумаги объекта VL-31 · 9 пачек', 0), ('Дата изъятия:', '28–29.10.2009', 0), ('Изъял:', '', 1)], 5),
          'label_bank': ([('Дело №', '09-1128', 0), ('Содержимое:', 'Aspen Bank · ячейка № 845', 0), ('Дата вскрытия:', '17.11.2009', 0), ('Изъял:', '', 1)], 5)}
cm = lambda v, p=PX: int(round(v * p))


def bahn(sz, name='Condensed'):
    f = ImageFont.truetype(FONT, int(sz))
    try: f.set_variation_by_name(name)
    except Exception: pass
    return f


def read(n): return np.asarray(Image.open(os.path.join(gen, n)).convert('RGB'))


def parts(rgb, n=1):
    """n самых крупных вещей на сером фоне, сверху вниз: [(маска, рамка)], цвет фона."""
    f = rgb.astype(np.float32); b = 30
    bg = np.median(np.concatenate([f[:b].reshape(-1, 3), f[-b:].reshape(-1, 3), f[:, :b].reshape(-1, 3), f[:, -b:].reshape(-1, 3)]), 0)
    m = (np.abs(f - bg).max(2) > 24).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    k, lab, st, _ = cv2.connectedComponentsWithStats(m); idx = sorted(1 + np.argsort(-st[1:, cv2.CC_STAT_AREA])[:n], key=lambda i: st[i, cv2.CC_STAT_TOP]); res = []
    for i in idx:
        mm = (lab == i).astype(np.uint8); x, y, w, h = st[i, :4]; res.append((mm, (int(x), int(y), int(x + w), int(y + h))))
    return res, bg


def rbox(mm, box):
    """рамка по прямым краям: медиана края по средним 60 % строк и столбцов (махры на углах не в счёт)."""
    x0, y0, x1, y1 = box; ys = np.arange(int(y0 + 0.2 * (y1 - y0)), int(y0 + 0.8 * (y1 - y0))); xs = np.arange(int(x0 + 0.2 * (x1 - x0)), int(x0 + 0.8 * (x1 - x0)))
    L = np.median([np.where(mm[y] > 0)[0][0] for y in ys]); Rr = np.median([np.where(mm[y] > 0)[0][-1] for y in ys]) + 1
    T = np.median([np.where(mm[:, x] > 0)[0][0] for x in xs]); B = np.median([np.where(mm[:, x] > 0)[0][-1] for x in xs]) + 1
    return float(L), float(T), float(Rr), float(B)


def rectify(rgb, rb, wcm, hcm, bg, px=PX, inset=2.5, name=''):
    x0, y0, x1, y1 = rb; print('  %-10s рамка %4d %4d %4d %4d  стороны %.3f (надо %.3f)  %.1f точек/см в фото' % (name, x0, y0, x1, y1, (x1 - x0) / (y1 - y0), wcm / hcm, (x1 - x0) / wcm))
    Wp, Hp = cm(wcm, px), cm(hcm, px); src = np.float32([[x0 + inset, y0 + inset], [x1 - inset, y0 + inset], [x0 + inset, y1 - inset]]); dst = np.float32([[0, 0], [Wp, 0], [0, Hp]])
    img = cv2.warpAffine(rgb, cv2.getAffineTransform(src, dst), (Wp, Hp), flags=cv2.INTER_AREA if (x1 - x0) > Wp else cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    # остатки серого фона у самого края (махры, скруглённые углы) — закрасить соседним картоном
    f = img.astype(np.float32); near = (np.abs(f - bg).max(2) < 22).astype(np.uint8); band = np.zeros_like(near); b = 14; band[:b] = 1; band[-b:] = 1; band[:, :b] = 1; band[:, -b:] = 1
    hole = cv2.dilate(near & band, np.ones((5, 5), np.uint8))
    if hole.sum(): img = cv2.inpaint(img, hole, 5, cv2.INPAINT_TELEA)
    return img


def height_of(img, flat=None):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    b1, b2, b3 = cv2.GaussianBlur(g, (0, 0), 1.4), cv2.GaussianBlur(g, (0, 0), 4.5), cv2.GaussianBlur(g, (0, 0), 14)
    h = (g - b1) * 1.0 + (b1 - b2) * 1.0 + 0.45 * (b2 - b3)                 # волокно; гофр и вмятины; слабый крупный слой
    if flat is not None: h = h * (1 - flat)
    return h


def normal_of(h, k=3.0, flat=None):
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    if flat is not None: gx = gx * (1 - flat); gy = gy * (1 - flat)
    n = np.dstack([-gx * k, gy * k, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return ((n * 0.5 + 0.5) * 255).round().astype(np.uint8)


def rough_of(img, base=0.88, smooth=None, sm_r=0.6):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0; lo, far = cv2.GaussianBlur(g, (0, 0), 14), cv2.GaussianBlur(g, (0, 0), 120)
    pol = np.clip((far - lo) * 6, 0, 1); fib = np.clip((g - cv2.GaussianBlur(g, (0, 0), 2)) * 4, -0.05, 0.07); r = base - 0.16 * pol + fib      # затёртое и грязное — чуть глаже
    if smooth is not None: r = r * (1 - smooth) + (sm_r + fib * 0.4) * smooth
    return (np.clip(r, 0.3, 1) * 255).round().astype(np.uint8)


def ink(img, layer, k=0.93, wear=None):
    """печать на картоне: слой RGBA ложится с фактурой листа; wear — карта потёртости печати 0…1."""
    L = np.asarray(layer).astype(np.float32); a = cv2.GaussianBlur(L[:, :, 3] / 255.0, (0, 0), 0.6)[:, :, None] * k
    if wear is not None: a = a * (1 - wear[:, :, None])
    f = img.astype(np.float32); pap = f.mean(2, keepdims=True) / np.maximum(cv2.GaussianBlur(f.mean(2), (0, 0), 20)[:, :, None], 1)
    return np.clip(f * (1 - a) + L[:, :, :3] * pap * a, 0, 255).astype(np.uint8)


def scribble_pts(x, y, w, h, seed):
    """росчерк — рука, не текст (тот же, что на болванке); точки в сантиметрах."""
    rs = np.random.RandomState(seed); p1, p2, f = rs.rand() * 6.28, rs.rand() * 6.28, 4.5 + rs.rand() * 1.5; t = np.linspace(0, 1, 260)
    xs = x + w * (0.04 + 0.86 * t + 0.05 * np.sin(2 * np.pi * f * t + p1) * (1 - 0.5 * t)); ys = y + h * (0.52 - 0.4 * np.sin(2 * np.pi * f * t * (1 - 0.22 * t) + p2) * (1 - 0.62 * t) - 0.1 * t)
    tl = np.linspace(0, 1, 30); xs = np.concatenate([xs, xs[-1] + w * 0.1 * tl]); ys = np.concatenate([ys, ys[-1] - h * 0.16 * tl * tl]); return list(zip(xs.tolist(), ys.tolist()))      # петли с убывающим размахом и хвост


def stroke(size, pts_px, width_px, col=PEN):
    """линия ручки: слой RGBA со сглаживанием (рисуется вчетверо крупнее)."""
    S = 4; L = Image.new('L', (size[0] * S, size[1] * S), 0); d = ImageDraw.Draw(L); p = [(a * S, b * S) for a, b in pts_px]
    d.line(p, fill=255, width=max(2, int(round(width_px * S))), joint='curve')
    for a, b in (p[0], p[-1]): r = width_px * S / 2; d.ellipse((a - r, b - r, a + r, b + r), fill=255)
    a = L.resize(size, Image.LANCZOS); o = Image.new('RGBA', size, col + (0,)); o.putalpha(a); return o


def ao(img, occ, sig, k=0.3):
    """лёгкая тень у края наклеенного: лента и ярлык лежат на картоне отдельными деталями."""
    o = occ.astype(np.float32); s = cv2.GaussianBlur(o, (0, 0), sig); return np.clip(img.astype(np.float32) * (1 - k * s * (1 - o))[:, :, None], 0, 255).astype(np.uint8)      # только снаружи, у самого края


def worn(img, sides, kraft=(178, 150, 114), seed=1):
    """потёртые сгибы и кромки: маска от края (кодом — только маска), неровность — из самой фотографии. sides: 'l', 'r', 't', 'b' — у каких краёв."""
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = np.full((h, w), 1e9, np.float32)
    for s_, dist in (('l', xx), ('r', w - 1 - xx), ('t', yy), ('b', h - 1 - yy)):
        if s_ in sides: d = np.minimum(d, dist)
    d = d / PX                                                                               # сантиметры до ближайшего сгиба
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32); rs = np.random.RandomState(seed); big = cv2.resize(rs.rand(max(2, h // 90), max(2, w // 90)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    hp = np.clip((cv2.GaussianBlur(g, (0, 0), 3) - cv2.GaussianBlur(g, (0, 0), 14)) / 9.0, -1, 1)      # своя неровность листа
    reach = 0.22 + 0.5 * np.clip(big, 0, 1) ** 2 + 0.12 * hp                                 # где шире, где уже
    rub = np.clip(1 - d / np.maximum(reach, 0.05), 0, 1) ** 1.6                              # протёртость у самого сгиба: белый слой сошёл до картона
    grime = np.clip(1 - d / 2.2, 0, 1) ** 2 * (0.6 + 0.4 * big)                              # затёртость и грязь от рук в паре сантиметров
    f = img.astype(np.float32) * (1 - 0.13 * grime)[:, :, None]; f = f * (1 - 0.62 * rub)[:, :, None] + np.array(kraft, np.float32) * (0.62 * rub)[:, :, None]
    return np.clip(f, 0, 255).astype(np.uint8)


PACK, META = {}, {'dims_cm': [W, D, H], 'lid_h_cm': LH, 'lid_over_cm': LO, 'fold_r_cm': R, 'lid_up_cm': LIDY, 'px_per_cm': PX}


def save(arr, name, q=90, alpha=None, half=False):
    if name.endswith('_n'): q = 80
    if name.endswith('_r'): q = 72
    if half: arr = cv2.resize(arr, (arr.shape[1] // 2, arr.shape[0] // 2), interpolation=cv2.INTER_AREA)
    a = arr if alpha is None else np.dstack([arr, (np.clip(alpha, 0, 1) * 255).round().astype(np.uint8)])
    im = Image.fromarray(a); p = os.path.join(out, name + '.webp'); im.save(p, quality=q, method=6); PACK[name] = 'data:image/webp;base64,' + base64.b64encode(open(p, 'rb').read()).decode('ascii'); return os.path.getsize(p)


def med(img, m=None): return [int(v) for v in np.median((img if m is None else img[m]).reshape(-1, 3), 0)]


# ---------------------------------------------------------------- длинная стенка (EBF-1): перёд; зад — она же зеркально
print('стенки')
rgb = read('EBF-1b.jpg'); (pm, pb), bg = parts(rgb)[0][0], parts(rgb)[1]; wl = rectify(rgb, rbox(pm, pb), W, H, bg, name='длинная')
sig_f = scribble_pts(W / 2 - 5.5, LH + 3.2, 11, 2.6, 9)                                   # росчерк поперёк ленты на передней стенке, см от левого верхнего угла стенки
occ = np.zeros(wl.shape[:2], np.uint8); occ[cm(H - 6.0 - T_WALL) - 20:cm(H - 6.0) - 24, cm(W / 2 - TW / 2):cm(W / 2 + TW / 2)] = 1      # у рваного нижнего конца ленты прямой тени нет
hh = height_of(wl); save(normal_of(hh), 'wall_n', 92); save(rough_of(wl), 'wall_r', 86)
wl = worn(wl, 'lrb', seed=3); wlf = ink(ao(wl, occ, 2.5), stroke((wl.shape[1], wl.shape[0]), [(a * PX, b * PX) for a, b in sig_f], 0.075 * PX), 0.9); save(wlf, 'wall_front_a'); save(ao(wl, occ, 2.5), 'wall_back_a')
print('   цвет ниже крышки', med(wl[cm(9):cm(18)]), 'под крышкой', med(wl[cm(1):cm(6)]))
# ---------------------------------------------------------------- короткая стенка с прорезью (EBF-2)
rgb = read('EBF-2b.jpg'); (pm, pb), bg = parts(rgb)[0][0], parts(rgb)[1]; ws = rectify(rgb, rbox(pm, pb), D, H, bg, name='короткая')
g = cv2.cvtColor(ws, cv2.COLOR_RGB2GRAY); dk = (g < 62).astype(np.uint8); dk[:, :cm(D / 2 - 7)] = 0; dk[:, cm(D / 2 + 7):] = 0; dk[:cm(LH + 0.5)] = 0; dk[cm(LH + 7):] = 0
dk = cv2.morphologyEx(dk, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); k, lab, st, _ = cv2.connectedComponentsWithStats(dk); i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); hm = (lab == i).astype(np.uint8); hx, hy, hw, hhh = st[i, :4]
print('   прорезь %.1f × %.1f см, центр %.1f см от левого края, %.1f см от верха (болванка: 9 × 3, %.1f, %.1f)' % (hw / PX, hhh / PX, (hx + hw / 2) / PX, (hy + hhh / 2) / PX, D / 2, LH + 3.4))
al = 1 - cv2.GaussianBlur(hm.astype(np.float32), (0, 0), 0.8); near = cv2.dilate(hm, np.ones((9, 9), np.uint8)).astype(np.float32); near = cv2.GaussianBlur(near, (0, 0), 1.5)
hh = height_of(ws, near); save(normal_of(hh, flat=near), 'side_n', 92); save(rough_of(ws), 'side_r', 86); ws = worn(ws, 'lrb', seed=4); save(ws, 'side_a', alpha=al)
save(np.dstack([(al * 255).astype(np.uint8)] * 3), 'side_hole', 80)                       # маска прорези для внутренней стенки
cnt = max(cv2.findContours(hm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0, :].astype(np.float32); cnt = cnt[::max(1, len(cnt) // 72)]
META['hole_cm'] = [[round(float(a) / PX - D / 2, 3), round(H - float(b) / PX, 3)] for a, b in cnt]      # контур прорези: вдоль стенки от её середины, высота от дна
print('   цвет ниже крышки', med(ws[cm(9):cm(18), :cm(8)]))
# ---------------------------------------------------------------- верх крышки (EBF-3)
print('крышка')
rgb = read('EBF-3b.jpg'); (pm, pb), bg = parts(rgb)[0][0], parts(rgb)[1]; tp = rectify(rgb, rbox(pm, pb), LW, LD, bg, name='верх')
LBX, LBY, LBW, LBH = LW / 2 + 3.4, LD - 11.8, 17.0, 8.6                                      # ярлык на крышке: левый верхний угол от левого дальнего угла крышки
sig_t = scribble_pts(LW / 2 - 6, LD / 2 + 3, 12, 2.6, 4)                                    # росчерк поперёк ленты на крышке
occ = np.zeros(tp.shape[:2], np.uint8); occ[:, cm(LW / 2 - TW / 2):cm(LW / 2 + TW / 2)] = 1; cv2.rectangle(occ, (cm(LBX) + 3, cm(LBY) + 3), (cm(LBX + LBW) - 3, cm(LBY + LBH) - 3), 1, -1)
hh = height_of(tp); save(normal_of(hh), 'top_n', 92); save(rough_of(tp), 'top_r', 86)
tp = worn(tp, 'lrtb', seed=5); tpa = ao(tp, occ, 2.5); peel = np.zeros(tp.shape[:2], np.float32); cv2.circle(peel, (cm(LBX + LBW - 0.5), cm(LBY + LBH - 0.5)), cm(0.75), 1.0, -1); peel = cv2.GaussianBlur(peel, (0, 0), cm(0.28))     # тень под отошедшим углом ярлыка
tpa = np.clip(tpa.astype(np.float32) * (1 - 0.24 * peel)[:, :, None], 0, 255).astype(np.uint8)
save(ink(tpa, stroke((tp.shape[1], tp.shape[0]), [(a * PX, b * PX) for a, b in sig_t], 0.075 * PX), 0.9), 'top_a'); print('   цвет', med(tp))
META['label_cm'] = [LBX - LW / 2, LBY - LD / 2, LBW, LBH]                                    # от середины крышки: x, z левого дальнего угла; ширина, глубина
# ---------------------------------------------------------------- борта крышки с синей полосой (EBF-4): длинный и короткий
rgb = read('EBF-4b.jpg'); ps, bg = parts(rgb, 2)
for (pm, pb), wcm, nm in ((ps[0], LW, 'rim_long'), (ps[1], LD, 'rim_short')):
    rm = rectify(rgb, rbox(pm, pb), wcm, LH, bg, name=nm); f = rm.astype(np.float32); bl = ((f[:, :, 2] > f[:, :, 0] * 1.35) & (f[:, :, 2] > 50)).astype(np.uint8); rows = np.where(bl.mean(1) > 0.6)[0]; by0, by1 = rows[0], rows[-1] + 1
    print('   полоса %.2f…%.2f см (болванка 1,6…5,4), синий' % (by0 / PX, by1 / PX), med(rm, bl > 0))
    edge = cv2.GaussianBlur((cv2.dilate(bl, np.ones((7, 7), np.uint8)) - cv2.erode(bl, np.ones((7, 7), np.uint8))).astype(np.float32), (0, 0), 1.5)
    hh = height_of(rm, edge); save(normal_of(hh, flat=edge), nm + '_n', 92)
    occ = np.zeros(rm.shape[:2], np.uint8)
    if nm == 'rim_long': occ[:, cm(LW / 2 - TW / 2):cm(LW / 2 + TW / 2)] = 1
    rm = worn(rm, 'lrtb', seed=6 + len(nm)); ra = ao(rm, occ, 2.5)
    if nm == 'rim_long':      # надпись на полосе — слева от ленты, целиком (на болванке её конец уходил под ленту)
        x0, x1 = 2.2, LW / 2 - TW / 2 - 1.3; T = 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ'; fs = cm(1.5); d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
        while d0.textlength(T, font=bahn(fs, 'SemiBold Condensed')) > cm(x1 - x0): fs -= 1
        L = Image.new('RGBA', (rm.shape[1], rm.shape[0]), PRINT + (0,)); ImageDraw.Draw(L).text((cm(x0), (by0 + by1) / 2), T, font=bahn(fs, 'SemiBold Condensed'), fill=PRINT + (255,), anchor='lm')
        g = cv2.cvtColor(rm, cv2.COLOR_RGB2GRAY).astype(np.float32); loc = cv2.GaussianBlur(g, (0, 0), 6); wear = np.clip((g - loc) / 22.0, 0, 1) * 0.8      # где синяя краска стёрта до картона — стёрта и белая
        print('   надпись на полосе: кегль %.2f см, до %.1f см (лента с %.1f см)' % (fs / PX, x0 + d0.textlength(T, font=bahn(fs, 'SemiBold Condensed')) / PX, LW / 2 - TW / 2))
        save(ink(ra, L, 0.9, wear), 'rim_front_a'); save(ink(ra, L, 0.9, wear), 'rim_back_a')
    else: save(ra, 'rim_side_a')
    save(rough_of(rm, smooth=cv2.GaussianBlur(bl.astype(np.float32), (0, 0), 1.0), sm_r=0.74), nm + '_r', 86)
# ---------------------------------------------------------------- лента (EBF-5): две полосы → одна карта во весь путь
print('лента: путь %.2f см (стенка %.2f, мостик %.2f, борт %.2f, сгиб %.2f, верх %.2f)' % (T_LEN, T_WALL, T_BRIDGE, T_RIM, T_ARC, T_TOP))
rgb = read('EBF-5b.jpg'); ps, bg = parts(rgb, 2); strips = []
for mm, (x0, y0, x1, y1) in ps:
    wpx = float(np.median(mm[y0:y1, int(x0 + 0.2 * (x1 - x0)):int(x0 + 0.8 * (x1 - x0))].sum(0))); k = PX * TW / wpx; pad = 24
    c = rgb[y0 - pad:y1 + pad, x0 - pad:x1 + pad]; m = mm[y0 - pad:y1 + pad, x0 - pad:x1 + pad]; sz = (int(round(c.shape[1] * k)), int(round(c.shape[0] * k)))
    c = cv2.resize(c, sz, interpolation=cv2.INTER_AREA); m = cv2.resize(m.astype(np.float32), sz, interpolation=cv2.INTER_AREA); print('   полоса %.1f × %.1f см' % ((x1 - x0) * k / PX, wpx * k / PX)); strips.append((c, m))
Hp, Wp, half, ov = cm(T_LEN), cm(TC), cm(T_LEN / 2), cm(2.0); tape = np.zeros((Hp, Wp, 3), np.float32); ta = np.zeros((Hp, Wp), np.float32); wsum = np.zeros((Hp, Wp), np.float32)
def lay(c, m, bottom):
    """полоса встаёт вертикально, по середине карты; bottom — её левый конец внизу (нижний конец ленты на передней стенке), иначе вверху."""
    c = np.rot90(c, 1 if bottom else -1); m = np.rot90(m, 1 if bottom else -1); cols = np.where(m.sum(0) > m.shape[0] * 0.5)[0]; cx = (cols[0] + cols[-1] + 1) / 2
    rows = np.where(m.sum(1) > 4)[0]; r0, r1 = rows[0], rows[-1] + 1; c = c[r0:r1]; m = m[r0:r1]; n = half + ov
    if bottom: c, m, y = c[-n:], m[-n:], Hp - n
    else: c, m, y = c[:n], m[:n], 0
    x = int(round(Wp / 2 - cx)); xa, xb = max(0, x), min(Wp, x + c.shape[1]); wgt = np.ones(n, np.float32); ramp = np.linspace(0, 1, 2 * ov)
    if bottom: wgt[:2 * ov] = ramp
    else: wgt[-2 * ov:] = ramp[::-1]
    tape[y:y + n, xa:xb] += c[:, xa - x:xb - x].astype(np.float32) * wgt[:, None, None]; ta[y:y + n, xa:xb] += m[:, xa - x:xb - x] * wgt[:, None]; wsum[y:y + n, xa:xb] += wgt[:, None]
lay(*strips[0], True); lay(*strips[1], False); tape = (tape / np.maximum(wsum, 1e-3)[:, :, None]).clip(0, 255).astype(np.uint8); ta = ta / np.maximum(wsum, 1e-3)
ta = np.clip((cv2.GaussianBlur(ta, (0, 0), 0.7) - 0.35) / 0.3, 0, 1); solid = (ta > 0.5).astype(np.uint8)
far = cv2.dilate(solid, np.ones((9, 9), np.uint8)); tape = cv2.inpaint(tape, ((far > 0) & (cv2.erode(solid, np.ones((3, 3), np.uint8)) == 0)).astype(np.uint8), 4, cv2.INPAINT_TELEA); tape[far == 0] = med(tape, solid > 0)     # цвет за краем — от ленты
print('   цвет ленты', med(tape, solid > 0))
row = lambda s: (T_LEN - s) * PX                                                           # строка карты по пути s (см от нижнего конца на передней стенке); низ карты — передняя стенка
hh = height_of(tape); save(normal_of(hh, 3.5, flat=1 - cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 2)), 'tape_n', 92)
# надпись — только на верхней части (над крышкой), одной фразой целиком; на коротких концах надписи нет (слово не рвётся на стыке крышки)
T = 'ОПЕЧАТАНО · ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ'; fs = cm(TW * 0.5); d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
while d0.textlength(T, font=bahn(fs, 'Bold Condensed')) > cm(T_TOP - 3.0): fs -= 1
band = Image.new('RGBA', (cm(T_TOP), Wp), (244, 240, 232, 0)); ImageDraw.Draw(band).text((band.size[0] / 2, Wp / 2), T, font=bahn(fs, 'Bold Condensed'), fill=(244, 240, 232, 255), anchor='mm'); band = band.rotate(90, expand=True)
L = Image.new('RGBA', (Wp, Hp), (244, 240, 232, 0)); L.alpha_composite(band, (0, int(round(row(T_S1 + T_TOP))))); print('   надпись на ленте: кегль %.2f см' % (fs / PX))
g = cv2.cvtColor(tape, cv2.COLOR_RGB2GRAY).astype(np.float32); wear = np.clip(np.abs(g - cv2.GaussianBlur(g, (0, 0), 5)) / 26.0, 0, 1) * 0.7      # на морщинах краска надписи слезла
tp2 = ink(tape, L, 0.92, wear)
for pts, fx, fs_ in ((sig_f, lambda a: a - W / 2 + TC / 2, lambda b: (H - b) - 6.0), (sig_t, lambda a: a - LW / 2 + TC / 2, lambda b: T_S1 + (LD - R - b))):      # росчерки: те же линии, что на картоне
    tp2 = ink(tp2, stroke((Wp, Hp), [(fx(a) * PX, row(fs_(b))) for a, b in pts], 0.075 * PX), 0.9)
save(tp2, 'tape_a', alpha=ta); META['tape'] = {'len_cm': T_LEN, 'wall_cm': T_WALL, 'bridge_cm': T_BRIDGE, 'rim_cm': T_RIM, 'arc_cm': T_ARC, 'top_cm': T_TOP, 'map_w_cm': TC, 'w_cm': TW, 'wall_from_cm': 6.0}
# ---------------------------------------------------------------- ярлык (EBF-6): чистая пожелтевшая наклейка + вёрстка
print('ярлык')
rgb = read('EBF-6b.jpg'); (pm, pb), bg = parts(rgb)[0][0], parts(rgb)[1]; rb = rbox(pm, pb); lb = rectify(rgb, rb, LBW, LBH, bg, PXL, 1.0, 'ярлык'); x0, y0, x1, y1 = rb
la = cv2.warpAffine(pm.astype(np.float32), cv2.getAffineTransform(np.float32([[x0 + 1, y0 + 1], [x1 - 1, y0 + 1], [x0 + 1, y1 - 1]]), np.float32([[0, 0], [lb.shape[1], 0], [0, lb.shape[0]]])), (lb.shape[1], lb.shape[0]), flags=cv2.INTER_AREA)
la = np.clip((cv2.GaussianBlur(la, (0, 0), 1.0) - 0.35) / 0.3, 0, 1); c = lambda v: cm(v, PXL)
for name_, (rows_, seed_) in LABELS.items():
    L = Image.new('RGBA', (lb.shape[1], lb.shape[0]), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = c(0.6); y = c(0.45)
    mk = Image.open(MARK).convert('RGBA'); hmk = c(1.5); mk = mk.resize((int(mk.width * hmk / mk.height), hmk), Image.LANCZOS); L.alpha_composite(mk, (x, y)); tx = x + mk.width + c(0.35)
    d.text((tx, y + c(0.05)), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=bahn(c(0.48), 'SemiBold Condensed'), fill=BLUE + (255,)); d.text((tx, y + c(0.68)), 'ВЕЩЕСТВЕННЫЕ ДОКАЗАТЕЛЬСТВА', font=bahn(c(0.82), 'Bold Condensed'), fill=INK + (255,)); y += c(1.95)
    d.line((x, y, c(LBW) - x, y), fill=BLUE + (255,), width=max(3, c(0.05))); y += c(0.3); hand = None
    for k_, v_, hnd in rows_:
        d.text((x, y), k_, font=bahn(c(0.46)), fill=(96, 92, 88, 255)); kx = x + d.textlength(k_ + '  ', font=bahn(c(0.46)))
        if hnd: hand = [(kx / PXL + a, (y - c(0.15)) / PXL + b) for a, b in scribble_pts(0, 0, 3.2, 0.8, seed_)]
        else: d.text((kx, y - c(0.1)), v_, font=bahn(c(0.62), 'SemiBold Condensed'), fill=INK + (255,))
        y += c(0.92); d.line((x, y - c(0.14), c(LBW) - x, y - c(0.14)), fill=(150, 146, 136, 255), width=max(1, c(0.02)))
    d.text((c(LBW) - x - d.textlength('Ф. ВД-1', font=bahn(c(0.34))), c(LBH) - c(0.6)), 'Ф. ВД-1', font=bahn(c(0.34)), fill=(120, 116, 110, 255))
    lba = ink(lb, L, 0.9); lba = ink(lba, stroke((lb.shape[1], lb.shape[0]), [(a * PXL, b * PXL) for a, b in hand], 0.06 * PXL), 0.9)
    far = cv2.dilate((la > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8)); lba[far == 0] = med(lb, la > 0.9); save(lba, name_ + '_a', 92, alpha=la)
save(normal_of(height_of(lb), 1.2), 'label_n', 90); print('   цвет', med(lb, la > 0.9))
# ---------------------------------------------------------------- нутро (EBF-7): дно изнутри; стенки и испод крышки — участки того же крафта
print('нутро и дно')
rgb = read('EBF-7b.jpg'); (pm, pb), bg = parts(rgb)[0][0], parts(rgb)[1]; ins = rectify(rgb, rbox(pm, pb), W, D, bg, name='нутро')
save(ins, 'inside_a', 88); save(normal_of(height_of(ins), 2.6), 'inside_n', 90, half=True)
kl = ins[cm(1.2):cm(1.2) + cm(12.5), cm(0.6):cm(0.6) + cm(40.8)]; save(kl, 'kraft_a', 88); save(normal_of(height_of(kl), 2.6), 'kraft_n', 90, half=True); print('   крафт', med(kl))      # чистый участок без клапанов и скотча: на стенки изнутри
rgb = read('EBF-8b.jpg'); (pm, pb), bg = parts(rgb)[0][0], parts(rgb)[1]; bt = rectify(rgb, rbox(pm, pb), W, D, bg, name='дно')
save(bt, 'bottom_a', 88); save(normal_of(height_of(bt)), 'bottom_n', 90, half=True); print('   цвет дна', med(bt))
META['kraft_rgb'] = med(kl); PACK['meta'] = META
json.dump(PACK, open(os.path.join(out, 'evbox.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('карты:', ' '.join('%s %d' % (f[:-5], os.path.getsize(os.path.join(out, f)) // 1024) for f in sorted(os.listdir(out)) if f.endswith('.webp')))
print('evbox.json %.2f МБ' % (os.path.getsize(os.path.join(out, 'evbox.json')) / 1e6))
