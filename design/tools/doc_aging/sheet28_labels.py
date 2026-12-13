"""Наклейки коробки с бумагами (вместо файла 28, решение автора 13.12): одна на коробку, девять на конверты.
Бланк — принятый ярлык бюро Ф. ВД-1 (короб вещдоков, EBF-6b); почерк — вырезки sheet28_hand.py, подпись Коннора C1-4.
python -X utf8 sheet28_labels.py <media>   → probes/doc_aging/28/final/box_label.png, env_01…09.png (RGBA, 120 точек/см)
"""
import sys, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
M = sys.argv[1]; A = f'{M}/probes/doc_aging'; OUT = f'{A}/28/final'; os.makedirs(OUT, exist_ok=True)
PX = 120; c = lambda v: int(round(v * PX))
BLUE, INK, GREY = (28, 52, 110), (38, 36, 34), (96, 92, 88)
SRC = Image.open(f'{M}/probes/3d/evidencebox/gen/EBF-6b.jpg').convert('RGB')      # чистая наклейка на сером
BOX = (200, 180, 2520, 1350)                                                     # бумага без скруглённых углов


def font(h, name='Condensed'):
    f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', c(h)); f.set_variation_by_name(name); return f


def blank(w, h, tone=0.0):
    """Бумага нужного размера; tone — насколько снять желтизну (наклейки конвертов свежее на вид)."""
    im = SRC.crop(BOX).resize((c(w), c(h)), Image.LANCZOS); a = np.asarray(im).astype(np.float32)
    a = a * (1 - tone) + np.array([243, 240, 230]) * tone
    m = Image.new('L', (im.width * 2, im.height * 2), 0); ImageDraw.Draw(m).rounded_rectangle((2, 2, m.width - 3, m.height - 3), c(.22) * 2, fill=255)
    return Image.fromarray(a.astype(np.uint8)), m.resize(im.size, Image.LANCZOS)


def hand(im, k, x, base, h_m=0.43, p=None, cm_w=None):
    """Вырезка рукой: x и базовая линия в см. Масштаб общий — одна высота букв на всех строках."""
    small = k in ('raw', 'note1', 'pierce') or k[0] == 't' and k[1:] in '345678'
    s = Image.open(p or f'{A}/28/hand/{k}.png'); f = (0.0655 if small else 0.094) / 37.8 * PX * h_m / .43
    if cm_w: f = cm_w * PX / s.width
    pr = np.convolve(np.asarray(s)[..., 3].sum(1) / 255., np.ones(7) / 7, 'same'); n = len(pr); lo = int(n * .35)
    b = lo + int(np.argmax(pr[lo:-12] - pr[lo + 12:]) + 6)
    if k[0] in 'mn' and k[1:].isdigit(): b = n - 10
    s = s.resize((round(s.width * f), round(s.height * f)), Image.LANCZOS)
    ink = Image.new('RGB', s.size, (27, 27, 34)); im.paste(ink, (c(x), round(c(base) - b * f)), s.getchannel('A').point(lambda v: int(v * .93)))
    return x + s.width / PX


def save(im, m, name): im.putalpha(m); im.save(f'{OUT}/{name}.png')


# — наклейка коробки, 17 × 8,6 см
im, m = blank(17, 8.6); d = ImageDraw.Draw(im); x = .6
mk = Image.open(f'{M}/assets/13_brands/bureau/bureau_blackwood_mark.png').convert('RGBA'); mk = mk.resize((round(mk.width * c(1.5) / mk.height), c(1.5)), Image.LANCZOS)
im.paste(mk, (c(x), c(.45)), mk); tx = c(x) + mk.width + c(.35)
d.text((tx, c(.5)), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=font(.48, 'SemiBold Condensed'), fill=BLUE)
d.text((tx, c(1.13)), 'ВЕЩЕСТВЕННЫЕ ДОКАЗАТЕЛЬСТВА', font=font(.82, 'Bold Condensed'), fill=INK)
d.line((c(x), c(2.4), c(17 - x), c(2.4)), fill=BLUE, width=c(.05)); y = 2.72
for k, v in (('Дело №', '09-1128'), ('Содержимое:', 'Бумаги объекта VL-31 · 9 пачек'), ('Дата изъятия:', '28–29.10.2009'), ('Отметка:', None), ('Изъял:', None)):
    d.text((c(x), c(y)), k, font=font(.46), fill=GREY); kx = x + (d.textlength(k + '  ', font=font(.46))) / PX
    if v: d.text((c(kx), c(y - .1)), v, font=font(.62, 'SemiBold Condensed'), fill=INK)
    ln = y + .82; d.line((c(x), c(ln), c(17 - x), c(ln)), fill=(150, 146, 136), width=2)
    if k == 'Отметка:': hand(im, 'raw', 3.0, ln - .1, .62)
    if k == 'Изъял:': hand(im, 'sig', 3.0, ln - .2, p=f'{A}/signatures/connor_sig_C1-4.png', cm_w=3.0)
    y += 1.04
save(im, m, 'box_label')

# — наклейки конвертов, 12 × 3,4 см: пачка, помещение, листов; у П-01 — приписка
for i in range(1, 10):
    im, m = blank(12, 3.4, .55); d = ImageDraw.Draw(im)
    d.text((c(.4), c(.2)), 'Окружное бюро расследований', font=font(.3, 'SemiBold Condensed'), fill=BLUE)
    t = 'Дело № 09-1128'; d.text((c(11.6) - d.textlength(t, font=font(.3)), c(.2)), t, font=font(.3), fill=BLUE)
    d.line((c(.4), c(.66), c(11.6), c(.66)), fill=BLUE, width=c(.035))
    for t, q in (('ПАЧКА', .4), ('ПОМЕЩЕНИЕ', 2.05), ('ЛИСТОВ', 9.95)): d.text((c(q), c(.78)), t, font=font(.22), fill=BLUE)
    for q in (1.9, 9.8): d.line((c(q), c(.66), c(q), c(1.98)), fill=(150, 158, 186), width=2)
    d.line((c(.4), c(1.98), c(11.6), c(1.98)), fill=(150, 158, 186), width=2)
    hand(im, f'm{i}', .45, 1.86); hand(im, f't{i}', 2.1, 1.86); hand(im, f'n{i}', 10.0, 1.86)
    if i == 1: e = hand(im, 'note1', 2.1, 2.9, .36); hand(im, 'pierce', e + .15, 2.9, .36)
    save(im, m, f'env_0{i}')
