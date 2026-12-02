# make_desk.py — карты столешницы следователя (2,2 × 0,94 м): сгенерированное фото дерева и отдельный слой лака.
# Решение автора 03.12: сканы дерева отклонены («слишком красные, много линий, однообразно»), столешница — сгенерированное фото
# (W1 из GEN52 и серия GEN54): «однородное, живое». Фото ложится на стол целиком, без повтора; следы работы уже есть на самом фото.
# Лак — отдельный слой поверх: где он цел, где затёрт руками, мелкие царапины, пыль у стены, пологая волнистость плёнки.
# Ради скорости загрузки у варианта одна карта — цвет (WebP); шероховатость дерева под лаком — число в материале, рельефа дерева нет.
# Выход (в <tex>): desk_<v>.webp — цвет 6144 × 2625 (0,36 мм на точку); desk_coat.jpg — лак: R — сколько лака, G — его шероховатость;
#   desk_coat_n.png — рельеф лака (усилен ×10, материал делит обратно).
# Запуск: python tools/make_desk.py <tex> <имя варианта> <фото столешницы> [coat] [--inset=0.03] [--sat=0.8] [--red=0.95]
#   coat — пересобрать слой лака; --inset — какую долю высоты срезать с каждого края (если на фото видны кромки и углы доски)
import sys, os, numpy as np, cv2
TEX, VAR, SRC = sys.argv[1], sys.argv[2], sys.argv[3]; COAT = 'coat' in sys.argv[4:]
W, H, DW, DD = 6144, 2625, 2.2, 0.94; W2, H2 = 3072, 1312
rng = np.random.default_rng(462)

def fbm(w, h, cell_m, octaves=4, seed=0):
    """Плавный шум 0…1; cell_m — размер крупнейшей ячейки, м."""
    r = np.random.default_rng(1000 + seed); out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0; ppm = w / DW
    for o in range(octaves):
        c = max(2, cell_m / (2 ** o) * ppm); g = r.random((int(h / c) + 3, int(w / c) + 3), dtype=np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.5
    out /= tot; lo, hi = np.percentile(out[::8, ::8], (1, 99)); return np.clip((out - lo) / (hi - lo + 1e-6), 0, 1)
sig = lambda v: 1 / (1 + np.exp(-np.clip(v, -30, 30)))
u8 = lambda v: (np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8)

# ---------- слой лака (общий для вариантов; в осях стола, метры: x — вдоль, z — к сидящему; строка 0 — у стены)
if COAT or not os.path.exists(os.path.join(TEX, 'desk_coat_n.png')):
    w, h = W2, H2; ppm = w / DW; x = ((np.arange(w, dtype=np.float32) + 0.5) / ppm - DW / 2)[None, :]; z = ((np.arange(h, dtype=np.float32) + 0.5) / ppm - DD / 2)[:, None]
    n1, n2, n3 = fbm(w, h, 0.5, 4, 1), fbm(w, h, 0.12, 4, 2), fbm(w, h, 0.03, 3, 3)
    work = np.exp(-((x - 0.05) / 0.62) ** 2) * sig((z - 0.12) / 0.09) * (0.45 + 0.55 * n1) * (0.6 + 0.4 * n2)                 # место рук перед сидящим
    work = np.clip(work + 0.5 * np.exp(-((x + 0.62) / 0.2) ** 2 - ((z - 0.3) / 0.16) ** 2) * n2, 0, 1)                    # и там, куда кладут папки
    scr = np.zeros((h, w), np.uint8); dens = 0.25 + work; dens = dens / dens.max()
    for i in range(900):                                                                                             # мелкие царапины в лаке: видны только в блике
        while True:
            px, py = rng.integers(0, w), rng.integers(0, h)
            if rng.random() < dens[py, px]: break
        ln = np.exp(rng.normal(np.log(0.022), 0.7)) * ppm; a = rng.normal(0, 0.45) if rng.random() < 0.7 else rng.uniform(0, np.pi)
        cv2.line(scr, (int(px), int(py)), (int(px + np.cos(a) * ln), int(py + np.sin(a) * ln)), int(rng.uniform(40, 170)), 1, cv2.LINE_AA)
    scr = scr.astype(np.float32) / 255
    dust = np.clip(sig((-z - 0.33) / 0.05) * (0.5 + 0.5 * n2) + 0.5 * sig((np.abs(x) - 0.95) / 0.06) * sig((-z - 0.1) / 0.1) * n1, 0, 1)
    smudge = np.clip((n2 - 0.55) * 2.2, 0, 1) * (0.3 + 0.7 * work); edge = np.clip(sig((z - (DD / 2 - 0.016)) / 0.004) * (0.35 + 0.65 * n3), 0, 1)
    rim = np.clip(np.maximum(sig((np.abs(x) - (DW / 2 - 0.012)) / 0.003), sig((-z - (DD / 2 - 0.012)) / 0.003)), 0, 1)               # кромки у стены и по бокам: лак матовый, иначе фаска горит белой линией
    edge = np.maximum(edge, rim)
    amount = np.clip(0.92 - 0.34 * work - 0.5 * edge - 0.08 * n1, 0.2, 1) * (1 - 0.95 * rim)
    rough = np.clip(0.09 + 0.05 * n1 + 0.2 * work + 0.24 * dust + 0.4 * scr + 0.1 * smudge + 0.25 * edge, 0.08, 0.9)
    cv2.imwrite(os.path.join(TEX, 'desk_coat.jpg'), u8(np.dstack([np.zeros_like(rough), rough, amount])), [cv2.IMWRITE_JPEG_QUALITY, 90])      # BGR: R — лак, G — шероховатость
    # рельеф плёнки, м: царапины (12 мкм) и пологая волнистость (9 см). Мелкой «шагрени» нет: она давала в отражении рябь из точек (замечание автора 03.12)
    hgt = (-12e-6 * scr + 170e-6 * (fbm(w, h, 0.09, 3, 22) - 0.5)).astype(np.float32)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8 * ppm * 10; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8 * ppm * 10
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1); n = np.dstack([nz, gy * nz, -gx * nz])                                    # BGR: B = z, G = +y (вверх картинки), R = +x
    cv2.imwrite(os.path.join(TEX, 'desk_coat_n.png'), u8(n * 0.5 + 0.5), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    print('coat: amount', round(float(amount.mean()), 2), 'rough', round(float(rough.mean()), 2))

# ---------- дерево: фото целиком на стол (края обрезаются: у сгенерированного кадра по краю бывает белая кайма — она ложилась линией на кромку стола)
INSET = next((float(a[8:]) for a in sys.argv[4:] if a.startswith('--inset=')), 0.012)
img = cv2.imread(SRC); b = int(img.shape[0] * INSET); img = img[b:-b, b:-b]; hh, ww = img.shape[:2]; cw = min(ww, int(round(hh * DW / DD))); ch = min(hh, int(round(cw * DD / DW))); x0, y0 = (ww - cw) // 2, (hh - ch) // 2
img = cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_AREA if cw >= W else cv2.INTER_LANCZOS4)
SAT = next((float(a[6:]) for a in sys.argv[4:] if a.startswith('--sat=')), 1.0); RED = next((float(a[6:]) for a in sys.argv[4:] if a.startswith('--red=')), 1.0)
if SAT != 1.0 or RED != 1.0:                                        # меньше красного: насыщенность и доля красного канала
    q = img.astype(np.float32); g = q.mean(2, keepdims=True); q = g + (q - g) * SAT; q[..., 2] *= RED; img = np.clip(q, 0, 255).astype(np.uint8)
f = os.path.join(TEX, 'desk_%s.webp' % VAR); cv2.imwrite(f, img, [cv2.IMWRITE_WEBP_QUALITY, 90])
print(VAR, 'source', (ww, hh), 'mean (B, G, R)', img.reshape(-1, 3)[::97].mean(0).round(1), os.path.basename(f), os.path.getsize(f) // 1024, 'КБ',
      'coat', os.path.getsize(os.path.join(TEX, 'desk_coat.jpg')) // 1024, os.path.getsize(os.path.join(TEX, 'desk_coat_n.png')) // 1024, 'КБ')
