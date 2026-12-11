# Phase 46, этап B: папка дела — быстрые болванки вида (не чистовые карты: поверхности потом генерацией, рука — NB3).
# Портрет 24 × 30,5 см, сгиб слева, закладка справа; 40 точек на см. python folder_dummy.py <папка выхода> [раздел]
import sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out = sys.argv[1]; SEC = sys.argv[2] if len(sys.argv) > 2 else 'Протоколы опроса'; os.makedirs(out, exist_ok=True)
CM = 40; W, H, TAB = 24 * CM, int(30.5 * CM), int(1.3 * CM); BLUE = (28, 52, 110); INK = (38, 34, 30)
F = 'C:/Windows/Fonts/'
def bahn(sz, name='Bold Condensed'):
    f = ImageFont.truetype(F + 'bahnschrift.ttf', sz)
    try: f.set_variation_by_name(name)
    except Exception: pass
    return f
geo = lambda sz, b=False: ImageFont.truetype(F + ('georgiab.ttf' if b else 'georgia.ttf'), sz)
hand = lambda sz: ImageFont.truetype(F + 'segoesc.ttf', sz)
MARK = Image.open('E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png').convert('RGBA')
def board(col, grain, seed):
    random.seed(seed); im = Image.new('RGB', (W + TAB, H), col); n = Image.effect_noise((W + TAB, H), grain).convert('L'); n2 = Image.effect_noise(((W + TAB) // 6, H // 6), grain * 1.6).resize((W + TAB, H), Image.BICUBIC).convert('L')
    r, g, b = im.split(); k = lambda c: Image.eval(Image.blend(n, n2, 0.6), lambda v: v).point(lambda v: v)
    m = Image.blend(n, n2, 0.6); im = Image.merge('RGB', [Image.composite(Image.new('L', c.size, 255), c, Image.new('L', c.size, 0)) for c in (r, g, b)])
    px = Image.merge('RGB', [Image.eval(m, lambda v, c=c: max(0, min(255, c + (v - 128)))) for c in col]); return px
def shape(im, tab_y, tab_h, r=14):
    a = Image.new('L', (W + TAB, H), 0); d = ImageDraw.Draw(a); d.rounded_rectangle((0, 0, W - 1, H - 1), r, fill=255); d.rounded_rectangle((W - 30, tab_y, W + TAB - 1, tab_y + tab_h), 12, fill=255); im = im.convert('RGBA'); im.putalpha(a); return im
def edge(im, k=40):     # лёгкое затемнение у кромок и сгиба — болванка, не износ
    d = ImageDraw.Draw(im, 'RGBA'); d.line((6, 0, 6, H), fill=(0, 0, 0, k), width=3); d.rectangle((0, 0, W - 1, H - 1), outline=(0, 0, 0, k)); return im
def mark(im, x, y, h, col=None):
    m = MARK.resize((round(MARK.size[0] * h / MARK.size[1]), h), Image.LANCZOS); im.alpha_composite(m, (round(x - m.size[0] / 2), y)); return m.size[0]
def tabtext(im, tab_y, tab_h, txt, font, fill=INK, bg=None):
    t = Image.new('RGBA', (tab_h - 24, TAB - 10), bg or (0, 0, 0, 0)); d = ImageDraw.Draw(t); d.text((t.size[0] / 2, t.size[1] / 2), txt, font=font, fill=fill, anchor='mm'); t = t.rotate(-90, expand=True); im.alpha_composite(t, (W + 2, tab_y + 12))
# ---- 1: манильская, гладкая, печать на обложке (как сейчас в игре)
im = shape(board((216, 190, 134), 5, 1), 3 * CM, 9 * CM); d = ImageDraw.Draw(im)
d.text((2.2 * CM, 3.2 * CM), 'Дело № 09-1128', font=geo(40), fill=INK); d.text((2.2 * CM, 4.6 * CM), SEC, font=geo(74, True), fill=INK)
d.text((2.2 * CM, 27.6 * CM), 'Материалы дела · передано специалисту 16.11.2009', font=geo(27), fill=INK); tabtext(im, 3 * CM, 9 * CM, SEC, geo(26, True)); edge(im).save(out + '/folder_v1.png')
# ---- 2: крафт, бланк бюро на обложке, графы от руки, скоросшиватель сверху
im = shape(board((178, 142, 92), 7, 2), 5 * CM, 8 * CM); d = ImageDraw.Draw(im)
d.rounded_rectangle((W / 2 - 3.6 * CM, 0.9 * CM, W / 2 + 3.6 * CM, 1.55 * CM), 8, fill=(150, 152, 150), outline=(70, 70, 70)); d.ellipse((W / 2 - 3.3 * CM, 1.05 * CM, W / 2 - 2.9 * CM, 1.4 * CM), fill=(96, 96, 96)); d.ellipse((W / 2 + 2.9 * CM, 1.05 * CM, W / 2 + 3.3 * CM, 1.4 * CM), fill=(96, 96, 96))
mark(im, W / 2, int(2.6 * CM), int(4.2 * CM)); d.text((W / 2, 7.5 * CM), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=bahn(50), fill=BLUE, anchor='mm'); d.text((W / 2, 8.6 * CM), 'ОКРУГА БЛЭКВУД', font=bahn(38, 'Condensed'), fill=BLUE, anchor='mm')
x0, x1, y0 = 2.4 * CM, W - 2.4 * CM, 10.6 * CM; d.rectangle((x0, y0, x1, y0 + 9 * CM), outline=BLUE, width=4); d.text((W / 2, y0 + 0.95 * CM), 'МАТЕРИАЛЫ ДЕЛА', font=bahn(44), fill=BLUE, anchor='mm'); d.line((x0, y0 + 1.8 * CM, x1, y0 + 1.8 * CM), fill=BLUE, width=3)
for i, (lab, val) in enumerate((('Дело №', '09-1128'), ('Раздел', SEC), ('Передано', 'специалисту 16.11.2009'))):
    y = y0 + (2.9 + i * 2.2) * CM; d.text((x0 + 0.6 * CM, y), lab, font=bahn(30, 'Condensed'), fill=BLUE, anchor='ls'); d.line((x0 + 4.4 * CM, y + 6, x1 - 0.6 * CM, y + 6), fill=BLUE, width=2); d.text((x0 + 4.7 * CM, y - 2), val, font=hand(36), fill=(30, 36, 78), anchor='ls')
tabtext(im, 5 * CM, 8 * CM, SEC, hand(24), fill=(30, 36, 78), bg=(240, 236, 224, 255)); edge(im, 55).save(out + '/folder_v2.png')
# ---- 3: плотный серо-зелёный картон, тканевый корешок цвета бюро, наклейка бюро
im = shape(board((128, 146, 128), 11, 3), 3 * CM, 8 * CM); d = ImageDraw.Draw(im)
sp = board((30, 50, 100), 7, 4).crop((0, 0, int(3.2 * CM), H)); im.paste(sp, (0, 0)); d.line((int(3.2 * CM), 0, int(3.2 * CM), H), fill=(16, 28, 60), width=3)
lx, ly, lw, lh = 6.2 * CM, 4 * CM, 14 * CM, 8 * CM; d.rounded_rectangle((lx + 4, ly + 5, lx + lw + 4, ly + lh + 5), 10, fill=(0, 0, 0, 60)); d.rounded_rectangle((lx, ly, lx + lw, ly + lh), 10, fill=(244, 242, 234))
mw = mark(im, lx + 1.9 * CM, int(ly + 0.7 * CM), int(2.6 * CM)); d.text((lx + 3.6 * CM, ly + 1.5 * CM), 'МАТЕРИАЛЫ ДЕЛА', font=bahn(42), fill=BLUE, anchor='lm'); d.text((lx + 3.6 * CM, ly + 2.6 * CM), 'Окружное бюро расследований округа Блэквуд', font=bahn(24, 'Condensed'), fill=BLUE, anchor='lm'); d.line((lx + 0.6 * CM, ly + 3.7 * CM, lx + lw - 0.6 * CM, ly + 3.7 * CM), fill=BLUE, width=3)
d.text((lx + 0.8 * CM, ly + 4.7 * CM), 'Дело № 09-1128', font=bahn(34, 'Condensed'), fill=INK, anchor='lm'); d.text((lx + 0.8 * CM, ly + 5.8 * CM), SEC, font=bahn(46), fill=INK, anchor='lm'); d.text((lx + 0.8 * CM, ly + 7.0 * CM), 'Передано специалисту 16.11.2009', font=bahn(28, 'Condensed'), fill=INK, anchor='lm')
tabtext(im, 3 * CM, 8 * CM, SEC, bahn(26), fill=INK, bg=(244, 242, 234, 255)); edge(im, 70).save(out + '/folder_v3.png')
# ---- 4, 5: выбор автора 11.12 — «по форме 3 вариант, а по цветам 2»: плотная папка с корешком и наклейкой, картон — крафт;
#      4 — корешок цвета бюро, 5 — корешок тёмно-коричневый, в тон
def kraft_spine(n, spine, edge_col):
    im = shape(board((178, 142, 92), 7, 2), 3 * CM, 8 * CM); d = ImageDraw.Draw(im)
    sp = board(spine, 7, 4).crop((0, 0, int(3.2 * CM), H)); im.paste(sp, (0, 0)); d.line((int(3.2 * CM), 0, int(3.2 * CM), H), fill=edge_col, width=3)
    lx, ly, lw, lh = 6.2 * CM, 4 * CM, 14 * CM, 8 * CM; d.rounded_rectangle((lx + 4, ly + 5, lx + lw + 4, ly + lh + 5), 10, fill=(0, 0, 0, 60)); d.rounded_rectangle((lx, ly, lx + lw, ly + lh), 10, fill=(244, 242, 234))
    mark(im, lx + 1.9 * CM, int(ly + 0.7 * CM), int(2.6 * CM)); d.text((lx + 3.6 * CM, ly + 1.5 * CM), 'МАТЕРИАЛЫ ДЕЛА', font=bahn(42), fill=BLUE, anchor='lm'); d.text((lx + 3.6 * CM, ly + 2.6 * CM), 'Окружное бюро расследований округа Блэквуд', font=bahn(24, 'Condensed'), fill=BLUE, anchor='lm'); d.line((lx + 0.6 * CM, ly + 3.7 * CM, lx + lw - 0.6 * CM, ly + 3.7 * CM), fill=BLUE, width=3)
    d.text((lx + 0.8 * CM, ly + 4.7 * CM), 'Дело № 09-1128', font=bahn(34, 'Condensed'), fill=INK, anchor='lm'); d.text((lx + 0.8 * CM, ly + 5.8 * CM), SEC, font=bahn(46), fill=INK, anchor='lm'); d.text((lx + 0.8 * CM, ly + 7.0 * CM), 'Передано специалисту 16.11.2009', font=bahn(28, 'Condensed'), fill=INK, anchor='lm')
    tabtext(im, 3 * CM, 8 * CM, SEC, bahn(26), fill=INK, bg=(244, 242, 234, 255)); edge(im, 60).save(out + '/folder_v%d.png' % n)
kraft_spine(4, (30, 50, 100), (16, 28, 60)); kraft_spine(5, (74, 52, 36), (40, 28, 20))
print('ok', (W + TAB, H))
