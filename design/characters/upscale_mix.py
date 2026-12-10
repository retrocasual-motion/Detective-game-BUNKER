"""Апскейл кадров роликов: смесь SeedVR2 (1:1) с исходником и листы проверки в 100 %.

Порядок (автор 09.12: «1:1, 60 %»):
1. SeedVR2 7B fp16 в режиме 1:1 (без уменьшения): `inference_cli.py upscale_v1/in --resolution 3072
   --max_resolution 5504 --batch_size 1 --color_correction lab --vae_encode_tiled --vae_decode_tiled`.
2. Этот скрипт: итог = исходник * (1 - k) + SeedVR2 * k, k = 0,6 → `upscale_v1/<имя>_up60.png` и `_1080`.
3. Листы проверки: лицо и примета (часы, след кольца, ручка, татуировка, пластырь) — 1 было / 2 стало, 100 %.

Запуск: python upscale_mix.py [k]
"""
import os
import sys

import cv2
import numpy as np

ROOT = 'E:/Projects/bunker-media/references/characters/upscale_v1'
PREVIEW = os.path.join(os.path.dirname(__file__), '..', '..', '.preview', 'upscale_v1')
K = float(sys.argv[1]) if len(sys.argv) > 1 else 0.6

# Центры участков проверки на кадре 5504 × 3072: лицо, примета.
SPOTS = {
    'AD_IS_M_1_c': [(2736, 480), (2120, 2520)],
    'DN_IS_M_v3': [(2736, 400), (3616, 2640)],
    'EM_IS_M_v2': [(2752, 560), (2592, 2096)],
    'GB_IS_M_solo2': [(2736, 528), (2400, 2448)],
    'GB_IS_W_solo2': [(2752, 568)],
    'KT_IS_M_v3': [(2752, 688), (3032, 2368)],
    'LE_IS_M_v5': [(2800, 576), (2800, 2216)],
    'LE_IS_W_v3': [(2768, 616)],
    'MK_IS_M_v3': [(2752, 656), (2592, 1536)],
    'MK_IS_W_v2': [(2720, 704)],
    'NK_IS_M_v7': [(2752, 784), (3216, 2624)],
    'NK_IS_W_v7': [(2752, 704)],
}


def label(im, text):
    im = im.copy()
    cv2.rectangle(im, (0, 0), (64, 64), (255, 255, 255), -1)
    cv2.putText(im, text, (14, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (0, 0, 0), 3)
    return im


def crop(im, cx, cy, w, h):
    x0 = int(np.clip(cx - w // 2, 0, im.shape[1] - w))
    y0 = int(np.clip(cy - h // 2, 0, im.shape[0] - h))
    return im[y0:y0 + h, x0:x0 + w]


def main():
    os.makedirs(PREVIEW, exist_ok=True)
    tag = f'up{int(round(K * 100))}'
    for name, spots in SPOTS.items():
        src = cv2.imread(f'{ROOT}/in/{name}.png')
        up = cv2.imread(f'{ROOT}/out/{name}.png')
        if src is None or up is None:
            print('нет файла', name)
            continue
        assert src.shape == up.shape, (name, src.shape, up.shape)
        mix = np.clip(src.astype(np.float32) * (1 - K) + up.astype(np.float32) * K + 0.5, 0, 255).astype(np.uint8)
        cv2.imwrite(f'{ROOT}/{name}_{tag}.png', mix)
        cv2.imwrite(f'{ROOT}/{name}_{tag}_1080.png', cv2.resize(mix, (1920, 1080), interpolation=cv2.INTER_AREA))
        wide = '_W_' in name
        rows = []
        for i, (cx, cy) in enumerate(spots):
            w, h = (520, 560) if wide else ((760, 840) if i == 0 else (900, 640))
            a, b = crop(src, cx, cy, w, h), crop(mix, cx, cy, w, h)
            gap = np.full((h, 12, 3), 255, np.uint8)
            rows.append(np.hstack([label(a, '1'), gap, label(b, '2')]))
        W = max(r.shape[1] for r in rows)
        rows = [cv2.copyMakeBorder(r, 0, 12, 0, W - r.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for r in rows]
        cv2.imwrite(os.path.join(PREVIEW, f'{name}_check.png'), np.vstack(rows))
        print('готово', name)


if __name__ == '__main__':
    main()
