"""Конверт Кейт (46), B1 + износ W2: лицо с датой (паста, сильный нажим) и закрытый оборот из кадра EV-W4."""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

M = Path('E:/Projects/bunker-media/probes/doc_aging')
OUT = Path(sys.argv[1])
im = np.asarray(Image.open(M / '46/nb3_EV-W4.jpg').convert('RGB'), np.float32).copy()
d = Image.open(M / 'hand/kate_KE1_slant052.png').convert('RGBA')
d = d.crop(d.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
K = (1125 - 111) / 229
w = round(62 * K)
al = np.asarray(d.getchannel('A').resize((w, round(w * d.height / d.width)), Image.LANCZOS), np.float32) / 255
full = np.zeros(im.shape[:2], np.float32)
x, y = round(111 + 84 * K), round(530 + 70 * K)
full[y:y + al.shape[0], x:x + al.shape[1]] = al
soft = cv2.GaussianBlur(im, (0, 0), 12)
tex = im.mean(2) / soft.mean(2)
cov = full * np.clip(1 - (tex - 1.06) * 3, 0.45, 1) * 0.88
ink = np.array([46, 50, 126], np.float32) * (tex ** 1.5)[..., None]
# нажим: бороздка — светлая кромка справа снизу, тёмная слева сверху
g = cv2.GaussianBlur(full, (0, 0), 1.1)
rel = np.roll(g, (-1, -1), (0, 1)) - np.roll(g, (1, 1), (0, 1))
im = im * (1 - cov[..., None]) + ink * cov[..., None] - (rel * (1 - full) * 26)[..., None]
res = Image.fromarray(im.clip(0, 255).astype('uint8'))
for name, box in (('front', (20, 420, 1166, 1332)), ('closed', (1166, 420, 2312, 1332))):
    c = res.crop(box); c.save(M / f'46/env46_B1_{name}.png'); c.save(OUT / f'{name}.jpg', quality=95)
