"""Трафарет «ОБЩ. ЛЕСТН. · ЗАПАД» на задней стене общей лестницы, кадр 24-02 (L922).
Перспектива по стене: строки уходят в точку схода, найденную по полосам и линиям опалубки
этой же стены (VP ≈ 5884, −252 в кадре 4000×3000; v3 11.12 — линии опалубки у надписи идут под тем же углом, −0,47); вертикали стены — вертикали кадра.
Краска — цвет светлых полос этой стены, неровная плотность, фактура стены проступает;
светлая стойка и поручень перекрывают надпись."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out = sys.argv[1], sys.argv[2]
xl, yt, H, xr, vpx, vpy = [float(v) for v in sys.argv[3:9]]
im = np.asarray(Image.open(src).convert('RGB')).astype(float); Hh, W = im.shape[:2]
# плоский текст
fs = 200
f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', fs)
try: f.set_variation_by_name('Bold Condensed')
except Exception: pass
p1, p2 = "ОБЩ. ЛЕСТН.", "ЗАПАД"
tmp = Image.new('L', (4000, 400), 0); d = ImageDraw.Draw(tmp)
x = 10; d.text((x, 100), p1, font=f, fill=255); x += f.getlength(p1) + fs*0.28
bb = d.textbbox((10, 100), "Л", font=f); cy = (bb[1]+bb[3])/2; r = fs*0.075
d.ellipse((x, cy-r, x+2*r, cy+r), fill=255); x += 2*r + fs*0.28
d.text((x, 100), p2, font=f, fill=255)
bb = tmp.getbbox(); flat = np.asarray(tmp.crop(bb)).astype(np.float32)/255
fh, fw = flat.shape
# четырёхугольник на стене
def on_line(x0, y0, x):  # точка на прямой (x0,y0)→VP при абсциссе x
    return y0 + (vpy-y0)*(x-x0)/(vpx-x0)
yb = yt + H
quad = np.float32([[xl, yt], [xr, on_line(xl, yt, xr)], [xr, on_line(xl, yb, xr)], [xl, yb]])
M = cv2.getPerspectiveTransform(np.float32([[0,0],[fw,0],[fw,fh],[0,fh]]), quad)
m = cv2.warpPerspective(flat, M, (W, Hh), flags=cv2.INTER_AREA)
m = cv2.GaussianBlur(m, (0,0), 1.0)
rng = np.random.default_rng(7)
noise = cv2.resize(rng.random((Hh//8+1, W//8+1)).astype(np.float32), (W, Hh), interpolation=cv2.INTER_CUBIC)
noise = cv2.GaussianBlur(noise, (0,0), 4)
m = m*(0.70 + 0.28*noise)
lum = im.mean(2); sat = im.max(2)-im.min(2)
occ = ((lum > 150) & (sat < 28)).astype(np.float32)
occ = cv2.GaussianBlur(cv2.dilate(occ, np.ones((5,5),np.uint8)), (0,0), 1.2)
m = m*(1-occ)
# цвет краски — светлые полосы этой стены
paint = np.array([float(v) for v in sys.argv[9:12]])
loc = cv2.GaussianBlur(lum.astype(np.float32), (0,0), 25)
ref = np.median(loc[m > 0.3]) if (m > 0.3).any() else 1
shade = np.clip(lum/ref, 0.6, 1.2)[..., None]
res = im*(1-m[..., None]) + (paint*shade)*m[..., None]
Image.fromarray(np.clip(res, 0, 255).astype('uint8')).save(out)
print('quad', quad.round(0).tolist())
