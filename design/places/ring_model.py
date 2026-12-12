"""План «Кольцо» v3 — общая модель для эскиза (bunker_ring_plan.py) и Blender (design/blender/bunker_ring_v3.py).

Автор 06.12: вариант «круг» (PL-B «Кольцо»), доработать: больше воздуха между жилыми, жилой коридор шире,
все комнаты продолжают форму круга (секторы), в том числе техническая и радиопост; 3D перестроить.

Как устроено. Мир — полярный: центр кольца в (0, 0), угол φ отсчитывается по часовой от оси узла переходов F
(φ = 0), r — радиус. Для старых координат v2.1 (x вдоль коридоров, y поперёк) r = y + 20,2 (r0 = 11,5 у подножия
общей лестницы, как в PL-B). Каждое помещение — сектор кольца (стены по радиусам и дугам); прямые только
узел переходов F и поворот (они радиальные), обе лестницы и шахта (марш прямой), а стена радиопоста и узла связи
вдоль шахты повторяет прямую стену шахты.

Содержимое v2.1 (мебель, предметы дела, светильники, камеры кадров дела) переносится картами «старые x, y → мир»:
коридор — линейно (длина по оси сохраняется), комната — с привязкой к ближней стене (расстояние до стены в метрах
сохраняется; середина — смещением от центра), лестницы и шахта — жёстко. Радиопост расставлен заново: окно в стене
шахты (A-223) у двери, стол у дальней стены (A-170).

Запуск без Blender: python design/places/ring_model.py — сводка размеров, наложений, мебели, дверей и маршрутов.
"""
import math

RS = 20.2                      # радиус оси E и C (y = 0)
TH0 = math.radians(140.0)      # направление оси F на экране плана
XF = 2.9                       # ось F в старых координатах
SPEED = 3.0
H, DOOR_H = 3.2, 2.1
ZONE_OF = {"work": "work", "live": "live", "serv": "serv", "corr": "work", "stair": "stair", "out": "serv"}


# ---------------------------------------------------------------- полярная геометрия
def W(phi, r):
    th = TH0 - phi
    return (r * math.cos(th), r * math.sin(th))


def tvec(phi):                 # касательная по часовой (+φ)
    th = TH0 - phi
    return (math.sin(th), -math.cos(th))


def nvec(phi):                 # радиус наружу
    th = TH0 - phi
    return (math.cos(th), math.sin(th))


def polar(p):
    r = math.hypot(p[0], p[1])
    phi = TH0 - math.atan2(p[1], p[0])
    while phi > 1.75: phi -= 2 * math.pi
    while phi < -4.53: phi += 2 * math.pi
    return phi, r


def add(a, b): return (a[0] + b[0], a[1] + b[1])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]


def sector(p0, p1, r0, r1, step=0.25):
    """Многоугольник сектора кольца; шаг по дуге ≈ step м на внешнем радиусе."""
    a, b = min(p0, p1), max(p0, p1)
    n = max(2, int(abs(b - a) * r1 / step) + 1)
    out = [W(a + (b - a) * i / n, r1) for i in range(n + 1)]
    inn = [W(b - (b - a) * i / n, r0) for i in range(n + 1)]
    return out + inn


# ---------------------------------------------------------------- карты «старые x, y → мир»
def _1d(t, t0, t1, lo, hi, sg):
    """Отрезок [t0, t1] → [lo, hi] (sg = −1 — наоборот) с привязкой к ближней стене."""
    w, wn = t1 - t0, hi - lo
    a, b, d = (lo, hi, 1) if sg > 0 else (hi, lo, -1)
    if abs(w - wn) < 1e-6:
        return a + d * (t - t0)
    dl, dh = t - t0, t1 - t
    if dl < 0.3 * w: return a + d * dl
    if dh < 0.3 * w: return b - d * dh
    return (a + b) / 2 + d * (t - (t0 + t1) / 2)


class Map:
    def P(s, x, y): raise NotImplementedError

    def axis(s, x, y, which="x"):
        e = 0.01
        a = s.P(x - e, y) if which == "x" else s.P(x, y - e)
        b = s.P(x + e, y) if which == "x" else s.P(x, y + e)
        d = sub(b, a); L = math.hypot(*d)
        return (d[0] / L, d[1] / L)

    def ang(s, x, y):
        u = s.axis(x, y, "x")
        return math.atan2(u[1], u[0])

    def mirrored(s, x, y):
        u, v = s.axis(x, y, "x"), s.axis(x, y, "y")
        return u[0] * v[1] - u[1] * v[0] < 0


class Rigid(Map):
    """Жёстко: старая точка (ax, ay) садится в мир A, старая ось x → u, y → v."""
    def __init__(s, ax, ay, A, u, v=None):
        s.ax, s.ay, s.A, s.u = ax, ay, A, u
        s.v = v if v else (-u[1], u[0])

    def P(s, x, y):
        dx, dy = x - s.ax, y - s.ay
        return (s.A[0] + dx * s.u[0] + dy * s.v[0], s.A[1] + dx * s.u[1] + dy * s.v[1])

    def inv(s, p):
        d = sub(p, s.A)
        return (s.ax + dot(d, s.u), s.ay + dot(d, s.v))


def rigid_at(ax, ay, phi, r):
    return Rigid(ax, ay, W(phi, r), tvec(phi), nvec(phi))


class Lin(Map):
    """Коридор: вдоль оси — линейно по дуге радиуса rc (длина по оси сохраняется), поперёк — r."""
    def __init__(s, axis, ta, pha, rc, sg=1, sc=0.0, kr=1.0, sr=1, ka=1.0):
        s.axis_, s.ta, s.pha, s.rc, s.sg, s.sc, s.kr, s.sr, s.ka = axis, ta, pha, rc, sg, sc, kr, sr, ka

    def pr(s, x, y):
        t, o = (x, y) if s.axis_ == "x" else (y, x)
        return s.pha + s.sg * s.ka * (t - s.ta) / s.rc, s.rc + s.sr * s.kr * (o - s.sc)

    def P(s, x, y): return W(*s.pr(x, y))


class Room(Map):
    """Комната: старая ось ax_phi → дуга, другая → радиус, с привязкой к ближней стене."""
    def __init__(s, old, ph, rr, ax_phi="x", sg_phi=1, sg_r=1, prop=False):
        s.old, s.ph, s.rr, s.ax_phi, s.sg_phi, s.sg_r, s.prop = old, ph, rr, ax_phi, sg_phi, sg_r, prop

    def pr(s, x, y):
        x0, x1, y0, y1 = s.old
        if s.ax_phi == "x": ta, t0, t1, oa, o0, o1 = x, x0, x1, y, y0, y1
        else: ta, t0, t1, oa, o0, o1 = y, y0, y1, x, x0, x1
        r = _1d(oa, o0, o1, s.rr[0], s.rr[1], s.sg_r)
        p0 = s.ph[0](r) if callable(s.ph[0]) else s.ph[0]
        p1 = s.ph[1](r) if callable(s.ph[1]) else s.ph[1]
        if s.prop:                                           # пропорционально ширине на этом радиусе
            k = (ta - t0) / (t1 - t0)
            a, b = (p0, p1) if s.sg_phi > 0 else (p1, p0)
            return a + (b - a) * k, r
        arc = _1d(ta, t0, t1, p0 * r, p1 * r, s.sg_phi)
        return arc / r, r

    def P(s, x, y): return W(*s.pr(x, y))


class Split(Map):
    """Узел связи: западнее x0 — сектор, восточнее — по жёсткой рамке шахты."""
    def __init__(s, xs, a, b): s.xs, s.a, s.b = xs, a, b
    def P(s, x, y): return (s.a if x < s.xs else s.b).P(x, y)


# ---------------------------------------------------------------- пространство, дверь
class Space:
    def __init__(s, name, lvl, zone, kind, polys, mp, old=None, vaults=(), note=""):
        s.name, s.lvl, s.zone, s.kind, s.polys, s.map, s.old = name, lvl, zone, kind, polys, mp, old
        s.vaults, s.note = list(vaults), note


class Door:
    def __init__(s, lvl, p, ang, w, zone, between, depth=1.6, name=""):
        s.lvl, s.p, s.ang, s.w, s.zone, s.between, s.depth, s.name = lvl, p, ang, w, zone, between, depth, name

    def rect(s, depth=None, extra=0.0):
        d = (depth or s.depth) / 2; hw = s.w / 2 + extra
        u = (math.cos(s.ang), math.sin(s.ang)); v = (-u[1], u[0])     # u — проход, v — вдоль стены
        c = s.p
        return [add(add(c, mul(u, -d)), mul(v, -hw)), add(add(c, mul(u, d)), mul(v, -hw)),
                add(add(c, mul(u, d)), mul(v, hw)), add(add(c, mul(u, -d)), mul(v, hw))]


# ---------------------------------------------------------------- стены впритык (автор 09.12, карта SM-B)
# Комнаты-секторы у прямых узлов и у дуг другого радиуса стояли с клином или полосой породы до соседа (на карте —
# чёрный зазор). Каждая перечисленная комната растёт в своих направлениях (p± — по дуге, r± — по радиусу) до стены
# WALL_T до ближайшего помещения; где соседа нет в пределах FLUSH_MAX — контур прежний. Исходный контур — s.polys0,
# сдвиги точек стены — s.flush (для мебели у этой стены).
WALL_T, FLUSH_MAX = 0.30, 1.5
FLUSH_MAX_ROOM = {"Техническая": 2.6}           # серп до марша общей лестницы — до 2,2 м
FLUSH = {
    "Техническая": ("p+", "r-"), "Кухня": ("p+",), "Холодный склад": ("p-",), "Склад": ("p+",),
    "Снаряжение": ("p+",), "Узел связи": ("r-",), "Кладовая": ("r-",),
    "Хоз. помещение": ("p-",), "Комната анкет": ("r-",), "Кабинет руководителя": ("r+", "p-"),
    "Общая зона": ("r-",), "Медкабинет": ("p+",), "Склад мед.": ("p+", "p-"),
    # Медкабинет без «p-» (автор 10.12): рост к Жилой 2 шёл только на части стены — ниша у входа; стена прямая, как на 39-1
}


MC_RECT = ("Кабинет руководителя", "Комната анкет", "Хоз. помещение")


def _densify(poly, step=0.1):
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out


def _rdp(pts, tol=0.01):
    """Упрощение ломаной (Рамер — Дуглас — Пекер), концы сохраняются."""
    if len(pts) < 3: return list(pts)
    (ax, ay), (bx, by) = pts[0], pts[-1]
    dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-12
    dm, im = -1, 0
    for i in range(1, len(pts) - 1):
        d = abs((pts[i][0] - ax) * dy - (pts[i][1] - ay) * dx) / L
        if d > dm: dm, im = d, i
    if dm <= tol: return [pts[0], pts[-1]]
    return _rdp(pts[:im + 1], tol)[:-1] + _rdp(pts[im:], tol)


def _simplify_ring(pl, tol=0.01):
    k = max(range(len(pl)), key=lambda i: math.hypot(pl[i][0] - pl[0][0], pl[i][1] - pl[0][1]))
    a = _rdp(pl[:k + 1] if k else pl, tol); b = _rdp(pl[k:] + [pl[0]], tol)
    return a[:-1] + b[:-1]


def _seg_d(px, py, E):
    """Расстояние от точки до набора отрезков E (N×4)."""
    import numpy as np
    ax, ay, bx, by = E[:, 0], E[:, 1], E[:, 2], E[:, 3]
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / np.maximum(L, 1e-12), 0, 1)
    return float(np.min(np.hypot(px - ax - t * dx, py - ay - t * dy))) if len(E) else 1e9


def _sweep(pt, d, s):
    phi, r = polar(pt)
    if d[0] == "p": return W(phi + (1 if d[1] == "+" else -1) * s / r, r)
    return W(phi, r + (1 if d[1] == "+" else -1) * s)


def flush_walls(md, names=None):
    import numpy as np
    M = md["M"]
    for name in (names or FLUSH):
        sp_ = M.get(name)
        if sp_ is None: continue
        if md["p"].get("map_clean") and name in MC_RECT: continue    # MC: прямоугольник как есть (рост к нише давал «червя»)
        others = [o for o in M.values() if o.lvl == sp_.lvl and o.name != name]
        E = np.array([(*pl[i], *pl[(i + 1) % len(pl)]) for o in others for pl in o.polys for i in range(len(pl))])
        sp_.polys0 = [list(pl) for pl in sp_.polys]; sp_.flush = []
        new_polys = []
        for pl in sp_.polys:
            cur = pl
            for d in FLUSH[name]:                                  # направления по очереди, каждое — от текущего контура
                q = _densify(cur); moved = list(q)
                for i, v in enumerate(q):
                    a, b = _sweep(v, d, 0.04), _sweep(v, d, -0.04)
                    if pip(a, q) or not pip(b, q): continue          # не на стороне, смотрящей в направлении d
                    if _seg_d(*v, E) <= WALL_T + 0.005: continue
                    s, hit = 0.0, None
                    while s < FLUSH_MAX_ROOM.get(name, FLUSH_MAX):
                        s += 0.01; w = _sweep(v, d, s)
                        if _seg_d(*w, E) <= WALL_T: hit = _sweep(v, d, s - 0.01); break
                    if hit: moved[i] = hit
                sp_.flush.append((q, moved))
                cur = moved
            new_polys.append(_simplify_ring(cur) if cur is not pl else pl)
        sp_.polys = new_polys
    return md


def flush_furn(md, room, fp, near=0.25):
    """Мебель у сдвинутой стены едет со стеной: если ближайшая к вещи стена комнаты сдвинулась, каждая точка следа
    смещается как ближайшая сдвинутая точка этой стены (у клина вещь встаёт вдоль новой стены)."""
    s = md["M"][room]
    for q, moved in getattr(s, "flush", None) or []:
        cx = sum(x for x, _ in fp) / len(fp); cy = sum(y for _, y in fp) / len(fp)
        dv = [math.hypot(b[0] - a[0], b[1] - a[1]) > 0.02 for a, b in zip(q, moved)]
        if not any(dv): continue
        i = min(range(len(q)), key=lambda k: math.hypot(cx - q[k][0], cy - q[k][1]))
        if not dv[i]: continue                                   # ближе всего — несдвинутая стена
        mv = [k for k in range(len(q)) if dv[k]]
        if min(math.hypot(x - q[k][0], y - q[k][1]) for x, y in fp for k in mv) > near: continue
        # все точки следа у стены должны прилегать к сдвинутой её части (у края клина вещь не трогаем)
        near_k = [min(range(len(q)), key=lambda k: math.hypot(x - q[k][0], y - q[k][1])) for x, y in fp]
        touch = [(x, y, k) for (x, y), k in zip(fp, near_k) if math.hypot(x - q[k][0], y - q[k][1]) <= near]
        # точка у угла (рядом с несдвинутой стеной, но в пределах near от сдвинутой части) не мешает: стеллаж
        # вдоль сдвинутой стены упирается торцом в соседнюю (Склад, 09.12 — стоял в 0,85 м от стены)
        far = [k for x, y, k in touch if not dv[k] and
               min(math.hypot(x - q[m][0], y - q[m][1]) for m in mv) > near]
        if far and len(far) * 2 >= len(touch): continue
        out = []
        for x, y in fp:
            k = min(mv, key=lambda k: math.hypot(x - q[k][0], y - q[k][1]))
            nx, ny = x + moved[k][0] - q[k][0], y + moved[k][1] - q[k][1]
            if far or not pip((nx, ny), moved):              # у угла не заходить в соседнюю стену: назад до контура
                lo, hi = 0.0, 1.0
                for _ in range(20):
                    t = (lo + hi) / 2
                    if pip((x + (nx - x) * t, y + (ny - y) * t), moved): lo = t
                    else: hi = t
                if not pip((nx, ny), moved): nx, ny = x + (nx - x) * lo, y + (ny - y) * lo
            out.append((nx, ny))
        fp = out
    return fp


# ---------------------------------------------------------------- маршруты v2.1 (ломаные из Blender, как в эскизе дуг)
OLD = {
 "R1": ("кабинет → площадка", [[20.5,0,4],[26.7,0,4]], None),
 "R2": ("анкеты → медкабинет", [[20.5,1.85,4],[20.5,0,4],[15,0,4],[15,-3,4],[-18.15,-3.2,4],[-23,-3,4]], None),
 "R3": ("радиопост → подножие", [[32,-5,0],[26.15,-6,0],[2.9,-6,0],[2.9,0,0],[26,0,0],[32.3,-0.3,0]], None),
 "R4": ("кухня → подножие", [[-6,4.5,0],[1.75,3.5,0],[2.9,3.5,0],[2.9,0,0],[26,0,0],[32.3,-0.3,0]], None),
 "R5": ("техническая → подножие", [[-2,-4,0],[1.75,-4,0],[2.9,-4,0],[2.9,0,0],[26,0,0],[32.3,-0.3,0]], None),
 "R6": ("кухня → площадка кольцом", [[-6,4.5,0],[1.75,3.5,0],[2.9,3.5,0],[2.9,-8.7,0],[0.9,-8.7,0],[-6,-8.7,4],[-8.5,-8.5,4],[-8.5,-3,4],[15,-3,4],[15,0,4],[26.7,0,4]], "Габриэль 8:44:39"),
 "R7": ("кухня → площадка по вост.", [[-6,4.5,0],[1.75,3.5,0],[2.9,3.5,0],[2.9,0,0],[26,0,0],[32.3,-0.3,0],[32.3,-1.05,0],[27.5,-1.05,4],[26.7,0,4]], "Габриэль 8:44:39"),
 "R8": ("техническая → площадка кольцом", [[-2,-4,0],[1.75,-4,0],[2.9,-4,0],[2.9,-8.7,0],[0.9,-8.7,0],[-6,-8.7,4],[-8.5,-8.5,4],[-8.5,-3,4],[15,-3,4],[15,0,4],[26.7,0,4]], "Дэн 8:44:35"),
 "R9": ("техническая → площадка по вост.", [[-2,-4,0],[1.75,-4,0],[2.9,-4,0],[2.9,0,0],[26,0,0],[32.3,-0.3,0],[32.3,-1.05,0],[27.5,-1.05,4],[26.7,0,4]], "Дэн 8:44:35"),
 "R10": ("радиопост → площадка кольцом", [[32,-5,0],[26.15,-6,0],[2.9,-6,0],[2.9,-8.7,0],[0.9,-8.7,0],[-6,-8.7,4],[-8.5,-8.5,4],[-8.5,-3,4],[15,-3,4],[15,0,4],[26.7,0,4]], "Ник 8:44:31"),
 "R11": ("радиопост → площадка по вост.", [[32,-5,0],[26.15,-6,0],[2.9,-6,0],[2.9,0,0],[26,0,0],[32.3,-0.3,0],[32.3,-1.05,0],[27.5,-1.05,4],[26.7,0,4]], "Ник 8:44:31"),
 "R12": ("площадка → терминал медкабинета", [[26.7,0,4],[15,0,4],[15,-3,4],[-8,-3,4],[-18.15,-3.2,4],[-23,-3,4]], "Кейт 8:45:05, F131"),
 "R13": ("медкабинет → кухня", [[-23,-3,4],[-18.15,-3.2,4],[-8.5,-8.5,4],[-6,-8.7,4],[0.9,-8.7,0],[2.9,-8.7,0],[2.9,3.5,0],[-6,4.5,0]], "Мика"),
 "R14": ("узел связи → подножие", [[25,1.4,0],[25,0,0],[32.3,-0.3,0]], "A-282"),
 "R15": ("общая лестница → поворот (B)", [[-6,-8.7,4],[-8.5,-8.5,4],[-8.5,-3,4],[15,-3,4]], None),
 "R16": ("координатор → площадка", [[-5,0,4],[-5,-3,4],[15,-3,4],[15,0,4],[26.7,0,4]], "A-84"),
}


def plen(p):
    return sum(math.dist(p[i], p[i + 1]) for i in range(len(p) - 1))


# ---------------------------------------------------------------- параметры v3 (подобраны под маршруты, см. solve())
P = dict(
    phi_H1=None,     # восточная стена зала над площадкой общей лестницы (подбор: кольцо = v2.1)
    phi_m=None,      # дверь медкабинета на внешней стене зала (подбор: путь Кейт = v2.1)
    rA=16.6, wA=2.4,             # ось и ширина жилого коридора (было 2,0)
    room_w=3.4, room_d=3.9, gap_in=1.0,   # жилая: вдоль, вглубь; воздух между жилыми у внутренней стены (было 0,3)
    rp_door_from_end=0.75,       # дверь радиопоста от торца G, м
    g_short=0.0,                 # насколько дверь поста ближе к F, чем конец пути по G в v2.1 (подбор: путь Ника = v2.1)
    wing="tight",                # WG-1 (автор 08.12): жилые сомкнуты общими стенами, двери напротив; "gaps" — как было
    small=True,                  # SZ-B (автор 08.12): комнаты меньше — кабинет руководителя самый большой из кабинетов,
                                 # служебные малые, жилые небольшие, зал на 9 человек; двери на месте (см. SMALL ниже)
    stair_arc=True,              # ST-B (автор 06.12): общая лестница по дуге R 11,45 м; False — хордой, как в v2.1
    shaft_arc=True,              # ST-C (автор 06.12, «сначала сломанную по дуге»): шахта и восточная лестница по дуге R 20,2
    rp_cut=True,                 # RP-B (автор 09.12, «бессмысленный пустой угол»): без выступа поста за торцом шахты
    map_clean=False,             # MC (10.12, только карта эксперимента): кабинет, анкеты, хоз. — прямоугольники (у сектора стены
                                 # сходятся клином — «рандомные углы»), стена служебного коридора огибает ниши одним контуром
    wing_n=5,                    # WN (автор 11.12, принято): пар жилых в блоке; 5 — восемь жилых (сотрудники 1–4, добровольцы 5–8),
                                 # душевая и санузлы — последней парой, шлюз дальше по дуге, конец тоннеля на месте
    us_fill=True,                # US-D (автор 09.12, «много пустого места»): кросс, вторая стойка и шкаф в узле связи
)


# SZ-B (автор 08.12): размеры в метрах — длина вдоль кольца × глубина по радиусу (у кабинета — ширина × глубина
# от двери). Ограничения дела: кабинет руководителя узкий и глубокий (кадр 24-08), панель отметки в технической в 3–4 м
# от двери (07, L215), окно радиопоста в стене шахты (A-223), двери и пути — как были (solve() держит R3, R12, R15).
WING = dict(w_in=3.9, d_in=4.2)       # WG: ширина жилой у коридора (внутренний ряд) и глубина
WROOMS = []
SMALL = dict(
    boss=(4.2, 6.0),            # кабинет руководителя: 25 м², самый большой из кабинетов
    ank=(3.6, 3.6),             # комната анкет
    coord=(3.8, 3.8),           # кабинет координатора
    med=(4.0, 4.4),             # медкабинет: вдоль стены зала × вглубь
    medsk=3.0,                  # склад мед.: вдоль стены зала (глубина — как у медкабинета)
    hall=(8.0, 19.4),           # общая зона: длина по дуге на r 15,2 и внешний радиус (было 10,0 и 20,2)
    kitchen=(7.0, 5.0),
    kdoors=(-3.9, -0.3),        # двери кухни в склад и снаряжение (старые x)
    sklad=(3.4, 4.0),           # склад и снаряжение, каждый
    tech=(7.0, 4.4),
    mz_len=9.7,                 # машинный зал вдоль кольца
    us_w=2.0, us_e=30.5,        # узел связи: сектор у двери 2 м, у шахты — до x 30,5
    kl=(3.4, 3.4),              # кладовая
    rp_len=4.6,                 # радиопост вдоль внутренней стены (было 6,8)
    us_d=0.6,                   # US-D (09.12): узел связи на сколько мельче (дальняя стена ближе к шахте), м
    kit_pt=(-4.6, 5.6),         # где Габриэль на кухне (дальний угол)
    tech_pt=(-0.9, -2.0),       # Дэн у панели отметки
    med_pt=(-21.6, -2.45),      # Кейт у терминала медкабинета (стул у стола)
)
# пробы вариантов без правки файла: RING_VARIANT='{"P": {...}, "SMALL": {...}}' (макет и проверки читают те же значения)
import os as _os, json as _json
_RV = _json.loads(_os.environ.get("RING_VARIANT", "{}"))
P.update(_RV.get("P", {})); SMALL.update(_RV.get("SMALL", {}))


def build(p=None):
    p = dict(P, **(p or {}))
    M = {}                      # имя → Space
    D = []                      # двери

    def sp(*a, **k):
        s = Space(*a, **k); M[s.name] = s; return s

    phiT = (15 - XF) / RS                  # ось поворота
    phiS = (SX_OLD - XF) / RS              # начало шахты
    # ---------------- жёсткие рамки
    mF = rigid_at(2.9, -8.7, 0.0, 11.5)                         # узел переходов (радиальный)
    if p["stair_arc"]:                                          # общая лестница — по дуге (ST-B), длина марша прежняя
        mSt = Lin("x", -2.05, (-2.05 - XF) / 11.45, 11.45, sc=-8.75)
    else:
        mSt = rigid_at(-2.05, -8.75, (-2.05 - XF) / 11.45, 11.45)  # хордой
    if p["shaft_arc"]:                                          # шахта восточной лестницы по дуге: марш 4,45 м — прогиб ~0,13 м
        mSh = Lin("x", SX_OLD, phiS, RS, sc=0.0)
    else:
        mSh = rigid_at(SX_OLD, 0.0, phiS, RS)                   # прямая, хордой
    mT = rigid_at(15.0, -1.5, phiT, 18.7)                       # поворот (радиальный)
    # ---------------- коридоры
    mE = Lin("x", XF, 0.0, RS)                                  # E и C: φ = (x − 2,9)/20,2, r = y + 20,2
    mG = Lin("x", XF, 0.0, 14.2, sc=-6.0)
    mB = Lin("x", 15.0, phiT, 17.2, sc=-3.0)

    def rect(m, x0, x1, y0, y1, n=None):
        """Прямоугольник старых координат в мире; у дуговой карты длинные стороны — дугой (шаг ≈ 0,25 м)."""
        if n is None: n = max(1, int((x1 - x0) / 0.25)) if isinstance(m, Lin) else 1
        lo = [m.P(x0 + (x1 - x0) * i / n, y0) for i in range(n + 1)]
        hi = [m.P(x1 - (x1 - x0) * i / n, y1) for i in range(n + 1)]
        return lo + hi

    # ================= НИЖНИЙ
    sp("Узел переходов", "low", "serv", "corr", [rect(mF, 1.8, 3.9, -9.4, 5.0)], mF, (1.8, 3.9, -9.4, 5.0),
       vaults=[("line", mF.P(2.85, -9.4), mF.P(2.85, 5.0), 2.1)])
    # AX-C2 (автор 09.12): аварийный выход — за торцевой стеной узла переходов (0,3 м), той же ширины, 3,0 м вглубь;
    # шахта с трапом — в дальнем конце, трап поднимается от узла наружу (на карте — в сторону пустоты)
    sp("Аварийный выход", "low", "serv", "room", [rect(mF, 1.8, 3.9, 5.3, 8.3)], mF, (1.8, 3.9, 5.3, 8.3))
    fe = lambda r: math.asin(1.0 / r)                            # восточная стена F (x = 3,9) в угле
    fw = lambda r: -math.asin(1.1 / r)                           # западная (x = 1,8)
    e0 = (4.2 - XF) / RS
    sp("Нижний коридор", "low", "serv", "corr", [sector(e0, (26.4 - XF) / RS, 19.2, 21.2)], mE, (4.2, 26.4, -1.0, 1.0),
       vaults=[("arc", RS, e0, (26.4 - XF) / RS, 2.0)])
    g0 = (4.2 - XF) / 14.2
    gL = 23.25                                                   # путь по G от оси F до двери поста в v2.1
    gD = (gL - p["g_short"]) / 14.2                                               # угол точки двери (на оси G)
    gEnd = gD + p["rp_door_from_end"] / 14.2
    sp("Западная галерея", "low", "serv", "corr", [sector(g0, gEnd, 13.2, 15.2)], mG, (4.2, 26.0, -7.0, -5.0),
       vaults=[("arc", 14.2, g0, gEnd, 2.0)])
    # радиопост: между концом G и шахтой; стена вдоль шахты — прямая (стена шахты), окно в ней (A-223)
    rp_in, rp_cap = 15.5, 19.75
    rp_a = gEnd - SMALL["rp_len"] / rp_in if p["small"] else 1.19
    if p["shaft_arc"]:                                           # стена шахты y = −1,5 минус 0,3 — дуга r 18,4
        wall = lambda ph: 18.4
        ph_c = phiS + (33.5 - SX_OLD + 0.3) / RS                 # за восточным торцом шахты (+0,3 м стена) — выступ к 19,75
    else:
        wall = lambda ph: 18.4 / math.cos(ph - phiS)             # прямая стена шахты
        ph_c = phiS + math.acos(18.4 / rp_cap)
    poly = [W(rp_a + (gEnd - rp_a) * i / 30, rp_in) for i in range(31)]
    if p.get("rp_cut"):                                          # без выступа: внешняя стена — по линии стены шахты до торца G
        poly += [W(gEnd - (gEnd - rp_a) * i / 40, wall(gEnd - (gEnd - rp_a) * i / 40)) for i in range(41)]
    else:
        poly += [W(gEnd, rp_cap)] + [W(gEnd - (gEnd - ph_c) * i / 6, rp_cap) for i in range(1, 7)]
        poly += [W(ph_c - (ph_c - rp_a) * i / 40, wall(ph_c - (ph_c - rp_a) * i / 40)) for i in range(0 if p["shaft_arc"] else 1, 41)]
    sp("Радиопост", "low", "work", "room", [poly], None, (26.3, 33.5, -7.5, -1.8))
    M["Радиопост"].geo = dict(a=rp_a, b=gEnd, r_in=rp_in, cap=rp_cap, ph_c=ph_c, phiS=phiS)
    # машинный зал и холодный склад — между G и E
    cs0 = fe(15.5) + 0.3 / 15.5; cs1 = cs0 + 3.8 / 17.2
    phi_shc = polar(mSh.P(SX_OLD, -1.5))[0]                      # угол шахты (прямая, повёрнута хордой) у кольца
    mz0, mz1 = cs1 + 0.3 / 17.2, min(rp_a - 0.3 / 17.2, phi_shc - 0.2 / 18.9)
    mz_old = (8.3, 25.7, -4.7, -1.3)
    if p["small"]:              # SZ-B: восточная стена — в 1 м за дверью из G (x 17,0), запад укорочен
        mz1 = (17.0 - XF) / 14.2 + 1.0 / 15.5; mz0 = mz1 - SMALL["mz_len"] / 17.2
        mz_old = (18.0 - SMALL["mz_len"], 18.0, -4.7, -1.3)
    sp("Холодный склад", "low", "serv", "room", [sector(cs0, cs1, 15.5, 18.9)],
       Room((4.2, 8.0, -4.7, -1.3), (cs0, cs1), (15.5, 18.9)), (4.2, 8.0, -4.7, -1.3))
    sp("Машинный зал (агрегаты)", "low", "serv", "room", [sector(mz0, mz1, 15.5, 18.9)],
       Room(mz_old, (mz0, mz1), (15.5, 18.9)), mz_old)
    # узел связи: дуга вдоль E и прямая вдоль шахты (заслонки в стене шахты, BP10)
    uw, ue = (SMALL["us_w"], SMALL["us_e"]) if p["small"] else (7.5, 33.5)    # сектор у двери, конец у шахты
    u0 = phiS - uw / 23.8; ul = ue - SX_OLD
    poly = [W(u0 + (phiS - u0) * i / 30, 22.0) for i in range(31)]
    poly += [mSh.P(SX_OLD + ul * i / 10, 1.8) for i in range(1, 11)]
    ud = SMALL["us_d"] if p["small"] else 0.0; uy, ur = 5.4 - ud, 25.6 - ud
    poly += [mSh.P(ue, uy)] + [mSh.P(ue - ul * i / 10, uy) for i in range(1, 11)]
    poly += [W(phiS - (phiS - u0) * i / 30, ur) for i in range(1, 31)]
    sp("Узел связи", "low", "work", "room", [poly],
       Split(SX_OLD, Room((SX_OLD - uw, 26.0, 1.8, uy), (u0, phiS), (22.0, ur)), mSh), (SX_OLD - uw, ue, 1.8, uy))
    kd = (13.6 - XF) / RS
    if p["small"]:
        hw, kr1, kold = SMALL["kl"][0] / 2, 21.6 + SMALL["kl"][1], (13.6 - SMALL["kl"][0] / 2, 13.6 + SMALL["kl"][0] / 2, 1.4, 1.4 + SMALL["kl"][1])
    else:
        hw, kr1, kold = 2.4, 25.8, (11.2, 16.0, 1.4, 5.6)
    rm = (21.6 + kr1) / 2
    sp("Кладовая", "low", "serv", "room", [sector(kd - hw / rm, kd + hw / rm, 21.6, kr1)],
       Room(kold, (kd - hw / rm, kd + hw / rm), (21.6, kr1)), kold)
    tl, td = SMALL["tech"] if p["small"] else (11.6, 5.7)
    t1 = fw(13.2) - 0.3 / 13.2; t0 = t1 - tl / (18.9 - td / 2)
    told = (1.6 - tl, 1.6, -1.3 - td, -1.3)
    sp("Техническая", "low", "serv", "room", [sector(t0, t1, 18.9 - td, 18.9)],
       Room(told, (t0, t1), (18.9 - td, 18.9)), told)
    kl, kdp = SMALL["kitchen"] if p["small"] else (9.6, 6.0)
    k1 = fw(21.7) - 0.3 / 21.7; k0 = k1 - kl / (21.7 + kdp / 2)
    kold = (1.6 - kl, 1.6, 1.5, 1.5 + kdp)
    mK = Room(kold, (k0, k1), (21.7, 21.7 + kdp))
    sp("Кухня", "low", "live", "room", [sector(k0, k1, 21.7, 21.7 + kdp)], mK, kold)
    KD = SMALL["kdoors"] if p["small"] else (-5.0, 0.0)
    dsk = polar(mK.P(KD[0], kold[3] + 0.15))[0]; dsn = polar(mK.P(KD[1], kold[3] + 0.15))[0]
    if p["small"]:
        sw, sd = SMALL["sklad"]; s0 = 21.7 + kdp + 0.3; s1 = s0 + sd; srm = (s0 + s1) / 2
        sk = (dsk - sw / 2 / srm, dsk + sw / 2 / srm); sn = (dsn - sw / 2 / srm, dsn + sw / 2 / srm)
        skold = (KD[0] - sw / 2, KD[0] + sw / 2, 7.0, 7.0 + sd); snold = (KD[1] - sw / 2, KD[1] + sw / 2, 7.0, 7.0 + sd)
    else:
        s0, s1 = 28.0, 32.2
        sk = (dsk - 0.1 / 30.1 - 2.9 / 30.1, dsk - 0.1 / 30.1 + 2.9 / 30.1)
        sn = (dsn + 1.0 / 30.1 - 2.9 / 30.1, dsn + 1.0 / 30.1 + 2.9 / 30.1)
        skold, snold = (-8.0, -2.2, 7.8, 12.0), (-1.9, 3.9, 7.8, 12.0)
    sp("Склад", "low", "serv", "room", [sector(*sk, s0, s1)], Room(skold, sk, (s0, s1)), skold)
    sp("Снаряжение", "low", "serv", "room", [sector(*sn, s0, s1)], Room(snold, sn, (s0, s1)), snold)
    sp("Шахта (подножие)", "low", "stair", "void", [rect(mSh, SX_OLD, 33.5, -1.5, 1.5)], mSh, (26.0, 33.5, -1.5, 1.5))
    sp("Общая лестница (низ)", "low", "stair", "void", [rect(mSt, -6.0, 1.9, -9.6, -7.9)], mSt, (-6.0, 1.9, -9.6, -7.9))
    # стык лестницы и F: четырёхугольник между торцом марша и западной стеной F
    a0, a1 = mSt.P(1.9, -9.6), mSt.P(1.9, -7.9)
    b0, b1 = mF.P(1.8, mF.inv(a0)[1]), mF.P(1.8, mF.inv(a1)[1])
    sp("стык лестницы и F", "low", "stair", "fill", [[a0, b0, b1, a1]], mF, None)

    # ================= ВЕРХНИЙ
    sp("Площадка", "up", "stair", "void", [rect(mSh, SX_OLD, 33.5, -1.5, 1.5)], mSh, (26.0, 33.5, -1.5, 1.5))
    c0, c1 = (15.5 - XF) / RS, (25.7 - XF) / RS
    if p["map_clean"]:          # MC: один контур — стена коридора заходит в ниши (19…22, глубина до r 18,5 и 21,9)
        n0, n1 = (19 - XF) / RS, (22 - XF) / RS
        def arc(a, b, r): k = max(2, int(abs(b - a) * r / 0.25) + 1); return [W(a + (b - a) * i / k, r) for i in range(k + 1)]
        outer = arc(c0, n0, 21.2) + arc(n0, n1, 21.9) + arc(n1, c1, 21.2)
        inner = arc(c1, n1, 19.2) + arc(n1, n0, 18.5) + arc(n0, c0, 19.2)
        sp("Восточный служебный коридор", "up", "work", "corr", [outer + inner], mE, (15.5, 25.7, -1.0, 1.0),
           vaults=[("arc", RS, c0, c1, 2.0)])
    else:
        sp("Восточный служебный коридор", "up", "work", "corr", [sector(c0, c1, 19.2, 21.2)], mE, (15.5, 25.7, -1.0, 1.0),
           vaults=[("arc", RS, c0, c1, 2.0)])
    if not p["map_clean"]:      # MC: ниши — часть контура коридора, своих помещений нет
        sp("ниша С", "up", "work", "room", [sector((19 - XF) / RS, (22 - XF) / RS, 21.1, 21.9)], mE, (19.0, 22.0, 1.0, 1.7))
        sp("ниша Ю", "up", "work", "room", [sector((19 - XF) / RS, (22 - XF) / RS, 18.5, 19.3)], mE, (19.0, 22.0, -1.7, -1.0))
    sp("Поворот", "up", "work", "corr", [rect(mT, 14.0, 16.0, -4.0, 1.0)], mT, (14.0, 16.0, -4.0, 1.0),
       vaults=[("line", mT.P(15.0, -4.0), mT.P(15.0, 1.0), 2.0)])
    pk = (20.5 - XF) / RS
    cw, cd = SMALL["boss"] if p["small"] else (4.6, 7.2)
    kab = (pk - cw / 2 / (18.2 - cd / 2), pk + cw / 2 / (18.2 - cd / 2))
    cold = (20.5 - cw / 2, 20.5 + cw / 2, -2.0 - cd, -2.0)
    if p["map_clean"]:
        mK = rigid_at(20.5, -2.0, pk, 18.2)
        sp("Кабинет руководителя", "up", "work", "room", [rect(mK, *cold)], mK, cold)
    else:
        sp("Кабинет руководителя", "up", "work", "room", [sector(*kab, 18.2 - cd, 18.2)],
           Room(cold, kab, (18.2 - cd, 18.2)), cold)
    aw, ad = SMALL["ank"] if p["small"] else (4.0, 4.0)
    ank = (pk - aw / 2 / (22.2 + ad / 2), pk + aw / 2 / (22.2 + ad / 2))
    aold = (20.5 - aw / 2, 20.5 + aw / 2, 2.0, 2.0 + ad)
    if p["map_clean"]:
        mA = rigid_at(20.5, 2.0, pk, 22.2)
        sp("Комната анкет", "up", "work", "room", [rect(mA, *aold)], mA, aold)
    else:
        sp("Комната анкет", "up", "work", "room", [sector(*ank, 22.2, 22.2 + ad)],
           Room(aold, ank, (22.2, 22.2 + ad)), aold)
    ph_hz = (24.25 - XF) / RS                                   # дверь хоз. — посередине его стены, как в v2.1
    hz = (ph_hz - 1.45 / 23.85, ph_hz + 1.45 / 23.85)
    if p["map_clean"]:
        mH = rigid_at(24.25, 1.3, ph_hz, 21.5)
        sp("Хоз. помещение", "up", "serv", "room", [rect(mH, 22.8, 25.7, 1.3, 6.0)], mH, (22.8, 25.7, 1.3, 6.0))
    else:
        sp("Хоз. помещение", "up", "serv", "room", [sector(*hz, 21.5, 26.2)],
           Room((22.8, 25.7, 1.3, 6.0), hz, (21.5, 26.2)), (22.8, 25.7, 1.3, 6.0))
    # общая лестница наверху: площадка и проём марша (жёстко)
    sp("Общая лестница (верх)", "up", "stair", "room", [rect(mSt, -7.7, -5.9, -9.6, -7.4)], mSt, (-7.7, -5.9, -9.6, -7.4))
    sp("Проём общей лестницы", "up", "stair", "void", [rect(mSt, -6.0, 1.9, -9.6, -7.9)], mSt, (-6.0, 1.9, -9.6, -7.9))
    # общий зал: сектор, площадка лестницы входит в его юго-восточный угол (зал огибает её)
    lw = [mSt.P(-8.0, yy) for yy in (-9.9, -7.1)]               # западная кромка площадки со стеной
    phi_w = min(polar(q)[0] for q in lw)
    r_n = max(math.hypot(*mSt.P(xx, -7.1)) for xx in (-8.0, -7.4, -6.8, -6.2, -5.6)) + 0.05
    r_n = max(r_n, max(math.hypot(*mSt.P(xx, -7.6)) for xx in (-5.6, -3.0, 0.0, 2.2)))
    H1 = p["phi_H1"]
    hall_l, hall_r1 = (SMALL["hall"]) if p["small"] else (10.0, 20.2)
    H0 = phi_w - hall_l / 15.2
    r_m = 18.3                                                  # кабинет координатора с 18,5: стена 0,2 м
    # мебель зала — в основном секторе H0…φ_w; выступ φ_w…H1 у площадки — свободный проход к B
    hold = (-8.0 - hall_l, -8.0, -10.0, hall_r1 - 20.2)
    def arcp(a, b, r, step=0.25):
        n = max(2, int(abs(b - a) * r / step) + 1)
        return [W(a + (b - a) * i / n, r) for i in range(n + 1)]
    # один контур без внутреннего шва: основной сектор H0…φ_w + выступ φ_w…H1 к B (раньше — два куска внахлёст:
    # на плане лишняя косая линия, в 3D мерцание пола; автор 08.12 «перепроверь пересечения»)
    hall_poly = (arcp(H0, phi_w, 10.2) + arcp(phi_w, H1, r_n) + arcp(H1, phi_w, r_m) + arcp(phi_w, H0, hall_r1))
    sp("Общая зона", "up", "live", "hall", [hall_poly],
       Room(hold, (H0, phi_w), (10.2, hall_r1), prop=True), hold)
    M["Общая зона"].geo = dict(H0=H0, H1=H1, phi_w=phi_w, r_n=r_n)
    b0 = H1 - 0.3 / 17.2                                         # B открыт в зал
    b1 = phiT - 1.3 / 17.2
    sp("Верхний коридор", "up", "work", "corr", [sector(b0, b1, 16.2, 18.2)], mB, (-8.1, 13.7, -4.0, -2.0),
       vaults=[("arc", 17.2, b0, b1, 2.0)])
    pc = polar(mB.P(-5.0, -1.85))[0]
    ow, od = SMALL["coord"] if p["small"] else (5.0, 4.7)
    co = (pc - ow / 2 / (18.5 + od / 2), pc + ow / 2 / (18.5 + od / 2))
    oold = (-5.0 - ow / 2, -5.0 + ow / 2, -1.7, -1.7 + od)
    sp("Кабинет координатора", "up", "work", "room", [sector(*co, 18.5, 18.5 + od)],
       Room(oold, co, (18.5, 18.5 + od)), oold)
    # медкабинет и склад мед. — на внешней стене зала (повёрнуты: старая x → радиус, y → по часовой)
    pm = p["phi_m"]
    mw, mdp = SMALL["med"] if p["small"] else (5.9, 6.2)
    m0 = hall_r1 + 0.3; m1 = m0 + mdp; mrm = (m0 + m1) / 2
    mk1 = pm + mw / 2 / mrm + 0.05 / mrm; mk0 = mk1 - mw / mrm
    mold = (-18.3 - mdp, -18.3, -3.25 - mw / 2, -3.25 + mw / 2)
    mMK = Room(mold, (mk0, mk1), (m0, m1), ax_phi="y", sg_phi=1, sg_r=-1)
    sp("Медкабинет", "up", "work", "room", [sector(mk0, mk1, m0, m1)], mMK, mold)
    smw = SMALL["medsk"] if p["small"] else 3.5
    if p["small"]:              # SZ-B: у западного края зала места нет (жилое крыло) — склад по другую сторону
        sm0 = mk1 + 0.3 / mrm; sm1 = sm0 + smw / mrm
    else:
        sm1 = mk0 - 0.3 / mrm; sm0 = sm1 - smw / mrm
    smold = (-18.3 - mdp, -18.3, -8.3 - smw / 2, -8.3 + smw / 2) if p["small"] else (-24.5, -18.3, -10.0, -6.5)
    sp("Склад мед.", "up", "work", "room", [sector(sm0, sm1, m0, m1)],
       Room(smold, (sm0, sm1), (m0, m1), ax_phi="y", sg_phi=1, sg_r=-1), smold)
    # жилое крыло: дуга A продолжает кольцо против часовой за западной стеной зала
    rA, wA, rw, rd = p["rA"], p["wA"], p["room_w"], p["room_d"]
    ri0, ri1 = rA - wA / 2 - 0.3 - rd, rA - wA / 2 - 0.3            # внутренние жилые
    ro0, ro1 = rA + wA / 2 + 0.3, rA + wA / 2 + 0.3 + rd            # внешние
    rim = ri0                                                    # ширина жилой задаётся у дальней (узкой) стены
    pitch = (rw + p["gap_in"]) / rim
    start = H0 - 0.5 / rim
    NW = p.get("wing_n", 4)
    names_in = [f"Жилая {2 * k + 1}" for k in range(NW - 1)] + ["Душевая"]   # старые западные → внутрь
    names_out = [f"Жилая {2 * k + 2}" for k in range(NW - 1)] + ["Санузлы"]  # старые восточные → наружу
    OLDR = {"Жилая 1": (-18.2, -14.3, 0.3, 3.7), "Жилая 3": (-18.2, -14.3, 4.0, 7.4), "Жилая 5": (-18.2, -14.3, 7.7, 11.1),
            "Душевая": (-18.2, -14.3, 11.4, 14.8), "Жилая 2": (-11.7, -7.8, 0.3, 3.7), "Жилая 4": (-11.7, -7.8, 4.0, 7.4),
            "Жилая 6": (-11.7, -7.8, 7.7, 11.1), "Санузлы": (-11.7, -7.8, 11.4, 14.8),
            "Жилая 7": (-18.2, -14.3, 11.4, 14.8), "Жилая 8": (-11.7, -7.8, 11.4, 14.8)}   # WN: свои карты комнат
    centers = []
    wing = p.get("wing", "gaps")
    if wing == "gaps":
        for i in range(NW):
            pcen = start - rw / 2 / rim - i * pitch
            centers.append(pcen)
            for nm, (r0_, r1_) in ((names_in[i], (ri0, ri1)), (names_out[i], (ro0, ro1))):
                hw = rw / 2 / (ro0 if (p["small"] and r0_ == ro0) else rim)
                sp(nm, "up", "live", "room", [sector(pcen - hw, pcen + hw, r0_, r1_)],
                   Room(OLDR[nm], (pcen - hw, pcen + hw), (r0_, r1_), ax_phi="y", sg_phi=-1, sg_r=1), OLDR[nm])
        endA = centers[-1] - (rw / 2 + p["gap_in"]) / rim
    else:
        # WG (автор 08.12, обсуждение): жилые сомкнуты общими стенами — без клиньев пустоты между ними.
        # Шаг задаёт внутренний ряд у стены коридора; внешний ряд мельче, чтобы площади были равны.
        WT = 0.25                                                   # общая стена между жилыми
        wi, din = WING["w_in"], WING["d_in"]
        ri1 = rA - wA / 2 - 0.3; ri0 = ri1 - din
        pa = (wi + WT) / ri1                                        # угловой шаг
        a_in = pa / 2 * (ri1 ** 2 - ri0 ** 2) - WT * din           # площадь внутренней
        ro0 = rA + wA / 2 + 0.3
        ro1 = math.sqrt(ro0 ** 2 + 2 * (a_in + WT * 3.0) / pa)      # внешняя той же площади
        st0 = H0 - 0.5 / ri1
        off = pa / 2 if wing == "stagger" else 0.0
        WROOMS[:] = []
        for i in range(NW):
            for nm, (r0_, r1_), o in ((names_in[i], (ri0, ri1), 0.0), (names_out[i], (ro0, ro1), off)):
                b1 = st0 - i * pa - o; b0 = b1 - pa + WT / r0_
                sp(nm, "up", "live", "room", [sector(b0, b1, r0_, r1_)],
                   Room(OLDR[nm], (b0, b1), (r0_, r1_), ax_phi="y", sg_phi=-1, sg_r=1), OLDR[nm])
                WROOMS.append((nm, b0, b1, r0_, r1_))
            centers.append(st0 - (i + 0.5) * pa)
        endA = min(w[1] for w in WROOMS) - 0.3 / rA
    endA4 = endA + (NW - 4) * (pa if wing != "gaps" else pitch)     # WN: где был шлюз при 4 парах — конец тоннеля держим там
    # шлюз, аварийный выход, тоннель — дальше по дуге
    sl1 = endA; sl0 = sl1 - 3.7 / rA
    aw0, aw1 = rA - 2.0 - 0.3 - 2.9, rA - 2.0 - 0.3
    av1 = sl1; av0 = av1 - 2.3 / ((aw0 + aw1) / 2)
    tn1 = sl0 - 0.3 / rA; tn0 = (endA4 - 3.7 / rA) - 0.3 / rA - 11.7 / rA
    sp("Шлюз", "up", "serv", "room", [sector(sl0, sl1, rA - 2.0, rA + 2.0)],
       Room((-15.0, -11.0, 15.3, 19.0), (sl0, sl1), (rA - 2.0, rA + 2.0), ax_phi="y", sg_phi=-1), (-15.0, -11.0, 15.3, 19.0))
    # аварийный выход (BP2-B у шлюза) перенесён в торец узла переходов, нижний уровень (AX-C2, автор 09.12)
    a0_ = H0 + 0.25 / rA; a1_ = sl1 + 0.3 / rA                 # A заходит в зал (открытый стык)
    LA = (a0_ - a1_) * rA
    mA = Lin("y", 0.0, H0, rA, sg=-1, sc=-13.0, kr=wA / 2.0, ka=((H0 - a1_) * rA) / 15.0)
    sp("Коридор жилого блока", "up", "live", "corr", [sector(a1_, a0_, rA - wA / 2, rA + wA / 2)], mA, (-14.0, -12.0, -0.1, 15.0),
       vaults=[("arc", rA, a1_, a0_, wA)])
    mTn = Lin("y", 19.3, tn1, rA, sg=-1, sc=-13.0)
    sp("Тоннель к порталу (BP1)", "up", "serv", "corr", [sector(tn0, tn1, rA - 1.0, rA + 1.0)], mTn, (-14.0, -12.0, 19.3, 31.0),
       vaults=[("arc", rA, tn0, tn1, 2.0)])

    # ================= ДВЕРИ
    def door(lvl, mapname, x, y, ax, w, zone, between, mp=None, depth=1.6):
        m = mp or M[mapname].map
        pt = m.P(x, y)
        u = m.axis(x, y, "y" if ax == "x" else "x")            # направление прохода
        D.append(Door(lvl, pt, math.atan2(u[1], u[0]), w, zone, between, depth=depth, name=f"{between[0]}|{between[1]}"))

    for i in range(NW):
        for nm, xd in ((names_in[i], -14.15), (names_out[i], -11.85)):
            yd = (OLDR[nm][2] + OLDR[nm][3]) / 2
            door("up", nm, xd, yd, "y", 0.9, "live", (nm, "Коридор жилого блока"))
    door("up", "Шлюз", -13.0, 15.15, "x", 1.2, "serv", ("Шлюз", "Коридор жилого блока"))
    door("up", "Шлюз", -13.0, 19.15, "x", 1.6, "serv", ("Шлюз", "Тоннель к порталу (BP1)"))
    door("up", None, -8.3, -8.5, "y", 1.4, "stair", ("Общая лестница (верх)", "Общая зона"), mp=mSt, depth=2.4)
    nS, nJ = ("Восточный служебный коридор",) * 2 if p["map_clean"] else ("ниша С", "ниша Ю")
    door("up", None, 20.5, -1.85, "x", 1.0, "work", ("Кабинет руководителя", nJ), mp=mE)
    door("up", None, 20.5, 1.85, "x", 1.0, "work", ("Комната анкет", nS), mp=mE)
    door("up", None, 25.85, 0.0, "y", 1.0, "stair", ("Восточный служебный коридор", "Площадка"), mp=mE)
    door("up", "Медкабинет", -18.15, -3.2, "y", 1.0, "work", ("Медкабинет", "Общая зона"))
    door("up", "Склад мед.", -18.15, -8.3, "y", 1.0, "work", ("Склад мед.", "Общая зона"))
    door("up", None, -5.0, -1.85, "x", 1.0, "work", ("Кабинет координатора", "Верхний коридор"), mp=mB)
    door("up", None, 13.85, -3.0, "y", 1.6, "corr", ("Верхний коридор", "Поворот"), mp=mB)
    door("up", None, 24.25, 1.15, "x", 0.9, "serv", ("Хоз. помещение", "Восточный служебный коридор"), mp=mE)
    # низ
    pd = gD + 0.0                                               # дверь поста — в наружной стене G у торца
    D.append(Door("low", W(gD, 15.35), math.atan2(*reversed(nvec(gD))) if False else math.atan2(nvec(gD)[1], nvec(gD)[0]),
                  1.0, "work", ("Западная галерея", "Радиопост"), name="Западная галерея|Радиопост"))
    door("low", None, 13.6, 1.2, "x", 1.0, "serv", ("Кладовая", "Нижний коридор"), mp=mE)
    door("low", None, 1.75, -4.0, "y", 1.2, "serv", ("Техническая", "Узел переходов"), mp=mF)
    door("low", None, 1.75, 3.5, "y", 1.4, "live", ("Кухня", "Узел переходов"), mp=mF)
    door("low", "Кухня", KD[0], kold[3] + 0.15, "x", 1.0, "serv", ("Кухня", "Склад"))
    door("low", "Кухня", KD[1], kold[3] + 0.15, "x", 1.0, "serv", ("Кухня", "Снаряжение"))
    door("low", None, 4.05, -3.0, "y", 1.2, "serv", ("Узел переходов", "Холодный склад"), mp=mF)
    door("low", None, 17.0, -4.85, "x", 1.4, "serv", ("Западная галерея", "Машинный зал (агрегаты)"), mp=mG)
    door("low", None, 25.0, 1.4, "x", 1.0, "work", ("Нижний коридор", "Узел связи"), mp=mE)
    door("low", None, 4.05, 0.0, "y", 1.6, "serv", ("Узел переходов", "Нижний коридор"), mp=mF)
    door("low", None, 4.05, -6.0, "y", 1.6, "serv", ("Узел переходов", "Западная галерея"), mp=mF)
    door("low", None, 2.85, 5.15, "x", 0.9, "serv", ("Узел переходов", "Аварийный выход"), mp=mF)

    maps = dict(F=mF, St=mSt, Sh=mSh, T=mT, E=mE, G=mG, B=mB, A=mA, K=mK, MK=mMK)
    model = dict(M=M, D=D, maps=maps, phiT=phiT, phiS=phiS, gD=gD, gEnd=gEnd, p=p)
    model["routes"] = routes(model)
    return model


SX_OLD = 26.0


# ---------------------------------------------------------------- маршруты по новой геометрии
def routes(md):
    M, mp = md["M"], md["maps"]
    phiT, phiS, gD = md["phiT"], md["phiS"], md["gD"]
    g = M["Общая зона"].geo
    H1, phi_w, r_n = g["H1"], g["phi_w"], g["r_n"]

    def P3(m, x, y, z): q = m.P(x, y); return ("p", (q[0], q[1], z))
    def A3(phi, r, z): q = W(phi, r); return ("p", (q[0], q[1], z))
    def ARC(r): return ("arc", r)
    LAND = P3(mp["Sh"], 26.7, 0, 4); C_S = A3(phiS, RS, 4); C0 = A3(phiT, RS, 4); TB = A3(phiT, 17.2, 4)
    E1 = A3(H1 - 0.6 / 17.2, 17.2, 4)
    KN = A3(phi_w - 0.4 / r_n, r_n + 0.4, 4)                     # угол зала у площадки лестницы
    DS = P3(mp["St"], -8.0, -8.5, 4); TOP = P3(mp["St"], -6, -8.7, 4)
    FOOT = P3(mp["St"], 0.9, -8.7, 0); F0 = P3(mp["F"], 2.9, -8.7, 0)
    MDOOR = P3(mp["MK"], -18.15, -3.2, 4)
    MED = P3(mp["MK"], *(SMALL["med_pt"] if md["p"]["small"] else (-23, -3)), 4)
    kx, ky = SMALL["kit_pt"] if md["p"]["small"] else (-6, 4.5)
    KIT = [P3(mp["K"], kx, ky, 0), P3(mp["F"], 1.75, 3.5, 0), P3(mp["F"], 2.9, 3.5, 0)]
    mTX = M["Техническая"].map
    tx, ty = SMALL["tech_pt"] if md["p"]["small"] else (-2, -4)
    TECH = [P3(mTX, tx, ty, 0), P3(mp["F"], 1.75, -4, 0), P3(mp["F"], 2.9, -4, 0)]
    rp = rp_points(md)
    RADIO = [("p", rp["desk_pt"] + (0,)), ("p", rp["door_in"] + (0,)), A3(gD, 14.2, 0), ARC(14.2), A3(0.0, 14.2, 0)]
    EAST = [A3(0.0, RS, 0), ARC(RS), A3(phiS, RS, 0), P3(mp["Sh"], 32.3, -0.3, 0)]
    UPST = [P3(mp["Sh"], 32.3, -1.05, 0), P3(mp["Sh"], 27.5, -1.05, 4), LAND]
    RING = [F0, FOOT, TOP, DS, KN, E1, ARC(17.2), TB, C0, ARC(RS), C_S, LAND]
    F_UP = lambda y0: [P3(mp["F"], 2.9, y0, 0)]
    NEW = {
     "R1": [P3(mp["E"], 20.5, 0, 4), ARC(RS), C_S, LAND],
     "R2": [P3(mp["E"], 20.5, 1.85, 4), P3(mp["E"], 20.5, 0, 4), ARC(RS), C0, TB, ARC(17.2), E1, MDOOR, MED],
     "R3": RADIO + EAST,
     "R4": KIT + EAST,
     "R5": TECH + EAST,
     "R6": KIT + RING,
     "R7": KIT + EAST + UPST,
     "R8": TECH + RING,
     "R9": TECH + EAST + UPST,
     "R10": RADIO + [F0] + RING[1:],
     "R11": RADIO + EAST + UPST,
     "R12": [LAND, C_S, ARC(RS), C0, TB, ARC(17.2), E1, MDOOR, MED],
     # R13 — 11.12 (автор принял 46,1 м): зал в обход обеденного стола через середину, на кухне — между шкафом и столом
     "R13": [MED, MDOOR] + ([("p", (-14.4, -7.85, 4))] if md["p"]["small"] else []) + [DS, TOP, FOOT, F0, P3(mp["F"], 2.9, 3.5, 0),
             P3(mp["F"], 1.75, 3.5, 0)] + ([("p", (-22.0, 10.9, 0))] if md["p"]["small"] else []) + [KIT[0]],
     "R14": [P3(mp["E"], 25, 1.4, 0), P3(mp["E"], 25, 0, 0), ARC(RS), A3(phiS, RS, 0), P3(mp["Sh"], 32.3, -0.3, 0)],
     "R15": [TOP, DS, KN, E1, ARC(17.2), TB],
     "R16": [P3(M["Кабинет координатора"].map, -5, 0, 4), P3(mp["B"], -5, -3, 4), ARC(17.2), TB, C0, ARC(RS), C_S, LAND],
    }
    out = {}
    for k, seq in NEW.items():
        pts = [seq[0][1]]; arc = None
        for it in seq[1:]:
            if it[0] == "arc": arc = it[1]; continue
            q = it[1]
            if arc:
                a, r0 = polar(pts[-1][:2]); b, _ = polar(q[:2])
                for i in range(1, 41):
                    pp = W(a + (b - a) * i / 40, arc); pts.append((pp[0], pp[1], q[2]))
                arc = None
            else:
                pts.append(q)
        out[k] = pts
    return out


# ---------------------------------------------------------------- радиопост: расстановка заново (окно у двери, стол у дальней стены)
def rp_points(md):
    g = md["M"]["Радиопост"].geo; phiS = g["phiS"]; gD = md["gD"]
    ph_win = polar(md["maps"]["Sh"].P(SX_OLD + 6.75, -1.5))[0]    # середина окна W1 (SX + 6,35…7,15)
    desk_ph = g["a"] + 1.2 / 15.9                                # стол — у дальнего торца, вдоль внутренней стены
    return dict(ph_win=ph_win, desk_ph=desk_ph,
                desk_pt=W(desk_ph, 16.9),                        # где сидит оператор
                door_in=W(gD, 15.95))                            # на пороге внутри поста


def rp_furniture(md):
    """(имя, центр мира, угол оси «длины», длина, глубина, z0, z1) — мебель поста в новой расстановке."""
    g = md["M"]["Радиопост"].geo; phiS = g["phiS"]
    q = rp_points(md)
    tS = tvec(phiS); aS = math.atan2(tS[1], tS[0])
    shaft = md["maps"]["Sh"]
    out = []
    dph = q["desk_ph"]
    out.append(("стол оператора", W(dph, 15.5 + 0.35), math.atan2(tvec(dph)[1], tvec(dph)[0]), 2.2, 0.7, 0.0, 0.75))
    out.append(("стул", W(dph, 16.5), math.atan2(tvec(dph)[1], tvec(dph)[0]), 0.44, 0.44, 0.0, 0.46))
    out.append(("спинка", W(dph, 16.5 + 0.19), math.atan2(tvec(dph)[1], tvec(dph)[0]), 0.44, 0.06, 0.46, 0.92))
    # стойка приёмника — у стены шахты, 1,6 м до окна; табличка — на лицевой стороне (к комнате)
    xs = SX_OLD + 6.75 - 1.6
    out.append(("стойка приёмника", shaft.P(xs, -1.8 - 0.275), shaft.ang(xs, -2.0), 1.3, 0.55, 0.0, 2.0))
    out.append(("переговорное устройство", shaft.P(SX_OLD + 6.75, -1.8 - 0.03), shaft.ang(SX_OLD + 6.75, -1.8), 0.4, 0.06, 0.85, 1.05))
    out.append(("табличка на стойке", shaft.P(xs + 0.25, -1.8 - 0.56), shaft.ang(xs + 0.25, -2.3), 0.3, 0.02, 1.25, 1.35))
    return out


# ---------------------------------------------------------------- проверки
def pip(pt, poly):
    x, y = pt; ins = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: ins = not ins
    return ins


def raster_overlaps(md, S=10):
    """Наложение помещений одного уровня (растр 10 пикс/м; стены 0,2 м не в счёт). Коридоры с коридорами и
    стыки «открыто» (зал—B, зал—A, F—стык) не считаются."""
    from PIL import Image, ImageDraw
    import numpy as np
    from scipy.ndimage import binary_erosion
    OPEN = [{"Общая зона", "Верхний коридор"}, {"Общая зона", "Коридор жилого блока"}, {"Поворот", "Восточный служебный коридор"},
            {"Узел переходов", "стык лестницы и F"}, {"Общая лестница (низ)", "стык лестницы и F"},
            {"Узел переходов", "Общая лестница (низ)"}, {"Нижний коридор", "Шахта (подножие)"},
            {"Общая лестница (верх)", "Проём общей лестницы"}, {"Восточный служебный коридор", "ниша С"},
            {"Восточный служебный коридор", "ниша Ю"}]
    bad = []
    for lvl in ("up", "low"):
        sps = [s for s in md["M"].values() if s.lvl == lvl]
        allp = [q for s in sps for pl in s.polys for q in pl]
        mx, my = min(q[0] for q in allp) - 2, min(q[1] for q in allp) - 2
        Wd = int((max(q[0] for q in allp) - mx + 2) * S); Hd = int((max(q[1] for q in allp) - my + 2) * S)
        masks = []
        for s in sps:
            im = Image.new("1", (Wd, Hd), 0); d = ImageDraw.Draw(im)
            for pl in s.polys:
                d.polygon([((q[0] - mx) * S, (q[1] - my) * S) for q in pl], fill=1)
            masks.append((s, binary_erosion(np.array(im), iterations=1)))
        for i in range(len(masks)):
            for j in range(i + 1, len(masks)):
                a, b = masks[i], masks[j]
                if {a[0].name, b[0].name} in OPEN: continue
                ov = (a[1] & b[1]).sum() / S / S
                if ov > 0.05: bad.append((lvl, a[0].name, b[0].name, round(ov, 2)))
    return bad


OPEN_JOINTS = [{"Общая зона", "Верхний коридор"}, {"Общая зона", "Коридор жилого блока"},
               {"Поворот", "Восточный служебный коридор"}, {"Узел переходов", "стык лестницы и F"},
               {"Общая лестница (низ)", "стык лестницы и F"}, {"Узел переходов", "Общая лестница (низ)"},
               {"Нижний коридор", "Шахта (подножие)"}, {"Общая лестница (верх)", "Проём общей лестницы"},
               {"Восточный служебный коридор", "ниша С"}, {"Восточный служебный коридор", "ниша Ю"}]


def wall_check(md, wall_min=0.15, open_min=0.03, S=100):
    """Стены и открытые стыки. Разные помещения: зазор (стена) ≥ wall_min. Открытые стыки и куски одного
    помещения: перекрытие вглубь ≥ open_min — иначе резаки в Blender касаются по общей грани и оставляют плёнку
    или клинья (так было с нишами C и углом зала у координатора)."""
    from PIL import Image, ImageDraw
    import numpy as np

    def ps(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy
        t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
        return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)

    def gap(P, Q):
        return min(min(ps(p, Q[j], Q[(j + 1) % len(Q)]) for p in P for j in range(len(Q))),
                   min(ps(q, P[j], P[(j + 1) % len(P)]) for q in Q for j in range(len(P))))

    def depth(PA, PB):
        xs = [q[0] for p in PA + PB for q in p]; ys = [q[1] for p in PA + PB for q in p]
        x0, y0 = min(xs) - 1, min(ys) - 1
        w, h = int((max(xs) + 1 - x0) * S), int((max(ys) + 1 - y0) * S)

        def mk(polys):
            im = Image.new("1", (w, h), 0); d = ImageDraw.Draw(im)
            for pl in polys: d.polygon([((q[0] - x0) * S, (q[1] - y0) * S) for q in pl], fill=1)
            return np.array(im)
        ov = mk(PA) & mk(PB)
        if not ov.any(): return 0.0
        yy, xx = np.nonzero(ov)
        ext = max(xx.max() - xx.min(), yy.max() - yy.min()) / S
        return ov.sum() / S / S / max(ext, 1e-6)

    bad = []
    sps = [s for s in md["M"].values()]
    for i, a in enumerate(sps):
        for b in sps[i + 1:]:
            if a.lvl != b.lvl or a.name == b.name: continue
            g = min(gap(P, Q) for P in a.polys for Q in b.polys)
            if {a.name, b.name} in OPEN_JOINTS:
                dp = depth(a.polys, b.polys)
                if dp < open_min: bad.append((a.lvl, a.name, b.name, f"открытый стык, перекрытие {dp:.3f} м"))
            elif g < wall_min + 0.5:
                dp = depth(a.polys, b.polys)
                if dp > 0.012 or g < wall_min:
                    bad.append((a.lvl, a.name, b.name, f"стена {g:.3f} м" if dp <= 0.012 else f"наложение {dp:.3f} м"))
    for s in sps:
        for i in range(len(s.polys)):
            for j in range(i + 1, len(s.polys)):
                dp = depth([s.polys[i]], [s.polys[j]])
                if 0 < dp < open_min or (dp == 0 and gap(s.polys[i], s.polys[j]) < wall_min):
                    bad.append((s.lvl, s.name, f"части {i}/{j}", f"перекрытие {dp:.3f} м"))
    return bad


def door_check(md):
    """Каждая дверь пробивает стену в оба соседних помещения (вырез заходит в каждое ≥ 0,15 м)."""
    bad = []
    M = md["M"]
    for d in md["D"]:
        u = (math.cos(d.ang), math.sin(d.ang))
        for side in (-1, 1):
            hit = None
            for k in range(1, 9):
                q = add(d.p, mul(u, side * (0.1 * k)))
                for nm in d.between:
                    s = M.get(nm)
                    if s and any(pip(q, pl) for pl in s.polys): hit = (nm, 0.1 * k); break
                if hit: break
            if not hit or hit[1] > d.depth / 2 - 0.15:
                bad.append((d.name, side, hit))
        # обе стороны — разные помещения
    return bad


def bent_poly(m, x0, x1, y0, y1, step=0.25):
    nx = max(1, int((x1 - x0) / step)); ny = max(1, int((y1 - y0) / step))
    pts = [m.P(x0 + (x1 - x0) * i / nx, y0) for i in range(nx)] + [m.P(x1, y0 + (y1 - y0) * i / ny) for i in range(ny)]
    pts += [m.P(x1 - (x1 - x0) * i / nx, y1) for i in range(nx)] + [m.P(x0, y1 - (y1 - y0) * i / ny) for i in range(ny)]
    return pts


BUILTIN = ("стеллаж", "полки", "шкафчики", "рабочие столы", "перегородка", "умывальники", "скамья", "стеллаж с папками",
           "стеллаж для обуви", "книжный шкаф", "ковёр")


# перестановки v3 (в старых координатах): зал уже у внутренней стены, восточная стена зала — дверь лестницы
FURN_FIX = {
    ("Общая зона", "диван", -8.85): (-17.9, -17.05, -7.3, -5.3),        # от двери лестницы — к западной стене
    ("Общая зона", "счётчик дней", -8.04): None,                         # дубль: счётчик висит на северной стене
    ("Общая зона", "доска объявлений", -17.4): (-11.0, -9.6, -0.04, 0.0),  # не у двери склада мед.
    ("Общая зона", "полка пластинок", -14.7): (-18.0, -17.6, -9.4, -9.0),
    ("Общая зона", "тумба проигрывателя", -16.0): (-15.7, -14.5, -10.0, -9.55),
    ("Общая зона", "проигрыватель", -15.75): (-15.45, -14.95, -9.95, -9.6),
    ("Машинный зал (агрегаты)", "фильтровентиляция", 14.0): (15.43, 17.03, -2.4, -1.3),
    ("Машинный зал (агрегаты)", "резервуар", 23.5): (23.5, 25.3, -3.4, -1.4),   # к внешней стене: зал короче у шахты, дверь G рядом
    ("Шлюз", "скамья", -15.0): (-15.0, -14.6, 17.6, 18.95),
    # Медкабинет — как на принятом кадре 39-1 (автор 10.12: «сверху повтори его»): стол по центру дальней стены,
    # копир на тумбе — в дальнем правом углу отдельно (0,55 м до стола), шкаф справа у двери, кушетка вдоль левой стены
    # головой к дальней, щит ключей — левая стена у двери; раковины на 39-1 нет
    ("Медкабинет", "стол медика", -22.7): (-22.7, -21.95, -4.0, -2.4),
    ("Медкабинет", "стул", -21.77): (-21.77, -21.33, -3.42, -2.98),
    ("Медкабинет", "спинка", -21.39): (-21.39, -21.33, -3.42, -2.98),
    ("Медкабинет", "кушетка", -22.7): (-22.6, -20.7, -5.2, -4.55),
    ("Медкабинет", "тумба копира", -21.85): (-22.7, -22.1, -1.85, -1.25),
    ("Медкабинет", "копир", -21.8): (-22.65, -22.15, -1.8, -1.3),
    ("Медкабинет", "стеклянный шкаф", -21.0): (-20.2, -18.9, -1.7, -1.25),
    ("Медкабинет", "щит ключей", -19.3): (-19.7, -19.1, -5.25, -5.21),
    ("Медкабинет", "раковина", -19.9): None,
}
# SZ-B: мебель уменьшенных комнат расставлена заново (старые координаты новых прямоугольников, см. build()).
# (помещение, имя, x0, x1, y0, y1, z0, z1); цвет берётся у вещи с тем же именем из FURN v2.1.
def _small_furn():
    F = []
    f = lambda *a: F.append(a)

    def ch(room, x, y, face):
        f(room, "стул", x - 0.22, x + 0.22, y - 0.22, y + 0.22, 0.0, 0.46)
        bx = {"N": (x - 0.22, x + 0.22, y - 0.22, y - 0.16), "S": (x - 0.22, x + 0.22, y + 0.16, y + 0.22),
              "E": (x - 0.22, x - 0.16, y - 0.22, y + 0.22), "W": (x + 0.16, x + 0.22, y - 0.22, y + 0.22)}[face]
        f(room, "спинка", *bx, 0.46, 0.92)
    K = "Кабинет руководителя"            # 18,4…22,6 × −8,0…−2,0; дверь — север, x 20,5
    f(K, "стол", 19.7, 21.3, -7.05, -6.3, 0.0, 0.75)
    f(K, "кресло", 20.2, 20.8, -7.75, -7.2, 0.0, 1.05)
    f(K, "шкаф со стеклом", 22.15, 22.6, -6.8, -5.4, 0.0, 1.9)
    f(K, "приставной столик", 18.4, 18.95, -6.6, -5.85, 0.0, 0.7)
    f(K, "принтер", 18.45, 18.9, -6.5, -5.95, 0.7, 0.92)
    f(K, "раскладушка", 18.4, 18.58, -4.75, -3.95, 0.0, 1.0)     # K-A (автор 08.12): сложена, стоит у стены, не разложена
    f(K, "спальник", 18.62, 18.95, -4.7, -4.0, 0.0, 0.28)       # скатан, у её ножек
    f(K, "ковёр", 19.3, 21.9, -7.3, -3.0, 0.0, 0.012)
    f(K, "план эвакуации", 21.55, 22.15, -8.0, -7.97, 1.3, 1.75)
    f(K, "дорожная сумка", 21.6, 22.1, -5.1, -4.7, 0.0, 0.32)
    A = "Комната анкет"                   # 18,7…22,3 × 2,0…5,6; дверь — юг, x 20,5
    f(A, "стол", 19.6, 21.4, 4.3, 5.05, 0.0, 0.75); ch(A, 20.5, 5.33, "S")
    f(A, "стеллаж", 18.7, 19.15, 2.9, 5.4, 0.0, 1.9)
    C = "Кабинет координатора"            # −6,9…−3,1 × −1,7…2,1; дверь — юг, x −5,0
    f(C, "стол", -6.0, -4.4, 1.4, 2.1, 0.0, 0.75); ch(C, -5.2, 0.95, "N")
    f(C, "стеллаж с папками", -3.55, -3.1, -0.9, 1.3, 0.0, 2.0); ch(C, -6.45, -0.2, "E")
    M = "Медкабинет"                      # −22,7…−18,3 (x — вглубь, дверь у −18,3) × −5,25…−1,25
    f(M, "стол медика", -22.7, -21.95, -3.25, -1.65, 0.0, 0.75); ch(M, -21.55, -2.45, "W")
    f(M, "кушетка", -22.7, -22.0, -5.2, -3.35, 0.0, 0.6)
    f(M, "тумба копира", -21.85, -21.25, -1.85, -1.25, 0.0, 0.6)
    f(M, "копир", -21.8, -21.3, -1.8, -1.3, 0.6, 0.95)
    f(M, "стеклянный шкаф", -21.0, -19.7, -1.7, -1.25, 0.0, 1.9)
    f(M, "щит ключей", -21.15, -20.65, -5.25, -5.21, 1.33, 1.78)   # 09.12, FINAL 39-1: левая от двери (южная) стена, центр ≈ 1,55 м; ближе к двери выходит из угла 18 мм
    f(M, "раковина", -19.9, -19.4, -5.25, -4.8, 0.0, 0.85)
    S = "Склад мед."                      # −22,7…−18,3 × −9,8…−6,8; дверь у −18,3, y −8,3
    f(S, "стеллаж", -22.7, -22.2, -9.6, -7.0, 0.0, 2.0)
    f(S, "стеллаж", -21.9, -19.9, -9.8, -9.3, 0.0, 2.0)
    f(S, "стеллаж", -21.9, -19.9, -7.3, -6.8, 0.0, 2.0)
    H = "Общая зона"                      # −16…−8 по дуге (пропорционально; запад — арка A, восток — лестница и выступ к B)
    #                                       × −10 (внутр., r 10,2) … −0,8 (внешн., r 19,4; двери медкаб. x −14,2, склада x −11,7)
    # столовая на 9 мест — у западной стены, вдоль жилого крыла. Середина зала — перекрёсток трёх проходов
    # (медкабинет ↔ общая лестница ↔ коридор B): мебель там стояла на пути Мики (R13); подбор — scratchpad fit2.py,
    # проходы свободны с запасом ≥ 0,4 м от стола и стульев (автор 08.12 «перепроверь пересечения»)
    tx, ty0, ty1 = -14.9, -5.7, -2.5
    f(H, "длинный стол", tx - 0.45, tx + 0.45, ty0, ty1, 0.0, 0.75)
    for k in range(4):
        yy = ty0 + 0.8 * (k + 0.5)
        ch(H, tx + 0.75, yy, "W"); ch(H, tx - 0.75, yy, "E")
    ch(H, tx, ty1 + 0.3, "S")
    # уголок с проигрывателем — у внутренней стены (там дуга короче: 1 старый м ≈ 0,68 м, центры разнесены с запасом)
    f(H, "книжный шкаф", -15.69, -14.69, -10.0, -9.6, 0.0, 2.0)
    f(H, "тумба проигрывателя", -14.03, -12.83, -10.0, -9.55, 0.0, 0.8)
    f(H, "проигрыватель", -13.68, -13.18, -9.95, -9.6, 0.8, 0.92)
    f(H, "полка пластинок", -12.3, -11.9, -10.0, -9.6, 0.0, 0.9)
    f(H, "ковёр", -14.8, -10.6, -9.4, -7.2, 0.0, 0.012)
    f(H, "диван", -14.2, -12.2, -7.85, -7.0, 0.0, 0.8)
    f(H, "диван", -15.95, -15.1, -7.9, -5.9, 0.0, 0.8)
    f(H, "кресло", -11.5, -10.75, -8.7, -7.9, 0.0, 0.85)
    f(H, "кулер", -4.6, -4.25, -2.35, -2.0, 0.0, 1.1)                 # в выступе к B (x > −8 — за восточной кромкой)
    f(H, "доска объявлений", -6.5, -5.3, -1.95, -1.91, 1.0, 1.9)
    T = "Техническая"                     # −5,4…1,6 × −5,7…−1,3; дверь — восток (x 1,6), y −4,0
    f(T, "панель отметки", -1.3, -0.5, -1.65, -1.3, 1.0, 1.8)   # ~4 м от двери (07, L215)
    f(T, "щит генератора", -5.3, -3.3, -1.75, -1.3, 0.0, 2.0)
    f(T, "насос", -3.5, -2.3, -5.6, -4.6, 0.0, 1.0)
    f(T, "насос", -2.0, -0.8, -5.6, -4.6, 0.0, 1.0)
    f(T, "бак суточного запаса", -5.35, -4.55, -5.65, -4.15, 0.0, 1.6)   # в углу: Дэн снимает щит (24-01) с x ≈ −4,1, y −4,4
    f(T, "верстак", -5.4, -4.7, -3.9, -2.0, 0.0, 0.9)
    Kx = "Кухня"                          # −5,4…1,6 × 1,5…6,5; дверь в F — восток, y 3,5; в склады — север, x −3,9 и −0,3
    f(Kx, "рабочие столы", -5.3, -3.1, 1.5, 2.1, 0.0, 0.9)
    f(Kx, "плита", -3.1, -1.9, 1.5, 2.15, 0.0, 0.92)
    f(Kx, "вытяжка", -3.2, -1.8, 1.5, 2.1, 1.85, 2.3)
    f(Kx, "рабочие столы", -1.9, 0.6, 1.5, 2.1, 0.0, 0.9)
    # терминал — там, где стоит Габриэль (kit_pt, 0,8 м от западной стены; раньше он стоял у холодильников в 2,4 м
    # от терминала), холодильники — ближе к рабочим столам; остров уже и ближе к столам — путь к двери в F свободен
    f(Kx, "холодильник", -5.4, -4.75, 3.0, 3.8, 0.0, 1.9)
    f(Kx, "холодильник", -5.4, -4.75, 3.85, 4.65, 0.0, 1.9)
    f(Kx, "стеллаж", -3.2, -1.0, 6.1, 6.5, 0.0, 1.8)
    f(Kx, "остров", -3.4, -1.4, 2.9, 3.6, 0.0, 0.9)
    f(Kx, "терминал кухни", -5.4, -5.35, 5.3, 5.9, 1.1, 1.5)
    Sk = "Склад"                          # −5,6…−2,2 × 7,0…11,0; дверь — юг, x −3,9
    f(Sk, "стеллаж", -5.6, -5.0, 8.0, 11.0, 0.0, 2.2)
    f(Sk, "стеллаж", -4.7, -3.1, 10.4, 11.0, 0.0, 2.2)
    f(Sk, "стеллаж", -2.8, -2.2, 8.0, 11.0, 0.0, 2.2)
    Sn = "Снаряжение"                     # −2,0…1,4 × 7,0…11,0; дверь — юг, x −0,3
    f(Sn, "шкафчики", -2.0, -1.5, 8.0, 11.0, 0.0, 2.0)
    f(Sn, "стеллаж", -1.2, 0.8, 10.5, 11.0, 0.0, 2.0)
    f(Sn, "стеллаж", 0.9, 1.4, 8.0, 10.2, 0.0, 2.0)
    Kl = "Кладовая"                       # 11,9…15,3 × 1,4…4,8; дверь — юг, x 13,6
    f(Kl, "полки", 11.9, 12.4, 2.6, 4.8, 0.0, 2.0)
    f(Kl, "полки", 12.7, 14.5, 4.3, 4.8, 0.0, 2.0)
    f(Kl, "полки", 14.8, 15.3, 2.6, 4.8, 0.0, 2.0)
    Mz = "Машинный зал (агрегаты)"         # 8,3…18,0 × −4,7…−1,3; дверь из G — юг, x 17,0
    f(Mz, "генератор", 8.6, 12.1, -3.6, -2.0, 0.0, 1.6)
    f(Mz, "генератор", 12.5, 16.0, -3.6, -2.0, 0.0, 1.6)
    f(Mz, "фильтровентиляция", 16.4, 17.8, -2.4, -1.3, 0.0, 2.2)
    U = "Узел связи"                      # 24,0…30,5 × 1,8…5,4; дверь — юг, x 25,0; стена шахты — y 1,8 при x > 26
    d = SMALL["us_d"]                     # мельче — вещи у дальней стены едут вместе с ней
    f(U, "стойка аппаратуры", 26.6, 28.0, 4.8 - d, 5.4 - d, 0.0, 2.0)
    f(U, "стол", 28.4, 30.0, 4.7 - d, 5.4 - d, 0.0, 0.75); ch(U, 29.2, 4.3 - d, "N")
    if P.get("us_fill"):                  # US-B: кросс у западного торца, вторая стойка в ряд, шкаф у восточного торца
        f(U, "кросс", 24.0, 24.45, 2.7, 5.2 - d, 0.0, 2.0)
        f(U, "стойка аппаратуры", 25.0, 26.4, 4.8 - d, 5.4 - d, 0.0, 2.0)
        f(U, "шкаф", 29.9, 30.5, 2.2, 3.3, 0.0, 2.0)
    f(U, "заслонка кабельного ввода", 26.4, 27.2, 1.8, 1.9, 0.5, 1.2)
    f(U, "заслонка вентиляции", 28.4, 29.4, 1.8, 1.9, 1.6, 2.3)
    return F


SMALL_FURN = _small_furn()
# SZ-B: крупные планы дела снимают вещь, которую в уменьшенной комнате переставили, — камеру и цель сдвигаем вместе с
# вещью (те же стена и ракурс, тот же отступ)
CAM_SUBJECT = {"39-2": ("Медкабинет", "стеклянный шкаф"), "39-3": ("Медкабинет", "стол медика"),
               "39-4": ("Медкабинет", "стеклянный шкаф"), "39-5": ("Медкабинет", "щит ключей"),
               "39-6": ("Медкабинет", "стол медика"), "24-09": ("Кабинет руководителя", "шкаф со стеклом"),
               "24-10": ("Кабинет руководителя", "стол"), "24-01": ("Техническая", "щит генератора")}


def cam_shift(cid, FURN):
    """Сдвиг (dx, dy) камеры кадра дела в старых координатах: центр вещи в SZ-B минус центр в v2.1."""
    if cid not in CAM_SUBJECT: return (0.0, 0.0)
    room, name = CAM_SUBJECT[cid]
    c = lambda it: ((it[2] + it[3]) / 2, (it[4] + it[5]) / 2)
    old = next(it for it in FURN if it[0] == room and it[1] == name)
    new = next(it for it in SMALL_FURN if it[0] == room and it[1] == name)
    return c(new)[0] - c(old)[0], c(new)[1] - c(old)[1]


# SZ-B: вещи дела и светильники v2.1, построенные в старых координатах больших комнат, — сдвиг (dx, dy) в тех же
# координатах до переноса в мир (bunker_ring_v3.map_object); ключ — начало имени объекта
V21_SHIFT = {
    "коробки HealthWay": (1.8, 0.35),          # на столе медика (стол переставлен к стене −22,7)
    "сирена общей зоны": (0.0, -0.8), "динамик общей зоны": (0.0, -0.8),     # внешняя стена зала теперь y −0,8
    "счётчик дней": (0.0, -0.8),
    "лампа анкет": (0.0, -0.3), "лоток анкет": (0.0, -0.3),                  # стол анкет ближе к двери на 0,3
}
SMALL_ROOMS = {r[0] for r in SMALL_FURN}

def _wing_furn():
    """WG-1: мебель жилых в старых координатах v2.1 (карта комнаты держит расстояние до ближней стены).
    Внутренние (запад, x −18,2 дальняя — −14,3 дверь): клин, дальняя стена узкая (~2,8 м) — кровати вдоль боковых
    стен изголовьем к дальней, одна тумбочка между ними; шкаф и столик у двери.
    Внешние (восток, x −11,7 дверь — −7,8 дальняя): широкие и неглубокие (~4,8…5,5 × 2,75) — кровати вдоль боковых
    стен, шкаф и столик у дальней стены между ними, дверь и проход у коридора свободны."""
    F = []
    f = lambda *a: F.append(a)
    def ch(room, x, y, face):
        f(room, "стул", x - 0.22, x + 0.22, y - 0.22, y + 0.22, 0.0, 0.46)
        bx = {"E": (x - 0.22, x - 0.16, y - 0.22, y + 0.22), "W": (x + 0.16, x + 0.22, y - 0.22, y + 0.22)}[face]
        f(room, "спинка", *bx, 0.46, 0.92)
    Y = {1: 0.3, 3: 4.0, 5: 7.7, 2: 0.3, 4: 4.0, 6: 7.7, 7: 11.4, 8: 11.4}   # 7, 8 — WN (при wing_n=5)
    for n, y0 in Y.items():
        nm = f"Жилая {n}"; y1 = y0 + 3.4; yc = (y0 + y1) / 2
        if n % 2:                                   # внутренняя
            far, s = -18.2, 1; near = -14.3
        else:                                       # внешняя
            far, s = -7.8, -1; near = -11.7
        bx = lambda a, b: (min(far + s * a, far + s * b), max(far + s * a, far + s * b))
        if True:                                    # автор 10.12 (и жилая 1 — 11.12, у каждого своя комната): одна односпальная кровать (~0,9 м), как простой номер отеля
            if n % 2:                               # внутренняя (клин): кровать по центру изголовьем к дальней
                f(nm, "кровать", *bx(0.0, 2.0), yc - 0.45, yc + 0.45, 0.0, 0.45)
                f(nm, "изголовье", *bx(0.0, 0.06), yc - 0.45, yc + 0.45, 0.45, 1.0)
                f(nm, "тумбочка", *bx(0.0, 0.42), yc + 0.55, yc + 0.97, 0.0, 0.55)
                f(nm, "шкаф", near - 0.85, near - 0.25, y0 + 0.5, y0 + 1.4, 0.0, 2.0)   # автор 11.12: шкаф врезался в стену — от стен
                f(nm, "столик", near - 0.8, near - 0.2, y1 - 1.25, y1 - 0.5, 0.0, 0.74)
                ch(nm, near - 1.15, y1 - 0.87, "E")
            else:                                   # внешняя (широкая, неглубокая): изголовьем к боковой стене
                f(nm, "кровать", *bx(0.0, 0.82), y0, y0 + 2.0, 0.0, 0.45)
                f(nm, "изголовье", *bx(0.0, 0.82), y0, y0 + 0.06, 0.45, 1.0)
                f(nm, "тумбочка", *bx(1.8, 2.25), y0, y0 + 0.45, 0.0, 0.55)   # у изголовья со стороны двери
                f(nm, "столик", *bx(0.0, 0.6), yc + 0.4, yc + 1.0, 0.0, 0.74)
                f(nm, "шкаф", *bx(0.0, 1.0), y1 - 0.6, y1, 0.0, 2.0)
                ch(nm, far - 0.95, yc + 0.7, "E")
                f(nm, "кресло", *bx(3.05, 3.8), y1 - 0.95, y1 - 0.2, 0.0, 0.8)   # автор 11.12: пустой угол у двери — кресло
            continue
        for yb in ((y0, y0 + 0.9), (y1 - 0.9, y1)):
            f(nm, "кровать", *bx(0.0, 2.0), *yb, 0.0, 0.45)
            f(nm, "изголовье", *bx(0.0, 0.06), *yb, 0.45, 0.95)
        if n % 2:
            f(nm, "тумбочка", *bx(0.0, 0.42), yc - 0.22, yc + 0.22, 0.0, 0.55)
            f(nm, "шкаф", near - 0.6, near, y0, y0 + 1.0, 0.0, 2.0)
            f(nm, "столик", near - 0.6, near, y1 - 0.8, y1, 0.0, 0.74)
            ch(nm, near - 0.95, y1 - 0.4, "E")
        else:
            f(nm, "шкаф", *bx(0.0, 0.6), yc - 1.15, yc - 0.15, 0.0, 2.0)     # центры дальше 1,02 м от стен —
            f(nm, "столик", *bx(0.0, 0.6), yc + 0.15, yc + 0.95, 0.0, 0.74)  # карта держит их от середины стены
            ch(nm, far - 0.95, yc + 0.55, "E")
    return F


WING_FURN = _wing_furn()
WING_ROOMS = {r[0] for r in WING_FURN}
WALL_TOL = 300                    # см²: жёсткая вещь у дуговой стены касается её сантиметровой полоской


def furn_world(md, FURN):
    """FURN v2.1 (помещение, имя, x0, x1, y0, y1, z0, z1, цвет) → (помещение, имя, след в плане, z0, z1, цвет).
    Встроенное вдоль стен и ковры гнутся по помещению; отдельные вещи стоят жёстко (центр и поворот по месту)."""
    M = md["M"]; out = []
    if md["p"].get("small"):
        cols = {}
        for it in FURN: cols.setdefault((it[0], it[1]), it[8]); cols.setdefault(it[1], it[8])
        FURN = [it for it in FURN if it[0] not in SMALL_ROOMS] + \
               [(r, n, *c, cols.get((r, n), cols.get(n, (0.5, 0.5, 0.5, 1)))) for r, n, *c in SMALL_FURN]
    if md["p"].get("wing", "gaps") != "gaps":
        cols = {}
        for it in FURN: cols.setdefault((it[0], it[1]), it[8]); cols.setdefault(it[1], it[8])
        FURN = [it for it in FURN if it[0] not in WING_ROOMS] +                [(r, n, *c, cols.get((r, n), cols.get(n, (0.5, 0.5, 0.5, 1)))) for r, n, *c in WING_FURN]
    for room, name, x0, x1, y0, y1, z0, z1, col in FURN:
        if room == "Радиопост" or room not in M: continue   # жилые 7, 8 — только при wing_n=5
        key = (room, name, round(x0, 2))
        if key in FURN_FIX:
            if FURN_FIX[key] is None: continue
            x0, x1, y0, y1 = FURN_FIX[key]
        m = M[room].map
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if name in BUILTIN and max(x1 - x0, y1 - y0) >= 1.0:
            fp = bent_poly(m, x0, x1, y0, y1)
        else:
            fp = obb(m.P(cx, cy), m.ang(cx, cy), x1 - x0, y1 - y0)
        fp = flush_furn(md, room, fp)
        out.append((room, name, fp, z0, z1, col))
    for name, c, a, L, d, z0, z1 in rp_furniture(md):
        out.append(("Радиопост", name, obb(c, a, L, d), z0, z1, (0.3, 0.3, 0.3, 1)))
    return out


def obb(c, a, dx, dy):
    u = (math.cos(a), math.sin(a)); v = (-u[1], u[0])
    return [add(add(c, mul(u, sx * dx / 2)), mul(v, sy * dy / 2)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def _sat(P1, P2):
    for poly in (P1, P2):
        for i in range(len(poly)):
            e = sub(poly[(i + 1) % len(poly)], poly[i]); nrm = (-e[1], e[0])
            a = [dot(q, nrm) for q in P1]; b = [dot(q, nrm) for q in P2]
            L = math.hypot(*nrm)
            if min(max(a), max(b)) - max(min(a), min(b)) < 0.01 * L: return False
    return True


def _inner_pts(fp, step=0.05):
    xs = [q[0] for q in fp]; ys = [q[1] for q in fp]
    pts = []
    x = min(xs) + step / 2
    while x < max(xs):
        y = min(ys) + step / 2
        while y < max(ys):
            if pip((x, y), fp): pts.append((x, y))
            y += step
        x += step
    return pts


def _cover(A, Bp, n=40):
    """Площадь пересечения двух многоугольников растром n×n по общей рамке, м²."""
    xs = [q[0] for q in A + Bp]; ys = [q[1] for q in A + Bp]
    w, h = max(xs) - min(xs), max(ys) - min(ys); k = 0
    for i in range(n):
        for j in range(n):
            q = (min(xs) + w * (i + .5) / n, min(ys) + h * (j + .5) / n)
            if pip(q, A) and pip(q, Bp): k += 1
    return k * w * h / (n * n)


def route_furn_check(md, FW, end_tol=0.35):
    """Пути дела не идут сквозь мебель (ковры и висящее выше 1,8 м не в счёт). Последние end_tol м пути — место,
    где человек стоит или сидит (стул медика, стул оператора), — не проверяются."""
    bad = []
    for k, pts in md["routes"].items():
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            if abs(a[2] - b[2]) > 0.1: continue
            lvl = "up" if a[2] > 2 else "low"; L = math.dist(a[:2], b[:2]); n = max(2, int(L / 0.05))
            for room, name, fp, z0, z1, col in FW:
                if md["M"][room].lvl != lvl or z1 < 0.1 or z0 > 1.8 or name == "ковёр": continue
                for j in range(n + 1):
                    t = j / n
                    if (i == 0 and t * L < end_tol) or (i == len(pts) - 2 and (1 - t) * L < end_tol): continue
                    if pip((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), fp):
                        bad.append(f"{k}: сквозь «{name}» в «{room}»"); break
    return sorted(set(bad))


def door_furn_check(md, FW, clear=0.8):
    """Перед дверью с обеих сторон clear м свободно от мебели (ковёр не в счёт)."""
    bad = []
    for d in md["D"]:
        zone = d.rect(depth=2 * clear, extra=-0.05)
        for room, name, fp, z0, z1, col in FW:
            if md["M"][room].lvl != d.lvl or z1 < 0.1 or z0 > 2.0 or name == "ковёр": continue
            if _cover(zone, fp) > 0.01: bad.append(f"дверь {d.name}: «{name}» в «{room}»")
    return bad


def furn_check(md, FW):
    M = md["M"]; err = []
    inner = [_inner_pts(f[2]) for f in FW]
    for k, (room, name, fp, z0, z1, _) in enumerate(FW):
        if name in ("переговорное устройство", "табличка на стойке"): continue
        out = sum(1 for q in inner[k] if not any(pip(q, pl) for pl in M[room].polys))
        if out * 25 > WALL_TOL: err.append(f"«{name}» в «{room}» выходит в стену ({out * 25} см²)")
        for d in md["D"]:
            if room not in d.between or z0 >= 2.0 or name == "ковёр": continue
            dr = d.rect(depth=1.8, extra=0.05)
            if sum(1 for q in inner[k] if pip(q, dr)) > 2:
                err.append(f"«{name}» в «{room}» загораживает дверь {d.name}")
    for i in range(len(FW)):
        for j in range(i + 1, len(FW)):
            A, B = FW[i], FW[j]
            if A[0] != B[0] or {A[1], B[1]} & {"ковёр", "спинка", "табличка на стойке", "переговорное устройство"}: continue
            if min(A[4], B[4]) - max(A[3], B[3]) <= 0.01: continue
            n = sum(1 for q in inner[i] if pip(q, B[2]))
            if n > 2: err.append(f"«{A[1]}» и «{B[1]}» в «{A[0]}» пересекаются ({n * 25} см²)")
    return err


def route_table(md):
    rows = []
    for k, (name, old, who) in OLD.items():
        L0, L1 = plen(old), plen(md["routes"][k])
        rows.append((k, name, L0, L1, L1 - L0, who))
    return rows


# ---------------------------------------------------------------- подбор восточной стены зала и двери медкабинета
def solve():
    """φ_H1: кольцевой путь (R15: верх общей лестницы → B) = v2.1; φ_m: путь Кейт (R12) = v2.1."""
    def f(h1, pm):
        md = build(dict(phi_H1=h1, phi_m=pm))
        t = {r[0]: r for r in route_table(md)}
        return t["R15"][4], t["R12"][4]
    lo, hi = -0.95, -0.55
    for _ in range(40):
        mid = (lo + hi) / 2
        if f(mid, -1.2)[0] > 0: lo = mid
        else: hi = mid
    h1 = (lo + hi) / 2
    lo, hi = -1.6, h1 - 0.15
    for _ in range(40):
        mid = (lo + hi) / 2
        if f(h1, mid)[1] > 0: lo = mid
        else: hi = mid
    return h1, (lo + hi) / 2


_CACHE = {}


def model():
    if "m" not in _CACHE:
        h1, pm = solve()
        # дверь радиопоста подбирается по пути Ника в посте v3 (small=False): в уменьшенном посте (SZ-B) подбор увёл бы
        # дверь дальше по G и окно ушло бы со стены шахты (A-223); путь Ника короче ~2 м, «не успевает к спуску» остаётся
        lo, hi = -6.0, 4.0
        for _ in range(30):
            mid = (lo + hi) / 2
            t = {r[0]: r for r in route_table(build(dict(phi_H1=h1, phi_m=pm, g_short=mid, small=False)))}
            if t["R3"][4] > 0: lo = mid
            else: hi = mid
        _CACHE["m"] = flush_walls(build(dict(phi_H1=h1, phi_m=pm, g_short=(lo + hi) / 2)))
    return _CACHE["m"]


if __name__ == "__main__":
    md = model()
    p = md["p"]; g = md["M"]["Общая зона"].geo
    print(f"g_short = {p['g_short']:.2f}  φ_H1 = {g['H1']:.4f}  φ_w = {g['phi_w']:.4f}  r_n = {g['r_n']:.2f}  φ_m = {p['phi_m']:.4f}  H0 = {g['H0']:.4f}")
    print("Наложения:", raster_overlaps(md))
    print("Двери:", door_check(md))
    print("Стены и стыки:", wall_check(md))
    for r in route_table(md):
        print(f"  {r[0]:4} {r[1]:<36} {r[2]:6.1f} {r[3]:6.1f} {r[4]:+5.1f} м {r[4] / SPEED:+4.1f} с  {r[5] or ''}")
