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
# Запуск:  python tools/make_maps.py <gen38> <textures/pbr>
import sys, os, json
import numpy as np
import cv2

GEN, OUT = sys.argv[1], sys.argv[2]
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
TS = 1024; T_PX = 10.0 / TS
def micro(src, name, slope, r_fine, r_band, clip=3.5, box=(160, 160, 1888, 1888), med=0):
    Lm = lum(cv2.resize(cv2.imread(os.path.join(GEN, src)), (2048, 2048), interpolation=cv2.INTER_AREA))
    Lm = Lm[box[1]:box[3], box[0]:box[2]]; Lm = cv2.resize(Lm, (2048, 2048), interpolation=cv2.INTER_CUBIC)      # без краёв кадра (затемнение у края)
    d = Lm - blur(Lm, 90); d = d / (np.sqrt(blur(d * d, 160)) + 1e-4)
    d = np.clip(d, -clip, clip)
    if med: d = cv2.medianBlur(d.astype(np.float32), med)                                             # отдельные царапины из плитки убрать: они повторялись бы (ART-113)
    d = tile2(d, keep_var=True)
    d = cv2.resize(d, (TS, TS), interpolation=cv2.INTER_AREA); d = d / (d.std() + 1e-6)
    band = tile2(blur(d, 5)); band = band / (band.std() + 1e-6)
    n = normal_from(d * T_PX * slope, T_PX)
    o = 0.5 + 0.5 * np.clip((r_fine * d + r_band * band) / 2.6, -1, 1)
    for dname, s_ in (('pack', TS), ('pack_low', TS // 2)):
        cv2.imwrite(os.path.join(OUT, dname, name + '_n.png'), n_img(resize_n(n, (s_, s_))), [cv2.IMWRITE_PNG_COMPRESSION, 9])
        cv2.imwrite(os.path.join(OUT, dname, name + '_o.jpg'), u8(cv2.merge([cv2.resize(o, (s_, s_), interpolation=cv2.INTER_AREA)] * 3)), [cv2.IMWRITE_JPEG_QUALITY, 93])
    report[name] = {'slope_rms': round(float(np.sqrt((n[..., 0] ** 2 + n[..., 1] ** 2).mean())), 3)}
micro('M1_paint_micro.png', 'mpaint', 0.085, 0.9, 0.35, 2.0, (330, 560, 1730, 1960), 5)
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
        self.print_a = None; self.nz = np.clip(noise((self.H, self.W), 0.6 * p) * 0.35 + 0.5, 0, 1); self.nz2 = np.clip(noise((self.H, self.W), 6 * p) * 0.35 + 0.5, 0, 1)
        ys, xs = np.mgrid[0:self.H, 0:self.W].astype(np.float32); self.xs, self.ys = xs, ys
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
    def build(self):
        p = self.ppm; edge = np.minimum(np.minimum(self.xs, self.W - 1 - self.xs), np.minimum(self.ys, self.H - 1 - self.ys)) / p
        low = np.clip(1 - (self.H - 1 - self.ys) / p / 7.0, 0, 1)                                    # пыль у нижней кромки
        dust = np.clip(np.maximum(self.dust, 0.55 * low ** 2) * (0.4 + 0.6 * self.nz) + 0.35 * self.haze, 0, 1)
        scuff = np.clip(1 - edge / 2.5, 0, 1) * (self.nz2 > 0.62) * self.nz                          # потёртости у самых краёв
        alb = self.base * (1 + 0.20 * self.haze[..., None] - 0.16 * self.grease[..., None]) + 0.12 * self.scr[..., None] + 0.035 * dust[..., None] + 0.03 * scuff[..., None] + 0.012 * self.polish[..., None]
        rough = self.rough + 0.15 * dust + 0.10 * self.scr - 0.16 * self.grease - 0.17 * self.polish + 0.06 * scuff + 0.04 * (self.nz2 - 0.5)
        metal = np.clip(self.metal + 0.8 * np.clip(self.scr - 0.75, 0, 1) * 4, 0, 1)
        h = self.h - 0.004 * self.scr
        if self.print_a is not None:                                                                # шелкография: белая краска, чуть выпуклая, местами стёрта
            a = self.print_a * np.clip(1.05 - 0.7 * self.scr - 0.35 * self.polish - 0.25 * (self.nz > 0.82), 0, 1)
            alb = alb * (1 - a[..., None]) + np.array([0.60, 0.62, 0.62], np.float32) * a[..., None]; rough = rough * (1 - a) + 0.55 * a; h = h + 0.006 * blur(a, 0.8)
        ao = np.clip(1 - self.ao, 0, 1); alb = alb * (0.72 + 0.28 * ao[..., None])
        return np.clip(alb, 0, 1), np.clip(rough, 0.06, 1), metal, ao, normal_from(blur(h, 0.7), 1.0 / p)
    def save(self, name):
        alb, rough, metal, ao, nrm = self.build(); orm = np.dstack([metal, rough, ao])
        for d, k in (('pack', 1.0), ('pack_low', 0.5)):
            size = (int(self.W * k), int(self.H * k)); half = (size[0] // 2, size[1] // 2)
            cv2.imwrite(os.path.join(OUT, d, name + '_a.jpg'), cv2.resize(u8(alb), size, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
            cv2.imwrite(os.path.join(OUT, d, name + '_orm.jpg'), cv2.resize(u8(orm), half, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
            cv2.imwrite(os.path.join(OUT, d, name + '_n.png'), n_img(resize_n(nrm, half)), [cv2.IMWRITE_PNG_COMPRESSION, 9])
        cv2.imwrite(os.path.join(SRC, name + '_albedo_view.jpg'), cv2.resize(u8(np.clip(alb * 2.2, 0, 1)), (self.W // 3, self.H // 3), interpolation=cv2.INTER_AREA))
        cv2.imwrite(os.path.join(SRC, name + '_rough_view.jpg'), cv2.resize(u8(rough), (self.W // 3, self.H // 3), interpolation=cv2.INTER_AREA))
        report[name] = {'px': [self.W, self.H], 'px_per_cm': round(self.ppm * 10), 'rough_mean': round(float(rough.mean()), 3)}
    def printed(self, file):
        im = cv2.imread(os.path.join(SRC, file), cv2.IMREAD_UNCHANGED); assert im is not None, file
        self.print_a = cv2.resize(im[..., 3], (self.W, self.H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0

PAINT = [0.060, 0.058, 0.056]                                                                       # BGR, линейный: тёмно-серая сатиновая краска
# ---------------- лицо приёмника ----------------
P = Panel('P1_panel_receiver.png', L['W'], L['rx'], 4096, PAINT, 0.46)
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
P.printed('print_rx.png'); P.save('rx')

# ---------------- лица регистратора и блока питания (одна карта: регистратор сверху) ----------------
hlow = L['rec'] + L['gap'] + L['psu']
P = Panel('P2_panel_lower.png', L['W'], hlow, 4096, PAINT, 0.46)
yR = hlow / 2 - L['rec'] / 2; yP = -hlow / 2 + L['psu'] / 2                                         # центры двух панелей на общей карте, мм
gap = P.d_rect(-L['W'] / 2 - 5, L['W'] / 2 + 5, yP + L['psu'] / 2, yR - L['rec'] / 2); P.ao = np.maximum(P.ao, 0.6 * np.exp(-np.clip(gap, 0, 99) / 1.2))   # щель между приборами
Sc, Ky, J, Sl, Mp, Lp = L['screen'], L['keys'], L['jog'], L['slots'], L['meterPsu'], L['lamp']
P.part(P.d_rect(Sc['x0'] - 6, Sc['x1'] + 6, -Sc['h'] / 2 - 6, Sc['h'] / 2 + 6, 3, yR), shadow=2.0, depth=0.5)
for kx in Ky['x']:
    dkey = P.d_rect(kx - Ky['w'] / 2, kx + Ky['w'] / 2, Ky['y'] - Ky['h'] / 2, Ky['y'] + Ky['h'] / 2, 1.8, yR); P.part(dkey, shadow=1.4, depth=0.5); P.touch(dkey, 0.4, 9, 0.9)
dj = P.d_circle(J['x'], J['y'], yR) - (J['r'] + 2.2); P.part(dj, shadow=2.4, depth=0.55); P.touch(dj, 0.8, 18, 0.9)
dsl = np.full((P.H, P.W), 99.0, np.float32)
for ry in Sl['rows']:
    for i in range(Sl['n']):
        cx = Sl['x0'] + i * Sl['pitch']; dsl = np.minimum(dsl, P.d_rect(cx - Sl['w'] / 2, cx + Sl['w'] / 2, ry - Sl['h'] / 2, ry + Sl['h'] / 2, Sl['w'] / 2 - 0.05, yP))
P.hole(dsl, 0.5); P.dust = np.maximum(P.dust, 0.4 * np.exp(-np.clip(dsl, 0, 99) / 1.2) * (dsl < 4))
P.part(P.d_rect(Mp['x'] - Mp['w'] / 2 - 4, Mp['x'] + Mp['w'] / 2 + 4, Mp['y'] - Mp['h'] / 2 - 4, Mp['y'] + Mp['h'] / 2 + 4, 3, yP), shadow=1.8, depth=0.5)
P.part(P.d_circle(Lp['x'], Lp['y'], yP) - (Lp['r'] + 1.6), shadow=1.2, depth=0.45)
P.printed('print_low.png'); P.save('low')

# ---------------- боковина (обе стороны — одна карта, вторая зеркальна) ----------------
C = L['cheek']
P = Panel('P3_side_plate.png', C['d'], C['h'], 1536, [0.034, 0.033, 0.032], 0.52)
P.grease *= 0.45; P.haze *= 0.6                                                                    # на фото след рук слишком явный — оставить намёком
hx = C['d'] * (0.5 - C['hole']['z'] / C['d']) - C['d'] / 2                                           # u = 0,5 − z / d
dh = P.d_rect(hx - C['hole']['w'] / 2, hx + C['hole']['w'] / 2, C['hole']['y'] - C['hole']['h'] / 2, C['hole']['y'] + C['hole']['h'] / 2, C['hole']['h'] / 2 - 0.05)
P.hole(dh, 0.6); P.touch(dh, 0.3, 26, 1.0)                                                         # вырез для руки: краска вокруг заглажена ладонями
for zz, yy in ((110, 170), (-110, 170), (110, 20), (-110, 20), (110, -160), (-110, -160)): P.part(P.d_circle(-zz, yy) - 4.2, shadow=0.9, depth=0.35, groove=0.2)
P.save('cheek')

# ---------------- крышка (и задние стенки) ----------------
P = Panel('P4_top_cover.png', L['W'], L['D'], 2048, PAINT, 0.50)
A, Lb = L['antenna'], L['label']
P.part(P.d_rect(A['x'] - 8, A['x'] + 8, -A['z'] - 6, -A['z'] + 6, 1.0), shadow=1.4, depth=0.45)     # v = −z / D + 0,5: зад — сверху карты
P.dust = np.maximum(P.dust, 0.5 * (0.5 + 0.5 * P.nz2))                                              # на крышке пыль лежит ровнее
P.save('cover')

# =============================================================== 3. вёрстка: шкала, метки, приборы, табличка, ярлык
def put(src, dst, width, alpha=False):
    im = cv2.imread(os.path.join(SRC, src), cv2.IMREAD_UNCHANGED if alpha else cv2.IMREAD_COLOR); assert im is not None, src
    for d, k in (('pack', 1.0), ('pack_low', 0.5)):
        w = int(width * k); h = int(round(im.shape[0] * w / im.shape[1])); r = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(OUT, d, dst), r, [cv2.IMWRITE_PNG_COMPRESSION, 9] if dst.endswith('.png') else [cv2.IMWRITE_JPEG_QUALITY, 93])
put('scale.png', 'scale_a.jpg', 4096); put('marks.png', 'scale_marks.png', 2048, True); put('meter_sig.png', 'meter_sig_a.jpg', 1024); put('meter_psu.png', 'meter_psu_a.jpg', 768)
put('plate.png', 'plate_a.jpg', 1056); put('label.png', 'label_a.jpg', 1540)
for d in ('pack', 'pack_low'):
    fs = os.listdir(os.path.join(OUT, d)); report['files_' + d] = len(fs); report['size_' + d + '_MB'] = round(sum(os.path.getsize(os.path.join(OUT, d, f)) for f in fs) / 1048576, 2)
json.dump(report, open(os.path.join(OUT, '_maps_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(report, ensure_ascii=False))
