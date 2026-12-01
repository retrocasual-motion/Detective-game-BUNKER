# make_maps.py — карты поверхностей демо стола следователя из фото GEN52 (kie.ai, Nano Banana Pro).
# Фото сняты плоско, без света и теней: из них берётся цвет (с выравниванием остаточного перепада), рельеф (мелкие перепады яркости)
# и шероховатость (матовые потёртости, царапины). Свет и блики даёт сцена.
#   wood_*   — столешница целиком, 4096 пикс на 2,2 м (18,6 пикс/см): цвет, нормали, шероховатость;
#   wall_*   — крашеная штукатурка, плитка 1,5 м без шва;  cork_* — пробка доски (16 : 9);
#   folder_* — картон папки (без язычка);  brass_* — латунь: плитка цвета и мелкой фактуры;
#   paper_n  — волокно бумаги (шум);  plastic_* — мелкая фактура пластика (из набора стойки 50, если есть).
# ORM: R — AO (1), G — шероховатость, B — металл. Запуск: python tools/make_maps.py <gen52> <tex> [<папка набора стойки 50>]
import sys, os, shutil
import numpy as np, cv2
GEN, OUT = sys.argv[1], sys.argv[2]; RADIO = sys.argv[3] if len(sys.argv) > 3 else None
os.makedirs(OUT, exist_ok=True); rs = np.random.RandomState(2009)
u8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
lum = lambda im: cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(0.4, s))
def normal_from(h, k):
    h = np.ascontiguousarray(h, np.float32); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) * k; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) * k
    n = np.dstack([-gx, gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
n_img = lambda n: cv2.cvtColor(((n * 0.5 + 0.5) * 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR)
def ramp(n, k): t = np.arange(n, dtype=np.float32) / (n - 1); return np.clip(np.sin(np.pi * t) * k, 0, 1)
def tile2(f):
    h, w = f.shape[:2]; wx = ramp(w, 1.6).reshape(1, w, *([1] * (f.ndim - 2))); wy = ramp(h, 1.6).reshape(h, 1, *([1] * (f.ndim - 2)))
    g = f * wx + np.roll(f, w // 2, 1) * (1 - wx); return g * wy + np.roll(g, h // 2, 0) * (1 - wy)
def flat(im, sig):                                             # убрать остаточный перепад света, сохранив средний цвет
    f = im.astype(np.float32) / 255.0; lo = np.dstack([blur(f[..., c], sig) for c in range(3)]); return np.clip(f / (lo + 1e-4) * lo.reshape(-1, 3).mean(0), 0, 1)
def save(name, alb=None, nrm=None, rough=None, q=92):
    if alb is not None: cv2.imwrite(os.path.join(OUT, name + '_a.jpg'), u8(alb), [cv2.IMWRITE_JPEG_QUALITY, q])
    if nrm is not None: cv2.imwrite(os.path.join(OUT, name + '_n.png'), n_img(nrm), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    if rough is not None: cv2.imwrite(os.path.join(OUT, name + '_orm.jpg'), u8(np.dstack([np.zeros_like(rough), rough, np.ones_like(rough)])), [cv2.IMWRITE_JPEG_QUALITY, q])
rep = {}

# ---------------- столешница: вырезать дерево из кадра (вокруг белое поле и кромки доски)
im = cv2.imread(os.path.join(GEN, 'W1_desk_top.png')); g = lum(im); wood = g < 0.6
cols = np.where(wood.mean(0) > 0.7)[0]; rows = np.where(wood.mean(1) > 0.7)[0]; x0, x1, y0, y1 = cols[0], cols[-1], rows[0], rows[-1]
ix, iy = int((x1 - x0) * 0.012), int((y1 - y0) * 0.03); im = im[y0 + iy:y1 - iy, x0 + ix:x1 - ix]
W = 6144; Hh = int(round(W * 0.9 / 2.2)); im = cv2.resize(im, (W, Hh), interpolation=cv2.INTER_AREA)
a = flat(im, 750); g = lum(u8(a)); fine = g - blur(g, 3.3); mid = blur(g, 4.5) - blur(g, 60)
haze = np.clip((blur(g, 6) - blur(g, 60)) * 9, 0, 1)                       # светлые матовые места: потёртый лак, круги от чашек
scr = np.clip((g - cv2.medianBlur(u8(g), 7).astype(np.float32) / 255.0 - 0.012) / 0.05, 0, 1)   # царапины
rough = np.clip(0.30 + 0.42 * haze + 0.30 * scr + 1.4 * np.abs(fine) + 0.05 * (rs.rand(Hh, W).astype(np.float32) - 0.5), 0.14, 0.9)
nrm = normal_from(blur(fine * 0.9 + mid * 0.35 - scr * 0.05, 0.6), 2.2)
save('wood', a * 0.92, cv2.resize(nrm, (W // 2, Hh // 2), interpolation=cv2.INTER_AREA), cv2.resize(rough, (W // 2, Hh // 2), interpolation=cv2.INTER_AREA))
cv2.imwrite(os.path.join(OUT, '_wood_rough_view.jpg'), cv2.resize(u8(rough), (1024, int(1024 * Hh / W))))
rep['wood'] = [W, Hh, float(a.reshape(-1, 3).mean(0)[::-1].mean())]

# ---------------- стена: плитка без шва
im = cv2.resize(cv2.imread(os.path.join(GEN, 'W2_wall_plaster.png'))[120:-120, 120:-120], (2048, 2048), interpolation=cv2.INTER_CUBIC)
a = flat(im, 240); mean = a.reshape(-1, 3).mean(0); a = np.clip(tile2(a - mean) * 1.25 + mean, 0, 1); g = lum(u8(a))
save('wall', a, normal_from(blur(g - blur(g, 28), 1.6), 5.0)); rep['wall'] = [float(v) for v in mean[::-1]]

# ---------------- пробка: кадр 16 : 9 из середины
im = cv2.imread(os.path.join(GEN, 'C1_cork.png')); h, w = im.shape[:2]; ch = int(w * 1.07 / 1.9); im = cv2.resize(im[(h - ch) // 2:(h + ch) // 2], (2048, int(2048 * 1.07 / 1.9)), interpolation=cv2.INTER_AREA)
a = flat(im, 300); g = lum(u8(a)); save('cork', a * 0.9, normal_from(blur(g - blur(g, 6), 0.7), 7.0))

# ---------------- доска целиком по эталону (GEN53) — фон демо; в игре карточки доски — слой интерфейса
BD = os.path.join(GEN, '..', 'gen53', 'BD1_board_flat.png')
if os.path.exists(BD):
    im = cv2.imread(BD); h, w = im.shape[:2]; ix, iy = int(w * 0.014), int(h * 0.022); im = cv2.resize(im[iy:h - iy, ix:w - ix], (4096, 2306), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, 'board_a.jpg'), u8(im.astype(np.float32) / 255.0 * 0.9), [cv2.IMWRITE_JPEG_QUALITY, 92]); rep['board'] = 'gen53'

# ---------------- папка: вырезать картон из серого поля, язычок убрать (он — отдельная форма)
im = cv2.imread(os.path.join(GEN, 'F1_manila_folder.png')); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = (hsv[..., 1] > 45).astype(np.uint8)
cols = np.where(m.mean(0) > 0.5)[0]; rows = np.where(m.mean(1) > 0.6)[0]; x0, x1, y0, y1 = cols[0], cols[-1], rows[0], rows[-1]
ins = int((x1 - x0) * 0.012); im = cv2.resize(im[y0 + ins:y1 - ins, x0 + ins:x1 - ins], (1240, 940), interpolation=cv2.INTER_AREA)
a = flat(im, 200); g = lum(u8(a)); save('folder', a * 0.95, normal_from(blur(g - blur(g, 10), 0.8), 4.0)); rep['folder'] = [x1 - x0, y1 - y0]

# ---------------- латунь: плитка цвета и мелкой фактуры
im = cv2.resize(cv2.imread(os.path.join(GEN, 'B1_brass.png'))[100:-100, 100:-100], (1024, 1024), interpolation=cv2.INTER_AREA)
a = flat(im, 160); mean = a.reshape(-1, 3).mean(0); a = np.clip(tile2(a - mean) * 1.3 + mean, 0, 1); g = lum(u8(a)); fine = g - blur(g, 3); spot = np.clip((blur(g, 4).mean() - blur(g, 4)) * 7, 0, 1)
tgt = np.array([0.34, 0.55, 0.69], np.float32)                                # BGR: латунь #b08d57 — цвет палитры (арт-библия, р. 5)
a = np.clip(a / (mean + 1e-4) * tgt, 0, 1)
save('brass', a, normal_from(blur(fine, 0.5), 3.0), np.clip(0.24 + 0.5 * spot + 2.0 * np.abs(fine), 0.12, 0.8))
b = cv2.imread(os.path.join(OUT, 'brass_orm.jpg')); b[..., 0] = 255; cv2.imwrite(os.path.join(OUT, 'brass_orm.jpg'), b, [cv2.IMWRITE_JPEG_QUALITY, 92])   # металл

# ---------------- бумага: волокно; пластик: мелкая фактура из набора стойки
f = blur(rs.normal(0, 1, (512, 512)).astype(np.float32), 0.9) + 0.6 * blur(rs.normal(0, 1, (512, 512)).astype(np.float32), 3.0); f = tile2(f)
save('paper', nrm=normal_from(f, 0.5))
if RADIO and os.path.exists(os.path.join(RADIO, 'mpaint_n.png')):
    shutil.copy(os.path.join(RADIO, 'mpaint_n.png'), os.path.join(OUT, 'plastic_n.png')); shutil.copy(os.path.join(RADIO, 'mpaint_o.jpg'), os.path.join(OUT, 'plastic_o.jpg')); rep['plastic'] = 'radiopost50'
print(rep, sorted(os.listdir(OUT)))
