# Рука Ника Харта — журнал смен радиопоста (П-06, лист 1), промпты NB3

Текст — принят автором 10.12 (NJ-B, A-310), время 03.10 — 11:22 / 12:00 (A-316). Образец руки — подпись «НХарт» SIG-N 2
(`bunker-media/probes/doc_aging/51/sign/nick_sig2.png`). Рука — на белом, без бумаги; лист — отдельным кадром.

## HW-NK1 — проба почерка, три манеры

```
HW-NK1. Image 1 is the real signature of a man. Make a flat scan of a plain white office sheet with his everyday PRINTED handwriting in blue ballpoint pen, the hand of a 39-year-old British ex-army engineer who filled in radio logs for eleven years: separate angular block letters, all capitals, upright, economical, even height, not connected, sharp corners instead of round ones, the same pen and pressure as the signature in Image 1. Not calligraphy, not a font, not architect lettering: a real person's fast block print, small differences between repeated letters. Write the same two lines three times, as three blocks A, B, C one under another with lots of empty space between the blocks (do not write the letters A, B, C). Block one: neat and tight, small letters. Block two: faster, letters a little uneven and slightly leaning right, some strokes not quite meeting. Block three: wider, harder pressure, square letters. Each block is exactly two lines, written in Russian Cyrillic, letter for letter:
line 1: 12.10   21:45   ТРЕВОГА — ПОСТ ПРИНЯЛ   Н. Х.
line 2: 03.10   12:00   ОТБОЙ — ПОСТ СДАЛ   Н. Х.
Every letter, digit, dot, colon and dash exactly as given; no extra words. Each stroke is written once, never gone over twice. Natural ballpoint ink: thin tapered starts and ends, slightly heavier downstrokes. Nothing else on the paper: no ruled lines, no printed text, no signature.
```

**Итог HW-NK1:** текст верный, но все три блока — как шрифт комикса. Не берём. Длинный список свойств почерка делает его ровным;
живее вышло, когда в промпте было только «та же рука, что подпись» и причина спешки.

## HW-NK2 — заголовок и первые строки (новый чат, картинка 1 — подпись)

```
HW-NK2. Image 1 is the signature of a man. Write a page of a duty log in the same hand with the same blue ballpoint pen: quick angular printed capitals leaning a little right, the first letter often a bit taller, strokes overshooting at the corners, some neighbouring letters touching, uneven spacing, the line drifting slightly - the way a tired ex-soldier really fills in a log, one line per day, NOT a font, NOT comic lettering, NOT neat. The same letter must look different every time it appears. Russian Cyrillic, letter for letter, four columns separated by wide gaps:
ЖУРНАЛ СМЕН · РАДИОПОСТ
ДАТА    ВРЕМЯ    ЗАПИСЬ    ПОДП.
03.10    11:22    УЧЕБНАЯ — ПОСТ ПРИНЯЛ    Н. Х.
03.10    12:00    ОТБОЙ — ПОСТ СДАЛ    Н. Х.
12.10    21:45    ТРЕВОГА — ПОСТ ПРИНЯЛ    Н. Х.
13.10    08:4    ПОСТ    Н. Х.
14.10    —    ПОСТ    Н. Х.
15.10    —    ПОСТ    Н. Х.
16.10    —    ПОСТ    Н. Х.
Exactly these nine lines, nothing else. In the line 13.10 the time is unfinished: only "08:4", and it is crossed out with one quick firm horizontal stroke, the digits still readable under it. Real ballpoint on paper: pressure changes, thin starts and ends, tiny skips, small blobs; every stroke written once, never gone over. Wide empty space between the lines. Plain white paper, flat even scan, no ruled lines, no printed text, no signature.
```

Итог: `hand/nb3_HW-NK2.jpg` — буквы верны, зачёркнутое «08:4» читается. Штрих внутри светлый — закрывается при сборке.

## HW-NK3 — дни 14.10–27.10 (тот же чат)

```
HW-NK3. Exactly the same man, same hand, same blue pen, same size of letters as in your last image. Now the next page of the same log: only these lines, letter for letter, the same four columns, no title and no column names: 14.10 — ПОСТ Н. Х. … 27.10 — ПОСТ Н. Х. (fourteen lines). Each line was written on a different day, so every ПОСТ, every dash and every Н. Х. is visibly different: some hurried and wider, some small and tight, some pressed harder, some light, the slant and spacing wander, the start of the lines does not align perfectly; toward the last days the writing is a little looser. No two lines look like copies. Portrait sheet, plain white paper, flat even scan, no ruled lines, nothing else.
```

Итог: `hand/nb3_HW-NK3.jpg` — текст верный, слова похожи друг на друга (разброс добавляет `log_make.py`), строка 27.10 грязная —
«ПОСТ» и «Н. Х.» взяты из других строк.

## JP-1, JP-2 — бумага журнала

JP-1 (1K): лист из конторской книги на кольцах, линейка, красные графы, отверстия, след кружки — вышел жёлтым. JP-2 в том же чате, 4K:

```
JP-2. Keep this sheet, its size in the frame, the ruling and the vertical rules, and change only this: 1) exactly THREE round holes near the left edge: top, middle, bottom. 2) The paper colour is much whiter: a neutral, very slightly warm off-white of an ordinary 2009 office ledger sheet, no yellow, no cream, not old. 3) The dents are softer and fewer: two or three barely visible shallow waves, no hard creases; the lower right corner only slightly bent, not folded over. 4) The horizontal lines are thin crisp pale grey-green, the vertical rules thin dull red, all perfectly straight. 5) The tea ring stays faint, thin and broken, a partial arc running off the right edge. 6) Very fine real paper grain. Nothing else on the sheet: no text, no numbers.
```

Итог: `p06/nb3_JP-2.jpg`. Отверстий осталось четыре — оставлены: конторские книги на четырёх кольцах в США продаются (National Four-Ring
Ledger Binder Kit). Аккаунт /u/1/ (PRO), 15.12.2026.
