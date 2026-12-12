"""След от снятого кольца (A-277) на безымянном левой руки Леи: накладывается на готовый кусок по движению руки.

python ring_mark.py <вход.mp4> <выход.mp4> <кусок> [сила]   — кусок: P1 P2 P3a P3b P4 P5
Полоска: кожа светлее и менее розовая, по краям — узкая вмятина. Пока рука в жесте (смаз, ладонь к зрителю),
полоски нет; как только рука опустилась — она уже на пальце (GESTURE: палец ведётся покадрово назад от спокойной позы).
"""
import subprocess, sys
import cv2, numpy as np
FF = "C:/Program Files/Shutter Encoder/app/Library/ffmpeg.exe"
# опорный кадр (с) и дуга полоски в нём: левый край, верх, правый край пальца (1080p)
ARC = {"P1": (1.0, (1264, 755), (1276, 750), (1286.5, 757)),
       "P2": (0.5, (1264, 754), (1275, 750), (1286.5, 757)),
       "P3a": (0.5, (1263.5, 754), (1275, 750), (1286.5, 757)),
       "P3b": (5.0, (1264.5, 752), (1275, 747.5), (1287, 755)),
       "P4": (1.0, (1262.5, 752), (1273, 748), (1285, 756)),
       "P5": (0.5, (1263.5, 753), (1275, 749), (1286.5, 756))}
# жест: (последний спокойный кадр, кадр смаза при подъёме, первый кадр опустившейся руки, первый спокойный кадр)
GESTURE = {"P2": (32, 35, 50, 71), "P5": (23, 26, 41, 62)}
X0, Y0, X1, Y1 = 1180, 710, 1310, 830          # зона руки, по которой ищем движение
CC0, CC1 = .86, .93                            # сходство пальца с опорным: ниже CC0 полоски нет
K = 4                                          # полоску рисуем крупнее и уменьшаем


def band(shape, l, c, r, half):
    """Маска дуги полушириной half: мягкие края по пикселю."""
    h, w = shape
    b = np.array(c) * 2 - (np.array(l) + np.array(r)) / 2
    t = np.linspace(0, 1, 200)[:, None]
    pts = (1 - t) ** 2 * np.array(l) + 2 * t * (1 - t) * b + t ** 2 * np.array(r)
    m = np.full((h * K, w * K), 255, np.uint8)
    cv2.polylines(m, [np.int32(np.round((pts - [X0, Y0] + .5) * K))], False, 0, 1)
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5) / K
    return cv2.resize(d, (w, h), interpolation=cv2.INTER_AREA)


def masks(arc):
    _, l, c, r = arc
    d = band((Y1 - Y0, X1 - X0), l, c, r, 0)
    core = 1 / (1 + np.exp(np.clip((d - 2.2) / .55, -30, 30)))  # сама полоска, ~4,4 px, мягкий край
    edge = np.exp(-((d - 3.3) / .9) ** 2)                # едва заметная вмятина по краям
    return core.astype(np.float32), edge.astype(np.float32)


def follow(f0, f1, M, arc):
    """Сдвиг-поворот-масштаб пальца у полоски от кадра f0 к f1 (плотный поток по коже вокруг дуги)."""
    P = 40; S = 3
    c = [cv2.resize(cv2.cvtColor(f[Y0 - P:Y1 + P, X0 - P:X1 + P], cv2.COLOR_BGR2GRAY), None, fx=S, fy=S,
                    interpolation=cv2.INTER_CUBIC) for f in (f0, f1)]
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl = dis.calc(c[0], c[1], None)
    mid = np.mean(np.float32(arc[1:]), 0) - [X0, Y0] + [0, 4]
    gx, gy = np.meshgrid(np.linspace(-10, 10, 15), np.linspace(-7, 14, 15))
    p = np.stack([gx.ravel(), gy.ravel()], 1) + mid; p = p @ M[:, :2].T + M[:, 2]
    q = np.round((p + P) * S).astype(int); q = np.clip(q, 0, [fl.shape[1] - 1, fl.shape[0] - 1])
    d = fl[q[:, 1], q[:, 0]] / S
    A, _ = cv2.estimateAffinePartial2D(np.float32(p), np.float32(p + d), method=cv2.RANSAC, ransacReprojThreshold=.6)
    A = np.vstack([A, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]])
    return np.float32(A[:2])


def main(src, dst, piece, power=1.0):
    arc = ARC[piece]
    cap = cv2.VideoCapture(src); fps = cap.get(5); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    ref = fr[int(arc[0] * fps)][Y0:Y1, X0:X1]; gr = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
    core, edge = masks(arc)
    skin = cv2.cvtColor(ref, cv2.COLOR_BGR2LAB).astype(np.float32)
    ok = ((skin[..., 0] > 150) & (skin[..., 1] > 133)).astype(np.float32)   # не залезать на щель и стену
    ok = cv2.GaussianBlur(cv2.erode(ok, np.ones((2, 2))), (0, 0), .7)
    core, edge = core * ok, edge * ok
    # движение ищем по безымянному и соседним пальцам: грубо — сдвигом, точно — ECC; обе стороны от опорного кадра
    fx0, fy0, fx1, fy1 = 62, 22, 122, 78                  # окно пальца внутри зоны руки
    tpl = gr[fy0:fy1, fx0:fx1]; n0 = int(arc[0] * fps); al = [0.0] * len(fr); Ms = [np.eye(2, 3, dtype=np.float32)] * len(fr)
    crit = (3, 80, 1e-5); PAD = 60
    for i, f in enumerate(fr):
        g = cv2.cvtColor(f[Y0 - PAD:Y1 + PAD, X0 - PAD:X1 + PAD], cv2.COLOR_BGR2GRAY)
        m = cv2.matchTemplate(g, tpl, cv2.TM_CCOEFF_NORMED); _, v, _, (mx, my) = cv2.minMaxLoc(m)
        M = np.float32([[1, 0, mx], [0, 1, my]])          # окно пальца -> кадр с полями
        try:
            cc, M = cv2.findTransformECC(tpl, g, M, cv2.MOTION_AFFINE, crit, None, 3)
        except cv2.error:
            cc = 0
        if cc > .8 and abs(np.linalg.det(M[:, :2]) - 1) < .35:
            A = M[:, :2]; t = M[:, 2] - A @ [fx0, fy0] - PAD
            Ms[i] = np.float32(np.column_stack([A, t])); al[i] = float(np.clip((cc - CC0) / (CC1 - CC0), 0, 1))
    al = np.float32(al)
    if piece in GESTURE:
        up0, up1, dn0, dn1 = GESTURE[piece]
        al[up1:dn0] = 0
        for start, stop in ((up0, up1 - 1), (dn1, dn0)):   # вперёд до смаза и назад до опускания
            st = 1 if stop > start else -1
            for i in range(start, stop, st):
                Ms[i + st] = follow(fr[i], fr[i + st], Ms[i], arc); al[i + st] = 1
        al[up1 - 1] = .6; al[dn0] = .6                    # крайние кадры смазаны движением
    if len(sys.argv) > 5: print(np.round(al[::6], 2).tolist())
    h, w = fr[0].shape[:2]
    pr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "24",
                           "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a", "-vf",
                           "scale=flags=accurate_rnd+full_chroma_int+bicubic", "-c:v", "libx264", "-crf", "13",
                           "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], stdin=subprocess.PIPE)
    for f, a, M in zip(fr, al, Ms):
        if a > .01:
            wh = (X1 - X0, Y1 - Y0)
            c = cv2.warpAffine(core, M, wh, flags=cv2.INTER_CUBIC) * a * power
            e = cv2.warpAffine(edge, M, wh, flags=cv2.INTER_CUBIC) * a * power
            lab = cv2.cvtColor(f[Y0:Y1, X0:X1], cv2.COLOR_BGR2LAB)
            sk = ((lab[..., 0] > 145) & (lab[..., 1] > 132)).astype(np.float32)
            sk = cv2.GaussianBlur(cv2.erode(sk, np.ones((2, 2))), (0, 0), .7); c *= sk; e *= sk
            z = cv2.cvtColor(f[Y0:Y1, X0:X1].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
            z[..., 0] += 3.0 * c - 1.6 * e
            z[..., 1] += -4.5 * c + 1.0 * e
            z[..., 2] += -2.5 * c + .5 * e
            f[Y0:Y1, X0:X1] = np.clip(cv2.cvtColor(z, cv2.COLOR_LAB2BGR) * 255 + .5, 0, 255).astype(np.uint8)
        pr.stdin.write(f.tobytes())
    pr.stdin.close(); pr.wait()
    print(piece, "полоска видна в", round(float((al > .5).mean()) * 100), "% кадров;",
          "гаснет:", " ".join(f"{i / fps:.2f}" for i in range(1, len(al)) if (al[i] > .5) != (al[i - 1] > .5)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 1.4)
