import bpy, json, math, numpy as np, sys
from mathutils import Vector, Quaternion
cid, W, H, x0, y0, x1, y1 = sys.argv[sys.argv.index("--")+1:]
W,H,x0,y0,x1,y1 = map(int,(W,H,x0,y0,x1,y1))
cams = {c["id"]: c for c in json.load(open("E:/Projects/bunker-media/blender/places_v3/cams.json", encoding="utf-8"))}
for ch in bpy.context.view_layer.layer_collection.children:
    ch.exclude = ch.name not in {"mass_fly","mass_plan","floors","frames","stair","furn","fixtures","details"}
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
k = cams[cid]; p, t = Vector(k["pos"]), Vector(k["tgt"])
q = (t-p).to_track_quat("-Z","Y") @ Quaternion((0,0,1), math.radians(k["roll"]))
tw = math.tan(math.radians(k["hfov"])/2); th = tw*H/W
Z = np.full((y1-y0,x1-x0), np.nan, np.float32); N = np.zeros((y1-y0,x1-x0), np.int16); names={}
for j in range(y0,y1):
    for i in range(x0,x1):
        u=(i+.5)/W; v=(j+.5)/H
        d = q @ Vector(((2*u-1)*tw, (1-2*v)*th, -1))
        hit, loc, n, idx, ob, m = sc.ray_cast(dg, p, d.normalized())
        if not hit: continue
        nm=ob.name
        wall = abs(n.z)<0.3 and (nm.startswith("mass") or nm.startswith("панель шахты"))
        if wall: Z[j-y0,i-x0]=loc.z
        N[j-y0,i-x0]=names.setdefault(nm,len(names)+1)
np.save(f"C:/Users/USER/AppData/Local/Temp/claude/s/841019888230/scratchpad/z_{cid}.npy", Z)
np.save(f"C:/Users/USER/AppData/Local/Temp/claude/s/841019888230/scratchpad/n_{cid}.npy", N)
json.dump(names, open(f"C:/Users/USER/AppData/Local/Temp/claude/s/841019888230/scratchpad/n_{cid}.json","w",encoding="utf-8"), ensure_ascii=False)
print("done", cid)
