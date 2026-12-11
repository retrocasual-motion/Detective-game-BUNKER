# sheet_variants.py — болванки листа описи для планшета: сколько строк на странице и каким кеглем (вопрос автора 11.12:
# «всё на одной странице очень мелко — может, несколько страниц, но шрифт крупнее») и место карандашной галочки OP-A.
# Строки — из файла игрока без изменений (длинные переносятся, не обрезаются). Галочки — пример состояния: в игре их ставит
# просмотрщик у номера строки, когда материал открыт (app.css, tr.inventory-done); здесь нарисованы на нескольких строках.
# python -E -P -X utf8 sheet_variants.py <textures/full/sheet_blank_a.webp> <опись.md> <папка>
import sys, os, io, re, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
blank, src_md, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
SW, SH = 210.0, 297.0; SPX = 2048 / SW; SWp, SHp = 2048, int(round(SH * SPX)); mmp = lambda v: int(round(v * SPX))
BLUE, INK, GREY, PENCIL = (28, 52, 110), (38, 36, 34), (88, 84, 80), (93, 90, 85); FONT = 'C:/Windows/Fonts/bahnschrift.ttf'
MARK = 'E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'
def bahn(sz, name='Condensed'):
    f = ImageFont.truetype(FONT, int(round(sz)))
    try: f.set_variation_by_name(name)
    except Exception: pass
    return f
txt = io.open(src_md, encoding='utf-8').read().splitlines()
rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in txt if re.match(r'^\|\s*\d', l)]
head = [l.strip() for l in txt if l.strip() and not l.startswith('|')]; title = head[0].lstrip('# ').strip(); sub = head[1] if len(head) > 1 else ''
paper = np.asarray(Image.open(blank).convert('RGB').resize((SWp, SHp), Image.LANCZOS))

def tick(d, x, y, h, seed):      # карандашная галочка: два штриха, лёгкий наклон, неровный нажим
    rs = np.random.RandomState(seed); a = h * (0.9 + 0.2 * rs.rand()); p = [(x, y + a * 0.55), (x + a * 0.32 + rs.randn() * 1.5, y + a * 0.98), (x + a * (0.95 + 0.2 * rs.rand()), y + a * (0.02 + 0.1 * rs.rand()))]
    for k in range(3): d.line([(q[0] + rs.randn() * 0.8, q[1] + rs.randn() * 0.8) for q in p], fill=PENCIL + (150,), width=max(2, int(h * 0.09)), joint='curve')

def page(n_pages, k, part, ticks=()):
    """k — страница (0…), part — её строки; первая страница — с шапкой бюро, следующие — только заголовок описи и графы."""
    fs = {1: 2.75, 2: 4.2, 3: 5.3}[n_pages]; T = Image.new('RGBA', (SWp, SHp), (0, 0, 0, 0)); d = ImageDraw.Draw(T); x0, x1 = mmp(19), mmp(SW - 15); y = mmp(30)
    if k == 0:
        mk = Image.open(MARK).convert('RGBA'); hmk = mmp(9); mk = mk.resize((int(mk.width * hmk / mk.height), hmk), Image.LANCZOS); T.alpha_composite(mk, (x0, y - mmp(1)))
        d.text((x0 + mk.width + mmp(3), y), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=bahn(mmp(3.1), 'SemiBold Condensed'), fill=BLUE + (255,)); y += mmp(11)
        d.text((x0, y), title, font=bahn(mmp(6.0), 'Bold Condensed'), fill=INK + (255,)); y += mmp(8.6); d.text((x0, y), sub, font=bahn(mmp(3.0)), fill=GREY + (255,)); y += mmp(6.2)
    else:
        d.text((x0, y), title, font=bahn(mmp(4.2), 'SemiBold Condensed'), fill=INK + (255,)); y += mmp(7.5)
    d.line((x0, y, x1, y), fill=BLUE + (255,), width=max(2, mmp(0.35))); y += mmp(1.2)
    fn, ft, fh = bahn(mmp(fs), 'SemiBold Condensed'), bahn(mmp(fs)), bahn(mmp(2.75), 'SemiBold Condensed')
    c1 = x0 + mmp(13 + (fs - 2.75) * 4.2); c2 = x0 + mmp(118 - (fs - 2.75) * 3.0)      # графа номера шире: в ней же место галочки
    d.text((x0, y), '№', font=fh, fill=GREY + (255,)); d.text((c1, y), 'Материал', font=fh, fill=GREY + (255,)); d.text((c2, y), 'Где', font=fh, fill=GREY + (255,)); y += mmp(4.6)
    d.line((x0, y - mmp(0.6), x1, y - mmp(0.6)), fill=(120, 116, 110, 255), width=max(1, mmp(0.15)))
    def wrap(t, f, w):
        ls, cur = [], ''
        for wd in t.split():
            if not cur or d.textlength(cur + ' ' + wd, font=f) <= w: cur = (cur + ' ' + wd).strip()
            else: ls.append(cur); cur = wd
        return ls + [cur] if cur else ls or ['']
    lh = mmp(fs * 1.22); cells = [(wrap(r[1], ft, c2 - c1 - mmp(3)), wrap(r[2] if len(r) > 2 else '', ft, x1 - c2)) for r in part]
    need = sum(max(len(a), len(b)) * lh for a, b in cells); pad = (mmp(SH - 20) - y - need) / len(part); assert pad > mmp(0.8), ('не помещается', n_pages, k, pad / SPX)
    pad = min(pad, mmp(fs * 1.6))
    for i, (r, (a, b)) in enumerate(zip(part, cells)):
        yy = y + pad / 2; d.text((x0, yy), r[0], font=fn, fill=BLUE + (255,))
        for j, t in enumerate(a): d.text((c1, yy + j * lh), t, font=ft, fill=INK + (255,))
        for j, t in enumerate(b): d.text((c2, yy + j * lh), t, font=ft, fill=(70, 66, 62, 255))
        if i in ticks: tick(d, x0 + d.textlength(r[0], font=fn) + mmp(fs * 0.45), yy - mmp(fs * 0.25), mmp(fs * 1.25), 7 + i * 13 + n_pages)
        y += max(len(a), len(b)) * lh + pad; d.line((x0, y - 1, x1, y - 1), fill=(196, 190, 178, 255), width=1)
    if n_pages > 1: s = 'лист %d из %d' % (k + 1, n_pages); f = bahn(mmp(2.9)); d.text((x1 - d.textlength(s, font=f), mmp(SH - 14)), s, font=f, fill=GREY + (255,))
    ta = np.asarray(T).astype(np.float32); al = cv2.GaussianBlur(ta[:, :, 3] / 255, (0, 0), 0.5)[:, :, None] * 0.93
    return Image.fromarray((paper * (1 - al) + (paper / 255.0) * ta[:, :, :3] * al).round().clip(0, 255).astype(np.uint8))

for n in (1, 2, 3):
    per = math.ceil(len(rows) / n)
    for k in range(n):
        part = rows[k * per:(k + 1) * per]; im = page(n, k, part, ticks=(0, 1, 2, 4, 5, 8) if k == 0 else ())
        im.save(os.path.join(out, 'clip_sheet_v%d_p%d.webp' % (n, k + 1)), quality=92); print(n, k + 1, len(part), 'строк')
