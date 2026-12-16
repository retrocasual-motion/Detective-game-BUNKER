# Phase 46, этап B: планшет с описью — быстрые болванки вида (не чистовые карты). 22,9 × 31,8 см, 40 точек на см.
# python clip_dummy.py <папка выхода> <файл описи .md>
import sys, os, re, io, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
out, src = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
CM = 40; W, H = int(22.9 * CM), int(31.8 * CM); F = 'C:/Windows/Fonts/'; BLUE = (28, 52, 110); INK = (40, 38, 36)
def bahn(sz, name='Condensed'):
    f = ImageFont.truetype(F + 'bahnschrift.ttf', sz)
    try: f.set_variation_by_name(name)
    except Exception: pass
    return f
rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in io.open(src, encoding='utf-8').read().splitlines() if re.match(r'^\|\s*\d', l)]
def noise(size, sigma, blur=0, seed=1):
    random.seed(seed); n = Image.effect_noise(size, sigma)
    return n.filter(ImageFilter.GaussianBlur(blur)) if blur else n
def tint(col, n, k=1.0): return Image.merge('RGB', [n.point(lambda v, c=c: max(0, min(255, int(c + (v - 128) * k)))) for c in col])
def sheet():
    w, h = int(21.0 * CM), int(29.7 * CM); im = tint((236, 231, 218), noise((w, h), 5, 0.6, 3), 0.5); d = ImageDraw.Draw(im); x0 = int(1.7 * CM); y = int(3.4 * CM)
    d.text((x0, y), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=bahn(15, 'SemiBold Condensed'), fill=BLUE); y += 26
    d.text((x0, y), 'Опись материалов дела № 09-1128', font=bahn(30, 'Bold Condensed'), fill=INK); y += 42
    d.text((x0, y), 'Составлена 06.11.2009. Обновлена 16.11.2009 (передача специалисту).', font=bahn(14), fill=(90, 86, 80)); y += 26
    d.line((x0, y, w - x0, y), fill=BLUE, width=2); y += 8; f = bahn(13); fn = bahn(13, 'SemiBold Condensed'); step = (h - y - int(1.4 * CM)) / len(rows)
    for r in rows:
        d.text((x0, y), r[0], font=fn, fill=BLUE); t = r[1]
        while d.textlength(t, font=f) > int(11.6 * CM): t = t[:-2]
        d.text((x0 + int(1.5 * CM), y), t + ('' if t == r[1] else '…'), font=f, fill=INK); g = r[2] if len(r) > 2 else ''
        while d.textlength(g, font=f) > int(4.2 * CM): g = g[:-2]
        d.text((x0 + int(13.4 * CM), y), g, font=f, fill=(84, 80, 76)); d.line((x0, y + step - 3, w - x0, y + step - 3), fill=(205, 199, 186), width=1); y += step
    return im
def clip(kind):
    cw, ch = int(10.4 * CM), int(2.7 * CM); im = Image.new('RGBA', (cw + 40, ch + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    base = (176, 178, 180) if kind != 'black' else (44, 45, 48)
    g = Image.new('RGB', (cw, ch)); gd = ImageDraw.Draw(g)
    for yy in range(ch):
        t = yy / ch; k = 0.72 + 0.5 * (1 - abs(t - 0.32) * 2.2) if t < 0.75 else 0.6 - (t - 0.75) * 0.8
        gd.line((0, yy, cw, yy), fill=tuple(max(0, min(255, int(c * k))) for c in base))
    g = ImageChops.add(g, tint((0, 0, 0), noise((cw, ch), 9, 0, 5), 0.25)); m = Image.new('L', (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), 10, fill=255)
    d.ellipse((cw // 2 - 12 + 20, 4, cw // 2 + 12 + 20, 34), outline=tuple(int(c * 0.8) for c in base) + (255,), width=6)            # петля для гвоздя
    im.paste(g, (20, 28), m); d = ImageDraw.Draw(im)
    for rx in (0.16, 0.84): cx = 20 + int(cw * rx); d.ellipse((cx - 9, 28 + ch * 0.36 - 9, cx + 9, 28 + ch * 0.36 + 9), fill=tuple(int(c * 0.72) for c in base) + (255,), outline=tuple(int(c * 1.15) if c * 1.15 < 255 else 255 for c in base) + (255,))
    d.rounded_rectangle((20 + int(cw * 0.3), 28 + ch - 9, 20 + int(cw * 0.7), 28 + ch + 4), 6, fill=tuple(int(c * 0.62) for c in base) + (255,))   # губа зажима
    return im
def shadow(layer, off, blur, k):
    a = layer.split()[3].point(lambda v: int(v * k)); s = Image.new('RGBA', layer.size, (0, 0, 0, 0)); s.putalpha(a); s = s.filter(ImageFilter.GaussianBlur(blur)); o = Image.new('RGBA', layer.size, (0, 0, 0, 0)); o.paste(s, off, s); return o
def build(v):
    if v == 1:   board = tint((122, 88, 58), noise((W, H), 16, 0.7, 11), 0.55); rad = 22; ck = 'steel'                       # оргалит, как в игре сейчас
    elif v == 2:                                                                                                           # металл, как на референсе автора
        n = noise((W // 24, H), 22, 0, 12).resize((W, H), Image.BICUBIC); board = tint((168, 171, 173), Image.blend(n, noise((W, H), 12, 0, 13), 0.35), 0.5); rad = 46; ck = 'steel'
    else:        board = tint((27, 45, 92), noise((W, H), 7, 0.5, 14), 0.5); rad = 40; ck = 'steel'                           # пластик цвета бюро
    a = Image.new('L', (W, H), 0); ImageDraw.Draw(a).rounded_rectangle((0, 0, W - 1, H - 1), rad, fill=255); im = board.convert('RGBA'); im.putalpha(a); d = ImageDraw.Draw(im, 'RGBA')
    if v == 2:
        d.rounded_rectangle((7, 7, W - 8, H - 8), rad - 5, outline=(255, 255, 255, 70), width=3); d.rounded_rectangle((12, 12, W - 13, H - 13), rad - 9, outline=(0, 0, 0, 60), width=3)   # отбортовка
    else: d.rounded_rectangle((0, 0, W - 1, H - 1), rad, outline=(0, 0, 0, 50), width=2)
    if v == 3: d.rounded_rectangle((5, 5, W - 6, H - 6), rad - 4, outline=(255, 255, 255, 26), width=2)
    sh = sheet(); sx, sy = (W - sh.width) // 2 + 3, int(1.15 * CM); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L.paste(sh, (sx, sy)); im = Image.alpha_composite(im, shadow(L, (3, 4), 3, 0.45)); im.alpha_composite(L)
    c = clip(ck); L = Image.new('RGBA', (W, H + 40), (0, 0, 0, 0)); L.paste(c, ((W - c.width) // 2, 0), c); full = Image.new('RGBA', (W, H + 40), (0, 0, 0, 0)); full.alpha_composite(im, (0, 40)); full.alpha_composite(shadow(L, (2, 5), 4, 0.55)); full.alpha_composite(L)
    full.save('%s/clip_v%d.png' % (out, v)); return full.size
for v in (1, 2, 3): print(v, build(v))
print('rows', len(rows), 'size m', (W / CM / 100, (H + 40) / CM / 100))
