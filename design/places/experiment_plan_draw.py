"""F1 (07.12.2026): чистый чертёж плана v3 и схема путей — по design/places/experiment/bunker_graph_v3.json.

Вид нейтральный, серый: это основа для прототипа карты и для картинки плана 07. Красота и стиль — отдельный этап
дизайна (после прототипа механики). Рисует два файла:
  F1_plan_v3_chisty.png  — оба уровня, помещения, двери, подписи;
  F1_plan_v3_skhema.png  — то же + оси путей, узлы, длины рёбер (для проверки схемы).
Запуск: python design/places/experiment_plan_draw.py → E:/Projects/bunker-media/places/experiment/
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "experiment", "bunker_graph_v3.json")
OUT = "E:/Projects/bunker-media/places/experiment"
S = 20                                     # пикселей на метр
BG, ROOM, CORR, STAIR, VOID = (246, 244, 239), (226, 223, 216), (236, 234, 229), (205, 202, 196), (214, 211, 205)
INK, MUTE, EDGE, NODE = (40, 40, 42), (120, 118, 114), (60, 110, 150), (60, 110, 150)

NAME = {  # подписи как в тексте плана 07
    "Общая зона": "Общая зона", "Верхний коридор": "Верхний коридор", "Восточный служебный коридор": "",
    "Поворот": "", "Коридор жилого блока": "Жилой блок", "Тоннель к порталу (BP1)": "тоннель к порталу",
    "Нижний коридор": "Нижний коридор", "Западная галерея": "Западная галерея", "Узел переходов": "Узел\nпереходов",
    "Кабинет руководителя": "Кабинет\nруководителя", "Комната анкет": "Комната\nанкет", "Хоз. помещение": "Хоз.",
    "Кабинет координатора": "Кабинет\nкоординатора", "Машинный зал (агрегаты)": "Машинный зал",
    "Холодный склад": "Холодный\nсклад", "Аварийный выход": "Авар.\nвыход", "Общая лестница (верх)": "",
    "Проём общей лестницы": "общая\nлестница", "Общая лестница (низ)": "общая\nлестница", "Площадка": "площадка",
    "Шахта (подножие)": "подножие", "стык лестницы и F": "", "ниша С": "", "ниша Ю": "", "Радиопост": "Радиопост",
    "Медкабинет": "Мед-\nкабинет", "Склад мед.": "Склад\nмед.", "Узел связи": "Узел связи", "Кладовая": "Кладовая",
    "Техническая": "Техническая", "Кухня": "Кухня", "Склад": "Склад\nпродуктов", "Снаряжение": "Снаряже-\nние",
    "Шлюз": "Шлюз", "Душевая": "Душ", "Санузлы": "С/у",
}


def font(n, b=False):
    return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if b else "C:/Windows/Fonts/arial.ttf", n)


def fill_of(s):
    if s["kind"] == "void": return VOID
    if s["kind"] in ("corr", "hall"): return CORR
    if s["zone"] == "stair": return STAIR
    return ROOM


def centroid(pl):
    a = cx = cy = 0.0
    for i in range(len(pl)):
        x0, y0 = pl[i]; x1, y1 = pl[(i + 1) % len(pl)]
        c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    if abs(a) < 1e-9: return sum(p[0] for p in pl) / len(pl), sum(p[1] for p in pl) / len(pl)
    return cx / (3 * a), cy / (3 * a)


def render(data, schema):
    sp = data["spaces"]
    allp = [q for s in sp for pl in s["polys"] for q in pl]
    mx, Mx = min(q[0] for q in allp) - 3, max(q[0] for q in allp) + 3
    my, My = min(q[1] for q in allp) - 3, max(q[1] for q in allp) + 3
    pw, ph = int((Mx - mx) * S), int((My - my) * S)
    head = 90
    img = Image.new("RGB", (pw * 2 + 40, ph + head + 40), BG)
    d = ImageDraw.Draw(img)
    title = "План v3 «Кольцо» — схема путей (узлы, рёбра, длины)" if schema else "План v3 «Кольцо» — чистый чертёж"
    d.text((30, 20), title, font=font(30, True), fill=INK)
    d.text((30, 58), "длины — по осям коридоров, марши — по уклону; масштаб 1 клетка = 5 м", font=font(18), fill=MUTE)
    for col, lvl, cap in ((0, "up", "ВЕРХНИЙ УРОВЕНЬ"), (1, "low", "НИЖНИЙ УРОВЕНЬ")):
        ox, oy = 20 + col * pw, head
        T = lambda p: (ox + (p[0] - mx) * S, oy + (My - p[1]) * S)
        # сетка 5 м
        for gx in range(int(mx // 5) * 5, int(Mx) + 1, 5):
            d.line([T((gx, my)), T((gx, My))], fill=(236, 233, 227))
        for gy in range(int(my // 5) * 5, int(My) + 1, 5):
            d.line([T((mx, gy)), T((Mx, gy))], fill=(236, 233, 227))
        d.text((ox + 20, oy + 10), cap, font=font(22, True), fill=INK)
        S_l = [s for s in sp if s["lvl"] == lvl]
        for s in S_l:
            for pl in s["polys"]:
                d.polygon([T(q) for q in pl], fill=fill_of(s), outline=INK)
        for s in S_l:                                    # ещё раз заливка без контура — открытые стыки
            if s["kind"] in ("corr", "hall", "fill") or s["name"].startswith("ниша"):
                for pl in s["polys"]:
                    d.polygon([T(q) for q in pl], fill=fill_of(s))
        for s in S_l:                                    # контур помещений поверх (стены)
            if s["kind"] in ("room", "void") and not s["name"].startswith("ниша"):
                for pl in s["polys"]:
                    d.line([T(q) for q in pl + [pl[0]]], fill=INK, width=2)
        for dr in data["doors"]:
            if dr["lvl"] != lvl: continue
            r = [T(q) for q in dr["rect"]]
            d.polygon(r, fill=CORR)
            d.line([r[0], r[3]], fill=MUTE, width=1); d.line([r[1], r[2]], fill=MUTE, width=1)
        # стены коридоров: расширенная маска прохода минус сам проход и комнаты
        walk = Image.new("L", img.size, 0); dw = ImageDraw.Draw(walk)
        rooms = Image.new("L", img.size, 0); drm = ImageDraw.Draw(rooms)
        for s in S_l:
            tgt = dw if (s["kind"] in ("corr", "hall", "fill") or s["name"].startswith("ниша")) else drm
            for pl in s["polys"]:
                tgt.polygon([T(q) for q in pl], fill=255)
        for dr in data["doors"]:
            if dr["lvl"] == lvl: dw.polygon([T(q) for q in dr["rect"]], fill=255)
        ring = ImageChops.subtract(walk.filter(ImageFilter.MaxFilter(5)), walk)
        ring = ImageChops.subtract(ring, rooms.filter(ImageFilter.MaxFilter(3)))
        img.paste(INK, mask=ring.point(lambda v: 255 if v > 0 else 0))
        for s in S_l:
            nm = NAME.get(s["name"], s["name"])
            if not nm or s["name"].startswith("Жилая"):
                if s["name"].startswith("Жилая"): nm = s["name"].split()[-1]
                else: continue
            c = T(centroid(max(s["polys"], key=len)))
            f = font(15, s["kind"] in ("room",) and not s["name"].startswith("Жилая"))
            d.multiline_text(c, nm, font=f, fill=INK if s["kind"] != "void" else MUTE, anchor="mm", align="center")
        if schema:
            for e in data["edges"]:
                lv = "low" if (e["pts"][0][2] < 2 and e["pts"][-1][2] < 2) else ("up" if e["pts"][0][2] > 2 and e["pts"][-1][2] > 2 else "mix")
                if lv != lvl and lv != "mix": continue
                pts = [T(q) for q in e["pts"]]
                d.line(pts, fill=EDGE, width=3 if e["kind"] in ("corr", "hall", "stair") else 2)
                if e["len"] >= 3:
                    m = pts[len(pts) // 2]
                    d.text((m[0] + 4, m[1] - 9), f"{e['len']:.1f}", font=font(13, True), fill=(150, 60, 40))
            for n in data["nodes"]:
                if n["lvl"] != lvl and n["kind"] != "stair": continue
                if n["kind"] == "stair" and ((n["z"] < 2) != (lvl == "low")): continue
                x, y = T((n["x"], n["y"]))
                r = 5 if n["id"] in data["places"] else 3
                d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 60, 40) if n["id"] in data["places"] else NODE)
        # масштабная линейка 10 м
        x0, y0 = ox + 30, oy + ph - 30
        d.line([(x0, y0), (x0 + 10 * S, y0)], fill=INK, width=3)
        for k in range(0, 11, 5): d.line([(x0 + k * S, y0 - 6), (x0 + k * S, y0 + 6)], fill=INK, width=2)
        d.text((x0 + 10 * S + 8, y0 - 10), "10 м", font=font(16), fill=INK)
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    data = json.load(open(SRC, encoding="utf-8"))
    for schema, fn in ((False, "F1_plan_v3_chisty.png"), (True, "F1_plan_v3_skhema.png")):
        render(data, schema).save(os.path.join(OUT, fn))
        print(os.path.join(OUT, fn))
