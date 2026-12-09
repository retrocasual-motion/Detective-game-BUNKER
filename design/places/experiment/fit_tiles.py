"""Подгонка генерации под контур плана (бесплатно, без перегенерации): генератор иногда раздувает или сдвигает
комнату целиком. Ищем аффинное преобразование (масштаб по осям, сдвиг, поворот, перекос), при котором граница пола
на генерации ложится на контур пола из графа, и выпрямляем картинку. Мебель и свет не трогаем.

  python fit_tiles.py <папка с генерациями> <папка выхода>
→ <выход>/<то же имя>.png (размер опоры) и строка до/после по score() из tiles.py."""
import sys, math, json, pathlib
import numpy as np
from scipy import ndimage, optimize
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tiles

META = json.load(open(tiles.GUIDE / "guides.json", encoding="utf-8"))


def outline_pts(name, m):
    f, k = tiles.to_px(m)
    dm = Image.new("L", (m["w"], m["h"]), 0); dd = ImageDraw.Draw(dm)
    for d in tiles.GRAPH["doors"]:
        if name in d["name"].split("|"):
            dd.polygon(tiles.door_rect_long(d, 0.3, m), fill=255)
    doors = np.asarray(dm) > 0
    P = []
    for pl in tiles.SPACE[name]["polys"]:
        pts = [f(x, y) for x, y in pl]
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            n = max(1, int(math.dist((x0, y0), (x1, y1)) / 3))
            for t in range(n):
                x = x0 + (x1 - x0) * t / n; y = y0 + (y1 - y0) * t / n
                if 0 <= x < m["w"] and 0 <= y < m["h"] and not doors[int(y), int(x)]:
                    P.append((x, y))
    return np.array(P), k


def fit(path, name, outdir):
    m = META[name]
    g = Image.open(path).convert("RGB").resize((m["w"], m["h"]), Image.LANCZOS)
    L = ndimage.gaussian_filter(np.asarray(g.convert("L"), dtype=np.float32), 1.2)
    gm = np.hypot(ndimage.sobel(L, 0), ndimage.sobel(L, 1))
    dist = ndimage.distance_transform_edt(~(gm > np.percentile(gm, 92)))
    P, k = outline_pts(name, m)
    c = np.array([m["w"] / 2, m["h"] / 2])

    def mat(p):
        sx, sy, rot, sh, tx, ty = p
        a = math.radians(rot)
        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        return R @ np.array([[sx, sh], [0, sy]]), np.array([tx, ty])

    def cost(p):   # точка контура плана → где она на генерации; хотим, чтобы там была граница
        A, t = mat(p)
        Q = (P - c) @ A.T + c + t
        ok = (Q[:, 0] >= 0) & (Q[:, 0] < m["w"] - 1) & (Q[:, 1] >= 0) & (Q[:, 1] < m["h"] - 1)
        d = np.full(len(Q), 40.0)
        d[ok] = ndimage.map_coordinates(dist, [Q[ok, 1], Q[ok, 0]], order=1)
        return float(np.mean(np.minimum(d, 40.0)))

    best = None
    step = np.array([0.05, 0.05, 2.0, 0.03, 0.3 * k, 0.3 * k])     # начальные шаги: масштаб, поворот°, перекос, сдвиг 0,3 м
    for s0 in (0.9, 1.0, 1.1):
        x0 = np.array([s0, s0, 0, 0, 0, 0])
        simplex = np.vstack([x0] + [x0 + np.eye(6)[i] * step[i] for i in range(6)])
        r = optimize.minimize(cost, x0, method="Nelder-Mead",
                              options={"maxiter": 4000, "xatol": 1e-3, "fatol": 1e-4, "initial_simplex": simplex})
        if best is None or r.fun < best.fun: best = r
    A, t = mat(best.x)
    # выпрямляем: пиксель опоры (x) берётся из генерации в точке A(x-c)+c+t
    Ai = A
    off = c + t - A @ c
    out = g.transform(g.size, Image.AFFINE, (Ai[0, 0], Ai[0, 1], off[0], Ai[1, 0], Ai[1, 1], off[1]), Image.BICUBIC,
                      fillcolor=tiles.ROCK)
    dst = pathlib.Path(outdir) / pathlib.Path(path).name
    base = cost([1, 1, 0, 0, 0, 0])
    if base - best.fun < 0.015 * k:    # подгонка почти ничего не дала — берём генерацию как есть (не искажаем зря)
        out = g; best.x[:] = [1, 1, 0, 0, 0, 0]; best.fun = base
    out.save(dst)
    return best.x, cost([1, 1, 0, 0, 0, 0]) / k, best.fun / k, dst


if __name__ == "__main__":
    src, outdir = sys.argv[1], sys.argv[2]
    pathlib.Path(outdir).mkdir(parents=True, exist_ok=True)
    for p in sorted(pathlib.Path(src).glob("LK-*_*.png")):
        if p.stem.endswith("_check"): continue
        name = p.stem.split("_", 2)[2]
        if name not in META: continue
        x, before, after, dst = fit(p, name, outdir)
        k_ = tiles.to_px(META[name])[1]
        print(f"{name}: средний отход контура {before:.2f} м → {after:.2f} м; масштаб {x[0]:.3f}×{x[1]:.3f}, "
              f"поворот {x[2]:.1f}°, сдвиг {x[4]/k_:.2f}, {x[5]/k_:.2f} м", tiles.score(dst, name, META[name]))
