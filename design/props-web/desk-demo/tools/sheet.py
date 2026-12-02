# sheet.py — лист-обзор картинок с подписями. Запуск: python tools/sheet.py <куда.jpg> <столбцов> <ширина ячейки> <файл[=подпись]> …
import sys, os
from PIL import Image, ImageDraw, ImageFont
out, cols, cw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); items = [a.split('=', 1) if '=' in a else [a, os.path.splitext(os.path.basename(a))[0]] for a in sys.argv[4:]]
ch = int(cw * 0.75); rows = (len(items) + cols - 1) // cols; sh = Image.new('RGB', (cols * (cw + 6) + 6, rows * (ch + 6) + 6), (24, 24, 24)); d = ImageDraw.Draw(sh)
try: f = ImageFont.truetype('arial.ttf', max(16, cw // 18))
except Exception: f = ImageFont.load_default()
for i, (p, lab) in enumerate(items):
    im = Image.open(p).convert('RGB'); im.thumbnail((cw, ch), Image.LANCZOS); x = 6 + (i % cols) * (cw + 6); y = 6 + (i // cols) * (ch + 6)
    sh.paste(im, (x + (cw - im.width) // 2, y + (ch - im.height) // 2)); d.rectangle((x, y, x + 12 + int(d.textlength(lab, font=f)), y + f.size + 8), fill=(0, 0, 0)); d.text((x + 6, y + 3), lab, fill=(255, 235, 150), font=f)
sh.save(out, quality=88); print('saved', out, sh.size)
