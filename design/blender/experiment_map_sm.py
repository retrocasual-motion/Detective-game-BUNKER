"""Blender: основа бесшовной карты «следственный эксперимент» (SM-B, автор 09.12).

Один бункер — одна модель — одна проекция: оба яруса строятся из плана v3 (design/places/ring_model.py), камера строго
сверху без перспективы. Чтобы сверху была видна стена AD-1 (тёмная панель до 1,5 м, три линии, бетон выше), внутренняя
грань каждой стены наклонена: у пола она отступает в комнату на BAT, на высоте среза HC выходит на линию плана. Так
полоса стены одной ширины во всех помещениях, а линия плана (верх стены) остаётся точной. Проёмы дверей открыты до
верха, в проёме — рама цвета зоны и стальной порог.

Запуск (Cyrillic в аргументах Blender на Windows портится — помещения списком в файле UTF-8):
  "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P design/blender/experiment_map_sm.py
      -- [overview] [@список.txt]
Выход: E:/Projects/bunker-media/places/experiment/sm/
  overview_<ярус>.png     — ярус целиком, 40 пикс./м (проверка)
  crop/<помещение>.png    — вырезка для генерации: помещение + поле CROP_M, камера повёрнута по длинной оси
  crops.json              — центр, поворот, размер вырезок в метрах и пикселях (по ним генерация ложится на карту)
"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector

USER = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["overview"]
USER = [ln.strip() for a in USER for ln in (open(a[1:], encoding="utf-8").read().splitlines() if a.startswith("@") else [a])
        if ln.strip()]
HERE = os.path.dirname(os.path.abspath(__file__))
# функции сцены v3 без её main()
_src = open(os.path.join(HERE, "bunker_ring_v3.py"), encoding="utf-8").read()
_src = _src[:_src.rindex("\nmain()")]
sys.argv = [sys.argv[0], "--", "none"]
V3 = {"__name__": "bunker_ring_v3", "__file__": os.path.join(HERE, "bunker_ring_v3.py")}
exec(compile(_src, V3["__file__"], "exec"), V3)
R, B, M, D, LVL, COL, coll = V3["R"], V3["B"], V3["M"], V3["D"], V3["LVL"], V3["COL"], V3["coll"]
prism, obox, ccw = V3["prism"], V3["obox"], V3["ccw"]

OUT = "E:/Projects/bunker-media/places/experiment/sm"
os.makedirs(os.path.join(OUT, "crop"), exist_ok=True)
HC = 2.4            # срез стен (верх стены на карте), м над полом
BAT = 0.40          # отступ наклонной грани у пола, м — ширина полосы стены на карте
DOOR_H = 2.1
CROP_M = 1.3        # поле вокруг помещения в вырезке, м
CROP_PX = 2400      # длинная сторона вырезки
ASPECTS = {"1:1": 1.0, "4:3": 4 / 3, "3:2": 1.5, "16:9": 16 / 9, "21:9": 21 / 9}


# ---------------------------------------------------------------- геометрия
def inside(pt, poly):
    x, y = pt; c = False; n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def in_other_space(pt, lvl, me):
    return any(inside(pt, pl) for s in M.values() if s.lvl == lvl and s is not me for pl in s.polys)


def edge_offsets(s, poly):
    """Отступ наклона по каждому ребру: BAT у стены, 0 на открытом стыке с соседним помещением того же яруса."""
    n = len(poly); ds = []
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0) or 1e-9
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L                   # внутрь (многоугольник против часовой)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        open_ = in_other_space((mx - nx * 0.06, my - ny * 0.06), s.lvl, s)
        ds.append(0.0 if open_ else BAT)
    return ds


def inset(poly, ds, k=1.0):
    n = len(poly); out = []
    nrm = []
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0) or 1e-9
        nrm.append((-(y1 - y0) / L, (x1 - x0) / L))
    for i in range(n):
        a, b = nrm[i - 1], nrm[i]; da, db = ds[i - 1] * k, ds[i] * k
        det = a[0] * b[1] - a[1] * b[0]
        if abs(det) < 1e-3:                                          # почти на одной прямой
            d = (da + db) / 2; x = (a[0] * d, a[1] * d)
        else:
            x = ((da * b[1] - db * a[1]) / det, (a[0] * db - b[0] * da) / det)
            if math.hypot(*x) > 3 * max(da, db, 1e-6):                # острый угол — не уводить далеко
                f = 3 * max(da, db) / math.hypot(*x); x = (x[0] * f, x[1] * f)
        out.append((poly[i][0] + x[0], poly[i][1] + x[1]))
    return out


def battered_cut(name, s, poly, z0, col):
    poly = ccw(poly); ds = edge_offsets(s, poly)
    zb = z0 - 0.3
    lo = inset(poly, ds, 1 + 0.3 / HC)
    bm = bmesh.new()
    rings = [[bm.verts.new((x, y, z)) for x, y in pts] for pts, z in ((lo, zb), (poly, z0 + HC), (poly, z0 + HC + 1.5))]
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    n = len(poly)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return V3["_mesh"](name, bm, col, B["CONCRETE"])


def build_mass():
    cut = coll("cut_sm")
    for s in M.values():
        z0 = LVL[s.lvl]
        for k, pl in enumerate(s.polys):
            if s.kind == "void":
                prism(f"c_{s.name}_{k}", pl, -1.0, 20.0, col=cut.name)
            else:
                battered_cut(f"c_{s.name}_{k}", s, pl, z0, cut.name)
    for k, d in enumerate(D):
        z0 = LVL[d.lvl]
        obox(f"d_{k}", d.p, d.ang, max(d.depth, 0.3 + 2 * BAT + 0.2), d.w, z0 - 0.3, z0 + HC + 1.5, col=cut.name)
    cut.hide_render = True
    masses = []
    for lvl, z0 in LVL.items():
        m = prism(f"mass_{lvl}", V3["level_mass_poly"](lvl), z0 - 0.6, z0 + HC, color=B["CONCRETE"], col="mass_sm")
        B["boolean_carve"](m, cut)
        masses.append(m)
    for m in masses: B["apply_mod"](m)
    for o in list(cut.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(COL.pop("cut_sm"))
    return masses


def build_floors_doors():
    for s in M.values():
        if s.kind == "void" and s.lvl != "low": continue     # низ лестниц и шахты — с полом (подножие), верх — проём
        for k, pl in enumerate(s.polys):
            prism(f"f_{s.name}_{k}", pl, LVL[s.lvl], LVL[s.lvl] + 0.02, (0.6, 0.6, 0.6, 1), "floors")
    for k, d in enumerate(D):
        z0 = LVL[d.lvl]; c = V3["ZC"].get(d.zone, V3["ZC"]["work"])
        u = (math.cos(d.ang), math.sin(d.ang)); v = (-u[1], u[0])
        for sgn in (-1, 1):
            obox(f"fr_{k}_{sgn}", R.add(d.p, R.mul(v, sgn * (d.w / 2 + 0.04))), d.ang, 0.5, 0.08, z0, z0 + DOOR_H, c, "frames")
        # пол проёма: стена 0,3 + откосы с двух сторон; на мм ниже пола комнат (без мерцания там, где перекрываются)
        obox(f"fd_{k}", d.p, d.ang, 0.3 + 2 * BAT + 0.06, d.w, z0, z0 + 0.019, (0.6, 0.6, 0.6, 1), "floors")
        obox(f"th_{k}", d.p, d.ang, 0.36, d.w, z0, z0 + 0.025, (0.32, 0.33, 0.34, 1), "frames")


def wall_edges(s):
    out = []
    for pl in s.polys:
        pl = ccw(pl); ds = edge_offsets(s, pl); n = len(pl)
        for i in range(n):
            if ds[i] <= 0: continue
            (x0, y0), (x1, y1) = pl[i], pl[(i + 1) % n]
            L = math.hypot(x1 - x0, y1 - y0) or 1e-9
            out.append(((x0, y0), (x1, y1), (-(y1 - y0) / L, (x1 - x0) / L)))
    return out


def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1e-12
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def build_furniture_sm():
    """Мебель v3; вещи у стены отодвинуты от наклонной грани на её отступ на высоте верха вещи —
    сверху они стоят перед стеной, как на снимке с перспективой (сдвиг ≤ BAT)."""
    FW = R.furn_world(V3["md"], B["FURN"]); WE = {}; shifts = []
    for room, name, fp, z0, z1, col in FW:
        if room == "Радиопост" and name == "табличка на стойке": continue
        s = M[room]; zl = LVL[s.lvl]
        if room not in WE: WE[room] = wall_edges(s)
        need = max(0.0, BAT * (1 - (z1 + 0.02) / HC)) + 0.02
        picked = []                                   # (нормаль, сдвиг)
        for a, b, nrm in WE[room]:
            if min(seg_dist(q, a, b) for q in fp) > 0.15: continue
            if any(abs(nrm[0] * m[0] + nrm[1] * m[1]) > 0.85 for m, _ in picked): continue
            picked.append((nrm, need))
        sx = sum(m[0] * d for m, d in picked); sy = sum(m[1] * d for m, d in picked)
        fp2 = [(x + sx, y + sy) for x, y in fp]
        if picked: shifts.append((room, name, round(math.hypot(sx, sy), 2)))
        prism(f"m_{room}_{name}", fp2, zl + 0.02 + z0, zl + 0.02 + z1, color=tuple(col), col="furn")
    open(os.path.join(OUT, "furn_shift.txt"), "w", encoding="utf-8").write(chr(10).join(map(str, shifts)))


# ---------------------------------------------------------------- оборудование аварийного выхода (из макета AE-3)
AE_COL = {"floor": (0.30, 0.30, 0.285), "shaft": (0.27, 0.265, 0.25), "steel": (0.55, 0.55, 0.53),
          "grate": (0.40, 0.40, 0.38), "pit": (0.11, 0.11, 0.105), "frame": (0.115, 0.115, 0.05),
          "ochre": (0.16, 0.10, 0.035), "chest": (0.13, 0.135, 0.10), "duct": (0.38, 0.38, 0.36),
          "unit": (0.20, 0.22, 0.18), "glass": (0.9, 0.88, 0.85), "concrete": (0.46, 0.45, 0.42)}


def build_emergency_exit_sm():
    """Вещи принятого макета AE-3 (emergency_exit_c2_tile.py, кадр отсека: центр 0,0, дверь в узел по +x) — в мир.
    Стены, порода, пол без приямка, двери, свет и камера макета не берутся (их строит карта). Вещи у наклонных стен
    отодвинуты, как мебель (build_furniture_sm); шахта с перегородками — в полную высоту, без сдвига."""
    src = open(os.path.join(HERE, "emergency_exit_c2_tile.py"), encoding="utf-8").read()
    src = src[:src.rindex(chr(10) + "build()")].replace("bpy.ops.render.render(write_still=True)", "pass")
    T = {"__name__": "ae_tile", "__file__": os.path.join(HERE, "emergency_exit_c2_tile.py")}
    argv = sys.argv; sys.argv = [argv[0], "--", os.path.join(OUT, "_ae_unused.png"), "1"]
    exec(compile(src, T["__file__"], "exec"), T); T["build"](); sys.argv = argv
    drop = ("walls", "inner", "nothing", "rock", "jamb", "beyond", "pk")
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.name.split(".")[0] in drop: bpy.data.objects.remove(o, do_unlink=True)
    sp = M["Аварийный выход"]; mF = V3["md"]["maps"]["F"]; zl = LVL[sp.lvl] + 0.02
    c = mF.P(2.85, 6.8); ey = mF.axis(2.85, 6.8, "y"); ux = (-ey[0], -ey[1]); uy = (-ux[1], ux[0])
    RW, RH = T["RW"], T["RH"]
    groups = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        m = o.data.materials[0].name.split(".")[0] if o.data.materials else "concrete"
        o.color = (*AE_COL.get(m, (0.4, 0.4, 0.4)), 1)
        x, y, z = o.matrix_world.translation; nm = o.name.split(".")[0]
        if nm == "floor": g = "floor"
        elif nm.startswith(("unit", "crank", "duct")) or (z > 1.9 and math.hypot(x - 0.35, y - (RH - 0.1)) > 0.4): g = "unit"
        elif nm == "chest" or nm.startswith("chest_"): g = "chest"
        elif z > 1.9: g = "lamp"
        else: g = "shaft"
        groups.setdefault(g, []).append(o)
        if nm.startswith("part_"): o.name = "mass_ae_" + nm           # срез перегородок — как верх стен
    # кадр отсека → мир: поворот + перенос, z от пола яруса
    rot = math.atan2(ux[1], ux[0])
    from mathutils import Matrix
    Mw = Matrix.Translation((c[0], c[1], zl)) @ Matrix.Rotation(rot, 4, "Z")
    for o in bpy.data.objects:
        if o.type == "MESH": o.matrix_world = Mw @ o.matrix_world
    for o in groups.get("floor", []): o.name = "ae_floor"           # пол отсека с приямком — заменит пол карты
    WE = wall_edges(sp)
    for g, obs in groups.items():
        if g in ("floor", "shaft"): continue
        pts = [o.matrix_world @ Vector(cn) for o in obs for cn in o.bound_box]
        key = [o for o in obs if o.name.startswith(("unit_body", "chest", "plafond"))] or obs
        z1 = max((o.matrix_world @ Vector(cn)).z for o in key for cn in o.bound_box) - zl
        need = max(0.0, BAT * (1 - (z1 + 0.02) / HC)) + 0.02
        fp = [(p.x, p.y) for p in pts]; picked = []
        for a, b, nrm in WE:
            if min(seg_dist(q, a, b) for q in fp) > 0.15: continue
            if any(abs(nrm[0] * m_[0] + nrm[1] * m_[1]) > 0.85 for m_ in picked): continue
            picked.append(nrm)
        sx = sum(m_[0] for m_ in picked) * need; sy = sum(m_[1] for m_ in picked) * need
        for o in obs: o.location.x += sx; o.location.y += sy
        print("AE", g, "сдвиг", round(math.hypot(sx, sy), 2), "верх", round(z1, 2))


def cyl(name, a, b, z, r, color, col):
    ax, ay = a; bx, by = b; L = math.hypot(bx - ax, by - ay)
    if L < 0.05: return
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r, radius2=r, depth=L)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.color = color; coll(col).objects.link(ob)
    ob.location = ((ax + bx) / 2, (ay + by) / 2, z)
    ob.rotation_euler = (0, math.pi / 2, math.atan2(by - ay, bx - ax))


def build_corridor_details():
    """Коридоры (TILES_LOOK §3, автор 09.12): труба под потолком у верха внутренней стены — непрерывно, над проёмами
    тоже; тонкая решётка на полу у наружной стены — только нижний ярус и тоннель (вода логична, ART-146)."""
    for s in M.values():
        if s.kind != "corr": continue
        z0 = LVL[s.lvl]; wet = s.lvl == "low" or s.name.startswith("Тоннель")
        zc = V3["ZC"].get(s.zone, V3["ZC"]["serv"])
        arc_pipe = V3["md"]["p"].get("map_clean") and s.name == "Восточный служебный коридор"
        if arc_pipe:                # MC (10.12): труба — ровной дугой у наружной стены, над нишей не ныряет в неё
            c0, c1 = (15.5 - R.XF) / R.RS, (25.7 - R.XF) / R.RS
            pts = [R.W(c0 + (c1 - c0) * i / 60, 21.2 - 0.10) for i in range(61)]   # у наружной стены: так в принятом повороте
            for a, b in zip(pts, pts[1:]):
                cyl("pipe", a, b, z0 + HC - 0.12, 0.08, zc, "corr_det")
        for a, b, n in wall_edges(s):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            inner = mx * n[0] + my * n[1] > 0          # грань смотрит от центра кольца — внутренняя стена
            if inner and arc_pipe: continue
            if inner:
                off = 0.10
                cyl("pipe", (a[0] + n[0] * off, a[1] + n[1] * off), (b[0] + n[0] * off, b[1] + n[1] * off),
                    z0 + HC - 0.12, 0.08, zc, "corr_det")
            elif wet:
                off = BAT + 0.10; w = 0.10
                q = [(a[0] + n[0] * (off - w / 2), a[1] + n[1] * (off - w / 2)), (b[0] + n[0] * (off - w / 2), b[1] + n[1] * (off - w / 2)),
                     (b[0] + n[0] * (off + w / 2), b[1] + n[1] * (off + w / 2)), (a[0] + n[0] * (off + w / 2), a[1] + n[1] * (off + w / 2))]
                prism("grate", q, z0, z0 + 0.026, (0.10, 0.10, 0.10, 1), "corr_det")


# ---------------------------------------------------------------- материалы
def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def mat_color(name, rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo"); nt.links.new(oi.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    return m


def mat_wall():
    """Массив: верх среза — серый бетон; наклонная грань — панель AD-1 до 1,5 м, три линии, выше бетон средне-серый
    (автор 09.12: светлая полоса у коридора читалась лишней — было 0.76, стало 0.50)."""
    m = bpy.data.materials.new("wall_sm"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    bs = N["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.85
    geo = N.new("ShaderNodeNewGeometry")
    sep_n = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sep_n.inputs[0])
    sep_p = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep_p.inputs[0])
    zl = N.new("ShaderNodeMath"); zl.operation = "FLOORED_MODULO"; zl.inputs[1].default_value = 4.0
    L.new(sep_p.outputs["Z"], zl.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    L.new(zl.outputs[0], ramp.inputs[0])
    # фактор ColorRamp — 0…1, высота 0…4 → /4
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.25
    L.new(zl.outputs[0], mul.inputs[0]); L.new(mul.outputs[0], ramp.inputs[0])
    dark, line, light = (*lin((0.30, 0.28, 0.25)), 1), (*lin((0.55, 0.56, 0.42)), 1), (*lin((0.50, 0.48, 0.44)), 1)
    stops = [(0.0, dark)]
    for z in (1.00, 1.06, 1.12):
        stops += [((z - 0.018) / 4, line), ((z + 0.018) / 4, dark)]
    stops += [(1.5 / 4, light)]
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = stops[0]; el[1].position, el[1].color = stops[1]
    for p, c in stops[2:]:
        e = el.new(p); e.color = c
    top = N.new("ShaderNodeMath"); top.operation = "GREATER_THAN"; top.inputs[1].default_value = 0.95
    L.new(sep_n.outputs["Z"], top.inputs[0])
    L.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*lin((0.52, 0.52, 0.51)), 1)
    em.inputs["Strength"].default_value = 1.0
    ms = N.new("ShaderNodeMixShader"); L.new(top.outputs[0], ms.inputs[0])
    L.new(bs.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], N["Material Output"].inputs["Surface"])
    return m


def setup_render():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"; prefs.get_devices()
    for d in prefs.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"; sc.cycles.samples = 128; sc.cycles.use_denoising = True
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "None"
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.02, 0.02, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    wm, om = mat_wall(), mat_color("obj_sm")
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        o.data.materials.clear()
        o.data.materials.append(wm if o.name.startswith("mass_") else om)
        if o.name.startswith(("f_", "fd_")):
            o.color = (*lin((0.56, 0.56, 0.55)), 1)
    return sc


def add_lights():
    warm = (1.0, 0.86, 0.68)
    for s in M.values():
        if s.kind == "void" and s.lvl != "low": continue
        z0 = LVL[s.lvl]
        for pl in s.polys:
            a = cx = cy = 0.0
            for i in range(len(pl)):
                (x0, y0), (x1, y1) = pl[i], pl[(i + 1) % len(pl)]
                c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
            if abs(a) < 1e-6: continue
            cx /= 3 * a; cy /= 3 * a; area = abs(a) / 2
            if s.kind in ("corr", "fill"):
                continue
            else:
                ld = bpy.data.lights.new(f"L_{s.name}", "AREA"); ld.shape = "DISK"
                ld.size = max(0.8, math.sqrt(area) * 0.3); ld.energy = 45 + area * 4.5; ld.color = warm
            ob = bpy.data.objects.new(ld.name, ld); bpy.context.scene.collection.objects.link(ob)
            ob.location = (cx, cy, z0 + HC - 0.15); ob.visible_camera = False


def add_corridor_lights():
    G = json.load(open(os.path.join(os.path.dirname(HERE), "places/experiment/bunker_graph_v3.json"), encoding="utf-8"))
    for e in G["edges"]:
        if e["kind"] != "corr": continue
        pts = e["pts"]; acc = 1.5
        for i in range(1, len(pts)):
            a, b = pts[i - 1], pts[i]
            if abs(a[2] - b[2]) > 0.3: continue
            L = math.hypot(b[0] - a[0], b[1] - a[1]); t = 0.0
            while acc + (L - t) >= 3.0:
                t += 3.0 - acc; acc = 0.0
                q = (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L)
                ld = bpy.data.lights.new("Lc", "POINT"); ld.energy = 70; ld.shadow_soft_size = 0.25
                ld.color = (1.0, 0.86, 0.68)
                ob = bpy.data.objects.new("Lc", ld); bpy.context.scene.collection.objects.link(ob)
                ob.location = (q[0], q[1], a[2] + HC - 0.2)
            acc += L - t


def level_only(lvl):
    for o in bpy.data.objects:
        if o.type == "MESH":
            pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
            zc = (min(p.z for p in pts) + max(p.z for p in pts)) / 2
            o.hide_render = not (LVL[lvl] - 0.7 <= zc < LVL[lvl] + 3.4)
        elif o.type == "LIGHT":
            o.hide_render = not (LVL[lvl] <= o.location.z < LVL[lvl] + 3.4)


def camera(cx, cy, rot, w_m, h_m, z):
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("cam_sm"); cd.type = "ORTHO"; cd.ortho_scale = max(w_m, h_m); cd.clip_end = 60
    cd.sensor_fit = "AUTO"
    ob = bpy.data.objects.new("cam_sm", cd); bpy.context.scene.collection.objects.link(ob)
    ob.location = (cx, cy, z + 30); ob.rotation_euler = (0, 0, rot)
    bpy.context.scene.camera = ob


def render(path, cx, cy, rot, w_m, h_m, lvl, px_long):
    sc = bpy.context.scene
    if w_m >= h_m: sc.render.resolution_x, sc.render.resolution_y = px_long, round(px_long * h_m / w_m)
    else: sc.render.resolution_y, sc.render.resolution_x = px_long, round(px_long * w_m / h_m)
    level_only(lvl); camera(cx, cy, rot, w_m, h_m, LVL[lvl])
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)


def frame_of(s):
    pts = [q for pl in s.polys for q in pl]
    mx = sum(p[0] for p in pts) / len(pts); my = sum(p[1] for p in pts) / len(pts)
    sxx = sum((p[0] - mx) ** 2 for p in pts); syy = sum((p[1] - my) ** 2 for p in pts)
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    if V3["md"]["p"].get("map_clean") and s.name in R.MC_RECT:      # MC: квадратная комната — по своим стенам
        ang = math.atan2(s.map.u[1], s.map.u[0])
    ang = math.radians(round(math.degrees(ang) / 5) * 5)
    u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
    us = [(p[0] * u[0] + p[1] * u[1]) for p in pts]; vs = [(p[0] * v[0] + p[1] * v[1]) for p in pts]
    w = max(us) - min(us) + 2 * CROP_M; h = max(vs) - min(vs) + 2 * CROP_M
    cu, cv = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
    if h > w:                                   # длинная ось — по горизонтали кадра
        ang += math.pi / 2; w, h = h, w; cu, cv = cv, -cu
        u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
    r = w / h
    name, ar = min(ASPECTS.items(), key=lambda kv: abs(math.log(kv[1] / r)))
    if r > ar: h = w / ar
    else: w = h * ar
    cx, cy = cu * u[0] + cv * v[0], cu * u[1] + cv * v[1]
    return {"cx": cx, "cy": cy, "rot": ang, "rot_deg": math.degrees(ang), "w_m": w, "h_m": h, "aspect": name, "lvl": s.lvl}


def build_shaft_var():
    """Пробы детализации низа шахты (автор 09.12: «опять много пустого места»), координаты блокаута (SX — западная стена,
    юг y −1,5 — стена поста с окном W1, север y 1,5 — стена узла связи). SHAFT_VAR = A | B | C:
      A — только то, что есть в каноне и 3D: окно поста W1 (уже в макете), две заслонки узла связи в северной стене (BP10);
      B — A + стояк из трёх труб в северо-восточном углу (пол — потолок, хомуты) и решётка приямка вдоль северной стены;
      C — B + две трубы вдоль северной стены на 1,0–1,2 м с двумя задвижками.
    Подножие марша (восточный конец, у южной стены) не трогаем (P-1)."""
    v = os.environ.get("SHAFT_VAR", "A"); SXb = B["SX"]; box, cyl, hexc = B["box"], B["cyl"], B["hexc"]
    STEEL, GALV, PIPE, DARK = hexc("#7d7f78"), hexc("#9a9c98"), hexc("#b9b4a6"), hexc("#2a2a28")
    col = "shaft_var"
    # заслонки узла связи — сквозь стену, со стороны шахты: кабельный ввод низко, вентиляционная выше (x — по узлу связи)
    for name, x0, x1, z0, z1 in (("кабельный ввод", SXb + 0.4, SXb + 1.2, 0.5, 1.2), ("вентиляция", SXb + 2.4, SXb + 3.4, 1.6, 2.3)):
        box(f"заслонка шахты: {name}", x0, x1, 1.5 - 0.06, 1.5, z0, z1, color=STEEL, col=col)
    if v in ("B", "C"):
        for k, (dx, dy, r) in enumerate(((7.25, 1.25, 0.07), (7.25, 0.95, 0.055), (6.98, 1.28, 0.055))):
            cyl(f"стояк {k}", (SXb + dx, dy, 0.0), (SXb + dx, dy, 2.6), r, PIPE, col)
            for z in (0.4, 1.4, 2.4):
                cyl(f"хомут стояка {k} {z}", (SXb + dx, dy, z - 0.02), (SXb + dx, dy, z + 0.02), r + 0.012, GALV, col)
        box("решётка приямка", SXb + 1.8, SXb + 6.7, 1.5 - 0.4, 1.5 - 0.15, 0.0, 0.026, color=DARK, col=col)
    if v == "C":
        for k, z in enumerate((1.0, 1.2)):
            cyl(f"труба северной стены низ {k}", (SXb + 0.3, 1.42, z), (SXb + 6.9, 1.42, z), 0.045, PIPE, col)
        for x in (SXb + 2.2, SXb + 4.9):
            box(f"задвижка {x:.1f}", x - 0.09, x + 0.09, 1.30, 1.50, 0.9, 1.3, color=STEEL, col=col)


def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    COL.clear()
    build_emergency_exit_sm()            # первым: макет AE-3 при сборке очищает сцену
    B["furniture_v21"]()
    build_mass()
    build_floors_doors()
    for o in list(bpy.data.objects):     # пол отсека — из макета AE-3 (с приямком шахты)
        if o.name.startswith("f_Аварийный выход"): bpy.data.objects.remove(o, do_unlink=True)
    for o in bpy.data.objects:
        if o.name.startswith("ae_floor"): o.name = "f_ae"
    V3["run_mapped"](V3["build_east_stair_v3"])
    build_furniture_sm()
    build_corridor_details()
    V3["run_mapped"](B["build_shaft_details"])
    if os.environ.get("SHAFT_VAR"): V3["run_mapped"](build_shaft_var)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "map_sm.blend"))
    setup_render(); add_lights(); add_corridor_lights()
    meta_p = os.path.join(OUT, "crops.json")
    meta = json.load(open(meta_p, encoding="utf-8")) if os.path.exists(meta_p) else {}
    if "overview" in USER:
        for lvl in ("low", "up"):
            pts = [q for s in M.values() if s.lvl == lvl for pl in s.polys for q in pl]
            x0, x1 = min(p[0] for p in pts) - 1, max(p[0] for p in pts) + 1
            y0, y1 = min(p[1] for p in pts) - 1, max(p[1] for p in pts) + 1
            w, h = x1 - x0, y1 - y0
            render(os.path.join(OUT, f"overview_{lvl}.png"), (x0 + x1) / 2, (y0 + y1) / 2, 0.0, w, h, lvl, round(max(w, h) * 40))
            meta[f"overview_{lvl}"] = {"cx": (x0 + x1) / 2, "cy": (y0 + y1) / 2, "rot": 0.0, "w_m": w, "h_m": h, "lvl": lvl}
    for name in USER:
        if name == "overview": continue
        if name not in M: print("НЕТ ПОМЕЩЕНИЯ", name); continue
        f = frame_of(M[name])
        render(os.path.join(OUT, "crop", f"{name}.png"), f["cx"], f["cy"], f["rot"], f["w_m"], f["h_m"], f["lvl"], CROP_PX)
        meta[name] = f; print("CROP", name, f["aspect"], round(f["w_m"], 2), round(f["h_m"], 2))
    json.dump(meta, open(meta_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("DONE")


main()
