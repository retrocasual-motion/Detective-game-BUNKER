"""Коды дел на наклейках корешков (кабинет руководителя, 24-08) — наложение после апскейла, не генерация.
python spine_codes.py SRC OUT [x0,y0,x1,y1]   (наклейки ищет сам в области средней полки; коды — опись 25 п. 2;
 область — в пикселях при ширине 2336; по умолчанию — полка 24-08, для 24-09 — 490,720,1240,975)
Печатный код сверху наклейки + тонкая линия под ним; наклон по верхнему краю наклейки."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd

CODES = ["A-11", "A-17", "A-23", "A-29", "A-31"]
FONT = "C:/Windows/Fonts/arialbd.ttf"
INK = np.array([24, 24, 30], float)
REG = (205, 700, 345, 820)                     # средняя полка, координаты для ширины 2336

src, out = sys.argv[1], sys.argv[2]
if len(sys.argv) > 3: REG = tuple(int(v) for v in sys.argv[3].split(','))
im = Image.open(src).convert("RGB"); a = np.asarray(im).astype(float)
K = im.size[0] / 2336
x0, y0, x1, y1 = (int(v * K) for v in REG)
r = a[y0:y1, x0:x1]; L = r.mean(2); sat = r.max(2) - r.min(2)
m = nd.binary_fill_holes(nd.binary_closing((L > 100) & (sat < 45), iterations=2))
m = nd.binary_opening(m, iterations=2)
lab, n = nd.label(m); labels = []
for i, s in enumerate(nd.find_objects(lab)):
    mk = lab[s] == i + 1
    if mk.sum() < 150 * K * K: continue
    cols = [c for c in range(mk.shape[1]) if mk[:, c].any()]
    tops = [np.argmax(mk[:, c]) for c in cols]
    rows = [y for y in range(mk.shape[0]) if mk[y].any()]
    rows = rows[int(len(rows) * .1):int(len(rows) * .9)]
    lefts = [np.argmax(mk[y]) for y in rows]; rights = [mk.shape[1] - np.argmax(mk[y][::-1]) for y in rows]
    tilt = (np.polyfit(rows, lefts, 1)[0] + np.polyfit(rows, rights, 1)[0]) / 2   # dx/dy оси корешка
    slope = float(np.clip(tilt, -0.06, 0.06))
    labels.append((s[1].start + x0, s[0].start + y0, s[1].stop + x0, s[0].stop + y0, slope, mk))
labels.sort(key=lambda t: t[0])
mt = float(np.mean([l[4] for l in labels]))         # одна перспектива: общий наклон
labels = [l[:4] + (0.5 * l[4] + 0.5 * mt,) + l[5:] for l in labels]
assert len(labels) == 5, [l[:4] for l in labels]

# дочистить наклейки (апскейл рисует на них бледные строки): закрытие + размытие внутри маски
for lx0, ly0, lx1, ly1, slope, mk in labels:
    sub = a[ly0:ly1, lx0:lx1]
    cl = np.stack([nd.grey_closing(sub[..., k], size=(int(5 * K), int(3 * K))) for k in range(3)], -1)
    cl = nd.gaussian_filter(cl, (2.5 * K, 1.2 * K, 0))
    wm = nd.gaussian_filter(nd.binary_erosion(mk, iterations=int(2 * K)).astype(float), K)[..., None]
    a[ly0:ly1, lx0:lx1] = sub * (1 - wm) + cl * wm
FULL_W = int(np.median([l[2] - l[0] for l in labels]))
ink = np.zeros(a.shape[:2])
for (lx0, ly0, lx1, ly1, slope, mk), code in zip(labels, CODES):
    w, h = lx1 - lx0, ly1 - ly0; S = 8
    inner = nd.binary_erosion(mk, iterations=2)
    band = inner[int(h * 0.05):int(h * 0.25)].any(0)              # реальная ширина наклейки на высоте кода
    cs = np.where(band)[0]; cl0, cl1 = (cs[0], cs[-1] + 1) if len(cs) else (0, w)
    iw = cl1 - cl0
    c = Image.new("L", (w * S, h * S), 0); d = ImageDraw.Draw(c)
    fs = 8
    while True:
        f = ImageFont.truetype(FONT, fs + 2); bb = d.textbbox((0, 0), code, font=f)
        if bb[2] - bb[0] > FULL_W * S * 0.70: break          # один размер на всех наклейках
        fs += 2
    f = ImageFont.truetype(FONT, fs); bb = d.textbbox((0, 0), code, font=f)
    ty = h * S * 0.07
    cx = (cl0 + cl1) / 2 * S
    tx = cx - (bb[2] - bb[0]) / 2 - bb[0]
    if iw < FULL_W * 0.75:                               # узкая (закрытая рамой) — код прижат вправо, «A-» уходит за край
        tx = cl1 * S - (bb[2] - bb[0]) - bb[0] - iw * S * 0.06
    d.text((tx, ty - bb[1]), code, font=f, fill=255)
    ly = ty + (bb[3] - bb[1]) + h * S * 0.05                     # линия под кодом
    d.line([(cx - iw * S * 0.36, ly), (cx + iw * S * 0.36, ly)], fill=200, width=max(2, int(S * 0.9)))
    c = c.rotate(np.degrees(np.arctan(slope)), resample=Image.BICUBIC, center=(w * S / 2, ty + (bb[3] - bb[1]) / 2))
    t = np.asarray(c.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.35 * K))).astype(float) / 255
    t *= nd.binary_erosion(mk, iterations=1)
    ink[ly0:ly1, lx0:lx1] = np.maximum(ink[ly0:ly1, lx0:lx1], t * 0.92)

shade = a.mean(2, keepdims=True) / 215
res = a * (1 - ink[..., None]) + (INK * shade) * ink[..., None]
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out)
print("ok", out, [l[:4] for l in labels])
