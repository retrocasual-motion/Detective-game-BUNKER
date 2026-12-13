"""Лёгкий износ бумаги на уже готовый лист (ART-157): текст, подписи, отверстия и край не трогаются — меняется только
свет и тон бумаги. Свет берётся из кадров чистых листов NB3 (W30-1…4, W23-3), только яркостью; рельеф заломов — туда же.

  python -X utf8 wear_add.py <media>/probes/doc_aging            все страницы протоколов 30–36 (таблица PAGES)
  python -X utf8 wear_add.py <media>/probes/doc_aging 33_p2 …    только названные

Исходник — <№>/final_v1_clean/ (при первом запуске туда копируется final/), итог — <№>/final/ под теми же именами.
У каждой страницы свой главный лист (сила A) и второй, тише (сила B), оба со своим поворотом: заломы не повторяются.
"""
import os, shutil, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from assemble import normal_map  # noqa: E402
D = sys.argv[1] if __name__ == '__main__' else ''; RELIEF = 6.0   # импорт: D задаёт вызывающий (sheet03_final.py)
TONE = np.float32([.914, .938, .950])      # BGR: полежавшая белая, без желтизны (лист 23 чуть темнее: там другая бумага)
A, B, WAVE = .80, .35, .62
FRAMES = {'1': 'paper_worn/nb3_W30-1.jpg', '2': 'paper_worn/nb3_W30-2.jpg', '3': 'paper_worn/nb3_W30-3.jpg',
          '4': 'paper_worn/nb3_W30-4.jpg', '5': '23/nb3_W23-3.jpg'}
# кадр + поворот: n — как снят, r — на 180°, h — зеркально слева направо, v — сверху вниз
PAGES = {'30_p1': ('1n', '3h'), '30_p2': ('2n', '5r'), '31_p1': ('4n', '2r'), '31_p2': ('3r', '1h'),
         '32_p1': ('5h', '4r'), '32_p2': ('1r', '2v'), '33_p1': ('3n', '5v'), '33_p2': ('4h', '1v'),
         '34_p1': ('2h', '4v'), '34_p2': ('5r', '3v'), '35_p1': ('4r', '1n'), '35_p2': ('3h', '2n'),
         '36_p1': ('1h', '5n'), '36_p2': ('2r', '4n')}
blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
cache = {}


def sheet(k, W, H):
    """кадр NB3 → ровный лист W×H, яркость / медиана; у края продолжен от ближайшей внутренней точки"""
    if k in cache: return cache[k]
    raw = cv2.imread(os.path.join(D, FRAMES[k])).astype(np.float32) / 255
    s = raw.min(2); m = (blur(s, 1.5) > .68).astype(np.uint8)
    _, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    c = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    c = max(c, key=len)[:, 0].astype(np.float32)
    q = np.float32([c[np.argmin(c @ v)] for v in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    T = cv2.getPerspectiveTransform(q, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
    g = cv2.warpPerspective(cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY), T, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    core = cv2.warpPerspective(m, T, (W, H), flags=cv2.INTER_NEAREST); core[:9] = core[-9:] = 0; core[:, :9] = core[:, -9:] = 0
    core = cv2.erode(core, np.ones((9, 9), np.uint8))
    if k == '3':                                        # серповидная вмятина посреди листа — приметная, убрать
        y, x = int(.49 * H), int(.68 * W); yy, xx = np.ogrid[:H, :W]
        hole = blur((np.hypot(yy - y, xx - x) < 62).astype(np.float32), 12)
        base = blur(g, 60); g = g * (1 - hole) + (base + np.roll(g - blur(g, 14), 190, 0)) * hole
    _, lb = cv2.distanceTransformWithLabels(1 - core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    cy, cx = np.nonzero(core); near = np.zeros(lb.max() + 1, np.int64); near[lb[cy, cx]] = cy * W + cx
    g = np.maximum(g.ravel()[near[lb]], .05); cache[k] = g / np.median(g)
    return cache[k]


def turn(x, o): return {'n': x, 'r': x[::-1, ::-1], 'h': x[:, ::-1], 'v': x[::-1]}[o]


def run(pg):
    n, p = pg.split('_'); src, dst = (os.path.join(D, n, x) for x in ('final_v1_clean', 'final'))
    if not os.path.isdir(src): shutil.copytree(dst, src)
    f = lambda d, s='': os.path.join(d, f'tr{n}_{p}{s}.png')
    im = cv2.imread(f(src), cv2.IMREAD_UNCHANGED); H, W = im.shape[:2]; al = im[..., 3:]
    old = im[..., :3].astype(np.float32) / 255
    a, b = (turn(sheet(k[0], W, H), k[1]) for k in PAGES[pg])
    g = a ** A * b ** B; lo = blur(g, 30); wear = g / lo * lo ** WAVE
    # тон: своя белизна листа приводится к общей, чернила — через то же умножение, буквы не меняются
    paper = np.array([np.median(old[..., i][al[..., 0] > 250]) for i in range(3)], np.float32)
    new = old * (TONE / np.maximum(paper, .5)) * np.clip(wear, .6, 1.06)[..., None]
    h = cv2.imread(f(src, '_height'), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
    mid = blur(g, 1.2) - blur(g, 9); h2 = h + np.clip(mid / .05, -1.5, 1.5) * .028 + np.clip(blur(lo, 8) - 1, -.1, .1) * .22
    nrm = normal_map(h2, RELIEF); nrm0 = normal_map(h, RELIEF)
    Lt = np.float32([-.55, -.55, .63]); Lt /= np.linalg.norm(Lt); lit = np.clip(nrm @ Lt, 0, 1) / Lt[2]
    u8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
    ref = cv2.imread(f(src, '_normal'), cv2.IMREAD_UNCHANGED)[..., :3].astype(np.float32)
    err = np.abs(u8(nrm0[..., ::-1] * .5 + .5).astype(np.float32) - ref).mean()
    cv2.imwrite(f(dst), np.dstack([u8(new), al])); cv2.imwrite(f(dst, '_height'), (np.clip(h2, 0, 1) * 65535).astype(np.uint16))
    cv2.imwrite(f(dst, '_normal'), u8(nrm[..., ::-1] * .5 + .5)); cv2.imwrite(f(dst, '_lit'), np.dstack([u8(new * lit[..., None]), al]))
    k = al.astype(np.float32) / 255; desk = u8(new * k + np.float32([40, 47, 58]) / 255 * (1 - k)); cv2.imwrite(f(dst, '_on_desk')[:-4] + '.jpg', desk, [cv2.IMWRITE_JPEG_QUALITY, 93])
    # проверка: чернила те же — порог у старого и нового листа относительно своей бумаги
    rel = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) / np.maximum(blur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), 25), .05)
    i0, i1 = rel(old) < .72, rel(np.clip(new, 0, 1)) < .72; k3 = np.ones((3, 3), np.uint8); ok = al[..., 0] > 250
    ex = int((i1 & ~(cv2.dilate(i0.astype(np.uint8), k3) > 0) & ok).sum()); ls = int((i0 & ~(cv2.dilate(i1.astype(np.uint8), k3) > 0) & ok).sum())
    gg = cv2.cvtColor(u8(new), cv2.COLOR_BGR2GRAY); g0 = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY); pm = ok & ~(cv2.dilate(i0.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)
    print(pg, PAGES[pg], f'тон {np.median(g0[pm]):.0f}→{np.median(gg[pm]):.0f}  разброс {g0[pm].std():.2f}→{gg[pm].std():.2f}  чернила: лишних {ex}, пропало {ls}; нормали базы ±{err:.2f}')


if __name__ == '__main__':
    for pg in sys.argv[2:] or PAGES: run(pg)
