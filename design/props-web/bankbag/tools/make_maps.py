# make_maps.py — карты пакета банка «Aspen Bank · содержимое сейфовой ячейки» (вид BB-1, выбор автора 15.12.2026).
# Запуск:  python -E -P -X utf8 make_maps.py <gen> <out> [<label.webp>] [<logo.png>]
#   gen — папка исходников NB3: BF-1_front_blank.jpg (лицо без печати), BF-2_back_blank.jpg (оборот), BF-3_hand.jpg (записи рукой и подписи),
#         BF-4_count.jpg (тот же лист, в последней строке «3» вместо «2»; пока файла нет — графа «Вложений» остаётся пустой: в пакете три вещи)
#   out — куда писать карты и bankbag.json (всё одним файлом: у артефакта предел по числу файлов)
# Печать формы и знак — вёрстка кодом по фото (точный текст по канону L460); рука — фото NB3, наложена умножением; полоса вскрытия —
# цвет и свет из фото, микротекст генератора (псевдоанглийский) заменён повтором названия банка.
import sys, os, json, base64
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

gen, out = sys.argv[1], sys.argv[2]
LABEL = sys.argv[3] if len(sys.argv) > 3 else ''
LOGO = sys.argv[4] if len(sys.argv) > 4 else ''
os.makedirs(out, exist_ok=True)
BAG_W_MM = 240.0                      # пакет 9 × 12 дюймов с полями шва
FW = 2400                             # ширина карты лица, пикс
F = 'C:/Windows/Fonts/'
PACK, META = {}, {}

def rd(p): return cv2.cvtColor(cv2.imread(p, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32)
def lum(a): return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)

def cut(img):
    """Силуэт пакета на сером фоне: белый пластик или бордовая полоса; дыры залиты, край чуть смягчён."""
    L = lum(img); red = (img[..., 0] - img[..., 1]) > 30
    bg = np.median(np.concatenate([L[:40].ravel(), L[-40:].ravel(), L[:, :40].ravel(), L[:, -40:].ravel()]))      # серый фон — по краям кадра
    m = ((L > bg + 34) | red).astype(np.uint8)                                  # фон у самого пакета светлее, чем по краям кадра: запас побольше
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); m = (lab == k).astype(np.uint8)
    ff = m.copy(); h, w = m.shape; mk = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, mk, (0, 0), 1); m = m | (1 - ff)       # дыры внутри
    # низ пакета загнут и в тени (темнее порога): в каждом столбце край — там, где начинается тень под пакетом
    cols = np.where(m.any(0))[0]; yb = np.array([np.where(m[:, x])[0].max() for x in cols]); ye = yb.astype(np.float32); ok = np.zeros(len(cols), bool)
    for i, x in enumerate(cols):
        c = (L[yb[i]:yb[i] + 240, x] < bg - 30).astype(np.float32); d = np.where(np.convolve(c, np.ones(30, np.float32), 'valid') > 29.5)[0]      # тень под пакетом широкая, тень складки — узкая
        if len(d): ye[i] = yb[i] + d[0] - 3; ok[i] = True
    med = cv2.medianBlur(np.where(ok, ye, np.median(ye[ok]))[None, :].astype(np.float32), 5)[0]; k = 41; pad_ = np.pad(med, k // 2, mode='edge'); med = np.array([np.median(pad_[i:i + k]) for i in range(len(med))])
    ye = np.where(ok, np.minimum(ye, med + 4), med); r0 = int(len(cols) * 0.04)                    # у самых углов — как нашёл порог: там край скруглён
    for i, x in enumerate(cols):
        if r0 <= i < len(cols) - r0 and ye[i] > yb[i]: m[yb[i]:int(ye[i]) + 1, x] = 1
    for x in cols:                                                                                  # пакет без вырезов: столбец залит от верхнего края до нижнего
        r = np.where(m[:, x])[0]; m[r.min():r.max() + 1, x] = 1
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); m = cv2.erode(m, np.ones((3, 3), np.uint8))               # серую кайму фона убрать
    # тень на загнутом низу — наполовину снять: объём даст модель
    img = img.copy(); ys_ = np.where(m.any(1))[0]; yB = ys_.max(); band = 210; rows = np.arange(yB - band, yB + 1)
    rm = np.array([np.median(L[y][m[y] > 0]) if m[y].any() else 1 for y in rows]); ref = np.median(rm[:40]); g = cv2.GaussianBlur((ref / rm.clip(1, 255)).clip(1, 1.6).astype(np.float32)[:, None] ** 0.8, (0, 0), 6)[:, 0]
    gp = np.minimum(g[:, None], np.maximum(1, ref * 1.02 / L[yB - band:yB + 1].clip(1, 255))); img[yB - band:yB + 1] *= gp[..., None]      # светлые места складок не пережигать
    ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; P = 10
    x0, y0, x1, y1 = max(0, x0 - P), max(0, y0 - P), min(w, x1 + P), min(h, y1 + P)
    return img[y0:y1, x0:x1], m[y0:y1, x0:x1].astype(np.float32), (x1 - x0 - 2 * P, y1 - y0 - 2 * P)

def fit(a, w, inter=cv2.INTER_LANCZOS4): return cv2.resize(a, (w, round(a.shape[0] * w / a.shape[1])), interpolation=inter)

def height_of(g):
    g = blur(g, 1.2); return g - blur(g, 46)

def normal_of(h, k=1.6):
    dx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * k / 6; dy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * k / 6
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return ((n * 0.5 + 0.5) * 255).clip(0, 255)

def save(arr, name, q=90, alpha=None):
    a = arr.clip(0, 255).astype(np.uint8)
    if alpha is not None: a = np.dstack([a, (alpha * 255).clip(0, 255).astype(np.uint8)])
    p = os.path.join(out, name + '.webp'); Image.fromarray(a).save(p, quality=q, method=6)
    PACK[name] = 'data:image/webp;base64,' + base64.b64encode(open(p, 'rb').read()).decode('ascii'); return os.path.getsize(p)

def spread(img, m):
    """Цвет пакета растянут за его край (ближайшая точка пакета): силуэт режет отдельная маска, каймы фона на кромке нет."""
    src = (m < 0.6).astype(np.uint8); _, lab = cv2.distanceTransformWithLabels(src, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); pts = np.argwhere(src == 0); near = pts[lab - 1]
    return img[near[..., 0], near[..., 1]]

# ---------------------------------------------------------------- лицо
src, mask, (bw, bh) = cut(rd(os.path.join(gen, 'BF-1_front_blank.jpg')))
k0 = FW / src.shape[1]; front = fit(src, FW); mask = fit(mask, FW, cv2.INTER_LINEAR); H, W = front.shape[:2]
PX = bw * k0 / BAG_W_MM; bx0 = (W - bw * k0) / 2; by0 = (H - bh * k0) / 2                        # пикс на мм; левый верхний угол пакета
META.update(w_m=BAG_W_MM / 1000, h_m=round(bh / bw * BAG_W_MM / 1000, 4), img_w_m=round(W / PX / 1000, 4), img_h_m=round(H / PX / 1000, 4), px_mm=round(PX, 2))
blank_g = lum(front)
print('лицо', front.shape, 'пакет, мм', BAG_W_MM, round(bh / bw * BAG_W_MM, 1), 'пикс/мм', round(PX, 2))

# --- полоса вскрытия: новая поверх старой (цвет и свет — из фото)
red = ((front[..., 0] - front[..., 1]) > 34).astype(np.uint8); red = cv2.morphologyEx(red, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); red = cv2.morphologyEx(red, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
ys, xs = np.where(red); sy0, sy1, sx0, sx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
sa = blur(red.astype(np.float32), 1.6)                                                              # мягкий край полосы
low = blur(cv2.erode(blank_g, np.ones((33, 33), np.uint8)), 16)                                     # свет без белых букв и штриховки
base = np.percentile(front[(red > 0) & (front[..., 1] < 95)], 35, axis=0); shade = (low / np.median(low[red > 0])).clip(0.84, 1.14)
strip = base[None, None, :] * shade[..., None]
STH = sy1 - sy0; META['strip'] = [round((sy0 - by0) / PX, 1), round((sy1 - by0) / PX, 1)]       # полоса, мм от верха пакета
txt = Image.new('L', (W, H), 0); d = ImageDraw.Draw(txt); fm = ImageFont.truetype(F + 'arialbd.ttf', round(2.3 * PX)); word = 'ASPEN BANK   ·   '
rows = 5; rh = STH / (rows + 0.6)
for r in range(rows):
    y = sy0 + rh * (r + 0.8)
    if r == 2:                                                                                       # средний ряд — две тонкие линии (штриховка на расстоянии рябила)
        for dy in (-0.32, 0.32): d.line([(sx0, y + rh * dy), (sx1, y + rh * dy)], fill=215, width=max(2, round(0.28 * PX)))
        continue
    wl = d.textlength(word, font=fm); x = sx0 - (r % 2) * wl / 2 - wl
    while x < sx1: d.text((x, y), word, font=fm, fill=235, anchor='lm'); x += wl
tm = (np.asarray(txt, np.float32) / 255) * (blur(red.astype(np.float32), 0.8) > 0.97)
strip = strip * (1 - tm[..., None] * 0.86) + (np.array([244, 240, 240], np.float32)[None, None, :] * np.minimum(shade, 1.12)[..., None]) * tm[..., None] * 0.86
front = front * (1 - sa[..., None]) + strip * sa[..., None]
ink_n = base / np.percentile(front[int(sy1 + 3 * PX):int(sy1 + 40 * PX), int(W * 0.2):int(W * 0.8)].reshape(-1, 3), 90, axis=0)     # краска печати — как у полосы, относительно белого пластика
print('полоса', META['strip'], 'мм; краска', np.round(base).tolist())

# --- печать формы (маска краски), всё в мм от левого верхнего угла пакета
ink = Image.new('L', (W, H), 0); d = ImageDraw.Draw(ink)
mm = lambda x, y: (bx0 + x * PX, by0 + y * PX)
font = lambda f, s: ImageFont.truetype(F + f, round(s * PX))
ST = META['strip'][1]; LX, RX = 23.0, 217.0
# знак банка: из файла бренда (одноцветный), края выправлены после увеличения
ly = ST + 13.0; lw = 96.0
if LOGO and os.path.exists(LOGO):
    lg = Image.open(LOGO).convert('RGBA'); bgw = Image.new('RGBA', lg.size, (255, 255, 255, 255)); bgw.alpha_composite(lg); g = 255 - np.asarray(bgw.convert('L'), np.float32)
    tw = round(lw * PX); g = cv2.resize(g, (tw, round(g.shape[0] * tw / g.shape[1])), interpolation=cv2.INTER_CUBIC); g = blur(g, 0.9); g = ((g - 96) / 64).clip(0, 1) * 255
    x, y = mm(LX - 3.0, ly); ink.paste(Image.fromarray(g.astype(np.uint8)), (round(x), round(y))); lh = g.shape[0] / PX
else:
    d.text(mm(LX, ly + 8), 'ASPEN BANK', font=font('constanb.ttf', 11), fill=255, anchor='lm'); lh = 18.0
hy = ly + lh + 12.0
d.text(mm(LX, hy), 'СОДЕРЖИМОЕ СЕЙФОВОЙ ЯЧЕЙКИ', font=font('arialbd.ttf', 8.6), fill=255, anchor='lm')
fy = hy + 9.5; fh = 76.0; t = max(1, round(0.3 * PX))
d.rectangle([mm(LX, fy), mm(RX, fy + fh)], outline=255, width=max(2, round(0.45 * PX)))
cap = font('arial.ttf', 3.5); SLOT = {}
def field(name, label, x, y, x1):
    d.text(mm(x, y), label, font=cap, fill=255, anchor='ls'); lx = x + d.textlength(label, font=cap) / PX + 2.5
    d.line([mm(lx, y + 0.6), mm(x1, y + 0.6)], fill=255, width=t); SLOT[name] = (lx, y, x1)
field('box', 'Ячейка №', LX + 5, fy + 15, 104); field('branch', 'Отделение', 112, fy + 15, RX - 5)
field('renter', 'Арендатор', LX + 5, fy + 31, RX - 5)
field('date', 'Вскрыта', LX + 5, fy + 47, 104); field('count', 'Вложений', 112, fy + 47, RX - 5)
sm = font('arial.ttf', 2.6)
for name, label, x, x1 in (('sig_bank', 'Сотрудник банка', LX + 5, 104), ('sig_bureau', 'Принял', 112, RX - 5)):
    d.line([mm(x, fy + 66.6), mm(x1, fy + 66.6)], fill=255, width=t); d.text(mm(x, fy + 70.6), label, font=sm, fill=255, anchor='ls'); SLOT[name] = (x, fy + 66, x1)
im = np.asarray(ink, np.float32) / 255; im = blur(im, 0.45) * mask
front = front * (1 - im[..., None] * 0.93) + front * ink_n[None, None, :] * im[..., None] * 0.93
META['form'] = {'logo_mm': [LX - 3, round(ly, 1), lw], 'heading_y_mm': round(hy, 1), 'box_mm': [LX, round(fy, 1), RX, round(fy + fh, 1)]}

# --- рука: записи сотрудника банка и две подписи из BF-3 (умножением — паста не перекрывает пластик)
hand = rd(os.path.join(gen, 'BF-3_hand.jpg')); hl = lum(hand); paper = blur(cv2.dilate(hl, np.ones((25, 25), np.uint8)), 12)
dark = ((paper - hl) > 26).astype(np.uint8); dark[:, :int(hand.shape[1] * 0.06)] = 0; dark[:, int(hand.shape[1] * 0.94):] = 0; dark[:int(hand.shape[0] * 0.08)] = 0; dark[int(hand.shape[0] * 0.93):] = 0
def pieces(x0, x1):
    col = dark[:, x0:x1]; rows = np.where(col.sum(1) > 0)[0]; segs, s, p = [], rows[0], rows[0]
    for r in rows[1:]:
        if r - p > 40: segs.append((s, p)); s = r
        p = r
    segs.append((s, p)); res = []
    for a, b in segs:
        if b - a < 30: continue
        xs_ = np.where(col[a:b + 1].sum(0) > 0)[0]; res.append((x0 + xs_.min() - 14, a - 14, x0 + xs_.max() + 15, b + 15))
    return res
left, right = pieces(0, int(hand.shape[1] * 0.58)), pieces(int(hand.shape[1] * 0.58), hand.shape[1])
print('рука: записей', len(left), 'подписей', len(right)); assert len(left) == 5 and len(right) == 2
def piece(box):
    x0, y0, x1, y1 = box; p = hand[y0:y1, x0:x1] / paper[y0:y1, x0:x1, None].clip(1, 255); p = (p / np.percentile(p.reshape(-1, 3), 99, axis=0)).clip(0, 1)
    a = ((1 - p.min(axis=2)) - 0.07).clip(0, 1) / 0.93; a = np.maximum(a, blur(a, 1.0) * 0.6)[..., None]      # бумага листа с записями уходит в ноль: на пластике остаётся только паста
    return 1 - (1 - p) * (a > 0) * np.minimum(1, a * 6)
def put(box, slot, capmm, widthmm=None, dy=0.0, cx=None):
    global front
    p = piece(box); k = (widthmm * PX / p.shape[1]) if widthmm else capmm * PX / REF; p = cv2.resize(p, (max(2, round(p.shape[1] * k)), max(2, round(p.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    lx, y, x1 = SLOT[slot]; x = (cx - p.shape[1] / PX / 2) if cx is not None else lx + 3.0; X, Y = mm(x, y + dy); X, Y = round(X), round(Y - p.shape[0] * 0.78)
    front[Y:Y + p.shape[0], X:X + p.shape[1]] *= p
    return [round(p.shape[1] / PX, 1), round(p.shape[0] / PX, 1)]
REF = left[1][3] - left[1][1] - 29                                    # высота слова «Денвер» с выносными — мера письма
SZ = {}
for name, b in zip(('box', 'branch', 'renter', 'date'), left): SZ[name] = put(b, name, 9.5, dy=1.0)
f4 = os.path.join(gen, 'BF-4_count.jpg')                             # число вложений — 3 (лист, диктофон, кассета): цифра той же рукой отдельным кадром NB3
if os.path.exists(f4):
    hand = rd(f4); hl = lum(hand); paper = blur(cv2.dilate(hl, np.ones((25, 25), np.uint8)), 12)
    dark = ((paper - hl) > 26).astype(np.uint8); dark[:, :int(hand.shape[1] * 0.06)] = 0; dark[:, int(hand.shape[1] * 0.94):] = 0; dark[:int(hand.shape[0] * 0.08)] = 0; dark[int(hand.shape[0] * 0.93):] = 0
    SZ['count'] = put(pieces(0, int(hand.shape[1] * 0.58))[-1], 'count', 9.5, dy=1.0)
else: print('BF-4_count.jpg нет — графа «Вложений» пустая')
SZ['sig_bank'] = put(right[0], 'sig_bank', 0, widthmm=36.0, dy=3.5, cx=(SLOT['sig_bank'][0] + SLOT['sig_bank'][2]) / 2)
SZ['sig_bureau'] = put(right[1], 'sig_bureau', 0, widthmm=38.0, dy=4.0, cx=(SLOT['sig_bureau'][0] + SLOT['sig_bureau'][2]) / 2)
META['hand_mm'] = SZ; print('рука, мм', SZ)

# --- наклейка бюро (бланк ВД-1, тот же ярлык, что на коробах): правый нижний угол, чуть косо
if LABEL and os.path.exists(LABEL):
    lb = np.asarray(Image.open(LABEL).convert('RGBA'), np.float32); lwmm = 92.0; kk = lwmm * PX / lb.shape[1]
    lb = cv2.resize(lb, (round(lb.shape[1] * kk), round(lb.shape[0] * kk)), interpolation=cv2.INTER_AREA)
    ang = -3.2; hh_, ww_ = lb.shape[:2]; M = cv2.getRotationMatrix2D((ww_ / 2, hh_ / 2), ang, 1); pad = 30
    big = np.zeros((hh_ + 2 * pad, ww_ + 2 * pad, 4), np.float32); big[pad:pad + hh_, pad:pad + ww_] = lb; M2 = cv2.getRotationMatrix2D((big.shape[1] / 2, big.shape[0] / 2), ang, 1); big = cv2.warpAffine(big, M2, (big.shape[1], big.shape[0]), flags=cv2.INTER_LINEAR)
    cxm, cym = 166.0, META['h_m'] * 1000 - 60.0; X, Y = mm(cxm, cym); X, Y = round(X - big.shape[1] / 2), round(Y - big.shape[0] / 2); a = big[..., 3:4] / 255
    reg = front[Y:Y + big.shape[0], X:X + big.shape[1]]; sh = blur(a[..., 0], 5); shd = np.roll(np.roll(sh, round(0.5 * PX), 0), round(0.3 * PX), 1)
    reg *= (1 - 0.2 * shd * (1 - a[..., 0]))[..., None]                                             # тень отошедшего края
    lg_ = (blank_g[Y:Y + big.shape[0], X:X + big.shape[1]] / np.percentile(blank_g, 90)).clip(0.75, 1.05) ** 0.6          # бумага повторяет складки пластика наполовину
    front[Y:Y + big.shape[0], X:X + big.shape[1]] = reg * (1 - a) + big[..., :3] * lg_[..., None] * a
    META['sticker_mm'] = [cxm, round(cym, 1), lwmm, round(lwmm * hh_ / ww_, 1), ang]

print('front_a', save(spread(front, mask), 'front_a', 90) // 1024, 'КБ')
# --- вскрытие (A2, выбор автора 15.12): под лентой остаётся след «ВСКРЫТО». Кадр NB3 BV-1 — правка верха карты лица (первые 21:9 строк front_a):
# та же плёнка без ленты, со следом. В карту идёт только полоса под лентой; цвет у её краёв подгоняется к карте лица (швов нет). Изнанка ленты —
# размытая лента с лица, буквы следа на ней светлее (краска осталась на пакете): маска букв — из того же кадра.
vy0, vy1 = int(sy0 - 0.6 * PX), int(sy1 + 0.6 * PX); META['tape'] = [round((vy0 - by0) / PX, 2), round((vy1 - by0) / PX, 2)]      # полоса ленты, мм от верха пакета
BV = os.path.join(gen, 'BV-1_void.jpg')
if os.path.exists(BV):
    fa = spread(front, mask); bv = fit(rd(BV), W)[:round(W * 9 / 21)]; e = round(1.2 * PX)
    gt = blur(fa[vy0 - e:vy0 - 3].mean(0)[None], 40)[0] / np.maximum(1, blur(bv[vy0 - e:vy0 - 3].mean(0)[None], 40)[0])          # подгонка по строкам над лентой
    gb = blur(fa[vy1 + 3:vy1 + e].mean(0)[None], 40)[0] / np.maximum(1, blur(bv[vy1 + 3:vy1 + e].mean(0)[None], 40)[0])          # и под ней
    reg = bv[vy0:vy1]; t = np.linspace(0, 1, reg.shape[0], dtype=np.float32)[:, None, None]; reg = (reg * (gt[None] * (1 - t) + gb[None] * t)).clip(0, 255)
    film = np.percentile(reg.reshape(-1, 3), 92, axis=0); VOID_K = 0.8; reg = reg * VOID_K + film[None, None, :] * (1 - VOID_K)      # след бледнее, чем у генератора: слово не должно быть громче формы
    ink = blur(((bv[vy0:vy1, :, 0] - bv[vy0:vy1, :, 1] - 18) / 60).clip(0, 1), 0.8)
    tb = blur(fa[vy0:vy1], 3.2 * PX) * 0.84; tb = tb * (1 - 0.5 * ink[..., None]) + np.array([222, 205, 208], np.float32)[None, None, :] * 0.5 * ink[..., None]
    tb[:int(0.5 * PX)] = tb[int(0.6 * PX)]; tb[-int(0.5 * PX):] = tb[-int(0.6 * PX) - 1]                                         # у краёв ленты — без белой плёнки с карты лица
    print('void_a', save(reg, 'void_a', 90) // 1024, 'КБ', 'tape_b', save(fit(tb, 1200, cv2.INTER_AREA), 'tape_b', 86) // 1024, 'КБ', 'лента, мм', META['tape'])
else: print('BV-1_void.jpg нет — следа под лентой нет')
# контур пакета для модели (силуэт — геометрией, без прозрачности): левый и правый край по строкам, верхний и нижний по столбцам, м от середины карты
mb_ = mask > 0.5; X0, X1 = bx0, bx0 + bw * k0; Y0, Y1 = by0, by0 + bh * k0
def edge(n, rows):
    L_, R_ = [], []
    for t in np.linspace(0.012, 0.988, n):
        if rows: c = int(round(Y0 + t * (Y1 - Y0))); band = mb_[max(0, c - 6):c + 7].mean(0) > 0.5
        else: c = int(round(X0 + t * (X1 - X0))); band = mb_[:, max(0, c - 6):c + 7].mean(1) > 0.5
        q = np.where(band)[0]; L_.append(q.min()); R_.append(q.max() + 1)
    med3 = lambda a: [float(np.median(a[max(0, i - 1):i + 2])) for i in range(len(a))]                # вырезы у перфорации (2 мм) в контур не идут
    return med3(L_), med3(R_)
ol, orr = edge(41, True); ot, ob = edge(31, False)
OUT = {'l': [round((v - W / 2) / PX / 1000, 5) for v in ol], 'r': [round((v - W / 2) / PX / 1000, 5) for v in orr], 't': [round((v - H / 2) / PX / 1000, 5) for v in ot], 'b': [round((v - H / 2) / PX / 1000, 5) for v in ob]}
OUT.update(img_w=META['img_w_m'], img_h=META['img_h_m'], w=META['w_m'], h=META['h_m'], strip_bottom=round(META['strip'][1] / 1000, 4), tape=[round(v / 1000, 5) for v in META['tape']])
io_ = open(os.path.join(out, 'bankbag_outline.js'), 'w', encoding='utf-8', newline='\n'); io_.write('// bankbag_outline.js — контур пакета банка по фото (пишет tools/make_maps.py; руками не править). Числа — метры от середины карты.\nexport const OUTLINE = ' + json.dumps(OUT) + ';\n'); io_.close()
NW = 1200
blank_g = blank_g * (1 - sa) + low * sa                                                           # рельеф и блеск — без букв, что были на полосе у генератора
print('front_n', save(normal_of(height_of(fit(blank_g, NW, cv2.INTER_AREA))), 'front_n', 92) // 1024, 'КБ')
# шероховатость: плёнка пакета 0,5; полоса вскрытия глаже; бумага наклейки шершавая; складки чуть глаже (натянутая плёнка блестит)
rg = np.full((H, W), 0.5, np.float32) - (height_of(blank_g) / 255 * 1.2).clip(-0.08, 0.08); rg = rg * (1 - sa) + 0.46 * sa
if 'sticker_mm' in META: rg[Y:Y + big.shape[0], X:X + big.shape[1]] = rg[Y:Y + big.shape[0], X:X + big.shape[1]] * (1 - a[..., 0]) + 0.86 * a[..., 0]
print('front_r', save(np.dstack([fit(rg, 800, cv2.INTER_AREA) * 255] * 3), 'front_r', 84) // 1024, 'КБ')
# ---------------------------------------------------------------- оборот
bs, bm, (bbw, bbh) = cut(rd(os.path.join(gen, 'BF-2_back_blank.jpg'))); bs = spread(bs, bm); BW = 1400; back = fit(bs, BW, cv2.INTER_AREA)
META['back'] = {'w_m': BAG_W_MM / 1000, 'h_m': round(bbh / bbw * BAG_W_MM / 1000, 4), 'img_w_m': round(bs.shape[1] / bbw * BAG_W_MM / 1000, 4), 'img_h_m': round(bs.shape[0] / bbw * BAG_W_MM / 1000, 4)}
print('back_a', save(back, 'back_a', 88) // 1024, 'КБ'); print('back_n', save(normal_of(height_of(fit(lum(bs), NW, cv2.INTER_AREA))), 'back_n', 92) // 1024, 'КБ')
PACK['meta'] = META
json.dump(PACK, open(os.path.join(out, 'bankbag.json'), 'w', encoding='utf-8')); print('bankbag.json', os.path.getsize(os.path.join(out, 'bankbag.json')) // 1024, 'КБ'); print(json.dumps(META, ensure_ascii=False))
