# make_maps.py — карты ручки-диктофона 49 (вторая проба, 27.11.2026).
#
# Отзыв автора на первую пробу: «абсолютно гладкая… у каждого металла есть своя шероховатость, свой бамп… смотреть будут
# вблизи». Поэтому карты — в два слоя:
#   1) общая развёртка корпуса (u — по окружности 34,56 мм, шов сзади; v — по длине 140 мм; 296 пикс/см) — то, что не
#      повторяется: разводы и следы пальцев, длинные царапины, волнистость эмали, сколы у кромок, потёртость под клипом;
#   2) плитки мелкой фактуры 8,64 мм (четыре повтора по окружности, ≈ 1200 пикс/см) — собственная фактура материала:
#      следы точения и полировки вдоль окружности, рябь эмали, поры, микроцарапины. Модуль кладёт плитку поверх развёртки.
# Источники — фото kie.ai (Nano Banana Pro): GEN34 — плоские образцы лака и хрома при ровном свете (S1, S2);
#   GEN35 — макро при косом свете: T1 эмаль, T2 хром, T3 чёрный сатиновый металл (вариант отделки BK-B).
# Выход pack/: body_* (эмаль), bodyb_* (сатин), mlacq_*, msatin_*, mchrome_* (плитки), chrome_* (клип), btn_* (кнопки со
#   значками), flag_a.jpg; pack_low/ — вдвое реже. Нормали и ORM развёртки вдвое реже цвета (ART-90).
#   ORM: R — AO, G — шероховатость, B — металл. У плиток `_o`: G = 0,5 + поправка шероховатости.
# Запуск:  python tools/make_maps.py <gen34> <gen35> <textures/pbr>
import sys, os, json
import numpy as np
import cv2

GEN, GEN2, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
for d in ('src', 'pack', 'pack_low'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
L_MM, PERIM = 140.0, 2 * np.pi * 5.5
AW = 1024; PX = AW / PERIM; AH = int(round(L_MM * PX))        # пикселей на мм: 29,6
rs = np.random.RandomState(4949)
u8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
n_img = lambda n: cv2.cvtColor(((n * 0.5 + 0.5) * 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR)
def lum(img): return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
def blur(a, sig): return cv2.GaussianBlur(a, (0, 0), max(0.4, sig))
def blur_wrap(a, sig, wrap_y=False):      # размытие без шва по u (и по v, если wrap_y)
    p = int(sig * 3) + 2; b = np.pad(a, ((p, p) if wrap_y else (0, 0), (p, p)), mode='wrap'); b = blur(b, sig)
    return b[p:-p, p:-p] if wrap_y else b[:, p:-p]
def med8(a, k): return cv2.medianBlur(np.clip(a * 255, 0, 255).astype(np.uint8), max(3, int(k) | 1)).astype(np.float32) / 255.0
def normal_from(h, per_px):               # h — высота в мм, per_px — мм на пиксель
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / (8 * per_px); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / (8 * per_px)
    n = np.dstack([-gx, gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
def resize_n(n, size):
    r = cv2.resize(n, size, interpolation=cv2.INTER_AREA); return r / np.linalg.norm(r, axis=2, keepdims=True)
def ramp(n, k): t = np.arange(n, dtype=np.float32) / (n - 1); return np.clip(np.sin(np.pi * t) * k, 0, 1)
def wrap_u(f):                            # без шва по окружности
    w = f.shape[1]; wx = ramp(w, 1.7)[None, :]; return f * wx + np.roll(f, w // 2, 1) * (1 - wx)
def tile2(f, keep_var=False):             # без шва по обеим осям; keep_var — не терять контраст в зоне смешения
    h, w = f.shape[:2]; wx = ramp(w, 1.6)[None, :]; wy = ramp(h, 1.6)[:, None]
    g = f * wx + np.roll(f, w // 2, 1) * (1 - wx)
    if keep_var: g = g / np.sqrt(wx ** 2 + (1 - wx) ** 2)
    g2 = g * wy + np.roll(g, h // 2, 0) * (1 - wy)
    if keep_var: g2 = g2 / np.sqrt(wy ** 2 + (1 - wy) ** 2)
    return g2
def noise(shape, sig, wrap_y=False):      # плавный шум, среднее 0, разброс 1, без шва по u
    n = blur_wrap(rs.normal(0, 1, shape).astype(np.float32), sig, wrap_y); return (n - n.mean()) / (n.std() + 1e-6)
def save_pair(name, color, q=92):
    for d, k in (('pack', 1.0), ('pack_low', 0.5)):
        im = color if k == 1 else cv2.resize(color, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(OUT, d, name), im, [cv2.IMWRITE_JPEG_QUALITY, q] if name.endswith('.jpg') else [cv2.IMWRITE_PNG_COMPRESSION, 9])
report = {'atlas': [AW, AH, round(PX * 10)]}

# =============================================================== 1. плитки мелкой фактуры (GEN35)
TS = 1024; TILE_MM = PERIM / 4; T_PX = TILE_MM / TS                     # 8,4 мкм на пиксель
def micro(src, name, slope, r_fine, r_band, clip=3.5):
    L = lum(cv2.resize(cv2.imread(os.path.join(GEN2, src)), (2048, 2048), interpolation=cv2.INTER_AREA))
    d = L - blur(L, 90)                                                 # убрать пятно света
    d = d / (np.sqrt(blur(d * d, 160)) + 1e-4)                          # выровнять контраст по кадру
    d = np.clip(d, -clip, clip); d = tile2(d, keep_var=True)
    d = cv2.resize(d, (TS, TS), interpolation=cv2.INTER_AREA); d = d / (d.std() + 1e-6)
    band = tile2(blur(d, 5), False); band = band / (band.std() + 1e-6)  # полосы: группы штрихов блестят по-разному
    h = d * T_PX * slope                                                # высота в мм: наклон ≈ slope на пиксель при разбросе 1
    n = normal_from(h, T_PX)
    rd = np.clip((r_fine * d + r_band * band) / 2.6, -1, 1)             # поправка шероховатости
    o = 0.5 + 0.5 * rd
    for dname, s_ in (('pack', TS), ('pack_low', TS // 2)):
        cv2.imwrite(os.path.join(OUT, dname, name + '_n.png'), n_img(resize_n(n, (s_, s_))), [cv2.IMWRITE_PNG_COMPRESSION, 9])
        cv2.imwrite(os.path.join(OUT, dname, name + '_o.jpg'), u8(cv2.merge([cv2.resize(o, (s_, s_), interpolation=cv2.INTER_AREA)] * 3)), [cv2.IMWRITE_JPEG_QUALITY, 93])
    report[name] = {'slope_rms': round(float(np.sqrt((n[..., 0] ** 2 + n[..., 1] ** 2).mean())), 3)}
    return d
micro('T1_lacquer_micro.png', 'mlacq', 0.060, 0.8, 0.9)
micro('T2_chrome_micro.png', 'mchrome', 0.050, 0.9, 0.35)
micro('T3_blackmetal_micro.png', 'msatin', 0.110, 1.0, 0.45, 2.4)

# =============================================================== 2. образцы для общей развёртки (GEN34)
def marks(L, k_med, both=False):
    """scr — тонкие царапины и точки (0…1), smudge — следы пальцев и разводы (0…1), tone — крупная неровность (−1…1)."""
    Lm = med8(L, k_med); d = np.abs(L - Lm) if both else (L - Lm)
    scr = np.clip((d - 0.009) / 0.05, 0, 1) ** 0.8
    sm = blur(Lm, PX * 0.5) - blur(Lm, PX * 7); smudge = np.clip(np.abs(sm) * 14, 0, 1) if both else np.clip(sm * 14, 0, 1)
    tn = blur(Lm, PX * 2.5) - blur(Lm, PX * 10); tone = np.clip(tn / (tn.std() + 1e-6) / 2.5, -1, 1)
    return scr, smudge, tone
lac = cv2.imread(os.path.join(GEN, 'S1_lacquer.png'))
h0, w0 = lac.shape[:2]; R = cv2.getRotationMatrix2D((w0 / 2, h0 / 2), 8.0, 1.0)      # повернуть: ни одна царапина не идёт ровно поперёк ствола
lac = cv2.warpAffine(lac, R, (w0, h0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
cw, ch = int(w0 * 0.86), int(h0 * 0.62); lac = lac[(h0 - ch) // 2:(h0 + ch) // 2, (w0 - cw) // 2:(w0 + cw) // 2]
lac = cv2.rotate(lac, cv2.ROTATE_90_CLOCKWISE)                                         # длинная сторона — вдоль ручки
lh = int(round(lac.shape[0] * AW / lac.shape[1])); lac = cv2.resize(lac, (AW, lh), interpolation=cv2.INTER_AREA)
l_scr, l_smu, l_tone = [wrap_u(a) for a in marks(lum(lac), PX * 0.5)]
report['lacquer'] = {'covers_mm': round(lh / PX, 1), 'scr_cover_%': round(float((l_scr > 0.3).mean() * 100), 2)}
chr_ = cv2.imread(os.path.join(GEN, 'S2_chrome.png')); CT = int(round(30.0 * PX))     # образец хрома 30 × 30 мм
chr_ = cv2.resize(chr_, (CT, CT), interpolation=cv2.INTER_AREA); c_scr, c_smu, c_tone = [tile2(a) for a in marks(lum(chr_), PX * 0.5, True)]
report['chrome'] = {'scr_cover_%': round(float((c_scr > 0.3).mean() * 100), 2)}

# =============================================================== 3. общая развёртка корпуса
ys, xs = np.mgrid[0:AH, 0:AW].astype(np.float32)
U = (xs + 0.5) / AW; Ymm = (AH - ys - 0.5) / PX                        # v = 1 — верх картинки: Y мм от острия
row = lambda y_mm: int(round(AH - y_mm * PX))
scr = np.zeros((AH, AW), np.float32); smu = np.zeros_like(scr); tone = np.zeros_like(scr)
def put(src, y0, y1, flip=False, shift=0):
    r0, r1 = row(y1), row(y0); n = r1 - r0
    for dst, s in zip((scr, smu, tone), src):
        if flip: s = s[::-1, ::-1]
        if shift: s = np.roll(s, shift, 1)
        reps = int(np.ceil(n / s.shape[0])); dst[r0:r1] = np.tile(s, (reps, 1))[:n]
cs = [wrap_u(cv2.resize(a, (AW, CT), interpolation=cv2.INTER_LINEAR)) for a in (c_scr, c_smu, c_tone)]   # хром: образец на окружность
put((l_scr, l_smu, l_tone), 21.5, 79.0); put((l_scr, l_smu, l_tone), 81.4, 129.3, flip=True, shift=AW // 5)
put(cs, 0.0, 21.5); put(cs, 79.0, 81.4, flip=True); put(cs, 129.3, 140.0, shift=AW // 3)
chrome = ((Ymm < 21.5) | ((Ymm >= 79.0) & (Ymm < 81.4)) | (Ymm >= 129.3)).astype(np.float32)
black = 1 - chrome
# следы обращения по месту (износ базовый)
hand = np.clip(1 - np.abs(Ymm - 44.0) / 22.0, 0, 1)                    # где ручку держат
scr = np.clip(scr * (1 + 0.4 * hand), 0, 1)
du = np.minimum(np.abs(U - 0.25), 1 - np.abs(U - 0.25)) * PERIM         # мм по окружности от линии клипа
nz = np.clip(noise((AH, AW), PX * 0.12) * 0.35 + 0.5, 0, 1)
rub = np.exp(-((du / 0.8) ** 2 + ((Ymm - 91.6) / 1.3) ** 2)) * (0.45 + 0.55 * nz)      # потёртость под концом клипа
groove = np.zeros_like(scr)                                            # канавки у кольца, колпачка и конуса: немного пыли
for y0, y1 in ((78.98, 79.24), (81.16, 81.42), (129.28, 129.52), (21.45, 21.66)): groove = np.maximum(groove, ((Ymm >= y0) & (Ymm <= y1)).astype(np.float32))
groove = blur(groove, PX * 0.05) * (0.45 + 0.55 * nz)
# мелкие сколы покрытия у кромок (у конуса, у кольца, у колпачка): до латуни, единицы штук
edge = np.zeros_like(scr)
for y_e, side in ((21.7, 1), (78.9, -1), (81.5, 1), (129.2, -1)):
    dist = (Ymm - y_e) * side; edge = np.maximum(edge, np.exp(-np.clip(dist, 0, 9) / 0.16) * (dist >= 0))
cn = noise((AH, AW), PX * 0.07); chips = (np.clip((cn - 1.85) * 3, 0, 1) * np.clip(edge * 1.6, 0, 1) > 0.25).astype(np.float32) * black
chips = blur(chips, 0.7); report['chips_px'] = int((chips > 0.5).sum())
# волнистость: эмаль чуть «плывёт» (отражения не идеально ровные), хром — намного слабее
wav = noise((AH, AW), PX * 0.45) * 0.0030 + noise((AH, AW), PX * 1.6) * 0.0055       # высота, мм: рябь эмали и плавная волна
wav_c = noise((AH, AW), PX * 1.2) * 0.00080
h = (wav * black + wav_c * chrome) - 0.0012 * scr - 0.0025 * chips - 0.0010 * rub * black
nrm = normal_from(blur(h, 0.6), 1.0 / PX)
report['body_slope_rms'] = round(float(np.sqrt((nrm[..., 0] ** 2 + nrm[..., 1] ** 2).mean())), 4)
BRASS = np.array([0.27, 0.50, 0.62], np.float32); CHRO = np.array([0.80, 0.80, 0.795], np.float32)
def build(kind):
    if kind == 'lacquer':
        base = np.array([0.046, 0.043, 0.042], np.float32)             # BGR: глубокий чёрный, едва тёплый
        alb_b = base + 0.07 * scr[..., None] + 0.012 * smu[..., None] + 0.03 * rub[..., None]
        rough_b = 0.085 + 0.40 * scr + 0.20 * smu + 0.035 * tone + 0.30 * rub + 0.03 * hand * nz
        metal_b = np.zeros_like(scr)
    else:                                                               # сатин: чёрное покрытие по точёному металлу
        base = np.array([0.070, 0.068, 0.066], np.float32)
        alb_b = base * (1 + 0.10 * tone[..., None]) + 0.10 * scr[..., None] + 0.05 * rub[..., None]
        # там, где держат, покрытие заглажено пальцами — блестит сильнее; следы пальцев тоже блестят
        rough_b = 0.33 + 0.05 * tone - 0.07 * hand * (0.4 + 0.6 * nz) - 0.08 * smu + 0.15 * scr - 0.10 * rub
        metal_b = np.ones_like(scr)
    alb_c = CHRO * (1 - 0.07 * smu[..., None]) - 0.06 * scr[..., None]
    rough_c = 0.10 + 0.30 * scr + 0.12 * smu + 0.03 * tone
    alb = alb_b * black[..., None] + alb_c * chrome[..., None]
    rough = rough_b * black + rough_c * chrome; metal = metal_b * black + chrome
    c3 = chips[..., None]; alb = alb * (1 - c3) + BRASS * c3; rough = rough * (1 - chips) + 0.28 * chips; metal = np.maximum(metal, chips)
    g3 = groove[..., None]; alb = alb * (1 - 0.55 * g3) + 0.20 * 0.55 * g3; rough = rough + 0.5 * groove; metal = metal * (1 - groove)
    return alb, np.clip(rough, 0.04, 1), metal
for kind, pref in (('lacquer', 'body'), ('satin', 'bodyb')):
    alb, rough, metal = build(kind); orm = np.dstack([metal, rough, 1 - 0.5 * groove])
    cv2.imwrite(os.path.join(OUT, 'src', pref + '_albedo.png'), u8(alb)); cv2.imwrite(os.path.join(OUT, 'src', pref + '_rough.png'), u8(rough))
    for d, k in (('pack', 1.0), ('pack_low', 0.5)):
        size = (int(AW * k), int(AH * k)); half = (size[0] // 2, size[1] // 2)
        cv2.imwrite(os.path.join(OUT, d, pref + '_a.jpg'), cv2.resize(u8(alb), size, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
        cv2.imwrite(os.path.join(OUT, d, pref + '_orm.jpg'), cv2.resize(u8(orm), half, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
        cv2.imwrite(os.path.join(OUT, d, pref + '_n.png'), n_img(resize_n(nrm, half)), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    report[pref] = {'rough_black_mean': round(float((rough * black).sum() / black.sum()), 3), 'rough_chrome_mean': round(float((rough * chrome).sum() / chrome.sum()), 3)}

# =============================================================== 4. плитка хрома для клипа: 20 мм на повтор
t_s, t_m, t_t = [cv2.resize(a, (512, 512), interpolation=cv2.INTER_AREA) for a in (c_scr, c_smu, c_tone)]
t_rough = np.clip(0.10 + 0.30 * t_s + 0.12 * t_m + 0.03 * t_t, 0, 1); TPX = 512 / 20.0
t_n = normal_from(blur(noise((512, 512), TPX * 1.2, True) * 0.0003 - 0.0012 * t_s, 0.6), 1.0 / TPX)
one = np.ones_like(t_rough)
for d, s_ in (('pack', 512), ('pack_low', 256)):
    cv2.imwrite(os.path.join(OUT, d, 'chrome_orm.jpg'), u8(cv2.resize(np.dstack([one, t_rough, one]), (s_, s_), interpolation=cv2.INTER_AREA)), [cv2.IMWRITE_JPEG_QUALITY, 92])
    cv2.imwrite(os.path.join(OUT, d, 'chrome_n.png'), n_img(resize_n(t_n, (s_, s_))))

# =============================================================== 5. кнопки со значками: три клетки 3,4 × 3,4 мм
# Значок — неглубокая выемка, залитая чёрной эмалью (как на недорогой технике 2009 года); на средней кнопке эмаль чуть стёрта.
# Клетки слева направо: назад, пуск-пауза, вперёд. Вправо на карте — к торцу ручки, вверх — к клипу.
SS = 4; C = 256; BPX = C / 3.4
def icon(polys):
    m = np.zeros((C * SS, C * SS), np.uint8)
    for p in polys:
        pts = np.array([[(x * BPX + C / 2) * SS, (C / 2 - y * BPX) * SS] for x, y in p], np.int32); cv2.fillPoly(m, [pts], 255, lineType=cv2.LINE_AA)
    return cv2.resize(m, (C, C), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
tri = lambda x0, x1, hh: [(x0, -hh), (x0, hh), (x1, 0)]
bar = lambda x0, x1, hh: [(x0, -hh), (x0, hh), (x1, hh), (x1, -hh)]
I_NEXT = icon([tri(-0.78, -0.04, 0.50), tri(0.02, 0.76, 0.50)])
I_PREV = I_NEXT[:, ::-1]
I_PLAY = icon([tri(-0.84, -0.10, 0.52), bar(0.18, 0.40, 0.50), bar(0.60, 0.82, 0.50)])
ic = np.hstack([I_PREV, I_PLAY, I_NEXT]); BW, BH = C * 3, C
crop = lambda a: cv2.resize(a[:int(3.4 * PX * 3), :int(3.4 * PX * 9)], (BW, BH), interpolation=cv2.INTER_LINEAR)   # царапины с образца хрома
src_s, src_m = crop(c_scr), crop(c_smu)
bn = np.clip(noise((BH, BW), 5.0) * 0.5 + 0.5, 0, 1)
worn = np.hstack([np.full((C, C), -0.55, np.float32), np.full((C, C), -0.25, np.float32), np.full((C, C), -0.50, np.float32)])  # пуск нажимают чаще
paint = ic * np.clip((bn - worn) * 4, 0, 1)                      # где эмаль в выемке осталась
b_alb = CHRO * (1 - 0.06 * src_m[..., None]) - 0.06 * src_s[..., None]
b_alb = b_alb * (1 - paint[..., None]) + np.array([0.035, 0.035, 0.035], np.float32) * paint[..., None]
b_rough = (0.11 + 0.30 * src_s + 0.14 * src_m) * (1 - ic) + ic * (0.42 * paint + 0.30 * (1 - paint))
b_metal = 1 - paint
b_h = -0.004 * blur(ic, 1.2) - 0.0012 * src_s                          # выемка: кромка читается в блике
b_n = normal_from(b_h, 1.0 / BPX)
save_pair('btn_a.jpg', u8(b_alb)); save_pair('btn_orm.jpg', u8(np.dstack([b_metal, b_rough, np.ones_like(b_rough)])))
for d, k in (('pack', 1.0), ('pack_low', 0.5)):
    cv2.imwrite(os.path.join(OUT, d, 'btn_n.png'), n_img(resize_n(b_n, (int(BW * k), int(BH * k)))), [cv2.IMWRITE_PNG_COMPRESSION, 9])
cv2.imwrite(os.path.join(OUT, 'src', 'btn_albedo.png'), u8(b_alb))

# =============================================================== 6. флажок вещдока (вёрстка tools/label_make.html)
fp = os.path.join(OUT, 'src', 'flag_albedo.png')
if os.path.exists(fp): save_pair('flag_a.jpg', cv2.imread(fp), 93); report['flag'] = {'mm': [24, 8], 'px_per_cm_full': 400}
for d in ('pack', 'pack_low'):
    report['size_' + d + '_MB'] = round(sum(os.path.getsize(os.path.join(OUT, d, f)) for f in os.listdir(os.path.join(OUT, d))) / 1048576, 2)
json.dump(report, open(os.path.join(OUT, '_maps_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(report, ensure_ascii=False))
