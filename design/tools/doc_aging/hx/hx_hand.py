"""Рука Кейт для пары бланков HX-MED-03 → вырезки по графам.   python -X utf8 hx_hand.py <media>/probes/doc_aging

Подлинник (L991 л. 20) — кадр NB3 HW-KH1 целиком. Переписанный лист (26 п. 5) — та же рука, но другие экземпляры
букв и цифр: каждый знак взят из другого места KH1 (таблица NEW), «К. Уолш» — из HW-KJ4; у знака свой малый изгиб.
Так бумаги не совпадают точка в точку. Когда вернётся лимит NB3, лист можно переснять одним кадром (HW-KH2).
Наклон влево — hand_slant.py 0,52 ± 0,03. Выход: hx/o_<графа>.png, hx/n_<графа>.png (RGBA, паста #33338c)."""
import os, subprocess, sys
import cv2, numpy as np
D = sys.argv[1]; O = os.path.join(D, 'hx'); T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = 1.0559                                              # px кадра = px разметки × F
rng = np.random.default_rng(589)


def ink(f):
    g = cv2.imread(os.path.join(D, 'hand', f), 0).astype(np.float32); bg = cv2.GaussianBlur(g, (0, 0), 40)
    return np.clip((bg - g - 12) / 110, 0, 1)


K = ink('nb3_HW-KH1.jpg'); n, L, ST, _ = cv2.connectedComponentsWithStats((K > .25).astype(np.uint8))
# номера знаков — как в разметке (перечень компонент ≥ 60 px в порядке OpenCV)
def glyph(i, src=K, lab=L, st=ST):
    x, y, w, h = st[i, :4]; p = 4; s = (slice(max(y - p, 0), y + h + p), slice(max(x - p, 0), x + w + p))
    m = cv2.dilate((lab[s] == i).astype(np.uint8), np.ones((5, 5), np.uint8))
    return src[s] * m


def bend(g, rot=1.6, sc=.035, amp=1.5):
    """тот же знак, написанный ещё раз: чуть другой угол, размер и ход линии"""
    h, w = g.shape; P = 16; g = cv2.copyMakeBorder(g, P, P, P, P, cv2.BORDER_CONSTANT); H, W = g.shape
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rng.uniform(-rot, rot), 1); M[0, :2] *= 1 + rng.uniform(-sc, sc); M[1, :2] *= 1 + rng.uniform(-sc, sc)
    M[:, 2] += np.array([W / 2, H / 2]) - M[:, :2] @ [W / 2, H / 2]
    f = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 15) for _ in 'xy']; yy, xx = np.mgrid[:H, :W].astype(np.float32)
    d = [a / max(np.abs(a).max(), 1e-6) * amp for a in f]; Mi = cv2.invertAffineTransform(M)
    X = Mi[0, 0] * xx + Mi[0, 1] * yy + Mi[0, 2] + d[0]; Y = Mi[1, 0] * xx + Mi[1, 1] * yy + Mi[1, 2] + d[1]
    return cv2.remap(g, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_CUBIC), P


# графа: (номер экземпляра, номер знака, на чьё место он встаёт). Место — знак подлинника в KH1.
NEW = {'no': [(9, 16), (27, 15), (33, 14), (3, 11), (20, 1), (28, 17), (24, 12)],
       'date': [(30, 8), (4, 5), (18, 19), (17, 9), (11, 3), (19, 18), (5, 4), (9, 6), (16, 7), (12, 2)],
       'size': [(29, 34), (26, 33), (23, 35), (51, 39), (38, 38), (41, 42), (14, 32), (34, 31), (36, 36), (37, 37)],
       'bp': [(31, 29), (8, 30), (15, 27), (1, 20), (32, 26), (6, 28), (40, 41), (22, 25), (2, 24)],
       'temp': [(35, 23), (21, 22), (42, 40), (25, 21)],
       'cmp': [(13, 13), (46, 10)], 'al': [(13, 13), (88, 10)], 'x': [(145, 145)]}
OLD = {'no': (150, 135, 612, 298), 'date': (1030, 140, 1625, 265), 'cmp': (1895, 150, 2115, 250), 'size': (150, 335, 800, 475), 'bp': (1035, 305, 1610, 465),
       'temp': (1885, 310, 2130, 440), 'al1': (150, 480, 1965, 672), 'al2': (150, 675, 2195, 832), 'dp1': (150, 862, 1860, 985), 'dp2': (150, 958, 1640, 1163),
       'name': (150, 1190, 610, 1330), 'x': (1085, 1200, 1195, 1315)}


def save(tag, a, sl=None):
    """строка → наклон → RGBA по краю чернил; косая черта sl не валится влево (иначе читается «|»)"""
    cuts = []
    p = os.path.join(O, '_t.png'); H, W = a.shape; cv2.imwrite(p, (245 - np.clip(a, 0, 1) * 175).astype(np.uint8)); q = os.path.join(O, tag + '.png')
    subprocess.run([sys.executable, '-P', '-E', os.path.join(T, 'hand_slant.py'), p, q, '0.52', f'0,0,{W},{H}', ','.join(map(str, cuts)), '0.03', 'alpha'], check=True)
    r = cv2.imread(q, -1)
    if sl is not None and sl.max() > 0:                   # черта: свой слабый наклон (сдвиг 0,28), низ на строке
        b = np.nonzero((a > .3).sum(1) > 4)[0][-1]; sl = cv2.warpAffine(sl, np.float32([[1, .28, -.28 * b - 9], [0, 1, 0]]), (W, H), flags=cv2.INTER_CUBIC)
        r[..., 3] = np.maximum(r[..., 3], (np.clip(sl, 0, 1) * 255).astype(np.uint8))
    al = r[..., 3]; ys, xs = np.nonzero(al > 20); return r[ys.min() - 3:ys.max() + 4, xs.min() - 3:xs.max() + 4]


def pad(a, p=90): return cv2.copyMakeBorder(a, p, p, p, p, cv2.BORDER_CONSTANT)


def main():
    for k, b in OLD.items():                            # подлинник: вырез по рамке, чужие знаки соседних строк — прочь
        x0, y0, x1, y1 = (int(v * F) for v in b); a = np.zeros_like(K); sl = np.zeros_like(K)
        for i in range(1, n):
            x, y, w, h, s = ST[i]
            if s >= 60 and x >= x0 - 4 and y >= y0 - 4 and x + w <= x1 + 4 and y + h <= y1 + 4:
                g = glyph(i); yy, xx = max(y - 4, 0), max(x - 4, 0); v = (sl if i in (1, 20) else a)[yy:yy + g.shape[0], xx:xx + g.shape[1]]; np.maximum(v, g, out=v)
        cv2.imwrite(os.path.join(O, f'o_{k}.png'), save(f'o_{k}', pad(a[y0:y1, x0:x1]), pad(sl[y0:y1, x0:x1])))
    ids = [i for i in range(1, n) if ST[i, 4] >= 60]
    for k, t in NEW.items():
        a = np.zeros((700, 1500), np.float32); sl = a * 0; bx = min(ST[p, 0] for _, p in t); by = min(ST[p, 1] for _, p in t)
        for g, p in t:
            z, P = bend(glyph(g)); x, y, w, h = ST[p, :4]; gw, gh = ST[g, 2:4]
            cx = x + w / 2 - bx + 120 + rng.uniform(-3, 3); bot = y + h - by + 200 + rng.uniform(-3, 3)   # низ знака — на место
            X, Y = int(cx - z.shape[1] / 2), int(bot - gh / 2 - z.shape[0] / 2); v = (sl if g in (1, 20) else a)[Y:Y + z.shape[0], X:X + z.shape[1]]; np.maximum(v, z, out=v)
        cv2.imwrite(os.path.join(O, f'n_{k}.png'), save(f'n_{k}', a, sl))
    J = ink('nb3_HW-KJ4.jpg'); c = J[int(250 * 3.022):int(348 * 3.022), int(361 * 3.022):int(600 * 3.022)]; c = cv2.GaussianBlur(np.clip(c * 1.7, 0, 1), (0, 0), 1)
    cv2.imwrite(os.path.join(O, 'n_name.png'), save('n_name', pad(c)))
    q, l, t, _ = cv2.connectedComponentsWithStats((c > .25).astype(np.uint8)); o = sorted((i for i in range(1, q) if t[i, 4] > 40), key=lambda i: t[i, 0])[:3]
    u = np.zeros_like(c)                                # «К.У.» на копии: К, точка, У — ещё раз, и вторая точка
    for i in o + [o[1]]:
        z, P = bend(glyph(i, c, l, t), amp=2.5); x, y, w, h = t[i, :4]
        if i == o[1] and u.max() > 0 and (u[:, t[o[2], 0] + t[o[2], 2] // 2:] > .3).any(): x = t[o[2], 0] + int(t[o[2], 2] * .78)
        X, Y = max(int(x + w / 2 - z.shape[1] / 2), 0), int(y + h / 2 - z.shape[0] / 2); Y0 = max(Y, 0); z = z[Y0 - Y:]; v = u[Y0:Y0 + z.shape[0], X:X + z.shape[1]]; np.maximum(v, z[:v.shape[0], :v.shape[1]], out=v)
    cv2.imwrite(os.path.join(O, 'n_ku.png'), save('n_ku', pad(u)))
    S = os.path.join(T, 'sig_extract.py')
    subprocess.run([sys.executable, '-P', '-E', '-X', 'utf8', S, os.path.join(D, 'signatures/nb3_SIG-K2.jpg'), '6', os.path.join(D, 'signatures/kate_sig_K2-6.png'), '--ink', '#33338c'], check=True)


if __name__ == '__main__': main()
