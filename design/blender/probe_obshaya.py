"""Общая зона для пробы генерации GEN76: серый рендер и тёплый свет (не канон, проба). Кадр как у рекламного фильма 13.
blender -b --factory-startup -P design/blender/probe_obshaya.py -- v21  -> places_v2_1/probe_obz/"""
import bpy, os, sys, math
from mathutils import Vector
MOD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bunker_blockout.py")
g = {"__name__": "bunker_blockout", "__file__": MOD}
exec(compile(open(MOD, encoding="utf-8").read(), MOD, "exec"), g)
g["build_case_props"](); g["_set_state"]("intact")
OUT = os.path.join(g["OUT"], "probe_obz"); os.makedirs(OUT, exist_ok=True)
U = g["U"]; sc = bpy.context.scene
POS, TGT = Vector(tuple(map(float, os.environ.get("OBZ_POS", "-8.7,-0.9,5.55").split(",")))), \
           Vector(tuple(map(float, os.environ.get("OBZ_TGT", "-14.8,-8.0,4.9").split(","))))
W, H, LENS, SW = 1344, 756, 16.0, 23.6      # 16:9; 16 мм на APS-C ~ 24 мм экв.

c = g["cam"]("cam_obz"); c.data.type = "PERSP"; c.data.lens = LENS; c.data.sensor_width = SW
c.data.sensor_fit = "HORIZONTAL"; c.data.clip_start = 0.05
c.location = POS; c.rotation_euler = (TGT - POS).to_track_quat("-Z", "Y").to_euler()
sc.camera = c
try: sc.render.image_settings.media_type = "IMAGE"
except Exception: pass

# 1) серый
g["setup_render"](W, H)
g["show"]({"mass_fly", "floors", "frames", "stair", "fly_extra", "furn", "fixtures"})
sc.render.image_settings.file_format = "JPEG"
sc.render.filepath = os.path.join(OUT, "obz_grey.jpg" if not os.environ.get("NOGREY") else "_skip.jpg"); bpy.ops.render.render(write_still=True)

# 2) тёплый свет: торшеры у дивана и кресла, бра на стенах, слабый общий
m = bpy.data.materials.new("obj_color"); m.use_nodes = True
nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]; oi = nt.nodes.new("ShaderNodeObjectInfo")
nt.links.new(oi.outputs["Color"], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.8
for ob in bpy.data.objects:
    if ob.type == "MESH": ob.data.materials.clear(); ob.data.materials.append(m)
def light(name, p, energy, rgb, size=0.15):
    ld = bpy.data.lights.new(name, "POINT"); ld.energy = energy; ld.color = rgb; ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld); ob.location = p; sc.collection.objects.link(ob)
WARM = (1.0, 0.78, 0.5)
for p in [(-11.3, -9.7, U + 1.5), (-14.9, -7.5, U + 1.5), (-8.4, -7.6, U + 1.5)]: light("торшер", p, 70, WARM, 0.12)
for p in [(-17.9, -3.0, U + 2.0), (-17.9, -7.0, U + 2.0), (-12.0, -0.1, U + 2.0), (-15.5, -9.9, U + 2.0)]: light("бра", p, 22, WARM, 0.06)
for p in [(-15.5, -1.5, U + 2.3), (-11.0, -5.0, U + 2.6)]: light("общий", p, 8, (1.0, 0.85, 0.65), 0.6)
sc.render.engine = "BLENDER_EEVEE"
try: sc.eevee.taa_render_samples = 48
except Exception: pass
for attr in ("use_shadows", "use_raytracing"):
    try: setattr(sc.eevee, attr, True)
    except Exception: pass
sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.004, 0.004, 1)
sc.view_settings.view_transform = "AgX"
sc.render.filepath = os.path.join(OUT, "obz_lit.jpg"); bpy.ops.render.render(write_still=True)
print("OBZ DONE", OUT)
