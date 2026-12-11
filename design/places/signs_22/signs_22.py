"""Подписи на табличках кадров 22 (решение автора SN-A, 11–12.12; текст не генерируется — кодом).
22-01: охра со стрелкой у двери восточной лестницы → «← НИЖНИЙ УРОВЕНЬ», мелко «узел связи · кладовая» (по 07).
22-12: погашенный красный короб над дверью площадки → «ВЫХОД».
Цвет букв — по образцу в самом кадре (стрелка 22-01; светлая рамка короба 22-12), край мягкий как у стрелки,
текст рисуется в 4× по четырёхугольнику таблички и уменьшается (без «плывущих» букв), фактура таблички сохраняется.
Запуск: python signs_22.py 2201 SRC OUT | python signs_22.py 2212 SRC OUT"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
which, src, out = sys.argv[1:4]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); Hh, W = im.shape[:2]
K = 4
def font(sz, var):
    f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', int(sz*K))
    try: f.set_variation_by_name(var)
    except Exception: pass
    return f
def mask_in_quad(draw_fn, qw, qh, quad, blur):
    """рисуем в плоском прямоугольнике qw×qh (в px кадра) ×K, кладём по quad с суперсэмплингом"""
    L = Image.new('L', (qw*K, qh*K), 0); draw_fn(ImageDraw.Draw(L), qw*K, qh*K)
    flat = np.asarray(L).astype(np.float32)/255
    q4 = (np.float32(quad) - np.float32(quad).min(0) + 2)*K
    bw, bh = int(q4[:, 0].max())+3*K, int(q4[:, 1].max())+3*K
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [qw*K, 0], [qw*K, qh*K], [0, qh*K]]), q4)
    big = cv2.warpPerspective(flat, M, (bw, bh), flags=cv2.INTER_LINEAR)
    small = cv2.resize(big, (bw//K, bh//K), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), blur)
    m = np.zeros((Hh, W), np.float32); ox, oy = (np.float32(quad).min(0) - 2).astype(int)
    m[oy:oy+small.shape[0], ox:ox+small.shape[1]] = small
    return m
if which == '2201':
    x0, x1, y0, y1 = 2608, 2720, 966, 1098
    plate = im[y0:y1, x0:x1].copy(); lum = plate.mean(2)
    arrow = lum > np.percentile(lum, 93)
    ink = np.median(plate[arrow], 0)*0.5 + np.array([222., 212., 178.])*0.5   # между стрелкой кадра и чистым кремом (автор 12.12: «средний вариант»)
    ochre = np.median(plate[~arrow], 0)
    # снять старую стрелку: охра + фактура таблички (верхняя полоса без стрелки)
    amk = cv2.dilate(arrow.astype(np.uint8), np.ones((9, 9), np.uint8))
    filled = np.dstack([cv2.inpaint(np.clip(plate[..., c], 0, 255).astype(np.uint8), amk, 9, cv2.INPAINT_TELEA)
                        for c in range(3)]).astype(np.float32)
    lo = cv2.GaussianBlur(filled, (0, 0), 8)                   # свет таблички без старой стрелки
    am = cv2.dilate(arrow.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32)
    am = cv2.GaussianBlur(am, (0, 0), 1.5)[..., None]
    tex = im[y0+3:y0+28, x0:x1]; tex = tex - cv2.GaussianBlur(tex, (0, 0), 4)
    T = np.tile(tex, (6, 1, 1))[:y1-y0]
    clean = plate*(1-am) + (ochre*(lo.mean(2)/lo.mean())[..., None] + T)*am
    out_im = im.copy(); out_im[y0:y1, x0:x1] = clean
    def draw(d, w, h):
        k = K; ax, ay = 10*k, 22*k
        d.polygon([(ax, ay), (ax+14*k, ay-11*k), (ax+14*k, ay-4*k), (ax+40*k, ay-4*k), (ax+40*k, ay+4*k),
                   (ax+14*k, ay+4*k), (ax+14*k, ay+11*k)], fill=255)
        fb, fs = font(17, 'Bold Condensed'), font(12, 'Bold Condensed')
        d.text((10*k, 44*k), "НИЖНИЙ", font=fb, fill=255); d.text((10*k, 64*k), "УРОВЕНЬ", font=fb, fill=255)
        d.line((10*k, 88*k, w-12*k, 88*k), fill=255, width=int(1.3*k))
        d.text((10*k, 94*k), "узел связи", font=fs, fill=255); d.text((10*k, 110*k), "кладовая", font=fs, fill=255)
    quad = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
    m = mask_in_quad(draw, x1-x0, y1-y0, quad, 0.4)
    edge = np.zeros((Hh, W), np.float32); edge[:, :2717] = 1   # правый край закрыт колонной
    m *= edge
    shade = np.clip(cv2.GaussianBlur(out_im.mean(2), (0, 0), 6)/np.median(cv2.GaussianBlur(out_im.mean(2), (0, 0), 6)[y0:y1, x0:x1]), 0.85, 1.12)[..., None]
    grain = (np.random.default_rng(3).normal(0, 2.5, (Hh, W, 1))).astype(np.float32)
    res = out_im*(1-m[..., None]) + (ink*shade + grain)*m[..., None]
    print('ink', ink.round(), 'ochre', ochre.round())
else:
    quad = [[2279, 116], [2515, 151], [2518, 212], [2281, 177]]   # красное поле короба (TL TR BR BL)
    reg = im[100:230, 2255:2535].reshape(-1, 3); lum = reg.mean(1)
    frame = np.median(reg[lum > np.percentile(lum, 98)], 0)         # светлая рамка короба
    red = np.median(im[140:170, 2320:2480].reshape(-1, 3), 0)
    ink = (frame*0.85 + red*0.15)*1.35                               # погашенный короб: белые буквы под красным стеклом; ярче (автор 12.12)
    qw, qh = 240, 62
    def draw(d, w, h):
        f = font(32, 'Bold')
        t = "ВЫХОД"; bb = d.textbbox((0, 0), t, font=f)
        d.text(((w-(bb[2]-bb[0]))/2-bb[0], (h-(bb[3]-bb[1]))/2-bb[1]), t, font=f, fill=255)
    m = mask_in_quad(draw, qw, qh, quad, 0.4)
    res = im*(1-m[..., None]) + ink*m[..., None]
    print('ink', ink.round(), 'frame', frame, 'red', red)
Image.fromarray(np.clip(res, 0, 255).astype('uint8')).save(out)
