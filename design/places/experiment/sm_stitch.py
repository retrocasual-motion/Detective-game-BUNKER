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
PXM = 150                       # пикселей на метр в слое яруса
WALL_M, BAT = 0.34, 0.40
ROCK = np.array([30, 30, 29], np.float32)
MODE = "2a"
TEX, TEX_M = MEDIA / "gen/nb3_sm/SM1-C.jpg", 1.2      # фактура верха стен (2b): один квадрат = 1,2 м
TOP_TONE = np.array([120.8, 116.3, 108.7], np.float32)  # тон верха стен (средний верх генераций SM2) — для режима key
NEAR_OWN = 0.20                  # key: пурпур генерации берём до 20 см за границей владения, если сосед без ключа
SLIVER_M = 0.45                  # верхний ярус: порода уже 0,9 м между стенами — верх стены (MC)
NEAR_KEY = 0.06                  # …и до 6 см, если у соседа свой ключ (стены генераций расходятся на 2–5 см; дальше
                                 # чужой пурпур рваным краем наезжает на грань соседа — «поехал»)


def magenta(img, loose=False):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    if loose:                   # кайма: пурпур, смешанный с гранью или тёмной породой
        return (r - g > 12) & (b - g > 12) & (r - b < 40)
    return (r - g > 55) & (b - g > 55) & (r > 70) & (b > 70)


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


def main(lvl, pairs):
    md = R.model(); M, D = md["M"], md["D"]
    meta = json.load(open(SM / "crops.json", encoding="utf-8"))
    names = [p.split("=")[0] for p in pairs]; labels = dict(p.split("=") for p in pairs)
    # холст — по вырезкам участка
    corners = []
    for n in names:
        f = meta[n]; u = np.array([math.cos(f["rot"]), math.sin(f["rot"])]); v = np.array([-u[1], u[0]])
        for a in (-0.5, 0.5):
            for b in (-0.5, 0.5):
                corners.append(np.array([f["cx"], f["cy"]]) + a * f["w_m"] * u + b * f["h_m"] * v)
    corners = np.array(corners); x0, y0 = corners.min(0); x1, y1 = corners.max(0)
    Wc, Hc = int((x1 - x0) * PXM), int((y1 - y0) * PXM)
    P = lambda p: ((p[0] - x0) * PXM, (y1 - p[1]) * PXM)
    # метки помещений
    sp = [s for s in M.values() if s.lvl == lvl]
    lab = Image.new("I", (Wc, Hc), 0); dr = ImageDraw.Draw(lab)
    for i, s in enumerate(sp, 1):
        for pl in s.polys: dr.polygon([P(q) for q in pl], fill=i)
    lab = np.array(lab)
    dist, (iy, ix) = ndimage.distance_transform_edt(lab == 0, return_indices=True)
    own = lab[iy, ix]
    # проёмы — комнате
    dimg = Image.new("I", (Wc, Hc), 0); dd = ImageDraw.Draw(dimg)
    idx = {s.name: i for i, s in enumerate(sp, 1)}
    for d in D:
        if d.lvl != lvl: continue
        a, b = d.between; room = a if M[a].kind not in ("corr", "fill") else b
        u = (math.cos(d.ang), math.sin(d.ang)); v = (-u[1], u[0])
        # сторона комнаты: проём от середины стены до конца откоса в комнате; откос коридора — коридору
        t = 0.5
        side = 1 if any(inside_poly((d.p[0] + u[0] * t, d.p[1] + u[1] * t), pl) for pl in M[room].polys) else -1
        a0, a1, Wd = -0.17, 0.15 + BAT + 0.08, d.w + 0.24
        pts = [(d.p[0] + side * su * u[0] + sv * Wd / 2 * v[0], d.p[1] + side * su * u[1] + sv * Wd / 2 * v[1])
               for su, sv in ((a0, -1), (a1, -1), (a1, 1), (a0, 1))]
        dd.polygon([P(q) for q in pts], fill=idx[room])
    dimg = np.array(dimg); own = np.where(dimg > 0, dimg, own)
    # вставки без своей генерации (fill) — соседней генерации, в кадре которой они целиком (иначе там серый макет)
    for f_, to in JOIN.items():
        if f_ in idx and to in names and f_ not in names: own[own == idx[f_]] = idx[to]
    rock = dist > WALL_M * PXM
    sliver = np.zeros_like(rock)
    if lvl == "up":             # MC (10.12): толстые стены (у ниш до 1 м) — без щели породы посередине: узкая порода → верх стены
        k = int(SLIVER_M * PXM) * 2 + 1
        op = cv2.morphologyEx(rock.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0
        sliver = rock & ~op; rock = op
        # замкнутые «окна» породы среди стен (между поворотом и кабинетом) — тоже верх стены: порода только снаружи
        nl, lb = cv2.connectedComponents(rock.astype(np.uint8))
        edge_l = set(np.unique(np.concatenate([lb[0], lb[-1], lb[:, 0], lb[:, -1]])))
        hole = (lb > 0) & ~np.isin(lb, list(edge_l))
        sliver |= hole; rock &= ~hole
    # пиксели холста → мир
    jj, ii = np.mgrid[0:Hc, 0:Wc].astype(np.float32)
    wx, wy = x0 + (ii + 0.5) / PXM, y1 - (jj + 0.5) / PXM
    out = np.zeros((Hc, Wc, 3), np.float32); have = np.zeros((Hc, Wc), bool)
    layers, topm, haskey = {}, {}, {}
    for n in names:
        f = meta[n]
        gen = np.array(Image.open(GEN / f"{labels[n]}.jpg").convert("RGB"))
        haskey[n] = MODE == "key" and magenta(gen.astype(np.float32)).sum() > 5000   # генерация с ключом (SM3+)
        crop = np.array(Image.open(SM / ("crop_key" if haskey[n] else "crop_nb") / f"{n}.png").convert("RGB"))
        al, warp = register(crop, gen)
        print(n, "ключ" if haskey[n] else "макет", "подгонка", np.round(warp, 3).tolist())
        H, W = crop.shape[:2]; s, u, v = crop_xf(f, W, H)
        dx, dy = wx - f["cx"], wy - f["cy"]
        mx = (W / 2 + (dx * u[0] + dy * u[1]) / s).astype(np.float32)
        my = (H / 2 - (dx * v[0] + dy * v[1]) / s).astype(np.float32)
        img = cv2.remap(al, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(np.float32)
        inside = (mx >= 0) & (mx < W) & (my >= 0) & (my < H)
        # верх стен — ровный серый макета (вырезка до подмены породой: всё ровное, что не порода)
        ci = crop.astype(int); e = np.concatenate([ci[0], ci[-1], ci[:, 0], ci[:, -1]])
        vals, cnt = np.unique(e.reshape(-1, 3), axis=0, return_counts=True)
        vals = [v for v in vals[np.argsort(-cnt)] if np.abs(v - ROCK).max() > 3]
        top = vals[0] if vals else np.array([132, 132, 130])
        tm = (np.abs(ci - top).max(-1) <= 4).astype(np.uint8)
        tmc = cv2.remap(tm, mx, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0) > 0
        tmc &= inside
        if haskey[n]:           # верх стен — пурпурный ключ самой генерации (а не макет): маска ровно по её стенам
            km = magenta(img) & inside
            km = cv2.dilate(km.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            ring = cv2.dilate(km.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
            km |= ring & magenta(img, loose=True) & inside                 # розовая кайма сглаживания
            tmc = cv2.morphologyEx(km.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0
        # остатки своего бетона генерации у края маски (стены нарисованы на 2–5 см шире макета): тот же серый — тоже верх
        if not haskey[n] and tmc.sum() > 500:
            mu = img[tmc].mean(0); dcol = np.abs(img - mu[None, None, :]).max(-1)
            ring = cv2.dilate(tmc.astype(np.uint8), np.ones((17, 17), np.uint8)) > 0
            tmc |= ring & (dcol < 22) & inside & (dimg == 0)          # в проёмах не растим: там пол
            tmc = cv2.dilate(tmc.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        layers[n] = (img, inside); topm[n] = tmc
    # общий тон верха стен: верх = не помещение, в пределах стены
    wallband = np.zeros((Hc, Wc), bool)
    for n in names:
        if haskey[n]:
            mine = (own == idx[n]).astype(np.uint8)
            for near, others in ((NEAR_KEY, True), (NEAR_OWN, False)):
                k = int(near * PXM) * 2 + 1
                zone = cv2.dilate(mine, np.ones((k, k), np.uint8)) > 0
                if not others:          # широкая зона — только на землю соседей без ключа
                    nk = np.zeros_like(zone)
                    for m in names:
                        if not haskey[m]: nk |= own == idx[m]
                    zone &= nk | (mine > 0)
                wallband |= topm[n] & zone
        else:
            wallband |= topm[n] & (own == idx[n])
    wallband &= ~rock
    for n, (img, inside) in layers.items():
        if haskey[n]:
            wallband |= magenta(img, loose=True) & inside & (own == idx[n]) & ~rock
    # у помещений без генерации верх стены — по геометрии плана: край ровный, по контуру помещения
    # (иначе край повторяет пурпур соседней генерации и выходит рваным; автор 09.12)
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
    if lvl == "up":             # глубоко внутри стены по плану — всегда верх стены (остатки краёв пурпура генерации давали чёрточки)
        e_ = int(0.15 * PXM) * 2 + 1
        wallband |= cv2.erode(geo_top.astype(np.uint8), np.ones((e_, e_), np.uint8)) > 0
        # внешняя половина стены у породы — по плану (SM27: у угла медкабинета пурпур макета с клином породы)
        wallband |= geo_top & (dist > 0.5 * WALL_M * PXM)
        # оставшиеся «дыры» в стене (порода генерации, не касается ни одного помещения) — тоже верх стены
        hole_c = (geo_top & ~wallband).astype(np.uint8)
        nh, lh = cv2.connectedComponents(hole_c)
        touch = np.unique(lh[cv2.dilate((lab > 0).astype(np.uint8) | opening.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0])
        wallband |= (lh > 0) & ~np.isin(lh, touch)
        # тёмная «порода» генерации внутри толщи стены по плану (стена в генерации тоньше) — тоже верх стены
        dk = np.zeros_like(wallband)
        for n, (img, inside) in layers.items():
            mx_, mn_ = img.max(-1), img.min(-1)
            dk |= inside & (own == idx[n]) & (mx_ < 50) & (mx_ - mn_ < 14)
        near_op = cv2.dilate(opening.astype(np.uint8), np.ones((int(0.6 * PXM), int(0.6 * PXM)), np.uint8)) > 0   # у проёмов тени откосов — свои
        wallband |= geo_top & dk & ~near_op
    tones = {}
    for n, (img, inside) in layers.items():
        m = wallband & inside & (own == idx[n])
        if m.sum() > 500: tones[n] = img[m].mean(0)
    target = np.mean(list(tones.values()), axis=0) if tones else None
    if MODE == "key": target = None
    print("тон верха", None if target is None else np.round(target, 1).tolist())
    for n, (img, inside) in layers.items():
        k = (own == idx[n]) & inside & ~rock
        if target is not None and n in tones:
            img = img * (target / np.maximum(tones[n], 1))[None, None, :]
        out[k] = img[k]; have |= k
    for (a_, b_), fm in FEATHER.items():
        if a_ not in layers or b_ not in layers: continue
        F = fm * PXM
        da = ndimage.distance_transform_edt(own != idx[a_]); db = ndimage.distance_transform_edt(own != idx[b_])
        (ia, ina), (ib, inb) = layers[a_], layers[b_]
        band = np.isin(own, [idx[a_], idx[b_]]) & (np.minimum(da, db) < F) & ina & inb & ~rock
        wa = np.clip(0.5 + 0.5 * (db - da) / F, 0, 1)[..., None]
        mix = ia * wa + ib * (1 - wa)
        out[band] = mix[band]
    if MODE in ("2b", "key") and TEX.exists():
        tex = np.array(Image.open(TEX).convert("RGB")).astype(np.float32)
        th, tw = tex.shape[:2]; k = tw / TEX_M
        tx = np.mod(wx * k, tw).astype(np.float32); ty = np.mod(-wy * k, th).astype(np.float32)
        tt = cv2.remap(tex, tx, ty, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        tgt = TOP_TONE if MODE == "key" else target
        if tgt is not None: tt = tt * (tgt / tt.reshape(-1, 3).mean(0))[None, None, :]
        wb = wallband.astype(np.float32)
        wb = np.maximum(wb, cv2.GaussianBlur(wb, (0, 0), 1.0))[..., None]   # внутри маски — только фактура
        sel = (wallband | (wb[..., 0] > 0.01)) & ~rock
        out[sel] = (out * (1 - wb) + tt * wb)[sel]; have |= wallband
    out[rock] = ROCK
    # мягкий шов 3 пикс. по границам владения
    edge = np.zeros_like(have)
    o = own.copy(); o[rock] = -1
    edge[:-1] |= o[:-1] != o[1:]; edge[:, :-1] |= o[:, :-1] != o[:, 1:]
    blur = cv2.GaussianBlur(out, (0, 0), 1.2)
    e = cv2.dilate(edge.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    out[e & have] = blur[e & have]
    # без генерации — серый макет обзора (для контекста)
    ov = meta.get(f"overview_{lvl}"); fill = ~have & ~rock
    if ov and fill.any():
        oi = np.array(Image.open(SM / f"overview_{lvl}.png").convert("RGB"))
        H, W = oi.shape[:2]; s_, u, v = crop_xf(ov, W, H)
        dx, dy = wx - ov["cx"], wy - ov["cy"]
        mx = (W / 2 + (dx * u[0] + dy * u[1]) / s_).astype(np.float32)
        my = (H / 2 - (dx * v[0] + dy * v[1]) / s_).astype(np.float32)
        g = cv2.remap(oi, mx, my, cv2.INTER_LINEAR).astype(np.float32).mean(-1, keepdims=True)
        out[fill] = np.repeat(g * 0.8 + 12, 3, -1)[fill]
    res = np.clip(out, 0, 255).astype(np.uint8)
    # правки NB3 по красной рамке поверх готовой сшивки (стык двух генераций): sm/post_<lvl>.json
    pj = SM / f"post_{lvl}.json"
    if pj.exists():
        for pe in json.load(open(pj, encoding="utf-8")):
            pim = np.array(Image.open(SM / pe["file"]).convert("RGB").resize((pe["w"], pe["h"]), Image.LANCZOS))
            bx0, by0, bx1, by1 = pe["box"]                      # рамка в координатах вырезки
            m = np.zeros((pe["h"], pe["w"]), np.float32); m[by0 + 8:by1 - 8, bx0 + 8:bx1 - 8] = 1
            m = cv2.GaussianBlur(m, (0, 0), 6)
            x, y = pe["x"], pe["y"]
            keep = cv2.GaussianBlur((~(wallband | rock)).astype(np.float32), (0, 0), 1.0)[y:y + pe["h"], x:x + pe["w"]]
            m = (m * keep)[..., None]                       # верх стены и порода — свои, не из правки
            reg = res[y:y + pe["h"], x:x + pe["w"]].astype(np.float32)
            res[y:y + pe["h"], x:x + pe["w"]] = np.clip(reg * (1 - m) + pim * m, 0, 255).astype(np.uint8)
    Image.fromarray(res).save(SM / f"stitch_{lvl}_{MODE}.png")
    sv = res.copy(); sv[edge & have] = (255, 0, 255)
    Image.fromarray(sv).save(SM / f"stitch_{lvl}_{MODE}_seams.png")
    json.dump({"x0": x0, "y1": y1, "px_per_m": PXM, "w": Wc, "h": Hc}, open(SM / f"stitch_{lvl}.json", "w"))
    print("холст", Wc, Hc)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] in ("2a", "2b", "key"): MODE = a.pop(0)
    main(a[0], a[1:])
