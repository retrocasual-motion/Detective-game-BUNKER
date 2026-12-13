"""Чёрный текст коробки HealthWay «как на упаковке» (13.12, правка автора): берёт art_*.png из box_art.py,
перепечатывает текст и штрихкод → art2_*.png. Логотип, зелёные надписи, полоса и голограмма прежние.

Два слоя, как на настоящей картонной пачке: типография (мелкий тёмно-серо-зелёный шрифт, подписи полей)
и принтер на линии (партия, код, срок: тонкий моноширинный, серо-чёрные капли, чуть неровно).
usage: DIR"""
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = sys.argv[1].rstrip("/") + "/"
BG = (250, 250, 246); G = (46, 158, 79); DG = (31, 92, 52); TX = (74, 88, 80)
F = lambda n, s: ImageFont.truetype(n, s)
T, TB = "trebuc.ttf", "trebucbd.ttf"
rng = np.random.default_rng(11)


def wrap(d, x, y, t, f, w, lh):
    l = ""
    for q in t.split():
        if d.textlength((l + " " + q).strip(), font=f) > w: d.text((x, y), l, font=f, fill=TX); y += lh; l = q
        else: l = (l + " " + q).strip()
    d.text((x, y), l, font=f, fill=TX)
    return y + lh


def jet(im, x, y, t, size, pitch):
    """Струйная печать: моноширинно, из капель, плотность гуляет, строка чуть прыгает."""
    w, h = im.size; m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); f = F("lucon.ttf", size)
    for c in t:
        d.text((x, y + rng.normal(0, .6)), c, font=f, fill=255); x += pitch
    a = np.asarray(m).astype(np.float32) / 255
    yy, xx = np.mgrid[:h, :w]
    drops = .86 + .14 * np.cos(xx * 2 * np.pi / 4.5) * np.cos(yy * 2 * np.pi / 4.5)
    n = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 5); n /= n.std()
    a = cv2.GaussianBlur(a, (0, 0), .9) * drops * (.92 + .05 * n).clip(.75, 1)
    b = np.asarray(im).astype(np.float32)
    return Image.fromarray((b * (1 - a[..., None]) + np.array([30, 32, 38]) * a[..., None]).clip(0, 255).astype(np.uint8))


def upc(d, x, y, s, mod, h):
    """Настоящий UPC-A: 95 модулей, длинные крайние и средние штрихи, цифры под ним."""
    L = "0001101 0011001 0010011 0111101 0100011 0110001 0101111 0111011 0110111 0001011".split()
    o = [int(c) for c in s]; assert (3 * sum(o[0:11:2]) + sum(o[1:11:2]) + o[11]) % 10 == 0
    b = "101" + "".join(L[i] for i in o[:6]) + "01010" + "".join(L[i].translate({48: 49, 49: 48}) for i in o[6:]) + "101"
    ink = (46, 50, 50); f = F("arial.ttf", 25)
    for i, c in enumerate(b):
        long = i < 10 or i > 84 or 45 <= i < 50
        if c == "1": d.rectangle([x + i * mod, y, x + (i + 1) * mod - 1, y + h + (14 if long else 0)], fill=ink)
    for px, t in ((-18, s[0]), (12, s[1:6]), (52, s[6:11]), (97, s[11])):
        for j, c in enumerate(t): d.text((x + px * mod + j * 6.3 * mod if px > 0 else x + px, y + h + 3), c, font=f, fill=ink)


b = Image.open(D + "art_back.png").convert("RGB"); d = ImageDraw.Draw(b)
d.rectangle([0, 355, 1100, 1185], fill=BG); y = 385
for h, t in (("Состав:", "кальция карбонат, мальтодекстрин, магния цитрат, кислота лимонная, ароматизатор «лимон», витамин D3."),
             ("Применение:", "1 стик в день. Растворить в стакане воды и выпить."),
             ("Хранение:", "в сухом месте, при температуре до 25 °C.")):
    d.text((80, y), h, font=F(TB, 34), fill=DG); y = wrap(d, 80, y + 42, t, F(T, 34), 900, 43) + 24
y = 930
d.line([80, y, 1020, y], fill=G, width=3)
d.text((80, y + 24), "Горячая линия HealthWay · справки по партиям", font=F(T, 34), fill=TX)
d.text((80, y + 72), "1-800-555-0120", font=F(TB, 66), fill=DG)

f = Image.open(D + "art_front.png").convert("RGB"); d = ImageDraw.Draw(f)
d.rectangle([0, 860, 1100, 1185], fill=BG)
d.text((80, 880), "витамин D, кальций, магний", font=F(T, 52), fill=TX)
d.text((80, 1070), "30 стиков", font=F(T, 52), fill=TX)

r = Image.open(D + "art_real.png").convert("RGB"); holo = r.crop((520, 690, 730, 900)); d = ImageDraw.Draw(r)
d.rectangle([0, 300, 800, 1185], fill=BG)
X, Y, S, P, LH = 272, 372, 45, 28, 66
B = Y + 4 + F(T, 36).getmetrics()[0]  # базовая линия прежняя; подписи +15 % (автор, 13.12)
for i, t in ((0, "Партия"), (2, "годен до")): d.text((80, B + i * LH), t, font=F(T, 41.4), fill=TX, anchor="ls")
upc(d, 98, 760, "041800093113", 4, 170)
r.paste(holo.resize((170, 170), 3), (550, 766))
for i, t in enumerate(("0418", "HW-09", "03.2011")): r = jet(r, X + 1.5 * i, Y + i * LH, t, S, P)

k = Image.open(D + "art_fake.png").convert("RGB")
for n, i in (("back", b), ("front", f), ("real", r), ("fake", k)): i.save(f"{D}art2_{n}.png")
s = Image.new("RGB", (1100 * 2 + 800 * 2 + 150, 1460), (90, 90, 90)); x = 30
for i in (f, b, r, k): s.paste(i, (x, 30)); x += i.width + 30
s.resize((s.width // 2, s.height // 2), 3).save(D + "sheet2.png")
