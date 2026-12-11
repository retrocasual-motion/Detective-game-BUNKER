# Подписи персонажей — NB3 (VOICE, 10.12)

Просьба автора 10.12: «давай сделаем подписи реалистичные у Адама и у других сразу персонажей … через nb3, как с Ником сделали».
Способ — как SIG-N у Ника (TECH, `nb3/DOC_W_PROMPTS.md`): шесть вариантов на белом листе → выбор автора → чернила вынимаются
и перекрашиваются в пасту листа (`design/tools/doc_aging/sig_extract.py`) → картинкой в вёрстку. Ник — уже принят (SIG-N, 2).
Подписи по правилу дубляжа — кириллицей (как «НХарт» у Ника). У Габриэля два набора: протокол 34 в каноне — «латиницей».
Настройки AI Studio как у DOC-W. Запуск сам через Claude in Chrome.

## Результат прогона 10.12 (картинки — `bunker-media/probes/doc_aging/signatures/nb3_SIG-*.jpg`)

| Набор | Как вышло | Черновой выбор VOICE |
|---|---|---|
| SIG-A Адам | заменён SIG-A2 | — |
| SIG-A2 Адам, пары | «К» везде кириллическая | **ряд 3 — выбор автора 10.12**: полная `adam_full_A2-3.png` (рамка 20,1640,1040,2200), инициалы `adam_init_A2-3.png` (ячейка 6) |
| SIG-G1 Габриэль, кириллица | слишком ровно, как шрифт маркером — отклонено, переснято как G3 | — |
| SIG-G3 Габриэль, кириллица, «неуклюже, с нажимом» | живой нажим, обведённые штрихи | 1 (стоит в заявке) |
| SIG-G2 Габриэль, латиница | живо; вопрос о правиле дубляжа (протокол 34 — «латиницей») | — |
| SIG-G4 Габриэль, три вида (/u/0/, 10.12): ряд 1 «Г. СИЛВА» печатными с чертой, ряд 2 «ГАБРИЭЛЬ СИЛВА» печатными, ряд 3 росчерк «ГСилва» | текст верный; ряды 1–2 той же руки, что его печатные строки | показаны автору 5 вариантов: G3-1, G4-1, G4-3, G4-5, G2-1 (`.preview/voice/26-1_sig_1…5.png`) |
| SIG-E Эмма | аккуратная пропись, «Пирс» читается | — |
| SIG-D Дэн | угловато, быстро, «Мил» читается | — |
| SIG-K Кейт | «Уолш» читается; в 6 лишний дефис | не 6 |
| SIG-L Лея | плавно, с росчерком | — |
| SIG-M Мика | быстро, «Сато» читается | — |

Вынуть выбранную: `python -P -E -X utf8 design/tools/doc_aging/sig_extract.py <кадр> <ячейка> <выход.png> --ink <паста листа>`.

## SIG-A2 — Адам: полная «А. Коул» (акт 11 и др.) и инициалы «А. К.» (резолюции) одной рукой — по замечанию TECH 10.12

Ряд = вариант: слева полная, справа инициалы того же ряда. Выбор автора — номер ряда; подпись ставится на все листы Адама
(акт 11 — TECH, заявка 26 — VOICE). Прежний SIG-A (только инициалы) заменён.

```
SIG-A2. A flat scan of a plain white office sheet with the real handwritten signatures of one man in blue ballpoint pen, arranged in three rows and two columns, lots of empty space between them. In each row, the LEFT one is his full signature "А. Коул" and the RIGHT one is his quick initials "А. К." written by the same hand in the same way - the initials must look exactly like the beginning of his full signature in that row. The three rows are three different ways this man might sign. He is a 47-year-old American director of a research program: controlled, precise, signs dozens of forms a day; fast, compact, practiced, a slight forward slant. Russian Cyrillic handwriting: the capitals А and К must be clearly readable as Cyrillic letters (the К must not look like a Latin h or k), and in the full signature the surname "Коул" must stay readable. It must look like a real signature signed many times, not calligraphy or a font. Natural ballpoint ink: pressure changes, thin tapered starts and ends, slightly heavier downstrokes, tiny ink blobs where the pen paused. Full signature about 4 to 5 cm wide, initials about 2.5 cm. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

## SIG-G3 — Габриэль, кириллица, неуклюже (замена G1)

```
SIG-G3. A flat scan of a plain white office sheet with six different versions of one person's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The person is a 34-year-old Mexican furniture maker with big rough working hands; he rarely writes anything, presses very hard, and his handwriting is clumsy: letters uneven in size and spacing, wobbly lines, slightly shaky strokes, slanted to the right, not neat and nothing like a font or a marker lettering. He signs in Russian Cyrillic: the initial "Г." and the surname "Силва". The surname "Силва" must stay readable in every version. It must look like a real everyday signature, not calligraphy: some versions with a short rough underline. Natural ballpoint ink: pressure changes, heavy dents where he pressed, tiny ink blobs where the pen paused, some strokes gone over twice. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

## SIG-G4 — Габриэль, три вида подписи (картинка 1 — кадр SIG-G3; /u/0/, 10.12)

```
SIG-G4. Image 1 shows the real signature of one man (blue ballpoint), written six times. Make a flat scan of a plain white office sheet with six NEW signatures of the same man in the same blue ballpoint pen, by the same hand as in Image 1: the same heavy pressure, clumsy uneven strokes, slant to the right. He is a 34-year-old Mexican furniture maker with big rough working hands who rarely writes. Two columns, three rows, lots of empty space between them; the two signatures in one row are the same kind, a little different from each other like signed on different days. Row 1: his name in large uneven BLOCK CAPITAL letters, Russian Cyrillic: "Г. СИЛВА", with one rough underline. Row 2: his full name in BLOCK CAPITAL letters, smaller and cramped, Russian Cyrillic: "ГАБРИЭЛЬ СИЛВА", the way a man who has no practised signature writes his whole name where a signature is asked; no underline. Row 3: a short quick scrawl: a big "Г" joined to the surname "Силва" in Russian Cyrillic, the last letters trailing off into a tail, but "Силва" still readable. Every letter exactly as given; no extra or missing letters, no Latin letters. Natural ballpoint ink: pressure changes, heavy dents, tiny ink blobs where the pen paused, some strokes gone over twice. Each signature about 4 to 6 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

## SIG-A — Адам Коул, «А. К.» (резолюции, акты 10–12)

```
SIG-A. A flat scan of a plain white office sheet with six different versions of one person's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The person is a 47-year-old American man, director of a research program: controlled, precise, signs dozens of forms a day. He signs with his Russian Cyrillic initials only: "А. К." (capital А, dot, capital К, dot). Fast, compact, practiced, a slight forward slant. The letters А and К must stay clearly readable in every version. It must look like a quick real signature signed many times, not like calligraphy or a font: letters slightly uneven, connected where natural, some versions with a short underline or a tail from the last letter. Natural ballpoint ink: pressure changes, thin tapered starts and ends, slightly heavier downstrokes, tiny ink blobs where the pen paused. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

## SIG-G1 — Габриэль Силва, кириллицей «Г. Силва»

```
SIG-G1. A flat scan of a plain white office sheet with six different versions of one person's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The person is a 34-year-old Mexican furniture maker with big working hands; he rarely writes, presses hard and writes slowly, more printed than cursive, slanted to the right, not elegant. He signs in Russian Cyrillic: the initial "Г." and the surname "Силва". The surname "Силва" must stay clearly readable in every version. It must look like a quick real signature signed many times, not like calligraphy or a font: letters slightly uneven, connected where natural, some versions with a short underline or a tail from the last letter. Natural ballpoint ink: pressure changes, thin tapered starts and ends, slightly heavier downstrokes, tiny ink blobs where the pen paused. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

## SIG-G2 — Габриэль Силва, латиницей «G. Silva» (протокол 34 — «латиницей»)

```
SIG-G2. A flat scan of a plain white office sheet with six different versions of one person's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The person is a 34-year-old Mexican furniture maker with big working hands; he rarely writes, presses hard and writes slowly, more printed than cursive, slanted to the right, not elegant. He signs in Latin letters: the initial "G." and the surname "Silva". The surname "Silva" must stay clearly readable in every version. It must look like a quick real signature signed many times, not like calligraphy or a font: letters slightly uneven, connected where natural, some versions with a short underline or a tail from the last letter. Natural ballpoint ink: pressure changes, thin tapered starts and ends, slightly heavier downstrokes, tiny ink blobs where the pen paused. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

## SIG-E — Эмма Пирс, «Э. Пирс» (описи, сводки, протокол)

```
SIG-E. A flat scan of a plain white office sheet with six different versions of one person's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The person is a 38-year-old British woman, a program coordinator: neat, organised, school-taught rounded cursive, small and tidy. She signs in Russian Cyrillic: the initial "Э." and the surname "Пирс". The surname "Пирс" must stay clearly readable in every version. It must look like a quick real signature signed many times, not like calligraphy or a font: letters slightly uneven, connected where natural, some versions with a short underline or a tail from the last letter. Natural ballpoint ink: pressure changes, thin tapered starts and ends, slightly heavier downstrokes, tiny ink blobs where the pen paused. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

## SIG-D — Дэн Миллер, «Д. Миллер» (акты 10–12, протокол)

```
SIG-D. A flat scan of a plain white office sheet with six different versions of one person's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The person is a 41-year-old American facility engineer: practical, always in a hurry, angular hand. He signs in Russian Cyrillic: the initial "Д." and the surname "Миллер"; the end of the surname may trail off into a stroke, but "Мил" must stay clearly readable in every version. It must look like a quick real signature signed many times, not like calligraphy or a font: letters slightly uneven, connected where natural, some versions with a short underline or a tail from the last letter. Natural ballpoint ink: pressure changes, thin tapered starts and ends, slightly heavier downstrokes, tiny ink blobs where the pen paused. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

## SIG-K — Кейт Уолш, «К. Уолш» (протокол)

```
SIG-K. A flat scan of a plain white office sheet with six different versions of one person's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The person is a 36-year-old Irish woman, a medic who signs medical forms all day: quick, light, efficient. She signs in Russian Cyrillic: the initial "К." and the surname "Уолш". The surname "Уолш" must stay clearly readable in every version. It must look like a quick real signature signed many times, not like calligraphy or a font: letters slightly uneven, connected where natural, some versions with a short underline or a tail from the last letter. Natural ballpoint ink: pressure changes, thin tapered starts and ends, slightly heavier downstrokes, tiny ink blobs where the pen paused. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

## SIG-L — Лея Моро, «Л. Моро» (протокол)

```
SIG-L. A flat scan of a plain white office sheet with six different versions of one person's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The person is a 32-year-old French woman, an art teacher: flowing, graceful hand with one light flourish. She signs in Russian Cyrillic: the initial "Л." and the surname "Моро". The surname "Моро" must stay clearly readable in every version. It must look like a quick real signature signed many times, not like calligraphy or a font: letters slightly uneven, connected where natural, some versions with a short underline or a tail from the last letter. Natural ballpoint ink: pressure changes, thin tapered starts and ends, slightly heavier downstrokes, tiny ink blobs where the pen paused. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

## SIG-M — Мика Сато, «М. Сато» (протокол)

```
SIG-M. A flat scan of a plain white office sheet with six different versions of one person's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The person is a 29-year-old American woman, a journalist: quick, small, modern, slightly careless hand. She signs in Russian Cyrillic: the initial "М." and the surname "Сато". The surname "Сато" must stay clearly readable in every version. It must look like a quick real signature signed many times, not like calligraphy or a font: letters slightly uneven, connected where natural, some versions with a short underline or a tail from the last letter. Natural ballpoint ink: pressure changes, thin tapered starts and ends, slightly heavier downstrokes, tiny ink blobs where the pen paused. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```


## Рука на листах VOICE (ART-153, 10.12) — порядок и почерки TECH: `design/documents/HANDS.md`, `nb3/HAND_PROMPTS.md`

### HW-A4 — Адам, заявка 26: «Отложено.» и дата (картинка 1 — `hand/adam_res_A2-1_1.png` на белом)

Итог: текст буква в букву во всех трёх рядах; взят ряд 1 → `hand/adam_otl_A4-1.png`, `hand/adam_date26_A4-1.png`
(`sig_extract.py --box 100,400,860,700` и `--box 1180,430,1700,680`, паста #1f2f7c).

```
HW-A4. Image 1 is a real handwritten note by one man (blue ballpoint). Make a flat scan of a plain white office sheet with more of his handwriting in the same blue ballpoint pen, written by the same hand as in Image 1: the same slant, letter shapes, size, speed and pressure - a fast confident adult hand, not school copybook cursive, not a font. Three rows, lots of empty space between them, each row a little different like notes written on different days. In each row, on the LEFT he writes one word with a dot, Russian, letter for letter: "Отложено." and on the RIGHT, far from it, a short date: "08.10.09" (zero, eight, dot, one, zero, dot, zero, nine). Every letter, digit and dot exactly as given, fully readable; no extra or missing letters, no corrections, no underline. The word about 4.5 cm wide, the date about 2 cm wide. Natural ballpoint ink: pressure changes, thin tapered starts and ends, heavier downstrokes, tiny ink blobs where the pen paused. Nothing else on the paper: no ruled lines, no printed text, no signature, no labels, no other words.
```

### HW-G1 — Габриэль, проба почерка: все строки заявки 26 (картинка 1 — кадр SIG-G3)

Прогнан 10.12 на /u/0/ (лимит /u/1/ кончился), в чате после SIG-G4: картинка 1 — не кадр G3, а «печатные подписи рядов 1–2 твоей прошлой картинки» (начало промпта ниже — в этом виде; остальное то же). Итог: текст буква в букву, но рука ровная, почти шрифт, три блока — копии. `hand/nb3_HW-G1_1.jpg`.

```
HW-G1. Good. Now the same man fills in a form by hand. Make a new flat scan of a plain white office sheet with his handwriting in the same blue ballpoint pen, written by the same hand as the BLOCK CAPITAL signatures in rows 1 and 2 of your last image: the same heavy pressure, clumsy uneven strokes, the same shapes of letters. He is a 34-year-old Mexican furniture maker with big rough working hands who rarely writes; he writes slowly in large uneven BLOCK CAPITAL letters, pressing hard, letters a little different in size and leaning slightly, some strokes gone over twice - not neat, not a font, not calligraphy. Three separate versions of the same five lines, one block under another, lots of empty space between the blocks, each block a little different like the same form filled in on different days. Each block is exactly these five lines, Russian, letter for letter:
line 1: ГАБРИЭЛЬ СИЛВА
line 2: $ 6 000
line 3: СЕСТРА — БОЛЬНИЦА.
line 4: ДЕНЬГИ НАДО СЕЙЧАС. POR FAV ПОЖАЛУЙСТА.
line 5: 08.10.2009 and, a little apart, 8
In line 4 he started to write in Spanish, stopped and crossed out "POR FAV" with two rough strokes of the same pen, then wrote "ПОЖАЛУЙСТА." after it; the crossed-out letters still show under the strokes. Every other letter, digit and punctuation mark exactly as given, fully readable: the long dash in line 3, the dollar sign and the space in 6 000; no extra or missing letters, no other corrections. Letters about 7 mm tall. Natural ballpoint ink: pressure changes, heavy dents, tiny ink blobs where the pen paused. Nothing else on the paper: no ruled lines, no boxes, no printed text, no signature, no labels, no other words.
```

### HW-G2 — то же, неровнее (тот же чат, после HW-G1)

```
HW-G2. Good, the text is exactly right - keep it letter for letter, the same five lines. Now make a new flat scan of a plain white office sheet with the same form lines written three more times by the same man, and this time the three blocks must clearly differ from each other and from the previous image, like three real forms he filled in on different days. All three: much less tidy - a big rough hand of a carpenter who almost never writes: letters clearly uneven in height and width, some leaning more than others, lines not straight but drifting slightly up or down, uneven gaps between words, some strokes gone over twice, a few wobbly shaky strokes; heavy pressure, darker and thicker strokes, tiny ink blobs where the pen paused. Not a font, not a marker, not comic lettering. In line 4 "POR FAV" is crossed out with two rough uneven strokes, the letters still show under them. Still every letter fully readable, nothing added or missing: line 1: ГАБРИЭЛЬ СИЛВА line 2: $ 6 000 line 3: СЕСТРА — БОЛЬНИЦА. line 4: ДЕНЬГИ НАДО СЕЙЧАС. POR FAV ПОЖАЛУЙСТА. line 5: 08.10.2009 and, a little apart, 8. Same blue ballpoint, same size. Nothing else on the paper: no ruled lines, no printed text, no signature, no labels.
```

Итог: текст верный, зачёркивание крест-накрест живое; рука чуть неровнее, блоки всё ещё близки. `hand/nb3_HW-G2_1.jpg`.

### HW-G3 — новый чат, картинка 1 — кадр SIG-G3, «копирует кириллицу по букве»

```
HW-G3. Image 1 shows six signatures of one man, a 34-year-old Mexican furniture maker with big rough hands who almost never writes and is not used to Cyrillic letters. Make a real flat scan of a plain white office sheet where this man writes, in the same blue ballpoint pen and the same clumsy hand as Image 1, three blocks of the same five lines, one block under another with lots of empty space between them. He writes in capital letters, slowly copying each Cyrillic letter, so his letters are awkward and amateur, not like any font or comic lettering: each letter drawn separately with heavy pressure, letters clearly different in height and width, some too big, some squeezed, a few strokes restarted or gone over twice, small wobbles in long strokes, the baseline wandering up and down, words spaced unevenly. The three blocks clearly differ: block 1 careful and slow, block 2 hurried and leaning more to the right with the line ends cramped, block 3 tired and larger. Each block is exactly these five lines, Russian, letter for letter: line 1: ГАБРИЭЛЬ СИЛВА line 2: $ 6 000 line 3: СЕСТРА — БОЛЬНИЦА. line 4: ДЕНЬГИ НАДО СЕЙЧАС. POR FAV ПОЖАЛУЙСТА. line 5: 08.10.2009 and, a little apart, 8. In line 4 he started to write in Spanish, stopped and crossed out "POR FAV" with two rough strokes, the letters still show under the strokes, then wrote "ПОЖАЛУЙСТА." after it. Every other letter, digit and punctuation mark exactly as given and readable: the long dash, the dollar sign, the space in 6 000; nothing added or missing, no other corrections. Letters about 7 mm tall. Natural ballpoint ink: pressure changes, heavy dents, tiny ink blobs where the pen paused. Nothing else on the paper: no ruled lines, no boxes, no printed text, no signature, no labels.
```

Итог: блоки разные (2 — тонкий торопливый, 3 — тяжёлый крупный), но NB3 дописал точки «8.» и «08.10.2009.» — при вырезке
сняты (крайнее малое пятно справа). `hand/nb3_HW-G3_1.jpg`.

### Сборка листа (10.12)

Строки блока → `hand_extract.py` (граница строк 3/4 поднята к строке 3: иначе бреве «Й» уходит в строку выше), дата и
день — по самому широкому просвету строки 5; места — `hand_place.py` (заглавные 16 px CSS по строке имени, базовая линия
на 5 px выше линейки, без поворота), спецификации — `recipes/26-1_hand_V{1,2,3}.json`.
Варианты листа автору: 1 — HW-G1 блок 1 (ровный), 2 — HW-G2 блок 1 (неровный, крест-накрест), 3 — HW-G3 блок 3
(тяжёлый, крупный). Итоги — `26-1/req_final8_v{1,2,3}.png`; в вёрстке до выбора — 2. Проверка ×5: следов прежних строк
шрифтом нет; `extra_ink_px` 410 — тот же остаток кадра NB3, что был.

## GW-A — автор 11.12: Габриэль знает английский, рука уверенная (HW-G1…G3 и подписи G3/G4 — отклонены)

Автор: «как будто он это писал 3 раза, прям обводил — нереалистично»; «он же умеет писать на английском… он обманывает,
что не понимает». Канон (CHARACTERS.md): английский понимает почти полностью, маска ради выплаты; шесть лет в мастерских
США. Решение GW-A: рука — уверенная, быстрые печатные, каждый штрих один раз; маска — в ломаных словах, не в руке.
Прогон на /u/0/ (лимит /u/1/ не сброшен, «resets in 10 hours»), один чат: SIG-G5 → HW-G4 → HW-G5.

### SIG-G5 — уверенная подпись

```
SIG-G5. A flat scan of a plain white office sheet with six versions of one man's real everyday signature in blue ballpoint pen, two columns, three rows, lots of empty space between them, each a little different like signed on different days. He is a 34-year-old Mexican who has owned a furniture workshop for years and signs invoices, orders and delivery papers every day, so his signature is practised, quick and confident: written in one fast movement, each stroke made only once - no tracing, no going over strokes, no doubled or repeated lines, no shaky lines. Slant to the right, firm natural pressure, a working man's plain signature, not calligraphy, not a font. He signs in Russian Cyrillic: the initial "Г." and the surname "Силва", written in quick capital-like letters partly joined; "Силва" readable in every version; some versions end with a short quick underline. Every letter exactly as given, no Latin letters, nothing extra. Natural ballpoint ink: thin tapered starts and ends from speed, slightly heavier downstrokes, a tiny ink blob where the pen touched down. Each signature about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```

Итог: все шесть — одним движением, без обводки, текст верный. На листе — ячейка 1 (`signatures/gabriel_sig_G5-1.png`).

### HW-G4 — строки заявки той же рукой (тот же чат)

```
HW-G4. Good, keep this man and this pen. Now he fills in a form by hand. Make a new flat scan of a plain white office sheet with his handwriting in the same blue ballpoint pen, by the same hand as the signatures in your last image: the same quick confident movement, slant to the right, firm natural pressure. The form asks for PRINTED letters, so he writes in plain BLOCK CAPITAL letters, quickly and fluently, the way a man who writes invoices and orders every day prints: each stroke made only once - no tracing, no going over strokes, no doubled lines, no shaky lines; letters a little uneven in size and spacing like real quick handwriting, the baseline roughly straight; not a font, not neat lettering, not comic lettering. Three separate versions of the same five lines, one block under another, lots of empty space between the blocks, each block a little different like the same form filled in on different days. Each block is exactly these five lines, Russian, letter for letter: line 1: ГАБРИЭЛЬ СИЛВА line 2: $ 6 000 line 3: СЕСТРА — БОЛЬНИЦА. line 4: ДЕНЬГИ НАДО СЕЙЧАС. POR FAV ПОЖАЛУЙСТА. line 5: 08.10.2009 and, a little apart, 8 (no dot after 8, no dot after 2009). In line 4 he started to write in Spanish, stopped and crossed out "POR FAV" with one or two quick strokes of the same pen, the crossed-out letters still show under the strokes, then wrote "ПОЖАЛУЙСТА." after it. Every other letter, digit and punctuation mark exactly as given and readable: the long dash in line 3, the dollar sign and the space in 6 000; nothing added or missing, no other corrections. Letters about 6 mm tall. Natural ballpoint ink: thin tapered starts and ends from speed, slightly heavier downstrokes. Nothing else on the paper: no ruled lines, no boxes, no printed text, no signature, no labels.
```

Итог: штрих одинарный, текст верный; ровно, ближе к шрифту, блоки — копии. `hand/nb3_HW-G4_1.jpg`.

### HW-G5 — живее (тот же чат)

```
HW-G5. Good: the text is exactly right and every stroke is single - keep both. But the letters are too even and font-like, and the three blocks are copies. Make a new flat scan of a plain white office sheet with the same five lines written three more times by the same man, the same quick confident hand as his signatures: real fast everyday printing, the way a busy craftsman fills in a form standing at a counter. Letters clearly vary - the same letter looks a bit different each time, some letters lean more, some are a little bigger or squeezed at the end of a line, a few neighbouring capitals touch or join with a quick connecting stroke, words drift slightly up or down, gaps between words uneven; quick tapered stroke ends, firm pressure. Still each stroke made only once: no tracing, no going over strokes, no doubled lines, no shaky lines. The three blocks must clearly differ from each other, like forms filled in on different days. Every letter readable, nothing added or missing, no dot after 8 and none after 2009: line 1: ГАБРИЭЛЬ СИЛВА line 2: $ 6 000 line 3: СЕСТРА — БОЛЬНИЦА. line 4: ДЕНЬГИ НАДО СЕЙЧАС. POR FAV ПОЖАЛУЙСТА. (POR FAV crossed out with one or two quick strokes) line 5: 08.10.2009 and, a little apart, 8. Same blue ballpoint, same size. Nothing else on the paper: no ruled lines, no printed text, no signature, no labels.
```

Итог: чуть живее, блок 2 мельче и торопливее; предел NB3 для печатных без обводки. `hand/nb3_HW-G5_1.jpg`.

### Сборка (11.12)

Варианты листа: A1 — HW-G4 блок 1, **A2 — HW-G5 блок 1 (выбор автора 11.12)**, A3 — HW-G5 блок 3 (`recipes/26-1_hand_A{1,2,3}.json`).
Штрих строк NB3 вышел ≈5 px рендера (≈0,66 мм — толще шариковой); `ink_even.py` утоньшил строки под подпись G5
(≈3,3 px, как у Адама) — одна ручка на всё, что пишет Габриэль. Подпись опущена на линию (bottom −4 px). Итоги —
`26-1/req_final10_a{1,2,3}.png`; ×5 — следов прежних строк нет; `extra_ink_px` ≈ 282.

## SIG-E1 — подпись Эммы Пирс (11.12, для описи 27; AI Studio `/u/0/`)

```
SIG-E1. A flat scan of a plain white office sheet with six different versions of one woman's real everyday signature in black ballpoint pen, two columns, three rows, lots of empty space between them. She is a 38-year-old British office coordinator who signs schedules, forms and handover sheets many times a day: her hand is small, neat and rounded - a tidy joined cursive with round loops, even letter height, a level baseline, controlled and quick, never showy; not calligraphy, not a font. She signs in Russian Cyrillic: exactly the initial "Э." and the surname "Пирс" - "Э. Пирс", readable in every version, every letter exactly as given, no Latin letters, nothing added. The six versions clearly differ in style, like six candidates for her signature: 1) small neat joined cursive, the surname fully legible; 2) the same but a little faster, the last letters running together; 3) rounded with a small closed loop on the Э; 4) compact, upright, very even; 5) slightly larger with a short straight underline; 6) quick, the surname compressed but still readable. Each stroke made only once - no tracing, no going over strokes, no doubled lines, no shaky lines. Natural ballpoint ink with tapered starts and ends. Each signature about 3 to 4 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels.
```

Итог: `signatures/nb3_SIG-E1.jpg` — шесть вариантов, текст верный, без обводки; у автора на выбор (превью `27_sigE_{1..6}`).
Паста — чёрная (канон L982). Голос на бумаге (CHARACTERS): «подпись — должностью» — в описи 27 по тексту «Э. Пирс».

**Автор 11.12: подпись Эммы — №6.** Повторы для описи 27 — SIG-E2 (`signatures/nb3_SIG-E2.jpg`, картинка 1 — №6):
«the same woman signs this exact signature four more times, as on four different forms on the same morning … each one
naturally a little different … not copies». Подписи Дэна для 27 — SIG-D2v (`nb3_SIG-D2v.jpg`) тем же приёмом (картинка 1 — `dan_sig_D-1`).

