"""Допечатка граней коробок HealthWay поверх снимка: тень и зерно — от снимка, буквы — из box_art.py.

reprint(img, quad, art): грань quad (TL,TR,BR,BL, px) → гладкая освещённость грани (печать замаскирована)
× краска art + зерно снимка. Кадр 39-1 (python reprint.py 39-1) собирается целиком; 39-2 — только наклейка.
"""
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BM = "E:/Projects/bunker-media/case_frames/"
ART = ".preview/nb3/in/mk/"


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32)


def warp(art, quad, shape, ss=3):
    h, w = art.shape[:2]
    q = np.float32(quad) * ss
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q)
    a = cv2.warpPerspective(art, M, (shape[1] * ss, shape[0] * ss), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.warpPerspective(np.ones((h, w), np.float32), M, (shape[1] * ss, shape[0] * ss))
    f = lambda x: cv2.resize(x, (shape[1], shape[0]), interpolation=cv2.INTER_AREA)
    return f(a), f(m)


def shade(img, quad, k=41, vis=None):
    """Освещённость белого картона: размытие только по светлым нейтральным точкам грани."""
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillConvexPoly(m, np.int32(quad), 1)
    if vis is not None: m = m * (vis > 0).astype(np.uint8)  # только видимая часть грани
    inner = cv2.erode(m, np.ones((5, 5)))
    L = img.mean(2)
    sat = img.max(2) - img.min(2)
    sat = sat / np.maximum(L, 1)
    Lb = cv2.GaussianBlur(L, (0, 0), 1.5) * inner
    loc = cv2.dilate(Lb, np.ones((2 * k + 1, 2 * k + 1)))  # местный белый: грань может темнеть от тени
    s0 = np.median(sat[(inner > 0) & (L > loc * .92)])
    clean = ((inner > 0) & (L > loc * .88) & (np.abs(sat - s0) < .16)).astype(np.float32)
    clean = cv2.erode(clean, np.ones((3, 3)))
    num = cv2.GaussianBlur(img * clean[..., None], (0, 0), k)
    den = cv2.GaussianBlur(clean, (0, 0), k)[..., None]
    S = num / np.maximum(den, 1e-4)
    grain = (img - cv2.GaussianBlur(img, (0, 0), 2)) * clean[..., None]
    gl = grain[clean > 0].mean(1)
    sd = 1.48 * np.median(np.abs(gl - np.median(gl)))  # медиана: буквы рядом не раздувают зерно
    return S, sd


def reprint(img, quad, art, region=None, soft=1.0, blur=.7, grain=1.0, seed=3, k=41, vis=None):
    S, sd = shade(img, quad, k, vis)
    a, m = warp((art / 252.).clip(0, 1) ** 1.3, quad, img.shape)
    a = cv2.GaussianBlur(a, (0, 0), blur)
    rng = np.random.default_rng(seed)
    g = cv2.GaussianBlur(rng.normal(0, 1, img.shape[:2]).astype(np.float32), (0, 0), .8)
    g = g / g.std()
    new = S * (.04 + .96 * a) + g[..., None] * sd * grain
    region = region or (0, 0, 1, 1)
    h, w = art.shape[:2]
    r = np.zeros((h, w), np.float32)
    r[int(region[1] * h):int(region[3] * h), int(region[0] * w):int(region[2] * w)] = 1
    rm, _ = warp(r, quad, img.shape)
    if vis is not None: rm = rm * vis
    rm = cv2.GaussianBlur(rm * (m > .5), (0, 0), soft)[..., None]
    return img * (1 - rm) + new * rm


def frame_39_1():
    nb = load(BM + "nb3/MK-3_39-1_cab.jpg")
    back, real, fake = (load(ART + f"art_{n}.png") for n in ("back", "real", "fake"))
    P = lambda ox, pts: [(ox + x / 4, 1080 + y / 4) for x, y in pts]
    mid_end = P(1200, [(533, 398), (1155, 372), (1082, 1538), (467, 1572)])
    mid_back = P(1200, [(128, 155), (533, 398), (467, 1572), (70, 1262)])
    l_end = [(840 + x / 5, 970 + y / 5) for x, y in [(600, 445), (1230, 415), (1145, 1795), (520, 1835)]]
    l_back = [(840 + x / 5, 970 + y / 5) for x, y in [(165, 185), (600, 445), (520, 1835), (95, 1490)]]
    r_end = P(1480, [(580, 405), (1180, 377), (1102, 1530), (497, 1565)])
    r_back = P(1480, [(124, 158), (580, 405), (497, 1565), (58, 1258)])
    R = (.05, .035, .97, .84)
    nb = reprint(nb, mid_end, real, R, seed=1)
    nb = reprint(nb, r_end, fake, R, seed=2)
    nb = reprint(nb, mid_back, back, R, seed=3)
    nb = reprint(nb, r_back, back, R, seed=4)
    nb = reprint(nb, l_back, back, R, seed=7)
    keep = nb.copy()
    nb = reprint(nb, l_end, real, R, seed=8)
    xs = np.arange(nb.shape[1])[None]; ys = np.arange(nb.shape[0])[:, None]
    edge = (840 + 1030 / 5) + (ys - (970 + 500 / 5)) * ((955 - 1030) / (1600 - 500))  # край стойки двери
    f = np.clip((xs - (edge - .5)) / 1.5, 0, 1)[..., None]
    nb = nb * (1 - f) + keep * f
    Image.fromarray(nb.clip(0, 255).astype(np.uint8)).save(BM + "nb3/MK-3_39-1_print.png")
    src = load(BM + "FINAL/39/39-1.png")
    x0, y0 = 2540, 1290
    c = cv2.resize(nb, (1200, 900), interpolation=cv2.INTER_AREA)
    m = np.zeros((900, 1200), np.float32)
    cv2.fillPoly(m, [np.int32([(312, 292), (1038, 285), (1010, 740), (1050, 742), (1062, 800), (1020, 845),
                              (975, 828),
                              (606, 828), (524, 790), (312, 622)])], 1)
    m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
    z = src[y0:y0 + 900, x0:x0 + 1200]
    out = src.copy()
    out[y0:y0 + 900, x0:x0 + 1200] = z * (1 - m) + c * m
    # панель копира: убрать псевдобуквы — тёмное табло и ряд простых кнопок
    yy, xx = np.mgrid[1488:1500, 2687:2754]
    z = out[1488:1500, 2687:2754]
    col = np.median(out[1489:1499, 2668:2684].reshape(-1, 3), 0), np.median(out[1489:1499, 2758:2776].reshape(-1, 3), 0)
    u = ((xx - 2687) / 67.)[..., None]
    fill = col[0] * (1 - u) + col[1] * u + np.random.default_rng(5).normal(0, 2, yy.shape)[..., None]
    w = np.minimum.reduce([xx - 2686, 2754 - xx, yy - 1486, 1501 - yy]).clip(0, 3)[..., None] / 3.
    out[1488:1500, 2687:2754] = z * (1 - w) + fill * w
    # наклейка МК-02 на передней стенке копира
    W, H = 540, 210
    s = Image.new("RGB", (W, H), (226, 224, 214))
    d = ImageDraw.Draw(s)
    d.text((W / 2, H / 2), "МК-02", font=ImageFont.truetype("arialbd.ttf", 150), fill=(30, 30, 32), anchor="mm")
    a, am = warp(np.asarray(s).astype(np.float32), [[2672 - 2600, 1600 - 1560], [2726 - 2600, 1601 - 1560],
                 [2726 - 2600, 1622 - 1560], [2672 - 2600, 1621 - 1560]], (100, 200, 3), 6)
    a = cv2.GaussianBlur(a, (0, 0), .55) * .72
    sh = cv2.GaussianBlur(np.roll(am, (1, 1), (0, 1)), (0, 0), 1.2)[..., None]
    b = out[1560:1660, 2600:2800]
    b = b * (1 - .28 * sh)
    gr = np.random.default_rng(6).normal(0, 3, (100, 200))[..., None]
    am = cv2.GaussianBlur(am, (0, 0), .5)[..., None]
    out[1560:1660, 2600:2800] = b * (1 - am) + (a + gr) * am
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(BM + "PENDING/39/39-1_v2.png")


def frame_39_2():
    im = load(BM + "nb3/mk_up_out/39-2.png")
    back, real, front = (load(ART + f"art_{n}.png") for n in ("back", "real", "front"))
    k = im.shape[1] / 2352
    P = lambda pts: [(x * k, y * k) for x, y in pts]
    R = (.05, .035, .97, .84)
    L_end = P([(660, 768), (878, 627), (903, 1085), (708, 1246)])
    for q, art, sd in ((P([(311, 634), (660, 768), (708, 1246), (386, 1098)]), back, 1),
                       (P([(1363, 622), (1694, 805), (1642, 1300), (1347, 1085)]), back, 2),
                       (P([(1694, 805), (1933, 702), (1865, 1172), (1642, 1300)]), real, 3),
                       (P([(946, 420), (1349, 407), (1335, 835), (966, 850)]), front, 4)):
        im = reprint(im, q, art, R, seed=sd, soft=2, blur=.9, k=60)
    im = reprint(im, L_end, real, (.05, .035, .75, .16), seed=5, soft=2, blur=.9, k=60)
    # наклейка 0417: псевдострока на верхней кромке → чистая кромка рядом; бумага чуть белее картона
    ox, oy = 540, 880
    w = np.zeros((60, 80), np.float32); cv2.fillPoly(w, [np.int32([(6, 40), (72, 2), (74, 24), (10, 56)])], 1)
    w = cv2.GaussianBlur(w, (0, 0), 2)[..., None]
    X, Y = ox + 920, oy + 580
    im[Y:Y + 60, X:X + 80] = im[Y:Y + 60, X:X + 80] * (1 - w) + im[Y + 64:Y + 124, X - 90:X - 10] * w
    w = np.zeros(im.shape[:2], np.float32)
    cv2.fillPoly(w, [np.int32([(ox + x, oy + y) for x, y in [(734, 767), (1027, 556), (1030, 642), (1003, 732), (748, 914)]])], 1)
    w = cv2.GaussianBlur(w, (0, 0), 1.2)[..., None]
    im = im * (1 + w * np.float32([.07, .09, .12]))
    Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(BM + "PENDING/39/39-2_v1.png")


def reflect(img, quad, art, vis, region, alpha=.5, blur=1.8, k=50, seed=3):
    """Отражение грани в стекле полки: старые буквы стёрты, новые — слабее и мягче."""
    S, sd = shade(img, quad, k, vis)
    a, m = warp((art / 252.).clip(0, 1) ** 1.3, quad, img.shape)
    a = cv2.GaussianBlur(a, (0, 0), blur)
    g = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, img.shape[:2]).astype(np.float32), (0, 0), .8)
    new = S * (1 - alpha * (1 - a)) + (g / g.std())[..., None] * sd
    h, w = art.shape[:2]; r = np.zeros((h, w), np.float32)
    r[int(region[1] * h):int(region[3] * h), int(region[0] * w):int(region[2] * w)] = 1
    rm = cv2.GaussianBlur(warp(r, quad, img.shape)[0] * (m > .5) * vis, (0, 0), 2)[..., None]
    return img * (1 - rm) + new * rm


def frame_39_2_shelf(src=BM + "nb3/mk4_out/39-2s.png", out=BM + "PENDING/39/39-2_v3.png"):
    """39-2 на полке шкафа: углы граней — из shelf_layout.py (MK4_layout.json), снимок повторяет схему до 2–3 px."""
    import json
    im = load(src)
    F = json.load(open(ART + "MK4_layout.json"))
    q = {f["name"]: [(x * 1.78, y * 1.78) for x, y in f["quad"]] for f in F}
    ids = np.asarray(Image.open(ART + "MK4_layout_ids.png"))
    num = {f["name"]: i + 1 for i, f in enumerate(F)}
    a = {n: load(ART + f"art2_{n}.png") for n in ("back", "front", "real", "fake")}
    R = (.05, .035, .97, .84); LG = (.05, .035, .62, .16)
    # клапан пустой коробки на снимке шире, чем на схеме
    flap = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(flap, [np.int32([(2440 + x / 2, 920 + y / 2) for x, y in (
        (-600, 1196), (0, 1112), (430, 1076), (545, 1042), (560, 1028), (655, 1014), (692, 1078), (696, 1130), (668, 1200), (610, 1236), (548, 1242), (440, 1445), (-600, 1700))])], 1)
    flap2 = np.zeros(im.shape[:2], np.uint8)  # правый клапан, под ним отражение
    cv2.fillPoly(flap2, [np.int32([(1860 + x * 1.0266, 420 + y * 1.0266) for x, y in ((752, 1190), (928, 1288), (911, 1616), (790, 1608), (700, 1608), (700, 1190))])], 1)
    up = lambda m: cv2.resize(m.astype(np.uint8), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_NEAREST)
    shelf = cv2.erode(up(ids == 2) * (1 - flap) * (1 - flap2), np.ones((7, 7))).astype(np.float32)
    mir = {f["name"]: [(x * 1.78, y * 1.78) for x, y in f["mirror"]] for f in F}
    for f, art in (("18c:end", "real"), ("17a:side", "back"), ("18a:side", "back")):
        im = reflect(im, mir[f], a[art], shelf, (.05, .2, .97, .84) if art == "real" else (.07, .3, .97, .80), alpha=.42 if art == "real" else .26)
    for i, (f, art, r, k) in enumerate((
            ("17a:side", "back", R, 60), ("17a:end", "fake", LG, 50), ("18a:side", "back", (.05, .185, .97, .84), 60),
            ("18a:side", "back", (.05, .06, .475, .165), 60), ("18a:end", "real", R, 50), ("18c:end", "real", R, 50),
            ("18c:side", "back", R, 70), ("18d:end", "real", R, 50), ("18d:side", "front", R, 30), ("18b:side", "front", (.35, .22, .62, .285), 40),
            ("17b:end", "fake", LG, 40), ("17c:end", "fake", LG, 40), ("17c:far", "back", R, 25), ("18e:far", "front", (.05, .6, .97, .84), 30))):
        lid = [i + 1 for i, g in enumerate(F) if g["name"][0] == "_" and i > 4]  # клапан схемы: его место берёт flap
        v = cv2.resize(((ids == num[f]) | (np.isin(ids, lid) if f[:3] in ("18c", "18e") else False)).astype(np.uint8), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_NEAREST) * (1 - flap)
        v = cv2.erode(v, np.ones((7, 7) if f in ("18c:end", "18e:far") else (15, 15)), borderValue=1).astype(np.float32)
        if f == "18c:end":  # видимая часть торца — по снимку: клапан снизу, соседняя коробка справа
            z = lambda P: np.int32([(2620 + x / 2.8, 1240 + (y - 820) / 2.8) for x, y in P])
            v = cv2.fillPoly(np.zeros(im.shape[:2], np.uint8), [np.int32(q[f])], 1)
            cv2.fillPoly(v, [z([(-300, 1440), (0, 1420), (256, 1397), (261, 1387), (419, 1355), (426, 1378), (441, 1396), (456, 1438), (459, 1500), (440, 2300), (-300, 2300)])], 0)
            cv2.fillPoly(v, [z([(1168, 780), (1140, 1200), (1119, 1492), (1090, 1860), (1700, 1860), (1700, 780)])], 0)
            v = v.astype(np.float32)
        im = reprint(im, q[f], a[art], r, seed=20 + i, soft=.8 if f == "18c:end" else 2, blur=.9, k=k, vis=v)
    Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(out)



def frame_39_1_shelf(src=BM + "nb3/MK-5_39-1_cab.jpg", out=BM + "PENDING/39/39-1_v4.png"):
    """39-1: полка с восемью коробками из MK-5 в вырезку (2540,1290,1200×900) кадра 39-1_v2."""
    import json
    im = load(src); old = load(ART + "MK5_room.jpg"); k = 2336 / 2212
    F = json.load(open(ART + "MK5_raw.json")); ids = np.asarray(Image.open(ART + "MK5_raw_ids.png"))
    q = {f["name"]: f["quad"] for f in F}; num = {f["name"]: i + 1 for i, f in enumerate(F)}
    poly = lambda P: cv2.fillPoly(np.zeros(im.shape[:2], np.uint8), [np.int32(np.array(P) * k)], 1)
    post = poly([(1008, 700), (1182, 700), (1117, 1659), (948, 1659), (965, 1240), (990, 960)]) | poly([(672, 700), (722, 700), (705, 1659), (612, 1659)])
    a = {n: load(ART + f"art2_{n}.png") for n in ("back", "front", "real", "fake")}
    R = (.05, .035, .97, .84)
    shelf = cv2.erode(poly([(1165, 780), (1700, 1180), (1840, 1350), (1780, 1510), (1120, 1510)]) * (ids == 0) * (post == 0), np.ones((5, 5))).astype(np.float32)
    mir = {f["name"]: f["mirror"] for f in F}
    for f, art in (("18c:far", "front"), ("18c:end", "real"), ("18a:far", "front")):
        im = reflect(im, mir[f], a[art], shelf, (.05, .035, .97, .80), k=35, alpha=.42)
    for i, (f, art, r) in enumerate((
            ("18c:far", "front", R), ("18c:end", "real", R), ("18a:far", "front", R), ("18d:end", "real", R), ("18d:side", "front", R),
            ("17a:end", "fake", (.05, .035, .62, .16)), ("17a:far", "front", R), ("17c:far", "back", R), ("17b:far", "back", R), ("18a:end", "real", R), ("17b:end", "fake", (.05, .035, .62, .16)),
            ("17c:end", "fake", R), ("18b:side", "front", R))):
        if f not in q: print("нет грани", f); continue
        v = (ids == num[f]).astype(np.uint8)
        low = cv2.dilate(v, np.ones((11, 1))); low[:1110] = 0  # низ у крышки передней коробки: схема мельче снимка
        v = cv2.erode(v, np.ones((3, 3)))
        if f in ("17c:far", "18b:side"): v = np.maximum(v, low)
        v = (v * (post == 0)).astype(np.float32)
        if v.sum() < 400: continue
        im = reprint(im, q[f], a[art], r, seed=40 + i, soft=1.5, blur=.9, k=35, vis=v)
    z = np.maximum(poly([(722, 740), (1010, 740), (1000, 1000), (960, 1410), (705, 1180)]),
                   poly([(1165, 780), (1700, 780), (1840, 1350), (1780, 1508), (1125, 1508)]))
    z = cv2.GaussianBlur(cv2.erode(z, np.ones((5, 5))).astype(np.float32), (0, 0), 2.5)[..., None]
    print("вне зоны:", np.abs(cv2.GaussianBlur(im - old, (0, 0), 3))[z[..., 0] < .01].mean())
    new = old * (1 - z) + im * z
    full = load(BM + "PENDING/39/39-1_v2.png"); d = cv2.resize(new, (1200, 900), interpolation=cv2.INTER_AREA)
    zz = cv2.resize(z, (1200, 900), interpolation=cv2.INTER_AREA)[..., None]
    c = full[1290:2190, 2540:3740]; rng = np.random.default_rng(5)
    d = d + cv2.GaussianBlur(rng.normal(0, 1, (900, 1200)).astype(np.float32), (0, 0), .6)[..., None] * 3.0
    full[1290:2190, 2540:3740] = c * (1 - zz) + d * zz
    Image.fromarray(full.clip(0, 255).astype(np.uint8)).save(out)


if __name__ == "__main__":
    if sys.argv[1] == "39-1":
        frame_39_1()
    if sys.argv[1] == "39-2":
        frame_39_2()
    if sys.argv[1] == "39-2s":
        frame_39_2_shelf()
    if sys.argv[1] == "39-1s":
        frame_39_1_shelf()
