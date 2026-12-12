"""SM-B: сшивка генераций в один слой яруса — шов по середине стен, проёмы целиком у одного владельца.

1. Подгонка: генерация (тот же кадр, что вырезка макета) подгоняется к вырезке аффинно по краям (cv2 ECC на картах
   градиента) — генератор сдвигает стены на 5–15 см.
2. Владение: каждый пиксель яруса — ближайшему помещению (середина стены между соседями); проём двери (толщина стены
   + откосы наклонной грани) целиком — комнате, не коридору; дальше WALL_M от помещений — ровная порода.
3. Цвет: верх стен каждой генерации приводится к общему тону (средний по всем) — шов по бетону не читается.
4. Режимы: 2a — свой бетон генераций; 2b — верх стен по маске макета заменён одной фактурой; key (SM3) — генерация
   получает верх стен пурпурным (sm/crop_key), фактура ложится ровно на её пурпур (+ соседний пурпур у общей стены).
Вход: sm/crops.json, sm/crop_nb/<помещение>.png, gen/nb3_sm/<метка>.jpg. Выход: sm/stitch_<ярус>.png (+ _seams).
Запуск: python design/places/experiment/sm_stitch.py low "Кухня=SM1-K" "Узел переходов=SM1-U" …
        python design/places/experiment/sm_stitch.py key low all      (список принятых — sm_lists.json)
11.12 — высокое разрешение: SM_PXM=300 (пикс./м), SM_UP=1 — цвет из апскейла gen/nb3_sm_up/<метка>.png (маски и
подгонка — по исходной генерации); выход тогда sm/stitch_<ярус>_<режим>_<PXM>.png. Слои держатся только в рамке своей
вырезки (память). Тон верха стен — постоянный TOP_RGB (раньше среднее фактуры по холсту считалось во float32 и
«плыло» с размером холста: верх яруса up выходил кремовым и пересвеченным). Правки рамкой post_<ярус>.json —
в координатах мира (wx, wy), иначе при росте холста они уезжают.
"""
import json, math, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ring_model as R

MEDIA = Path("E:/Projects/bunker-media/places/experiment")
SM, GEN = MEDIA / "sm", MEDIA / "gen/nb3_sm"
import os
PXM = int(os.environ.get("SM_PXM", 150))   # пикселей на метр в слое яруса
SC = PXM / 150                  # пиксельные ядра ниже подобраны для 150 пикс./м
USE_UP = os.environ.get("SM_UP") == "1"
GEN_UP = MEDIA / "gen/nb3_sm_up"
WALL_M, BAT = 0.34, 0.40
ROCK = np.array([30, 30, 29], np.float32)
MODE = "2a"
TEX, TEX_M = MEDIA / "gen/nb3_sm/SM1-C.jpg", 1.2      # фактура верха стен (2b): один квадрат = 1,2 м
TOP_RGB = np.array([163.4, 156.1, 141.7], np.float64)  # тон верха стен (key): каким он вышел на принятом нижнем ярусе
NEAR_OWN = 0.20                  # key: пурпур генерации берём до 20 см за границей владения, если сосед без ключа
SLIVER_LOW_M = 0.2              # нижний ярус: порода уже 0,4 м — верх стены (11.12)
SLIVER_M = 0.45                  # верхний ярус: порода уже 0,9 м между стенами — верх стены (MC)
NEAR_KEY = 0.06                  # …и до 6 см, если у соседа свой ключ (стены генераций расходятся на 2–5 см; дальше
                                 # чужой пурпур рваным краем наезжает на грань соседа — «поехал»)


def magenta(img, loose=False):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    if loose:                   # кайма: пурпур, смешанный с гранью или тёмной породой
        return (r - g > 12) & (b - g > 12) & (r - b < 40)
    return (r - g > 55) & (b - g > 55) & (r > 70) & (b > 70)


def kp(n):
    """нечётное ядро n пикс. при 150 пикс./м → при текущем PXM"""
    v = max(1, int(round(n * SC))); return v + 1 - v % 2


def crop_xf(f, W, H):
    s = f["w_m"] / W; u = np.array([math.cos(f["rot"]), math.sin(f["rot"])]); v = np.array([-u[1], u[0]])
    return s, u, v


def inside_poly(pt, poly):
    x, y = pt; c = False; n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): c = not c
    return c


def register(crop, gen):
    """Аффинная подгонка gen к crop по градиентам; возвращает gen в пикселях вырезки."""
    H, W = crop.shape[:2]
    g = cv2.resize(gen, (W, H), interpolation=cv2.INTER_AREA)
    def grad(a):
        a = cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 3)
        gx, gy = cv2.Sobel(a, cv2.CV_32F, 1, 0), cv2.Sobel(a, cv2.CV_32F, 0, 1)
        m = cv2.magnitude(gx, gy); return m / (m.max() + 1e-6)
    sc = 0.5
    a, b = grad(cv2.resize(crop, None, fx=sc, fy=sc)), grad(cv2.resize(g, None, fx=sc, fy=sc))
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        _, warp = cv2.findTransformECC(a, b, warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), None, 5)
    except cv2.error as e:
        print("ECC не сошёлся:", e)
    warp[:, 2] /= sc
    out = cv2.warpAffine(g, warp, (W, H), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return out, warp


JOIN = {"стык лестницы и F": "Общая лестница (низ)",   # 09.12: без этого на стыке марша и F — чёрный клин макета
        "ниша С": "Восточный служебный коридор", "ниша Ю": "Восточный служебный коридор",   # 10.12: ниши у дверей — часть коридора
        "Общая лестница (верх)": "Общая зона"}   # 10.12 (SM23): площадка лестницы целиком в кадре зала


FEATHER = {("Восточный служебный коридор", "Поворот"): 0.6}   # 10.12: два коридора одной трубой — мягкий переход
                                 # на 0,6 м по их общей границе (иначе виден шаг тона пола); принятый нижний ярус не трогаем


LEVEL_R, LEVEL_SIG, LEVEL_MAX = 0.8, 0.2, 40.0   # 11.12: выравнивание швов — радиус, м; размытие «крупного» тона, м; предел, ед.


def level_seams(out, own, layers, BB, idx, names, notfloor):
    """11.12 (проверка 300 px/м): у шва двух генераций прямая полоса яркости. Обе генерации у шва есть (кадры
    с запасом), поэтому разница их «крупного» тона D = low(A) − low(B) известна; сторона A сдвигается на −D/2,
    сторона B на +D/2, вес плавно падает от 1 на шве до 0 на LEVEL_R. Мелкая фактура не меняется. Только пол
    (не верх стен и не порода)."""
    R, sig = int(LEVEL_R * PXM), LEVEL_SIG * PXM
    Hc, Wc = own.shape
    inv = {idx[n]: n for n in names if n in layers}
    o = own.copy(); o[notfloor] = -1
    pairs = {}
    for a1, b1 in ((o[:, 1:], o[:, :-1]), (o[1:, :], o[:-1, :])):
        m = (a1 != b1) & (a1 > 0) & (b1 > 0)
        for x, y in zip(a1[m].tolist(), b1[m].tolist()):
            if x in inv and y in inv: pairs[(min(x, y), max(x, y))] = pairs.get((min(x, y), max(x, y)), 0) + 1
    del o

    def get(n, y0, y1, x0_, x1_):
        A = np.zeros((y1 - y0, x1_ - x0_, 3), np.float32); I = np.zeros((y1 - y0, x1_ - x0_), bool)
        b0, b1, c0, c1 = BB[n]; ya, yb, xa, xb = max(y0, b0), min(y1, b1), max(x0_, c0), min(x1_, c1)
        if ya < yb and xa < xb:
            A[ya - y0:yb - y0, xa - x0_:xb - x0_] = layers[n][0][ya - b0:yb - b0, xa - c0:xb - c0]
            I[ya - y0:yb - y0, xa - x0_:xb - x0_] = layers[n][1][ya - b0:yb - b0, xa - c0:xb - c0]
        return A, I

    def low(A, M):
        w = cv2.GaussianBlur(M.astype(np.float32), (0, 0), sig)
        return cv2.GaussianBlur(A * M[..., None], (0, 0), sig) / np.maximum(w, 1e-3)[..., None], w

    done = 0
    for (ia, ib), cnt in pairs.items():
        if cnt < 0.2 * PXM: continue
        sm_ = (own == ia) | (own == ib)
        ys, xs = np.nonzero(sm_ & ~notfloor & (cv2.dilate((own == ia).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
                            & (cv2.dilate((own == ib).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0))
        if not len(ys): continue
        y0, y1_ = max(0, ys.min() - R), min(Hc, ys.max() + R + 1); x0_, x1_ = max(0, xs.min() - R), min(Wc, xs.max() + R + 1)
        na, nb = inv[ia], inv[ib]
        A, IA = get(na, y0, y1_, x0_, x1_); B, IB = get(nb, y0, y1_, x0_, x1_)
        fl = ~notfloor[y0:y1_, x0_:x1_]
        both = IA & IB & fl
        if both.sum() < 50: continue
        la, _ = low(A, both); lb, _ = low(B, both)
        D = np.clip(la - lb, -LEVEL_MAX, LEVEL_MAX)
        Dn, wn = low(D, both)                      # разница, протянутая за пределы общей части
        own_l = own[y0:y1_, x0_:x1_]
        seam = np.zeros(own_l.shape, np.uint8)
        sa, sb = own_l == ia, own_l == ib
        seam[(cv2.dilate(sa.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & sb & fl] = 1
        dist = ndimage.distance_transform_edt(seam == 0)
        w = np.clip(1 - dist / R, 0, 1); w = (w * w * (3 - 2 * w)) * np.clip(wn / 0.2, 0, 1)
        ob = out[y0:y1_, x0_:x1_]
        k = sa & fl & (w > 0); ob[k] -= 0.5 * (Dn * w[..., None])[k]
        k = sb & fl & (w > 0); ob[k] += 0.5 * (Dn * w[..., None])[k]
        done += 1
    print("швы выровнены:", done, "из", len(pairs), flush=True)


def main(lvl, pairs):
    md = R.model(); M, D = md["M"], md["D"]
    meta = json.load(open(SM / "crops.json", encoding="utf-8"))
    names = [p.split("=")[0] for p in pairs]; labels = dict(p.split("=") for p in pairs)
    # холст — по вырезкам участка
    corners, cc = [], {}
    for n in names:
        f = meta[n]; u = np.array([math.cos(f["rot"]), math.sin(f["rot"])]); v = np.array([-u[1], u[0]])
        cc[n] = [np.array([f["cx"], f["cy"]]) + a * f["w_m"] * u + b * f["h_m"] * v for a in (-0.5, 0.5) for b in (-0.5, 0.5)]
        corners += cc[n]
    corners = np.array(corners); x0, y0 = corners.min(0); x1, y1 = corners.max(0)
    Wc, Hc = int((x1 - x0) * PXM), int((y1 - y0) * PXM)
    P = lambda p: ((p[0] - x0) * PXM, (y1 - p[1]) * PXM)
    print("холст", Wc, Hc, "PXM", PXM, "апскейл" if USE_UP else "исходники", flush=True)
    # метки помещений
    sp = [s for s in M.values() if s.lvl == lvl]
    lab = Image.new("I", (Wc, Hc), 0); dr = ImageDraw.Draw(lab)
    for i, s in enumerate(sp, 1):
        for pl in s.polys: dr.polygon([P(q) for q in pl], fill=i)
    lab = np.array(lab)
    dist, (iy, ix) = ndimage.distance_transform_edt(lab == 0, return_indices=True)
    own = lab[iy, ix]; del iy, ix
    dist = dist.astype(np.float32)
    # проёмы — комнате
    dimg = Image.new("I", (Wc, Hc), 0); dd = ImageDraw.Draw(dimg)
    idx = {s.name: i for i, s in enumerate(sp, 1)}
    for d in D:
        if d.lvl != lvl: continue
        a, b = d.between; room = a if M[a].kind not in ("corr", "fill") else b
        u = (math.cos(d.ang), math.sin(d.ang)); v = (-u[1], u[0])
        t = 0.5
        side = 1 if any(inside_poly((d.p[0] + u[0] * t, d.p[1] + u[1] * t), pl) for pl in M[room].polys) else -1
        a0, a1, Wd = -0.17, 0.15 + BAT + 0.08, d.w + 0.24
        pts = [(d.p[0] + side * su * u[0] + sv * Wd / 2 * v[0], d.p[1] + side * su * u[1] + sv * Wd / 2 * v[1])
               for su, sv in ((a0, -1), (a1, -1), (a1, 1), (a0, 1))]
        dd.polygon([P(q) for q in pts], fill=idx[room])
    dimg = np.array(dimg); own = np.where(dimg > 0, dimg, own); dimg = dimg > 0
    for f_, to in JOIN.items():
        if f_ in idx and to in names and f_ not in names: own[own == idx[f_]] = idx[to]
    rock = dist > WALL_M * PXM
    sliver = np.zeros_like(rock)
    if lvl == "up":             # MC (10.12): толстые стены (у ниш до 1 м) — без щели породы посередине: узкая порода → верх стены
        k = int(SLIVER_M * PXM) * 2 + 1
        op = cv2.morphologyEx(rock.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0
        sliver = rock & ~op; rock = op
        nl, lb = cv2.connectedComponents(rock.astype(np.uint8))
        edge_l = set(np.unique(np.concatenate([lb[0], lb[-1], lb[:, 0], lb[:, -1]])))
        hole = (lb > 0) & ~np.isin(lb, list(edge_l)); del lb
        sliver |= hole; rock &= ~hole
    else:                       # 11.12: нижний ярус — узкие «укусы» породы в стену (угол площадки лестницы) → верх стены
        k = int(SLIVER_LOW_M * PXM) * 2 + 1
        op = cv2.morphologyEx(rock.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0
        sliver = rock & ~op; rock = op
    # слои: только в рамке своей вырезки
    BB, layers, topm, haskey, kmL, dkm = {}, {}, {}, {}, {}, {}
    for n in names:
        f = meta[n]
        pc = np.array([P(q) for q in cc[n]])
        bx0, by0 = np.maximum(np.floor(pc.min(0)).astype(int) - 2, 0)
        bx1, by1 = np.minimum(np.ceil(pc.max(0)).astype(int) + 2, [Wc, Hc])
        BB[n] = (by0, by1, bx0, bx1); sl = (slice(by0, by1), slice(bx0, bx1))
        gen = np.array(Image.open(GEN / f"{labels[n]}.jpg").convert("RGB"))
        haskey[n] = MODE == "key" and magenta(gen.astype(np.float32)).sum() > 5000
        crop = np.array(Image.open(SM / ("crop_key" if haskey[n] else "crop_nb") / f"{n}.png").convert("RGB"))
        al, warp = register(crop, gen); del al
        print(n, "ключ" if haskey[n] else "макет", "подгонка", np.round(warp, 3).tolist(), flush=True)
        H, W = crop.shape[:2]; s, u, v = crop_xf(f, W, H)
        jj, ii = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
        wx, wy = x0 + (ii + 0.5) / PXM, y1 - (jj + 0.5) / PXM; del jj, ii
        dx, dy = wx - f["cx"], wy - f["cy"]; del wx, wy
        mx = (W / 2 + (dx * u[0] + dy * u[1]) / s).astype(np.float32)
        my = (H / 2 - (dx * v[0] + dy * v[1]) / s).astype(np.float32); del dx, dy
        inside = (mx >= 0) & (mx < W) & (my >= 0) & (my < H)
        gx = warp[0, 0] * mx + warp[0, 1] * my + warp[0, 2]       # подгонка: точка вырезки → генерация (в пикс. вырезки)
        gy = warp[1, 0] * mx + warp[1, 1] * my + warp[1, 2]

        def sample(src):
            hs, ws = src.shape[:2]
            dens = ws / f["w_m"]
            if dens > 1.3 * PXM:            # сначала уменьшить к плотности холста (иначе билинейная выборка даёт муар)
                q = 1.15 * PXM / dens
                src = cv2.resize(src, (max(1, round(ws * q)), max(1, round(hs * q))), interpolation=cv2.INTER_AREA)
                hs, ws = src.shape[:2]
            sx = ((gx + 0.5) * ws / W - 0.5).astype(np.float32); sy = ((gy + 0.5) * hs / H - 0.5).astype(np.float32)
            return cv2.remap(src, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)

        img_o = sample(gen)
        upf = GEN_UP / f"{labels[n]}.png"
        img = sample(np.array(Image.open(upf).convert("RGB"))) if USE_UP and upf.exists() else img_o
        if USE_UP and not upf.exists(): print("  нет апскейла:", upf.name, flush=True)
        # верх стен — ровный серый макета (вырезка до подмены породой: всё ровное, что не порода)
        ci = crop.astype(int); e = np.concatenate([ci[0], ci[-1], ci[:, 0], ci[:, -1]])
        vals, cnt = np.unique(e.reshape(-1, 3), axis=0, return_counts=True)
        vals = [vv for vv in vals[np.argsort(-cnt)] if np.abs(vv - ROCK).max() > 3]
        top = vals[0] if vals else np.array([132, 132, 130])
        tm = (np.abs(ci - top).max(-1) <= 4).astype(np.uint8)
        tmc = cv2.remap(tm, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0) > 0
        tmc &= inside
        dimb = dimg[sl]
        if haskey[n]:
            km = magenta(img_o) & inside
            km = cv2.dilate(km.astype(np.uint8), np.ones((kp(5), kp(5)), np.uint8)) > 0
            ring = cv2.dilate(km.astype(np.uint8), np.ones((kp(13), kp(13)), np.uint8)) > 0
            km |= ring & magenta(img_o, loose=True) & inside
            tmc = cv2.morphologyEx(km.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((kp(5), kp(5)), np.uint8)) > 0
        if not haskey[n] and tmc.sum() > 500 * SC * SC:
            mu = img_o[tmc].astype(np.float64).mean(0); dcol = np.abs(img_o - mu[None, None, :].astype(np.float32)).max(-1)
            ring = cv2.dilate(tmc.astype(np.uint8), np.ones((kp(17), kp(17)), np.uint8)) > 0
            tmc |= ring & (dcol < 22) & inside & ~dimb
            tmc = cv2.dilate(tmc.astype(np.uint8), np.ones((kp(5), kp(5)), np.uint8)) > 0
        kmL[n] = magenta(img_o, loose=True) & inside if haskey[n] else None
        mx_, mn_ = img_o.max(-1), img_o.min(-1)
        dkm[n] = inside & (mx_ < 50) & (mx_ - mn_ < 14)
        layers[n] = (img, inside); topm[n] = tmc
        del img_o, mx, my, gx, gy
    # общий тон верха стен: верх = не помещение, в пределах стены
    wallband = np.zeros((Hc, Wc), bool)
    nokey = np.zeros((Hc, Wc), bool)
    for m in names:
        if not haskey[m]: nokey |= own == idx[m]
    for n in names:
        sl = (slice(BB[n][0], BB[n][1]), slice(BB[n][2], BB[n][3]))
        mine_b = own[sl] == idx[n]
        if haskey[n]:
            mine = mine_b.astype(np.uint8)
            for near, others in ((NEAR_KEY, True), (NEAR_OWN, False)):
                k = int(near * PXM) * 2 + 1
                zone = cv2.dilate(mine, np.ones((k, k), np.uint8)) > 0
                if not others: zone &= nokey[sl] | mine_b
                wallband[sl] |= topm[n] & zone
        else:
            wallband[sl] |= topm[n] & mine_b
    wallband &= ~rock
    for n in names:
        if haskey[n]:
            sl = (slice(BB[n][0], BB[n][1]), slice(BB[n][2], BB[n][3]))
            wallband[sl] |= kmL[n] & (own[sl] == idx[n]) & ~rock[sl]
    oimg = Image.new("1", (Wc, Hc), 0); od = ImageDraw.Draw(oimg)
    for d in D:
        if d.lvl != lvl: continue
        u = (math.cos(d.ang), math.sin(d.ang)); v = (-u[1], u[0])
        od.polygon([P((d.p[0] + su * u[0] + sv * d.w / 2 * v[0], d.p[1] + su * u[1] + sv * d.w / 2 * v[1]))
                    for su, sv in ((-0.4, -1), (0.4, -1), (0.4, 1), (-0.4, 1))], fill=1)
    opening = np.array(oimg)
    gen_ids = np.array([idx[n] for n in names])
    ng = (own > 0) & ~np.isin(own, gen_ids)
    geo_top = (lab == 0) & ~rock & ~opening
    wallband = (wallband & ~(ng & ((lab > 0) | opening))) | (geo_top & ng)
    wallband |= sliver
    if True:                    # 11.12: и для нижнего яруса (угол площадки лестницы — тёмная порода генерации в толще стены)
        e_ = int(0.15 * PXM) * 2 + 1
        wallband |= cv2.erode(geo_top.astype(np.uint8), np.ones((e_, e_), np.uint8)) > 0
        wallband |= geo_top & (dist > 0.5 * WALL_M * PXM)
        hole_c = (geo_top & ~wallband).astype(np.uint8)
        nh, lh = cv2.connectedComponents(hole_c)
        touch = np.unique(lh[cv2.dilate((lab > 0).astype(np.uint8) | opening.astype(np.uint8), np.ones((kp(5), kp(5)), np.uint8)) > 0])
        wallband |= (lh > 0) & ~np.isin(lh, touch); del lh
        dk = np.zeros_like(wallband)
        for n in names:
            sl = (slice(BB[n][0], BB[n][1]), slice(BB[n][2], BB[n][3]))
            dk[sl] |= dkm[n] & (own[sl] == idx[n])
        near_op = cv2.dilate(opening.astype(np.uint8), np.ones((int(0.6 * PXM), int(0.6 * PXM)), np.uint8)) > 0
        wallband |= geo_top & dk & ~near_op
    out = np.zeros((Hc, Wc, 3), np.float32); have = np.zeros((Hc, Wc), bool)
    for n, (img, inside) in layers.items():
        sl = (slice(BB[n][0], BB[n][1]), slice(BB[n][2], BB[n][3]))
        k = (own[sl] == idx[n]) & inside & ~rock[sl]
        ob = out[sl]; ob[k] = img[k]; have[sl] |= k
    for (a_, b_), fm in FEATHER.items():
        if a_ not in layers or b_ not in layers: continue
        F = fm * PXM
        da = ndimage.distance_transform_edt(own != idx[a_]); db = ndimage.distance_transform_edt(own != idx[b_])
        band = np.isin(own, [idx[a_], idx[b_]]) & (np.minimum(da, db) < F) & ~rock
        def full(n):
            A = np.zeros((Hc, Wc, 3), np.float32); I = np.zeros((Hc, Wc), bool)
            sl = (slice(BB[n][0], BB[n][1]), slice(BB[n][2], BB[n][3])); A[sl] = layers[n][0]; I[sl] = layers[n][1]
            return A, I
        (ia, ina), (ib, inb) = full(a_), full(b_)
        band &= ina & inb
        wa = np.clip(0.5 + 0.5 * (db - da) / F, 0, 1)[..., None].astype(np.float32)
        out[band] = (ia * wa + ib * (1 - wa))[band]
        del da, db, ia, ib, wa
    level_seams(out, own, layers, BB, idx, names, wallband | rock)
    if MODE in ("2b", "key") and TEX.exists():
        tex = np.array(Image.open(TEX).convert("RGB")).astype(np.float32)
        th, tw = tex.shape[:2]; k = tw / TEX_M
        if MODE == "key": tex = tex * (TOP_RGB / tex.reshape(-1, 3).astype(np.float64).mean(0)).astype(np.float32)[None, None, :]
        if USE_UP:
            # 11.12 (проверка 300 px/м): ключ перед апскейлом залит тоном верха стен с запасом, а маска верха — по
            # исходной генерации; у кромки оставалась гладкая полоса без фактуры и лиловая кайма. Полоса до 5 см,
            # ровная (без фактуры) и близкая к TOP_RGB, или лиловая — тоже верх стены.
            R_ = max(3, int(0.05 * PXM))
            ring = (cv2.dilate(wallband.astype(np.uint8), np.ones((2 * R_ + 1, 2 * R_ + 1), np.uint8)) > 0) & ~wallband & ~rock
            top32 = TOP_RGB.astype(np.float32)
            for r0 in range(0, Hc, 2048):
                a0_, a1_ = max(0, r0 - 8), min(Hc, r0 + 2048 + 8)
                ob = out[a0_:a1_]
                gy = ob.mean(-1); mu = cv2.blur(gy, (7, 7)); sd = np.sqrt(np.maximum(cv2.blur(gy * gy, (7, 7)) - mu * mu, 0))
                flat = (np.abs(ob - top32).max(-1) < 16) & (sd < 5)
                pink = (ob[..., 0] - ob[..., 1] > 6) & (ob[..., 2] - ob[..., 1] > 6)
                k_ = slice(r0 - a0_, r0 - a0_ + min(2048, Hc - r0))
                wallband[r0:r0 + 2048] |= ring[r0:r0 + 2048] & (flat | pink)[k_]
            del ring
            # 11.12: узкие языки генерации, затёкшие в верх стены (полоса 10–15 см между двумя кусками верха) — закрыть
            kc = int(0.18 * PXM) | 1
            cl = np.zeros_like(wallband)
            for r0 in range(0, Hc, 2048):
                a0_, a1_ = max(0, r0 - kc), min(Hc, r0 + 2048 + kc)
                c_ = cv2.morphologyEx(wallband[a0_:a1_].astype(np.uint8), cv2.MORPH_CLOSE,
                                      cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kc, kc))) > 0
                cl[r0:r0 + 2048] = c_[r0 - a0_: r0 - a0_ + min(2048, Hc - r0)]
            cl &= ~wallband & ~rock
            # только языки (граница почти вся — бетон или скала), не выемки края у стены: их закрытие даёт фестоны
            nl, lab_ = cv2.connectedComponents(cl.astype(np.uint8), connectivity=8, ltype=cv2.CV_32S)
            if nl > 1:
                labd = ndimage.grey_dilation(lab_, size=(3, 3))
                bd = (labd > 0) & (lab_ == 0)
                solid = bd & (wallband | rock)
                n_s = np.bincount(labd[solid], minlength=nl); n_a = np.bincount(labd[bd], minlength=nl)
                ok_ = (n_s >= 0.8 * np.maximum(n_a, 1)); ok_[0] = False
                del labd, bd, solid
                cl = ok_[lab_]
            del lab_
            print("верх стен: закрыто языков, пикс.:", int(cl.sum()), flush=True)
            if os.environ.get("SM_DBG"): np.save(SM / f"dbg_close_{lvl}.npy", np.packbits(cl))
            wallband |= cl; del cl
            # ступени кромки (маска с 2K-генерации, растянутая до 300 px/м) — сгладить
            for r0 in range(0, Hc, 2048):
                a0_, a1_ = max(0, r0 - 16), min(Hc, r0 + 2048 + 16)
                sm_ = cv2.GaussianBlur(wallband[a0_:a1_].astype(np.float32), (0, 0), 1.5 * SC) > 0.5
                wallband[r0:r0 + 2048] = sm_[r0 - a0_: r0 - a0_ + min(2048, Hc - r0)] & ~rock[r0:r0 + 2048]
        wbf = wallband.astype(np.float32)
        wbf = np.maximum(wbf, cv2.GaussianBlur(wbf, (0, 0), SC))
        for r0 in range(0, Hc, 2048):           # полосами: фактура на весь холст не держится в памяти
            r1 = min(Hc, r0 + 2048)
            jj, ii = np.mgrid[r0:r1, 0:Wc].astype(np.float32)
            wx, wy = x0 + (ii + 0.5) / PXM, y1 - (jj + 0.5) / PXM
            tx = np.mod(wx * k, tw).astype(np.float32); ty = np.mod(-wy * k, th).astype(np.float32)
            tt = cv2.remap(tex, tx, ty, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            wb = wbf[r0:r1][..., None]
            sel = (wallband[r0:r1] | (wb[..., 0] > 0.01)) & ~rock[r0:r1]
            ob = out[r0:r1]; ob[sel] = (ob * (1 - wb) + tt * wb)[sel]
        have |= wallband
    out[rock] = ROCK
    # мягкий шов по границам владения
    edge = np.zeros_like(have)
    o = own.copy(); o[rock] = -1
    edge[:-1] |= o[:-1] != o[1:]; edge[:, :-1] |= o[:, :-1] != o[:, 1:]; del o
    e = cv2.dilate(edge.astype(np.uint8), np.ones((kp(5), kp(5)), np.uint8)) > 0
    e &= have & ~wallband        # 11.12: верх стен — одна фактура мира, шов там не размывать (иначе гладкая полоса)
    for r0 in range(0, Hc, 2048):
        a0_, a1_ = max(0, r0 - 16), min(Hc, r0 + 2048 + 16)
        bl = cv2.GaussianBlur(out[a0_:a1_], (0, 0), 1.2 * SC)[r0 - a0_: r0 - a0_ + min(2048, Hc - r0)]
        ob = out[r0:r0 + 2048]; m_ = e[r0:r0 + 2048]; ob[m_] = bl[m_]
    ov = meta.get(f"overview_{lvl}"); fill = ~have & ~rock
    if ov and fill.any():
        ys, xs = np.nonzero(fill); fy0, fy1, fx0, fx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        oi = np.array(Image.open(SM / f"overview_{lvl}.png").convert("RGB"))
        H, W = oi.shape[:2]; s_, u, v = crop_xf(ov, W, H)
        jj, ii = np.mgrid[fy0:fy1, fx0:fx1].astype(np.float32)
        dx, dy = x0 + (ii + 0.5) / PXM - ov["cx"], y1 - (jj + 0.5) / PXM - ov["cy"]
        mx = (W / 2 + (dx * u[0] + dy * u[1]) / s_).astype(np.float32)
        my = (H / 2 - (dx * v[0] + dy * v[1]) / s_).astype(np.float32)
        g = cv2.remap(oi, mx, my, cv2.INTER_LINEAR).astype(np.float32).mean(-1, keepdims=True)
        ob = out[fy0:fy1, fx0:fx1]; fb = fill[fy0:fy1, fx0:fx1]; ob[fb] = np.repeat(g * 0.8 + 12, 3, -1)[fb]
        print("без генерации (серый макет), пикс.:", int(fill.sum()), flush=True)
    res = np.clip(out, 0, 255).astype(np.uint8); del out
    # правки NB3 по красной рамке поверх готовой сшивки (стык двух генераций): sm/post_<lvl>.json, координаты мира
    pj = SM / f"post_{lvl}.json"
    if pj.exists():
        for pe in json.load(open(pj, encoding="utf-8")):
            pp = pe.get("px_per_m", 150); q = PXM / pp
            w, h = round(pe["w"] * q), round(pe["h"] * q)
            x, y = round((pe["wx"] - x0) * PXM), round((y1 - pe["wy"]) * PXM)
            src = SM / "up" / (Path(pe["file"]).stem + ".png")
            if not (USE_UP and src.exists()): src = SM / pe["file"]
            pim = np.array(Image.open(src).convert("RGB").resize((w, h), Image.LANCZOS)).astype(np.float32)
            bx0, by0, bx1, by1 = [round(c * q) for c in pe["box"]]
            i8 = round(8 * q)
            m = np.zeros((h, w), np.float32); m[by0 + i8:by1 - i8, bx0 + i8:bx1 - i8] = 1
            m = cv2.GaussianBlur(m, (0, 0), 6 * q)
            ya, yb, xa, xb = max(0, y), min(Hc, y + h), max(0, x), min(Wc, x + w)
            if yb <= ya or xb <= xa: print("правка вне холста:", pe["file"]); continue
            m = m[ya - y:yb - y, xa - x:xb - x]; pim = pim[ya - y:yb - y, xa - x:xb - x]
            kk = ~(wallband[ya:yb, xa:xb] | rock[ya:yb, xa:xb])
            if pe.get("room") in idx:       # 11.12: правка комнаты не заходит в соседнюю генерацию (косяк коридора)
                kk &= cv2.erode((own[ya:yb, xa:xb] == idx[pe["room"]]).astype(np.uint8), np.ones((kp(5), kp(5)), np.uint8)) > 0
            keep = cv2.GaussianBlur(kk.astype(np.float32), (0, 0), SC)
            m = (m * keep)[..., None]
            reg = res[ya:yb, xa:xb].astype(np.float32)
            res[ya:yb, xa:xb] = np.clip(reg * (1 - m) + pim * m, 0, 255).astype(np.uint8)
    # 11.12: одиночные лиловые крапинки (остаток ключа на мебели, блик) — заполнить окружением
    r_, g_, b_ = [res[..., i].astype(np.int16) for i in range(3)]
    pk = ((r_ - g_ > 12) & (b_ - g_ > 12) & (r_ > 150) & (b_ > 150)); del r_, g_, b_
    if pk.any():
        ys, xs = np.nonzero(pk); pad = 12
        for y_, x_ in zip(ys, xs):
            ya, yb, xa, xb = max(0, y_ - pad), min(Hc, y_ + pad), max(0, x_ - pad), min(Wc, x_ + pad)
            mk = cv2.dilate(pk[ya:yb, xa:xb].astype(np.uint8), np.ones((5, 5), np.uint8))
            res[ya:yb, xa:xb] = cv2.inpaint(np.ascontiguousarray(res[ya:yb, xa:xb]), mk, 3, cv2.INPAINT_TELEA)
        print("лиловых крапинок заполнено:", int(pk.sum()), flush=True)
    suf = f"{lvl}_{MODE}" if PXM == 150 and not USE_UP else f"{lvl}_{MODE}_{PXM}"
    Image.fromarray(res).save(SM / f"stitch_{suf}.png", compress_level=1)
    np.save(SM / f"stitch_{suf}_masks.npy", np.packbits(np.stack([wallband, rock, have])), allow_pickle=False)
    np.save(SM / f"stitch_{suf}_own.npy", own.astype(np.int16), allow_pickle=False)
    json.dump({str(i): nm for nm, i in idx.items()}, open(SM / f"stitch_{suf}_own.json", "w", encoding="utf-8"), ensure_ascii=False)
    if PXM == 150:
        sv = res.copy(); sv[edge & have] = (255, 0, 255)
        Image.fromarray(sv).save(SM / f"stitch_{suf}_seams.png")
    json.dump({"x0": x0, "y1": y1, "px_per_m": PXM, "w": Wc, "h": Hc}, open(SM / f"stitch_{suf}.json", "w"))
    if PXM == 150 and not USE_UP:
        json.dump({"x0": x0, "y1": y1, "px_per_m": PXM, "w": Wc, "h": Hc}, open(SM / f"stitch_{lvl}.json", "w"))
    r_, g_, b_ = [res[..., i].astype(np.int16) for i in range(3)]
    print("холст", Wc, Hc, "пурпур", int(((r_ - g_ > 12) & (b_ - g_ > 12) & (r_ > 150) & (b_ > 150)).sum()), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] in ("2a", "2b", "key"): MODE = a.pop(0)
    if a[1:] == ["all"]:
        a = [a[0]] + json.load(open(HERE / "sm_lists.json", encoding="utf-8"))[a[0]]
    main(a[0], a[1:])
