"""Карточки комнат: каждая комната на плане крупно, с соседями и размером (после annotate_plan.py).
python design/blender/room_cards.py [папка рендера]  ->  rooms_up.jpg, rooms_low.jpg
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1] if len(sys.argv) > 1 else "E:/Projects/bunker-media/blender/places_v2"
meta = json.load(open(os.path.join(OUT, "plan_meta.json")))
lay = json.load(open(os.path.join(OUT, "layout.json"), encoding="utf-8"))
F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 24); FS = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 20)
SKIP = ("ниша", "Поворот", "Узел переходов ", "Общая лестница (верх)")
TW, TH, PAD = 560, 400, 5.0   # плитка, поле вокруг комнаты в метрах

for lvl in ("up", "low"):
    m = meta[lvl]; s = m["w"] / m["scale"]
    im = Image.open(os.path.join(OUT, f"plan_{lvl}.png")).convert("RGB")
    px = lambda x, y: ((x - m["cx"]) * s + m["w"] / 2, m["h"] / 2 - (y - m["cy"]) * s)
    rooms = [r for r in lay["spaces"] if r[1] == lvl and not r[0].startswith(SKIP) and r[6] != "out"]
    tiles = []
    for name, _, x0, x1, y0, y1, zone in rooms:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        half = max(x1 - x0, (y1 - y0) * TW / TH) / 2 + PAD
        a = px(cx - half, cy + half * TH / TW); b = px(cx + half, cy - half * TH / TW)
        t = im.crop((int(a[0]), int(a[1]), int(b[0]), int(b[1]))).resize((TW, TH), Image.LANCZOS)
        d = ImageDraw.Draw(t); k = TW / (b[0] - a[0])
        r0 = ((px(x0, y1)[0] - a[0]) * k, (px(x0, y1)[1] - a[1]) * k); r1 = ((px(x1, y0)[0] - a[0]) * k, (px(x1, y0)[1] - a[1]) * k)
        d.rectangle((r0, r1), outline=(255, 214, 90), width=4)
        n1 = lambda v: f"{v:.1f}".replace(".", ",")
        lab = f"{name.strip()} · {n1(x1 - x0)} × {n1(y1 - y0)} м"
        d.rectangle((0, 0, TW, 36), fill=(40, 38, 34)); d.text((10, 6), lab, fill=(245, 242, 235), font=F)
        mm = 2.0 * k * s  # 2 м
        d.rectangle((10, TH - 18, 10 + mm, TH - 12), fill=(245, 242, 235)); d.text((18 + mm, TH - 30), "2 м", fill=(245, 242, 235), font=FS)
        tiles.append(t)
    cols = 4; rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (TW + 10) + 10, rows * (TH + 10) + 10), (52, 50, 48))
    for i, t in enumerate(tiles):
        sheet.paste(t, (10 + (i % cols) * (TW + 10), 10 + (i // cols) * (TH + 10)))
    sheet.save(os.path.join(OUT, f"rooms_{lvl}.jpg"), quality=88); print(lvl, len(tiles), sheet.size)
