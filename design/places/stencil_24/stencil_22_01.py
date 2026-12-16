"""Трафарет «СЛУЖ. ЛЕСТН. · ВОСТОК» (BP8-B) на кадре 22-01: стена площадки восточной лестницы напротив двери.
По 3D (bunker_blockout.py, «трафарет восток») он стоит ровно там, где после генерации осталась пустая серая
плашка-заготовка. Плашка убирается (фактура стены сверху, свет — гладкой заливкой по краям), затем краской
наносится старая выцветшая надпись: олива полос, неровная плотность, местами краска сошла; левый край
закрыт створкой двери — читается не целиком.
Запуск: python stencil_22_01.py SRC OUT"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); Hh, W = im.shape[:2]
# 1. убрать плашку
x0, x1, y0, y1, dy = 2231, 2360, 1125, 1200, 74
mask = np.zeros((Hh, W), np.float32); mask[y0:y1, x0:x1] = 1
soft = cv2.GaussianBlur(mask, (0, 0), 2.0); soft[:, :x0] = 0          # створку двери не трогать
low = cv2.GaussianBlur(im, (0, 0), 6)
fill = np.zeros_like(im)
for c in range(3):
    ch = cv2.inpaint(np.clip(low[..., c], 0, 255).astype(np.uint8), (mask > 0).astype(np.uint8), 25, cv2.INPAINT_TELEA)
    fill[..., c] = cv2.GaussianBlur(ch.astype(np.float32), (0, 0), 3)
srcp = np.roll(im, dy, axis=0)                                          # фактура стены выше плашки
hp = srcp - cv2.GaussianBlur(srcp, (0, 0), 6)
wall = fill + hp
res = im*(1-soft[..., None]) + wall*soft[..., None]
# 2. надпись
fs = 64
f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', fs)
try: f.set_variation_by_name('Bold Condensed')
except Exception: pass
p1, p2 = "СЛУЖ. ЛЕСТН.", "ВОСТОК"
tmp = Image.new('L', (1600, 200), 0); d = ImageDraw.Draw(tmp)
x = 10; d.text((x, 50), p1, font=f, fill=255); x += f.getlength(p1) + fs*0.28
bb = d.textbbox((10, 50), "Л", font=f); cy = (bb[1]+bb[3])/2; r = fs*0.075
d.ellipse((x, cy-r, x+2*r, cy+r), fill=255); x += 2*r + fs*0.28
d.text((x, 50), p2, font=f, fill=255)
bb = tmp.getbbox(); flat = tmp.crop(bb)
cap = 13.0                                                              # высота букв в кадре, px (≈ 12 см; автор 11.12: «чётче — заметит и приблизит»)
sc = cap/flat.height; tw = int(round(flat.width*sc))
small = np.asarray(flat.resize((tw*4, int(round(cap*4))), Image.LANCZOS)).astype(np.float32)/255
small = cv2.resize(small, (tw, int(round(cap))), interpolation=cv2.INTER_AREA)
xr, yc = 2354, 1158
m = np.zeros((Hh, W), np.float32)
m[yc-small.shape[0]//2: yc-small.shape[0]//2+small.shape[0], xr-tw:xr] = small
m = cv2.GaussianBlur(m, (0, 0), 0.6)
rng = np.random.default_rng(22)
n1 = cv2.GaussianBlur(cv2.resize(rng.random((Hh//6+1, W//6+1)).astype(np.float32), (W, Hh), interpolation=cv2.INTER_CUBIC), (0, 0), 2)
n2 = (cv2.GaussianBlur(rng.random((Hh, W)).astype(np.float32), (0, 0), 1.2) > 0.35).astype(np.float32)
m = m*(0.72 + 0.23*n1)*(0.82 + 0.18*n2)                                 # выцвела, местами сошла
door = np.zeros((Hh, W), np.float32); door[:, :2232] = 1                # створка закрывает начало
m = m*(1-door)
paint = np.array([100., 90., 60.])                                    # олива полос этой стены
lum = res.mean(2); loc = cv2.GaussianBlur(lum, (0, 0), 20)
shade = np.clip(lum/np.median(loc[m > 0.2]), 0.6, 1.25)[..., None]
res = res*(1-m[..., None]) + paint*shade*m[..., None]
Image.fromarray(np.clip(res, 0, 255).astype('uint8')).save(out)
print('text', xr-tw, xr, yc, 'cap', cap)
