# bake_room.py — свет неподвижной комнаты трассировкой лучей (Blender без окна, Cycles на видеокарте).
# Вторая версия (отзыв автора 02.12: «пиксели у теней, пикселизация у света»): запекается ВЕСЬ свет неподвижных поверхностей —
# прямой и отражённый, с мягкими тенями от настоящего размера источников. Живой свет в игре остаётся для бликов и для вещей,
# которые двигают и берут в руки.
#   Две карты: «hero» — столешница и всё, что на ней (лампа, монитор, папки, листы), плотно (≈ 1 мм на точку);
#              «room» — стены, пол, потолок, доска, мебель по бокам.
#   Два слоя: «base» — лампы над доской и окно (горят всегда); «lamp» — настольная лампа (игрок её включает).
# Вход: <dir>/room.glb, <dir>/lights.json (оси three.js). Выход: <dir>/room_baked.glb (два объекта, вторая развёртка «lm»),
#   <dir>/lm_<карта>_<слой>.npy (освещённость / π, строки снизу вверх), <dir>/layers.json.
# Запуск: blender --background --python tools/bake_room.py -- <dir> [hero=2048] [room=2048] [лучей=2048]
import bpy, sys, json, math, os
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
D = argv[0]; RES = {'hero': int(argv[1]) if len(argv) > 1 else 2048, 'room': int(argv[2]) if len(argv) > 2 else 2048}; SPP = int(argv[3]) if len(argv) > 3 else 2048
GLASS_T = float(argv[4]) if len(argv) > 4 else 0.5
HERO = ('desk_top', 'folder', 'sheet', 'lamp_', 'mon_', 'board_'); SOFT = ('coat_cloth',)      # «soft» — мягкие вещи из симуляции: у них своя ровная развёртка
conv = lambda p: Vector((p[0], -p[2], p[1]))                      # three.js (Y вверх) → Blender (Z вверх)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(D, 'room.glb'))
scene = bpy.context.scene
meshes = [o for o in scene.objects if o.type == 'MESH']
print('BAKE meshes', len(meshes))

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
scene.cycles.caustics_reflective = False; scene.cycles.caustics_refractive = False; scene.cycles.blur_glossy = 1.0
scene.cycles.sample_clamp_indirect = 3.0; scene.cycles.use_adaptive_sampling = False
w = bpy.data.worlds.new('dark'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0.0; scene.world = w
scene.view_settings.view_transform = 'Standard'

# --- два объекта со своими материалами (у каждой карты — своя картинка-приёмник)
def join(objs, name, own_uv=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = name; me = ob.data
    for i, m in enumerate(me.materials):
        if m is None: continue
        c = m.copy(); c.name = m.name.split('.')[0] + '__' + name; me.materials[i] = c
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    me.uv_layers.new(name='lm'); me.uv_layers.active_index = me.uv_layers.find('lm')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if not own_uv: bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0025, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT'); me = ob.data
    if own_uv:
        src, dst = me.uv_layers[0], me.uv_layers['lm']
        for i in range(len(src.data)): dst.data[i].uv = src.data[i].uv
    me = ob.data; me.uv_layers.active_index = me.uv_layers.find('lm'); me.uv_layers['lm'].active = True
    img = bpy.data.images.new('lm_' + name, RES[name], RES[name], alpha=False, float_buffer=True)
    for m in me.materials:
        if m is None: continue
        m.use_nodes = True; nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = img; nt.nodes.active = n
        base = m.name.split('__')[0]
        if base in ('shade_glass', 'shade_in', 'shade_rim'):          # цветное стекло пропускает свет рассеянно, белое нутро отражает
            out = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); glass = base != 'shade_in'; col = (0.16, 0.62, 0.05, 1) if glass else (0.92, 0.89, 0.82, 1)
            d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = col; t = nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = col
            mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = GLASS_T if glass else 0.5      # доля света, проходящего стекло насквозь: от неё зелёный отсвет на стене над колпаком
            nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    print('BAKE', name, 'faces', len(me.polygons), 'materials', len(me.materials)); return ob, img
hero_objs = [o for o in meshes if o.name.startswith(HERO)]; soft_objs = [o for o in meshes if o.name.startswith(SOFT)]      # до объединения: потом старые объекты исчезают
room_objs = [o for o in meshes if not o.name.startswith(HERO + SOFT)]
groups = {'hero': join(hero_objs, 'hero'), 'room': join(room_objs, 'room')}
if soft_objs: RES['soft'] = 1024; groups['soft'] = join(soft_objs, 'soft', True)

# --- источники: у каждого — настоящий размер, отсюда мягкие тени
def aim(obj, pos, target): obj.location = pos; obj.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
L = []
for d in json.load(open(os.path.join(D, 'lights.json'), encoding='utf-8')):
    point = d['layer'] == 'lamp'
    ld = bpy.data.lights.new(d['name'], 'POINT' if point else 'SPOT')
    ld.energy = d.get('bake', d['intensity']) * 4 * math.pi; ld.color = d['color']
    ld.shadow_soft_size = d.get('radius', {'lamp': 0.022, 'board': 0.07, 'window': 0.4}[d['layer']])
    if not point: ld.spot_size = min(math.pi, 2 * d['angle']); ld.spot_blend = d['penumbra']
    ob = bpy.data.objects.new(d['name'], ld); scene.collection.objects.link(ob); aim(ob, conv(d['pos']), conv(d['target']))
    L.append((d['layer'], ob))

# --- калибровка единиц: точечный источник «1 кд» в метре над площадкой
bpy.ops.mesh.primitive_plane_add(size=0.4, location=(0, 0, -40)); cal = bpy.context.active_object; cal.name = 'cal'
cm = bpy.data.materials.new('cal'); cm.use_nodes = True; cal.data.materials.append(cm)
cimg = bpy.data.images.new('cal_bake', 32, 32, alpha=False, float_buffer=True)
cn = cm.node_tree.nodes.new('ShaderNodeTexImage'); cn.image = cimg; cm.node_tree.nodes.active = cn
cl = bpy.data.lights.new('cal_light', 'POINT'); cl.energy = 4 * math.pi; cl.shadow_soft_size = 0.0
clo = bpy.data.objects.new('cal_light', cl); scene.collection.objects.link(clo); clo.location = (0, 0, -39)
for _, ob in L: ob.hide_render = True
bpy.ops.object.select_all(action='DESELECT'); cal.select_set(True); bpy.context.view_layer.objects.active = cal
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT'}, margin=2, use_clear=True)
px = list(cimg.pixels); c = (16 * 32 + 16) * 4; k = 1.0 / ((px[c] + px[c + 1] + px[c + 2]) / 3)
print('BAKE calibration k', k); clo.hide_render = True; cal.hide_render = True

# --- слои: весь свет (прямой и отражённый), без цвета поверхности
stats = {}
LAYERS = list(dict.fromkeys(ly for ly, _ in L))                  # в порядке источников: доска, лампа, окно
for layer in LAYERS:
    for ly, ob in L: ob.hide_render = ly != layer
    for name, (ob, img) in groups.items():
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=8, use_clear=True)
        R = RES[name]; buf = np.empty(R * R * 4, dtype=np.float32); img.pixels.foreach_get(buf); a = buf.reshape(R, R, 4)[..., :3]
        np.save(os.path.join(D, 'lm_%s_%s.npy' % (name, layer)), a); stats[name + '_' + layer] = float(a.mean()); print('BAKE layer', name, layer, 'mean', float(a.mean()), 'max', float(a.max()))

for _, ob in L: ob.hide_render = False
bpy.ops.object.select_all(action='DESELECT')
for name, (ob, img) in groups.items(): ob.select_set(True)
bpy.context.view_layer.objects.active = groups['hero'][0]
bpy.ops.export_scene.gltf(filepath=os.path.join(D, 'room_baked.glb'), export_format='GLB', use_selection=True, export_apply=True, export_texcoords=True, export_normals=True, export_materials='EXPORT')
json.dump({'k': k, 'res': RES, 'spp': SPP, 'layers': LAYERS, 'mean': stats}, open(os.path.join(D, 'layers.json'), 'w'), indent=1)
print('BAKE done')
