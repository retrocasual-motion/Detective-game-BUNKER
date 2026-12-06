"""Проба света тревоги (AL-C): EEVEE поверх серого плана v2.1.
blender -b --factory-startup -P design/blender/light_test.py -- v21
-> places_v2_1/light_test/<кадр>_<режим>.jpg

Свет не канон и не финал: проба, чтобы сравнить генерацию по рендеру с этим светом и без него.
Режимы: alarm — тревога 13.10 (в коридорах красный, на лестнице белый, ART-20, ART-24);
day — обычный тёплый свет (28.10); flash — добавляется встроенная вспышка аппарата (ART-28: «съёмка документальная»).
"""
import bpy, os, sys, math
from mathutils import Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
g = {"__name__": "bunker_blockout", "__file__": os.path.join(HERE, "bunker_blockout.py")}
exec(compile(open(g["__file__"], encoding="utf-8").read(), g["__file__"], "exec"), g)
g["build_case_props"]()
OUT = os.path.join(g["OUT"], "light_test"); os.makedirs(OUT, exist_ok=True)
U, DOOR_H = g["U"], g["DOOR_H"]
sc = bpy.context.scene

# --- материалы: цвет объекта -> Principled; стекло ламп, «выход», красные колпаки — свечение
def mat_obj():
    m = bpy.data.materials.new("obj_color"); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]; oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(oi.outputs["Color"], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.8
    return m
def mat_emit(name, rgb, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Emission Color"].default_value = (*rgb, 1); bsdf.inputs["Emission Strength"].default_value = strength
    return m
M_OBJ = mat_obj()
M_LAMP = mat_emit("lamp", (1.0, 0.86, 0.62), 6.0)
M_EXIT = mat_emit("exit", (0.9, 0.08, 0.05), 4.0)
M_RED = {"alarm": mat_emit("red_on", (0.85, 0.06, 0.04), 12.0), "day": mat_emit("red_off", (0.45, 0.1, 0.08), 0.0)}
M_DESK = mat_emit("desk", (1.0, 0.82, 0.55), 4.0)

for ob in bpy.data.objects:
    if ob.type != "MESH": continue
    ob.data.materials.clear(); ob.data.materials.append(M_OBJ)

def light(name, p, kind, energy, rgb, size=0.1):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = rgb
    if kind == "POINT": ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld); ob.location = p; sc.collection.objects.link(ob)
    return ob

LIGHTS = []
def _away(p, axis):
    """Ось колпака смотрит от основания; основание — у стены. Берём ту сторону, где больше свободного места (луч)."""
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = sc.ray_cast(dg, p + axis * 0.3, axis, distance=0.5)
    return not hit
def set_mode(mode):
    """Свет по режиму: alarm / day. Лампы плафонов — тёплые точки; красные — только в тревогу и только в коридорах."""
    for o in LIGHTS: bpy.data.objects.remove(o, do_unlink=True)
    LIGHTS.clear()
    def outside(ob, d=0.1):
        """Точка света снаружи колпака: внутри закрытой формы свет гасит её же тень."""
        m = ob.matrix_world; axis = (m.to_3x3() @ Vector((0, 0, 1))).normalized()
        half = ob.dimensions.z / 2
        p = m.translation
        # вдоль оси колпака — в сторону от стены/потолка (к центру помещения)
        return p + axis * (half + d) if (p + axis).length_squared >= 0 and _away(p, axis) else p - axis * (half + d)
    for ob in bpy.data.objects:
        if ob.type != "MESH": continue
        n = ob.name
        if n.endswith((": стекло", ": колпак", ": поле", ": абажур")):
            ob.visible_shadow = False
        if n.endswith(": стекло"):
            ob.data.materials[0] = M_LAMP
            corr = "коридор" in n or "поворот" in n
            if mode == "alarm" and corr:    # в тревогу верхний свет коридоров приглушён: горит красный
                ob.data.materials[0] = M_RED["day"]
                continue
            LIGHTS.append(light(f"L {n}", outside(ob), "POINT",
                                120 if "шахты" in n else 60, (1.0, 0.88, 0.7) if mode == "day" else (1.0, 0.97, 0.92), 0.12))
        elif n.endswith(": колпак"):
            ob.data.materials[0] = M_RED[mode]
            if mode == "alarm":
                LIGHTS.append(light(f"L {n}", outside(ob), "POINT", 160, (1.0, 0.12, 0.06), 0.08))
        elif n.endswith(": поле"):
            ob.data.materials[0] = M_EXIT
        elif n.startswith("лампа анкет: абажур"):
            LIGHTS.append(light("L лампа анкет", ob.matrix_world.translation - Vector((0, 0, 0.08)), "POINT", 25, (1.0, 0.8, 0.55), 0.05))
    # кабинет: свет внутри (полоска под дверью на рисунке 14)
    LIGHTS.append(light("L кабинет", (20.5, -6.0, U + 2.6), "POINT", 150, (1.0, 0.85, 0.6), 0.3))

def flash(cam_ob, on, energy=90):
    for o in [o for o in bpy.data.objects if o.name == "L вспышка"]: bpy.data.objects.remove(o, do_unlink=True)
    if not on: return
    ld = bpy.data.lights.new("L вспышка", "SPOT"); ld.energy = energy; ld.spot_size = math.radians(80); ld.spot_blend = 0.5
    ld.shadow_soft_size = 0.02
    ob = bpy.data.objects.new("L вспышка", ld); sc.collection.objects.link(ob)
    ob.matrix_world = cam_ob.matrix_world.copy(); ob.location = cam_ob.location + cam_ob.matrix_world.to_3x3() @ Vector((0, 0.04, 0))

sc.render.engine = "BLENDER_EEVEE"
try: sc.eevee.taa_render_samples = 48
except Exception: pass
for attr in ("use_shadows", "use_raytracing"):
    try: setattr(sc.eevee, attr, True)
    except Exception: pass
sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.004, 0.004, 1)
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast" if False else "None"
sc.render.image_settings.file_format = "JPEG"

cam = g["cam"]("cam_light"); cam.data.sensor_fit = "HORIZONTAL"; cam.data.clip_start = 0.02
def place(pos, tgt, lens, sw, roll=0.0):
    p, t = Vector(pos), Vector(tgt)
    cam.location = p; cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (t - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(roll))
    cam.data.lens = lens; cam.data.sensor_width = sw
    bpy.context.view_layer.update()

CC = {c[0]: c for c in g["case_cams"]()}
DEV = g["DEV"]
SHOTS = [  # (имя, кадр дела или None, режим, вспышка, состояние)
    ("24-05", "24-05", "alarm", True, "1310"),
    ("24-05", "24-05", "alarm", False, "1310"),
    ("24-11", "24-11", "alarm", True, "1310o"),
    ("24-11", "24-11", "alarm", False, "1310o"),
    ("22-02", "22-02", "day", True, "2810"),
    ("22-01", "22-01", "day", True, "2810"),
]
for name, cid, mode, fl, state in SHOTS:
    c = CC[cid]; dev = c[3]; sw, (w, h), _n, _crop = DEV[dev]
    g["_set_state"](state)
    set_mode(mode)
    place(c[5], c[6], c[4], sw, c[7])
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.camera = cam
    flash(cam, fl, energy=60 if dev == "W210" else 110)
    sc.render.filepath = os.path.join(OUT, f"{name}_{mode}_{'flash' if fl else 'noflash'}.jpg")
    bpy.ops.render.render(write_still=True)

# рисунок Леи 14: ночь тревоги, со стула за столом через открытую дверь — красный полутёмный коридор,
# дверь кабинета напротив, полоска света под ней (полотно приподнято на 1,5 см). Без вспышки: это глаз, не аппарат.
g["_set_state"]("1310o")
for o in bpy.data.objects:
    if o.name.startswith(("пломба", "лента на двери")): o.hide_render = True
    if o.name.startswith("дверь кабинета (полотно)"): o.location.z += 0.015
    if o.name.startswith("дверь анкет (полотно)"): o.hide_render = True        # дверь Леи открыта (рисунки 1, 14)
set_mode("alarm")
sc.render.resolution_x, sc.render.resolution_y = 1152, 864
place((20.5, 5.7, U + 1.2), (20.5, -1.85, U + 1.0), 24, 36)
flash(cam, False)
sc.render.filepath = os.path.join(OUT, "lea14_alarm_eye.jpg")
bpy.ops.render.render(write_still=True)
print("LIGHT DONE")
