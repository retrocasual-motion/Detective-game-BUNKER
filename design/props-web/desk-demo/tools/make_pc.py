# make_pc.py — карты компьютера бюро из фото GEN73 (kie.ai, Nano Banana Pro): передняя панель анфас и крашеная сталь крышки.
# Фото сняты плоско, без света и теней: из них берётся цвет, мелкий рельеф (перепады яркости) и шероховатость (пыль и потёртости матовее).
#   pc_front_* — передняя панель блока целиком (34 × 9,3 см), одна картинка на всю панель: детали модели стоят по её разметке.
#                Большая кнопка питания с фото убрана (автор 03.12: «в разы меньше») — на её месте чистая панель, а сама кнопка
#                уходит в отдельную карту pc_btn_a и надевается на маленькую кнопку-деталь (12 мм с кольцом);
#   pc_btn_a   — кнопка питания с синим кольцом (вырезка с того же фото);
#   pc_tag_a   — серебристая наклейка учёта со штрихкодом (вырезка, для рамки монитора);
#   pc_steel_* — крашеная сталь крышки и боков, плитка 30 см без шва; круг от стакана убран, светлые следы приглушены (правило «без белых следов»).
# ORM: R — AO (1), G — шероховатость, B — металл. Запуск: python tools/make_pc.py <gen73> <tex>
import sys, os
import numpy as np, cv2
GEN, OUT = sys.argv[1], sys.argv[2]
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
def save(name, alb, nrm, rough, q=93):
    cv2.imwrite(os.path.join(OUT, name + '_a.jpg'), u8(alb), [cv2.IMWRITE_JPEG_QUALITY, q]); cv2.imwrite(os.path.join(OUT, name + '_n.png'), n_img(nrm), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    cv2.imwrite(os.path.join(OUT, name + '_orm.jpg'), u8(np.dstack([np.zeros_like(rough), rough, np.ones_like(rough)])), [cv2.IMWRITE_JPEG_QUALITY, q])
def patch(img, x0, y0, x1, y1, sx, sy, feather):            # заплатка: прямоугольник x0…x1, y0…y1 берётся со сдвигом (sx, sy), края растушёваны
    m = np.zeros(img.shape[:2], np.float32); m[y0:y1, x0:x1] = 1; m = blur(m, feather)[..., None]
    src = np.roll(np.roll(img, -sx, 1), -sy, 0); return img * (1 - m) + src * m
def despeck(f, keep, k, thr, amax, dmax):                    # светлые точки пыли (автор 02.12: «много белых точек… раза в 2, в 3 слабее или убрать»):
    g = lum(u8(f)); ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))      # мелкие светлые пятнышки — то, что пропадает при «открытии» пятном k пикселей;
    th = g - cv2.morphologyEx(g, cv2.MORPH_OPEN, ker); nc, cc, st, _ = cv2.connectedComponentsWithStats((th > thr).astype(np.uint8), connectivity=8)
    small = (st[:, cv2.CC_STAT_AREA] <= amax) & (np.maximum(st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_HEIGHT]) <= dmax); small[0] = False      # длинные царапины, значки и надписи крупнее — не трогаются
    op = np.dstack([cv2.morphologyEx(np.ascontiguousarray(f[..., c]), cv2.MORPH_OPEN, ker) for c in range(3)])
    w = np.clip(blur(cv2.dilate(small[cc].astype(np.float32), np.ones((3, 3), np.uint8)), 1.0) * 1.4, 0, 1)[..., None] * (1 - keep); print('despeck: points', int(small.sum()))
    return f * (1 - w) + op * w
def dedust(f, gain, L, protect=None, sig=4):                      # светлая пыль полями (у кромок точки сливаются, despeck их пропускает) в кадре читается как шум из точек:
    g = lum(u8(f)); pos = np.maximum(g - blur(g, sig), 0)       # всё мелкое светлее окружения приглушается до gain; тёмное (поры, щели) не трогается
    m = cv2.dilate((pos > 0.03).astype(np.uint8), np.ones((2, 2), np.uint8)); keep = np.zeros_like(m)
    for a in range(0, 180, 15):                               # длинные тонкие следы (царапины, светлая кромка рамки) остаются, но без зернистости — правило «потёртости не чистить»
        t = np.radians(a); e = np.zeros((L, L), np.uint8); c = (L - 1) / 2; cv2.line(e, (int(round(c - c * np.cos(t))), int(round(c - c * np.sin(t)))), (int(round(c + c * np.cos(t))), int(round(c + c * np.sin(t)))), 1, 1)
        keep |= cv2.morphologyEx(m, cv2.MORPH_OPEN, e)
    keep &= 1 - cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), np.ones((13, 13), np.uint8))      # плотное поле пыли проходит проверку «линия» в любом направлении: след — только то, что тоньше 9 пикселей
    wl = np.clip(blur(cv2.dilate(keep, np.ones((5, 5), np.uint8)).astype(np.float32), 1.5), 0, 1)[..., None]; print('dedust: line px', int(keep.sum()))
    out = f * ((g - pos * (1 - gain)) / np.maximum(g, 1e-4))[..., None]; out = out * (1 - wl) + np.dstack([blur(np.ascontiguousarray(f[..., c]), 1.6) for c in range(3)]) * wl
    return out if protect is None else out * (1 - protect[..., None]) + f * protect[..., None]

# ---------------- передняя панель: тёмный прямоугольник на белом поле
im = cv2.imread(os.path.join(GEN, 'PF1_pc_front.png')); H, W = im.shape[:2]; g = lum(im)
dark = g < 0.45; rows = np.where(dark.mean(1) > 0.6)[0]; cols = np.where(dark[rows[0]:rows[-1]].mean(0) > 0.6)[0]; x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
print('front box', round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4), 'aspect', round((x1 - x0) / (y1 - y0), 3))
TW = 4096; TH = int(round(TW * 0.093 / 0.34 / 4) * 4); f = cv2.resize(im[y0:y1, x0:x1], (TW, TH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
zone = np.ones((TH, TW), bool); e = int(TW * 0.012); zone[e:-e, e:-e] = False; wh = zone & (f.mean(2) > 0.5); f[wh] = np.median(f[zone & ~wh], axis=0)      # скруглённые углы и кромка кадра: белый фон фото закрашен цветом кромки
B, G, R = f[..., 0], f[..., 1], f[..., 2]; left = np.zeros((TH, TW), bool); left[:, :int(TW * 0.3)] = True
# кнопка питания: синее кольцо → центр и радиусы
blue = (B > R * 1.45) & (B > 0.22) & left; ys, xs = np.where(blue); cx, cy = xs.mean(), ys.mean(); rr = np.hypot(xs - cx, ys - cy); r_in, r_out = np.percentile(rr, 3), np.percentile(rr, 97); Ro = r_out / 0.917
green = (G > R * 1.5) & (G > 0.35) & left; gy, gx = np.where(green); lx, ly = gx.mean(), gy.mean()
print('button centre uv', round(cx / TW, 4), round(1 - cy / TH, 4), 'ring px', round(r_in), round(r_out), 'outer', round(Ro), '| led uv', round(lx / TW, 4), round(1 - ly / TH, 4))
half = int(Ro * 1.08); btn = f[int(cy) - half:int(cy) + half, int(cx) - half:int(cx) + half]; cv2.imwrite(os.path.join(OUT, 'pc_btn_a.jpg'), u8(cv2.resize(btn, (512, 512), interpolation=cv2.INTER_AREA)), [cv2.IMWRITE_JPEG_QUALITY, 94])
# наклейка учёта: светлое пятно в левом нижнем углу
lab = (lum(u8(f)) > 0.5); lab[:int(TH * 0.6)] = False; lab[:, int(TW * 0.3):] = False; lab[:, :int(TW * 0.015)] = False; lab[int(TH * 0.975):] = False; nc, cc, stt, _ = cv2.connectedComponentsWithStats(lab.astype(np.uint8)); k = 1 + int(np.argmax(stt[1:, cv2.CC_STAT_AREA])); tx0, ty0 = stt[k, 0], stt[k, 1]; tx1, ty1 = tx0 + stt[k, 2], ty0 + stt[k, 3]      # самое большое светлое пятно
print('tag uv box', round(tx0 / TW, 4), round(1 - ty1 / TH, 4), round(tx1 / TW, 4), round(1 - ty0 / TH, 4), 'size mm', round((tx1 - tx0) / TW * 340, 1), round((ty1 - ty0) / TH * 93, 1))
cv2.imwrite(os.path.join(OUT, 'pc_tag_a.jpg'), u8(f[ty0:ty1, tx0:tx1]), [cv2.IMWRITE_JPEG_QUALITY, 94])
# большая кнопка и её огонёк с панели убираются: заплатка из чистой панели правее
px0, px1, py0, py1 = int(cx - Ro * 1.28), int(lx + Ro * 0.5), int(cy - Ro * 1.28), int(cy + Ro * 1.28); f = patch(f, px0, py0, px1, py1, (px1 - px0) + int(Ro * 0.25), 0, Ro * 0.09)
f = despeck(f, 0.0, 11, 0.016, 160, 20); f = despeck(f, 0.0, 5, 0.011, 40, 8); PR = np.clip(blur(cv2.dilate((blur(lum(u8(f)), 2) > 0.5).astype(np.float32), np.ones((15, 15), np.uint8)), 4), 0, 1); PR[int(TH * 0.71):int(TH * 0.80), int(TW * 0.805):int(TW * 0.935)] = 1; PR = blur(PR, 3); f = dedust(f, 0.3, 91, protect=PR, sig=20)      # пыль «облаками» у кромок: в кадре панель мельче карты в 3–4 раза, и облака читаются точками
f = dedust(f, 0.25, 91, protect=PR)
cv2.imwrite(os.path.join(OUT, '_pc_front_view.jpg'), u8(f), [cv2.IMWRITE_JPEG_QUALITY, 90])
g = lum(u8(f)); fine = g - blur(g, 2.2); dust = np.clip((blur(g, 3) - blur(g, 40)) * 10, 0, 1); bright = np.clip((g - 0.35) / 0.3, 0, 1)
rough = np.clip(0.5 + 0.3 * dust + 0.8 * np.abs(fine), 0.25, 0.92); rough = rough * (1 - bright) + 0.4 * bright      # наклейка — гладкая плёнка
save('pc_front', f, normal_from(blur(fine, 0.6) * (1 - bright), 7.0), rough)

# ---------------- сталь крышки: плитка без шва
s = cv2.imread(os.path.join(GEN, 'PS1_pc_steel.png')).astype(np.float32) / 255.0; n = s.shape[0]
s = patch(s, int(0.74 * n), int(0.53 * n), int(0.95 * n), int(0.74 * n), -int(0.5 * n), -int(0.3 * n), n * 0.012)      # круг от стакана — заплатка из чистого места
m = int(n * 0.04); s = cv2.resize(s[m:-m, m:-m], (2048, 2048), interpolation=cv2.INTER_AREA)
lo = np.dstack([blur(s[..., c], 200) for c in range(3)]); mean = lo.reshape(-1, 3).mean(0); s = s / (lo + 1e-4) * mean      # убрать перепад света по кадру
d = s - mean; s = np.clip(mean + np.where(d > 0, d * 0.4, d), 0, 1); s = despeck(s, 0.0, 7, 0.012, 80, 12); s = despeck(s, 0.0, 4, 0.009, 30, 6); s = dedust(s, 0.4, 41)                                                     # светлые следы — тише, тёмные — как есть
s = tile2(s); g = lum(u8(s)); fine = g - blur(g, 1.8); dust = np.clip((blur(g, 4) - blur(g, 60)) * 9, 0, 1)
save('pc_steel', s, normal_from(blur(fine, 0.5), 7.0), np.clip(0.46 + 0.32 * dust + 1.8 * np.abs(fine), 0.25, 0.9))
print('mean front', [round(float(v), 3) for v in f.reshape(-1, 3).mean(0)[::-1]], 'mean steel', [round(float(v), 3) for v in s.reshape(-1, 3).mean(0)[::-1]])
