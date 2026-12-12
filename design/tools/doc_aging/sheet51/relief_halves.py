"""Рельеф итоговых половин 51/42 и просмотр под лампой (как assemble.py: лампа сверху слева, низко).

Высота листа и рваного края — из t1f_*_height (та же линия разрыва, что у итоговых половин).
У обгоревшей 42 сверху: коробление у горелой кромки (край приподнят), волна прогретой бумаги
по карте обугливания (burn_t_sheet), трещины угля — по тёмным тонким линиям самого кадра.

Зерно бумаги ×GRAIN (автор 10.12, проверка в 3D: «текстура бумаги еле видна — поднять на 40 %»): у цвета — мелкая
полоса (σ < 6 px, перепады до ±6 %) только по чистой бумаге (без текста, подписей, угля и нагара), у рельефа — волокно
(σ < 6 px) дальше 1 мм от края. Цвет до правки — в final/_src/ (копируется один раз), скрипт читает оттуда.

python -P -X utf8 sheet51/relief_halves.py <папка 51> <папка карты обгорания 42>
Выход в <папка 51>/final: 51_half_{51,42_burnt}.png (зерно), _{height,normal,lit}.png
"""
import shutil
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from assemble import normal_map  # noqa: E402

K = 7.5619          # px/мм
STRENGTH = 6.0      # relief_strength рецепта 51
GRAIN = 1.4         # зерно бумаги (автор 10.12: +40 %)
L = np.array([-0.55, -0.55, 0.63], np.float32); L /= np.linalg.norm(L)


def rd16(p):
    return cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535


def noise(h, w, cell, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    return cv2.resize(g, (w + 3 * cell, h + 3 * cell), interpolation=cv2.INTER_CUBIC)[:h, :w]


def burn_relief(rgba, tmap):
    H, W = rgba.shape[:2]
    a = rgba[..., 3] / 255.0
    paper = (a > 0.5).astype(np.uint8)
    d = cv2.distanceTransform(paper, cv2.DIST_L2, 5) / K                      # мм до горелой (или рваной) кромки
    t = np.clip(tmap, 0, 1)
    burnt = (t > 0.5).astype(np.float32)                                      # горелая кромка, не рваный край к 51
    edge = cv2.GaussianBlur(burnt, (0, 0), 1.5 * K)
    curl = edge * (0.5 * np.exp(-d / 2.0)                                     # кромка поднята (коробится)
                   + (noise(H, W, max(2, int(0.5 * K)), 13) - 0.5) * 0.25 * np.exp(-d / 0.8))   # и крошится
    inner = np.clip((d - 2.0) / 2.5, 0, 1)                                    # у самой кромки — только подъём края
    inner = inner * inner * (3 - 2 * inner)
    heat = cv2.GaussianBlur(np.clip(t * 1.6, 0, 1), (0, 0), 4 * K)            # плавно, без контура зон
    wave = (noise(H, W, int(9 * K), 7) - 0.5) * 0.16 * heat                   # прогретая бумага волной
    g = cv2.cvtColor(rgba[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    hp = cv2.GaussianBlur(g, (0, 0), 0.25 * K) - cv2.GaussianBlur(g, (0, 0), 1.2 * K)
    core = ((t > 0.75) & (d > 4.5)).astype(np.uint8)                          # уголь внутри, не нагар у кромки
    core = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(3 * K),) * 2))
    char = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 0.8 * K) * inner
    crack = np.clip(hp, -0.15, 0.15) * 1.6 * char                             # тёмная трещина — впадина
    rough = (noise(H, W, max(2, int(0.35 * K)), 11) - 0.5) * 0.05 * char      # уголь шершавый
    return curl + wave + crack + rough


def grain_colour(bgr, alpha, tmap=None):
    """мелкое зерно чистой бумаги ×GRAIN; текст, подписи, уголь и нагар — как были"""
    x = bgr.astype(np.float32) / 255
    g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)
    keep = (g < 0.75).astype(np.uint8)                                        # буквы, линии, подписи, уголь
    if tmap is not None:
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        keep |= ((tmap > 0.6) | (hsv[..., 1] > 60)).astype(np.uint8)           # уголь, нагар и бурый переход
    paper = (alpha > 250) & (cv2.dilate(keep, np.ones((9, 9), np.uint8)) == 0)
    paper = (cv2.distanceTransform((alpha > 250).astype(np.uint8), cv2.DIST_L2, 5) > K) & paper
    w = cv2.GaussianBlur(paper.astype(np.float32), (0, 0), 2)[..., None]
    lo = cv2.GaussianBlur(x, (0, 0), 6); rel = x / np.maximum(lo, 1e-3) - 1
    small = np.clip(rel, -0.06, 0.06)
    y = np.clip(lo * (1 + small * GRAIN + (rel - small)), 0, 1)
    return ((x * (1 - w) + y * w) * 255 + 0.5).astype(np.uint8)


def grain_height(h, alpha):
    inside = cv2.distanceTransform((alpha > 0).astype(np.uint8), cv2.DIST_L2, 5) > K
    w = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 2)
    fib = h - cv2.GaussianBlur(h, (0, 0), 6)
    return h + fib * (GRAIN - 1) * w


def save(base, doc_bgr, alpha, h):
    cv2.imwrite(base + '_height.png', (np.clip(0.5 + h * 0.5, 0, 1) * 65535).astype(np.uint16))
    n = normal_map(h, STRENGTH)
    cv2.imwrite(base + '_normal.png', cv2.cvtColor(((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR))
    shade = np.clip(n @ L, 0, 1) / float(L[2])
    lit = np.clip(doc_bgr.astype(np.float32) / 255 * shade[..., None], 0, 1)
    cv2.imwrite(base + '_lit.png', np.dstack([(lit * 255 + 0.5).astype(np.uint8), alpha]))


def main(d51, dburn):
    fin = os.path.join(d51, 'final')
    for half, src, hsrc in (('51', '51_half_51.png', 't1f_51_height.png'), ('42', '51_half_42_burnt.png', 't1f_42_height.png')):
        os.makedirs(os.path.join(fin, '_src'), exist_ok=True)
        if not os.path.exists(os.path.join(fin, '_src', src)):                 # цвет до правки зерна — один раз
            shutil.copy2(os.path.join(fin, src), os.path.join(fin, '_src', src))
        rgba = cv2.imread(os.path.join(fin, '_src', src), cv2.IMREAD_UNCHANGED)
        h = grain_height(rd16(os.path.join(d51, hsrc)) * 2 - 1, rgba[..., 3])
        tmap = None
        if half == '42':
            tmap = rd16(os.path.join(dburn, 'burn_t_sheet.png'))
            h = h + burn_relief(rgba, tmap)
        rgba[..., :3] = grain_colour(rgba[..., :3], rgba[..., 3], tmap)
        cv2.imwrite(os.path.join(fin, src), rgba)
        h = np.where(rgba[..., 3] > 0, h, 0).astype(np.float32)
        save(os.path.join(fin, src[:-4]), rgba[..., :3], rgba[..., 3], h)
        print(half, 'высота', round(float(h.min()), 3), round(float(h.max()), 3))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
