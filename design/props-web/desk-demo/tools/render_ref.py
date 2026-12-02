# render_ref.py — «идеальный» рендер той же сцены трассировкой лучей (Blender Cycles): потолок качества, с которым сравнивается
# то, что считает браузер. Те же формы (в том числе кодовая лампа), те же фото поверхностей, те же источники, та же камера.
# Стекло лампы здесь настоящее: свет колбы проходит белое нутро и зелёный слой насквозь, колба — светящийся шар.
# Запуск: blender --background <bake2>/dm2.blend --python tools/render_ref.py -- <bake2> <tex> <out.png> [лучей=512] [лампа 1|0] [вид=desk|lamp|lampf] [сила лампы=1.5] [выдержка=0]
import bpy, sys, os, json, math
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
D, TEX, OUTF = argv[0], argv[1], argv[2]; SPP = int(argv[3]) if len(argv) > 3 else 512; LAMP_ON = (argv[4] != '0') if len(argv) > 4 else True
VIEW = argv[5] if len(argv) > 5 else 'desk'; LG = float(argv[6]) if len(argv) > 6 else 1.5; EXPO = float(argv[7]) if len(argv) > 7 else 0.0
scene = bpy.context.scene; B = lambda p: Vector((p[0], -p[2], p[1])); T = 0.77
VIEWS = {'desk': ((0, 1.34, 1.95), (0, 1.10, -0.5), 48), 'lamp': ((-0.22, T + 0.36, 0.62), (-0.6, T + 0.23, -0.05), 40), 'lampf': ((-0.47, T + 0.2, 0.5), (-0.6, T + 0.24, -0.08), 38)}
scene.render.engine = 'CYCLES'; prefs = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = t; prefs.get_devices()
        for d in prefs.devices: d.use = d.type != 'CPU'
        break
    except Exception as e: print('REF device', t, e)
scene.cycles.device = 'GPU'; scene.cycles.samples = SPP; scene.cycles.use_denoising = True; scene.cycles.max_bounces = 12; scene.cycles.transmission_bounces = 10; scene.cycles.diffuse_bounces = 8
scene.cycles.sample_clamp_indirect = 10.0; scene.cycles.caustics_reflective = False; scene.cycles.caustics_refractive = False
scene.render.resolution_x = 1600; scene.render.resolution_y = 900; scene.render.resolution_percentage = 100; scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'None'; scene.view_settings.exposure = EXPO
w = bpy.data.worlds.new('dark'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0.0; scene.world = w

def tex(m, file, scale=(1, 1), offset=(0, 0), tint=None, rough=None):
    # развёртка в Blender перевёрнута по вертикали относительно страницы (правило glTF): v' = 1 − v, затем повтор и сдвиг как на странице
    nt = m.node_tree; N, L = nt.nodes, nt.links; pr = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(TEX, file)); col = im.outputs['Color']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale[0], -scale[1], 1); mp.inputs['Location'].default_value = (offset[0], scale[1] + offset[1], 0)
    L.new(tc.outputs['UV'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], im.inputs['Vector'])
    if tint:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0; mx.inputs[7].default_value = (*tint, 1); L.new(col, mx.inputs[6]); col = mx.outputs[2]
    L.new(col, pr.inputs['Base Color'])
    if rough is not None: pr.inputs['Roughness'].default_value = rough
def milk(m, color, fac, gloss):
    # молочное стекло: часть света проходит насквозь рассеянно
    nt = m.node_tree; N, L = nt.nodes, nt.links; pr = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    pr.inputs['Base Color'].default_value = (*color, 1); pr.inputs['Roughness'].default_value = gloss; pr.inputs['Coat Weight'].default_value = 1.0 if gloss < 0.2 else 0.0
    tr = N.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (*color, 1); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = fac
    L.new(pr.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
def setp(pr, **kw):
    for k, v in kw.items():
        if k in pr.inputs: pr.inputs[k].default_value = v
for m in bpy.data.materials:
    if not m.use_nodes: continue
    k = m.name.split('.')[0]; pr = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if pr is None: continue
    if k == 'wood_top': tex(m, 'wood_a.jpg', rough=0.32); setp(pr, **{'Coat Weight': 0.55, 'Coat Roughness': 0.2})
    elif k == 'wood_dark': tex(m, 'wood_a.jpg', (0.45, 1.1), tint=(0.25, 0.2, 0.17))
    elif k == 'frame': tex(m, 'wood_a.jpg', (0.5, 6), tint=(0.68, 0.53, 0.39))
    elif k == 'wall': tex(m, 'wall_a.jpg', (1 / 1.5, 1 / 1.5))
    elif k == 'cork': tex(m, 'board_a.jpg', (1 / 1.9, 1 / 1.07), (0.5, 0.5))
    elif k == 'card': tex(m, 'folder_a.jpg')
    elif k == 'shade_glass': milk(m, (0.03, 0.42, 0.06), 0.55, 0.08)
    elif k == 'shade_rim': milk(m, (0.06, 0.55, 0.12), 0.6, 0.15)
    elif k == 'shade_in': milk(m, (0.92, 0.89, 0.82), 0.6, 0.45)
    elif k in ('lamp_brass', 'lamp_bead'): setp(pr, **{'Base Color': (0.39, 0.255, 0.072, 1), 'Metallic': 1.0, 'Roughness': 0.22, 'Anisotropic': 0.3})
    elif k == 'coat': setp(pr, **{'Base Color': (0.25, 0.2, 0.12, 1), 'Sheen Weight': 0.4})

for d in json.load(open(os.path.join(D, 'lights.json'), encoding='utf-8')):
    point = d['layer'] == 'lamp'
    if point:
        if not LAMP_ON: continue
        r = d.get('radius', 0.022); bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=32, ring_count=16, location=B(d['pos'])); sp = bpy.context.active_object; sp.name = 'ref_bulb'
        bm = bpy.data.materials.new('ref_bulb'); bm.use_nodes = True; N, L = bm.node_tree.nodes, bm.node_tree.links; em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*d['color'], 1)
        em.inputs[1].default_value = d.get('bake', d['intensity']) * LG / (math.pi * r * r); L.new(em.outputs[0], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs['Surface']); sp.data.materials.append(bm)      # шар той же силы света, что точечный источник запекания
        continue
    ld = bpy.data.lights.new(d['name'], 'SPOT'); ld.energy = d['intensity'] * 4 * math.pi; ld.color = d['color']
    ld.shadow_soft_size = {'board': 0.07, 'window': 0.4}[d['layer']]; ld.spot_size = min(math.pi, 2 * d['angle']); ld.spot_blend = d['penumbra']
    ob = bpy.data.objects.new(d['name'], ld); scene.collection.objects.link(ob); pos, tg = B(d['pos']), B(d['target']); ob.location = pos; ob.rotation_euler = (tg - pos).to_track_quat('-Z', 'Y').to_euler()
# экран монитора (тёмное стекло, выключен)
bpy.ops.mesh.primitive_plane_add(size=1); sc = bpy.context.active_object; sc.scale = (0.38, 0.305, 1); sm = bpy.data.materials.new('ref_screen'); sm.use_nodes = True
p = sm.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (0.004, 0.005, 0.006, 1); p.inputs['Roughness'].default_value = 0.26; sc.data.materials.append(sm)
root = bpy.data.objects.new('r', None); scene.collection.objects.link(root); root.location = B((0.44, T, -0.2)); root.rotation_euler = (0, 0, -0.13)
head = bpy.data.objects.new('h', None); scene.collection.objects.link(head); head.parent = root; head.location = (0, 0, 0.118 + 0.35 / 2); head.rotation_euler = (-0.07, 0, 0)
sc.parent = head; sc.location = (0, -0.0125, 0.0055); sc.rotation_euler = (math.pi / 2, 0, 0)
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); scene.collection.objects.link(co); scene.camera = co
e_, l_, fov = VIEWS[VIEW]; eye, look = B(e_), B(l_); co.location = eye; co.rotation_euler = (look - eye).to_track_quat('-Z', 'Y').to_euler()
cam.sensor_fit = 'VERTICAL'; cam.angle_y = math.radians(fov); cam.clip_start = 0.03
scene.render.filepath = OUTF; scene.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('REF done', OUTF)
