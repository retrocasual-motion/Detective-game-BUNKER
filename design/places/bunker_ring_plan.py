"""Эскиз плана «Кольцо» v3 по модели ring_model.py (без Blender): оба уровня, мебель, двери, таблица маршрутов.
Запуск: python design/places/bunker_ring_plan.py [путь_к_FURN.json] → .preview/bunker-places-v2/60_plan_kolco_v3.png
Мебель берётся из layout.json Blender (furn) или из выгрузки furn3; без неё — план без мебели."""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ring_model as R

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, ".preview", "bunker-places-v2")
ZC = {"work": (46, 128, 124), "live": (214, 120, 40), "serv": (164, 76, 52), "stair": (70, 70, 74)}
BG = (243, 240, 233)
SHORT = {"Общая зона": "Общий зал", "Верхний коридор": "B", "Восточный служебный коридор": "C", "Поворот": "",
         "Коридор жилого блока": "A", "Тоннель к порталу (BP1)": "тоннель к порталу", "Нижний коридор": "E",
         "Западная галерея": "G", "Узел переходов": "F", "Кабинет руководителя": "Кабинет\nруковод.",
         "Комната анкет": "Анкеты", "Хоз. помещение": "Хоз.", "Кабинет координатора": "Координ.",
         "Машинный зал (агрегаты)": "Машинный зал", "Холодный склад": "Хол.\nсклад", "Аварийный выход": "Авар.",
         "Общая лестница (верх)": "", "Проём общей лестницы": "общая\nлестница", "Общая лестница (низ)": "общая\nлестница",
         "Площадка": "площадка", "Шахта (подножие)": "подножие", "стык лестницы и F": "", "ниша С": "", "ниша Ю": "",
         "Радиопост": "Радио-\nпост", "Медкабинет": "Мед-\nкабинет", "Склад мед.": "Склад\nмед."}


def tint(c, k): return tuple(int(BG[i] + (c[i] - BG[i]) * k) for i in range(3))


def font(n, b=False):
    return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if b else "C:/Windows/Fonts/arial.ttf", n)


def draw(md, FW, fname):
    S = 16
    allp = [q for s in md["M"].values() for pl in s.polys for q in pl]
    mx, Mx = min(q[0] for q in allp) - 2, max(q[0] for q in allp) + 2
    my, My = min(q[1] for q in allp) - 2, max(q[1] for q in allp) + 2
    pw, ph = int((Mx - mx) * S), int((My - my) * S)
    rows = R.route_table(md)
    head, foot = 120, 90 + 30 * (len(rows) + 1)
    img = Image.new("RGB", (pw * 2 + 60, ph + head + foot), BG); d = ImageDraw.Draw(img)
    d.text((30, 16), "План «Кольцо» v3: все помещения — секторы кольца; прямые только F, поворот, лестницы и шахта",
           font=font(30, True), fill=(30, 30, 30))
    d.text((30, 60), "Жилой коридор 2,4 м, жилые сомкнуты общими стенами (WG-1), комнаты меньше по иерархии (SZ-B). Радиопост — между концом G и "
           "шахтой, окно в стене шахты (A-223). Время: маршруты по новой геометрии против v2.1 (3 м/с).", font=font(17), fill=(70, 70, 70))
    for k, (lvl, ttl) in enumerate([("up", "ВЕРХНИЙ уровень"), ("low", "НИЖНИЙ уровень (под верхним)")]):
        ox, oy = 20 + k * (pw + 20), head
        T = lambda q: (ox + (q[0] - mx) * S, oy + (My - q[1]) * S)
        d.rectangle([ox, oy, ox + pw, oy + ph], outline=(200, 195, 185))
        d.text((ox + 12, oy + 8), ttl, font=font(20, True), fill=(40, 40, 40))
        other = "low" if lvl == "up" else "up"
        for s in md["M"].values():
            if s.lvl == other:
                for pl in s.polys: d.line([T(q) for q in pl] + [T(pl[0])], fill=(216, 211, 202), width=1)
        order = {"room": 0, "hall": 1, "corr": 2, "fill": 2, "void": 3}
        for s in sorted([s for s in md["M"].values() if s.lvl == lvl], key=lambda s: order[s.kind]):
            col = ZC[s.zone]
            fill = {"room": tint(col, .28), "hall": tint(col, .40), "corr": tint(col, .78), "fill": (120, 120, 124),
                    "void": (120, 120, 124)}[s.kind]
            for pl in s.polys: d.polygon([T(q) for q in pl], fill=fill)
            if s.kind != "fill":
                for pl in s.polys: d.line([T(q) for q in pl] + [T(pl[0])], fill=tint(col, 1.0) if s.kind != "void" else (50, 50, 54), width=2)
        if s.name == "Общая зона": pass
        for f in FW:
            if md["M"][f[0]].lvl != lvl: continue
            d.polygon([T(q) for q in f[2]], fill=(150, 140, 126) if f[1] != "ковёр" else (222, 205, 170), outline=(90, 84, 76))
        for dr in md["D"]:
            if dr.lvl != lvl: continue
            rc = dr.rect(depth=0.5)
            d.polygon([T(q) for q in rc], fill=(255, 255, 255), outline=(20, 20, 20))
        for s in md["M"].values():
            if s.lvl != lvl: continue
            lab = SHORT.get(s.name, s.name.replace("Жилая ", "Ж"))
            if not lab: continue
            pl = max(s.polys, key=len)
            cx = sum(q[0] for q in pl) / len(pl); cy = sum(q[1] for q in pl) / len(pl)
            q = T((cx, cy)); fs = 16 if s.kind == "corr" else 12
            bb = d.multiline_textbbox((0, 0), lab, font=font(fs, True), align="center")
            d.multiline_text((q[0] - (bb[2] - bb[0]) / 2, q[1] - (bb[3] - bb[1]) / 2), lab, font=font(fs, True), fill=(20, 20, 20), align="center")
        if lvl == "low":   # окно поста в стене шахты
            w0, w1 = md["maps"]["Sh"].P(26 + 6.35, -1.65), md["maps"]["Sh"].P(26 + 7.15, -1.65)
            d.line([T(w0), T(w1)], fill=(20, 90, 200), width=5)
        d.line([ox + 20, oy + ph - 20, ox + 20 + 10 * S, oy + ph - 20], fill=(30, 30, 30), width=3)
        d.text((ox + 20, oy + ph - 44), "10 м", font=font(14), fill=(30, 30, 30))
    lx, ly = 30, head + ph + 14
    for i, (z, t) in enumerate([("work", "рабочая — бирюза"), ("live", "жилая — оранжевый"), ("serv", "служебная — терракота")]):
        d.rectangle([lx + i * 290, ly, lx + i * 290 + 26, ly + 18], fill=tint(ZC[z], .8))
        d.text((lx + i * 290 + 34, ly - 1), t, font=font(16), fill=(30, 30, 30))
    d.line([lx + 880, ly + 9, lx + 910, ly + 9], fill=(20, 90, 200), width=5)
    d.text((lx + 918, ly - 1), "окно радиопоста в стене шахты; белые прямоугольники — двери", font=font(16), fill=(30, 30, 30))
    ty = ly + 36
    cols = [30, 460, 570, 680, 780, 880]
    for x, t in zip(cols, ["Маршрут (3 м/с)", "v2.1, м", "v3, м", "Δ м", "Δ с", "кто / якорь"]):
        d.text((x, ty), t, font=font(16, True), fill=(30, 30, 30))
    for i, r in enumerate(rows):
        y = ty + 28 + i * 30
        colr = (170, 40, 30) if abs(r[4]) > 1.0 else (30, 30, 30)
        for x, t in zip(cols, [r[1], f"{r[2]:.1f}", f"{r[3]:.1f}", f"{r[4]:+.1f}", f"{r[4] / R.SPEED:+.1f}", r[5] or ""]):
            d.text((x, y), t, font=font(15), fill=colr)
    os.makedirs(OUT, exist_ok=True)
    img.save(os.path.join(OUT, fname))
    return os.path.join(OUT, fname)


if __name__ == "__main__":
    md = R.model()
    FW = []
    if len(sys.argv) > 1:
        FW = R.furn_world(md, [tuple(f) for f in json.load(open(sys.argv[1], encoding="utf-8"))])
    print(draw(md, FW, "60_plan_kolco_v3.png"))
