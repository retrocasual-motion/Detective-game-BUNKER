"""Рисунок Леи 40-11: прямоугольные жетоны → круглые. Вклейка только зоны жетонов из ответа NB3 (TG-12).
python tags40_11.py <media>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
M = sys.argv[1]
src = Image.open(M + '/case_frames/FINAL/40/40-11.jpg').convert('RGB')
x0, y0, x1, y1 = 1200, 330, 2000, 930
R = np.asarray(Image.open(M + '/probes/belongings/40/SV_TG-12.jpg').convert('RGB').resize((800, 600), Image.LANCZOS)).astype(float)
b = np.asarray(src).astype(float); C = b[y0:y1, x0:x1]
m = np.zeros(C.shape[:2]); m[300:402, 318:388] = 1          # жетоны и последние звенья
ring = nd.binary_dilation(m > 0, iterations=14) & (m == 0)
R = R + np.median(C[ring], 0) - np.median(R[ring], 0)
pap = np.median(C[ring], 0); R = R.mean(2, keepdims=True) / pap.mean() * pap      # карандаш без цветного оттенка
print('вне зоны, средняя разница:', round(np.abs(R - C).mean(2)[m == 0].mean(), 1))
mm = nd.gaussian_filter(m, 2.5)[..., None]
b[y0:y1, x0:x1] = C * (1 - mm) + R * mm
Image.fromarray(b.clip(0, 255).astype('uint8')).save(M + '/probes/belongings/40/40-11_round.png')
