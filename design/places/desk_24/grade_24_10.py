"""24-10: «совсем чуть-чуть» глубже (автор 12.12): убрать пересвет, мягкий контраст, вспышка спадает к краям, лампа держит тепло.
python grade_24_10.py SRC OUT [K]   K — сила 0…1.5 (1 = предложение)"""
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1:3]; K = float(sys.argv[3]) if len(sys.argv) > 3 else 1.
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255; H, W = a.shape[:2]
L = a @ np.float32([.2126, .7152, .0722]); yy, xx = np.mgrid[:H, :W].astype(np.float32); u, v = xx / W, yy / H
f = L * (1 - .16 * K)                                                       # экспозиция
f = np.where(f > .5, .5 + (f - .5) * (1 - .30 * K * np.clip((f - .5) / .4, 0, 1)), f)       # плечо в светах
m = .30; f = np.where(f < m, m * (np.clip(f, 1e-5, 1) / m) ** (1 + .22 * K), f)            # тени плотнее, чёрное не провалено
r = np.sqrt(((u - .42) / .78) ** 2 + ((v - .46) / .72) ** 2); s = np.clip((r - .45) / .75, 0, 1); s = s * s * (3 - 2 * s); f *= 1 - .42 * K * s     # спад к краям
low = np.exp(-(((u - .60) / .42) ** 2 + ((v - .95) / .26) ** 2)); f *= 1 - .20 * K * low     # ковёр на переднем плане тише стола
g = cv2.GaussianBlur(f, (0, 0), W / 45); f = np.clip(f + .10 * K * (f - g), 0, 1)           # местный объём
o = a * (f / np.maximum(L, 1e-4))[..., None]; n = o @ np.float32([.2126, .7152, .0722]); o = n[..., None] + (o - n[..., None]) * (1 - .05 * K)
sh = np.clip(1 - n / .22, 0, 1)[..., None] * K; o = o * (1 - sh * np.float32([.06, .015, -.05]))        # тени чуть холоднее
o += np.random.default_rng(2).normal(0, .0022, (H, W, 1)); Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)).save(out)
