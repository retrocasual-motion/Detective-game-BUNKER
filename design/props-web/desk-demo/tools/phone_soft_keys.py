# phone_soft_keys.py <папка tex> — у телефона остаются три служебные кнопки: «стереть знак», «сброс», «повтор» (автор 08.12: все, кроме громкой связи).
# На картах верха телефона (ph_top_*: цвет в четырёх вариантах, рельеф, шероховатость) ряд из четырёх кнопок закрывается пластиком корпуса
# (полоски того же фото сразу над и под рядом кнопок, развёрнутые слева направо: зерно и пылинки те же, что вокруг; яркость подогнана, край мягкий), затем три кнопки ставятся на новые места —
# каждая над своим столбцом цифр (по центру столбца). Исходные карты хранятся в <tex>/_pre_soft_keys/ — сценарий всегда считает от них.
import sys, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
T = sys.argv[1]; BK = os.path.join(T, '_pre_soft_keys'); os.makedirs(BK, exist_ok=True)
FILES = ('ph_top_a.jpg', 'ph_top_pba.jpg', 'ph_top_pbb.jpg', 'ph_top_pbc.jpg', 'ph_top_n.png', 'ph_top_orm.jpg', '_ph_top_view.jpg')
OLD = ((0.427, 0.535), (0.561, 0.666), (0.694, 0.8)); NEW = ((0.4675, 0.5755), (0.626, 0.731), (0.7825, 0.8885)); V = (0.248, 0.300)      # «стереть», «сброс», «повтор»: где были и где стоят (доли карты, как в scene.js; центры — над столбцами цифр)
BAND = (0.415, 0.2384, 0.945, 0.3095)      # полоса с четырьмя кнопками (с ободками)
def feather(size, box, r, blur):
    m = Image.new('L', size, 0); ImageDraw.Draw(m).rounded_rectangle(box, r, fill=255); return m.filter(ImageFilter.GaussianBlur(blur))
for name in FILES:
    src = os.path.join(BK, name)
    if not os.path.exists(src): shutil.copy2(os.path.join(T, name), src)
    im = Image.open(src).convert('RGB'); W, H = im.size; px = lambda u, v: (int(round(u * W)), int(round(v * H)))
    x0, y0 = px(BAND[0], BAND[1]); x1, y1 = px(BAND[2], BAND[3]); out = im.copy(); h1 = (y1 - y0) // 2; h2 = (y1 - y0) - h1; ov = 10
    top = im.crop((x0, y0 - h1 - ov, x1, y0)).transpose(Image.FLIP_LEFT_RIGHT); bot = im.crop((x0, y1, x1, y1 + h2 + ov)).transpose(Image.FLIP_LEFT_RIGHT)      # пластик над рядом и под рядом
    pt = Image.new('RGB', (x1 - x0, y1 - y0)); pt.paste(top, (0, 0)); ramp = Image.new('L', bot.size, 255); ImageDraw.Draw(ramp).rectangle((0, 0, bot.width, ov), fill=0)
    ramp = ramp.filter(ImageFilter.GaussianBlur(ov / 3)); pt.paste(bot, (0, h1 - ov), ramp)      # посередине полоски сходятся плавно (переход целиком там, где есть обе)
    patch = np.asarray(pt, np.float32)
    if '_n.' not in name:      # крупные пятна яркости — как у пластика вокруг (плавно от кромки над рядом к кромке под ним), зерно и пылинки — свои; у карты рельефа не трогаем
        full = np.asarray(im, np.float32); R = 28
        def edge(ya, yb):
            e = Image.fromarray(np.repeat(full[ya:yb, x0:x1].mean(axis=0)[None], 8, axis=0).astype(np.uint8)).filter(ImageFilter.GaussianBlur(R)); return np.asarray(e, np.float32)[4]
        ea = edge(y0 - 14, y0 - 2); eb = edge(y1 + 2, y1 + 14); t = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]
        hp = lambda q: np.asarray(q, np.float32) - np.asarray(q.filter(ImageFilter.GaussianBlur(R)), np.float32)      # зерно и пылинки каждой полоски отдельно: над рядом пластик светлее, чем под ним, и общий замер оставил бы ступеньку на стыке
        g = np.zeros((y1 - y0, x1 - x0, 3), np.float32); g[:h1 + ov] = hp(top); k = np.asarray(ramp, np.float32)[:, :, None] / 255; g[h1 - ov:] = g[h1 - ov:] * (1 - k) + hp(bot) * k
        patch = np.clip(g + ea[None] * (1 - t) + eb[None] * t, 0, 255)
    p = Image.fromarray(patch.astype(np.uint8)); out.paste(p, (x0, y0), feather(p.size, (8, 6, p.width - 8, p.height - 6), 10, 3.5))
    for (ou0, ou1), (nu0, nu1) in zip(OLD, NEW):      # кнопка с ободком и тенью — на новое место
        m = 16; kx0, ky0 = px(ou0, V[0]); kx1, ky1 = px(ou1, V[1]); nx0 = px(nu0, V[0])[0] + ((px(nu1, 0)[0] - px(nu0, 0)[0]) - (kx1 - kx0)) // 2
        k = im.crop((kx0 - m, ky0 - m, kx1 + m, ky1 + m)); out.paste(k, (nx0 - m, ky0 - m), feather(k.size, (5, 5, k.width - 5, k.height - 5), 12, 3))
    if name.endswith('.png'): out.save(os.path.join(T, name), optimize=True)
    else: out.save(os.path.join(T, name), quality=92, subsampling=0)
    print(name, out.size, os.path.getsize(os.path.join(T, name)) // 1024, 'КБ', flush=True)
