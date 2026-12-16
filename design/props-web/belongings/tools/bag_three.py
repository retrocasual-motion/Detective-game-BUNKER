# Пакет Дэна с тремя вещами (PB-12) в готовую вырезку пакета: python bag_three.py <media 45> <tex кадров>. Контур и место — от PB-2 (cut_scene.py), кадры совпадают.
# Заодно у часов в пакете убрано окошко даты и добавлено имя: те же часы, что в лотке.
import sys, os, json, shutil, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D, T = sys.argv[1:3]; old = T + '/bag_old.webp'
if not os.path.exists(old): shutil.copy(T + '/bag.webp', old)
b = cv2.imread(old, -1); r = json.load(open(T + '/meta.json'))['scene']['bag']; x, y = round(r[0] * 2720), round(r[1] * 1530); h, w = b.shape[:2]
a = cv2.resize(cv2.imread(D + '/PB-12.jpg'), (2720, 1530), interpolation=cv2.INTER_AREA); a = cv2.warpAffine(a, np.float32([[1, 0, -.9], [0, 1, 1]]), (2720, 1530), borderMode=cv2.BORDER_REPLICATE)[y:y + h, x:x + w].astype(np.float32)
mk = a[378:389, 597:622].copy(); m = np.zeros(a.shape[:2], np.uint8); m[374:393, 709:738] = 255; a = cv2.inpaint(a.astype(np.uint8), m, 4, cv2.INPAINT_TELEA).astype(np.float32)
wt = np.zeros(mk.shape[:2], np.float32); wt[1:-1, 2:-2] = 1; wt = cv2.GaussianBlur(wt, (0, 0), .8)[..., None]; a[378:389, 715:740] = a[378:389, 715:740] * (1 - wt) + mk[:, ::-1] * wt
t = Image.new('L', (w * 8, 160)); d = ImageDraw.Draw(t); f = ImageFont.truetype('C:/Windows/Fonts/constan.ttf', 50); d.text((667 * 8, 80), 'V A L M O R E T', font=f, fill=215, anchor='mm'); t = np.asarray(t.resize((w, 20), Image.LANCZOS)).astype(np.float32)[..., None] / 255; a[334:354] = a[334:354] * (1 - t) + np.float32([196, 204, 206]) * t
b[..., :3] = np.clip(a, 0, 255).astype(np.uint8); cv2.imwrite(T + '/bag.webp', b, [cv2.IMWRITE_WEBP_QUALITY, 88]); cv2.imwrite('.preview/b3/bw.png', cv2.resize(b[300:480, 560:780, :3], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC))
