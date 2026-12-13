"""50-1: три расстановки радиопоста (автор 13.12: «приёмник — на столе, он же с ним работает»; «угол не пустой»).
A — стойка на столе оператора; B — на приставном столе буквой Г, под рукой; C — по нынешнему тексту 50, у окна.
blender -b bunker_ring_v3.blend -P layouts_50_1.py -- <папка с face.png> <выход без расширения> <A|B|C> [ширина, px]"""
import bpy, json, sys
from mathutils import Vector as V
D, OUT, K, *R = sys.argv[sys.argv.index("--") + 1:]; PX = int(R[0]) if R else 1440
o = bpy.data.objects; sc = bpy.context.scene; Z = V((0, 0, 1))
E0, E1 = V((6.86, 13.90, 0)), V((8.14, 16.50, 0))                # торцевая стена
W0, W1 = V((8.20, 16.47, 0)), V((10.93, 14.80, 0))               # стена шахты: от угла к окну
DU, DV, D0 = V((8.83 - 6.94, 12.79 - 13.9, 0)).normalized(), V((.35, .61, 0)).normalized(), V((6.94, 13.9, 0))   # стол: вдоль к двери, к оператору
EN = V(((E1 - E0).y, -(E1 - E0).x, 0)).normalized(); EU = (E1 - E0).normalized()
def mat(n, col, r=.6, img=None, em=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = r
    if img:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img)
        for s in ("Base Color", "Emission Color"): m.node_tree.links.new(t.outputs[0], b.inputs[s])
        b.inputs["Emission Strength"].default_value = em
    return m
def box(n, c, f, w, d, z0, h, m):                                # c — центр задней грани на полу, f — куда смотрит
    f = f.normalized(); r = f.cross(Z) * -1
    q = [c + r * (sx * w / 2) + f * (d if y else 0) + Z * (z0 + (h if z else 0)) for z in (0, 1) for y in (0, 1) for sx in (-1, 1)]
    me = bpy.data.meshes.new(n); me.from_pydata(q, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new(n, me))
def tube(n, pts, r, m):
    cu = bpy.data.curves.new(n, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1)
    cu.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(n, cu))
steel, olive, wood = mat("s", (.30, .31, .30), .4), mat("ol", (.13, .13, .07), .5), mat("w", (.36, .24, .13), .5)
black, grey, card, chrome = mat("bk", (.03, .03, .03), .5), mat("g", (.45, .45, .43)), mat("cb", (.42, .31, .19)), mat("ch", (.8, .8, .8), .2)
def rack(c, f, z, k=1):                                             # c — центр задней грани
    f = f.normalized(); right = f.cross(Z) * -1                  # справа для зрителя перед стойкой
    box("стойка", c, f, .478 * k, .298 * k, z, .39 * k, olive); g = c + f * (.298 * k + .003)
    me = bpy.data.meshes.new("лицо"); me.from_pydata([g - right * .239 * k + Z * z, g + right * .239 * k + Z * z, g + right * .239 * k + Z * (z + .39 * k), g - right * .239 * k + Z * (z + .39 * k)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", p) for i, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    me.materials.append(mat("face", (1, 1, 1), .5, D + "/face.png", .7)); sc.collection.objects.link(bpy.data.objects.new("лицо", me))
    t = c + f * .04 * k + Z * (z + .39 * k); tube("штырь", [t + right * .19 * k, t - right * .34 * k + Z * .30 * k], .004, chrome)
    return c + right * .12 * k + Z * (z + .30 * k)                       # гнездо антенны сзади
def table(c, f, w, d):
    box("стол", c, f, w, d, .70, .035, steel); box("полка", c, f, w - .06, d - .04, .20, .02, steel); r = f.normalized().cross(Z)
    for a in (-1, 1):
        for y in (.02, d - .05): box("нога", c + r * a * (w / 2 - .03) + f.normalized() * y, f, .035, .035, .02, .68, steel)
def shelving(c, f):                                              # открытый стеллаж: катушки, коробки, папки
    r = f.normalized().cross(Z)
    for a in (-1, 1):
        for y in (0, .36): box("ст", c + r * a * .42 + f.normalized() * y, f, .03, .03, .02, 1.75, steel)
    for z in (.12, .62, 1.12, 1.62): box("п", c, f, .87, .39, z, .025, steel)
    for a, z, w, h, m in ((-.2, .145, .34, .26, card), (.2, .145, .3, .2, black), (-.22, .645, .3, .3, black), (.18, .645, .36, .22, card), (-.16, 1.145, .4, .28, grey), (.24, 1.145, .2, .18, black), (.1, 1.645, .4, .2, card)):
        box("вещь", c + r * a + f.normalized() * .06, f, w, .26, z, h, m)
def cabinet(c, f, w=.9, h=1.0):
    box("шкаф", c, f, w, .42, .06, h - .06, grey); r = f.normalized().cross(Z)
    box("щель", c + f.normalized() * .42, f, .006, .003, .1, h - .16, black)
    if h < 1.3:
        for a, ww, hh, m in ((-.22, .34, .22, card), (.2, .22, .16, black)): box("вещь", c + r * a + f.normalized() * .08, f, ww, .26, h, hh, m)
for n in ("m_Радиопост_стойка приёмника",): o[n].hide_render = True
for k in list(o):
    if k.type == "LIGHT": k.hide_render = True
    if k.type == "MESH" and k.name.startswith("f_Радиопост"): k.data.materials.append(mat("пол", (.36, .37, .35)))
    elif k.name.startswith("m_Радиопост"): k.data.materials.append(wood if "стол" in k.name else grey)
wl = (W1 - W0).normalized(); WN = V((wl.y, -wl.x, 0)); WN = WN if (V((9, 13.5, 0)) - W0).dot(WN) > 0 else -WN
TOP = .77
def desk(u, v): return D0 + DU * u + DV * v
inter = V((10.45, 15.11, .95))
mon = 1.25 if K == "A" else .75
box("монитор", desk(mon, .04 if K == "A" else .12), DV + DU * (0 if K == "A" else .25), .42, .05, TOP + .08, .34, black); box("нога м", desk(mon, .12), DV, .2, .16, TOP, .08, black)
box("клавиатура", desk(mon, .42), DV, .44, .16, TOP, .02, black); box("журнал", desk(mon + .45, .36), DV + DU * .1, .30, .21, TOP, .02, olive)
tube("кружка", [desk(mon + .75, .25) + Z * TOP, desk(mon + .75, .25) + Z * (TOP + .09)], .04, grey)
lampu = 1.80 if K == "A" else .28; lp = desk(lampu, .12); tube("лампа", [lp + Z * TOP, lp + Z * (TOP + .38), lp + DV * .16 + Z * (TOP + .36)], .012, grey)
if K == "A":
    s = rack(desk(.20, .36), DV * .42 + DU * .90, TOP); tube("антенна", [s, E0 + EU * .28 + EN * .02 + Z * 1.3, E0 + EU * .28 + EN * .02 + Z * 2.7], .011, black)
    shelving(W0 + wl * .62, WN)
elif K == "B":
    c = E0 + EU * 1.45 + EN * .03
    for n in ("m_Радиопост_стул", "m_Радиопост_спинка"): o[n].location += DU * .30; table(c, EN, 1.0, .52); s = rack(c + EN * .10 - EU * .05, EN - DU * 0, .735); tube("антенна", [s, c + EU * .12 + Z * 1.4, c + EU * .12 + Z * 2.7], .011, black)
    cabinet(W0 + wl * 1.15, WN)
else:
    c = W0 + wl * 1.95 + WN * .03; table(c, WN, .95, .5); s = rack(c + WN * .09, WN, .735); tube("антенна", [s, c + wl * -.15 + Z * 1.4, c + wl * -.15 + Z * 2.7], .011, black)
    cabinet(W0 + wl * .62, WN, .85, 1.8)
def light(n, p, w, r, col):
    l = bpy.data.lights.new(n, "POINT"); l.energy = w; l.shadow_soft_size = r; l.color = col; q = bpy.data.objects.new(n, l); q.location = p; sc.collection.objects.link(q)
light("лампа", lp + DV * .2 + Z * (TOP + .30), 10, .05, (1, .78, .5)); light("вспышка", V((10.2, 12.6, 2.45)), 42, .5, (1, .97, .92))
C = next(x for x in json.load(open("E:/Projects/bunker-media/blender/places_v3/cams.json", encoding="utf8")) if x["id"] == "50-1")
cd = bpy.data.cameras.new("c"); cd.sensor_width = 23.6; cd.lens = 17; cd.clip_start = .05; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam)
cam.location = C["pos"]; cam.rotation_euler = (V(C["tgt"]) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam
sc.render.engine = "CYCLES"; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.render.resolution_x = PX; sc.render.resolution_y = PX * 2 // 3; sc.render.resolution_percentage = 100
sc.render.filepath = OUT + K + ".png"; sc.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
