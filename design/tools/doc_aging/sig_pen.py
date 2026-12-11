"""Подпись шариковой ручкой кодом: траектория руки + чернила шарика (для неразборчивых подписей, A-165).

python -P -E -X utf8 sig_pen.py <выход.png> --seed N [--width_mm 46] [--style a|b|c] [--px_mm 24]
Пишет RGBA (синие чернила на прозрачном) и <выход>.json (параметры).

Траектория — модель колебаний почерка (Hollerbach): x = Ax·sin(ωt+φx) + v·t, y = Ay·sin(ωt+φy), амплитуды и фазы
медленно плавают — получаются «буквы» без букв: петли, дуги, разная высота. Подпись — 2–3 штриха: начальный
крупный элемент (петля заглавной), тело и концевой росчерк / подчерк.
Чернила: толщина и плотность от скорости (медленно — толще и темнее, быстро — тоньше, шарик пропускает), сужение
на входе и выходе штриха, капля там, где рука задержалась, мелкое зерно.
"""
import argparse, json, math
import cv2, numpy as np


def smooth_noise(rng, n, k, amp):
    knots = rng.normal(0, 1, k + 3)
    xs = np.linspace(0, k, n)
    i = np.floor(xs).astype(int); t = xs - i
    c = [knots[np.clip(i + j, 0, k + 2)] for j in range(4)]
    # кубический B-сплайн
    b0 = (1 - t) ** 3 / 6; b1 = (3 * t ** 3 - 6 * t ** 2 + 4) / 6; b2 = (-3 * t ** 3 + 3 * t ** 2 + 3 * t + 1) / 6; b3 = t ** 3 / 6
    return amp * (b0 * c[0] + b1 * c[1] + b2 * c[2] + b3 * c[3])


def body(rng, n_cycles, h_mm, w_mm, slant, ratio_jitter=0.35):
    """тело подписи: связные «буквы» — колебания с плавающей высотой, фазой и шагом"""
    n = int(n_cycles * 120)
    t = np.linspace(0, 2 * math.pi * n_cycles, n)
    ay = h_mm / 2 * (1 + smooth_noise(rng, n, max(3, n_cycles), ratio_jitter)).clip(0.35, 1.9)
    ax = h_mm * 0.32 * (1 + smooth_noise(rng, n, max(3, n_cycles), 0.5)).clip(0.1, 2.2)
    phx = 1.2 + smooth_noise(rng, n, max(3, n_cycles // 2), 0.9)      # сдвиг фаз: от дуг до петель
    v = w_mm / t[-1]
    vv = v * (1 + smooth_noise(rng, n, n_cycles, 0.35)).clip(0.25, 2)  # неровный шаг букв
    x = np.cumsum(vv) * (t[1] - t[0]) + ax * np.sin(t + phx)
    y = -ay * np.sin(t)
    # выносные элементы: в 1–3 циклах буква выше (как «б», «д», «l») или с хвостом вниз
    for _ in range(int(rng.integers(1, 4))):
        c = rng.uniform(0.5, n_cycles - 0.5)
        bump = np.exp(-0.5 * ((t / (2 * math.pi) - c) / 0.22) ** 2)
        if rng.random() < 0.7:
            y += -np.clip(np.sin(t), 0, None) * bump * h_mm * rng.uniform(0.9, 1.6)
        else:
            y += np.clip(-np.sin(t), 0, None) * bump * h_mm * rng.uniform(0.8, 1.3)
    # базовая линия плывёт и чуть поднимается к концу
    y += smooth_noise(rng, n, 2, h_mm * 0.15) - np.linspace(0, h_mm * 0.25, n)
    x += -y * math.tan(slant)                                          # наклон вправо
    return np.c_[x, y]


def capital(rng, h_mm, slant):
    """начальный крупный элемент: штрих с петлёй сверху / большой овал / высокая петля, затем заход в тело"""
    n = 300; t = np.linspace(0, 1, n); a = rng.uniform(0.8, 1.3) * h_mm
    form = rng.integers(0, 3)
    if form == 0:      # штрих вверх, петля, вниз
        x = a * (0.30 * np.sin(2 * math.pi * t * rng.uniform(0.9, 1.3) + rng.uniform(-0.5, 0.5)) + 0.5 * t)
        y = -a * (1.5 * np.sin(math.pi * t) ** rng.uniform(0.6, 1.2)) + a * 0.2 * np.sin(4 * math.pi * t + rng.uniform(0, 3))
    elif form == 1:    # большой овал с заходом в тело
        ang = 2 * math.pi * (0.15 + 1.05 * t)
        x = a * (0.55 * np.cos(ang) + 0.45 * t + 0.1); y = -a * (0.75 + 0.75 * np.sin(ang)) * (0.6 + 0.4 * t) + a * 0.2 * t
    else:              # высокая палочка с петлёй наверху
        x = a * (0.12 * np.sin(2 * math.pi * t) + 0.35 * t); y = -a * 1.9 * np.sin(math.pi * t) ** 0.5
        y = y + a * 0.35 * np.sin(2 * math.pi * t + 0.4) * np.exp(-((t - 0.5) / 0.15) ** 2)
    x += -y * math.tan(slant)
    return np.c_[x, y]


def flourish(rng, start, w_mm, kind):
    """концевой росчерк: хвост вверх / подчерк с возвратом / короткий штрих-галочка"""
    n = 200; t = np.linspace(0, 1, n)
    if kind == 'tail':
        x = start[0] + w_mm * 0.45 * t
        y = start[1] - w_mm * 0.18 * t ** 1.4 + 0.8 * np.sin(math.pi * t)
    elif kind == 'under':
        x = start[0] - w_mm * 0.95 * t + w_mm * 0.08 * np.sin(math.pi * t)
        y = start[1] + 3.0 + 2.5 * np.sin(math.pi * t * 0.5) + smooth_noise(rng, n, 3, 0.4)
    else:
        x = start[0] + 3 + 4 * t
        y = start[1] - 1 - 6 * t ** 0.8
    return np.c_[x, y]


def render(strokes, px_mm, rng, ink=(0.12, 0.16, 0.36)):
    allp = np.vstack([s for s in strokes])
    x0, y0 = allp.min(0) - 3; x1, y1 = allp.max(0) + 3
    W, H = int((x1 - x0) * px_mm), int((y1 - y0) * px_mm)
    SS = 2
    dens = np.zeros((H * SS, W * SS), np.float32)
    for s in strokes:
        p = (s - [x0, y0]) * px_mm * SS
        d = np.r_[0, np.hypot(*np.diff(p, axis=0).T)]
        # перевыборка с шагом ~0,3 px
        L = np.cumsum(d); m = max(2, int(L[-1] / 0.3))
        u = np.linspace(0, L[-1], m)
        px = np.interp(u, L, p[:, 0]); py = np.interp(u, L, p[:, 1])
        # скорость по исходному времени (равные шаги t) → на новые точки
        sp = np.interp(u, L, np.r_[d[1], d[1:]])
        sp = sp / (np.median(sp) + 1e-6)
        n = len(u); lmm = u / (px_mm * SS)
        taper = np.clip(np.minimum(lmm / 1.2, (lmm[-1] - lmm) / 3.0), 0, 1) ** 0.7
        width = (0.24 + 0.14 / (0.6 + sp)) * px_mm * SS * (0.35 + 0.65 * taper)   # мм → px
        dark = np.clip(1.15 - 0.35 * sp, 0.35, 1.0) * (0.5 + 0.5 * taper)
        skip = (rng.random(n) < np.clip(0.02 * sp ** 2, 0, 0.25))                   # шарик пропускает на скорости
        for i in range(n):
            if skip[i]: continue
            r = max(0.6, width[i] / 2)
            x, y = px[i], py[i]
            xa, xb, ya, yb = int(x - r - 1), int(x + r + 2), int(y - r - 1), int(y + r + 2)
            yy, xx = np.mgrid[ya:yb, xa:xb]
            m_ = np.clip(r + 0.5 - np.hypot(xx - x, yy - y), 0, 1) * dark[i]
            ys_, xs_ = slice(max(ya, 0), min(yb, H * SS)), slice(max(xa, 0), min(xb, W * SS))
            mm = m_[ys_.start - ya:ys_.stop - ya, xs_.start - xa:xs_.stop - xa]
            dens[ys_, xs_] = np.maximum(dens[ys_, xs_], mm)
        # капли там, где рука задержалась: старт и места с минимальной скоростью
        for i in [0] + list(np.where((sp < 0.25) & (rng.random(n) < 0.004))[0]):
            cv2.circle(dens, (int(px[i]), int(py[i])), int(width[i] * 0.75), 1.0, -1, lineType=cv2.LINE_AA)
    dens = cv2.resize(dens, (W, H), interpolation=cv2.INTER_AREA)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.6)
    a = np.clip(dens * (0.88 + 0.12 * grain), 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), 0.35)
    rgb = np.zeros((H, W, 3), np.float32); rgb[...] = ink[::-1]                       # BGR
    rgb = rgb * (0.85 + 0.15 * (1 - a[..., None]))                                     # гуще — темнее
    return np.dstack([rgb, a])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--width_mm', type=float, default=44); ap.add_argument('--style', default='a')
    ap.add_argument('--px_mm', type=float, default=24)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    slant = math.radians(rng.uniform(12, 24))
    h = rng.uniform(3.2, 4.4)
    strokes = []
    if True:
        cap = capital(rng, h * 1.7, slant)
        strokes.append(cap)
        start = cap[-1]
    else:
        start = np.array([0.0, 0.0])
    b = body(rng, int(rng.integers(5, 9)), h, a.width_mm * 0.62, slant)
    b = b - b[0] + start + [0.6, 0.0]
    if rng.random() < 0.6:
        strokes[-1] = np.vstack([strokes[-1], b])           # заглавная переходит в тело без отрыва
    else:
        strokes.append(b)
    kind = {'a': 'tail', 'b': 'under', 'c': 'tick'}[a.style]
    if kind == 'tail':
        strokes[-1] = np.vstack([strokes[-1], flourish(rng, b[-1], a.width_mm, 'tail')])
    elif kind == 'under':   # подчерк — отдельный штрих после отрыва, слева направо под всей подписью
        allp = np.vstack(strokes); lo = allp[:, 1].max(); x0 = allp[:, 0].min()
        n = 160; tt = np.linspace(0, 1, n)
        ux = x0 + rng.uniform(-2, 3) + (allp[:, 0].max() - x0 + rng.uniform(2, 8)) * tt
        uy = lo + rng.uniform(1.0, 2.2) - 1.2 * np.sin(math.pi * tt) * rng.uniform(0.3, 1) + smooth_noise(rng, n, 3, 0.25)
        strokes.append(np.c_[ux, uy])
    else:
        strokes.append(flourish(rng, b[-1], a.width_mm, 'tick'))
    img = render(strokes, a.px_mm, rng)
    cv2.imwrite(a.out, (img * 255 + .5).astype(np.uint8))
    json.dump({'seed': a.seed, 'style': a.style, 'width_mm': a.width_mm, 'px_mm': a.px_mm, 'slant_deg': round(math.degrees(slant), 1),
               'height_mm': round(h, 2), 'size_mm': [round(img.shape[1] / a.px_mm, 1), round(img.shape[0] / a.px_mm, 1)]},
              open(a.out.rsplit('.', 1)[0] + '.json', 'w', encoding='utf-8'))


if __name__ == '__main__':
    main()
