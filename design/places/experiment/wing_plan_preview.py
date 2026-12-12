import sys, os, json, math
sys.path.insert(0, 'design/places')
from PIL import Image, ImageDraw, ImageFont
import importlib
F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 30); FB = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 34)
FT = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 44)
STAFF = (236, 196, 140); VOL = (150, 190, 225); SERV = (200, 200, 200); CORR = (235, 228, 214); OTHER = (222, 222, 222)
def draw(variant, who, title):
    os.environ['RING_VARIANT'] = json.dumps({"P": dict(map_clean=True, **variant)})
    import ring_model as R; R = importlib.reload(R)
    md = R.model(); M = md['M']
    x0, x1, y0, y1 = -22, 18.5, -22, -4.9; S = 48
    W, H = int((x1 - x0) * S), int((y1 - y0) * S)
    im = Image.new('RGB', (W, H + 90), (40, 40, 40)); d = ImageDraw.Draw(im)
    P = lambda q: ((q[0] - x0) * S, (y1 - q[1]) * S + 90)
    for s in M.values():
        if s.lvl != 'up': continue
        n = s.name
        col = OTHER
        if n in who: col = STAFF if who[n][1] == 's' else VOL
        elif n in ('Душевая', 'Санузлы', 'Шлюз'): col = SERV
        elif s.kind == 'corr' or n == 'Коридор жилого блока': col = CORR
        for pl in s.polys: d.polygon([P(q) for q in pl], fill=col, outline=(60, 60, 60), width=3)
    for dr in md['D']:
        if dr.lvl != 'up': continue
        u = (math.cos(dr.ang), math.sin(dr.ang)); v = (-u[1], u[0])
        a = (dr.p[0] - v[0] * dr.w / 2, dr.p[1] - v[1] * dr.w / 2); b = (dr.p[0] + v[0] * dr.w / 2, dr.p[1] + v[1] * dr.w / 2)
        d.line([P(a), P(b)], fill=(200, 60, 40), width=7)
    for s in M.values():
        if s.lvl != 'up': continue
        pts = [q for pl in s.polys for q in pl]; cx = sum(q[0] for q in pts) / len(pts); cy = sum(q[1] for q in pts) / len(pts)
        n = s.name
        if n in who:
            t1 = n.replace('Жилая ', 'Ж-'); t2 = who[n][0]
            for k, (t, f) in enumerate(((t1, FB), (t2, F))):
                lines = t.split('\n')
                for j, ln in enumerate(lines):
                    w = d.textlength(ln, font=f); yy = P((cx, cy))[1] - 30 + k * 40 + j * 34
                    d.text((P((cx, cy))[0] - w / 2, yy), ln, font=f, fill=(20, 20, 20))
        elif n in ('Душевая', 'Санузлы', 'Шлюз', 'Медкабинет', 'Тоннель к порталу (BP1)', 'Склад мед.'):
            t = {'Коридор жилого блока': 'коридор', 'Тоннель к порталу (BP1)': 'тоннель', 'Общая зона': 'общий зал'}.get(n, n)
            w = d.textlength(t, font=F); d.text((P((cx, cy))[0] - w / 2, P((cx, cy))[1] - 15), t, font=F, fill=(60, 60, 60))
    d.text((20, im.size[1] - 70), title, font=FT, fill=(255, 255, 255)); d.text((330, 200), 'общий зал', font=F, fill=(60, 60, 60))
    return im
before = {'Жилая 1': ('Эмма + Кейт', 's'), 'Жилая 2': ('Мика', 'v'), 'Жилая 3': ('Лея', 'v'), 'Жилая 4': ('Ник', 'v'),
          'Жилая 5': ('Габриэль', 'v'), 'Жилая 6': ('Дэн', 's')}
after = {'Жилая 1': ('Эмма', 's'), 'Жилая 2': ('Кейт', 's'), 'Жилая 3': ('Адам', 's'), 'Жилая 4': ('Дэн', 's'),
         'Жилая 5': ('Габриэль', 'v'), 'Жилая 6': ('Ник', 'v'), 'Жилая 7': ('Мика', 'v'), 'Жилая 8': ('Лея', 'v')}
a = draw({}, before, 'было: 6 жилых');  b = draw({"wing_n": 5}, after, 'стало: 8 жилых — сотрудники (охра) у зала, добровольцы (голубые) дальше')
out = sys.argv[1]
a.save(out + '_before.png'); b.save(out + '_after.png')
print(a.size)
