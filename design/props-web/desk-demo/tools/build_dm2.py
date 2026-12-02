# build_dm2.py — демо стола следователя, вариант DM-2: вещи строит Blender (скриптом, без окна).
# Общая основа — та же, что у DM-1: комната и столешница берутся из выгрузки DM-1 (<dm1>/room.glb), свет и страница общие.
# Здесь заново, средствами Blender: лампа-«банкир» (сглаживание, стекло с настоящей толщиной), монитор (фаски модификатором,
# прорези охлаждения вычитанием), бумаги и папки (симуляция ткани), плащ (симуляция ткани).
# Износ считается по форме и запекается в карты: потемнение в углублениях (затенённость), блеск на выступающих кромках (кривизна).
# Выход: <out>/room.glb (все формы, имена материалов как у DM-1 плюс lamp_metal и mon_plastic), <out>/dm2.blend,
#        <tex>/lamp_metal_{a,r,n}, <tex>/mon_plastic_{a,r,n} — карты цвета, шероховатости и нормалей.
# Запуск: blender --background --python tools/build_dm2.py -- <dm1 bake> <out bake2> <tex DM-1> <tex2> [размер карт=2048]
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
DM1, OUT, TEX1, TEX2 = argv[0], argv[1], argv[2], argv[3]; RES = int(argv[4]) if len(argv) > 4 else 2048
BUILD_LAMP = len(argv) > 5 and argv[5] == 'lamp'      # прежняя лампа, построенная в Blender (проба 02.12); без аргумента лампа остаётся кодовой
os.makedirs(OUT, exist_ok=True); os.makedirs(TEX2, exist_ok=True); random.seed(2009)
T = 0.77; LAMP = (-0.60, -0.10); LS = 1.12; SH = dict(L=0.27, a=0.078, b=0.064, y=0.335, z=0.045, tilt=0.30); MON = dict(x=0.44, z=-0.2, ry=-0.13)
B = lambda x, y, z: Vector((x, -z, y))                              # оси three.js (Y вверх) → Blender (Z вверх)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(DM1, 'room.glb'))
scene = bpy.context.scene
for o in list(scene.objects):                                       # вещи DM-1 убрать, комнату и столешницу оставить
    if o.type == 'MESH' and o.name.startswith(('lamp_', 'mon_') if BUILD_LAMP else ('mon_',)): bpy.data.objects.remove(o, do_unlink=True)

def material(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    return m
def obj(name, verts, faces, mats=()):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return ob
def active(ob):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
def apply_mods(ob):
    active(ob)
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def subsurf(ob, lv=1): m = ob.modifiers.new('sub', 'SUBSURF'); m.levels = lv; m.render_levels = lv
def bevel(ob, w, seg=3, ang=math.radians(35)): m = ob.modifiers.new('bev', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = ang; m.harden_normals = False
def lathe(name, prof, mat, seg=96):                                 # тело вращения вокруг Z; prof — [(радиус, высота)], м
    V, F, n = [], [], len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, h in prof: V.append((r * math.cos(a), r * math.sin(a), h))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1): F.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    return obj(name, V, F, [mat])
def box(name, w, d, h, mat, bw=0.003, seg=3):                       # ящик w (X) × d (Y) × h (Z) с фасками
    bpy.ops.mesh.primitive_cube_add(size=1); ob = bpy.context.active_object; ob.name = name; ob.scale = (w, d, h); bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(mat); bevel(ob, bw, seg, math.radians(30)); ob.modifiers.new('wn', 'WEIGHTED_NORMAL')
    for p in ob.data.polygons: p.use_smooth = True
    return ob
def place(ob, pos, rot=None, parent=None):
    ob.location = pos
    if rot: ob.rotation_euler = rot
    if parent: ob.parent = parent
    return ob
def join(objs, name):
    for o in objs: apply_mods(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = name; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return ob
def recalc(ob):
    active(ob); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')

brass, plastic = material('lamp_metal', (0.69, 0.55, 0.34), 0.26, 1.0), material('mon_plastic', (0.012, 0.012, 0.013), 0.55)
g_out, g_in, g_rim = material('shade_glass', (0.01, 0.3, 0.06), 0.1), material('shade_in', (0.9, 0.87, 0.8), 0.5), material('shade_rim', (0.02, 0.4, 0.1), 0.15)

if BUILD_LAMP:
    # ================= лампа-«банкир»
    mm = 0.001
    root = bpy.data.objects.new('lamp_root', None); scene.collection.objects.link(root); root.location = B(LAMP[0], T, LAMP[1]); root.scale = (LS, LS, LS)
    prof = [(0, 0), (76, 0), (79.5, 1.2), (80.5, 3.2), (80.5, 4.8), (79.5, 6.6), (77, 7.6), (71, 8.8), (64, 9.6), (61.5, 11), (60, 13.5), (57, 18), (49, 22.6), (37, 26.3), (28, 27.8), (24.5, 29.4), (23, 32),
            (22, 36), (23.2, 38.6), (24.2, 40.6), (24.2, 42.6), (22.6, 45), (19.5, 47.2), (15, 49.6), (12.4, 52.6), (11.4, 56), (11, 62), (7, 62.6), (0, 62.6)]
    base = lathe('lamp_base', [(r * mm, h * mm) for r, h in prof], brass); subsurf(base, 1); base.parent = root
    stem = lathe('lamp_stem', [(0.0068, 0.062), (0.0068, 0.297)], brass, 32); stem.parent = root
    for h in (0.066, 0.292):
        c = lathe('lamp_collar', [(0.0068, h - 0.007), (0.0092, h - 0.005), (0.0106, h - 0.0015), (0.0106, h + 0.0015), (0.0092, h + 0.005), (0.0068, h + 0.007)], brass, 48); subsurf(c, 1); c.parent = root
    cu = bpy.data.curves.new('lamp_arm', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('NURBS'); pts = [(0, 0, 0.294), (0, -0.002, 0.318), (0, -0.012, 0.333), (0, -0.03, 0.339), (0, -SH['z'], 0.339)]
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts): p.co = (*co, 1)
    sp.use_endpoint_u = True; sp.order_u = 4; cu.bevel_depth = 0.0062; cu.bevel_resolution = 8; cu.resolution_u = 16
    arm = bpy.data.objects.new('lamp_arm', cu); scene.collection.objects.link(arm); arm.parent = root; cu.materials.append(brass)
    active(arm); bpy.ops.object.convert(target='MESH'); arm = bpy.context.active_object
    for p in arm.data.polygons: p.use_smooth = True
    # колпак: одна поверхность + толщина стекла модификатором (наружная оболочка, белое нутро, кромка — три материала)
    hood = bpy.data.objects.new('lamp_hood', None); scene.collection.objects.link(hood); hood.parent = root; hood.location = (0, -SH['z'], SH['y']); hood.rotation_euler = (SH['tilt'], 0, 0)
    NU, NV, F0 = 72, 40, 1.86; V, F = [], []
    for i in range(NU + 1):
        t = i / NU * 2 - 1; k = (1 - abs(t) ** 4.5) ** (1 / 4.5)
        for j in range(NV + 1):
            f = (j / NV * 2 - 1) * F0; V.append((t * SH['L'] / 2 * (0.86 + 0.14 * k), -SH['a'] * math.sin(f) * (0.25 + 0.75 * k), SH['b'] * math.cos(f) * (0.55 + 0.45 * k) - SH['b'] * 0.25))
    for i in range(NU):
        for j in range(NV):
            p0 = i * (NV + 1) + j; p1 = p0 + NV + 1; F.append((p0, p1, p1 + 1, p0 + 1))
    shade = obj('lamp_shade', V, F, [g_out, g_in, g_rim]); shade.parent = hood
    active(shade); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    uvl = shade.data.uv_layers.new(name='UVMap')                         # развёртка — ровная сетка: вдоль колпака и поперёк; у обеих оболочек стекла она общая
    for l in shade.data.loops:
        i, j = divmod(l.vertex_index, NV + 1); uvl.data[l.index].uv = (i / NU, j / NV)
    rcv = shade.copy(); rcv.data = shade.data.copy(); rcv.name = 'glow_rcv'; scene.collection.objects.link(rcv); subsurf(rcv, 1)     # поверхность-приёмник: на неё считается свет колбы
    so = shade.modifiers.new('glass', 'SOLIDIFY'); so.thickness = 0.0036; so.offset = -1; so.use_rim = True; so.material_offset = 1; so.material_offset_rim = 2; so.use_even_offset = True
    subsurf(shade, 1)
    sock = lathe('lamp_socket', [(0, -0.036), (0.014, -0.036), (0.017, -0.033), (0.017, 0.033), (0.014, 0.036), (0, 0.036)], brass, 40); sock.parent = hood; sock.rotation_euler = (0, math.pi / 2, 0); sock.location = (0, 0, 0.012); subsurf(sock, 1)
    fin = lathe('lamp_finial', [(0, 0), (0.011, 0), (0.0122, 0.0016), (0.012, 0.0032), (0.0085, 0.0058), (0.0056, 0.0105), (0.0062, 0.013), (0.0076, 0.0158), (0.0062, 0.019), (0.0036, 0.0214), (0, 0.0222)], brass, 48); subsurf(fin, 1)
    fin.parent = hood; fin.location = (0, 0, SH['b'] * 0.75 - 0.001)
    # цепочка: шарики и шар на конце
    beads = []
    for i in range(26):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0017, segments=12, ring_count=8, location=(0.052 + math.sin(i * 0.5) * 0.0004, -(SH['z'] + 0.012 + i * 0.0006), SH['y'] - 0.012 - i * 0.0043)); beads.append(bpy.context.active_object)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0058, segments=24, ring_count=16, location=(0.052, -(SH['z'] + 0.012 + 26 * 0.0006), SH['y'] - 0.012 - 26 * 0.0043 - 0.004)); beads.append(bpy.context.active_object)
    for b_ in beads:
        b_.data.materials.append(brass); b_.parent = root
        for p in b_.data.polygons: p.use_smooth = True
    bpy.context.view_layer.update()
    lamp_metal = join([base, stem, arm, sock, fin] + [o for o in scene.objects if o.name.startswith('lamp_collar')] + beads, 'lamp_metal_all'); recalc(lamp_metal)
    apply_mods(shade); active(shade); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); shade.name = 'lamp_shade_all'
    apply_mods(rcv); active(rcv); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    BULB = [hood.matrix_world @ Vector((x, 0, -0.006)) for x in (-0.045, -0.022, 0, 0.022, 0.045)]                  # колба — пять точек вдоль патрона

# ================= монитор: плоский ЖК 19 дюймов 5 : 4
sw, sh_, bz, bb = 0.376, 0.301, 0.019, 0.03; W, Hh = sw + 2 * bz, sh_ + bz + bb; cy = 0.118 + Hh / 2
mroot = bpy.data.objects.new('mon_root', None); scene.collection.objects.link(mroot); mroot.location = B(MON['x'], T, MON['z']); mroot.rotation_euler = (0, 0, MON['ry'])
head = bpy.data.objects.new('mon_head', None); scene.collection.objects.link(head); head.parent = mroot; head.location = (0, 0, cy); head.rotation_euler = (-0.07, 0, 0)
def cutter(w, d, h, loc):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); c = bpy.context.active_object; c.scale = (w, d, h); bpy.ops.object.transform_apply(scale=True); c.display_type = 'WIRE'; c.hide_render = True; return c
body = box('mon_body', W, 0.036, Hh, plastic, 0.0045, 4); body.parent = head; body.location = (0, -0.001, 0)
cut = cutter(sw, 0.02, sh_, (0, -0.0222, (bb - bz) / 2)); cut.parent = head                                   # утопленный экран: рамка выше стекла на 3 мм
bm = body.modifiers.new('screen', 'BOOLEAN'); bm.object = cut; bm.operation = 'DIFFERENCE'; body.modifiers.move(len(body.modifiers) - 1, 0)
back = box('mon_back', W * 0.74, 0.034, Hh * 0.72, plastic, 0.012, 5); back.parent = head; back.location = (0, 0.03, 0.004)
vents = []
for r in range(2):
    for i in range(14):
        v = cutter(0.0035, 0.03, 0.03, (-0.091 + i * 0.014, 0.046, 0.05 - r * 0.045)); v.parent = head; vents.append(v)
        m = back.modifiers.new('vent', 'BOOLEAN'); m.object = v; m.operation = 'DIFFERENCE'; back.modifiers.move(len(back.modifiers) - 1, 0)
btns = []
for i in range(5):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0026, depth=0.0024, vertices=20, rotation=(math.pi / 2, 0, 0)); bt = bpy.context.active_object; bt.name = 'mon_btn'; bt.parent = head
    bt.location = (W / 2 - 0.03 - i * 0.014, -0.0195, -Hh / 2 + bb / 2 - 0.002); bt.data.materials.append(plastic); bevel(bt, 0.0005, 2); btns.append(bt)
neck = box('mon_neck', 0.07, 0.03, 0.125, plastic, 0.006, 4); neck.parent = mroot; neck.location = (0, 0.045, 0.075)
hinge = box('mon_hinge', 0.09, 0.022, 0.04, plastic, 0.008, 4); hinge.parent = mroot; hinge.location = (0, 0.036, 0.135)
foot = box('mon_foot', 0.25, 0.19, 0.014, plastic, 0.005, 4); foot.parent = mroot; foot.location = (0, 0.02, 0.007)
fm = foot.modifiers.new('round', 'BEVEL'); fm.width = 0.03; fm.segments = 8; fm.limit_method = 'ANGLE'; fm.angle_limit = math.radians(80); fm.affect = 'EDGES'; foot.modifiers.move(len(foot.modifiers) - 1, 0)
bpy.context.view_layer.update()
mon = join([body, back, neck, hinge, foot] + btns, 'mon_plastic_all')
for c in [cut] + vents: bpy.data.objects.remove(c, do_unlink=True)
for e in ((root, hood) if BUILD_LAMP else ()) + (mroot, head): bpy.data.objects.remove(e, do_unlink=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'dm2_stage1.blend'))
print('DM2 forms: monitor', len(mon.data.polygons), 'lamp built here:', BUILD_LAMP)

# ================= износ по форме: карты цвета, шероховатости и нормалей (запекание)
scene.render.engine = 'CYCLES'; prefs = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = t; prefs.get_devices()
        for d in prefs.devices: d.use = d.type != 'CPU'
        break
    except Exception as e: print('DM2 device', t, e)
scene.cycles.device = 'GPU'; scene.cycles.samples = 64; scene.view_settings.view_transform = 'Standard'
def glow_bake():
    """Свечение стекла: сколько света колбы приходит в каждую точку колпака изнутри (с тенью от патрона и отсветом нутра). Карта tex2/shade_glow.jpg."""
    import numpy as np
    me = rcv.data; c = sum(BULB, Vector()) / len(BULB)
    if sum((c - p.center).dot(p.normal) for p in me.polygons) < 0:
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.reverse_faces(b, faces=b.faces); b.to_mesh(me); b.free()
    m = bpy.data.materials.new('glow_rcv'); m.use_nodes = True; N = m.node_tree.nodes; p = N['Principled BSDF']; p.inputs['Base Color'].default_value = (0.85, 0.85, 0.85, 1); p.inputs['Roughness'].default_value = 1.0
    me.materials.clear(); me.materials.append(m)
    for f in me.polygons: f.material_index = 0
    W_, H_ = 1024, 512; img = bpy.data.images.new('shade_glow_f', W_, H_, alpha=False, float_buffer=True); t = N.new('ShaderNodeTexImage'); t.image = img; N.active = t
    lamps = []
    for q in BULB:
        ld = bpy.data.lights.new('glow', 'POINT'); ld.energy = 4; ld.shadow_soft_size = 0.012; lo = bpy.data.objects.new('glow', ld); scene.collection.objects.link(lo); lo.location = q; lamps.append(lo)
    shade.hide_render = True; scene.cycles.samples = 256; active(rcv); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True); shade.hide_render = False
    a = np.empty(W_ * H_ * 4, dtype=np.float32); img.pixels.foreach_get(a); a = a.reshape(H_, W_, 4)[..., 0]
    for _ in range(10):                                              # молочное стекло рассеивает: карта смягчается
        q = np.pad(a, 1, mode='edge'); a = (q[:-2, :-2] + q[:-2, 1:-1] + q[:-2, 2:] + q[1:-1, :-2] + q[1:-1, 1:-1] + q[1:-1, 2:] + q[2:, :-2] + q[2:, 1:-1] + q[2:, 2:]) / 9
    a = np.clip(a / np.percentile(a, 99.7), 0, 1) ** 1.9 * 0.95 + 0.05; print('DM2 glow min/mean', round(float(a.min()), 3), round(float(a.mean()), 3))
    e = a ** (1 / 2.2); out = bpy.data.images.new('shade_glow', W_, H_, alpha=False); out.colorspace_settings.name = 'Non-Color'
    out.pixels.foreach_set(np.dstack([e, e, e, np.ones_like(e)]).astype(np.float32).ravel()); out.filepath_raw = os.path.join(TEX2, 'shade_glow.jpg'); out.file_format = 'JPEG'; scene.render.image_settings.quality = 94; out.save()
    for lo in lamps: bpy.data.objects.remove(lo, do_unlink=True)
    bpy.data.objects.remove(rcv, do_unlink=True)
if BUILD_LAMP: glow_bake()
scene.cycles.samples = 64
def unwrap(ob):
    active(ob); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004, area_weight=0.0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
def wear_bake(ob, m, name, photo, base_rough, dark, edge_gain, tile, bump):
    """Материал: фото поверхности (по трём осям), темнее и шершавее в углублениях, светлее и глаже на выступающих кромках."""
    unwrap(ob); nt = m.node_tree; N, Lk = nt.nodes, nt.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); pr = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (tile, tile, tile); Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
    if photo:
        im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(photo); im.projection = 'BOX'; im.projection_blend = 0.25; Lk.new(mp.outputs['Vector'], im.inputs['Vector']); col = im.outputs['Color']
    else:
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*pr.inputs['Base Color'].default_value[:3], 1); col = rgb.outputs[0]
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.samples = 32; ao.inputs['Distance'].default_value = 0.012
    geo = N.new('ShaderNodeNewGeometry'); ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.52; ramp.color_ramp.elements[1].position = 0.62; Lk.new(geo.outputs['Pointiness'], ramp.inputs['Fac'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; nz.inputs['Detail'].default_value = 6; Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Lk.new(ao.outputs['AO'], inv.inputs[1])              # 1 − затенённость
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 0.7; Lk.new(inv.outputs[0], pw.inputs[0])
    dm = N.new('ShaderNodeMath'); dm.operation = 'MULTIPLY'; Lk.new(pw.outputs[0], dm.inputs[0]); Lk.new(nz.outputs['Fac'], dm.inputs[1])                 # грязь в углублениях — неровно
    def mixc(blend, fac, a_sock, b_col):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = blend; x.inputs[7].default_value = (*b_col, 1); Lk.new(fac, x.inputs[0]); Lk.new(a_sock, x.inputs[6]); return x.outputs[2]
    c_dirt = mixc('MULTIPLY', dm.outputs[0], col, dark)
    em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.inputs[1].default_value = edge_gain; Lk.new(ramp.outputs['Color'], em.inputs[0])
    c_final = mixc('ADD', em.outputs[0], c_dirt, (0.25, 0.22, 0.16) if photo else (0.05, 0.05, 0.05))
    r1 = N.new('ShaderNodeMath'); r1.operation = 'MULTIPLY_ADD'; r1.inputs[1].default_value = 0.55; r1.inputs[2].default_value = base_rough; Lk.new(dm.outputs[0], r1.inputs[0])
    r2 = N.new('ShaderNodeMath'); r2.operation = 'MULTIPLY_ADD'; r2.inputs[1].default_value = -0.10; Lk.new(ramp.outputs['Color'], r2.inputs[0]); Lk.new(r1.outputs[0], r2.inputs[2])
    r3 = N.new('ShaderNodeMath'); r3.operation = 'MULTIPLY_ADD'; r3.inputs[1].default_value = 0.10; Lk.new(nz.outputs['Fac'], r3.inputs[0]); Lk.new(r2.outputs[0], r3.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.0004
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 2600 if not photo else 900; nz2.inputs['Detail'].default_value = 3; Lk.new(tc.outputs['Object'], nz2.inputs['Vector']); Lk.new(nz2.outputs['Fac'], bp.inputs['Height'])
    emis = N.new('ShaderNodeEmission'); tex = N.new('ShaderNodeTexImage'); N.active = tex
    def run(kind, sock, colorspace, ext):
        img = bpy.data.images.new(name + '_' + kind, RES, RES, alpha=False); img.colorspace_settings.name = colorspace; tex.image = img
        active(ob)
        if kind == 'n': Lk.new(pr.outputs[0], out.inputs['Surface']); Lk.new(bp.outputs['Normal'], pr.inputs['Normal']); bpy.ops.object.bake(type='NORMAL', margin=8, use_clear=True)
        else: Lk.new(sock, emis.inputs['Color']); Lk.new(emis.outputs[0], out.inputs['Surface']); bpy.ops.object.bake(type='EMIT', margin=8, use_clear=True)
        img.filepath_raw = os.path.join(TEX2, name + '_' + kind + ext); img.file_format = 'PNG' if ext == '.png' else 'JPEG'; scene.render.image_settings.quality = 92; img.save()
    run('a', c_final, 'sRGB', '.jpg'); run('r', r3.outputs[0], 'Non-Color', '.jpg'); run('n', None, 'Non-Color', '.png')
    Lk.new(pr.outputs[0], out.inputs['Surface'])
    for s_, k in (('Base Color', 'a'), ('Roughness', 'r')):          # дальше материал читает запечённые карты (для «идеального» рендера)
        t2 = N.new('ShaderNodeTexImage'); t2.image = bpy.data.images[name + '_' + k]; Lk.new(t2.outputs['Color'], pr.inputs[s_])
    print('DM2 baked', name)
if BUILD_LAMP: wear_bake(lamp_metal, brass, 'lamp_metal', os.path.join(TEX1, 'brass_a.jpg'), 0.2, (0.32, 0.24, 0.14), 0.5, 7.0, 0.25)
wear_bake(mon, plastic, 'mon_plastic', None, 0.5, (2.2, 2.0, 1.8), 0.6, 1.0, 0.35)       # у пластика в углублениях — светлая пыль

# ================= плащ на вешалке: симуляция ткани (складки ложатся сами — то, чего кодом не сделать)
def coat_sim():
    for o in list(scene.objects):
        if o.type == 'MESH' and o.name.startswith('coat'): bpy.data.objects.remove(o, do_unlink=True)
    cx, cy, top, hgt = -1.52, 0.10, 1.70, 1.22; NU, NV = 96, 56; V, F = [], []
    for j in range(NV + 1):
        t = j / NV; a, b_ = 0.20 + 0.10 * t, 0.07 + 0.13 * t
        for i in range(NU):
            f = 2 * math.pi * i / NU; n = 1 + (0.02 + 0.13 * t) * math.sin(f * 7 + 0.6) + 0.02 * random.uniform(-1, 1)      # запас ткани книзу — он и ляжет складками
            V.append((cx + a * math.cos(f) * n, cy + b_ * math.sin(f) * n, top - hgt * t))
    for j in range(NV):
        for i in range(NU): F.append((j * NU + i, (j + 1) * NU + i, (j + 1) * NU + (i + 1) % NU, j * NU + (i + 1) % NU))      # обход — нормалью наружу
    coat = obj('coat_cloth', V, F, [material('coat', (0.25, 0.2, 0.12), 0.9)])
    uv = coat.data.uv_layers.new(name='UVMap'); g_ = lambda u, v: (0.01 + 0.98 * u, 0.99 - 0.98 * v)          # развёртка — ровная сетка: по ней же ляжет карта света
    for p in coat.data.polygons:
        j, i = divmod(p.index, NU); q = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
        for li, (a_, b2) in zip(p.loop_indices, q): uv.data[li].uv = g_(a_ / NU, b2 / NV)
    vg = coat.vertex_groups.new(name='pin'); vg.add(list(range(0, 2 * NU)), 1.0, 'REPLACE')                       # плечевой шов держится на вешалке
    bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=1.9, location=(-1.62, 0.2, 0.95)); pole = bpy.context.active_object; pole.name = 'coat_collider'; pole.modifiers.new('col', 'COLLISION')
    cl = coat.modifiers.new('cloth', 'CLOTH'); s = cl.settings; s.quality = 10; s.mass = 0.35; s.tension_stiffness = 12; s.compression_stiffness = 12; s.shear_stiffness = 4; s.bending_stiffness = 0.6
    s.vertex_group_mass = 'pin'; s.air_damping = 2.0; cs = cl.collision_settings; cs.use_self_collision = True; cs.self_distance_min = 0.006; cs.distance_min = 0.008; cs.collision_quality = 3
    scene.frame_start = 1; scene.frame_end = 70
    for f in range(1, 71): scene.frame_set(f)
    active(coat); bpy.ops.object.modifier_apply(modifier='cloth'); bpy.data.objects.remove(pole, do_unlink=True)
    subsurf(coat, 1); apply_mods(coat)
    for p in coat.data.polygons: p.use_smooth = True
    z = [v.co.z for v in coat.data.vertices]; print('DM2 coat faces', len(coat.data.polygons), 'z', round(min(z), 2), round(max(z), 2)); return coat
try: coat_sim()
except Exception as e: print('DM2 coat failed:', e)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'dm2.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type == 'MESH': o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'room.glb'), export_format='GLB', use_selection=True, export_apply=True, export_texcoords=True, export_normals=True, export_materials='EXPORT', export_image_format='NONE')
print('DM2 done')
