"""Сборка карты эксперимента из принятых плиток (gen/final) — ровно, без чёрных рамок и наложений.

  python assemble_map.py            картинки ярусов для просмотра: map_assembled/map_up.jpg, map_low.jpg
  python assemble_map.py proto      слой для интерактивного прототипа: proto/tiles/ (вне git)

Как стыкуется (09.12, после замечаний автора к первой сборке):
1. Плитка вписана в кадр плана (guides.json: cx, cy, rot, w_m) — переносится на холст яруса аффинно.
2. От плитки берётся только то, что она нарисовала: пол + бетонный срез её стен + проходы дверей. Граница — по яркости
   нарисованного среза (тёмная порода генерации отбрасывается), не дальше MAX_WALL от пола по плану.
3. Где срезы двух соседей перекрываются, пиксель отдаётся помещению, чей пол ближе (стена делится посередине).
   Проём между двумя помещениями с плитками — тёмный проход, как нарисовала комната (TILES_LOOK §1); если сосед ещё
   без плитки — в стене просто разрыв (заливка пола в проёме пробовалась 09.12 — серые заплатки поверх косяков).
4. Плитки из REDO (не совпадают с планом или ждут переделки) не берутся — на их месте план без картинки.
"""
import sys, json, math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tiles

PROTO = "proto" in sys.argv
PX = 120 if PROTO else 60                    # пикселей на метр холста
MAX_WALL = 0.75                              # дальше этого от пола своей комнаты плитку не берём, м
THR = 62                                     # яркость среза стены (порода генерации ~35–45)
META = json.load(open(tiles.GUIDE / "guides.json", encoding="utf-8"))
FINAL = tiles.MEDIA / "final"
OUT = tiles.MEDIA.parent / "map_assembled"
FONT = "C:/Windows/Fonts/arial.ttf"

# На переделку (09.12): не совпадают с планом по проверке контура или ждут решения — на карту не идут.
REDO = {
    "Жилая 3": "первая волна (Pro 07.12): сдвиг 12–24 см, дверь не на той стене — заново NB3",
    "Общая зона": "первая волна (Pro 07.12): сдвиг 13–45 см — заново NB3",
    "Коридор жилого блока": "первая волна (Pro 07.12): сдвиг 10–33 см — заново NB3",
    "Аварийный выход": "перенесён в торец узла переходов (AX-C2, автор 09.12) — новая плитка AE-3 (NB3), макет g6bl",
}

TILE = {}
for p in sorted(FINAL.glob("LK-*.png")):
    room = next((r for r in sorted(META, key=len, reverse=True) if p.stem.endswith("_" + r)), None)
    if room and room not in REDO:
        TILE[room] = p
DOORS = {}
for d in tiles.GRAPH["doors"]:
    for n in d["name"].split("|"):
        DOORS.setdefault(n, []).append(d)


def both_tiled(d):
    return all(n in TILE for n in d["name"].split("|"))


def level_frame(lvl):
    sp = [s for s in tiles.GRAPH["spaces"] if s["lvl"] == lvl]
    xs = [x for s in sp for pl in s["polys"] for x, _ in pl]; ys = [y for s in sp for pl in s["polys"] for _, y in pl]
    x0, x1, y0, y1 = min(xs) - 2.0, max(xs) + 2.0, min(ys) - 2.0, max(ys) + 2.0
    return x0, y1, int((x1 - x0) * PX), int((y1 - y0) * PX)


def raster(polys, x0, y1, W, H):
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for pl in polys:
        d.polygon([((x - x0) * PX, (y1 - y) * PX) for x, y in pl], fill=255)
    return np.asarray(im) > 127


def warp(im, name, x0, y1, W, H, resample=Image.BICUBIC):
    """Пиксель холста → мир → пиксель плитки (кадр guides.json, плитка в своём разрешении)."""
    m = META[name]
    s = im.width / m["w"]
    a = math.radians(m["rot"]); ca, sa = math.cos(a), math.sin(a)
    k = m["w"] / m["w_m"] * s
    dx, dy = x0 - m["cx"], y1 - m["cy"]
    A = (ca * k / PX, -sa * k / PX, im.width / 2 + (dx * ca + dy * sa) * k)
    B = (sa * k / PX, ca * k / PX, im.height / 2 - (-dx * sa + dy * ca) * k)
    return im.transform((W, H), Image.AFFINE, (*A, *B), resample)


def stitch(lvl):
    x0, y1, W, H = level_frame(lvl)
    rgb = np.zeros((H, W, 3), np.float32)
    best = np.full((H, W), np.inf, np.float32)
    owner = np.full((H, W), -1, np.int16)
    names = [s["name"] for s in tiles.GRAPH["spaces"] if s["lvl"] == lvl and s["name"] in TILE]
    others = {}
    floors = {s["name"]: raster(s["polys"], x0, y1, W, H) for s in tiles.GRAPH["spaces"]
              if s["lvl"] == lvl and s["kind"] not in ("void", "fill")}
    for i, name in enumerate(names):
        m = META[name]
        src = Image.open(TILE[name]).convert("RGB")
        src = src.resize((src.width, round(m["h"] * src.width / m["w"])), Image.LANCZOS)
        img = np.asarray(warp(src, name, x0, y1, W, H), np.float32)
        inside = np.asarray(warp(Image.new("L", src.size, 255), name, x0, y1, W, H, Image.NEAREST)) > 0
        sp = tiles.SPACE[name]
        floor = raster(sp["polys"], x0, y1, W, H)
        others[lvl] = np.zeros_like(floor)
        for n_, f_ in floors.items():
            if n_ != name: others[lvl] |= f_
        own = floor.copy()
        if sp["kind"] == "room":                       # проём — комнате (если сосед без плитки — в стене просто разрыв)
            own |= raster([d["rect"] for d in DOORS.get(name, []) if both_tiled(d)], x0, y1, W, H)
        dist = ndimage.distance_transform_edt(~own) / PX
        near = dist <= MAX_WALL
        # что нарисовано: пол и светлый срез стен, связанные с полом; тёмная порода отбрасывается
        # порода генерации — тёмная, серая (без цвета) и ровная; всё остальное (бетон, цветные трубы, косяки) — нарисовано
        L = ndimage.gaussian_filter(img.mean(2), 1.5)
        mx, mn = img.max(2), img.min(2)
        sat = ndimage.gaussian_filter((mx - mn) / np.maximum(mx, 1), 1.5)
        std = np.sqrt(np.maximum(ndimage.uniform_filter(img.mean(2) ** 2, 9) - ndimage.uniform_filter(img.mean(2), 9) ** 2, 0))
        rock = (L < THR) & (sat < 0.2) & (std < 9)
        drawn = ~rock & (L > 22) & near & inside
        drawn = ndimage.binary_closing(drawn, iterations=3)
        drawn = ndimage.binary_fill_holes(drawn | (own & inside))
        lab, n = ndimage.label(drawn)
        keep = np.unique(lab[own & inside]); keep = keep[keep > 0]
        drawn = np.isin(lab, keep) & near & inside
        # ровный край: без рваных пор бетона и без тонких оторванных полосок
        drawn = ndimage.binary_opening(drawn, iterations=max(1, round(0.05 * PX)))
        drawn = ndimage.gaussian_filter(drawn.astype(np.float32), 0.04 * PX) > 0.5
        lab, n = ndimage.label(drawn)
        keep = np.unique(lab[own & inside]); keep = keep[keep > 0]
        drawn = np.isin(lab, keep) | (own & inside)
        # на пол чужого помещения (в т. ч. ещё без плитки) не заходим — край открытого конца ровный, по плану
        drawn &= ~(others[lvl] & ~own)
        upd = drawn & (dist < best)
        rgb[upd] = img[upd]; best[upd] = dist[upd]; owner[upd] = i
        print(lvl, name, "ok")
    alpha = ndimage.binary_opening(owner >= 0, iterations=1)
    a = ndimage.gaussian_filter(alpha.astype(np.float32), 0.6)
    return rgb, a, owner, names, (x0, y1, W, H)


def save_view(lvl, rgb, a, frame):
    x0, y1, W, H = frame
    bg = Image.new("RGB", (W, H), (236, 234, 228)); d = ImageDraw.Draw(bg)
    P = lambda x, y: ((x - x0) * PX, (y1 - y) * PX)
    for s in tiles.GRAPH["spaces"]:
        if s["lvl"] != lvl: continue
        for pl in s["polys"]:
            d.polygon([P(x, y) for x, y in pl], fill=(214, 211, 204), outline=(60, 60, 60), width=2)
    out = np.asarray(bg, np.float32) * (1 - a[..., None]) + rgb * a[..., None]
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, int(PX * 0.42))
    for s in tiles.GRAPH["spaces"]:
        if s["lvl"] != lvl or s["name"] in TILE or s["kind"] in ("void", "fill"): continue
        pts = [P(x, y) for pl in s["polys"] for x, y in pl]
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        t = s["name"] + ("\n(переделать)" if s["name"] in REDO else "")
        d.multiline_text((cx, cy), t, font=f, fill=(90, 88, 82), anchor="mm", align="center")
    d.text((PX, PX * 0.5), "ВЕРХНИЙ ЯРУС" if lvl == "up" else "НИЖНИЙ ЯРУС", font=ImageFont.truetype(FONT, int(PX * 0.9)),
           fill=(43, 43, 45))
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / f"map_{lvl}.jpg", quality=92)
    print(OUT / f"map_{lvl}.jpg", im.size)


def save_proto(lvl, rgb, a, frame):
    x0, y1, W, H = frame
    dest = pathlib.Path(__file__).resolve().parent / "proto" / "tiles"
    dest.mkdir(exist_ok=True)
    for old in dest.glob("t*.webp"): old.unlink()          # прежние поштучные плитки
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), "RGBA")
    fn = f"level_{lvl}.webp"
    im.save(dest / fn, quality=88, method=5)
    return {"lvl": lvl, "file": fn, "x0": x0, "y1": y1, "w_m": W / PX, "h_m": H / PX}


if __name__ == "__main__":
    man = []
    for lvl in ("up", "low"):
        rgb, a, owner, names, frame = stitch(lvl)
        if PROTO: man.append(save_proto(lvl, rgb, a, frame))
        else: save_view(lvl, rgb, a, frame)
    if PROTO:
        json.dump({"levels": man, "redo": REDO},
                  open(pathlib.Path(__file__).resolve().parent / "proto" / "tiles" / "tiles.json", "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("прототип: proto/tiles", [m["file"] for m in man])
