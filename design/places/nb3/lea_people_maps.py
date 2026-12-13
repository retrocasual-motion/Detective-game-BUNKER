# Размытые карты поз для страниц с людьми в блокноте Леи: фигура с принятого листа
# персонажа стоит в дверном проёме комнаты (масштаб по росту), всё размыто, чтобы
# NB3 взял место и рост, а не фактуру фото. Карты — .preview/nb3/in/pm*.jpg.
import glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = 'E:/Projects/bunker-media/references/characters/'
O = '.preview/nb3/in/'
W, H = 2496, 1664
PX = 9.6                      # пикселей в см
FLOOR = H + 46 * PX           # низ страницы — примерно по колено

def y(cm): return int(FLOOR - cm * PX)

def door(x0, w=92):
    im = Image.new('L', (W, H), 244); d = ImageDraw.Draw(im)
    x1 = x0 + int(w * PX); c = 120
    for a, b in ((x0, -1), (x1, 1)):
        d.line([(a, y(206)), (a, H)], fill=c, width=7)
        d.line([(a + b * 105, y(216)), (a + b * 105, H)], fill=c, width=6)
    d.line([(x0, y(206)), (x1, y(206))], fill=c, width=7)
    d.line([(x0 - 105, y(216)), (x1 + 105, y(216))], fill=c, width=6)
    for h in (104, 98): d.line([(x0, y(h)), (x1, y(h))], fill=185, width=5)
    return im

def figure(path, top, bottom, cm, mirror=False):
    # top, bottom — доли высоты фото: макушка и подошва; cm — рост
    a = Image.open(glob.glob(R + path, recursive=True)[0]).convert('L')
    if mirror: a = a.transpose(0)
    s = cm * PX / ((bottom - top) * a.height)
    n = np.asarray(a, float); bg = np.median(n[:, :40], axis=1)[:, None]
    n = np.clip(n / bg, 0, 1); n[n > .9] = 1
    n[:, :int(a.width * .28)] = 1; n[:, int(a.width * .7):] = 1
    a = Image.fromarray((n * 255).astype('uint8')).resize((int(a.width * s), int(a.height * s)), 3)
    return a, int(top * a.height)

def put(page, fig, cx, cm):
    a, t = fig; l = Image.new('L', page.size, 255)
    l.paste(a, (cx - a.width // 2, y(cm) - t))
    return Image.fromarray((np.asarray(page, float) * np.asarray(l, float) / 255).astype('uint8'))

def save(im, n): im.filter(ImageFilter.GaussianBlur(11)).resize((1248, 832), 3).convert('RGB').save(O + n, quality=90)

save(put(door(620), figure('gabriel/**/GB_body_34_v2.png', .095, .98, 175), 1010, 175), 'pm07.jpg')
save(put(door(980), figure('kate/**/KT_body_front_v1c.png', .115, .97, 168), 1400, 168), 'pm09.jpg')
save(put(door(760), figure('emma/**/EM_body_34_blazer_v1.png', .09, .97, 170), 1200, 170), 'pm13.jpg')
p = Image.open('E:/Projects/bunker-media/case_frames/nb3/LJ-04.jpg').convert('L').resize((1248, 832), 3)
p.filter(ImageFilter.GaussianBlur(5)).convert('RGB').save(O + 'pm04.jpg', quality=90)
