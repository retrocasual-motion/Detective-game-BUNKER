# bake_room.py — запекание отражённого света кабинета по слоям (Blender без окна, Cycles на видеокарте).
# Вход: <dir>/room.glb (формы из room.js без стекла и колбы) и <dir>/lights.json (источники в осях three.js).
# Выход: <dir>/room_baked.glb (одна сетка, вторая развёртка «lm»), <dir>/lm_<слой>.exr (только отражённый свет, без цвета
# поверхности), <dir>/layers.json (множители перевода в единицы three.js).
# Запуск: blender --background --python tools/bake_room.py -- <dir> [размер=2048] [лучей=384]
import bpy, sys, json, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
D = argv[0]; RES = int(argv[1]) if len(argv) > 1 else 2048; SPP = int(argv[2]) if len(argv) > 2 else 384
conv = lambda p: Vector((p[0], -p[2], p[1]))                      # three.js (Y вверх) → Blender (Z вверх)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(D, 'room.glb'))
scene = bpy.context.scene
meshes = [o for o in scene.objects if o.type == 'MESH']
print('BAKE meshes', len(meshes))

# --- Cycles
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = t; prefs.get_devices()
        for d in prefs.devices: d.use = d.type != 'CPU'
        break
    except Exception as e: print('BAKE device', t, e)
scene.cycles.device = 'GPU'; scene.cycles.samples = SPP; scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8; scene.cycles.diffuse_bounces = 6
scene.cycles.caustics_reflective = False; scene.cycles.caustics_refractive = False; scene.cycles.blur_glossy = 1.0     # без «светлячков» от латуни и стекла
scene.cycles.sample_clamp_indirect = 2.0; scene.cycles.use_adaptive_sampling = False
try: scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e: print('BAKE denoiser', e)
w = bpy.data.worlds.new('dark'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0.0; scene.world = w
scene.view_settings.view_transform = 'Standard'

# --- одна сетка, вторая развёртка
bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.ops.object.join()
room = bpy.context.view_layer.objects.active; room.name = 'room_static'
me = room.data
if not me.uv_layers: me.uv_layers.new(name='UVMap')
lm = me.uv_layers.new(name='lm'); me.uv_layers.active = lm
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0015, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
me = room.data; me.uv_layers.active_index = me.uv_layers.find('lm'); me.uv_layers['lm'].active = True     # после правки ссылка на слой устаревает
print('BAKE faces', len(me.polygons), 'uv layers', [u.name for u in me.uv_layers])

# --- картинка-приёмник во всех материалах
img = bpy.data.images.new('lm_bake', RES, RES, alpha=False, float_buffer=True)
for m in me.materials:
    if m is None: continue
    m.use_nodes = True; nt = m.node_tree
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; nt.nodes.active = n
    for nd in nt.nodes:
        if nd.type == 'BSDF_PRINCIPLED':
            for key in ('Emission Strength',):
                if key in nd.inputs: nd.inputs[key].default_value = 0.0

# --- абажур лампы: цветное стекло пропускает свет рассеянно (зелёный отсвет на стене), белое нутро — тоже
for m in me.materials:
    if m is None or m.name.split('.')[0] not in ('shade_glass', 'shade_in'): continue
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); glass = 'glass' in m.name; col = (0.10, 0.36, 0.16, 1) if glass else (0.9, 0.87, 0.8, 1)
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = col; t = nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = col
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.3 if glass else 0.6;       # стекло пропускает немного: иначе тени под лампой зеленеют nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
# --- источники
def aim(obj, pos, target):
    obj.location = pos; obj.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
L = []
for d in json.load(open(os.path.join(D, 'lights.json'), encoding='utf-8')):
    point = d['layer'] == 'lamp'                                   # колба в абажуре: свет идёт во все стороны, абажур — настоящая преграда
    ld = bpy.data.lights.new(d['name'], 'POINT' if point else 'SPOT')
    ld.energy = d.get('bake', d['intensity']) * 4 * math.pi; ld.color = d['color']
    ld.shadow_soft_size = {'lamp': 0.02, 'board': 0.06, 'window': 0.35}[d['layer']]
    if not point: ld.spot_size = min(math.pi, 2 * d['angle']); ld.spot_blend = d['penumbra']
    ob = bpy.data.objects.new(d['name'], ld); scene.collection.objects.link(ob); aim(ob, conv(d['pos']), conv(d['target']))
    L.append((d['layer'], ob))

# --- калибровка: точечный источник «1 кд» в метре над площадкой → сколько это в запечённой картинке
bpy.ops.mesh.primitive_plane_add(size=0.4, location=(0, 0, -40)); cal = bpy.context.active_object; cal.name = 'cal'
cm = bpy.data.materials.new('cal'); cm.use_nodes = True; cal.data.materials.append(cm)
cimg = bpy.data.images.new('cal_bake', 32, 32, alpha=False, float_buffer=True)
cn = cm.node_tree.nodes.new('ShaderNodeTexImage'); cn.image = cimg; cm.node_tree.nodes.active = cn
cl = bpy.data.lights.new('cal_light', 'POINT'); cl.energy = 4 * math.pi; cl.shadow_soft_size = 0.0
clo = bpy.data.objects.new('cal_light', cl); scene.collection.objects.link(clo); clo.location = (0, 0, -39)
for _, ob in L: ob.hide_render = True
bpy.ops.object.select_all(action='DESELECT'); cal.select_set(True); bpy.context.view_layer.objects.active = cal
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT'}, margin=2, use_clear=True)
px = list(cimg.pixels); c = (16 * 32 + 16) * 4; b0 = (px[c] + px[c + 1] + px[c + 2]) / 3
k = 1.0 / b0                                                       # в three.js тот же источник даёт освещённость 1
print('BAKE calibration', b0, 'k', k)
clo.hide_render = True; cal.hide_render = True

# --- слои отражённого света
scene.render.image_settings.file_format = 'OPEN_EXR'; scene.render.image_settings.color_depth = '16'; scene.render.image_settings.exr_codec = 'ZIP'
bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active = room
print('BAKE active uv', room.data.uv_layers.active.name if room.data.uv_layers.active else None)
stats = {}
for layer in ('board', 'lamp', 'window'):
    for ly, ob in L: ob.hide_render = ly != layer
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT'}, margin=8, use_clear=True)
    img.save_render(os.path.join(D, 'lm_' + layer + '.exr'), scene=scene)
    import numpy as np; buf = np.empty(RES * RES * 4, dtype=np.float32); img.pixels.foreach_get(buf); np.save(os.path.join(D, 'lm_' + layer + '.npy'), buf.reshape(RES, RES, 4)[..., :3])   # строки снизу вверх, RGB — для tools/pack_web.py
    px = img.pixels[:]; n = len(px) // 4; s = sum(px[0::4][::97]) / len(px[0::4][::97])
    stats[layer] = s; print('BAKE layer', layer, 'mean', s)

# --- выгрузка сетки с двумя развёртками
for _, ob in L: ob.hide_render = False
bpy.ops.object.select_all(action='DESELECT'); room.select_set(True); bpy.context.view_layer.objects.active = room
bpy.ops.export_scene.gltf(filepath=os.path.join(D, 'room_baked.glb'), export_format='GLB', use_selection=True, export_apply=True, export_texcoords=True, export_normals=True, export_materials='EXPORT')
json.dump({'k': {'board': k, 'lamp': k, 'window': k}, 'flipV': True, 'res': RES, 'spp': SPP, 'mean': stats}, open(os.path.join(D, 'layers.json'), 'w'), indent=1)
print('BAKE done')
