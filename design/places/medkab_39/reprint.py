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


def shade(img, quad, k=41):
    """Освещённость белого картона: размытие только по светлым нейтральным точкам грани."""
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillConvexPoly(m, np.int32(quad), 1)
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


def reprint(img, quad, art, region=None, soft=1.0, blur=.7, grain=1.0, seed=3, k=41):
    S, sd = shade(img, quad, k)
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


if __name__ == "__main__":
    if sys.argv[1] == "39-1":
        frame_39_1()
    if sys.argv[1] == "39-2":
        frame_39_2()
