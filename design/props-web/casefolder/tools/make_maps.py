# make_maps.py — карты папки дела из фотографий NB3 (FD-2 лицо, FD-3 оборот, FD-4 торец, FD-7 изнанка передней обложки).
#
# Порядок (как у ноутбука 47, laptop47/tools/make_maps.py): фото строго в лоб на сером фоне →
#   1) найти обложку по насыщенности (картон и ткань цветные, фон и закладка — нет), выровнять по её краю
#      и привести к точному размеру 24 × 30,5 см;
#   2) альфа — по настоящему контуру фото (замятые углы остаются), цвет за контуром дотянут от края;
#   3) надписи наклейки и закладки — вёрсткой по канону (A-285), шрифт бюро, поверх чистой бумаги с фото;
#   4) рельеф — из яркости на двух масштабах (волокно, плетение ткани), ступенька наклейки; нормаль — из рельефа
#      (OpenGL, +Y вверх); шероховатость — картон 0,86, ткань 0,93, наклейка 0,6, залоснённые места глаже;
#   5) торец — полосы картона и листов из FD-4.
# Запуск:  python make_maps.py <gen_dir> <out_dir>      → <out_dir>/full и <out_dir>/low
import sys, os, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

gen, out = sys.argv[1], sys.argv[2]
CW, CH = 0.240, 0.305                       # обложка, м
PX = 2048 / 24.0                            # точек на см в полном наборе
W, H = 2048, int(round(30.5 * PX))          # 2048 × 2603
TABCM = 1.6                                 # полоса закладки за краем обложки, см
TW = int(round(TABCM * PX))
SECTIONS = ['Протоколы опроса', 'Осмотр места происшествия', 'Документация объекта и программы']
BLUE, INK = (28, 52, 110), (38, 34, 30)
FONT = 'C:/Windows/Fonts/bahnschrift.ttf'
MARK = 'E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'


def bahn(sz, name='Bold Condensed'):
    f = ImageFont.truetype(FONT, int(round(sz)))
    try: f.set_variation_by_name(name)
    except Exception: pass
    return f


def read(f): return cv2.imread(f, cv2.IMREAD_COLOR)[:, :, ::-1].copy()


def solid(rgb, paper=True):
    """картон (цветной и не тёмный), ткань (синее преобладает), по желанию — светлая бумага; тень под папкой — не вещь."""
    f = rgb.astype(np.float32); mx, mn = f.max(2), f.min(2); s = (mx - mn) / np.maximum(mx, 1); lum = f.mean(2)
    m = ((s > 0.22) & (lum > 88)) | ((f[:, :, 2] > f[:, :, 0] * 1.2) & (f[:, :, 2] > 30))
    if paper: m = m | (lum > 128 + 45)
    return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))           # нити ткани тёмные — закрыть просветы


def sat_mask(rgb):
    m = solid(rgb, False); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = (lab == k).astype(np.uint8)
    ff = m.copy(); cv2.floodFill(ff, None, (0, 0), 2); return ((ff != 2) | (m > 0)).astype(np.uint8)          # наклейка внутри — залита


def cover_box(m):
    cols, rows = m.mean(0), m.mean(1); xs, ys = np.where(cols > 0.6)[0], np.where(rows > 0.6)[0]; return xs[0], ys[0], xs[-1] + 1, ys[-1] + 1


def rectify(rgb, tab_side):
    """обложка → W × H; полоса закладки шириной TW со стороны tab_side ('r' | 'l'). Возврат: rgb, mask (вся вещь)."""
    m = sat_mask(rgb); x0, y0, x1, y1 = cover_box(m)
    ys = np.arange(int(y0 + 0.15 * (y1 - y0)), int(y0 + 0.85 * (y1 - y0)))                      # наклон — по прямому краю у корешка
    side = [np.where(m[y] > 0)[0] for y in ys]; ex = np.array([(s[0] if tab_side == 'r' else s[-1]) for s in side], np.float32)
    a = np.polyfit(ys, ex, 1)[0]; ang = np.degrees(np.arctan(a))
    if abs(ang) > 0.03:
        M = cv2.getRotationMatrix2D(((x0 + x1) / 2, (y0 + y1) / 2), -ang, 1.0); rgb = cv2.warpAffine(rgb, M, (rgb.shape[1], rgb.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        m = sat_mask(rgb); x0, y0, x1, y1 = cover_box(m)
    kx, ky = W / (x1 - x0), H / (y1 - y0); t = TW / kx
    sx0, sx1 = (x0, x1 + t) if tab_side == 'r' else (x0 - t, x1)
    src = np.float32([[sx0, y0], [sx1, y0], [sx0, y1]]); dst = np.float32([[0, 0], [W + TW, 0], [0, H]])
    A = cv2.getAffineTransform(src, dst); img = cv2.warpAffine(rgb, A, (W + TW, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    print('  box', (x0, y0, x1, y1), 'наклон %.3f°' % ang, 'масштаб %.3f × %.3f' % (kx, ky))
    return img


def thing_mask(img):
    """вся вещь (обложка + закладка) на сером фоне: цветное или заметно светлее фона."""
    m = solid(img); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = (lab == k).astype(np.uint8)
    ff = m.copy(); cv2.floodFill(ff, None, (W + TW - 1, H // 2) if m[H // 2, W + TW - 1] == 0 else (0, 0), 2)
    return ((ff != 2) | (m > 0)).astype(np.uint8)


def pad_colour(img, m, r=14):
    """цвет за контуром — от края вещи, чтобы серый фон не лез в кромку при сжатии и мипах."""
    inv = (m == 0).astype(np.uint8); band = cv2.dilate(m, np.ones((2 * r + 1, 2 * r + 1), np.uint8)) & inv
    er = cv2.erode(m, np.ones((5, 5), np.uint8)); hole = ((er == 0) & ((band > 0) | (m > 0))).astype(np.uint8)
    o = cv2.inpaint(img, hole, 5, cv2.INPAINT_TELEA); far = (cv2.dilate(m, np.ones((2 * r + 1, 2 * r + 1), np.uint8)) == 0)
    mean = img[er > 0].mean(0); o[far] = mean; return o


def alpha_of(m):
    a = cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), 1.2); return np.clip((a - 0.25) / 0.5, 0, 1)


def label_box(img):
    """чистая наклейка на обложке: светлая и неяркая по цвету область внутри картона."""
    f = img[:, :W].astype(np.float32); mx, mn = f.max(2), f.min(2); s = (mx - mn) / np.maximum(mx, 1)
    m = ((s < 0.13) & (f.mean(2) > 190)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); x, y, w, h = st[k, :4]; return (x, y, w, h), (lab == k).astype(np.uint8)


def ink(img, layer):
    """печать на бумаге: слой RGBA накладывается с учётом фактуры листа (тёмное остаётся темнее в тенях бумаги)."""
    L = np.asarray(layer).astype(np.float32); a = cv2.GaussianBlur(L[:, :, 3] / 255.0, (0, 0), 0.7)[:, :, None] * 0.93
    f = img.astype(np.float32); pap = f.mean(2, keepdims=True) / np.maximum(cv2.GaussianBlur(f.mean(2), (0, 0), 25)[:, :, None], 1)
    return np.clip(f * (1 - a) + L[:, :, :3] * pap * a, 0, 255).astype(np.uint8)


def label_layer(box, sec, size):
    x, y, w, h = box; s = w / 14.0                                         # точек на см наклейки (она 14 × 8 см)
    L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); cm = lambda v: v * s
    mk = Image.open(MARK).convert('RGBA'); mh = int(cm(2.5)); mk = mk.resize((round(mk.size[0] * mh / mk.size[1]), mh), Image.LANCZOS); L.alpha_composite(mk, (int(x + cm(1.9) - mk.size[0] / 2), int(y + cm(0.75))))
    d.text((x + cm(3.6), y + cm(1.55)), 'МАТЕРИАЛЫ ДЕЛА', font=bahn(cm(0.95)), fill=BLUE + (255,), anchor='lm')
    d.text((x + cm(3.6), y + cm(2.6)), 'Окружное бюро расследований округа Блэквуд', font=bahn(cm(0.6), 'Condensed'), fill=BLUE + (255,), anchor='lm')
    d.line((x + cm(0.7), y + cm(3.7), x + w - cm(0.7), y + cm(3.7)), fill=BLUE + (255,), width=max(2, int(cm(0.06))))
    d.text((x + cm(0.9), y + cm(4.65)), 'Дело № 09-1128', font=bahn(cm(0.8), 'Condensed'), fill=INK + (255,), anchor='lm')
    fs = cm(1.0)
    while max(d.textlength(q, font=bahn(fs)) for q in SECTIONS) > w - cm(1.8): fs -= 1      # один кегль на все три папки
    d.text((x + cm(0.9), y + cm(5.75)), sec, font=bahn(fs), fill=INK + (255,), anchor='lm')
    d.text((x + cm(1.6), y + cm(6.9)), 'Передано специалисту 16.11.2009', font=bahn(cm(0.66), 'Condensed'), fill=INK + (255,), anchor='lm')
    return L


# перечень листов раздела на изнанке обложки (канон A-285). Названия — из описи дела в пакете игрока (player/04__опись_дела.md)
# и заголовков протоколов (player/30…36); строка «Внутри (по описи):» — как в игре (game-web/src/hold/shapes.tsx, paintList).
LISTS = [
    [('30', 'Протокол опроса · Д. Миллер'), ('31', 'Протокол опроса · Л. Моро'), ('32', 'Протокол опроса · Э. Пирс'), ('33', 'Протокол опроса · М. Сато'),
     ('34', 'Протокол опроса · Г. Силва'), ('35', 'Протокол опроса · К. Уолш'), ('36', 'Протокол опроса · Н. Харт')],
    [('22', 'Протокол осмотра места происшествия с фототаблицей'), ('23', 'Заключение эксперта бюро по креплению ограждения'), ('25', 'Опись кабинета руководителя при вскрытии'),
     ('26', 'Опись папки руководителя; скан бланка из клапана папки'), ('27', 'Опись ключей кабинета руководителя'), ('51', 'Половина листа с верхней площадки'),
     ('18', 'Бумаги офиса VAULTLINE за 13.10.2009: обработка вызова'), ('19', 'Бумаги офиса VAULTLINE за 13.10.2009: заказ транспорта'),
     ('20', 'Справка следствия по служебному узлу связи'), ('21', 'Записи голосовой почты прямой линии Р. Хейла (получены у оператора)')],
    [('08', 'Регламент объекта'), ('09', 'Распорядок режима, роспись обязанностей, роспись обходов'), ('10', 'Акт приёмки объекта (день 0)'), ('11', 'Акт о дефекте (день 3)'),
     ('12', 'Отчёт инженера (день 10)'), ('13', 'Вводный фильм программы VAULTLINE (видео)'), ('14', 'Ролики-знакомства участников, день 1 (видео, 8 файлов)'),
     ('28', 'Протокол изъятия документации объекта'), ('29', 'Бумаги из помещений: коробка с пачками (опись)'), ('37', 'Медкабинет: таблица выдачи комплекса'),
     ('38', 'Медкабинет: журнал обращений'), ('39', 'Медкабинет: фототаблица и опись')],
]


def list_layer(box, i, size):
    """перечень раздела i (1…3) на листе box = (x, y, w, h) в точках карты; вёрстка, шрифт бюро."""
    x, y, w, h = box; cm = lambda v: v * PX; L = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); x0, x1 = x + cm(1.5), x + w - cm(1.3); yy = y + cm(1.9)
    d.text((x0, yy), 'Дело № 09-1128', font=bahn(cm(0.62), 'Condensed'), fill=BLUE + (255,), anchor='ls'); yy += cm(1.15)
    d.text((x0, yy), SECTIONS[i - 1], font=bahn(cm(0.86)), fill=INK + (255,), anchor='ls'); yy += cm(0.55)
    d.line((x0, yy, x1, yy), fill=BLUE + (255,), width=max(2, int(cm(0.06)))); yy += cm(1.15)
    d.text((x0, yy), 'Внутри (по описи):', font=bahn(cm(0.56), 'Condensed'), fill=INK + (255,), anchor='ls'); yy += cm(0.45)
    fn, ft, tx = bahn(cm(0.62)), bahn(cm(0.6), 'SemiBold Condensed'), x0 + cm(1.55)
    for num, title in LISTS[i - 1]:
        words, lines, cur = title.split(' '), [], ''
        for wd in words:
            t = (cur + ' ' + wd).strip()
            if d.textlength(t, font=ft) > x1 - tx and cur: lines.append(cur); cur = wd
            else: cur = t
        lines.append(cur); yy += cm(0.98); d.text((x0, yy), num, font=fn, fill=BLUE + (255,), anchor='ls')
        for k, ln in enumerate(lines): d.text((tx, yy + k * cm(0.78)), ln, font=ft, fill=INK + (255,), anchor='ls')
        yy += (len(lines) - 1) * cm(0.78) + cm(0.36); d.line((x0, yy, x1, yy), fill=(120, 128, 150, 150), width=max(1, int(cm(0.02))))
    assert yy < y + h - cm(0.8), 'перечень не помещается на лист'
    return L


def tab_layer(img, tm, sec, size):
    """название раздела вдоль закладки (читается сверху вниз); img — фото до дотягивания цвета, tm — контур вещи."""
    f = img[:, W:].astype(np.float32); mx, mn = f.max(2), f.min(2); s = (mx - mn) / np.maximum(mx, 1); m = ((f.mean(2) > 178) & (tm[:, W:] > 0)).astype(np.uint8)            # бумага закладки кремовая: по яркости, не по цвету
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); ys = np.where(m.mean(1) > 0.3)[0]; xs = np.where(m[ys[0]:ys[-1]].mean(0) > 0.6)[0]; y0, y1, x0, x1 = ys[0], ys[-1], W + xs[0], W + xs[-1]
    tl = y1 - y0 - PX * 1.0; fs = PX * 0.62
    f0 = lambda z: bahn(z)
    tmp = ImageDraw.Draw(Image.new('L', (8, 8)))
    while max(tmp.textlength(q, font=f0(fs)) for q in SECTIONS) > tl: fs -= 1
    t = Image.new('RGBA', (int(y1 - y0), int(x1 - x0)), (0, 0, 0, 0)); ImageDraw.Draw(t).text((t.size[0] / 2, t.size[1] / 2), sec, font=f0(fs), fill=INK + (255,), anchor='mm'); t = t.rotate(-90, expand=True)
    L = Image.new('RGBA', size, (0, 0, 0, 0)); L.alpha_composite(t, (int(x0), int(y0))); return L, (int(x0), int(y0), int(x1), int(y1))


def height_of(img, cloth, label):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    b1, b2, b3 = cv2.GaussianBlur(g, (0, 0), 1.6), cv2.GaussianBlur(g, (0, 0), 5), cv2.GaussianBlur(g, (0, 0), 16)
    fine, mid = g - b1, b1 - b2 + 0.5 * (b2 - b3); h = fine * 1.0 + mid * 1.0 * (1 - cloth)          # у ткани — только плетение: пятна яркости на тёмной ткани давали волны в блике
    h = h * (1 - 0.5 * cloth) * (1 - 0.8 * label) + 0.035 * cv2.GaussianBlur(label, (0, 0), 1.6)          # наклейка: гладкая, но с краем
    return h


def normal_of(h, k=3.0, cloth=None, weave=1.0):
    # cloth: у ткани из наклона убирается всё крупнее плетения — на тёмной ткани под лампой стола оно давало волны в блике
    # (проверено: с плоской картой волн нет); weave — сила плетения (для лёгкого набора слабее: при уменьшении вдвое оно даёт биения)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    if cloth is not None: gx = gx - cloth * cv2.GaussianBlur(gx, (0, 0), 4); gy = gy - cloth * cv2.GaussianBlur(gy, (0, 0), 4); gx = gx * (1 - cloth * (1 - weave)); gy = gy * (1 - cloth * (1 - weave))
    n = np.dstack([-gx * k, gy * k, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return ((n * 0.5 + 0.5) * 255).round().astype(np.uint8)


def rough_of(img, cloth, label, lab_r=0.6):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0; lo, base = cv2.GaussianBlur(g, (0, 0), 18), cv2.GaussianBlur(g, (0, 0), 160)
    pol = np.clip((base - lo) * 7, 0, 1) * (1 - cloth) * (1 - label)                                        # залоснённое потемнее соседей
    fib = np.clip((g - cv2.GaussianBlur(g, (0, 0), 2)) * 5, -0.05, 0.08)
    r = 0.86 - 0.2 * pol + fib; r = r * (1 - cloth) + 0.93 * cloth; r = r * (1 - label) + (lab_r + fib * 0.3) * label; return (np.clip(r, 0.3, 1) * 255).round().astype(np.uint8)


def cloth_mask(img):
    f = img.astype(np.float32); m = ((f[:, :, 2] > f[:, :, 0] * 1.2) & (f[:, :, 2] > 30)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)).astype(np.float32); return cv2.GaussianBlur(m, (0, 0), 2)


def save(arr, name, alpha=None, q=90, low=None):
    for sub, k in (('full', 1), ('low', 2)):
        os.makedirs(os.path.join(out, sub), exist_ok=True); src = low if (k == 2 and low is not None) else arr; a = src if alpha is None else np.dstack([src, (alpha * 255).round().astype(np.uint8)])
        im = Image.fromarray(a); im = im if k == 1 else im.resize((im.size[0] // k, im.size[1] // k), Image.LANCZOS); im.save(os.path.join(out, sub, name), quality=q, method=6)


meta = {'cover_m': [CW, CH], 'px_per_cm': PX, 'tab_strip_cm': TABCM, 'sections': SECTIONS}
# ---------------- лицо
# у каждой папки своя фотография обложки (свой износ); нет своей — берётся первая
FRONTS = {1: 'FD2_front.jpg', 2: 'FD5_front.jpg', 3: 'FD6_front.jpg'}; meta['front_src'] = {}; meta['label_px'] = {}; meta['tab_px'] = {}
for i, sec in enumerate(SECTIONS, 1):
    src = FRONTS[i] if os.path.exists(os.path.join(gen, FRONTS[i])) else FRONTS[1]; print('лицо', i, src); meta['front_src'][str(i)] = src
    fr = rectify(read(os.path.join(gen, src)), 'r'); m = thing_mask(fr); box, lm = label_box(fr); cloth = cloth_mask(fr) * m; lab = np.zeros(fr.shape[:2], np.float32); lab[:, :W] = lm; lab = cv2.GaussianBlur(lab, (0, 0), 1.0)
    print('  наклейка', [int(v) for v in box], '→ %.1f × %.1f см' % (box[2] / PX, box[3] / PX))
    frp = pad_colour(fr, m); al = alpha_of(m)
    cov = np.zeros_like(al); cov[:, :W] = al[:, :W]                                                      # обложка без закладки
    tabm = al.copy(); tabm[:, :W - int(0.25 * PX)] = 0                                                   # закладка с запасом под обложку
    hh = height_of(frp, cloth, lab); save(normal_of(hh, cloth=cloth), 'front%d_n.webp' % i, q=92, low=normal_of(cv2.GaussianBlur(hh, (0, 0), 1.0), cloth=cloth, weave=0.35)); save(rough_of(frp, cloth, lab), 'front%d_r.webp' % i, q=88)
    L = label_layer(box, sec, (W + TW, H)); T, tb = tab_layer(fr, cv2.erode(m, np.ones((9, 9), np.uint8)), sec, (W + TW, H)); L.alpha_composite(T); a = ink(frp, L); save(a, 'front%d_a.webp' % i, alpha=np.maximum(cov, tabm), q=90)
    meta['label_px'][str(i)] = [int(v) for v in box]; meta['tab_px'][str(i)] = list(tb)
    if i == 1: fr1, m1, cloth1 = fr, m, cloth                                                            # корешок и повтор картона — с первой фотографии
meta['front_size'] = [W + TW, H]; fr, m, cloth = fr1, m1, cloth1
# ---------------- оборот (закладка слева на фото)
if os.path.exists(os.path.join(gen, 'FD3_back.jpg')):
    print('оборот'); bk = rectify(read(os.path.join(gen, 'FD3_back.jpg')), 'l')                           # полоса закладки шириной TW слева, обложка — правее
    # rectify кладёт обложку в x 0…W при tab_side 'r'; при 'l' — в x TW…W+TW
    m = thing_mask(bk); cloth = cloth_mask(bk) * m; z = np.zeros(bk.shape[:2], np.float32); bkp = pad_colour(bk, m)
    save(bkp, 'back_a.webp', alpha=alpha_of(m), q=90); hh = height_of(bkp, cloth, z); save(normal_of(hh, cloth=cloth), 'back_n.webp', q=92, low=normal_of(cv2.GaussianBlur(hh, (0, 0), 1.0), cloth=cloth, weave=0.35)); save(rough_of(bkp, cloth, z), 'back_r.webp', q=88)
    # корешок: полоса ткани вдоль всей высоты (с оборота — там ткань без наклеек рядом)
    xs = np.where(cloth[H // 4:3 * H // 4].mean(0) > 0.9)[0]; cx0, cx1 = xs[0] + 6, xs[-1] - 6; sp = bkp[:, cx0:cx1]; save(sp, 'spine_a.webp', q=90); one = np.ones(sp.shape[:2], np.float32); hs = height_of(sp, one, np.zeros(sp.shape[:2], np.float32)); save(normal_of(hs, cloth=one), 'spine_n.webp', q=92, low=normal_of(cv2.GaussianBlur(hs, (0, 0), 1.0), cloth=one, weave=0.35))
    meta['spine_strip_cm'] = (cx1 - cx0) / PX; meta['back_size'] = [W + TW, H]
    # изнанка обложки и торец картона — чистый участок картона с оборота
    k0 = bkp[int(0.25 * H):int(0.75 * H), int(TW + 0.25 * W):int(TW + 0.7 * W)]; save(k0, 'kraft_a.webp', q=90)
# ---------------- изнанка передней обложки (FD-7): папка раскрыта «книгой», обложка лежит изнанкой вверх — свободный край слева,
# лента у корешка справа, на картон наклеен чистый лист перечня. Записи перечня на фото нет: их рисует модуль (userData.setList) по данным игры.
if os.path.exists(os.path.join(gen, 'FD7_inside.jpg')):
    print('изнанка'); rgb = read(os.path.join(gen, 'FD7_inside.jpg')); m0 = sat_mask(rgb); x0, y0, x1, y1 = cover_box(m0)
    ys = np.arange(int(y0 + 0.15 * (y1 - y0)), int(y0 + 0.85 * (y1 - y0))); ex = np.array([np.where(m0[y] > 0)[0][-1] for y in ys], np.float32); ang = np.degrees(np.arctan(np.polyfit(ys, ex, 1)[0]))      # наклон — по прямому краю у корешка
    if abs(ang) > 0.03:
        M = cv2.getRotationMatrix2D(((x0 + x1) / 2, (y0 + y1) / 2), -ang, 1.0); rgb = cv2.warpAffine(rgb, M, (rgb.shape[1], rgb.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); m0 = sat_mask(rgb); x0, y0, x1, y1 = cover_box(m0)
    A = cv2.getAffineTransform(np.float32([[x0, y0], [x1, y0], [x0, y1]]), np.float32([[0, 0], [W, 0], [0, H]])); ins = cv2.warpAffine(rgb, A, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    print('  box', (x0, y0, x1, y1), 'наклон %.3f°' % ang, 'масштаб %.3f × %.3f' % (W / (x1 - x0), H / (y1 - y0)))
    m = solid(ins); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    if m[0, 0] == 0: ff = m.copy(); cv2.floodFill(ff, None, (0, 0), 2); m = ((ff != 2) | (m > 0)).astype(np.uint8)
    box, lm = label_box(ins); cloth = cloth_mask(ins) * m; sheet = cv2.GaussianBlur(lm.astype(np.float32), (0, 0), 1.0); insp = pad_colour(ins, m)
    xs = np.where(cloth[H // 4:3 * H // 4].mean(0) > 0.5)[0]; tape = (W - xs[0]) / PX
    print('  лист', [int(v) for v in box], '→ %.1f × %.1f см; лента %.2f см' % (box[2] / PX, box[3] / PX, tape))
    hh = height_of(insp, cloth, sheet)
    for i in (1, 2, 3):                                                                               # у второй папки изнанка перевёрнута по вертикали (модуль кладёт карту так же): тот же лист выглядит иначе
        if i == 2: L = list_layer((box[0], H - box[1] - box[3], box[2], box[3]), i, (W, H)).transpose(Image.FLIP_TOP_BOTTOM)
        else: L = list_layer(box, i, (W, H))
        save(ink(insp, L), 'inside%d_a.webp' % i, q=90)
    save(normal_of(hh, cloth=cloth), 'inside_n.webp', q=92, low=normal_of(cv2.GaussianBlur(hh, (0, 0), 1.0), cloth=cloth, weave=0.35)); save(rough_of(insp, cloth, sheet, 0.84), 'inside_r.webp', q=88)
    meta['inside_size'] = [W, H]; meta['inside_sheet_px'] = [int(v) for v in box]; meta['inside_tape_cm'] = float(tape)
    meta['inside_sheet_uv'] = [round(box[0] / W, 4), round(box[1] / H, 4), round((box[0] + box[2]) / W, 4), round((box[1] + box[3]) / H, 4)]      # доли обложки: слева, сверху, справа, снизу
# ---------------- торец
if os.path.exists(os.path.join(gen, 'FD4_edge.jpg')):
    print('торец'); e = read(os.path.join(gen, 'FD4_edge.jpg')); f = e.astype(np.float32); mx, mn = f.max(2), f.min(2); s = ((mx - mn) / np.maximum(mx, 1)).mean(1); lum = f.mean(2).mean(1)
    kr = np.where(s > 0.2)[0]; mid = (kr[0] + kr[-1]) // 2; top = kr[kr < mid]; bot = kr[kr > mid]
    py0, py1 = top[-1] + 4, bot[0] - 4; pe = e[py0:py1]; be = e[top[0] + 3:top[-1] - 3]
    print('  картон', top[0], top[-1], bot[0], bot[-1], 'листы', py0, py1)
    for arr, name in ((pe, 'edge_paper_a.webp'), (be, 'edge_board_a.webp')):
        for sub, k in (('full', 1), ('low', 2)):
            im = Image.fromarray(arr); im = im if k == 1 else im.resize((im.size[0] // k, max(4, im.size[1] // k)), Image.LANCZOS); im.save(os.path.join(out, sub, name), quality=90, method=6)
    meta['edge_px'] = [int(pe.shape[1]), int(pe.shape[0]), int(be.shape[0])]
json.dump(meta, open(os.path.join(out, 'maps.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for sub in ('full', 'low'):
    print(sub, ' '.join('%s %d' % (f, os.path.getsize(os.path.join(out, sub, f)) // 1024) for f in sorted(os.listdir(os.path.join(out, sub)))))
