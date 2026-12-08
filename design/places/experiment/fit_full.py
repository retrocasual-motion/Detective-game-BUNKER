"""Подгонка генерации под контур плана в полном разрешении (fit_tiles.fit считает на размере опоры).
  python fit_full.py <генерация.png> <комната> <выход.png>
Параметры (масштаб, поворот, перекос, сдвиг) ищутся на размере опоры, применяются к кадру в его разрешении;
выход — пропорции опоры, ширина как у генерации."""
import sys, pathlib, tempfile
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fit_tiles, tiles

src, name, out = sys.argv[1:4]
m = fit_tiles.META[name]
x, before, after, _ = fit_tiles.fit(src, name, tempfile.mkdtemp())
im = Image.open(src).convert("RGB")
s = im.width / m["w"]
W, H = im.width, round(m["h"] * s)
im = im.resize((W, H), Image.LANCZOS)
A, t = (lambda p: (np.array([[np.cos(np.radians(p[2])), -np.sin(np.radians(p[2]))], [np.sin(np.radians(p[2])), np.cos(np.radians(p[2]))]])
                   @ np.array([[p[0], p[3]], [0, p[1]]]), np.array([p[4], p[5]])))(x)
c = np.array([m["w"] / 2, m["h"] / 2])
off = s * (c + t) - A @ (s * c)
im.transform((W, H), Image.AFFINE, (A[0, 0], A[0, 1], off[0], A[1, 0], A[1, 1], off[1]), Image.BICUBIC,
             fillcolor=tiles.ROCK).save(out)
print(out, f"отход {before:.2f} → {after:.2f} м")
