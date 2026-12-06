"""Проба вида: винтовая восточная лестница вместо прямого марша (автор 06.12: «покажи визуально, стоит ли
переписывать канон»). НЕ канон и не замена — отдельная сцена для сравнения.

Схема: круглая шахта Ø 5,0 м, высота уровня 4,0 м (как U в блокауте). Марш винтом вдоль стены, открытый
колодец Ø 2,0 м в центре — в него и падают (около 4 м на бетон, как в каноне). Сверху у двери — площадка-сектор
с ограждением по краю колодца; угловая стойка — где ограждение площадки встречает поручень марша (там, где в каноне
рвётся литая плита). Внизу — дверь узла. Палитра — как у принятой лестницы: графит + олива.

Запуск: blender -b --factory-startup -P design/blender/spiral_stair_probe.py
Картинки → E:/Projects/bunker-media/blender/spiral_probe/
"""
import bpy, bmesh, math, os
from mathutils import Vector

OUT = "E:/Projects/bunker-media/blender/spiral_probe"
os.makedirs(OUT, exist_ok=True)
U = 4.0                     # перепад уровней
R_OUT, R_IN = 2.5, 1.0      # стена шахты, край колодца
N_STEPS = 22                # подступёнок ≈ 0,18 м
SWEEP = math.radians(250)   # марш — 250° (проступь на линии хода r 1,75 ≈ 0,33 м... ≈ 0,30 м)
A_TOP = math.radians(90)    # угол начала марша у площадки
LAND_A = math.radians(80)   # площадка — сектор 80° у двери


def hexc(h, a=1.0):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


CONC, CONC_D, GRAPH, OLIVE, STEEL = hexc("#9a948a"), hexc("#6f6a62"), hexc("#3d3f40"), hexc("#6b6b45"), hexc("#8d9092")
DOOR, FLOOR, RED_T = hexc("#4f8f96"), hexc("#86817a"), hexc("#d9c23a")

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
COL = bpy.context.scene.collection


def mesh(name, bm, color):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.color = color; COL.objects.link(ob); return ob


def P(a, r, z): return (r * math.cos(a), r * math.sin(a), z)


def ring_sector(name, a0, a1, r0, r1, z0, z1, color, n=24):
    bm = bmesh.new(); vs = []
    for z in (z0, z1):
        row = [bm.verts.new(P(a0 + (a1 - a0) * i / n, r0, z)) for i in range(n + 1)]
        row += [bm.verts.new(P(a1 - (a1 - a0) * i / n, r1, z)) for i in range(n + 1)]
        vs.append(row)
    L = len(vs[0])
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
    for i in range(L):
        j = (i + 1) % L
        bm.faces.new((vs[0][i], vs[0][j], vs[1][j], vs[1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh(name, bm, color)


def tube(name, pts, r, color, k=10):
    bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        p = Vector(p)
        t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        a = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(a).normalized(); v = t.cross(u).normalized()
        rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * j / k) * u + math.sin(2 * math.pi * j / k) * v)) for j in range(k)])
    for a, b in zip(rings, rings[1:]):
        for j in range(k):
            bm.faces.new((a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return mesh(name, bm, color)


def post(name, a, r, z0, z1, color=OLIVE, w=0.05):
    bm = bmesh.new()
    c = P(a, r, 0)
    ret = bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = c[0] + v.co.x * w; v.co.y = c[1] + v.co.y * w; v.co.z = z0 + (v.co.z + 0.5) * (z1 - z0)
    return mesh(name, bm, color)


# ---------------- шахта: пол, стена (разрез — половина стены снята для вида сбоку), верхний этаж вокруг
ring_sector("пол подножия", 0, 2 * math.pi, 0.0, R_OUT, -0.2, 0.0, FLOOR, n=64)
def wall(cut):
    if cut:   # снята передняя половина (y < 0) для аксонометрии
        return ring_sector("стена шахты (разрез)", 0, math.pi, R_OUT, R_OUT + 0.3, 0.0, U + 2.6, CONC, n=48)
    return ring_sector("стена шахты", 0, 2 * math.pi, R_OUT, R_OUT + 0.3, 0.0, U + 2.6, CONC, n=96)

# ---------------- площадка у двери (верх): сектор над началом марша
a_land0 = A_TOP; a_land1 = A_TOP + LAND_A
ring_sector("площадка", a_land0, a_land1, R_IN, R_OUT, U - 0.2, U, GRAPH)
# ---------------- ступени: клинья, марш вниз по часовой (угол убывает от A_TOP)
rise = U / N_STEPS
for i in range(N_STEPS - 1):
    a1 = A_TOP - SWEEP * i / N_STEPS; a0 = A_TOP - SWEEP * (i + 1) / N_STEPS
    z = U - rise * (i + 1)
    ring_sector(f"ступень {i}", a0, a1 + math.radians(1.0), R_IN, R_OUT, z - 0.05, z, GRAPH, n=4)
# косоур у колодца — винтовая полоса
bm = bmesh.new(); lo, hi = [], []
n = 80
for i in range(n + 1):
    a = A_TOP - SWEEP * i / n; z = U - U * i / n
    lo.append(bm.verts.new(P(a, R_IN - 0.02, z - 0.35))); hi.append(bm.verts.new(P(a, R_IN - 0.02, z + 0.02)))
for i in range(n):
    bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]))
mesh("косоур колодца", bm, GRAPH)
# поручень марша по краю колодца + стойки через 4 ступени
rail = [P(A_TOP - SWEEP * i / 80, R_IN + 0.04, U + 1.0 - U * i / 80) for i in range(81)]
tube("поручень марша", rail, 0.024, OLIVE)
mid = [P(A_TOP - SWEEP * i / 80, R_IN + 0.04, U + 0.5 - U * i / 80) for i in range(81)]
tube("перекладина марша", mid, 0.016, OLIVE)
for i in range(4, N_STEPS, 4):
    a = A_TOP - SWEEP * i / N_STEPS; z = U - rise * i
    post(f"стойка марша {i}", a, R_IN + 0.04, z, z + 1.0)
# ограждение площадки по краю колодца: от угловой стойки (A_TOP) до стены
ang = [a_land0 + (a_land1 - a_land0) * i / 24 for i in range(25)]
tube("поручень площадки", [P(a, R_IN + 0.04, U + 1.0) for a in ang], 0.024, OLIVE)
tube("перекладина площадки", [P(a, R_IN + 0.04, U + 0.5) for a in ang], 0.016, OLIVE)
post("угловая стойка (здесь рвётся плита)", a_land0, R_IN + 0.04, U, U + 1.05, OLIVE, 0.06)
post("стойка площадки", a_land0 + LAND_A / 2, R_IN + 0.04, U, U + 1.0)
# литая плита под угловой стойкой (место старой трещины)
ring_sector("литая плита угловой стойки", a_land0 - math.radians(4), a_land0 + math.radians(6), R_IN - 0.05, R_IN + 0.35, U - 0.24, U + 0.01, CONC_D, n=4)
# двери: верх — у площадки, низ — узел (рамки на стене)
for nm, a, z in (("дверь площадки", a_land0 + LAND_A * 0.6, U), ("дверь узла", A_TOP - SWEEP - math.radians(40), 0.0)):
    ring_sector(nm, a - math.radians(10), a + math.radians(10), R_OUT - 0.02, R_OUT + 0.01, z, z + 2.1, DOOR, n=6)
# плафоны на стене
for a, z in ((a_land0 + 0.3, U + 2.3), (math.radians(-60), 2.4)):
    post("плафон", a, R_OUT - 0.08, z, z + 0.2, hexc("#e8e2c8"), 0.12)
# лента ограждения 13.10 поперёк площадки у угла (как в каноне — после падения)
tube("лента", [P(a_land0 + 0.02, R_IN + 0.1, U + 0.95), P(a_land0 + 0.35, R_OUT - 0.1, U + 0.95)], 0.01, RED_T)
# тело на бетоне подножия: силуэт-брусок под угловой стойкой (падение в колодец ~4 м)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co.x *= 1.7; v.co.y *= 0.45; v.co.z = (v.co.z + 0.5) * 0.22
ob = mesh("тело (силуэт)", bm, hexc("#5a4a42")); ob.location = (0.2, 0.15, 0.0); ob.rotation_euler = (0, 0, math.radians(30))

# ---------------- рендер
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "OBJECT"; sh.show_cavity = True; sh.show_shadows = True
sh.show_object_outline = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 860
sc.render.image_settings.file_format = "JPEG"
cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); COL.objects.link(cam); sc.camera = cam


def shot(fname, pos, tgt, lens, wall_cut=False, ortho=None):
    w = wall(wall_cut)
    cam.location = pos
    d = Vector(tgt) - Vector(pos); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam_d.type = "ORTHO" if ortho else "PERSP"
    if ortho: cam_d.ortho_scale = ortho
    cam_d.lens = lens; cam_d.sensor_width = 23.6; cam_d.clip_start = 0.02
    sc.render.filepath = os.path.join(OUT, fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(w, do_unlink=True)


door_a = a_land0 + LAND_A * 0.6
shot("S1_s_ploshchadki_vniz.jpg", P(door_a - 0.1, R_IN + 0.45, U + 1.6), P(door_a + math.pi, 0.7, 0.0), 14)  # как 22-02: у ограждения, вниз в колодец
shot("S2_snizu_u_podnozhiya.jpg", P(A_TOP - SWEEP - 0.7, R_OUT - 0.4, 1.55), P(a_land0, R_IN, U + 0.6), 14)  # снизу на угол площадки
shot("S3_razrez_sboku.jpg", (0.0, -11.0, 7.5), (0.0, 0.0, 2.2), 35, wall_cut=True)                           # разрез: стена спереди снята
shot("S4_plan_sverhu.jpg", (0.0, 0.0, 14.0), (0.0, 0.0, 0.0), 35, ortho=6.5)
print("DONE", OUT)
