# Рукописный текст через NB3 (проба 10.12.2026)

Автор 10.12: «реалистичный текст, написанный от руки — может NB3 чётко текст не потерять и сделать от руки?»
Проба на резолюции Адама в акте 11 (канон A-192, слово в слово). Если выйдет — рукой NB3 заменяем черновые шрифты
(ART-38) на листах: вынуть чернила (`sig_extract.py --box`), перекрасить в пасту листа, поставить `<img>` в вёрстку.

Картинка 1 — подпись Адама SIG-A2 ряд 3 (`signatures/adam_full_A2-3.png` на белом): почерк тот же.
Настройки AI Studio: System instructions пусто, Images only, Aspect 4:3, 2K, Thinking High, поиск выкл.

## HW-A1 — Адам, резолюция акта 11

```
HW-A1. Image 1 is the real signature of a man. Make a flat scan of a plain white office sheet with his handwriting in the same blue ballpoint pen, written by the same hand as the signature in Image 1: the same slant, letter shapes, speed and pressure. Write three separate versions of the same short note, one under another, lots of empty space between them. Each version is exactly two lines, written in Russian, letter for letter:
line 1: Отклонено. Маршрут эвакуации не менять.
line 2: Укрепить.
Every letter and punctuation mark must be exactly as given, all words fully readable; no extra or missing letters, no corrections. He is a 47-year-old American director of a research program, controlled and precise; he writes this decision quickly and firmly, pressing hard, the way a busy manager writes a resolution on a form: compact practiced Cyrillic cursive with a slight forward slant, not calligraphy, not a font. Natural ballpoint ink: pressure changes, thin tapered starts and ends, heavier downstrokes, tiny ink blobs where the pen paused. Line 1 about 13 cm wide. Nothing else on the paper: no ruled lines, no printed text, no signature, no numbers, no labels, no other words.
```

## HW-A2 — то же, быстрее и неровнее (в том же чате, после HW-A1)

```
HW-A2. Good, the text is exactly right - keep it letter for letter. Now make a new flat scan of a plain white office sheet with the same note written three more times by the same man, the same hand as the signature in Image 1, and this time the three versions must clearly differ from each other and from the previous image, like three real resolutions he wrote on different days. All three: faster and less tidy than before, not school copybook cursive - a confident adult hand in a hurry; letters slightly uneven in size, some joins skipped, the slant a little stronger, the ends of words trailing off; firm pressure, so the line is darker and a bit thicker on downstrokes, with tiny ink blobs where the pen paused. No line under the letter ш. Still every word fully readable: line 1: Отклонено. Маршрут эвакуации не менять. line 2: Укрепить. Same blue ballpoint, same size. Nothing else on the paper: no ruled lines, no printed text, no signature, no numbers, no labels.
```

## Итог пробы (10.12)

- **Текст NB3 не потерял**: все 6 вариантов (HW-A1 ×3, HW-A2 ×3) — буква в букву, с точками. HW-A1 — аккуратная
  школьная пропись, черта под «ш», три варианта почти копии; HW-A2 — быстрее, неровнее, живее, текст тот же.
- Кадры: `bunker-media/probes/doc_aging/hand/nb3_HW-A1_1.jpg`, `nb3_HW-A2_1.jpg`.
- Вставка: `hand_extract.py` (строки варианта делятся по связным пятнам — хвосты «р», «у» не режутся), ряд 1 HW-A2
  → `hand/adam_res_A2-1_{1,2}.png`, в вёрстке акта 11 — `<img class="sig hw">` (ширина 415 / 93 px CSS), `#font=1` —
  прежний шрифт. Проба листа — `11/v307/act11_hw.png`; итог `11/final` не тронут до выбора автора.
- Что помогает держать текст (документация Google к Nano Banana / Gemini image): точный текст в кавычках, язык назван,
  короткие строки, «letter for letter»; русский в списке поддерживаемых языков у модели Pro. Наше дополнение: правка
  в том же чате («the text is exactly right — keep it») держит текст и меняет только почерк.

## Автор 10.12: «да, хорошо выглядит… давай сделаем для всех; вариант 2; чтобы попадал по линии» → ART-153

- Акт 11: Адам — HW-A2 ряд 1 (`hand/adam_res_A2-1_{1,2}.png`), дата — HW-A3 ячейка 1 (`adam_date_A3-1_1.png`).
  **По линиям**: поворот строк убран (он поднимал правый конец на 8 px), верх картинки считается по базовой линии
  почерка (низ плотной полосы букв) — базовая линия на 4–6 px выше линейки бланка. Замер в рендере слоя руки.
- Дэн — свой почерк (HW-D1/D2), образец — его подписи SIG-D; строки «Что сделано» паста #2a3050, строка о заказе —
  чёрная гелевая (#141414). Список почерков — `design/documents/HANDS.md`.
- Сбой: HW-D2 в том же чате висел «Thinking» 3 мин → новый чат с образцом руки (вырезка HW-D1 ряд 1) — вышло.

### HW-A3 — дата Адама (тот же чат, после HW-A2)

```
HW-A3. Keep the hand of version 1 in your last image exactly: same pen, same speed, same pressure, same size of letters. Now make a new flat scan of a plain white office sheet where the same man writes only a short date, the way he dates his resolutions: "03.10" (zero, three, dot, one, zero). Six versions in two columns and three rows, lots of empty space between them, each slightly different like real dates written on different days. Digits exactly 0 3 . 1 0, all readable, no other characters. Each date about 1.5 cm wide. Nothing else on the paper: no ruled lines, no printed text, no signature, no labels.
```

### HW-A6 — дата Адама на кассете «06.10.08» (16.12, новый чат; картинка 1 — кадр HW-A3)

```
HW-A6. Image 1 shows six short dates written by one man with a dark blue ballpoint pen. Keep his hand exactly: same pen, same speed, same pressure, same slant, same shapes of digits. Make a new flat scan of a plain white office sheet where the same man writes only one short date: "06.10.08" (zero, six, dot, one, zero, dot, zero, eight). Six versions in two columns and three rows, lots of empty space between them, each slightly different like real dates written on different days. Digits exactly 0 6 . 1 0 . 0 8, all readable, no other characters. Every stroke is written once, nothing gone over twice. Each date about 2.5 cm wide. Nothing else on the paper: no ruled lines, no printed text, no signature, no labels.
```

Итог: одна генерация, шесть вариантов, все «06.10.08» цифра в цифру, рука как у HW-A3. Кадр — `hand/nb3_HW-A6_1.jpg`; на кассету взят вариант 1
(`design/props-web/recorder462/tools/cass_date.py`).

### HW-D1 — Дэн, «Что сделано» (картинка 1 — его подписи SIG-D)

```
HW-D1. Image 1 shows six versions of the real signature of one man. Make a flat scan of a plain white office sheet with his everyday handwriting in the same blue ballpoint pen, written by the same hand as the signatures in Image 1: the same angular letter shapes, sharp turns, speed and pressure. He is a 41-year-old American facility engineer: practical, always in a hurry, writes short work notes on forms; an angular quick hand, partly print and partly joined, upright or slightly slanted, letters a little uneven in size, nothing like school copybook cursive, not calligraphy, not a font. Write three separate versions of the same note, one under another, lots of empty space between them, each version a little different like notes written on different days. Each version is exactly two lines, written in Russian, letter for letter: line 1: Укрепил временной стяжкой. line 2: Держит, но только до замены. Every letter and punctuation mark must be exactly as given, all words fully readable; no extra or missing letters, no corrections. Natural ballpoint ink: pressure changes, thin tapered starts and ends, tiny ink blobs where the pen paused. Line 2 about 11 cm wide. Nothing else on the paper: no ruled lines, no printed text, no signature, no numbers, no labels, no other words.
```

### HW-D2 — Дэн, строка о заказе, гелевая (новый чат; картинка 1 — вырезка HW-D1 ряд 1)

```
HW-D2. Image 1 is a real note in one man's handwriting (ballpoint). Make a flat scan of a plain white office sheet where the same man, the same hand as in Image 1 (same letter shapes, size, slant and speed), writes one more line with a different pen: a black gel pen, so the line is solid black, a little thicker and smoother than the ballpoint, with small ink pools at the starts of strokes. Three versions one under another, lots of empty space between them, each a little different. Each version is exactly one line, letter for letter, Russian with the brand name in Latin letters: "Деталь заказана — Mesa Supply, 04.10. Д. М." Every letter, digit and punctuation mark exactly as given: a long dash after the second word, the date 04.10, the initials Д. М. with dots at the end; all fully readable; no corrections. About 14 cm wide. Nothing else on the paper: no ruled lines, no printed text, no signature, no labels.
```

### HW-K1 — Коннор, номера кассет протоколов 30–36 (11.12, /u/0/, без образца руки)

Автор 11.12: «Кассета № — вписать ручкой номер, у всех разные, порядок придумай». Порядок — по времени записи
(28.10: Харт 1, Силва 2, Пирс 3, Уолш 4, Миллер 5; 29.10: Сато 6, Моро 7), `make_transcripts.py` TAPES.
Пишет Коннор, когда сдаёт кассету в опись. Почерк Коннора — предложение TECH, ждёт автора.

```
HW-K1. Make a flat scan of a plain white office sheet where one man writes evidence tape numbers by hand with a black ballpoint pen. He is a county police investigator in his forties who labels evidence every day: a quick, tidy, practical hand, small and firm, slightly slanted to the right, digits clear and businesslike, not school copybook, not calligraphy, not a font. Two columns, each column written on a different day so the two versions of each number differ a little. In each column seven numbers one under another, lots of empty space between them, each exactly as given, letter for letter: 1128-А1, 1128-А2, 1128-А3, 1128-А4, 1128-А5, 1128-А6, 1128-А7. The letter А is a capital A. Every digit, the hyphen and the letter exactly as given, all fully readable, no corrections. Each number about 2.5 cm wide. Natural ballpoint ink: pressure changes, thin tapered starts and ends, a tiny ink blob where the pen paused. Nothing else on the paper: no ruled lines, no printed text, no boxes, no labels, no other words.
```

**Автор 11.12 о пасте Коннора: чёрная.** Красная «слишком акцентная — игрок подумает, что это подсказка, а номер
фоновый». На протоколе 32 номер Коннора и подпись Пирс (чёрная по канону) — одного цвета; различие там — почерком.
Вырезки HW-K1 правый столбец → `hand/connor_tape_1…7.png` (паста `#1b1b22`).

## Подписи — заход TECH 11.12 (просьба автора: «сразу все подписи наших персонажей, которых ещё нет, через NB3»)

Один чат /u/0/, Images only, High; в начале каждого — «New task, a different person». Кадры —
`bunker-media/probes/doc_aging/signatures/nb3_SIG-D2|K2|L2|M2|C1|R1|T1.jpg`, показ — `.preview/docs-tech-psych/sig_*.jpg`
(цифры 1–6 по рядам). Прежние SIG-D/K/L/M (VOICE, 10.12) — слишком ровные, как пропись; Эмма — у VOICE (SIG-E1).
Цвет на листе — перекраска вырезки в пасту по таблице «Пасты» (`HANDS.md`); Лея — карандаш с самого кадра.

- **SIG-D2 Дэн** — «Д. Миллер», тёмно-синяя шариковая, угловато, полупечатно, хвост-черта.
- **SIG-K2 Кейт** — «К. Уолш», мелко, быстро, наклон, «Уо» ясно, дальше волна с длинным хвостом, нажим.
- **SIG-L2 Лея** — «Л. Моро», мягкий графитный карандаш, широкие петли, лёгкий росчерк.
- **SIG-M2 Мика** — «М. Сато», мелкие быстрые печатные, чёрточка после.
- **SIG-C1 Коннор** — «Б. Коннор», чёрная шариковая, деловито, «нн» слитно, короткое подчёркивание.
- **SIG-R1 Ричард Хейл** — «Р. Хейл», чёрная, высокое «Р», сжатая фамилия, длинная прямая черта вправо.
- **SIG-T1 Том Бернар** — «Т. Бернар», синяя, свободно, округло, петля на конце.

Общий хвост промптов: «It must look like a real signature signed hundreds of times: fast, personal, confident, characterful,
not calligraphy, not a font, not school copybook. Natural ballpoint ink: pressure changes, thin tapered ends, tiny ink blobs
where the pen paused. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels,
no other words.» Полные тексты — в истории чата сессии TECH 11.12; характер каждого — строкой выше.
- **SIG-G6 Габриэль латиницей** — для протокола 34 (подписывает латиницей). Образец — принятая G5-1 («Г. Силва»), вложена как
  Image 1: «six versions of the same man's signature written in Latin letters instead: "G. Silva" — by exactly the same hand
  as in Image 1: the same confident fast strokes, slant, letter width, rhythm, pressure and the same long sweeping underline».

**Выбор автора 11.12:** Дэн 2, Кейт 2, Лея 6, Мика 4, Коннор 4, Том 5, G. Silva 4; Хейл 5 (переспрошено, автор 11.12) → `signatures/hale_sig_R1-5.png`, паста #1b1b22.
Вырезки (`sig_extract.py --box` по ячейке, паста из «Пасты» HANDS.md) — `bunker-media/probes/doc_aging/signatures/`:
`dan_sig_D2-2` #2a3050 · `kate_sig_K2-2` #33338c · `leah_sig_L2-6` #4a4a4a (карандаш) · `mika_sig_M2-4` #24508f ·
`connor_sig_C1-4` #1b1b22 · `tom_sig_T1-5` #22388a · `gabriel_sig_G6-4` #2a52b5; Эмма — `emma_sig_E1-6` #1a1a1a (выбор
автора через VOICE). Подпись Дэна D2-2 заменяет временную D-1 (протокол 30, акты 11 и 12 — пересобрать).

**Исправление 11.12 (D2-2).** Первая вырезка `dan_sig_D2-2` взята не из кадра TECH: VOICE в 12:29 сохранил свой кадр подписей
Дэна (4 повтора для описи 27) под тем же именем `nb3_SIG-D2.jpg`, и вырезка в 12:34 пришлась на ячейку 2 его сетки 2×2 —
другая подпись. Кадр VOICE теперь `nb3_SIG-D2v.jpg`. Полный кадр TECH не сохранился (временный чат AI Studio), поэтому D2-2
вырезана заново из превью, которое видел автор: `nb3_SIG-D2_preview.jpg` (1100×1040, сетка 2×3), рамка 548,68,1000,280 →
443×208 px; на листе подпись около 88 px высотой, разрешения хватает. Неверная вырезка — `signatures/old/`. Протокол 30,
стр. 2 пересобран. Паста передаётся с «#» (`--ink "#2a3050"`): без него инструмент читает цвет со сдвигом.

**SIG-L3 (11.12): подпись Леи ручкой.** Автор: бюро не дало бы расписаться карандашом, форму L2-6 оставить. Картинка 1 —
вырезка L2-6 на белом (`.preview/docs-tech-psych/up/leah_sig_ref.png`). Промпт: «SIG-L3. Image 1 is a signature written in
pencil. Make a flat top-down scan of a sheet of plain white office paper on which the same woman signed the same signature
six times with an ordinary blue ballpoint pen, arranged in a neat grid of 2 columns and 3 rows with lots of white space
between them. Every copy must keep exactly the shape of Image 1: the same letters "Л. Моро", the same big looping Л, the
same dot, the same tall М, the same small оро, the same long wavy underline going down-left — same proportions, slant and
size, only the natural small differences of a real person signing again. Ballpoint line: thin, even width, smooth continuous
strokes, slightly lighter where the pen moved fast, tiny ink blobs at a few stroke starts, no pencil grain, no shading. Ink
colour dark blue. Light pressure. No other text, no numbers, no lines, no shadows, no objects.» Кадр `signatures/nb3_SIG-L3.jpg`;
выбрана ячейка 4 — ближе всех к L2-6 по наложению (0,996). Вырезка `leah_sig_L3-4.png`, паста `#2e3a78` (ручка бюро на
столе для подписи; ни у кого в протоколах такой нет). Протокол 31 стр. 2 пересобран.

### HW-D3 / HW-D3b — Дэн, «нет» и дата «30.09» в акте 10 (11.12, /u/1/, картинка 1 — его строки из акта 11)

Картинка 1 — `dan_done_D1-1_{1,2}.png` на белом (`.preview/docs-tech-psych/dan_hand_ref.jpg`). HW-D3: два столбца,
«нет» ×6 и «30.09» ×6. Даты вышли сразу; «т» в «нет» NB3 написал прописной (как «m»), у Дэна «т» печатная (как
в «стяжкой», «только») → HW-D3b в том же чате: «т как маленькая печатная T, никогда как m». Кадр
`hand/nb3_HW-D3b_1.jpg`; ряд 1 → `hand/dan_net_D3-1_1.png`, `hand/dan_date10_D3-1_1.png` (паста #2a3050).
В вёрстке — 6,6 px кадра на px CSS (как строки Дэна в акте 11), базовая линия на 5 px выше линейки; шрифт — `#font=1`.

### HW-O1 — дежурный офиса, лист 18 (12.12, /u/0/: лимит /u/1/ кончился)

Без картинки-образца (рука нового человека, не персонажа). Промпт: скан белого листа без линеек, синяя офисная
шариковая; «мужчина-дежурный записывает сообщение быстро, держа трубку: беглая русская пропись, наклон вправо,
связно, мелко-средне, нажим неровный, каждое слово разборчиво»; 10 строк листа 18 буква в букву, без номеров; ниже —
три короткие неразборчивые подписи того же человека. Окно Drive — «Cancel and use Temporary chat». Кадр
`hand/nb3_HW-O1_1.jpg`: все строки верны с первого раза. Вырезка `hand_extract.py … 90,140,1720,1545
270,390,540,700,850,975,1130,1280,1410 hand/duty18_O1 --ink #1f3a93`; подписи — по рамкам, взята средняя (sigB).
В вёрстке — 2,75 px кадра на px CSS, базовая линия на 8 px выше пунктира; шрифт — `#font=1`.

## HW-MK — Мика Сато, блокнот (41), три пробы, 13.12.2026

ULTRA, 2K, Images only, Opaque; Image 1 — принятая подпись «М. Сато» (SIG-M2, клетка 4). Первый заход — почти одинаковые ровные
«рукописные шрифты»; показаны вторые (`b`): в правке прямо названо, чем почерк живой (скачут высоты, строка плывёт). Текст — со
стр. 11, все буквы на месте. Черту под «ш» модель ставит, даже если запретить.

```
HW-MK1. Image 1 is the real signature of a young woman. Make a flat scan of plain white paper with a short private note by the same hand: the same letter shapes and character. She is 29, a freelance reporter, quick and ironic; she writes for herself in a pocket notebook, standing, on her knee. Her hand: small separate printed letters, never joined, narrow and upright, quick, with gaps between letters; long flat dashes; every stroke written once. Exactly four lines, in Russian, letter for letter: line 1: "д.10. Кейт — прошлый заезд: была." line 2: "Признала — дальше ни слова (дикт.)." line 3: "п.3 — клюнула! Знает." line 4: "Организатор — медик?" Every letter, digit and punctuation mark exactly as given, fully readable, no extra or missing letters, no corrections. Letters uneven in size, lines drifting slightly, not calligraphy, not a font, not school copybook; the same letter never looks identical twice. Blue ballpoint pen, medium dark blue, thin line, natural pressure changes, tiny ink blobs where the pen paused. The note fills most of the width of the picture. Nothing else on the paper: no ruled lines, no grid, no signature, no labels.
```

```
HW-MK1b. The text is exactly right, keep it letter for letter. But this looks like a tidy handwriting font. Write the same four lines again as a real reporter's scribble: small cramped separate printed letters, scratched down in seconds with the notebook on a knee. Letter heights jump, some letters squashed, some wide; о not closed, а sometimes only a hook and a stick, т and п quick and crooked, к with a detached leg; words tilt differently, lines drift up and down and are unevenly spaced, the gaps between words differ; dashes of different length. Strokes are thin and dry, skipping here and there, sharper and darker where she pressed. The same letter never has the same shape twice. Every word must still be readable. No bar under ш, no corrections, plain flat white paper, no folds, no shadows. Nothing else.
```

```
HW-MK2. Image 1 is the real signature of a young woman. Make a flat scan of plain white paper with a short private note by the same hand. She is 29, a freelance reporter, quick and ironic; she writes for herself in a pocket notebook while somebody is talking, without looking at the page. Her hand: small, very fast, half printed and half joined: two or three letters run together, then a break; slanted forward; word endings flattened into a short tail, yet still readable; dashes thrown across with speed; every stroke written once. Exactly four lines, in Russian, letter for letter: line 1: "д.10. Кейт — прошлый заезд: была." line 2: "Признала — дальше ни слова (дикт.)." line 3: "п.3 — клюнула! Знает." line 4: "Организатор — медик?" Every letter, digit and punctuation mark exactly as given, all words readable, no extra or missing letters, no corrections. Letters uneven in size, baselines climbing a little, not calligraphy, not a font, not school copybook; the same letter never looks identical twice. Blue ballpoint pen, medium dark blue, thin line, natural pressure changes, tapered fast ends. The note fills most of the width of the picture. Nothing else on the paper: no ruled lines, no grid, no signature, no labels.
```

```
HW-MK2b. The text is exactly right, keep it letter for letter. But this looks like a neat italic handwriting font. Write the same four lines again as real speed writing, taken down while a person is talking: strong forward slant, long flat words, letters in a word run together in one pull of the pen, middle letters low and flattened, tall letters and tails long and thrown out, the last letters of a word trail into a nearly straight line; dashes long and fast, touching the next word; the question mark and the exclamation mark dashed off. Letter sizes vary strongly, lines climb to the right and are unevenly spaced. Thin line, lighter where the pen flew, darker at the turns. The same letter never has the same shape twice. Each word must still be readable to a careful reader. No bar under ш, no corrections, plain flat white paper, no folds, no shadows. Nothing else.
```

```
HW-MK3. Image 1 is the real signature of a young woman. Make a flat scan of plain white paper with a short private note by the same hand. She is 29, a freelance reporter, quick and ironic; she writes for herself in a pocket notebook, late in the evening, in bed. Her hand: small rounded printed letters, low and wide, leaning slightly backwards, open round о and а, short stems, letters close together but hardly joined, a relaxed modern personal hand; dashes short and firm; every stroke written once. Exactly four lines, in Russian, letter for letter: line 1: "д.10. Кейт — прошлый заезд: была." line 2: "Признала — дальше ни слова (дикт.)." line 3: "п.3 — клюнула! Знает." line 4: "Организатор — медик?" Every letter, digit and punctuation mark exactly as given, fully readable, no extra or missing letters, no corrections. Letters uneven in size, not calligraphy, not a font, not school copybook; the same letter never looks identical twice. Blue ballpoint pen, medium dark blue, thin line, natural pressure changes, tiny ink blobs where the pen paused. The note fills most of the width of the picture. Nothing else on the paper: no ruled lines, no grid, no signature, no labels.
```

```
HW-MK3b. The text is exactly right, keep it letter for letter. But this is a neat slanted font and not what I asked. A completely different hand: tiny round letters, low and wide like beads, leaning slightly to the LEFT, no long tails at all, д written as a small printed д with a flat base, у and р with very short stems, з as a small 3. Letters sit close to each other but do not join. Written late in the evening by a tired woman lying in bed: the size shrinks toward the end of a line, the lines sag, round letters are not closed, some letters overlap, spacing uneven, pressure soft and changing, the pen skips now and then. The same letter never has the same shape twice. Every word readable. No bar under ш, no corrections, plain flat white paper, no folds, no shadows. Nothing else.
```

## HW-MP — Мика Сато, все 14 страниц блокнота (41) рукой H1, 13.12.2026

ULTRA, 2K, Images only, Opaque; Image 1 — принятая проба HW-MK1b. Текст проверен по буквам: верен во всех восьми кадрах, лишней
была одна черта под «ж» («наживкой», MP1) — убрана. Строки ползут вверх, размер букв в кадрах разный: выпрямляет и сводит к одному
размеру `design/tools/doc_aging/nb41_lines.py`.

```
HW-MP1. Image 1 is a sample of a real woman's handwriting. Write a new text by exactly the same hand with the same pen: the same small separate printed letters, the same two shapes of д (printed д at the start of notes, rounded ∂ inside words), the same short bar under ш, the same slightly climbing uneven lines, the same dark blue ballpoint line width. Private notes made quickly in the evening: letters vary in height and shape, the same letter never looks identical twice, not a font, not calligraphy. Every stroke written once. Flat scan of plain white paper, one line of text under another, left aligned, the same letter size in all lines, generous empty space between the lines so that tails never touch the next line. Exactly 8 lines in Russian, letter for letter, with every dash, dot, comma and bracket as given: line 1: "Заметка (Фрэнку, прошлая осень) —" line 2: "что держится" line 3: "п.1. Набор — через подрядчика. подтв." line 4: "п.2. Заказчик. подтв." line 5: "п.3. Главное. Источник: нет." line 6: "Пустила наживкой — если" line 7: "правда, кто-нибудь" line 8: "дёрнется." No extra or missing words, no corrections, no ruled lines, no grid, no shadows, no labels, nothing else.
```

```
HW-MP2. Image 1 is a sample of a real woman's handwriting. Write a new text by exactly the same hand with the same pen: the same small separate printed letters, the same two shapes of д (printed д at the start of notes, rounded ∂ inside words), the same short bar under ш, the same slightly climbing uneven lines, the same dark blue ballpoint line width. Private notes made quickly in the evening: letters vary in height and shape, the same letter never looks identical twice, not a font, not calligraphy. Every stroke written once. Flat scan of plain white paper, one line of text under another, left aligned, the same letter size in all lines, generous empty space between the lines so that tails never touch the next line. Exactly 10 lines in Russian, letter for letter, with every dash, dot, comma and bracket as given: line 1: "д.1. Нас восемь. Руководитель —" line 2: "вежливый, как закрытая дверь." line 3: "Координатор — всё записывает. Как я." line 4: "Инженер — добрый, уставший." line 5: "Медик — улыбается всем одинаково." line 6: "Художница — тихая." line 7: "Британец — не подходить." line 8: "Мексиканец — кивает, улыбается." line 9: "Англ. —" line 10: "почти ноль." No extra or missing words, no corrections, no ruled lines, no grid, no shadows, no labels, nothing else.
```

```
HW-MP3. Image 1 is a sample of a real woman's handwriting. Write a new text by exactly the same hand with the same pen: the same small separate printed letters, the same two shapes of д (printed д at the start of notes, rounded ∂ inside words), the same short bar under ш, the same slightly climbing uneven lines, the same dark blue ballpoint line width. Private notes made quickly in the evening: letters vary in height and shape, the same letter never looks identical twice, not a font, not calligraphy. Every stroke written once. Flat scan of plain white paper, one line of text under another, left aligned, the same letter size in all lines, generous empty space between the lines so that tails never touch the next line. Exactly 9 lines in Russian, letter for letter, with every dash, dot, comma and bracket as given: line 1: "д.2. Адам: кабинет заперт всегда," line 2: "ключ на нём." line 3: "Разговорник не спасает." line 4: "д.3. Учебная тревога (на диктофоне)." line 5: "Дэн орал про перила." line 6: "Ник — радио. Говорить" line 7: "не стал — сразу," line 8: "жёстко." line 9: "Облом." No extra or missing words, no corrections, no ruled lines, no grid, no shadows, no labels, nothing else.
```

```
HW-MP4. Image 1 is a sample of a real woman's handwriting. Write a new text by exactly the same hand with the same pen: the same small separate printed letters, the same two shapes of д (printed д at the start of notes, rounded ∂ inside words), the same short bar under ш, the same slightly climbing uneven lines, the same dark blue ballpoint line width. Private notes made quickly in the evening: letters vary in height and shape, the same letter never looks identical twice, not a font, not calligraphy. Every stroke written once. Flat scan of plain white paper, one line of text under another, left aligned, the same letter size in all lines, generous empty space between the lines so that tails never touch the next line. Exactly 10 lines in Russian, letter for letter, with every dash, dot, comma and bracket as given: line 1: "д.4. Габриэль переводчика и не просит." line 2: "Удобно. Эмма тоже всё запирает." line 3: "д.5. Выдача. Таблица — две партии," line 4: "время разное. Почему??" line 5: "Ник ушёл из-за стола (дикт.)." line 6: "д.6. Эмма — болтали про питомцев" line 7: "(дикт.)." line 8: "Лея целыми днями в комнате анкет," line 9: "раскладывает." line 10: "Рисует." No extra or missing words, no corrections, no ruled lines, no grid, no shadows, no labels, nothing else.
```

```
HW-MP5. The same hand, the same pen, the same letter size, the same plain white paper. New text, exactly 9 lines in Russian, letter for letter: line 1: "д.7. Адам каждое утро — сначала" line 2: "узел, потом кабинет." line 3: "Версия: главный не он — «офис»." line 4: "Ник в связи сечёт лучше" line 5: "инженера." line 6: "д.8. Лея — прошлый заезд?" line 7: "«Не слышала». Похоже, правда." line 8: "Кейт пишет журнал при мне," line 9: "каждую выдачу." Left aligned, generous space between lines, every stroke written once, no extra words, no corrections, nothing else.
```

```
HW-MP6. The same hand, the same pen, the same letter size, the same plain white paper. New text, exactly 9 lines in Russian, letter for letter: line 1: "д.9. Дэн — прошлый заезд: был." line 2: "Одна фраза — и закрылся (дикт.)." line 3: "По регламенту и наверх, всегда." line 4: "д.10. Кейт — прошлый заезд: была." line 5: "Признала — дальше ни слова" line 6: "(дикт.)." line 7: "п.3 — клюнула!" line 8: "Знает." line 9: "Организатор — медик?" Left aligned, generous space between lines, every stroke written once, no extra words, no corrections, nothing else.
```

```
HW-MP7. The same hand, the same pen, the same letter size, the same plain white paper. New text, exactly 7 lines in Russian, letter for letter: line 1: "д.11. Эмма — доступа ноль," line 2: "терминал закрыт." line 3: "Дата рождения — ?" line 4: "Девичья фамилия матери — ?" line 5: "д.13. Адам — п.3, публикация." line 6: "Наживка —" line 7: "не клюнул." Left aligned, generous space between lines, every stroke written once, no extra words, no corrections, nothing else.
```

```
HW-MP8. The same hand, the same pen, the same plain white paper, but this page was written in the middle of an alarm, at night, with cold shaking hands: the same letter shapes, only the strokes tremble slightly, the pressure is harder, the letters are a little larger and more uneven, the lines jump. New text, exactly 3 lines in Russian, letter for letter: line 1: "д.12. Капец." line 2: "ночь — Фрэнку всё," line 3: "пока есть узел." The single word "Капец." is circled twice with the same pen: two quick uneven ovals one over the other around this word only, not touching the letters and not touching "д.12.". Left aligned, very generous space between lines, letters written once, no extra words, no corrections, nothing else.
```

## DK41 — Мика Сато, рисунки и пометки в блокноте (41), наброски, 13.12.2026

ULTRA, 2K, Images only, Opaque; Image 1 — проба HW-MK1b. Вырезает и раскладывает `design/tools/doc_aging/nb41_marks.py`.

```
DK41-1. Image 1 shows the handwriting and the blue ballpoint pen of a young woman, a reporter. Make a flat scan of plain white paper with six small separate doodles by the same person with the same thin blue ballpoint pen, drawn in her private notebook out of boredom. She cannot really draw: quick, clumsy, funny, few lines, lines not closed, proportions wrong, no shading except a few hasty strokes, every line drawn once. Not a professional cartoon, not clip art, not cute stickers. Arrange them in three columns and two rows with a lot of empty white space between them. Top row: 1) a fishing line coming down with a hook and a worm on it; 2) the same line and hook with a fat goggle-eyed fish that has just bitten it; 3) the same line with a bare empty hook, the line limp, two tiny ripple arcs on the water under it. Bottom row: 4) an old portable radio with an antenna, thin arms crossed on its front, two thin legs and a sulky face; 5) a closed door that wears a necktie and has a polite straight mouth and two dot eyes; 6) three little round heads in a row with exactly the same wide smile. No words, no letters, no numbers, no frames, no grid, no shadows, flat white paper.
```

```
DK41-2. Image 1 shows the handwriting and the blue ballpoint pen of a young woman, a reporter. Make a flat scan of plain white paper with quick working marks by the same hand with the same thin blue ballpoint pen, each one separate, with a lot of empty white space between them, in three rows. Top row: a long hasty double underline; a wide flat oval ring drawn in one fast loop whose ends cross, empty inside; a short curved arrow. Middle row, small handwritten pieces in Russian, letter for letter: "кто??" ; "1." ; "2." ; "3." ; a quick tick mark; "(д.6)" ; "Г. — 5:1". Bottom row: on the left a small hand-drawn calendar of five rows with six little boxes each, drawn without a ruler, the first two rows of boxes crossed out with one quick X in each box, the other three rows empty; on the right a half-played game of dots and boxes: a field of six by five dots, some neighbours joined with short lines, five closed little squares marked inside with the letter "Г" and one closed square marked with the letter "М". Uneven, hurried, real pen pressure, every stroke drawn once, not a font, not clip art. Nothing else, no frames, no grid on the paper, no shadows, flat white paper.
```

Принят средний крючок из DK41-3 (A-322); из DK41-2 взяты обводка, стрелка, «кто??» и цифры.

```
DK41-3. Image 1 shows the handwriting and the blue ballpoint pen of a young woman, a reporter. She cannot draw. Make a flat scan of plain white paper with three separate tries of the same tiny doodle in one row, with a lot of empty space between them, same pen, same thin line: an empty fishing hook on a line. Each one is drawn in three seconds, in two or three single pen strokes: one wobbly thread coming down, turning at its end into a plain J-shaped hook with one short barb stroke. Only single lines: no double outlines, no thickness of the metal, no ring, no knot, no shading, no reflections. Under the hook at most two short curved strokes for the water. The three tries differ a little: the first has a nearly straight thread, the second a thread with one lazy bend and water strokes, the third a crooked hook that is too wide. Like the margin of a school notebook, not an illustration, not an icon, not clip art. No words, no grid, no frames, no shadows, flat white paper.
```
