"""BR-B (автор 08.12): место поломки восточной лестницы подробно — форма в 3D, фактура за генерацией.

По канону и материалам дела (01 «Лестница», A-173, A-281; 22 протокол; 23 заключение; L905 кадры 6–7; L912 кадры 3–6, 10):
  - литая плита угловой стойки расколота на две части по старой трещине через гнездо: внутренняя половина на двух
    анкерах на площадке, наружная — у подножия; края обеих половин — одна линия (их можно сложить);
  - излом на большей части окислен, с наплывами ржавчины; свежий светлый излом — по кромке, около 15 % сечения (23);
  - головки старых анкеров окрашены серой краской, краска цела (L905, кадр 6);
  - полоса временного крепления срезана у хомута: край ровный, кромка отогнута в сторону проёма (L905, кадр 7);
    анкер полосы в полу цел, краска на головке не повреждена (L912, кадры 4–5);
  - верхняя половина листа: текстом вверх, рваный край к проёму, 0,6 м от края (22; L912, кадр 6).
Ничего сверх этого: ни царапин, ни следов инструмента, ни лишних сколов (P-1).

Координаты — пространство blockout (до переноса в кольцо: run_mapped переносит всё новое)."""
import json
import math
import os
import random

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

U = 4.0
PL_H, SO_RI, SO_RO, SO_H = 0.02, 0.028, 0.042, 0.06        # плита 220 × 220 × 20; гнездо Ø84/Ø56, 60 над плитой
FRESH_V = 0.064                                            # свежий излом — северная кромка, v > 0,064 (≈ 15 % сечения)
NEW = []                                                   # имена построенного здесь — для проверки пересечений


def _c(B, h):
    return B["hexc"](h)


def mesh(B, name, verts, faces, color, col):
    for o in [o for o in bpy.data.objects if o.name == name]:
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    ob = bpy.data.objects.new(name, me); ob.color = color; B["coll"](col).objects.link(ob)
    NEW.append(ob.name)
    return ob


def prism(B, name, poly, z0, z1, color, col, xf=None):
    """Призма по многоугольнику (против часовой) от z0 до z1; xf(x, y, z) -> точка мира."""
    xf = xf or (lambda x, y, z: (x, y, z))
    n = len(poly)
    vs = [xf(x, y, z0) for x, y in poly] + [xf(x, y, z1) for x, y in poly]
    fs = [list(range(n))[::-1], list(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh(B, name, vs, fs, color, col)


def ribbon(B, name, pts, z0, z1, color, col, xf):
    """Вертикальная лента по ломаной pts (x, y) — окраска грани излома."""
    vs = [xf(x, y, z0) for x, y in pts] + [xf(x, y, z1) for x, y in pts]
    n = len(pts)
    fs = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    return mesh(B, name, vs, fs, color, col)


def hexagon(r, cx, cy, rot=0.0):
    return [(cx + r * math.cos(rot + k * math.pi / 3), cy + r * math.sin(rot + k * math.pi / 3)) for k in range(6)]


def disc(r, cx, cy, n=16):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ------------------------------------------------------------------ линия излома (одна на обе половины)
def crack_line():
    """(u, v) от южной кромки (v = −0,11) к северной (+0,11); u — от оси гнезда к проёму. Старая трещина шла от анкера
    к гнезду (A-173), дальше через гнездо; последний участок у северной кромки — свежий (23)."""
    rng = random.Random(1310)
    pts, walk = [], 0.0
    n = 72
    for i in range(n + 1):
        v = -0.11 + 0.22 * i / n
        if v < -SO_RO:
            base = -0.024 + (v + 0.11) / (0.11 - SO_RO) * 0.021
        elif v <= SO_RO:
            base = -0.003 + (v + SO_RO) / (2 * SO_RO) * 0.007
        else:
            base = 0.004 + (v - SO_RO) / (0.11 - SO_RO) * 0.010
        walk = walk * 0.72 + rng.uniform(-0.0013, 0.0013)
        jag = rng.uniform(-0.0004, 0.0004) * (1.8 if v > FRESH_V else 1.0)   # свежий — зернистее, старый — глаже
        pts.append((base + walk + jag, v))
    return pts


def _cross_r(crack, r, top):
    """Точка линии излома на окружности радиуса r (верхняя или нижняя) — угол разлома гнезда."""
    best = min((p for p in crack if (p[1] > 0) == top), key=lambda p: abs(math.hypot(*p) - r))
    return math.atan2(best[1], best[0])


def half_shapes(crack, inner):
    """Контур половины плиты, половина гнезда (кольцо), участки грани излома."""
    if inner:
        poly = [(-0.11, -0.11)] + crack + [(-0.11, 0.11)]
    else:
        poly = [(0.11, -0.11), (0.11, 0.11)] + crack[::-1]
    a_top, a_bot = _cross_r(crack, (SO_RI + SO_RO) / 2, True), _cross_r(crack, (SO_RI + SO_RO) / 2, False)
    if inner:
        a0, a1 = a_top, a_bot + 2 * math.pi
    else:
        a0, a1 = a_bot, a_top
    A = [a0 + (a1 - a0) * k / 20 for k in range(21)]
    ring = [(SO_RO * math.cos(a), SO_RO * math.sin(a)) for a in A] + [(SO_RI * math.cos(a), SO_RI * math.sin(a)) for a in A[::-1]]
    old = [p for p in crack if p[1] <= FRESH_V]
    fresh = [p for p in crack if p[1] >= FRESH_V - 0.004]
    ends = [[(SO_RI * math.cos(a), SO_RI * math.sin(a)), (SO_RO * math.cos(a), SO_RO * math.sin(a))] for a in (a0, a1)]
    return poly, ring, old, fresh, ends


def rust_runs(crack, inner, seed):
    """Наплывы ржавчины: тонкая неровная кайма по верхней кромке старой трещины (L905: «с наплывами ржавчины»);
    на гнезде и на свежем участке — нет. Сам излом окрашен целиком (лента), его фактура — генерацией."""
    rng = random.Random(seed)
    sgn = -1 if inner else 1
    segs, cur = [], []
    for u, v in crack:
        if v <= FRESH_V - 0.006 and abs(v) > SO_RO + 0.004:
            cur.append((u, v))
        elif cur:
            segs.append(cur); cur = []
    if cur: segs.append(cur)
    out = []
    for sg in segs:
        if len(sg) < 3: continue
        a = [(u + sgn * 0.0007, v) for u, v in sg]
        b = [(u + sgn * (0.0016 + 0.0024 * rng.random()), v) for u, v in sg]
        poly = a + b[::-1]
        out.append(poly if not inner else poly[::-1])
    return out


def build_plate_half(B, name, inner, xf, col):
    """Половина плиты с гнездом, гранью излома, ржавчиной и окрашенными анкерами. xf — из системы плиты (u, v, h) в мир."""
    CAST, RUST = B["CAST"], B["RUST"]
    FRESHC, RUNC, PAINT = _c(B, "#cfcfca"), _c(B, "#5e3a26"), _c(B, "#85878a")
    crack = crack_line()
    poly, ring, old, fresh, ends = half_shapes(crack, inner)
    prism(B, name, poly, 0.0, PL_H, CAST, col, xf)
    prism(B, name + ".гнездо", ring, PL_H, PL_H + SO_H, CAST, col, xf)
    off = 0.0004 * (1 if inner else -1)                     # окраска излома — на волос снаружи грани
    sh = lambda ps: [(u + off, v) for u, v in ps]
    ribbon(B, name + ".излом старый", sh(old), 0.0, PL_H, RUST, col, xf)
    ribbon(B, name + ".излом свежий", sh(fresh), 0.0, PL_H, FRESHC, col, xf)
    for k, e in enumerate(ends):
        a = math.atan2(e[0][1], e[0][0]); t = (-math.sin(a), math.cos(a))
        s = 0.0004 * (-1 if k == 0 else 1)                  # начало дуги — наружу к меньшему углу, конец — к большему
        e2 = [(x + t[0] * s, y + t[1] * s) for x, y in e]
        ribbon(B, f"{name}.излом гнезда {k}", e2, PL_H, PL_H + SO_H, RUST, col, xf)
    for k, blob in enumerate(rust_runs(crack, inner, 7 if inner else 7)):
        prism(B, f"{name}.ржавчина {k}", blob, PL_H, PL_H + 0.0003, RUNC, col, xf)
    us = (-0.075,) if inner else (0.075,)
    for u in us:
        for v in (-0.075, 0.075):
            prism(B, f"{name}.шайба {v:+.3f}", disc(0.017, u, v), PL_H, PL_H + 0.003, PAINT, col, xf)
            prism(B, f"{name}.анкер {v:+.3f}", hexagon(0.0135, u, v, 0.2 + v), PL_H + 0.003, PL_H + 0.013, PAINT, col, xf)
    return crack


# ------------------------------------------------------------------ лист
SHEET_W = 0.210


def tear_edge():
    """Рваный край верхней половины: t(s) — расстояние от верха листа, s — поперёк (0 … 0,21). Рывок: край косой,
    с одним крупным «языком» и мелкой бахромой. Тот же профиль — у нижней половины (Ник), сохраняется в JSON."""
    rng = random.Random(851)
    pts, walk = [], 0.0
    n = 84
    for i in range(n + 1):
        s = SHEET_W * i / n
        base = 0.138 + 0.022 * s / SHEET_W
        tongue = 0.006 * math.exp(-((s - 0.128) / 0.014) ** 2)          # язык, оторванный по волокну
        walk = walk * 0.8 + rng.uniform(-0.0009, 0.0009)
        pts.append((s, base + tongue + walk + rng.uniform(-0.0004, 0.0004)))
    return pts


def build_sheet(B, x0, yc, rot_deg, col):
    """Верх листа — к западу (x0), рваный край — к востоку, к проёму. Лёгкий подъём у рваного края и одного угла."""
    white, ink, head = _c(B, "#ecebe6"), _c(B, "#b9b8b2"), _c(B, "#8f8e89")
    edge = tear_edge()
    ca, sa = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    T = {round(s, 6): t for s, t in edge}

    def z_of(s, t, te):
        lift = 0.0035 * max(0.0, (t - (te - 0.022)) / 0.022) ** 2          # край приподнят после рывка
        corner = 0.0025 * max(0.0, 1 - math.hypot(s - SHEET_W, t) / 0.05) ** 2
        return U + 0.0012 + lift + corner

    def W(s, t, dz=0.0, te=None):
        te = te if te is not None else _te(s)
        lx, ly = t, s - SHEET_W / 2
        return (x0 + lx * ca - ly * sa, yc + lx * sa + ly * ca, z_of(s, t, te) + dz)

    def _te(s):
        i = min(range(len(edge)), key=lambda k: abs(edge[k][0] - s))
        return edge[i][1]

    fr = (0.0, 0.25, 0.5, 0.7, 0.82, 0.9, 0.95, 1.0)
    vs, fs, n = [], [], len(edge)
    for s, te in edge:
        for f in fr:
            vs.append(W(s, te * f, 0.0, te))
    m = len(fr)
    for i in range(n - 1):
        for j in range(m - 1):
            a = i * m + j
            fs.append((a, a + m, a + m + 1, a + 1))
    mesh(B, "лист на площадке", vs, fs, white, col)
    # шапка и строки — не текст, а места текста: генерация пишет нечитаемо, текст — вёрсткой (design/CLAUDE.md)
    rows = [("шапка", 0.018, 0.025, 0.075, 0.0055, head), ("шапка 2", 0.027, 0.025, 0.110, 0.0022, ink)]
    t = 0.045
    k = 0
    while t < 0.165:
        right = SHEET_W - 0.022 - (0.05 if k % 5 == 4 else 0.0)
        rows.append((f"строка {k}", t, 0.025, right, 0.0018, ink))
        t += 0.0058; k += 1
    for nm, tr, s0, s1, h, colr in rows:
        segs, cur = [], []
        for i in range(61):
            s = s0 + (s1 - s0) * i / 60
            ok = tr + h + 0.0015 < _te(s)
            if ok: cur.append(s)
            elif cur: segs.append(cur); cur = []
        if cur: segs.append(cur)
        for q, sg in enumerate(segs):
            if len(sg) < 2: continue
            vv = [W(s, tr, 0.00025) for s in sg] + [W(s, tr + h, 0.00025) for s in sg[::-1]]
            mesh(B, f"лист на площадке.{nm}.{q}", vv, [list(range(len(vv)))], colr, col)
    return edge


# ------------------------------------------------------------------ хомут, полоса, анкер полосы
def build_clamp(B, XM, ZC, col):
    """Хомут Дэна (день 3) на стойке марша: две полукольцевые половины, ушки на болтах; западная пара ушек длиннее —
    в ней зажат конец полосы (болт через полосу)."""
    STEEL, BOLT = B["STEEL"], _c(B, "#8d9092")
    cy = -0.6
    for nm, a0, a1 in (("северная", 0.0, math.pi), ("южная", math.pi, 2 * math.pi)):
        A = [a0 + (a1 - a0) * k / 16 for k in range(17)]
        ring = [(XM + 0.0265 * math.cos(a), cy + 0.0265 * math.sin(a)) for a in A] + \
               [(XM + 0.0228 * math.cos(a), cy + 0.0228 * math.sin(a)) for a in A[::-1]]
        prism(B, f"хомут.{nm}", ring, ZC - 0.02, ZC + 0.02, STEEL, col)
    main = None
    for side, x_in, x_out in (("запад", XM - 0.0255, XM - 0.088), ("восток", XM + 0.0255, XM + 0.05)):
        for k, (y0, y1) in enumerate(((cy + 0.0015, cy + 0.0055), (cy - 0.0055, cy - 0.0015))):
            ob = B["box"](f"хомут.ухо {side} {k}", min(x_in, x_out), max(x_in, x_out), y0, y1, ZC - 0.02, ZC + 0.02,
                          color=STEEL, col=col)
            NEW.append(ob.name)
    for nm, x in (("хомут", XM + 0.04), ("хомут.болт полосы", XM - 0.075), ("хомут.болт", XM - 0.04)):
        ob = B["cyl"](nm, (x, cy - 0.013, ZC), (x, cy + 0.013, ZC), 0.004, BOLT, col); NEW.append(ob.name)
        if main is None: main = ob
        for s, yy in (("гайка", cy + 0.0055), ("головка", cy - 0.0055)):
            y0, y1 = (yy, yy + 0.005) if yy > cy else (yy - 0.005, yy)
            ob = B["box"](f"хомут.{s} {x - XM:+.3f}", x - 0.0055, x + 0.0055, y0, y1, ZC - 0.0055, ZC + 0.0055,
                          color=BOLT, col=col); NEW.append(ob.name)


def lug_point(XM, ZC):
    return Vector((XM - 0.075, -0.6, ZC))


def build_anchor(B, ANK, col):
    """Анкер полосы у края площадки: шайба и окрашенная головка поверх конца полосы (L912, кадры 4–5)."""
    PAINT = _c(B, "#85878a")
    ax, ay = ANK[0], ANK[1]
    prism(B, "анкер", hexagon(0.0115, ax, ay, 0.4), U + 0.0055, U + 0.0145, PAINT, col)
    prism(B, "анкер.шайба", disc(0.016, ax, ay), U + 0.003, U + 0.0055, PAINT, col)


def _strap(B, name, p0, p1, w, t, color, col, up=(0, 0, 1)):
    ob = B["strap"](name, tuple(p0), tuple(p1), w, t, color, col, up=up); NEW.append(ob.name)
    return ob


def build_strap_intact(B, XM, ZC, ANK):
    """До 13.10: от ушка хомута вниз к полу, у анкера — плашмя под шайбой."""
    STEEL = B["STEEL"]
    L = lug_point(XM, ZC); A = Vector((ANK[0], ANK[1], U + 0.0015))
    h = Vector((L.x - A.x, L.y - A.y, 0)).normalized()
    bend = A + h * 0.09
    d0 = bend - L; out = L + Vector((d0.x, 0, d0.z)).normalized() * 0.02     # из зазора ушек — прямо, потом к полу
    _strap(B, "полоса стяжки", out, bend, 0.04, 0.003, STEEL, "stair_intact")
    _strap(B, "полоса стяжки.в ушке", L, out, 0.04, 0.003, STEEL, "stair_intact", up=(0, 1, 0))
    _strap(B, "полоса стяжки.низ", bend, A - h * 0.02, 0.04, 0.003, STEEL, "stair_intact")


def build_strap_after(B, XM, ZC, ANK, col):
    """13.10 и позже: огрызок в ушке со срезом и отогнутой к проёму кромкой; остаток — от анкера по полу, конец загнут."""
    STEEL, FRESHC = B["STEEL"], _c(B, "#d4d4cf")
    L = lug_point(XM, ZC); A = Vector((ANK[0], ANK[1], U + 0.0015))
    d = A - L; d = Vector((d.x, 0, d.z)).normalized(); y = Vector((0, 1, 0))   # в зазоре ушек — без ухода вбок
    p1 = L + d * 0.024
    _strap(B, "полоса (обрыв у хомута)", L, p1, 0.04, 0.003, STEEL, col, up=(0, 1, 0))
    ang = math.radians(35)
    dl = (d * math.cos(ang) + y * math.sin(ang)).normalized()
    ul = (y * math.cos(ang) - d * math.sin(ang)).normalized()
    p2 = p1 + dl * 0.009
    _strap(B, "полоса (обрыв у хомута).кромка", p1, p2, 0.04, 0.003, STEEL, col, up=tuple(ul))
    _strap(B, "полоса (обрыв у хомута).срез", p2, p2 + dl * 0.0006, 0.0402, 0.0032, FRESHC, col, up=tuple(ul))
    # остаток: от анкера плашмя, затем загиб над кромкой площадки (как было), конец — ровный срез
    mid = Vector((ANK[0] + 0.07, ANK[1] - 0.16, U + 0.0015))
    hA = (mid - A).normalized()
    _strap(B, "полоса (обрыв у хомута).остаток", A - hA * 0.02, mid, 0.04, 0.003, STEEL, col)
    end = Vector((mid.x + 0.32, mid.y - 0.05, mid.z + 0.06))
    _strap(B, "полоса (обрыв у хомута).загиб", mid, end, 0.04, 0.003, STEEL, col)
    de = (end - mid).normalized()
    _strap(B, "полоса (обрыв у хомута).срез остатка", end, end + de * 0.0006, 0.0402, 0.0032, FRESHC, col)


# ------------------------------------------------------------------ сборка
STAIR_OLD = ("хомут", "ушко хомута", "анкер", "полоса стяжки")
PROPS_OLD = ("плита — оставшаяся часть", "излом старый", "излом свежий", "анкер внутренней половины", "обломок плиты",
             "полоса (обрыв у хомута)", "лист на площадке", "конец поручня свисает",
             "лента на площадке", "линейка у листа", "линейка у пятна")


def _remove(names):
    for o in list(bpy.data.objects):
        if any(o.name == n or o.name.startswith(n + ".") or (n.endswith("половины") and o.name.startswith(n)) for n in names):
            bpy.data.objects.remove(o, do_unlink=True)


def remove_stair_old():
    _remove(STAIR_OLD)


def build_stair(B):
    """Части, что стоят во всех состояниях: хомут и анкер (с дня 3), полоса целиком — только «до 13.10»."""
    XL, XM, ZS, ZC, ANK = B["_corner"]()
    build_clamp(B, XM, ZC, "stair")
    build_anchor(B, ANK, "stair")
    build_strap_intact(B, XM, ZC, ANK)


def remove_props_old():
    _remove(PROPS_OLD)


def build_props(B, out_dir=None):
    XL, XM, ZS, ZC, ANK = B["_corner"]()
    SX = B["SX"]
    R2 = "case_after"
    # внутренняя половина — на месте, ось гнезда (XL, −0,6)
    up = lambda u, v, h: (XL + u, -0.6 + v, U + h)
    crack = build_plate_half(B, "плита — оставшаяся часть", True, up, R2)
    # наружная половина — у подножия, у стены шахты рядом со стойкой (22), лежит лицом вверх, повёрнута
    # изломом к югу — к камере 22-10 (лежит так, как упала: лицом вверх)
    th = math.radians(84.0); c, s = math.cos(th), math.sin(th); cx, cy = 28.205, 1.37
    foot = lambda u, v, h: (cx + (u - 0.05) * c - v * s, cy + (u - 0.05) * s + v * c, h)
    build_plate_half(B, "обломок плиты", False, foot, R2)
    # лист: верх к западу, рваный край к проёму, ~0,6 м от края площадки
    edge = build_sheet(B, SX + 0.75, 0.09, 6.0, R2)
    build_strap_after(B, XM, ZC, ANK, R2)
    # конец поручня марша вышел из гнезда угловой стойки и висит с верха стойки марша (22); раньше проходил сквозь
    # хомут — отведён к маршу, чтобы висел снаружи ушек
    ob = B["cyl"]("конец поручня свисает", (XM, -0.6, ZS + 1.0), (XM - 0.12, -0.745, ZS + 0.27), 0.022, B["RAIL"], R2)
    NEW.append(ob.name)
    # лента Дэна (TP-B): завязана на стойке марша снаружи — конец у поверхности стойки, а не в её оси
    p0, p1 = Vector((XL, 0.8, U + 0.97)), Vector((XM, -0.6 + 0.046, U + 0.55))
    ob = B["cyl"]("лента на площадке", tuple(p0), tuple(p1), 0.02, _c(B, "#d9c23a"), R2); NEW.append(ob.name)
    n = int((p1 - p0).length / B["TAPE_STEP"])
    for i in range(0, n, 2):
        a, b = p0 + (p1 - p0) * (i / n), p0 + (p1 - p0) * ((i + 1) / n)
        ob = B["cyl"](f"лента на площадке.полоса {i // 2}", tuple(a), tuple(b), 0.0205, B["TAPE_BLACK"], R2)
        NEW.append(ob.name)
    build_bureau_marks(B, SX, XL)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        json.dump({"crack_uv_m": crack, "tear_edge_s_t_m": edge,
                   "note": "BR-B: линия излома плиты (u к проёму от оси гнезда, v с юга на север) и рваный край листа "
                           "(s поперёк листа, t от верха); нижняя половина листа (Ник, обгоревшая) — тот же профиль"},
                  open(os.path.join(out_dir, "break_profiles.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ приметы бюро 28.10 (MK-B, автор 08.12)
def tent(B, name, x, y, z, rot_deg, col, w=0.085, d=0.06, h=0.085):
    """Указатель-«домик»: две наклонные грани, пустые (номер — вёрсткой); ставит бюро, у Дэна (13.10) их нет."""
    YEL = _c(B, "#e2b51c")
    ca, sa = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    P = lambda u, v, h_: (x + u * ca - v * sa, y + u * sa + v * ca, z + h_)
    t = 0.002
    vs, fs = [], []
    for sgn in (1, -1):                                       # две грани, каждая — тонкая пластина
        k = len(vs)
        for (u, v, hh) in ((-w / 2, sgn * d / 2, 0), (w / 2, sgn * d / 2, 0), (w / 2, sgn * 0.002, h), (-w / 2, sgn * 0.002, h)):
            vs.append(P(u, v, hh))
        for (u, v, hh) in ((-w / 2, sgn * (d / 2 - t), 0), (w / 2, sgn * (d / 2 - t), 0), (w / 2, sgn * (0.002 - t * 0.3), h - t),
                           (-w / 2, sgn * (0.002 - t * 0.3), h - t)):
            vs.append(P(u, v, hh))
        fs += [(k, k + 1, k + 2, k + 3), (k + 7, k + 6, k + 5, k + 4), (k, k + 4, k + 5, k + 1), (k + 1, k + 5, k + 6, k + 2),
               (k + 2, k + 6, k + 7, k + 3), (k + 3, k + 7, k + 4, k)]
    return mesh(B, name, vs, fs, YEL, col)


def build_bureau_marks(B, SX, XL):
    """Четыре указателя по темам (а не по деталям) и стальные линейки вместо жёлтых полосок."""
    RS, STEELR = "case_2810", _c(B, "#b9bdc1")
    hx, hy = B["HEAD"]
    tent(B, "указатель 1 (ограждение у угла)", SX + 1.02, -0.20, U + 0.0005, 60, RS)   # вне кадров 22-05, 22-04
    tent(B, "указатель 2 (лист)", SX + 0.66, 0.27, U + 0.0005, 15, RS)
    tent(B, "указатель 3 (упавшее ограждение)", 28.47, 1.02, 0.0005, 10, RS)
    tent(B, "указатель 4 (пятно)", hx - 0.45, hy + 0.32, 0.0005, -20, RS)
    for nm, x0, x1, y0, y1, z in (("линейка у листа", SX + 0.70, SX + 1.00, -0.066, -0.040, U),
                                  ("линейка у пятна", hx - 0.30, hx, hy - 0.24, hy - 0.214, 0.0)):
        ob = B["box"](nm, x0, x1, y0, y1, z + 0.0012, z + 0.0024, color=STEELR, col=RS); NEW.append(ob.name)


# ------------------------------------------------------------------ проверка: ничего не проходит сквозь
def _family(n):
    return n.split(".")[0]


ALLOW = {("хомут", "стойка марша у угла"), ("хомут", "полоса (обрыв у хомута)"), ("хомут", "полоса стяжки"),
         ("анкер", "полоса стяжки"), ("анкер", "полоса (обрыв у хомута)"),
         ("плита — оставшаяся часть", "Площадка"), ("анкер", "Площадка"), ("полоса стяжки", "Площадка"),
         ("полоса (обрыв у хомута)", "Площадка"), ("лист на площадке", "Площадка"),
         ("конец поручня свисает", "стойка марша у угла"),
         ("конец поручня свисает", "поручень марша"),
         ("указатель 1 (ограждение у угла)", "Площадка"), ("указатель 2 (лист)", "Площадка"),
         ("линейка у листа", "Площадка"), ("лента на площадке", "стойка1"),
         ("лента на площадке", "стойка марша у угла")}


def _bvh(ob, dg):
    ev = ob.evaluated_get(dg); me = ev.to_mesh()
    mw = ob.matrix_world
    vs = [mw @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(vs, fs, epsilon=0.0) if fs else None


def _states(ob):
    return {c.name for c in ob.users_collection}


def check():
    dg = bpy.context.evaluated_depsgraph_get()
    mine = [bpy.data.objects[n] for n in NEW if n in bpy.data.objects]
    names = {o.name for o in mine}
    others = [o for o in bpy.context.view_layer.objects if o.type == "MESH" and o.name not in names]
    bad = set()
    cache = {}

    def bb(o):
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        return Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))), \
               Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs)))

    def get(o):
        if o.name not in cache: cache[o.name] = _bvh(o, dg)
        return cache[o.name]

    for a in mine:
        la, ha = bb(a)
        for b in mine + others:
            if b is a or _family(a.name) == _family(b.name): continue
            fa, fb = _family(a.name), _family(b.name)
            if (fa, fb) in ALLOW or (fb, fa) in ALLOW: continue
            sa, sb = _states(a), _states(b)
            if ("stair_intact" in sa and any(s.startswith("case_") for s in sb)) or \
               ("stair_intact" in sb and any(s.startswith("case_") for s in sa)): continue
            if any(s.startswith(("mass_", "cut")) for s in sb) or "floors" in sb: continue
            lb, hb = bb(b)
            if any(ha[i] < lb[i] or hb[i] < la[i] for i in range(3)): continue
            ta, tb = get(a), get(b)
            if ta and tb and ta.overlap(tb):
                bad.add(tuple(sorted((fa, fb))))
    return ["Поломка BR-B, пересечения: " + ("нет" if not bad else "; ".join(f"{x} × {y}" for x, y in sorted(bad)))]
