# board_extend.py — картинка доски под более высокую доску, без растяжения листов и снимков (итерация 24, автор 04.12: доска 1,92 × 0,92 м).
# Берёт из исходного кадра генерации (GEN55 BD2) всю высоту пробки между нарисованными планками — там больше, чем в прежней вырезке,
# и документ у нижнего края цел, — в тех же границах по ширине, что и прежняя вырезка. Чего не хватает до новой пропорции, добирается
# снизу полосой настоящей пробки: куски берутся из чистых мест той же картинки (без листов и их теней), кладутся внахлёст
# и сшиваются по линии наименьшего различия — и между собой, и с краем картинки. Узор не рисуется и не повторяется плиткой.
# Сверху не добавляется ничего: под верхней планкой в кадре нарисована её тень, полоса над ней оторвала бы тень от рамы.
# Запуск: python tools/board_extend.py <исходный кадр> <прежняя board_a.jpg> <новая board_a.jpg> <ширина пробки, м> <высота, м> [<папка проверки>]
#         [доля сверху = 0] [верх пробки в кадре = 70] [низ = 2638]
import sys, os, numpy as np, cv2
SRC, CUR, OUT = sys.argv[1:4]; BW, BH = float(sys.argv[4]) + 0.004, float(sys.argv[5]) + 0.004; CHK = sys.argv[6] if len(sys.argv) > 6 else None
SHARE = float(sys.argv[7]) if len(sys.argv) > 7 else 0.0; YT = int(sys.argv[8]) if len(sys.argv) > 8 else 70; YB = int(sys.argv[9]) if len(sys.argv) > 9 else 2638
rs = np.random.RandomState(2009); D, PW, OV = 48, 224, 56      # нахлёст на край картинки, ширина куска, нахлёст кусков
src = cv2.imread(SRC); cur = cv2.imread(CUR); W = cur.shape[1]
# где прежняя вырезка лежит в исходном кадре (по куску из середины)
ty, tx = cur.shape[0] // 3, cur.shape[1] // 3; t = cv2.cvtColor(cur[ty:ty + 480, tx:tx + 640], cv2.COLOR_BGR2GRAY); r = cv2.matchTemplate(cv2.cvtColor(src, cv2.COLOR_BGR2GRAY), t, cv2.TM_CCOEFF_NORMED)
_, sc, _, loc = cv2.minMaxLoc(r); x0, y0 = loc[0] - tx, loc[1] - ty; assert sc > 0.9 and x0 >= 0 and x0 + W <= src.shape[1], (sc, x0, y0)
a, b = cur[ty:ty + 480, tx:tx + 640].astype(np.float32), src[loc[1]:loc[1] + 480, loc[0]:loc[0] + 640].astype(np.float32); gain = float(a.mean() / b.mean())
base = src[YT:YB, x0:x0 + W].astype(np.float32) * gain; HB = base.shape[0]; H = int(round(W * BH / BW)); add = H - HB; assert add > 0, (H, HB)
top = int(round(add * SHARE)); bot = add - top; print('прежняя вырезка: x0 %d, y0 %d (совпадение %.3f, яркость ×%.3f); основа %d × %d, новая %d × %d: сверху +%d, снизу +%d' % (x0, y0, sc, gain, W, HB, W, H, top, bot))

def cork_mask(im):      # чистая пробка: её цвет и её зерно; листы, снимки и их тени — нет
    lab = cv2.cvtColor(np.clip(cv2.GaussianBlur(im, (0, 0), 2.5), 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32); A, B, L = lab[..., 1] - 128, lab[..., 2] - 128, lab[..., 0]
    ch = np.hypot(A, B); hue = np.arctan2(B, A); sat = (ch > 22) & (B < 45) & (A > 6); h0, c0 = np.median(hue[sat]), np.median(ch[sat])      # тон пробки — по её насыщенным точкам; в тени тон тот же
    col = (np.abs(hue - h0) < 0.14) & (ch > 0.5 * c0) & (ch < 1.5 * c0) & (L > 60)
    g = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); gl = cv2.GaussianBlur(g, (0, 0), 12) + 1; hp = g - cv2.GaussianBlur(g, (0, 0), 2); e = np.sqrt(cv2.GaussianBlur(hp * hp, (0, 0), 6)) / gl; e0 = np.median(e[col])
    m = (col & (e > 0.5 * e0) & (e < 2.5 * e0)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    paper = (L > np.median(L[sat]) + 45) | (ch < 11)
    return m, paper

def mincut_cols(err):      # err[строки, столбцы нахлёста] → для каждой строки столбец шва (слева — прежнее, справа — новое)
    n, o = err.shape; dp = err.copy(); bk = np.zeros((n, o), np.int32)
    for i in range(1, n):
        p = np.pad(dp[i - 1], 1, constant_values=np.inf); k = np.stack([p[:-2], p[1:-1], p[2:]]); j = k.argmin(0); dp[i] += k.min(0); bk[i] = j - 1 + np.arange(o)
    out = np.zeros(n, np.int32); out[-1] = dp[-1].argmin()
    for i in range(n - 1, 0, -1): out[i - 1] = bk[i, out[i]]
    return out

def band(im, hb):      # полоса высотой hb под нижним краем картинки im; возвращает картинку, дополненную снизу
    Hh = im.shape[0]; m, paper = cork_mask(im); safe = cv2.erode(m, np.ones((9, 9), np.uint8)); me = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))).astype(np.float32)
    bm = cv2.GaussianBlur(me, (0, 0), 70); lf = np.maximum(cv2.GaussianBlur(im * me[..., None], (0, 0), 70) / np.maximum(bm, 1e-3)[..., None], 1.0); hp = im / lf      # крупный перепад цвета отдельно от зерна (зерно — долей от цвета: в тени оно слабее)
    w = (bm > 0.1)[Hh - 60:].astype(np.float32); ws = w.sum(0); T = (lf[Hh - 60:] * w[..., None]).sum(0) / np.maximum(ws, 1e-3)[:, None]; ok = ws > 8; xs = np.arange(W)
    T = np.stack([np.interp(xs, xs[ok], T[ok, c]) for c in range(3)], 1); T = cv2.GaussianBlur(T[None], (0, 0), 60)[0]      # цвет полосы — как у пробки над ней
    hc = hb + D; ii = cv2.integral(me)[::8, ::8]; ys, xq = np.nonzero((ii[hc // 8:, PW // 8:] - ii[:-(hc // 8), PW // 8:] - ii[hc // 8:, :-(PW // 8)] + ii[:-(hc // 8), :-(PW // 8)]) >= (hc // 8 * 8) * (PW // 8 * 8) - 0.5)
    cand = np.stack([ys * 8, xq * 8], 1); cand = cand[(cand[:, 0] > 230) & (cand[:, 0] + hc < Hh - 4)]; assert len(cand) > 200, len(cand); print('чистых мест для кусков:', len(cand)); cv = np.zeros((hc, W, 3), np.float32); used = []; x = 0; step = PW - OV; n = 0
    sd = np.array([hp[sy:sy + hc, sx:sx + PW, 1].std() for (sy, sx) in cand[rs.choice(len(cand), min(600, len(cand)), replace=False)]]); s0 = float(np.median(sd))      # обычная сила зерна у чистой пробки
    tgt = im[Hh - D:] / T[None]; tm = safe[Hh - D:].astype(np.float32)      # край картинки, с которым полоса должна сойтись
    while True:
        x = min(x, W - PW); pick = cand[rs.choice(len(cand), min(400, len(cand)), replace=False)]; best = []
        for (sy, sx) in pick:
            if any(abs(sy - u[0]) < hc // 2 and abs(sx - u[1]) < PW // 2 for u in used[-6:]): continue      # не брать подряд одно и то же место
            p = hp[sy:sy + hc, sx:sx + PW]
            if p[..., 1].std() < s0: continue      # самые гладкие куски сходятся с соседями лучше всех — без этого условия полоса выходит глаже пробки
            d = p[:D] - tgt[:, x:x + PW]; c = float((d * d * tm[:, x:x + PW, None]).sum() / max(tm[:, x:x + PW].sum(), 1))
            if n: d = p[:, :OV] - cv[:, x:x + OV]; c += float((d * d).mean())
            best.append((c, sy, sx))
        assert best, (x, len(cand), s0); best.sort(); c, sy, sx = best[rs.randint(min(3, len(best)))]; used.append((sy, sx)); p = hp[sy:sy + hc, sx:sx + PW]
        if n:
            ov = min(OV, PW); e = ((p[:, :ov] - cv[:, x:x + ov]) ** 2).sum(2); cut = mincut_cols(e); k = (np.arange(PW)[None] >= cut[:, None]).astype(np.float32); k = cv2.GaussianBlur(k, (0, 0), 1.2)[..., None]
            cv[:, x:x + PW] = cv[:, x:x + PW] * (1 - k) + p * k
        else: cv[:, x:x + PW] = p
        n += 1
        if x >= W - PW: break
        x += step
    k = float(np.clip(1.06 * s0 / max(cv[..., 1].std(), 1e-4), 0.9, 1.4)); cv = 1 + (cv - 1) * k      # сшивка чуть сглаживает зерно — возвращаем его силу
    bp = cv * T[None]      # полоса в цвете; её первые D строк лежат на последних D строках картинки
    # шов с картинкой: в каждом столбце — строка c (0…D); выше — картинка, ниже — полоса. Через лист шов не идёт: там полоса начинается у самого края
    v = np.cumprod(safe[Hh - D:][::-1], 0)[::-1].astype(bool); e = ((bp[:D] - im[Hh - D:]) ** 2).sum(2); e = np.where(v, e, np.inf); e = np.vstack([e, np.full((1, W), np.median(e[v]) if v.any() else 0.0)]).T.copy()      # [столбец, строка]
    cut = mincut_cols(e); k = (np.arange(D)[:, None] >= cut[None, :]).astype(np.float32); k = cv2.GaussianBlur(k, (0, 0), 1.0); forced = cut >= D; k[:, forced] = 0
    out = np.vstack([im, bp[D:]]); out[Hh - D:Hh] = im[Hh - D:] * (1 - k[..., None]) + bp[:D] * k[..., None]
    # лист у самого края (документ внизу): под его кромкой — мягкая тень, как у остальных листов
    edge = paper[Hh - 14:].any(0).astype(np.float32); edge = cv2.GaussianBlur(edge[None], (0, 0), 4)[0]; edge = np.roll(edge, 3)
    if edge.max() > 0.05:
        rr = np.arange(hb, dtype=np.float32)[:, None]; out[Hh:] *= 1 - 0.24 * edge[None, :, None] * np.exp(-rr / 7.0)[..., None]
    return out, m, int(forced.sum())

o1, m1, f1 = band(base, bot); f2 = 0; out = o1
if top: o2, m2, f2 = band(o1[::-1].copy(), top); out = o2[::-1]
assert out.shape[0] == H, (out.shape, H)
print('шов с краем: снизу у края листов %d столбцов, сверху %d' % (f1, f2))
cv2.imwrite(OUT, np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
if CHK:
    os.makedirs(CHK, exist_ok=True); u = np.clip(out, 0, 255).astype(np.uint8); cv2.imwrite(os.path.join(CHK, 'board_new_small.jpg'), cv2.resize(u, (1900, int(round(1900 * H / W))), interpolation=cv2.INTER_AREA))
    vis = np.clip(base, 0, 255).astype(np.uint8).copy(); vis[m1 == 0] = vis[m1 == 0] // 3; cv2.imwrite(os.path.join(CHK, 'board_mask_small.jpg'), cv2.resize(vis, (1900, int(round(1900 * HB / W))), interpolation=cv2.INTER_AREA))
    for i, xx in enumerate((0, 1500, 2700, 4200, W - 1300)):
        cv2.imwrite(os.path.join(CHK, 'board_top_%d.jpg' % i), u[:420, xx:xx + 1300], [cv2.IMWRITE_JPEG_QUALITY, 92]); cv2.imwrite(os.path.join(CHK, 'board_bot_%d.jpg' % i), u[H - 460:, xx:xx + 1300], [cv2.IMWRITE_JPEG_QUALITY, 92])
