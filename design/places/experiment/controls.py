"""Карты для контроль-сети (ControlNet) из высоты Blender (design/blender/experiment_room_controls.py).

  python controls.py <комната> [<комната> …]
Вход:  gen/control/<комната>_height.png (16 бит), камера = опора gen/guide.
Выход: gen/control/<комната>_depth.png — глубина: пол тёмный, мебель светлее по высоте, стены белые;
       всё вне комнаты и её проёмов — сплошная стена (на карте остаётся только комната, соседей нет);
       проём — пол насквозь через толщу стены (как правило V1: проём без полотна).
       gen/control/<комната>_lines.png — контуры той же высоты (белые линии на чёрном) для canny/lineart.
"""
import sys, pathlib
import numpy as np
from PIL import Image, ImageFilter, ImageChops
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tiles

C = tiles.MEDIA / "control"


def build(name):
    import json
    m = json.load(open(tiles.GUIDE / "guides.json", encoding="utf-8"))[name]
    h = np.asarray(Image.open(C / f"{name}_height.png")).astype(np.float32)
    h = h / 65535.0 if h.max() > 255 else h / 255.0
    floor = np.asarray(tiles.room_mask(name, m, 0)) > 0
    void = np.asarray(tiles.room_mask(name, m, 0.03)) > 0
    doors = np.zeros_like(void)
    for d in tiles.GRAPH["doors"]:
        if name in d["name"].split("|"):
            doors |= np.asarray(tiles.door_pass(d, m, (m["w"], m["h"]), name)) > 0
    lvl_floor = float(np.median(h[floor]))
    out = np.where(void, h, 1.0)
    out = np.where(doors, lvl_floor, out)            # проём — пол насквозь (и порог/полотно в нём убраны)
    # нормировка: пол → 0,12, верх стены → 1 (мебель между ними по высоте)
    d = np.clip((out - lvl_floor) / (1.0 - lvl_floor), 0, 1) * 0.88 + 0.12
    dep = Image.fromarray((d * 255).astype(np.uint8))
    dep.save(C / f"{name}_depth.png")
    e = dep.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 6 else 0).filter(ImageFilter.MaxFilter(3))
    e.save(C / f"{name}_lines.png")
    print("control", name, dep.size, "floor", round(lvl_floor, 3))


if __name__ == "__main__":
    for n in sys.argv[1:]:
        build(n)
