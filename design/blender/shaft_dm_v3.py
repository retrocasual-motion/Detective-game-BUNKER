"""DM-A: подробные детали шахты восточной лестницы (решение автора 08.12: PL-A, SB-A, LL-A, CI-B, «труб многовато —
тоньше или меньше»). План — design/places/shaft_detail_plan.py (листы DM_shaft_1…3).

Строится в координатах v2.1 (шахта x SX…SX+7,5, y −1,5…1,5) и переносится в кольцо v3 через run_mapped (жёстко).
Вариант по умолчанию — облегчённый: магистраль 2 × Ø48, регистр Ø57, проводка Ø16. ARGS «dmfull» — как на плане:
3 × Ø60, регистр Ø76, проводка Ø20 (для сравнения «было/стало»).
Имена: «ДМ <группа>: <часть>» — проверка пересечений сравнивает группы между собой и с лестницей, ограждением,
светильниками, вещами дела. Краска (панель, линии) в проверку не входит.
"""
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TUBES = []          # (группа, точки осевой линии в старых координатах, радиус) — для проверки зазоров
F = "fixtures"

OLD_PREFIX = ("труба северной стены шахты", "хомут трубы", "шпилька хомута", "трубка щитка", "щиток у двери: ввод",
              "трубка коробки", "выключатель у двери", "трубка выключателя", "плафон шахты внизу")


def remove_old():
    """Убирает детали DT-A, которые заменяет DM-A (трубы северной стены, трубки к ним, выключатель у рамы, Л3 у решётки)."""
    n = 0
    for o in list(bpy.data.objects):
        if o.name.startswith(OLD_PREFIX):
            bpy.data.objects.remove(o, do_unlink=True); n += 1
    return n


def _link(B, name, bm, color):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.color = color; B["coll"](F).objects.link(ob)
    return ob


def tube(B, name, pts, r, bend, color, seg=14):
    """Труба по ломаной со скруглёнными углами (радиус гиба bend по оси)."""
    P = [Vector(p) for p in pts]
    path = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        d1, d2 = (b - a).normalized(), (c - b).normalized()
        ang = d1.angle(d2)
        if ang < 1e-4:
            path.append(b); continue
        t = min(bend * math.tan(ang / 2), (b - a).length * 0.5, (c - b).length * 0.5)
        rr = t / math.tan(ang / 2)
        p1, p2 = b - d1 * t, b + d2 * t
        nrm = (d2 - d1 * d1.dot(d2)).normalized()
        cen = p1 + nrm * rr
        v1, v2 = p1 - cen, p2 - cen
        k = max(4, int(ang / (math.pi / 16)))
        for j in range(k + 1):
            s = j / k
            path.append(cen + (v1 * math.sin((1 - s) * ang) + v2 * math.sin(s * ang)) / math.sin(ang))
    path.append(P[-1])
    clean = [path[0]]
    for p in path[1:]:
        if (p - clean[-1]).length > 1e-4: clean.append(p)
    path = clean
    bm = bmesh.new(); rings = []
    T_prev = (path[1] - path[0]).normalized()
    nv = T_prev.orthogonal().normalized()
    for i, p in enumerate(path):
        if i == 0: T = (path[1] - p).normalized()
        elif i == len(path) - 1: T = (p - path[i - 1]).normalized()
        else: T = (path[i + 1] - path[i - 1]).normalized()
        nv = T_prev.rotation_difference(T) @ nv
        nv = (nv - T * nv.dot(T)).normalized(); T_prev = T
        bv = T.cross(nv)
        rings.append([bm.verts.new(p + (nv * math.cos(2 * math.pi * k / seg) + bv * math.sin(2 * math.pi * k / seg)) * r)
                      for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    TUBES.append((name.split(":")[0], [tuple(p) for p in path], r))
    return _link(B, name, bm, color)


def wall_prism(B, name, pts_a, axis, c0, c1, color):
    """Тонкая плита по многоугольнику в плоскости стены. axis 'y' — стена y = const (точки (x, z)), 'x' — (y, z)."""
    bm = bmesh.new()
    def V(a, z, c): return bm.verts.new((a, c, z) if axis == "y" else (c, a, z))
    lo = [V(a, z, c0) for a, z in pts_a]; hi = [V(a, z, c1) for a, z in pts_a]
    bm.faces.new(lo); bm.faces.new(hi[::-1])
    n = len(pts_a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _link(B, name, bm, color)


def build(B, full=False):
    box, cyl, hexc = B["box"], B["cyl"], B["hexc"]
    SX, U = B["SX"], B["U"]
    X = lambda x: SX + x
    PIPE, PIPE_E, GALV = hexc("#a9aca8"), hexc("#8f928e"), hexc("#9a9c98")
    CONDC, BOXC, LID, DARKG = hexc("#b9b4a6"), hexc("#7d7f78"), hexc("#8a8c85"), hexc("#3a3b38")
    OLV, OLVL, WHITE = hexc("#5f5f40"), hexc("#a9a985"), hexc("#dcd8cc")
    T, BAND, LINES, LH = 0.012, 0.9, (0.97, 1.05), 0.035
    if "lvA" in __import__("sys").argv:                 # LV-A (проба): раздел ≈ 1 м и три линии, как в комнатах и коридорах
        BAND, LINES = 0.97, (1.00, 1.06, 1.12)
    # ---- размеры варианта ----
    if full:
        MOFF, MR, RR, RDZ, CR = (0.08, 0.20, 0.32), 0.030, 0.038, 0.17, 0.010
    else:
        MOFF, MR, RR, RDZ, CR = (0.09, 0.20), 0.024, 0.0285, 0.15, 0.008
    ZM = 7.2 - 0.25                                   # ось магистрали: подвесы 25 см от потолка
    YR = 1.3                                          # стояк: в 20 см от северной стены, на восточной
    CX = 7.5 - MOFF[-1] - 0.15                        # где потолочная проводка поворачивает к восточной стене
    out = []

    # ---------------- краска: панель 0,9 м и две линии (SB-A) ----------------
    def lines_y(name, wy, sgn, x0, x1, base):
        y0, y1 = (wy - T - 0.002, wy - T) if sgn > 0 else (wy + T, wy + T + 0.002)
        for k, s in enumerate(LINES):
            box(f"ДМ краска: {name} линия {k}", X(x0), X(x1), y0, y1, base + s, base + s + LH, color=OLVL, col=F)
    def lines_x(name, wx, sgn, y0, y1, base):
        x0, x1 = (wx - T - 0.002, wx - T) if sgn > 0 else (wx + T, wx + T + 0.002)
        for k, s in enumerate(LINES):
            box(f"ДМ краска: {name} линия {k}", X(x0), X(x1), y0, y1, base + s, base + s + LH, color=OLVL, col=F)
    # верх: линии над уже стоящими панелями запада и севера
    lines_x("запад верх Ю", 0.0, -1, -1.5, -0.58, U); lines_x("запад верх С", 0.0, -1, 0.58, 1.5, U)
    lines_y("север верх", 1.5, 1, 0.0, 1.5, U)
    # юг: над площадкой и наклонно вдоль марша (нижний край — линия носков ступеней)
    XT, RUN = 1.5, 4.45
    zn = lambda x: U - (x - XT) * 4.0 / RUN
    xs = [XT + RUN * k / 24 for k in range(25)]
    band = [(X(0), U), (X(XT), U)] + [(X(x), zn(x)) for x in xs[1:]] + [(X(XT + RUN), BAND)] + \
           [(X(x), zn(x) + BAND) for x in xs[::-1]] + [(X(0), U + BAND)]
    wall_prism(B, "ДМ краска: юг панель над площадкой и по маршу", band, "y", -1.5, -1.5 + T, OLV)
    for k, s in enumerate(LINES):
        ln = [(X(0), U + s), (X(XT), U + s)] + [(X(x), zn(x) + s) for x in xs[1:]] + [(X(7.5), s)]
        pts = ln + [(a, z + LH) for a, z in ln[::-1]]
        # у окна поста линия уходит под его раму (рама толще краски)
        wall_prism(B, f"ДМ краска: юг линия {k}", pts, "y", -1.5 + T, -1.5 + T + 0.002, OLVL)
    # низ: панель 0,9 по всем стенам (запад — по бокам арки) и линии; на юге линии под маршем — до x 4,7, у окна — разрыв
    box("ДМ краска: низ запад Ю", X(0), X(T), -1.5, -1.0, 0, BAND, color=OLV, col=F)
    box("ДМ краска: низ запад С", X(0), X(T), 1.0, 1.5, 0, BAND, color=OLV, col=F)
    box("ДМ краска: низ север", X(0), X(7.5), 1.5 - T, 1.5, 0, BAND, color=OLV, col=F)
    box("ДМ краска: низ восток", X(7.5 - T), X(7.5), -1.5, 1.5, 0, BAND, color=OLV, col=F)
    box("ДМ краска: низ юг", X(0), X(7.5), -1.5, -1.5 + T, 0, BAND, color=OLV, col=F)
    lines_x("низ запад Ю", 0.0, -1, -1.5, -1.0, 0); lines_x("низ запад С", 0.0, -1, 1.0, 1.5, 0)
    lines_y("низ север", 1.5, 1, 0.0, 7.5, 0); lines_x("низ восток", 7.5, 1, -1.5, 1.5, 0)
    lines_y("низ юг под маршем", -1.5, -1, 0.0, 4.7, 0)

    # ---------------- 1. регистр отопления на южной стене над площадкой (PL-A) ----------------
    yr = -1.5 + 0.10
    zt, zb = U + 0.45 + RDZ, U + 0.45
    tube(B, "ДМ регистр: трубы", [(0.15, yr, -0.05), (0.15, yr, zt), (1.10, yr, zt), (1.10 + RDZ / 2 + 0.02, yr, zt),
                                  (1.10 + RDZ / 2 + 0.02, yr, zb), (1.10, yr, zb), (0.32, yr, zb), (0.32, yr, -0.05)],
         RR, 0.10, PIPE).location.x += SX
    for x in (0.55, 0.92):                                              # кронштейны: полоса от стены + хомут
        for z in (zt, zb):
            box(f"ДМ регистр: кронштейн {x} {z:.2f}", X(x - 0.012), X(x + 0.012), -1.5, yr - RR - 0.004, z - 0.02, z + 0.02, color=GALV, col=F)
            cyl(f"ДМ регистр: хомут {x} {z:.2f}", (X(x - 0.015), yr, z), (X(x + 0.015), yr, z), RR + 0.005, GALV, F)
    for x in (0.15, 0.32):                                              # гильзы в площадке
        cyl(f"ДМ регистр: гильза {x}", (X(x), yr, U - 0.13), (X(x), yr, U + 0.015), RR + 0.012, DARKG, F)
        cyl(f"ДМ регистр: фланец в полу {x}", (X(x), yr, 0.0), (X(x), yr, 0.012), RR + 0.02, DARKG, F)

    # ---------------- 2–3. магистраль под потолком: юг → восток → стояк в СВ углу ----------------
    for i, o in enumerate(MOFF):
        tube(B, f"ДМ магистраль: труба {i}", [(-0.1, -1.5 + o, ZM), (7.5 - o, -1.5 + o, ZM), (7.5 - o, YR, ZM), (7.5 - o, YR, -0.05)],
             MR, 0.14 + o * 0.0, PIPE).location.x += SX
        for x in (0.6, 2.1, 3.6, 5.1, 6.6):                             # подвесы на юге
            cyl(f"ДМ магистраль: тяга {i} {x}", (X(x), -1.5 + o, ZM + MR), (X(x), -1.5 + o, 7.2), 0.006, GALV, F)
            cyl(f"ДМ магистраль: хомут {i} {x}", (X(x - 0.015), -1.5 + o, ZM), (X(x + 0.015), -1.5 + o, ZM), MR + 0.006, GALV, F)
        for y in (-0.75, 0.55):                                         # подвесы на востоке
            cyl(f"ДМ магистраль: тяга {i} в{y}", (X(7.5 - o), y, ZM + MR), (X(7.5 - o), y, 7.2), 0.006, GALV, F)
            cyl(f"ДМ магистраль: хомут {i} в{y}", (X(7.5 - o), y - 0.015, ZM), (X(7.5 - o), y + 0.015, ZM), MR + 0.006, GALV, F)
        for z in (1.5, 3.0, 4.5, 6.0):                                  # стояк: хомуты
            cyl(f"ДМ магистраль: хомут стояка {i} {z}", (X(7.5 - o), YR, z - 0.015), (X(7.5 - o), YR, z + 0.015), MR + 0.006, GALV, F)
        cyl(f"ДМ магистраль: фланец в полу {i}", (X(7.5 - o), YR, 0.0), (X(7.5 - o), YR, 0.012), MR + 0.02, DARKG, F)
    for z in (1.5, 3.0, 4.5, 6.0):                                      # общая полоса-кронштейн стояка, сбоку от труб
        yb = YR + MR + 0.012
        box(f"ДМ магистраль: кронштейн стояка {z}", X(7.5 - MOFF[-1] - 0.05), X(7.5), yb, yb + 0.008, z - 0.02, z + 0.02, color=GALV, col=F)

    # ---------------- щитки, коробки, выключатели ----------------
    def wbox(name, x0, x1, y0, y1, z0, z1, wall="x"):
        box(f"ДМ {name}: корпус", X(x0), X(x1), y0, y1, z0, z1, color=BOXC, col=F)
        if wall == "x":
            box(f"ДМ {name}: крышка", X(x1), X(x1 + 0.006), y0 + 0.01, y1 - 0.01, z0 + 0.01, z1 - 0.01, color=LID, col=F)
            for yy in (y0 + 0.022, y1 - 0.022):
                for zz in (z0 + 0.022, z1 - 0.022):
                    cyl(f"ДМ {name}: винт", (X(x1 + 0.006), yy, zz), (X(x1 + 0.01), yy, zz), 0.005, GALV, F)
    # щиток 2 у двери слева, высоко (как на 22-02)
    wbox("щиток 2", 0.0, 0.085, -1.45, -1.2, U + 1.15, U + 1.45)
    # выключатель у двери — дальше от рамы (рама до y 0,58)
    box("ДМ выключатель у двери: рамка", X(0), X(0.025), 0.70, 0.78, U + 0.74, U + 0.82, color=BOXC, col=F)
    box("ДМ выключатель у двери: клавиша", X(0.025), X(0.032), 0.715, 0.765, U + 0.755, U + 0.805, color=hexc("#9b9d96"), col=F)
    # выключатель внизу у арки
    box("ДМ выключатель внизу: рамка", X(0), X(0.025), 1.16, 1.24, 1.2, 1.28, color=BOXC, col=F)
    box("ДМ выключатель внизу: клавиша", X(0.025), X(0.032), 1.175, 1.225, 1.215, 1.265, color=hexc("#9b9d96"), col=F)
    # ввод сверху щитка 1 (у двери справа, принят)
    cyl("ДМ щиток 1: ввод", (X(0.015), 1.30, U + 0.97), (X(0.015), 1.30, U + 1.0), CR + 0.006, DARKG, F)

    # ---------------- светильники ----------------
    B["lamp_cage"]("ДМ Л3", (X(4.5), 1.5, 2.5), (0, -1, 0), F)
    box("ДМ линейный: корпус", X(7.43), X(7.5), -0.6, 0.6, 6.12, 6.26, color=WHITE, col=F)
    box("ДМ линейный: рассеиватель", X(7.42), X(7.43), -0.57, 0.57, 6.135, 6.245, color=hexc("#f6efd8"), col=F)
    box("ДМ коробка у линейного: корпус", X(7.44), X(7.5), -0.95, -0.75, 5.95, 6.12, color=WHITE, col=F)

    # ---------------- 14–15. вентрешётка узла и кабельный ввод (CI-B) ----------------
    for nm, (x0, x1, z0, z1) in (("Н", (5.2, 6.2, 1.6, 1.64)), ("В", (5.2, 6.2, 2.26, 2.3)), ("Л", (5.2, 5.24, 1.6, 2.3)), ("П", (6.16, 6.2, 1.6, 2.3))):
        box(f"ДМ вентрешётка: рама {nm}", X(x0), X(x1), 1.47, 1.5, z0, z1, color=BOXC, col=F)
    box("ДМ вентрешётка: проём", X(5.24), X(6.16), 1.495, 1.5, 1.64, 2.26, color=hexc("#1f201d"), col=F)
    for k in range(7):
        z = 1.67 + k * 0.083
        box(f"ДМ вентрешётка: ламель {k}", X(5.24), X(6.16), 1.475, 1.49, z, z + 0.03, color=hexc("#6f716a"), col=F)
    box("ДМ кабельный ввод: крышка", X(6.6), X(7.05), 1.488, 1.5, 0.5, 0.95, color=hexc("#8f918a"), col=F)
    for xx in (6.63, 7.02):
        for zz in (0.53, 0.92):
            cyl("ДМ кабельный ввод: винт", (X(xx), 1.488, zz), (X(xx), 1.484, zz), 0.006, GALV, F)

    # ---------------- проводка (тонкие трубки) ----------------
    yw = 0.015                                         # ось трубки от стены
    def cond(name, pts):
        tube(B, f"ДМ проводка {name}", [(x, y, z) for x, y, z in pts], CR, 0.05, CONDC, seg=10).location.x += SX
    # верх: щиток 1 → потолок → по потолку на восток → к восточной стене → линейный
    cond("верха: магистраль", [(yw, 1.30, U + 1.0), (yw, 1.30, 7.2 - yw), (CX, 1.30, 7.2 - yw), (CX, 0.0, 7.2 - yw),
                               (7.5 - yw, 0.0, 7.2 - yw), (7.5 - yw, 0.0, 6.26)])
    cond("верха: выход и выключатель", [(yw, 0.0, U + 2.42), (yw, 0.0, 7.2 - yw), (yw, 1.30, 7.2 - yw)])
    cond("верха: выключатель", [(yw, 0.74, U + 0.82), (yw, 0.74, 7.2 - yw)])
    cond("верха: Л1", [(0.75, 1.30, 7.2 - yw), (0.75, 1.5 - yw, 7.2 - yw), (0.75, 1.5 - yw, 6.665)])
    cond("верха: Л2", [(5.0, 1.30, 7.2 - yw), (5.0, 1.5 - yw, 7.2 - yw), (5.0, 1.5 - yw, 5.115)])
    cond("верха: коробка у линейного", [(7.5 - yw, -0.6, 6.19), (7.5 - yw, -0.75, 6.19)])
    # низ: щиток 2 → сквозь площадку → под площадкой по западной стене → северная стена → коробка 8
    cond("низа: от щитка 2", [(yw, -1.32, U + 1.15), (yw, -1.32, 3.6), (yw, 1.5 - yw, 3.6), (1.45, 1.5 - yw, 3.6), (1.45, 1.5 - yw, 3.54)])
    cond("низа: выключатель", [(yw, 1.20, 1.28), (yw, 1.20, 3.6)])
    cond("низа: к Л3 и выходу", [(1.53, 1.5 - yw, 3.46), (7.5 - yw, 1.5 - yw, 3.46), (7.5 - yw, -0.88, 3.46), (7.5 - yw, -0.88, 2.22)])
    cond("низа: Л3", [(4.5, 1.5 - yw, 3.46), (4.5, 1.5 - yw, 2.615)])
    cyl("ДМ проводка низа: гильза в площадке", (X(yw), -1.32, U - 0.13), (X(yw), -1.32, U + 0.012), CR + 0.008, DARKG, F)


# ---------------------------------------------------------------- проверка «ничего не проходит сквозь»
def _group(n):
    if n.startswith("ДМ проводка"): return "проводка"
    if n.startswith(("ДМ щиток 1", "щиток у двери")): return "щиток 1"        # ввод — часть принятого щитка
    return n.split(":")[0]

CONNECT = ("ДМ щиток", "ДМ Л3", "ДМ линейный", "ДМ коробка у линейного", "ДМ выключатель", "плафон шахты", "коробка на стене шахты",
           "щиток у двери", "выход над дверью", "выход у подножия")
THROUGH_DECK = ("ДМ регистр", "ДМ проводка")


def _tree(ob):
    mw = ob.matrix_world
    me = ob.data
    verts = [mw @ v.co for v in me.vertices]
    return BVHTree.FromPolygons(verts, [tuple(p.vertices) for p in me.polygons])


def _segdist(p1, q1, p2, q2):
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1.dot(d1), d2.dot(d2), d2.dot(r)
    if a < 1e-12 and e < 1e-12: return (p1 - p2).length
    if a < 1e-12: s, t = 0.0, max(0.0, min(1.0, f / e))
    else:
        c = d1.dot(r)
        if e < 1e-12: t, s = 0.0, max(0.0, min(1.0, -c / a))
        else:
            b = d1.dot(d2); den = a * e - b * b
            s = max(0.0, min(1.0, (b * f - c * e) / den)) if den > 1e-12 else 0.0
            t = (b * s + f) / e
            if t < 0: t, s = 0.0, max(0.0, min(1.0, -c / a))
            elif t > 1: t, s = 1.0, max(0.0, min(1.0, (b - c) / a))
    return ((p1 + d1 * s) - (p2 + d2 * t)).length


def check(min_gap=0.01):
    """1) пересечения поверхностей: детали ДМ между группами и с лестницей/ограждением/светильниками/вещами дела;
    2) зазор между трубами разных групп ≥ min_gap (по осям)."""
    obs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("ДМ ") and not o.name.startswith("ДМ краска")]
    def bb(o):
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        return (Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))),
                Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs))))
    def hit(A, Bb, e=0.002):
        return all(A[0][k] - e <= Bb[1][k] and Bb[0][k] - e <= A[1][k] for k in range(3))
    skip_cols = {"mass_plan", "mass_fly", "floors", "misc"}
    BB = {o.name: bb(o) for o in obs}
    lo = Vector([min(BB[n][0][k] for n in BB) for k in range(3)]); hi = Vector([max(BB[n][1][k] for n in BB) for k in range(3)])
    others = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name.startswith("ДМ ") or o.name.startswith(("панель шахты", "полоса", "трафарет")): continue
        if any(c.name in skip_cols or c.name.startswith("cut") for c in o.users_collection): continue
        b_ = bb(o)
        if hit((lo, hi), b_): others.append(o); BB[o.name] = b_
    trees = {o.name: _tree(o) for o in obs + others}
    bad = []
    for i, a in enumerate(obs):
        ga = _group(a.name)
        for b in obs[i + 1:] + others:
            gb = _group(b.name)
            if ga == gb: continue
            names = (a.name, b.name)
            if "проводка" in (ga, gb) and any(n.startswith(CONNECT) for n in names): continue     # трубка входит в коробку/лампу
            if b.name == "Площадка" and a.name.startswith(THROUGH_DECK): continue              # через площадку в гильзе
            if not hit(BB[a.name], BB[b.name]): continue
            if trees[a.name].overlap(trees[b.name]):
                bad.append(f"{a.name} × {b.name}")
    # зазоры труб (оси, жёстко перенесены — расстояния те же)
    gaps = []
    for i, (ga, pa, ra) in enumerate(TUBES):
        for gb, pb, rb in TUBES[i + 1:]:
            if ga == gb or (ga.startswith("ДМ проводка") and gb.startswith("ДМ проводка")): continue
            dmin = min(_segdist(Vector(pa[k]), Vector(pa[k + 1]), Vector(pb[m]), Vector(pb[m + 1]))
                       for k in range(len(pa) - 1) for m in range(len(pb) - 1)) - ra - rb
            if dmin < min_gap: gaps.append(f"{ga} ↔ {gb}: {dmin * 100:.1f} см")
    return [f"ДМ пересечения: {'нет' if not bad else '; '.join(sorted(set(bad))[:40])}",
            f"ДМ зазоры труб < {min_gap * 100:.0f} см: {'нет' if not gaps else '; '.join(gaps)}"]
