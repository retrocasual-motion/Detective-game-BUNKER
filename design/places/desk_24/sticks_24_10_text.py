"""24-10 (ST-1): печать на 8 стиках в нижнем ящике — эмблема HealthWay и «партия 0418». X-17 на упаковке НЕТ (канон).
python sticks_24_10_text.py SRC4000 OUT healthway_HW-F2.png   Координаты — по вырезке (740,2420), увеличенной в 3 раза."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src, out, hw = sys.argv[1:4]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
LOW = [(230,356,628,606,220,348,806,786),(370,502,604,582,363,495,780,758),(518,645,578,556,510,640,752,732),(662,790,550,528,655,787,726,704),
       (805,932,524,502,801,930,700,678),(948,1074,496,476,945,1072,674,652),(1092,1218,470,450,1088,1217,650,626),(1232,1362,444,422,1230,1358,624,602)]
UP = [(243,370,425,403,234,364,598,576),(383,508,398,376,376,504,572,550),(520,648,372,350,517,645,546,524),(672,800,342,324,663,793,520,498),
      (806,934,324,304,805,934,494,474),(942,1072,300,280,944,1074,468,448),(1097,1222,266,250,1092,1220,442,420),(1230,1356,246,226,1231,1360,414,394)]
G, D = (46, 158, 79), (33, 115, 60)
f = lambda n, s: ImageFont.truetype(n, s)
A = Image.new('RGB', (860, 1180), 'white'); d = ImageDraw.Draw(A)                     # верх: эмблема + название
L = Image.open(hw).convert('RGB'); L = L.crop((int(L.width*.035), int(L.height*.12), int(L.width*.283), int(L.height*.88))).resize((430, 430), Image.LANCZOS); A.paste(L, (215, 330))
t = f('trebucbd.ttf', 138); w = t.getlength('HealthWay'); x = 430 - w / 2
d.text((x, 830), 'Health', D, t); d.text((x + t.getlength('Health'), 830), 'Way', G, t)
B = Image.new('RGB', (860, 1180), 'white'); d = ImageDraw.Draw(B)                     # низ: партия
d.text((430, 430), 'партия', (70, 70, 72), f('trebuc.ttf', 170), anchor='mm'); d.text((430, 700), '0418', (30, 30, 32), f('trebucbd.ttf', 310), anchor='mm')
def put(art, q, dens):
    x0, x1, y0, y1, u0, u1, v0, v1 = q
    Q = np.float32([(x0, y0), (x1, y1), (u1, v1), (u0, v0)]) / 3 + (740, 2420); o = np.floor(Q.min(0)) - 3; wh = (np.ceil(Q.max(0)) + 3 - o).astype(int); s = 8
    a = np.asarray(art).astype(np.float32) / 255; h, w = a.shape[:2]; a = cv2.GaussianBlur(a, (0, 0), 3)
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), (Q - o).astype(np.float32) * s)
    a = cv2.warpPerspective(a, M, tuple(int(v) * s for v in wh), flags=cv2.INTER_AREA, borderValue=(1, 1, 1)); a = cv2.GaussianBlur(cv2.resize(a, tuple(int(v) for v in wh), interpolation=cv2.INTER_AREA), (0, 0), .45)
    X, Y = int(o[0]), int(o[1]); r = im[Y:Y + wh[1], X:X + wh[0]]; r *= 1 - dens * (1 - a)
for q in UP: put(A, q, .92)
for q in LOW: put(B, q, .9)
Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(out)
