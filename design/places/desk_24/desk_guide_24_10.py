"""Серый макет кадра 24-10 со стороны кресла: стол v3 + вещи по местам с FINAL 24-08 (числа сняты с кадра).
blender -b bunker_ring_v3.blend -P desk_guide_24_10.py -- OUT.jpg [open]  (blend не сохраняется)
open — нижний ящик выдвинут на 11 см, в нём 8 стиков HealthWay под резинкой (A-308, ST-1); кадр опущен на 85/1600"""
import bpy, sys, math
from mathutils import Vector, Matrix
out = sys.argv[sys.argv.index('--') + 1]; OPEN = 'open' in sys.argv
def mat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .6; return m
def box(c, s, col, rz=0, rx=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object
    o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Diagonal((*s, 1))
    o.data.materials.append(mat('g', col)); return o
def cyl(c, r, h, col):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=c); bpy.context.object.data.materials.append(mat('g', col))
for o in list(bpy.data.objects):
    if o.name in ('m_Кабинет руководителя_стол', 'm_Кабинет руководителя_кресло'): o.hide_render = True
W = (.16, .05, .025); T = 4.77
for n, c in (('ковёр', (.55, .42, .24)), ('шкаф со стеклом', (.30, .07, .03)), ('приставной столик', (.30, .07, .03)), ('дорожная сумка', (.01, .01, .01))):
    o = bpy.data.objects['m_Кабинет руководителя_' + n]; o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat(n, c))
box((-.02, 13.525, T - .02), (1.6, .75, .04), W)
for x in (-.58, .54): box((x, 13.525, 4.37), (.44, .68, .70), W)
for i, z in enumerate((4.62, 4.40, 4.17)):
    y = 13.17 - (.11 if OPEN and i == 2 else 0)
    box((-.58, y, z), (.38, .02, .19), (.24, .08, .04)); cyl((-.58, y - .02, z), .018, .03, (.7, .55, .25))
if OPEN:
    for x in (-.765, -.395): box((x, 13.14, 4.165), (.012, .14, .16), (.35, .2, .1))
    box((-.58, 13.14, 4.10), (.36, .14, .01), (.35, .2, .1))
    for k in range(8):
        x = -.665 + k * .0235; box((x, 13.125, 4.215), (.021, .105, .006), (.9, .9, .88), rz=(k % 3 - 1) * 1.5)
        box((x, 13.092, 4.2185), (.0205, .022, .002), (.03, .35, .08))
    box((-.583, 13.135, 4.220), (.19, .003, .003), (.45, .22, .08))
box((.54, 13.17, 4.39), (.38, .02, .62), (.24, .08, .04))
box((-.02, 13.2, 4.68), (.66, .02, .10), (.2, .07, .035))
box((.50, 13.70, T + .235), (.40, .04, .33), (.012, .012, .014), rz=-18); cyl((.50, 13.72, T + .01), .11, .02, (.6, .6, .6)); cyl((.5, 13.73, T + .06), .02, .1, (.02, .02, .02))
box((.25, 13.47, T + .012), (.43, .15, .02), (.02, .02, .022), rz=-8); box((.30, 13.28, T + .015), (.06, .10, .03), (.02, .02, .02))
box((-.08, 13.30, T + .018), (.34, .24, .035), (.02, .02, .024))
box((-.27, 13.68, T + .012), (.31, .23, .022), (.03, .16, .55), rz=-10)
cyl((-.49, 13.72, T + .05), .04, .10, (.5, .38, .25)); box((-.61, 13.46, T + .035), (.20, .17, .06), (.75, .7, .58), rz=10)
cyl((-.69, 13.76, T + .015), .08, .03, (.7, .5, .15)); cyl((-.69, 13.76, T + .22), .011, .42, (.7, .5, .15))
box((-.60, 13.74, T + .46), (.26, .02, .02), (.7, .5, .15)); cyl((-.47, 13.72, T + .36), .06, .13, (.7, .5, .15))
pos, tgt = Vector((-.22, 12.36, 5.88)), Vector((-.0, 13.52, 4.66))
cd = bpy.data.cameras.new('g'); cam = bpy.data.objects.new('g', cd); bpy.context.collection.objects.link(cam)
cd.angle = math.radians(62); cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
cd.clip_start = .05
if OPEN: cd.shift_y = -85 / 1600
ld = bpy.data.lights.new('f', 'POINT'); ld.energy = 110; l = bpy.data.objects.new('f', ld); l.location = pos + Vector((.1, .05, .12)); bpy.context.collection.objects.link(l)
s = bpy.context.scene; s.camera = cam; s.render.resolution_x, s.render.resolution_y = 1600, 1200; s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'JPEG'; s.render.filepath = out; bpy.ops.render.render(write_still=True)
