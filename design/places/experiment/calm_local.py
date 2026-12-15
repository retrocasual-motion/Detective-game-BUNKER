"""Облака-разводы на полу только в заданных эллипсах свободного пола (TILES_LOOK раздел 6, п. 7): calm_floor.py по всей
плитке, вклейка его результата только внутри эллипсов с мягким краем — мебель и стены вне эллипсов не трогаются.
  python calm_local.py <вход.png> <комната> <выход.png> "cx,cy,rx,ry;…" [перо=25]"""
import sys, os, subprocess, tempfile, numpy as np
from PIL import Image
from scipy import ndimage
src, name, out, ells = sys.argv[1:5]
fe = float(sys.argv[5]) if len(sys.argv) > 5 else 25
tmp = os.path.join(tempfile.mkdtemp(), "cf.png")
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "calm_floor.py"), src, name, tmp,
                "0.2", "14"], check=True, capture_output=True)
a = np.asarray(Image.open(src).convert("RGB"), np.float32); b = np.asarray(Image.open(tmp).convert("RGB"), np.float32)
H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; m = np.zeros((H, W), np.float32)
for e in ells.split(";"):
    cx, cy, rx, ry = map(float, e.split(","))
    m = np.maximum(m, (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1).astype(np.float32))
m = ndimage.gaussian_filter(m, fe)[..., None]
Image.fromarray(np.clip(a * (1 - m) + b * m, 0, 255).astype(np.uint8)).save(out)
print(out)
