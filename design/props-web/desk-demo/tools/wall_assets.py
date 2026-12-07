# wall_assets.py — фото-фактуры доски (итерация 27): нить, булавки и два пробных документа для wall.js.
# Запуск: python tools/wall_assets.py <папка генерации gen79> <папка bunker-media> <папка демо>/wall [<папка проверки>]
#   (рядом с gen79 лежит gen80 — правки булавок-«бочонков»; задания — design/references/kie_GEN79_…, kie_GEN80_…)
#   нить      — из снимка трёх отрезков на светлой бумаге (T1_twine.png / T2_yarn.png): вырезается по насыщенности красного (тень на бумаге
#               в нить не попадает), волоски вокруг нити добираются отдельно (fuzz) — автор 05.12: «маленькие нити мне нравились… верни их», каждый отрезок выпрямляется и сшивается в повтор по длине (стык подбирается по витку);
#               три отрезка лежат тремя строками одной картинки — у разных нитей разные строки и свой сдвиг по длине;
#   булавки   — (первая проба, круглые; собираются только со словом balls пятым аргументом) из снимка булавок с привязанной нитью (P2_pins_tied.png): головка, узел и хвостик вырезаются вместе с мягкой тенью на бумаге;
#               игла обрезается там, где входит в доску; булавка без нити — та же, узел и хвостик убраны, игла дотянута до головки;
#                 в файле слева сама булавка, справа — её тень на бумаге (как от лампы над доской);
#   «бочонки» — канцелярские булавки с головкой-катушкой (автор 04.12: «хочу эти варианты попробовать, а не круглая… длинная игла не должна
#               быть видна, ведь её втащили в доску; может быть только совсем маленький кусочек»): красная прозрачная и алюминиевая, из двух
#               совпадающих снимков — с нитью (E5: простая петля вокруг шейки; E4 — с узлом под булавкой, E2 — с узлом и хвостиком) и без неё (E3):
#               контур головки обведён по снимку и дотянут до резкой границы; игла обрезана на миллиметр ниже головки; нить (петля и узел
#               с волосками, без свисающего конца) — отдельной картинкой pin_…_knot.webp, она кладётся поверх булавки, когда к ней привязана нить;
#   документы — готовые листы дела (акт о дефекте 11, протокол опроса 32) со следами обращения из своих карт рельефа; у протокола пробиты
#               настоящие отверстия от дырокола (прозрачные). Тексты не меняются и не генерируются.
import sys, os, json, numpy as np, cv2
GEN, MEDIA, OUT = sys.argv[1:4]; CHK = sys.argv[4] if len(sys.argv) > 4 else None
os.makedirs(OUT, exist_ok=True)
if CHK: os.makedirs(CHK, exist_ok=True)
RED = (358.0, 0.74, 0.56)      # цель: тон (градусы), насыщенность и яркость середины нити — красный референсов автора, не бордовый
META = {}

def rd(p): a = cv2.imread(p, cv2.IMREAD_UNCHANGED); assert a is not None, p; return a
def sat_of(im): mx = im.max(2); mn = im.min(2); return (mx - mn) / np.maximum(mx, 1e-3)
def matte(im, T, B):      # доля нити в точке. Цвет точки = бумага B, часть которой закрыта нитью T и часть затенена: тень (ровное потемнение) в долю нити
    # не попадает. Тёмное красное (ложбинка между прядями) по этому счёту вышло бы «полупрозрачной нитью в тени» — его добирает насыщенность;
    # тень рядом с нитью чуть розовая — её отсекают тон и насыщенность
    Mx = np.stack([B - T, B], 1); P = np.linalg.pinv(Mx); x = (B[None, None] - im) @ P.T; a = np.clip((x[..., 0] - 0.07) / 0.86, 0, 1); S = sat_of(im)
    hue = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV_FULL)[..., 0].astype(np.float32) / 255 * 360; hT = float(cv2.cvtColor(np.uint8([[T]]), cv2.COLOR_BGR2HSV_FULL)[0, 0, 0]) / 255 * 360
    red = (np.abs((hue - hT + 180) % 360 - 180) < 26).astype(np.float32); return np.maximum(a * np.clip((S - 0.12) / 0.14, 0, 1), np.clip((S - 0.3) / 0.2, 0, 1)) * red
def fuzz(im, T, B, core, lo=0.03, span=0.13):      # ворсинки (автор 05.12: «маленькие нити мне нравились, они дают больше реалистичность. Верни их»): тонкие красные
    # волоски на бумаге. Доля нити в точке у них мала, и общий счёт (matte) отсекал их вместе с розоватой тенью. Здесь мерится покраснение точки
    # против бумаги (тень темнит ровно и почти не краснит), и из него берётся только тонкое: широкая розовая дымка — отсвет и тень пряжи — это
    # покраснение минус его же размытое вокруг (без самой нити core, иначе у её края волоски пропадают). B — цвет бумаги или снимок без нити
    r0 = (B[..., 2] - B[..., 1]) if B.ndim == 3 else float(B[2] - B[1]); x = (im[..., 2] - im[..., 1] - r0) / np.maximum(float(T[2] - T[1]) - r0, 8.0); f = 1 - core.astype(np.float32)
    wide = cv2.GaussianBlur(x * f, (0, 0), 7) / np.maximum(cv2.GaussianBlur(f, (0, 0), 7), 0.05); fz = np.clip((x - np.maximum(wide, 0) - lo) / span, 0, 1) * f * (((B.mean(-1) if B.ndim == 3 else float(B.mean())) - im.mean(2)) > 7)      # волосок темнее бумаги, отсвет красной головки — нет
    # отдельные крапины (зерно бумаги, разница двух снимков) — не волоски: остаётся то, что вытянуто хотя бы на 9 точек или растёт из самой нити
    n, lab, st, _ = cv2.connectedComponentsWithStats((fz > 0.1).astype(np.uint8), connectivity=8); touch = np.bincount(lab.ravel(), weights=cv2.dilate(core.astype(np.uint8), np.ones((11, 11), np.uint8)).ravel().astype(np.float64), minlength=n) > 0
    keep = (np.maximum(st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_HEIGHT]) >= 9) | touch; keep[0] = False; fz = fz * cv2.dilate(keep[lab].astype(np.uint8), np.ones((3, 3), np.uint8))
    # волосок на снимке — 2 точки (0,06 мм); у границы приближения страницы это меньше точки экрана, и он пропадает. Чуть толще и плотнее
    return np.clip(cv2.dilate(fz, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) * 1.6, 0, 1)
def save_rgba(name, rgb, a, q=92):      # rgb — BGR 0…255, a — 0…1
    out = np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8); cv2.imwrite(os.path.join(OUT, name), out, [cv2.IMWRITE_WEBP_QUALITY, q]); print('  ', name, out.shape[1], '×', out.shape[0], '· %.0f КБ' % (os.path.getsize(os.path.join(OUT, name)) / 1024))
    if CHK:      # для глаз: на пробке и на белом
        for bg, tag in (((96, 128, 176), 'cork'), ((235, 238, 240), 'paper')):
            v = out[..., :3].astype(np.float32) * (out[..., 3:] / 255.0) + np.array(bg, np.float32) * (1 - out[..., 3:] / 255.0); cv2.imwrite(os.path.join(CHK, name.replace('.webp', '_' + tag + '.jpg')), v.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])

def recolor(im, m, ref=None):      # красное (маска m) — к цели RED; ref = (тон, насыщенность, яркость) исходника, если мерить не по этой картинке
    hsv = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV_FULL).astype(np.float32); h = (hsv[..., 0] / 255 * 360 + 180) % 360 - 180; s = hsv[..., 1] / 255; v = hsv[..., 2] / 255
    core = m > 0.9
    if ref is None: ref = (float(np.median(h[core])), float(np.median(s[core])), float(np.percentile(v[core], 70)))
    h2 = (h + (RED[0] - ref[0])) % 360; s2 = np.clip(s * RED[1] / ref[1], 0, 1); v2 = np.clip(v * RED[2] / ref[2], 0, 1)
    out = cv2.cvtColor(np.dstack([h2 / 360 * 255, s2 * 255, v2 * 255]).astype(np.uint8), cv2.COLOR_HSV2BGR_FULL).astype(np.float32); k = np.clip(m, 0, 1)[..., None]
    return im * (1 - k) + out * k, ref

# ---------- нить
def thread(src, name):
    im = rd(src)[..., :3].astype(np.float32); H, W = im.shape[:2]; s = sat_of(im); B = np.median(im.reshape(-1, 3), 0); T = np.median(im[s > 0.45], 0); a = matte(im, T, B)
    a0 = a; a = np.maximum(a, fuzz(im, T, B, a > 0.5) * (cv2.dilate((a > 0.6).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (161, 161))) > 0))      # волоски — не дальше двух толщин нити от неё
    # цвет: у середины — свой, у полупрозрачного ворса — цвет ближайшей нити (иначе ворс тянет за собой светлую бумагу)
    ck = (a0 > 0.9).astype(np.float32); bl = cv2.GaussianBlur(ck, (0, 0), 5); near = np.where((bl > 1e-3)[..., None], cv2.GaussianBlur(im * ck[..., None], (0, 0), 5) / np.maximum(bl, 1e-3)[..., None], T); k = np.clip((a0 - 0.6) / 0.35, 0, 1)[..., None]; col = im * k + near * (1 - k)      # далёкий волосок — цвет самой нити
    col, ref = recolor(col, np.ones((H, W), np.float32) * (a > 0.02))
    prof = cv2.GaussianBlur(a.sum(1)[None], (0, 0), 6)[0]; rows = []; p = prof.copy()
    for i in range(3): y = int(p.argmax()); rows.append(y); p[max(0, y - 150):y + 150] = 0
    rows.sort(); out = []; HB = 108; D = None      # полоса вокруг нити с запасом на длинные волоски
    for y0 in rows:
        ya, yb = y0 - 110, y0 + 110; A = a[ya:yb]; C = col[ya:yb]; yy = np.arange(yb - ya, dtype=np.float32)[:, None]; A0 = a0[ya:yb]; w = np.where(A0 > 0.8, A0, 0); cy = (w * yy).sum(0) / np.maximum(w.sum(0), 1e-3); th = (A0 > 0.8).sum(0)      # середина и толщина — по самой нити, без волосков
        cy = cv2.GaussianBlur(cy[None].astype(np.float32), (0, 0), 40)[0]; d = float(np.median(th))      # толщина нити, точек
        mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(2 * HB, dtype=np.float32)); far = np.clip((HB - np.abs(my - HB + 0.5)) / 14, 0, 1); my = my - HB + cy[None, :]; A = cv2.remap(A, mx, my, cv2.INTER_LINEAR, borderValue=0) * far; C = cv2.remap(C, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        # повтор по длине: конец накладывается на начало со сдвигом, при котором витки совпадают; шов — плавный переход
        O = 220; g = cv2.cvtColor(C.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) * A; t = g[:, :O]; best = (-1, 0)
        for sft in range(0, 120):
            e = g[:, W - O - sft:W - sft]; c = float(((t - t.mean()) * (e - e.mean())).sum() / (t.std() * e.std() * t.size + 1e-6))
            if c > best[0]: best = (c, sft)
        sft = best[1]; L = W - O - sft; k = np.linspace(0, 1, O, dtype=np.float32)[None, :]; k = k * k * (3 - 2 * k); A2 = A[:, :L].copy(); C2 = C[:, :L].copy(); eA = A[:, L:L + O]; eC = C[:, L:L + O]
        A2[:, :O] = A[:, :O] * k + eA * (1 - k); C2[:, :O] = C[:, :O] * k[..., None] + eC * (1 - k[..., None]); out.append((A2, C2, d)); D = d if D is None else D
        print('   отрезок у строки %d: толщина %.0f точек, повтор %d точек (совпадение витков %.2f)' % (y0, d, L, best[0]))
    TW = 2048; hs = []; rowsA = []; rowsC = []
    for (A2, C2, d) in out:
        f = TW / A2.shape[1]; hh = int(round(2 * HB * f)); rowsA.append(cv2.resize(A2, (TW, hh), interpolation=cv2.INTER_AREA)); rowsC.append(cv2.resize(C2, (TW, hh), interpolation=cv2.INTER_AREA)); hs.append((d * f, hh, out[0][0].shape[1] / d if False else A2.shape[1] / d))
    RH = max(r.shape[0] for r in rowsA); RH += RH % 2; A3 = np.zeros((RH * 3, TW), np.float32); C3 = np.zeros((RH * 3, TW, 3), np.float32)
    for i in range(3):
        hh = rowsA[i].shape[0]; o = (RH - hh) // 2; assert o >= 0, hh; A3[i * RH + o:i * RH + o + hh] = rowsA[i]; C3[i * RH:(i + 1) * RH] = np.median(rowsC[i].reshape(-1, 3), 0); C3[i * RH + o:i * RH + o + hh] = rowsC[i]
    save_rgba(name, C3, A3)
    META[name] = {'rows': 3, 'core': round(float(np.mean([h[0] for h in hs])) / RH, 4), 'len': round(float(np.mean([h[2] for h in hs])), 2)}      # core — доля высоты строки под самой нитью; len — длина картинки в толщинах нити
    return ref

# ---------- булавки
PINS = ['steel', 'red', 'black', 'pushred', 'pushalu', 'brass']
def pins(src, ref):
    im = rd(src)[..., :3].astype(np.float32); H, W = im.shape[:2]; s = sat_of(im); B = np.median(im.reshape(-1, 3), 0)
    for ci in range(6):
        if PINS[ci].startswith('push'): continue      # канцелярские «бочонки» сняты лёжа на боку — на доске анфас так не выглядят
        cx0, cy0 = (ci % 3) * W // 3, (ci // 3) * H // 2; C = im[cy0:cy0 + H // 2, cx0:cx0 + W // 3]; g = cv2.cvtColor(C.astype(np.uint8), cv2.COLOR_BGR2GRAY)
        c = cv2.HoughCircles(cv2.GaussianBlur(g, (0, 0), 2), cv2.HOUGH_GRADIENT, dp=1, minDist=400, param1=80, param2=28, minRadius=45, maxRadius=115); assert c is not None, PINS[ci]; hx, hy, r = [float(v) for v in c[0][0]]
        x0, x1, y0, y1 = int(hx - 2.6 * r), int(hx + 2.6 * r), int(hy - 1.5 * r), int(hy + 5.6 * r); x0, y0 = max(x0, 0), max(y0, 0); I = C[y0:y1, x0:x1].copy(); hx -= x0; hy -= y0; h_, w_ = I.shape[:2]; S = sat_of(I); G = cv2.cvtColor(I.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); Bg = float(B.mean())
        yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32); rr = np.hypot(xx - hx, yy - hy); r = r * 0.985; head = np.clip((r - 0.5 - rr) / 1.5 + 0.5, 0, 1)
        below = (rr > r + 1.5).astype(np.float32); T = np.median(I[(S > 0.45) & (below > 0) & (yy > hy)], 0); ar = matte(I, T, B) * below * (yy > hy - 0.2 * r) * (np.abs(xx - hx) < 2.4 * r)      # нить: узел и хвостик
        # игла: прямая; её левая тёмная кромка ищется по строкам под узлом (справа к игле вплотную лежит её тень — по ширине тёмного её не отделить)
        kn = np.nonzero((ar > 0.5).sum(1) > 0.5 * r)[0]; kn = kn[kn < hy + 2.6 * r]; ky = float(np.median(kn)); kb = float(kn.max()); wn = int(round(0.17 * r)); pts = []
        for y in range(int(kb) + 3, h_):
            q = np.nonzero((G[y] < 0.47 * Bg) & (np.abs(xx[y] - hx) < 0.5 * r) & (ar[y] < 0.2))[0]
            if len(q): pts.append((y, q.min()))
            elif len(pts) > 20 and y - pts[-1][0] > 6: break
        pts = np.array(pts, np.float32); tip = float(pts[:, 0].max()); fit = np.polyfit(pts[:, 0], pts[:, 1], 1); fit = np.polyfit(pts[np.abs(np.polyval(fit, pts[:, 0]) - pts[:, 1]) < 4][:, 0], pts[np.abs(np.polyval(fit, pts[:, 0]) - pts[:, 1]) < 4][:, 1], 1)
        xl = lambda y: int(round(float(np.polyval(fit, y)))) - 1; nd = np.zeros((h_, w_), np.float32)
        for y in range(int(hy + 0.9 * r), int(tip)): nd[y, xl(y):xl(y) + wn + 1] = 1
        ey = kb + 0.5 * (tip - kb)      # здесь игла входит в доску: ниже — обрезана
        nfull = nd.copy(); nd = nd * (yy > kb - 0.3 * r); ar = ar * (1 - cv2.dilate(nfull, np.ones((1, 9), np.uint8)) * (yy > kb))      # отблески на игле — не нить
        ar = ar * (cv2.dilate((ar > 0.6).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0)      # и отдельные крапины бумаги — тоже
        fade = np.clip((ey - yy) / (0.3 * r), 0, 1); nda = cv2.GaussianBlur(nd, (0, 0), 0.7)
        ck = (ar > 0.9).astype(np.float32); near = cv2.GaussianBlur(I * ck[..., None], (0, 0), 4) / np.maximum(cv2.GaussianBlur(ck, (0, 0), 4), 1e-3)[..., None]; k = np.clip((ar - 0.6) / 0.35, 0, 1)[..., None]; col = I * k + near * (1 - k); col = np.where((np.maximum(head, nda) > ar)[..., None], I, col)
        col, _ = recolor(col, (ar > 0.02).astype(np.float32) * (1 - head) * (1 - (nda > ar)), ref)
        def shadow(obj, ox, oy, sg, kk): Mx = np.float32([[1, 0, ox], [0, 1, oy]]); return cv2.GaussianBlur(cv2.warpAffine(obj, Mx, (w_, h_)), (0, 0), sg) * kk
        def out(name, a, rgb, hd):      # тень — как от лампы над доской: головка стоит над бумагой дальше всего, её тень ниже и мягче
            sh = np.maximum(shadow(hd, 0.12 * r, 0.95 * r, 0.3 * r, 0.5), shadow(np.clip(a - hd, 0, 1), 0.05 * r, 0.22 * r, 0.1 * r, 0.45))
            ck = (a > 0.9).astype(np.float32); fill = cv2.GaussianBlur(rgb * ck[..., None], (0, 0), 7) / np.maximum(cv2.GaussianBlur(ck, (0, 0), 7), 1e-4)[..., None]; fill = np.where((cv2.GaussianBlur(ck, (0, 0), 7) > 1e-3)[..., None], fill, np.median(rgb[a > 0.9], 0)); k = np.clip((a - 0.5) / 0.4, 0, 1)[..., None]
            save_rgba(name, np.hstack([rgb * k + fill * (1 - k), np.zeros_like(rgb)]), np.hstack([a, sh]))      # слева — булавка (цвет продлён под прозрачное, иначе при уменьшении темнеет кромка), справа — её тень
        a_t = np.clip(np.maximum(head, np.maximum(ar, nda * fade)), 0, 1); out('pin_%s_tied.webp' % PINS[ci], a_t, col, head)
        # без нити: узел и хвостик убраны, на месте узла — игла, дотянутая до головки
        bare = I.copy(); nb = nfull; ye = int(ey); hgt = int(0.4 * r); y = ye - hgt
        while y > hy:      # вид иглы над узлом берётся с её открытой части, сдвигом вдоль самой иглы
            ya = max(y - hgt, int(hy))
            for q in range(ya, y): bare[q, xl(q) - 2:xl(q) + wn + 3] = I[q + (ye - y), xl(q + (ye - y)) - 2:xl(q + (ye - y)) + wn + 3]
            y = ya
        nba = cv2.GaussianBlur(nb, (0, 0), 0.7); bare = np.where((head > 0.5)[..., None], I, bare); a_b = np.clip(np.maximum(head, nba * fade), 0, 1); out('pin_%s.webp' % PINS[ci], a_b, bare, head)
        META['pin_' + PINS[ci]] = {'w': w_, 'h': h_, 'r': round(r, 1), 'head': [round(hx, 1), round(hy, 1)], 'knot': [round(hx, 1), round(ky, 1)], 'entry': [round(xl(ey) + wn / 2, 1), round(ey, 1)]}
        print('   %s: головка r %.0f, узел %.0f, игла до %.0f, в доску на %.0f' % (PINS[ci], r, ky - hy, tip - hy, ey - hy))

# ---------- булавки-«бочонки»
PUSH_MM = 8.5      # поперечник нижнего валика головки, мм
# Контур головки обведён по снимку без нити (gen80/E3_push_bare.png; точки — в своей половине снимка, по часовой стрелке от верха колпачка):
# у алюминиевой блики сливаются с бумагой, а справа к обеим вплотную лежит тень — ни порог, ни GrabCut контура не дают. Программа
# только дотягивает обведённое до самой резкой границы рядом (± 9 точек) и сглаживает. needle — края иглы по x.
PUSH = {
 'pushred': {'needle': (790, 813), 'poly': [(793, 165), (873, 173), (913, 188), (931, 213), (930, 240), (900, 270), (880, 290), (881, 340), (887, 407), (893, 473), (899, 523), (920, 533), (947, 553), (967, 593), (970, 620), (960, 647), (927, 667), (873, 679), (813, 683),
    (780, 683), (713, 677), (673, 667), (640, 650), (627, 627), (628, 600), (643, 567), (667, 543), (699, 533), (699, 527), (700, 473), (703, 407), (707, 340), (710, 300), (700, 280), (680, 263), (655, 240), (653, 210), (667, 187), (713, 172)]},
 'pushalu': {'needle': (580, 610), 'poly': [(583, 209), (663, 213), (710, 230), (723, 257), (721, 283), (703, 307), (683, 323), (681, 350), (681, 457), (683, 563), (703, 577), (737, 597), (755, 630), (757, 660), (743, 687), (710, 707), (657, 717), (610, 721),
    (580, 721), (517, 717), (463, 707), (430, 687), (420, 657), (427, 623), (450, 597), (483, 583), (500, 577), (499, 490), (499, 390), (500, 343), (490, 320), (463, 303), (443, 283), (442, 257), (457, 227), (503, 213)]}}
def snap_poly(I, poly, win=9):      # обведённый контур → к резкой границе: вдоль нормали в каждой точке ищется самый сильный перепад
    G = cv2.GaussianBlur(cv2.cvtColor(I.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.2); gm = np.hypot(cv2.Sobel(G, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(G, cv2.CV_32F, 0, 1, ksize=3))
    P = np.array(poly, np.float32); n = len(P); pts = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; m = max(int(np.hypot(*(b - a)) / 2), 1)
        for k in range(m): pts.append(a + (b - a) * k / m)
    pts = np.array(pts, np.float32); N = len(pts); pts = np.stack([np.convolve(np.r_[pts[-4:, j], pts[:, j], pts[:4, j]], np.ones(9) / 9, 'valid') for j in range(2)], 1).astype(np.float32)      # углы обводки скруглены
    tg = np.roll(pts, -3, 0) - np.roll(pts, 3, 0); tg /= np.maximum(np.hypot(tg[:, 0], tg[:, 1]), 1e-3)[:, None]; nr = np.stack([tg[:, 1], -tg[:, 0]], 1)      # нормаль наружу (обход по часовой, ось y вниз)
    offs = np.arange(-win, win + 1, dtype=np.float32); best = np.zeros(N, np.float32)
    for i in range(N):
        xs = pts[i, 0] + nr[i, 0] * offs; ys = pts[i, 1] + nr[i, 1] * offs; v = gm[np.clip(ys.round().astype(int), 0, gm.shape[0] - 1), np.clip(xs.round().astype(int), 0, gm.shape[1] - 1)] * np.exp(-(offs / (0.75 * win)) ** 2); best[i] = offs[int(v.argmax())]
    ext = np.r_[best[-12:], best, best[:12]]; med = np.array([np.median(ext[i:i + 25]) for i in range(N)], np.float32); ext = np.r_[med[-12:], med, med[:12]]; sm = np.convolve(ext, np.hanning(13) / np.hanning(13).sum(), 'same')[12:-12]
    return pts + nr * sm[:, None]
def pushpins(tied_src, bare_src):
    It_, Ib_ = rd(tied_src)[..., :3].astype(np.float32), rd(bare_src)[..., :3].astype(np.float32); H, W = It_.shape[:2]; assert Ib_.shape == It_.shape
    for ci, nm in enumerate(('pushred', 'pushalu')):
        It, Ib = It_[:, ci * W // 2:(ci + 1) * W // 2], Ib_[:, ci * W // 2:(ci + 1) * W // 2]; h, w = It.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        B = np.median(np.concatenate([Ib[:60].reshape(-1, 3), Ib[:, :60].reshape(-1, 3)]), 0); D = np.abs(Ib - B).max(2)
        C = snap_poly(Ib, PUSH[nm]['poly']); SS = 4; big = np.zeros((h * SS, w * SS), np.uint8); cv2.fillPoly(big, [np.round(C * SS).astype(np.int32)], 255); pin = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        top, yb = float(C[:, 1].min()), float(C[:, 1].max()); dw = float(C[:, 0].max() - C[:, 0].min()); ax = float(C[:, 0].max() + C[:, 0].min()) / 2; yd = float(C[np.argmax(C[:, 0]), 1] + C[np.argmin(C[:, 0]), 1]) / 2; pm = dw / PUSH_MM      # точек на мм
        n0, n1 = PUSH[nm]['needle']; nx = (n0 + n1) / 2; stub = 1.0 * pm; nd = ((D > 40) & (xx > n0 - 3) & (xx < n1 + 3) & (yy > yb - 6) & (yy <= yb + stub)).astype(np.float32); nd = cv2.GaussianBlur(nd, (0, 0), 0.7) * np.clip((yb + stub - yy) / (0.3 * stub), 0, 1)      # игла почти вся в доске: виден миллиметр
        # нить — только там, где снимок с нитью отличается от снимка без неё (красный отсвет прозрачной головки на бумаге есть в обоих — он не нить)
        dif = np.abs(It - Ib).max(2); P = cv2.dilate((cv2.GaussianBlur(dif, (0, 0), 2) > 22).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))).astype(np.float32)
        S = sat_of(It); tm = (S > 0.45) & (dif > 40) & (yy > yd) & (np.abs(xx - ax) < dw) & (pin < 0.02); T = np.median(It[tm], 0); assert tm.sum() > 400, tm.sum();      # цвет нити — с самой петли (узла под булавкой может не быть)
        ar = matte(It, T, B) * P * (np.abs(xx - ax) < 1.25 * dw) * (yy > top + 0.5 * (yb - top))
        ar = ar * np.clip((S - 0.3) / 0.15, 0, 1) * ((It.max(2) - It.min(2)) > 22)      # бледный розовый отсвет на бумаге и тёмный кончик иглы у узла — не нить
        ar = np.maximum(ar, cv2.morphologyEx(ar, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) * (dif > 12))      # тёмные ложбинки узла — нить, а не дырки
        ar = ar * (cv2.dilate((ar > 0.6).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))) > 0)
        R = 2 * int(1.4 * pm) + 1; fz = fuzz(It, T, Ib, np.maximum(ar, pin) > 0.5) * (cv2.dilate((ar > 0.6).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (R, R))) > 0) * (pin < 0.02)      # ворсинки вокруг петли и узла: покраснение против снимка без нити
        fz = fz * (cv2.GaussianBlur(dif, (0, 0), 1.2) > 9); ar0 = ar; ar = np.maximum(ar, fz)
        front = np.clip((cv2.GaussianBlur(dif, (0, 0), 1.5) - 30) / 25, 0, 1) * (yy > yd)      # нить перед головкой (узел закрывает её низ)
        thr = ar * np.maximum(1 - pin, front)      # что перекрашивать и от чего считать тень нити
        ck = ((thr > 0.9) & (ar0 > 0.9)).astype(np.float32); bl = cv2.GaussianBlur(ck, (0, 0), 4); near = np.where((bl > 1e-3)[..., None], cv2.GaussianBlur(It * ck[..., None], (0, 0), 4) / np.maximum(bl, 1e-3)[..., None], T); k = np.clip((ar0 - 0.6) / 0.35, 0, 1)[..., None]; col = np.where((pin > ar)[..., None], It, It * k + near * (1 - k))
        col, _ = recolor(col, (thr > 0.02).astype(np.float32) * np.clip(thr * 3, 0, 1))
        ys = np.nonzero((ar > 0.5).sum(1) > 2)[0]; tail = int(ys.max()); x0, x1, y0, y1 = int(ax - 1.2 * dw), int(ax + 1.2 * dw), int(top - 0.15 * dw), int(max(tail + 0.45 * dw, yb + 1.4 * dw)); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h); sl = (slice(y0, y1), slice(x0, x1)); cw, ch = x1 - x0, y1 - y0
        def shadow(obj, ox, oy, sg, kk): return cv2.GaussianBlur(cv2.warpAffine(obj, np.float32([[1, 0, ox], [0, 1, oy]]), (obj.shape[1], obj.shape[0])), (0, 0), sg) * kk
        ye = yb + 0.5 * pm      # где игла входит в доску
        def fall(obj):      # тень головки: булавка воткнута наклонно и торчит из доски вверх и на зрителя, свет — сверху; тень ложится вниз от точки входа,
            # перевёрнутая и короче самой головки, чем дальше от доски часть головки — тем размытее
            f = cv2.warpAffine(obj, np.float32([[1, 0.10, 0.03 * dw - 0.10 * ye], [0, -0.62, ye * 1.62]]), (obj.shape[1], obj.shape[0])); near = cv2.GaussianBlur(f, (0, 0), 0.035 * dw); far = cv2.GaussianBlur(f, (0, 0), 0.11 * dw); k = np.clip((yy - ye) / (0.5 * dw), 0, 1); return (near * (1 - k) + far * k) * 0.96      # плотная: свет доски сильный, и после проявки кадра слабое затемнение на бумаге не видно
        def out(name, a, rgb, body, rest):      # нить лежит на доске — её тень узкая и близкая
            sh = np.maximum(fall(body) if body is not None else 0, shadow(rest, 0.02 * dw, 0.085 * dw, 0.035 * dw, 0.92))[sl]; a, rgb = a[sl], rgb[sl]
            ck = (a > 0.9).astype(np.float32); bl = cv2.GaussianBlur(ck, (0, 0), 7); fill = cv2.GaussianBlur(rgb * ck[..., None], (0, 0), 7) / np.maximum(bl, 1e-4)[..., None]; fill = np.where((bl > 1e-3)[..., None], fill, np.median(rgb[a > 0.9], 0)); k = np.clip((a - 0.5) / 0.4, 0, 1)[..., None]
            save_rgba(name, np.hstack([rgb * k + fill * (1 - k), np.zeros_like(rgb)]), np.hstack([a, sh]))
        # два слоя: сама булавка (без нити) и нить на ней — петля и узел с волосками. Нить кладётся поверх булавки своим материалом, как нить между
        # булавками: под светом доски металлу и красной нити нужна разная яркость, в одной картинке узел выходил розовее самой нити
        out('pin_%s.webp' % nm, np.clip(np.maximum(pin, nd), 0, 1), Ib, pin, nd)
        out('pin_%s_knot.webp' % nm, np.clip(thr, 0, 1), col, None, np.clip(thr, 0, 1))
        META['pin_' + nm] = {'w': cw, 'h': ch, 'r': round(dw / 2, 1), 'mm': PUSH_MM, 'head': [round(ax - x0, 1), round(top + 0.12 * dw - y0, 1)], 'knot': [round(ax - x0, 1), round(yd - y0, 1)], 'entry': [round(nx - x0, 1), round(yb + 0.5 * pm - y0, 1)]}
        print('   %s: валик %.0f точек (%.1f точек на мм), высота головки %.1f мм, нить до %.1f мм ниже головки' % (nm, dw, pm, (yb - top) / pm, (tail - yb) / pm))
        if CHK: v = Ib.astype(np.uint8).copy(); cv2.polylines(v, [np.round(C).astype(np.int32)], True, (0, 255, 0), 1); cv2.imwrite(os.path.join(CHK, '_contour_%s.jpg' % nm), v[y0:int(yb + 2 * pm), x0:x1], [cv2.IMWRITE_JPEG_QUALITY, 92])

# ---------- документы
def docs():
    a = rd(os.path.join(MEDIA, 'assets/01_documents/11/act11_D_v1.png'))[..., :3].astype(np.float32); l = rd(os.path.join(MEDIA, 'probes/doc_aging/11/act11_D_v1_lit.png'))[..., :3].astype(np.float32)
    save_rgba('doc_act11.webp', a * 0.65 + l * 0.35, np.ones(a.shape[:2], np.float32), 90)      # вдавленное письмо — слабее, чем под боковой лампой
    p = rd(os.path.join(MEDIA, 'probes/doc_aging/protocols/protocol_32_lit.png'))[..., :3].astype(np.float32); hm = rd(os.path.join(MEDIA, 'probes/doc_aging/protocols/protocol_32_height.png')).astype(np.float32); hm = hm / hm.max()
    g = cv2.cvtColor(p.astype(np.uint8), cv2.COLOR_BGR2GRAY); H, W = g.shape; al = np.ones((H, W), np.float32)
    c = cv2.HoughCircles(cv2.GaussianBlur(g[:, :W // 6], (0, 0), 2), cv2.HOUGH_GRADIENT, dp=1, minDist=200, param1=60, param2=22, minRadius=18, maxRadius=40); n = 0
    if c is not None:
        for (x, y, r) in c[0][:4]:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot(xx - x, yy - y); al = np.minimum(al, np.clip((d - (r - 1.5)) / 1.5, 0, 1)); n += 1; print('   отверстие дырокола: x %.0f, y %.0f, радиус %.0f' % (x, y, r))
    assert n == 2, ('отверстий найдено', n)
    save_rgba('doc_p32.webp', p, al, 90)
    META['docs'] = {'doc_act11': list(a.shape[1::-1]), 'doc_p32': [W, H]}

ref = None
for nm, out in (('T1_twine.png', 'thread_twine.webp'), ('T2_yarn.png', 'thread_yarn.webp')):
    if os.path.exists(os.path.join(GEN, nm)): print('нить', nm); r = thread(os.path.join(GEN, nm), out); ref = ref or r
if 'balls' in sys.argv[5:] and os.path.exists(os.path.join(GEN, 'P2_pins_tied.png')): print('булавки с шариком'); pins(os.path.join(GEN, 'P2_pins_tied.png'), ref)      # первая проба; автор выбрал «бочонки», в wall.js шариков нет
G2 = os.path.join(os.path.dirname(os.path.abspath(GEN)), 'gen80')
if os.path.exists(os.path.join(G2, 'E3_push_bare.png')): print('булавки-«бочонки»'); TIED = 'E2_push_tied.png' if 'tail' in sys.argv[5:] else 'E4_push_knot.png' if 'knot' in sys.argv[5:] else next(f for f in ('E5_push_loop.png', 'E4_push_knot.png', 'E2_push_tied.png') if os.path.exists(os.path.join(G2, f))); pushpins(os.path.join(G2, TIED), os.path.join(G2, 'E3_push_bare.png'))
# E5 — простая петля вокруг шейки, под булавкой ничего (автор 05.12: «торчащая нитка внизу у булавки бесит… которая торчит и залезает на документы»);
# слово knot — E4 (петля и узел под булавкой, без свисающего конца), слово tail — E2 (узел и хвостик)
print('документы'); docs()
json.dump(META, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(META, ensure_ascii=False))
