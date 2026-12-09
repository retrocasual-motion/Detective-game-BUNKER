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
WALL = 1.7        # сколько стены оставить вокруг пола, м (стены бункера до 1,6 м; берётся только тёмный срез)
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
    r = grow_m * k * sx
    for pl in SPACE[name]["polys"]:
        pts = [(f(x, y)[0] * sx, f(x, y)[1] * sy) for x, y in pl]
        d.polygon(pts, fill=255)
        if r > 0:   # расширение контура с острыми углами (автор 08.12: скруглённые углы читались как «овальная маска»)
            d.polygon(mitre_offset(pts, r), fill=255)
            d.line(pts + [pts[0]], fill=255, width=int(2 * r))   # подстраховка на вогнутых участках
    return im


def mitre_offset(pts, r, limit=3.0):
    """Контур, сдвинутый наружу на r, углы — острые (митра), слишком острые — срезаны на limit·r."""
    import numpy as np
    P = np.array(pts, float)
    P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]]
    n = len(P)
    area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    sgn = 1 if area > 0 else -1          # в координатах картинки (y вниз): нормаль наружу по знаку площади
    out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        e1, e2 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b)
        n1, n2 = sgn * np.array([e1[1], -e1[0]]), sgn * np.array([e2[1], -e2[0]])
        m = n1 + n2; mn = np.linalg.norm(m)
        if mn < 1e-6:
            out.append(tuple(b + n1 * r)); continue
        m /= mn; cos = float(np.dot(m, n1))
        L = r / max(cos, 1e-6)
        if L > limit * r:                 # срез вместо длинного шипа
            out += [tuple(b + n1 * r), tuple(b + n2 * r)]
        else:
            out.append(tuple(b + m * L))
    return out


def keep_mask(name, m, g):
    """Пол комнаты + её стены (только тёмный срез массива, без пола соседей; стены бункера до 1,6 м) + проёмы её дверей."""
    f, k = to_px(m)
    floor = room_mask(name, m, 0.06)
    dark = g.convert("L").point(lambda v: 255 if v < 70 else 0)
    wall = ImageChops.multiply(room_mask(name, m, WALL), dark)
    doors = Image.new("L", g.size, 0); dd = ImageDraw.Draw(doors)
    for d in GRAPH["doors"]:
        if name in d["name"].split("|"):
            if DOOR_MODE == "R":
                doors = ImageChops.lighter(doors, door_pass(d, m, g.size, name)); continue
            dd.polygon(door_rect_long(d, 0.8, m) if DOOR_MODE == "N" else [f(x, y) for x, y in d["rect"]], fill=255)
    return ImageChops.lighter(ImageChops.lighter(floor, wall), doors).filter(ImageFilter.GaussianBlur(1.2))


def paint_guide_R(g, name, m):
    """R-A (автор 08.12): верный ответ — сразу в опоре, чтобы «повторить один в один» копировал нужное.
    Проём — как V1 (картинка 111): тёмный разрыв на всю толщину стены, тонкая рамка цвета зоны, без полотна.
    Лампы — светлые кружки у стен там, где они стоят (у комнат в 3D ламп нет; места — shape_words.lamp_points)."""
    from tile_rooms import ROOMS
    import shape_words
    f, k = to_px(m)
    col = ZCOL.get(SPACE[name]["zone"], (150, 120, 90))
    gaps = Image.new("L", g.size, 0)
    for d in GRAPH["doors"]:
        if name in d["name"].split("|"):
            gaps = ImageChops.lighter(gaps, door_pass(d, m, g.size, name))
    ring = ImageChops.subtract(room_mask(name, m, 0.55), room_mask(name, m, 0))   # толща стены у этой комнаты
    gaps = ImageChops.multiply(gaps, ImageChops.lighter(ring, room_mask(name, m, 0)))
    gaps = ImageChops.subtract(gaps, room_mask(name, m, 0))
    frame = ImageChops.subtract(gaps.filter(ImageFilter.MaxFilter(7)), gaps)
    frame = ImageChops.multiply(frame, ImageChops.subtract(room_mask(name, m, 0.5), room_mask(name, m, 0.02)))  # только косяки
    g.paste(col, (0, 0), frame)
    g.paste((14, 13, 12), (0, 0), gaps)
    light = ROOMS.get(name, {}).get("light", "")
    pts = shape_words.lamp_points(name, light, m)
    if pts:
        glow = Image.new("L", g.size, 0); gd = ImageDraw.Draw(glow); r = 0.5 * k
        for x, y in pts: gd.ellipse((x - r, y - r, x + r, y + r), fill=70)
        glow = glow.filter(ImageFilter.GaussianBlur(0.25 * k))
        g.paste((255, 236, 200), (0, 0), glow)
        dd = ImageDraw.Draw(g); r = 0.13 * k
        for x, y in pts: dd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 235))
    return len(pts)


def doors_of(name, m):
    """Проёмы дверей комнаты в долях кадра (центр) — для задания генератору."""
    f, _ = to_px(m)
    out = []
    for d in GRAPH["doors"]:
        if name in d["name"].split("|"):
            pts = [f(x, y) for x, y in d["rect"]]
            out.append((sum(p[0] for p in pts) / 4 / m["w"], sum(p[1] for p in pts) / 4 / m["h"]))
    return out


def prep():
    meta = json.load(open(GUIDE / "guides.json", encoding="utf-8"))
    out = MEDIA / "prep"; out.mkdir(exist_ok=True)
    for name, m in meta.items():
        g = Image.open(GUIDE / f"{name}.png").convert("RGB")
        keep = keep_mask(name, m, g)
        # сверху над дверью видна перемычка массива — проём не виден; прорезаем его насквозь через стену тем же цветом,
        # что и пол опоры (медиана): генератор продолжает пол комнаты в проём, а не рисует чёрную дыру (автор 07.12)
        f, _ = to_px(m)
        fm = room_mask(name, m, 0)
        px = [c for c, a in zip(g.getdata(), fm.getdata()) if a > 128] or [(179, 173, 161)]
        floor_col = tuple(sorted(c[i] for c in px)[len(px) // 2] for i in range(3))   # медиана пола этой опоры
        dd = ImageDraw.Draw(g)
        # проём тянем за стену ещё на 0,8 м: генератор видит сквозной проход дальше, а не тупиковую нишу с задней стенкой
        for d in GRAPH["doors"]:
            if name in d["name"].split("|"):
                if DOOR_MODE == "R":
                    continue
                if DOOR_MODE == "V1":   # как при картинке 111
                    dd.polygon([f(x, y) for x, y in d["rect"]], fill=(150, 149, 146))
                elif DOOR_MODE == "K":   # тёмный проём только в толще стены — генератор рисует тёмный проход
                    dd.polygon([f(x, y) for x, y in d["rect"]], fill=(24, 23, 21))
                else:
                    dd.polygon(door_rect_long(d, 0.8, m), fill=floor_col)
        if DOOR_MODE == "R": paint_guide_R(g, name, m)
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


ZCOL = {"live": (176, 138, 58), "work": (31, 92, 99), "serv": (95, 95, 64)}   # арт-библия §5


DOOR_MODE = "R"   # R-A (автор 08.12): опора уже с верным проёмом V1 и лампами — paint_guide_R. Прежнее: "V1"  # выбор автора 07.12 (итог) — V1: как картинка 111 «один в один»: проём рисует генератор сам (опора —
# серый прямоугольник в толще стены, задание — открытый проём с тонкой рамкой цвета зоны, тёмный разрыв), код поверх
# не рисует ничего, плитка = пол + полоса стены 0,4 м. Пробы 07.12, не взятые: K — проём тёмный (тёмный проход, швы соседних плиток не видны). N (проём рисует генератор как продолжение пола). A — разрыв в стене (пол продолжается, косяки цветом зоны); B — то же + закрытое полотно цветом зоны
# минимальные (автор 07.12: косяки и пятна отвлекают): N — ничего не рисовать; G — чистый разрыв, пол продолжается,
# без косяков и затемнения; D — мягкая тень проёма в стене; P — светлый разрыв цветом бумаги, как на чертеже; T — стена целая, тонкая светлая черта порога
PAPER = (236, 231, 221)


def wall_ring(name, m, r_m, size=None):
    """Полоса ±r_m вокруг контура пола комнаты — там генератор рисует стену (верх стены и её внутреннюю грань)."""
    f, k = to_px(m)
    W, H = size or (m["w"], m["h"])
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); r = r_m * k
    for pl in SPACE[name]["polys"]:
        pts = [f(x, y) for x, y in pl]
        d.line(pts + [pts[0]], fill=255, width=int(2 * r))
        for x, y in pts: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return im


def door_gap(door, m, size, name):
    """Где прорезать проём на плитке комнаты name: прямоугольник прохода ∩ полоса стены вокруг этой комнаты."""
    f, _ = to_px(m)
    im = Image.new("L", size, 0); ImageDraw.Draw(im).polygon([f(x, y) for x, y in door["rect"]], fill=255)
    # только полоса стены со стороны этой комнаты, без хвоста наружу (иначе проём торчит «квадратиком» на соседа)
    return ImageChops.multiply(ImageChops.multiply(im, wall_ring(name, m, 0.5, size)), room_mask(name, m, 0.25, size))


def door_pass(door, m, size, name):
    """Проём на всю толщину стены: прямоугольник прохода минус пол соседнего помещения (без «квадратика» на соседа)."""
    f, _ = to_px(m)
    im = Image.new("L", size, 0); ImageDraw.Draw(im).polygon([f(x, y) for x, y in door["rect"]], fill=255)
    for other in door["name"].split("|"):
        if other != name and other in SPACE:
            im = ImageChops.subtract(im, room_mask(other, m, 0, size))
            if DOOR_MODE != "K" and SPACE[name]["kind"] not in ("corr", "void", "fill") and SPACE[other]["kind"] in ("corr", "void", "fill"):
                # комната над коридором: проход заходит в коридор на 0,4 м и прорезает его стену в перспективе
                ext = Image.new("L", size, 0); ImageDraw.Draw(ext).polygon(door_rect_long(door, 0.4, m), fill=255)
                im = ImageChops.lighter(im, ImageChops.multiply(ext, wall_ring(other, m, 0.4, size)))
    return im


def door_rect_long(door, ext_m, m):
    """Прямоугольник двери, вытянутый вдоль прохода на ext_m в обе стороны (для опоры: проход идёт дальше, не ниша)."""
    f, k = to_px(m)
    pts = [f(x, y) for x, y in door["rect"]]
    i = max(range(4), key=lambda j: math.dist(pts[j], pts[(j + 1) % 4]))
    ux, uy = pts[(i + 1) % 4][0] - pts[i][0], pts[(i + 1) % 4][1] - pts[i][1]
    L = math.hypot(ux, uy); ux, uy = ux / L * ext_m * k, uy / L * ext_m * k
    a, b, c, d = pts[i], pts[(i + 1) % 4], pts[(i + 2) % 4], pts[(i + 3) % 4]
    return [(a[0] - ux, a[1] - uy), (b[0] + ux, b[1] + uy), (c[0] + ux, c[1] + uy), (d[0] - ux, d[1] - uy)]


def door_mask(name, m):
    im = Image.new("L", (m["w"], m["h"]), 0)
    for door in GRAPH["doors"]:
        if name in door["name"].split("|"):
            im = ImageChops.lighter(im, door_gap(door, m, im.size, name))
    return im


def paint_doors(im, name, m):
    """Проёмы дверей — кодом точно по графу (генератор их теряет). Рисуется только разрыв в стене: пол комнаты
    продолжается в проём, по краям разрыва — косяки цветом зоны; B — ещё и закрытое стальное полотно посередине стены."""
    f, k = to_px(m)
    col = ZCOL.get(SPACE[name]["zone"], (140, 130, 115))
    for door in GRAPH["doors"]:
        rooms = door["name"].split("|")
        if name not in rooms: continue
        pts = [f(x, y) for x, y in door["rect"]]
        gap = door_gap(door, m, im.size, name)
        if not gap.getbbox(): continue
        # проём — продолжение пола: копия пола этой комнаты, сдвинутая вдоль прохода внутрь комнаты на ~1,1 м
        # (с фактурой и светом, а не плоской заливкой — плоское пятно на фото читается как наклейка)
        cx = sum(p[0] for p in pts) / 4; cy = sum(p[1] for p in pts) / 4
        long_ = max(range(4), key=lambda i: math.dist(pts[i], pts[(i + 1) % 4]))
        ux, uy = pts[(long_ + 1) % 4][0] - pts[long_][0], pts[(long_ + 1) % 4][1] - pts[long_][1]
        L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
        sh = 1.1 * k
        fl = room_mask(name, m, 0)        # в какую сторону от проёма лежит пол этой комнаты
        def inside(sx, sy):
            return 0 <= sx < im.width and 0 <= sy < im.height and fl.getpixel((int(sx), int(sy))) > 0
        if not inside(cx + ux * sh, cy + uy * sh) and inside(cx - ux * sh, cy - uy * sh): ux, uy = -ux, -uy
        if DOOR_MODE == "T":
            # тонкая светлая черта по оси проёма поперёк стены, только в полосе стены
            line = Image.new("L", im.size, 0)
            a0 = ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2) if math.dist(pts[0], pts[1]) < math.dist(pts[1], pts[2])                 else ((pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2)
            b0 = (2 * cx - a0[0], 2 * cy - a0[1])
            ImageDraw.Draw(line).line([a0, b0], fill=255, width=max(2, int(0.035 * k)))
            line = ImageChops.multiply(line, ImageChops.multiply(wall_ring(name, m, 0.5, im.size), room_mask(name, m, 0.25, im.size)))
            im.paste(Image.new("RGB", im.size, PAPER), (0, 0), line.point(lambda v: v * 0.6).filter(ImageFilter.GaussianBlur(0.6)))
            continue
        if DOOR_MODE == "P":
            im.paste(Image.new("RGB", im.size, PAPER), (0, 0), gap.filter(ImageFilter.GaussianBlur(0.8)))
            continue
        layer = im.transform(im.size, Image.AFFINE, (1, 0, ux * sh, 0, 1, uy * sh), Image.BILINEAR)
        if DOOR_MODE == "G":   # мягкий край ~0,12 м, без жёсткого прямоугольника
            im.paste(layer, (0, 0), gap.filter(ImageFilter.GaussianBlur(0.12 * k)).point(lambda v: min(255, v * 1.6)))
            continue
        if DOOR_MODE == "D":   # тень проёма: стена в проёме мягко темнеет, как проход в полумрак
            im.paste(Image.new("RGB", im.size, (22, 20, 18)), (0, 0),
                     gap.filter(ImageFilter.GaussianBlur(0.1 * k)).point(lambda v: int(v * 0.75)))
            continue
        layer = Image.blend(layer, Image.new("RGB", im.size, (0, 0, 0)), 0.12)   # под перемычкой чуть темнее
        d = ImageDraw.Draw(layer)
        w = max(2, int(0.06 * k))
        long_sides = [(pts[i], pts[(i + 1) % 4]) for i in range(4)
                      if math.dist(pts[i], pts[(i + 1) % 4]) >= math.dist(pts[(i + 1) % 4], pts[(i + 2) % 4]) * 0.999]
        for a_, b_ in long_sides:
            d.line([a_, b_], fill=col, width=w)
        if DOOR_MODE == "B" and len(long_sides) == 2:
            (a1, b1), (a2, b2) = long_sides
            # середина стены: центр разрыва вдоль прохода
            bb = gap.getbbox()
            gx, gy = [(bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2]
            ux, uy = b1[0] - a1[0], b1[1] - a1[1]; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
            px_, py_ = a2[0] - a1[0], a2[1] - a1[1]          # поперёк прохода — ширина двери
            t = 0.05 * k
            poly = [(gx - px_ / 2 - ux * t, gy - py_ / 2 - uy * t), (gx + px_ / 2 - ux * t, gy + py_ / 2 - uy * t),
                    (gx + px_ / 2 + ux * t, gy + py_ / 2 + uy * t), (gx - px_ / 2 + ux * t, gy - py_ / 2 + uy * t)]
            d.polygon(poly, fill=tuple(int(c * 0.85) for c in col))
        im.paste(layer, (0, 0), gap.filter(ImageFilter.GaussianBlur(0.6)))


def score(gen_path, name, m):
    """Автопроверка «не поплыло ли»: генерация против плана комнаты (бесплатно, до показа и сборки).
    edge — доля контура пола (без проёмов), у которой в генерации есть граница стены в пределах 0,3 м;
    rock — доля далёкой скалы (дальше 2 м от пола), ставшей светлой (стены/пол уехали наружу, перспектива);
    dark — доля пола, ставшая тёмной (стена или скала заехала на пол)."""
    import numpy as np
    from scipy import ndimage
    f, k = to_px(m)
    g = Image.open(gen_path).convert("L").resize((m["w"], m["h"]), Image.LANCZOS)
    L = np.asarray(g, dtype=np.float32)
    Ls = ndimage.gaussian_filter(L, 1.2)
    gm = np.hypot(ndimage.sobel(Ls, 0), ndimage.sobel(Ls, 1))
    edges = gm > np.percentile(gm, 92)
    dist = ndimage.distance_transform_edt(~edges) / k        # м до ближайшей границы на генерации
    dm = Image.new("L", g.size, 0); dd = ImageDraw.Draw(dm)
    for d in GRAPH["doors"]:
        if name in d["name"].split("|"):
            dd.polygon(door_rect_long(d, 0.3, m), fill=255)
    doors = np.asarray(dm) > 0
    tot = 0; ds = []
    for pl in SPACE[name]["polys"]:
        pts = [f(x, y) for x, y in pl]
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            n = max(1, int(math.dist((x0, y0), (x1, y1)) / 2))
            for t in range(n):
                x = int(x0 + (x1 - x0) * t / n); y = int(y0 + (y1 - y0) * t / n)
                if not (0 <= x < g.width and 0 <= y < g.height) or doors[y, x]: continue
                tot += 1; ds.append(dist[y, x])
    floor = np.asarray(room_mask(name, m, 0)) > 0
    inner = floor & ~(np.asarray(wall_ring(name, m, 0.4)) > 0) & ~doors
    far = ~(np.asarray(room_mask(name, m, 2.0)) > 0) & ~doors
    rock = float((L[far] > 75).mean()) if far.any() else 0.0
    dark = float((L[inner] < 35).mean()) if inner.any() else 0.0
    # выдуманное: сильные границы генерации внутри комнаты (пол + 0,6 м), до которых от границ опоры дальше 0,35 м
    gd = np.asarray(Image.open(MEDIA / "prep" / f"{name}.png").convert("L"), dtype=np.float32)
    gd = ndimage.gaussian_filter(gd, 1.2)
    ge = np.hypot(ndimage.sobel(gd, 0), ndimage.sobel(gd, 1)); ge = ge > max(8.0, np.percentile(ge, 90))
    gdist = ndimage.distance_transform_edt(~ge) / k
    zone = (np.asarray(room_mask(name, m, 0.6)) > 0) & ~doors
    strong = (gm > np.percentile(gm[zone], 90)) & zone if zone.any() else zone
    extra = float((gdist[strong] > 0.35).mean()) if strong.any() else 0.0
    ds = np.array(ds or [9.0])
    door_ok, gaps = door_checks(L, name, m, f, k)
    return {"edge": round(float((ds < 0.12).mean()), 3), "off_m": round(float(np.percentile(ds, 90)), 2),
            "extra": round(extra, 3), "rock": round(rock, 3), "dark": round(dark, 3),
            "door_ok": door_ok, "false_gaps": gaps,
            # Z-C: годна к показу без правки (пороги по пробам 08.12: принятые медкабинет и радиопост w2dfit проходят)
            "pass": bool((ds < 0.12).mean() >= 0.95 and np.percentile(ds, 90) <= 0.1 and (door_ok is None or door_ok >= 0.6)
                         and gaps == 0)}


GAP_AT = []   # где нашлись лишние разрывы (для картинки проверки)


def door_checks(L, name, m, f, k):
    """Z-C (автор 08.12): двери до показа. door_ok — у самой плохой двери доля тёмного (проём V1) в толще стены
    у этой комнаты; false_gaps — сколько лишних «тёмных разрывов» ≥ 0,5 м в глухих стенах (стена от пола до скалы
    тёмная насквозь там, где по плану двери нет)."""
    import numpy as np
    H, W = L.shape
    floor = np.asarray(room_mask(name, m, 0)) > 0
    ring = (np.asarray(room_mask(name, m, 0.45)) > 0) & ~floor
    vals = []
    dz = Image.new("L", (W, H), 0); dd = ImageDraw.Draw(dz)
    for d in GRAPH["doors"]:
        if name not in d["name"].split("|"): continue
        dp = (np.asarray(door_pass(d, m, (W, H), name)) > 0) & ring
        if dp.sum() > 20: vals.append(float((L[dp] < 50).mean()))
        dd.polygon(door_rect_long(d, 0.45, m), fill=255)
    dz = np.asarray(dz.filter(ImageFilter.MaxFilter(int(0.3 * k) | 1))) > 0
    gaps = 0
    for pl in SPACE[name]["polys"]:
        pts = [f(x, y) for x, y in pl]
        run = 0.0; step = 0.05 * k
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            Ls = math.dist((x0, y0), (x1, y1)); n = max(1, int(Ls / step))
            ux, uy = (x1 - x0) / (Ls or 1), (y1 - y0) / (Ls or 1); nx, ny = -uy, ux
            tx, ty = int((x0 + x1) / 2 + nx * 0.3 * k), int((y0 + y1) / 2 + ny * 0.3 * k)
            if 0 <= tx < W and 0 <= ty < H and floor[ty, tx]: nx, ny = -nx, -ny     # нормаль — наружу
            for t in range(n):
                x = x0 + (x1 - x0) * t / n; y = y0 + (y1 - y0) * t / n
                xi, yi = int(x), int(y)
                # у углов контура тонкая стена генерации даёт скалу сразу за полом — не разрыв (проба Z-C, шлюз)
                near_corner = min(math.dist((x, y), q) for q in pts) < 0.35 * k
                ok = 0 <= xi < W and 0 <= yi < H and not dz[yi, xi] and not near_corner
                # разрыв = тёмно сразу за краем пола (у глухой стены там светлая крашеная грань) — относительно пола рядом
                fx, fy = int(x - nx * 0.3 * k), int(y - ny * 0.3 * k)
                ref = L[fy, fx] if 0 <= fx < W and 0 <= fy < H else 120.0
                dark = ok
                for o in (0.02, 0.07, 0.12):
                    px, py = int(x + nx * o * k), int(y + ny * o * k)
                    if not (0 <= px < W and 0 <= py < H) or L[py, px] >= min(45.0, 0.4 * ref): dark = False; break
                if dark: run += 0.05
                else:
                    if run >= 0.5: gaps += 1; GAP_AT.append((round(x), round(y), round(run, 2)))
                    run = 0.0
        if run >= 0.5: gaps += 1
    return (round(min(vals), 2) if vals else None), gaps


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
        # плитка = пол + полоса стены 0,4 м + проёмы; толстый массив не берём (на листе — тяжёлые чёрные пятна)
        a = room_mask(name, m, 0.4)
        if DOOR_MODE not in ("N", "T", "V1"): a = ImageChops.lighter(a, door_mask(name, m))
        if DOOR_MODE in ("N", "K"):   # проём — на всю толщину стены, чтобы середина стены не закрывала проход
            for door in GRAPH["doors"]:
                if name in door["name"].split("|"):
                    a = ImageChops.lighter(a, door_pass(door, m, a.size, name))
        a = a.filter(ImageFilter.GaussianBlur(1.2))
        if DOOR_MODE not in ("N", "K", "V1"): paint_doors(gen, name, m)
        if DOOR_MODE == "K":
            # в толще стены проём у обеих соседних плиток одинаково тёмный — шов между ними не виден
            wall_only = Image.new("L", gen.size, 0)
            for door in GRAPH["doors"]:
                if name in door["name"].split("|"):
                    wall_only = ImageChops.lighter(wall_only, ImageChops.subtract(door_pass(door, m, gen.size, name),
                                                                                  room_mask(name, m, 0, gen.size)))
            gen.paste(Image.new("RGB", gen.size, (20, 19, 17)), (0, 0),
                      wall_only.filter(ImageFilter.GaussianBlur(0.08 * m["w"] / m["w_m"])).point(lambda v: int(v * 0.8)))
        gen.putalpha(a)
        fn = f"tile_{look}_{model}_{list(meta).index(name)}.png"
        gen.save(dest / fn)
        # порядок на листе: коридоры и лестницы снизу, комнаты сверху — проход сквозь стену рисует плитка комнаты
        # (комнату генератор рисует со сквозным проёмом надёжно, длинный коридор — нет)
        z = 0 if SPACE[name]["kind"] in ("corr", "void", "fill") else 1
        tiles[f"{look}_{model}_{name}"] = {**m, "file": fn, "look": look, "model": model, "room": name, "z": z}
        print("tile", fn, name)
    json.dump(tiles, open(tj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 4: DOOR_MODE = sys.argv[4]
    {"score": lambda: [print(p.name, score(p, p.stem.split("_", 2)[2], json.load(open(GUIDE / "guides.json", encoding="utf-8"))[p.stem.split("_", 2)[2]]))
                       for p in sorted(pathlib.Path(sys.argv[2]).glob("LK-*_*.png")) if p.stem.split("_", 2)[2] in json.load(open(GUIDE / "guides.json", encoding="utf-8"))],
     "prep": lambda: prep(), "check": lambda: check(sys.argv[2]), "cut": lambda: cut(sys.argv[2], sys.argv[3])}[sys.argv[1]]()
