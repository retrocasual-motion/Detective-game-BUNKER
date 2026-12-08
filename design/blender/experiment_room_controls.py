"""Blender: карты высоты для контроль-сети (ControlNet) — той же камерой, что опоры experiment_room_guides.py.

Зачем (автор 08.12: «модель, которая не меняет расстановку и держит границы»): генератор по одной картинке-опоре
сдвигает стены и мебель; карта высоты задаёт их жёстко — каждая стена и вещь на своём месте с точностью до пикселя.
Вид строго сверху, камера ортографическая, поэтому высота = глубина: выше — светлее (верх стен, шкафы), пол — тёмный.

Запуск:
  "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b E:/Projects/bunker-media/blender/places_v3/bunker_ring_v3.blend
      -P design/blender/experiment_room_controls.py -- "@<файл со списком комнат>"
Камера берётся из gen/guide/guides.json (центр, поворот, ширина), поэтому карта ложится на опору пиксель в пиксель.
Выход: gen/control/<комната>_height.png (16 бит, 0 = на 0,7 м ниже пола, 1 = 3,6 м над полом).
"""
import bpy, sys, os, json, math, re
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ARGS = [ln.strip() for a in ARGS for ln in (open(a[1:], encoding="utf-8").read().splitlines() if a.startswith("@") else [a])
        if ln.strip()]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
GEN = "E:/Projects/bunker-media/places/experiment/gen"
OUT = os.path.join(GEN, "control")
os.makedirs(OUT, exist_ok=True)
GRAPH = json.load(open(os.path.join(ROOT, "design/places/experiment/bunker_graph_v3.json"), encoding="utf-8"))
SPACE = {s["name"]: s for s in GRAPH["spaces"]}
FLOOR = {"low": 0.0, "up": 4.0}
LO, HI = -0.7, 3.6       # диапазон высот над полом уровня


def show_only(room):
    """Как в experiment_room_guides.py: только эта комната, её мебель и массив стен её уровня."""
    s = SPACE[room]; lvl = s["lvl"]; zf = FLOOR[lvl]
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        col = o.users_collection[0].name if o.users_collection else ""
        if col in ("fixtures", "mass_fly"): o.hide_render = True; continue
        if col == "mass_plan": o.hide_render = not o.name.startswith(f"mass_{lvl}"); continue
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        zc = (min(p.z for p in pts) + max(p.z for p in pts)) / 2
        vis = zf - 0.7 <= zc < zf + 3.6
        if col == "details" and zc > zf + 2.0: vis = False
        if col == "floors": vis = vis and re.sub(r"\.\d{3}$", "", o.name)[2:].rsplit("_", 1)[0] == room
        if col == "furn": vis = vis and o.name.startswith(f"m_{room}_")
        o.hide_render = not vis


def height_material(zf):
    m = bpy.data.materials.get("ctl_height") or bpy.data.materials.new("ctl_height")
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = zf + LO; mr.inputs["From Max"].default_value = zf + HI
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geo.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def main():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"; prefs.get_devices()
    for d in prefs.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"; sc.cycles.samples = 16; sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0; sc.cycles.filter_width = 0.8
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.view_settings.exposure = 0; sc.view_settings.gamma = 1
    sc.display_settings.display_device = "sRGB"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "16"
    sc.render.image_settings.color_mode = "BW"
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]: o.hide_render = True
    meta = json.load(open(os.path.join(GEN, "guide/guides.json"), encoding="utf-8"))
    for room in ARGS:
        m = meta[room]; zf = FLOOR[SPACE[room]["lvl"]]
        show_only(room)
        mat = height_material(zf)
        for o in bpy.data.objects:
            if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(mat)
        for o in [o for o in bpy.data.objects if o.name.startswith("c_cam")]: bpy.data.objects.remove(o, do_unlink=True)
        cd = bpy.data.cameras.new("c_cam"); cd.type = "ORTHO"; cd.ortho_scale = m["w_m"]; cd.sensor_fit = "HORIZONTAL"
        ob = bpy.data.objects.new("c_cam", cd); sc.collection.objects.link(ob); sc.camera = ob
        ob.location = (m["cx"], m["cy"], zf + 40); cd.clip_end = 100
        ob.rotation_euler = (0, 0, math.radians(m["rot"]))
        sc.render.resolution_x = m["w"]; sc.render.resolution_y = m["h"]
        sc.render.filepath = os.path.join(OUT, f"{room}_height.png")
        bpy.ops.render.render(write_still=True)
        print("CONTROL", room, m["w"], m["h"])


main()
