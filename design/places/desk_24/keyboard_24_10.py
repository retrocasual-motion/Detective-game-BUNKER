"""24-10: генератор перепутал буквы на клавишах — стираем знаки и печатаем раскладку кодом.
python keyboard_24_10.py SRC4000 OUT [DY]   Координаты — по вырезке (2060,960), увеличенной в 1,5 раза; DY — сдвиг кадра."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1:3]; dy = int(sys.argv[3]) if len(sys.argv) > 3 else 0; X, Y, Z = 2060, 960 + dy, 1.5
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); r = im[Y:Y + 300, X:X + 980]
K = []                                                                                  # (x, y, знак, кегль)
row = lambda xs, s, y, k, sz: K.extend((x, y - k * (x - xs[0]), c, sz) for x, c in zip(xs, s))
row([82,135,193,248,303,361,415,470,525,580,635,690,748], '`1234567890-=', 182, .032, 17)
row([171,229,283,339,395,451,507,562,618,673,729,783], 'QWERTYUIOP[]', 212, .030, 18)
row([190,245,302,357,415,472,527,583,640,694,752], "ASDFGHJKL;'", 254, .029, 18)
row([224,281,338,394,450,507,564,620,675,732], 'ZXCVBNM,./', 297, .030, 18)
row([189,243,299,353,436,491,545,599,684,741,795,851], ['F%d' % i for i in range(1, 13)], 112, .028, 12)
K += [(80,116,'Esc',12),(102,218,'Tab',12),(110,260,'Caps Lock',11),(106,302,'Shift',12),(102,344,'Ctrl',12),(260,340,'Alt',12),(660,326,'Alt',12),(877,320,'Ctrl',12),
      (842,157,'Backspace',11),(830,239,'Enter',12),(806,282,'Shift',12),(935,93,'PrtSc',10),(987,91,'ScrLk',10),(1042,88,'Pause',10),
      (949,151,'Insert',10),(1004,149,'Home',10),(1057,148,'PgUp',10),(957,190,'Delete',10),(1011,189,'End',10),(1068,187,'PgDn',10),
      (1136,143,'NumLk',9),(1184,141,'/',15),(1239,139,'*',15),(1296,137,'-',15),(1140,181,'7',16),(1195,179,'8',16),(1250,177,'9',16),(1313,200,'+',15),
      (1152,223,'4',16),(1207,221,'5',16),(1264,218,'6',16),(1166,266,'1',16),(1220,264,'2',16),(1277,261,'3',16),(1181,308,'0',16),(1297,303,'.',16),(1349,284,'Enter',10),
      (983,318,'←',14),(1040,315,'↓',14),(1100,313,'→',14),(1026,272,'↑',14)]
zone = np.zeros(r.shape[:2], np.uint8); P = lambda p: np.int32(np.float32(p) / Z)
cv2.fillPoly(zone, [P([(60,100),(1066,74),(1066,112),(1330,128),(1380,312),(1100,330),(930,336),(60,360)])], 255)
for q in ([(182,328),(222,328),(222,358),(182,358)], [(728,312),(832,312),(832,338),(728,338)], [(0,366),(280,366),(280,450),(0,450)]): cv2.fillPoly(zone, [P(q)], 0)
th = cv2.morphologyEx(r.max(2), cv2.MORPH_TOPHAT, np.ones((9, 9))); m = ((th > 17) & (zone > 0)).astype(np.uint8) * 255
for x, y, c, s in K:                                                                     # знаки целиком, только яркое
    w = 9 if len(c) < 3 else 30; a, b = int((x - w) / Z), int((x + w) / Z); t, u = int((y - 13) / Z), int((y + 13) / Z); m[t:u, a:b] |= ((th[t:u, a:b] > 10) * 255).astype(np.uint8)
m = cv2.dilate(m, np.ones((3, 3))); c8 = np.clip(r, 0, 255).astype(np.uint8); cl = cv2.inpaint(c8, m, 3, cv2.INPAINT_TELEA).astype(np.float32)
g = np.random.default_rng(5).normal(0, 2.0, r.shape[:2]); cl += (g * (m > 0))[..., None]
q = 8; L = Image.new('L', (980 * q, 300 * q), 0)
for x, y, c, s in K:
    f = ImageFont.truetype('arial.ttf' if c not in '←↓→↑' else 'seguisym.ttf', int(s / Z * q)); t = Image.new('L', (80 * q, 24 * q), 0)
    ImageDraw.Draw(t).text((40 * q, 12 * q), c, 255, f, anchor='mm'); t = t.rotate(1.7, Image.BICUBIC); L.paste(255, (int(x / Z * q) - 40 * q, int(y / Z * q) - 12 * q), t)
a = cv2.GaussianBlur(cv2.resize(np.asarray(L).astype(np.float32) / 255, (980, 300), interpolation=cv2.INTER_AREA), (0, 0), .55)[..., None] * .74
im[Y:Y + 300, X:X + 980] = cl * (1 - a) + np.float32([176, 178, 184]) * a
Image.fromarray(np.clip(im + .5, 0, 255).astype(np.uint8)).save(out)
