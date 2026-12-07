# Lea, contact sheet of any files.  Run: python contact.py out.jpg cols cell_w cell_h name[=title] ...
import sys
from PIL import Image, ImageDraw, ImageFont

S = "E:/Projects/bunker-media/references/characters/lea/sheet_v1/"
out, cols, w, h = sys.argv[1], *map(int, sys.argv[2:5])
items = [(a + "=" + a).split("=")[:2] for a in sys.argv[5:]]
f = ImageFont.truetype("arial.ttf", 36)
rows = -(-len(items) // cols)
s = Image.new("RGB", (w * cols, (h + 56) * rows), "white")
d = ImageDraw.Draw(s)
for i, (n, t) in enumerate(items):
    im = Image.open(S + n + ".png").convert("RGB")
    im.thumbnail((w - 8, h), Image.LANCZOS)
    x, y = i % cols * w, i // cols * (h + 56)
    s.paste(im, (x, y))
    d.text((x + 10, y + h + 8), t, font=f, fill="black")
s.save(out, quality=92)
