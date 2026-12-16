"""Схема 39-2 на полке шкафа: 8 коробок вразнобой (0417 ×3, 0418 ×5). z-буфер, грани — из box_art.py.
python shelf_layout.py IN_DIR OUT.jpg  (IN_DIR — где art_*.png). Рядом пишет OUT.json с углами граней."""
import sys, json
import numpy as np, cv2
from PIL import Image
D = sys.argv[1]; OUT = sys.argv[2]
A = {n: np.asarray(Image.open(f"{D}/art_{n}.png").convert("RGB")).astype(np.float32) for n in ("back", "front", "real", "fake")}
blank = A["fake"].copy(); blank[400:720] = (250, 250, 246)
white = np.full((800, 1100, 3), 248, np.float32); dark = np.full((800, 1100, 3), 62, np.float32)
CW, CH = 2400, 1600
C = np.array([2, -64, 40.]); P = np.array([2, 15, 9.]); FL = 2720
n = (P - C) / np.linalg.norm(P - C); R = np.cross(n, [0, 0, 1]); R /= np.linalg.norm(R); U = np.cross(R, n)
cx, cy = CW / 2, CH / 2; bg = None
if len(sys.argv) > 3:  # ракурс общего вида 39-1: поза — по четырём углам полки на вырезке 2336 × 1752 (вырезка — argv[3])
    bg = np.asarray(Image.open(sys.argv[3]).convert("RGB")).astype(np.float32); CH, CW = bg.shape[:2]
    z = CW / 1200; FL = 12 / 23.6 * 4272 * z; cx, cy = (2136 - 2540) * z, (1424 - 1290) * z
    LEN, DEP = 76, 46
    I = np.float32([(470, 950), (1190, 950), (2115, 1515), (1092, 1515)]) * (2336 / 2212)
    H_ = cv2.getPerspectiveTransform(np.float32([(0, 0), (0, DEP), (LEN, DEP), (LEN, 0)]), I)
    Ki = np.array([[1 / FL, 0, -cx / FL], [0, 1 / FL, -cy / FL], [0, 0, 1]]); G = Ki @ H_
    l1, l2 = np.linalg.norm(G[:, 0]), np.linalg.norm(G[:, 1]); print("масштабы длины и глубины", l1, l2)
    r1 = G[:, 0] / l1; r2 = G[:, 1] / l2; r2 -= r1 * (r1 @ r2); r2 /= np.linalg.norm(r2)
    Rm = np.stack([r1, r2, np.cross(r1, r2)], 1); t = G[:, 2] / ((l1 + l2) / 2)
    if t[2] < 0: t = -t; Rm = Rm @ np.diag([-1, -1, 1])
    C = -Rm.T @ t + np.array([-41, 0, 0]); n = Rm.T @ [0, 0, 1.]; R = Rm.T @ [1., 0, 0]; U = -(Rm.T @ [0, 1., 0]); print("камера", C)
cv = np.full((CH, CW, 3), (150, 138, 112), np.float32); 
if bg is not None: cv = bg.copy()
ids = np.zeros((CH, CW), np.uint8); zb = np.full((CH, CW), 1e9, np.float32)
yy, xx = np.mgrid[:CH, :CW].astype(np.float32)
ray = n + ((xx - cx) / FL)[..., None] * R - ((yy - cy) / FL)[..., None] * U
pr = lambda p: (lambda q: [cx + FL * (q @ R) / (q @ n), cy - FL * (q @ U) / (q @ n)])(np.asarray(p, float) - C)
faces = []


def quad(tex, Q, s, name=None):
    """Q: TL,TR,BR,BL в мире."""
    Q = np.asarray(Q, float); N = np.cross(Q[1] - Q[0], Q[3] - Q[0]); N /= np.linalg.norm(N)
    t = ((Q[0] - C) @ N) / (ray @ N)
    q = np.float32([pr(p) for p in Q]); h, w = tex.shape[:2]
    a = cv2.resize(tex, (max(2, w // 2), max(2, h // 2)), interpolation=cv2.INTER_AREA); h, w = a.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q)
    m = np.zeros((CH, CW), np.uint8); cv2.fillConvexPoly(m, np.int32(np.round(q)), 1); m = m > 0
    b = cv2.warpPerspective(a, M, (CW, CH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    v = m & (t > 0) & (t < zb - 1e-3)
    cv[v] = (b * s)[v]; zb[v] = t[v]
    faces.append(dict(name=name or f"_{len(faces)}", quad=q.tolist(), mirror=[pr(p * [1, 1, -1]) for p in Q])); ids[v] = len(faces)  # карта видимости граней


def box(i, pos, rot, side, end, pose="up", lid=None):
    """pose: up — стоит; flat — лежит задней/лицевой гранью вверх, крышкой вправо; mouth — лежит, крышкой к нам."""
    w, d, h = 5.5, 4, 14
    L = {"up": lambda x, y, z: (x, y, z), "flat": lambda x, y, z: (z - 7, -x, 4 - y),
         "mouth": lambda x, y, z: (x, 7 - z, y + 4)}[pose]
    c, s = np.cos(rot), np.sin(rot)
    def T(x, y, z):
        x, y, z = L(x, y, z); return np.array([pos[0] + x * c - y * s, pos[1] + x * s + y * c, pos[2] + z])
    F = {"side": ([T(-w, -d, h), T(w, -d, h), T(w, -d, 0), T(-w, -d, 0)], side),
         "far": ([T(w, d, h), T(-w, d, h), T(-w, d, 0), T(w, d, 0)], A["front"] if side is A["back"] else A["back"]),
         "end": ([T(w, -d, h), T(w, d, h), T(w, d, 0), T(w, -d, 0)], end),
         "end2": ([T(-w, d, h), T(-w, -d, h), T(-w, -d, 0), T(-w, d, 0)], blank),
         "top": ([T(-w, d, h), T(w, d, h), T(w, -d, h), T(-w, -d, h)], dark if lid == "open" else white),
         "bot": ([T(-w, -d, 0), T(w, -d, 0), T(w, d, 0), T(-w, d, 0)], white)}
    for k, (Q, tex) in F.items():
        N = np.cross(np.array(Q[1]) - Q[0], np.array(Q[3]) - Q[0])
        mid = np.mean(Q, 0)
        if N @ (mid - C) < 0: continue  # грань от камеры (порядок углов по часовой)
        out = -N / np.linalg.norm(N)
        s_ = .60 + .40 * max(0, out @ np.array([-.35, -.55, .76]))
        quad(tex, Q, s_, f"{i}:{k}")
    if lid == "open":
        if pose == "mouth": quad(white, [T(-w, d, h), T(w, d, h), T(w, d + 5.5, h + 5), T(-w, d + 5.5, h + 5)], .9)
        else: quad(white, [T(-w, d + 2, h + 7.5), T(w, d + 2, h + 7.5), T(w, d, h), T(-w, d, h)], .9)


# шкаф: задняя стенка, полка, левая стойка
if bg is None:
    quad(np.full((10, 10, 3), (176, 162, 132), np.float32), [(-40, 38, 45), (60, 38, 45), (60, 38, 0), (-40, 38, 0)], 1)
    quad(np.full((10, 10, 3), (120, 122, 104), np.float32), [(-40, 38, 0), (60, 38, 0), (60, 0, 0), (-40, 0, 0)], 1)
    quad(np.full((10, 10, 3), (30, 44, 40), np.float32), [(-40, 0, 0), (60, 0, 0), (60, 0, -1), (-40, 0, -1)], 1)
    quad(np.full((10, 10, 3), (190, 188, 180), np.float32), [(-39.5, 0, 45), (-39.5, 4, 45), (-39.5, 4, -14), (-39.5, 0, -14)], .8)
    quad(np.full((10, 10, 3), (190, 188, 180), np.float32), [(-45, 0, 45), (-39.5, 0, 45), (-39.5, 0, -14), (-45, 0, -14)], 1)
B, Fr, Re, Fa = A["back"], A["front"], A["real"], A["fake"]
box("17a", (-18.5, 10, 0), -.62, B, Fa)                     # 0417 вскрыта, спереди слева
box("17b", (-30, 26, 0), -1.30, Fr, Fa)                      # 0417 целая
box("17c", (-11.5, 29.5, 0), -1.66, Fr, Fa)                  # 0417 целая
box("18a", (23.5, 10, 0), -.86, B, Re)                       # 0418 вскрыта, спереди справа
box("18b", (2.5, 30.5, 0), .10, Fr, Re)                      # 0418 целая, лицом
box("18c", (15.5, 29.5, 0), -1.45, B, Re)                    # 0418 целая, торцом
box("18d", (9, 30, 14), .13, Fr, Re, pose="flat")            # 0418 целая, лежит сверху
box("18e", (3, 13, 0), .30, B, Re, pose="mouth", lid="open") # 0418 пустая, на боку
Image.fromarray(cv.clip(0, 255).astype(np.uint8)).save(OUT, quality=94)
json.dump(faces, open(OUT.rsplit(".", 1)[0] + ".json", "w"))
Image.fromarray(ids).save(OUT.rsplit(".", 1)[0] + "_ids.png")  # номер грани в json + 1
