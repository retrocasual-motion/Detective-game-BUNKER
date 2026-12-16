# Страницы блокнота Леи с людьми: 4, 5, 7, 9, 11, 13, 16.
# Правки по месту (шрам Ника из LP-11, сгибы листа Дэна, крючки под рейкой),
# живая линия рамы у Эммы, общий тон бумаги, обрезка краёв, 3:2 → PENDING/40.
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = 'E:/Projects/bunker-media/case_frames/nb3/'
P = 'E:/Projects/bunker-media/case_frames/PENDING/40/'
V = '.preview/nb3/'
rd = lambda n: cv2.imread(D + n + '.jpg')
rng = np.random.default_rng(7)

def clean(a, poly, keep, src):
    """Убрать всё внутри poly, кроме полоски keep: чистая бумага берётся с той же страницы."""
    m = np.zeros(a.shape[:2], np.float32); cv2.fillPoly(m, [np.int32(poly)], 1)
    cv2.polylines(m, [np.int32(keep)], False, 0, 9)
    m = cv2.GaussianBlur(m, (0, 0), 2)[..., None]
    b = np.roll(a, (-src[1], -src[0]), (0, 1)).astype(np.float32)
    c = np.int32(poly).mean(0).astype(int)
    b *= np.percentile(a[c[1] - 60:c[1] + 60, c[0] - 60:c[0] + 60].reshape(-1, 3), 60, axis=0) / np.median(b[c[1] - 60:c[1] + 60, c[0] - 60:c[0] + 60].reshape(-1, 3), axis=0)
    return np.clip(a * (1 - m) + b * m, 0, 255).astype(np.uint8)

def nik():
    a = rd('LN-11').astype(np.float32); x, y, w, h = 1480, 60, 600, 400
    b = cv2.resize(rd('LP-11'), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
    o = a[y:y + h, x:x + w]
    m = np.zeros((h, w), np.float32); m[168:290, 126:272] = 1
    m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]
    sh, _ = cv2.phaseCorrelate(cv2.cvtColor(o, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)); print('Ник, сдвиг', sh)
    b = cv2.warpAffine(b, np.float32([[1, 0, -sh[0]], [0, 1, -sh[1]]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
    b *= np.median(o.reshape(-1, 3), 0) / np.median(b.reshape(-1, 3), 0)
    s = np.zeros((h, w), np.float32); s[172:210, 172:240] = 1            # шрам чуть плотнее
    s = cv2.GaussianBlur(s, (0, 0), 4)[..., None]; pap = np.median(b.reshape(-1, 3), 0)
    b = b * (1 - s) + np.clip(pap - (pap - b) * 1.5, 40, 255) * s
    a[y:y + h, x:x + w] = o * (1 - m) + b * m
    return a.astype(np.uint8)

def dan():
    a = rd('LK-04')
    poly = [(975, 1328), (1034, 1250), (1125, 1266), (1150, 1300), (1178, 1308), (1185, 1325), (1160, 1370), (1132, 1406),
            (1080, 1418), (992, 1440), (885, 1412)]
    return clean(a, poly, [(1135, 1255), (1070, 1355), (990, 1450)], (-600, -600))

def gab():
    a = rd('LK-07')
    b = a.astype(np.float32); x, y, w, h, dx = 703, 1150, 48, 75, -52     # крючок под рейкой: соседняя штриховка
    m = np.zeros(b.shape[:2], np.float32); m[y:y + h, x:x + w] = 1; m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
    return (b * (1 - m) + np.roll(b, -dx, 1) * m).astype(np.uint8)

def emma():
    a = rd('LN-13').astype(np.float32); h, w = a.shape[:2]
    def field(s, k):
        f = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), s); return f * k / f.std()
    m = np.ones((h, w), np.float32); m[440:, 990:1460] = 0; m = cv2.GaussianBlur(m, (0, 0), 25)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    b = cv2.remap(a, X + field(70, 3.2) * m, Y + field(70, 3.2) * m, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    # нажим карандаша гуляет
    pap = cv2.GaussianBlur(cv2.morphologyEx(cv2.GaussianBlur(b, (0, 0), 2), cv2.MORPH_CLOSE, np.ones((41, 41))), (0, 0), 8)
    k = 1 - np.clip(field(45, .28) + .22, 0, .8) * m
    return np.clip(pap - (pap - b) * k[..., None], 0, 255).astype(np.uint8)

J = {'04': (dan, 12), '05': (lambda: rd('LM-05'), 14), '07': (gab, 12), '09': (lambda: rd('LM-09'), 12),
     '11': (nik, 12), '13': (emma, 14), '16': (lambda: rd('LJ-16'), 12)}
ref = np.percentile(rd('LT-9').reshape(-1, 3)[::37], 70, axis=0)
f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 64)
for n, (fn, e) in J.items():
    a = fn().astype(np.float32); h, w = a.shape[:2]
    a = a[e:h - e, int(e * 1.5):w - int(e * 1.5)]
    # ровный тон бумаги: убрать медленный уход к краям, оставить растушёвку
    a *= ref / np.percentile(a.reshape(-1, 3)[::37], 70, axis=0)
    a = cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (2496, 1664), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(P + f'40-{n}_v1.jpg', a, [1, 96])
    im = Image.fromarray(a[..., ::-1]); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 84, 84), fill='black'); d.text((42, 42), str(int(n)), font=f, fill='white', anchor='mm')
    im.save(V + f'M154_40-{n}.jpg', quality=92)
