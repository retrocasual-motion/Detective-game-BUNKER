"""Рельеф итоговых половин 51/42 и просмотр под лампой (как assemble.py: лампа сверху слева, низко).

Высота листа и рваного края — из t1f_*_height (та же линия разрыва, что у итоговых половин).
У обгоревшей 42 сверху: коробление у горелой кромки (край приподнят), волна прогретой бумаги
по карте обугливания (burn_t_sheet), трещины угля — по тёмным тонким линиям самого кадра.

python -P -X utf8 sheet51/relief_halves.py <папка 51> <папка карты обгорания 42>
Выход в <папка 51>/final: 51_half_{51,42_burnt}_{height,normal,lit}.png
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from assemble import normal_map  # noqa: E402

K = 7.5619          # px/мм
STRENGTH = 6.0      # relief_strength рецепта 51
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
        rgba = cv2.imread(os.path.join(fin, src), cv2.IMREAD_UNCHANGED)
        h = rd16(os.path.join(d51, hsrc)) * 2 - 1
        if half == '42':
            h = h + burn_relief(rgba, rd16(os.path.join(dburn, 'burn_t_sheet.png')))
        h = np.where(rgba[..., 3] > 0, h, 0).astype(np.float32)
        save(os.path.join(fin, src[:-4]), rgba[..., :3], rgba[..., 3], h)
        print(half, 'высота', round(float(h.min()), 3), round(float(h.max()), 3))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
