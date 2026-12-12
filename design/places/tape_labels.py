"""Подписи от руки на полосках пластыря (щит ключей медкабинета) — наложение, не генерация.
python tape_labels.py SRC OUT   (полоски ищет сам в области щита; тексты — файл игрока 39, фото 5)
v2 (09.12): «рука» — каждая буква со своим сдвигом, наклоном, размером и нажимом; строка чуть гуляет; чернила темнее,
чётко — при увеличении читается."""
import sys, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd

LABELS = ["1 — медкабинет", "2 — шкаф мед.", "3 — кабинет\nрук. (авар.)",
          "4 — склад мед.", "5 — душевая", "6 — запасной"]
FONT = "C:/Windows/Fonts/segoepr.ttf"          # Segoe Print: рукописный, кириллица читается
INK = np.array([22, 30, 92], float)             # синяя шариковая ручка
BOX = (95, 440, 310, 620)                       # область щита в кадре 39-1, координаты для ширины 2000

def hand_line(text, fs, rnd):
    """Строка «от руки» в большом масштабе: L-маска чернил. Буква рисуется от базовой линии (anchor ls) на холсте
    с запасом — выносные элементы (б, д, р, у) не обрезаются."""
    W = int(fs * 0.8 * len(text) + fs * 3); H = int(fs * 3)
    c = np.zeros((H, W)); x = fs * 0.6; base = fs * 1.9; drift = rnd.uniform(-0.03, 0.03)
    for ch in text:
        if ch == " ":
            x += fs * rnd.uniform(0.26, 0.34); continue
        s = rnd.uniform(0.93, 1.07)
        gf = ImageFont.truetype(FONT, int(fs * s))
        G = int(fs * 2.6)
        g = Image.new("L", (G, G), 0)
        ImageDraw.Draw(g).text((G * 0.25, G * 0.7), ch, font=gf, fill=255, anchor="ls")
        g = g.rotate(rnd.uniform(-6, 6), resample=Image.BICUBIC, center=(G * 0.3, G * 0.65))
        if rnd.random() < 0.5: g = g.filter(ImageFilter.MaxFilter(3))      # нажим: толще штрих
        ga = np.asarray(g).astype(float) * rnd.uniform(0.8, 1.0)             # нажим: плотность
        adv = gf.getlength(ch)
        oy = int(base + rnd.uniform(-0.05, 0.05) * fs + drift * x - G * 0.7); ox = int(x - G * 0.25)
        ys, xs = max(0, oy), max(0, ox)
        ye, xe = min(H, oy + G), min(W, ox + G)
        c[ys:ye, xs:xe] = np.maximum(c[ys:ye, xs:xe], ga[ys - oy:ye - oy, xs - ox:xe - ox])
        x += adv * rnd.uniform(0.97, 1.06)
    img = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
    bb = img.getbbox()
    return img.crop(bb) if bb else img

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB"); a = np.asarray(im).astype(float)
K = im.size[0] / 2000
x0, y0, x1, y1 = (int(v * K) for v in BOX)
r = a[y0:y1, x0:x1]; L = r.mean(2); sat = r.max(2) - r.min(2)
m = nd.binary_opening((L > np.median(L) + 18) & (sat < 30), iterations=max(1, int(K)))
lab, n = nd.label(m)
tapes = []
for i, s in enumerate(nd.find_objects(lab)):
    mk = lab[s] == i + 1
    if mk.sum() < 120 * K * K: continue
    cols = [c for c in range(mk.shape[1]) if mk[:, c].any()]
    tops = [np.argmax(mk[:, c]) for c in cols]
    slope = np.polyfit(cols, tops, 1)[0]
    tapes.append((s[1].start + x0, s[0].start + y0, s[1].stop + x0, s[0].stop + y0, slope, mk))
assert len(tapes) == 6, len(tapes)
tapes.sort(key=lambda t: (t[1] > 540 * K, t[0]))     # верхний ряд 1-2-3, нижний 4-5-6

rnd = random.Random(39)
ink = np.zeros(a.shape[:2])
for (tx0, ty0, tx1, ty1, slope, mk), text in zip(tapes, LABELS):
    w, h = tx1 - tx0, ty1 - ty0
    lines = [hand_line(t, 160, rnd) for t in text.split("\n")]
    gap = 12
    LW = max(l.size[0] for l in lines); LH = sum(l.size[1] for l in lines) + gap * (len(lines) - 1)
    blk = Image.new("L", (LW, LH), 0); y = 0
    for l in lines:
        blk.paste(l, (int((LW - l.size[0]) * rnd.uniform(0.0, 0.25)), y)); y += l.size[1] + gap
    k = min(w * 0.8 / LW, h * (0.6 if len(lines) == 1 else 0.8) / LH)
    blk = blk.resize((max(1, int(LW * k)), max(1, int(LH * k))), Image.LANCZOS)
    c = Image.new("L", (w, h), 0)
    c.paste(blk, (int((w - blk.size[0]) / 2 + rnd.uniform(-0.02, 0.02) * w), int((h - blk.size[1]) / 2)))
    c = c.rotate(-np.degrees(np.arctan(slope)) + rnd.uniform(-1.5, 1.5), resample=Image.BICUBIC, center=(w / 2, h / 2))
    c = c.filter(ImageFilter.GaussianBlur(0.35 * K))
    t = np.asarray(c).astype(float) / 255
    t = np.clip(t * 1.25, 0, 1) * 0.92
    t *= nd.binary_erosion(mk, iterations=max(1, int(K)))       # только по пластырю
    ink[ty0:ty1, tx0:tx1] = np.maximum(ink[ty0:ty1, tx0:tx1], t)

shade = a.mean(2, keepdims=True) / 210                            # чернила в свете пластыря
res = a * (1 - ink[..., None]) + (INK * shade) * ink[..., None]
Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out)
print("ok", out)
