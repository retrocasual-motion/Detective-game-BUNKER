"""Сравнение планов v1 и v2 в одном масштабе (после рендера обоих и annotate_plan.py).
python design/blender/compare_plans.py  ->  bunker-media/blender/places_v2/compare_v1_v2.jpg
"""
import json, os
from PIL import Image, ImageDraw, ImageFont
B = "E:/Projects/bunker-media/blender"
PXM = 14.0  # пикселей на метр в итоговой картинке
EXT = {"v1": {"up": ((-72, 62), (-13, 9)), "low": ((-10, 62), (-12, 22.5))},
       "v2": {"up": ((-21, 36), (-12, 32)), "low": ((-8, 36), (-12, 14.5))},
       "v2_1": {"up": ((-27, 36), (-12, 32)), "low": ((-12, 36), (-12, 14.5))}}
F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 30); FS = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22)

def crop(ver, lvl):
    out = f"{B}/places_{ver}"
    m = json.load(open(f"{out}/plan_meta.json"))[lvl]
    im = Image.open(f"{out}/plan_{lvl}.png").convert("RGB")
    s = m["w"] / m["scale"]
    (x0, x1), (y0, y1) = EXT[ver][lvl]
    px = lambda x, y: ((x - m["cx"]) * s + m["w"] / 2, m["h"] / 2 - (y - m["cy"]) * s)
    a, b = px(x0, y1), px(x1, y0)
    c = im.crop((int(a[0]), int(max(0, a[1])), int(b[0]), int(min(m["h"], b[1]))))
    k = PXM / s
    c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    lay = json.load(open(f"{out}/layout.json", encoding="utf-8"))
    sp = [r for r in lay["spaces"] if r[1] == lvl and r[6] != "out"] + [(n, lvl, *r) for n, *r in lay["voids"]]
    bx0 = min(r[2] for r in sp); bx1 = max(r[3] for r in sp); by0 = min(r[4] for r in sp); by1 = max(r[5] for r in sp)
    d = ImageDraw.Draw(c)
    d.text((10, c.height - 34), f"занято: {bx1 - bx0:.0f} × {by1 - by0:.0f} м", fill=(255, 225, 160), font=FS,
           stroke_width=3, stroke_fill=(40, 38, 34))
    return c

import sys
if "v2_1" in sys.argv:   # python compare_plans.py v2_1  ->  places_v2_1/compare_v1_v2_1.jpg
    rows = [("Было (v1): по метрам E08", "v1"), ("CP-B после проверки таймингов (v2.1): время событий то же", "v2_1")]
else:
    rows = [("Сейчас (v1): по метрам E08", "v1"), ("Компактно (v2, предложение CP-B): время событий то же", "v2")]
tiles = {(v, l): crop(v, l) for _, v in rows for l in ("up", "low")}
W = max(tiles[(v, "up")].width + tiles[(v, "low")].width + 60 for _, v in rows) + 40
Hh = sum(max(tiles[(v, "up")].height, tiles[(v, "low")].height) + 90 for _, v in rows) + 70
sheet = Image.new("RGB", (W, Hh), (52, 50, 48)); d = ImageDraw.Draw(sheet)
y = 20
for title, v in rows:
    d.text((20, y), title, fill=(245, 242, 235), font=F); y += 44
    x = 20
    for lvl, nm in (("up", "верхний уровень"), ("low", "нижний уровень")):
        t = tiles[(v, lvl)]; sheet.paste(t, (x, y + 30)); d.text((x, y), nm, fill=(220, 215, 205), font=FS); x += t.width + 60
    y += max(tiles[(v, "up")].height, tiles[(v, "low")].height) + 46
d.rectangle((20, Hh - 40, 20 + 10 * PXM, Hh - 32), fill=(245, 242, 235)); d.text((30 + 10 * PXM, Hh - 50), "10 м", fill=(245, 242, 235), font=FS)
sheet.save(f"{B}/places_{rows[1][1]}/compare_v1_{rows[1][1]}.jpg", quality=90); print(sheet.size)
