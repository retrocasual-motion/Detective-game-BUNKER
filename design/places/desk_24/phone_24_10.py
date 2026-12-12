"""24-10: цифры на кнопках внутреннего телефона — генератор перепутал.  python phone_24_10.py SRC4000 OUT [DY]"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1:3]; dy = int(sys.argv[3]) if len(sys.argv) > 3 else 0
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
C = dict(zip('123456789*0#', [(213,1138),(258,1125),(302,1112),(220,1162),(265,1150),(308,1138),(226,1188),(271,1177),(315,1163),(232,1216),(277,1202),(321,1190)]))
q = 8
for c, (px, py) in C.items():
    x, y = 360 + px * 1.2, 1080 + (py - 912) * 1.2 + dy; X, Y = int(x) - 22, int(y) - 14; r = im[Y:Y + 28, X:X + 44]
    z = np.zeros(r.shape[:2], np.uint8); cv2.ellipse(z, (int(x) - X, int(y) - Y), (13, 9), -14, 0, 360, 255, -1)
    key = np.median(r[(z > 0) & (r.mean(2) < np.percentile(r[z > 0].mean(1), 45))], 0)
    m = cv2.GaussianBlur(z.astype(np.float32) / 255, (0, 0), 1.2)[..., None]; lum = np.linspace(1.04, .97, 28)[:, None, None]
    n = np.random.default_rng(ord(c)).normal(0, 1.8, r.shape[:2])[..., None]; b = r * (1 - m) + (key * lum + n) * m
    L = Image.new('L', (44 * q, 28 * q), 0); f = ImageFont.truetype('arialbd.ttf', int((20 if c != '*' else 27) * q))
    ImageDraw.Draw(L).text(((x - X) * q, ((y - Y) + (5 if c == '*' else 0)) * q), c, 255, f, anchor='mm'); L = L.rotate(13, Image.BICUBIC, center=((x - X) * q, (y - Y) * q))
    a = cv2.GaussianBlur(cv2.resize(np.asarray(L).astype(np.float32) / 255, (44, 28), interpolation=cv2.INTER_AREA), (0, 0), .6)[..., None] * .9
    r[:] = b * (1 - a) + np.float32([246, 238, 226]) * a
Image.fromarray(np.clip(im + .5, 0, 255).astype(np.uint8)).save(out)
