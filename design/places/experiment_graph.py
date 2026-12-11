"""Схема путей для «следственного эксперимента» (F0, 07.12.2026): граф коридоров и дверей по кольцу v3.

Источник геометрии — design/places/ring_model.py (то же, по чему посчитаны канонные метры A-302). Узлы — точки на
осях коридоров (где к ним подходят двери), двери, точки внутри комнат (где стоит фишка), низ и верх лестниц.
Рёбра — ломаные в мировых метрах (x, y, z); дуги коридоров — по той же оси, что в ring_model.routes().

Что делает скрипт:
1. строит граф и пишет design/places/experiment/bunker_graph_v3.json (данные для прототипа и для игры);
2. сверяет кратчайшие пути графа с маршрутами ring_model (R1…R16) — расхождение больше 0,1 м — ошибка;
3. проверяет, что рёбра идут по помещениям (не сквозь стены): точки ребра лежат в помещении своего уровня или
   в проёме двери;
4. печатает «готовые варианты» (RT-A): для фишки и цели — путь через общую лестницу и через восточную.

Запуск: python design/places/experiment_graph.py
"""
import heapq
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ring_model as R
from ring_model import W, polar, plen, rp_points, RS, SPEED, pip

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "experiment")
md = R.model()
M, mp, D = md["M"], md["maps"], md["D"]
phiT, phiS, gD = md["phiT"], md["phiS"], md["gD"]
g = M["Общая зона"].geo
SM = md["p"].get("small")          # SZ-B (автор 08.12): комнаты меньше — точки в комнатах те же, что в ring_model.routes()
PT = dict(tech=R.SMALL["tech_pt"], kit=R.SMALL["kit_pt"], med=R.SMALL["med_pt"], kdoors=R.SMALL["kdoors"],
          kwall=M["Кухня"].old[3]) if SM else dict(tech=(-2.0, -4.0), kit=(-6.0, 4.5), med=(-23.0, -3.0),
                                                   kdoors=(-5.0, 0.0), kwall=7.5)
H1, phi_w, r_n = g["H1"], g["phi_w"], g["r_n"]

N = {}       # id → dict
E = []       # рёбра


def node(i, p, z, label, kind, room=None):
    N[i] = dict(id=i, x=round(p[0], 3), y=round(p[1], 3), z=z, lvl="low" if z < 2 else "up", label=label, kind=kind,
                room=room)


def P3(i):
    n = N[i]; return (n["x"], n["y"], n["z"])


def edge(a, b, kind, arc=None, via=()):
    """arc=r — дуга вокруг центра кольца радиуса r; via — промежуточные точки ломаной (x, y, z)."""
    pa, pb = P3(a), P3(b)
    if arc:
        fa, _ = polar(pa[:2]); fb, _ = polar(pb[:2])
        pts = [pa] + [(*W(fa + (fb - fa) * k / 40, arc), pb[2]) for k in range(1, 40)] + [pb]
    else:
        pts = [pa, *via, pb]
    E.append(dict(a=a, b=b, kind=kind, len=round(plen(pts), 3), pts=[[round(c, 3) for c in q] for q in pts]))


# ================================================================ НИЖНИЙ УРОВЕНЬ (z = 0)
F, Eo, G, Sh, St = mp["F"], mp["E"], mp["G"], mp["Sh"], mp["St"]
# узел переходов: ось x = 2,9, с юга (лестница) на север
node("f_st", F.P(2.9, -8.7), 0, "узел переходов — у общей лестницы", "corr")
node("f_gal", F.P(2.9, -6.0), 0, "узел переходов — дверь галереи", "corr")
node("f_tech", F.P(2.9, -4.0), 0, "узел переходов — дверь технической", "corr")
node("f_cold", F.P(2.9, -3.0), 0, "узел переходов — дверь холодного склада", "corr")
node("f_low", F.P(2.9, 0.0), 0, "узел переходов — дверь нижнего коридора", "corr")
node("f_kit", F.P(2.9, 3.5), 0, "узел переходов — дверь кухни", "corr")
node("f_end", F.P(2.9, 4.6), 0, "узел переходов — торец, дверь аварийного выхода", "corr")
node("exit_door", F.P(2.85, 5.15), 0, "дверь аварийного выхода", "door", "Аварийный выход")
node("exit_in", F.P(2.85, 6.4), 0, "аварийный выход — у трапа", "room", "Аварийный выход")
edge("f_kit", "f_end", "corr"); edge("f_end", "exit_door", "door"); edge("exit_door", "exit_in", "room")
for a, b in (("f_st", "f_gal"), ("f_gal", "f_tech"), ("f_tech", "f_cold"), ("f_cold", "f_low"), ("f_low", "f_kit")):
    edge(a, b, "corr")
# техническая
node("tech_door", F.P(1.75, -4.0), 0, "дверь технической", "door", "Техническая")
node("tech_panel", M["Техническая"].map.P(*PT["tech"]), 0, "техническая — панель отметки", "room", "Техническая")
edge("f_tech", "tech_door", "door"); edge("tech_door", "tech_panel", "room")
# кухня, склад, снаряжение
mK = mp["K"]
node("kit_door", F.P(1.75, 3.5), 0, "дверь кухни", "door", "Кухня")
node("kit_term", mK.P(*PT["kit"]), 0, "кухня — терминал", "room", "Кухня")
# 11.12: между зелёным шкафом (x −24,1…−22,5, y 11,1…13,4) и столом (левый угол −21,7; 10,4) — проход по x ≈ −22
KMID = (-22.0, 10.9, 0) if SM else None
edge("f_kit", "kit_door", "door"); edge("kit_door", "kit_term", "room", via=(KMID,) if SM else ())
for i_, nm, xd in (("store", "Склад", PT["kdoors"][0]), ("equip", "Снаряжение", PT["kdoors"][1])):
    node(f"{i_}_door", mK.P(xd, PT["kwall"] + 0.15), 0, f"дверь: {nm.lower()}", "door", nm)
    node(f"{i_}_in", M[nm].map.P(xd if (nm == "Склад" or SM) else 1.0, 8.9 if SM else 9.9), 0, nm.lower(), "room", nm)
    via_ = ((KMID, (-22.0, 13.8, 0)) if i_ == "equip" else ()) if SM else ()   # снаряжение: вдоль шкафа, не сквозь него
    edge("kit_term", f"{i_}_door", "room", via=via_); edge(f"{i_}_door", f"{i_}_in", "room")
if SM:   # 11.12: из снаряжения в коридор — прямо по верху кухни, а не вниз к терминалу и обратно
    edge("equip_door", "kit_door", "room", via=((-22.0, 13.8, 0),))
# холодный склад
node("cold_door", F.P(4.05, -3.0), 0, "дверь холодного склада", "door", "Холодный склад")
node("cold_in", M["Холодный склад"].map.P(6.1, -3.0), 0, "холодный склад", "room", "Холодный склад")
edge("f_cold", "cold_door", "door"); edge("cold_door", "cold_in", "room")
# западная галерея → радиопост
rp = rp_points(md)
node("g_mach", G.P(17.0, -6.0), 0, "галерея — дверь машинного зала", "corr")
node("g_rad", W(gD, 14.2), 0, "галерея — дверь радиопоста", "corr")
edge("f_gal", "g_mach", "corr", arc=14.2); edge("g_mach", "g_rad", "corr", arc=14.2)
node("mach_door", G.P(17.0, -4.85), 0, "дверь машинного зала", "door", "Машинный зал (агрегаты)")
node("mach_in", M["Машинный зал (агрегаты)"].map.P(17.0, -4.0 if SM else -3.0), 0, "машинный зал", "room", "Машинный зал (агрегаты)")
edge("g_mach", "mach_door", "door"); edge("mach_door", "mach_in", "room")
node("rad_door", rp["door_in"], 0, "дверь радиопоста (внутри)", "door", "Радиопост")
node("rad_desk", rp["desk_pt"], 0, "радиопост — стол оператора", "room", "Радиопост")
edge("g_rad", "rad_door", "door"); edge("rad_door", "rad_desk", "room")
# нижний коридор → шахта → подножие
node("e_pan", Eo.P(13.6, 0.0), 0, "нижний коридор — дверь кладовой", "corr")
node("e_com", Eo.P(25.0, 0.0), 0, "нижний коридор — дверь узла связи", "corr")
node("e_sh", W(phiS, RS), 0, "вход в шахту", "corr")
edge("f_low", "e_pan", "corr", arc=RS); edge("e_pan", "e_com", "corr", arc=RS); edge("e_com", "e_sh", "corr", arc=RS)
node("pan_door", Eo.P(13.6, 1.2), 0, "дверь кладовой", "door", "Кладовая")
node("pan_in", M["Кладовая"].map.P(13.6, 3.1 if SM else 3.5), 0, "кладовая", "room", "Кладовая")
edge("e_pan", "pan_door", "door"); edge("pan_door", "pan_in", "room")
node("com_door", Eo.P(25.0, 1.4), 0, "дверь узла связи", "door", "Узел связи")
node("com_in", M["Узел связи"].map.P(*((26.9, 3.9) if SM else (22.0, 3.6))), 0, "узел связи — стол", "room", "Узел связи")
edge("e_com", "com_door", "door"); edge("com_door", "com_in", "room")
node("foot", Sh.P(32.3, -0.3), 0, "подножие восточной лестницы", "stair")
edge("e_sh", "foot", "corr", via=((8.6, 18.0, 0),) if SM else ())   # 11.12: по проходу над маршем, не по ступеням
# восточный марш: низ марша → верх → площадка
node("march_bot", Sh.P(32.3, -1.05), 0, "низ восточного марша", "stair")
node("march_top", Sh.P(27.5, -1.05), 4, "верх восточного марша", "stair")
node("land", Sh.P(26.7, 0.0), 4, "верхняя площадка", "stair")
edge("foot", "march_bot", "stair"); edge("march_bot", "march_top", "stair"); edge("march_top", "land", "stair")

# ================================================================ ОБЩАЯ ЛЕСТНИЦА
node("st_foot", St.P(0.9, -8.7), 0, "низ общей лестницы", "stair")
node("st_top", St.P(-6.0, -8.7), 4, "верх общей лестницы", "stair")
node("st_door", St.P(-8.0, -8.5), 4, "дверь общей лестницы (в зале)", "door", "Общая лестница (верх)")
edge("f_st", "st_foot", "stair"); edge("st_foot", "st_top", "stair"); edge("st_top", "st_door", "stair")

# ================================================================ ВЕРХНИЙ УРОВЕНЬ (z = 4)
mMK, mB, mA = mp["MK"], mp["B"], mp["A"]
node("kn", W(phi_w - 0.4 / r_n, r_n + 0.4), 4, "зал — угол у лестницы", "hall", "Общая зона")
node("e1", W(H1 - 0.6 / 17.2, 17.2), 4, "начало верхнего коридора", "corr")
node("med_door", mMK.P(-18.15, -3.2), 4, "дверь медкабинета", "door", "Медкабинет")
node("med_desk", mMK.P(*PT["med"]), 4, "медкабинет — стол и терминал", "room", "Медкабинет")
mSM = M["Склад мед."].map
node("smed_door", mSM.P(-18.15, -8.3), 4, "дверь склада медикаментов", "door", "Склад мед.")
node("smed_in", mSM.P(-20.9 if SM else -21.4, -8.25), 4, "склад медикаментов", "room", "Склад мед.")
node("a_hall", mA.P(-13.0, 0.0), 4, "зал — вход в коридор жилого блока", "hall", "Общая зона")
# 11.12 (автор: пути не сквозь мебель): середина зала — свободный пол между шахматным и обеденным столом;
# рёбра обходят мебель по проходам (сверено с кадром карты, мировые метры): шахматный стол x −15,8…−13,9, y −6,7…−4,8;
# обеденный x −14,2…−11,6, y −11,3…−9,1; шкаф у левой стены x −17,6…−16,6, y −7,9…−5,4; диваны справа от x −11,5.
node("hall_c", (-14.4, -7.85) if SM else M["Общая зона"].map.P(-13.0, -5.0), 4, "общая зона — середина", "hall", "Общая зона")
node("h_w", (-16.2, -7.0), 4, "зал — проход у левой стены", "hall", "Общая зона")
node("h_s", (-14.7, -11.7), 4, "зал — проход под обеденным столом", "hall", "Общая зона")
edge("st_door", "kn", "hall"); edge("kn", "e1", "hall")
edge("med_door", "med_desk", "room"); edge("smed_door", "smed_in", "room")
for a, b in (("e1", "h_w"), ("h_w", "med_door"), ("h_w", "hall_c"), ("h_w", "smed_door"),
             ("hall_c", "st_door"), ("hall_c", "med_door"), ("hall_c", "smed_door"), ("hall_c", "h_s"),
             ("h_s", "a_hall"), ("h_s", "med_door")):
    edge(a, b, "hall")
# верхний коридор, кабинет координатора, поворот
node("b_co", mB.P(-5.0, -3.0), 4, "верхний коридор — дверь координатора", "corr")
node("tb", W(phiT, 17.2), 4, "поворот (противопожарная дверь)", "corr")
node("c0", W(phiT, RS), 4, "начало восточного служебного коридора", "corr")
edge("e1", "b_co", "corr", arc=17.2); edge("b_co", "tb", "corr", arc=17.2); edge("tb", "c0", "corr")
node("co_in", M["Кабинет координатора"].map.P(-5.0, 0.0), 4, "кабинет координатора", "room", "Кабинет координатора")
edge("b_co", "co_in", "room")
# восточный служебный коридор: двери напротив, хоз., площадка
node("c_k", Eo.P(20.5, 0.0), 4, "служебный коридор — двери кабинета и комнаты анкет", "corr")
node("c_hz", Eo.P(24.25, 0.0), 4, "служебный коридор — дверь хоз. помещения", "corr")
node("c_s", W(phiS, RS), 4, "дверь площадки", "door")
edge("c0", "c_k", "corr", arc=RS); edge("c_k", "c_hz", "corr", arc=RS); edge("c_hz", "c_s", "corr", arc=RS)
edge("c_s", "land", "stair")
kab, ank, hz = M["Кабинет руководителя"].map, M["Комната анкет"].map, M["Хоз. помещение"].map
node("off_door", Eo.P(20.5, -1.85), 4, "дверь кабинета руководителя", "door", "Кабинет руководителя")
node("off_in", kab.P(20.5, -5.6 if SM else -6.5), 4, "кабинет руководителя — у стола", "room", "Кабинет руководителя")
node("ank_door", Eo.P(20.5, 1.85), 4, "дверь комнаты анкет", "door", "Комната анкет")
node("ank_in", ank.P(20.5, 4.0 if SM else 5.2), 4, "комната анкет — стол", "room", "Комната анкет")
node("hz_door", Eo.P(24.25, 1.15), 4, "дверь хоз. помещения", "door", "Хоз. помещение")
node("hz_in", hz.P(24.25, 3.6), 4, "хоз. помещение", "room", "Хоз. помещение")
for c, d_, r_ in (("c_k", "off_door", "off_in"), ("c_k", "ank_door", "ank_in"), ("c_hz", "hz_door", "hz_in")):
    edge(c, d_, "door"); edge(d_, r_, "room")
# жилой блок: ось — середина коридора (дуга rA), комнаты по обе стороны, шлюз, аварийный выход, тоннель.
# 11.12: пары дверей — по настоящим комнатам модели (с wing_n=5 — восемь жилых, душевая и санузлы; узлы r_7, r_8),
# точка в коридоре — на дуге rA под средним углом двух дверей пары (раньше — по старой раскладке на 4 пары).
OLDR = {"Жилая 1": (2.0, "in"), "Жилая 3": (5.7, "in"), "Жилая 5": (9.4, "in"), "Жилая 7": (13.1, "in"), "Душевая": (13.1, "in"),
        "Жилая 2": (2.0, "out"), "Жилая 4": (5.7, "out"), "Жилая 6": (9.4, "out"), "Жилая 8": (13.1, "out"), "Санузлы": (13.1, "out")}
PAIRS = [(f"Жилая {2 * k + 1}", f"Жилая {2 * k + 2}") for k in range(8)] + [("Душевая", "Санузлы")]
PAIRS = [pr for pr in PAIRS if pr[0] in M and pr[1] in M]
rA_ = md["p"]["rA"]
prev = "a_hall"
for k, pr in enumerate(PAIRS):
    nid = f"a_{k + 1}"
    doors_ = []
    for nm in pr:
        y_, side = OLDR[nm]
        xd = -14.15 if side == "in" else -11.85
        xc = -15.2 if side == "in" else -10.8   # 11.12: середина свободного пола между дверью и кроватью (было −16,25/−9,75 — на кровати)
        rid = "r_" + nm.split()[-1] if nm.startswith("Жилая") else ("shower" if nm == "Душевая" else "wc")
        dp = M[nm].map.P(xd, y_)
        doors_.append((nm, rid, dp, M[nm].map.P(xc, y_)))
    phi_ = sum(polar(d[2])[0] for d in doors_) / len(doors_)
    node(nid, W(phi_, rA_), 4, f"коридор жилого блока — {k + 1}-я пара дверей", "corr")
    edge(prev, nid, "corr", arc=R.P["rA"]); prev = nid
    for nm, rid, dp, cp in doors_:
        node(rid + "_door", dp, 4, f"дверь: {nm.lower()}", "door", nm)
        node(rid, cp, 4, nm.lower(), "room", nm)
        edge(nid, rid + "_door", "door"); edge(rid + "_door", rid, "room")
node("a_lock", mA.P(-13.0, 15.15), 4, "коридор жилого блока — дверь шлюза", "corr")
edge(prev, "a_lock", "corr", arc=R.P["rA"])
mL = M["Шлюз"].map
node("lock_in", mL.P(-13.0, 17.15), 4, "шлюз", "room", "Шлюз")
node("lock_tun", mL.P(-13.0, 19.15), 4, "шлюз — дверь тоннеля", "door", "Шлюз")
edge("a_lock", "lock_in", "room"); edge("lock_in", "lock_tun", "room")

# ================================================================ ФИШКИ: где стоит человек по материалам (якоря места)
PLACES = {  # id узла → подпись места для фишки
    "rad_desk": "радиопост (стол оператора)", "tech_panel": "техническая (панель отметки)",
    "kit_term": "кухня (терминал)", "med_desk": "медкабинет (стол медика)", "co_in": "кабинет координатора",
    "off_in": "кабинет руководителя", "ank_in": "комната анкет", "com_in": "узел связи", "hall_c": "общая зона",
    "land": "верхняя площадка", "foot": "подножие",
}


# ================================================================ кратчайшие пути
def adj(ban=()):
    A = {}
    for e in E:
        if e["a"] in ban or e["b"] in ban: continue
        A.setdefault(e["a"], []).append((e["b"], e["len"], e))
        A.setdefault(e["b"], []).append((e["a"], e["len"], e))
    return A


def sp(a, b, ban=()):
    A = adj(ban); dist = {a: 0.0}; prev = {}; q = [(0.0, a)]
    while q:
        d, u = heapq.heappop(q)
        if u == b: break
        if d > dist.get(u, 1e18): continue
        for v, w, _ in A.get(u, []):
            if d + w < dist.get(v, 1e18):
                dist[v] = d + w; prev[v] = u; heapq.heappush(q, (d + w, v))
    if b not in dist: return None, []
    path = [b]
    while path[-1] != a: path.append(prev[path[-1]])
    return dist[b], path[::-1]


def alternatives(a, b):
    """RT-A: готовые варианты — через общую лестницу и через восточную (если путь меняет уровень или их можно сравнить)."""
    out = []
    for nm, ban in (("через общую лестницу", ("march_bot", "march_top")), ("через восточную лестницу", ("st_foot", "st_top"))):
        d, p = sp(a, b, ban)
        if d is None or any(p == q for _, _, q in out): continue
        if "st_top" not in p and "march_top" not in p and "st_foot" not in p and "march_bot" not in p: nm = "по своему уровню"
        out.append((nm, d, p))
    best, bp = sp(a, b)
    return best, out


# ================================================================ проверки
def check_routes():
    """Сверка с маршрутами ring_model (по ним посчитаны метры канона A-302)."""
    want = {  # маршрут → (откуда, куда, через что запрещено)
        "R1": ("c_k", "land", ()), "R2": ("ank_door", "med_desk", ()), "R3": ("rad_desk", "foot", ()),
        "R4": ("kit_term", "foot", ()), "R5": ("tech_panel", "foot", ()), "R6": ("kit_term", "land", ("march_top",)),
        "R7": ("kit_term", "land", ("st_top",)), "R8": ("tech_panel", "land", ("march_top",)),
        "R9": ("tech_panel", "land", ("st_top",)), "R10": ("rad_desk", "land", ("march_top",)),
        "R11": ("rad_desk", "land", ("st_top",)), "R12": ("land", "med_desk", ()), "R13": ("med_desk", "kit_term", ()),
        "R14": ("com_door", "foot", ()), "R15": ("st_top", "tb", ()), "R16": ("co_in", "land", ()),
    }
    rows, bad = [], 0
    for k, (a, b, ban) in want.items():
        ref = plen(md["routes"][k]); d, _ = sp(a, b, ban)
        ok = abs(d - ref) <= 0.1; bad += not ok
        rows.append((k, R.OLD[k][0], ref, d, ok))
    return rows, bad


def check_walls(step=0.25):
    """Точки рёбер (кроме лестниц) — внутри помещения своего уровня или в проёме двери."""
    sp_by = {"low": [], "up": []}
    for s in M.values():
        if s.lvl in sp_by: sp_by[s.lvl].extend(s.polys)
    doors = {"low": [d.rect(extra=0.05) for d in D if d.lvl == "low"], "up": [d.rect(extra=0.05) for d in D if d.lvl == "up"]}
    bad = []
    for e in E:
        if e["kind"] == "stair": continue
        lvl = N[e["a"]]["lvl"]
        pts = e["pts"]
        for i in range(len(pts) - 1):
            p0, p1 = pts[i], pts[i + 1]
            n = max(1, int(math.dist(p0[:2], p1[:2]) / step))
            for k in range(n + 1):
                q = (p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n)
                if not any(pip(q, pl) for pl in sp_by[lvl]) and not any(pip(q, r) for r in doors[lvl]):
                    bad.append((e["a"], e["b"], [round(c, 2) for c in q])); break
            else:
                continue
            break
    return bad


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    rows, bad_r = check_routes()
    print("Сверка с маршрутами ring_model (канон A-302):")
    for k, nm, ref, d, ok in rows:
        print(f"  {k:4} {nm:<40} канон {ref:6.1f}  граф {d:6.1f}  {'ок' if ok else 'РАСХОЖДЕНИЕ'}")
    walls = check_walls()
    print("Рёбра сквозь стены:", walls or "нет")
    print("\nГотовые варианты (RT-A) до верхней площадки, 3 м/с:")
    for a in ("rad_desk", "kit_term", "tech_panel", "med_desk", "co_in", "ank_in", "com_in"):
        _, alts = alternatives(a, "land")
        s = "; ".join(f"{nm} {d:.1f} м — {d / SPEED:.0f} с" for nm, d, _ in alts)
        print(f"  {PLACES.get(a, a):<32} {s}")
    data = dict(meta=dict(version="v3 «Кольцо»", source="design/places/ring_model.py", speed_mps=SPEED, units="m",
                          note="узлы и рёбра в мировых метрах; z = 0 нижний уровень, z = 4 верхний; рёбра stair — с уклоном"),
                nodes=list(N.values()), edges=E, places=PLACES,
                spaces=[dict(name=s_.name, lvl=s_.lvl, zone=s_.zone, kind=s_.kind,
                             polys=[[[round(c, 3) for c in q] for q in pl] for pl in s_.polys]) for s_ in M.values()],
                doors=[dict(name=d_.name, lvl=d_.lvl, w=d_.w, rect=[[round(c, 3) for c in q] for q in d_.rect()]) for d_ in D],
                checks=dict(routes=[dict(id=k, name=nm, canon=round(ref, 1), graph=round(d, 1)) for k, nm, ref, d, _ in rows],
                            walls_bad=len(walls)))
    with open(os.path.join(OUT, "bunker_graph_v3.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"\nУзлов {len(N)}, рёбер {len(E)} → experiment/bunker_graph_v3.json")
    sys.exit(1 if bad_r or walls else 0)
