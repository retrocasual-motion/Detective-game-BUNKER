"""Рваный край от NB3 на наши половины (ART-151, вариант края 2, автор 09.12).

Шаг 1 — кадр для NB3:
  python -P -E -X utf8 tear_nb3.py pair <51.png> <42.png> <кадр.jpg>
    кладёт половины (RGBA из tear_edge.py) на тёмный стол рядом, пишет кадр и <кадр>.json (где какая половина).
  Кадр + образец TL-367 → NB3 (промпт TEAR-2, design/documents/nb3/DOC_W_PROMPTS.md).
Шаг 2 — забрать край:
  python -P -E -X utf8 tear_nb3.py merge <кадр.jpg> <ответ NB3.jpg> <51.png> <42.png> <выход_префикс>
    для каждой половины: ответ NB3 переводится обратно в координаты листа; в полосе ±band мм вокруг нашего края
    прозрачность и цвет берутся из NB3 (волокно над тёмным столом полупрозрачно: a = (I − стол) / (бумага − стол)),
    вне полосы — наш лист без изменений. Пишет <префикс>_51.png, <префикс>_42.png (RGBA) и <префикс>.json
    (проверка: лишние/пропавшие чернила в полосе, px).
"""
import json, sys
import cv2, numpy as np

BG = 0.10            # тон стола в кадре
PLACE = {'51': (60, 40, 0.0), '42': (140, 150, -1.5)}   # сдвиг x, y (px) и поворот (°) на холсте +200 px


def load(p):
    return cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255


def affine(W, H, dx, dy, ang):
    m = cv2.getRotationMatrix2D((W / 2, H / 2), ang, 1); m[:, 2] += (dx, dy); return m


def pair(a51, a42, out):
    a, b = load(a51), load(a42); H, W = a.shape[:2]
    bg = np.full((H + 200, W + 200, 3), BG, np.float32)
    for img, key in ((a, '51'), (b, '42')):
        r = cv2.warpAffine(img, affine(W, H, *PLACE[key]), (W + 200, H + 200), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        al = r[..., 3:4]; sh = cv2.GaussianBlur(r[..., 3], (0, 0), 6)[..., None]
        bg = bg * (1 - 0.45 * np.roll(np.roll(sh, 6, 0), 4, 1)); bg = bg * (1 - al) + r[..., :3] * al
    cv2.imwrite(out, (bg * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    json.dump({'size': [W + 200, H + 200], 'sheet': [W, H], 'place': PLACE, 'bg': BG},
              open(out.rsplit('.', 1)[0] + '.json', 'w', encoding='utf-8'))


def merge(frame, nb3, a51, a42, pre, band_mm=3.0):
    meta = json.load(open(frame.rsplit('.', 1)[0] + '.json', encoding='utf-8'))
    CW, CH = meta['size']; W, H = meta['sheet']; K = W / 210.0
    n = cv2.imread(nb3).astype(np.float32) / 255
    n = cv2.resize(n, (CW, CH), interpolation=cv2.INTER_CUBIC)
    rep = {}
    for key, path in (('51', a51), ('42', a42)):
        ours = load(path)
        m = affine(W, H, *meta['place'][key])
        back = cv2.warpAffine(n, m, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderValue=(BG, BG, BG))
        al = ours[..., 3]
        # полоса вокруг нашего края
        edge = ((al > 0.02) & (al < 0.98)).astype(np.uint8) | (cv2.morphologyEx((al > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)))
        # только разрыв, не прямые края листа: всё у рамки листа (1 мм) выкинуть
        fr = int(1.0 * K); edge[:fr] = 0; edge[-fr:] = 0; edge[:, :fr] = 0; edge[:, -fr:] = 0
        dist = cv2.distanceTransform((1 - edge).astype(np.uint8), cv2.DIST_L2, 5) / K
        w = np.clip((band_mm - dist) / 1.0, 0, 1)                       # 1 в полосе, мягкий спад 1 мм
        # бумага рядом (наш цвет без букв) и прозрачность волокна по яркости
        lum = lambda x: x @ np.array([0.114, 0.587, 0.299], np.float32)
        # цвет бумаги у края: за краем нашего листа его нет — берём медиану бумаги без букв (волокно той же бумаги)
        sel = (al > 0.95) & (lum(ours[..., :3]) > 0.7) & (w > 0)
        paper = np.broadcast_to(np.median(ours[..., :3][sel], axis=0).astype(np.float32), ours[..., :3].shape)
        a_n = np.clip((lum(back) - BG) / np.maximum(lum(paper) - BG, 0.2), 0, 1)
        ink_ours = (lum(ours[..., :3]) < 0.55) & (al > 0.5)
        a_n = np.where(ink_ours, np.maximum(a_n, al), a_n)               # буквы у края — не дыры
        col = np.clip((back - BG * (1 - a_n[..., None])) / np.maximum(a_n[..., None], 0.05), 0, 1)
        # буквы у края — наши пиксели (NB3 не должен их ни тушить, ни растворять)
        keep = cv2.GaussianBlur(cv2.dilate(ink_ours.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.6)
        w = w * (1 - np.clip(keep * 1.5, 0, 1))
        # путь разрыва — наш (проверен по канону): NB3 даёт только фактуру, край не дальше ±0,6 мм от нашего
        r = int(0.6 * K) | 1; se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))
        lo, hi = cv2.erode(al, se), cv2.dilate(al, se)
        raised = a_n < lo
        a_n = np.clip(a_n, lo, hi)
        col = np.where(raised[..., None], ours[..., :3], col)
        A = al * (1 - w) + a_n * w
        C = ours[..., :3] * (1 - w[..., None]) + col * w[..., None]
        out = np.dstack([C, A])
        cv2.imwrite(f'{pre}_{key}.png', (out * 255 + .5).astype(np.uint8))
        # проверка чернил в полосе: наши против NB3 (допуск 2 px)
        k = np.ones((5, 5), np.uint8)
        io = (ink_ours & (w > 0.5)).astype(np.uint8)
        inn = ((lum(back) < 0.55) & (a_n > 0.9) & (w > 0.5) & (al > 0.9)).astype(np.uint8)
        rep[key] = {'extra_ink_px': int((inn & (1 - cv2.dilate(io, k))).sum()), 'lost_ink_px': int((io & (1 - cv2.dilate(inn, k))).sum())}
    json.dump(rep, open(f'{pre}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(json.dumps(rep, ensure_ascii=False))


if __name__ == '__main__':
    if sys.argv[1] == 'pair':
        pair(*sys.argv[2:5])
    else:
        merge(*sys.argv[2:7])
