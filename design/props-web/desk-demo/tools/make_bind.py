# make_bind.py <gen78> <tex> <цвета через запятую> — атлас папок из фото GEN78: BSP1 (семь корешков анфас) и BCV1 (крышка сбоку).
# Атлас 2048 × 880: семь корешков по 185 px и крышка 704 px. Цвет каждого корешка приводится к принятому автором (bindc), умноженному на 2,5:
# материал умножает обратно, а ярлык и кольцо остаются светлыми. Крышка — нейтрально-серая 0,5: её красит цвет вершин своей папки.
# Светлые сколы и точки на корешках приглушаются (автор: без белых сколов).
import sys, os, numpy as np, cv2
G, OUT, COLS = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
u8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(0.4, s), borderType=cv2.BORDER_REFLECT)
lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4); srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.clip(a, 0, None) ** (1 / 2.4) - 0.055)
K = 2.5; SW, CW, H = 185, 704, 880; W = 2048; at = np.zeros((H, W, 3), np.float32); soft = np.zeros((H, W), np.float32)
im = cv2.imread(os.path.join(G, 'BSP1_spines.png')).astype(np.float32) / 255.0; g = im.mean(2)
col = blur(g[200:1500].mean(0)[None], 2)[0]; inside = col > 0.045; edges = np.flatnonzero(np.diff(inside.astype(np.int8))); runs = [(a + 1, b + 1) for a, b in zip(edges[::2], edges[1::2]) if b - a > 150] if not inside[0] else None
assert runs and len(runs) == 7, runs
mw = int(np.median([b - a for a, b in runs])); runs = [((a + b - mw) // 2, (a + b + mw) // 2) for a, b in runs]      # у чёрной папки края сливаются с фоном: ширина у всех одна
for i, (x0, x1) in enumerate(runs):
    sp = im[:, x0 + 3:x1 - 3]; rows = np.flatnonzero(blur(sp.mean(2).mean(1)[None], 2)[0] > 0.045); sp = sp[rows[0] + 3:rows[-1] - 3]; sp = cv2.resize(sp, (SW, H), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(u8(sp), cv2.COLOR_BGR2HSV).astype(np.float32) / 255.0; med = np.median(hsv[..., 2])
    br = ((hsv[..., 2] > 0.5) & (hsv[..., 1] < 0.3)).astype(np.uint8)      # светлое и бесцветное: ярлык, кольцо, сколы
    nl, lb, st, _ = cv2.connectedComponentsWithStats(br, 8); keep = np.zeros_like(br)
    for j in range(1, nl):
        if st[j, cv2.CC_STAT_AREA] > 260: keep[lb == j] = 1      # ярлык и кольцо — крупные; мелочь — сколы
    hole = (hsv[..., 2] < 0.06).astype(np.uint8); nl, lb, st, _ = cv2.connectedComponentsWithStats(hole, 8)
    for j in range(1, nl):
        if st[j, cv2.CC_STAT_AREA] > 400 and st[j, cv2.CC_STAT_TOP] > H * 0.55 and st[j, cv2.CC_STAT_TOP] < H * 0.85: keep[lb == j] = 1      # отверстие под палец остаётся чёрным
    keep = blur(cv2.dilate(keep, np.ones((3, 3), np.uint8)).astype(np.float32), 1.0); body = lin(sp); bm = keep < 0.05
    tgt = lin(np.array([int(COLS[i][k:k + 2], 16) for k in (4, 2, 0)], np.float32) / 255.0) * K; gain = tgt / np.maximum(np.median(body[bm], 0), 1e-4); cb = body * gain
    lum = cb.mean(2); ref = np.median(lum[bm]); over = np.clip(lum / (ref * 1.9), 1, None); cb = cb / over[..., None]      # сколы и светлые точки — не светлее 1,9 от тона
    at[:, i * SW:(i + 1) * SW] = cb * (1 - keep[..., None]) + body * keep[..., None] * 0.9; soft[:, i * SW:(i + 1) * SW] = keep
cv_ = lin(cv2.imread(os.path.join(G, 'BCV1_cover.png')).astype(np.float32) / 255.0)[40:-60, 40:-40]; cv_ = cv2.resize(cv_, (CW, H), interpolation=cv2.INTER_AREA)
hsv = cv2.cvtColor(u8(srgb(cv_)), cv2.COLOR_BGR2HSV).astype(np.float32) / 255.0; riv = blur(((hsv[..., 2] > 0.45) & (hsv[..., 1] < 0.3)).astype(np.float32), 1.2)
gl = cv_.mean(2); gl = gl / np.median(gl) * 0.5; over = np.clip(gl / 0.75, 1, None); gl = gl / over; X0 = 7 * SW + 8
at[:, X0:X0 + CW] = np.dstack([gl] * 3) * (1 - riv[..., None]) + np.dstack([np.clip(cv_.mean(2), 0, 1)] * 3) * riv[..., None]; soft[:, X0:X0 + CW] = riv
g = srgb(at).mean(2).astype(np.float32); fine = g - blur(g, 1.2); mid = blur(g, 1.2) - blur(g, 8)
h = np.ascontiguousarray(fine * 1.0 + mid * 1.2, np.float32); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) * 2.5; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) * 2.5
n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
rough = np.clip(0.62 + 2.0 * (blur(g, 6) - blur(g, 50)) + 1.5 * np.abs(fine), 0.4, 0.85) * (1 - soft) + 0.42 * soft      # ярлык под плёнкой и металл — глаже
cv2.imwrite(os.path.join(OUT, 'bind_a.jpg'), u8(srgb(at)), [cv2.IMWRITE_JPEG_QUALITY, 92]); cv2.imwrite(os.path.join(OUT, 'bind_n.png'), cv2.cvtColor(((n * 0.5 + 0.5) * 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 9])
cv2.imwrite(os.path.join(OUT, 'bind_orm.jpg'), u8(np.dstack([np.ones_like(rough), rough, np.ones_like(rough)])), [cv2.IMWRITE_JPEG_QUALITY, 92]); print('bind atlas: spines', runs, 'cover at', X0)
