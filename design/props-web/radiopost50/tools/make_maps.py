# make_maps.py — карты стойки радиопоста 50 (первая проба, 01.12.2026).
#
# Панели стойки — минималистичные, с большими пустыми полями (выбор автора 01.12), поэтому фото (GEN38, kie.ai, Nano Banana Pro)
# снимают ПУСТЫЕ панели с честным износом, а положение деталей даёт геометрия модели (раскладка — textures/pbr/src/layout.json,
# её пишет tools/label_make.py из radiopost50.js). Здесь из фото и раскладки собирается:
#   1) общие карты (ART-112, первый слой): rx_* — лицо приёмника 470 × 200 мм, low_* — лица регистратора и блока питания одной
#      картой 470 × 178 мм, cheek_* — боковина 298 × 390 мм, cover_* — крышка 470 × 290 мм (она же — задние стенки);
#      в них — следы с фото (царапины, следы рук, пыль) и то, что зависит от места: тень и кромка у каждой детали, заглаженная
#      краска там, где вещь трогают (вокруг ручки настройки, у переключателя, под клавишами, у вырезов для рук), пыль у нижних
#      кромок, шелкография (вёрстка);
#   2) плитки мелкой фактуры 10 мм (второй слой, ≈ 1000 пикс/см): mpaint_* — краска, malu_* — шлифованный алюминий; модуль
#      кладёт их поверх общих карт в двух некратных масштабах, смешивая сдвинутые образцы (ART-113: повтор не виден);
#   3) вёрстка без изменений: шкала, карандашные метки, лица приборов, табличка, ярлык бюро.
# ORM: R — AO, G — шероховатость, B — металл. Нормали и ORM вдвое реже цвета (ART-90). pack_low — всё вдвое реже.
# Вторая проба (отзыв автора: «материал слабый, не хватает фактурности… клавиши плоские… табличка плоская… винтики… зад дёшево»):
#   GEN39 — мелкофактурная эмаль лицевых панелей (M3) и «муар» корпуса (M4), фото клавиш (K1), пустой таблички (N1), головок винтов (S1);
#   новые карты: back_* (зад целиком, 470 × 382 мм), keys_*, plate_*, screws_*, mwrinkle_*.
# Третья проба — вид AC-F (выбор автора 01.12: «нравится вариант F, можно делать его»): боковины и крышка — оливковая эмаль, по низу
#   каждой лицевой панели — оливковая полоса; клавиши — чёрный корпус и светящаяся линза (GEN42: K2 — линзы без света, K3 — со светом;
#   знаки на линзах — вёрстка keys_sym.png); лицо чёрной ручки с фото (KN1); юбка ручки и кольцо колеса — бирюзовый анодированный
#   алюминий (T1, развёрнут по кругу: шлифовка идёт вокруг оси) с охристой дугой. Новые карты: keys_e (свечение), knobtop_*, skirt_*.
# Сжатие после приёма вида (02.12): плотность считается от границы приближения 0,16 мм на пиксель (6,25 пикс/мм): лица приёмника и
#   нижних панелей — 3072 пикс (6,5 пикс/мм); плитки мелкой фактуры — 256 пикс (эмаль, алюминий: 21–26 пикс/мм) и 1024 («муар»: на боковины смотрят под углом — при 512 резкость падала на четверть)
#   вместо 1024; нормали и ORM зада — втрое реже цвета, клавиш и таблички — вдвое; ярлык — 1024. Шкала остаётся 4096 (её читают).
# Запуск:  python tools/make_maps.py <gen38> <gen39> <textures/pbr> <gen42>
import sys, os, json
import numpy as np
import cv2

GEN, GEN2, OUT, GEN4 = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
SRC = os.path.join(OUT, 'src')
for d in ('pack', 'pack_low'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
L = json.load(open(os.path.join(SRC, 'layout.json'), encoding='utf-8'))
rs = np.random.RandomState(5050)
u8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
n_img = lambda n: cv2.cvtColor(((n * 0.5 + 0.5) * 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR)
def lum(img): return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
def blur(a, sig): return cv2.GaussianBlur(a, (0, 0), max(0.4, sig))
def med8(a, k): return cv2.medianBlur(np.clip(a * 255, 0, 255).astype(np.uint8), max(3, int(k) | 1)).astype(np.float32) / 255.0
def normal_from(h, per_px):               # h — высота в мм, per_px — мм на пиксель
    h = np.ascontiguousarray(h, dtype=np.float32)
    gx =cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / (8 * per_px); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / (8 * per_px)
    n = np.dstack([-gx, gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
def resize_n(n, size):
    r = cv2.resize(n, size, interpolation=cv2.INTER_AREA); return r / np.linalg.norm(r, axis=2, keepdims=True)
def ramp(n, k): t = np.arange(n, dtype=np.float32) / (n - 1); return np.clip(np.sin(np.pi * t) * k, 0, 1)
def tile2(f, keep_var=False):
    h, w = f.shape[:2]; wx = ramp(w, 1.6)[None, :]; wy = ramp(h, 1.6)[:, None]
    g = f * wx + np.roll(f, w // 2, 1) * (1 - wx)
    if keep_var: g = g / np.sqrt(wx ** 2 + (1 - wx) ** 2)
    g2 = g * wy + np.roll(g, h // 2, 0) * (1 - wy)
    if keep_var: g2 = g2 / np.sqrt(wy ** 2 + (1 - wy) ** 2)
    return g2
def noise(shape, sig):
    n = blur(rs.normal(0, 1, shape).astype(np.float32), sig); return (n - n.mean()) / (n.std() + 1e-6)
report = {}

# =============================================================== 1. плитки мелкой фактуры
TS = 1024
def micro(src, name, slope, r_fine, r_band, clip=3.5, box=(160, 160, 1888, 1888), med=0, tile_mm=10.0, gen=None, out=256):
    T_PX = tile_mm / TS
    Lm = lum(cv2.resize(cv2.imread(os.path.join(gen or GEN, src)), (2048, 2048), interpolation=cv2.INTER_AREA))
    Lm = Lm[box[1]:box[3], box[0]:box[2]]; Lm = cv2.resize(Lm, (2048, 2048), interpolation=cv2.INTER_CUBIC)      # без краёв кадра (затемнение у края)
    d = Lm - blur(Lm, 90); d = d / (np.sqrt(blur(d * d, 160)) + 1e-4)
    d = np.clip(d, -clip, clip)
    if med: d = cv2.medianBlur(d.astype(np.float32), med)                                             # отдельные царапины из плитки убрать: они повторялись бы (ART-113)
    d = tile2(d, keep_var=True)
    d = cv2.resize(d, (TS, TS), interpolation=cv2.INTER_AREA); d = d / (d.std() + 1e-6)
    band = tile2(blur(d, 5)); band = band / (band.std() + 1e-6)
    n = normal_from(d * T_PX * slope, T_PX)
    o = 0.5 + 0.5 * np.clip((r_fine * d + r_band * band) / 2.6, -1, 1)
    for dname, s_ in (('pack', out), ('pack_low', max(256, out // 2))):
        cv2.imwrite(os.path.join(OUT, dname, name + '_n.png'), n_img(resize_n(n, (s_, s_))), [cv2.IMWRITE_PNG_COMPRESSION, 9])
        cv2.imwrite(os.path.join(OUT, dname, name + '_o.jpg'), u8(cv2.merge([cv2.resize(o, (s_, s_), interpolation=cv2.INTER_AREA)] * 3)), [cv2.IMWRITE_JPEG_QUALITY, 93])
    report[name] = {'slope_rms': round(float(np.sqrt((n[..., 0] ** 2 + n[..., 1] ** 2).mean())), 3)}
micro('M3_texture_paint.png', 'mpaint', 0.20, 0.9, 0.35, 2.6, (420, 900, 1640, 1960), 0, 12.0, GEN2)      # мелкофактурная эмаль: участок кадра без блика и перспективы
micro('M4_wrinkle_paint.png', 'mwrinkle', 0.42, 1.0, 0.5, 2.8, (90, 90, 1958, 1958), 0, 25.0, GEN2, 1024)     # «муар» корпуса: на боковину смотрят под углом, плотность нужна полная
micro('M2_aluminium_micro.png', 'malu', 0.085, 1.0, 0.5, 2.6)

# =============================================================== 2. общие карты
def crop_panel(img, aspect):
    """Вырезать саму панель из кадра (вокруг неё может быть светлый фон) и привести к нужной пропорции."""
    g = lum(img); h, w = g.shape; core = float(np.median(g[h // 3:2 * h // 3, w // 3:2 * w // 3]))
    m = (g < core * 1.7 + 0.04).astype(np.uint8)
    cols = np.where(m.mean(0) > 0.6)[0]; rows = np.where(m.mean(1) > 0.6)[0]
    x0, x1, y0, y1 = cols[0], cols[-1], rows[0], rows[-1]
    ix, iy = int((x1 - x0) * 0.025) + 6, int((y1 - y0) * 0.035) + 6; x0 += ix; x1 -= ix; y0 += iy; y1 -= iy      # без кромок и теней у края
    cw, ch = x1 - x0, y1 - y0
    if cw / ch > aspect: nw = int(ch * aspect); x0 += (cw - nw) // 2; x1 = x0 + nw
    else: nh = int(cw / aspect); y0 += (ch - nh) // 2; y1 = y0 + nh
    return img[y0:y1, x0:x1]
class Panel:
    """Одна общая карта: размер в мм, плотность, слои с фото и накладки по месту."""
    def __init__(self, photo, wmm, hmm, wpx, base, rough0, flip=False):
        self.wmm, self.hmm, self.W = wmm, hmm, wpx; self.ppm = wpx / wmm; self.H = int(round(hmm * self.ppm)); self.base = np.array(base, np.float32)
        img = crop_panel(cv2.imread(os.path.join(GEN, photo)), wmm / hmm)
        if flip: img = img[::-1, ::-1]
        img = cv2.resize(img, (self.W, self.H), interpolation=cv2.INTER_AREA)
        g = lum(img); p = self.ppm; flat = g / (blur(g, 55 * p) + 1e-4) - 1.0                        # следы без общего перепада света
        thin = np.clip((g - med8(g, 0.7 * p) - 0.016) / 0.07, 0, 1) ** 0.9                           # царапины, точки, сколы краски
        sm = blur(flat, 0.9 * p)
        self.scr = thin; self.grease = np.clip(-sm * 5.0, 0, 1); self.haze = np.clip(sm * 4.0, 0, 1)   # тёмные следы рук; светлая пыль и потёртости
        self.rough = np.full((self.H, self.W), rough0, np.float32); self.ao = np.zeros_like(self.rough); self.h = np.zeros_like(self.rough)
        self.metal = np.zeros_like(self.rough); self.polish = np.zeros_like(self.rough); self.dust = np.zeros_like(self.rough)
        self.print_a = None; self.stk = None; self.nz = np.clip(noise((self.H, self.W), 0.6 * p) * 0.35 + 0.5, 0, 1); self.nz2 = np.clip(noise((self.H, self.W), 6 * p) * 0.35 + 0.5, 0, 1)
        ys, xs = np.mgrid[0:self.H, 0:self.W].astype(np.float32); self.xs, self.ys = xs, ys
        self.basemap = np.ones((self.H, self.W, 3), np.float32) * self.base                         # цвет краски по месту (полосы другого цвета)
    # координаты: мм от центра панели (x вправо, y вверх) -> пиксели
    def X(self, x): return (self.wmm / 2 + x) * self.ppm
    def Y(self, y, y_off=0.0): return (self.hmm / 2 - (y + y_off)) * self.ppm
    def d_circle(self, cx, cy, yo=0.0): return np.hypot(self.xs - self.X(cx), self.ys - self.Y(cy, yo)) / self.ppm                 # мм от центра
    def d_rect(self, x0, x1, y0, y1, r=0.0, yo=0.0):                                                                               # мм от края прямоугольника (внутри — отрицательное)
        cx, cy = (self.X(x0) + self.X(x1)) / 2, (self.Y(y0, yo) + self.Y(y1, yo)) / 2; hw, hh = abs(self.X(x1) - self.X(x0)) / 2 - r * self.ppm, abs(self.Y(y1, yo) - self.Y(y0, yo)) / 2 - r * self.ppm
        dx, dy = np.abs(self.xs - cx) - hw, np.abs(self.ys - cy) - hh
        return (np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0)) / self.ppm - r
    def part(self, d, shadow=2.2, depth=0.5, groove=0.25):
        """Деталь на панели: d — мм от её края наружу. Тень у основания и тонкая канавка-зазор по кромке."""
        self.ao = np.maximum(self.ao, depth * np.exp(-np.clip(d, 0, 99) / shadow) * (d > -0.3))
        self.h -= 0.03 * np.exp(-(np.clip(d, -1, 99) / groove) ** 2)
        self.dust = np.maximum(self.dust, 0.5 * np.exp(-np.clip(d, 0, 99) / 0.5) * (d > -0.2))
    def hole(self, d, bevel=0.35):
        """Отверстие в панели: d — мм от его края наружу. Скошенная кромка и тень."""
        self.h -= 0.10 * np.clip(1 - np.clip(d, 0, 99) / bevel, 0, 1) ** 1.5
        self.ao = np.maximum(self.ao, 0.45 * np.exp(-np.clip(d, 0, 99) / 0.45))
    def touch(self, d, r0, r1, k=1.0):
        """Заглаженная краска там, где вещь трогают: кольцо от r0 до r1 мм от края детали."""
        m = np.clip((d - r0) / 2.0, 0, 1) * np.clip((r1 - d) / (r1 - r0), 0, 1)
        self.polish = np.maximum(self.polish, k * m * (0.35 + 0.65 * self.nz2))
    def stripe(self, d, color):
        """Полоса краски другого цвета: d — мм от её края наружу. Следы с фото ложатся поверх, как на остальной панели."""
        m = np.clip(-d / 0.12, 0, 1); self.basemap = self.basemap * (1 - m[..., None]) + np.array(color, np.float32) * m[..., None]; self.h += 0.004 * m
    def build(self):
        p = self.ppm; edge = np.minimum(np.minimum(self.xs, self.W - 1 - self.xs), np.minimum(self.ys, self.H - 1 - self.ys)) / p
        low = np.clip(1 - (self.H - 1 - self.ys) / p / 7.0, 0, 1)                                    # пыль у нижней кромки
        dust = np.clip(np.maximum(self.dust, 0.55 * low ** 2) * (0.4 + 0.6 * self.nz) + 0.35 * self.haze, 0, 1)
        scuff = np.clip(1 - edge / 2.5, 0, 1) * (self.nz2 > 0.62) * self.nz                          # потёртости у самых краёв
        alb = self.basemap * (1 + 0.20 * self.haze[..., None] - 0.16 * self.grease[..., None]) + 0.12 * self.scr[..., None] + 0.035 * dust[..., None] + 0.03 * scuff[..., None] + 0.012 * self.polish[..., None]
        rough = self.rough + 0.15 * dust + 0.10 * self.scr - 0.16 * self.grease - 0.17 * self.polish + 0.06 * scuff + 0.04 * (self.nz2 - 0.5)
        metal = np.clip(self.metal + 0.8 * np.clip(self.scr - 0.75, 0, 1) * 4, 0, 1)
        h = self.h - 0.004 * self.scr
        if self.print_a is not None:                                                                # шелкография: белая краска, чуть выпуклая, местами стёрта
            a = self.print_a * np.clip(1.05 - 0.7 * self.scr - 0.35 * self.polish - 0.25 * (self.nz > 0.82), 0, 1)
            alb = alb * (1 - a[..., None]) + np.array([0.60, 0.62, 0.62], np.float32) * a[..., None]; rough = rough * (1 - a) + 0.55 * a; h = h + 0.006 * blur(a, 0.8)
        if getattr(self, 'stk', None) is not None:                                                  # наклейки и надписи (цветной слой вёрстки)
            a = self.stk_a * np.clip(1.0 - 0.5 * self.scr, 0, 1); foil = (self.stk.mean(2) > 0.25) * a
            alb = alb * (1 - a[..., None]) + self.stk * a[..., None]; rough = rough * (1 - a) + 0.45 * a; metal = np.maximum(metal * (1 - a), 0.55 * foil); h = h + 0.004 * blur(a, 0.8)
        ao = np.clip(1 - self.ao, 0, 1); alb = alb * (0.72 + 0.28 * ao[..., None])
        return np.clip(alb, 0, 1), np.clip(rough, 0.06, 1), metal, ao, normal_from(blur(h, 0.7), 1.0 / p)
    def save(self, name, nk=2):
        alb, rough, metal, ao, nrm = self.build(); orm = np.dstack([metal, rough, ao])
        for d, k in (('pack', 1.0), ('pack_low', 0.5)):
            size = (int(self.W * k), int(self.H * k)); half = (size[0] // nk, size[1] // nk)
            cv2.imwrite(os.path.join(OUT, d, name + '_a.jpg'), cv2.resize(u8(alb), size, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
            cv2.imwrite(os.path.join(OUT, d, name + '_orm.jpg'), cv2.resize(u8(orm), half, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
            cv2.imwrite(os.path.join(OUT, d, name + '_n.png'), n_img(resize_n(nrm, half)), [cv2.IMWRITE_PNG_COMPRESSION, 9])
        cv2.imwrite(os.path.join(SRC, name + '_albedo_view.jpg'), cv2.resize(u8(np.clip(alb * 2.2, 0, 1)), (self.W // 3, self.H // 3), interpolation=cv2.INTER_AREA))
        cv2.imwrite(os.path.join(SRC, name + '_rough_view.jpg'), cv2.resize(u8(rough), (self.W // 3, self.H // 3), interpolation=cv2.INTER_AREA))
        report[name] = {'px': [self.W, self.H], 'px_per_cm': round(self.ppm * 10), 'rough_mean': round(float(rough.mean()), 3)}
    def sticker(self, file):
        im = cv2.imread(os.path.join(SRC, file), cv2.IMREAD_UNCHANGED); assert im is not None, file
        im = cv2.resize(im, (self.W, self.H), interpolation=cv2.INTER_AREA); self.stk = (im[..., :3].astype(np.float32) / 255.0) ** 2.2; self.stk_a = im[..., 3].astype(np.float32) / 255.0
    def corner_screws(self, w, h, yc=0.0, e=None, r=2.8):
        e = e or L['screwsFront']
        for sx in (-1, 1):
            for sy in (-1, 1): self.part(self.d_circle(sx * (w / 2 - e), sy * (h / 2 - e), yc) - r, shadow=0.9, depth=0.45, groove=0.2)
    def printed(self, file):
        im = cv2.imread(os.path.join(SRC, file), cv2.IMREAD_UNCHANGED); assert im is not None, file
        self.print_a = cv2.resize(im[..., 3], (self.W, self.H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0

PAINT = [0.060, 0.058, 0.056]                                                                       # BGR: тёмно-серая сатиновая краска
OLIVE = [0.125, 0.215, 0.220]                                                                       # BGR: олива служебных зон бункера (#5f5f40), чуть темнее — старая эмаль
ST = L['stripe']                                                                                    # оливковая полоса по низу лицевой панели: от и до, мм от нижней кромки
# ---------------- лицо приёмника ----------------
P = Panel('P1_panel_receiver.png', L['W'], L['rx'], 3072, PAINT, 0.46)
B, K, S, G, T = L['bezel'], L['knob'], L['sw'], L['grille'], L['plate']
P.part(P.d_rect(B['x0'], B['x1'], B['y0'], B['y1'], 5), shadow=2.6, depth=0.55)
dk = P.d_circle(K['x'], K['y']) - K['skirt']; P.part(dk, shadow=3.2, depth=0.6); P.touch(dk, 1.5, 34, 1.0)       # пальцы скользят по панели вокруг ручки
ds = P.d_circle(S['x'], S['y']) - 6.2; P.part(ds, shadow=1.6, depth=0.5); P.touch(ds, 0.5, 16, 0.8)
P.part(P.d_rect(T['x'] - T['w'] / 2, T['x'] + T['w'] / 2, T['y'] - T['h'] / 2, T['y'] + T['h'] / 2, 1.5), shadow=1.2, depth=0.4)
nx = int((G['x1'] - G['x0']) // G['pitch']); ny = int((G['y1'] - G['y0']) // G['pitch'])
gx0 = G['x0'] + (G['x1'] - G['x0'] - nx * G['pitch']) / 2; gy0 = G['y0'] + (G['y1'] - G['y0'] - ny * G['pitch']) / 2
dg = np.full((P.H, P.W), 99.0, np.float32)
for j in range(ny + 1):
    for i in range(nx + 1): dg = np.minimum(dg, P.d_circle(gx0 + i * G['pitch'], gy0 + j * G['pitch']) - G['r'])
P.hole(dg); P.dust = np.maximum(P.dust, 0.45 * np.exp(-np.clip(dg, 0, 99) / 0.9) * (dg < 3))        # в решётке — пыль
P.stripe(P.d_rect(-L['W'] / 2 - 5, L['W'] / 2 + 5, -L['rx'] / 2 + ST[0], -L['rx'] / 2 + ST[1]), OLIVE)
P.corner_screws(L['W'], L['rx']); P.printed('print_rx.png'); P.save('rx')

# ---------------- лица регистратора и блока питания (одна карта: регистратор сверху) ----------------
hlow = L['rec'] + L['gap'] + L['psu']
P = Panel('P2_panel_lower.png', L['W'], hlow, 3072, PAINT, 0.46)
yR = hlow / 2 - L['rec'] / 2; yP = -hlow / 2 + L['psu'] / 2                                         # центры двух панелей на общей карте, мм
gap = P.d_rect(-L['W'] / 2 - 5, L['W'] / 2 + 5, yP + L['psu'] / 2, yR - L['rec'] / 2); P.ao = np.maximum(P.ao, 0.6 * np.exp(-np.clip(gap, 0, 99) / 1.2))   # щель между приборами
Sc, Ky, J, Sl, Mp, Lp = L['screen'], L['keys'], L['jog'], L['slots'], L['meterPsu'], L['lamp']
P.part(P.d_rect(Sc['x0'] - 6, Sc['x1'] + 6, -Sc['h'] / 2 - 6, Sc['h'] / 2 + 6, 3, yR), shadow=2.0, depth=0.5)
for kx in Ky['x']:
    dkey = P.d_rect(kx - Ky['w'] / 2, kx + Ky['w'] / 2, Ky['y'] - Ky['h'] / 2, Ky['y'] + Ky['h'] / 2, 1.8, yR); P.part(dkey, shadow=1.4, depth=0.5); P.touch(dkey, 0.4, 9, 0.9)
dj = P.d_circle(J['x'], J['y'], yR) - (J['r'] + J['ring']); P.part(dj, shadow=2.4, depth=0.55); P.touch(dj, 0.8, 18, 0.9)
dsl = np.full((P.H, P.W), 99.0, np.float32)
for ry in Sl['rows']:
    for i in range(Sl['n']):
        cx = Sl['x0'] + i * Sl['pitch']; dsl = np.minimum(dsl, P.d_rect(cx - Sl['w'] / 2, cx + Sl['w'] / 2, ry - Sl['h'] / 2, ry + Sl['h'] / 2, Sl['w'] / 2 - 0.05, yP))
P.hole(dsl, 0.5); P.dust = np.maximum(P.dust, 0.4 * np.exp(-np.clip(dsl, 0, 99) / 1.2) * (dsl < 4))
P.part(P.d_rect(Mp['x'] - Mp['w'] / 2 - 4, Mp['x'] + Mp['w'] / 2 + 4, Mp['y'] - Mp['h'] / 2 - 4, Mp['y'] + Mp['h'] / 2 + 4, 3, yP), shadow=1.8, depth=0.5)
P.part(P.d_circle(Lp['x'], Lp['y'], yP) - (Lp['r'] + 1.6), shadow=1.2, depth=0.45)
for yc_, hh_ in ((yR, L['rec']), (yP, L['psu'])): P.stripe(P.d_rect(-L['W'] / 2 - 5, L['W'] / 2 + 5, -hh_ / 2 + ST[0], -hh_ / 2 + ST[1], 0, yc_), OLIVE)
P.corner_screws(L['W'], L['rec'], yR); P.corner_screws(L['W'], L['psu'], yP); P.printed('print_low.png'); P.sticker('stk_low.png'); P.save('low')

# ---------------- боковина (обе стороны — одна карта, вторая зеркальна) ----------------
C = L['cheek']
P = Panel('P3_side_plate.png', C['d'], C['h'], 1536, OLIVE, 0.50)
P.grease *= 0.45; P.haze *= 0.6                                                                    # на фото след рук слишком явный — оставить намёком
hx = C['d'] * (0.5 - C['hole']['z'] / C['d']) - C['d'] / 2                                           # u = 0,5 − z / d
dh = P.d_rect(hx - C['hole']['w'] / 2, hx + C['hole']['w'] / 2, C['hole']['y'] - C['hole']['h'] / 2, C['hole']['y'] + C['hole']['h'] / 2, C['hole']['h'] / 2 - 0.05)
P.hole(dh, 0.6); P.touch(dh, 0.3, 26, 1.0)                                                         # вырез для руки: краска вокруг заглажена ладонями
for zz, yy in ((110, 170), (-110, 170), (110, 20), (-110, 20), (110, -160), (-110, -160)): P.part(P.d_circle(-zz, yy) - 4.2, shadow=0.9, depth=0.35, groove=0.2)
P.save('cheek')

# ---------------- крышка (и задние стенки) ----------------
P = Panel('P4_top_cover.png', L['W'], L['D'], 2048, OLIVE, 0.50)
A, Lb = L['antenna'], L['label']
P.part(P.d_rect(A['x'] - 8, A['x'] + 8, -A['z'] - 6, -A['z'] + 6, 1.0), shadow=1.4, depth=0.45)     # v = −z / D + 0,5: зад — сверху карты
P.dust = np.maximum(P.dust, 0.5 * (0.5 + 0.5 * P.nz2))                                              # на крышке пыль лежит ровнее
P.save('cover')

# ---------------- зад целиком: три задние стенки одной картой (bx — вправо, если смотреть сзади) ----------------
Ht = L['rx'] + L['rec'] + L['psu'] + 2 * L['gap']; yRX = Ht / 2 - L['rx'] / 2; yREC = -Ht / 2 + L['psu'] + L['gap'] + L['rec'] / 2; yPSU = -Ht / 2 + L['psu'] / 2
P = Panel('P4_top_cover.png', L['W'], Ht, 3072, [0.028, 0.027, 0.027], 0.50, flip=True); Bk = L['back']
for yg in (yRX - L['rx'] / 2 - L['gap'] / 2, yPSU + L['psu'] / 2 + L['gap'] / 2):
    P.ao = np.maximum(P.ao, 0.6 * np.exp(-np.clip(P.d_rect(-L['W'] / 2 - 5, L['W'] / 2 + 5, yg - L['gap'] / 2, yg + L['gap'] / 2), 0, 99) / 1.2))
R = Bk['rx']; P.part(P.d_rect(R['ant'][0] - 12.7, R['ant'][0] + 12.7, R['ant'][1] - 12.7, R['ant'][1] + 12.7, 2.2, yRX), shadow=2.0, depth=0.55)
for q, r in ((R['gnd'], 5.0), (R['out'], 6.2), (R['dc'], 6.4)): P.part(P.d_circle(q[0], q[1], yRX) - r, shadow=1.6, depth=0.5)
P.part(P.d_rect(R['clamp'][0] - 8, R['clamp'][0] + 8, R['clamp'][1] - 15, R['clamp'][1] + 15, 3, yRX), shadow=1.4, depth=0.45)
V = R['vents']; dv = np.full((P.H, P.W), 99.0, np.float32)
for ry in V['rows']:
    for i in range(V['n']):
        cx = V['x0'] + i * V['pitch']; dv = np.minimum(dv, P.d_rect(cx - V['w'] / 2, cx + V['w'] / 2, ry - V['h'] / 2, ry + V['h'] / 2, V['w'] / 2 - 0.05, yRX))
P.hole(dv, 0.5); P.dust = np.maximum(P.dust, 0.5 * np.exp(-np.clip(dv, 0, 99) / 1.4) * (dv < 5))
dcoil = np.abs(P.d_circle(R['coil'][0], R['coil'][1], yRX) - R['coil'][2]) - 6.0; P.ao = np.maximum(P.ao, 0.35 * np.exp(-np.clip(dcoil, 0, 99) / 6.0))   # тень под витками кабеля
R = Bk['rec']
for q, r in ((R['in1'], 6.2), (R['in2'], 6.2), (R['dc'], 6.4)): P.part(P.d_circle(q[0], q[1], yREC) - r, shadow=1.6, depth=0.5)
R = Bk['psu']; S = R['sink']; P.part(P.d_rect(S[0] - S[2] / 2, S[0] + S[2] / 2, S[1] - S[3] / 2, S[1] + S[3] / 2, 1, yPSU), shadow=5.0, depth=0.6)
for q in R['posts']: P.part(P.d_circle(q[0], q[1], yPSU) - 6.4, shadow=1.8, depth=0.5)
P.part(P.d_circle(R['fuse'][0], R['fuse'][1], yPSU) - 7.4, shadow=1.8, depth=0.5)
P.part(P.d_rect(R['iec'][0] - 16, R['iec'][0] + 16, R['iec'][1] - 13, R['iec'][1] + 13, 3, yPSU), shadow=2.0, depth=0.55)
for yc, hh in ((yRX, L['rx']), (yREC, L['rec']), (yPSU, L['psu'])): P.corner_screws(L['W'], hh, yc)
P.dust = np.maximum(P.dust, 0.35 * (0.4 + 0.6 * P.nz2))                                             # сзади пыли больше
P.sticker('print_back.png'); P.save('back', 3)

# ---------------- клавиши (вид AC-F): чёрный корпус и светящаяся линза ----------------
# Клетка карты — 24 × 15 мм (место клавиши на панели); в середине — линза, вокруг — чёрный пластик корпуса.
# Цвет, следы и блеск линзы — с фото без света (K2); свечение — с фото со светом (K3); знаки — вёрстка.
def lenses(file):
    img = cv2.imread(os.path.join(GEN4, file)); v = blur(img.max(2).astype(np.float32) / 255.0, 6)
    lo, hi = float(np.percentile(v, 5)), float(np.percentile(v, 95)); m = (v > lo + 0.2 * (hi - lo)).astype(np.uint8)
    n, lab, stats, cen = cv2.connectedComponentsWithStats(m, 8)
    boxes = sorted([tuple(int(q) for q in stats[i][:4]) for i in sorted(range(1, n), key=lambda i: -stats[i][4])[:4]])
    assert len(boxes) == 4, boxes
    out = []
    for (x, y, w, h) in boxes:
        ix, iy = int(w * 0.04), int(h * 0.04); c = img[y + iy:y + h - iy, x + ix:x + w - ix]
        if c.shape[0] > c.shape[1]: c = cv2.rotate(c, cv2.ROTATE_90_CLOCKWISE)
        out.append(c)
    return out
Ky = L['keys']; KW, KH = 384, 240; kpm = KW / Ky['w']; lw = int(round((Ky['lens'][0] + 1.0) * kpm)); lh = int(round((Ky['lens'][1] + 1.0) * kpm))
sym = cv2.imread(os.path.join(SRC, 'keys_sym.png'), cv2.IMREAD_UNCHANGED); assert sym is not None
sym_a = cv2.resize(sym[..., 3], (KW * 4, KH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
off, lit = lenses('K2_lenses_off.png'), lenses('K3_lenses_lit.png')
ys, xs = np.mgrid[0:KH, 0:KW].astype(np.float32); rc = 1.6
dx = np.abs(xs - (KW - 1) / 2) - (lw / 2 - rc * kpm); dy = np.abs(ys - (KH - 1) / 2) - (lh / 2 - rc * kpm)
dl = (np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0)) / kpm - rc      # мм от края линзы (внутри — отрицательное)
lm = np.clip(-dl / 0.12, 0, 1); rr2 = ((xs - KW / 2) / (lw / 2)) ** 2 + ((ys - KH / 2) / (lh / 2)) ** 2
x0, y0 = (KW - lw) // 2, (KH - lh) // 2
ca, cr, chh, ce = [], [], [], []
for i in range(4):
    sa = sym_a[:, i * KW:(i + 1) * KW] * lm
    o_ = np.zeros((KH, KW, 3), np.float32); l_ = np.zeros_like(o_)
    o_[y0:y0 + lh, x0:x0 + lw] = (cv2.resize(off[i], (lw, lh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0) ** 2.2
    l_[y0:y0 + lh, x0:x0 + lw] = (cv2.resize(lit[i], (lw, lh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0) ** 2.2
    gl = np.sqrt(o_.mean(2)); inner = gl[y0 + lh // 4:y0 + 3 * lh // 4, x0 + lw // 4:x0 + 3 * lw // 4]
    med = np.median(o_[y0 + lh // 4:y0 + 3 * lh // 4, x0 + lw // 4:x0 + 3 * lw // 4].reshape(-1, 3), 0)
    big = (blur(gl, 10) / (float(np.median(inner)) + 1e-4) - 1.0) * lm                     # крупно: блик заглаженной середины, тёмная кромка
    fine = (gl / (blur(gl, 4) + 1e-3) - 1.0) * lm                                         # мелко: волосяные царапины, пыль, литой бортик
    nzk = np.clip(noise((KH, KW), 1.2) * 0.3 + 0.5, 0, 1)
    lens = med * (1 + np.clip(big, -0.40, 0.08) + 0.9 * np.clip(fine, -0.4, 0.3))[..., None]   # блик с фото в цвет не идёт — он уходит в гладкость
    house = np.array([0.0026, 0.0026, 0.0028], np.float32) * (1 + 0.5 * (nzk - 0.5))[..., None]
    alb = house * (1 - lm[..., None]) + 0.16 * lens * lm[..., None]; alb = alb * (1 - sa[..., None]) + 0.004 * sa[..., None]
    rough = (0.50 + 0.12 * (nzk - 0.5)) * (1 - lm) + lm * np.clip(0.36 - 0.5 * np.clip(big, 0, 0.5) - 0.07 * np.clip(1 - rr2, 0, 1) + 0.9 * np.abs(fine), 0.10, 0.75)
    rough = rough * (1 - sa) + 0.55 * sa
    hh = lm * (0.05 * np.clip(1 - rr2, 0, 1) + 0.012 * fine) + 0.002 * sa               # линза чуть выпуклая
    mn = med / (float(med.max()) + 1e-6)
    em = blur(l_, 0.8).max(2)[..., None] * (0.12 + 0.88 * mn) ** 1.25 * lm[..., None] * (1 - 0.94 * sa[..., None])     # знак не пропускает свет
    ca.append(alb); cr.append(rough); chh.append(hh); ce.append(em)
ka, kr, kh, ke = np.hstack(ca), np.hstack(cr), np.hstack(chh), np.hstack(ce); kn = normal_from(blur(kh, 1.0), 1.0 / kpm)
for d, k in (('pack', 1.0), ('pack_low', 0.5)):
    sz = (int(KW * 4 * k), int(KH * k))
    cv2.imwrite(os.path.join(OUT, d, 'keys_a.jpg'), cv2.resize(u8(ka ** (1 / 2.2)), sz, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(os.path.join(OUT, d, 'keys_e.jpg'), cv2.resize(u8(np.clip(ke, 0, 1) ** (1 / 2.2)), sz, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    hz = (sz[0] // 2, sz[1] // 2)
    cv2.imwrite(os.path.join(OUT, d, 'keys_orm.jpg'), cv2.resize(u8(np.dstack([np.zeros_like(kr), kr, np.ones_like(kr)])), hz, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(os.path.join(OUT, d, 'keys_n.png'), n_img(resize_n(kn, hz)), [cv2.IMWRITE_PNG_COMPRESSION, 9])
cv2.imwrite(os.path.join(SRC, 'keys_view.jpg'), np.vstack([u8(ka ** (1 / 2.2)), u8(np.clip(ke, 0, 1) ** (1 / 2.2)), u8(cv2.merge([kr] * 3))]))
report['keys'] = {'lenses': 4, 'lens_px': [lw, lh]}

# ---------------- лицо чёрной ручки (KN1): следы пальцев и царапины с фото ----------------
img = cv2.imread(os.path.join(GEN4, 'KN1_knob_face.png')); g = lum(img); dm = blur(g, 5) < 0.5 * float(np.median(g[:60, :]))
cols = np.where(dm.mean(0) > 0.08)[0]; rows = np.where(dm.mean(1) > 0.08)[0]; cx, cy = (cols[0] + cols[-1]) / 2, (rows[0] + rows[-1]) / 2; rad = min(cols[-1] - cols[0], rows[-1] - rows[0]) / 2 * 0.93
KT = 768; crop = cv2.resize(img[int(cy - rad):int(cy + rad), int(cx - rad):int(cx + rad)], (KT, KT), interpolation=cv2.INTER_AREA); g = lum(crop)
big = np.clip(blur(g, 26) / (float(np.median(g)) + 1e-4) - 1.0, -0.5, 0.8)                 # светлые пятна на фото — заглаженные пальцами места
thin = np.clip((g - med8(g, 9) - 0.02) / 0.10, 0, 1)                                       # царапины, пылинки, щербинки
ta = 0.0016 * (1 + 0.35 * big) + 0.016 * thin; ta = np.dstack([ta * 1.02, ta, ta * 0.98])
tr = np.clip(0.42 - 0.24 * big + 0.28 * thin, 0.16, 0.85); tn = normal_from(blur(-0.006 * thin, 0.8), 2 * 27.0 / KT)
for d, k in (('pack', 1.0), ('pack_low', 0.5)):
    sz = (int(KT * k), int(KT * k)); half = (sz[0] // 2, sz[1] // 2)
    cv2.imwrite(os.path.join(OUT, d, 'knobtop_a.jpg'), cv2.resize(u8(ta ** (1 / 2.2)), sz, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(os.path.join(OUT, d, 'knobtop_orm.jpg'), cv2.resize(u8(np.dstack([np.zeros_like(tr), tr, np.ones_like(tr)])), half, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(os.path.join(OUT, d, 'knobtop_n.png'), n_img(resize_n(tn, half)), [cv2.IMWRITE_PNG_COMPRESSION, 9])
report['knobtop'] = {'disc_r_px': round(float(rad))}

# ---------------- юбка ручки и кольцо колеса: бирюзовый анодированный алюминий (T1), две клетки ----------------
# Фото листа разворачивается по кругу: шлифовка идёт вокруг оси, как у точёной детали. Клетка 0 — юбка ручки настройки с охристой
# дугой, клетка 1 — кольцо колеса без дуги. У наружной кромки анодировка местами стёрта до металла — слегка.
t1 = cv2.imread(os.path.join(GEN4, 'T1_teal_anodised.png')).astype(np.float32) / 255.0; Hs, Ws = t1.shape[:2]
Rs = float(L['knob']['skirt']); spm = Ws / (2 * np.pi * 36.0); sy0 = int(Hs * 0.76); strip = t1[sy0:sy0 + int(24 * spm) + 4]
wx = ramp(Ws, 1.6)[None, :, None]; strip = strip * wx + np.roll(strip, Ws // 2, 1) * (1 - wx)        # по окружности — без шва
SK = 1024; ys, xs = np.mgrid[0:SK, 0:SK].astype(np.float32); Xm = (xs - (SK - 1) / 2) / (SK / 2) * Rs * 1.015; Ym = ((SK - 1) / 2 - ys) / (SK / 2) * Rs * 1.015
rm = np.hypot(Xm, Ym); th = np.arctan2(Ym, Xm)
warp = cv2.remap(strip, ((th + np.pi) / (2 * np.pi) * (Ws - 1)).astype(np.float32), np.clip((Rs + 1 - rm) * spm, 0, strip.shape[0] - 1).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
g = lum((warp * 255).astype(np.uint8)); fine = np.clip(g / (blur(g, 6) + 1e-3) - 1.0, -0.3, 0.3); thin = np.clip((g - med8(g, 7) - 0.035) / 0.12, 0, 1)
med = np.median((warp ** 2.2).reshape(-1, 3), 0)                                                        # BGR, линейный
nz_a = np.clip(noise((SK, SK), 9) * 0.5 + 0.5, 0, 1); nz_f = np.clip(noise((SK, SK), 1.2) * 0.5 + 0.5, 0, 1)
edge = np.clip((rm / Rs - 0.972) / 0.02, 0, 1) * (0.2 + 0.5 * np.clip((nz_a - 0.42) / 0.35, 0, 1)) * (0.6 + 0.4 * nz_f) * 0.55   # кромка: анодировка стёрта местами
OCHRE = np.array([0.042, 0.254, 0.434], np.float32)                                                    # BGR, линейный: охра #b08a3a
deg = (np.degrees(th) + 50.0) % 360.0; arc = np.clip((0.6 - np.abs(rm - 36.3)) / 0.08, 0, 1) * (deg <= 280.0)
arc = arc * np.clip(1.05 - 1.3 * thin - 0.55 * (nz_f > 0.80), 0, 1)                                    # краска дуги местами стёрта
sa_, so_, sh_ = [], [], []
for cell in (0, 1):
    a_ = arc if cell == 0 else np.zeros_like(arc); w = np.clip(edge + thin, 0, 1)
    alb = (med * 1.3)[None, None, :] * (1 + 1.3 * fine)[..., None]; alb = alb * (1 - w[..., None]) + 0.72 * w[..., None]
    alb = alb * (1 - a_[..., None]) + OCHRE * a_[..., None]
    rough = np.clip(0.36 + 0.5 * fine, 0.2, 0.6) * (1 - w) + 0.30 * w; rough = rough * (1 - a_) + 0.52 * a_
    metal = 1.0 - a_; hh = 0.004 * fine - 0.003 * thin + 0.008 * blur(a_, 0.8)
    sa_.append(alb); so_.append(np.dstack([metal, rough, np.ones_like(rough)])); sh_.append(hh)
S_a, S_o, S_n = np.hstack(sa_), np.hstack(so_), normal_from(blur(np.hstack(sh_), 0.7), 2 * Rs * 1.015 / SK)
for d, k in (('pack', 1.0), ('pack_low', 0.5)):
    sz = (int(SK * 2 * k), int(SK * k)); half = (sz[0] // 2, sz[1] // 2)
    cv2.imwrite(os.path.join(OUT, d, 'skirt_a.jpg'), cv2.resize(u8(np.clip(S_a, 0, 1) ** (1 / 2.2)), sz, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(os.path.join(OUT, d, 'skirt_orm.jpg'), cv2.resize(u8(S_o), half, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(os.path.join(OUT, d, 'skirt_n.png'), n_img(resize_n(S_n, half)), [cv2.IMWRITE_PNG_COMPRESSION, 9])
cv2.imwrite(os.path.join(SRC, 'skirt_view.jpg'), cv2.resize(u8(np.clip(S_a, 0, 1) ** (1 / 2.2)), (1024, 512), interpolation=cv2.INTER_AREA))
report['skirt'] = {'teal_lin_bgr': [round(float(v), 3) for v in med]}

# ---------------- табличка монтажника: фото пустой таблички (N1) + гравировка из вёрстки ----------------
img = cv2.imread(os.path.join(GEN2, 'N1_nameplate.png')); g = lum(img); bg = float(np.median(g[:40, :])); bright = g > bg + 0.08
cols = np.where(bright.mean(0) > 0.35)[0]; rows = np.where(bright.mean(1) > 0.35)[0]; px0, px1, py0, py1 = cols[0], cols[-1], rows[0], rows[-1]
plate = img[py0:py1, px0:px1]; pg = cv2.cvtColor(plate, cv2.COLOR_BGR2GRAY); ph, pw = pg.shape
# заклёпки на фото: по одной в каждом углу; фото растягивается так, чтобы они легли под заклёпки модели
cen = []
for cy0, cy1 in ((0, ph // 2), (ph // 2, ph)):
    for cx0, cx1 in ((0, pw // 4), (3 * pw // 4, pw)):
        c = cv2.HoughCircles(cv2.medianBlur(pg[cy0:cy1, cx0:cx1], 5), cv2.HOUGH_GRADIENT, 1.2, 80, param1=120, param2=22, minRadius=int(ph * 0.035), maxRadius=int(ph * 0.11))
        cen.append((cx0 + float(c[0][0][0]), cy0 + float(c[0][0][1])) if c is not None else None)
T = L['plate']; PW, PH = 1056, 352; pm = PW / T['w']
if all(cen):
    fx0 = (cen[0][0] + cen[2][0]) / 2; fx1 = (cen[1][0] + cen[3][0]) / 2; fy0 = (cen[0][1] + cen[1][1]) / 2; fy1 = (cen[2][1] + cen[3][1]) / 2
    tx0, tx1, ty0, ty1 = 3.6 * pm, PW - 3.6 * pm, 3.6 * pm, PH - 3.6 * pm
    sx = (tx1 - tx0) / (fx1 - fx0); sy = (ty1 - ty0) / (fy1 - fy0); A = np.float32([[sx, 0, tx0 - fx0 * sx], [0, sy, ty0 - fy0 * sy]])
    plate = cv2.warpAffine(plate, A, (PW, PH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); report['plate'] = {'rivets': 'found'}
else:
    plate = cv2.resize(plate, (PW, PH), interpolation=cv2.INTER_AREA); report['plate'] = {'rivets': 'not found'}
pl = lum(plate); rel = pl / (blur(pl, 40) + 1e-4) - 1.0; grime = np.clip(-blur(rel, 2.0) * 6, 0, 1)
txt = cv2.imread(os.path.join(SRC, 'plate.png')); ta = np.clip((0.45 - lum(cv2.resize(txt, (PW, PH), interpolation=cv2.INTER_AREA))) / 0.25, 0, 1)   # гравировка: тёмные штрихи вёрстки
pa = np.array([0.56, 0.57, 0.57], np.float32) * (1 + 0.8 * np.clip(rel, -0.6, 0.6)[..., None]); pa = pa * (1 - ta[..., None]) + 0.03 * ta[..., None]
pr = np.clip(0.34 + 0.35 * grime + 0.5 * np.abs(rel), 0.15, 0.9) * (1 - ta) + 0.62 * ta; pmt = (1 - 0.6 * grime) * (1 - ta)
pn = normal_from(blur(0.05 * rel - 0.05 * blur(ta, 1.0), 1.0), 1.0 / pm)
for d, k in (('pack', 1.0), ('pack_low', 0.5)):
    sz = (int(PW * k), int(PH * k))
    cv2.imwrite(os.path.join(OUT, d, 'plate_a.jpg'), cv2.resize(u8(pa), sz, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    hz = (sz[0] // 2, sz[1] // 2)
    cv2.imwrite(os.path.join(OUT, d, 'plate_orm.jpg'), cv2.resize(u8(np.dstack([pmt, pr, 1 - 0.4 * grime])), hz, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(os.path.join(OUT, d, 'plate_n.png'), n_img(resize_n(pn, hz)), [cv2.IMWRITE_PNG_COMPRESSION, 9])

# ---------------- головки винтов: три клетки с фото (S1) ----------------
img = cv2.imread(os.path.join(GEN2, 'S1_screws.png')); g8 = cv2.medianBlur(cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), 7)
hc = cv2.HoughCircles(g8, cv2.HOUGH_GRADIENT, 1.5, g8.shape[0] * 0.5, param1=90, param2=30, minRadius=int(g8.shape[0] * 0.22), maxRadius=int(g8.shape[0] * 0.42))   # три круглые головки
assert hc is not None and len(hc[0]) >= 3, hc
circ = sorted([(float(c[0]) * 4, float(c[1]) * 4, float(c[2]) * 4) for c in hc[0][:3]])
SC = 256; sa, sh = [], []
for (cx, cy, rad) in circ:
    rad *= 1.03
    crop = img[int(cy - rad):int(cy + rad), int(cx - rad):int(cx + rad)]; crop = cv2.resize(crop, (SC, SC), interpolation=cv2.INTER_AREA)
    ys, xs = np.mgrid[0:SC, 0:SC].astype(np.float32); rr2 = np.hypot(xs - SC / 2, ys - SC / 2) / (SC / 2); edge = crop[int(SC * 0.5), int(SC * 0.08)].astype(np.float32)
    m = np.clip((1.0 - rr2) / 0.04, 0, 1)[..., None]; crop = (crop * m + edge * (1 - m)).astype(np.uint8)                              # вне круга — цвет кромки головки
    sa.append((crop.astype(np.float32) / 255.0) ** 2.2); sh.append(blur(lum(crop), 2.0) * 0.0006 * SC)
S_a = np.hstack(sa); S_n = normal_from(np.hstack(sh), 1.0)
for d, k in (('pack', 1.0), ('pack_low', 0.5)):
    sz = (int(SC * 3 * k), int(SC * k))
    cv2.imwrite(os.path.join(OUT, d, 'screws_a.jpg'), cv2.resize(u8(S_a ** (1 / 2.2)), sz, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(os.path.join(OUT, d, 'screws_n.png'), n_img(resize_n(S_n, sz)), [cv2.IMWRITE_PNG_COMPRESSION, 9])
report['screws'] = {'found': len(circ), 'r_px': [round(c[2]) for c in circ]}

# =============================================================== 3. вёрстка: шкала, метки, приборы, табличка, ярлык
def put(src, dst, width, alpha=False):
    im = cv2.imread(os.path.join(SRC, src), cv2.IMREAD_UNCHANGED if alpha else cv2.IMREAD_COLOR); assert im is not None, src
    for d, k in (('pack', 1.0), ('pack_low', 0.5)):
        w = int(width * k); h = int(round(im.shape[0] * w / im.shape[1])); r = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(OUT, d, dst), r, [cv2.IMWRITE_PNG_COMPRESSION, 9] if dst.endswith('.png') else [cv2.IMWRITE_JPEG_QUALITY, 93])
put('scale.png', 'scale_a.jpg', 4096); put('marks.png', 'scale_marks.png', 2048, True); put('meter_sig.png', 'meter_sig_a.jpg', 1024); put('meter_psu.png', 'meter_psu_a.jpg', 768)
put('label.png', 'label_a.jpg', 1024)
for d in ('pack', 'pack_low'):
    fs = os.listdir(os.path.join(OUT, d)); report['files_' + d] = len(fs); report['size_' + d + '_MB'] = round(sum(os.path.getsize(os.path.join(OUT, d, f)) for f in fs) / 1048576, 2)
json.dump(report, open(os.path.join(OUT, '_maps_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(report, ensure_ascii=False))
