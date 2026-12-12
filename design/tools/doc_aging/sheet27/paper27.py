"""Опись 27: бумага инженерного блокнота NB3 (PP27-1) — шапка по-русски, без жёлтого клея.

Правило дубляжа: печатные надписи бланка — по-русски (английский мира звучит русским), латиница только у знаков
фирм. Английские подписи граф шапки закрываются бумагой из той же графы (клон соседнего пустого участка, зерно
сохраняется), русские печатаются тем же цветом и кеглем. Жёлтые капли клея у кромки отрыва — цветом бумаги рядом (автор не любит
пятна; клей корешка блокнота сам по себе бесцветный).

python -P -E -X utf8 paper27.py ВХОД.jpg ВЫХОД.png
"""
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# подпись графы: (x0, y0, x1, y1) английской надписи, сдвиг клона по y, русский текст
LABELS = [((295, 246, 398, 268), 30, 'ОБЪЕКТ'), ((925, 246, 984, 268), 30, 'ДАТА'),
          ((1151, 246, 1267, 268), 30, 'ЛИСТ №'), ((1378, 246, 1414, 268), 30, 'ВЫПОЛНИЛ')]


def main(src, dst):
    im = np.asarray(Image.open(src).convert('RGB')).copy()
    g = im.mean(2)
    inks = []
    for (x0, y0, x1, y1), dy, _ in LABELS:
        box = im[y0:y1, x0:x1]
        inks.append(box.reshape(-1, 3)[g[y0:y1, x0:x1].reshape(-1) < np.percentile(g[y0:y1, x0:x1], 6)].mean(0))
        im[y0:y1, x0:x1] = im[y0 + dy:y1 + dy, x0:x1]
    ink = np.mean(inks, 0)
    # клей: жёлтые пиксели у верхней кромки
    hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV)
    m = np.zeros(g.shape, np.uint8)
    band = slice(60, 200)
    yel = (hsv[..., 0] > 12) & (hsv[..., 0] < 35) & (hsv[..., 1] > 70)
    m[band] = yel[band].astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    # цвет бумаги рядом (без клея и без тёмного фона) — нормированным размытием; зерно оставляем: + отклонение
    f = im.astype(np.float32)
    valid = ((m == 0) & (g > 170) & (f[..., 1] - f[..., 2] > 6)).astype(np.float32)   # только сама бумага
    num = cv2.GaussianBlur(f * valid[..., None], (0, 0), 9); den = cv2.GaussianBlur(valid, (0, 0), 9)[..., None]
    fill = num / np.maximum(den, 1e-3)
    below = np.roll(f, -90, axis=0)                                  # зерно — с чистой бумаги ниже
    fill += below - cv2.GaussianBlur(below, (0, 0), 3)
    mm = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 1.5)[..., None]
    im = np.clip(f * (1 - mm) + fill * mm, 0, 255).astype(np.uint8)
    # русские подписи граф
    font = ImageFont.truetype('arial.ttf', 23)
    lay = Image.new('L', (im.shape[1], im.shape[0]), 0)
    d = ImageDraw.Draw(lay)
    for (x0, y0, x1, y1), _, t in LABELS:
        d.text((x0 + 4, y0), t, fill=235, font=font)
    a = np.asarray(lay.filter(ImageFilter.GaussianBlur(0.55)), np.float32)[..., None] / 255
    out = im.astype(np.float32) * (1 - a) + ink * a
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
    print('ink', ink.round(1), 'glue px', int((m > 0).sum()))


if __name__ == '__main__':
    main(*sys.argv[1:3])
