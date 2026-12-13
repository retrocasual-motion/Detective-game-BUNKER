"""Конверт Кейт (46), вид B1: варианты износа W1–W3 с датой рукой Кейт. Паста синяя и на крафте."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

M = Path('E:/Projects/bunker-media/probes/doc_aging')
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
SRC = {'W1': 'EV-W1_clean.jpg', 'W2': 'nb3_EV-W4.jpg', 'W3': 'nb3_EV-W3.jpg'}
date = Image.open(M / 'hand/kate_KE1_slant052.png').convert('RGBA')
date = date.crop(date.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
K = (1125 - 111) / 229                      # px/мм лица
W_MM, X_MM, Y_MM = 62, 84, 70
font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 64)
for n, f in SRC.items():
    im = Image.open(M / '46' / f).convert('RGB')
    d = date.resize((round(W_MM * K), round(W_MM * K * date.height / date.width)), Image.LANCZOS)
    x, y = round(111 + X_MM * K), round(530 + Y_MM * K)
    a = np.asarray(im, np.float32).copy()
    reg = a[y:y + d.height, x:x + d.width]
    soft = np.asarray(im.filter(ImageFilter.GaussianBlur(12)), np.float32)[y:y + d.height, x:x + d.width]
    tex = (reg.mean(2) / soft.mean(2))[..., None]      # волокно и заломы, без тона бумаги
    al = np.asarray(d, np.float32)[..., 3:] / 255
    al = al * np.clip(1.0 - (tex - 1.06) * 3.0, 0.45, 1.0)   # на потёртых гребнях паста стёрлась
    ink = np.array([46, 50, 126], np.float32) * tex ** 1.5
    a[y:y + d.height, x:x + d.width] = reg * (1 - al * 0.88) + ink * al * 0.88
    im = Image.fromarray(a.clip(0, 255).astype('uint8')).crop((0, 380, 2336, 1372))
    ImageDraw.Draw(im).text((36, 24), n, font=font, fill=(235, 232, 225))
    im.save(OUT / f'{n}.jpg', quality=94)
