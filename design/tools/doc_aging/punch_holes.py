"""Два отверстия дырокола по настоящему скану (автор 11.12: «просто 2 дырки на документе»).

Форма и край отверстия — из скана Texturelabs Paper 161 (TL-161, бесплатно, коммерческое ок): чуть неровный круг,
мелкие волокна по кромке, светлый срез; тёмного кольца вокруг нет (его рисовал прежний proc:punch — «странно»).
Положение — ISO 838: Ø 6 мм, центры 80 мм друг от друга, 12 мм от левого края, симметрично середине листа.

  python -P -E -X utf8 punch_holes.py <готовый лист .png> <выход .png> [--src TL-161.jpg] [--seed 1]

Берёт рядом лежащие <лист>_height.png и _normal.png. Пишет:
  <выход>.png — RGBA, отверстие прозрачно (игра видит сквозь лист стол/папку);
  <выход>_height.png — 16 бит, кромка чуть выше (срез дырокола даёт заусенец), в дыре — 0.5;
  <выход>_normal.png; <выход>_on_desk.jpg — просмотр поверх тёмного стола.
"""
import argparse, json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from assemble import normal_map  # noqa: E402

TL161 = 'E:/Projects/bunker-media/references/traces/incoming/texturelabs/Texturelabs_Paper_161L.jpg'


def hole_templates(src):
    """Вырезки двух отверстий скана: (маска дыры 0..1, светлота кромки) в квадрате вокруг центра."""
    a = cv2.imread(src); g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
    m = (g[:, 20:600] < 60).astype(np.uint8)
    n, _, st, c = cv2.connectedComponentsWithStats(m)
    out = []
    for i in range(1, n):
        if 5000 < st[i, 4] < 30000:
            cx, cy = int(c[i][0]) + 20, int(c[i][1]); r = 100
            crop = g[cy - r:cy + r, cx - r:cx + r]
            paper = np.median(crop[crop > 120])
            hole = np.clip((paper * 0.55 - crop) / (paper * 0.35), 0, 1)          # 1 — дыра (чёрный фон скана)
            rim = np.clip((crop - paper) / 25.0, 0, 1) * (1 - hole)                # светлый срез и волокна
            d = 2 * np.sqrt(st[i, 4] / np.pi)
            out.append((hole, rim, d))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sheet'); ap.add_argument('out')
    ap.add_argument('--src', default=TL161); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--relief', type=float, default=6.0)   # как nb3.relief рецепта
    ap.add_argument('--x', type=float, default=12.0)       # мм от левого края до центров
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    base = os.path.splitext(a.sheet)[0]; ob = os.path.splitext(a.out)[0]
    col = cv2.imread(a.sheet); h, w = col.shape[:2]
    hgt = cv2.imread(base + '_height.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535.0
    k = w / 210.0                                        # пикселей в мм
    alpha = np.ones((h, w), np.float32); rimall = np.zeros((h, w), np.float32)
    tpl = hole_templates(a.src)
    pos = []
    for j, dy in enumerate((-40, 40)):
        hole, rim, d = tpl[j % len(tpl)]
        s = 6.0 * k / d                                  # скан → Ø 6 мм
        size = int(round(hole.shape[0] * s)) | 1
        hz = cv2.resize(hole, (size, size), interpolation=cv2.INTER_AREA)
        rz = cv2.resize(rim, (size, size), interpolation=cv2.INTER_AREA)
        ang = rng.uniform(0, 360)
        M = cv2.getRotationMatrix2D((size / 2, size / 2), ang, 1.0)
        hz = cv2.warpAffine(hz, M, (size, size)); rz = cv2.warpAffine(rz, M, (size, size))
        cx = a.x * k + rng.uniform(-0.6, 0.6) * k
        cy = h / 2 + dy * k + rng.uniform(-0.5, 0.5) * k
        x0, y0 = int(round(cx - size / 2)), int(round(cy - size / 2))
        sl = (slice(y0, y0 + size), slice(x0, x0 + size))
        alpha[sl] = np.minimum(alpha[sl], 1 - hz)
        rimall[sl] = np.maximum(rimall[sl], rz)
        pos.append([round(cx / k, 2), round(cy / k, 2)])
    # цвет: светлый срез по кромке (как на скане), бумага вокруг не темнеет
    colf = col.astype(np.float32)
    colf = colf + (255 - colf) * (0.35 * rimall)[..., None]
    # рельеф: кромка чуть приподнята (заусенец), в дыре — ровно
    edge = cv2.GaussianBlur((alpha < 0.5).astype(np.float32), (0, 0), 0.8 * k) * (alpha > 0.5)
    hgt = hgt + 0.004 * edge
    hgt[alpha < 0.5] = 0.5
    rgba = np.dstack([np.clip(colf, 0, 255).astype(np.uint8), (alpha * 255).astype(np.uint8)])
    cv2.imwrite(ob + '.png', rgba)
    cv2.imwrite(ob + '_height.png', (np.clip(hgt, 0, 1) * 65535).astype(np.uint16))
    n = normal_map(hgt, a.relief)
    cv2.imwrite(ob + '_normal.png', cv2.cvtColor(((n * 0.5 + 0.5) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR))
    desk = np.full((h, w, 3), (38, 52, 70), np.float32)  # тёмное дерево — просмотр, не ассет
    view = colf * alpha[..., None] + desk * (1 - alpha[..., None])
    cv2.imwrite(ob + '_on_desk.jpg', np.clip(view, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(json.dumps({'out': ob + '.png', 'holes_mm': pos, 'diam_mm': 6.0}, ensure_ascii=False))


if __name__ == '__main__':
    main()
