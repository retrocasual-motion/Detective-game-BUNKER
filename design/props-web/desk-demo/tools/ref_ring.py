# ref_ring.py — образец «как на самом деле»: трассировка лучей (Blender Cycles), светится только линза лампы вызова телефона.
# blender --background --python ref_ring.py -- <room.glb> <out_dir> [лучей=384]
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]; GLB, OUT = argv[0], argv[1]; SPP = int(argv[2]) if len(argv) > 2 else 384
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=GLB)
scene = bpy.context.scene; scene.render.engine = 'CYCLES'; prefs = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = t; prefs.get_devices()
        for d in prefs.devices: d.use = d.type != 'CPU'
        break
    except Exception as e: print('REF device', t, e)
scene.cycles.device = 'GPU'; scene.cycles.samples = SPP; scene.cycles.use_denoising = True; scene.cycles.max_bounces = 8
scene.render.resolution_x = 1280; scene.render.resolution_y = 720; scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'None'
lamp = [o for o in bpy.data.objects if o.type == 'MESH' and any(s.material and s.material.name.split('__')[0].split('.')[0] == 'ph_lamp' for s in o.material_slots)]
print('REF lamp objects', [o.name for o in lamp])
pts = [o.matrix_world @ Vector(c) for o in lamp for c in o.bound_box]; lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); c = (lo + hi) / 2
print('REF lamp box', tuple(round(v, 4) for v in lo), tuple(round(v, 4) for v in hi))
for m in bpy.data.materials:
    if not m.use_nodes: continue
    pr = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not pr: continue
    nm = m.name.split('__')[0].split('.')[0]
    if nm == 'ph_lamp':
        pr.inputs['Base Color'].default_value = (0.5, 0.02, 0.01, 1); pr.inputs['Emission Color'].default_value = (1, 0.05, 0.02, 1); pr.inputs['Emission Strength'].default_value = 60.0; pr.inputs['Roughness'].default_value = 0.25
    elif nm.startswith('ph_'):
        pr.inputs['Roughness'].default_value = 0.42 if nm != 'ph_lcd' else 0.2
        print('REF', m.name, tuple(round(v, 3) for v in pr.inputs['Base Color'].default_value), 'linked' if pr.inputs['Base Color'].is_linked else '')
    elif nm == 'wood_top':
        pr.inputs['Roughness'].default_value = 0.35; pr.inputs['Coat Weight'].default_value = 0.6; pr.inputs['Coat Roughness'].default_value = 0.25
w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.25, 0.4, 1.0, 1); scene.world = w
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scene.collection.objects.link(cam); scene.camera = cam
B = lambda p: Vector((p[0], -p[2], p[1]))
def aim(pos, tgt, fov):
    cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler(); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.angle = math.radians(fov); cam.data.clip_start = 0.01
views = {'room': (B((0, 1.34, 1.95)), c + Vector((-0.07, 0.0, -0.035)), 11.5), 'near': (c + Vector((-0.10, -0.33, 0.20)), c + Vector((-0.03, 0.02, -0.02)), 40)}
for vn, (pos, tgt, fov) in views.items():
    aim(pos, tgt, fov)
    for fill, tag in ((0.0, 'only'), (0.004, 'fill')):
        bg.inputs[1].default_value = fill; bpy.ops.render.render()
        for ev in (0, 3, 6):
            scene.view_settings.exposure = ev; bpy.data.images['Render Result'].save_render(os.path.join(OUT, 'ref_%s_%s_ev%d.png' % (vn, tag, ev)))
        scene.view_settings.exposure = 0
print('REF done')
