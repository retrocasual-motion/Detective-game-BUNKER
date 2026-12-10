# Подписи персонажей — NB3 (VOICE, 10.12)

Просьба автора 10.12: «давай сделаем подписи реалистичные у Адама и у других сразу персонажей … через nb3, как с Ником сделали».
Способ — как SIG-N у Ника (TECH, `nb3/DOC_W_PROMPTS.md`): шесть вариантов на белом листе → выбор автора → чернила вынимаются
и перекрашиваются в пасту листа (`design/tools/doc_aging/sig_extract.py`) → картинкой в вёрстку. Ник — уже принят (SIG-N, 2).
Подписи по правилу дубляжа — кириллицей (как «НХарт» у Ника). У Габриэля два набора: протокол 34 в каноне — «латиницей».
Настройки AI Studio как у DOC-W. Запуск сам через Claude in Chrome.

## Результат прогона 10.12 (картинки — `bunker-media/probes/doc_aging/signatures/nb3_SIG-*.jpg`)

| Набор | Как вышло | Черновой выбор VOICE |
|---|---|---|
| SIG-A Адам | «А. К.» читается; у 1, 4, 6 «К» похоже на латинскую «h» | 2 (стоит в заявке) |
| SIG-G1 Габриэль, кириллица | слишком ровно, как шрифт маркером — отклонено, переснято как G3 | — |
| SIG-G3 Габриэль, кириллица, «неуклюже, с нажимом» | живой нажим, обведённые штрихи | 1 (стоит в заявке) |
| SIG-G2 Габриэль, латиница | живо; вопрос о правиле дубляжа (протокол 34 — «латиницей») | — |
| SIG-E Эмма | аккуратная пропись, «Пирс» читается | — |
| SIG-D Дэн | угловато, быстро, «Мил» читается | — |
| SIG-K Кейт | «Уолш» читается; в 6 лишний дефис | не 6 |
| SIG-L Лея | плавно, с росчерком | — |
| SIG-M Мика | быстро, «Сато» читается | — |

Вынуть выбранную: `python -P -E -X utf8 design/tools/doc_aging/sig_extract.py <кадр> <ячейка> <выход.png> --ink <паста листа>`.

## SIG-G3 — Габриэль, кириллица, неуклюже (замена G1)

```
SIG-G3. A flat scan of a plain white office sheet with six different versions of one person's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The person is a 34-year-old Mexican furniture maker with big rough working hands; he rarely writes anything, presses very hard, and his handwriting is clumsy: letters uneven in size and spacing, wobbly lines, slightly shaky strokes, slanted to the right, not neat and nothing like a font or a marker lettering. He signs in Russian Cyrillic: the initial "Г." and the surname "Силва". The surname "Силва" must stay readable in every version. It must look like a real everyday signature, not calligraphy: some versions with a short rough underline. Natural ballpoint ink: pressure changes, heavy dents where he pressed, tiny ink blobs where the pen paused, some strokes gone over twice. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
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
