"""Рваный край листа цифрой (ART-151, TB-A) по реальным образцам (TL-367: отрыв офисной бумаги на чёрном).

python -P -E -X utf8 tear_edge.py <лист.png> <layout.json> <вариант> <half 51|42> <выход.png> [--seed N] [--height h.png]
  лист.png    — собранный лист целиком (nb3_hybrid / assemble), 210×297 мм;
  layout.json — design/documents/sheet51/layout_51.json (ломаная разрыва в мм, tear.variants.<вариант>);
  half        — 51: остаётся то, что выше линии; 42: что ниже.
Пишет <выход>.png (RGBA: прозрачно там, где бумаги нет), <выход>_height.png (если дан --height — поверх него),
<выход>_edge.json (где у этой половины «губа» на лицевой стороне).

Как устроен край (по TL-367 в 100 %):
  - линия разрыва — ломаная из сетки + неровность трёх масштабов (≈2 мм, 0,6 мм, 0,2 мм), одинаковая у обеих
    половин (зерно общее), так что половины сходятся без зазора;
  - «губа»: при отрыве верхний слой волокна уходит с одной половиной, у другой на лицевой стороне остаётся полоска
    вскрытого волокна 0,3–1,6 мм — светлее и шероховатее бумаги, без краски. Где губа у 51 на лице, у 42 — на
    обороте, и наоборот (участки по длине разрыва);
  - волоски: короткие светлые волокна торчат за край на 0,2–0,8 мм, полупрозрачные;
  - запреты: где край идёт по буквам, по которым делают вывод (верхушки «погиб.» на 51, ступенька «Я…» / «в»),
    губы на лицевой стороне нет — она съела бы краску (L951, L990).
"""
import argparse, json, math, random
import cv2, numpy as np

NO_LIP_51 = [(20, 40), (58, 70)]      # мм по x: верхушки «погиб.» и ступенька «Я…»→«в» — губа только на обороте у 51
NO_LIP_42 = [(58, 70)]                # у 42: «в 1998-м» сразу под краем


def fbm(n, rnd, comps):
    """шум по длине: сумма гладких случайных кривых; comps = [(шаг в отсчётах, амплитуда)]"""
    out = np.zeros(n)
    for step, amp in comps:
        k = max(2, n // step + 2)
        knots = np.array([rnd.uniform(-1, 1) for _ in range(k)])
        xs = np.linspace(0, k - 1, n)
        i = np.floor(xs).astype(int); t = xs - i; t = t * t * (3 - 2 * t)
        out += amp * (knots[np.minimum(i, k - 1)] * (1 - t) + knots[np.minimum(i + 1, k - 1)] * t)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sheet'); ap.add_argument('layout'); ap.add_argument('variant'); ap.add_argument('half', choices=['51', '42'])
    ap.add_argument('out'); ap.add_argument('--seed', type=int, default=51); ap.add_argument('--height')
    a = ap.parse_args()
    img = cv2.imread(a.sheet, cv2.IMREAD_COLOR).astype(np.float32) / 255
    H, W = img.shape[:2]; K = W / 210.0                       # px на мм
    pts = np.array(json.load(open(a.layout, encoding='utf-8'))['tear']['variants'][a.variant]['points_mm'], np.float64)
    # плотная кривая через 0,1 мм
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    s = np.arange(0, seg[-1], 0.1)
    x = np.interp(s, seg, pts[:, 0]); y = np.interp(s, seg, pts[:, 1])
    # углы ломаной скруглить (радиус ≈0,4 мм): бумага не рвётся под прямым углом
    k = np.exp(-0.5 * (np.arange(-12, 13) / 4.0) ** 2); k /= k.sum()
    x = np.convolve(np.pad(x, 12, mode='edge'), k, 'valid'); y = np.convolve(np.pad(y, 12, mode='edge'), k, 'valid')
    tx, ty = np.gradient(x), np.gradient(y); L = np.hypot(tx, ty) + 1e-9; nx, ny = -ty / L, tx / L   # нормаль
    rnd = random.Random(a.seed)                                # одно зерно для обеих половин
    off = fbm(len(s), rnd, [(20, 0.08), (6, 0.08)])  # мм: ≈2 мм, 0,6 мм; мелочь — 2D-шумом ниже (иначе «пила»)
    # пустое поле справа: рвётся свободнее
    off *= np.where(x > 136, 2.5, 1.0)
    cx, cy = x + nx * off, y + ny * off
    # «губа»: участки по 4–15 мм — на лице у 51 или у 42
    lip_face51 = np.zeros(len(s), bool); i = 0
    while i < len(s):
        n = int(rnd.uniform(40, 150)); lip_face51[i:i + n] = rnd.random() < 0.55; i += n
    lip_w = 0.6 + 1.6 * (0.5 + 0.5 * fbm(len(s), rnd, [(30, 1.0), (8, 0.4)]).clip(-1, 1))   # мм
    face = lip_face51 if a.half == '51' else ~lip_face51
    for x0, x1 in (NO_LIP_51 if a.half == '51' else NO_LIP_42):
        face &= ~((x >= x0) & (x <= x1))
    # маска бумаги (сверхвыборка ×4 для гладкого края)
    SS = 4
    poly = np.c_[cx, cy] * K * SS
    if a.half == '51':
        poly = np.r_[[[-10, -10]], [[poly[0, 0] - 10, poly[0, 1]]], poly, [[W * SS + 10, poly[-1, 1]]], [[W * SS + 10, -10]]]
    else:
        poly = np.r_[[[-10, H * SS + 10]], [[poly[0, 0] - 10, poly[0, 1]]], poly, [[W * SS + 10, poly[-1, 1]]], [[W * SS + 10, H * SS + 10]]]
    big = np.zeros((H * SS, W * SS), np.uint8)
    cv2.fillPoly(big, [poly.astype(np.int32)], 255)
    alpha = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    # пушистый контур: порог размытой маски сдвигается 2D-шумом волокна (0,1–0,5 мм), без регулярной «пилы»
    g0 = np.random.default_rng(a.seed + 7)
    def n2(scale_mm):
        n = cv2.GaussianBlur(g0.normal(0, 1, (H, W)).astype(np.float32), (0, 0), scale_mm * K)
        return n / (n.std() + 1e-6)
    nf = 0.6 * n2(0.08) + 0.4 * n2(0.3)
    A = cv2.GaussianBlur(alpha, (0, 0), 0.12 * K)
    Aw = cv2.GaussianBlur(alpha, (0, 0), 0.4 * K); near = np.clip(6 * Aw * (1 - Aw), 0, 1)   # шум — только у края
    alpha = np.clip((A - 0.5 + 0.22 * nf * near) / 0.12 + 0.5, 0, 1)
    # губа: полоса внутрь бумаги, переменной ширины
    lipm = np.zeros((H * SS, W * SS), np.uint8)
    inward = 1 if a.half == '51' else -1                     # нормаль (−ty, tx) у ломаной слева направо смотрит вниз
    for j in np.where(face)[0]:
        r = lip_w[j] * K * SS
        px, py = cx[j] * K * SS, cy[j] * K * SS
        qx, qy = px - inward * nx[j] * r, py - inward * ny[j] * r
        cv2.line(lipm, (int(px), int(py)), (int(qx), int(qy)), 255, int(SS * 1.2))
    lip = cv2.resize(lipm, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    Lb = cv2.GaussianBlur(lip, (0, 0), 0.25 * K)
    nearL = np.clip(6 * Lb * (1 - Lb) + (Lb > 0.5), 0, 1)
    # губа не заходит на буквы: краска лежит на верхнем слое, а у буквы у края слой держится (иначе стёрла бы текст)
    inkm = (cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) < 150).astype(np.uint8)
    inkm = cv2.dilate(inkm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(0.5 * K) | 1,) * 2)).astype(np.float32)
    Lb = Lb * (1 - cv2.GaussianBlur(inkm, (0, 0), 0.15 * K))
    lip = np.clip((Lb - 0.5 + 0.35 * nearL * (0.5 * n2(0.12) + 0.5 * n2(0.5))) / 0.15 + 0.5, 0, 1) * alpha
    # вид губы: волокно светлее и шероховатее, краски нет
    paper = cv2.medianBlur((img * 255).astype(np.uint8), 7).astype(np.float32) / 255
    g = np.random.default_rng(a.seed)
    grain = cv2.GaussianBlur(g.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)
    blot = (0.6 * n2(0.15) + 0.4 * n2(0.04))[..., None]
    fib = np.clip(paper * 1.03 + blot * 0.035 + grain[..., None] * 0.02, 0, 1)   # вскрытое волокно: светлее, клочковатое (TL-367)
    out = img * (1 - lip[..., None]) + fib * lip[..., None]
    # уступ, где отслоился верхний слой: тонкая серая тень по внутренней границе губы
    ring = np.clip(cv2.GaussianBlur(lip, (0, 0), 0.08 * K) - lip, 0, 1) * alpha
    out = out * (1 - 0.35 * ring[..., None])
    # волоски за краем
    hair = np.zeros((H * SS, W * SS), np.uint8)
    for j in range(0, len(s), 3):
        if g.random() > 0.25: continue
        ln = g.uniform(0.15, 0.5) * K * SS; ang = math.atan2(inward * ny[j], inward * nx[j]) + g.uniform(-0.9, 0.9)
        px, py = cx[j] * K * SS, cy[j] * K * SS
        cv2.line(hair, (int(px), int(py)), (int(px + math.cos(ang) * ln), int(py + math.sin(ang) * ln)), int(g.uniform(50, 120)), 1)
    hair = cv2.resize(hair, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * (1 - alpha)
    hair_col = np.clip(paper * 1.05, 0, 1)
    out = out * alpha[..., None] + hair_col * hair[..., None] * (1 - alpha[..., None])
    a_tot = np.clip(alpha + hair * 0.8, 0, 1)
    rgba = np.dstack([np.clip(out / np.maximum(a_tot[..., None], 1e-3), 0, 1), a_tot])
    cv2.imwrite(a.out, (rgba * 255 + .5).astype(np.uint8))
    if a.height:
        h = cv2.imread(a.height, cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535 * 2 - 1
        h = h + lip * (0.05 + grain * 0.03)                   # губа чуть приподнята и шершавая
        h = np.where(a_tot > 0.02, h, h.min())
        cv2.imwrite(a.out.rsplit('.', 1)[0] + '_height.png', (np.clip(0.5 + h * 0.5, 0, 1) * 65535).astype(np.uint16))
    runs = np.flatnonzero(np.diff(np.r_[0, face.astype(np.int8), 0]))
    json.dump({'variant': a.variant, 'half': a.half, 'seed': a.seed, 'px_per_mm': K,
               'lip_on_face_x_mm': [[round(float(x[i0]), 1), round(float(x[i1 - 1]), 1)] for i0, i1 in zip(runs[::2], runs[1::2])]},
              open(a.out.rsplit('.', 1)[0] + '_edge.json', 'w', encoding='utf-8'), ensure_ascii=False)

if __name__ == '__main__':
    main()
