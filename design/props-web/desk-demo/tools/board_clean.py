# board_clean.py — пустая пробка доски (итерация 27, автор 04.12: «доска должна быть пустая, без рандомных картинок»).
# Из картинки доски с нарисованными листами (tex/board_a.jpg) собирает такую же по размеру картинку чистой пробки: куски берутся
# из чистых мест той же картинки (без листов и их теней), кладутся внахлёст и сшиваются по линии наименьшего различия — и по
# горизонтали, и по вертикали. Узор не рисуется и не повторяется плиткой: куски берутся из разных мест настоящей пробки поровну
# (чем чаще место уже взято, тем реже оно берётся снова), каждый — в случайном отражении; места с редкими заметными крапинами
# (светлая точка, крупная тёмная пора) берутся в последнюю очередь, иначе одна и та же крапина повторялась бы по всей доске.
# Крупный перепад цвета (светлее-темнее по доске) берётся из исходной картинки и сглаживается через места, где были листы.
# Запуск: python tools/board_clean.py <tex/board_a.jpg> <tex/board_clean.jpg> [<папка проверки>]
import sys, os, numpy as np, cv2
SRC, OUT = sys.argv[1:3]; CHK = sys.argv[3] if len(sys.argv) > 3 else None
rs = np.random.RandomState(2009); PW, OV = 224, 56      # сторона куска и нахлёст
im = cv2.imread(SRC).astype(np.float32); H, W = im.shape[:2]

def cork_mask(im):      # чистая пробка: её цвет и её зерно; листы, снимки и их тени — нет (то же правило, что в board_extend.py)
    lab = cv2.cvtColor(np.clip(cv2.GaussianBlur(im, (0, 0), 2.5), 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); A, B, L = lab[..., 1] - 128, lab[..., 2] - 128, lab[..., 0]
    ch = np.hypot(A, B); hue = np.arctan2(B, A); sat = (ch > 22) & (B < 45) & (A > 6); h0, c0 = np.median(hue[sat]), np.median(ch[sat])
    col = (np.abs(hue - h0) < 0.14) & (ch > 0.5 * c0) & (ch < 1.5 * c0) & (L > 60)
    g = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); gl = cv2.GaussianBlur(g, (0, 0), 12) + 1; hp = g - cv2.GaussianBlur(g, (0, 0), 2); e = np.sqrt(cv2.GaussianBlur(hp * hp, (0, 0), 6)) / gl; e0 = np.median(e[col])
    m = (col & (e > 0.5 * e0) & (e < 2.5 * e0)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    return m

def mincut(err):      # err[вдоль шва, поперёк] → для каждой строки место шва
    n, o = err.shape; dp = err.copy(); bk = np.zeros((n, o), np.int32)
    for i in range(1, n):
        p = np.pad(dp[i - 1], 1, constant_values=np.inf); k = np.stack([p[:-2], p[1:-1], p[2:]]); j = k.argmin(0); dp[i] += k.min(0); bk[i] = j - 1 + np.arange(o)
    out = np.zeros(n, np.int32); out[-1] = dp[-1].argmin()
    for i in range(n - 1, 0, -1): out[i - 1] = bk[i, out[i]]
    return out

m = cork_mask(im); me = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))).astype(np.float32)
# крупный перепад цвета — только по чистой пробке, с заполнением мест под листами
def fill(sig): b = cv2.GaussianBlur(me, (0, 0), sig); return cv2.GaussianBlur(im * me[..., None], (0, 0), sig) / np.maximum(b, 1e-4)[..., None], b
lf, bm = fill(70); hp = im / np.maximum(lf, 1.0)      # зерно — долей от цвета
big, bb = fill(420); k = np.clip((bm - 0.15) / 0.5, 0, 1)[..., None]; col = cv2.GaussianBlur(lf * k + big * (1 - k), (0, 0), 90)      # цвет доски: свой там, где пробка была видна, издалека — под листами
# чистые места, откуда можно взять кусок целиком
ii = cv2.integral(me); S = ii[PW:, PW:] - ii[:-PW, PW:] - ii[PW:, :-PW] + ii[:-PW, :-PW]; ys, xs = np.nonzero(S[::8, ::8] >= PW * PW - 0.5); cand = np.stack([ys * 8, xs * 8], 1)
assert len(cand) > 300, len(cand); print('чистых мест для кусков:', len(cand), '· чистой пробки %.0f %%' % (100 * m.mean()))
sd = np.array([hp[y:y + PW, x:x + PW, 1].std() for (y, x) in cand[rs.choice(len(cand), 600, replace=False)]]); s0 = float(np.median(sd))
gg = hp[..., 1] - cv2.GaussianBlur(hp[..., 1], (0, 0), 12); spot = (np.abs(cv2.GaussianBlur(gg, (0, 0), 1.6)) > 3.2 * float(cv2.GaussianBlur(gg, (0, 0), 1.6)[me > 0].std())).astype(np.float32); si = cv2.integral(spot)      # редкие заметные крапины
use = np.zeros((H // 8 + 1, W // 8 + 1), np.float32); cv = np.zeros((H, W, 3), np.float32); step = PW - OV; used = []
FL = [lambda a: a, lambda a: a[:, ::-1], lambda a: a[::-1], lambda a: a[::-1, ::-1]]
gy = list(range(0, H - PW, step)) + [H - PW]; gx = list(range(0, W - PW, step)) + [W - PW]
for iy, y in enumerate(gy):
    for ix, x in enumerate(gx):
        ovx = (gx[ix - 1] + PW - x) if ix else 0; ovy = (gy[iy - 1] + PW - y) if iy else 0      # нахлёст на уже положенное слева и сверху
        pick = cand[rs.choice(len(cand), 320, replace=False)]; best = []
        for (sy, sx) in pick:
            if any(abs(sy - u[0]) < PW // 2 and abs(sx - u[1]) < PW // 2 for u in used[-10:]): continue      # подряд не кладётся одно и то же место
            f = rs.randint(4); p = FL[f](hp[sy:sy + PW, sx:sx + PW])
            if p[..., 1].std() < 0.93 * s0: continue      # самые гладкие куски сходятся лучше всех — без этого условия доска выходит глаже пробки
            c = 0.0
            if ovx: d = p[::2, :ovx:2] - cv[y:y + PW:2, x:x + ovx:2]; c += float((d * d).mean())
            if ovy: d = p[:ovy:2, ::2] - cv[y:y + ovy:2, x:x + PW:2]; c += float((d * d).mean())
            sp = float(si[sy + PW, sx + PW] - si[sy, sx + PW] - si[sy + PW, sx] + si[sy, sx]); u = float(use[sy // 8:(sy + PW) // 8, sx // 8:(sx + PW) // 8].mean())
            best.append((c * (1 + 1.5 * u) * (1 + sp / 60.0), sy, sx, f))
        assert best, (iy, ix, s0, len(used)); best.sort(); c, sy, sx, f = best[rs.randint(min(3, len(best)))]; used.append((sy, sx)); use[sy // 8:(sy + PW) // 8, sx // 8:(sx + PW) // 8] += 1; p = FL[f](hp[sy:sy + PW, sx:sx + PW]); k = np.ones((PW, PW), np.float32)
        if ovx: e = ((p[:, :ovx] - cv[y:y + PW, x:x + ovx]) ** 2).sum(2); cut = mincut(e); k *= (np.arange(PW)[None] >= cut[:, None])
        if ovy: e = ((p[:ovy] - cv[y:y + ovy, x:x + PW]) ** 2).sum(2).T.copy(); cut = mincut(e); k *= (np.arange(PW)[:, None] >= cut[None, :])
        if ovx or ovy: k = cv2.GaussianBlur(k, (0, 0), 1.2)
        k = k[..., None]; cv[y:y + PW, x:x + PW] = cv[y:y + PW, x:x + PW] * (1 - k) + p * k
    print('ряд %d из %d' % (iy + 1, len(gy)), flush=True)
g = float(np.clip(s0 / max(float(np.median([cv[y:y + PW, x:x + PW, 1].std() for y in gy[::3] for x in gx[::3]])), 1e-4), 0.9, 1.4)); cv = 1 + (cv - 1) * g      # сшивка чуть сглаживает зерно — возвращаем его силу
out = np.clip(cv * col, 0, 255).astype(np.uint8); cv2.imwrite(OUT, out, [cv2.IMWRITE_JPEG_QUALITY, 92]); print('готово:', OUT, out.shape, '· зерно ×%.2f' % g)
if CHK:
    os.makedirs(CHK, exist_ok=True); cv2.imwrite(os.path.join(CHK, 'mask.jpg'), cv2.resize(m * 255, (W // 4, H // 4))); cv2.imwrite(os.path.join(CHK, 'clean_small.jpg'), cv2.resize(out, (W // 3, H // 3), interpolation=cv2.INTER_AREA))
    cv2.imwrite(os.path.join(CHK, 'clean_crop.jpg'), out[H // 2 - 500:H // 2 + 500, W // 2 - 800:W // 2 + 800]); cv2.imwrite(os.path.join(CHK, 'color.jpg'), cv2.resize(np.clip(col, 0, 255).astype(np.uint8), (W // 4, H // 4)))
