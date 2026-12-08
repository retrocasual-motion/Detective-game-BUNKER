"""Blender: план «Кольцо» v3 (design/places/ring_model.py) — 3D-болванка мест бункера по кольцу.

Запуск:
  "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P design/blender/bunker_ring_v3.py -- [plan] [axo] [fly] [cams] [details]
Выход: E:/Projects/bunker-media/blender/places_v3/

Как собрано. Функции v2.1 (bunker_blockout.py) загружаются без запуска их main: лестницы, светильники, шахта, предметы
дела, мебель строятся как раньше, в старых координатах, а потом переносятся картами модели: по коридору — по вершинам
(длинные вещи гнутся по дуге), в комнате — жёстко по центру, лестницы и шахта — жёстко целиком. Вырезы помещений —
секторы кольца (призмы по многоугольникам модели), своды коридоров — профилем v2.1 вдоль дуги.
"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "design", "places")); sys.path.insert(0, HERE)
import ring_model as R

USER_ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["plan", "axo"]
sys.argv = [sys.argv[0], "--", "v21"] + USER_ARGS
_src = open(os.path.join(HERE, "bunker_blockout.py"), encoding="utf-8").read().replace("\nmain()\n", "\n")
B = {"__name__": "bunker_blockout", "__file__": os.path.join(HERE, "bunker_blockout.py")}
exec(compile(_src, B["__file__"], "exec"), B)
B["apply_v2"](); B["apply_v21"]()
OUT = "E:/Projects/bunker-media/blender/places_v3"
os.makedirs(OUT, exist_ok=True)
B["OUT"] = OUT
ARGS = USER_ARGS
LVL, H, U, DOOR_H = B["LVL"], B["H"], B["U"], B["DOOR_H"]
hexc, coll, COL = B["hexc"], B["coll"], B["COL"]
CONCRETE = B["CONCRETE"]
# цвета зон (решение автора 06.12): рабочая — бирюза, жилая — оранжевый, служебная — терракота
ZC = {"work": hexc("#4f8f96"), "live": hexc("#d08a45"), "serv": hexc("#a65a40"), "stair": hexc("#7a7a74"),
      "corr": hexc("#b9b2a6")}
md = R.model()
M, D, MP = md["M"], md["D"], md["maps"]


# ---------------------------------------------------------------- геометрия в мире
def _mesh(name, bm, col, color):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.color = color; coll(col).objects.link(ob)
    return ob


def ccw(poly):
    a = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if a > 0 else poly[::-1]


def prism(name, poly, z0, z1, color=CONCRETE, col="misc"):
    poly = ccw(poly)
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in poly]
    hi = [bm.verts.new((x, y, z1)) for x, y in poly]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh(name, bm, col, color)


def vault_profile(w, wall_h=B["WALL_H"], crown=H, segs=48):
    prof = [(-w / 2, -0.05), (w / 2, -0.05)]
    for i in range(segs + 1):
        a = i / segs * math.pi
        prof.append((math.cos(a) * w / 2, wall_h + math.sin(a) * (crown - wall_h)))
    return prof


def sweep(name, frames, prof, z0, col, color=CONCRETE):
    """frames: [(центр мира, поперечный единичный вектор)], профиль (u поперёк, v вверх)."""
    bm = bmesh.new(); rings = []
    for c, nrm in frames:
        rings.append([bm.verts.new((c[0] + u * nrm[0], c[1] + u * nrm[1], z0 + v)) for u, v in prof])
    n = len(prof)
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh(name, bm, col, color)


def arc_frames(rc, p0, p1, step=0.25):
    n = max(2, int(abs(p1 - p0) * rc / step) + 1)
    return [(R.W(p0 + (p1 - p0) * i / n, rc), R.nvec(p0 + (p1 - p0) * i / n)) for i in range(n + 1)]


def line_frames(P0, P1):
    d = R.sub(P1, P0); L = math.hypot(*d); u = (d[0] / L, d[1] / L); nrm = (-u[1], u[0])
    return [(P0, nrm), (P1, nrm)]


def obox(name, c, ang, dx, dy, z0, z1, color=CONCRETE, col="misc"):
    u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
    pts = [R.add(R.add(c, R.mul(u, sx * dx / 2)), R.mul(v, sy * dy / 2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return prism(name, pts, z0, z1, color, col)


def level_mass_poly(lvl, pad=3.0):
    """Сплошной круг породы вокруг всего кольца (без выреза-клина и дыры в центре — они читались как архитектура)."""
    rmax = max(math.hypot(*q) for s in M.values() if s.lvl == lvl for pl in s.polys for q in pl) + pad
    return [(rmax * math.cos(2 * math.pi * i / 180), rmax * math.sin(2 * math.pi * i / 180)) for i in range(180)]


# ---------------------------------------------------------------- вырезы и массив
def build_cut(mode):
    cut = coll(f"cut_{mode}")
    for s in M.values():
        z0 = LVL[s.lvl]
        if s.kind == "void":
            for k, pl in enumerate(s.polys):
                prism(f"c_{s.name}_{k}", pl, 0.0, (4.0 + H) if mode == "fly" else 20.0, col=cut.name)
        elif s.kind == "corr" and mode == "fly":
            for k, v in enumerate(s.vaults):
                fr = arc_frames(v[1], v[2], v[3]) if v[0] == "arc" else line_frames(v[1], v[2])
                sweep(f"c_{s.name}_{k}", fr, vault_profile(v[-1]), z0, cut.name)
        else:
            ztop = z0 + (H if mode == "fly" else H + 0.5)
            for k, pl in enumerate(s.polys):
                prism(f"c_{s.name}_{k}", pl, z0, ztop, col=cut.name)
    for k, d in enumerate(D):
        z0 = LVL[d.lvl]
        obox(f"d_{k}", d.p, d.ang, d.depth, d.w, z0, z0 + DOOR_H, col=cut.name)
    # окно поста в стене шахты (A-223): та же коробка v2.1 в рамке шахты
    sh = MP["Sh"]; SX = R.SX_OLD
    c = sh.P(SX + 6.75, -1.65)
    obox("w_окно поста", c, sh.ang(SX + 6.75, -1.65), 0.8, 0.6, 1.1, 1.65, col=cut.name)
    cut.hide_render = True
    masses = []
    for lvl, z0 in LVL.items():
        top = z0 + (4.0 if mode == "fly" else H)
        m = prism(f"mass_{lvl}_{mode}", level_mass_poly(lvl), z0 - (0.0 if lvl == "up" else 0.6), top,
                  color=(hexc("#5f5a52") if mode == "plan" else CONCRETE), col=f"mass_{mode}")
        B["boolean_carve"](m, cut)
        masses.append(m)
    return masses


def build_floors_frames():
    for s in M.values():
        if s.kind == "void": continue
        z0 = LVL[s.lvl]
        is_corr = s.kind == "corr" or s.name.startswith("ниша")       # ниша — часть коридора: пол серый, как в v2.1
        color = ZC["corr"] if is_corr else ZC.get(s.zone, CONCRETE)
        top = z0 + (0.023 if is_corr else 0.02)                         # коридор чуть выше: стыки внахлёст без мерцания
        for k, pl in enumerate(s.polys):
            prism(f"f_{s.name}_{k}", pl, z0, top, color, "floors")
    for k, d in enumerate(D):
        z0 = LVL[d.lvl]; c = ZC.get(d.zone, ZC["corr"]) if d.zone != "corr" else ZC["work"]
        u = (math.cos(d.ang), math.sin(d.ang)); v = (-u[1], u[0])
        for sgn in (-1, 1):
            obox(f"fr_{k}", R.add(d.p, R.mul(v, sgn * (d.w / 2 + 0.04))), d.ang, 0.5, 0.08, z0, z0 + DOOR_H, c, "frames")
        obox(f"fr_{k}", d.p, d.ang, 0.5, d.w + 0.16, z0 + DOOR_H, z0 + DOOR_H + 0.08, c, "frames")


def build_furniture():
    FW = R.furn_world(md, B["FURN"])
    for room, name, fp, z0, z1, col in FW:
        zl = LVL[M[room].lvl]
        if room == "Радиопост" and name == "табличка на стойке":
            continue                       # это предмет дела — строится в build_case_props и переносится
        prism(f"m_{room}_{name}", fp, zl + 0.02 + z0, zl + 0.02 + z1, color=tuple(col), col="furn")
    return FW


# ---------------------------------------------------------------- перенос объектов, построенных в координатах v2.1
PRIOR = [("Sh", (25.9, 33.6, -1.6, 1.6), None), ("St", (-7.8, 2.0, -9.7, -7.3), None), ("F", (1.7, 4.0, -9.5, 5.1), "low")]


def owner(x, y, z):
    lvl = "up" if z >= 3.7 else "low"
    for key, (x0, x1, y0, y1), lv in PRIOR:
        if x0 <= x <= x1 and y0 <= y <= y1 and (lv is None or lv == lvl):
            return MP[key], key
    best, bd = None, 1e9
    cands = sorted([s for s in M.values() if s.lvl == lvl and s.old and s.map is not None],
                   key=lambda s: 0 if s.kind == "corr" else 1)
    for s in cands:
        x0, x1, y0, y1 = s.old
        dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
        dd = math.hypot(dx, dy)
        if dd < bd - 1e-9: best, bd = s, dd
    return best.map, best.name


def _subdivide(bm, maxlen=0.4):
    for _ in range(8):
        long = [e for e in bm.edges if math.hypot(e.verts[0].co.x - e.verts[1].co.x, e.verts[0].co.y - e.verts[1].co.y) > maxlen]
        if not long: break
        bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)


def map_object(ob, special=None):
    if ob.type != "MESH": return
    me = ob.data
    if me.users > 1:
        ob.data = me = me.copy()
    mw = ob.matrix_world.copy()          # после view_layer.update(): у box()/cyl() matrix_world иначе устаревшая
    ob.parent = None
    me.transform(mw); ob.matrix_world = Matrix.Identity(4)
    if md["p"].get("small"):                       # SZ-B: вещи v2.1 из больших комнат — на новые места (ring_model.V21_SHIFT)
        for key, (dx, dy) in R.V21_SHIFT.items():
            if ob.name.startswith(key):
                me.transform(Matrix.Translation((dx, dy, 0))); break
    vs = [v.co for v in me.vertices]
    if not vs: return
    cx = (min(v.x for v in vs) + max(v.x for v in vs)) / 2
    cy = (min(v.y for v in vs) + max(v.y for v in vs)) / 2
    cz = (min(v.z for v in vs) + max(v.z for v in vs)) / 2
    if special:
        c2, ang = special
        T = Matrix.Translation((c2[0], c2[1], 0)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation((-cx, -cy, 0))
        me.transform(T); me.update(); return
    m, key = owner(cx, cy, cz)
    if isinstance(m, (R.Lin, R.Rigid)):
        bm = bmesh.new(); bm.from_mesh(me)
        if isinstance(m, R.Lin): _subdivide(bm)
        for v in bm.verts:
            q = m.P(v.co.x, v.co.y); v.co.x, v.co.y = q[0], q[1]
        bm.to_mesh(me); bm.free()
    else:                                 # комната: жёстко по центру и направлению стены
        c2 = m.P(cx, cy); ang = m.ang(cx, cy)
        T = Matrix.Translation((c2[0], c2[1], 0)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation((-cx, -cy, 0))
        me.transform(T)
    me.update()


def run_mapped(fn, *a, **k):
    before = set(bpy.data.objects)
    res = fn(*a, **k)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    rp = {n: (c, ang) for n, c, ang, *_ in R.rp_furniture(md)}
    for o in new:
        if o.name in rp:
            map_object(o, special=rp[o.name])
        else:
            map_object(o)
    return res


# ---------------------------------------------------------------- восточный марш: на чём держатся ступени (автор 06.12)
def _channel(name, xa, xb, zline, web_y, d, zt, zb, color, col, nseg=24, bf=0.07, tw=0.008, tf=0.012):
    """Швеллер вдоль марша: стенка на web_y (к ступеням), полки на bf в сторону d; верх/низ — от линии носков zline(x).
    Снизу срезан по полу (z >= 0): горизонтальный торец опоры."""
    sec = [(0.0, zt), (bf, zt), (bf, zt - tf), (tw, zt - tf), (tw, zb + tf), (bf, zb + tf), (bf, zb), (0.0, zb)]
    bm = bmesh.new(); rings = []
    for i in range(nseg + 1):
        x = xa + (xb - xa) * i / nseg; zl = zline(x)
        rings.append([bm.verts.new((x, web_y + d * u, max(0.0, zl + v))) for u, v in sec])
    for a, b in zip(rings, rings[1:]):
        for j in range(len(sec)):
            k = (j + 1) % len(sec)
            bm.faces.new((a[j], a[k], b[k], b[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _mesh(name, bm, col, color)


def build_east_stair_v3():
    """Марш v2.1 (A-281, кадры 22/24 не меняются) + как он держится, по образцу стальных маршей вдоль бетонной стены:
    два косоура-швеллера 200 мм вместо круглой трубы; пристенный — с зазором 3 см от стены на четырёх анкерах через
    прокладки; ступени лежат на уголках-опорах между стенками косоуров (ширина в свету 0,80 м); внизу — опорные пластины
    на анкерах. Ступени больше не уходят в стену. Угловая стойка, литая плита, хомут, ограждение — без изменений."""
    before = set(bpy.data.objects)
    B["build_east_stair"]()
    new = [o for o in bpy.data.objects if o not in before]
    SX, z_up = B["SX"], LVL["up"]
    n, run = 20, 4.45; x_top = SX + 1.5; rise, go = 4.0 / n, run / n
    W_WALL, W_IN, W_OUT = -1.5, -1.40, -0.60
    METAL, CAST, STEEL = B["METAL"], B["CAST"], B["STEEL"]
    box, cyl = B["box"], B["cyl"]
    for o in new:
        if o.name.startswith("косоур"):
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.name.startswith("ступень") and "общей" not in o.name:
            o.location.y = (W_IN + W_OUT) / 2; o.scale.y = W_OUT - W_IN
    zline = lambda x: z_up - (x - x_top) * 4.0 / run + 0.04            # линия носков ступеней
    zt, zb = 0.05, -0.25                                                # швеллер 200 по нормали при 42°
    _channel("косоур пристенный", x_top, x_top + run, zline, W_IN, -1, zt, zb, METAL, "stair")
    _channel("косоур открытый", x_top, x_top + run, zline, W_OUT, +1, zt, zb, METAL, "stair")
    for i in range(n):                                                  # уголки под каждой ступенью
        x0 = x_top + i * go; z = z_up - (i + 1) * rise
        for y0, y1 in ((W_IN, W_IN + 0.035), (W_OUT - 0.035, W_OUT)):
            box(f"уголок ступени {i}{'с' if y0 == W_IN else 'о'}", x0 + 0.03, x0 + go, y0, y1, z - 0.035, z, color=CAST, col="stair")
    for t in (0.12, 0.38, 0.64, 0.90):                                  # анкеры пристенного косоура
        x = x_top + t * run; zc = zline(x) + (zt + zb) / 2
        box(f"прокладка анкера {t:.2f}", x - 0.06, x + 0.06, W_WALL, W_IN - 0.07 + 0.0, zc - 0.09, zc + 0.09, color=CAST, col="stair")
        for dz in (-0.05, 0.05):
            cyl(f"болт анкера {t:.2f}{dz:+.2f}", (x, W_IN, zc + dz), (x, W_IN + 0.014, zc + dz), 0.013, STEEL, "stair")
    xe = x_top + run
    for y0, y1 in ((W_IN - 0.09, W_IN + 0.02), (W_OUT - 0.02, W_OUT + 0.09)):   # опорные пластины внизу
        box(f"опорная пластина {y0:.2f}", xe - 0.30, xe + 0.04, y0, y1, 0.0, 0.012, color=CAST, col="stair")
        for xb in (xe - 0.25, xe - 0.0):
            cyl(f"анкер пластины {y0:.2f}{xb - xe:+.2f}", (xb, (y0 + y1) / 2, 0.012), (xb, (y0 + y1) / 2, 0.03), 0.011, STEEL, "stair")


# ---------------------------------------------------------------- кадры дела в новых координатах
_orig_cams = B["case_cams"]


def _obj_c(name):
    ob = bpy.data.objects.get(name)
    if ob is None: return None
    cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (sum(c.x for c in cs) / 8, sum(c.y for c in cs) / 8)


def aim_between(p, names, z, dist=3.0):
    """Цель камеры — середина углового разброса названных вещей (в кольце комнаты шире у дальней стены,
    и прежняя цель v2.1 оставляла крайнюю вещь за кадром)."""
    cs = [c for c in (_obj_c(n) for n in names) if c]
    if not cs: return None
    a0 = math.atan2(cs[0][1] - p[1], cs[0][0] - p[0])
    rel = [((math.atan2(c[1] - p[1], c[0] - p[0]) - a0 + math.pi) % (2 * math.pi)) - math.pi for c in cs]
    a = a0 + (min(rel) + max(rel)) / 2
    return (p[0] + dist * math.cos(a), p[1] + dist * math.sin(a), z)


def case_cams_v3():
    bpy.context.view_layer.update()
    out = []
    rp = R.rp_points(md); fur = {n: (c, a, L, d) for n, c, a, L, d, *_ in R.rp_furniture(md)}
    for cam in _orig_cams():
        cid, who, when, dev, lens, pos, tgt, roll, pose, req, state, rel = cam
        if cid == "50-1":
            # у двери, в углу у торца G (0,35 м от торца, ~0,5 м от оси двери): из самого проёма окно и стол
            # расходятся на ~76° (> 70° кадра)
            p = R.W(M["Радиопост"].geo["b"] - 0.35 / 16.0, 16.0)
            pos = (p[0], p[1], pos[2])
            tgt = aim_between(p, ["m_Радиопост_стойка приёмника", "m_Радиопост_переговорное устройство",
                                  "m_Радиопост_стол оператора"], 1.0) or tgt
        elif cid == "50-2":
            c, a, L, d = fur["табличка на стойке"]
            nrm = (-math.sin(a), math.cos(a))           # от стены шахты внутрь поста
            # внутрь — в сторону центра комнаты
            g = M["Радиопост"].geo; mid = R.W((g["a"] + g["b"]) / 2, 16.5)
            if R.dot(R.sub(mid, c), nrm) < 0: nrm = (-nrm[0], -nrm[1])
            p = R.add(c, R.mul(nrm, 0.65))
            pos, tgt = (p[0], p[1], 1.4), (c[0], c[1], 1.3)
        else:
            if md["p"].get("small"):                   # SZ-B: крупный план — вслед за переставленной вещью
                dx, dy = R.cam_shift(cid, B["FURN"])
                pos = (pos[0] + dx, pos[1] + dy, pos[2]); tgt = (tgt[0] + dx, tgt[1] + dy, tgt[2])
            m1, _ = owner(pos[0], pos[1], pos[2]); m2, _ = owner(tgt[0], tgt[1], tgt[2])
            p = m1.P(pos[0], pos[1]); t = m2.P(tgt[0], tgt[1])
            pos, tgt = (p[0], p[1], pos[2]), (t[0], t[1], tgt[2])
            if cid == "39-1":
                tgt = aim_between(p, ["m_Медкабинет_" + n for n in ("кушетка", "стол медика", "стеклянный шкаф",
                                                                     "щит ключей", "копир")], tgt[2]) or tgt
        out.append((cid, who, when, dev, lens, pos, tgt, roll, pose, req, state, rel))
    return out


B["case_cams"] = case_cams_v3
for _k in list(B["STATES"]):                          # кадры дела: _set_state исключает всё вне списка — детали коридоров тоже
    B["STATES"][_k] = set(B["STATES"][_k]) | {"details"}
_orig_show = B["show"]
B["show"] = lambda names: _orig_show(set(names) | ({"details"} if "fixtures" in names else set()))   # детали коридоров — и в пролёте, и в кадрах дела
B["_floor_at"] = lambda x, y, z: U if z >= U - 0.3 else 0.0
_orig_props = B["build_case_props"]
def _props_detailed():
    import break_detail_v3 as BD                     # BR-B (08.12): плита двумя ответными половинами, лист, полоса
    _orig_props(); BD.remove_props_old(); BD.build_props(B, os.path.join(OUT, "dm"))


def _props_and_check():
    import break_detail_v3 as BD
    run_mapped(_props_detailed)
    rep = BD.check(); print(chr(10).join(rep))
    os.makedirs(os.path.join(OUT, "dm"), exist_ok=True)
    open(os.path.join(OUT, "dm", "check_break.txt"), "w", encoding="utf-8").write(chr(10).join(rep))


B["build_case_props"] = _props_and_check


# ---------------------------------------------------------------- рендеры плана и аксонометрии
def level_objs(lvl, cols):
    out = []
    for cn in cols:
        if cn not in COL: continue
        for o in COL[cn].objects:
            if o.name.startswith("mass_"):
                mine = f"mass_{lvl}_" in o.name
            else:
                zc = sum((o.matrix_world @ Vector(c)).z for c in o.bound_box) / 8
                mine = (zc < 3.9) if lvl == "low" else (zc >= 3.5)
            out.append((o, mine))
    return out


def extents(lvl):
    pts = [q for s in M.values() if s.lvl == lvl for pl in s.polys for q in pl]
    x0, x1 = min(q[0] for q in pts), max(q[0] for q in pts); y0, y1 = min(q[1] for q in pts), max(q[1] for q in pts)
    return (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) + 4


def render_plan3():
    B["setup_render"](1800, 1800, light="FLAT")
    c = B["cam"]("cam_plan"); c.data.type = "ORTHO"; meta = {}
    B["show"]({"mass_plan", "floors", "frames", "stair", "furn", "details", "fixtures"})
    for lvl in ("up", "low"):
        for o, mine in level_objs(lvl, ("mass_plan", "floors", "frames", "stair", "furn", "details", "fixtures")):
            o.hide_render = not mine
        cx, cy, sc = extents(lvl)
        c.location = (cx, cy, 40.0); c.rotation_euler = (0, 0, 0); c.data.ortho_scale = sc
        bpy.context.scene.render.filepath = os.path.join(OUT, f"plan_{lvl}.png")
        bpy.ops.render.render(write_still=True)
        meta[lvl] = {"cx": cx, "cy": cy, "scale": sc, "w": 1800, "h": 1800}
    for o in bpy.data.objects: o.hide_render = False
    json.dump(meta, open(os.path.join(OUT, "plan_meta.json"), "w"))


def render_axo3():
    B["setup_render"](2200, 1700)
    sh = bpy.context.scene.display.shading
    sh.shadow_intensity = 0.25; sh.cavity_ridge_factor = 0.6; sh.cavity_valley_factor = 0.6
    for o in COL["mass_plan"].objects: o.color = CONCRETE
    B["show"]({"mass_plan", "floors", "frames", "stair", "furn", "details"})
    c = B["cam"]("cam_axo"); c.data.type = "ORTHO"
    for lvl in ("up", "low"):
        for o, mine in level_objs(lvl, ("mass_plan", "floors", "frames", "stair", "furn", "details")):
            o.hide_render = not mine
        cx, cy, sc = extents(lvl)
        t = Vector((cx, cy, LVL[lvl]))
        c.location = t + Vector((-30.0, -55.0, 90.0))
        c.rotation_euler = (t - c.location).to_track_quat("-Z", "Y").to_euler()
        c.data.ortho_scale = sc * 1.05
        bpy.context.scene.render.filepath = os.path.join(OUT, f"axo_{lvl}.png")
        bpy.ops.render.render(write_still=True)
    for o in bpy.data.objects: o.hide_render = False


# ---------------------------------------------------------------- облёт: путь по осям помещений
def fly_path():
    """Точки (x, y, z глаза), подписи. Верх: зал → B → поворот → C → площадка → марш → подножие → E → F → G → пост."""
    E = 1.6; Uz = U + E
    g = M["Общая зона"].geo; phT, phS, gD = md["phiT"], md["phiS"], md["gD"]
    pts = []
    def arc(r, a, b, z, lab=""):
        n = max(2, int(abs(b - a) * r / 1.5))
        for i in range(n + 1):
            q = R.W(a + (b - a) * i / n, r); pts.append(((q[0], q[1], z), lab if i == 0 else ""))
    def pt(q, z, lab=""): pts.append(((q[0], q[1], z), lab))
    pt(R.W(g["H0"] + 0.15, 15.5), Uz, "Общий зал")
    pt(R.W(g["phi_w"] - 0.05, 16.0), Uz, "")
    arc(17.2, g["H1"] - 0.1, phT, Uz, "Верхний коридор B")
    arc(17.2 + 1.5 * 0, phT, phT, Uz, "")
    pt(R.W(phT, 19.0), Uz, "Поворот")
    arc(R.RS, phT, (20.5 - R.XF) / R.RS, Uz, "Восточный служебный коридор C")
    arc(R.RS, (20.5 - R.XF) / R.RS, phS - 0.01, Uz, "Двери кабинета и анкет")
    sh = MP["Sh"]
    pt(sh.P(26.6, 0.6), Uz, "Площадка: проём и подножие внизу")
    pt(sh.P(27.5, -1.05), Uz, "Марш вниз")
    pt(sh.P(31.5, -1.05), 0.3 + E, "Окно поста у подножия")
    pt(sh.P(30.0, 0.3), E, "Подножие")
    arc(R.RS, phS - 0.02, 0.06, E, "Нижний коридор E")
    pt(R.W(0.0, 19.5), E, "Узел переходов F")
    pt(R.W(0.0, 14.8), E, "")
    arc(14.2, 0.08, gD, E, "Западная галерея G")
    pt(R.W(gD, 14.6), E, "Дверь радиопоста")
    return pts


def render_fly3():
    pts = fly_path()
    FLY = []
    for i, (p, lab) in enumerate(pts):
        j = min(len(pts) - 1, i + 2)
        t = pts[j][0] if j != i else p
        if math.dist(p[:2], t[:2]) < 0.5 and i > 0:
            t = tuple(p[k] + (p[k] - pts[i - 1][0][k]) * 3 for k in range(3))
        hold = 0.6 if lab else 0.0
        FLY.append((p, t, hold, lab))
    B["FLY"] = FLY
    B["render_fly"]()


def render_refcmp():
    """Кадры для сверки с эталоном AD-1: глаз 1,5 м, ~24 мм экв., коридор с дверями по обе стороны.
    A (жилой, двери Ж1/Ж2) и B (рабочий, у двери координатора)."""
    B["setup_render"](1600, 1195)
    B["_set_state"]("2810")                          # то же состояние, что у кадров эксперта (без тела и ленты на площадке — их тут не видно)
    sc = bpy.context.scene
    c = B["cam"]("cam_ref"); c.data.type = "PERSP"; c.data.lens = 15.0; c.data.sensor_width = 23.6
    c.data.sensor_fit = "HORIZONTAL"; c.data.clip_start = 0.05
    sc.camera = c
    shots = []
    d1 = [d for d in D if "Жилая 1" in d.between][0]
    ph_d, _ = R.polar(d1.p)
    shots.append(("ref_A_zhiloy", R.W(ph_d + 3.2 / 16.6, 16.75), R.W(ph_d - 6.0 / 16.6, 16.4), LVL["up"]))
    dc = [d for d in D if "Кабинет координатора" in d.between][0]
    ph_c, _ = R.polar(dc.p)
    shots.append(("ref_B_rabochiy", R.W(ph_c - 3.2 / 17.2, 17.35), R.W(ph_c + 6.0 / 17.2, 17.0), LVL["up"]))
    for name, p, t, z0 in shots:
        c.location = Vector((p[0], p[1], z0 + 1.5))
        d = Vector((t[0], t[1], z0 + 1.35)) - c.location
        c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.image_settings.file_format = "JPEG"
        sc.render.filepath = os.path.join(OUT, name + ".jpg")
        bpy.ops.render.render(write_still=True)


DOORVIEW = {"Техническая": "dv_tehnicheskaya"}     # комнаты без общего кадра дела «от двери» — опора вида V-B


def render_doorviews():
    """Серый кадр «от двери» (V-B): стоя в проёме, глаз 1,62 м, 12 мм (18 экв.), как 39-1; смотрит на центр пола.
    Для комнат, у которых в деле нет общего кадра из дверей (39-1, 50-1, 24-08 — уже есть в cams)."""
    B["setup_render"](1500, 1000)
    B["_set_state"]("2810")
    sc = bpy.context.scene
    c = B["cam"]("cam_dv"); c.data.type = "PERSP"; c.data.lens = 12.0; c.data.sensor_width = 23.6
    c.data.sensor_fit = "HORIZONTAL"; c.data.clip_start = 0.05
    sc.camera = c
    for room, fname in DOORVIEW.items():
        sp = M[room]; d = [d for d in D if room in d.between][0]
        u = (math.cos(d.ang), math.sin(d.ang))
        inside = lambda q: any(R.pip(q, pl) for pl in sp.polys)
        if not inside(R.add(d.p, R.mul(u, 0.9))): u = (-u[0], -u[1])
        p = R.add(d.p, R.mul(u, 0.35))
        pts = [q for pl in sp.polys for q in pl]
        t = (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts))
        z0 = LVL[sp.lvl]
        c.location = Vector((p[0], p[1], z0 + 1.62))
        c.rotation_euler = (Vector((t[0], t[1], z0 + 0.9)) - c.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.image_settings.file_format = "JPEG"
        sc.render.filepath = os.path.join(OUT, "cams", fname + ".jpg")
        bpy.ops.render.render(write_still=True)


def render_stair_close():
    """Крупно: на чём держится восточный марш (косоуры, анкеры к стене, уголки под ступенями). Состояние до 13.10."""
    B["setup_render"](1400, 1000)
    B["_set_state"]("2810")
    sc = bpy.context.scene
    c = B["cam"]("cam_stair"); c.data.type = "PERSP"; c.data.lens = 14.0; c.data.sensor_width = 23.6
    c.data.sensor_fit = "HORIZONTAL"; c.data.clip_start = 0.03
    sc.camera = c
    sh, SX = MP["Sh"], B["SX"]
    def Wp(x, y, z): q = sh.P(x, y); return Vector((q[0], q[1], z))
    for name, p, t in (("st_1_snizu_vdol_steny", Wp(SX + 7.2, -0.35, 1.5), Wp(SX + 3.2, -1.45, 2.4)),
                       ("st_2_s_ploshchadki", Wp(SX + 0.5, 1.2, LVL["up"] + 1.55), Wp(SX + 3.8, -1.4, 1.9)),
                       ("st_3_uzel_kreplenia", Wp(SX + 6.0, -0.2, 1.3), Wp(SX + 4.4, -1.48, 1.2))):
        c.location = p; c.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
        sc.render.image_settings.file_format = "JPEG"
        sc.render.filepath = os.path.join(OUT, name + ".jpg")
        bpy.ops.render.render(write_still=True)


def render_dm():
    """DM-A: шахта со всех сторон (белый ровный свет Workbench), состояние 28.10 (лента, сломанный угол).
    Проверка пересечений — уже с вещами дела. Выход: places_v3/dm/<вариант>_<вид>.jpg"""
    import shaft_dm_v3 as SD
    B["build_case_props"]()
    B["setup_render"](1600, 1100)
    B["_set_state"]("2810")
    rep = SD.check()
    tag = "full" if "dmfull" in ARGS else "light"
    d_out = os.path.join(OUT, "dm"); os.makedirs(d_out, exist_ok=True)
    open(os.path.join(d_out, f"check_{tag}.txt"), "w", encoding="utf-8").write("\n".join(rep)); print("\n".join(rep))
    sc = bpy.context.scene
    try: sc.render.image_settings.media_type = "IMAGE"
    except Exception: pass
    sc.render.image_settings.file_format = "JPEG"
    c = B["cam"]("cam_dm"); c.data.type = "PERSP"; c.data.lens = 12.0; c.data.sensor_width = 23.6
    c.data.sensor_fit = "HORIZONTAL"; c.data.clip_start = 0.03
    sc.camera = c
    sh, SX = MP["Sh"], B["SX"]
    def Wp(x, y, z): q = sh.P(SX + x, y); return Vector((q[0], q[1], z))
    views = (("1_s_ploshchadki_kak_22-02", (0.25, 1.25, U + 1.66), (2.6, -0.9, U - 0.8)),
             ("2_s_ploshchadki_na_vostok", (0.4, 0.6, U + 1.6), (7.5, -0.2, U + 0.6)),
             ("3_s_marsha_na_dver", (2.6, -1.25, 4.63), (0.3, 0.5, 5.0)),
             ("4_snizu_na_zapad", (7.0, -0.1, 1.66), (0.0, 0.4, 2.3)),
             ("5_snizu_na_severo-vostok", (0.9, -1.1, 1.6), (6.5, 1.5, 2.2)),
             ("6_snizu_vverh", (3.6, 0.3, 1.5), (3.7, 0.0, 7.2)))
    for name, p, t in views:
        P, Tg = Wp(*p), Wp(*t)
        c.location = P; up = "Y" if abs((Tg - P).normalized().z) < 0.95 else "Z"
        c.rotation_euler = (Tg - P).to_track_quat("-Z", up).to_euler()
        sc.render.filepath = os.path.join(d_out, f"{tag}_{name}.jpg")
        bpy.ops.render.render(write_still=True)


def render_lea():
    """Рисунки Леи (E37, A-222): вид с её стула в комнате анкет через открытую дверь на дверь кабинета напротив.
    Состояние «до 13.10» (дверь анкет открыта, лестница цела); полотно двери кабинета — закрыто (на рисунке — дверь).
    Глаз сидя: Лея 171 см, сиденье 0,46 + 0,75 ≈ 1,20 м; чуть вперёд от центра стула — наклон к листу."""
    B["setup_render"](1600, 1200)
    B["_set_state"]("intact")
    # полотно двери кабинета (в v2.1 оно строится только с вещами дела 13.10 — здесь своё, закрытое, без пломбы)
    sc = bpy.context.scene
    c = B["cam"]("cam_lea"); c.data.type = "PERSP"; c.data.sensor_width = 23.6
    c.data.sensor_fit = "HORIZONTAL"; c.data.clip_start = 0.05
    sc.camera = c
    rm = M["Комната анкет"].map
    dk = [d for d in D if "Кабинет руководителя" in d.between and "ниша Ю" in d.between][0]
    z0 = LVL["up"]
    p = rm.P(20.5, 5.65)
    eye = Vector((p[0], p[1], z0 + 1.20))
    u = (math.cos(dk.ang), math.sin(dk.ang))
    sg = 1 if (eye.x - dk.p[0]) * u[0] + (eye.y - dk.p[1]) * u[1] > 0 else -1
    obox("полотно двери кабинета (рисунки Леи)", (dk.p[0] + sg * 0.1 * u[0], dk.p[1] + sg * 0.1 * u[1]), dk.ang,
         0.04, 0.98, z0, z0 + DOOR_H - 0.02, hexc("#2f5a5e"), "fixtures")
    tgt = Vector((dk.p[0], dk.p[1], z0 + 0.95))
    rep = [f"глаз {tuple(round(v, 2) for v in eye)}, дверь кабинета {tuple(round(v, 2) for v in dk.p)}, "
           f"расстояние {(tgt.xy - eye.xy).length:.2f} м"]
    for name, lens, pitch in (("lea_0_ves_stol_13mm", 13.0, 20.0), ("lea_1_shiroko_18mm", 18.0, 15.0),
                              ("lea_2_kak_glaz_24mm", 24.0, 12.0)):
        c.data.lens = lens                  # взгляд чуть вниз — на столе стопки и лампа, дверь кабинета в верхней половине
        dist = (tgt.xy - eye.xy).length
        t2 = Vector((tgt.x, tgt.y, eye.z - dist * math.tan(math.radians(pitch))))
        c.location = eye; c.rotation_euler = (t2 - eye).to_track_quat("-Z", "Y").to_euler()
        sc.render.image_settings.file_format = "JPEG"
        sc.render.filepath = os.path.join(OUT, name + ".jpg")
        bpy.ops.render.render(write_still=True)
    # сверка «так видно только из комнаты анкет»: из чьих ещё дверей дверь кабинета видна анфас (±15°)
    import math as _m
    ph_k, r_k = R.polar(dk.p)
    for d in D:
        if d is dk or d.lvl != "up": continue
        ph, r = R.polar(d.p)
        dx, dy = dk.p[0] - d.p[0], dk.p[1] - d.p[1]
        nrm = (_m.cos(dk.ang), _m.sin(dk.ang))                  # направление прохода двери кабинета
        cosang = abs(dx * nrm[0] + dy * nrm[1]) / max(1e-6, _m.hypot(dx, dy))
        if cosang > _m.cos(_m.radians(15)) and _m.hypot(dx, dy) < 12:
            rep.append(f"анфас (≤15°) видна из двери {d.between}: {_m.hypot(dx, dy):.2f} м")
    open(os.path.join(OUT, "lea_report.txt"), "w", encoding="utf-8").write(chr(10).join(rep))
    print(chr(10).join(rep))


# ---------------------------------------------------------------- проверки геометрии в Blender
def check_mass():
    rep = []
    for m in list(COL["mass_plan"].objects) + list(COL["mass_fly"].objects):
        bm = bmesh.new(); bm.from_mesh(m.data)
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        rep.append(f"{m.name}: вершин {len(bm.verts)}, неманифолдных рёбер {nm}")
        bm.free()
    return rep


def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    COL.clear()
    B["furniture_v21"]()
    build_cut("plan"); build_cut("fly")
    for m in list(COL["mass_plan"].objects) + list(COL["mass_fly"].objects):
        B["apply_mod"](m)
    for name in ("cut_plan", "cut_fly"):
        for o in list(COL[name].objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(COL.pop(name))
    build_floors_frames()
    run_mapped(build_east_stair_v3)
    # BR-B (08.12): хомут, анкер полосы, полоса «до 13.10» — подробно
    import break_detail_v3 as BD
    BD.remove_stair_old(); run_mapped(BD.build_stair, B)
    build_furniture()
    run_mapped(B["build_fixtures_v21"]); run_mapped(B["build_shaft_details"])
    # DM-A (08.12): подробная шахта — регистр, магистраль, проводка, вентрешётка; замена деталей DT-A
    import shaft_dm_v3 as SD
    SD.remove_old(); run_mapped(SD.build, B, "dmfull" in ARGS)
    # панель и полоса коридора C из v2.1 заменены единой техникой AD-1 по всем коридорам (corridor_details_v3);
    # оливковая панель шахты остаётся
    for o in list(bpy.data.objects):
        if o.name.startswith(("панель коридора", "полоса VAULTLINE коридора")):
            bpy.data.objects.remove(o, do_unlink=True)
    import corridor_details_v3 as CD
    st = CD.build(md, B, coll, prism, sweep, obox, ZC)
    FWc = R.furn_world(md, B["FURN"])
    # наложения, двери и стены (растр через PIL) проверяет ring_model.py вне Blender — в Python Blender'а PIL нет
    plan = [("мебель", R.furn_check(md, FWc)), ("пути сквозь мебель", R.route_furn_check(md, FWc)),
            ("мебель у дверей", R.door_furn_check(md, FWc))]
    rep = [f"{k}: {'нет' if not v else '; '.join(map(str, v))}" for k, v in plan] +         check_mass() + [f"{k}: {v}" for k, v in st.items()]
    rep += SD.check()
    open(os.path.join(OUT, "check_v3.txt"), "w", encoding="utf-8").write("\n".join(rep))
    print("\n".join(rep))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "bunker_ring_v3.blend"))
    if "plan" in ARGS: render_plan3()
    if "axo" in ARGS: render_axo3()
    if "fly" in ARGS: render_fly3()
    if "cams" in ARGS: B["render_case_cams"]()
    if "ref" in ARGS: render_refcmp()
    if "doorview" in ARGS: render_doorviews()
    if "stair" in ARGS: render_stair_close()
    if "lea" in ARGS: render_lea()
    if "dmview" in ARGS: render_dm()
    print("DONE")


main()
