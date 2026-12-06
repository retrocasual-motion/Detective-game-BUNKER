"""Листы кадров дела и точки съёмки на плане (после bunker_blockout.py ... v21 plan cams и annotate_plan.py).
python design/blender/case_cams_sheet.py [папка]  ->  cams_sheet_*.jpg, cams_plan_*.jpg в places_v2_1/
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "E:/Projects/bunker-media/blender/places_v2_1"
cams = json.load(open(os.path.join(OUT, "cams.json"), encoding="utf-8"))
meta = json.load(open(os.path.join(OUT, "plan_meta.json")))
F = "C:/Windows/Fonts/arial.ttf"; FB = "C:/Windows/Fonts/arialbd.ttf"
f13, f15, fb17, fb26 = (ImageFont.truetype(F, 13), ImageFont.truetype(F, 15), ImageFont.truetype(FB, 17),
                        ImageFont.truetype(FB, 26))
COLOR = {"Дэн": (235, 150, 60), "эксперт": (90, 190, 220), "контроль": (170, 170, 170)}
BG, FG, DIM = (36, 34, 31), (240, 236, 228), (190, 184, 172)

def n(v): return f"{v:.1f}".replace(".", ",")

def caption(c):
    h = c["cam_h"]; where = "над ступенью марша" if 0.0 < c["floor"] < 4.0 else "над полом"
    lens = f"{c['lens']:g} мм".replace('.', ',') + f" ({c['eq']} мм экв., {c['hfov']}° по ширине)"
    l1 = f"{c['id']} · {c['who']} · {c['when']}"
    if len(l1) > 60: l1 = l1[:58] + "…"
    l2 = f"{'мыльница класса W210' if c['dev'] == 'W210' else 'зеркалка класса D300'}, {lens}"
    l3 = f"{c['pose']}; камера {n(h)} м {where}; до цели {n(c['dist'])} м" + (f"; крен {c['roll']:g}°" if c["roll"] else "")
    bad = [r for r in c["req"] if r[1] != "видно"] + [r for r in c["rel"] if not r[3]]
    l4 = "+ всё, что названо в тексте кадра, видно" if not bad else "! " + "; ".join(
        (f"{'рама двери' if r[0].startswith('fr_') else r[0]} — {r[1]}" if len(r) == 4 and isinstance(r[1], str) and r[1] in ("краем", "НЕ ВИДНО", "нет объекта")
         else f"{r[0]} {r[1].split('_')[-1]}: нет") for r in bad)
    return l1, l2, l3, l4, not bad

def wrap(d, text, font, w):
    out, cur = [], ""
    for word in text.split(" "):
        test = (cur + " " + word).strip()
        if d.textlength(test, font=font) > w - 4 and cur: out.append(cur); cur = word
        else: cur = test
    return out + [cur]

def sheet(ids, name, title, cols=3, tw=560):
    sel = [c for c in cams if c["id"].split("-")[0] in ids]
    th = int(tw * 3 / 4); cap = 116; pad = 14
    rows = math.ceil(len(sel) / cols)
    W = pad + cols * (tw + pad); H = 60 + rows * (th + cap + pad)
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.text((pad, 16), title, fill=FG, font=fb26)
    for k, c in enumerate(sel):
        x = pad + (k % cols) * (tw + pad); y = 60 + (k // cols) * (th + cap + pad)
        fr = Image.open(os.path.join(OUT, "cams", f"{c['id']}.jpg")).convert("RGB")
        fr.thumbnail((tw, th)); im.paste(fr, (x + (tw - fr.width) // 2, y + (th - fr.height) // 2))
        l1, l2, l3, l4, ok = caption(c)
        d.rectangle((x, y, x + 6, y + th), fill=COLOR.get(c["who"], DIM))
        d.text((x, y + th + 6), l1, fill=FG, font=fb17)
        d.text((x, y + th + 28), l2, fill=DIM, font=f13)
        yy = y + th + 46
        for line in wrap(d, l3, f13, tw)[:2]:
            d.text((x, yy), line, fill=DIM, font=f13); yy += 17
        for line in wrap(d, l4, f13, tw)[:2]:
            d.text((x, yy), line, fill=(150, 210, 140) if ok else (240, 120, 100), font=f13); yy += 17
    im.save(os.path.join(OUT, name), quality=88)

sheet({"24"}, "cams_sheet_24.jpg", "Камера инженера Дэна (24): 11 кадров + контроль 24-02к (та же поза на восточной лестнице)")
sheet({"22"}, "cams_sheet_22.jpg", "Фототаблица эксперта бюро (22), 28.10: 12 кадров", cols=4, tw=480)
sheet({"39", "50"}, "cams_sheet_39_50.jpg", "Медкабинет (39) и стойка радиопоста (50), эксперт бюро, 28.10", cols=4, tw=480)

lay = json.load(open(os.path.join(OUT, "layout.json"), encoding="utf-8"))
ZC = {"live": (201, 168, 94), "work": (79, 143, 150), "serv": (142, 142, 102), "corr": (185, 178, 166), "out": (150, 146, 138)}
SX = lay["sx"]
SHAFT = (SX - 0.15, SX + 7.5, -1.5, 1.5)

def region(lvl, x0, x1, y0, y1, ppm, title, fname, inset=False):
    W, H = int((x1 - x0) * ppm), int((y1 - y0) * ppm) + 70
    im = Image.new("RGB", (W, H), (88, 84, 77)); d = ImageDraw.Draw(im)
    P = lambda x, y: ((x - x0) * ppm, (y1 - y) * ppm + 50)
    R = lambda a, b, c, e: (P(a, e), P(b, c))
    for sp in lay["spaces"]:
        name, l, a, b, c, e, z = sp[:7]
        if l != lvl: continue
        d.rectangle(R(a, b, c, e), fill=ZC.get(z, (170, 165, 155)))
    for name, a, b, c, e in lay["voids"]:
        if "вост" in name:
            d.rectangle(R(a, b, c, e), fill=(60, 60, 62) if lvl == "up" else (176, 172, 164))
            if lvl == "up": d.rectangle(R(SX, SX + 1.5, -1.5, 1.5), fill=(120, 124, 128))      # площадка
            for k in range(21):                                                               # марш
                xx = SX + 1.5 + k * 4.45 / 20
                d.line((P(xx, -1.5), P(xx, -0.6)), fill=(205, 205, 200), width=1)
            d.rectangle(R(SX + 1.5, SX + 5.95, -1.5, -0.6), outline=(230, 230, 225), width=2)
        elif lvl == "up" or True:
            d.rectangle(R(a, b, c, e), fill=(150, 150, 120))
            for k in range(25):
                xx = a + k * 6.9 / 24
                d.line((P(xx, c + 0.2), P(xx, e - 0.1)), fill=(200, 200, 185), width=1)
    for l, x, y, ax, w, z in lay["doors"]:
        if l != lvl: continue
        a, b, c, e = (x - w / 2, x + w / 2, y - 0.45, y + 0.45) if ax == "x" else (x - 0.45, x + 0.45, y - w / 2, y + w / 2)
        d.rectangle(R(a, b, c, e), fill=(214, 208, 196))
    for room, nm, a, b, c, e, z0, z1 in lay["furn"]:
        rl = next((s[1] for s in lay["spaces"] if s[0] == room), None)
        if rl != lvl or nm in ("ковёр",): continue
        d.rectangle(R(a, b, c, e), outline=(45, 43, 40), width=1)
    if lvl == "low":   # тело 13.10 и обломки — для ориентира
        d.line((P(27.62, 0.62), P(29.45, 0.12)), fill=(200, 60, 50), width=max(3, int(ppm * 0.3)))
        d.line((P(28.7, 1.3), P(29.77, 1.32), P(31.1, 0.9)), fill=(210, 120, 110), width=max(2, int(ppm * 0.05)))
    placed = []
    for c in cams:
        if c["lvl"] != lvl: continue
        (x, y, _), (tx, ty, _) = c["pos"], c["tgt"]
        if not (x0 <= x <= x1 and y0 <= y <= y1): continue
        in_shaft = SHAFT[0] <= x <= SHAFT[1] and SHAFT[2] <= y <= SHAFT[3]
        small = in_shaft and not inset
        col = COLOR.get(c["who"], DIM)
        p0 = P(x, y); a = math.atan2(ty - y, tx - x); L = (1.2 if inset else 1.6)
        if math.hypot(tx - x, ty - y) > 0.05 and not small:
            for da in (-1, 1):
                b = a + da * math.radians(c["hfov"] / 2)
                d.line((p0, P(x + L * math.cos(b), y + L * math.sin(b))), fill=col, width=2)
        elif not small:
            d.ellipse((p0[0] - 13, p0[1] - 13, p0[0] + 13, p0[1] + 13), outline=col, width=2)   # камера вниз
        r = 4 if small else 7
        d.ellipse((p0[0] - r, p0[1] - r, p0[0] + r, p0[1] + r), fill=col, outline=(20, 20, 20))
        if small: continue
        tw_ = d.textlength(c["id"], font=f15) + 8
        for ox, oy in ((10, -26), (10, 8), (-tw_ - 10, -26), (-tw_ - 10, 8), (10, -50), (-tw_ - 10, -50), (10, 32), (-tw_ - 10, 32)):
            box_ = (p0[0] + ox, p0[1] + oy, p0[0] + ox + tw_, p0[1] + oy + 20)
            if not any(not (box_[2] < q[0] or box_[0] > q[2] or box_[3] < q[1] or box_[1] > q[3]) for q in placed): break
        placed.append(box_)
        d.rectangle(box_, fill=(30, 28, 25))
        d.text((box_[0] + 4, box_[1] + 1), c["id"], fill=col, font=f15)
    d.rectangle((0, 0, W, 44), fill=BG)
    d.text((14, 8), title, fill=FG, font=fb26 if W > 900 else fb17)
    d.rectangle((0, H - 22, W, H), fill=BG)
    d.text((10, H - 20), "оранжевый — Дэн (мыльница 30 мм экв.), голубой — эксперт (зеркалка), серый — контроль; лучи — угол зрения по ширине; "
           "кружок — камера смотрит вниз; 1 клетка шкалы = 1 м" if W > 1300 else "оранжевый — Дэн, голубой — эксперт; лучи — угол зрения",
           fill=DIM, font=f13)
    for k in range(int(x1 - x0) + 1):   # шкала метров по верхнему краю
        xx = k * ppm
        d.line((xx, 44, xx, 50), fill=DIM)
    im.save(os.path.join(OUT, fname), quality=92)

region("up", 13.5, 34.0, -9.6, 6.5, 70, "Верхний уровень, восток: кабинет, служебный коридор, площадка", "cams_plan_1_up_east.jpg")
region("up", 24.6, 33.8, -1.9, 1.9, 160, "Шахта восточной лестницы — верхний уровень (площадка 13.10 и 28.10)", "cams_plan_2_up_shaft.jpg", inset=True)
region("low", 21.0, 34.0, -7.8, 5.8, 90, "Нижний уровень, восток: подножие, узел связи, радиопост", "cams_plan_3_low_east.jpg")
region("low", 24.6, 33.8, -1.9, 1.9, 160, "Шахта восточной лестницы — подножие (тело — красным)", "cams_plan_4_low_shaft.jpg", inset=True)
region("up", -25.0, -4.5, -10.3, 0.6, 65, "Верхний уровень, запад: медкабинет и общая лестница", "cams_plan_5_up_west.jpg")
region("low", -10.5, 2.5, -7.5, -0.8, 80, "Нижний уровень: техническая", "cams_plan_6_low_tech.jpg")
print("ok")
