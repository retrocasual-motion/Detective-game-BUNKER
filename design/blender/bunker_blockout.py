"""Серый 3D-план бункера VAULTLINE (блокаут v1, BK-B шаг 2).

Запуск (без окна):
  "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b -P design/blender/bunker_blockout.py -- [plan] [fly] [axo]

Что делает:
  * строит оба уровня из сплошного бетона, вырезая помещения (размеры — design/places/INVENTORY.md, [3D v1]);
  * шахта восточной лестницы: площадка 3 x 1,5, марш 42°, ограждение 1,07, проём, подножие (A-281, 22);
  * считает пути из E08 по точкам и пишет отчёт route_report.txt;
  * рендерит: план сверху каждого уровня (plan), облёт по коридорам (fly, mp4 + кадры), общий вид обоих уровней (axo);
  * сохраняет .blend.
Выход — E:/Projects/bunker-media/blender/places_v1/ (медиа вне git, ART-10).
Оси: x — восток, y — север, метры. Нижний уровень: пол z = 0; верхний: пол z = 4 (01 §1: от пола до пола ~4 м).
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector

OUT = "E:/Projects/bunker-media/blender/places_v1"
os.makedirs(OUT, exist_ok=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["plan", "fly", "axo"]

H = 3.2          # высота уровня в чистоте (07)
LVL = {"low": 0.0, "up": 4.0}
WALL_H = 2.3     # высота стены до начала свода в коридорах

# ---------- цвета (арт-библия §5; полы — светлее, чтобы читался план) ----------
def hexc(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
ZONE = {
    "live": hexc("#c9a85e"),   # охра (жилые)
    "work": hexc("#4f8f96"),   # бирюза (рабочие)
    "serv": hexc("#8e8e66"),   # олива (служебные)
    "corr": hexc("#b9b2a6"),   # коридоры — тёплый серый
    "stair": hexc("#7d7d55"),
    "open": hexc("#d9d2c4"),   # вопрос / не назначено
    "out": hexc("#9fb0a0"),    # вне бункера (тоннель)
}
CONCRETE = hexc("#9a948a")
METAL = hexc("#55585a")
RAIL = hexc("#6b6f48")
CAST, RUST = hexc("#3a3a3c"), hexc("#7a3e1c")      # литой чугун фланцев и плиты; ржавчина в старой трещине

# ---------- помещения: имя, уровень, x0, x1, y0, y1, зона, тип (room/corr/void) ----------
SPACES = [
    # верхний уровень
    ("Шлюз", "up", -54.0, -48.3, -2.0, 2.0, "serv", "room"),
    ("Коридор жилого блока", "up", -48.0, -24.0, -1.0, 1.0, "live", "corrx"),
    ("Жилая 1", "up", -28.6, -24.6, 1.3, 6.3, "live", "room"),
    ("Жилая 3", "up", -33.0, -29.0, 1.3, 6.3, "live", "room"),
    ("Жилая 5", "up", -37.4, -33.4, 1.3, 6.3, "live", "room"),
    ("Жилая 2", "up", -28.6, -24.6, -6.3, -1.3, "live", "room"),
    ("Жилая 4", "up", -33.0, -29.0, -6.3, -1.3, "live", "room"),
    ("Жилая 6", "up", -37.4, -33.4, -6.3, -1.3, "live", "room"),
    ("Санузел М", "up", -41.8, -37.7, 1.3, 6.3, "live", "room"),
    ("Санузел Ж", "up", -41.8, -37.7, -6.3, -1.3, "live", "room"),
    ("Душевая", "up", -46.0, -42.1, 1.3, 6.3, "live", "room"),
    ("? (бельевая)", "up", -46.0, -42.1, -6.3, -1.3, "open", "room"),
    ("Общая зона", "up", -24.0, -6.0, -11.0, 3.0, "live", "room"),
    ("Общая лестница (верх)", "up", -6.0, -4.4, -9.6, -7.4, "stair", "room"),
    ("Медкабинет", "up", -5.5, 0.5, -2.7, 2.8, "work", "room"),
    ("Кабинет координатора", "up", 0.8, 5.8, -2.7, 2.3, "work", "room"),
    ("Верхний коридор", "up", -6.0, 41.3, -5.0, -3.0, "corr", "corrx"),
    ("Склад мед.", "up", 6.0, 9.5, -9.0, -5.3, "work", "room"),
    ("? служебная", "up", 9.8, 15.0, -9.0, -5.3, "open", "room"),
    ("? служебная ", "up", 15.3, 20.0, -9.0, -5.3, "open", "room"),
    ("? вентиляционная", "up", 20.3, 28.0, -9.0, -5.3, "open", "room"),
    ("Поворот", "up", 39.5, 41.5, -5.0, 1.0, "corr", "corry"),
    ("Восточный служебный коридор", "up", 41.0, 51.7, -1.0, 1.0, "corr", "corrx"),
    ("ниша С", "up", 45.0, 46.6, 1.0, 1.7, "corr", "room"),
    ("ниша Ю", "up", 45.0, 46.6, -1.7, -1.0, "corr", "room"),
    ("Кабинет руководителя", "up", 41.8, 49.8, -7.0, -2.0, "work", "room"),
    ("Комната анкет", "up", 43.3, 48.3, 2.0, 6.0, "work", "room"),
    ("Хоз. помещение", "up", 48.6, 51.7, 2.0, 6.0, "serv", "room"),
    # нижний уровень
    ("Нижний коридор", "low", 0.0, 52.4, -1.0, 1.0, "serv", "corrx"),
    ("Узел переходов", "low", -1.6, 0.4, -9.0, 1.0, "serv", "corry"),
    ("Узел переходов ", "low", -1.6, 14.0, -9.0, -7.0, "serv", "corrx"),
    ("Западная галерея", "low", 14.0, 52.0, -9.0, -7.0, "serv", "corrx"),
    ("Радиопост", "low", 52.3, 59.5, -9.5, -1.8, "work", "room"),
    ("Холодный склад", "low", -8.0, -1.9, -6.6, -1.0, "serv", "room"),
    ("Техническая", "low", 12.0, 21.0, -6.3, -1.4, "serv", "room"),
    ("Проход к кухне", "low", 13.3, 14.9, 1.0, 12.0, "serv", "corry"),
    ("Кухня", "low", 8.0, 22.0, 12.0, 20.0, "live", "room"),
    ("Склад", "low", 22.3, 30.0, 12.0, 20.0, "serv", "room"),
    ("Снаряжение", "low", 0.0, 7.7, 12.0, 20.0, "serv", "room"),
    ("Кладовая", "low", 26.0, 33.0, 1.4, 7.0, "serv", "room"),
    ("Узел связи", "low", 41.0, 47.0, 1.8, 6.4, "work", "room"),
    ("Аппаратная узла", "low", 47.3, 59.5, 1.8, 6.4, "work", "room"),
]
# сквозные пустоты (оба уровня): шахта восточной лестницы, клетка общей лестницы
VOIDS = [
    ("Шахта восточной лестницы", 52.0, 59.5, -1.5, 1.5),
    ("Общая лестница", -4.4, 3.5, -9.6, -7.4),
]
# объёмы без помещений (только подпись на плане)
MASSES = [("Агрегаты и резервуары", "low", 21.3, 51.7, -6.3, -1.4)]
# тоннель к поверхности (BP1-A, предложено)
TUNNEL = ("Тоннель к порталу (BP1)", "up", -70.0, -54.3, -1.5, 1.5)

# параметры раскладки (v1 — по E08 как есть; v2 — компактная, предложение CP-B)
SX = 52.0            # западный край шахты восточной лестницы
GX = -4.4            # верх общей лестницы (марш идёт на восток, проекция 6,9 м)
TUNNEL_KIND = "corrx"
MASS_EXT = {"up": ((-72.0, 62.0), (-13.0, 9.0)), "low": ((-10.0, 62.0), (-12.0, 22.5))}
PLAN_VIEW = {"up": (-5.0, -2.0, 136.0), "low": (26.0, 5.5, 110.0)}
AXO_VIEW = {"up": ((-5.0, -2.0, 4.0), 118.0), "low": ((26.0, 5.0, 0.0), 82.0)}

# двери: уровень, x, y, ось проёма ('x' — дверь в стене, параллельной оси x), ширина, зона рамы
DOORS = [
    ("up", -48.15, 0.0, "y", 1.2, "serv"),          # шлюз — коридор жилого блока
    ("up", -54.15, 0.0, "y", 1.6, "serv"),          # дверь объекта (гермодверь)
    ("up", -26.6, 1.15, "x", 0.9, "live"), ("up", -31.0, 1.15, "x", 0.9, "live"), ("up", -35.4, 1.15, "x", 0.9, "live"),
    ("up", -26.6, -1.15, "x", 0.9, "live"), ("up", -31.0, -1.15, "x", 0.9, "live"), ("up", -35.4, -1.15, "x", 0.9, "live"),
    ("up", -39.75, 1.15, "x", 0.9, "live"), ("up", -39.75, -1.15, "x", 0.9, "live"),
    ("up", -44.0, 1.15, "x", 0.9, "live"), ("up", -44.0, -1.15, "x", 0.9, "open"),
    ("up", -24.0, 0.0, "y", 2.0, "live"),           # жилой блок — общая зона (широкий проход)
    ("up", -6.0, -4.0, "y", 2.0, "corr"),           # общая зона — верхний коридор
    ("up", -6.0, -8.5, "y", 1.6, "stair"),          # общая зона — общая лестница
    ("up", -1.0, -2.85, "x", 1.0, "work"),          # медкабинет
    ("up", 3.3, -2.85, "x", 1.0, "work"),           # кабинет координатора
    ("up", 7.75, -5.15, "x", 1.0, "work"),          # склад мед.
    ("up", 12.4, -5.15, "x", 1.0, "open"), ("up", 17.65, -5.15, "x", 1.0, "open"), ("up", 24.15, -5.15, "x", 1.0, "open"),
    ("up", 40.5, -4.0, "y", 2.0, "corr"),           # противопожарная дверь на повороте
    ("up", 45.8, -1.85, "x", 1.0, "work"),          # кабинет руководителя
    ("up", 45.8, 1.85, "x", 1.0, "work"),           # комната анкет
    ("up", 50.15, 1.5, "x", 0.9, "serv"),           # хоз. помещение
    ("up", 51.85, 0.0, "y", 1.0, "stair"),          # коридор — верхняя площадка (BP9)
    ("low", 0.2, 0.0, "y", 1.6, "serv"),            # противопожарная дверь нижнего коридора
    ("low", 14.0, -8.0, "y", 1.6, "serv"),          # противопожарная дверь галереи
    ("low", 52.15, -8.0, "y", 1.0, "work"),         # радиопост
    ("low", -1.75, -3.8, "y", 1.4, "serv"),         # холодный склад
    ("low", 16.0, -1.2, "x", 1.2, "serv"),          # техническая
    ("low", 14.1, 1.0, "x", 1.4, "serv"),           # проход к кухне
    ("low", 14.1, 12.0, "x", 1.2, "live"),          # кухня
    ("low", 7.85, 16.0, "y", 1.2, "serv"),          # снаряжение (из кухни)
    ("low", 22.15, 16.0, "y", 1.2, "serv"),         # склад (из кухни)
    ("low", 29.5, 1.2, "x", 1.0, "serv"),           # кладовая
    ("low", 44.0, 1.4, "x", 1.0, "work"),           # узел связи (8 м до подножия)
    ("low", 47.15, 4.0, "y", 1.0, "work"),          # узел — аппаратная
]
DOOR_H = 2.1

# ---------- утилиты ----------
COL = {}
def coll(name):
    if name not in COL:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); COL[name] = c
    return COL[name]

def box(name, x0, x1, y0, y1, z0, z1, color=CONCRETE, col="misc"):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    ob.scale = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    ob.color = color
    coll(col).objects.link(ob)
    return ob

def vault(name, x0, x1, y0, y1, z0, axis, col, wall_h=WALL_H, crown=H, segs=48):  # 48: гладкая дуга (автор 06.12: «вижу всю геометрию»)
    """Вырез коридора со сводом: прямоугольник до wall_h, дальше полуэллипс до crown. axis — вдоль чего коридор."""
    w = (y1 - y0) if axis == "x" else (x1 - x0)
    L0, L1 = (x0, x1) if axis == "x" else (y0, y1)
    c = (y0 + y1) / 2 if axis == "x" else (x0 + x1) / 2
    prof = [(-w / 2, -0.05), (w / 2, -0.05)]
    for i in range(segs + 1):
        a = i / segs * math.pi
        prof.append((math.cos(a) * w / 2, wall_h + math.sin(a) * (crown - wall_h)))
    prof = [prof[0], prof[1]] + prof[2:]
    bm = bmesh.new()
    def P(u, v, t):
        return (t, c + u, z0 + v) if axis == "x" else (c + u, t, z0 + v)
    ring0 = [bm.verts.new(P(u, v, L0)) for u, v in prof]
    ring1 = [bm.verts.new(P(u, v, L1)) for u, v in prof]
    n = len(prof)
    bm.faces.new(ring0[::-1]); bm.faces.new(ring1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); coll(col).objects.link(ob)
    return ob

def ribs(name, x0, x1, y0, y1, z0, axis, step=1.8, depth=0.12, thick=0.18):
    """Рёбра свода: тонкие арки внутри коридора через step метров."""
    w = (y1 - y0) if axis == "x" else (x1 - x0)
    L0, L1 = (x0, x1) if axis == "x" else (y0, y1)
    c = (y0 + y1) / 2 if axis == "x" else (x0 + x1) / 2
    t = L0 + step / 2
    bm = bmesh.new()
    segs = 48
    while t < L1 - 0.3:
        rx, ry = (t, c) if axis == "x" else (c, t)
        if any(vx0 - 0.3 <= rx <= vx1 + 0.3 and vy0 - 1.2 <= ry <= vy1 + 1.2 for _, vx0, vx1, vy0, vy1 in VOIDS):
            t += step; continue
        # не ставить пилястру ребра в проём боковой двери
        lvl = "up" if z0 > 2 else "low"
        side = [(dx if axis == "x" else dy, dw) for dl, dx, dy, dax, dw, _ in DOORS if dl == lvl and dax == axis and
                ((axis == "x" and x0 - 0.5 <= dx <= x1 + 0.5 and min(abs(dy - y0), abs(dy - y1)) < 0.35) or
                 (axis == "y" and y0 - 0.5 <= dy <= y1 + 0.5 and min(abs(dx - x0), abs(dx - x1)) < 0.9))]
        if any(abs(t - pos) < dw / 2 + 0.25 for pos, dw in side):
            t += step; continue
        # не ставить ребро там, где стены коридора нет (ниша или открытый стык сбоку): пилястра стояла бы посреди прохода
        if any(sl == lvl and (
                (axis == "x" and (abs(sy0 - y1) < 0.05 or abs(sy1 - y0) < 0.05) and sx0 - 0.3 <= t <= sx1 + 0.3) or
                (axis == "y" and (abs(sx0 - x1) < 0.05 or abs(sx1 - x0) < 0.05) and sy0 - 0.3 <= t <= sy1 + 0.3))
               for _n, sl, sx0, sx1, sy0, sy1, *_r in SPACES if not (sx0 == x0 and sx1 == x1 and sy0 == y0 and sy1 == y1)):
            t += step; continue
        outer, inner = [], []
        for i in range(segs + 1):
            a = i / segs * math.pi
            outer.append((math.cos(a) * w / 2, WALL_H + math.sin(a) * (H - WALL_H)))
            inner.append((math.cos(a) * (w / 2 - depth), WALL_H + math.sin(a) * (H - WALL_H - depth)))
        # пилястры до пола
        outer = [(w / 2, 0.0)] + outer + [(-w / 2, 0.0)]
        inner = [(w / 2 - depth, 0.0)] + inner + [(-w / 2 + depth, 0.0)]
        def P(u, v, tt):
            return (tt, c + u, z0 + v) if axis == "x" else (c + u, tt, z0 + v)
        for tt0, tt1 in [(t - thick / 2, t + thick / 2)]:
            vo0 = [bm.verts.new(P(u, v, tt0)) for u, v in outer]
            vi0 = [bm.verts.new(P(u, v, tt0)) for u, v in inner]
            vo1 = [bm.verts.new(P(u, v, tt1)) for u, v in outer]
            vi1 = [bm.verts.new(P(u, v, tt1)) for u, v in inner]
            m = len(outer)
            for i in range(m - 1):
                bm.faces.new((vo0[i], vo0[i + 1], vi0[i + 1], vi0[i]))
                bm.faces.new((vo1[i], vi1[i], vi1[i + 1], vo1[i + 1]))
                bm.faces.new((vi0[i], vi0[i + 1], vi1[i + 1], vi1[i]))
        t += step
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.color = hexc("#8c867b"); coll("fly_extra").objects.link(ob)
    return ob

def cyl(name, p0, p1, r, color, col):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r, depth=d.length)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = (p0 + p1) / 2
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    ob.color = color; coll(col).objects.link(ob)
    return ob

def boolean_carve(target, cutters_col):
    mod = target.modifiers.new("carve", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.operand_type = "COLLECTION"
    mod.collection = cutters_col
    for s in ("MANIFOLD", "EXACT"):
        try:
            mod.solver = s; break
        except Exception:
            pass
    return mod

def apply_mod(ob):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True)
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)

# ---------- сборка ----------
def build(mode):
    """mode 'plan' — без потолка, прямые вырезы; 'fly' — свод в коридорах и потолок."""
    cut = coll(f"cut_{mode}")
    for name, lvl, x0, x1, y0, y1, zone, kind in SPACES + [TUNNEL + ("out", TUNNEL_KIND)]:
        z0 = LVL[lvl]
        if mode == "plan" or kind == "room":
            ztop = z0 + (H if mode == "fly" else H + 0.5)
            box(f"c_{name}", x0, x1, y0, y1, z0, ztop, col=cut.name)
        else:
            vault(f"c_{name}", x0, x1, y0, y1, z0, "x" if kind == "corrx" else "y", cut.name)
    for name, x0, x1, y0, y1 in VOIDS:
        box(f"c_{name}", x0, x1, y0, y1, 0.0, (4.0 + H) if mode == "fly" else 20, col=cut.name)
    for lvl, x, y, ax, w, zone in DOORS:
        z0 = LVL[lvl]
        if ax == "x":
            box(f"d_{lvl}{x}{y}", x - w / 2, x + w / 2, y - 0.6, y + 0.6, z0, z0 + DOOR_H, col=cut.name)
        else:
            box(f"d_{lvl}{x}{y}", x - 0.6, x + 0.6, y - w / 2, y + w / 2, z0, z0 + DOOR_H, col=cut.name)
    # окно поста в стене шахты (07, L906)
    box("w_окно поста", SX + 6.35, SX + 7.15, -1.95, -1.35, 1.1, 1.65, col=cut.name)
    cut.hide_render = True
    masses = []
    for lvl, z0 in LVL.items():
        top = z0 + (4.0 if mode == "fly" else H)
        xs, ys = MASS_EXT[lvl]
        m = box(f"mass_{lvl}_{mode}", xs[0], xs[1], ys[0], ys[1], z0 - (0.0 if lvl == "up" else 0.6), top,
                color=(hexc("#5f5a52") if mode == "plan" else CONCRETE), col=f"mass_{mode}")
        boolean_carve(m, cut)
        masses.append(m)
    return masses

def build_floors_and_frames():
    col = "floors"
    for name, lvl, x0, x1, y0, y1, zone, kind in SPACES + [TUNNEL + ("out", TUNNEL_KIND)]:
        z0 = LVL[lvl]
        box(f"f_{name}", x0, x1, y0, y1, z0 + 0.0, z0 + 0.02, color=ZONE[zone], col=col)
    # рамы дверей цветом зоны
    for lvl, x, y, ax, w, zone in DOORS:
        z0 = LVL[lvl]; c = ZONE[zone]
        fr = f"fr_{lvl}_{x}_{y}"
        if ax == "x":
            box(fr, x - w / 2 - 0.08, x - w / 2, y - 0.25, y + 0.25, z0, z0 + DOOR_H, color=c, col="frames")
            box(fr, x + w / 2, x + w / 2 + 0.08, y - 0.25, y + 0.25, z0, z0 + DOOR_H, color=c, col="frames")
            box(fr, x - w / 2 - 0.08, x + w / 2 + 0.08, y - 0.25, y + 0.25, z0 + DOOR_H, z0 + DOOR_H + 0.08, color=c, col="frames")
        else:
            box(fr, x - 0.25, x + 0.25, y - w / 2 - 0.08, y - w / 2, z0, z0 + DOOR_H, color=c, col="frames")
            box(fr, x - 0.25, x + 0.25, y + w / 2, y + w / 2 + 0.08, z0, z0 + DOOR_H, color=c, col="frames")
            box(fr, x - 0.25, x + 0.25, y - w / 2 - 0.08, y + w / 2 + 0.08, z0 + DOOR_H, z0 + DOOR_H + 0.08, color=c, col="frames")

def holes_mesh(name, x0, x1, z0, z1, y, pitch, size, color, col, margin=0.03):
    """Сетка мелких квадратных отверстий на плоскости y (перфолист): одна сетка, не сотни объектов."""
    bm = bmesh.new()
    nx = int((x1 - x0 - 2 * margin) / pitch); nz = int((z1 - z0 - 2 * margin) / pitch)
    ox = x0 + (x1 - x0 - (nx - 1) * pitch) / 2; oz = z0 + (z1 - z0 - (nz - 1) * pitch) / 2
    h = size / 2
    for i in range(nx):
        for k in range(nz):
            cx, cz = ox + i * pitch, oz + k * pitch
            bm.faces.new([bm.verts.new(v) for v in ((cx - h, y, cz - h), (cx + h, y, cz - h), (cx + h, y, cz + h), (cx - h, y, cz + h))])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.color = color; coll(col).objects.link(ob)
    return ob

def window_w1(x0, x1, z0, z1, yf, col, w=0.06, d=0.04):
    """W1: лист с частой перфорацией в раме; рама — олива (лестница — служебная зона, арт-библия)."""
    fr = hexc("#5f5f40")
    box("окно поста: рама Л", x0 - w, x0, yf, yf + d, z0 - w, z1 + w, color=fr, col=col)
    box("окно поста: рама П", x1, x1 + w, yf, yf + d, z0 - w, z1 + w, color=fr, col=col)
    box("окно поста: рама В", x0 - w, x1 + w, yf, yf + d, z1, z1 + w, color=fr, col=col)
    box("окно поста: рама Н", x0 - w, x1 + w, yf, yf + d, z0 - w, z0, color=fr, col=col)
    box("окно поста: перфолист", x0, x1, yf + 0.006, yf + 0.01, z0, z1, color=hexc("#7a7d7c"), col=col)
    holes_mesh("окно поста: отверстия", x0, x1, z0, z1, yf + 0.012, 0.022, 0.011, hexc("#1d1e1f"), col)

def lamp_cage(name, p, axis, col, r=0.09, L=0.2):
    """Плафон в решётке (DL-B): колпак-цилиндр + 4 прута + основание. axis — куда смотрит от стены/потолка."""
    p, a = Vector(p), Vector(axis).normalized()
    base, tip = p, p + a * L
    cyl(f"{name}: основание", base, base + a * 0.03, r + 0.025, hexc("#5f5f40"), col)
    cyl(f"{name}: стекло", base + a * 0.03, tip - a * 0.01, r * 0.8, hexc("#f0d9a8"), col)
    side = a.orthogonal().normalized(); side2 = a.cross(side).normalized()
    for k, v in enumerate((side, -side, side2, -side2)):
        cyl(f"{name}: прут{k}", base + a * 0.03 + v * r, tip + v * r, 0.006, hexc("#3b3b2c"), col)
    cyl(f"{name}: кольцо", tip, tip + a * 0.012, r + 0.006, hexc("#3b3b2c"), col)

def red_lamp(name, p, axis, col):
    """Красная аварийная лампа (ART-20): короткий колпак красного стекла на основании."""
    p, a = Vector(p), Vector(axis).normalized()
    cyl(f"{name}: основание", p, p + a * 0.03, 0.07, hexc("#3a3a3a"), col)
    cyl(f"{name}: колпак", p + a * 0.03, p + a * 0.13, 0.055, hexc("#b3261e"), col)

def exit_sign(name, x0, x1, y0, y1, z0, z1, col):
    """Указатель «ВЫХОД» (ART-24): короб и красное поле; текст и стрелка накладываются потом."""
    box(f"{name}: короб", x0, x1, y0, y1, z0, z1, color=hexc("#d8d4c8"), col=col)
    dx, dy = (x1 - x0), (y1 - y0)
    if dx < dy:   # табличка в плоскости yz: красное поле с обеих сторон
        box(f"{name}: поле", x0 - 0.004, x1 + 0.004, y0 + 0.02, y1 - 0.02, z0 + 0.02, z1 - 0.02, color=hexc("#d52b1e"), col=col)
    else:
        box(f"{name}: поле", x0 + 0.02, x1 - 0.02, y0 - 0.004, y1 + 0.004, z0 + 0.02, z1 - 0.02, color=hexc("#d52b1e"), col=col)

def siren(name, p, axis, col):
    """Сирена: коробка с раструбом. Только общая зона и узел переходов (решение автора 06.12), не лестница."""
    p, a = Vector(p), Vector(axis).normalized()
    side = a.orthogonal().normalized(); up = Vector((0, 0, 1))
    c = p + a * 0.08
    box(f"{name}: корпус", c.x - 0.12, c.x + 0.12, c.y - 0.12, c.y + 0.12, c.z - 0.1, c.z + 0.1, color=hexc("#6e6a60"), col=col)
    me = bpy.data.meshes.new(f"{name}: раструб"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=16, radius1=0.05, radius2=0.14, depth=0.22)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f"{name}: раструб", me); ob.location = p + a * 0.31
    ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(a)
    ob.color = hexc("#55524a"); coll(col).objects.link(ob)

def speaker(name, p, axis, col):
    """Динамик громкой связи (08 п. 4.1): светлый короб с тёмной сеткой."""
    p, a = Vector(p), Vector(axis).normalized()
    cyl(f"{name}: короб", p, p + a * 0.1, 0.13, hexc("#d8d4c8"), col)
    cyl(f"{name}: сетка", p + a * 0.1, p + a * 0.105, 0.1, hexc("#3a3a3a"), col)

def build_fixtures_v21():
    """Светильники, тревога, указатели, сирены, динамики, счётчик дней (DL-B, решение автора 06.12; план —
    design/places/BLENDER_VS_GENERATION.md). Свет в Workbench не горит: это места и силуэты для кадров и генерации."""
    F = "fixtures"; UP, DN = (0, 0, -1), (0, 0, 1)
    top = U + H - 0.12                                  # под гребнем свода
    # восточная лестница: белый свет в решётчатых плафонах на северной стене шахты (y = 1.5), красные «выход»
    lamp_cage("плафон шахты над площадкой", (SX + 0.75, 1.5, U + 2.55), (0, -1, 0), F)
    lamp_cage("плафон шахты над маршем", (SX + 5.0, 1.5, U + 1.0), (0, -1, 0), F)
    lamp_cage("плафон шахты внизу", (SX + 5.2, 1.5, 2.45), (0, -1, 0), F)
    exit_sign("выход над дверью площадки", SX, SX + 0.05, -0.32, 0.32, U + 2.2, U + 2.42, F)
    exit_sign("выход у подножия", SX + 7.45, SX + 7.5, -1.2, -0.56, 2.0, 2.22, F)   # восточная стена у низа марша: путь эвакуации — вверх по лестнице
    # служебный коридор: плафоны по гребню, красные лампы на южной стене, «выход» у поворота, динамик
    for k, x in enumerate((17.0, 20.5, 24.2)):
        lamp_cage(f"плафон служебного коридора {k}", (x, 0.0, top), UP, F)
    for k, x in enumerate((18.0, 23.3)):
        red_lamp(f"аварийная лампа служебного коридора {k}", (x, -1.0, U + 2.15), (0, 1, 0), F)
    exit_sign("выход у поворота", 16.0, 16.64, 0.95, 1.0, U + 2.05, U + 2.27, F)
    speaker("динамик служебного коридора", (23.6, 1.0, U + 2.15), (0, -1, 0), F)
    # поворот и верхний коридор
    lamp_cage("плафон поворота", (15.0, -1.5, top), UP, F)
    for k, x in enumerate((-6.0, -1.0, 4.0, 9.0, 13.0)):
        lamp_cage(f"плафон верхнего коридора {k}", (x, -3.0, top), UP, F)
    for k, x in enumerate((-3.5, 6.5, 11.5)):
        red_lamp(f"аварийная лампа верхнего коридора {k}", (x, -2.0, U + 2.15), (0, -1, 0), F)
    speaker("динамик верхнего коридора", (1.5, -2.0, U + 2.15), (0, -1, 0), F)
    # нижний коридор (служебный): плафоны и красные лампы
    for k, x in enumerate((7.0, 12.5, 18.0, 23.5)):
        lamp_cage(f"плафон нижнего коридора {k}", (x, 0.0, H - 0.12), UP, F)
    for k, x in enumerate((10.0, 21.0)):
        red_lamp(f"аварийная лампа нижнего коридора {k}", (x, 1.0, 2.15), (0, -1, 0), F)
    # общая зона: сирена, динамик, счётчик дней (цифры — потом)
    siren("сирена общей зоны", (-11.0, 0.0, U + 2.6), (0, -1, 0), F)
    speaker("динамик общей зоны", (-15.0, 0.0, U + 2.5), (0, -1, 0), F)
    box("счётчик дней: корпус", -13.6, -12.2, -0.06, 0.0, U + 1.85, U + 2.4, color=hexc("#2a2a28"), col=F)
    box("счётчик дней: табло", -13.5, -12.3, -0.07, -0.06, U + 1.93, U + 2.32, color=hexc("#4a1512"), col=F)
    # узел переходов (низ): сирена на западной стене
    siren("сирена узла переходов", (1.8, -6.5, 2.5), (1, 0, 0), F)
    # комната анкет: настольная лампа (латунь) и лотки на столе (рисунки Леи 1–3)
    # лампа ближе к Лее (автор 06.12: «нравится, что лампа торчит, можно чуть ближе»); детали работы на столе — позже
    cyl("лампа анкет: основание", (21.0, 5.2, U + 0.77), (21.0, 5.2, U + 0.79), 0.07, hexc("#b08d57"), F)
    cyl("лампа анкет: стойка", (21.0, 5.2, U + 0.79), (21.0, 5.2, U + 1.15), 0.01, hexc("#b08d57"), F)
    cyl("лампа анкет: абажур", (21.0, 5.1, U + 1.1), (21.0, 5.0, U + 1.02), 0.09, hexc("#2e5a4a"), F)
    for k in range(3):
        box(f"лоток анкет {k}", 19.75, 20.1, 4.7, 5.15, U + 0.77 + k * 0.07, U + 0.82 + k * 0.07, color=hexc("#3e2c1e"), col=F)

def build_shaft_details(variant=None):
    """Детали стен шахты восточной лестницы и служебного коридора (автор 06.12 по пробе GEN78: «много пустых стен»;
    по GEN79: «переборщил в 2 раза» — вентрешётка, кабельная лестница-стояк и лоток над лестницей убраны, щиток
    меньше и правее; трубы северной стены, выключатель и коробка внизу — оставить; трубы и лоток коридора — убрать). Правило автора: мало деталей, лучше дизайнерские (как полоса VAULTLINE), чем технический хлам.
    Отделка — по ART-12 (служебные зоны отремонтированы) и арт-библии: оливковая панель по низу стен шахты, в
    коридоре — фирменная полоса VAULTLINE (три линии) и панель. Варианты стен шахты (ARGS «detB» или variant="B"):
      DT-A (выбор автора) — две трубы вдоль северной стены, небольшой щиток у угла, коробка внизу с трубкой;
      DT-B — без труб и щитка: полоса VAULTLINE из коридора продолжается по стенам шахты на той же высоте.
    Ничего красного и ничего у угла с плитой (P-1); надписей нет; не улики — в деле не упоминаются."""
    F = "fixtures"
    variant = variant or ("B" if "detB" in ARGS else "A")
    GALV, PIPE, BOXC, DARKG = hexc("#9a9c98"), hexc("#b9b4a6"), hexc("#7d7f78"), hexc("#3a3b38")
    OLV, OLVL = hexc("#5f5f40"), hexc("#7a7c55")
    T = 0.012                                                            # толщина краски-панели
    PH = 1.38                                                            # LV-15 (автор 08.12): раздел стен везде 1,55 м — панель до 1,38
    STRIPES = (U + 1.40, U + 1.46, U + 1.52)                             # и три линии по её верху (верх линий 1,555)
    # служебный коридор: панель по низу, фирменная полоса из трёх линий, лоток и трубы под сводом
    NICH = [(x0, x1, y0, y1) for n, lv, x0, x1, y0, y1, *_ in SPACES if n.startswith("ниша") and lv == "up" and 15.5 < x0 < SX]
    def door_cuts(yline):
        return sorted((dx - dw / 2 - 0.08, dx + dw / 2 + 0.08) for dl, dx, dy, dax, dw, _ in DOORS
                      if dl == "up" and dax == "x" and 15.5 < dx < SX and abs(dy - yline) < 0.3)
    def runs(cuts, x, xend):
        """Куски стены между вырезами (двери и ниши: панель и полоса не висят в воздухе поперёк ниши)."""
        out = []
        for c0, c1 in sorted(cuts):
            if c0 > x: out.append((x, c0))
            x = max(x, c1)
        return out + ([(x, xend)] if x < xend else [])
    def panel(name, x0, x1, y0, y1, nrm):
        """Панель до PH и три линии полосы над ней; nrm — сдвиг линий от стены в комнату (x или y)."""
        box(f"панель коридора {name}", x0, x1, y0, y1, U, U + PH, color=OLV, col=F)
        dx, dy = nrm
        for k, z in enumerate(STRIPES):
            box(f"полоса VAULTLINE коридора {name}.{k}", x0 + dx, x1 + dx, y0 + dy, y1 + dy, z, z + 0.035, color=OLVL, col=F)
    for side, sign in (("с", 1), ("ю", -1)):
        yw = 1.0 * sign
        nich = [(a, b, c, d) for a, b, c, d in NICH if (c + d) * sign > 0]
        cuts = door_cuts(yw) + [(a, b) for a, b, *_ in nich]
        y0, y1 = (yw - T, yw) if sign > 0 else (yw, yw + T)
        for n, (x0, x1) in enumerate(runs(cuts, 15.6, SX - 0.3)):
            panel(f"{side}{n}", x0, x1, y0, y1, (0, -0.002 * sign))
        for m, (a, b, c, d) in enumerate(nich):       # ниша: задняя стена (с вырезом двери) и два торца
            yb = d if sign > 0 else c
            by0, by1 = (yb - T, yb) if sign > 0 else (yb, yb + T)
            for n, (x0, x1) in enumerate(runs(door_cuts(yb), a, b)):
                panel(f"ниша {side}{m}.{n}", x0, x1, by0, by1, (0, -0.002 * sign))
            for e, xe in enumerate((a, b)):
                xx0, xx1 = (xe, xe + T) if e == 0 else (xe - T, xe)
                panel(f"ниша {side}{m} торец {e}", xx0, xx1, min(c, d), max(c, d), (0.002 if e == 0 else -0.002, 0))
    # трубы и лоток коридора убраны (автор 06.12: «коридор продумать отдельно»)
    # шахта: оливковая панель по низу западной стены (по обе стороны двери) и северной стены над площадкой
    WALLS = (("запад слева от двери", (SX, SX + T, -1.5, -0.5)), ("запад справа от двери", (SX, SX + T, 0.5, 1.5)),
             ("север над площадкой", (SX, SX + 1.5, 1.5 - T, 1.5)))
    for name, (x0, x1, y0, y1) in WALLS:
        box(f"панель шахты: {name}", x0, x1, y0, y1, U, U + PH, color=OLV, col=F)
    if variant == "A":   # DT-A: трубы вдоль северной стены шахты (из стены в стену; высоты — по принятой картинке GEN85-1)
        for k, (z, r) in enumerate(((U + 0.5, 0.04), (U + 0.36, 0.035))):
            cyl(f"труба северной стены шахты {k}", (SX, 1.44, z), (SX + 7.5, 1.44, z), r, PIPE, F)
            for x in (SX + 0.35, SX + 1.6, SX + 3.1, SX + 4.6, SX + 6.1):   # хомут на шпильке с кронштейном
                cyl(f"хомут трубы {k} {x:.1f}", (x - 0.018, 1.44, z), (x + 0.018, 1.44, z), r + 0.008, GALV, F)
                box(f"шпилька хомута {k} {x:.1f}", x - 0.006, x + 0.006, 1.44 + r, 1.5, z - 0.006, z + 0.006, color=GALV, col=F)
    else:                # DT-B: полоса VAULTLINE продолжается в шахту (север — до конца стены шахты)
        STR = (("запад слева от двери", (SX + T, SX + T + 0.002, -1.5, -0.5)),
               ("запад справа от двери", (SX + T, SX + T + 0.002, 0.68, 1.5 - T)),   # у двери — выключатель
               ("север", (SX, SX + 7.5, 1.5 - T - 0.002, 1.5 - T)))
        for name, (x0, x1, y0, y1) in STR:
            for k, z in enumerate(STRIPES):
                box(f"полоса VAULTLINE шахты {name}.{k}", x0, x1, y0, y1, z, z + 0.035, color=OLVL, col=F)
    if variant == "A":   # маленькая коробка в углу справа от двери (автор: «меньше и прямо в угол»), ~24 × 25 см
        y0, y1, z0, z1 = 1.22, 1.47, U + 0.72, U + 0.97
        box("щиток у двери", SX, SX + 0.085, y0, y1, z0, z1, color=BOXC, col=F)
        box("щиток у двери: крышка", SX + 0.085, SX + 0.092, y0 + 0.01, y1 - 0.01, z0 + 0.01, z1 - 0.01, color=hexc("#8a8c85"), col=F)
        for yy, zz in ((y0 + 0.025, z0 + 0.025), (y1 - 0.025, z0 + 0.025), (y0 + 0.025, z1 - 0.025), (y1 - 0.025, z1 - 0.025)):
            cyl(f"щиток у двери: винт {yy:.2f} {zz:.2f}", (SX + 0.092, yy, zz), (SX + 0.097, yy, zz), 0.006, GALV, F)
        for k, yy in enumerate((y0 + 0.07, y1 - 0.07)):   # два ввода снизу, трубки вниз к трубам (GEN86-1)
            cyl(f"щиток у двери: ввод {k}", (SX + 0.045, yy, z0 - 0.03), (SX + 0.045, yy, z0), 0.016, DARKG, F)
            cyl(f"трубка щитка {k}", (SX + 0.045, yy, U + 0.5), (SX + 0.045, yy, z0 - 0.03), 0.011, BOXC, F)
        # внизу на северной стене, ниже площадки: распаечная коробка с короткой трубкой вверх к трубам (GEN85-1)
        JX, JZ = SX + 1.45, U - 0.62
        box("коробка на стене шахты", JX - 0.08, JX + 0.08, 1.5 - 0.07, 1.5, JZ, JZ + 0.16, color=BOXC, col=F)
        box("коробка на стене шахты: крышка", JX - 0.07, JX + 0.07, 1.5 - 0.075, 1.5 - 0.07, JZ + 0.01, JZ + 0.15, color=hexc("#8a8c85"), col=F)
        cyl("трубка коробки", (JX, 1.465, JZ + 0.16), (JX, 1.465, U + 0.36 - 0.035), 0.011, BOXC, F)
    # выключатель у двери (рамка и клавиша) с трубкой вверх
    box("выключатель у двери", SX, SX + 0.025, 0.54, 0.62, U + 0.74, U + 0.82, color=BOXC, col=F)
    box("выключатель у двери: клавиша", SX + 0.025, SX + 0.032, 0.555, 0.605, U + 0.755, U + 0.805, color=hexc("#9b9d96"), col=F)
    cyl("трубка выключателя", (SX + 0.012, 0.58, U + 0.82), (SX + 0.012, 0.58, U + 3.2), 0.009, BOXC, F)

def _corner():
    """Угол восточной лестницы (SD-B): линия ограждения площадки XL (12 см от края), стойка марша с хомутом XM,
    низ этой стойки ZS, высота хомута ZC (0,7 м от низа), анкер полосы ANK — у края площадки, вне прохода на марш."""
    XL, XM = SX + 1.38, SX + 1.95
    ZS = LVL["up"] - 0.45 * 4.0 / 4.45
    return XL, XM, ZS, ZS + 0.7, (SX + 1.28, -0.3, LVL["up"])

def strap(name, p0, p1, w, t, color, col, up=(0, 0, 1)):
    """Плоская полоса шириной w и толщиной t от p0 до p1, широкой стороной к up."""
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized()
    s = d.cross(Vector(up)).normalized() * (w / 2); n = s.cross(d).normalized() * (t / 2)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new(p + a + b) for p in (p0, p1) for a in (s, -s) for b in (n, -n)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in f])
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.color = color; coll(col).objects.link(ob)
    return ob

def build_east_stair():
    """Площадка 3 x 1,5 (x 52..53.5), проём к востоку, марш вдоль южной стены 42°, подножие (A-281, 22)."""
    col = "stair"
    z_up = LVL["up"]
    XL, XM, ZS, ZC, ANK = _corner()
    # площадка — рифлёный металл
    box("Площадка", SX, SX + 1.5, -1.5, 1.5, z_up - 0.12, z_up, color=METAL, col=col)
    # марш: 20 ступеней, перепад 4 м, проекция 4,45 м -> ~42°
    n, x_top, run, w0, w1 = 20, SX + 1.5, 4.45, -1.5, -0.6
    rise, go = 4.0 / n, run / n
    for i in range(n):
        x0 = x_top + i * go; z = z_up - (i + 1) * rise
        box(f"ступень{i}", x0, x0 + go + 0.03, w0, w1, z, z + 0.04, color=METAL, col=col)
    # косоур
    cyl("косоур", (x_top, -0.6, z_up - 0.15), (x_top + run, -0.6, 0.05), 0.07, METAL, col)
    # ограждение площадки (SD-B, автор 06.12): стойки на 12 см от края — литая плита стоит целиком на полу; поручень и
    # средняя перекладина в литых тройниках. Угловая (i = 2) и пролёт 1,4 м до первой стойки — только в целом виде (до 13.10)
    zr, zm_ = z_up + 1.07, z_up + 0.53
    posts = [(XL, 1.45), (XL, 0.8), (XL, -0.6)]
    for i, (x, y) in enumerate(posts):
        cyl(f"стойка{i}", (x, y, z_up), (x, y, zr), 0.024, RAIL, col if i < 2 else "stair_intact")
        if i < 2:
            box(f"фланец стойки{i}", x - 0.07, x + 0.07, y - 0.07, y + 0.07, z_up, z_up + 0.015, color=CAST, col=col)
    cyl("поручень площадки", (XL, 1.45, zr), (XL, 0.8, zr), 0.024, RAIL, col)
    cyl("перекладина площадки", (XL, 1.45, zm_), (XL, 0.8, zm_), 0.02, RAIL, col)
    for z in (zr, zm_):      # тройники первой промежуточной стойки: после 13.10 пустые (пролёт ушёл)
        box(f"тройник {z - z_up:.2f}", XL - 0.035, XL + 0.035, 0.76, 0.84, z - 0.035, z + 0.035, color=CAST, col=col)
    cyl("поручень площадки у угла", (XL, 0.8, zr), (XL, -0.6, zr), 0.024, RAIL, "stair_intact")
    cyl("перекладина у угла", (XL, 0.8, zm_), (XL, -0.6, zm_), 0.02, RAIL, "stair_intact")
    for z in (zr, zm_):
        box(f"фитинг угла {z - z_up:.2f}", XL - 0.035, XL + 0.035, -0.635, -0.565, z - 0.035, z + 0.035, color=CAST, col="stair_intact")
    # литая плита угловой стойки (фланец с гнездом, 4 анкера; старая трещина от анкера к гнезду — A-173, A-281)
    box("Литая плита угловой стойки", XL - 0.11, XL + 0.11, -0.71, -0.49, z_up, z_up + 0.02, color=CAST, col="stair_intact")
    cyl("гнездо плиты", (XL, -0.6, z_up), (XL, -0.6, z_up + 0.08), 0.042, CAST, "stair_intact")
    for dx in (-0.075, 0.075):
        for dy in (-0.075, 0.075):
            cyl(f"анкер плиты {dx:+.2f}{dy:+.2f}", (XL + dx, -0.6 + dy, z_up + 0.02), (XL + dx, -0.6 + dy, z_up + 0.04), 0.012, DARK,
                "stair_intact")
    strap("старая трещина плиты", (XL - 0.03, -0.71, z_up + 0.021), (XL - 0.005, -0.645, z_up + 0.021), 0.006, 0.001, RUST, "stair_intact")
    # стойка марша у угла (на ней хомут Дэна, A-281); трафарет BP8-B на северной стене шахты
    cyl("стойка марша у угла", (XM, -0.6, ZS), (XM, -0.6, ZS + 1.0), 0.022, RAIL, col)
    box("трафарет восток", SX + 2.6, SX + 3.8, 1.47, 1.5, z_up + 1.25, z_up + 1.5, color=hexc("#6d6a5e"), col=col)
    # стяжка Дэна (день 3): хомут на 0,7 м от низа стойки марша, полоса вдоль ограждения к анкеру у края — не через проход
    box("хомут", XM - 0.035, XM + 0.035, -0.635, -0.565, ZC - 0.025, ZC + 0.025, color=STEEL, col=col)
    box("ушко хомута", XM - 0.08, XM - 0.035, -0.61, -0.59, ZC - 0.02, ZC + 0.02, color=STEEL, col=col)
    cyl("анкер", ANK, (ANK[0], ANK[1], ANK[2] + 0.04), 0.014, STEEL, col)
    strap("полоса стяжки", (XM - 0.08, -0.6, ZC), (ANK[0], ANK[1], ANK[2] + 0.03), 0.04, 0.003, STEEL, "stair_intact")
    # ограждение марша (северный край марша, y = -0.6); у угла своей стойки нет — там угловая
    for i, t in enumerate((0.33, 0.66, 1.0), 1):
        x = x_top + t * run; zb = z_up - t * 4.0
        cyl(f"стойка марша{i}", (x, -0.6, zb), (x, -0.6, zb + 1.0), 0.022, RAIL, col)
    cyl("поручень марша", (XL, -0.6, z_up + 1.0), (x_top, -0.6, z_up + 1.0), 0.022, RAIL, "stair_intact")
    cyl("поручень марша.склон", (x_top, -0.6, z_up + 1.0), (XM, -0.6, ZS + 1.0), 0.022, RAIL, "stair_intact")
    cyl("поручень марша.низ", (XM, -0.6, ZS + 1.0), (x_top + run, -0.6, 1.0), 0.022, RAIL, col)
    # переговорное окно поста: W1 — частый перфолист в оливковой раме, без полочки (окно непроходное; A-223)
    window_w1(SX + 6.35, SX + 7.15, 1.1, 1.65, -1.5, col)
    # лента и плафоны не ставлю: состояние «до 13.10»
    # общая лестница: один марш ~8 м по уклону (07), с верхнего уровня (x -4.4) на нижний (x 2.5), ширина 1,4
    n, run = 24, 6.9
    for i in range(n):
        x0 = GX + i * run / n; z = 4.0 - (i + 1) * 4.0 / n
        box(f"ступень общей{i}", x0, x0 + run / n + 0.03, -9.4, -8.0, z, z + 0.05, color=hexc("#8a8a6a"), col=col)
    cyl("поручень общей", (GX, -8.0, 4.0 + 1.0), (GX + 6.9, -8.0, 1.0), 0.025, RAIL, col)
    # угловая стойка общей лестницы на новой плите (24 кадр 2, L922): за ней — бетонная стена с трафаретом, проёма нет
    cyl("угловая стойка общей", (GX, -8.0, 4.0), (GX, -8.0, 5.07), 0.025, hexc("#b9b8b0"), col)
    box("новая плита общей", GX - 0.12, GX + 0.12, -8.12, -7.88, 4.0, 4.03, color=hexc("#c9c8c0"), col=col)
    box("трафарет запад", GX + 0.2, GX + 1.4, -7.93, -7.9, 4.0 + 1.25, 4.0 + 1.5, color=hexc("#6d6a5e"), col=col)

def build_ceilings_fly():
    """Рёбра свода в коридорах (только для облёта). Сняты по умолчанию (автор 06.12: «рамки как колонны» не нужны,
    стена ровная, двери встроенные); вернуть — аргумент ribs."""
    if "ribs" not in ARGS: return
    for name, lvl, x0, x1, y0, y1, zone, kind in SPACES:
        if kind in ("corrx", "corry"):
            ribs(f"рёбра {name}", x0, x1, y0, y1, LVL[lvl], "x" if kind == "corrx" else "y")

# ---------- пути (E08) ----------
ROUTES = {
    # имя: (точки x, y, z(уровень пола), канон м)
    "кабинет -> площадка (E08 ~6)": ([(45.8, 0, 4), (52.7, 0, 4)], 6),
    "комната анкет -> медкабинет (E08 ~45)": ([(45.8, 0, 4), (40.5, 0, 4), (40.5, -4, 4), (-1.0, -4, 4)], 45),
    "радио -> подножие (E08 ~112)": ([(55.5, -6, 0), (52.0, -8, 0), (-0.6, -8, 0), (-0.6, 0, 0), (52.5, 0, 0)], 112),
    "кухня -> подножие (E08 ~50)": ([(14.1, 12, 0), (14.1, 0, 0), (52.5, 0, 0)], 50),
    "кухня -> площадка кольцом (E08 ~114)": ([(14.1, 12, 0), (14.1, 0, 0), (-0.6, 0, 0), (-0.6, -8, 0), (3.5, -8.5, 0), (-4.4, -8.5, 4), (-6.5, -8.5, 4), (-6.5, -4, 4), (40.5, -4, 4), (40.5, 0, 4), (52.7, 0, 4)], 114),
    "техническая -> площадка кольцом (E08 ~104)": ([(16, 0, 0), (-0.6, 0, 0), (-0.6, -8, 0), (3.5, -8.5, 0), (-4.4, -8.5, 4), (-6.5, -8.5, 4), (-6.5, -4, 4), (40.5, -4, 4), (40.5, 0, 4), (52.7, 0, 4)], 104),
    "радио -> площадка кольцом (E08 ~126)": ([(55.5, -6, 0), (52.0, -8, 0), (3.5, -8.5, 0), (-4.4, -8.5, 4), (-6.5, -8.5, 4), (-6.5, -4, 4), (40.5, -4, 4), (40.5, 0, 4), (52.7, 0, 4)], 126),
    "узел связи (дверь) -> подножие (A-282 8)": ([(44.0, 0, 0), (52.0, 0, 0)], 8),
    "общая лестница -> начало верхнего коридора (07 14)": ([(-4.4, -8.5, 4), (-6.5, -8.5, 4), (-6.5, -4, 4), (0.5, -4, 4)], 14),
}
def _sec(t):
    h, m, x = (float(v) for v in t.split(":")); return h * 3600 + m * 60 + x
def _hms(v):
    h = int(v // 3600); m = int(v % 3600 // 60); return f"{h}:{m:02d}:{v % 60:04.1f}"
DESCENT, STRUGGLE, STRIKE = _sec("8:44:46"), _sec("8:44:52"), _sec("8:45:02")
def route_report(speed=3.0):
    ver = os.path.basename(OUT).replace("places_", "")
    lines = [f"Пути по серому плану {ver} и канон (E08, 07). Длина — по осям, марши — по уклону; бег {speed:.0f} м/с (A-237).",
             "«подножие» — низ марша восточной лестницы (тело), а не дверь шахты.", ""]
    checks = []
    for name, val in ROUTES.items():
        pts, canon = val[0], val[1]
        L = sum((Vector(pts[i + 1]) - Vector(pts[i])).length for i in range(len(pts) - 1))
        lines.append(f"{name:58s} план {L:6.1f} м   канон {canon:4d} м   разница {L - canon:+6.1f} ({(L - canon) / canon * 100:+.0f} %)")
        if len(val) > 2:
            checks.append((name, L, val[2]))
    if checks:
        lines += ["", "Проверка алиби временем (времена канона не меняются):", ""]
        for name, L, (kind, t, who) in checks:
            dt = L / speed
            if kind == "from":   # вышел в t, когда был бы на площадке
                arr = _sec(t) + dt
                lines.append(f"{who:10s} {name:58s} {L:5.1f} м = {dt:4.1f} с: из {t} на площадке в {_hms(arr)}; "
                             f"до начала спуска 8:44:46 {DESCENT - arr:+5.1f} с, до возни 8:44:52 {STRUGGLE - arr:+5.1f} с")
            else:                # должен быть у терминала в t: когда надо уйти с площадки
                lv = _sec(t) - dt
                lines.append(f"{who:10s} {name:58s} {L:5.1f} м = {dt:4.1f} с: чтобы успеть к {t}, уйти с площадки до {_hms(lv)}; "
                             f"возня с 8:44:52 ({lv - STRUGGLE:+5.1f} с), удар 8:45:02 ({lv - STRIKE:+5.1f} с)")
        lines.append("(минус = не успевает к сроку, плюс = успевает)")
    txt = "\n".join(lines)
    open(os.path.join(OUT, "route_report.txt"), "w", encoding="utf-8").write(txt)
    print(txt)

# ---------- проверка геометрии ----------
OPEN_JOINS = [{"Общая зона", "Коридор жилого блока"}, {"Общая зона", "Верхний коридор"}]
def _spaces_at(lvl, x, y):
    out = []
    for name, l, x0, x1, y0, y1, zone, kind in SPACES + [TUNNEL + ("out", TUNNEL_KIND)]:
        if l == lvl and x0 - 1e-3 < x < x1 + 1e-3 and y0 - 1e-3 < y < y1 + 1e-3:
            out.append(name)
    for name, x0, x1, y0, y1 in VOIDS:
        if x0 - 1e-3 < x < x1 + 1e-3 and y0 - 1e-3 < y < y1 + 1e-3:
            out.append(name)
    return out

def geom_check():
    """Двери: середина проёма — в стене, по обе стороны — разные помещения. Помещения: стены между ними,
    перекрытия и стыки без стены — списком; помещения внутри массы своего уровня."""
    err, info = [], []
    for lvl, x, y, ax, w, zone in DOORS:
        c = _spaces_at(lvl, x, y)
        a = _spaces_at(lvl, x, y - 0.45) if ax == "x" else _spaces_at(lvl, x - 0.45, y)
        b = _spaces_at(lvl, x, y + 0.45) if ax == "x" else _spaces_at(lvl, x + 0.45, y)
        tag = f"дверь {lvl} ({x}, {y}) {ax} {w} м"
        if c: err.append(f"{tag}: рама стоит не в стене, а внутри {c}")
        if not a or not b: err.append(f"{tag}: с одной стороны нет помещения ({a or 'стена'} | {b or 'стена'})")
        elif set(a) == set(b): err.append(f"{tag}: с обеих сторон одно помещение {a}")
        else: info.append(f"{tag}: {a} | {b}")
        # края проёма не выходят за общую стену
        for e in (-w / 2 + 0.05, w / 2 - 0.05):
            px, py = (x + e, y) if ax == "x" else (x, y + e)
            aa = _spaces_at(lvl, px, py - 0.45) if ax == "x" else _spaces_at(lvl, px - 0.45, py)
            bb = _spaces_at(lvl, px, py + 0.45) if ax == "x" else _spaces_at(lvl, px + 0.45, py)
            if not aa or not bb:
                err.append(f"{tag}: проём шире общей стены (край {e:+.2f} упирается в массу)"); break
    sp = [s for s in SPACES if s[0]]
    for i in range(len(sp)):
        for j in range(i + 1, len(sp)):
            n1, l1, ax0, ax1, ay0, ay1, _, k1 = sp[i]; n2, l2, bx0, bx1, by0, by1, _, k2 = sp[j]
            if l1 != l2: continue
            ox = min(ax1, bx1) - max(ax0, bx0); oy = min(ay1, by1) - max(ay0, by0)
            if ox > 0.01 and oy > 0.01:
                (info if "corr" in k1 + k2 else err).append(f"перекрытие {l1}: «{n1}» и «{n2}» {ox:.2f} × {oy:.2f} м")
            elif (abs(ox) <= 0.15 and oy > 0.3) or (abs(oy) <= 0.15 and ox > 0.3):
                gap = ox if abs(ox) <= 0.15 else oy
                msg = f"стык без стены {l1}: «{n1}» и «{n2}» (зазор {-gap:.2f} м)"
                ok = (k1 != "room" and k2 != "room") or {n1, n2} in OPEN_JOINS or n1.startswith("ниша") or n2.startswith("ниша")
                (info if ok else err).append(msg + (" — открытая арка, задумано" if {n1, n2} in OPEN_JOINS else ""))
    if FURN: err += furn_check()
    for name, l, x0, x1, y0, y1, zone, kind in SPACES:
        (mx0, mx1), (my0, my1) = MASS_EXT[l]
        if x0 < mx0 or x1 > mx1 or y0 < my0 or y1 > my1: err.append(f"«{name}» выходит за массу уровня {l}")
    txt = chr(10).join(["ОШИБКИ:"] + (err or ["нет"]) + ["", "К СВЕДЕНИЮ (стыки коридоров, двери):"] + info)
    open(os.path.join(OUT, "geom_report.txt"), "w", encoding="utf-8").write(txt)
    print(txt)
    return err

# ---------- рендер ----------
def setup_render(w, h, light="STUDIO"):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sh = sc.display.shading
    sh.light = light; sh.color_type = "OBJECT"
    sh.show_cavity = True; sh.cavity_type = "BOTH"
    sh.show_shadows = True; sh.shadow_intensity = 0.45
    sh.show_object_outline = True
    sc.display.light_direction = (0.45, -0.35, 0.82)
    sc.render.film_transparent = False
    sc.world = sc.world or bpy.data.worlds.new("w")
    sc.view_settings.view_transform = "Standard"

def cam(name):
    cd = bpy.data.cameras.new(name); ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob); bpy.context.scene.camera = ob
    return ob

def show(colnames_visible):
    for n, c in COL.items():
        vis = n in colnames_visible or (n == "stair_intact" and "stair" in colnames_visible)
        c.hide_render = not vis

def render_plan():
    setup_render(2600, 1000, light="FLAT")
    c = cam("cam_plan"); c.data.type = "ORTHO"
    meta = {}
    for lvl, (cx, cy, scale) in PLAN_VIEW.items():
        # объекты уровня: массы и полы/рамы по высоте
        show({"mass_plan", "floors", "frames", "stair", "furn"})
        for o in list(COL["mass_plan"].objects) + list(COL["floors"].objects) + list(COL["frames"].objects) + list(COL["stair"].objects) + list(COL.get("furn", bpy.data.collections.new("_e")).objects):
            zc = o.location.z if not o.name.startswith("mass") else (o.location.z - 0.5)
            mine = (zc < 3.9) if lvl == "low" else (zc >= 3.5)
            if o.name.startswith("mass_"):
                mine = (f"mass_{lvl}_" in o.name)
            o.hide_render = not mine
        c.location = (cx, cy, 40.0); c.rotation_euler = (0, 0, 0); c.data.ortho_scale = scale
        bpy.context.scene.render.filepath = os.path.join(OUT, f"plan_{lvl}.png")
        bpy.ops.render.render(write_still=True)
        meta[lvl] = {"cx": cx, "cy": cy, "scale": scale, "w": 2600, "h": 1000}
    for o in bpy.data.objects: o.hide_render = False
    json.dump(meta, open(os.path.join(OUT, "plan_meta.json"), "w"))

def render_axo():
    """Каждый уровень отдельно, вид сверху-с юго-запада под ~55°, чтобы видеть полы комнат."""
    setup_render(2400, 1300)
    sh = bpy.context.scene.display.shading
    sh.shadow_intensity = 0.25; sh.cavity_ridge_factor = 0.6; sh.cavity_valley_factor = 0.6
    for o in COL["mass_plan"].objects: o.color = CONCRETE
    show({"mass_plan", "floors", "frames", "stair", "furn"})
    objs = [o for col in ("mass_plan", "floors", "frames", "stair", "furn") if col in COL for o in COL[col].objects]
    c = cam("cam_axo"); c.data.type = "ORTHO"
    views = AXO_VIEW
    for lvl, (tgt, scale) in views.items():
        for o in objs:
            if o.name.startswith("mass_"):
                mine = f"mass_{lvl}_" in o.name
            else:
                mine = (o.location.z < 3.9) if lvl == "low" else (o.location.z >= 3.5)
            o.hide_render = not mine
        t = Vector(tgt)
        c.location = t + Vector((-30.0, -55.0, 90.0))
        c.rotation_euler = (t - c.location).to_track_quat("-Z", "Y").to_euler()
        c.data.ortho_scale = scale
        bpy.context.scene.render.filepath = os.path.join(OUT, f"axo_{lvl}.png")
        bpy.ops.render.render(write_still=True)
    for o in bpy.data.objects: o.hide_render = False

# облёт: (точка взгляда глаза, куда смотрим, задержка с)
EYE = 1.6
FLY = [
    ((-20.0, -2.0, 4 + EYE), (-6.0, -4.0, 4 + EYE), 0.5, "Общая зона"),
    ((-7.5, -4.0, 4 + EYE), (10.0, -4.0, 4 + EYE), 0.0, "Выход в верхний коридор"),
    ((-1.0, -4.0, 4 + EYE), (-1.0, 0.0, 4 + 1.2), 0.6, "Медкабинет (дверь)"),
    ((3.0, -4.0, 4 + EYE), (40.0, -4.0, 4 + EYE), 0.0, "Верхний коридор, 40 м"),
    ((40.5, -4.3, 4 + EYE), (40.5, 1.5, 4 + EYE), 0.3, "Поворот"),
    ((40.5, 0.0, 4 + EYE), (52.0, 0.0, 4 + EYE), 0.3, "Восточный служебный коридор"),
    ((45.8, 0.7, 4 + EYE), (45.8, -3.0, 4 + 1.3), 0.8, "Дверь кабинета руководителя"),
    ((45.8, -0.7, 4 + EYE), (45.8, 4.0, 4 + 1.2), 0.8, "Комната анкет напротив"),
    ((47.5, 0.0, 4 + EYE), (53.0, 0.0, 4 + 1.0), 0.0, "К площадке"),
    ((52.6, 0.9, 4 + EYE), (56.0, -0.2, 0.2), 1.2, "Площадка: проём и подножие внизу"),
    ((53.0, -1.05, 4 + EYE), (58.0, -1.05, 1.5), 0.3, "Марш вниз"),
    ((57.6, -1.05, 0.3 + EYE), (59.0, -1.6, 1.4), 0.8, "Окно поста у подножия"),
    ((55.5, 0.3, EYE), (44.0, 0.5, 1.2), 0.8, "Подножие: дверь узла в 8 м"),
    ((44.0, 0.0, EYE), (0.0, 0.0, EYE), 0.0, "Нижний коридор"),
    ((-0.6, 0.0, EYE), (-0.6, -8.0, EYE), 0.0, "Узел переходов"),
    ((-0.6, -8.0, EYE), (14.0, -8.0, EYE), 0.0, ""),
    ((3.0, -8.0, EYE), (-4.0, -8.5, 3.6), 0.8, "Общая лестница вверх"),
    ((14.0, -8.0, EYE), (52.0, -8.0, EYE), 0.0, "Западная галерея, 38 м"),
    ((50.5, -8.0, EYE), (53.0, -8.0, 1.2), 1.0, "Дверь радиопоста"),
]
def render_fly(fps=25, speed=3.0, w=1280, h=720):
    setup_render(w, h)
    sc = bpy.context.scene
    show({"mass_fly", "floors", "frames", "stair", "fly_extra", "furn", "fixtures"})
    c = cam("cam_fly"); c.data.type = "PERSP"; c.data.lens = 18; c.data.clip_start = 0.05
    frames, labels, arrive = [], [], []
    for i in range(len(FLY) - 1):
        p0, t0, hold, lab = FLY[i]; p1, t1, _, _ = FLY[i + 1]
        p0, p1, t0, t1 = map(Vector, (p0, p1, t0, t1))
        arrive.append((len(frames) + max(1, int(hold * fps) // 2), lab))
        for k in range(int(hold * fps)):
            frames.append((p0, t0)); labels.append(lab)
        n = max(2, int((p1 - p0).length / speed * fps))
        for k in range(n):
            a = k / n; s = a * a * (3 - 2 * a)
            # взгляд опережает движение: смешиваем текущую и следующую цель
            frames.append((p0.lerp(p1, a), t0.lerp(t1, min(1.0, s * 1.4)))); labels.append(lab if a < 0.5 else FLY[i + 1][3])
    p, t, hold, lab = FLY[-1]
    arrive.append((len(frames) + max(1, int(hold * fps) // 2), lab))
    for k in range(int(hold * fps) + fps):
        frames.append((Vector(p), Vector(t))); labels.append(lab)
    for f, (pos, tgt) in enumerate(frames, start=1):
        c.location = pos
        c.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    sc.frame_start, sc.frame_end = 1, len(frames); sc.render.fps = fps
    json.dump(labels, open(os.path.join(OUT, "fly_labels.json"), "w", encoding="utf-8"), ensure_ascii=False)
    # видео с подписями мест: отдельная сцена-монтаж (сцена облёта + текстовые полосы)
    ed = bpy.data.scenes.new("fly_edit")
    ed.render.resolution_x, ed.render.resolution_y, ed.render.resolution_percentage = w, h, 100
    ed.render.fps = fps; ed.frame_start, ed.frame_end = 1, len(frames)
    seq = ed.sequence_editor_create()
    strips = seq.strips if hasattr(seq, "strips") else seq.sequences
    st = strips.new_scene("fly", sc, 1, 1)
    try:
        st.scene_input = "CAMERA"
    except Exception:
        pass
    st.scene_camera = c
    segs, start = [], 1
    for f in range(2, len(labels) + 2):
        if f > len(labels) or labels[f - 1] != labels[start - 1]:
            if labels[start - 1]: segs.append((start, f, labels[start - 1]))
            start = f
    for k, (f0, f1, lab) in enumerate(segs):
        try:
            tx = strips.new_effect(f"t{k}", "TEXT", 2, f0, length=f1 - f0)
        except TypeError:
            tx = strips.new_effect(f"t{k}", "TEXT", 2, f0, frame_end=f1)
        tx.text = lab; tx.font_size = 40
        for attr, val in (("use_box", True), ("box_color", (0.1, 0.1, 0.1, 0.65)), ("color", (0.96, 0.95, 0.92, 1.0)),
                          ("location", (0.04, 0.08)), ("align_x", "LEFT"), ("anchor_x", "LEFT"), ("align_y", "BOTTOM"),
                          ("anchor_y", "BOTTOM"), ("box_margin", 0.012)):
            try: setattr(tx, attr, val)
            except Exception: pass
    try:
        ed.render.image_settings.media_type = "VIDEO"
    except Exception:
        pass
    ed.render.image_settings.file_format = "FFMPEG"
    ed.render.ffmpeg.format = "MPEG4"; ed.render.ffmpeg.codec = "H264"
    ed.render.ffmpeg.constant_rate_factor = "HIGH"
    ed.render.use_sequencer = True
    ed.view_settings.view_transform = "Standard"
    ed.render.filepath = os.path.join(OUT, "fly_v1.mp4")
    with bpy.context.temp_override(scene=ed):
        bpy.ops.render.render(animation=True, scene=ed.name)
    # кадры для телефона: точка облёта — середина задержки (или момент прибытия)
    try:
        sc.render.image_settings.media_type = "IMAGE"
    except Exception:
        pass
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88
    stills, n = [], 0
    for f, lab in arrive:
        if not lab: continue
        n += 1
        sc.frame_set(min(len(frames), max(1, f)))
        sc.render.filepath = os.path.join(OUT, f"fly_{n:02d}.jpg")
        bpy.ops.render.render(write_still=True, scene=sc.name)
        stills.append((f"fly_{n:02d}.jpg", lab))
    json.dump(stills, open(os.path.join(OUT, "fly_stills.json"), "w", encoding="utf-8"), ensure_ascii=False)


# ---------- v2: компактная раскладка (предложение CP-B, 06.12; не канон) ----------
def apply_v2():
    """Жилой блок повёрнут на север от общей зоны, лестницы ближе; оба уровня под одним пятном ~52 x 30 м.
    Время событий не меняется; меняются метры путей (кольца — с запасом, см. route_report)."""
    global OUT, SPACES, VOIDS, MASSES, TUNNEL, TUNNEL_KIND, DOORS, ROUTES, FLY, SX, GX, MASS_EXT, PLAN_VIEW, AXO_VIEW
    OUT = "E:/Projects/bunker-media/blender/places_v2"; os.makedirs(OUT, exist_ok=True)
    SX, GX = 26.0, -6.0
    SPACES = [
        # верх: общая зона, жилой блок к северу, рабочий коридор к востоку
        ("Общая зона", "up", -18.0, -8.0, -10.0, 0.0, "live", "room"),
        ("Общая лестница (верх)", "up", -7.7, -5.9, -9.6, -7.4, "stair", "room"),
        ("Коридор жилого блока", "up", -14.0, -12.0, 0.0, 15.0, "live", "corry"),
        ("Жилая 1", "up", -18.2, -14.3, 0.3, 3.7, "live", "room"),
        ("Жилая 3", "up", -18.2, -14.3, 4.0, 7.4, "live", "room"),
        ("Жилая 5", "up", -18.2, -14.3, 7.7, 11.1, "live", "room"),
        ("Душевая", "up", -18.2, -14.3, 11.4, 14.8, "live", "room"),
        ("Жилая 2", "up", -11.7, -7.8, 0.3, 3.7, "live", "room"),
        ("Жилая 4", "up", -11.7, -7.8, 4.0, 7.4, "live", "room"),
        ("Жилая 6", "up", -11.7, -7.8, 7.7, 11.1, "live", "room"),
        ("Санузлы", "up", -11.7, -7.8, 11.4, 14.8, "live", "room"),
        ("Шлюз", "up", -15.0, -11.0, 15.3, 19.0, "serv", "room"),
        ("Аварийный выход", "up", -18.2, -15.3, 15.3, 17.6, "serv", "room"),
        ("Медкабинет", "up", -7.5, -2.0, -1.7, 3.0, "work", "room"),
        ("Кабинет координатора", "up", -1.7, 3.0, -1.7, 3.0, "work", "room"),
        ("Верхний коридор", "up", -8.0, 16.0, -4.0, -2.0, "corr", "corrx"),
        ("Склад мед.", "up", -5.0, -1.5, -7.0, -4.3, "work", "room"),
        ("Поворот", "up", 14.0, 16.0, -4.0, 1.0, "corr", "corry"),
        ("Восточный служебный коридор", "up", 15.5, 25.7, -1.0, 1.0, "corr", "corrx"),
        ("ниша С", "up", 19.0, 22.0, 1.0, 1.7, "corr", "room"),     # 3 м вдоль: от поворота видны полотна (22-01, SP1-C)
        ("ниша Ю", "up", 19.0, 22.0, -1.7, -1.0, "corr", "room"),
        ("Кабинет руководителя", "up", 16.3, 24.0, -6.5, -2.0, "work", "room"),
        ("Комната анкет", "up", 18.5, 22.5, 2.0, 6.0, "work", "room"),
        ("Хоз. помещение", "up", 22.8, 25.7, 2.0, 6.0, "serv", "room"),
        # низ
        ("Нижний коридор", "low", 1.9, 26.4, -1.0, 1.0, "serv", "corrx"),
        ("Узел переходов", "low", 1.8, 3.9, -9.4, 1.0, "serv", "corry"),
        ("Западная галерея", "low", 3.8, 26.0, -7.0, -5.0, "serv", "corrx"),
        ("Радиопост", "low", 26.3, 33.5, -7.5, -1.8, "work", "room"),
        ("Холодный склад", "low", -2.5, 1.6, -6.0, -1.5, "serv", "room"),
        ("Техническая", "low", 6.0, 14.0, -4.7, -1.3, "serv", "room"),
        ("Проход к кухне", "low", 9.0, 10.6, 1.0, 6.0, "serv", "corry"),
        ("Кухня", "low", 4.0, 14.0, 6.0, 12.0, "live", "room"),
        ("Склад", "low", 14.3, 20.0, 6.0, 12.0, "serv", "room"),
        ("Снаряжение", "low", -0.5, 3.7, 6.0, 12.0, "serv", "room"),
        ("Кладовая", "low", 11.2, 16.0, 1.4, 5.6, "serv", "room"),
        ("Узел связи", "low", 18.5, 33.5, 1.8, 5.4, "work", "room"),
    ]
    VOIDS = [("Шахта восточной лестницы", SX, SX + 7.5, -1.5, 1.5), ("Общая лестница", GX, GX + 7.9, -9.6, -7.4)]
    MASSES = [("Агрегаты и резервуары", "low", 14.3, 25.7, -4.7, -1.3)]
    TUNNEL = ("Тоннель к порталу (BP1)", "up", -14.0, -12.0, 19.3, 31.0); TUNNEL_KIND = "corry"
    DOORS = [
        ("up", -13.0, 15.15, "x", 1.2, "serv"), ("up", -13.0, 19.15, "x", 1.6, "serv"),   # шлюз, дверь объекта
        ("up", -15.15, 16.45, "y", 0.9, "serv"),                                       # аварийный выход (из шлюза)
        ("up", -14.15, 2.0, "y", 0.9, "live"), ("up", -14.15, 5.7, "y", 0.9, "live"), ("up", -14.15, 9.4, "y", 0.9, "live"),
        ("up", -14.15, 13.1, "y", 0.9, "live"), ("up", -11.85, 2.0, "y", 0.9, "live"), ("up", -11.85, 5.7, "y", 0.9, "live"),
        ("up", -11.85, 9.4, "y", 0.9, "live"), ("up", -11.85, 13.1, "y", 0.9, "live"),
        ("up", -13.0, 0.0, "x", 2.0, "live"),            # общая зона — жилой блок
        ("up", -8.0, -3.0, "y", 2.0, "corr"),            # общая зона — верхний коридор
        ("up", -7.85, -8.5, "y", 1.4, "stair"),          # общая зона — общая лестница
        ("up", -4.75, -1.85, "x", 1.0, "work"), ("up", 0.65, -1.85, "x", 1.0, "work"), ("up", -3.25, -4.15, "x", 1.0, "work"),
        ("up", 15.0, -2.0, "x", 2.0, "corr"),            # противопожарная дверь на повороте
        ("up", 20.5, -1.85, "x", 1.0, "work"), ("up", 20.5, 1.85, "x", 1.0, "work"), ("up", 24.25, 1.5, "x", 0.9, "serv"),
        ("up", 25.85, 0.0, "y", 1.0, "stair"),           # коридор — площадка (BP9-A)
        ("low", 2.9, -5.0, "x", 1.6, "serv"),            # узел переходов — галерея (противопожарная)
        ("low", 3.9, 0.0, "y", 1.6, "serv"),             # узел переходов — нижний коридор
        ("low", 26.15, -6.0, "y", 1.0, "work"),          # радиопост
        ("low", 1.75, -3.5, "y", 1.2, "serv"),           # холодный склад
        ("low", 10.0, -1.15, "x", 1.2, "serv"),          # техническая
        ("low", 9.8, 1.0, "x", 1.4, "serv"), ("low", 9.8, 6.0, "x", 1.2, "live"),
        ("low", 3.85, 9.0, "y", 1.2, "serv"), ("low", 14.15, 9.0, "y", 1.2, "serv"),
        ("low", 13.6, 1.2, "x", 1.0, "serv"),            # кладовая
        ("low", 19.0, 1.4, "x", 1.0, "work"),            # узел связи (8 м до подножия)
    ]
    ROUTES = {
        "кабинет -> площадка (E08 ~6)": ([(20.5, 0, 4), (26.7, 0, 4)], 6),
        "комната анкет -> медкабинет (E08 ~45)": ([(20.5, 0, 4), (15, 0, 4), (15, -3, 4), (-4.75, -3, 4)], 45),
        "радио -> подножие (E08 ~112)": ([(29.5, -4.5, 0), (26.15, -6, 0), (2.9, -6, 0), (2.9, 0, 0), (26.5, 0, 0)], 112),
        "кухня -> подножие (E08 ~50)": ([(9.8, 6, 0), (9.8, 0, 0), (26.5, 0, 0)], 50),
        "кухня -> площадка кольцом (E08 ~114)": ([(9.8, 6, 0), (9.8, 0, 0), (2.9, 0, 0), (2.9, -8.7, 0), (0.9, -8.7, 0), (-6.0, -8.7, 4), (-8.5, -8.5, 4), (-8.5, -3, 4), (15, -3, 4), (15, 0, 4), (26.7, 0, 4)], 114),
        "техническая -> площадка кольцом (E08 ~104)": ([(10, 0, 0), (2.9, 0, 0), (2.9, -8.7, 0), (0.9, -8.7, 0), (-6.0, -8.7, 4), (-8.5, -8.5, 4), (-8.5, -3, 4), (15, -3, 4), (15, 0, 4), (26.7, 0, 4)], 104),
        "радио -> площадка кольцом (E08 ~126)": ([(29.5, -4.5, 0), (26.15, -6, 0), (2.9, -6, 0), (2.9, -8.7, 0), (0.9, -8.7, 0), (-6.0, -8.7, 4), (-8.5, -8.5, 4), (-8.5, -3, 4), (15, -3, 4), (15, 0, 4), (26.7, 0, 4)], 126),
        "узел связи (дверь) -> подножие (A-282 8)": ([(19.0, 0, 0), (26.5, 0, 0)], 8),
        "общая лестница -> начало верхнего коридора (07 14)": ([(-6.0, -8.7, 4), (-8.5, -8.5, 4), (-8.5, -3, 4), (-8.0, -3, 4)], 14),
        "координатор -> площадка (A-84 ~1,5 мин шагом)": ([(0.65, 0, 4), (0.65, -3, 4), (15, -3, 4), (15, 0, 4), (26.7, 0, 4)], 110),
    }
    FLY = [
        ((-16.0, -8.0, 4 + EYE), (-8.0, -3.0, 4 + EYE), 0.5, "Общая зона"),
        ((-13.0, -1.0, 4 + EYE), (-13.0, 14.0, 4 + EYE), 0.5, "Жилой блок"),
        ((-10.0, -3.0, 4 + EYE), (16.0, -3.0, 4 + EYE), 0.0, "Выход в верхний коридор"),
        ((-4.75, -3.0, 4 + EYE), (-4.75, 1.0, 4 + 1.2), 0.6, "Медкабинет (дверь)"),
        ((-2.0, -3.0, 4 + EYE), (15.0, -3.0, 4 + EYE), 0.0, "Верхний коридор"),
        ((15.0, -3.3, 4 + EYE), (15.0, 1.5, 4 + EYE), 0.3, "Поворот"),
        ((15.5, 0.0, 4 + EYE), (26.0, 0.0, 4 + EYE), 0.3, "Восточный служебный коридор"),
        ((20.5, 0.7, 4 + EYE), (20.5, -3.0, 4 + 1.3), 0.8, "Дверь кабинета руководителя"),
        ((20.5, -0.7, 4 + EYE), (20.5, 4.0, 4 + 1.2), 0.8, "Комната анкет напротив"),
        ((25.4, 0.0, 4 + EYE), (27.0, 0.0, 4 + 1.0), 0.0, "К площадке"),
        ((26.6, 0.9, 4 + EYE), (30.0, -0.2, 0.2), 1.2, "Площадка: проём и подножие внизу"),
        ((27.0, -1.05, 4 + EYE), (32.0, -1.05, 1.5), 0.3, "Марш вниз"),
        ((31.6, -1.05, 0.3 + EYE), (33.0, -1.6, 1.4), 0.8, "Окно поста у подножия"),
        ((29.5, 0.3, EYE), (19.0, 0.8, 1.2), 0.8, "Подножие: дверь узла в 8 м"),
        ((20.0, 0.0, EYE), (2.0, 0.0, EYE), 0.0, "Нижний коридор"),
        ((2.9, 0.0, EYE), (2.9, -8.0, EYE), 0.0, "Узел переходов"),
        ((2.9, -6.0, EYE), (26.0, -6.0, EYE), 0.0, "Западная галерея"),
        ((24.5, -6.0, EYE), (27.0, -6.0, 1.2), 1.0, "Дверь радиопоста"),
    ]
    MASS_EXT = {"up": ((-21.0, 36.0), (-12.0, 32.0)), "low": ((-8.0, 36.0), (-12.0, 14.5))}
    PLAN_VIEW = {"up": (7.5, 10.0, 120.0), "low": (14.0, 1.0, 75.0)}
    AXO_VIEW = {"up": ((7.0, 9.0, 4.0), 70.0), "low": ((15.0, 1.0, 0.0), 52.0)}

def apply_v21():
    """CP-B после аудита 06.12 (AUD-2026-12-06-1…3): пятно то же по ширине, но кухня, техническая и медкабинет
    уходят на дальний от восточной лестницы край — прямые пути по лестнице снова не короче канона.
    Прямых коридоров длиннее 24 м нет."""
    global OUT, SPACES, MASSES, DOORS, ROUTES, FLY, MASS_EXT, PLAN_VIEW, AXO_VIEW, VOIDS
    OUT = "E:/Projects/bunker-media/blender/places_v2_1"; os.makedirs(OUT, exist_ok=True)
    drop = {"Медкабинет", "Кабинет координатора", "Склад мед.", "Западная галерея", "Холодный склад", "Техническая",
            "Проход к кухне", "Кухня", "Склад", "Снаряжение", "Узел переходов"}
    SPACES = [sp for sp in SPACES if sp[0] not in drop] + [
        # верх: медицина — у западной стены общей зоны; координатор — у начала верхнего коридора
        ("Медкабинет", "up", -24.5, -18.3, -6.2, -0.3, "work", "room"),
        ("Склад мед.", "up", -24.5, -18.3, -10.0, -6.5, "work", "room"),
        ("Кабинет координатора", "up", -7.5, -2.5, -1.7, 3.0, "work", "room"),
        # низ: узел переходов вытянут на север; кухонный блок и техническая — к западу от него
        ("Узел переходов", "low", 1.8, 3.9, -9.4, 5.0, "serv", "corry"),
        ("Западная галерея", "low", 3.8, 26.0, -7.0, -5.0, "serv", "corrx"),
        ("Техническая", "low", -10.0, 1.6, -7.0, -1.3, "serv", "room"),
        ("Кухня", "low", -8.0, 1.6, 1.5, 7.5, "live", "room"),
        ("Склад", "low", -8.0, -2.2, 7.8, 12.0, "serv", "room"),
        ("Снаряжение", "low", -1.9, 3.9, 7.8, 12.0, "serv", "room"),
        ("Холодный склад", "low", 4.2, 8.0, -4.7, -1.3, "serv", "room"),
    ]
    MASSES = [("Машинный зал (агрегаты)", "low", 8.3, 25.7, -4.7, -1.3)]
    keep = [d for d in DOORS if not (
        (d[0] == "up" and (d[1], d[2]) in {(-4.75, -1.85), (0.65, -1.85), (-3.25, -4.15)}) or
        (d[0] == "low" and (d[1], d[2]) in {(1.75, -3.5), (10.0, -1.15), (9.8, 1.0), (9.8, 6.0), (3.85, 9.0), (14.15, 9.0), (19.0, 1.4)}))]
    DOORS = keep + [
        ("up", -18.15, -3.2, "y", 1.0, "work"),          # медкабинет — из общей зоны
        ("up", -18.15, -8.3, "y", 1.0, "work"),          # склад мед. — рядом (ключ 4)
        ("up", -5.0, -1.85, "x", 1.0, "work"),           # кабинет координатора
        ("low", 1.75, -4.0, "y", 1.2, "serv"),           # техническая — из узла переходов
        ("low", 1.75, 3.5, "y", 1.4, "live"),            # кухня — из узла переходов
        ("low", -5.0, 7.65, "x", 1.0, "serv"), ("low", 0.0, 7.65, "x", 1.0, "serv"),   # склад, снаряжение — из кухни
        ("low", 4.05, -3.0, "y", 1.2, "serv"),           # холодный склад — из узла переходов
        ("low", 17.0, -4.85, "x", 1.4, "serv"),          # галерея — машинный зал (зачем галерея)
        ("low", 25.0, 1.4, "x", 1.0, "work"),            # узел связи — 8 м до подножия
    ]
    F = [(26.0, 0, 0), (32.3, -0.3, 0)]                                  # дверь шахты -> подножие
    UP = [(32.3, -1.05, 0), (27.5, -1.05, 4), (26.7, 0, 4)]               # марш -> площадка
    RING = [(2.9, -8.7, 0), (0.9, -8.7, 0), (-6.0, -8.7, 4), (-8.5, -8.5, 4), (-8.5, -3, 4), (15, -3, 4), (15, 0, 4), (26.7, 0, 4)]
    TECH = [(-2.0, -4.0, 0), (1.75, -4.0, 0), (2.9, -4.0, 0)]            # панель в 3–4 м от двери (07)
    KITCH = [(-6.0, 4.5, 0), (1.75, 3.5, 0), (2.9, 3.5, 0)]               # терминал кухни у дальней стены
    RADIO = [(32.0, -5.0, 0), (26.15, -6.0, 0), (2.9, -6.0, 0)]
    MED = [(-23.0, -3.0, 4), (-18.15, -3.2, 4), (-8.0, -3.0, 4), (15, -3, 4), (15, 0, 4), (26.7, 0, 4)]
    ROUTES = {
        "кабинет -> площадка (E08 ~6)": ([(20.5, 0, 4), (26.7, 0, 4)], 6),
        "комната анкет -> медкабинет (E08 ~45)": ([(20.5, 1.85, 4), (20.5, 0, 4), (15, 0, 4), (15, -3, 4), (-18.15, -3.2, 4), (-23.0, -3.0, 4)], 45),
        "радио -> подножие (E08 ~112)": (RADIO + [(2.9, 0, 0)] + F, 112),
        "кухня -> подножие (E08 ~50)": (KITCH + [(2.9, 0, 0)] + F, 50),
        "техническая (панель) -> подножие": (TECH + [(2.9, 0, 0)] + F, 39),
        "кухня -> площадка кольцом (E08 ~114)": (KITCH + RING, 114, ("from", "8:44:39", "Габриэль")),
        "кухня -> площадка по восточной лестнице": (KITCH + [(2.9, 0, 0)] + F + UP, 56, ("from", "8:44:39", "Габриэль")),
        "техническая -> площадка кольцом (E08 ~104)": (TECH + RING, 104, ("from", "8:44:35", "Дэн")),
        "техническая -> площадка по восточной лестнице": (TECH + [(2.9, 0, 0)] + F + UP, 45, ("from", "8:44:35", "Дэн")),
        "радио -> площадка кольцом (E08 ~126)": (RADIO + RING, 126, ("from", "8:44:31", "Ник")),
        "радио -> площадка по восточной лестнице": (RADIO + [(2.9, 0, 0)] + F + UP, 118, ("from", "8:44:31", "Ник")),
        "площадка -> терминал медкабинета (F131 55)": (list(reversed(MED)), 55, ("to", "8:45:05", "Кейт")),
        "медкабинет -> кухня (Мика, ~64)": ([(-23.0, -3.0, 4), (-18.15, -3.2, 4), (-8.5, -8.5, 4), (-6.0, -8.7, 4), (0.9, -8.7, 0), (2.9, -8.7, 0), (2.9, 3.5, 0), (-6.0, 4.5, 0)], 64),
        "узел связи (дверь) -> подножие (A-282 8)": ([(25.0, 1.4, 0), (25.0, 0, 0)] + F[1:], 8),
        "общая лестница -> начало верхнего коридора (07 14)": ([(-6.0, -8.7, 4), (-8.5, -8.5, 4), (-8.5, -3, 4), (-8.0, -3, 4)], 14),
        "координатор -> площадка (A-84 ~1,5 мин шагом)": ([(-5.0, 0, 4), (-5.0, -3, 4), (15, -3, 4), (15, 0, 4), (26.7, 0, 4)], 110),
    }
    FLY[:] = [f for f in FLY if f[3] not in ("Медкабинет (дверь)", "Подножие: дверь узла в 8 м")]
    i = [f[3] for f in FLY].index("Выход в верхний коридор")
    FLY[i:i] = [((-12.0, -3.2, 4 + EYE), (-19.0, -3.2, 4 + 1.2), 0.6, "Медкабинет и склад мед. (дверь из общей зоны)")]
    i = [f[3] for f in FLY].index("Верхний коридор")
    FLY[i:i] = [((-5.0, -3.0, 4 + EYE), (-5.0, 1.0, 4 + 1.2), 0.5, "Кабинет координатора")]
    i = [f[3] for f in FLY].index("Нижний коридор")
    FLY[i:i] = [((31.5, 0.4, EYE), (25.0, 1.4, 1.2), 0.8, "Подножие: дверь узла связи в 8 м")]
    i = [f[3] for f in FLY].index("Западная галерея")
    FLY[i:i] = [((3.4, 3.5, EYE), (-4.0, 4.0, 1.2), 0.6, "Кухня — из узла переходов"),
                ((3.4, -4.0, EYE), (-4.0, -4.0, 1.2), 0.6, "Техническая — из узла переходов")]
    # стыки (проверка геометрии 06.12): где по 07 противопожарная дверь — перегородка 0,3 м поперёк коридора
    # и проём 1,6 м; где двери нет по делу — открытая арка без рамы (общая зона -> жилой блок, -> верхний коридор)
    fix = {"Коридор жилого блока": (None, None, -0.1, None), "Верхний коридор": (-8.1, 13.7, None, None), "Нижний коридор": (4.2, None, None, None),
           "Западная галерея": (4.2, None, None, None), "Хоз. помещение": (None, None, 1.3, None),
           # точки съёмки 06.12: кадр 24/8 «кабинет от двери» мыльницей (30 мм экв.) видит обе боковые стены только
           # в узком глубоком кабинете — 4,6 × 7,2 м вместо 7,7 × 4,5; дверь та же, напротив комнаты анкет
           "Кабинет руководителя": (18.2, 22.8, -9.2, None)}
    # общая лестница: за угловой стойкой — стена, проёма нет (24 кадр 2, L922)
    VOIDS = [v if v[0] != "Общая лестница" else (v[0], v[1], v[2], -9.6, -7.9) for v in VOIDS]
    SPACES = [(n, l, *(v if v is not None else o for v, o in zip(fix.get(n, (None,) * 4), (x0, x1, y0, y1))), z, k)
              for n, l, x0, x1, y0, y1, z, k in SPACES]
    SPACES.append(("Машинный зал (агрегаты)", "low", 8.3, 25.7, -4.7, -1.3, "serv", "room"))
    MASSES = []
    gone = {("up", -13.0, 0.0), ("up", -8.0, -3.0), ("up", 15.0, -2.0), ("up", 24.25, 1.5), ("low", 2.9, -5.0), ("low", 3.9, 0.0)}
    DOORS = [d for d in DOORS if (d[0], d[1], d[2]) not in gone] + [
        ("up", 13.85, -3.0, "y", 1.6, "corr"),           # противопожарная на повороте (07, обычно открыта)
        ("low", 4.05, 0.0, "y", 1.6, "serv"),            # противопожарная на входе нижнего коридора (07)
        ("low", 4.05, -6.0, "y", 1.6, "serv"),           # противопожарная на выходе галереи (07)
        ("up", 24.25, 1.15, "x", 0.9, "serv"),           # хоз. помещение
    ]
    MASS_EXT = {"up": ((-27.0, 36.0), (-12.0, 32.0)), "low": ((-12.0, 36.0), (-12.0, 14.5))}
    PLAN_VIEW = {"up": (4.5, 10.0, 130.0), "low": (12.0, 1.0, 82.0)}
    AXO_VIEW = {"up": ((2.0, 0.0, 4.0), 86.0), "low": ((11.0, -1.0, 0.0), 64.0)}

def render_doors(w=480, h=360):
    """Кадр на каждую дверь с обеих сторон, из глубины помещения на 2,4 м: проверка стыков глазами."""
    setup_render(w, h)
    show({"mass_fly", "floors", "frames", "stair", "fly_extra", "furn", "fixtures"})
    c = cam("cam_door"); c.data.type = "PERSP"; c.data.lens = 16; c.data.clip_start = 0.05
    d_out = os.path.join(OUT, "doors"); os.makedirs(d_out, exist_ok=True)
    sc = bpy.context.scene
    try: sc.render.image_settings.media_type = "IMAGE"
    except Exception: pass
    sc.render.image_settings.file_format = "JPEG"
    k = 0
    for lvl, x, y, ax, wd, zone in DOORS:
        z = LVL[lvl]
        for sgn in (-1, 1):
            off = Vector((0, sgn * 2.4, 0)) if ax == "x" else Vector((sgn * 2.4, 0, 0))
            p = Vector((x, y, z + 1.55)) + off
            if not _spaces_at(lvl, p.x, p.y):
                off = off * 0.45; p = Vector((x, y, z + 1.55)) + off
            if not _spaces_at(lvl, p.x, p.y):
                continue
            t = Vector((x, y, z + 1.2))
            c.location = p; c.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
            k += 1
            sc.render.filepath = os.path.join(d_out, f"d{k:03d}_{lvl}_{x}_{y}_{'ab'[sgn > 0]}.jpg")
            bpy.ops.render.render(write_still=True)

# ---------- мебель (крупная, простыми формами; Blender — только опора кадров) ----------
FURN = []   # (помещение, имя, x0, x1, y0, y1, z0, z1 от пола, цвет)
WOOD, WOODL = hexc("#5b4636"), hexc("#7a5f45")
OCHRE, TEAL, LINEN = hexc("#b08a4a"), hexc("#3f6e72"), hexc("#d6cfbf")
STEEL, EQUIP, DARK = hexc("#a4a7a6"), hexc("#c4c0b5"), hexc("#4a4c4e")

def _f(room, name, x0, x1, y0, y1, z0, z1, col):
    FURN.append((room, name, x0, x1, y0, y1, z0, z1, col))

def _chair(room, x, y, face, col=WOOD):
    """Стул 0,44: сиденье и спинка; face — куда смотрит сидящий (N/S/E/W)."""
    _f(room, "стул", x - 0.22, x + 0.22, y - 0.22, y + 0.22, 0.0, 0.46, col)
    bx = {"N": (x - 0.22, x + 0.22, y - 0.22, y - 0.16), "S": (x - 0.22, x + 0.22, y + 0.16, y + 0.22),
          "E": (x - 0.22, x - 0.16, y - 0.22, y + 0.22), "W": (x + 0.16, x + 0.22, y - 0.22, y + 0.22)}[face]
    _f(room, "спинка", *bx, 0.46, 0.92, col)

def furniture_v21():
    FURN.clear()
    R = {s[0]: s[2:6] for s in SPACES}
    # жилые: две кровати у длинных стен изголовьем к дальней стене, тумбочки, шкаф и столик у двери
    for n in range(1, 7):
        name = f"Жилая {n}"; x0, x1, y0, y1 = R[name]
        west = n % 2 == 1                      # нечётные — к западу от коридора, дверь в восточной стене
        far, near = (x0, x1) if west else (x1, x0); s = 1 if west else -1
        bx = lambda a, b: (min(far + s * a, far + s * b), max(far + s * a, far + s * b))
        for yb in ((y0, y0 + 0.9), (y1 - 0.9, y1)):
            _f(name, "кровать", *bx(0.0, 2.0), *yb, 0.0, 0.45, LINEN)
            _f(name, "изголовье", *bx(0.0, 0.06), *yb, 0.45, 0.95, WOOD)
        _f(name, "тумбочка", *bx(0.0, 0.42), y0 + 0.95, y0 + 1.4, 0.0, 0.55, WOOD)
        _f(name, "тумбочка", *bx(0.0, 0.42), y1 - 1.4, y1 - 0.95, 0.0, 0.55, WOOD)
        nb = lambda a, b: (min(near - s * a, near - s * b), max(near - s * a, near - s * b))
        _f(name, "шкаф", *nb(0.0, 0.6), y0, y0 + 1.0, 0.0, 2.0, WOOD)
        _f(name, "столик", *nb(0.0, 0.6), y1 - 0.8, y1, 0.0, 0.74, WOOD)
        _chair(name, near - s * 0.95, y1 - 0.4, "W" if west else "E")
    x0, x1, y0, y1 = R["Душевая"]
    for yy in (12.4, 13.8):
        _f("Душевая", "перегородка", x0, x0 + 1.3, yy - 0.03, yy + 0.03, 0.15, 2.0, EQUIP)
    _f("Душевая", "скамья", x1 - 0.45, x1, y1 - 1.0, y1 - 0.1, 0.0, 0.45, WOOD)
    x0, x1, y0, y1 = R["Санузлы"]
    for yy in (12.6, 13.8):
        _f("Санузлы", "перегородка", x1 - 1.4, x1, yy - 0.03, yy + 0.03, 0.15, 2.0, EQUIP)
    _f("Санузлы", "умывальники", x0 + 0.6, x0 + 2.2, y0, y0 + 0.5, 0.0, 0.85, EQUIP)
    # шлюз и аварийный выход
    _f("Шлюз", "скамья", -15.0, -14.6, 17.2, 18.8, 0.0, 0.45, WOOD)
    _f("Шлюз", "стеллаж для обуви", -11.4, -11.0, 15.7, 17.1, 0.0, 0.5, WOOD)
    _f("Шлюз", "пульт двери", -11.9, -11.4, 18.92, 19.0, 1.1, 1.6, DARK)
    _f("Аварийный выход", "скобы лестницы", -18.2, -18.05, 16.0, 16.8, 0.0, 3.2, STEEL)
    # общая зона: столовая (север-запад), гостиная (юг-восток); проходы и двери свободны
    for ty in (-2.55, -4.75):
        _f("Общая зона", "длинный стол", -16.8, -14.2, ty - 0.45, ty + 0.45, 0.0, 0.75, WOOD)
        for cx in (-16.35, -15.5, -14.65):
            _chair("Общая зона", cx, ty + 0.75, "S"); _chair("Общая зона", cx, ty - 0.75, "N")
    _f("Общая зона", "доска объявлений", -17.4, -16.0, -0.04, 0.0, 1.0, 1.9, WOODL)
    _f("Общая зона", "кулер", -8.45, -8.1, -0.5, -0.15, 0.0, 1.1, EQUIP)
    _f("Общая зона", "ковёр", -14.6, -9.3, -9.4, -5.9, 0.0, 0.012, OCHRE)
    _f("Общая зона", "книжный шкаф", -17.8, -16.2, -10.0, -9.6, 0.0, 2.0, WOOD)
    _f("Общая зона", "тумба проигрывателя", -16.0, -14.8, -10.0, -9.55, 0.0, 0.8, WOOD)
    _f("Общая зона", "проигрыватель", -15.75, -15.25, -9.95, -9.6, 0.8, 0.92, DARK)
    _f("Общая зона", "полка пластинок", -14.7, -14.3, -10.0, -9.6, 0.0, 0.9, WOODL)
    _f("Общая зона", "диван", -13.6, -11.6, -10.0, -9.15, 0.0, 0.8, TEAL)
    _f("Общая зона", "диван", -8.85, -8.0, -7.3, -5.3, 0.0, 0.8, TEAL)
    _f("Общая зона", "кресло", -14.5, -13.75, -7.9, -7.1, 0.0, 0.85, OCHRE)
    _f("Общая зона", "кресло", -10.6, -9.85, -9.6, -8.85, 0.0, 0.85, OCHRE)
    _f("Общая зона", "журнальный столик", -12.9, -11.7, -7.9, -7.3, 0.0, 0.42, WOOD)
    _f("Общая зона", "счётчик дней", -8.04, -8.0, -6.8, -5.8, 1.7, 2.2, DARK)
    # медкабинет (опись 39): стол медика у дальней стены лицом к двери, стеклянный шкаф, кушетка, копир на тумбе
    _f("Медкабинет", "стол медика", -24.5, -23.75, -3.6, -2.0, 0.0, 0.75, WOODL)
    _chair("Медкабинет", -23.35, -2.8, "W")
    _f("Медкабинет", "стеклянный шкаф", -23.2, -21.9, -0.75, -0.3, 0.0, 1.9, STEEL)
    _f("Медкабинет", "кушетка", -24.5, -23.8, -6.1, -4.1, 0.0, 0.6, LINEN)
    _f("Медкабинет", "тумба копира", -24.5, -23.9, -0.9, -0.3, 0.0, 0.6, WOOD)
    _f("Медкабинет", "копир", -24.45, -23.95, -0.85, -0.35, 0.6, 0.95, EQUIP)
    _f("Медкабинет", "щит ключей", -20.6, -20.1, -0.34, -0.3, 1.3, 1.75, WOODL)
    _f("Медкабинет", "раковина", -19.9, -19.4, -6.2, -5.75, 0.0, 0.85, EQUIP)
    x0, x1, y0, y1 = R["Склад мед."]
    _f("Склад мед.", "стеллаж", x0, x0 + 0.5, y0 + 0.2, y1 - 0.2, 0.0, 2.0, STEEL)
    _f("Склад мед.", "стеллаж", x0 + 0.8, x1 - 1.4, y0, y0 + 0.5, 0.0, 2.0, STEEL)
    _f("Склад мед.", "стеллаж", x0 + 0.8, x1 - 1.4, y1 - 0.5, y1, 0.0, 2.0, STEEL)
    # кабинет координатора
    _f("Кабинет координатора", "стол", -6.4, -4.8, 2.3, 3.0, 0.0, 0.75, WOOD)
    _chair("Кабинет координатора", -5.6, 1.85, "N")
    _f("Кабинет координатора", "стеллаж с папками", -2.95, -2.5, 0.2, 2.2, 0.0, 2.0, WOOD)
    _chair("Кабинет координатора", -6.8, 0.6, "E")
    # кабинет руководителя (A-281, 25): стол посередине у дальней стены, слева шкаф, справа столик и раскладушка
    _f("Кабинет руководителя", "стол", 19.7, 21.3, -8.25, -7.5, 0.0, 0.75, WOOD)
    _f("Кабинет руководителя", "кресло", 20.2, 20.8, -8.95, -8.4, 0.0, 1.05, DARK)
    _f("Кабинет руководителя", "шкаф со стеклом", 22.35, 22.8, -8.0, -6.6, 0.0, 1.9, WOOD)
    _f("Кабинет руководителя", "приставной столик", 18.2, 18.75, -7.6, -6.85, 0.0, 0.7, WOOD)
    _f("Кабинет руководителя", "принтер", 18.25, 18.7, -7.5, -6.95, 0.7, 0.92, EQUIP)
    _f("Кабинет руководителя", "раскладушка", 18.2, 18.95, -5.9, -4.0, 0.0, 0.4, TEAL)
    _f("Кабинет руководителя", "ковёр", 19.0, 22.0, -8.4, -3.2, 0.0, 0.012, OCHRE)
    _f("Кабинет руководителя", "план эвакуации", 21.55, 22.15, -9.2, -9.17, 1.3, 1.75, EQUIP)
    _f("Кабинет руководителя", "дорожная сумка", 21.8, 22.3, -6.45, -6.05, 0.0, 0.32, DARK)
    # комната анкет (40): стол лицом к двери, слева стеллаж
    _f("Комната анкет", "стол", 19.6, 21.4, 4.6, 5.35, 0.0, 0.75, WOOD)
    _chair("Комната анкет", 20.5, 5.7, "S")
    _f("Комната анкет", "стеллаж", 18.5, 18.95, 3.1, 5.7, 0.0, 1.9, WOOD)
    _f("Хоз. помещение", "полки", 25.25, 25.7, 2.0, 5.6, 0.0, 1.8, STEEL)
    _f("Хоз. помещение", "тележка", 23.2, 23.9, 4.6, 5.4, 0.0, 0.9, DARK)
    # низ: кухня (терминал — на западной стене), склад, снаряжение, кладовая, холодный склад
    _f("Кухня", "рабочие столы", -7.6, -5.0, 1.5, 2.1, 0.0, 0.9, STEEL)
    _f("Кухня", "рабочие столы", -3.8, 0.4, 1.5, 2.1, 0.0, 0.9, STEEL)
    _f("Кухня", "плита", -5.0, -3.8, 1.5, 2.15, 0.0, 0.92, DARK)
    _f("Кухня", "вытяжка", -5.1, -3.7, 1.5, 2.1, 1.85, 2.3, STEEL)
    _f("Кухня", "холодильник", -7.8, -7.0, 6.85, 7.5, 0.0, 1.9, EQUIP)
    _f("Кухня", "холодильник", -6.9, -6.1, 6.85, 7.5, 0.0, 1.9, EQUIP)
    _f("Кухня", "стеллаж", -3.8, -1.0, 7.1, 7.5, 0.0, 1.8, STEEL)
    _f("Кухня", "остров", -5.0, -2.0, 3.8, 4.8, 0.0, 0.9, STEEL)
    _f("Кухня", "терминал кухни", -8.0, -7.95, 4.2, 4.8, 1.1, 1.5, DARK)
    x0, x1, y0, y1 = R["Склад"]
    _f("Склад", "стеллаж", x0, x0 + 0.6, y0 + 1.2, y1, 0.0, 2.2, STEEL)
    _f("Склад", "стеллаж", x0 + 0.9, x1 - 0.9, y1 - 0.6, y1, 0.0, 2.2, STEEL)
    _f("Склад", "стеллаж", x1 - 0.6, x1, y0 + 1.2, y1, 0.0, 2.2, STEEL)
    _f("Склад", "стеллаж", -5.6, -4.4, 9.6, 10.6, 0.0, 2.0, STEEL)
    x0, x1, y0, y1 = R["Снаряжение"]
    _f("Снаряжение", "шкафчики", x0, x0 + 0.5, y0 + 1.2, y1, 0.0, 2.0, TEAL)
    _f("Снаряжение", "стеллаж", x0 + 0.8, x1, y1 - 0.5, y1, 0.0, 2.0, STEEL)
    _f("Снаряжение", "стеллаж", x1 - 0.5, x1, y0 + 1.2, y1 - 0.8, 0.0, 2.0, STEEL)
    x0, x1, y0, y1 = R["Кладовая"]
    _f("Кладовая", "полки", x0, x0 + 0.5, y0 + 1.2, y1, 0.0, 2.0, STEEL)
    _f("Кладовая", "полки", x0 + 0.8, x1 - 0.8, y1 - 0.5, y1, 0.0, 2.0, STEEL)
    _f("Кладовая", "полки", x1 - 0.5, x1, y0 + 1.2, y1, 0.0, 2.0, STEEL)
    x0, x1, y0, y1 = R["Холодный склад"]
    _f("Холодный склад", "стеллаж", x0 + 1.2, x1, y1 - 0.5, y1, 0.0, 2.0, STEEL)
    _f("Холодный склад", "стеллаж", x0 + 1.2, x1, y0, y0 + 0.5, 0.0, 2.0, STEEL)
    _f("Холодный склад", "стеллаж", x1 - 0.5, x1, y0 + 0.8, y1 - 0.8, 0.0, 2.0, STEEL)
    # техническая (08 п. 6.3, 24): панель отметки в ~4 м от двери, щит генератора, насосы, бак, верстак
    _f("Техническая", "панель отметки", -2.4, -1.6, -1.65, -1.3, 1.0, 1.8, DARK)
    _f("Техническая", "щит генератора", -6.2, -4.2, -1.75, -1.3, 0.0, 2.0, DARK)
    _f("Техническая", "насос", -8.8, -7.6, -6.4, -5.4, 0.0, 1.0, STEEL)
    _f("Техническая", "насос", -7.2, -6.0, -6.4, -5.4, 0.0, 1.0, STEEL)
    _f("Техническая", "бак суточного запаса", -9.8, -8.4, -3.6, -2.0, 0.0, 1.6, EQUIP)
    _f("Техническая", "верстак", -4.5, -2.3, -7.0, -6.3, 0.0, 0.9, WOOD)
    # машинный зал
    _f("Машинный зал (агрегаты)", "генератор", 10.0, 13.5, -3.6, -2.0, 0.0, 1.6, DARK)
    _f("Машинный зал (агрегаты)", "генератор", 19.0, 22.5, -3.6, -2.0, 0.0, 1.6, DARK)
    _f("Машинный зал (агрегаты)", "фильтровентиляция", 14.0, 15.6, -2.4, -1.3, 0.0, 2.2, STEEL)
    _f("Машинный зал (агрегаты)", "резервуар", 23.5, 25.3, -4.3, -2.3, 0.0, 2.0, EQUIP)
    # узел связи: стойка линии, стол с телефоном и терминалом, заслонки в стене шахты (BP10)
    _f("Узел связи", "стойка аппаратуры", 27.0, 28.4, 4.8, 5.4, 0.0, 2.0, DARK)
    _f("Узел связи", "стол", 22.4, 24.0, 4.7, 5.4, 0.0, 0.75, WOOD)
    _chair("Узел связи", 23.2, 4.3, "N")
    _f("Узел связи", "заслонка кабельного ввода", 32.6, 33.05, 1.8, 1.9, 0.5, 0.95, STEEL)   # CI-B (08.12): у стояка, не у тела
    _f("Узел связи", "заслонка вентиляции", 31.2, 32.2, 1.8, 1.9, 1.6, 2.3, STEEL)
    # радиопост (50): стол оператора у дальней от шахты стены, стойка приёмника у восточной стены
    _f("Радиопост", "стол оператора", 30.4, 32.6, -7.5, -6.8, 0.0, 0.75, WOOD)
    _chair("Радиопост", 31.5, -6.4, "S")
    _f("Радиопост", "стойка приёмника", 30.6, 31.9, -2.35, -1.8, 0.0, 2.0, DARK)
    _f("Радиопост", "переговорное устройство", 32.55, 32.95, -1.86, -1.8, 0.85, 1.05, EQUIP)

def furn_check():
    err = []
    R = {s[0]: (s[1],) + tuple(s[2:6]) for s in SPACES}
    for room, name, x0, x1, y0, y1, z0, z1, _ in FURN:
        l, rx0, rx1, ry0, ry1 = R[room]
        if x0 < rx0 - 0.01 or x1 > rx1 + 0.01 or y0 < ry0 - 0.01 or y1 > ry1 + 0.01:
            err.append(f"«{name}» в «{room}» выходит в стену")
        for dl, dx, dy, dax, dw, _z in DOORS:
            if dl != l: continue
            zx0, zx1, zy0, zy1 = ((dx - dw / 2 - 0.05, dx + dw / 2 + 0.05, dy - 0.9, dy + 0.9) if dax == "x" else
                                  (dx - 0.9, dx + 0.9, dy - dw / 2 - 0.05, dy + dw / 2 + 0.05))
            if min(x1, zx1) - max(x0, zx0) > 0.01 and min(y1, zy1) - max(y0, zy0) > 0.01 and z0 < 2.0:
                err.append(f"«{name}» в «{room}» загораживает дверь ({dx}, {dy})")
    for i in range(len(FURN)):
        for j in range(i + 1, len(FURN)):
            a, b = FURN[i], FURN[j]
            if a[0] != b[0] or {a[1], b[1]} & {"ковёр", "спинка"} : continue
            if (min(a[3], b[3]) - max(a[2], b[2]) > 0.01 and min(a[5], b[5]) - max(a[4], b[4]) > 0.01
                    and min(a[7], b[7]) - max(a[6], b[6]) > 0.01):
                err.append(f"«{a[1]}» и «{b[1]}» в «{a[0]}» пересекаются")
    return err

def build_furniture():
    for room, name, x0, x1, y0, y1, z0, z1, col in FURN:
        lvl = next(s[1] for s in SPACES if s[0] == room)
        box(f"m_{room}_{name}", x0, x1, y0, y1, LVL[lvl] + 0.02 + z0, LVL[lvl] + 0.02 + z1, color=col, col="furn")

def render_rooms(w=960, h=640):
    """Каждая комната с мебелью: из проёма двери внутрь, на высоте глаз (rooms_view/)."""
    setup_render(w, h)
    show({"mass_fly", "floors", "frames", "stair", "fly_extra", "furn", "fixtures"})
    c = cam("cam_room"); c.data.type = "PERSP"; c.data.lens = 13; c.data.clip_start = 0.05
    d_out = os.path.join(OUT, "rooms_view"); os.makedirs(d_out, exist_ok=True)
    sc = bpy.context.scene
    try: sc.render.image_settings.media_type = "IMAGE"
    except Exception: pass
    sc.render.image_settings.file_format = "JPEG"
    for k, (name, lvl, x0, x1, y0, y1, zone, kind) in enumerate(SPACES):
        if kind != "room" or name.startswith("ниша") or not any(r == name for r, *_ in FURN): continue
        z = LVL[lvl]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        best = None
        for dl, dx, dy, dax, dw, _ in DOORS:
            if dl != lvl: continue
            if dax == "x" and x0 <= dx <= x1 and min(abs(dy - y0), abs(dy - y1)) < 0.9:
                p = Vector((dx, y0 + 0.25 if abs(dy - y0) < abs(dy - y1) else y1 - 0.25, z + 1.6))
            elif dax == "y" and y0 <= dy <= y1 and min(abs(dx - x0), abs(dx - x1)) < 0.9:
                p = Vector((x0 + 0.25 if abs(dx - x0) < abs(dx - x1) else x1 - 0.25, dy, z + 1.6))
            else:
                continue
            dist = (p.xy - Vector((cx, cy))).length
            if best is None or dist > best[1]: best = (p, dist)
        if not best: continue
        p = best[0]; t = Vector((cx, cy, z + 0.8))
        c.location = p; c.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(d_out, f"r{k:02d}_{lvl}_{name}.jpg")
        bpy.ops.render.render(write_still=True)


# ---------- точки съёмки материалов дела (06.12) ----------
# Каждый кадр дела — камера с настоящим объективом и матрицей устройства (ART-23, ART-74), на высоте человека в
# его позе. Скрипт рендерит кадр и проверяет, что всё, что текст материала называет в кадре, действительно видно
# (в кадре и не заслонено), и где оно (слева/справа, ближе/дальше). Предметы места происшествия — простые формы по
# протоколу 22 и кадрам 24; это опора для проверки, не новые улики.
DEV = {  # ширина матрицы, мм; кадр; подпись
    # Sony DSC-W210: f = 5,35–21,4 мм (30–120 мм экв.), матрица 1/2,3" 6,16 × 4,62 мм, кроп 5,62 (брошюра Sony)
    "W210": (6.16, (1024, 768), "мыльница класса Sony W210 (1/2,3\"), зум 30–120 мм экв.", 5.62),
    # Nikon D300: DX 23,6 × 15,8 мм, кроп 1,5; объективы эксперта — 12–24 мм, 17–55 мм, макро 60 мм
    "D300": (23.6, (1152, 768), "зеркалка класса Nikon D300 (DX) с внешней вспышкой", 1.5),
}
DAN_EYE, NEW_EYE = 1.62, 1.66   # Дэн ~185 см, мыльница перед лицом по экрану; эксперт ~178 см (допущение), у глаза
U = 4.0
BODY = ((29.3, 0.15), (27.75, 0.55))    # от плеч к стопам. TB-B (автор 06.12): падение спиной через ограждение —
# голова уходит наружу, дальше от края площадки, ноги остаются ближе к нему; голова к низу марша, ноги к двери узла.
HEAD = (29.53, 0.09)

TAPE_STEP, TAPE_BLACK = 0.06, hexc("#1c1c1c")   # шаг полос ленты ограждения (TP-B), чёрный


def build_case_props():
    R1, R2, RS, RC, RD = "case_1310", "case_after", "case_2810", "case_seal", "doors_closed"
    red, blue, white, tape = hexc("#5a1c18"), hexc("#2f4f8a"), hexc("#ecebe6"), hexc("#d9c23a")
    XL, XM, ZS, ZC, ANK = _corner()
    hx, hy = HEAD
    # 13.10, до выноса тела
    cyl("тело", (BODY[0][0], BODY[0][1], 0.17), (BODY[1][0], BODY[1][1], 0.12), 0.17, hexc("#3b3d42"), R1)
    cyl("голова", (BODY[0][0], BODY[0][1], 0.11), (hx, hy, 0.11), 0.11, hexc("#9a7f6a"), R1)
    box("папка", 28.3, 28.62, -0.3, 0.05, 0.0, 0.03, color=blue, col=R1)
    box("очки", hx + 0.3, hx + 0.44, hy - 0.42, hy - 0.37, 0.0, 0.02, color=DARK, col=R1)
    # 13.10 после падения и 28.10 (протокол 22; SD-B, MR-A — автор 06.12)
    # внизу: угловая стойка с куском поручня и перекладины (пролёт 1,4 м, погнут), вторая часть плиты рядом, у стены шахты
    cyl("стойка с куском поручня", (28.7, 1.3, 0.04), (29.77, 1.32, 0.04), 0.024, RAIL, R2)
    cyl("кусок поручня", (29.77, 1.32, 0.05), (31.1, 0.9, 0.05), 0.024, RAIL, R2)
    cyl("кусок перекладины", (29.23, 1.31, 0.05), (30.56, 0.89, 0.05), 0.02, RAIL, R2)
    box("обломок плиты", 28.15, 28.26, 1.24, 1.46, 0.0, 0.02, color=CAST, col=R2)
    box("пятно", hx - 0.25, hx + 0.15, hy - 0.15, hy + 0.15, 0.0, 0.004, color=red, col=R2)
    # наверху: внутренняя половина плиты на двух анкерах; излом в основном ржавый, свежий — узкий край (23)
    box("плита — оставшаяся часть", XL - 0.11, XL - 0.005, -0.71, -0.49, U, U + 0.02, color=CAST, col=R2)
    box("плита — оставшаяся часть.гнездо", XL - 0.042, XL - 0.005, -0.642, -0.558, U, U + 0.08, color=CAST, col=R2)
    box("излом старый", XL - 0.006, XL - 0.002, -0.71, -0.53, U, U + 0.02, color=RUST, col=R2)
    box("излом свежий", XL - 0.006, XL - 0.002, -0.53, -0.49, U, U + 0.02, color=hexc("#d8d8d4"), col=R2)
    for dy in (-0.075, 0.075):
        cyl(f"анкер внутренней половины {dy:+.2f}", (XL - 0.075, -0.6 + dy, U + 0.02), (XL - 0.075, -0.6 + dy, U + 0.04), 0.012, DARK, R2)
        # наружная половина ушла со стойкой: два старых анкера у самой кромки вырваны из бетона
        cyl(f"вырванный анкер {dy:+.2f}", (XL + 0.075, -0.6 + dy, U + 0.001), (XL + 0.075, -0.6 + dy, U + 0.004), 0.016,
            hexc("#1c1c1c"), R2)
    box("скол кромки", XL + 0.05, SX + 1.5, -0.7, -0.62, U - 0.02, U + 0.003, color=hexc("#8f8c84"), col=R2)
    # конец поручня марша вышел из гнезда угловой стойки и висит над первой ступенью
    cyl("конец поручня свисает", (XM, -0.6, ZS + 1.0), (XM - 0.12, -0.67, ZS + 0.27), 0.022, RAIL, R2)
    # полоса порвана у хомута: огрызок на ушке, остаток лежит от анкера, загнут
    strap("полоса (обрыв у хомута)", (XM - 0.08, -0.6, ZC), (XM - 0.13, -0.585, ZC - 0.01), 0.04, 0.003, STEEL, R2, up=(0, 1, 0))
    mid = (ANK[0] + 0.07, ANK[1] - 0.16, ANK[2] + 0.005)
    strap("полоса (обрыв у хомута).остаток", (ANK[0], ANK[1], ANK[2] + 0.03), mid, 0.04, 0.003, STEEL, R2)
    strap("полоса (обрыв у хомута).загиб", mid, (mid[0] + 0.32, mid[1] - 0.05, mid[2] + 0.06), 0.04, 0.003, STEEL, R2)
    box("лист на площадке", SX + 0.75, SX + 0.96, 0.0, 0.15, U + 0.003, U + 0.008, color=white, col=R2)
    # лента Дэна (~9:00): через пролёт без поручня — от уцелевшей стойки площадки к стойке марша у угла; с поворота
    # она видна в открытую дверь площадки «в конце коридора» (22 кадр 1), с марша — «за стойкой» (24 кадр 7)
    # TP-B (автор 08.12): лента жёлто-чёрная — «опасно, падение»; чёрные полосы — отдельными кольцами чуть шире,
    # основной объект остаётся жёлтым и одним (по его имени идут проверки видимости кадров)
    p0, p1 = Vector((XL, 0.8, U + 0.97)), Vector((XM, -0.6, U + 0.55))
    cyl("лента на площадке", tuple(p0), tuple(p1), 0.02, tape, R2)
    n = int((p1 - p0).length / TAPE_STEP)
    for i in range(0, n, 2):
        a, b = p0 + (p1 - p0) * (i / n), p0 + (p1 - p0) * ((i + 1) / n)
        cyl(f"лента на площадке.полоса {i // 2}", tuple(a), tuple(b), 0.0205, TAPE_BLACK, R2)
    # 28.10, осмотр
    box("линейка у листа", SX + 0.7, SX + 1.0, -0.07, -0.04, U + 0.003, U + 0.007, color=tape, col=RS)
    box("линейка у пятна", hx - 0.3, hx, hy - 0.24, hy - 0.21, 0.0, 0.006, color=tape, col=RS)
    box("коробки HealthWay", -24.4, -24.0, -3.1, -2.65, U + 0.77, U + 0.84, color=white, col=RS)
    # опечатанный кабинет (24 кадр 11; 22)
    box("дверь кабинета (полотно)", 20.0, 21.0, -1.77, -1.73, U, U + DOOR_H, color=hexc("#2f5a5e"), col=RC)
    box("пломба", 20.96, 21.08, -1.72, -1.7, U + 1.1, U + 1.35, color=white, col=RC)
    box("лента на двери", 19.95, 21.05, -1.7, -1.69, U + 1.0, U + 1.06, color=tape, col=RC)
    for i in range(int(1.1 / TAPE_STEP) // 2):
        x0 = 19.95 + (2 * i + 1) * TAPE_STEP
        box(f"лента на двери.полоса {i}", x0, min(x0 + TAPE_STEP, 21.05), -1.7015, -1.6885, U + 1.0, U + 1.06,
            color=TAPE_BLACK, col=RC)
    box("табличка на стойке", 31.1, 31.4, -2.37, -2.35, 1.25, 1.35, color=STEEL, col=RS)
    # дверь узла закрыта (24 кадр 3)
    box("дверь узла (полотно)", 24.5, 25.5, 1.04, 1.08, 0.0, DOOR_H, color=hexc("#2f5a5e"), col=RD)
    # стальная дверь площадки (BP9-A): обычно закрыта; 13.10 и 28.10 открыта в коридор (петли у северного края)
    box("дверь площадки (закрыта)", 25.82, 25.88, -0.5, 0.5, U, U + DOOR_H, color=hexc("#5f5f40"), col="stair_intact")
    box("дверь площадки (открыта)", 24.78, 25.78, 0.44, 0.5, U, U + DOOR_H, color=hexc("#5f5f40"), col=R2)
    box("дверь анкет (полотно)", 20.0, 21.0, 1.73, 1.77, U, U + DOOR_H, color=hexc("#2f5a5e"), col=RD)   # закрыта 13.10 и 28.10

STATES = {"intact": {"stair_intact"}, "1310": {"case_1310", "case_after", "doors_closed"},
          "1310o": {"case_1310", "case_after", "doors_closed", "case_seal"},
          "2810": {"case_after", "case_2810", "case_seal", "doors_closed"}}
def M(room, name): return f"m_{room}_{name}"
K, MK, RP, TX = "Кабинет руководителя", "Медкабинет", "Радиопост", "Техническая"
def zm(x): return U - (x - (SX + 1.5)) / 4.45 * 4.0            # пол марша восточной лестницы над точкой x
# (номер, кто снял, когда, устройство, фокусное мм, точка, цель, крен°, поза, что обязано быть видно, состояние, отношения)
def case_cams():
  return [
    ("24-01", "Дэн", "01.10, плановая", "W210", 5.35, (-5.0, -4.4, DAN_EYE), (-5.2, -1.5, 1.0), 2, "стоя, 2,8 м до щита",
     [M(TX, "щит генератора")], "intact", []),
    ("24-02", "Дэн", "10.10, «после» (= фото в отчёте 12)", "W210", 5.35, (-7.35, -9.3, U + 1.55), (GX, -8.0, U + 0.55), -3,
     "стоя на верхней площадке ОБЩЕЙ лестницы, у угла",
     ["угловая стойка общей", "новая плита общей", "трафарет запад", "ступень общей2"], "intact",
     [("right", "ступень общей2")]),
    ("24-02к", "контроль", "та же поза на восточной лестнице до 13.10 (не материал дела)", "W210", 5.35,
     (SX + 0.3, -1.35, U + 1.55), (SX + 1.5, -0.6, U + 0.55), -3, "стоя на восточной площадке, у угла",
     ["стойка2", "Литая плита угловой стойки", "ступень2"], "intact", [("right", "ступень2")]),
    ("24-03", "Дэн", "13.10, 8:56–9:06", "W210", 5.35, (SX + 4.2, -0.5, zm(SX + 4.2) + 1.5), (SX + 2.32, 0.82, 1.14), 3,
     "стоя на середине марша, камера через поручень", ["тело", "папка", "стойка с куском поручня", "обломок плиты", "дверь узла (полотно)"], "1310",
     [("left_of", "папка", "тело"), ("right_of", "стойка с куском поручня", "тело")]),
    ("24-04", "Дэн", "13.10", "W210", 5.35, (26.9, -0.55, 0.75), (29.3, 0.35, 0.1), -4,
     "на корточках у пола, со стороны двери узла", ["тело", "папка", "стойка с куском поручня", "пятно", "очки", "ступень15"],
     "1310", []),
    ("24-05", "Дэн", "13.10", "W210", 5.35, (SX + 2.6, -1.3, zm(SX + 2.6) + DAN_EYE), (SX + 0.85, 0.1, U), 2,
     "стоя на марше, 4-я ступень сверху", ["плита — оставшаяся часть", "конец поручня свисает", "лист на площадке", "стойка1"],
     "1310", []),
    ("24-06", "Дэн", "13.10", "W210", 5.35, (SX + 1.72, -0.95, U + 0.48), (SX + 1.37, -0.6, U + 0.02), 0,
     "на корточках на 2-й ступени марша, лицом к излому (BR-B: излом смотрит к проёму)", ["плита — оставшаяся часть"], "1310", []),
    ("24-07", "Дэн", "13.10", "W210", 5.35, (SX + 2.9, -1.1, zm(SX + 2.9) + 1.55), (SX + 1.06, -0.32, U + 0.25), 4,
     "стоя на марше, ниже стойки", ["хомут", "полоса (обрыв у хомута)", "лента на площадке"], "1310",
     [("behind", "лента на площадке", "хомут")]),
    ("24-08", "Дэн", "13.10, перед опечатыванием", "W210", 5.35, (20.5, -2.25, U + DAN_EYE), (20.5, -8.0, U + 0.9), 1.5,
     "стоя в дверях кабинета", [M(K, "стол"), M(K, "кресло"), M(K, "шкаф со стеклом"), M(K, "план эвакуации"),
                                M(K, "приставной столик"), M(K, "принтер"), M(K, "дорожная сумка")], "1310",
     [("left", M(K, "шкаф со стеклом")), ("right", M(K, "приставной столик"))]),
    ("24-09", "Дэн", "13.10", "W210", 5.35, (21.2, -7.3, U + 1.55), (22.6, -7.3, U + 1.0), 2,
     "стоя перед шкафом, 1,2 м", [M(K, "шкаф со стеклом")], "1310", []),
    ("24-10", "Дэн", "13.10", "W210", 5.35, (20.5, -6.7, U + 1.65), (20.5, -7.9, U + 0.75), 1,
     "стоя перед столом, сверху", [M(K, "стол")], "1310", []),
    ("24-11", "Дэн", "13.10, после опечатывания", "W210", 5.35, (20.5, 0.55, U + 1.6), (20.5, -1.75, U + 1.1), 2,
     "стоя в коридоре напротив двери", ["дверь кабинета (полотно)", "пломба", "лента на двери"], "1310o", []),
    ("22-01", "эксперт", "28.10, 10:20–13:05", "D300", 17, (17.3, 0.0, U + NEW_EYE), (22.5, 0.0, U + 1.1), 0,
     "стоя у поворота, 1,3 м в коридор (SP1-C)", ["дверь кабинета (полотно)", "дверь анкет (полотно)", "лента на площадке"], "2810",
     [("right", "дверь кабинета (полотно)"), ("left", "дверь анкет (полотно)")]),
    ("22-02", "эксперт", "28.10", "D300", 12, (SX + 0.25, 1.25, U + NEW_EYE), (SX + 2.6, -0.9, U - 0.8), 0,
     "стоя в северо-западном углу площадки", ["лента на площадке", "ступень5", "стойка1", "плита — оставшаяся часть"], "2810", []),
    ("22-03", "эксперт", "28.10", "D300", 60, (SX + 1.88, -0.86, U + 0.40), (SX + 1.37, -0.6, U + 0.02), 0,
     "на коленях на 2-й ступени марша, макро 0,7 м на излом (BR-B)", ["плита — оставшаяся часть"], "2810", []),
    ("22-04", "эксперт", "28.10", "D300", 35, (SX + 1.2, -1.25, U + 0.65), (SX + 1.9, -0.6, U + 0.3), 0,
     "на коленях у марша, 1,1 м", ["хомут", "полоса (обрыв у хомута)"], "2810", []),
    ("22-05", "эксперт", "28.10", "D300", 60, (SX + 0.95, -0.8, U + 0.45), (SX + 1.3, -0.38, U + 0.02), 0,
     "на коленях, макро 0,7 м", ["анкер", "~полоса (обрыв у хомута)"], "2810", []),
    ("22-06", "эксперт", "28.10", "D300", 60, (SX + 0.85, 0.0, U + 1.05), (SX + 0.86, 0.01, U), 0,
     "стоя над листом, камера вниз, 1 м", ["лист на площадке", "линейка у листа"], "2810", []),
    ("22-07", "эксперт", "28.10", "D300", 17, (SX + 1.75, 0.7, U + 1.25), (SX + 2.8, 0.9, 0.0), 0,
     "у края проёма, камера на вытянутых руках над проёмом, вниз", ["стойка с куском поручня", "пятно", "обломок плиты"], "2810", []),
    ("22-08", "эксперт", "28.10", "D300", 17, (32.7, -0.25, NEW_EYE), (25.5, 0.9, 1.0), 0,
     "стоя у низа марша, на запад", ["дверь узла (полотно)", "пятно", "стойка с куском поручня"], "2810", []),
    ("22-09", "эксперт", "28.10", "D300", 35, (29.9, -0.15, NEW_EYE), (29.6, 1.2, 0.05), 0,
     "стоя, 1,9 м", ["стойка с куском поручня", "кусок поручня"], "2810", []),
    ("22-10", "эксперт", "28.10", "D300", 60, (28.27, 0.75, 0.85), (28.27, 1.34, 0.02), 0,
     "на коленях, макро", ["обломок плиты"], "2810", []),
    ("22-11", "эксперт", "28.10", "D300", 35, (29.48, 0.09, 1.35), (29.49, 0.09, 0.0), 0,
     "стоя над пятном, камера вниз", ["пятно", "линейка у пятна"], "2810", []),
    ("22-12", "эксперт", "28.10", "D300", 17, (32.75, -1.05, NEW_EYE), (SX + 2.5, -1.05, 2.6), 0,
     "стоя у низа марша, вверх", ["ступень0", "ступень12", "стойка марша у угла"], "2810", []),
    ("39-1", "эксперт", "28.10, 16:00", "D300", 12, (-18.45, -3.2, U + NEW_EYE), (-24.5, -2.2, U + 0.9), 0,
     "стоя в дверях", [M(MK, "кушетка"), M(MK, "стол медика"), M(MK, "стеклянный шкаф"), M(MK, "щит ключей"), M(MK, "копир")],
     "2810", []),
    ("39-2", "эксперт", "28.10", "D300", 35, (-22.55, -1.75, U + 1.15), (-22.55, -0.5, U + 1.0), 0,
     "стоя у шкафа, 1,3 м", [M(MK, "стеклянный шкаф")], "2810", []),
    ("39-3", "эксперт", "28.10", "D300", 60, (-24.2, -2.88, U + 1.55), (-24.21, -2.88, U + 0.78), 0,
     "над столом, коробки выложены, камера вниз", ["коробки HealthWay"], "2810", []),
    ("39-4", "эксперт", "28.10", "D300", 35, (-22.55, -1.8, U + 1.85), (-22.55, -0.5, U + 1.7), 0,
     "стоя у шкафа, верхняя полка", ["~" + M(MK, "стеклянный шкаф")], "2810", []),
    ("39-5", "эксперт", "28.10", "D300", 35, (-20.35, 0.88, U + 1.6), (-20.35, -0.31, U + 1.55), 0,   # v3 сдвигает на щит (cam_shift): 1,2 м перед ним на южной стене
     "стоя перед щитом, 1,2 м", [M(MK, "щит ключей")], "2810", []),
    ("39-6", "эксперт", "28.10", "D300", 24, (-22.6, -2.8, U + 1.7), (-24.1, -2.8, U + 0.8), 0,
     "стоя перед столом", [M(MK, "стол медика")], "2810", []),
    ("50-1", "эксперт", "28.10", "D300", 17, (27.0, -6.6, NEW_EYE), (31.7, -4.9, 1.0), 0,
     "стоя у двери поста", [M(RP, "стойка приёмника"), M(RP, "переговорное устройство"), M(RP, "стол оператора")], "2810", []),
    ("50-2", "эксперт", "28.10", "D300", 60, (31.25, -3.0, 1.4), (31.25, -2.35, 1.3), 0,
     "стоя у стойки, табличка, 0,65 м", ["табличка на стойке"], "2810", []),
  ]

def _floor_at(x, y, z):
    if SX + 1.5 <= x <= SX + 5.95 and -1.5 <= y <= -0.3: return zm(x)     # стоит на марше (или держит камеру за поручнем)
    return U if z >= U else 0.0

def _set_state(state):
    vis = {"mass_fly", "floors", "frames", "stair", "fly_extra", "furn", "fixtures"} | STATES[state]
    if state == "intact": vis.add("stair_intact")
    def walk(lc):
        for ch in lc.children:
            ch.exclude = ch.name not in vis
            walk(ch)
    walk(bpy.context.view_layer.layer_collection)
    for n, c in COL.items(): c.hide_render = n not in vis

def _objs(prefix):
    return [o for o in bpy.context.view_layer.objects if o.type == "MESH" and (o.name == prefix or o.name.startswith(prefix + ".") or
            (prefix.startswith("fr_") and o.name.startswith(prefix)))]

def _vis(sc, dg, cam, obs):
    from bpy_extras.object_utils import world_to_camera_view
    o0 = cam.matrix_world.translation
    pts_all, seen, xs, zs, cseen = 0, 0, [], [], False
    for ob in obs:
        corners = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        ctr = sum(corners, Vector()) / 8
        lo = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
        hi = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
        g = (0.1, 0.5, 0.9)   # сетка 3 × 3 × 3 внутри объёма: крупный предмет, больше кадра, тоже засчитывается
        pts = [Vector((lo.x + (hi.x - lo.x) * a, lo.y + (hi.y - lo.y) * b, lo.z + (hi.z - lo.z) * c)) for a in g for b in g for c in g]
        for k, p in enumerate(pts):
            pts_all += 1
            co = world_to_camera_view(sc, cam, p)
            if not (0 <= co.x <= 1 and 0 <= co.y <= 1 and co.z > 0): continue
            d = p - o0; dist = d.length
            hit, loc, _n, _i, hob, _m = sc.ray_cast(dg, o0, d.normalized(), distance=dist)
            if hit and hob.name != ob.name and (loc - o0).length < dist - 0.04: continue
            seen += 1
            if k == 13: cseen = True
        c = world_to_camera_view(sc, cam, ctr); xs.append(c.x); zs.append(c.z)
    return seen + (100 if cseen else 0), pts_all, (sum(xs) / len(xs) if xs else None), (min(zs) if zs else None)

def render_case_cams():
    from mathutils import Quaternion
    import math
    build_case_props()
    sc = bpy.context.scene
    d_out = os.path.join(OUT, "cams"); os.makedirs(d_out, exist_ok=True)
    try: sc.render.image_settings.media_type = "IMAGE"
    except Exception: pass
    sc.render.image_settings.file_format = "JPEG"
    c = cam("cam_case"); c.data.type = "PERSP"; c.data.clip_start = 0.02; c.data.sensor_fit = "HORIZONTAL"
    rep, out = [], []
    for cid, who, when, dev, lens, pos, tgt, roll, pose, req, state, rel in case_cams():
        sw, (w, h), devname, crop = DEV[dev]
        setup_render(w, h)
        _set_state(state)
        c.data.sensor_width = sw; c.data.lens = lens
        p, t = Vector(pos), Vector(tgt)
        c.location = p
        q = (t - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(roll))
        c.rotation_mode = "QUATERNION"; c.rotation_quaternion = q
        c.data.dof.focus_distance = (t - p).length
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); dg.update()
        hfov = math.degrees(2 * math.atan(sw / 2 / lens)); eq = lens * crop
        res, cx, cz = [], {}, {}
        for name in req:
            part = name.startswith("~"); name = name.lstrip("~")
            obs = _objs(name)
            if not obs: res.append((name, "нет объекта", 0, 0)); continue
            seen, tot, x, z = _vis(sc, dg, c, obs)
            cen = seen >= 100; seen %= 100
            cx[name], cz[name] = x, z
            st = "видно" if (seen >= 4 or cen or (part and seen)) else ("краем" if seen else "НЕ ВИДНО")
            res.append((name, st, seen, tot))
        rel_res = []
        for r in rel:
            k, a = r[0], r[1]
            if a not in cx:
                obs = _objs(a); _s, _t, cx[a], cz[a] = _vis(sc, dg, c, obs) if obs else (0, 0, None, None)
            b = r[2] if len(r) > 2 else None
            if b and b not in cx:
                obs = _objs(b); _s, _t, cx[b], cz[b] = _vis(sc, dg, c, obs) if obs else (0, 0, None, None)
            ok = {"right": lambda: cx[a] > 0.5, "left": lambda: cx[a] < 0.5, "left_of": lambda: cx[a] < cx[b],
                  "right_of": lambda: cx[a] > cx[b], "behind": lambda: cz[a] > cz[b]}[k]()
            rel_res.append((k, a, b, bool(ok)))
        sc.render.filepath = os.path.join(d_out, f"{cid}.jpg")
        bpy.ops.render.render(write_still=True)
        bad = [r for r in res if r[1] != "видно"] + [r for r in rel_res if not r[3]]
        out.append({"id": cid, "who": who, "when": when, "dev": dev, "devname": devname, "lens": lens, "eq": round(eq),
                    "hfov": round(hfov), "pos": pos, "tgt": tgt, "roll": roll, "pose": pose,
                    "cam_h": round(pos[2] - _floor_at(*pos), 2), "floor": round(_floor_at(*pos), 2),
                    "dist": round((t - p).length, 2), "lvl": "up" if pos[2] >= U else "low",
                    "req": res, "rel": rel_res, "ok": not bad})
        rep.append(f"{cid:7} {who:9} {dev} {lens:>5} мм ({round(eq)} мм экв., {round(hfov)}°)  {pose}; до цели {(t - p).length:.1f} м  -> "
                   + ("ВСЁ ВИДНО" if not bad else "ПРОБЛЕМА"))
        for r in res: rep.append(f"          {r[1]:12} {r[0]}  ({r[2]}/{r[3]})")
        for r in rel_res: rep.append(f"          {'да ' if r[3] else 'НЕТ'} {r[0]} {r[1]}" + (f" / {r[2]}" if r[2] else ""))
    _set_state("intact")
    open(os.path.join(OUT, "cams_report.txt"), "w", encoding="utf-8").write(chr(10).join(rep))
    json.dump(out, open(os.path.join(OUT, "cams.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(chr(10).join(rep))

# ---------- main ----------
def main():
    if "v2" in ARGS or "v21" in ARGS:
        apply_v2()
    if "v21" in ARGS:
        apply_v21()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    if "v21" in ARGS: furniture_v21()
    route_report(); geom_check()
    # раскладка для подписей и схем (до построения, чтобы работало и с ключом check)
    json.dump({"spaces": [s[:7] for s in SPACES] + [TUNNEL + ("out",)], "masses": MASSES, "voids": VOIDS, "sx": SX,
               "doors": DOORS, "furn": [f[:8] for f in FURN]},
              open(os.path.join(OUT, "layout.json"), "w", encoding="utf-8"), ensure_ascii=False)
    if "check" in ARGS: return
    build("plan"); build("fly")
    for m in list(COL["mass_plan"].objects) + list(COL["mass_fly"].objects):
        apply_mod(m)
    for name in ("cut_plan", "cut_fly"):
        for o in list(COL[name].objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(COL.pop(name))
    build_floors_and_frames(); build_east_stair(); build_ceilings_fly(); build_furniture()
    if "v21" in ARGS: build_fixtures_v21(); build_shaft_details()
    for name, lvl, x0, x1, y0, y1 in MASSES:
        pass  # объём и так сплошной; подпись — на плане
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "bunker_blockout_v1.blend"))
    if "plan" in ARGS: render_plan()
    if "axo" in ARGS: render_axo()
    if "fly" in ARGS: render_fly()
    if "doors" in ARGS: render_doors()
    if "rooms" in ARGS: render_rooms()
    if "cams" in ARGS: render_case_cams()
    print("DONE")

main()
