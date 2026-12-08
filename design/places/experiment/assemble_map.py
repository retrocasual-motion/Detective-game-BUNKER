"""Сборка карты эксперимента из принятых плиток (gen/final) — для просмотра автором целиком.
  python assemble_map.py [px_на_метр=60] [выход_папка]
  python assemble_map.py proto      плитки для интерактивного прототипа (proto/tiles, вне git)
Каждая плитка: кадр из guides.json (cx, cy, rot, w_m) → мир; берётся пол + полоса стены 0,4 м + проёмы дверей
(как tiles.py cut). Коридоры кладутся снизу, комнаты сверху. Помещения без плитки — серый контур с подписью.
Выход: map_up.png, map_low.png и уменьшенные .jpg рядом."""
import sys, json, math, pathlib, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tiles

PX = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "proto" else 60
OUT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] != "proto" else tiles.MEDIA.parent / "map_assembled")
OUT.mkdir(parents=True, exist_ok=True)
META = json.load(open(tiles.GUIDE / "guides.json", encoding="utf-8"))
FINAL = tiles.MEDIA / "final"
BG = (24, 24, 23)
FONT = "C:/Windows/Fonts/arial.ttf"

# принятая плитка на комнату: имя файла LK-<вид>[_<модель>]_<комната>.png
TILE = {}
for p in sorted(FINAL.glob("LK-*.png")):
    room = next((r for r in sorted(META, key=len, reverse=True) if p.stem.endswith("_" + r)), None)
    if room: TILE[room] = p


def tile_rgba(name, p):
    m = META[name]
    im = Image.open(p).convert("RGB")
    s = im.width / m["w"]
    W, H = im.width, round(m["h"] * s)
    im = im.resize((W, H), Image.LANCZOS)
    a = tiles.room_mask(name, m, 0.4, size=(W, H))
    near = tiles.room_mask(name, m, 0.9, size=(W, H))
    for door in tiles.GRAPH["doors"]:
        if name in door["name"].split("|"):
            # проход двери — только у самой комнаты (иначе дальние проёмы дают оторванные чёрные квадраты)
            a = ImageChops.lighter(a, ImageChops.multiply(tiles.door_pass(door, m, (W, H), name), near))
    a = a.filter(ImageFilter.GaussianBlur(1.2 * s))
    im.putalpha(a)
    return im, s


def place(canvas, x0, y1, name, p):
    """Аффинно кладём плитку: пиксель холста (X, Y) → мир → пиксель плитки."""
    m = META[name]
    im, s = tile_rgba(name, p)
    a = math.radians(m["rot"]); ca, sa = math.cos(a), math.sin(a)
    k = m["w"] / m["w_m"] * s
    # мир: x = x0 + X/PX, y = y1 - Y/PX
    # u = W/2 + ((x-cx)ca + (y-cy)sa)k ; v = H/2 - (-(x-cx)sa + (y-cy)ca)k
    dx, dy = x0 - m["cx"], y1 - m["cy"]
    W2, H2 = im.width / 2, im.height / 2
    A = (ca * k / PX, -sa * k / PX, W2 + (dx * ca + dy * sa) * k)
    B = (sa * k / PX, ca * k / PX, H2 - (-dx * sa + dy * ca) * k)
    layer = im.transform(canvas.size, Image.AFFINE, (*A, *B), Image.BICUBIC)
    canvas.alpha_composite(layer)


def build(lvl):
    sp = [s for s in tiles.GRAPH["spaces"] if s["lvl"] == lvl]
    xs = [x for s in sp for pl in s["polys"] for x, _ in pl]; ys = [y for s in sp for pl in s["polys"] for _, y in pl]
    x0, x1, y0, y1 = min(xs) - 2.5, max(xs) + 2.5, min(ys) - 2.5, max(ys) + 2.5
    Wc, Hc = int((x1 - x0) * PX), int((y1 - y0) * PX)
    canvas = Image.new("RGBA", (Wc, Hc), BG + (255,))
    P = lambda x, y: ((x - x0) * PX, (y1 - y) * PX)
    d = ImageDraw.Draw(canvas)
    missing = []
    for s in sp:                                  # подложка: все помещения светло-серым контуром
        if s["name"] in TILE: continue
        missing.append(s)
        for pl in s["polys"]:
            d.polygon([P(x, y) for x, y in pl], fill=(52, 52, 50, 255), outline=(120, 118, 110, 255), width=max(2, int(PX / 30)))
    order = sorted([s for s in sp if s["name"] in TILE], key=lambda s: 0 if s["kind"] in ("corr", "void", "fill", "hall") else 1)
    for s in order:
        place(canvas, x0, y1, s["name"], TILE[s["name"]])
        print(lvl, "плитка", TILE[s["name"]].name)
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(FONT, max(14, int(PX * 0.42)))
    for s in missing:                             # подписи только у пустых — у готовых комнату видно и так
        pts = [P(x, y) for pl in s["polys"] for x, y in pl]
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        t = s["name"]
        d.text((cx, cy), t, font=f, fill=(200, 196, 186, 255), anchor="mm", stroke_width=2, stroke_fill=(20, 20, 20, 255))
    head = ImageFont.truetype(FONT, int(PX * 0.9))
    d.text((PX, PX * 0.6), "ВЕРХНИЙ ЯРУС" if lvl == "up" else "НИЖНИЙ ЯРУС", font=head, fill=(220, 216, 206, 255))
    out = OUT / f"map_{lvl}.png"
    canvas.convert("RGB").save(out)
    sm = canvas.convert("RGB"); sm.thumbnail((3000, 3000), Image.LANCZOS); sm.save(OUT / f"map_{lvl}.jpg", quality=90)
    print(out, canvas.size, "без плитки:", ", ".join(s["name"] for s in missing))


def export_proto(ppm=160):
    """Плитки для прототипа proto/ (слой картинок под фишками): WebP с прозрачностью + tiles.json. Вне git."""
    dest = pathlib.Path(__file__).resolve().parent / "proto" / "tiles"
    dest.mkdir(exist_ok=True)
    man = []
    for name, p in TILE.items():
        m = META[name]
        im, _ = tile_rgba(name, p)
        im = im.resize((round(m["w_m"] * ppm), round(m["h_m"] * ppm)), Image.LANCZOS)
        fn = f"t{list(META).index(name):02d}.webp"
        im.save(dest / fn, quality=88, method=5)
        kind = tiles.SPACE[name]["kind"]
        man.append({"room": name, "file": fn, "src": p.name, "lvl": m["lvl"], "cx": m["cx"], "cy": m["cy"], "rot": m["rot"],
                    "w_m": m["w_m"], "h_m": m["h_m"], "z": 0 if kind in ("corr", "void", "fill", "hall") else 1})
    man.sort(key=lambda t: t["z"])
    json.dump(man, open(dest / "tiles.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("прототип:", dest, len(man), "плиток")


if "proto" in sys.argv:
    export_proto()
else:
    for lvl in ("up", "low"):
        build(lvl)
