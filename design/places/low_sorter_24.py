"""Низкая подставка для папок в шкафу Адама (24-08, 24-09), 16.12.2026: средние дуги убраны, передняя опущена.
python low_sorter_24.py 09|08 SRC OUT"""
import sys, numpy as np, cv2
from scipy import ndimage as nd
GROUP = {"09": [(138, 450), (175, 392), (560, 384), (962, 376), (1004, 311), (1350, 307), (1382, 365), (1445, 600), (1445, 1400), (205, 1468), (160, 1300)],
         "08": [(52, 330), (72, 288), (290, 267), (396, 264), (410, 221), (538, 218), (552, 300), (592, 312), (612, 350), (636, 364), (652, 905), (168, 1002), (80, 905)]}
REAR = {"09": [(44, 150), (70, 98), (830, 92), (850, 38), (1185, 38), (1208, 160), (1245, 165), (1262, 225), (1262, 420), (150, 1016), (84, 1016), (62, 920)],
        "08": [(24, 86), (196, 84), (207, 43), (350, 42), (364, 70), (366, 124), (388, 127), (408, 165), (408, 260), (90, 722), (46, 722), (24, 400)]}
GEO = {"09": ((1100, 1180), 2, 1520, 1560), "08": ((360, 1180), 3, 1200, 1140)}
def poly(p, f, w, h, s):
    m = np.zeros((h * 4, w * 4), np.uint8); cv2.fillPoly(m, [np.int32(np.array(p) * 4 / s)], 255)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), f) if f else m
def diffuse(img, dom, known, n=6000):
    """плавно продолжить цвет листа внутрь дыры, не беря соседние вещи"""
    k = 3; H, W = [int(np.ceil(v / k)) for v in dom.shape]
    pad = lambda q: np.pad(q, [(0, H * k - q.shape[0]), (0, W * k - q.shape[1])] + [(0, 0)] * (q.ndim - 2))
    kn = pad(known.astype(np.float32)).reshape(H, k, W, k).sum((1, 3)); dm = pad(dom.astype(np.float32)).reshape(H, k, W, k).mean((1, 3)) > .5
    v = (pad(img * known[..., None])).reshape(H, k, W, k, 3).sum((1, 3)) / np.maximum(kn, 1)[..., None]
    kn = kn > 4; dm |= kn; u = np.where(kn[..., None], v, v[kn].mean(0)); d = dm.astype(np.float32)[..., None]
    for _ in range(n):
        q = np.pad(u * d, ((1, 1), (1, 1), (0, 0))); c = np.pad(d, ((1, 1), (1, 1), (0, 0)))
        av = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / np.maximum(c[:-2, 1:-1] + c[2:, 1:-1] + c[1:-1, :-2] + c[1:-1, 2:], 1)
        u = np.where(kn[..., None], v, av)
    return cv2.resize(u.astype(np.float32), (W * k, H * k), interpolation=cv2.INTER_CUBIC)[:dom.shape[0], :dom.shape[1]]
if __name__ == "__main__":
    mode, src, out = sys.argv[1:4]
    P = {"09": dict(back=[(225, 236), (1122, 236), (1122, 307), (1004, 312), (986, 346), (962, 377), (560, 385), (225, 390)], rearface=[(95, 192), (470, 190), (500, 234), (850, 234), (880, 186), (1225, 186), (1255, 235), (1255, 420), (150, 420), (95, 420)],
            face=[(212, 690), (245, 630), (604, 620), (640, 572), (1400, 556), (1440, 610), (1440, 1325), (212, 1372)],
            hole=[[(376, 627), (612, 617), (650, 597), (1306, 597), (1306, 742), (376, 762)], [(366, 640), (446, 640), (446, 1450), (366, 1454)], [(1216, 600), (1306, 600), (1306, 1399), (1216, 1404)]],
            bar=(600, 760), sh=(520, 490), xl=(400, 1262), dx=6, shade=34, grain=1.6),
         "08": dict(back=[(26, 176), (382, 176), (396, 222), (396, 264), (290, 268), (72, 289), (52, 332), (26, 332)], rearface=[(30, 128), (84, 128), (100, 156), (210, 152), (230, 130), (386, 132), (404, 168), (404, 300), (30, 400)],
            face=[(180, 470), (200, 440), (326, 426), (342, 388), (622, 372), (636, 392), (646, 868), (180, 940)],
            hole=[[(244, 437), (330, 428), (350, 400), (616, 396), (616, 500), (244, 520)], [(232, 440), (296, 440), (296, 972), (232, 984)], [(560, 400), (616, 400), (616, 908), (560, 920)]],
            bar=(396, 520), sh=(330, 296), xl=(265, 590), dx=3, shade=22, grain=1.3)}[mode]
    (ox, oy), s, w, h = GEO[mode]; w //= s; h //= s; p = lambda q, f: poly(q, f, w, h, s)
    I = cv2.imread(src).astype(np.float32); r = I[oy:oy + h, ox:ox + w].copy()
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); rng = np.random.default_rng(3)
    grain = nd.gaussian_filter(rng.standard_normal((h, w)), .7); grain = (grain / grain.std() * P["grain"])[..., None]
    g = p(GROUP[mode], 0) > .5
    # 1. средние дуги
    b = p(P["back"], 0) > .02; dom = (p(P["rearface"], 0) > .98) & ~nd.binary_dilation(g, iterations=2) | b
    fill = diffuse(r, dom, dom & ~nd.binary_dilation(b, iterations=2)) + grain
    m = cv2.GaussianBlur((nd.binary_dilation(b, iterations=2) & ~g).astype(np.float32), (0, 0), .6)[..., None]
    r = r * (1 - m) + fill * m
    d = nd.distance_transform_edt(~g) * s; rm = (p(REAR[mode], .5) * (1 - p(GROUP[mode], .5)))
    r *= (1 - .46 * np.exp(-d / P["shade"]) * rm)[..., None]             # тень в пустом месте
    L = r.mean(-1); near = nd.binary_dilation(p(P["back"], 0) > .02, iterations=8) & nd.binary_dilation(g, iterations=4)
    core = near & (L < nd.maximum_filter(L, 15) * .62)                       # остатки проволоки у края
    q = cv2.GaussianBlur(nd.binary_dilation(core, iterations=1).astype(np.float32), (0, 0), .7)[..., None]
    r = r * (1 - q) + np.stack([nd.percentile_filter(r[..., i], 75, 11) for i in range(3)], -1) * q
    # 2. передняя дуга
    hole = np.max([p(q, 0) for q in P["hole"]], 0) > .5; face = p(P["face"], 0) > .98
    fit = diffuse(r, face | hole, face & ~nd.binary_dilation(hole, iterations=2)) + grain
    hm = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.2)[..., None]
    clean = r * (1 - hm) + fit * hm
    ratio = np.where(hole[..., None], np.clip(r / np.maximum(clean, 1), 0, 1.03), 1).astype(np.float32)
    lum = cv2.GaussianBlur(ratio.mean(-1), (0, 0), 2.5); ratio = 1 - (1 - ratio) * np.clip((1 - lum - .012) / .05, 0, 1)[..., None]                         # только проволока и её тень
    sh = np.interp(np.arange(w), [v / s for v in P["xl"]], [v / s for v in P["sh"]]).astype(np.float32)[None].repeat(h, 0)
    moved = np.stack([cv2.remap(ratio[..., i], X - P["dx"] / s, Y - sh, cv2.INTER_LINEAR, borderValue=1) for i in range(3)], -1)
    cut = P["bar"][1] / s + sh; f = np.clip((Y - cut) / (44 / s) + 1, 0, 1)[..., None]
    new = moved * (1 - f) + ratio * f
    z = cv2.GaussianBlur((nd.binary_dilation(hole, iterations=2) | (new.min(-1) < .995)).astype(np.float32), (0, 0), .8)[..., None]
    keep = np.clip((Y - (P["hole"][1][2][1] / s + (X - P["hole"][1][2][0] / s) * (P["hole"][2][3][1] - P["hole"][1][2][1]) / (P["hole"][2][3][0] - P["hole"][1][2][0]) - 6)) / 5, 0, 1)[..., None]
    z *= 1 - keep                                                          # у полки — прежнее основание
    r = r * (1 - z) + clean * new * z
    I[oy:oy + h, ox:ox + w] = r
    cv2.imwrite(out, I.clip(0, 255).round().astype(np.uint8))
