# NB3: проба износа бумаги (DOC-W, 09.12.2026)

Зачем: автор 09.12 — документы слишком чистые, нужен лёгкий базовый износ; проверить, даст ли Nano Banana 3 лучше
текстуры, чем библиотека следов. Правило ART §8 не меняется: текст документа не генерируется. W1 — основной путь
(чистый лист без текста → слой бумаги и износа для сборки DOC-A, рельеф из него же). W2 — проверка: выдержит ли NB3
правку целого документа без «плывущих» букв (сверка в 100 %).

Настройки AI Studio: System instructions пусто, Images only, Aspect Auto, 2K, Thinking High, поиск выкл.

## DOC-W1 — чистый лист с лёгким износом (картинка 1 — бумага TL-154, бумага акта 11)

```
DOC-W1. Image 1 is a flat scan of blank dense cream office form paper — use it only for the paper itself: its colour and fibre texture. Make a new image: one full blank sheet of this paper in A4 portrait, filling the whole frame edge to edge, scanned flat on a flatbed scanner under even light, seen exactly from above. The sheet is about one month old and was handled normally: it lay in a cardboard office folder and was taken out and put back many times. Show only light, quiet everyday wear: very soft waviness of the paper and a few faint soft creases, slightly greyer edges from hands (a little more along the right edge, where it was held), one corner very slightly softened and bent, faintly uneven tone. Keep the fibre texture of image 1. Absolutely no text, letters, numbers, lines, boxes, stamps, logos, stains, coffee rings, sharp fold lines, tears, holes, burns, white chips or dots. Realistic and neutral, not aged, not yellowed, not vintage. No background around the sheet.
```

## DOC-W2 — правка целого документа (картинка 1 — акт 11, чистая сборка)

```
DOC-W2. Image 1 is a scanned form document. Keep every letter, number, line, box, signature and handwritten word exactly as it is — do not redraw, retype, move or sharpen any text. Change only the paper: it is about one month old and was handled normally — it lay in a cardboard office folder and was taken out and put back many times. Add light but clearly visible everyday wear: gentle waviness that catches the scanner light as soft broad shading, a few faint soft creases (not sharp fold lines), slightly greyer edges from hands (a little more along the right edge), the bottom right corner softly bent, faintly uneven tone. The sheet edges stay straight, cleanly cut office paper edges. No new marks, no stains, no coffee rings, no tears, no extra text. Same framing: the full sheet, flat scan, seen exactly from above.
```

## Итоги пробы (09.12, сессия TECH; запуск сам через Claude in Chrome)

Сравнение — `.preview/docs-tech-psych/act11_wear_1_2_3_4*.jpg`: 1 — акт 11 как сейчас (рецепт 11.json), 2 — лёгкий износ
из библиотеки (TL-122 заломы, TL-312 тон, HF-W1 края), 3 — NB3 правит весь лист (W2), 4 — гибрид: бумага и износ из
NB3, текст и рука — наши, побуквенно.

- **W1 (чистый лист):** бумага настоящая, но износ еле виден даже после правки «сделай заметнее» (W1b); сила
  следа всё равно задаётся кодом — годится как сырьё библиотеки, не как готовый вид.
- **W2 (весь лист):** NB3 сохранил текст — сверка по пикселям после выравнивания: сдвиг 0,02 px, ни одного
  лишнего штриха; пропуски — только посветлевшие тонкие линии рамок (тон, не форма). Износ правдоподобный: мягкий
  загнутый угол, сероватый правый край, волна. Минусы: тонкие линии бледнеют, буквы чуть мягче; в первой пробе
  края стали «рваными, как акварельная бумага» — во второй запрещено («cleanly cut edges»), прошло.
- **Гибрид (4):** текст гарантированно наш (берётся из вёрстки, умножением), из NB3 — только бумага с износом
  (текст из неё вынут и закрашен по соседям). Рельеф — из яркости NB3: волокно ×0,55, волна ×3 (σ 6–150 px);
  вдавленная ручка из нашей сборки сюда пока не добавлена.
- Попутно: пробы `act11_B/D` в медиа собраны со старой вёрстки (до аудита и A-280: «ДОКУМЕНТАЦИЯ ОБЪЕКТА»,
  «Colton Supply»); текущая — `11_defect_act.html` (Mesa Supply). Для показа пересобрано с текущей.

### Сочетание «4 + 2» (автор 09.12: уголки от 4, общий износ от 2, ослабить на 40–50 %)

Проба `act11_mix_5_6.jpg`: 5 — износ библиотеки ×0,5, 6 — ×0,6, поверх гибрида 4. Как собрано (пока скриптом в
scratch, в `assemble.py` не перенесено): слой износа = (сборка с рецептом w4) / (та же сборка без следов), под
текстом заполнен по соседям, чтобы не тянуть сдвинутые буквы; накладывается в степени k (0,5 / 0,6) умножением на
гибрид. Рельеф = волокно NB3 ×0,55 + волна NB3 ×3 + рельеф заломов библиотеки ×k (сглажен σ 2 px) + вдавленная
ручка из нашей сборки. Текст сверен: лишних штрихов нет (68 px — шум края рамок).

### Выбор автора (09.12): 6 и нажим слабее

Взят вариант 6 (износ библиотеки ×0,6 поверх гибрида 4). Нажим резолюции ослаблен: бороздка ручки теперь своя —
внутри линии чернил (эрозия 1 px, размытие 0,9 px), глубина 0,08 вместо `indent` 0,7 у Коула и 0,05 у Миллера.
Прежняя бороздка была шире линии и глубже волокна в ~10 раз — под лампой давала белый ободок у букв.
Волокно рельефа — из нашей сборки (оно есть и под текстом), из NB3 — только крупная волна (σ 12–150 px).
Маска «чернил NB3» — только у нашего текста (±12 px), чтобы не съесть тень края листа и линию загиба угла.
Скрипт пробы — `mix_probe.py` (пути относительные, к папке пробы); файлы — `bunker-media/probes/doc_aging/11/act11_mix6*`
(цвет, лампа, height 16 bit, normal). В `assemble.py` не перенесено.

## TEAR-2 — рваный край листа 51/42 по образцу (ART-151)

Прикрепить: кадр `tear_nb3.py pair` (две половины на тёмном столе) и вырезку края TL-367 (серая бумага на чёрном).
Настройки как у DOC-W (Images only, без поиска, Opaque, Thinking High). Ссылаться на картинки по виду, не по номеру:
порядок вложений в AI Studio не гарантирован.

```
TEAR-2. The image with text shows two halves of one office sheet torn apart by hand, lying on a dark table, scanned from above. The other image (grey paper on black) is a real photo of a hand-torn edge of the same kind of office paper - the reference. Edit only the image with text: change ONLY the two torn edges so they look exactly like the torn edge in the reference: a narrow band of exposed paper fibre along the tear, slightly lighter and rough, fluffy uneven outline with tiny loose fibres, a faint step where the top layer of paper separated; on some stretches the fibre band is on the upper half, on others on the lower half. Keep the overall path and shape of the tear exactly as it is. Keep every letter, word, line, logo and signature exactly as they are - do not redraw, move or retype any text; letters touching the tear stay cut exactly where they are; the fibre band never covers letters. Do not change the rest of the paper, the table, the shadows, the framing or the position of the halves. Output the same framing as the image with text.
```
Итог 09.12 (51/42): текст не тронут (0 лишних/пропавших px); путь местами уводит — поэтому merge держит наш путь ±0,6 мм.

## SIG-P — неразборчивые подписи шариковой ручкой (лист 51, психолог; A-165)

Запуск 09.12 (второй аккаунт AI Studio, Images only, 2K, Opaque, Thinking High, без поиска). Ответ — 6 подписей
на белом листе; выбрана 1 (верх слева). Чернила вынимаются по синему каналу и перекрашиваются в пасту листа.

```
SIG-P. A flat scan of a plain white office sheet with six different real handwritten signatures in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. Each is the quick everyday signature of a different adult professional (like doctors sign medical forms): fast, confident, signed thousands of times. Make them look completely real: natural ballpoint ink with pressure changes, thin tapered starts and ends, slightly heavier on downstrokes, tiny ink blobs where the pen paused, loops that overlap and cross, uneven letter heights, a slight slant, some with an underline or a return stroke, one with a separate short dot or tick. They must be illegible: no readable letters, no readable names or initials, no words, in no alphabet - just the flow of handwriting. Each about 4 to 6 cm wide, about the size of a real signature. Nothing else on the paper: no lines, no printed text, no numbers, no labels.
```

Проверка: смотреть каждую крупно — генератор всё равно рисует буквы (5 — «…ott», 6 — «С»).

## SIG-N — подпись Ника «НХарт» с читаемым «…арт» (лист 51, L990)

Запуск 09.12, те же настройки, что SIG-P. Выбрана 2 (верх справа, с подчерком). Хорошо читаемое «т» (как «m» с чертой) —
в 1 и 4; в остальных «т» короткая и похожа на «б».

```
SIG-N. A flat scan of a plain white office sheet with six different versions of one man's real handwritten signature in blue ballpoint pen, arranged in two columns, three rows, lots of empty space between them. The man is a 39-year-old ex-army engineer, practical and unshowy; he signs in Russian Cyrillic handwriting: the initial "Н" joined to the surname "Харт" (like "НХарт"). It must look like a quick real signature signed many times, not like calligraphy or a font: the initial can be a fast loop or a simplified stroke, letters slightly uneven, connected, a slight forward slant, some with a short underline or a tail from the last letter. But the surname ending "арт" must stay clearly readable as Cyrillic letters а, р, т in every version, so a reader can make out "...арт". Natural ballpoint ink: pressure changes, thin tapered starts and ends, slightly heavier downstrokes, tiny ink blobs where the pen paused. Each about 4 to 5 cm wide. Nothing else on the paper: no lines, no printed text, no numbers, no labels, no other words.
```
