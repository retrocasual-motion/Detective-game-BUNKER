"""Конверт Кейт (46), выбор вида: дата рукой Кейт поверх кадров NB3 и общий лист размеров."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

M = Path('E:/Projects/bunker-media/probes/doc_aging')
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
date = Image.open(M / 'hand/kate_KE1_slant052.png').convert('RGBA')
date = date.crop(date.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
# имя: (лицо в кадре 2336x1752, ширина мм, левый верх даты в мм, ширина даты мм)
V = {
    'A1': ((108, 614, 1145, 1348), 229, (88, 84), 62),
    'A2': ((109, 734, 1132, 1478), 190, (66, 62), 58),
    'B1': ((112, 532, 1126, 1220), 229, (84, 66), 62),
    'B2': ((248, 236, 1080, 1512), 152, (45, 100), 60),
    'C1': ((106, 592, 1132, 1291), 229, (44, 98.2), 52),
}
font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 64)
fronts = {}
for n, (box, wmm, pos, dw) in V.items():
    im = Image.open(M / f'46/nb3_EV-{n}.jpg').convert('RGB')
    k = (box[2] - box[0]) / wmm
    d = date.resize((round(dw * k), round(dw * k * date.height / date.width)), Image.LANCZOS)
    x, y = round(box[0] + pos[0] * k), round(box[1] + pos[1] * k)
    a = np.asarray(im, np.float32).copy()
    s = np.asarray(d, np.float32)
    m = s[..., 3:] / 255 * 0.92
    reg = a[y:y + d.height, x:x + d.width]
    # умножение: волокно бумаги видно сквозь пасту
    ink = reg * (np.array([51, 51, 140], np.float32) / 255 * 0.85 + 0.05)
    a[y:y + d.height, x:x + d.width] = reg * (1 - m) + ink * m
    im = Image.fromarray(a.clip(0, 255).astype('uint8'))
    fronts[n] = (im.crop(box), wmm)
    im = im.crop((0, 140, 2336, 1612))
    ImageDraw.Draw(im).text((36, 28), n, font=font, fill=(235, 232, 225))
    im.save(OUT / f'{n}.jpg', quality=93)
# общий лист размеров, 4 px/мм; 0 — отклонённый белый C6
old = Image.open(M / '46/env46_front.png').convert('RGB').crop((275, 227, 2056, 1576))
S = 4
row1 = [('0', old, 162), ('A1',) + fronts['A1'], ('A2',) + fronts['A2']]
row2 = [('B1',) + fronts['B1'], ('B2',) + fronts['B2'], ('C1',) + fronts['C1']]
W = 720 * S
sheet = Image.new('RGB', (W, 470 * S), (92, 88, 83)); dr = ImageDraw.Draw(sheet)
y = 24 * S
for row in (row1, row2):
    tot = sum(r[2] for r in row); gap = (720 - tot) / (len(row) + 1); x = gap; h = 0
    for n, im, w in row:
        t = im.resize((round(w * S), round(w * S * im.height / im.width)), Image.LANCZOS)
        sheet.paste(t, (round(x * S), y)); h = max(h, t.height)
        dr.text((round(x * S), y - 18 * S), n, font=font, fill=(235, 232, 225))
        x += w + gap
    y += h + 30 * S
sheet.crop((0, 0, W, min(y, sheet.height))).save(OUT / 'sizes.jpg', quality=92)
print(old.size, date.size)
