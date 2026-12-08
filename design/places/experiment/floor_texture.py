"""Мелкая фактура пола из сгенерированной текстуры (H3, gen/h3l/tex): только её мелкие частоты, умноженные на свет пола.
  python floor_texture.py <плитка.png> <комната> <текстура.png> <выход.png> [сила=0.06] [отступ_м=0.15]
Маска пола — как в calm_floor.py: внутри комнаты, вдали от решётки, ламп, труб и цветных предметов (их не трогаем).
Серые предметы (бак, насосы) маска не отличает от пола — в комнатах с ними фактуру не класть, хватает calm_floor (как у кухни)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tiles, local_eval as le
from PIL import Image
from scipy import ndimage

def floor_weight(a, name, inset=0.15, dil=12):
    m = le.META[name]; H, W = a.shape[:2]
    f, k = tiles.to_px(m); k *= W / m['w']
    room = np.asarray(tiles.room_mask(name, m, 0, size=(W, H))) > 0
    fl = ndimage.binary_erosion(room, iterations=max(1, int(inset * k)))
    L = a.mean(2); Ls = ndimage.gaussian_filter(L, 1.0)
    gm = np.hypot(ndimage.sobel(Ls, 0), ndimage.sobel(Ls, 1))
    strong = ndimage.binary_opening(gm > np.percentile(gm[fl], 93), iterations=1)
    lab, n = ndimage.label(strong); sz = ndimage.sum(strong, lab, range(1, n + 1))
    strong = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 60])
    fine0 = L - ndimage.gaussian_filter(L, 1.2); E = ndimage.gaussian_filter(fine0 ** 2, 5)
    grate = ndimage.binary_opening(E > max(6.0, np.percentile(E[fl], 88)), iterations=2)
    sat = a.max(2) - a.min(2)                         # цветные предметы (дерево, краска) — не пол: фактуру на них не класть
    furn = ndimage.binary_opening(sat > np.percentile(sat[fl], 60) + 6, iterations=2)
    furn = ndimage.binary_dilation(furn, iterations=10)
    w = (fl & ~ndimage.binary_dilation(strong | grate | furn, iterations=dil)).astype(np.float32)
    return ndimage.gaussian_filter(w, 3)

if __name__ == "__main__":
    src, name, tex, out = sys.argv[1:5]
    s = float(sys.argv[5]) if len(sys.argv) > 5 else 0.06
    inset = float(sys.argv[6]) if len(sys.argv) > 6 else 0.15
    a = np.asarray(Image.open(src).convert('RGB'), np.float32)
    t = np.asarray(Image.open(tex).convert('L').resize((a.shape[1], a.shape[0]), Image.LANCZOS), np.float32)
    hp = t - ndimage.gaussian_filter(t, 3.0)
    hp = hp / (hp.std() + 1e-6)                      # единичная сила, дальше — доля яркости
    w = floor_weight(a, name, inset, 5)[..., None]
    res = a * (1 + s * hp[..., None] * w)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(out)
    print(out)
