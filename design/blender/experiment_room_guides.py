"""Blender: опоры для генерации карты «следственный эксперимент» — каждая комната отдельно, строго сверху (GR-B).

Опора — каркас для генератора: где стены, двери, какая мебель и где она стоит, откуда свет. Генератор перерисовывает
её фотографично, а сборка (experiment_tiles.py) обрезает результат по точной маске комнаты из графа v3 — поэтому
комнаты не «плывут» относительно плана, фишек и маршрутов.

Запуск:
  "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b E:/Projects/bunker-media/blender/places_v3/bunker_ring_v3.blend
      -P design/blender/experiment_room_guides.py -- "Общая зона" "Жилая 3" …
Выход: E:/Projects/bunker-media/places/experiment/gen/guide/<имя>.png и guides.json
  (центр, ширина кадра в метрах, поворот камеры, размер в пикселях — по ним опора и генерация ложатся на план).
Камера повёрнута так, чтобы длинная ось комнаты шла по горизонтали кадра: генератору проще прямые стены.
"""
import bpy, sys, os, json, math, re
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
# «@файл» — список комнат построчно в UTF-8 (кириллица в аргументах Blender на Windows портится)
ARGS = [ln.strip() for a in ARGS for ln in (open(a[1:], encoding="utf-8").read().splitlines() if a.startswith("@") else [a])
        if ln.strip()]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = "E:/Projects/bunker-media/places/experiment/gen/guide"
os.makedirs(OUT, exist_ok=True)
GRAPH = json.load(open(os.path.join(ROOT, "design/places/experiment/bunker_graph_v3.json"), encoding="utf-8"))
SPACE = {s["name"]: s for s in GRAPH["spaces"]}
FLOOR = {"low": 0.0, "up": 4.0}
PX_PER_M = 80          # опора ~80 пикселей на метр; на листе карта в 4–5 раз мельче
MARGIN = 0.9           # поле вокруг комнаты, м (толщина стены + немного соседей)
ASPECTS = {"1:1": 1, "4:3": 4 / 3, "3:2": 1.5, "16:9": 16 / 9, "21:9": 21 / 9}

# мебель: цвет по материалу, чтобы генератор понял, что это (дерево, ткань, металл)
MAT = [
    (("ковёр",), "#7a3b2e"),
    (("кровать",), "#d8d2c4"),
    (("диван", "кресло", "кушетка", "скамья"), "#6d6a5c"),
    (("изголовье", "шкаф", "тумбочка", "стол", "столик", "полка", "книжный", "тумба", "стеллаж", "спинка", "стул"), "#6b4a32"),
    (("раковина", "умывальники", "кулер", "копир", "проигрыватель"), "#c9c6bd"),
    (("перегородка", "щит", "доска", "пульт"), "#8f8b80"),
]


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def furn_color(name):
    kind = name.split("_", 2)[-1].split(".")[0]
    for keys, col in MAT:
        if any(k in kind for k in keys):
            return hexrgb(col)
    return hexrgb("#8a8880")


def setup():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"; prefs.get_devices()
    for d in prefs.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"; sc.cycles.samples = 128; sc.cycles.use_denoising = True
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (1, 1, 1, 1); bg.inputs["Strength"].default_value = 0.35

    om = bpy.data.materials.new("obj_guide"); om.use_nodes = True
    nt = om.node_tree; bs = nt.nodes["Principled BSDF"]; oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(oi.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.8
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        o.data.materials.clear(); o.data.materials.append(om)
        o.color = (*lin(hexrgb("#9a968c")), 1)
        if o.name.startswith("m_"): o.color = (*lin(furn_color(o.name)), 1)
        if o.name.startswith("f_"): o.color = (*lin(hexrgb("#b3ada1")), 1)
    # массив: верх стены — тёмный срез (генератор видит толщину стен), бока — светлая крашеная стена
    mm = bpy.data.materials.new("mass_guide"); mm.use_nodes = True
    nt = mm.node_tree; nodes, links = nt.nodes, nt.links
    bs = nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (*lin(hexrgb("#c2bcae")), 1)
    top = nodes.new("ShaderNodeBsdfDiffuse"); top.inputs["Color"].default_value = (*lin(hexrgb("#2b2a27")), 1)
    geo = nodes.new("ShaderNodeNewGeometry"); sep = nodes.new("ShaderNodeSeparateXYZ"); links.new(geo.outputs["Normal"], sep.inputs[0])
    gt = nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.7; links.new(sep.outputs["Z"], gt.inputs[0])
    mx = nodes.new("ShaderNodeMixShader"); links.new(gt.outputs[0], mx.inputs[0])
    links.new(bs.outputs[0], mx.inputs[1]); links.new(top.outputs[0], mx.inputs[2])
    links.new(mx.outputs[0], nodes["Material Output"].inputs["Surface"])
    for o in bpy.data.collections["mass_plan"].objects:
        o.data.materials.clear(); o.data.materials.append(mm)
    for o in bpy.data.collections["mass_fly"].objects: o.hide_render = True
    return sc


def show_only(room):
    s = SPACE[room]; lvl = s["lvl"]; zf = FLOOR[lvl]
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        col = o.users_collection[0].name if o.users_collection else ""
        if col in ("fixtures", "mass_fly"): o.hide_render = True; continue
        if col == "mass_plan": o.hide_render = not o.name.startswith(f"mass_{lvl}"); continue
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        zc = (min(p.z for p in pts) + max(p.z for p in pts)) / 2
        vis = zf - 0.7 <= zc < zf + 3.6
        if col == "details" and zc > zf + 2.0: vis = False      # лотки, трубы, плафоны под сводом сверху не видны
        # f_<комната>_<№>[.001]; суффикс Blender — только «.цифры» (в именах «Склад мед.», «Хоз. помещение» есть точка)
        if col == "floors": vis = vis and re.sub(r"\.\d{3}$", "", o.name)[2:].rsplit("_", 1)[0] == room
        if col == "furn": vis = vis and o.name.startswith(f"m_{room}_")
        o.hide_render = not vis


def frame(room):
    """Центр, угол длинной оси (PCA), ширина и высота кадра в метрах в повёрнутых осях."""
    pts = [q for pl in SPACE[room]["polys"] for q in pl]
    n = len(pts); mx = sum(p[0] for p in pts) / n; my = sum(p[1] for p in pts) / n
    sxx = sum((p[0] - mx) ** 2 for p in pts); syy = sum((p[1] - my) ** 2 for p in pts); sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    ang = round(math.degrees(ang) / 5) * 5          # угол камеры округлён — проще повторить
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    u = [(p[0] - mx) * ca + (p[1] - my) * sa for p in pts]; v = [-(p[0] - mx) * sa + (p[1] - my) * ca for p in pts]
    u0, u1, v0, v1 = min(u) - MARGIN, max(u) + MARGIN, min(v) - MARGIN, max(v) + MARGIN
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    cx, cy = mx + cu * ca - cv * sa, my + cu * sa + cv * ca
    w, h = u1 - u0, v1 - v0
    if h > w:                                         # длинная сторона — по горизонтали
        ang += 90; w, h = h, w
    r = w / h
    asp = min(ASPECTS, key=lambda k: abs(math.log(ASPECTS[k] / r)))
    ar = ASPECTS[asp]
    if w / h > ar: h = w / ar
    else: w = h * ar
    return cx, cy, ang, w, h, asp


def lights(room):
    for o in [o for o in bpy.data.objects if o.name.startswith("g_light")]:
        bpy.data.objects.remove(o, do_unlink=True)
    s = SPACE[room]; zf = FLOOR[s["lvl"]]
    walk = s["kind"] in ("corr", "fill")
    fallback = []
    for pl in s["polys"]:
        a = 0; cx = cy = 0
        for i in range(len(pl)):
            x0, y0 = pl[i]; x1, y1 = pl[(i + 1) % len(pl)]
            c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
        if abs(a) < 1e-6: continue
        cx /= 3 * a; cy /= 3 * a; area = abs(a) / 2
        if walk:
            fallback.append((cx, cy, area))
            continue
        ld = bpy.data.lights.new("g_light", "AREA"); ld.shape = "DISK"
        ld.size = max(0.8, math.sqrt(area) * 0.35); ld.energy = 40 + area * 3.5; ld.color = (1.0, 0.84, 0.66)
        ob = bpy.data.objects.new("g_light", ld); bpy.context.scene.collection.objects.link(ob); ob.location = (cx, cy, zf + 2.6)
    if walk:
        for e in GRAPH["edges"]:
            if e["kind"] != "corr": continue
            pts = [p for p in e["pts"] if abs(p[2] - zf) < 0.3]
            acc = 0.0
            for i in range(1, len(pts)):
                a_, b_ = pts[i - 1], pts[i]
                acc += math.hypot(b_[0] - a_[0], b_[1] - a_[1])
                if acc >= 3.0:
                    acc = 0.0
                    ld = bpy.data.lights.new("g_light", "POINT"); ld.energy = 90; ld.shadow_soft_size = 0.3; ld.color = (1.0, 0.88, 0.72)
                    ob = bpy.data.objects.new("g_light", ld); bpy.context.scene.collection.objects.link(ob); ob.location = (b_[0], b_[1], zf + 2.5)
        # мягкий общий свет в каждом коридоре: точки ставятся по рёбрам маршрута и до тоннеля, галереи не доходят
        for cx, cy, area in fallback:
                ld = bpy.data.lights.new("g_light", "AREA"); ld.shape = "DISK"
                ld.size = max(1.5, math.sqrt(area) * 0.6); ld.energy = (40 + area * 3.5) * 0.7; ld.color = (1.0, 0.84, 0.66)
                ob = bpy.data.objects.new("g_light", ld); bpy.context.scene.collection.objects.link(ob); ob.location = (cx, cy, zf + 2.6)


def main():
    sc = setup()
    meta_p = os.path.join(OUT, "guides.json")
    meta = json.load(open(meta_p, encoding="utf-8")) if os.path.exists(meta_p) else {}
    for room in ARGS:
        s = SPACE[room]; zf = FLOOR[s["lvl"]]
        show_only(room); lights(room)
        cx, cy, ang, w, h, asp = frame(room)
        for o in [o for o in bpy.data.objects if o.name.startswith("g_cam")]: bpy.data.objects.remove(o, do_unlink=True)
        cd = bpy.data.cameras.new("g_cam"); cd.type = "ORTHO"; cd.ortho_scale = w; cd.sensor_fit = "HORIZONTAL"
        ob = bpy.data.objects.new("g_cam", cd); sc.collection.objects.link(ob); sc.camera = ob
        ob.location = (cx, cy, zf + 40); cd.clip_end = 100
        ob.rotation_euler = (0, 0, math.radians(ang))
        sc.render.resolution_x = round(w * PX_PER_M); sc.render.resolution_y = round(h * PX_PER_M)
        sc.render.filepath = os.path.join(OUT, f"{room}.png")
        bpy.ops.render.render(write_still=True)
        # где стоит мебель в кадре (доли ширины и высоты, верх = 0) — для задания генератору словами
        from bpy_extras.object_utils import world_to_camera_view
        bpy.context.view_layer.update()
        furn = []
        for o in bpy.data.collections["furn"].objects:
            if o.hide_render or not o.name.startswith(f"m_{room}_"): continue
            uv = [world_to_camera_view(sc, ob, o.matrix_world @ Vector(c)) for c in o.bound_box]
            furn.append({"kind": o.name[len(f"m_{room}_"):].split(".")[0],
                         "box": [round(min(p.x for p in uv), 3), round(1 - max(p.y for p in uv), 3),
                                 round(max(p.x for p in uv), 3), round(1 - min(p.y for p in uv), 3)]})
        meta[room] = {"cx": cx, "cy": cy, "rot": ang, "w_m": w, "h_m": h, "w": sc.render.resolution_x, "h": sc.render.resolution_y,
                      "aspect": asp, "lvl": s["lvl"], "furn": furn}
        print("GUIDE", room, asp, sc.render.resolution_x, sc.render.resolution_y, ang)
    json.dump(meta, open(meta_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


main()
