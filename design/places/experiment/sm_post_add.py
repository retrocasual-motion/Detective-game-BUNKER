"""Правка NB3 по красной рамке → запись в sm/post_<lvl>.json (координаты мира).
Зона вклейки = рамка ∪ область, где правка заметно отличается от входа (NB3 иногда выносит вещь за рамку).
Вход: sm/redbox/jobs.json (name, lvl, x, y, box на холсте 150 px/м), sm/redbox/<name>_in.png, <name>_out.jpg.
python sm_post_add.py RB-Z2 [RB-Z4=<картинка правки> …]
11.12: правка любой модели (NB3, локальная H3) сначала подгоняется к входу аффинно по нетронутой части (H3 отдаёт
другие пропорции кадра), затем тон правки сводится к входу по кольцу вокруг зоны; результат — sm/<name>_out.jpg."""
import sys, json
from pathlib import Path
import cv2, numpy as np
SM = Path("E:/Projects/bunker-media/places/experiment/sm"); RB = SM / "redbox"
jobs = {j["name"]: j for j in json.load(open(RB / "jobs.json"))}
def align(a, b, keep):
    """аффинная подгонка b к a по точкам keep (вне правки)"""
    g = lambda x: cv2.GaussianBlur(cv2.cvtColor(x.astype(np.uint8), cv2.COLOR_BGR2GRAY), (0, 0), 1.5).astype(np.float32)
    wm = np.eye(2, 3, dtype=np.float32)
    try:
        _, wm = cv2.findTransformECC(g(a), g(b), wm, cv2.MOTION_AFFINE,
                                     (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), keep.astype(np.uint8), 5)
    except cv2.error as e:
        print("  подгонка не сошлась:", e)
    return cv2.warpAffine(b, wm, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_REPLICATE), wm


for arg in sys.argv[1:]:
    name, src = (arg.split("=", 1) + [None])[:2]
    j = jobs[name]; st = json.load(open(SM / f"stitch_{j['lvl']}.json"))
    a = cv2.imread(str(RB / f"{name}_in.png")).astype(np.float32); h, w = a.shape[:2]
    b0 = cv2.imread(src or str(RB / f"{name}_out.jpg"))
    b = cv2.resize(b0, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
    x0_, y0_, x1_, y1_ = j["box"]; keep = np.ones((h, w), bool); keep[max(0, y0_ - 60):y1_ + 60, max(0, x0_ - 60):x1_ + 60] = False
    keep &= ~((a[..., 2] > 200) & (a[..., 1] < 60) & (a[..., 0] < 60))
    b, wm = align(a, b, keep)
    print(name, "подгонка", np.round(wm, 3).tolist())
    d = np.abs(cv2.GaussianBlur(a, (0, 0), 3) - cv2.GaussianBlur(b, (0, 0), 3)).max(-1)
    red = (a[..., 2] > 200) & (a[..., 1] < 60) & (a[..., 0] < 60)
    red = cv2.dilate(red.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    m = cv2.morphologyEx(((d > 25) & ~red).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    bx0, by0, bx1, by1 = j["box"]
    lim = np.zeros_like(m); lim[max(0, by0 - 200):by1 + 200, max(0, bx0 - 200):bx1 + 200] = 1; m &= lim   # не дальше 1,3 м от рамки
    ys, xs = np.nonzero(m)
    if len(xs):
        bx0, by0, bx1, by1 = min(bx0, xs.min()), min(by0, ys.min()), max(bx1, xs.max()), max(by1, ys.max())
    p = 14; box = [int(max(0, bx0 - p)), int(max(0, by0 - p)), int(min(w, bx1 + p)), int(min(h, by1 + p))]
    zone = np.zeros((h, w), np.uint8); zone[box[1]:box[3], box[0]:box[2]] = 1
    ring = (cv2.dilate(zone, np.ones((61, 61), np.uint8)) > 0) & ~(zone > 0)
    gain = (a[ring].astype(np.float64).mean(0) + 1) / (b[ring].astype(np.float64).mean(0) + 1)
    b = np.clip(b * gain.astype(np.float32)[None, None, :], 0, 255)
    print("  тон ×", np.round(gain, 3).tolist())
    out_far = np.abs(cv2.GaussianBlur(a, (0, 0), 3) - cv2.GaussianBlur(b, (0, 0), 3)).max(-1)[~cv2.dilate(m, np.ones((41, 41), np.uint8)).astype(bool)].mean()
    cv2.imwrite(str(SM / f"{name}_out.jpg"), cv2.resize(b.astype(np.uint8), (b0.shape[1], b0.shape[0]), interpolation=cv2.INTER_CUBIC), [cv2.IMWRITE_JPEG_QUALITY, 95])
    pj = SM / f"post_{j['lvl']}.json"
    L = json.load(open(pj, encoding="utf-8")) if pj.exists() else []
    L = [e for e in L if e["file"] != f"{name}_out.jpg"]
    L.append(dict(file=f"{name}_out.jpg", x=j["x"], y=j["y"], w=w, h=h, box=box, **({"room": j["room"]} if j.get("room") else {}),
                  wx=round(st["x0"] + j["x"] / 150, 4), wy=round(st["y1"] - j["y"] / 150, 4), px_per_m=150))
    json.dump(L, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(name, "зона", box, "сдвиг вне правки", round(float(out_far), 2))
