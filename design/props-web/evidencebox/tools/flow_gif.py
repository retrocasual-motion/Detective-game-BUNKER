# набросок всего хода: стол → под стол → короб едет вверх вместе с камерой → в руках над столом → вскрыт, устройства на столе
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
A = Image.open('eplace/dl4/eb4.jpg').convert('RGB'); B = Image.open('eplace/dl6/eb6.jpg').convert('RGB')      # с коробом / без левого короба
HOLD = Image.open('eflow/hold_empty.png').convert('RGB'); DEVS = Image.open('eflow/desk_devs.png').convert('RGB'); out = sys.argv[1]
R = (320, 1310, 880, 1760); d = np.asarray(ImageChops.difference(A.crop(R), B.crop(R)).convert('L')); POLY = [(512, 1352), (838, 1374), (842, 1420), (786, 1560), (800, 1650), (778, 1692), (422, 1658), (394, 1562), (380, 1556), (362, 1498)]      # контур левого короба в высоком кадре (снят по сетке)
hm = Image.new('L', (R[2] - R[0], R[3] - R[1]), 0); ImageDraw.Draw(hm).polygon([(x - R[0], y - R[1]) for x, y in POLY], fill=255); m = hm.filter(ImageFilter.GaussianBlur(1.2))
ys, xs = np.nonzero(np.asarray(m) > 128); bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); SPR = A.crop(R).crop(bb); MSK = m.crop(bb); SX, SY = R[0] + bb[0], R[1] + bb[1]; print('sprite', SPR.size, SX, SY)
SPR.save(out + '/sprite.png'); MSK.save(out + '/mask.png')
W = A.width; WH = int(W * 9 / 16); Y1 = A.height - WH; OW, OH = 800, 450; FPS = 20; K = OW / W
f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 40); fs = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 17)
ease = lambda t: (1 - math.cos(math.pi * t)) / 2
def view(src, u): y = int(round(Y1 * u)); return src.crop((0, y, W, y + WH)).resize((OW, OH), Image.LANCZOS)
def pill(im, txt, top):
    dr = ImageDraw.Draw(im, 'RGBA'); w = int(dr.textlength(txt, font=fs)) + 34; x = (OW - w) // 2; y = 6 if top else OH - 36
    dr.rounded_rectangle((x, y, x + w, y + 30), radius=15, fill=(18, 16, 14, 190), outline=(214, 200, 170, 150)); dr.text((x + 17, y + 5), txt, font=fs, fill=(232, 224, 204, 255))
def put(im, cx, cy, w):      # короб: центр и ширина в пикселях кадра
    h = int(w * SPR.height / SPR.width); s = SPR.resize((int(w), h), Image.LANCZOS); k = MSK.resize((int(w), h), Image.LANCZOS); im.paste(s, (int(cx - w / 2), int(cy - h / 2)), k)
def cursor(im, x, y, a):
    dr = ImageDraw.Draw(im, 'RGBA'); dr.ellipse((x - 13, y - 13, x + 13, y + 13), outline=(255, 244, 214, int(230 * a)), width=3); dr.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 244, 214, int(230 * a)))
w0 = SPR.width * K; cx0 = (SX + SPR.width / 2) * K; cy0 = (SY + SPR.height / 2 - Y1) * K      # короб на полу, окно внизу
w1, cx1, cy1 = 0.52 * OW, 0.515 * OW, 0.55 * OH      # короб в руках (по кадру страницы)
Hd = HOLD.resize((OW, OH), Image.LANCZOS); Dv = DEVS.resize((OW, OH), Image.LANCZOS); fr = []; mv = 18
for i in range(int(1.0 * FPS)): im = view(A, 0); pill(im, '˅  Под стол', False); fr.append(im)
for i in range(1, mv + 1): fr.append(view(A, ease(i / mv)))
for i in range(int(0.9 * FPS)): im = view(A, 1); pill(im, '˄  Стол', True); cursor(im, cx0, cy0, min(1, i / 5)); fr.append(im)
for i in range(1, 6): e = ease(i / 5); im = view(B, 1); put(im, cx0, cy0 - 26 * e, w0 * (1 + 0.1 * e)); fr.append(im)      # короб отрывается от пола
for i in range(1, mv + 1): e = ease(i / mv); im = view(B, 1 - e); put(im, cx0 + (cx1 - cx0) * e, cy0 - 26 + (cy1 - cy0 + 26) * e, w0 * 1.1 + (w1 - w0 * 1.1) * e); fr.append(im)      # камера и короб идут вверх вместе
last = fr[-1]
for i in range(1, 7): fr.append(Image.blend(last, Hd, i / 6))
for i in range(int(1.4 * FPS)): fr.append(Hd.copy())
for i in range(1, 9): fr.append(Image.blend(Hd, Dv, i / 8))      # вскрытие не показано: сразу итог — устройства на столе, короб ушёл под стол
for i in range(int(1.8 * FPS)): fr.append(Dv.copy())
sh = Image.new('RGB', (400 * 4, 225 * 3)); pick = [0, 28, 44, 52, 56, 60, 64, 68, 72, 78, 100, 130]
for k, i in enumerate(pick): sh.paste(fr[min(i, len(fr) - 1)].resize((400, 225)), (400 * (k % 4), 225 * (k // 4)))
sh.save(out + '/flow_strip.jpg', quality=85)
q = [x.quantize(colors=128, method=Image.FASTOCTREE, dither=Image.NONE) for x in fr]; q[0].save(out + '/flow.gif', save_all=True, append_images=q[1:], duration=int(1000 / FPS), loop=0, optimize=False); print(len(fr), 'frames')
