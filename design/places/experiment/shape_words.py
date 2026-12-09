"""Форма комнаты и её стены словами — из плана (граф v3) в кадре опоры (автор 08.12: «чтобы сразу были правильные
генерации»). Генератор по серой опоре держит раскладку мебели, но рисует прямоугольник вместо Г-образной комнаты или
дуги и ставит двери где попало; словами форма и «какая стена глухая» держатся (радиопост лёг с первого раза).

  python shape_words.py [комната …]   печатает текст для проверки
"""
import json, math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tiles

META = json.load(open(tiles.GUIDE / "guides.json", encoding="utf-8"))


def _rdp(pts, eps):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]
    L = math.dist(a, b) or 1e-9
    d = [abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / L for p in pts[1:-1]]
    i = max(range(len(d)), key=d.__getitem__)
    if d[i] > eps:
        return _rdp(pts[:i + 2], eps)[:-1] + _rdp(pts[i + 1:], eps)
    return [a, b]


def _poly(name, m):
    f, k = tiles.to_px(m)
    pl = max(tiles.SPACE[name]["polys"], key=len)
    pts = [f(x, y) for x, y in pl]
    if pts[0] == pts[-1]: pts = pts[:-1]
    # простой контур: убрать точки на прямой (≤ 4 см), дуги остаются цепочкой коротких отрезков
    i0 = max(range(len(pts)), key=lambda i: pts[i][0] + 0.5 * pts[i][1])   # начать с угла
    pts = pts[i0:] + pts[:i0]
    j = max(range(len(pts)), key=lambda i: math.dist(pts[0], pts[i]))       # замкнутый контур — двумя половинами
    s = _rdp(pts[:j + 1], 0.04 * k)[:-1] + _rdp(pts[j:] + [pts[0]], 0.04 * k)[:-1]
    return s, k


def _ang(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def _turn(a1, a2):
    return (a2 - a1 + 180) % 360 - 180


def sides(name, m):
    """Стороны контура: цепочки отрезков с поворотом < 22° в вершине сливаются (дуга — одна сторона)."""
    pts, k = _poly(name, m)
    n = len(pts)
    seg = [(pts[i], pts[(i + 1) % n]) for i in range(n)]
    ang = [_ang(a, b) for a, b in seg]
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) / 2
    sgn = 1 if area > 0 else -1          # ориентация обхода (y вниз)
    # разрезы — вершины с поворотом ≥ 22°
    cuts = [i for i in range(n) if abs(_turn(ang[i - 1], ang[i])) >= 22]
    if not cuts: cuts = [0]
    out = []
    for j, c in enumerate(cuts):
        e = cuts[(j + 1) % len(cuts)]
        idx = list(range(c, e if e > c else e + n))
        chain = [seg[i % n] for i in idx]
        a, b = chain[0][0], chain[-1][1]
        L = sum(math.dist(p, q) for p, q in chain) / k
        bend = sum(abs(_turn(ang[idx[t] % n], ang[idx[t + 1] % n])) for t in range(len(idx) - 1))
        # насколько дуга отходит от хорды (м)
        chord = math.dist(a, b) or 1e-9
        sag = max((abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / chord for p, _ in chain), default=0) / k
        turn_in = _turn(ang[(c - 1) % n], ang[c % n]) * sgn       # >0 — выпуклый угол, <0 — внутренний (вырез)
        out.append(dict(a=a, b=b, len=L, curved=sag > 0.12 and bend > 8, sag=sag, ang=_ang(a, b), concave_start=turn_in < 0,
                        pts=[p for p, _ in chain] + [b]))
    return out, pts, k


def _where(x, y, m):
    h = ["far left", "left", "centre-left", "centre", "centre-right", "right", "far right"][min(6, max(0, int(x / m["w"] * 7)))]
    v = ["very top", "top", "upper", "middle", "lower", "bottom", "very bottom"][min(6, max(0, int(y / m["h"] * 7)))]
    return v, h


def _side_name(s, cx, cy, m):
    a = s["ang"] % 180
    mx, my = (s["a"][0] + s["b"][0]) / 2, (s["a"][1] + s["b"][1]) / 2
    if a < 20 or a > 160:
        base = "top" if my < cy else "bottom"; tilt = min(a, 180 - a)
    elif 70 < a < 110:
        base = "left" if mx < cx else "right"; tilt = abs(a - 90)
    else:
        v, h = _where(mx, my, m)
        return f"slanted wall at the {v} {h}"
    pos = ""
    return f"{base} wall" + (" (slightly slanted)" if 6 < tilt else "")


def _seg_dist(door, s):
    best = 1e18
    P = s["pts"]
    for p, q in zip(P, P[1:]):
        vx, vy = q[0] - p[0], q[1] - p[1]; L2 = vx * vx + vy * vy or 1e-9
        t = max(0, min(1, ((door[0] - p[0]) * vx + (door[1] - p[1]) * vy) / L2))
        best = min(best, math.dist(door, (p[0] + t * vx, p[1] + t * vy)))
    return best


def _band(S):
    """Изогнутый коридор (кольцевой сегмент): две дуги с прогибом > 1 м → (внешняя, внутренняя, концы) или None."""
    arcs = [i for i, s in enumerate(S) if s["curved"] and s["sag"] > 1.0]
    if len(arcs) != 2 or len(S) != 4: return None
    outer, inner = sorted(arcs, key=lambda i: -S[i]["len"])
    return outer, inner, [i for i in range(4) if i not in arcs]


def _door_side(door, S, k=None):
    b = _band(S)
    if b and k:   # у изогнутого коридора дверь в углу — на торце, если торец почти так же близко, как дуга
        d = [_seg_dist(door, s) for s in S]
        best = min(range(len(S)), key=lambda i: d[i])
        for e in b[2]:
            if d[e] <= d[best] + 0.35 * k: return e
        return best
    best = None
    for i, s in enumerate(S):
        P = s["pts"]
        for p, q in zip(P, P[1:]):
            vx, vy = q[0] - p[0], q[1] - p[1]; L2 = vx * vx + vy * vy or 1e-9
            t = max(0, min(1, ((door[0] - p[0]) * vx + (door[1] - p[1]) * vy) / L2))
            d = math.dist(door, (p[0] + t * vx, p[1] + t * vy))
            if best is None or d < best[0]: best = (d, i)
    return best[1]


def _along(door, s):
    """Где на стороне стоит дверь: доля длины от начала + слова."""
    P = s["pts"]; tot = sum(math.dist(p, q) for p, q in zip(P, P[1:])) or 1e-9
    acc, best = 0, (1e9, 0)
    for p, q in zip(P, P[1:]):
        L = math.dist(p, q) or 1e-9
        t = max(0, min(1, ((door[0] - p[0]) * (q[0] - p[0]) + (door[1] - p[1]) * (q[1] - p[1])) / L / L))
        d = math.dist(door, (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        if d < best[0]: best = (d, (acc + t * L) / tot)
        acc += L
    return best[1]


def _end_words(s, frac):
    """«near its left end» / «in its middle» — по тому, куда идёт сторона в кадре."""
    if 0.35 <= frac <= 0.65: return "in its middle"
    p = s["a"] if frac < 0.5 else s["b"]
    q = s["b"] if frac < 0.5 else s["a"]
    dx, dy = p[0] - q[0], p[1] - q[1]
    end = ("left" if dx < 0 else "right") if abs(dx) >= abs(dy) else ("upper" if dy < 0 else "lower")
    return f"near its {end} end"


def describe(name, m=None):
    m = m or META[name]
    S, pts, k = sides(name, m)
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    doors = tiles.doors_of(name, m)
    dpx = [(x * m["w"], y * m["h"]) for x, y in doors]
    by_side = {}
    for d in dpx:
        i = _door_side(d, S, k); by_side.setdefault(i, []).append(_end_words(S[i], _along(d, S[i])))
    rect = len(S) == 4 and not any(s["curved"] for s in S)
    band = _band(S)
    if band:
        return _describe_band(S, band, by_side, k)
    names = [_side_name(s, cx, cy, m) for s in S]
    for nm in set(names):                     # две «нижние» стены у Г-образной — по месту: левая/правая часть
        same = [i for i, x in enumerate(names) if x == nm]
        if len(same) < 2: continue
        horiz = nm.startswith(("top", "bottom"))
        key = (lambda i: (S[i]["a"][0] + S[i]["b"][0]) / 2) if horiz else (lambda i: (S[i]["a"][1] + S[i]["b"][1]) / 2)
        order = sorted(same, key=key)
        tags = (["left part", "right part"] if horiz else ["upper part", "lower part"]) if len(order) == 2 else [f"part {j + 1}" for j in range(len(order))]
        for i, t in zip(order, tags): names[i] = nm.replace(" wall", f" wall, {t}", 1)
    parts = []
    if rect:
        sl = [n for n in names if "slanted" in n]
        parts.append("The floor of the room is four-sided, close to a rectangle — follow its outline in the first image exactly"
                     + (f" ({', '.join(n.replace(' (slightly slanted)', '') for n in sl)} slightly slanted)" if sl else "") + ".")
    else:
        conc = sum(1 for s in S if s["concave_start"])
        shape = (f"The room is NOT a plain rectangle — follow the outline of the floor in the first image exactly: it has "
                 f"{len(S)} sides")
        shape += (f" and {conc} inner corner{'s' if conc > 1 else ''} (the outline steps in, like an L)" if conc else "") + "."
        parts.append(shape)
        for s, nm in zip(S, names):
            if s["curved"]:
                parts.append(f"The {nm} is a smooth curve (it bows by about {s['sag']:.1f} m), not straight.")
            elif "slanted" in nm and nm.startswith("slanted"):
                parts.append(f"There is a {nm}, at an angle to the others.")
    walls = []
    for i, (s, nm) in enumerate(zip(S, names)):
        if i in by_side:
            n = len(by_side[i])
            walls.append(f"{nm}: {'one doorway' if n == 1 else f'{n} doorways'} " + " and ".join(by_side[i]))
        else:
            walls.append(f"{nm}: solid, closed")
    parts.append("Walls, one by one: " + "; ".join(walls) + ". Every wall marked solid is closed along its whole length: "
                 "no doorway, no opening, no niche, no hatch, no dark gap in it.")
    return " ".join(parts)


def _apex(s):
    a, b = s["a"], s["b"]; chord = math.dist(a, b) or 1e-9
    return max(s["pts"], key=lambda p: abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / chord)


def _describe_band(S, band, by_side, k):
    """Изогнутый коридор: дуги — «внешняя/внутренняя стена», концы — «левый/правый торец» (не «верх/низ»: у дуги
    середина хорды лежит вне коридора, и прежние названия путали стены и двери — проба Z-C 08.12, галерея)."""
    outer, inner, ends = band
    so = S[outer]; ap = _apex(so); mid = ((so["a"][0] + so["b"][0]) / 2, (so["a"][1] + so["b"][1]) / 2)
    dx, dy = ap[0] - mid[0], ap[1] - mid[1]
    bulge = ("upward" if dy < 0 else "downward") if abs(dy) >= abs(dx) else ("to the left" if dx < 0 else "to the right")
    outer_side = {"upward": "top", "downward": "bottom", "to the left": "left", "to the right": "right"}[bulge]
    inner_side = {"top": "bottom", "bottom": "top", "left": "right", "right": "left"}[outer_side]
    names = {outer: f"outer curved wall (the long arc on the {outer_side} side)",
             inner: f"inner curved wall (the shorter arc on the {inner_side} side)"}
    horiz = outer_side in ("top", "bottom")
    e0, e1 = sorted(ends, key=lambda i: ((S[i]["a"][0] + S[i]["b"][0]) if horiz else (S[i]["a"][1] + S[i]["b"][1])))
    names[e0] = "left end wall" if horiz else "upper end wall"
    names[e1] = "right end wall" if horiz else "lower end wall"
    width = sum(min(_seg_dist(p, S[inner]) for p in [_apex(S[outer])]) for _ in [0]) / k
    parts = [f"The space is a long curved corridor — a segment of a ring, bending like an arch that bulges {bulge}: "
             f"follow the outline of the floor in the first image exactly. The outer wall is the long arc on the "
             f"{outer_side} side, the inner wall is the shorter, parallel arc on the {inner_side} side; the corridor keeps "
             f"the same width (about {width:.1f} m) along its whole length; the floor is the curved band between the two "
             f"arcs, and both ends are short straight end walls. Do not straighten it, do not widen it, do not turn it "
             f"into a room."]
    walls = []
    for i in [outer, inner, e0, e1]:
        if i in by_side:
            n = len(by_side[i])
            walls.append(f"{names[i]}: {'one doorway' if n == 1 else f'{n} doorways'} " + " and ".join(by_side[i]))
        else:
            walls.append(f"{names[i]}: solid, closed")
    parts.append("Walls, one by one: " + "; ".join(walls) + ". Every wall marked solid is closed along its whole length: "
                 "no doorway, no opening, no niche, no hatch, no dark gap in it.")
    return " ".join(parts)


if __name__ == "__main__":
    for r in sys.argv[1:] or list(META):
        print(f"== {r}: {describe(r)}\n")


# ---------------------------------------------------------------- лампы: места на опоре (в 3D у комнат ламп нет)
NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
LAMPS_FIX = {"Медкабинет": 3, "Общая зона": 4}   # общая зона: 4 бра (торшеры — мебель)            # «как на виде от двери»: два бра по бокам и плафон на дальней стене


def lamp_spec(name, light):
    """(сколько настенных/потолочных ламп, правило места) из текста света tile_rooms; настольные и торшеры — мебель."""
    import re
    t = light.split("no others):")[-1].lower()
    if name in LAMPS_FIX: return LAMPS_FIX[name], "spread"
    if "every five metres" in t: return -5, "one_wall"
    m = re.search(r"\b(one|two|three|four|five|six)\b[^.;]*?(plafond|sconce|wall light)", t)
    if not m: return 0, None
    n = NUM[m.group(1)]
    if "above the head of each bed" in t: return n, "beds"
    if "near the door" in t or "by the door" in t or "near the corridor door" in t: return n, "door"
    if "along one wall" in t or "along the outer" in t or "along the corridor" in t or "above the worktops" in t: return n, "one_wall"
    return n, "spread"


def _point_on(s, frac, k, inset_m=-0.04, cx=0, cy=0):   # проба Z-C: при 0,12 м метка ложилась на мебель у стены (бра на холодильнике)
    P = s["pts"]; tot = sum(math.dist(p, q) for p, q in zip(P, P[1:])); acc = 0
    for p, q in zip(P, P[1:]):
        L = math.dist(p, q)
        if acc + L >= frac * tot:
            t = (frac * tot - acc) / (L or 1e-9); x, y = p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])
            nx, ny = -(q[1] - p[1]) / (L or 1), (q[0] - p[0]) / (L or 1)
            if (cx - x) * nx + (cy - y) * ny < 0: nx, ny = -nx, -ny      # нормаль — внутрь комнаты
            return (x + nx * inset_m * k, y + ny * inset_m * k)
        acc += L
    return P[-1]


def lamp_points(name, light, m=None):
    m = m or META[name]
    n, rule = lamp_spec(name, light)
    if not rule: return []
    S, pts, k = sides(name, m)
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    dpx = [(x * m["w"], y * m["h"]) for x, y in tiles.doors_of(name, m)]
    dside = {_door_side(d, S) for d in dpx}
    order = sorted(range(len(S)), key=lambda i: -S[i]["len"])
    solid = [i for i in order if i not in dside] or order
    if n < 0: n = max(1, round(S[solid[0]]["len"] / 5))
    if rule == "beds":
        out = []
        for b in [f for f in m.get("furn", []) if f["kind"] == "кровать"][:n]:
            bx0, by0, bx1, by1 = b["box"][0] * m["w"], b["box"][1] * m["h"], b["box"][2] * m["w"], b["box"][3] * m["h"]
            ends = [((bx0 + bx1) / 2, by0), ((bx0 + bx1) / 2, by1)] if by1 - by0 > bx1 - bx0 else [(bx0, (by0 + by1) / 2), (bx1, (by0 + by1) / 2)]
            # изголовье — конец кровати ближе к стене
            def wd(p): return min(math.dist(p, q) for s in S for q in s["pts"])
            out.append(min(ends, key=wd))
        return out
    if rule == "door" and dpx:
        i = _door_side(dpx[0], S); fr = _along(dpx[0], S[i]); fr = fr + 0.25 if fr < 0.5 else fr - 0.25
        return [_point_on(S[i], fr, k, cx=cx, cy=cy)][:n]
    if rule == "one_wall":
        s = S[solid[0]]
        return [_point_on(s, (j + 0.5) / n, k, cx=cx, cy=cy) for j in range(n)]
    # spread: по одной на самые длинные глухие стены, остаток — вдоль самой длинной
    out = []
    for j in range(n):
        i = solid[j % len(solid)]
        cnt = sum(1 for t in range(n) if solid[t % len(solid)] == i); idx = sum(1 for t in range(j) if solid[t % len(solid)] == i)
        out.append(_point_on(S[i], (idx + 0.5) / cnt, k, cx=cx, cy=cy))
    return out
