# make_maps.py — карты конверта «Прил. 7 · Сервер VL-31» (вид E5, выбор автора 16.12.2026): крафт 229 × ~154 мм (6 × 9 дюймов),
# надпись маркером рукой Коннора, наклейка бюро Ф. ВД-1 с его принятой подписью (connor_sig_C1-4), красная лента бюро на клапане.
# Запуск:  python -I -X utf8 make_maps.py <media> <out>
#   media — папка bunker-media: probes/3d/envelope7/gen (EF-1 лицо, EF-2 оборот, EF-3 раскрытый, EH-1 надпись маркером),
#           probes/3d/evidencebox/gen (EBF-5b лента, EBF-6b чистая наклейка), probes/doc_aging/signatures, assets/13_brands/bureau
#   out   — куда писать карты и envelope7.json (всё одним файлом: у артефакта предел по числу файлов)
# Печать наклейки и надпись на ленте — вёрстка кодом по фото; рука — фото NB3, наложена умножением. Процедурных узоров нет.
import sys, os, json, base64
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

M, out = sys.argv[1], sys.argv[2]
gen = f'{M}/probes/3d/envelope7/gen'; EB = f'{M}/probes/3d/evidencebox/gen'
os.makedirs(out, exist_ok=True)
W_MM = 229.0                          # ширина конверта
PX = 10.0                             # точек на мм у крафта
PXL = 16.0                            # точек на мм у наклейки (её читают)
FLAP_MM = 34.8                        # глубина клапана (по фото EF-2: край клапана на строке 348 карты оборота)
LB_W, LB_H = 90.0, 51.0               # наклейка бюро, мм
T_W, T_LEN, T_FROM = 21.0, 109.0, 5.0 # лента: ширина, длина, отступ верхнего конца от верхнего края конверта, мм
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

def flat(img, k=0.72, s=22):
    """Свет фото снят не до конца: крупные тени (круг диска, заломы) в цвете приглушены, объём даёт модель и карта рельефа."""
    L = lum(img); low = blur(L, s); g = (np.median(L) / low.clip(1, 255)) ** k; return img * g[..., None]

def stuck(img, x, y, w, h, k=0.3, r=0.6, off=(0.25, 0.4)):
    """Лёгкая тень у края наклеенного (наклейка, лента лежат на бумаге отдельными деталями): прямоугольник в мм, сдвиг тени вправо-вниз."""
    m = np.zeros(img.shape[:2], np.float32); m[int(round((y + off[1]) * PX)):int(round((y + h + off[1]) * PX)), int(round((x + off[0]) * PX)):int(round((x + w + off[0]) * PX))] = 1
    return img * (1 - k * blur(m, r * PX))[..., None]

def face(name):
    """Сторона конверта: вырезка по прямоугольнику бумаги, приведена к W_MM × H_MM."""
    img = rd(os.path.join(gen, name)); m = kraft_mask(img); x0, y0, x1, y1 = box(m)
    img = spread(img, cv2.erode(m, np.ones((5, 5), np.uint8)))                       # серую кайму у кромки убрать
    return img[y0:y1, x0:x1], (x1 - x0, y1 - y0)

# ---------------------------------------------------------------- лицо и оборот
fr, (fw, fh) = face('EF-1.jpg'); bk, (bw, bh) = face('EF-2.jpg')
H_MM = round(W_MM * (fh / fw + bh / bw) / 2, 1); Wp, Hp = int(W_MM * PX), int(round(H_MM * PX))
fit = lambda a: cv2.resize(a, (Wp, Hp), interpolation=cv2.INTER_AREA if a.shape[1] > Wp else cv2.INTER_LANCZOS4)
front = fit(fr); back = fit(bk)
print('конверт, мм', W_MM, H_MM, '| лицо на фото', fw, fh, '| оборот', bw, bh, '| карта', Wp, Hp)
META.update(w_m=W_MM / 1000, h_m=H_MM / 1000, flap_m=FLAP_MM / 1000, px_mm=PX)
front_h = height_of(lum(front)); back_h = height_of(lum(back))
front = flat(front); back = flat(back)
mm = lambda v: int(round(v * PX))

# --- надпись маркером: рука Коннора, фото NB3 EH-1 (верхняя из трёх строк), умножением на крафт
hand = rd(os.path.join(gen, 'EH-1.jpg')); hl = lum(hand); paper = blur(cv2.dilate(hl, np.ones((31, 31), np.uint8)), 14)
ha = ((paper - hl) / 150.0).clip(0, 1); ha = (ha - 0.1).clip(0, 1) / 0.9
rows = ha[:, 100:-100].sum(1); on = rows > rows.max() * 0.03; segs, s = [], None
for y, v in enumerate(on):
    if v and s is None: s = y
    if not v and s is not None:
        if y - s > 60: segs.append((s, y))
        s = None
y0, y1 = segs[0]; y0 = max(0, y0 - 12); y1 += 12; ln = ha[y0:y1]; xs = np.where(ln.sum(0) > 0.5)[0]; ln = ln[:, max(0, xs.min() - 8):xs.max() + 9]
MK_LEN, MK_X, MK_Y, MK_ROT = 160.0, 22.0, 34.0, 2.2                               # длина строки, левый край, верх строки (мм), подъём вправо (градусы)
k = MK_LEN * PX / ln.shape[1]; ln = cv2.resize(ln, (int(round(ln.shape[1] * k)), int(round(ln.shape[0] * k))), interpolation=cv2.INTER_AREA)
ln = blur(cv2.dilate(ln, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), 0.7)                 # маркер по крафту расплывается: штрих около 1,6 мм
lay = np.zeros((Hp, Wp), np.float32); yy, xx = mm(MK_Y), mm(MK_X); lay[yy:yy + ln.shape[0], xx:xx + ln.shape[1]] = ln
c = (xx + ln.shape[1] / 2, yy + ln.shape[0] / 2); lay = cv2.warpAffine(lay, cv2.getRotationMatrix2D(c, MK_ROT, 1.0), (Wp, Hp), flags=cv2.INTER_LINEAR)
ink = np.array([30, 27, 27], np.float32); g = (lum(front) / np.median(lum(front))).clip(0.8, 1.15)       # маркер на крафте: чёрный, чуть впитался — фактура бумаги сквозит
front = front * (1 - lay[..., None] * 0.93) + ink[None, None, :] * g[..., None] * lay[..., None] * 0.93
META['marker_mm'] = [MK_X, MK_Y, MK_LEN, round(ln.shape[0] / PX, 1)]
print('надпись маркером: %.0f × %.1f мм, строчная буква ≈ %.1f мм' % (MK_LEN, ln.shape[0] / PX, ln.shape[0] / PX * 0.33))

LB_X, LB_Y = W_MM - LB_W - 8.0, H_MM - LB_H - 8.0                                                           # левый верхний угол наклейки на лице, мм
front = stuck(front, LB_X, LB_Y, LB_W, LB_H)
cm_ = np.zeros((Hp, Wp), np.float32); cv2.circle(cm_, (mm(LB_X + 3.0), mm(LB_Y + LB_H - 3.0)), mm(3.6), 1.0, -1); front = front * (1 - 0.2 * blur(cm_, 1.3 * PX))[..., None]      # под отошедшим углом наклейки — тень глубже
back = stuck(back, W_MM / 2 - T_W / 2, T_FROM, T_W, T_LEN, k=0.26, r=0.5)                                   # лента на обороте: и на клапане, и на теле
s1 = save(front, 'front_a', 90); s2 = save(normal_of(front_h), 'front_n', 86, half=True)
s4 = save(normal_of(back_h), 'back_n', 86, half=True)

# ---------------------------------------------------------------- раскрытый (EF-3): нутро клапана и бумага под клапаном
op = rd(os.path.join(gen, 'EF-3.jpg')); m = kraft_mask(op); x0, y0, x1, y1 = box(m, 0.35)
op = spread(op, cv2.erode(m, np.ones((5, 5), np.uint8))); kk = (x1 - x0) / W_MM                              # точек фото на мм
L = lum(op[y0:y1, x0:x1]); prof = blur(L.mean(1)[:, None], 1.5)[:, 0]; a, b = int(24 * kk), int(33 * kk)   # сгиб клапана — самая резкая строка между 24 и 33 мм от верха
fold = y0 + a + int(np.argmax(np.abs(np.diff(prof[a:b]))))
fl_in = op[y0:fold, x0:x1]; fl_in = cv2.resize(fl_in, (Wp, mm(FLAP_MM)), interpolation=cv2.INTER_LANCZOS4)
FADE = 5.0                                                                                               # мм: бумага под клапаном сходит в фото оборота ниже края клапана
und = op[fold:fold + int(round((FLAP_MM + FADE) * kk)), x0:x1]; und = cv2.resize(und, (Wp, mm(FLAP_MM + FADE)), interpolation=cv2.INTER_LANCZOS4)
tone = np.median(back.reshape(-1, 3), 0) / np.median(und.reshape(-1, 3), 0)                                  # тон — как у оборота
save(flat(fl_in) * tone, 'flap_in_a', 88)
save(back[:mm(FLAP_MM)], 'flap_out_a', 90)                                                                 # клапан снаружи — верх фото оборота
und = flat(und) * tone; n = und.shape[0]; e0 = mm(FLAP_MM) + 12; wgt = np.ones(n, np.float32); wgt[e0:] = np.linspace(1, 0, n - e0)                 # тень края клапана с фото — тоже под заменой, ниже — плавный сход
body = back.copy(); body[:n] = und * wgt[:, None, None] + back[:n] * (1 - wgt[:, None, None])              # тело оборота: под клапаном — бумага со следом клея (EF-3)
s3 = save(body, 'back_a', 90); print('лицо', s1 // 1024, 'КБ; рельеф', s2 // 1024, '| оборот', s3 // 1024, '; рельеф', s4 // 1024)
print('раскрытый: клапан на фото %.1f мм, сгиб на строке %d' % ((fold - y0) / kk, fold))

# ---------------------------------------------------------------- лента бюро (EBF-5b): короткая полоса поперёк клапана, без росчерка
tp = rd(os.path.join(EB, 'EBF-5b.jpg')); red = ((tp[..., 0] - tp[..., 1]) > 60).astype(np.uint8); red = cv2.morphologyEx(red, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(red); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); x, y, w, h = st[k, :4]; pad = 14
c = tp[y - pad:y + h + pad, x - pad:x + w + pad]; a = (lab == k).astype(np.float32)[y - pad:y + h + pad, x - pad:x + w + pad]
need = int(round(h * T_LEN / T_W)) + 2 * pad; half = need // 2                                              # полоса длиннее нужного: левый конец + правый конец, середина сшита
ov = 120; ramp = np.linspace(0, 1, ov)[None, :]
L_, R_ = c[:, :half + ov // 2], c[:, -(need - half + ov // 2):]; La, Ra = a[:, :half + ov // 2], a[:, -(need - half + ov // 2):]
strip = np.zeros((c.shape[0], need, 3), np.float32); sa = np.zeros((c.shape[0], need), np.float32)
strip[:, :half - ov // 2] = L_[:, :half - ov // 2]; sa[:, :half - ov // 2] = La[:, :half - ov // 2]
strip[:, half + ov // 2:] = R_[:, ov:]; sa[:, half + ov // 2:] = Ra[:, ov:]
strip[:, half - ov // 2:half + ov // 2] = L_[:, half - ov // 2:] * (1 - ramp[..., None]) + R_[:, :ov] * ramp[..., None]; sa[:, half - ov // 2:half + ov // 2] = La[:, half - ov // 2:] * (1 - ramp) + Ra[:, :ov] * ramp
TPX = 12.0; tw = int(round((T_W + 2 * pad * T_W / h) * TPX)); tl = int(round(need * (T_W * TPX) / h))
strip = cv2.resize(strip, (tl, tw), interpolation=cv2.INTER_AREA); sa = cv2.resize(sa, (tl, tw), interpolation=cv2.INTER_AREA)
strip = spread(strip, (sa > 0.6).astype(np.float32)); sa = ((blur(sa, 0.8) - 0.35) / 0.3).clip(0, 1)
T = 'ОПЕЧАТАНО · ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ'; fs = T_W * TPX * 0.5; d0 = ImageDraw.Draw(Image.new('L', (8, 8)))
while d0.textlength(T, font=bahn(fs, 'Bold Condensed')) > (T_LEN - 12) * TPX: fs -= 1
band = Image.new('L', (tl, tw), 0); ImageDraw.Draw(band).text((tl / 2, tw / 2), T, font=bahn(fs, 'Bold Condensed'), fill=255, anchor='mm')
g = lum(strip); wear = (np.abs(g - blur(g, 5)) / 26.0).clip(0, 1) * 0.7                                      # на морщинах краска надписи слезла
ta = np.asarray(band, np.float32) / 255 * 0.92 * (1 - wear); strip2 = strip * (1 - ta[..., None]) + np.array([244, 240, 232], np.float32) * (g / np.median(g)).clip(0.85, 1.1)[..., None] * ta[..., None]
strip2 = np.rot90(strip2, 1); sa2 = np.rot90(sa, 1); th = np.rot90(height_of(g), 1)                          # полоса встаёт вертикально: надпись читается снизу вверх
save(strip2, 'tape_a', 90, alpha=sa2); save(normal_of(th, 3.0), 'tape_n', 88)
META['tape_mm'] = {'w': T_W, 'len': T_LEN, 'from': T_FROM, 'map_w': round(tw / TPX, 2), 'map_len': round(tl / TPX, 2)}
print('лента: %.0f × %.0f мм, карта %d × %d, кегль надписи %.1f мм' % (T_W, T_LEN, strip2.shape[1], strip2.shape[0], fs / TPX))

# ---------------------------------------------------------------- наклейка бюро Ф. ВД-1 (бумага — фото EBF-6b; печать — вёрстка; подпись — принятая C1-4)
c_ = lambda v: int(round(v * PXL))                                                                           # мм → точки
src = Image.open(os.path.join(EB, 'EBF-6b.jpg')).convert('RGB').crop((200, 180, 2520, 1350)).resize((c_(LB_W), c_(LB_H)), Image.LANCZOS)
BLUE, INK, GREY = (28, 52, 110), (38, 36, 34), (96, 92, 88)
im = src.copy(); d = ImageDraw.Draw(im); x = 4.0
mk = Image.open(f'{M}/assets/13_brands/bureau/bureau_blackwood_mark.png').convert('RGBA'); mk = mk.resize((round(mk.width * c_(9.5) / mk.height), c_(9.5)), Image.LANCZOS)
im.paste(mk, (c_(x), c_(3.2)), mk); tx = c_(x) + mk.width + c_(2.2)
d.text((tx, c_(3.4)), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=bahn(c_(2.9), 'SemiBold Condensed'), fill=BLUE)
d.text((tx, c_(7.1)), 'ВЕЩЕСТВЕННЫЕ ДОКАЗАТЕЛЬСТВА', font=bahn(c_(5.0), 'Bold Condensed'), fill=INK)
d.line((c_(x), c_(15.0), c_(LB_W - x), c_(15.0)), fill=BLUE, width=max(2, c_(0.3)))
y = 17.2; fk, fv = bahn(c_(2.9)), bahn(c_(4.1), 'SemiBold Condensed'); sig_at = None
for key, val, pitch in (('Дело №', '09-1128', 8.3), ('Содержимое:', 'Диск CD-R · 1 шт.', 8.3), ('Изъял:', None, 12.6)):
    base = y + pitch - 2.6; d.text((c_(x), c_(base)), key, font=fk, fill=GREY, anchor='ls'); kx = x + d.textlength(key + '  ', font=fk) / PXL
    if val: d.text((c_(kx), c_(base + 0.1)), val, font=fv, fill=INK, anchor='ls')
    else: sig_at = (kx + 1.0, base)
    d.line((c_(x), c_(base + 1.5), c_(LB_W - x), c_(base + 1.5)), fill=(150, 146, 136), width=max(1, c_(0.12))); y += pitch
t = 'Ф. ВД-1'; d.text((c_(LB_W - x) - d.textlength(t, font=bahn(c_(2.0))), c_(LB_H - 3.6)), t, font=bahn(c_(2.0)), fill=(120, 116, 110))
SIG_MM = 30.0                                                                                                # подпись в настоящий размер: 30–40 мм
sg = Image.open(f'{M}/probes/doc_aging/signatures/connor_sig_C1-4.png').convert('RGBA'); f = SIG_MM * PXL / sg.width; sg = sg.resize((round(sg.width * f), round(sg.height * f)), Image.LANCZOS)
pr = np.asarray(sg)[..., 3].sum(1) / 255.; bl = int(len(pr) * 0.72)                                          # базовая линия подписи — низ букв, подчёркивание ниже
inkp = Image.new('RGB', sg.size, (27, 27, 34)); im.paste(inkp, (c_(sig_at[0]), round(c_(sig_at[1] + 1.2) - bl)), sg.getchannel('A').point(lambda v: int(v * .93)))
la = Image.new('L', (im.width * 2, im.height * 2), 0); ImageDraw.Draw(la).rounded_rectangle((2, 2, la.width - 3, la.height - 3), c_(2.2) * 2, fill=255); la = np.asarray(la.resize(im.size, Image.LANCZOS), np.float32) / 255
save(np.asarray(im, np.float32), 'label_a', 92, alpha=la)
META['label_mm'] = [LB_X, round(LB_Y, 1), LB_W, LB_H]; META['sig_mm'] = SIG_MM
print('наклейка: %.0f × %.0f мм, карта %d × %d, подпись %.0f мм' % (LB_W, LB_H, im.width, im.height, SIG_MM))

PACK['meta'] = META
p = os.path.join(out, 'envelope7.json'); json.dump(PACK, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
print('envelope7.json', os.path.getsize(p) // 1024, 'КБ |', json.dumps(META, ensure_ascii=False))
