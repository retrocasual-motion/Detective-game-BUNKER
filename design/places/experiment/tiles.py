"""Плитки карты эксперимента (GR-B): опора из Blender → генерация → проверка → сборка на план.

  python tiles.py prep            опоры: всё за пределами комнаты (с толщиной стен) — тёмная порода, как на референсах
  python tiles.py check <папка>   наложение генерации на опору: мебель и стены не уехали? (картинки *_check.jpg)

Опоры и guides.json делает design/blender/experiment_room_guides.py. Пересчёт мир ↔ пиксели — функция to_px:
камера над (cx, cy), повёрнута на rot, PX пикселей на метр.
"""
import json, math, sys, pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ROOT = pathlib.Path(__file__).resolve().parents[3]
MEDIA = pathlib.Path("E:/Projects/bunker-media/places/experiment/gen")
GUIDE = MEDIA / "guide"
GRAPH = json.load(open(ROOT / "design/places/experiment/bunker_graph_v3.json", encoding="utf-8"))
SPACE = {s["name"]: s for s in GRAPH["spaces"]}
PX = 80
WALL = 0.45       # сколько стены оставить вокруг пола, м
ROCK = (38, 37, 34)


def to_px(m):
    a = math.radians(m["rot"]); ca, sa = math.cos(a), math.sin(a)
    k = m["w"] / m["w_m"]
    def f(x, y):
        u = (x - m["cx"]) * ca + (y - m["cy"]) * sa
        v = -(x - m["cx"]) * sa + (y - m["cy"]) * ca
        return (m["w"] / 2 + u * k, m["h"] / 2 - v * k)
    return f, k


def room_mask(name, m, grow_m=0.0, size=None):
    f, k = to_px(m)
    W, H = size or (m["w"], m["h"])
    sx, sy = W / m["w"], H / m["h"]
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for pl in SPACE[name]["polys"]:
        d.polygon([(f(x, y)[0] * sx, f(x, y)[1] * sy) for x, y in pl], fill=255)
    if grow_m > 0:
        r = int(grow_m * k * sx) | 1
        im = im.filter(ImageFilter.MaxFilter(r * 2 + 1))
    return im


def prep():
    meta = json.load(open(GUIDE / "guides.json", encoding="utf-8"))
    out = MEDIA / "prep"; out.mkdir(exist_ok=True)
    for name, m in meta.items():
        g = Image.open(GUIDE / f"{name}.png").convert("RGB")
        # оставить: пол комнаты, стену вокруг (только тёмный срез, без пола соседей) и проёмы её дверей
        f, k = to_px(m)
        floor = room_mask(name, m, 0.06)
        dark = g.convert("L").point(lambda v: 255 if v < 70 else 0)
        wall = ImageChops.multiply(room_mask(name, m, WALL), dark)
        doors = Image.new("L", g.size, 0); dd = ImageDraw.Draw(doors)
        for d in GRAPH["doors"]:
            if name in d["name"].split("|"):
                dd.polygon([f(x, y) for x, y in d["rect"]], fill=255)
        keep = ImageChops.lighter(ImageChops.lighter(floor, wall), doors).filter(ImageFilter.GaussianBlur(1.2))
        rock = Image.new("RGB", g.size, ROCK)
        Image.composite(g, rock, keep).save(out / f"{name}.png")
        print("prep", name, g.size)


def check(folder):
    meta = json.load(open(GUIDE / "guides.json", encoding="utf-8"))
    folder = pathlib.Path(folder)
    for p in sorted(folder.glob("*.png")):
        name = next((n for n in meta if p.stem.endswith(n) or n in p.stem), None)
        if not name: continue
        m = meta[name]
        gen = Image.open(p).convert("RGB").resize((m["w"], m["h"]), Image.LANCZOS)
        g = Image.open(MEDIA / "prep" / f"{name}.png").convert("RGB")
        # контуры опоры (мебель и стены) поверх генерации голубой линией
        edges = g.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 28 else 0)
        line = Image.new("RGB", g.size, (60, 220, 255))
        ov = Image.composite(line, gen, edges)
        ov.save(folder / f"{p.stem}_check.jpg", quality=88)
        print("check", p.name)


def cut(folder, dest):
    """Генерация → плитка для карты: размер опоры, прозрачность вне комнаты (пол + её стены), tiles.json для td.html."""
    meta = json.load(open(GUIDE / "guides.json", encoding="utf-8"))
    folder, dest = pathlib.Path(folder), pathlib.Path(dest)
    tj = dest / "tiles.json"
    tiles = json.load(open(tj, encoding="utf-8")) if tj.exists() else {}
    for p in sorted(folder.glob("LK-*_*.png")):
        look, model, name = p.stem.split("_", 2)
        if name not in meta: continue
        m = meta[name]
        gen = Image.open(p).convert("RGB").resize((m["w"], m["h"]), Image.LANCZOS)
        a = room_mask(name, m, WALL).filter(ImageFilter.GaussianBlur(1.2))
        gen.putalpha(a)
        fn = f"tile_{look}_{model}_{list(meta).index(name)}.png"
        gen.save(dest / fn)
        tiles[f"{look}_{model}_{name}"] = {**m, "file": fn, "look": look, "model": model, "room": name}
        print("tile", fn, name)
    json.dump(tiles, open(tj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    {"prep": lambda: prep(), "check": lambda: check(sys.argv[2]), "cut": lambda: cut(sys.argv[2], sys.argv[3])}[sys.argv[1]]()
