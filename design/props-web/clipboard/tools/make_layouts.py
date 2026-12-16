# make_layouts.py — плоские цветные разметки-входы для NB3 (планшет с описью): лицо без листа, оборот, лист.
# Только контур, пропорции и места частей; цвета — заглушки. Кадр 3:4 (1752 × 2336), вещь строго сверху.
# python make_layouts.py <папка выхода>
import sys, os
from PIL import Image, ImageDraw
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
FW, FH = 1752, 2336; BW, BH = 229.0, 318.0                     # доска, мм (9 × 12,5 дюйма)
K = FH * 0.90 / BH; ox, oy = (FW - BW * K) / 2, (FH - BH * K) / 2 + 12 * K * 0.3
mm = lambda x, y: (ox + x * K, oy + y * K)
def board(d, col): d.rounded_rectangle((*mm(0, 0), *mm(BW, BH)), 12 * K, fill=col)
GREY, NAVY, STEEL, DARK = (128, 128, 128), (27, 45, 92), (186, 188, 190), (96, 98, 102)
# лицо: доска, зажим 100 × 31 мм по середине (задний край в 4 мм от верха доски), ушко для гвоздя, две заклёпки
im = Image.new('RGB', (FW, FH), GREY); d = ImageDraw.Draw(im); board(d, NAVY)
cx = BW / 2; d.rounded_rectangle((*mm(cx - 7, -5), *mm(cx + 7, 8)), 5 * K, fill=STEEL); d.ellipse((*mm(cx - 3, -3), *mm(cx + 3, 3)), fill=GREY)
d.rounded_rectangle((*mm(cx - 50, 4), *mm(cx + 50, 35)), 3 * K, fill=STEEL)
for rx in (-36, 36): d.ellipse((*mm(cx + rx - 3, 13), *mm(cx + rx + 3, 19)), fill=DARK)
im.save(os.path.join(out, 'CB_layout_front.png'))
# оборот: доска, две заклёпки (зеркально)
im = Image.new('RGB', (FW, FH), GREY); d = ImageDraw.Draw(im); board(d, NAVY)
for rx in (-36, 36): d.ellipse((*mm(cx + rx - 3.5, 12.5), *mm(cx + rx + 3.5, 19.5)), fill=STEEL)
im.save(os.path.join(out, 'CB_layout_back.png'))
# лист А4
im = Image.new('RGB', (FW, FH), GREY); d = ImageDraw.Draw(im); k = FH * 0.90 / 297.0; x0, y0 = (FW - 210 * k) / 2, (FH - 297 * k) / 2
d.rectangle((x0, y0, x0 + 210 * k, y0 + 297 * k), fill=(242, 240, 233)); im.save(os.path.join(out, 'CB_layout_sheet.png'))
print('K px/mm', round(K, 3), 'origin', round(ox), round(oy))
