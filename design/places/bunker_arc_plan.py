"""Дуговой план бункера (эскиз, не Blender). Автор 06.12: «весь план по дуге/кругу,
комнаты скруглённые, секции по дуге; лестницы и важные комнаты можно прямыми;
проверить, что по времени ничего не сломалось».

Принцип: топология v2.1 (CP-B) не меняется — те же двери и связи, без новых срезов.
План «разворачивается» на окружность: координата x вдоль коридора становится
длиной дуги, y — радиусом (r = r0 + s*(y+8.7)). Каждый коридор — дуга той же длины,
двери на тех же расстояниях. Комнаты — секторы кольца. Исключения (прямоугольные,
жёстко у своей двери): комнаты с кадрами дела, обе лестницы, шахта.
Длины маршрутов считаются по новой геометрии и сравниваются с ломаными v2.1.

Запуск: python design/places/bunker_arc_plan.py  → картинки в .preview/bunker-places-v2/
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, ".preview", "bunker-places-v2")
XF, YF0 = 2.9, -8.7          # ось узла переходов F и подножие общей лестницы (v2.1)
SPEED = 3.0                   # м/с, как в аудите 06.12

# зоны (решение автора 06.12): рабочая — бирюза, жилая — оранжевый, служебная — терракота
ZC = {"work": (46, 128, 124), "live": (214, 120, 40), "serv": (164, 76, 52),
      "stair": (70, 70, 74)}
BG = (243, 240, 233)


def tint(c, k):
    return tuple(int(BG[i] + (c[i] - BG[i]) * k) for i in range(3))


# ---------------------------------------------------------------- изгиб
class Bend:
    def __init__(s, r0, sign, th_deg):
        s.r0, s.s, s.th = r0, sign, math.radians(th_deg)

    def r(s, y):
        return s.r0 + s.s * (y - YF0)

    def P(s, x, y, ref=None):
        ref = y if ref is None else ref
        phi = (x - XF) / s.r(ref)
        th = s.th - s.s * phi
        rr = s.r(y)
        return (rr * math.cos(th), rr * math.sin(th))

    def frame(s, x, y, ref=None):
        a = s.P(x - .01, y, ref); b = s.P(x + .01, y, ref)
        t = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*t); t = (t[0] / L, t[1] / L)
        return t, (-t[1], t[0])


class Rigid:
    """Жёсткая комната: точка (ax,ay) садится на изгиб, вокруг — прямой прямоугольник."""
    def __init__(s, B, ax, ay, ref=None, A=None, t=None):
        s.ax, s.ay = ax, ay
        s.A = A if A else B.P(ax, ay, ref)
        if t is None:
            s.t, s.n = B.frame(ax, ay, ref)
        else:
            L = math.hypot(*t); s.t = (t[0] / L, t[1] / L); s.n = (-s.t[1], s.t[0])

    def P(s, x, y):
        dx, dy = x - s.ax, y - s.ay
        return (s.A[0] + dx * s.t[0] + dy * s.n[0], s.A[1] + dx * s.t[1] + dy * s.n[1])


def poly_rect_bent(B, x0, x1, y0, y1, ref, n=40):
    pts = []
    for i in range(n + 1):
        pts.append(B.P(x0 + (x1 - x0) * i / n, y0, ref))
    for i in range(1, 4):
        pts.append(B.P(x1, y0 + (y1 - y0) * i / 4, ref))
    for i in range(n + 1):
        pts.append(B.P(x1 - (x1 - x0) * i / n, y1, ref))
    for i in range(1, 4):
        pts.append(B.P(x0, y1 - (y1 - y0) * i / 4, ref))
    return pts


def poly_rect_rigid(R, x0, x1, y0, y1):
    return [R.P(x0, y0), R.P(x1, y0), R.P(x1, y1), R.P(x0, y1)]


def circle(c, rad, n=72):
    return [(c[0] + rad * math.cos(2 * math.pi * i / n), c[1] + rad * math.sin(2 * math.pi * i / n))
            for i in range(n)]


def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def norm(a): return math.hypot(*a)


# ---------------------------------------------------------------- маршруты v2.1 (ломаные из Blender)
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


# ---------------------------------------------------------------- модель варианта
def build(V):
    B = Bend(V["r0"], V["sign"], V["th"])
    el = {"up": [], "low": []}      # (имя, зона, полигон, вид)  вид: corr|room|rigid|stair|hall
    labels = {"up": [], "low": []}

    def room(lv, name, zone, poly, kind="room", lab=None, fs=13):
        el[lv].append((name, zone, poly, kind))
        if lab is not None:
            cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)
            labels[lv].append((lab, (cx, cy), fs))

    # --- жёсткие узлы
    RIG = {}
    RIG["cstair"] = Rigid(B, -2.05, -8.75, -8.75)          # общая лестница — по хорде
    RIG["shaft"] = Rigid(B, 29.75, 0, 0)                     # шахта восточной лестницы
    RIG["radio"] = Rigid(B, 26.15, -6, -6)                   # радиопост у конца G
    RIG["tech"] = Rigid(B, 1.6, -4.0, -4.0)                  # техническая у двери в F
    RIG["kab"] = Rigid(B, 20.5, -2.0, 0)                     # кабинет руководителя
    RIG["ank"] = Rigid(B, 20.5, 2.0, 0)                      # комната анкет

    # --- верхний: поворот радиальный, B той же длины 23,5
    phiT = (15 - XF) / B.r(0)
    xTB = XF + phiT * B.r(-3)
    xB0 = xTB - 23.5 - V.get("b_extra", 0.0)
    Pb = B.P(xB0, -3)
    Ds = RIG["cstair"].P(-8.0, -8.5)                         # дверь лестницы в зал
    RR = V["rot_r"]
    # ротонда: окружность через Pb и Ds, центр — в сторону «назад» по дуге
    M = mul(add(Pb, Ds), .5); d = norm(sub(Pb, Ds)); h = math.sqrt(max(RR * RR - d * d / 4, 0))
    u = mul(sub(Pb, Ds), 1 / d); perp = (-u[1], u[0])
    c1, c2 = add(M, mul(perp, h)), sub(M, mul(perp, h))
    tB, _ = B.frame(xB0, -3)
    C = c1 if (sub(c1, Pb)[0] * tB[0] + sub(c1, Pb)[1] * tB[1]) < 0 else c2
    # медкабинет: дверь на ротонде, хорда от Pb = 9,65 (как в v2.1)
    ang_b = math.atan2(Pb[1] - C[1], Pb[0] - C[0])
    dA = 2 * math.asin(min((9.65 - V.get("b_extra", 0.0)) / (2 * RR), 1))  # хорда короче на столько, на сколько B длиннее
    cands = [ang_b + dA, ang_b - dA]
    def pt(a): return (C[0] + RR * math.cos(a), C[1] + RR * math.sin(a))
    am = max(cands, key=lambda a: norm(pt(a))) if V["med_out"] else min(cands, key=lambda a: norm(pt(a)))
    Dm = pt(am)
    RIG["med"] = Rigid(B, -18.15, -3.2, A=Dm, t=sub(C, Dm))  # +x медкабинета смотрит в зал
    # склад мед.: своя дверь на ротонде, рядом с медкабинетом
    asd = am + (-V["med_store_da"] if am > ang_b else V["med_store_da"])
    Dsm = pt(asd)
    RIG["medst"] = Rigid(B, -18.15, -8.3, A=Dsm, t=sub(C, Dsm))

    # --- ВЕРХНИЙ уровень
    room("up", "Общий зал (ротонда)", "live", circle(C, RR), "hall", "Общий зал\n(ротонда)", 15)
    room("up", "Общая лестница (верх)", "stair", poly_rect_rigid(RIG["cstair"], -7.7, 1.9, -9.6, -7.9), "stair", "общая\nлестница", 11)
    room("up", "B", "work", poly_rect_bent(B, xB0 - .3, XF + (16 - XF) / B.r(0) * B.r(-3), -4, -2, -3), "corr", "B", 16)
    room("up", "Поворот", "work", poly_rect_bent(B, 14, 16, -4, 1, 0), "corr")
    room("up", "C", "work", poly_rect_bent(B, 15.5, 26.0, -1, 1, 0), "corr", "C", 16)
    room("up", "ниша С", "work", poly_rect_bent(B, 19, 22, 1, 1.7, 0), "room")
    room("up", "ниша Ю", "work", poly_rect_bent(B, 19, 22, -1.7, -1, 0), "room")
    room("up", "Кабинет руководителя", "work", poly_rect_rigid(RIG["kab"], 18.2, 22.8, -9.2, -2.0), "rigid", "Кабинет\nруковод.", 12)
    room("up", "Комната анкет", "work", poly_rect_rigid(RIG["ank"], 18.5, 22.5, 2.0, 6.0), "rigid", "Анкеты", 12)
    room("up", "Хоз. помещение", "serv", poly_rect_bent(B, 22.8, 25.7, 1.3, 6.0, 0), "room", "Хоз.", 11)
    room("up", "Площадка", "stair", poly_rect_rigid(RIG["shaft"], 26.0, 33.5, -1.5, 1.5), "stair", "площадка", 11)
    xc = xB0 + 3.5 + V.get("b_extra", 0.0)   # координатор — на прежнем расстоянии от поворота
    cy0, cy1 = V["coord_y"]
    room("up", "Кабинет координатора", "work", poly_rect_bent(B, xc - 2.5, xc + 2.5, cy0, cy1, -3), "room", "Координ.", 11)
    room("up", "Медкабинет", "work", poly_rect_rigid(RIG["med"], -24.5, -18.3, -6.2, -0.3), "rigid", "Мед-\nкабинет", 12)
    room("up", "Склад мед.", "work", poly_rect_rigid(RIG["medst"], -24.5, -18.3, -10.0, -6.5), "rigid", "Склад\nмед.", 10)

    # жилое крыло: дуга A с комнатами по обе стороны, шлюз, аварийный, тоннель
    LW = V["live"]
    # точка ротонды, самая дальняя «назад» по дуге (против направления B)
    back = sub(C, mul(tB, RR))
    rb = norm(back); yA = YF0 + (rb - B.r0) / B.s
    thb = math.atan2(back[1], back[0]); dth = (thb - B.th + math.pi) % (2 * math.pi) - math.pi
    x0 = XF - B.s * dth * B.r(yA) + 0.3; dirx = -1
    off = LW.get("off", 2.0)
    def X(a, b, o=None):  # отрезок вдоль A от старта (метры) → x-диапазон
        o = off if o is None else o
        p, q = x0 + dirx * (a + o), x0 + dirx * (b + o)
        return (min(p, q), max(p, q))
    xa = X(-off - 0.3, 15.2)
    room("up", "A", "live", poly_rect_bent(B, xa[0], xa[1], yA - 1, yA + 1, yA), "corr", "A", 16)
    names_o = ["Жилая 1", "Жилая 3", "Жилая 5", "Душевая"]
    names_i = ["Жилая 2", "Жилая 4", "Жилая 6", "Санузлы"]
    for i in range(4):
        xr = X(0.3 + i * 3.7, 0.3 + i * 3.7 + 3.4)
        room("up", names_o[i], "live", poly_rect_bent(B, xr[0], xr[1], yA + 1.2, yA + 5.1, yA), "room", names_o[i].replace("Жилая ", "Ж"), 11)
        room("up", names_i[i], "live", poly_rect_bent(B, xr[0], xr[1], yA - 5.1, yA - 1.2, yA), "room", names_i[i].replace("Жилая ", "Ж"), 11)
    xs = X(15.3, 19.0)
    room("up", "Шлюз", "serv", poly_rect_bent(B, xs[0], xs[1], yA - 2, yA + 2, yA), "room", "Шлюз", 11)
    xe = X(15.3, 18.2)
    room("up", "Аварийный выход", "serv", poly_rect_bent(B, xe[0], xe[1], yA + 2.3, yA + 5.1, yA), "room", "Авар.", 10)
    xt = X(19.3, 31.0)
    room("up", "Тоннель к порталу", "serv", poly_rect_bent(B, xt[0], xt[1], yA - 1, yA + 1, yA), "corr", "тоннель к порталу", 11)
    if LW.get("conn"):
        a, b = LW["conn"]
        room("up", "переход в жилое", "live", poly_rect_bent(B, a[0], a[1], b[0], b[1], LW.get("conn_ref", yA)), "corr")

    # --- НИЖНИЙ уровень
    room("low", "F", "serv", poly_rect_bent(B, 1.85, 3.95, -9.4, 5.0, None) if False else
         [B.P(2.9 + dx, y, y) for dx, y in [(-1.05, -9.4), (1.05, -9.4)]] + [B.P(3.95, y, y) for y in [-6, -3, 0, 3, 5.0]][1:] +
         [B.P(1.85, y, y) for y in [5.0, 3, 0, -3, -6, -9.4]], "corr", "F", 16)
    room("low", "G", "serv", poly_rect_bent(B, 3.9, 26.15, -7, -5, -6), "corr", "G", 16)
    room("low", "E", "serv", poly_rect_bent(B, 3.9, 26.2, -1, 1, 0), "corr", "E", 16)
    room("low", "Шахта (подножие)", "stair", poly_rect_rigid(RIG["shaft"], 26.0, 33.5, -1.5, 1.5), "stair", "подножие", 11)
    room("low", "Общая лестница (низ)", "stair", poly_rect_rigid(RIG["cstair"], -6.0, 1.9, -9.6, -7.9), "stair", "общая\nлестница", 11)
    room("low", "Радиопост", "work", poly_rect_rigid(RIG["radio"], 26.3, 33.5, -7.5, -1.8), "rigid", "Радио-\nпост", 12)
    room("low", "Узел связи", "work", poly_rect_bent(B, 18.5, 26.2, 1.8, 5.4, 0), "room", "Узел связи", 12)
    room("low", "Узел связи (у шахты)", "work", poly_rect_rigid(RIG["shaft"], 26.1, 33.5, 1.8, 5.4), "room")
    room("low", "Техническая", "serv", poly_rect_rigid(RIG["tech"], -10.0, 1.6, -7.0, -1.3), "rigid", "Техническая", 12)
    room("low", "Кухня", "live", poly_rect_bent(B, -8.0, 1.6, 1.5, 7.5, 4.5), "room", "Кухня", 13)
    room("low", "Склад", "serv", poly_rect_bent(B, -8.0, -2.2, 7.8, 12.0, 4.5), "room", "Склад", 11)
    room("low", "Снаряжение", "serv", poly_rect_bent(B, -1.9, 3.9, 7.8, 12.0, 4.5), "room", "Снаряж.", 11)
    room("low", "Кладовая", "serv", poly_rect_bent(B, 11.2, 16.0, 1.4, 5.6, 0), "room", "Кладовая", 11)
    room("low", "Холодный склад", "serv", poly_rect_bent(B, 4.2, 8.0, -4.7, -1.3, -6), "room", "Хол.\nсклад", 10)
    room("low", "Машинный зал", "serv", poly_rect_bent(B, 8.3, V.get("mz_x1", 25.7), -4.7, -1.6, -6), "room", "Машинный зал", 13)

    # --- двери (для рисунка)
    doors = {"up": [], "low": []}
    doors["up"] += [B.P(20.5, -1.0, 0), B.P(20.5, 1.0, 0), Ds, Pb, Dm, Dsm, B.P(xc, -2.0, -3)]
    doors["low"] += [B.P(1.85, 3.5), B.P(1.85, -4.0), B.P(26.15, -6, -6), B.P(13.6, 1.0, 0), B.P(25, 1.0, 0)]

    # --- точки маршрутов
    def c(x, y, z, ref=None): return ("c", x, y, z, ref)
    def g(name, x, y, z): return ("g", name, x, y, z)
    def pnt(xy, z): return ("p", xy, z)
    PB = c(xB0, -3, 4); TB = c(xTB, -3, 4); C0 = c(15, 0, 4); LAND = c(26.7, 0, 4)
    DS = g("cstair", -8.0, -8.5, 4); DM = pnt(Dm, 4); MED = g("med", -23, -3, 4)
    TOP = g("cstair", -6, -8.7, 4); FOOT = g("cstair", 0.9, -8.7, 0); F0 = c(2.9, -8.7, 0)
    KIT = [c(-6, 4.5, 0, 4.5), c(1.75, 3.5, 0), c(2.9, 3.5, 0)]
    TECH = [g("tech", -2, -4, 0), g("tech", 1.75, -4, 0), c(2.9, -4, 0)]
    RADIO = [g("radio", 32, -5, 0), g("radio", 26.15, -6, 0), c(26.15, -6, 0)]
    EAST = [c(2.9, 0, 0), c(26, 0, 0), g("shaft", 32.3, -0.3, 0)]
    UPST = [g("shaft", 32.3, -1.05, 0), g("shaft", 27.5, -1.05, 4), LAND]
    RING = [F0, FOOT, TOP, DS, PB, TB, C0, LAND]
    NEW = {
     "R1": [c(20.5, 0, 4), LAND],
     "R2": [g("ank", 20.5, 1.85, 4), c(20.5, 0, 4), C0, TB, PB, DM, MED],
     "R3": RADIO + [c(2.9, -6, 0)] + EAST,
     "R4": KIT + EAST,
     "R5": TECH + EAST,
     "R6": KIT + RING,
     "R7": KIT + EAST + UPST,
     "R8": TECH + RING,
     "R9": TECH + EAST + UPST,
     "R10": RADIO + [c(2.9, -6, 0)] + RING,
     "R11": RADIO + [c(2.9, -6, 0)] + EAST + UPST,
     "R12": [LAND, C0, TB, PB, DM, MED],
     "R13": [MED, DM, DS, TOP, FOOT, F0, c(2.9, 3.5, 0), c(1.75, 3.5, 0), c(-6, 4.5, 0, 4.5)],
     "R14": [g("shaft", 25, 1.4, 0), c(25, 0, 0), g("shaft", 32.3, -0.3, 0)],
     "R15": [TOP, DS, PB, TB],
     "R16": [c(xc, 0, 4, -3), c(xc, -3, 4), TB, C0, LAND],
    }

    def to3(p):
        if p[0] == "c":
            q = B.P(p[1], p[2], p[4]); return (q[0], q[1], p[3])
        if p[0] == "g":
            q = RIG[p[1]].P(p[2], p[3]); return (q[0], q[1], p[4])
        return (p[1][0], p[1][1], p[2])

    def route_pts(seq):
        out = [to3(seq[0])]
        for a, b in zip(seq, seq[1:]):
            if a[0] == "c" and b[0] == "c" and abs(a[2] - b[2]) < 1e-6 and a[4] == b[4] and a[3] == b[3]:
                for i in range(1, 41):
                    x = a[1] + (b[1] - a[1]) * i / 40
                    q = B.P(x, a[2], a[4]); out.append((q[0], q[1], a[3]))
            else:
                out.append(to3(b))
        return out

    routes = {k: route_pts(v) for k, v in NEW.items()}
    info = dict(xB0=xB0, xTB=xTB, C=C, RR=RR, phiT=phiT, B=B)
    return el, labels, doors, routes, info


# ---------------------------------------------------------------- проверка наложений (растр)
def overlaps(el, lv, allow):
    S = 8  # px/м
    allp = [p for (_, _, poly, _) in el[lv] for p in poly]
    mx, my = min(p[0] for p in allp) - 2, min(p[1] for p in allp) - 2
    W = int((max(p[0] for p in allp) - mx + 2) * S); H = int((max(p[1] for p in allp) - my + 2) * S)
    import numpy as np
    from scipy.ndimage import binary_erosion
    masks = []
    for (name, zone, poly, kind) in el[lv]:
        im = Image.new("1", (W, H), 0)
        ImageDraw.Draw(im).polygon([((p[0] - mx) * S, (p[1] - my) * S) for p in poly], fill=1)
        m = binary_erosion(np.array(im), iterations=2)   # стены 0,25 м не считаем
        masks.append((name, kind, m))
    bad = []
    for i in range(len(masks)):
        for j in range(i + 1, len(masks)):
            a, b = masks[i], masks[j]
            if {a[1], b[1]} <= {"corr", "hall"}:
                continue
            if (a[0], b[0]) in allow or (b[0], a[0]) in allow:
                continue
            ov = (a[2] & b[2]).sum() / S / S
            if ov > 0.3:
                bad.append((a[0], b[0], round(ov, 1)))
    return bad


# ---------------------------------------------------------------- рисунок
def draw_variant(V, el, labels, doors, routes, info, fname, rows):
    S = 15
    allp = [p for lv in el for (_, _, poly, _) in el[lv] for p in poly]
    mx, Mx = min(p[0] for p in allp) - 3, max(p[0] for p in allp) + 3
    my, My = min(p[1] for p in allp) - 3, max(p[1] for p in allp) + 3
    pw, ph = int((Mx - mx) * S), int((My - my) * S)
    head, foot = 120, 60 + 34 * (len(rows) + 2)
    img = Image.new("RGB", (pw * 2 + 60, ph + head + foot), BG)
    d = ImageDraw.Draw(img)
    f = lambda n, b=False: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if b else "C:/Windows/Fonts/arial.ttf", n)
    d.text((30, 18), V["title"], font=f(30, True), fill=(30, 30, 30))
    d.text((30, 60), V["sub"], font=f(17), fill=(70, 70, 70))
    for k, (lv, ttl) in enumerate([("up", "ВЕРХНИЙ уровень"), ("low", "НИЖНИЙ уровень (под верхним)")]):
        ox, oy = 20 + k * (pw + 20), head
        T = lambda p: (ox + (p[0] - mx) * S, oy + (My - p[1]) * S)
        d.rectangle([ox, oy, ox + pw, oy + ph], outline=(200, 195, 185))
        d.text((ox + 12, oy + 8), ttl, font=f(20, True), fill=(40, 40, 40))
        other = "low" if lv == "up" else "up"
        for (name, zone, poly, kind) in el[other]:      # другой уровень — тенью
            d.line([T(p) for p in poly] + [T(poly[0])], fill=(214, 209, 200), width=1)
        order = {"room": 0, "rigid": 1, "hall": 2, "corr": 3, "stair": 4}
        for (name, zone, poly, kind) in sorted(el[lv], key=lambda e: order[e[3]]):
            col = ZC[zone]
            fill = {"room": tint(col, .30), "rigid": tint(col, .30), "hall": tint(col, .45),
                    "corr": tint(col, .80), "stair": (120, 120, 124)}[kind]
            d.polygon([T(p) for p in poly], fill=fill)
            w = 3 if kind == "rigid" else 2
            d.line([T(p) for p in poly] + [T(poly[0])], fill=tint(col, 1.0) if kind != "stair" else (50, 50, 54), width=w)
            if kind == "rigid":  # пометка «прямоугольная, кадры дела»
                p0 = T(poly[0]); d.rectangle([p0[0] - 4, p0[1] - 4, p0[0] + 4, p0[1] + 4], fill=(30, 30, 30))
        for p in doors[lv]:
            q = T(p); d.ellipse([q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4], fill=(250, 250, 250), outline=(20, 20, 20))
        for (lab, p, fs) in labels[lv]:
            q = T(p)
            bb = d.multiline_textbbox((0, 0), lab, font=f(fs, True), align="center")
            d.multiline_text((q[0] - (bb[2] - bb[0]) / 2, q[1] - (bb[3] - bb[1]) / 2), lab, font=f(fs, True),
                             fill=(25, 25, 25), align="center")
        # масштаб
        d.line([ox + 20, oy + ph - 20, ox + 20 + 10 * S, oy + ph - 20], fill=(30, 30, 30), width=3)
        d.text((ox + 20, oy + ph - 44), "10 м", font=f(14), fill=(30, 30, 30))
    # легенда
    lx, ly = 30, head + ph + 14
    for i, (z, t) in enumerate([("work", "рабочая — бирюза"), ("live", "жилая — оранжевый"), ("serv", "служебная — терракота")]):
        d.rectangle([lx + i * 300, ly, lx + i * 300 + 26, ly + 18], fill=tint(ZC[z], .8))
        d.text((lx + i * 300 + 34, ly - 1), t, font=f(16), fill=(30, 30, 30))
    d.rectangle([lx + 900, ly + 5, lx + 908, ly + 13], fill=(30, 30, 30))
    d.text((lx + 916, ly - 1), "жирный контур + метка: прямоугольная комната (кадры дела) — внутри как была", font=f(16), fill=(30, 30, 30))
    # таблица маршрутов
    ty = ly + 40
    cols = [30, 520, 640, 760, 880, 1010]
    for x, t in zip(cols, ["Маршрут (3 м/с)", "v2.1, м", "дуги, м", "Δ м", "Δ с", "кто / якорь"]):
        d.text((x, ty), t, font=f(17, True), fill=(30, 30, 30))
    for i, r in enumerate(rows):
        y = ty + 30 + i * 32
        bad = abs(r[3]) > 2.0
        colr = (170, 40, 30) if bad else (30, 30, 30)
        for x, t in zip(cols, [r[0], f"{r[1]:.1f}", f"{r[2]:.1f}", f"{r[3]:+.1f}", f"{r[3] / SPEED:+.1f}", r[4] or ""]):
            d.text((x, y), t, font=f(16), fill=colr)
    img.save(os.path.join(OUT, fname))
    return img


VARIANTS = {
 "A": dict(title="PL-A «Серп»: дуга на ~210°, жилое крыло — западный рог серпа",
           sub="Верхний B/C и нижний E/G — концентрические дуги над одним кольцом (R 15–24 м); F — единственный прямой (радиальный). Ротонда общего зала; жилое крыло, шлюз и тоннель продолжают дугу.",
           r0=15.0, sign=+1, th=128, rot_r=5.5, med_out=True, med_store_da=math.radians(40),
           b_extra=1.5, coord_y=(-1.7, 3.0), live={}),
 "B": dict(title="PL-B «Кольцо»: та же схема, дуги круче (R 11–20 м), план плотнее и почти обходит круг",
           sub="Те же длины и двери; план компактнее (~55×50 м против ~70×55), дуги заметнее с любого места. Концы кольца не соединены — новых срезов нет. F — единственный прямой.",
           r0=11.5, sign=+1, th=140, rot_r=5.5, med_out=True, med_store_da=math.radians(40),
           b_extra=1.5, coord_y=(-1.7, 3.0), live={}),
}


def main(which):
    os.makedirs(OUT, exist_ok=True)
    for key in which:
        V = VARIANTS[key]
        el, labels, doors, routes, info = build(V)
        rows = []
        for k, (name, old, who) in OLD.items():
            L0 = plen(old); L1 = plen(routes[k])
            rows.append((name, L0, L1, L1 - L0, who))
        for lv in ("up", "low"):
            ov = overlaps(el, lv, set())
            print(key, lv, "наложения:", ov)
        B = info["B"]
        # обзор для 22-01: прогиб дуги C на 9,4 м от камеры (17.3) до площадки
        RC = B.r(0); th = 9.4 / RC; sag = RC * (1 - math.cos(th / 2))
        print(key, f"R_C={RC:.1f} R_B={B.r(-3):.1f} R_E={B.r(0):.1f} R_G={B.r(-6):.1f}  прогиб C для 22-01: {sag:.2f} м")
        for r in rows:
            print(f"  {r[0]:<38} {r[1]:6.1f} {r[2]:6.1f} {r[3]:+5.1f}  {r[4] or ''}")
        draw_variant(V, el, labels, doors, routes, info, f"59_plan_dugi_{key}.png", rows)


if __name__ == "__main__":
    main(sys.argv[1:] or ["A", "B"])
