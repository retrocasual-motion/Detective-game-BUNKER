# Схема раскладки листа 51 (+ нижняя половина 42): канонический текст A-304 (voice/texts/51_42_L565_interview_nick.md), коридор разрыва.
# Не документ: серые строки для проверки, где может пройти разрыв. Варианты: 1 = T-A (полная ширина), 2 = T-C (узкая колонка).
import random, sys
from PIL import Image, ImageDraw, ImageFont

S = 4  # px на мм
W, H = 210 * S, 297 * S
FR = "C:/Windows/Fonts/times.ttf"; FB = "C:/Windows/Fonts/timesbd.ttf"
PT = 12 * 0.3528 * S  # 12 pt в px
fr = ImageFont.truetype(FR, round(PT)); fb = ImageFont.truetype(FB, round(PT))
small = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 22)

P = [  # (абзац: список (жирный?, текст)), None = пустая строка
 [(1, "Психологическое интервью. Конфиденциально")],
 [(0, "Программа пребывания VAULTLINE · психологический отбор участников")],
 None,
 [(0, "Участник: Николас Харт, 1970 г. р., Великобритания")],
 [(0, "Дата интервью: 15.09.2009")],
 [(0, "Интервью провёл: психолог отбора (по договору)")],
 None,
 [(1, "Биография (со слов участника)."), (0, "1989–2000 — Королевские инженеры, сапёр. 2001–2007 — Radio Solutions, монтажник систем связи; объекты гражданской обороны. С 2008 — случайные заработки. Не женат, детей нет.")],
 None,
 [(1, "Мотивация."), (0, "«Тишина. Месяц без людей, которые чего-то хотят.»")],
 None,
 [(1, "Изоляция, стресс."), (0, "Опыт службы, полевые условия; на вопросы о стрессе отвечает коротко, без раздражения.")],
 None,
 [(0, "В.: Было ли в вашей жизни событие, о котором вы никому не рассказывали?")],
 [(0, "О.: (пауза) Было. Я… в 1998-м разбил машину. Сослуживец погиб.")],
 [(0, "В.: И потом?")],
 [(0, "О.: (молчит)")],
 [(0, "В.: В медицинской анкете у вас травма головы, девяносто восьмой год. Это тогда?")],
 [(0, "О.: Тогда.")],
 [(0, "В.: Вы сказали — никому не рассказывали. О чём?")],
 [(0, "О.: (молчит)")],
 [(0, "В.: Мне нужно знать, с чем вы идёте на месяц под землю. Без ответа я пишу «от ответа отказался», и допуска не будет.")],
 [(0, "О.: (тяжело вздыхает) Это останется между нами?")],
 [(0, "В.: Да. Это конфиденциально. Запись ляжет в ваше личное дело, а его открывают только для отбора.")],
 [(0, "О.: (пауза) Ехали из города, за рулём был я, выпивши. Рядом сидел Даррен Колдер.")],
 [(0, "В.: Расследование было?")],
 [(0, "О.: Было. Я сказал, что вёл он. Так и записали.")],
 [(0, "В.: И официальная версия — что вёл он?")],
 [(0, "О.: Да.")],
 [(0, "В.: Его семья знает?")],
 [(0, "О.: Нет. Мать думает, что он сам. Пьяный. (пауза) Всё.")],
 None,
 [(0, "В.: Что помогает вам переносить плохие дни?")],
 [(0, "О.: Радио. Где бы ни был — ловлю Лондон, Всемирную службу, на коротких волнах. Та же заставка, что была в части в Германии. Пять минут — и можно дальше.")],
 None,
 [(1, "Вывод:"), (0, "допуск. Эпизод 1998 г., чувство вины; отвечает после долгих пауз. К изоляции устойчив.")],
 None, None,
 [(0, "[подпись участника]            [подпись психолога]")],
]
GOOD = ["1998-м", "рулём", "версия"]          # должны читаться на нижней половине (42, L990)
BAD = ["Колдер.", "Даррен", "Семья", "Мать", "Лондон,", "Германии."]  # не должны читаться нигде на половинах


def layout(left_mm, measure_mm, top_mm=22, lead_mm=6.35):
    rows, y = [], top_mm * S
    x0, xmax = left_mm * S, (left_mm + measure_mm) * S
    for para in P:
        if para is None:
            rows.append([]); continue
        words = [(b, w) for b, t in para for w in t.split(" ")]
        cur, x = [], x0
        for b, w in words:
            f = fb if b else fr
            wl = f.getlength(w); sp = fr.getlength(" ")
            if cur and x + wl > xmax:
                rows.append(cur); cur, x = [], x0
            cur.append((w, b, x, wl)); x += wl + sp
        rows.append(cur)
    out = []
    for i, r in enumerate(rows):
        yb = top_mm * S + i * lead_mm * S  # верх строки
        out.append([(w, b, x, yb, wl) for (w, b, x, wl) in r])
    return out


def band(rows):
    """для каждого x: lo = низ того, что должно остаться сверху; hi = верх того, что должно уйти вниз (строки — сплошными блоками)"""
    cut_r = next(i for i, r in enumerate(rows) for w in r if w[0] == "Я…")
    cut_x = next(w[2] + w[4] for w in rows[cut_r] if w[0] == "Я…")
    lo = [0.0] * W; hi = [float(H)] * W
    asc, desc = PT * 0.15, PT * 1.05
    for i, r in enumerate(rows):
        if not r: continue
        y = r[0][3]; a = int(r[0][2]); z = min(W - 1, int(r[-1][2] + r[-1][4]))
        if i < cut_r:
            for c in range(a, z + 1): lo[c] = max(lo[c], y + desc + 2)
        elif i == cut_r:
            for c in range(a, min(W - 1, int(cut_x)) + 1): lo[c] = max(lo[c], y + desc + 2)
            for c in range(int(cut_x) + 3, z + 1): hi[c] = min(hi[c], y + asc + PT * 0.35)
            for c in range(a, int(cut_x) + 3): pass
        else:
            for c in range(a, z + 1): hi[c] = min(hi[c], y + asc)
    return lo, hi, cut_r, cut_x


def tear(lo, hi, yl, yr, seed):
    rnd = random.Random(seed)
    ys = [yl + (yr - yl) * c / W for c in range(W)]
    # прижать к коридору и сгладить (≈5 мм), три прохода
    for _ in range(3):
        ys = [min(hi[c] - 6, max(lo[c] + 6, ys[c])) for c in range(W)]
        k = 10 * S
        sm = []
        for c in range(W):
            a, b = max(0, c - k), min(W, c + k)
            sm.append(sum(ys[a:b]) / (b - a))
        ys = sm
    ys = [min(hi[c] - 4, max(lo[c] + 4, ys[c])) for c in range(W)]
    n = 0.0; pts = []; narrow = 0
    for c in range(0, W, 3):
        n = 0.8 * n + rnd.uniform(-1.6, 1.6)
        y = min(hi[c] - 2, max(lo[c] + 2, ys[c] + n))
        if hi[c] - lo[c] < 6 * S: narrow += 3
        pts.append((c, y))
    return pts, narrow


def draw(rows, lo, hi, pts, label, note, fname, col_mm=None):
    im = Image.new("RGB", (W + 2 * 40, H + 2 * 40 + 120), (236, 233, 226))
    d = ImageDraw.Draw(im, "RGBA"); ox, oy = 40, 40
    d.rectangle([ox, oy, ox + W, oy + H], fill=(255, 255, 252), outline=(120, 120, 120))
    if col_mm:
        d.line([ox + col_mm * S, oy + 10, ox + col_mm * S, oy + H - 10], fill=(200, 200, 200), width=1)
    # коридор
    for c in range(0, W, 2):
        if hi[c] > lo[c]:
            d.line([ox + c, oy + lo[c], ox + c, oy + hi[c]], fill=(60, 170, 90, 40))
        else:
            d.line([ox + c, oy + hi[c], ox + c, oy + lo[c]], fill=(220, 40, 40, 90))
    for r in rows:
        for (w, b, x, y, wl) in r:
            col = (70, 70, 70)
            if w in GOOD: col = (0, 120, 40)
            if w in BAD: col = (200, 30, 30)
            d.text((ox + x, oy + y), w, font=fb if b else fr, fill=col)
    # подпись психолога в шапке — пометка
    d.line([ox + pts[0][0], oy + pts[0][1]] + [c for p in pts for c in (ox + p[0], oy + p[1])], fill=(200, 40, 40), width=3)
    # нижняя половина — затенить
    poly = [(ox + p[0], oy + p[1]) for p in pts] + [(ox + W, oy + H), (ox, oy + H)]
    d.polygon(poly, fill=(90, 90, 90, 35))
    left_mm = pts[0][1] / S; right_mm = pts[-1][1] / S
    d.text((ox, oy + H + 14), f"{label}   слева остаётся {left_mm:.0f} мм, справа {right_mm:.0f} мм (отношение {left_mm/right_mm:.1f} : 1)", font=small, fill=(20, 20, 20))
    d.text((ox, oy + H + 44), note, font=small, fill=(20, 20, 20))
    d.text((ox, oy + H + 74), "зелёная полоса — где может пройти разрыв; зелёные слова читаются на 42, красные — не должны", font=small, fill=(90, 90, 90))
    big = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 90)
    d.text((ox + W - 90, oy + 20), label.split()[0], font=big, fill=(200, 40, 40))
    im.save(fname)


out = sys.argv[1]
# 1 = T-A: полная ширина строки (поля 25/20 мм)
rows = layout(25, 165); lo, hi, cr, cx = band(rows)
pts, cl = tear(lo, hi, yl=lo[0] + 40 + 20 * S, yr=min(hi[W - 1], 300) - 40, seed=3)
# подгон: правый край — как можно выше в пределах коридора
yr = max(lo[c] for c in range(W - 45 * S, W)) + 12
pts, cl = tear(lo, hi, yl=165 * S, yr=yr, seed=3)
draw(rows, lo, hi, pts, "1  (T-A)", f"полная ширина строки; коридор уже 6 мм на {cl // S} мм пути разрыва", out + "/51_1_T-A_full_width.png")
print("T-A", cr, cx / S, pts[0][1] / S, pts[-1][1] / S, cl / S)
# 2 = T-C: узкая колонка текста 110 мм + пустое правое поле 55 мм
rows2 = layout(25, 110); lo2, hi2, cr2, cx2 = band(rows2)
yr2 = max(lo2[c] for c in range(W - 20 * S, W)) + 12
pts2, cl2 = tear(lo2, hi2, yl=165 * S, yr=max(yr2, 55 * S), seed=5)
draw(rows2, lo2, hi2, pts2, "2  (T-C)", f"колонка 110 мм, справа пустое поле; коридор уже 6 мм на {cl2 // S} мм пути разрыва", out + "/51_2_T-C_narrow_column.png", col_mm=135)
print("T-C", cr2, cx2 / S, pts2[0][1] / S, pts2[-1][1] / S, cl2 / S)
