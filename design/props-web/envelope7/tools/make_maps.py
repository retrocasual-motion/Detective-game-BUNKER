# make_maps.py — карты конверта «Прил. 7 · Сервер VL-31» (вид E5, выбор автора 16.12.2026): крафт 229 × 155 мм.
# Бумага, надпись маркером и лента бюро — с самого наброска E5 (правка автора 16.12: «только подпись нужно было поменять»): стороны E5
# пересняты в NB3 крупнее без единой перемены, кроме: на обороте убран росчерк у ленты, с лица снята наклейка (она — отдельная деталь).
# Наклейка бюро Ф. ВД-1 — вёрстка по фото бумаги; строки заполнены рукой Коннора (фото NB3 EH-2), подпись — принятая connor_sig_C1-4, 12 мм.
# Запуск:  python -I -X utf8 make_maps.py <media> <out>
#   media — папка bunker-media: probes/3d/envelope7/gen (EB5-front лицо, EB5-back оборот, EF-3 раскрытый, EH-2 строки наклейки),
#           probes/3d/evidencebox/gen (EBF-6b чистая наклейка), probes/doc_aging/signatures, assets/13_brands/bureau
#   out   — куда писать карты и envelope7.json (всё одним файлом: у артефакта предел по числу файлов)
# Процедурных узоров нет.
import sys, os, json, base64
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

M, out = sys.argv[1], sys.argv[2]
gen = f'{M}/probes/3d/envelope7/gen'; EB = f'{M}/probes/3d/evidencebox/gen'
os.makedirs(out, exist_ok=True)
W_MM = 229.0                          # ширина конверта
PX = 10.0                             # точек на мм у крафта
PXL = 16.0                            # точек на мм у наклейки (её читают)
FLAP_MM = 40.3                        # глубина клапана на фото E5 (край клапана — 40,3 мм от верха)
LB_X, LB_Y, LB_W, LB_H = 141.7, 96.5, 76.0, 48.5   # наклейка бюро на лице: место и размер как на наброске E5, мм
UNDER_MM = FLAP_MM + 8.0              # заплата под клапаном (видна после вскрытия): клапан + тень его края на фото
PACK, META = {}, {}

def rd(p): return cv2.cvtColor(cv2.imread(p, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32)
def lum(a): return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def bahn(h, name='Condensed'):
    f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', int(round(h))); f.set_variation_by_name(name); return f

def kraft_mask(img):
    """Крафт на сером фоне: бумага заметно теплее фона."""
    m = ((img[..., 0] - img[..., 2]) > 26).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); return (lab == k).astype(np.uint8)

def box(m, q=0.5):
    """Прямоугольник бумаги: край там, где бумагой занято больше доли q строки или столбца (углы стёрты — их не считаем)."""
    cols = m.sum(0); rows = m.sum(1); xs = np.where(cols > cols.max() * q)[0]; ys = np.where(rows > rows.max() * q)[0]
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1

def spread(img, m):
    """Цвет бумаги растянут за её край (ближайшая точка бумаги): у стёртых углов нет серого фона."""
    src = (m < 0.5).astype(np.uint8); _, lab = cv2.distanceTransformWithLabels(src, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); pts = np.argwhere(src == 0); near = pts[lab - 1]
    return img[near[..., 0], near[..., 1]]

def height_of(g):
    g = blur(g, 1.0); return g - blur(g, 40)

def normal_of(h, k=1.6):
    dx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * k / 6; dy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * k / 6
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return ((n * 0.5 + 0.5) * 255).clip(0, 255)

def save(arr, name, q=90, alpha=None, half=False):
    a = arr.clip(0, 255).astype(np.uint8)
    if half: a = cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)      # рельеф волокон — вдвое мельче цвета: вес карты
    if alpha is not None: a = np.dstack([a, (alpha * 255).clip(0, 255).astype(np.uint8)])
    p = os.path.join(out, name + '.webp'); Image.fromarray(a).save(p, quality=q, method=6)
    PACK[name] = 'data:image/webp;base64,' + base64.b64encode(open(p, 'rb').read()).decode('ascii'); return os.path.getsize(p)

def flat(img, k=0.3, s=22, L=None):
    """Свет фото почти не трогаем (вид E5 принят автором): крупные тени приглушены слегка, чтобы не спорили со светом сцены."""
    L = lum(img) if L is None else L; low = blur(L, s); g = (np.median(L) / low.clip(1, 255)) ** k; return img * g[..., None]

def stuck(img, x, y, w, h, k=0.3, r=0.6, off=(0.25, 0.4)):
    """Лёгкая тень у края наклеенного (наклейка, лента лежат на бумаге отдельными деталями): прямоугольник в мм, сдвиг тени вправо-вниз."""
    m = np.zeros(img.shape[:2], np.float32); m[int(round((y + off[1]) * PX)):int(round((y + h + off[1]) * PX)), int(round((x + off[0]) * PX)):int(round((x + w + off[0]) * PX))] = 1
    return img * (1 - k * blur(m, r * PX))[..., None]

def face(name):
    """Сторона конверта: вырезка по прямоугольнику бумаги, приведена к W_MM × H_MM."""
    img = rd(os.path.join(gen, name)); m = kraft_mask(img); x0, y0, x1, y1 = box(m)
    img = spread(img, cv2.erode(m, np.ones((5, 5), np.uint8)))                       # серую кайму у кромки убрать
    return img[y0:y1, x0:x1], (x1 - x0, y1 - y0)

# ---------------------------------------------------------------- лицо и оборот: фото E5, переснятые крупнее (EB5-front, EB5-back)
fr, (fw, fh) = face('EB5-front.jpg'); bk, (bw, bh) = face('EB5-back.jpg')
H_MM = round(W_MM * (fh / fw + bh / bw) / 2, 1); Wp, Hp = int(W_MM * PX), int(round(H_MM * PX))
fit = lambda a: cv2.resize(a, (Wp, Hp), interpolation=cv2.INTER_AREA if a.shape[1] > Wp else cv2.INTER_LANCZOS4)
front = fit(fr); back = fit(bk); mm = lambda v: int(round(v * PX))
print('конверт, мм', W_MM, H_MM, '| лицо на фото', fw, fh, '| оборот', bw, bh, '| карта', Wp, Hp)
META.update(w_m=W_MM / 1000, h_m=H_MM / 1000, flap_m=FLAP_MM / 1000, px_mm=PX)

def fill(L, m, s=7):
    """Яркость под маской заменена соседней бумагой: надпись и печать не должны давать рельефа и ореола."""
    w = 1 - m; return np.where(m > 0, blur(L * w, s) / blur(w, s).clip(1e-3, 1), L)

# лицо: маркер (тёмное) из яркости убран — в рельефе его нет, вокруг букв нет ореола
Lf = lum(front); mk = cv2.dilate((Lf < blur(Lf, 30) * 0.7).astype(np.float32), np.ones((7, 7), np.uint8)); Lf = fill(Lf, mk)
front_h = height_of(Lf); front = flat(front, L=Lf)
front = stuck(front, LB_X, LB_Y, LB_W, LB_H)                                                                 # наклейка — отдельная деталь: тень у её края
cm_ = np.zeros((Hp, Wp), np.float32); cv2.circle(cm_, (mm(LB_X + 3.0), mm(LB_Y + LB_H - 3.0)), mm(3.6), 1.0, -1); front = front * (1 - 0.2 * blur(cm_, 1.3 * PX))[..., None]      # под отошедшим углом наклейки — тень глубже
# оборот: лента — на самом фото; её белая надпись в рельеф не идёт, у ленты своя гладкость
red = cv2.morphologyEx(((back[..., 0] - back[..., 1]) > 70).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)).astype(np.float32)
Lb = lum(back); txt = red * cv2.dilate((Lb > 150).astype(np.float32), np.ones((5, 5), np.uint8)); Lb2 = fill(Lb, txt, 5)
Lb2 = np.where(red > 0, Lb2 + (np.median(Lb[red < 1]) - np.median(Lb2[red > 0])), Lb2)                       # ступень яркости «бумага — лента» рельефом не считать
back_h = height_of(Lb2); back = flat(back, L=Lb2)
s1 = save(front, 'front_a', 90); s2 = save(normal_of(front_h), 'front_n', 86, half=True)
s3 = save(back, 'back_a', 90); s4 = save(normal_of(back_h), 'back_n', 86, half=True)
rg = 0.93 - 0.35 * blur(red, 1.5); save(np.dstack([rg, rg, rg]) * 255, 'back_r', 80, half=True)             # гладкость: крафт 0,93, лента 0,58 (зелёный канал)
save(back[:mm(FLAP_MM)], 'flap_out_a', 90)                                                                 # клапан снаружи — верх фото оборота, вместе с куском ленты
print('лицо', s1 // 1024, 'КБ; рельеф', s2 // 1024, '| оборот', s3 // 1024, '; рельеф', s4 // 1024, '| лента на обороте, мм: x %.1f…%.1f, y %.1f…%.1f' % tuple(v / PX for v in (np.where(red.sum(0) > 0)[0].min(), np.where(red.sum(0) > 0)[0].max(), np.where(red.sum(1) > 0)[0].min(), np.where(red.sum(1) > 0)[0].max())))

# ---------------------------------------------------------------- раскрытый (EF-3): нутро клапана и бумага под клапаном, тон — как у бумаги E5
op = rd(os.path.join(gen, 'EF-3.jpg')); m = kraft_mask(op); x0, y0, x1, y1 = box(m, 0.35)
op = spread(op, cv2.erode(m, np.ones((5, 5), np.uint8))); kk = (x1 - x0) / W_MM                              # точек фото на мм
L = lum(op[y0:y1, x0:x1]); prof = blur(L.mean(1)[:, None], 1.5)[:, 0]; a, b = int(24 * kk), int(33 * kk)   # сгиб клапана — самая резкая строка между 24 и 33 мм от верха
fold = y0 + a + int(np.argmax(np.abs(np.diff(prof[a:b])))); f3 = (fold - y0) / kk                            # глубина клапана на EF-3, мм
fl_in = cv2.resize(op[y0:fold, x0:x1], (Wp, mm(FLAP_MM)), interpolation=cv2.INTER_LANCZOS4)                  # нутро клапана растянуто до клапана E5
und = cv2.resize(op[fold:fold + int(round(f3 * UNDER_MM / FLAP_MM * kk)), x0:x1], (Wp, mm(UNDER_MM)), interpolation=cv2.INTER_LANCZOS4)
plain = back[mm(FLAP_MM + 12):mm(FLAP_MM + 30)].reshape(-1, 3); plain = plain[(plain[:, 0] - plain[:, 1]) < 60]   # бумага E5 ниже клапана, без ленты
tone = np.median(plain, 0) / np.median(und.reshape(-1, 3), 0)
save(flat(fl_in, 0.6) * tone, 'flap_in_a', 88)
und = flat(und, 0.6) * tone; n = und.shape[0]; e0 = mm(FLAP_MM + 5.5); wgt = np.ones(n, np.float32); wgt[e0:] = np.linspace(1, 0, n - e0)      # тень края клапана с фото — под заплатой, ниже плавный сход в фото
und = und * wgt[:, None, None] + back[:n] * (1 - wgt[:, None, None]); save(und, 'under_a', 88); META['under_m'] = UNDER_MM / 1000
print('раскрытый: клапан на EF-3 %.1f мм → %.1f мм' % (f3, FLAP_MM))

# ---------------------------------------------------------------- наклейка бюро Ф. ВД-1: бумага — фото EBF-6b; бланк — вёрстка; строки и подпись — от руки
c_ = lambda v: int(round(v * PXL))                                                                           # мм → точки
src = Image.open(os.path.join(EB, 'EBF-6b.jpg')).convert('RGB').crop((200, 180, 2520, 1350)).resize((c_(LB_W), c_(LB_H)), Image.LANCZOS)
BLUE, INK, GREY, PEN = (28, 52, 110), (38, 36, 34), (96, 92, 88), (27, 27, 34)
im = src.copy(); d = ImageDraw.Draw(im); x = 3.4
mk = Image.open(f'{M}/assets/13_brands/bureau/bureau_blackwood_mark.png').convert('RGBA'); mk = mk.resize((round(mk.width * c_(8.0) / mk.height), c_(8.0)), Image.LANCZOS)
im.paste(mk, (c_(x), c_(2.7)), mk); tx = c_(x) + mk.width + c_(1.9)
d.text((tx, c_(2.9)), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=bahn(c_(2.45), 'SemiBold Condensed'), fill=BLUE)
d.text((tx, c_(6.0)), 'ВЕЩЕСТВЕННЫЕ ДОКАЗАТЕЛЬСТВА', font=bahn(c_(4.2), 'Bold Condensed'), fill=INK)
d.line((c_(x), c_(12.7), c_(LB_W - x), c_(12.7)), fill=BLUE, width=max(2, c_(0.26)))

# рука Коннора: фото NB3 EH-2 — шесть строк («09-1128» ×3, «диск CD-R, 1 шт.» ×3); берём по одной, обе в одном масштабе
hand = rd(os.path.join(gen, 'EH-2.jpg')); hl = lum(hand); ha = ((blur(cv2.dilate(hl, np.ones((31, 31), np.uint8)), 14) - hl) / 150.0).clip(0, 1); ha = (ha - 0.1).clip(0, 1) / 0.9
rows = ha[:, 100:-100].sum(1); on = rows > rows.max() * 0.03; segs, s0 = [], None
for yy, v in enumerate(on):
    if v and s0 is None: s0 = yy
    if not v and s0 is not None:
        if yy - s0 > 40: segs.append((s0, yy))
        s0 = None
assert len(segs) == 6, segs
def hrow(i):
    a0, a1 = segs[i]; ln = ha[max(0, a0 - 10):a1 + 10]; xs = np.where(ln.sum(0) > 0.5)[0]; return ln[:, max(0, xs.min() - 6):xs.max() + 7], a1 - a0
num, nh = hrow(1); cont, _ = hrow(4); DIG_MM = 3.0; hk = DIG_MM * PXL / nh                                    # цифры номера — 3 мм высотой
def write(ln, x_mm, base_mm, base_frac):
    """Строка от руки: левый край x_mm, линия письма base_mm; base_frac — где линия письма в вырезке (доля высоты)."""
    q = cv2.resize(ln, (max(1, int(round(ln.shape[1] * hk))), max(1, int(round(ln.shape[0] * hk)))), interpolation=cv2.INTER_AREA)
    a8 = Image.fromarray((q * 0.93 * 255).clip(0, 255).astype(np.uint8)); im.paste(Image.new('RGB', a8.size, PEN), (c_(x_mm), int(round(c_(base_mm) - q.shape[0] * base_frac))), a8); return q.shape[1] / PXL

y = 14.5; fk = bahn(c_(2.45)); sig_at = None; hw_len = []
for key, val, pitch in (('Дело №', num, 7.0), ('Содержимое:', cont, 7.0), (None, None, 7.0), ('Изъял:', 'sig', 9.5)):
    base = y + pitch - 2.2
    if key:
        d.text((c_(x), c_(base)), key, font=fk, fill=GREY, anchor='ls'); kx = x + d.textlength(key + '  ', font=fk) / PXL
        if val is num: hw_len.append(write(num, kx + 0.6, base + 0.2, 0.86))
        elif val is cont: hw_len.append(write(cont, kx + 0.6, base + 0.2, 0.66))                             # у «д» и «R» хвосты ниже линии
        else: sig_at = (kx + 1.2, base)
    d.line((c_(x), c_(base + 1.3), c_(LB_W - x), c_(base + 1.3)), fill=(150, 146, 136), width=max(1, c_(0.12))); y += pitch
t = 'Ф. ВД-1'; d.text((c_(LB_W - x) - d.textlength(t, font=bahn(c_(1.7))), c_(LB_H - 3.0)), t, font=bahn(c_(1.7)), fill=(120, 116, 110))
SIG_MM = 12.0                                                                                                # правка автора 16.12: подпись втрое меньше прежних 30 мм
sg = Image.open(f'{M}/probes/doc_aging/signatures/connor_sig_C1-4.png').convert('RGBA'); f = SIG_MM * PXL / sg.width; sg = sg.resize((round(sg.width * f), round(sg.height * f)), Image.LANCZOS)
bl = int(sg.height * 0.72)                                                                                   # линия письма подписи — низ букв, подчёркивание ниже
im.paste(Image.new('RGB', sg.size, PEN), (c_(sig_at[0]), round(c_(sig_at[1] + 0.5) - bl)), sg.getchannel('A').point(lambda v: int(v * .93)))
la = Image.new('L', (im.width * 2, im.height * 2), 0); ImageDraw.Draw(la).rounded_rectangle((2, 2, la.width - 3, la.height - 3), c_(2.0) * 2, fill=255); la = np.asarray(la.resize(im.size, Image.LANCZOS), np.float32) / 255
save(np.asarray(im, np.float32), 'label_a', 92, alpha=la)
META['label_mm'] = [LB_X, LB_Y, LB_W, LB_H]; META['sig_mm'] = SIG_MM
print('наклейка: %.0f × %.1f мм, карта %d × %d, подпись %.0f мм, от руки: номер %.1f мм, содержимое %.1f мм' % (LB_W, LB_H, im.width, im.height, SIG_MM, hw_len[0], hw_len[1]))

PACK['meta'] = META
p = os.path.join(out, 'envelope7.json'); json.dump(PACK, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
print('envelope7.json', os.path.getsize(p) // 1024, 'КБ |', json.dumps(META, ensure_ascii=False))
