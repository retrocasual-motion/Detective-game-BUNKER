"""Опись 27: сборка листа инженерного блокнота — рука Дэна, подписи Эммы и Дэна, штамп бюро и отметка Коннора.

Порядок (как записка 44, note_compose.py): бумага и рука — разными кадрами NB3; вырезки (hand_extract / sig_extract)
ставятся по сетке блокнота: базовая линия строки — на линию сетки, масштаб общий у одной руки (по высоте строчных),
толщина штриха подгоняется под шариковую ручку (ink_even.adjust), чернила кладутся умножением на бумагу.
Штамп бюро — вёрстка (знак ART-60 одним цветом + текст бюро по-русски) × неровная краска (плотность с образца
штемпельной краски библиотеки следов W10, крапины, мягкий край), лёгкий поворот.

python -P -E -X utf8 compose27.py recipe.json
"""
import json, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, __file__.replace('\\', '/').rsplit('/', 2)[0])
from ink_even import adjust, measure


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def dense_rows(al):
    cnt = (al > 80).sum(1); r = np.where(cnt >= cnt.max() * 0.35)[0]
    return r[0], r[-1]


def fit_stroke(p, w, stroke):
    best = None
    for k in range(-6, 7):
        for g in (1.3, 1.15, 1.0, 0.9, 0.8, 0.7):
            q = adjust(p, k, g)
            if (q[..., 3] > 120).sum() < (p[..., 3] > 120).sum() * 0.25: continue   # эрозия съела штрих
            d, wd = measure(q, w)
            if not (np.isfinite(d) and np.isfinite(wd)): continue
            e = abs(wd - stroke) / stroke + abs(d - 0.78) * 0.5
            if best is None or e < best[0]: best = (e, k, g, d, wd)
    return best[1:] if best else (0, 1.0, float('nan'), float('nan'))


def stamp(sp):
    """Маска штампа (0..1) и его цвет."""
    W, H = sp['size']
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    d.rectangle((3, 3, W - 4, H - 4), outline=255, width=4)
    d.rectangle((11, 11, W - 12, H - 12), outline=255, width=2)
    mk = Image.open(sp['mark']).convert('RGBA'); ms = sp['mark_px']
    mk = mk.resize((ms, ms), Image.LANCZOS); a = np.asarray(mk).astype(np.float32)
    ink = (a[..., 3] / 255) * np.clip((200 - a[..., :3].mean(2)) / 160, 0, 1)    # синее — краска, белое — пусто
    m.paste(Image.fromarray((ink * 255).astype(np.uint8)), (22, (H - ms) // 2), Image.fromarray((ink * 255).astype(np.uint8)))
    f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', 10)
    x = 22 + ms + 16
    for t, size, var, y in sp['lines']:
        f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', size); f.set_variation_by_name(var)
        d.text((x, y), t, fill=255, font=f)
    ly = sp['date_line_y']; d.line((x + sp['date_line_x'], ly, W - 26, ly), fill=255, width=2)
    al = np.asarray(m.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
    # неровная краска: плотность с настоящего оттиска (W10), крапины, слабее к одному краю
    tex = np.asarray(Image.open(sp['ink_texture']).convert('L'), np.float32)
    ty, tx = sp['texture_at']; tex = tex[ty:ty + H, tx:tx + W]
    dens = np.clip((250 - tex) / 200, 0, 1); dens = 0.45 + 0.55 * dens / max(dens.max(), 1e-3)
    rng = np.random.default_rng(27)
    speck = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 1.1)
    speck = np.clip((speck - 0.45) / 0.14, 0, 1)
    side = np.linspace(1.0, sp.get('fade', 0.78), W)[None, :]
    al = al * dens * (0.55 + 0.45 * speck) * side * sp.get('strength', 0.9)
    img = Image.fromarray((np.clip(al, 0, 1) * 255).astype(np.uint8)).rotate(sp['angle'], resample=Image.BICUBIC, expand=True)
    return np.asarray(img, np.float32) / 255, hexrgb(sp['ink'])


def main():
    rc = json.load(open(sys.argv[1], encoding='utf-8'))
    paper = np.asarray(Image.open(rc['paper']).convert('RGB')).astype(np.float32)
    out = paper.copy(); ppm = rc['px_per_mm']; stroke = rc['stroke_mm'] * ppm; rep = []
    scales = {}
    for gname, g in rc['groups'].items():          # общий масштаб руки: медиана высоты строчных по эталонным строкам
        hs = [np.subtract(*dense_rows(np.asarray(Image.open(f))[..., 3])[::-1]) for f in g['ref']]
        scales[gname] = g['xh_mm'] * ppm / float(np.median(hs))

    def put(al, ink, x0, y0):
        h, w = al.shape
        reg = out[y0:y0 + h, x0:x0 + w]; al = al[:reg.shape[0], :reg.shape[1], None]
        out[y0:y0 + h, x0:x0 + w] = reg * (1 - al * (1 - ink))

    for it in rc['items']:
        if it.get('stamp'):
            al, ink = stamp(rc['stamp'])
            put(al, ink, it['x'], it['y'])
            rep.append({'stamp': [it['x'], it['y'], al.shape[1], al.shape[0]]}); continue
        p = np.asarray(Image.open(it['file']).convert('RGBA'))
        if 'cut' in it: p = p[:, it['cut'][0]:it['cut'][1]]
        if 'width_mm' in it: s = it['width_mm'] * ppm / p.shape[1]
        else: s = scales[it['group']]
        w = max(round(p.shape[1] * s), 1)
        k, g, d, wd = fit_stroke(p, w, stroke)
        q = Image.fromarray(adjust(p, k, g), 'RGBA')
        q = q.resize((w, max(round(q.height * s), 1)), Image.LANCZOS)
        if it.get('rot'): q = q.rotate(it['rot'], resample=Image.BICUBIC, expand=True)
        a = np.asarray(q, np.float32)[..., 3] / 255
        t, b = dense_rows((a * 255).astype(np.uint8))
        x0 = it['x']; y0 = round(it['y'] - b) + it.get('lift', -2)
        put(a, hexrgb(it['ink']), x0, y0)
        rep.append({'file': it['file'].rsplit('/', 1)[-1], 'cut': it.get('cut'), 'k': k, 'g': g, 'stroke_px': round(wd, 2), 'at': [x0, y0, a.shape[1], a.shape[0]]})
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(rc['out'])
    json.dump({'scales': scales, 'target_stroke_px': stroke, 'items': rep}, open(rc['out'][:-4] + '.json', 'w'), indent=1)
    print(json.dumps({k: round(v, 3) for k, v in scales.items()}), len(rep))


if __name__ == '__main__':
    main()
