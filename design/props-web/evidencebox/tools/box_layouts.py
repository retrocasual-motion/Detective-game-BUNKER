# box_layouts.py — плоские схемы-входы для NB3 (грани короба вещдоков анфас): только контур, пропорции и места частей.
# Цвета — заглушки, надписей нет (их кладёт вёрстка в make_maps.py). Запуск:  python -E -P -X utf8 box_layouts.py <out_dir>
import sys
from PIL import Image, ImageDraw
OUT = sys.argv[1]; BG, WH, BLUE, RED, DARK, KR = (128, 128, 128), (226, 222, 210), (28, 52, 110), (176, 38, 34), (30, 24, 20), (168, 136, 98)
def sheet(name, cw, ch, parts, W=2400, H=1350, fill=0.86):
    """parts: список (x, y, w, h, цвет[, радиус]) в сантиметрах внутри поля cw × ch; поле вписывается в кадр с полями."""
    s = min(W * fill / cw, H * fill / ch); ox, oy = (W - cw * s) / 2, (H - ch * s) / 2; im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    for p in parts:
        x, y, w, h, c = p[:5]; box = (ox + x * s, oy + y * s, ox + (x + w) * s, oy + (y + h) * s)
        if len(p) > 5: d.rounded_rectangle(box, radius=p[5] * s, fill=c)
        else: d.rectangle(box, fill=c)
    im.save('%s/%s.png' % (OUT, name)); print(name, round(s, 1), 'px/cm')
LW, LD, LH = 42.8, 32.8, 7.5
sheet('L1_front', 42, 20, [(0, 0, 42, 20, WH)])
sheet('L2_side', 32, 20, [(0, 0, 32, 20, WH), (16 - 4.5, LH + 3.4 - 1.5, 9, 3, DARK, 1.5)])
sheet('L3_top', LW, LD, [(0, 0, LW, LD, WH)], H=1800)
sheet('L4_rims', LW, 18.5, [(0, 0, LW, LH, WH), (0, 1.6, LW, 3.8, BLUE), (0, 11, LD, LH, WH), (0, 12.6, LD, 3.8, BLUE)])
sheet('L5_tape', 33, 13, [(0, 0, 33, 5, RED), (0, 8, 33, 5, RED)])
sheet('L6_label', 17, 8.6, [(0, 0, 17, 8.6, (236, 230, 208))])
sheet('L7_inside', 42, 32, [(0, 0, 42, 32, KR)], H=1800)
sheet('L8_bottom', 42, 32, [(0, 0, 42, 32, WH)], H=1800)
