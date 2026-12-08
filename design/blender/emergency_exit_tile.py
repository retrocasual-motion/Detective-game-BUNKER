"""Blender: «Аварийный выход» для плитки карты эксперимента — точная геометрия под генерацию (автор 10.12, E2-A).

Локальная H3 по плоской опоре 5 кругов подряд ломала стык кармана шахты с комнатой (стена поперёк входа, карман
коробкой посреди пола, пропавшие стены). Здесь отсек собран формами в рамке плитки (META «Аварийный выход»:
квадрат 4,746 м, контур пола — из маски плана), рендер — серый «макет со светом», который H3 только переводит в фото.

Что в отсеке (INVENTORY 4.1: низ шахты с лестницей, дверь из шлюза; референсы 229, фото 5–6):
- комната 2,9 × 2,3 м, стены срезаны на 2,4 м: срез — бетон, внутренняя грань — окраска зоны (олива до 1 м,
  три полосы, тёплый серый выше), как у принятых плиток;
- в середине левой стены карман шахты 0,95 × 0,6 м, открыт в комнату на всю ширину; стены кармана — голый бетон;
- в кармане прямая стальная лестница у задней стенки (боковины, круглые ступени через 0,28 м, кронштейны),
  пол кармана — стальная решётка над тёмным приямком;
- дверной проём в правой стене с рамой цвета зоны, за ним тёмный проход (шлюз);
- один решётчатый плафон на верхней стене, внутренняя грань.

Запуск:
  "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P design/blender/emergency_exit_tile.py -- <out.png> [samples]
"""
import bpy, bmesh, sys, math
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS else "E:/Projects/bunker-media/places/experiment/gen/g5bl/render.png"
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 96
W = 4.746461069761509          # ширина кадра плитки, м (tile_prompts.META)
H_CUT = 2.4                    # высота среза стен
T_WALL = 0.32                  # толщина стены (срез-бетон)


def P(fx, fy):                 # доли кадра опоры → метры (y вверх)
    return ((fx - 0.5) * W, (0.5 - fy) * W)


# контур пола по маске плана (обход по часовой в кадре), проход за дверью; карман шахты — в левой части нижней
# стены (в левой стене не помещается: задняя стенка уходила за край кадра плитки, g5bl test 1)
TL, TR, BR, BL = P(.1895, .2842), P(.7974, .2289), P(.7974, .7684), P(.1895, .7132)
_ux, _uy = BL[0] - BR[0], BL[1] - BR[1]; _L = math.hypot(_ux, _uy)
U = (_ux / _L, _uy / _L)                       # вдоль нижней стены, справа налево
N = (-U[1], U[0]) if (-U[1] * 0 + U[0] * -1) > 0 else (U[1], -U[0])   # наружу (вниз по кадру)
if N[1] > 0: N = (-N[0], -N[1])
DEPTH, POCKET_FX = 0.75, (.46, .26)


def Q(fx, d=0.0):                              # точка нижней стены по доле кадра x, сдвиг d наружу
    t = (fx - .1895) / (.7974 - .1895)
    x, y = BL[0] + (BR[0] - BL[0]) * t, BL[1] + (BR[1] - BL[1]) * t
    return (x + N[0] * d, y + N[1] * d)


M1, M2 = Q(POCKET_FX[0]), Q(POCKET_FX[1])
ROOM = [TL, TR, P(.8079, .3526), P(.8079, .40), P(.95, .40), P(.95, .60), P(.8079, .60), BR,
        M1, Q(POCKET_FX[0], DEPTH), Q(POCKET_FX[1], DEPTH), M2, BL]
ANG = math.atan2(U[1], U[0])


def in_pocket(x, y):                           # за линией нижней стены
    return (x - BL[0]) * N[0] + (y - BL[1]) * N[1] > 0.02

def offset(poly, d):
    """Смещение простого многоугольника наружу на d (митра). Обход — по часовой в кадре = против часовой в метрах?
    Знак подбираем по площади."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) / 2
    s = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
        nx, ny = dy / L * s, -dx / L * s           # наружная нормаль
        lines.append(((x0 + nx * d, y0 + ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p, r), (q, t) = lines[i - 1], lines[i]
        den = r[0] * t[1] - r[1] * t[0]
        if abs(den) < 1e-9:
            out.append(q); continue
        u = ((q[0] - p[0]) * t[1] - (q[1] - p[1]) * t[0]) / den
        out.append((p[0] + r[0] * u, p[1] + r[1] * u))
    return out


def prism(name, poly, z0, z1, mat=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vb = [bm.verts.new((x, y, z0)) for x, y in poly]
    f = bm.faces.new(vb)
    bmesh.ops.recalc_face_normals(bm, faces=[f])
    if f.normal.z > 0: f.normal_flip()
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=(0, 0, z1 - z0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if mat: ob.data.materials.append(mat)
    return ob


def box(name, c, size, mat, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=(0, 0, rot_z))
    ob = bpy.context.object; ob.name = name; ob.scale = size
    ob.data.materials.append(mat); return ob


def cyl(name, c, r, depth, mat, rot=(0, 0, 0), verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=c, rotation=rot)
    ob = bpy.context.object; ob.name = name; ob.data.materials.append(mat); return ob


def boolean(target, cutter, op="DIFFERENCE"):
    m = target.modifiers.new("b", "BOOLEAN"); m.object = cutter; m.operation = op; m.solver = "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    cutter.hide_render = True; cutter.hide_viewport = True


def mat_plain(name, rgb, rough=0.85, metal=0.0, noise=0.0, scale=18.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if noise:
        tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = scale
        tx.inputs["Detail"].default_value = 8
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 1 - noise; mr.inputs["To Max"].default_value = 1 + noise
        nt.links.new(tx.outputs["Fac"], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0
        mul.inputs[6].default_value = (*rgb, 1)
        cv = nt.nodes.new("ShaderNodeCombineColor")
        for k in range(3): nt.links.new(mr.outputs["Result"], cv.inputs[k])
        nt.links.new(cv.outputs["Color"], mul.inputs[7])
        nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*rgb, 1)
    return m


def mat_wall_paint():
    """Внутренняя грань стен комнаты: олива до 1,0 м, три тонкие полосы 1,02–1,12 м, тёплый серый выше."""
    m = bpy.data.materials.new("paint"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.8
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    OLIVE, GREY, STRIPE = (0.115, 0.115, 0.05), (0.36, 0.33, 0.29), (0.20, 0.19, 0.11)
    col = nt.nodes.new("ShaderNodeMix"); col.data_type = "RGBA"
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 1.0
    nt.links.new(sep.outputs["Z"], lt.inputs[0]); nt.links.new(lt.outputs[0], col.inputs["Factor"])
    col.inputs[6].default_value = (*GREY, 1); col.inputs[7].default_value = (*OLIVE, 1)
    last = col
    for z in (1.03, 1.07, 1.11):          # полосы по 2 см
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "SUBTRACT"; a.inputs[1].default_value = z
        nt.links.new(sep.outputs["Z"], a.inputs[0])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(a.outputs[0], ab.inputs[0])
        st = nt.nodes.new("ShaderNodeMath"); st.operation = "LESS_THAN"; st.inputs[1].default_value = 0.01
        nt.links.new(ab.outputs[0], st.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        nt.links.new(st.outputs[0], mx.inputs["Factor"]); nt.links.new(last.outputs[2], mx.inputs[6])
        mx.inputs[7].default_value = (*STRIPE, 1); last = mx
    nt.links.new(last.outputs[2], b.inputs["Base Color"])
    return m


def build():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    FLOOR = mat_plain("floor", (0.20, 0.20, 0.19), 0.9, noise=0.06, scale=40)
    CONC = mat_plain("concrete", (0.46, 0.45, 0.42), 0.95, noise=0.18, scale=9)
    SHAFT = mat_plain("shaft", (0.27, 0.265, 0.25), 0.95, noise=0.14, scale=12)
    ROCK = mat_plain("rock", (0.018, 0.018, 0.018), 1.0)
    STEEL = mat_plain("steel", (0.55, 0.55, 0.53), 0.45, metal=0.6)
    GRATE = mat_plain("grate", (0.40, 0.40, 0.38), 0.5, metal=0.7)
    PIT = mat_plain("pit", (0.11, 0.11, 0.105), 0.95)
    DARKP = mat_plain("darkp", (0.02, 0.02, 0.02), 1.0)
    FRAME = mat_plain("frame", (0.115, 0.115, 0.05), 0.6, metal=0.3)
    PAINT = mat_wall_paint()

    inner = prism("inner", ROOM, -0.6, H_CUT + 1, None)
    # стены: по брусу снаружи каждой грани контура (с запасом T на концах), затем вычесть внутренность —
    # так у вогнутых углов (вход в карман, дверь) брус не перекрывает проём
    n = len(ROOM); ar = sum(ROOM[i][0] * ROOM[(i + 1) % n][1] - ROOM[(i + 1) % n][0] * ROOM[i][1] for i in range(n))
    sg = 1 if ar > 0 else -1
    parts = []
    for i in range(n):
        (x0, y0), (x1, y1) = ROOM[i], ROOM[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy)
        nx, ny = dy / L * sg, -dx / L * sg
        c = ((x0 + x1) / 2 + nx * T_WALL / 2, (y0 + y1) / 2 + ny * T_WALL / 2, H_CUT / 2)
        parts.append(box(f"w{i}", c, (L + 2 * T_WALL, T_WALL, H_CUT), CONC, rot_z=math.atan2(dy, dx)))
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
    walls = parts[0]; walls.name = "walls"
    walls.data.materials.append(PAINT); walls.data.materials.append(SHAFT)
    m = walls.modifiers.new("u", "BOOLEAN"); m.operation = "UNION"; m.solver = "EXACT"; m.use_self = True
    m.object = prism("nothing", [(9, 9), (9.1, 9), (9.1, 9.1)], 0, 0.1, None)
    bpy.ops.object.modifier_apply(modifier=m.name)
    boolean(walls, inner)
    me = walls.data
    for p in me.polygons:
        c = walls.matrix_world @ p.center
        if abs(p.normal.z) > 0.5: p.material_index = 0; continue
        inside = point_in(ROOM, (c.x + p.normal.x * 0.03, c.y + p.normal.y * 0.03))
        if not inside: p.material_index = 0; continue
        p.material_index = 2 if in_pocket(c.x, c.y) else 1
    # порода вокруг: тёмный массив чуть ниже среза; внутренность и стены вырезаны
    rock = prism("rock", [(-W, -W), (W, -W), (W, W), (-W, W)], 0.0, H_CUT - 0.002, ROCK)
    boolean(rock, inner)
    # пол комнаты и прохода, приямок кармана и решётка
    room_only = [p for p in ROOM]
    fl = prism("floor", room_only, -0.02, 0.0, FLOOR)
    e = 0.01
    pk = prism("pk", [Q(POCKET_FX[0] + .003, -e), Q(POCKET_FX[0] + .003, DEPTH + e), Q(POCKET_FX[1] - .003, DEPTH + e),
                      Q(POCKET_FX[1] - .003, -e)], -0.5, 0.01, None)
    boolean(fl, pk)
    wid = math.hypot(M1[0] - M2[0], M1[1] - M2[1])
    mid = ((M1[0] + M2[0]) / 2, (M1[1] + M2[1]) / 2)
    at = lambda along, out: (mid[0] + U[0] * along + N[0] * out, mid[1] + U[1] * along + N[1] * out)
    box("pit", (*at(0, DEPTH / 2), -0.12), (wid, DEPTH, 0.02), PIT, rot_z=ANG)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=int(wid / 0.035), y_subdivisions=int(DEPTH / 0.035), size=1,
                                    location=(*at(0, DEPTH / 2), -0.01), rotation=(0, 0, ANG))
    g = bpy.context.object; g.name = "grate"; g.scale = (wid, DEPTH, 1)
    bpy.ops.object.transform_apply(scale=True)
    wf = g.modifiers.new("wf", "WIREFRAME"); wf.thickness = 0.006; wf.use_even_offset = False
    g.data.materials.append(GRATE)
    # лестница у задней стенки кармана (обращена к камере): боковины, ступени, кронштейны — до среза, без загибов
    so = DEPTH - 0.16
    for al in (-0.22, 0.22):
        box("rail", (*at(al, so), H_CUT / 2 - 0.01), (0.012, 0.05, H_CUT - 0.02), STEEL, rot_z=ANG)
        for z in (0.5, 1.4, 2.2):
            box("bracket", (*at(al, DEPTH - 0.08), z), (0.012, 0.16, 0.05), STEEL, rot_z=ANG)
    z = 0.25
    while z < H_CUT - 0.05:
        cyl("rung", (*at(0, so), z), 0.013, 0.44, STEEL, rot=(0, math.pi / 2, ANG)); z += 0.28
    # защитная клеть (BL 1–3: без неё лестница сверху читалась как лавка): полукольца от 1,0 м до среза и
    # пять продольных прутьев — сверху дают узнаваемые дуги, как на фото 7 листа 229
    rc = 0.36
    for z in (1.0, 1.45, 1.9, 2.33):
        bpy.ops.mesh.primitive_torus_add(major_radius=rc, minor_radius=0.012, major_segments=40, minor_segments=8,
                                         location=(*at(0, so), z))
        t = bpy.context.object; t.data.materials.append(STEEL)
        # оставить только половину кольца со стороны комнаты (наружу от стены — к камере)
        bm = bmesh.new(); bm.from_mesh(t.data)
        cx, cy = at(0, so)
        kill = [v for v in bm.verts if (v.co.x * U[1] * 0 + 0) or ((t.matrix_world @ v.co).x - cx) * N[0]
                + ((t.matrix_world @ v.co).y - cy) * N[1] > 0.0]
        bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(t.data); bm.free()
    for k in range(5):
        a = math.pi * (k + 1) / 6
        al, out = rc * math.cos(a), -rc * math.sin(a)
        box("cage_bar", (*at(al, so + out), (1.0 + H_CUT) / 2), (0.014, 0.014, H_CUT - 1.0), STEEL, rot_z=ANG)
    # дверь: рама цвета зоны по проёму правой стены
    xd = P(.8079, 0)[0]; yt, yb = P(0, .40)[1], P(0, .60)[1]
    for yy in (yt, yb):
        box("jamb", (xd + T_WALL / 2, yy, 1.05), (T_WALL + 0.02, 0.06, 2.1), FRAME)
    box("head", (xd + T_WALL / 2, (yt + yb) / 2, 2.13), (T_WALL + 0.02, yt - yb + 0.06, 0.06), FRAME)
    # проход за дверью — тёмный (шлюз не освещён)
    box("beyond", (P(.88, 0)[0], (yt + yb) / 2, 0.005), (0.6, yt - yb, 0.01), DARKP)
    # лампа: решётчатый плафон на верхней стене
    lx = P(.49, 0)[0]
    ty = ROOM[0][1] + (ROOM[1][1] - ROOM[0][1]) * (lx - ROOM[0][0]) / (ROOM[1][0] - ROOM[0][0])
    GLASS = bpy.data.materials.new("glass"); GLASS.use_nodes = True
    bb = GLASS.node_tree.nodes["Principled BSDF"]; bb.inputs["Emission Color"].default_value = (1, 0.86, 0.66, 1)
    bb.inputs["Emission Strength"].default_value = 6.0; bb.inputs["Base Color"].default_value = (0.9, 0.88, 0.85, 1)
    cyl("plafond_base", (lx, ty - 0.04, 2.15), 0.11, 0.08, STEEL, rot=(math.pi / 2, 0, 0), verts=24)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, location=(lx, ty - 0.1, 2.15)); s = bpy.context.object
    s.data.materials.append(GLASS)
    for k in range(4):
        a = k * math.pi / 4
        bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.006, location=(lx, ty - 0.1, 2.15),
                                         rotation=(math.pi / 2, a, 0))
        bpy.context.object.data.materials.append(STEEL)
    ld = bpy.data.lights.new("lamp", "POINT"); ld.energy = 140; ld.shadow_soft_size = 0.06
    ld.color = (1.0, 0.88, 0.72)
    lo = bpy.data.objects.new("lamp", ld); lo.location = (lx, ty - 0.22, 2.1); sc.collection.objects.link(lo)
    # камера: высоко над центром кадра, длинный объектив — «в коробку», как у принятых плиток
    cd = bpy.data.cameras.new("cam"); cd.lens = 36 * 15.0 / W; cd.sensor_width = 36; cd.sensor_fit = "HORIZONTAL"
    co = bpy.data.objects.new("cam", cd); co.location = (0, 0, 15.0); sc.collection.objects.link(co); sc.camera = co
    sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
    # слабый заполняющий свет сверху, чтобы тени не проваливались в ноль
    fd = bpy.data.lights.new("fill", "AREA"); fd.energy = 55; fd.size = 4.0; fd.color = (0.9, 0.92, 1.0)
    fo = bpy.data.objects.new("fill", fd); fo.location = (0.3, 0.2, 6.0); sc.collection.objects.link(fo)
    sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    try:
        sc.cycles.device = "GPU"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA", "HIP"):
            try:
                prefs.compute_device_type = t; prefs.get_devices()
                if any(d.type == t for d in prefs.devices):
                    for d in prefs.devices: d.use = True
                    break
            except Exception:
                pass
    except Exception:
        sc.cycles.device = "CPU"
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.resolution_x = sc.render.resolution_y = 2048
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
    print("RENDER", OUT)


def point_in(poly, pt):
    x, y = pt; ins = False; n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): ins = not ins
    return ins


build()
