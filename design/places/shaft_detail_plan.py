"""DM-A: план деталей шахты восточной лестницы до подробной модели (08.12).

Рисует листы (план сверху и потолок, развёртка четырёх стен) по размерам из design/blender/bunker_blockout.py
(v2.1; шахта целиком переносится в кольцо v3). Местные координаты: x — от западной стены (дверь) на восток 0…7,5;
y — юг −1,5 … север +1,5; z — от пола низа 0, верх площадки 4,0, потолок 7,2. Только PIL (matplotlib не ставим).
Запуск: python design/places/shaft_detail_plan.py <папка вывода>
"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)
FONT, FONTB = "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"
def F(s, b=False): return ImageFont.truetype(FONTB if b else FONT, s)

CONC, OLV, STR = (217, 209, 193), (107, 106, 69), (201, 198, 164)
PIPE, PIPE_E, COND = (167, 170, 166), (95, 98, 94), (120, 117, 108)
BOXC, LAMP, RED = (140, 143, 136), (243, 220, 160), (200, 50, 31)
GRAPH, RAILC, DOORC = (61, 63, 66), (107, 111, 72), (166, 90, 64)
P1, NEW, INK = (210, 60, 60), (31, 111, 178), (25, 25, 25)

U, TOP, LX, W = 4.0, 7.2, 7.5, 3.0
XT, RUN = 1.5, 4.45
def zn(x): return U - (x - XT) * 4.0 / RUN
BAND, S1, S2 = 0.9, 0.97, 1.05      # панель и две линии (SB-A — как на принятом 22-02)


class C:
    """Холст в метрах: (u, v) → пиксели; v вверх (развёртка) или y вверх (план)."""
    def __init__(self, img, ox, oy, s, u0, v0):
        self.d = ImageDraw.Draw(img); self.ox, self.oy, self.s, self.u0, self.v0 = ox, oy, s, u0, v0
    def P(self, u, v): return (self.ox + (u - self.u0) * self.s, self.oy - (v - self.v0) * self.s)
    def rect(self, u0, v0, u1, v1, fill=None, outline=None, w=1):
        a, b = self.P(min(u0, u1), max(v0, v1)), self.P(max(u0, u1), min(v0, v1))
        self.d.rectangle([a, b], fill=fill, outline=outline, width=w)
    def poly(self, pts, fill=None, outline=None, w=1):
        self.d.polygon([self.P(*p) for p in pts], fill=fill, outline=outline, width=w)
    def line(self, pts, fill=COND, w=3):
        self.d.line([self.P(*p) for p in pts], fill=fill, width=w, joint="curve")
    def dash(self, pts, fill, w=2, on=0.12, off=0.08):
        for (a, b), (c, d) in zip(pts, pts[1:]):
            L = math.hypot(c - a, d - b); n = max(1, int(L / (on + off)))
            for k in range(n):
                t0, t1 = k * (on + off) / L, min(1, (k * (on + off) + on) / L)
                self.line([(a + (c - a) * t0, b + (d - b) * t0), (a + (c - a) * t1, b + (d - b) * t1)], fill, w)
    def drect(self, u0, v0, u1, v1, fill, w=2, hatch=True):
        self.dash([(u0, v0), (u1, v0), (u1, v1), (u0, v1), (u0, v0)], fill, w)
        if hatch:
            k = -abs(v1 - v0)
            while k < abs(u1 - u0):
                a = (min(u0, u1) + max(k, 0), min(v0, v1) + max(-k, 0))
                L = min(abs(u1 - u0) - max(k, 0), abs(v1 - v0) - max(-k, 0))
                if L > 0: self.line([a, (a[0] + L, a[1] + L)], fill, 1)
                k += 0.12
    def circ(self, u, v, r, fill, outline=INK, w=1):
        x, y = self.P(u, v); R = r * self.s
        self.d.ellipse([x - R, y - R, x + R, y + R], fill=fill, outline=outline, width=w)
    def text(self, u, v, t, size=15, fill=INK, bold=False, anchor="mm"):
        self.d.multiline_text(self.P(u, v), t, font=F(size, bold), fill=fill, anchor=anchor, align="center", spacing=2)
    def tag(self, u, v, t, du=0.0, dv=0.0, col=INK):
        x0, y0 = self.P(u, v); x1, y1 = self.P(u + du, v + dv)
        if du or dv: self.d.line([(x0, y0), (x1, y1)], fill=col, width=2)
        r = 13 if len(t) < 2 else 15
        self.d.ellipse([x1 - r, y1 - r, x1 + r, y1 + r], fill=col)
        self.d.text((x1, y1), t, font=F(15 if len(t) < 2 else 13, True), fill="white", anchor="mm")
    def lamp(self, u, v, r=0.12):
        self.circ(u, v, r, LAMP, (59, 59, 44), 2)
        for a in (-0.06, 0.0, 0.06):
            self.line([(u + a, v - r * 0.9), (u + a, v + r * 0.9)], (59, 59, 44), 1)
    def pipe_h(self, u0, u1, v, r): self.rect(u0, v - r, u1, v + r, PIPE, PIPE_E)
    def pipe_v(self, u, v0, v1, r): self.rect(u - r, v0, u + r, v1, PIPE, PIPE_E)
    def box(self, u0, u1, v0, v1, fill=BOXC): self.rect(u0, v0, u1, v1, fill, (60, 60, 60))
    def band(self, u0, u1, v0):
        self.rect(u0, v0, u1, v0 + BAND, OLV)
        for s in (S1, S2): self.rect(u0, v0 + s, u1, v0 + s + 0.035, STR)


LEG = [
    ("1", "Регистр отопления: 2 гладкие трубы Ø76, колено на конце; подводка вниз сквозь площадку и в пол (как на 22-02)"),
    ("2", "Магистраль: 3 трубы Ø60 рядом, на подвесах 25 см ниже потолка — по южной, затем по восточной стене"),
    ("3", "Стояк магистрали в северо-восточном углу — вниз до пола низа и в пол"),
    ("4", "Щиток 1 у двери справа (принят): свет верха, трубки вверх к потолку"),
    ("5", "Щиток 2 у двери слева, высоко (как на 22-02): питание низа — трубка вниз сквозь площадку"),
    ("6", "Выключатель у двери — сдвинуть от рамы на 12 см (в 3D сейчас задевает раму)"),
    ("7", "Выключатель внизу, у арки"),
    ("8", "Распаечная коробка под площадкой (принята); от неё проводка по стене к Л3 и «выходу» внизу"),
    ("9", "Плафоны в решётке: Л1 над площадкой, Л2 над маршем, Л3 внизу (сдвинут к 4,5 м — рядом вентрешётка)"),
    ("10", "Линейный светильник на восточной стене + белая коробка (так на 22-02)"),
    ("11", "«Выход»: над дверью и внизу на восточной стене"),
    ("12", "Трафарет BP8-B (место; текст не генерируем)"),
    ("13", "Переговорное окно поста W1 (принято); линии панели прерываются у рамы"),
    ("14", "Вентрешётка узла связи (BP10-A; через неё звук затворов, AUD-6)"),
    ("15", "Кабельный ввод узла: со стороны шахты — глухая крышка (место — вопрос CI)"),
    ("16", "Оливковая панель 0,9 м + две светлые линии; вдоль марша идут наклонно"),
    ("17", "Дверь в служебный коридор       18 — арка в нижний коридор"),
    ("—", "Тонкие серые линии — трубки проводки Ø20; красная штриховка — зоны улик, сюда ничего не ставим (P-1)"),
]


def legend(img, x0, y0, w, cols=2, size=19, step=36):
    d = ImageDraw.Draw(img); per = (len(LEG) + cols - 1) // cols
    for i, (k, t) in enumerate(LEG):
        cx, cy = x0 + (i // per) * (w // cols), y0 + (i % per) * step
        d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=INK)
        d.text((cx, cy), k, font=F(15 if len(k) < 2 else 13, True), fill="white", anchor="mm")
        d.text((cx + 26, cy), t, font=F(size), fill=INK, anchor="lm")


# ======================= развёртка стен =======================
def sheet_walls(path):
    s, G = 118, 0.75
    OX = {"W": 0.0, "N": W + G, "E": W + G + LX + G, "S": W + G + LX + G + W + G}
    total = OX["S"] + LX
    Wpx = int((total + 1.2) * s); Hpx = int((TOP + 1.6) * s) + 420
    img = Image.new("RGB", (Wpx, Hpx), "white")
    c = C(img, int(0.8 * s), int((TOP + 1.0) * s) + 40, s, 0, 0)
    ImageDraw.Draw(img).text((Wpx // 2, 30), "Шахта восточной лестницы — развёртка стен (вид изнутри; везде вариант A; масштаб общий, метры)",
                             font=F(30, True), fill=INK, anchor="mm")
    for wn, L, title in (("W", W, "ЗАПАД — дверь и арка (слева юг)"), ("N", LX, "СЕВЕР — лампы; за стеной узел связи (слева запад)"),
                         ("E", W, "ВОСТОК — дальняя (слева север)"), ("S", LX, "ЮГ — марш и окно поста (слева восток)")):
        o = OX[wn]
        c.rect(o, 0, o + L, TOP, CONC, (80, 80, 80), 2)
        c.text(o + L / 2, TOP + 0.3, title, 21, bold=True)
        c.dash([(o, U), (o + L, U)], (150, 150, 150), 1)
    for z, t in ((0, "0"), (U, "4,0"), (TOP, "7,2")):
        c.text(-0.35, z, t, 16, (90, 90, 90))

    # ЗАПАД (u = y + 1,5)
    o = OX["W"]
    c.band(o, o + 0.5, 0); c.band(o + 2.5, o + 3, 0); c.band(o, o + 0.92, U); c.band(o + 2.08, o + 3, U)
    c.rect(o, 3.88, o + 3, 4.0, GRAPH)
    arch = [(o + 0.5, 0), (o + 0.5, 2.3)] + [(o + 1.5 - math.cos(t / 20 * math.pi), 2.3 + math.sin(t / 20 * math.pi) * 0.7) for t in range(21)] + [(o + 2.5, 0)]
    c.poly(arch, (74, 71, 65), (50, 50, 50)); c.text(o + 1.5, 1.2, "18\nарка в нижний\nкоридор", 17, "white")
    c.rect(o + 0.92, U, o + 2.08, U + 2.18, OLV); c.rect(o + 1.0, U, o + 2.0, U + 2.1, DOORC, (50, 50, 50)); c.text(o + 1.5, U + 1.0, "17\nдверь", 17, "white")
    c.box(o + 1.18, o + 1.82, U + 2.2, U + 2.42, (232, 228, 216)); c.rect(o + 1.22, U + 2.24, o + 1.78, U + 2.38, RED)
    c.line([(o + 1.5, U + 2.42), (o + 1.5, TOP)]); c.tag(o + 1.82, U + 2.31, "11", 0.45, 0.35)
    c.box(o + 2.2, o + 2.28, U + 0.74, U + 0.82); c.line([(o + 2.24, U + 0.82), (o + 2.24, TOP)]); c.tag(o + 2.24, U + 0.78, "6", 0, -0.55)
    c.box(o + 2.72, o + 2.97, U + 0.72, U + 0.97); c.line([(o + 2.8, U + 0.97), (o + 2.8, TOP)]); c.line([(o + 2.9, U + 0.97), (o + 2.9, TOP)])
    c.tag(o + 2.845, U + 0.845, "4", 0, -0.6)
    c.box(o + 0.06, o + 0.34, U + 1.15, U + 1.45); c.line([(o + 0.2, U + 1.15), (o + 0.2, 3.6), (o + 2.9, 3.6)]); c.tag(o + 0.2, U + 1.3, "5", 0.45, 0.55)
    c.box(o + 2.66, o + 2.74, 1.2, 1.28); c.line([(o + 2.7, 1.28), (o + 2.7, 3.6)]); c.tag(o + 2.7, 1.24, "7", 0, -0.55)
    for u in (0.08, 0.22, 0.36): c.circ(o + u, 6.95, 0.035, PIPE, PIPE_E)
    c.tag(o + 0.22, 6.95, "2", 0.55, -0.2)

    # СЕВЕР (u = x)
    o = OX["N"]
    c.band(o, o + LX, 0); c.band(o, o + 1.5, U)
    c.rect(o, 3.88, o + 1.5, 4.0, GRAPH); c.rect(o + 1.4, 3.68, o + 1.5, 3.88, GRAPH)
    c.rect(o + 1.356, U, o + 1.404, U + 1.07, RAILC); c.text(o + 1.38, U + 1.2, "стойка", 13, (90, 90, 90))
    c.lamp(o + 0.75, 6.55); c.line([(o + 0.75, 6.67), (o + 0.75, TOP)]); c.tag(o + 0.75, 6.55, "9", 0.5, -0.3); c.text(o + 0.75, 6.25, "Л1", 14)
    c.rect(o + 2.6, 5.25, o + 3.8, 5.5, (138, 135, 123)); c.tag(o + 3.2, 5.375, "12", 0, 0.45)
    c.lamp(o + 5.0, 5.0); c.line([(o + 5.0, 5.12), (o + 5.0, TOP)]); c.text(o + 5.0, 4.68, "Л2", 14)
    c.line([(o, 3.6), (o + 1.45, 3.6), (o + 1.45, 3.54)])
    c.box(o + 1.37, o + 1.53, 3.38, 3.54); c.tag(o + 1.45, 3.46, "8", 0, -0.5)
    c.line([(o + 1.53, 3.46), (o + LX, 3.46)]); c.line([(o + 4.5, 3.46), (o + 4.5, 2.62)])
    c.lamp(o + 4.5, 2.5); c.text(o + 4.5, 2.18, "Л3", 14); c.text(o + 5.35, 2.85, "← было 5,2", 13, NEW)
    c.rect(o + 5.2, 1.6, o + 6.2, 2.3, (119, 121, 111), (50, 50, 50))
    for k in range(1, 8): c.line([(o + 5.2, 1.6 + k * 0.0875), (o + 6.2, 1.6 + k * 0.0875)], (58, 59, 54), 2)
    c.tag(o + 5.7, 1.95, "14", 0, 0.65)
    c.rect(o + 6.6, 0.5, o + 7.05, 0.95, (143, 145, 138), (50, 50, 50)); c.tag(o + 6.83, 0.73, "15", -0.45, 0.6)
    c.dash([(o + 3.6, 0.5), (o + 4.4, 0.5), (o + 4.4, 1.2), (o + 3.6, 1.2), (o + 3.6, 0.5)], NEW, 2)
    c.text(o + 4.0, 0.85, "15 сейчас", 13, NEW)
    c.drect(o + 2.2, 0.02, o + 3.95, 0.45, P1); c.text(o + 3.07, -0.22, "место тела — ничего не добавляем (P-1)", 15, P1)
    c.rect(o + 7.29, 0, o + 7.43, 6.95, (185, 188, 184), PIPE_E); c.tag(o + 7.36, 4.6, "3", -0.45, 0)

    # ВОСТОК (u = 1,5 − y)
    o = OX["E"]
    c.band(o, o + W, 0)
    c.pipe_h(o + 0.2, o + 2.92, 6.95, 0.035); c.pipe_v(o + 0.2, 0, 6.95, 0.035)
    c.tag(o + 0.2, 3.0, "3", 0.45, 0.3); c.tag(o + 1.6, 6.95, "2", 0, 0.32)
    c.rect(o + 0.9, 6.12, o + 2.1, 6.26, (255, 246, 216), (85, 85, 85)); c.line([(o + 1.5, 6.26), (o + 1.5, TOP)]); c.tag(o + 1.5, 6.19, "10", 0, -0.5)
    c.box(o + 2.3, o + 2.52, 5.95, 6.12, (232, 228, 216)); c.line([(o + 2.41, 6.12), (o + 2.41, TOP)])
    c.line([(o, 3.46), (o + 2.38, 3.46), (o + 2.38, 2.22)])
    c.box(o + 2.06, o + 2.7, 2.0, 2.22, (232, 228, 216)); c.rect(o + 2.1, 2.04, o + 2.66, 2.18, RED); c.tag(o + 2.38, 2.11, "11", 0, -0.55)
    c.pipe_v(o + 0.2, 0, 6.95, 0.035)   # стояк поверх проводки: проводка идёт за ним по стене
    c.text(o + 1.5, 4.6, "верх — пустая\nбетонная стена\n(видна на 22-02)", 15, (100, 100, 100))

    # ЮГ (u = 7,5 − x)
    o = OX["S"]; uu = lambda x: o + LX - x
    c.band(o, o + LX, 0)
    xs = [XT + RUN * k / 30 for k in range(31)]
    poly = [(uu(0), U), (uu(XT), U)] + [(uu(x), zn(x)) for x in xs] + [(uu(XT + RUN), 0), (uu(XT + RUN), BAND)]
    poly += [(uu(x), zn(x) + BAND) for x in xs[::-1]] + [(uu(XT), U + BAND), (uu(0), U + BAND)]
    c.poly(poly, OLV)
    for sft in (S1, S2):
        c.line([(uu(0), U + sft), (uu(XT), U + sft)] + [(uu(x), zn(x) + sft) for x in xs] + [(uu(XT + RUN), sft)], STR, 4)
    c.rect(uu(7.15) - 0.06, 1.04, uu(6.35) + 0.06, 1.71, (95, 95, 64)); c.rect(uu(7.15), 1.1, uu(6.35), 1.65, (122, 125, 124), (50, 50, 50))
    c.tag(uu(6.75), 1.375, "13", 0, 0.75)
    c.rect(uu(XT), 3.88, uu(0), 4.0, GRAPH)
    st = []
    for i in range(20):
        x = XT + i * RUN / 20; st += [(uu(x), zn(x) + 0.04), (uu(x + RUN / 20), zn(x) + 0.04), (uu(x + RUN / 20), zn(x + RUN / 20) + 0.04)]
    c.line(st, GRAPH, 3)
    c.line([(uu(XT), U - 0.22), (uu(XT + RUN - 0.2), 0.0)], (70, 72, 75), 11)
    for t in (0.12, 0.38, 0.64, 0.90):
        x = XT + t * RUN; c.rect(uu(x) - 0.06, zn(x) - 0.3, uu(x) + 0.06, zn(x) - 0.12, (58, 58, 60))
    c.pipe_h(uu(1.1), uu(0.15), U + 0.45, 0.038); c.pipe_h(uu(1.1), uu(0.15), U + 0.62, 0.038)
    c.pipe_v(uu(1.1) - 0.0, U + 0.45, U + 0.62, 0.038)
    for x in (0.2, 0.35): c.pipe_v(uu(x), 0.0, U + 0.45, 0.025)
    c.tag(uu(0.65), U + 0.535, "1", 0, 0.8)
    c.pipe_h(uu(LX), uu(0), 6.95, 0.035); c.tag(uu(4.0), 6.95, "2", 0, -0.4); c.text(uu(4.0), 7.07, "3 трубы рядом (в плане)", 13, (90, 90, 90))
    c.text(uu(4.6), zn(4.6) + 0.5, "16", 18, "white", True)

    legend(img, 70, Hpx - 380, Wpx - 100, cols=2, size=20, step=40)
    img.save(path)


# ======================= план сверху и потолок =======================
CAMS = [("22-02", (0.25, 1.25), (2.6, -0.9), 0), ("22-07 (с площадки вниз)", (1.75, 0.7), (2.8, 0.9), 2), ("24-05", (2.6, -1.3), (0.85, 0.1), 0),
        ("24-07", (2.9, -1.1), (1.06, -0.32), 0), ("22-08", (6.7, -0.25), (-0.5, 0.9), 2), ("22-12", (6.75, -1.05), (2.5, -1.05), 2),
        ("24-03", (4.2, -0.5), (2.32, 0.82), 2)]

def flight(c, faint=False):
    col = (160, 160, 162) if faint else GRAPH
    for i in range(21):
        x = XT + i * RUN / 20; c.line([(x, -1.4), (x, -0.6)], col, 1)
    c.rect(XT, -1.4, XT + RUN, -0.6, None, col, 2)
    c.text(XT + RUN / 2, -0.5, "марш вниз →", 14, col)

def frame(img, oy, title):
    s = 150
    c = C(img, 150, oy, s, 0, 0)
    c.rect(-0.25, -1.75, LX + 0.25, 1.75, (143, 135, 122)); c.rect(0, -1.5, LX, 1.5, (239, 233, 220), (50, 50, 50), 2)
    c.text(LX / 2, 2.05, title, 24, bold=True)
    c.text(-0.6, 0, "З", 20, (90, 90, 90)); c.text(LX + 0.55, 0, "В", 20, (90, 90, 90))
    c.text(LX / 2, 1.85 - 0.25, "север — за стеной узел связи", 15, (230, 230, 230))
    c.text(LX / 2, -1.62, "юг — за стеной радиопост", 15, (230, 230, 230))
    return c

def cams(c, which):
    for cid, p, t, lv in CAMS:
        if lv != which: continue
        dx, dy = t[0] - p[0], t[1] - p[1]; L = math.hypot(dx, dy); dx, dy = dx / L * 0.6, dy / L * 0.6
        c.line([p, (p[0] + dx, p[1] + dy)], NEW, 4)
        a = math.atan2(dy, dx); h = 0.14
        c.poly([(p[0] + dx, p[1] + dy), (p[0] + dx - h * math.cos(a - 0.45), p[1] + dy - h * math.sin(a - 0.45)),
                (p[0] + dx - h * math.cos(a + 0.45), p[1] + dy - h * math.sin(a + 0.45))], NEW)
        c.circ(p[0], p[1], 0.05, NEW, NEW); c.text(p[0] - dx * 0.35, p[1] - dy * 0.35 + 0.16, cid, 15, NEW, True)

def sheet_plan(path):
    img = Image.new("RGB", (1500, 2300), "white")
    ImageDraw.Draw(img).text((750, 30), "Шахта восточной лестницы — план деталей (синие стрелки — кадры дела)", font=F(30, True), fill=INK, anchor="mm")
    # верх
    c = frame(img, 400, "ВЕРХ: площадка и стены выше неё (z 4,0…7,2)")
    c.rect(0, -1.5, XT, 1.5, (85, 88, 90), (30, 30, 30)); c.text(0.75, 0.3, "площадка\n3 × 1,5", 15, "white")
    flight(c)
    c.rect(-0.25, -0.5, 0, 0.5, DOORC, (30, 30, 30)); c.tag(-0.12, 0, "17")
    c.line([(1.38, 1.45), (1.38, 0.8)], RAILC, 6); c.dash([(1.38, 0.8), (1.38, -0.6), (1.95, -0.6)], RAILC, 5)
    for y in (1.45, 0.8): c.circ(1.38, y, 0.045, RAILC, RAILC)
    c.drect(1.0, -0.95, 2.1, -0.25, P1); c.text(2.25, -0.15, "угол с плитой — пусто (P-1)", 14, P1, anchor="lm")
    c.rect(0.15, -1.46, 1.1, -1.34, PIPE, PIPE_E); c.tag(0.62, -1.4, "1", 0, 0.45)
    c.box(0, 0.09, 1.22, 1.47); c.tag(0.05, 1.35, "4", -0.17, 0.0)
    c.box(0, 0.09, -1.45, -1.2); c.tag(0.05, -1.32, "5", -0.45, 0.0)
    c.box(0, 0.04, 0.7, 0.78); c.tag(0.02, 0.74, "6", 0.35, 0.0)
    c.lamp(0.75, 1.38, 0.1); c.tag(0.75, 1.38, "9", 0.35, -0.35); c.lamp(5.0, 1.38, 0.1); c.text(5.0, 1.05, "Л2", 14)
    c.rect(2.6, 1.46, 3.8, 1.5, (138, 135, 123)); c.tag(3.2, 1.48, "12", 0, -0.4)
    c.rect(LX - 0.08, -0.6, LX, 0.6, (255, 246, 216), (85, 85, 85)); c.tag(LX - 0.04, 0, "10", -0.5, 0)
    cams(c, 0)
    # потолок
    c = frame(img, 1180, "ПОТОЛОК (смотрим сверху сквозь потолок): магистраль и проводка")
    c.dash([(0, -1.5), (XT, -1.5), (XT, 1.5)], (150, 150, 150), 1); flight(c, True)
    for off in (0.08, 0.22, 0.36):
        c.line([(0, -1.5 + off), (LX - off, -1.5 + off), (LX - off, 1.3)], PIPE_E, 7)
    c.circ(LX - 0.22, 1.3, 0.17, (201, 204, 200), PIPE_E, 2); c.tag(LX - 0.22, 1.3, "3", -0.5, 0.0)
    c.tag(3.8, -1.28, "2", 0, 0.45)
    c.line([(0.05, 1.32), (0.05, 1.2), (LX - 0.55, 1.2), (LX - 0.55, -0.9), (LX, -0.9)]); c.line([(LX - 0.55, 0.0), (LX, 0.0)])
    c.line([(0.75, 1.2), (0.75, 1.5)]); c.line([(5.0, 1.2), (5.0, 1.5)]); c.line([(0.02, 0.74), (0.3, 0.74), (0.3, 1.2)]); c.line([(0.0, 0.0), (0.3, 0.0), (0.3, 0.74)])
    c.text(3.4, 0.55, "проводка верха идёт по самому потолку;\nмагистраль висит на 25 см ниже — не пересекаются", 15, (70, 70, 70))
    c.text(0.6, 0.15, "6, 11 →", 13, (70, 70, 70)); c.text(0.85, 0.95, "4 →", 13, (70, 70, 70))
    # низ
    c = frame(img, 1960, "НИЗ: пол и стены под площадкой и у подножия (z 0…4,0)")
    c.dash([(0, -1.5), (XT, -1.5), (XT, 1.5)], (110, 110, 110), 2); c.text(0.75, 0.0, "над головой\n— площадка", 14, (90, 90, 90))
    flight(c, True)
    c.rect(-0.25, -1.0, 0, 1.0, (74, 71, 65)); c.tag(-0.12, 0, "18")
    for x in (0.2, 0.35): c.circ(x, -1.42, 0.035, PIPE, PIPE_E)
    c.tag(0.28, -1.42, "1", 0.4, 0.4)
    c.box(1.37, 1.53, 1.43, 1.5); c.tag(1.45, 1.46, "8", 0, -0.38)
    c.lamp(4.5, 1.38, 0.1); c.text(4.5, 1.05, "Л3", 14)
    c.rect(5.2, 1.46, 6.2, 1.5, (58, 59, 54)); c.tag(5.7, 1.48, "14", 0, -0.42)
    c.rect(6.6, 1.46, 7.05, 1.5, (143, 145, 138)); c.tag(6.83, 1.48, "15", 0.1, -0.42)
    c.circ(LX - 0.22, 1.3, 0.17, (201, 204, 200), PIPE_E, 2); c.tag(LX - 0.22, 1.3, "3", -0.15, -0.5)
    c.rect(6.35, -1.5, 7.15, -1.45, (95, 95, 64)); c.tag(6.75, -1.48, "13", -0.3, -0.18)
    c.rect(LX - 0.05, -1.2, LX, -0.56, RED); c.tag(LX - 0.03, -0.88, "11", 0.17, 0)
    c.box(0, 0.04, 1.16, 1.24); c.tag(0.02, 1.2, "7", 0.35, -0.1)
    c.drect(2.2, 0.0, 3.95, 1.35, P1); c.text(3.07, 0.65, "тело (24-03/04),\nкуски ограждения,\nпятно — P-1", 14, P1)
    cams(c, 2)
    img.save(path)


# ======================= вопросы: кропы принятых кадров =======================
MEDIA = "E:/Projects/bunker-media/"
def sheet_questions(path):
    cfx = Image.open(MEDIA + "case_frames/pilot/CFX3_22-02.png").convert("RGB")
    gen = Image.open(MEDIA + "references/places/probe_gen86/GEN86-1.png").convert("RGB")
    rows = [
        ("PL — где висит пара труб у площадки (регистр отопления)",
         [(cfx.crop((1730, 380, 2528, 940)), "PL-A — на южной стене над площадкой, подводка вниз сквозь площадку (так на принятом 22-02)"),
          (gen.crop((1543, 343, 2400, 891)), "PL-B — на северной стене за ограждением (так на GEN86-1 и в 3D сейчас)")]),
        ("SB — линии над оливковой панелью в шахте",
         [(cfx.crop((1300, 430, 1900, 850)), "SB-A — две линии, по маршу наклонно (так на 22-02)"),
          (gen.crop((343, 120, 1100, 700)), "SB-B — три линии, как в коридоре (AD-1)"),
          (gen.crop((1114, 380, 1900, 860)), "SB-C — без линий, одна панель (как в шахте на GEN86-1)")]),
        ("LL — свет на дальней (восточной) стене",
         [(cfx.crop((250, 200, 1150, 760)), "LL-A — линейный светильник + белая коробка (так на 22-02)"),
          (cfx.crop((0, 0, 560, 420)), "LL-B — ещё один плафон в решётке, как остальные в шахте (DL-B)")]),
    ]
    H = 430; Wd = 2400
    img = Image.new("RGB", (Wd, 120 + len(rows) * (H + 150) + 230), "white"); d = ImageDraw.Draw(img)
    d.text((Wd // 2, 40), "Шахта — вопросы по деталям (картинки — из принятых кадров)", font=F(32, True), fill=INK, anchor="mm")
    y = 100
    for title, pics in rows:
        d.text((40, y + 20), title, font=F(26, True), fill=INK, anchor="lm"); y += 50
        x = 40
        for im, cap in pics:
            im = im.resize((int(im.width * H / im.height), H)); img.paste(im, (x, y))
            words, lines, cur = cap.split(), [], ""
            for w_ in words:
                t = (cur + " " + w_).strip()
                if d.textlength(t, font=F(20)) > im.width: lines.append(cur); cur = w_
                else: cur = t
            lines.append(cur)
            d.multiline_text((x, y + H + 12), chr(10).join(lines), font=F(20), fill=INK, anchor="la", spacing=4); x += im.width + 60
        y += H + 100
    d.text((40, y + 10), "CI — кабельный ввод узла связи (BP10-A) по 3D v2.1 стоит в северной стене внизу у самого тела (x 3,6–4,4 м).",
           font=F(24, True), fill=INK, anchor="la")
    d.text((40, y + 55), "CI-A — оставить там, со стороны шахты глухая крышка (в кадрах 24-03/24-04 будет рядом с телом).",
           font=F(22), fill=INK, anchor="la")
    d.text((40, y + 95), "CI-B — сдвинуть к северо-восточному углу, рядом со стояком (x 6,6–7,05; кабель логично идёт по стояку); глухая крышка.",
           font=F(22), fill=INK, anchor="la")
    img.save(path)


if __name__ == "__main__":
    sheet_plan(os.path.join(OUT, "DM_shaft_1_plan.png"))
    sheet_walls(os.path.join(OUT, "DM_shaft_2_walls.png"))
    sheet_questions(os.path.join(OUT, "DM_shaft_3_questions.png"))
    print("ok")
