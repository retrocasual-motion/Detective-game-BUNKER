# disc_maps.py <папка gen> <папка tex> — карты диска «Сервер объекта» из снимков локальной модели (MiniMax H3-Image).
#   disc_top.jpg  — сторона с надписью: снимок диска сверху, приведённый к кадру 120 × 120 мм (центр диска в центре, радиус 60 мм = половина кадра)
#   disc_wear.png — износ: R — царапины, G — отпечатки пальцев, B — пыль (маски «тёмного поля»: светлое на чёрном)
# Запуск из другой папки, пути аргументами: python -P disc_maps.py <gen> <tex>
import sys, json
import numpy as np
from PIL import Image, ImageFilter
G, T = sys.argv[1], sys.argv[2]; N = 2048
TOP, SCR, FPR, DUST = 'top2_s11.png', 'scr_s1.png', 'fpr_s1.png', 'dust_s2.png'
COAT_R = 59.0          # мм: внешний край белого покрытия у настоящего диска (сам диск — 60 мм)
im = Image.open(G + '/' + TOP).convert('RGB'); a = np.asarray(im).astype(np.float32); lum = a.mean(axis=2)
ys, xs = np.nonzero(lum > 200); cx, cy = xs.mean(), ys.mean(); r0 = np.sqrt(len(xs) / np.pi)       # первая оценка: центр тяжести белого
for it in range(3):                      # уточнение: край покрытия по 360 лучам, окружность методом наименьших квадратов
    P = []
    for k in range(360):
        an = k * np.pi / 180; q = r0 * 1.3; run = 0          # идём снаружи к центру, пока не начнётся сплошное белое (надпись не мешает)
        while q > r0 * 0.5 and run < 8:
            q -= 0.5; run = run + 1 if lum[int(np.clip(cy + q * np.sin(an), 0, lum.shape[0] - 1)), int(np.clip(cx + q * np.cos(an), 0, lum.shape[1] - 1))] > 200 else 0
        q += 4.0
        P.append((cx + q * np.cos(an), cy + q * np.sin(an)))
    P = np.array(P); A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]; sol = np.linalg.lstsq(A, (P ** 2).sum(axis=1), rcond=None)[0]
    cx, cy = sol[0], sol[1]; r = float(np.sqrt(sol[2] + cx * cx + cy * cy)); r0 = r
hub = []
for k in range(72):                      # радиус тёмной ступицы: где от центра наружу снимок становится белым
    an = k * np.pi / 36
    for q in range(20, int(r)):
        if lum[int(cy + q * np.sin(an)), int(cx + q * np.cos(an))] > 150: hub.append(q); break
hub_px = float(np.percentile(hub, 90)); mm = r / COAT_R; print('центр', cx, cy, 'радиус покрытия, пикс', r, 'ступица, мм', round(hub_px / mm, 2))
half = 60.0 * mm; box = (cx - half, cy - half, cx + half, cy + half)
top = im.transform((N, N), Image.EXTENT, box, Image.BICUBIC)
t = np.asarray(top).astype(np.float32); white = np.percentile(t[N // 2 + 300:N // 2 + 700, N // 2 - 200:N // 2 + 200].reshape(-1, 3), 60, axis=0)
t = np.clip(t / white * 226.0, 0, 255)   # белое покрытие — около 0,76 в линейном свете, без пересвета
Image.fromarray(t.astype(np.uint8)).save(T + '/disc_top.jpg', quality=93)
def mask(name, black, gain, blur=0):
    m = np.asarray(Image.open(G + '/' + name).convert('L').resize((N, N), Image.LANCZOS)).astype(np.float32)
    m = np.clip((m - black) * gain, 0, 255)
    im = Image.fromarray(m.astype(np.uint8))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
# отпечатки на снимке крупнее настоящих (палец — около 15 × 20 мм): снимок кладётся в кадр уменьшенным до 0,48 и сдвинутым к краю диска
fp = Image.new('L', (N, N), 0); k = int(N * 0.48); fp.paste(mask(FPR, 30, 1.6).resize((k, k), Image.LANCZOS), (700, 820))
wear = Image.merge('RGB', (mask(SCR, 30, 1.8), fp, mask(DUST, 70, 1.6)))
wear.save(T + '/disc_wear.png'); json.dump({'hub_mm': round(hub_px / mm, 2), 'coat_mm': COAT_R, 'top': TOP, 'scr': SCR, 'fpr': FPR, 'dust': DUST}, open(T + '/disc_maps.json', 'w'))
print('ok')
