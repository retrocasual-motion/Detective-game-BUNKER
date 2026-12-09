"""Автопроверка плитки до показа автору (08.12: «обязательно перепроверять себя — правки и принципы не игнорировать»).

Ловит то, что уже было отвергнуто и меряется числом. Плитка — вписанная по плану (fit_full.py), в пропорции опоры.
  python tile_check.py <плитка.png> <комната> [lamps=N] [zone=serv|work|live] [corridor=1]
Печатает строки «OK / СТОП: причина». СТОП — не показывать, чинить. Глазами всё равно: TILES_LOOK.md, раздел 5.

Пороги — по принятым плиткам 08.12 (Техническая NB, Узел связи NB, Шлюз H3, кухня, галерея).
"""
import sys, os, colorsys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tiles, local_eval as le

ZONE_HUE = {"serv": 60, "work": 186, "live": 41}     # #5f5f40, #1f5c63, #b08a3a
# свет пола: средняя яркость пола и «глубина» — перепад крупного света (5–95 перцентиль) к среднему
LIGHT = dict(mean=(85, 125), depth=(0.65, 1.05), depth_corridor=(0.45, 1.05), dim=30)
BALL_M = (0.2, 0.3)   # яркое ядро у стены: 0,2–0,3 м — смотреть глазами (шар или пятно настольной лампы на столе), >0,3 — шар
                      # (отвергнуто 08.12: 0,25 м у NB rd4, 0,35 м у старой H3; принятые плафоны 0,1–0,2 м)


def lamps(L, room, m, k):
    """Лампы: яркие пятна (L > 238) у стен. Возвращает [(x, y, диаметр_м, в_скале)]."""
    H, W = L.shape
    near = np.asarray(tiles.room_mask(room, m, 0.6, size=(W, H))) > 0
    floor_in = np.asarray(tiles.room_mask(room, m, 0, size=(W, H))) > 0
    inner = ndimage.binary_erosion(floor_in, iterations=int(0.6 * k))
    hot = ndimage.gaussian_filter(L, 1.5) > 238
    lab, n = ndimage.label(hot)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(xs) < (0.06 * k) ** 2: continue
        cx, cy = int(xs.mean()), int(ys.mean())
        if inner[cy, cx]: continue            # блик на предмете посреди комнаты — не лампа на стене
        d = 2 * np.sqrt(len(xs) / np.pi) / k
        out.append((cx, cy, round(d, 2), not near[cy, cx]))
    return out


def check(path, room, n_lamps=None, zone=None, corridor=False):
    m = le.META[room]
    a = np.asarray(Image.open(path).convert("RGB"), np.float32); H, W = a.shape[:2]
    k = W / m["w_m"]
    L = a @ np.array([.2126, .7152, .0722])
    res = []
    s = tiles.score(path, room, m)
    res.append(("контур по плану", s["edge"] >= 0.95 and s["off_m"] <= 0.1, f"edge {s['edge']}, off {s['off_m']} м"))
    # двери и разрывы — только подсказка: у принятых NB-плиток счётчик ошибается (серый проём, глухая дверь шлюза)
    res.append(("двери (смотри глазами)", None, f"тёмная доля проёма {s['door_ok']}, подозрительных разрывов {s['false_gaps']}"))
    lp = lamps(L, room, m, k)
    in_rock = [p for p in lp if p[3]]
    balls = [p for p in lp if p[2] > BALL_M[1]]
    maybe = [p for p in lp if BALL_M[0] < p[2] <= BALL_M[1]]
    if n_lamps is not None:
        res.append(("число ламп (смотри глазами)", None, f"ярких пятен у стен {len(lp)}, ламп по заданию {n_lamps}"))
    res.append(("лампы не в скале", not in_rock, f"{len(in_rock)} за стеной"))
    res.append(("не светящиеся шары", not balls, "ядра: " + ", ".join(f"{p[2]} м" for p in lp)))
    if maybe:
        res.append(("ядра 0,2–0,3 м (смотри глазами: шар или пятно на столе)", None,
                    "; ".join(f"x {p[0] / W:.2f}, y {p[1] / H:.2f}: {p[2]} м" for p in maybe)))
    fl = np.asarray(tiles.room_mask(room, m, 0, size=(W, H))) > 0
    fl = ndimage.binary_erosion(fl, iterations=int(0.3 * k))
    low = ndimage.gaussian_filter(L, 0.05 * W)[fl]
    mean, depth = float(L[fl].mean()), float((np.percentile(low, 95) - np.percentile(low, 5)) / low.mean())
    dim = float(np.percentile(low, 2))
    res.append(("яркость пола", LIGHT["mean"][0] <= mean <= LIGHT["mean"][1], f"{mean:.0f} (норма {LIGHT['mean']})"))
    dn = LIGHT["depth_corridor" if corridor else "depth"]
    res.append(("глубина света", dn[0] <= depth <= dn[1], f"{depth:.2f} (норма {dn}; меньше — плоско, больше — провалы)"))
    res.append(("углы не чёрные", dim >= LIGHT["dim"], f"тёмный край {dim:.0f} (не ниже {LIGHT['dim']})"))
    if zone:
        ring = (np.asarray(tiles.room_mask(room, m, 0.45, size=(W, H))) > 0) & ~(np.asarray(tiles.room_mask(room, m, 0, size=(W, H))) > 0)
        px = a[ring] / 255
        hsv = np.array([colorsys.rgb_to_hsv(*p) for p in px[:: max(1, len(px) // 20000)]])
        t = ZONE_HUE[zone]
        h = hsv[:, 0] * 360
        sel = (hsv[:, 1] > 0.18) & (hsv[:, 2] > 0.15) & (np.abs((h - t + 180) % 360 - 180) < 35)
        if sel.sum() > 50:
            med = float(np.median(h[sel])); sat = float(np.median(hsv[sel, 1]))
            res.append(("цвет зоны (подсказка)", None,
                        f"тон {med:.0f}° (цель {t}°), насыщенность {sat:.2f}"))
        else:
            res.append(("цвет зоны (подсказка)", None, "цвета зоны на срезе стен почти не видно"))
    return res


if __name__ == "__main__":
    p, room = sys.argv[1:3]
    opt = dict(x.split("=", 1) for x in sys.argv[3:] if "=" in x)
    r = check(p, room, int(opt["lamps"]) if "lamps" in opt else None, opt.get("zone"), opt.get("corridor") == "1")
    for name, ok, info in r:
        print({True: "OK   ", False: "СТОП ", None: "     "}[ok] + f"{name}: {info}")
    print("ИТОГ:", "числа в норме — дальше глазами по TILES_LOOK.md, раздел 5" if all(ok is not False for _, ok, _ in r)
          else "не показывать — чинить")
