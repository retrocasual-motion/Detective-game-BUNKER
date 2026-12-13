"""50-1: набросок радиопоста с настоящей стойкой (ART-119, 478 × 390 × 298 мм) на стальном столике у окна.
Запуск: blender -b bunker_ring_v3.blend -P sketch_50_1.py -- <папка с face.png> <выход.png> [x сдвиг вдоль стены] [ширина, px]"""
import bpy, json, math, sys
from mathutils import Vector as V, Matrix
D, OUT, *R = sys.argv[sys.argv.index("--") + 1:]
SH = float(R[0]) if R else 0.35; PX = int(R[1]) if len(R) > 1 else 1440
o = bpy.data.objects
old = o["m_Радиопост_стойка приёмника"]; P = [old.matrix_world @ v.co for v in old.data.vertices]
c = sum(P, V()) / len(P); e = [(P[j] - P[0]) for j in range(1, 8)]
L = min((x for x in e if abs(x.z) < .01 and abs(x.length - 1.3) < .03), key=lambda x: x.length).normalized()
win = o["окно поста: перфолист"]; w = sum((win.matrix_world @ V(b) for b in win.bound_box), V()) / 8
if (w - c).dot(L) < 0: L = -L                       # L — вдоль стены к окну
N = V((-L.y, L.x, 0)); cam0 = V((10.7, 11.9, 0))
if (cam0 - c).dot(N) < 0: N = -N                    # N — от стены в комнату
wall = c - N * .275; wall.z = 0
def mat(n, col, r=.6, img=None, em=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = r
    if img:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img)
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = em
    return m
def box(n, a, d, z0, l, t, h, m):                   # a — вдоль стены от c, d — задняя грань от стены
    me = bpy.data.meshes.new(n); q = [wall + L * (a + sx * l / 2) + N * (d + (t if y else 0)) + V((0, 0, z0 + (h if z else 0)))
        for z in (0, 1) for y in (0, 1) for sx in (-1, 1)]
    me.from_pydata(q, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m)
    ob = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(ob); return ob
grey, steel, olive = mat("g", (.42, .42, .40)), mat("s", (.30, .31, .30), .4), mat("ol", (.13, .13, .07), .5)
old.hide_render = True; H0 = .74
box("стол стойки", SH, .03, H0 - .035, .95, .50, .035, steel)
for sx in (-.44, .44):
    for d in (.05, .48): box("нога", SH + sx, d, .02, .035, .035, H0 - .055, steel)
box("полка", SH, .05, .20, .88, .45, .02, steel)
box("стойка", SH, .12, H0, .478, .298, .39, olive)
f = bpy.data.meshes.new("лицо"); y = .12 + .298 + .002
# лицо смотрит на N; слева для зрителя, стоящего в комнате, — вдоль зритель-право = N × Z
right = (-N).cross(V((0, 0, 1))).normalized(); g = wall + L * SH + N * y
f.from_pydata([g - right * .239 + V((0, 0, H0)), g + right * .239 + V((0, 0, H0)), g + right * .239 + V((0, 0, H0 + .39)), g - right * .239 + V((0, 0, H0 + .39))], [], [(0, 1, 2, 3)])
uv = f.uv_layers.new(); [setattr(uv.data[i], "uv", p) for i, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
f.materials.append(mat("face", (1, 1, 1), .5, D + "/face.png", .9)); bpy.context.scene.collection.objects.link(bpy.data.objects.new("лицо", f))
# штырь антенны и кабель наружной антенны
def tube(n, pts, r, m):
    cu = bpy.data.curves.new(n, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1)
    cu.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new(n, cu))
top = wall + L * SH + N * .16 + V((0, 0, H0 + .39)); black = mat("bk", (.02, .02, .02), .5)
tube("штырь", [top + right * .19, top - right * .38 + V((0, 0, .33))], .004, mat("ch", (.8, .8, .8), .2))
a = wall + L * SH + right * .12 + N * .11 + V((0, 0, H0 + .30)); b = wall + L * SH - right * .10 + N * .02
tube("кабель", [a, a - N * .05 + V((0, 0, .02)), b + V((0, 0, 1.35)), b + V((0, 0, 2.6))], .011, black)
for k in o:
    if k.type == "MESH" and k.name.startswith("f_Радиопост"): k.data.materials.append(mat("пол", (.36, .37, .35)))
    elif k.name.startswith("m_Радиопост"): k.data.materials.append(mat("мб", (.40, .33, .24) if "стол" in k.name else (.45, .45, .43)))
# свет: настольная лампа у дальнего края стола, вспышка в потолок
sc = bpy.context.scene
def light(n, p, w, r, col):
    l = bpy.data.lights.new(n, "POINT"); l.energy = w; l.shadow_soft_size = r; l.color = col; q = bpy.data.objects.new(n, l); q.location = p; sc.collection.objects.link(q)
for k in o:
    if k.type == "LIGHT": k.hide_render = True
t = o["m_Радиопост_стол оператора"]; tc = sum((t.matrix_world @ V(b) for b in t.bound_box), V()) / 8
light("лампа", tc + V((-.45, .45, .85)), 22, .06, (1, .78, .5)); light("вспышка", V((10.2, 12.6, 2.45)), 34, .5, (1, .97, .92))
C = next(x for x in json.load(open("E:/Projects/bunker-media/blender/places_v3/cams.json", encoding="utf8")) if x["id"] == "50-1")
cd = bpy.data.cameras.new("c"); cd.sensor_width = 23.6; cd.lens = 17; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam)
cam.location = C["pos"]; tg = V(C["tgt"]); cam.rotation_euler = (tg - cam.location).to_track_quat("-Z", "Y").to_euler(); cd.clip_start = .05; sc.camera = cam
sc.render.engine = "CYCLES"; sc.cycles.samples = 96; sc.cycles.use_denoising = True; sc.render.resolution_x = PX; sc.render.resolution_y = PX * 2 // 3; sc.render.resolution_percentage = 100
sc.render.filepath = OUT; sc.render.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "AgX"
bpy.ops.render.render(write_still=True)
