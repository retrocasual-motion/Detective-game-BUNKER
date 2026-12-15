"""Рукописные листы 26-1, 27, 38, 44: принятый вид → лёгкий износ бумаги (ART-157) и вещь для стола.

  python -X utf8 sheets_hand_final.py <media>/probes/doc_aging [26-1 27 38 38c 44]
  26-1 сначала: nb3_hybrid.py (recipes/26-1.json) → 26-1/r26_base.png, punch_holes.py --seed 2 → 26-1/r26_punch.png

Буквы не перерисовываются: меняется только яркость и тон бумаги (множителем), фон фото снят в прозрачность.
Пишет <№>/final/<имя>.png (RGBA), _height (16 бит), _normal, _lit (просмотр), _on_desk.jpg.
"""
import json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from assemble import normal_map  # noqa: E402
D = sys.argv[1]
LIGHT = np.float32([-.55, -.55, .63]); LIGHT /= np.linalg.norm(LIGHT)
FRAMES = {'1': 'paper_worn/nb3_W30-1.jpg', '2': 'paper_worn/nb3_W30-2.jpg', '3': 'paper_worn/nb3_W30-3.jpg',
          '4': 'paper_worn/nb3_W30-4.jpg', '5': '23/nb3_W23-3.jpg'}
blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
E = lambda r: np.ones((2 * r + 1, 2 * r + 1), np.uint8)
# a, b — кадры износа с поворотом (n/r/h/v) и силой; tone — тон бумаги BGR (None — свой); relief; s — что снято
CFG = {
 '26-1': dict(src='26-1/r26_punch.png', out='26-1/final/r26-1', a=('3r', .75), b=('5h', .35), tone=(.885, .915, .925), rel=6.0),
 '27': dict(src='27/sheet27_v1.png', out='27/final/r27', a=('1v', .60), b=('4n', .30), tone=None, rel=1.8),
 '44': dict(src='44/note44_v1.png', out='44/final/r44-1', a=('5v', .55), b=('2h', .30), tone=(.885, .915, .925), rel=1.8),
 '38': dict(src='38/sheet38_v3_p1.png', out='38/final/r38_open', a=('2n', .40), b=('4r', .25), tone=None, rel=1.4),
 '38c': dict(src='38/sheet38_v2_cover.png', out='38/final/r38_cover', a=None, b=None, tone=None, rel=1.4)}

# 26-1: за правым и нижним краем на кадре NB3 видна подложка сканера — край листа снят по точкам (y, отступ от x = 1548)
R26 = ((0, 32.0), (10, 33), (60, 34.5), (180, 35.5), (260, 35), (310, 33), (600, 32.5), (650, 35), (900, 35), (1000, 34), (1060, 31.5),
       (1120, 29), (1190, 29.5), (1250, 32), (1310, 34.5), (1480, 35), (1600, 35), (1730, 36), (1820, 35), (1910, 33), (1930, 31.5),
       (2040, 31.5), (2100, 33), (2180, 34))
E26 = np.float32([(0, 0)] + [(1547 + v, y) for y, v in R26] + [(1559, 2205), (1534, 2235), (1346, 2237), (1258, 2238), (800, 2239), (6, 2240), (0, 2200)])
# 38: нижняя кромка обложки в тени — по точкам
B38 = np.int32([(140, 1500), (137, 1545), (160, 1568), (200, 1575), (325, 1577), (1075, 1585), (1208, 1588), (1218, 1573), (1290, 1580), (1440, 1580),
                (2180, 1576), (2325, 1575), (2355, 1562), (2360, 1500)])


def worn(code, W, H):
    """кадр NB3 чистого потёртого листа → W×H, яркость / медиана (как в wear_add.py)"""
    raw = cv2.imread(os.path.join(D, FRAMES[code[0]])).astype(np.float32) / 255
    m = (blur(raw.min(2), 1.5) > .68).astype(np.uint8)
    _, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(np.float32)
    q = np.float32([c[np.argmin(c @ v)] for v in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    T = cv2.getPerspectiveTransform(q, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
    g = cv2.warpPerspective(cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY), T, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    core = cv2.warpPerspective(m, T, (W, H), flags=cv2.INTER_NEAREST); core[:9] = core[-9:] = 0; core[:, :9] = core[:, -9:] = 0
    core = cv2.erode(core, E(4))
    if code[0] == '3':                                  # приметная серповидная вмятина — убрать
        y, x = int(.49 * H), int(.68 * W); yy, xx = np.ogrid[:H, :W]
        hole = blur((np.hypot(yy - y, xx - x) < 62 * W / 1588).astype(np.float32), 12)
        g = g * (1 - hole) + (blur(g, 60) + np.roll(g - blur(g, 14), 190, 0)) * hole
    _, lb = cv2.distanceTransformWithLabels(1 - core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    cy, cx = np.nonzero(core); near = np.zeros(lb.max() + 1, np.int64); near[lb[cy, cx]] = cy * W + cx
    g = np.maximum(g.ravel()[near[lb]], .05); g /= np.median(g)
    return {'n': g, 'r': g[::-1, ::-1], 'h': g[:, ::-1], 'v': g[::-1]}[code[1]]


def cut(n, im):
    """фото на сером → маска вещи 0/1 (у 44 отверстия пружины остаются дырами)"""
    f = im.astype(np.float32); lum = f.mean(2); sat = f.max(2) - f.min(2)
    m = (lum > (105 if n == '44' else 135)).astype(np.uint8)
    if n.startswith('38'): m = ((blur(lum, 1) > 125) | (blur(sat, 1.5) > 16)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, E(9))
    if n == '27': m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, E(5))      # линии шапки до края не режут лист
    _, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    full = np.zeros_like(m); cv2.drawContours(full, cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, 1, -1)
    if n == '38': cv2.fillPoly(full, [B38], 1); full[1590:] = 0
    if n == '44':
        k, lab, st, _ = cv2.connectedComponentsWithStats(((full > 0) & (lum < 105)).astype(np.uint8))
        for i in range(1, k):
            if st[i, 4] > 700 and st[i, 0] + st[i, 2] < 200: full[lab == i] = 0
    return cv2.morphologyEx(full, cv2.MORPH_OPEN, E(1 if n == '44' else 3))


def run(n):
    c = CFG[n]; im = cv2.imread(os.path.join(D, c['src']), cv2.IMREAD_UNCHANGED); H, W = im.shape[:2]
    old = im[..., :3].astype(np.float32) / 255
    if im.shape[2] == 4:
        al = im[..., 3].astype(np.float32) / 255; hard = (al > .5).astype(np.uint8)
        if n == '26-1':
            e = cv2.fillPoly(np.zeros((H * 4, W * 4), np.uint8), [np.int32(E26 * 4)], 255)
            e = blur(cv2.resize(e, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, .7); al = al * e; hard = (al > .5).astype(np.uint8)
    else:
        hard = cut(n, im[..., :3]); al = np.clip((blur(hard.astype(np.float32), 1.2) - .42) / .46, 0, 1)
        core = cv2.erode(hard, E(2)); k = blur(core.astype(np.float32), 3)      # цвет каймы — от вещи, не от фона
        old = np.where(core[..., None] > 0, old, np.where(k[..., None] > .02, blur(old * core[..., None], 3) / np.maximum(k, 1e-3)[..., None], old))
    ys, xs = np.nonzero(hard); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    g = np.ones((H, W), np.float32)
    if c['a']:
        w, h = x1 - x0, y1 - y0
        g[y0:y1, x0:x1] = worn(c['a'][0], w, h) ** c['a'][1] * worn(c['b'][0], w, h) ** c['b'][1]
    if n == '38':                                       # тетрадь: износ только на страницах, не на обложке и корешке
        pg = cv2.erode(cv2.morphologyEx((old.min(2) > .55).astype(np.uint8), cv2.MORPH_CLOSE, E(14)), E(10))
        g = 1 + (g - 1) * blur(pg.astype(np.float32), 9)
    lo = blur(g, 30 * (x1 - x0) / 1588); wear = np.clip(g / lo * lo ** .62, .6, 1.06)
    new = old * wear[..., None]
    gray = cv2.cvtColor(old, cv2.COLOR_BGR2GRAY)
    paper = (cv2.erode(hard, E(6)) > 0) & (gray > blur(gray, 25) * .93)
    if c['tone']:
        if n == '44':                                   # низ листа на фото голубой, верх тёплый: общий тон ровный
            p = paper.astype(np.float32); s = 160; loc = np.dstack([blur(new[..., i] * p, s) / np.maximum(blur(p, s), .02) for i in range(3)])
            new = new * (loc.mean(2, keepdims=True) / np.maximum(loc, .1))
        med = np.array([np.median(new[..., i][paper]) for i in range(3)], np.float32); new = new * (np.float32(c['tone']) / med)
    # рельеф: у гибрида — свой + заломы; у фото — волна и складки бумаги (как лист 37)
    mid = np.clip((blur(g, 1.2) - blur(g, 9)) / .05, -1.5, 1.5) * .028 + np.clip(blur(lo, 8) - 1, -.1, .1) * .22
    hp = os.path.join(D, c['src'][:-4] + '_height.png')
    if os.path.exists(hp): h2 = cv2.imread(hp, cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535 + mid
    else:
        ins = hard.astype(np.float32); ink = np.where(paper | (hard == 0), gray, 0); wt = (paper & (hard > 0)).astype(np.float32)
        loc = lambda x, s: blur(x * wt, s) / np.maximum(blur(wt, s), 1e-3)
        hn = loc(ink, 9) - loc(ink, 80); q = np.percentile(np.abs(hn[cv2.erode(hard, E(20)) > 0]), 99.7)
        hn = np.clip(hn / max(q, 1e-3), -1, 1) * .9 * blur(cv2.erode(hard, E(4)).astype(np.float32), 4)
        h2 = np.clip(.5 + (hn + mid * ins * 2) * .5, 0, 1)
    nrm = normal_map(h2 if os.path.exists(hp) else (h2 - .5) * 2, c['rel']); lit = np.clip(nrm @ LIGHT, 0, 1) / LIGHT[2]
    P = 0 if im.shape[2] == 4 else 12
    sl = (slice(max(y0 - P, 0), y1 + P), slice(max(x0 - P, 0), x1 + P)); o = os.path.join(D, c['out']); os.makedirs(os.path.dirname(o), exist_ok=True)
    cv2.imwrite(o + '.png', np.dstack([u8(new), u8(al)])[sl]); cv2.imwrite(o + '_lit.png', np.dstack([u8(new * lit[..., None]), u8(al)])[sl])
    cv2.imwrite(o + '_height.png', (np.clip(h2, 0, 1) * 65535).astype(np.uint16)[sl]); cv2.imwrite(o + '_normal.png', u8(nrm[..., ::-1] * .5 + .5)[sl])
    k = al[..., None]; cv2.imwrite(o + '_on_desk.jpg', u8(new * k + np.float32([40, 47, 58]) / 255 * (1 - k))[sl], [cv2.IMWRITE_JPEG_QUALITY, 93])
    rel = lambda x: x / np.maximum(blur(x, 25), .05); ng = cv2.cvtColor(np.clip(new, 0, 1), cv2.COLOR_BGR2GRAY)
    ok = cv2.erode(hard, E(20)) > 0; i0, i1 = rel(gray) < .72, rel(ng) < .72; dl = lambda x: cv2.dilate(x.astype(np.uint8), E(1)) > 0
    r = dict(sheet=n, size=[int(sl[1].stop - sl[1].start), int(sl[0].stop - sl[0].start)], paper_before=round(float(np.median(gray[paper]) * 255)),
             paper_after=round(float(np.median(ng[paper]) * 255)), spread=[round(float(gray[paper].std() * 255), 1), round(float(ng[paper].std() * 255), 1)],
             ink_extra=int((i1 & ~dl(i0) & ok).sum()), ink_lost=int((i0 & ~dl(i1) & ok).sum()), lamp_std=round(float(lit[ok].std()), 3), **{k: c[k] for k in ('src', 'a', 'b', 'tone', 'rel')})
    json.dump(r, open(o + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps(r, ensure_ascii=False))


if __name__ == '__main__':
    for n in sys.argv[2:] or CFG: run(n)
