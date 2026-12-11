# box_dummy.py — болванки вида короба вещдоков «Изъятое при осмотре места» (этап B): плоские картинки граней, без генераций.
# Не чистовые карты: картон — ровный тон с шумом, лента и бирка нарисованы, рука — росчерк. Чистовые — фото NB3 после выбора автора.
# Размер по игре (room/decor.ts SEIZED_BOX): 42 × 32 × 20 см. Тексты — из канона: название короба (A-285), слова ярлыка бюро (ART-64).
# Запуск:  python -E -P -X utf8 box_dummy.py <папка tex>
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; PX = 40      # пикселей на сантиметр
W, D, H = 42, 32, 20
FONT = 'C:/Windows/Fonts/bahnschrift.ttf'; MARK = 'E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'
BLUE, INK, RED = (28, 52, 110), (38, 36, 34), (176, 38, 34)
def bahn(sz, name='Condensed'):
    f = ImageFont.truetype(FONT, int(sz))
    try: f.set_variation_by_name(name)
    except Exception: pass
    return f
cm = lambda v: int(round(v * PX))
def card(w, h, col, seed, flute=0.0):
    rs = np.random.RandomState(seed); a = np.ones((cm(h), cm(w), 3), np.float32) * np.array(col, np.float32)
    n = rs.randn(cm(h) // 8 + 1, cm(w) // 8 + 1).astype(np.float32); n = np.asarray(Image.fromarray(n).resize((cm(w), cm(h)), Image.BICUBIC)); a += n[:, :, None] * 5
    a += rs.randn(cm(h), cm(w), 1).astype(np.float32) * 3.5
    if flute: a += (np.sin(np.arange(cm(h)) / PX * 2 * np.pi / 0.42)[:, None, None] * flute)      # едва видный гофр
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def tape(im, box, text, vertical, striped=False, ink=(24, 20, 18)):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(im); d.rectangle(box, fill=RED)
    if striped:
        st = Image.new('RGB', (x1 - x0, y1 - y0), RED); ds = ImageDraw.Draw(st); s = cm(2.2)
        for k in range(-20, 60): ds.polygon([(k * 2 * s, 0), (k * 2 * s + s, 0), (k * 2 * s + s - (y1 - y0), y1 - y0), (k * 2 * s - (y1 - y0), y1 - y0)], fill=(236, 232, 224))
        im.paste(st, (x0, y0)); return
    L = (y1 - y0) if vertical else (x1 - x0); Tw = (x1 - x0) if vertical else (y1 - y0); f = bahn(Tw * 0.5, 'Bold Condensed')
    band = Image.new('RGB', (L, Tw), RED); db = ImageDraw.Draw(band); tw = db.textlength(text + '   ', font=f); x = -tw * 0.3
    while x < L: db.text((x, Tw * 0.2), text, font=f, fill=ink); x += tw
    if vertical: band = band.rotate(90, expand=True)
    im.paste(band, (x0, y0))
def scribble(im, x, y, w, h, seed):      # росчерк и дата поперёк ленты — рука, не текст
    rs = np.random.RandomState(seed); d = ImageDraw.Draw(im); p = [(x + w * t + rs.randn() * h * 0.05, y + h * (0.5 + 0.38 * np.sin(t * 17 + rs.rand()) * (1 - t * 0.5))) for t in np.linspace(0, 1, 40)]
    d.line(p, fill=(26, 30, 60), width=max(2, cm(0.07)), joint='curve')
def label(w, h, rows, big):
    L = Image.new('RGB', (cm(w), cm(h)), (238, 236, 228)); d = ImageDraw.Draw(L); d.rectangle((0, 0, cm(w) - 1, cm(h) - 1), outline=(150, 148, 140), width=2); x = cm(0.6); y = cm(0.45)
    try: mk = Image.open(MARK).convert('RGBA'); hm = cm(1.5); mk = mk.resize((int(mk.width * hm / mk.height), hm), Image.LANCZOS); L.paste(mk, (x, y), mk); tx = x + mk.width + cm(0.35)
    except Exception: tx = x
    d.text((tx, y + cm(0.05)), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=bahn(cm(0.48), 'SemiBold Condensed'), fill=BLUE); d.text((tx, y + cm(0.68)), big, font=bahn(cm(0.82), 'Bold Condensed'), fill=INK); y += cm(1.95)
    d.line((x, y, cm(w) - x, y), fill=BLUE, width=3); y += cm(0.3)
    for k, v, hand in rows:
        d.text((x, y), k, font=bahn(cm(0.46)), fill=(96, 92, 88)); kx = x + d.textlength(k + '  ', font=bahn(cm(0.46)))
        if hand: scribble(L, int(kx), y - cm(0.15), cm(3.2), cm(0.8), 5)
        else: d.text((kx, y - cm(0.1)), v, font=bahn(cm(0.62), 'SemiBold Condensed'), fill=INK)
        y += cm(0.92); d.line((x, y - cm(0.14), cm(w) - x, y - cm(0.14)), fill=(190, 186, 176), width=1)
    d.text((cm(w) - x - d.textlength('Ф. ВД-1', font=bahn(cm(0.34))), cm(h) - cm(0.6)), 'Ф. ВД-1', font=bahn(cm(0.34)), fill=(120, 116, 110))
    return L
ROWS = [('Дело №', '09-1128', 0), ('Содержимое:', 'Изъятое при осмотре места · 5 предметов', 0), ('Дата изъятия:', '28.10.2009', 0), ('Изъял:', '', 1)]
def hole(im, cx, cy):      # прорезь-ручка
    d = ImageDraw.Draw(im); d.rounded_rectangle((cx - cm(4.5), cy - cm(1.5), cx + cm(4.5), cy + cm(1.5)), radius=cm(1.5), fill=(34, 26, 20))
def shade(im, top=0.0, bot=0.08):
    a = np.asarray(im).astype(np.float32); g = np.linspace(1 - top, 1 - bot, a.shape[0])[:, None, None]; return Image.fromarray((a * g).clip(0, 255).astype(np.uint8))
def variant(v):
    KR, WH = (166, 132, 92), (224, 221, 212); col = WH if v == 3 else KR; LH = [3.0, 7.5, 7.5][v - 1]; TW = 5.0; TXT = 'ВЕЩЕСТВЕННОЕ ДОКАЗАТЕЛЬСТВО'
    top = card(W + 0.8, D + 0.8, tuple(int(c * 1.04) for c in col), 11 * v, 0); front = card(W, H, col, 12 * v, 2.2 if v != 3 else 0); back = card(W, H, col, 13 * v, 2.2 if v != 3 else 0); side = card(D, H, col, 14 * v, 2.2 if v != 3 else 0)
    lf = card(W + 0.8, LH, tuple(int(c * 1.03) for c in col), 15 * v); ls = card(D + 0.8, LH, tuple(int(c * 1.03) for c in col), 16 * v); lb = lf.copy()
    cxT, cxF = top.width // 2, front.width // 2
    if v == 1:      # как болванка игры: тонкая крышка, одна лента, белая бирка на крышке
        tape(top, (cxT - cm(2), 0, cxT + cm(2), top.height), '', True); top.paste((150, 30, 28), (cxT - cm(2), 0, cxT + cm(2), top.height))
        for f, c in ((lf, lf.width // 2), (lb, lb.width // 2)): f.paste((150, 30, 28), (c - cm(2), 0, c + cm(2), f.height))
        for f in (front, back): f.paste((150, 30, 28), (cxF - cm(2), 0, cxF + cm(2), cm(LH + 5)))
        t = Image.new('RGB', (cm(12), cm(7)), (238, 236, 228)); dt = ImageDraw.Draw(t); dt.text((cm(0.6), cm(0.7)), 'Дело № 09-1128', font=bahn(cm(0.8), 'SemiBold Condensed'), fill=INK); dt.text((cm(0.6), cm(2.2)), 'Изъятое', font=bahn(cm(1.5), 'Bold Condensed'), fill=INK); dt.text((cm(0.6), cm(4.2)), 'при осмотре места', font=bahn(cm(1.0), 'Condensed'), fill=INK)
        top.paste(t, (cxT + cm(4), top.height - cm(13)))
    else:
        striped = v == 3
        tape(top, (cxT - cm(TW / 2), 0, cxT + cm(TW / 2), top.height), TXT, True, striped)
        for f in (lf, lb): tape(f, (f.width // 2 - cm(TW / 2), 0, f.width // 2 + cm(TW / 2), f.height), TXT, True, striped)
        for f in (front, back): tape(f, (cxF - cm(TW / 2), 0, cxF + cm(TW / 2), cm(LH + 6.5)), TXT, True, striped)
        if v == 2:      # вторая лента крест-накрест — через торцы с ручками
            tape(top, (0, top.height // 2 - cm(TW / 2), top.width, top.height // 2 + cm(TW / 2)), TXT, False); tape(top, (cxT - cm(TW / 2), top.height // 2 - cm(TW / 2), cxT + cm(TW / 2), top.height // 2 + cm(TW / 2)), TXT, True)
            tape(ls, (ls.width // 2 - cm(TW / 2), 0, ls.width // 2 + cm(TW / 2), ls.height), TXT, True)
            scribble(top, cxT + cm(TW / 2) - cm(1), top.height // 2 + cm(1.2), cm(6), cm(2.4), 3)
        scribble(front, cxF - cm(5.5), cm(LH + 3.2), cm(11), cm(2.6), 9)
        if v == 3:      # короб бюро: синяя печатная полоса по крышке, знак
            for f in (lf, lb, ls):
                df = ImageDraw.Draw(f); df.rectangle((0, cm(1.6), f.width, cm(5.4)), fill=BLUE)
            for f in (lf, lb):
                df = ImageDraw.Draw(f); df.text((cm(2.2), cm(2.35)), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=bahn(cm(1.5), 'SemiBold Condensed'), fill=(232, 230, 222)); tape(f, (f.width // 2 - cm(TW / 2), 0, f.width // 2 + cm(TW / 2), f.height), TXT, True, True)
        lab = label(17, 8.6, ROWS, 'ВЕЩЕСТВЕННЫЕ ДОКАЗАТЕЛЬСТВА'); top.paste(lab, (cxT + cm(TW / 2 + 0.9), top.height - cm(8.6 + 3.2)))      # бирка — на крышке, у ближнего края: передняя стенка на столе в тени (лампа сзади), бирку на ней не видно
        hole(side, side.width // 2, cm(LH + 3.4)) if v == 2 else None
        if v == 3: hole(side, side.width // 2, cm(LH + 3.4))
    for n, im in (('top', top), ('front', shade(front)), ('back', shade(back)), ('side', shade(side)), ('lid_front', shade(lf, 0, 0.04)), ('lid_back', shade(lb, 0, 0.04)), ('lid_side', shade(ls, 0, 0.04))):
        im.filter(ImageFilter.GaussianBlur(0.6)).save('%s/v%d_%s.jpg' % (OUT, v, n), quality=90)
    return LH

# ---- печати белого короба бюро (автор 11.12: вариант 3 нравится, лента — нет; «чтобы было понятно, что опечатана») ----
SEALTXT = 'ОПЕЧАТАНО'
def sticker(w, h):      # наклейка-пломба
    L = Image.new('RGB', (cm(w), cm(h)), (240, 238, 230)); d = ImageDraw.Draw(L); d.rectangle((0, 0, cm(w) - 1, cm(h) - 1), outline=RED, width=cm(0.25)); d.rectangle((0, 0, cm(w), cm(1.9)), fill=RED)
    f = bahn(cm(1.15), 'Bold Condensed'); d.text(((cm(w) - d.textlength(SEALTXT, font=f)) / 2, cm(0.3)), SEALTXT, font=f, fill=(244, 240, 232))
    try: mk = Image.open(MARK).convert('RGBA'); hm = cm(1.7); mk = mk.resize((int(mk.width * hm / mk.height), hm), Image.LANCZOS); L.paste(mk, ((cm(w) - mk.width) // 2, cm(2.3)), mk)
    except Exception: pass
    f = bahn(cm(0.55), 'SemiBold Condensed'); t = 'Дело № 09-1128'; d.text(((cm(w) - d.textlength(t, font=f)) / 2, cm(4.4)), t, font=f, fill=INK)
    d.line((cm(0.5), cm(5.55), cm(w) - cm(0.5), cm(5.55)), fill=(150, 30, 28), width=cm(0.06))      # линия разрыва по стыку крышки
    scribble(L, cm(0.7), cm(6.2), cm(w - 1.4), cm(1.6), 21); return L
def twine(im, a, b):
    d = ImageDraw.Draw(im); d.line((a, b), fill=(120, 96, 60), width=cm(0.42)); d.line((a, b), fill=(204, 178, 126), width=cm(0.28))
def stamp(im, cx, cy, r):      # оттиск круглой печати бюро — синий, неровный
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = (40, 62, 140, 185)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=cm(0.16)); d.ellipse((cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72), outline=c, width=cm(0.08))
    try: mk = Image.open(MARK).convert('RGBA'); hm = int(r * 0.9); mk = mk.resize((int(mk.width * hm / mk.height), hm), Image.LANCZOS); a = mk.split()[3].point(lambda v: int(v * 0.7)); L.paste(Image.new('RGBA', mk.size, c), (cx - mk.width // 2, cy - mk.height // 2), a)
    except Exception: pass
    im.paste(Image.alpha_composite(im.convert('RGBA'), L).convert('RGB'))
def white(seal):
    WH = (224, 221, 212); LH = 7.5; v = 3
    top = card(W + 0.8, D + 0.8, tuple(int(c * 1.04) for c in WH), 33, 0); front = card(W, H, WH, 36, 0); back = card(W, H, WH, 39, 0); side = card(D, H, WH, 42, 0)
    lf = card(W + 0.8, LH, tuple(int(c * 1.03) for c in WH), 45); ls = card(D + 0.8, LH, tuple(int(c * 1.03) for c in WH), 48); lb = lf.copy(); cxT, cxF, cyT = top.width // 2, front.width // 2, top.height // 2
    for f in (lf, lb, ls): ImageDraw.Draw(f).rectangle((0, cm(1.6), f.width, cm(5.4)), fill=BLUE)
    for f in (lf, lb): ImageDraw.Draw(f).text((cm(2.2), cm(2.35)), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=bahn(cm(1.5), 'SemiBold Condensed'), fill=(232, 230, 222))
    hole(side, side.width // 2, cm(LH + 3.4)); lab = label(17, 8.6, ROWS, 'ВЕЩЕСТВЕННЫЕ ДОКАЗАТЕЛЬСТВА'); lx, ly = cxT + cm(3.4), top.height - cm(8.6 + 3.2)
    if seal == 'a':      # 1 — сплошная красная лента с белой надписью, подпись поперёк
        TW = 5.0; T = SEALTXT + ' · ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ'; wh = (244, 240, 232)
        tape(top, (cxT - cm(TW / 2), 0, cxT + cm(TW / 2), top.height), T, True, False, wh)
        for f in (lf, lb): tape(f, (f.width // 2 - cm(TW / 2), 0, f.width // 2 + cm(TW / 2), f.height), '', True, False, wh)
        for f in (front, back): tape(f, (cxF - cm(TW / 2), 0, cxF + cm(TW / 2), cm(LH + 6.5)), '', True, False, wh)      # на коротких концах ленты надписи нет: слово не рвётся на стыке крышки
        scribble(front, cxF - cm(5.5), cm(LH + 3.2), cm(11), cm(2.6), 9); scribble(top, cxT - cm(6), cyT + cm(3), cm(12), cm(2.6), 4)
    if seal == 'b':      # 2 — две наклейки-пломбы через стык крышки спереди и сзади
        st = sticker(7, 8.4)
        for f, body in ((lf, front), (lb, back)):
            for k in (0.27, 0.73):
                x = int(f.width * k) - st.width // 2; f.paste(st.crop((0, 0, st.width, cm(5.5))), (x, f.height - cm(5.5))); body.paste(st.crop((0, cm(5.5), st.width, st.height)), (int(body.width * k) - st.width // 2, cm(LH)))
    if seal == 'c':      # 3 — шпагат крест-накрест и пломба с биркой
        twine(top, (cxT, 0), (cxT, top.height)); twine(top, (0, cyT), (top.width, cyT))
        for f in (lf, lb, ls, front, back, side): twine(f, (f.width // 2, 0), (f.width // 2, f.height))
        d = ImageDraw.Draw(top); d.ellipse((cxT - cm(0.9), cyT - cm(0.9), cxT + cm(0.9), cyT + cm(0.9)), fill=(190, 164, 112), outline=(110, 88, 54), width=cm(0.1))      # узел
        twine(top, (cxT, cyT), (cxT - cm(5.5), cyT + cm(4.2))); px, py = cxT - cm(8.3), cyT + cm(3.2)
        d.rounded_rectangle((px, py, px + cm(4.6), py + cm(3.2)), radius=cm(0.5), fill=RED, outline=(110, 22, 20), width=cm(0.1)); f = bahn(cm(0.78), 'Bold Condensed'); d.text((px + (cm(4.6) - d.textlength(SEALTXT, font=f)) / 2, py + cm(1.05)), SEALTXT, font=f, fill=(244, 240, 232)); d.ellipse((px + cm(3.75), py + cm(0.3), px + cm(4.25), py + cm(0.8)), fill=(70, 14, 12))
        lx = cxT + cm(2.2)
    if seal == 'd':      # 4 — бумажная полоса с оттиском печати бюро и подписями
        PW = 6.4; PAP = (236, 226, 200)
        def strip(im, x0, y0, x1, y1, vert=True):
            d = ImageDraw.Draw(im); d.rectangle((x0, y0, x1, y1), fill=PAP); d.line((x0 + cm(0.5), y0, x0 + cm(0.5), y1), fill=RED, width=cm(0.1)); d.line((x1 - cm(0.5), y0, x1 - cm(0.5), y1), fill=RED, width=cm(0.1))
        strip(top, cxT - cm(PW / 2), 0, cxT + cm(PW / 2), top.height)
        for f in (lf, lb): strip(f, f.width // 2 - cm(PW / 2), 0, f.width // 2 + cm(PW / 2), f.height)
        for f in (front, back): strip(f, cxF - cm(PW / 2), 0, cxF + cm(PW / 2), cm(LH + 7))
        band = Image.new('RGB', (cm(20), cm(PW - 1.6)), PAP); db = ImageDraw.Draw(band); db.text((cm(0.4), cm(0.9)), SEALTXT, font=bahn(cm(2.6), 'Bold Condensed'), fill=RED); band = band.rotate(90, expand=True); top.paste(band, (cxT - band.width // 2, cm(2.2)))
        scribble(top, cxT - cm(2.4), top.height - cm(13), cm(4.8), cm(2.0), 31); scribble(top, cxT - cm(2.4), top.height - cm(10.2), cm(4.8), cm(2.0), 37)
        stamp(top, cxT + cm(PW / 2 - 0.4), top.height - cm(5.4), cm(3.1)); scribble(front, cxF - cm(2.4), cm(LH + 3.4), cm(4.8), cm(2.0), 41); stamp(front, cxF - cm(PW / 2 - 0.3), cm(LH + 3.6), cm(2.6))
        lx = cxT + cm(PW / 2 + 3.8); lab = label(13.5, 8.6, ROWS[:1] + [('Изъятое при осмотре', '', 0), ('места ·', '5 предметов', 0)] + ROWS[2:], 'ВЕЩЕСТВЕННЫЕ'); lab = label(17, 8.6, ROWS, 'ВЕЩЕСТВЕННЫЕ ДОКАЗАТЕЛЬСТВА').resize((cm(13.2), cm(6.7)), Image.LANCZOS); ly = cm(2.4)
    top.paste(lab, (lx, ly))
    for n, im in (('top', top), ('front', shade(front)), ('back', shade(back)), ('side', shade(side)), ('lid_front', shade(lf, 0, 0.04)), ('lid_back', shade(lb, 0, 0.04)), ('lid_side', shade(ls, 0, 0.04))):
        im.filter(ImageFilter.GaussianBlur(0.6)).save('%s/v3%s_%s.jpg' % (OUT, seal, n), quality=90)
print([variant(v) for v in (1, 2, 3)], [white(k) for k in 'abcd'])
