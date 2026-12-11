# make_maps.py — карты планшета с описью из фотографий NB3 (CB-1 лицо с зажимом, CB-2 оборот, CB-3 чистый лист).
#
# Порядок (как у папки дела, casefolder/tools/make_maps.py): фото строго в лоб на сером фоне →
#   1) найти вещь (доска — по синему, лист — по светлому), выровнять и привести к точному размеру;
#   2) лицо доски: зажим с фото убирается (на его месте — та же доска, взятая ниже), зажим — отдельные детали модели:
#      поддон с заклёпками, валик, ушко для гвоздя — вырезки того же фото;
#   3) оборот — зеркально (генератор повторил царапины лица; зеркало разводит рисунок двух сторон);
#   4) лист: бумага с фото, строки описи — вёрсткой из файла игрока (player/04__опись_дела.md), шрифт бюро; новых текстов нет.
#      Это заглушка листа 04 до листа TECH: игра кладёт свой лист через setSheet и ставит галочки (OP-A);
#   5) рельеф — из яркости (крапление пластика, царапины, волокно бумаги), нормаль OpenGL; шероховатость — из фото;
#   6) тени-подложки: лист на доске, валик и скоба на листе (альфа).
# Запуск:  python make_maps.py <gen_dir> <out_dir> <опись.md>      → <out_dir>/full и <out_dir>/low
import sys, os, io, re, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

gen, out, src_md = sys.argv[1], sys.argv[2], sys.argv[3]
BW, BH = 229.0, 318.0                        # доска, мм (9 × 12,5 дюйма)
PX = 2048 / BW; W, H = 2048, int(round(BH * PX))            # 8,94 точки на мм
SW, SH = 210.0, 297.0; SX0, SZ0 = (BW - SW) / 2, 13.0        # лист А4: по середине, верх — у валика
SPX = 2048 / SW; SWp, SHp = 2048, int(round(SH * SPX))       # 9,75 точки на мм
# детали зажима на фото, мм от левого верхнего угла доски (замер по фото CB-1, 12 точек на мм)
TRAY = (64.0, 12.2, 164.8, 34.25); TUBE = (70.0, 3.25, 158.75, 11.6); TAB = (107.3, -9.1, 121.4, 3.8); HOLE = (114.3, -0.5, 3.5)
WIRE = dict(xl=67.5, xr=160.8, z0=6.5, zf=29.25, d=1.8); RIVETS = [(78.2, 21.75), (150.4, 22.0)]
BLUE, INK = (28, 52, 110), (38, 36, 34); FONT = 'C:/Windows/Fonts/bahnschrift.ttf'
MARK = 'E:/Projects/bunker-media/assets/13_brands/bureau/bureau_blackwood_mark.png'


def bahn(sz, name='Condensed'):
    f = ImageFont.truetype(FONT, int(round(sz)))
    try: f.set_variation_by_name(name)
    except Exception: pass
    return f


def read(f): return cv2.imread(f, cv2.IMREAD_COLOR)[:, :, ::-1].copy()


def rectify(rgb, mask, size, pad_mm=(0, 0, 0, 0), mm=(BW, BH)):
    """выровнять вещь по её контуру и привести к size; pad_mm — поля вокруг (л, в, п, н), мм — для деталей за краем доски."""
    cs, _ = cv2.findContours(mask.astype(np.uint8) * 255, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); c = max(cs, key=cv2.contourArea)
    (cx, cy), _, ang = cv2.minAreaRect(c); ang = ((ang + 45) % 90) - 45
    M = cv2.getRotationMatrix2D((cx, cy), ang, 1.0); hh, ww = rgb.shape[:2]
    rot = cv2.warpAffine(rgb, M, (ww, hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); mk = cv2.warpAffine(mask.astype(np.uint8) * 255, M, (ww, hh)) > 127
    ys, xs = np.where(mk); x0, x1 = np.percentile(xs, 0.2), np.percentile(xs, 99.8) + 1; y0, y1 = np.percentile(ys, 0.2), np.percentile(ys, 99.8) + 1
    kx, ky = (x1 - x0) / mm[0], (y1 - y0) / mm[1]; l, t, r, b = pad_mm
    src = np.float32([[x0 - l * kx, y0 - t * ky], [x1 + r * kx, y0 - t * ky], [x0 - l * kx, y1 + b * ky]]); dst = np.float32([[0, 0], [size[0], 0], [0, size[1]]])
    print('   угол %.3f°, %.2f × %.2f точек на мм' % (ang, kx, ky))
    return cv2.warpAffine(rot, cv2.getAffineTransform(src, dst), size, flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)


def blue_mask(rgb): f = rgb.astype(np.int32); return (f[:, :, 2] > f[:, :, 0] + 25) & (f[:, :, 2] > 55)


def height_of(img, fine=1.0, k_s=0.6):
    """рельеф из яркости: мелкое (крапление, волокно) и царапины; крупные пятна света в рельеф не идут."""
    L = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    return (L - cv2.GaussianBlur(L, (0, 0), 2.2)) * fine + (cv2.GaussianBlur(L, (0, 0), 1.2) - cv2.GaussianBlur(L, (0, 0), 7)) * k_s


def normal_of(h, k=3.0):
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    n = np.dstack([-gx * k, gy * k, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return ((n * 0.5 + 0.5) * 255).round().astype(np.uint8)


def rough_of(img, base, k):
    """царапины и потёртости светлее — шероховатее; залоснённое (темнее среднего по месту) — глаже."""
    L = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255; d = cv2.GaussianBlur(L, (0, 0), 1.0) - cv2.GaussianBlur(L, (0, 0), 24)
    r = np.clip(base + d * k, 0.2, 1.0); g = (r * 255).round().astype(np.uint8); return np.dstack([g, g, g])


def save(arr, name, alpha=None, q=90, div=2):
    for sub, k in (('full', 1), ('low', div)):
        os.makedirs(os.path.join(out, sub), exist_ok=True); a = arr if alpha is None else np.dstack([arr, (alpha * 255).round().astype(np.uint8)])
        im = Image.fromarray(a); im = im if k == 1 else im.resize((max(4, im.size[0] // k), max(4, im.size[1] // k)), Image.LANCZOS); im.save(os.path.join(out, sub, name), quality=q, method=6)


def crop_mm(img, box, px=PX, off=(0, 0)):
    x0, z0, x1, z1 = box; return img[int(round((z0 + off[1]) * px)):int(round((z1 + off[1]) * px)), int(round((x0 + off[0]) * px)):int(round((x1 + off[0]) * px))].copy()


meta = {'board_mm': [BW, BH], 'px_per_mm': PX, 'sheet_mm': [SW, SH], 'sheet_at_mm': [SX0, SZ0], 'tray_mm': TRAY, 'tube_mm': TUBE, 'tab_mm': TAB, 'hole_mm': HOLE, 'wire_mm': WIRE, 'rivets_mm': RIVETS}
# ---------------- лицо: доска без зажима и детали зажима
print('лицо'); f0 = read(os.path.join(gen, 'CB1_front.jpg')); PAD = 12.0
fr = rectify(f0, blue_mask(f0), (int(round((BW + 2 * PAD) * PX)), int(round((BH + 2 * PAD) * PX))), (PAD, PAD, PAD, PAD)); o = (PAD, PAD)
tray = crop_mm(fr, TRAY, off=o); tube = crop_mm(fr, TUBE, off=o); tab = crop_mm(fr, TAB, off=o)
bd = crop_mm(fr, (0, 0, BW, BH), off=o)[:H, :W]
# зажим убрать: на его место — доска, взятая на 46 мм ниже (то же крапление, свой рисунок царапин)
# (крупный тон — с соседней доски, мелкое — с участка ниже; блик кромки у верха не трогается, под ушком он взят с соседнего участка кромки)
m = np.zeros((H, W), np.uint8); x0, x1 = int((TRAY[0] - 7) * PX), int((TRAY[2] + 7) * PX); m[int(2.2 * PX):int((TRAY[3] + 10) * PX), x0:x1] = 1
t0, t1 = int((TAB[0] - 2) * PX), int((TAB[2] + 2) * PX); bd[:int(4.6 * PX), t0:t1] = bd[:int(4.6 * PX), t0 - int(24 * PX):t1 - int(24 * PX)]
sm = cv2.resize(bd, (W // 8, H // 8), interpolation=cv2.INTER_AREA); lf = cv2.inpaint(sm, cv2.dilate(cv2.resize(m, (W // 8, H // 8)), np.ones((5, 5), np.uint8)) * 255, 9, cv2.INPAINT_TELEA)
lf = cv2.GaussianBlur(cv2.resize(lf, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32), (0, 0), 10)
sh = np.roll(bd, -int(52 * PX), axis=0).astype(np.float32); hf = sh - cv2.GaussianBlur(sh, (0, 0), 10); mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2 * PX)[:, :, None]
bd = np.clip(bd * (1 - mf) + (lf + hf) * mf, 0, 255).round().astype(np.uint8)
# углы за скруглением: цвет дотянуть от доски (контур даёт геометрия)
bm = blue_mask(bd).astype(np.uint8); bm = cv2.erode(bm, np.ones((7, 7), np.uint8)); bd = cv2.inpaint(bd, ((1 - bm) * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA) if bm.min() == 0 else bd
save(bd, 'board_front_a.webp', q=90); hb = height_of(bd); save(normal_of(hb, 3.2), 'board_front_n.webp', q=92); save(rough_of(bd, 0.5, 2.2), 'board_front_r.webp', q=88)
side = bd[int(0.45 * H):int(0.45 * H) + 256, int(0.3 * W):int(0.3 * W) + 256]; save(side, 'plastic_a.webp', q=90, div=1); save(normal_of(height_of(side), 3.2), 'plastic_n.webp', q=92, div=1)
# детали зажима: на фото уже есть свой свет, поэтому рельеф из яркости — только мелкий и слабый (иначе металл выходит «чеканным»)
for arr, name in ((tray, 'clip_tray'), (tab, 'clip_tab')):
    save(arr, name + '_a.webp', q=92, div=1); save(normal_of(height_of(arr, 0.5, 0.25), 1.1), name + '_n.webp', q=92, div=1); save(rough_of(arr, 0.36, -0.8), name + '_r.webp', q=88, div=1)
# валик: с фото снят его собственный блик (средняя яркость каждой строки вдоль валика) — остаются царапины и налёт; свет даёт сцена
tf = tube.astype(np.float32); row = tf.mean(1, keepdims=True); tf = np.clip(tf / np.maximum(row, 1) * np.median(tf.reshape(-1, 3), 0), 0, 255); tf = cv2.GaussianBlur(tf, (0, 0), 0.6)
save(tf.round().astype(np.uint8), 'clip_tube_a.webp', q=92, div=1); save(normal_of(height_of(tf.round().astype(np.uint8), 0.5, 0.25), 1.1), 'clip_tube_n.webp', q=92, div=1)
pl = tray[int(0.3 * tray.shape[0]):int(0.3 * tray.shape[0]) + 96, int(0.35 * tray.shape[1]):int(0.35 * tray.shape[1]) + 192]; save(pl, 'metal_a.webp', q=92, div=1); save(normal_of(height_of(pl, 0.5, 0.25), 1.1), 'metal_n.webp', q=92, div=1)
meta['metal_rgb'] = [int(v) for v in np.median(pl.reshape(-1, 3), 0)]; meta['plastic_rgb'] = [int(v) for v in np.median(side.reshape(-1, 3), 0)]
# ---------------- оборот (зеркально)
print('оборот'); b0 = read(os.path.join(gen, 'CB2_back.jpg')); bk = rectify(b0, blue_mask(b0) | (b0.astype(np.int32).min(2) > 150) & False, (W, H))[:, ::-1].copy()
bm = blue_mask(bk).astype(np.uint8); riv = np.zeros((H, W), np.uint8); riv[int(8 * PX):int(30 * PX), int(40 * PX):int(190 * PX)] = 1      # заклёпки не синие — их не трогать
hole = ((1 - cv2.erode(bm, np.ones((7, 7), np.uint8))) * (1 - riv)).astype(np.uint8); bk = cv2.inpaint(bk, hole * 255, 5, cv2.INPAINT_TELEA) if hole.max() else bk
save(bk, 'board_back_a.webp', q=90); save(normal_of(height_of(bk), 3.2), 'board_back_n.webp', q=92); rb = rough_of(bk, 0.5, 2.2); mb = ((1 - bm) * riv).astype(np.float32); mb = cv2.GaussianBlur(mb, (0, 0), 1.5)
save(rb, 'board_back_r.webp', q=88); g = (np.clip(mb, 0, 1) * 255).round().astype(np.uint8); save(np.dstack([g, g, g]), 'board_back_m.webp', q=88)
# ---------------- лист: бумага с фото и строки описи вёрсткой
print('лист'); s0 = read(os.path.join(gen, 'CB3_sheet.jpg')); pm = s0.astype(np.int32).mean(2) > 190
sp = rectify(s0, pm, (SWp, SHp), mm=(SW, SH))
# след зажима на фото — в 44 мм от верха; у планшета скоба давит в 16 мм от верха листа: взять лист с 28-го мм и дотянуть (волокно это не меняет)
cut = int(round(29.3 * SPX)); sp = cv2.resize(sp[cut:], (SWp, SHp), interpolation=cv2.INTER_LANCZOS4)
edge = int(1.2 * SPX); sp[:edge] = sp[edge:2 * edge][::-1]                                           # верхняя кромка — чистый срез
Lp = sp.astype(np.float32); lo = cv2.GaussianBlur(Lp, (0, 0), 40); sp = np.clip(Lp - 0.45 * (lo - lo.mean((0, 1))), 0, 255).round().astype(np.uint8)   # крупные пятна света ослабить
# опись — на двух страницах (выбор автора 11.12: вариант 2 — «несколько страниц, но шрифт больше»): по 21 строке, кегль 4,2 мм;
# строки — из файла игрока без изменений, длинные переносятся; на второй странице — заголовок описи и графы; внизу «лист N из 2».
# У каждой строки после номера — пустая клетка для галочки (просьба автора 11.12). Самих галочек OP-A на карте нет: их ставит игра;
# места клеток (доли листа: x, y середины и сторона) — в meta.json, `boxes`.
txt = io.open(src_md, encoding='utf-8').read().splitlines(); GREY = (88, 84, 80); PAGES = 2; FS = 4.2; mmp = lambda v: int(round(v * SPX))
rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in txt if re.match(r'^\|\s*\d', l)]
head = [l.strip() for l in txt if l.strip() and not l.startswith('|')]; title = head[0].lstrip('# ').strip(); sub = head[1] if len(head) > 1 else ''
def page(k, part):
    T = Image.new('RGBA', (SWp, SHp), (0, 0, 0, 0)); d = ImageDraw.Draw(T); x0, x1 = mmp(19), mmp(SW - 15); y = mmp(30)
    if k == 0:
        try: mk = Image.open(MARK).convert('RGBA'); hmk = mmp(9); mk = mk.resize((int(mk.width * hmk / mk.height), hmk), Image.LANCZOS); T.alpha_composite(mk, (x0, y - mmp(1))); tx = x0 + mk.width + mmp(3)
        except Exception: tx = x0
        d.text((tx, y), 'ОКРУЖНОЕ БЮРО РАССЛЕДОВАНИЙ', font=bahn(mmp(3.1), 'SemiBold Condensed'), fill=BLUE + (255,)); y += mmp(11)
        d.text((x0, y), title, font=bahn(mmp(6.0), 'Bold Condensed'), fill=INK + (255,)); y += mmp(8.6); d.text((x0, y), sub, font=bahn(mmp(3.0)), fill=GREY + (255,)); y += mmp(6.2)
    else:
        d.text((x0, y), title, font=bahn(mmp(4.2), 'SemiBold Condensed'), fill=INK + (255,)); y += mmp(7.5)
    d.line((x0, y, x1, y), fill=BLUE + (255,), width=max(2, mmp(0.35))); y += mmp(1.2)
    fn, ft, fh = bahn(mmp(FS), 'SemiBold Condensed'), bahn(mmp(FS)), bahn(mmp(2.75), 'SemiBold Condensed'); bx = x0 + mmp(13.2); bs = mmp(FS * 0.92); c1 = bx + bs + mmp(3.2); c2 = x0 + mmp(118 - (FS - 2.75) * 3.0)
    d.text((x0, y), '№', font=fh, fill=GREY + (255,)); d.text((c1, y), 'Материал', font=fh, fill=GREY + (255,)); d.text((c2, y), 'Где', font=fh, fill=GREY + (255,)); y += mmp(4.6)
    d.line((x0, y - mmp(0.6), x1, y - mmp(0.6)), fill=(120, 116, 110, 255), width=max(1, mmp(0.15)))
    def wrap(t, f, w):
        ls, cur = [], ''
        for wd in t.split():
            if not cur or d.textlength(cur + ' ' + wd, font=f) <= w: cur = (cur + ' ' + wd).strip()
            else: ls.append(cur); cur = wd
        return ls + [cur] if cur else ls or ['']
    lh = mmp(FS * 1.22); cells = [(wrap(r[1], ft, c2 - c1 - mmp(3)), wrap(r[2] if len(r) > 2 else '', ft, x1 - c2)) for r in part]
    need = sum(max(len(a), len(b)) * lh for a, b in cells); pad = (mmp(SH - 20) - y - need) / len(part); assert pad > mmp(0.8), ('строки не помещаются на странице', k + 1, pad / SPX)
    pad = min(pad, mmp(FS * 1.6))
    for r, (a, b) in zip(part, cells):
        yy = y + pad / 2; d.text((x0, yy), r[0], font=fn, fill=BLUE + (255,)); by = yy + mmp(FS * 0.2)
        d.rectangle((bx, by, bx + bs, by + bs), outline=(96, 100, 112, 255), width=max(2, mmp(0.22))); BOXES.append([k + 1, r[0], round((bx + bs / 2) / SWp, 5), round((by + bs / 2) / SHp, 5), round(bs / SWp, 5)])
        for n, t in enumerate(a): d.text((c1, yy + n * lh), t, font=ft, fill=INK + (255,))
        for n, t in enumerate(b): d.text((c2, yy + n * lh), t, font=ft, fill=(70, 66, 62, 255))
        y += max(len(a), len(b)) * lh + pad; d.line((x0, y - 1, x1, y - 1), fill=(196, 190, 178, 255), width=1)
    s = 'лист %d из %d' % (k + 1, PAGES); f = bahn(mmp(2.9)); d.text((x1 - d.textlength(s, font=f), mmp(SH - 14)), s, font=f, fill=GREY + (255,))
    ta = np.asarray(T).astype(np.float32); al = cv2.GaussianBlur(ta[:, :, 3] / 255, (0, 0), 0.5)[:, :, None] * 0.93
    return (sp * (1 - al) + (sp / 255.0) * ta[:, :, :3] * al).round().clip(0, 255).astype(np.uint8)
per = -(-len(rows) // PAGES); BOXES = []
for k in range(PAGES): save(page(k, rows[k * per:(k + 1) * per]), 'sheet_a.webp' if k == 0 else 'sheet%d_a.webp' % (k + 1), q=92)
save(sp, 'sheet_blank_a.webp', q=90); save(normal_of(height_of(sp, 0.7, 1.6), 2.6), 'sheet_n.webp', q=92); meta['pages'] = PAGES; meta['rows_per_page'] = per; meta['boxes'] = BOXES      # [страница, номер строки, x, y, сторона] — доли ширины и высоты листа
meta['sheet_px'] = [SWp, SHp]; meta['rows'] = len(rows)
# ---------------- тени-подложки (альфа): лист на доске; валик и скоба на листе
def blur_mm(a, mm, px): return cv2.GaussianBlur(a, (0, 0), mm * px)
k = 4.0; w, h = int(BW * k), int(BH * k); a = np.zeros((h, w), np.float32); a[int(SZ0 * k):int((SZ0 + SH) * k), int(SX0 * k):int((SX0 + SW) * k)] = 1
# под самим листом тени нет: подложка лежит ниже листа, но рисуется после него
ins = cv2.erode(a, np.ones((5, 5), np.uint8)); u = np.clip(blur_mm(a, 1.3, k) * 1.25, 0, 1) * 0.5 * (1 - blur_mm(ins, 0.25, k)); g = (u * 255).round().astype(np.uint8); save(np.dstack([g, g, g]), 'shadow_sheet.webp', q=88, div=1)
k = 6.0; w, h = int(SW * k), int(46 * k); a = np.zeros((h, w), np.float32); lx = lambda v: int((v - SX0) * k); lz = lambda v: int((v - SZ0) * k)
a[lz(WIRE['zf']) - int(0.9 * k):lz(WIRE['zf']) + int(0.9 * k), lx(WIRE['xl']):lx(WIRE['xr'])] = 1
for xx in (WIRE['xl'], WIRE['xr']): a[0:lz(WIRE['zf']), lx(xx) - int(0.9 * k):lx(xx) + int(0.9 * k)] = 0.7
a[0:int(1.6 * k), lx(TUBE[0]):lx(TUBE[2])] = 1
u = np.clip(blur_mm(a, 0.8, k) * 1.5 + blur_mm(a, 3.0, k) * 1.1, 0, 1) * 0.6; g = (u * 255).round().astype(np.uint8); save(np.dstack([g, g, g]), 'shadow_clip.webp', q=88, div=1)
meta['shadow_clip_mm'] = [SX0, SZ0, SX0 + SW, SZ0 + 46]
json.dump(meta, open(os.path.join(out, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for sub in ('full', 'low'): print(sub, len(os.listdir(os.path.join(out, sub))), 'файлов, %.1f МБ' % (sum(os.path.getsize(os.path.join(out, sub, f)) for f in os.listdir(os.path.join(out, sub))) / 1e6))
