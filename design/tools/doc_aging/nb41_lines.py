"""Блокнот Мики (41): строки из кадров NB3 HW-MP1…MP8 → RGBA по строкам, одним размером и одной пастой.

Строки в кадрах ползут вверх: наклон кадра меряется, строка выпрямляется, остаётся лёгкий свой разброс (ставит nb41_pages.py).
Размер сводится по средней ширине знака: у разных кадров NB3 буквы разной величины.
python -X utf8 design/tools/doc_aging/nb41_lines.py
"""
import json, os
import cv2
import numpy as np
from PIL import Image

H = 'E:/Projects/bunker-media/probes/doc_aging/hand/'
O = 'E:/Projects/bunker-media/probes/doc_aging/41/lines/'
INK = (0x24, 0x50, 0x8f)
T = {  # кадр: [(страница, строка), …]
 1: [(1, 'Заметка (Фрэнку, прошлая осень) —'), (1, 'что держится'), (1, 'п.1. Набор — через подрядчика. подтв.'),
     (1, 'п.2. Заказчик. подтв.'), (1, 'п.3. Главное. Источник: нет.'), (1, 'Пустила наживкой — если'),
     (1, 'правда, кто-нибудь'), (1, 'дёрнется.')],
 2: [(2, 'д.1. Нас восемь. Руководитель —'), (2, 'вежливый, как закрытая дверь.'),
     (2, 'Координатор — всё записывает. Как я.'), (2, 'Инженер — добрый, уставший.'),
     (2, 'Медик — улыбается всем одинаково.'), (2, 'Художница — тихая.'), (2, 'Британец — не подходить.'),
     (2, 'Мексиканец — кивает, улыбается.'), (2, 'Англ. —'), (2, 'почти ноль.')],
 3: [(3, 'д.2. Адам: кабинет заперт всегда,'), (3, 'ключ на нём.'), (3, 'Разговорник не спасает.'),
     (4, 'д.3. Учебная тревога (на диктофоне).'), (4, 'Дэн орал про перила.'), (4, 'Ник — радио. Говорить'),
     (4, 'не стал — сразу,'), (4, 'жёстко.'), (4, 'Облом.')],
 4: [(5, 'д.4. Габриэль переводчика и не просит.'), (5, 'Удобно. Эмма тоже всё запирает.'),
     (6, 'д.5. Выдача. Таблица — две партии,'), (6, 'время разное. Почему??'), (6, 'Ник ушёл из-за стола (дикт.).'),
     (7, 'д.6. Эмма — болтали про питомцев'), (7, '(дикт.).'), (7, 'Лея целыми днями в комнате анкет,'),
     (7, 'раскладывает.'), (7, 'Рисует.')],
 5: [(8, 'д.7. Адам каждое утро — сначала'), (8, 'узел, потом кабинет.'), (8, 'Версия: главный не он — «офис».'),
     (8, 'Ник в связи сечёт лучше'), (8, 'инженера.'), (9, 'д.8. Лея — прошлый заезд?'),
     (9, '«Не слышала». Похоже, правда.'), (9, 'Кейт пишет журнал при мне,'), (9, 'каждую выдачу.')],
 6: [(10, 'д.9. Дэн — прошлый заезд: был.'), (10, 'Одна фраза — и закрылся (дикт.).'),
     (10, 'По регламенту и наверх, всегда.'), (11, 'д.10. Кейт — прошлый заезд: была.'),
     (11, 'Признала — дальше ни слова'), (11, '(дикт.).'), (11, 'п.3 — клюнула!'), (11, 'Знает.'),
     (11, 'Организатор — медик?')],
 7: [(12, 'д.11. Эмма — доступа ноль,'), (12, 'терминал закрыт.'), (12, 'Дата рождения — ?'),
     (12, 'Девичья фамилия матери — ?'), (14, 'д.13. Адам — п.3, публикация.'), (14, 'Наживка —'),
     (14, 'не клюнул.')],
 8: [(13, 'д.12. Капец.'), (13, 'ночь — Фрэнку всё,'), (13, 'пока есть узел.')],
}
ADV = 44.0            # средняя ширина знака на выходе, px
BIG = {8: 1.12}       # стр. 13 — крупнее (тревога)


def ink_alpha(p):
    im = np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255
    g = im[..., :2].mean(-1)
    bg = cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)), (0, 0), 25)
    return np.clip((np.clip((bg - g) / np.maximum(bg - 0.15, 1e-3), 0, 1) - 0.08) / 0.62, 0, 1)


def shear(a, k):
    h, w = a.shape
    return cv2.warpAffine(a, np.float32([[1, 0, 0], [k, 1, 0]]), (w, h + 80), flags=cv2.INTER_LINEAR)


def main():
    os.makedirs(O, exist_ok=True)
    meta = []
    for f, rows in T.items():
        a = ink_alpha(f'{H}nb3_HW-MP{f}.jpg')
        a[:12] = a[-12:] = 0; a[:, :12] = a[:, -12:] = 0
        best = max((float(np.var(shear(a, k).sum(1))), k) for k in np.arange(0, .06, .002))
        s = shear(a, best[1])
        n, lab, st, cen = cv2.connectedComponentsWithStats((s > .25).astype(np.uint8), connectivity=8)
        ids = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 14]
        # центры строк — по крупным буквам, k-means по вертикали
        ys = np.float32([[cen[i][1]] for i in ids if 18 < st[i, cv2.CC_STAT_HEIGHT] < 260 and st[i, cv2.CC_STAT_AREA] > 250])
        srt = np.sort(ys[:, 0]); gaps = np.argsort(np.diff(srt))[::-1][:len(rows) - 1]
        cuts = np.sort([(srt[g] + srt[g + 1]) / 2 for g in gaps])
        line = {i: int(np.searchsorted(cuts, cen[i][1])) for i in ids}
        # мелочь у границы строк (точки «ё», дуга «й») — к ближайшей крупной букве над или под ней
        big = [i for i in ids if st[i, 4] > 250]
        for i in ids:
            if st[i, 4] > 250 or len(cuts) == 0 or np.abs(cuts - cen[i][1]).min() > 30: continue
            d = [(max(st[j, 1] - st[i, 1] - st[i, 3], st[i, 1] - st[j, 1] - st[j, 3], 0)
                  + max(st[j, 0] - st[i, 0] - st[i, 2], st[i, 0] - st[j, 0] - st[j, 2], 0), j) for j in big]
            j = min(d)[1]
            if line[j] != line[i]: print('  перенос к строке', line[j] + 1, [int(v) for v in st[i]]); line[i] = line[j]
        res = []
        for r, (pg, txt) in enumerate(rows):
            mine = [i for i in ids if line[i] == r]
            # нижняя кромка обычных букв → базовая линия
            bot = [st[i, 1] + st[i, 3] for i in mine if st[i, cv2.CC_STAT_AREA] > 250 and st[i, 3] < 130]
            base = float(np.percentile(bot, 35))
            if 'наживкой' in txt:      # чёрточка под «ж» — не привычка Мики, убрать
                bars = [i for i in mine if st[i, 3] < 24 and st[i, 2] > 40 and st[i, 1] > base]
                print('  лишняя черта:', [tuple(int(v) for v in st[i]) for i in bars]); mine = [i for i in mine if i not in bars]
            m = np.isin(lab, mine).astype(np.uint8)
            near = cv2.dilate(m, np.ones((7, 7), np.uint8)) > 0
            other = (lab > 0) & (m == 0)
            al = s * (near & ~other)
            yy, xx = np.nonzero(m); x0, x1, y0, y1 = xx.min() - 6, xx.max() + 7, yy.min() - 6, yy.max() + 7
            cut = al[max(y0, 0):y1, max(x0, 0):x1]; b = base - max(y0, 0)
            # свой наклон строки: по низу обычных букв (хвосты и знаки отсеяны)
            pt = [(st[i, 0] + st[i, 2] / 2 - x0, st[i, 1] + st[i, 3]) for i in mine
                  if st[i, 4] > 250 and 18 < st[i, 3] < 130 and abs(st[i, 1] + st[i, 3] - base) < 16]
            if len(pt) >= 7:
                X, Y = np.array(pt, float).T
                sl = np.median([(Y[j] - Y[i]) / (X[j] - X[i]) for i in range(len(X)) for j in range(len(X)) if X[j] - X[i] > 150])
                pad = int(abs(sl) * cut.shape[1]) + 2; cut = np.pad(cut, ((pad, pad), (0, 0)))
                cut = cv2.warpAffine(cut, np.float32([[1, 0, 0], [-sl, 1, 0]]), cut.shape[::-1]); b = float(np.median(Y - sl * X)) - max(y0, 0) + pad
            res.append((pg, txt, cut, b, x1 - x0))
        adv = np.median([w / len(t) for _, t, _, _, w in res if len(t) > 11]); k = ADV * BIG.get(f, 1) / adv
        print(f'MP{f}: наклон {best[1]:.3f}, знак {adv:.1f} px, ×{k:.3f}')
        for r, (pg, txt, al, base, _) in enumerate(res):
            im = cv2.resize(al, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).clip(0, 1)
            out = np.zeros(im.shape + (4,), np.uint8); out[..., :3] = INK; out[..., 3] = (im * 255 + .5).astype(np.uint8)
            nm = f'p{pg:02d}_{f}{r:02d}.png'; Image.fromarray(out, 'RGBA').save(O + nm)
            meta.append(dict(page=pg, text=txt, file=nm, base=round(base * k, 1), w=im.shape[1], h=im.shape[0], slope=round(float(best[1]), 3)))
    json.dump(meta, open(O + 'lines.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # лист проверки (строки через 125 px, черта — базовая линия)
    sh = Image.new('RGB', (1750, 125 * len(meta) + 80), 'white')
    for i, q in enumerate(meta):
        im = Image.open(O + q['file']); sh.paste((230, 120, 120), (0, 125 * i + 90, 1750, 125 * i + 91)); sh.paste(im, (10, int(125 * i + 90 - q['base'])), im)
    sh.crop((0, 0, 1750, 125 * 33)).save('.preview/voice/41/chk.png'); sh.crop((0, 125 * 32, 1750, sh.height)).save('.preview/voice/41/chk2.png')


main()
