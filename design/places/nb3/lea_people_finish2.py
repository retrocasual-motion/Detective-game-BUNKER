# Страницы блокнота Леи с людьми, второй круг (13.12): каждый в своём месте и занят делом,
# добавлен Адам. Часы Дэна вклеены из LS-04, общий тон бумаги, обрезка краёв → PENDING/40.
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = 'E:/Projects/bunker-media/case_frames/nb3/'
P = 'E:/Projects/bunker-media/case_frames/PENDING/40/'
V = '.preview/nb3/'
rd = lambda n: cv2.imread(D + n + '.jpg')

def dan():
    a = rd('LR-04').astype(np.float32); x, y, w, h = 960, 10, 600, 400
    b = cv2.resize(rd('LS-04'), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); o = a[y:y + h, x:x + w]
    sh, _ = cv2.phaseCorrelate(cv2.cvtColor(o, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)); print('Дэн, сдвиг', sh)
    b = cv2.warpAffine(b, np.float32([[1, 0, -sh[0]], [0, 1, -sh[1]]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
    b *= np.median(o.reshape(-1, 3), 0) / np.median(b.reshape(-1, 3), 0)
    m = np.zeros((h, w), np.float32); m[118:192, 264:352] = 1; m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    a[y:y + h, x:x + w] = o * (1 - m) + b * m
    return a.astype(np.uint8)

J = {'04': (dan, '4'), '05': (lambda: rd('LQ-05'), '5'), '07': (lambda: rd('LR-07'), '7'), '09': (lambda: rd('LR-09'), '9'),
     '11': (lambda: rd('LR-11'), '11'), '13': (lambda: rd('LQ-13'), '13'), 'adam': (lambda: rd('LQ-14'), 'A')}
ref = np.percentile(rd('LT-9').reshape(-1, 3)[::37], 70, axis=0)
f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 64); e = 12
for n, (fn, lab) in J.items():
    a = fn().astype(np.float32); h, w = a.shape[:2]
    a = a[e:h - e, int(e * 1.5):w - int(e * 1.5)]
    a *= ref / np.percentile(a.reshape(-1, 3)[::37], 70, axis=0)
    a = cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (2496, 1664), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(P + f'40-{n}_v2.jpg', a, [1, 96])
    im = Image.fromarray(a[..., ::-1]); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 84, 84), fill='black'); d.text((42, 42), lab, font=f, fill='white', anchor='mm')
    im.save(V + f'M155_40-{n}.jpg', quality=92)
