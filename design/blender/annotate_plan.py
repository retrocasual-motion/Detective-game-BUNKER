"""Подписи на планах серого блокаута (после bunker_blockout.py ... plan).
python design/blender/annotate_plan.py  ->  plan_up_labeled.jpg, plan_low_labeled.jpg в bunker-media/blender/places_v1/
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "E:/Projects/bunker-media/blender/places_v1"
meta = json.load(open(os.path.join(OUT, "plan_meta.json")))
lay = json.load(open(os.path.join(OUT, "layout.json"), encoding="utf-8"))
F = "C:/Windows/Fonts/arial.ttf"; FB = "C:/Windows/Fonts/arialbd.ttf"

SHORT = {  # короткие подписи, чтобы влезали
    "Коридор жилого блока": "коридор жилого блока", "Кабинет координатора": "Кабинет\nкоординатора",
    "Восточный служебный коридор": "вост. служебный\nкоридор", "Кабинет руководителя": "Кабинет\nруководителя",
    "Хоз. помещение": "хоз.", "ниша С": "", "ниша Ю": "", "Поворот": "", "Узел переходов ": "",
    "Общая лестница (верх)": "", "Тоннель к порталу (BP1)": "тоннель к порталу (BP1, предложено)",
    "? служебная ": "?", "? служебная": "?", "? вентиляционная": "? вент.", "? (бельевая)": "?",
    "Верхний коридор": "верхний коридор — 40 м", "Нижний коридор": "нижний коридор — 44 м + 8 м",
    "Западная галерея": "западная галерея — 38 м", "Узел переходов": "узел\nпереходов\n22 м",
    "Проход к кухне": "12 м", "Аппаратная узла": "аппаратная узла (BP10)", "Склад мед.": "склад\nмед.",
    "Санузел М": "санузел", "Санузлы": "санузлы", "Аварийный выход": "авар.\nвыход", "Санузел Ж": "санузел",
    "Холодный склад": "холодный\nсклад", "Машинный зал (агрегаты)": "машинный зал\n(агрегаты)",
}
if "v2" in OUT:  # длины коридоров v2 — по геометрии
    SHORT.update({"Верхний коридор": "верхний коридор — {L} м", "Нижний коридор": "нижний коридор — {L} м",
                  "Западная галерея": "западная галерея — {L} м", "Узел переходов": "узел\nпереходов\n{L} м",
                  "Проход к кухне": "{L} м", "Коридор жилого блока": "коридор\nжилого\nблока\n{L} м",
                  "Восточный служебный коридор": "служебный\nкоридор"})

def to_px(m, x, y):
    s = m["w"] / m["scale"]
    return (x - m["cx"]) * s + m["w"] / 2, m["h"] / 2 - (y - m["cy"]) * s

VER = ("v2.1 (CP-B, пути под тайминги)" if "v2_1" in OUT else "v2 (компактный, предложение CP-B)") if "v2" in OUT else "v1 (BK-B)"
for lvl, title in (("up", f"Верхний уровень · серый план {VER}, пол z = 4 м"), ("low", f"Нижний уровень · серый план {VER}, пол z = 0")):
    m = meta[lvl]
    im = Image.open(os.path.join(OUT, f"plan_{lvl}.png")).convert("RGB")
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(F, 17); fs = ImageFont.truetype(F, 14); ft = ImageFont.truetype(FB, 30)
    items = [s for s in lay["spaces"] if s[1] == lvl] + [(n, l, *r) for n, l, *r in lay["masses"] if l == lvl]
    for it in items:
        name, l, x0, x1, y0, y1 = it[:6]
        lab = SHORT.get(name, name)
        if not lab: continue
        lab = lab.replace("{L}", f"{max(abs(x1 - x0), abs(y1 - y0)):.0f}")
        cx, cy = to_px(m, (x0 + x1) / 2, (y0 + y1) / 2)
        w = abs(to_px(m, x1, 0)[0] - to_px(m, x0, 0)[0])
        font = f if w > 90 else fs
        d.multiline_text((cx, cy), lab, fill=(245, 242, 235), font=font, anchor="mm", align="center",
                         stroke_width=3, stroke_fill=(40, 38, 34))
    for name, x0, x1, y0, y1 in lay["voids"]:
        cx, cy = to_px(m, (x0 + x1) / 2, (y0 + y1) / 2)
        lab = "шахта вост. лестницы\nплощадка · проём · марш" if "вост" in name else "общая лестница\n8 м"
        if lvl == "low" and "вост" in name: lab = "подножие 3×4\n(шахта)"
        d.multiline_text((cx, cy + (26 if "вост" in name else -30)), lab, fill=(255, 225, 160), font=fs, anchor="mm",
                         align="center", stroke_width=3, stroke_fill=(40, 38, 34))
    if lvl == "low":
        x, y = to_px(m, lay.get("sx", 52.0) + 6.7, -1.65)
        d.text((x + 6, y + 20), "окно поста", fill=(255, 225, 160), font=fs, stroke_width=3, stroke_fill=(40, 38, 34))
    # заголовок, масштаб, легенда
    d.text((30, 24), title, fill=(245, 242, 235), font=ft)
    x0, y0 = 30, m["h"] - 60
    p0 = to_px(m, 0, 0)[0]; p10 = to_px(m, 10, 0)[0]
    d.rectangle((x0, y0, x0 + (p10 - p0), y0 + 8), fill=(245, 242, 235))
    d.text((x0, y0 + 14), "10 м", fill=(245, 242, 235), font=f)
    lx = int(x0 + (p10 - p0) + 50)
    for col, lab in (((201, 168, 94), "жилые (охра)"), ((79, 143, 150), "рабочие (бирюза)"), ((142, 142, 102), "служебные (олива)"),
                     ((185, 178, 166), "коридоры")) + ((((217, 210, 196), "? не назначено (BP5)"),) if "v2" not in OUT else ()):
        d.rectangle((lx, y0, lx + 22, y0 + 22), fill=col); d.text((lx + 30, y0 + 1), lab, fill=(245, 242, 235), font=f); lx += 250
    d.text((30, 68), "Запад ←   → Восток · север сверху · размеры — design/places/INVENTORY.md, [3D] — рабочие, не канон",
           fill=(220, 215, 205), font=fs)
    im.save(os.path.join(OUT, f"plan_{lvl}_labeled.jpg"), quality=90)
print("ok")
