"""Конверт Кейт (46): дата рукой Кейт на увеличенном лице (после SeedVR2 и env46_paper.py). Паста синяя, бороздка нажима."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

M = Path('E:/Projects/bunker-media/probes/doc_aging')
im = np.asarray(Image.open(M / '46/up/paper_front.png').convert('RGB'), np.float32).copy()
F = im.shape[1] / 1146                              # увеличение относительно вырезки (20, 420)
d = Image.open(M / 'hand/kate_KE1_slant052.png').convert('RGBA')
d = d.crop(d.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
A = np.asarray(d.getchannel('A')).copy()
A[105:, 86:94] = 0                                  # хвост первой «2» чуть короче: утолщение читалось точкой
d = Image.fromarray(A)
K = (1125 - 111) / 229 * F
w = round(62 * K)
al = np.asarray(d.resize((w, round(w * d.height / d.width)), Image.BICUBIC), np.float32) / 255
al = np.clip((cv2.GaussianBlur(al, (0, 0), 1.2) - 0.28) / 0.44, 0, 1)        # край штриха снова чёткий
full = np.zeros(im.shape[:2], np.float32)
x, y = round((111 - 20 + 84 * K / F) * F), round((530 - 420 + 70 * K / F) * F)
full[y:y + al.shape[0], x:x + al.shape[1]] = al
tex = im.mean(2) / cv2.GaussianBlur(im, (0, 0), 12 * F).mean(2)
cov = cv2.GaussianBlur(full, (0, 0), 0.8) * np.clip(1 - (tex - 1.06) * 2, 0.7, 1) * 0.88
ink = np.array([46, 50, 126], np.float32) * (tex ** 1.5)[..., None]
g = cv2.GaussianBlur(full, (0, 0), 1.1 * F)
s = max(1, round(F))
rel = np.roll(g, (-s, -s), (0, 1)) - np.roll(g, (s, s), (0, 1))
im = im * (1 - cov[..., None]) + ink * cov[..., None] - (rel * (1 - full) * 26)[..., None]
Image.fromarray(im.clip(0, 255).astype('uint8')).save(M / '46/final_front.png')
