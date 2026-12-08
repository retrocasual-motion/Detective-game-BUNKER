"""Blender: вид сверху для карты «следственный эксперимент» — бункер без потолка, как снятый сверху.

Берёт готовую сцену v3 (собирается bunker_ring_v3.py) и рендерит Cycles каждый уровень отдельно.
Запуск:
  "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b E:/Projects/bunker-media/blender/places_v3/bunker_ring_v3.blend
      -P design/blender/experiment_topdown.py -- <вид> [<вид> …]
Виды:
  real   — реализм, камера строго сверху (орто): свет ламп в комнатах, тени, полы почти нейтральные
  persp  — реализм, высокая камера с перспективой: у краёв видны стены изнутри
  clay   — «макет»: всё светлое, цвет зон только на полу, мягкий свет сверху
Выход: E:/Projects/bunker-media/places/experiment/td/<вид>_<уровень>.png и meta.json (центр, масштаб на уровне пола) —
по нему карта кладёт рендер точно под фишки и маршруты.
Стены сверху (срез массива) прозрачные: план кладётся на бумагу, обводки стен рисует карта (по желанию).
"""
import bpy, sys, os, json, math
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["real"]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = "E:/Projects/bunker-media/places/experiment/td"
os.makedirs(OUT, exist_ok=True)
GRAPH = json.load(open(os.path.join(ROOT, "design/places/experiment/bunker_graph_v3.json"), encoding="utf-8"))
FLOOR = {"low": 0.0, "up": 4.0}
RES = 2400

# зоны помещений по графу
ZONE = {s["name"]: (s["zone"], s["kind"], s["lvl"]) for s in GRAPH["spaces"]}
ZTINT = {"work": (0.31, 0.56, 0.59), "live": (0.82, 0.54, 0.27), "serv": (0.65, 0.35, 0.25), "stair": (0.48, 0.48, 0.45)}


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def lin(c):  # sRGB → линейный
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


# ---------------------------------------------------------------- материалы
def obj_color_material(name, rough=0.75):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(oi.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    return m


def mass_material(wall_rgb):
    """Массив: верхний срез — прозрачный (бумага), вертикальные грани — крашеная стена."""
    m = bpy.data.materials.new("mass_td"); m.use_nodes = True
    nt = m.node_tree; nodes, links = nt.nodes, nt.links
    out = nodes["Material Output"]; bs = nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*lin(wall_rgb), 1); bs.inputs["Roughness"].default_value = 0.85
    geo = nodes.new("ShaderNodeNewGeometry")
    sep = nodes.new("ShaderNodeSeparateXYZ"); links.new(geo.outputs["Normal"], sep.inputs[0])
    gt = nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.7
    links.new(sep.outputs["Z"], gt.inputs[0])
    hold = nodes.new("ShaderNodeHoldout")
    mx = nodes.new("ShaderNodeMixShader")
    links.new(gt.outputs[0], mx.inputs[0]); links.new(bs.outputs[0], mx.inputs[1]); links.new(hold.outputs[0], mx.inputs[2])
    links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def setup(view):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"; prefs.get_devices()
    for d in prefs.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
    sc.cycles.samples = 256; sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = RES
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast" if view != "clay" else "None"
    sc.view_settings.exposure = 0.0
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    bg.inputs["Strength"].default_value = 0.9 if view == "clay" else 0.45

    clay = view == "clay"
    om = obj_color_material("obj_td")
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        o.data.materials.clear(); o.data.materials.append(om)
        if clay and not o.name.startswith("f_"):
            o.color = (0.86, 0.85, 0.82, 1)
    # полы: реализм — бетон/линолеум с лёгким оттенком зоны; макет — цвет зоны
    for o in bpy.data.objects:
        if not o.name.startswith("f_"): continue
        nm = o.name[2:].rsplit("_", 1)[0]
        z, kind, _ = ZONE.get(nm, ("serv", "room", "low"))
        walk = kind in ("corr", "hall", "fill") or nm.startswith("ниша")
        if clay:
            c = (0.93, 0.91, 0.86) if walk else mix((0.93, 0.91, 0.86), ZTINT.get(z, (0.6, 0.6, 0.6)), 0.55)
        else:
            base = hexrgb("#8d877c") if walk else hexrgb("#a49c8d")
            c = base if walk else mix(base, ZTINT.get(z, base), 0.35)
        o.color = (*lin(c), 1)
    mm = mass_material(hexrgb("#d9d2c3") if clay else hexrgb("#b8b0a1"))
    for o in bpy.data.collections["mass_plan"].objects:
        o.data.materials.clear(); o.data.materials.append(mm)
    for o in bpy.data.collections["mass_fly"].objects: o.hide_render = True
    # потолочные светильники сверху мешают — прячем; свет ставим свой
    for o in bpy.data.collections["fixtures"].objects: o.hide_render = True
    return sc


# ---------------------------------------------------------------- свет
def add_lights(view, lvl):
    for o in [o for o in bpy.data.objects if o.name.startswith("td_light")]:
        bpy.data.objects.remove(o, do_unlink=True)
    if view == "clay":
        ld = bpy.data.lights.new("td_light_sun", "SUN"); ld.energy = 2.2; ld.angle = math.radians(25)
        ob = bpy.data.objects.new("td_light_sun", ld); bpy.context.scene.collection.objects.link(ob)
        ob.rotation_euler = (math.radians(28), math.radians(-14), math.radians(35))
        return
    zf = FLOOR[lvl]
    warm = (1.0, 0.82, 0.62)
    for s in GRAPH["spaces"]:
        if s["lvl"] != lvl or s["kind"] in ("void",): continue
        walk = s["kind"] in ("corr", "fill") or s["name"].startswith("ниша")
        for pl in s["polys"]:
            if walk: continue
            a = 0; cx = cy = 0
            for i in range(len(pl)):
                x0, y0 = pl[i]; x1, y1 = pl[(i + 1) % len(pl)]
                c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
            if abs(a) < 1e-6: continue
            cx /= 3 * a; cy /= 3 * a; area = abs(a) / 2
            ld = bpy.data.lights.new(f"td_light_{s['name']}", "AREA"); ld.shape = "DISK"
            ld.size = max(0.8, math.sqrt(area) * 0.35); ld.energy = 40 + area * 3.5; ld.color = warm
            ob = bpy.data.objects.new(ld.name, ld); bpy.context.scene.collection.objects.link(ob)
            ob.location = (cx, cy, zf + 2.6)
    # коридоры — лампы по оси через ~4 м
    for e in GRAPH["edges"]:
        if e["kind"] != "corr": continue
        pts = [p for p in e["pts"] if abs(p[2] - zf) < 0.3]
        if len(pts) < 2: continue
        acc = 0.0
        for i in range(1, len(pts)):
            a, b = pts[i - 1], pts[i]
            L = math.hypot(b[0] - a[0], b[1] - a[1]); acc += L
            if acc >= 3.0:
                acc = 0.0
                ld = bpy.data.lights.new("td_light_c", "POINT"); ld.energy = 90; ld.shadow_soft_size = 0.3
                ld.color = (1.0, 0.88, 0.72)
                ob = bpy.data.objects.new("td_light_c", ld); bpy.context.scene.collection.objects.link(ob)
                ob.location = (b[0], b[1], zf + 2.5)


# ---------------------------------------------------------------- уровень, камера
def level_visible(lvl):
    zf = FLOOR[lvl]
    for o in bpy.data.objects:
        if o.type not in ("MESH",): continue
        if o.users_collection and o.users_collection[0].name in ("fixtures", "mass_fly"): o.hide_render = True; continue
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        zc = (min(p.z for p in pts) + max(p.z for p in pts)) / 2
        if o.users_collection and o.users_collection[0].name == "mass_plan":
            o.hide_render = not o.name.startswith(f"mass_{lvl}")
            continue
        o.hide_render = not (zf - 0.7 <= zc < zf + 3.6)


def extents(lvl):
    pts = [q for s in GRAPH["spaces"] if s["lvl"] == lvl for pl in s["polys"] for q in pl]
    x0, x1 = min(q[0] for q in pts), max(q[0] for q in pts); y0, y1 = min(q[1] for q in pts), max(q[1] for q in pts)
    return (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) + 4


def camera(view, lvl):
    cx, cy, sc = extents(lvl)
    cd = bpy.data.cameras.new("td_cam"); ob = bpy.data.objects.new("td_cam", cd)
    bpy.context.scene.collection.objects.link(ob); bpy.context.scene.camera = ob
    zf = FLOOR[lvl]
    if view == "persp":
        cd.type = "PERSP"; cd.lens = 35; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36
        fov = 2 * math.atan(18 / 35)
        d = sc / (2 * math.tan(fov / 2))
        ob.location = (cx, cy, zf + d); cd.clip_end = d + 10
        eff = sc
    else:
        cd.type = "ORTHO"; cd.ortho_scale = sc
        ob.location = (cx, cy, zf + 40); cd.clip_end = 100
        eff = sc
    ob.rotation_euler = (0, 0, 0)
    return {"cx": cx, "cy": cy, "scale": eff, "w": RES, "h": RES, "type": cd.type}


def main():
    meta_p = os.path.join(OUT, "meta.json")
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    for view in ARGS:
        sc = setup(view)
        for lvl in ("up", "low"):
            level_visible(lvl)
            add_lights(view, lvl)
            for o in [o for o in bpy.data.objects if o.name.startswith("td_cam")]: bpy.data.objects.remove(o, do_unlink=True)
            m = camera(view, lvl)
            sc.render.filepath = os.path.join(OUT, f"{view}_{lvl}.png")
            bpy.ops.render.render(write_still=True)
            meta[f"{view}_{lvl}"] = m
            print("RENDERED", view, lvl)
        json.dump(meta, open(meta_p, "w"), indent=1)


main()
