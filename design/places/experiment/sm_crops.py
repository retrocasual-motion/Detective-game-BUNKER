"""SM-B: вырезки макета для генерации — бетон только на срезе стен, дальше тёмная порода (как у принятых плиток).

В Blender массив сверху — один ровный серый (свечение). Здесь по плану v3 (bunker_graph_v3.json) строится маска
«помещения + стена WALL_M», серое вне её становится породой. Вход и выход:
  E:/Projects/bunker-media/places/experiment/sm/crop/<имя>.png + crops.json → sm/crop_nb/<имя>.png
  и sm/crop_key/<имя>.png — тот же кадр, верх стен пурпурный (ключ для сшивки, SM3)
Запуск: python design/places/experiment/sm_crops.py [имя …]   (без имён — все вырезки из crops.json)
"""
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

SM = Path("E:/Projects/bunker-media/places/experiment/sm")
HERE = Path(__file__).resolve().parent
G = json.load(open(HERE / "bunker_graph_v3.json", encoding="utf-8"))
WALL_M = 0.34
ROCK = (30, 30, 29)
KEY = (255, 0, 255)


def world_to_px(f, W, H):
    s = f["w_m"] / W; u = (math.cos(f["rot"]), math.sin(f["rot"])); v = (-u[1], u[0])
    def P(p):
        dx, dy = p[0] - f["cx"], p[1] - f["cy"]
        return (W / 2 + (dx * u[0] + dy * u[1]) / s, H / 2 - (dx * v[0] + dy * v[1]) / s)
    return P, s


def process(name, f):
    im = Image.open(SM / "crop" / f"{name}.png").convert("RGB"); W, H = im.size
    P, s = world_to_px(f, W, H)
    r = max(1, round(WALL_M / s))
    m = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(m)
    for sp in G["spaces"]:
        if sp["lvl"] != f["lvl"]: continue
        for pl in sp["polys"]:
            pts = [P(q) for q in pl]
            dr.polygon(pts, fill=255)
            dr.line(pts + [pts[0]], fill=255, width=2 * r, joint="curve")
    near = np.array(m) > 0
    a = np.asarray(im).astype(np.int16)
    # серый верх массива — ровный цвет свечения; берём моду по краю кадра (там только массив)
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    vals, cnt = np.unique(edge.reshape(-1, 3), axis=0, return_counts=True)
    top = vals[cnt.argmax()]
    flat = (np.abs(a - top).max(axis=2) <= 6)
    out = a.copy(); out[flat & ~near] = ROCK
    (SM / "crop_nb").mkdir(exist_ok=True)
    Image.fromarray(out.astype(np.uint8)).save(SM / "crop_nb" / f"{name}.png")
    # ключ (SM3): верх стен — сплошной пурпурный, генератор сохраняет его, сшивка заменяет ровно его на бетон
    key = out.copy(); key[flat & near] = KEY
    (SM / "crop_key").mkdir(exist_ok=True)
    Image.fromarray(key.astype(np.uint8)).save(SM / "crop_key" / f"{name}.png")
    print(name, "верх", tuple(int(x) for x in top), "стена", r, "пикс.")


if __name__ == "__main__":
    meta = json.load(open(SM / "crops.json", encoding="utf-8"))
    names = sys.argv[1:] or [k for k in meta if not k.startswith("overview")]
    for n in names: process(n, meta[n])
