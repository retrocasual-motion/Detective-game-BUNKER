"""SM-B: вклеить готовую сшивку яруса (stitch_up_key) в вырезку макета внутри полигонов уже сделанных помещений —
генератор продолжает трубу и пол без шва (как SM11-P3). Запуск: RING_VARIANT=… python sm_paste_done.py [--low] "<помещение>" <выход.png> "<готовое>" …
--low: брать сшивку нижнего яруса (вид сверху в проём лестницы — тот же марш, что принят внизу, SM23)."""
import sys, json, math
sys.path.insert(0, 'design/places')
import numpy as np, cv2
from PIL import Image, ImageDraw
import ring_model as R
SM = 'E:/Projects/bunker-media/places/experiment/sm/'
args = sys.argv[1:]; LV = 'low' if args[:1] == ['--low'] else 'up'; args = args[1:] if LV == 'low' else args
name, out, done = args[0], args[1], args[2:]
meta = json.load(open(SM + 'crops.json', encoding='utf-8')); f = meta[name]
st = json.load(open(SM + f'stitch_{LV}.json')); mp = np.array(Image.open(SM + f'stitch_{LV}_key.png').convert('RGB'))
import os   # SM_BASE — вход вместо crop_key (две вклейки подряд)
key = Image.open(os.environ.get('SM_BASE') or SM + 'crop_key/' + name + '.png').convert('RGB'); W, H = key.size; s = f['w_m'] / W
u = np.array([math.cos(f['rot']), math.sin(f['rot'])]); v = np.array([-u[1], u[0]])
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
du, dv = (xx - W / 2) * s, (H / 2 - yy) * s
wx = f['cx'] + du * u[0] + dv * v[0]; wy = f['cy'] + du * u[1] + dv * v[1]
X = ((wx - st['x0']) * st['px_per_m']).astype(np.float32); Y = ((st['y1'] - wy) * st['px_per_m']).astype(np.float32)
warp = cv2.remap(mp, X, Y, cv2.INTER_LINEAR, borderValue=(0, 0, 0))
M = R.model()['M']
def P(q):
    d = np.array(q) - [f['cx'], f['cy']]; return (W / 2 + d @ u / s, H / 2 - d @ v / s)
m = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(m)
for n in done:
    for pl in M[n].polys: dr.polygon([P(q) for q in pl], fill=255)
m = np.array(m) > 0
k = np.array(key); k[m] = warp[m]
Image.fromarray(k).save(out); print('pasted', m.sum())
